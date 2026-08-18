"""
Evaluador de jugadas para Mus (Grande, Chica, Pares, Juego y Punto).
Incluye precomputación rápida de Look-Up Tables (LUT) para las 91.390 combinaciones de 4 cartas.
"""

from typing import List, Tuple, Dict, Any, Optional
from collections import Counter
from itertools import combinations
from .cards import Card, RANK_NAMES, RANK_SYMBOLS, RANK_VALUES, create_deck

# Jerarquía tradicional de Juego (sin la Real)
# 31 > 32 > 40 > 37 > 36 > 35 > 34 > 33
JUEGO_RANK_MAP = {
    31: 8,
    32: 7,
    40: 6,
    37: 5,
    36: 4,
    35: 3,
    34: 2,
    33: 1
}

# Categorías de Pares
PARES_TIER_NONE = 0
PARES_TIER_PAR = 1
PARES_TIER_MEDIAS = 2
PARES_TIER_DUPLEX = 3

PARES_NAMES = {
    PARES_TIER_NONE: "Sin Pares",
    PARES_TIER_PAR: "Pares",
    PARES_TIER_MEDIAS: "Medias",
    PARES_TIER_DUPLEX: "Dúplex"
}


def eval_grande_tuple(ranks: List[int]) -> Tuple[int, int, int, int]:
    """Devuelve las 4 jerarquías ordenadas de mayor a menor para comparar a Grande."""
    s = sorted(ranks, reverse=True)
    return (s[0], s[1], s[2], s[3])


def eval_chica_tuple(ranks: List[int]) -> Tuple[int, int, int, int]:
    """
    Devuelve una tupla para comparar a Chica.
    En Chica, menor jerarquía es mejor.
    Invertimos las jerarquías (9 - rank) para que mayor tupla signifique mejor jugada.
    """
    s = sorted(ranks)  # de menor a mayor
    return (9 - s[0], 9 - s[1], 9 - s[2], 9 - s[3])


def eval_pares_tuple(ranks: List[int]) -> Tuple[int, Tuple[int, ...]]:
    """
    Evalúa los pares de la mano:
    - Dúplex: (3, (p1, p2))  [donde p1 >= p2, e.g. RRRR -> (8,8), RRCC -> (8,7)]
    - Medias: (2, (trio,))    [e.g. RRRC -> (8,)]
    - Pares:  (1, (par,))     [e.g. RRCA -> (8,)]
    - Sin par:(0, ())
    """
    counts = Counter(ranks)
    # Ordenar por frecuencia desc, y luego por jerarquía desc
    freq_items = sorted(counts.items(), key=lambda x: (x[1], x[0]), reverse=True)
    
    if freq_items[0][1] == 4:
        # Cuarteto -> Dúplex (ej. 4 Reyes = Dúplex de Reyes)
        r = freq_items[0][0]
        return (PARES_TIER_DUPLEX, (r, r))
    elif freq_items[0][1] == 3:
        # Medias (ej. 3 Reyes)
        r = freq_items[0][0]
        return (PARES_TIER_MEDIAS, (r,))
    elif freq_items[0][1] == 2:
        if freq_items[1][1] == 2:
            # Doble pareja -> Dúplex (ej. Reyes y Caballos)
            r1 = freq_items[0][0]
            r2 = freq_items[1][0]
            return (PARES_TIER_DUPLEX, (max(r1, r2), min(r1, r2)))
        else:
            # Par simple (ej. Par de Reyes)
            r = freq_items[0][0]
            return (PARES_TIER_PAR, (r,))
    else:
        # Sin pares
        return (PARES_TIER_NONE, ())


def eval_juego_punto(ranks: List[int]) -> Tuple[int, int, int]:
    """
    Calcula la suma de puntos y el ranking de Juego / Punto:
    - Si suma >= 31:
        tiene_juego = 1
        juego_rank = JUEGO_RANK_MAP.get(suma, 0)
        punto_val = 0
    - Si suma <= 30:
        tiene_juego = 0
        juego_rank = 0
        punto_val = suma
        
    Devuelve (tiene_juego, juego_rank, punto_val).
    """
    total_pts = sum(RANK_VALUES[r] for r in ranks)
    if total_pts >= 31:
        j_rank = JUEGO_RANK_MAP.get(total_pts, 0)
        return (1, j_rank, total_pts)
    else:
        return (0, total_pts, total_pts)


class HandEvaluation:
    def __init__(self, ranks: List[int]):
        self.ranks = sorted(ranks, reverse=True)
        self.grande_score = eval_grande_tuple(self.ranks)
        self.chica_score = eval_chica_tuple(self.ranks)
        self.pares_tier, self.pares_subscore = eval_pares_tuple(self.ranks)
        self.has_juego, self.juego_rank, self.total_points = eval_juego_punto(self.ranks)
        
    @property
    def has_pares(self) -> bool:
        return self.pares_tier > 0
        
    def pares_desc(self) -> str:
        from .cards import RANK_SYMBOLS
        if self.pares_tier == PARES_TIER_DUPLEX:
            r1, r2 = self.pares_subscore
            if r1 == r2:
                return f"Dúplex de {RANK_SYMBOLS[r1]} (Cuarteto)"
            return f"Dúplex de {RANK_SYMBOLS[r1]} y {RANK_SYMBOLS[r2]}"
        elif self.pares_tier == PARES_TIER_MEDIAS:
            r = self.pares_subscore[0]
            return f"Medias de {RANK_SYMBOLS[r]}"
        elif self.pares_tier == PARES_TIER_PAR:
            r = self.pares_subscore[0]
            return f"Pareja de {RANK_SYMBOLS[r]}"
        else:
            return "No lleva pares"

    def juego_desc(self) -> str:
        if self.has_juego:
            return f"Juego de {self.total_points}"
        else:
            return f"Punto de {self.total_points}"


def is_hand_better(score_a: Any, pos_a: int, score_b: Any, pos_b: int) -> int:
    """
    Compara dos jugadas idénticas o distintas teniendo en cuenta la posición en mesa.
    pos_a y pos_b están en {1, 2, 3, 4} donde 1 = Mano (más cercano a mano gana empates).
    
    Devuelve:
      1 si gana A
     -1 si gana B
    """
    if score_a > score_b:
        return 1
    elif score_a < score_b:
        return -1
    else:
        # Empate absoluto de jugada -> gana el que esté más a mano (menor posición)
        return 1 if pos_a < pos_b else -1


class FastLUT:
    """
    Tabla precalculada indexada por índices ordenados de 4 cartas (0..39)
    para evaluación ultra rápida en simulaciones Monte Carlo masivas.
    """
    def __init__(self):
        self.deck = create_deck()
        self.card_ranks = [c.rank for c in self.deck]
        self.card_values = [c.value for c in self.deck]
        
        # Precomputamos para cada combinación de 4 cartas
        # Indexación por tupla ordenada de 4 índices de carta: (c0, c1, c2, c3)
        self.lut = {}
        
        for c_combo in combinations(range(40), 4):
            ranks = [self.card_ranks[i] for i in c_combo]
            
            # Grande (ordenada desc)
            s_desc = sorted(ranks, reverse=True)
            # Encode grande as single integer for fast comparison: r0*8^3 + r1*8^2 + r2*8 + r3
            g_score = (s_desc[0] << 12) | (s_desc[1] << 8) | (s_desc[2] << 4) | s_desc[3]
            
            # Chica (menor es mejor -> invertido)
            s_asc = sorted(ranks)
            c_score = ((9 - s_asc[0]) << 12) | ((9 - s_asc[1]) << 8) | ((9 - s_asc[2]) << 4) | (9 - s_asc[3])
            
            # Pares
            p_tier, p_sub = eval_pares_tuple(ranks)
            if p_tier == PARES_TIER_DUPLEX:
                p_score = (3 << 8) | (p_sub[0] << 4) | p_sub[1]
            elif p_tier == PARES_TIER_MEDIAS:
                p_score = (2 << 8) | (p_sub[0] << 4)
            elif p_tier == PARES_TIER_PAR:
                p_score = (1 << 8) | (p_sub[0] << 4)
            else:
                p_score = 0
                
            # Juego / Punto
            has_j, j_rank, total_pts = eval_juego_punto(ranks)
            
            self.lut[c_combo] = {
                "grande": g_score,
                "chica": c_score,
                "pares_tier": p_tier,
                "pares_score": p_score,
                "has_juego": has_j,
                "juego_rank": j_rank,
                "punto_val": total_pts if not has_j else 0,
                "total_pts": total_pts,
                "ranks": tuple(s_desc)
            }

    def evaluate_combo(self, c_combo: Tuple[int, int, int, int]) -> Dict[str, Any]:
        sorted_combo = tuple(sorted(c_combo))
        return self.lut[sorted_combo]


# Singleton LUT para uso en toda la aplicación
_GLOBAL_LUT: Optional[FastLUT] = None

def get_global_lut() -> FastLUT:
    global _GLOBAL_LUT
    if _GLOBAL_LUT is None:
        _GLOBAL_LUT = FastLUT()
    return _GLOBAL_LUT


def compute_deck_frequencies() -> Dict[str, Any]:
    """Calcula las frecuencias y probabilidades exactas de cada jugada en las 91.390 manos iniciales."""
    lut = get_global_lut()
    total_hands = len(lut.lut)  # 91,390
    
    pares_counts = {PARES_TIER_DUPLEX: 0, PARES_TIER_MEDIAS: 0, PARES_TIER_PAR: 0, PARES_TIER_NONE: 0}
    juego_counts = {}
    total_con_juego = 0
    total_punto = 0
    punto_counts = {}
    
    for combo_data in lut.lut.values():
        p_tier = combo_data["pares_tier"]
        pares_counts[p_tier] += 1
        
        has_j = combo_data["has_juego"]
        tot_pts = combo_data["total_pts"]
        if has_j:
            total_con_juego += 1
            juego_counts[tot_pts] = juego_counts.get(tot_pts, 0) + 1
        else:
            total_punto += 1
            punto_counts[tot_pts] = punto_counts.get(tot_pts, 0) + 1
            
    return {
        "total_hands": total_hands,
        "pares_counts": pares_counts,
        "total_con_juego": total_con_juego,
        "total_punto": total_punto,
        "juego_counts": juego_counts,
        "punto_counts": punto_counts
    }

