"""
Motor de simulación 2 vs 2 de Mus (4 jugadores en parejas).
Calcula las probabilidades de victoria en Grande, Chica, Pares y Juego/Punto
teniendo en cuenta la posición en mesa (Mano, P2, P3, Postre).
"""

from typing import List, Tuple, Dict, Any
import numpy as np
from .cards import Card, create_deck, parse_card_ranks, get_actual_cards_from_ranks, RANK_NAMES, RANK_SYMBOLS
from .evaluator import (
    HandEvaluation, FastLUT, get_global_lut,
    PARES_TIER_NONE, PARES_TIER_PAR, PARES_TIER_MEDIAS, PARES_TIER_DUPLEX
)

class Simulation2v2Result:
    def __init__(self, num_simulations: int, user_pos: int, partner_pos: int, rival_positions: List[int]):
        self.num_sims = num_simulations
        self.user_pos = user_pos
        self.partner_pos = partner_pos
        self.rival_positions = rival_positions
        
        # Grande
        self.grande_wins = 0
        self.grande_losses = 0
        
        # Chica
        self.chica_wins = 0
        self.chica_losses = 0
        
        # Pares
        self.pares_wins = 0
        self.pares_losses = 0
        self.pares_no_lance = 0  # Nadie en la mesa tiene pares
        self.pares_team_has_count = 0
        self.pares_team_has_wins = 0
        
        # Juego / Punto
        self.juego_lance_count = 0   # Al menos 1 jugador tiene juego
        self.juego_lance_wins = 0
        self.juego_lance_losses = 0
        
        self.punto_lance_count = 0   # Nadie tiene juego -> se juega a punto
        self.punto_lance_wins = 0
        self.punto_lance_losses = 0
        
        # Global Juego/Punto
        self.juego_punto_total_wins = 0
        self.juego_punto_total_losses = 0

    @property
    def grande_win_pct(self) -> float:
        return (self.grande_wins / self.num_sims) * 100

    @property
    def chica_win_pct(self) -> float:
        return (self.chica_wins / self.num_sims) * 100

    @property
    def pares_win_pct(self) -> float:
        """% de victoria en pares sobre el total de manos repartidas."""
        return (self.pares_wins / self.num_sims) * 100

    @property
    def pares_loss_pct(self) -> float:
        return (self.pares_losses / self.num_sims) * 100

    @property
    def pares_no_lance_pct(self) -> float:
        return (self.pares_no_lance / self.num_sims) * 100

    @property
    def pares_win_when_played_pct(self) -> float:
        """% de victoria cuando se juegan pares en la mesa."""
        played = self.pares_wins + self.pares_losses
        return (self.pares_wins / played * 100) if played > 0 else 0.0

    @property
    def juego_punto_win_pct(self) -> float:
        """% de victoria total en el lance de Juego/Punto."""
        return (self.juego_punto_total_wins / self.num_sims) * 100

    @property
    def juego_frequency_pct(self) -> float:
        return (self.juego_lance_count / self.num_sims) * 100

    @property
    def punto_frequency_pct(self) -> float:
        return (self.punto_lance_count / self.num_sims) * 100

    @property
    def juego_win_when_juego_pct(self) -> float:
        return (self.juego_lance_wins / self.juego_lance_count * 100) if self.juego_lance_count > 0 else 0.0

    @property
    def punto_win_when_punto_pct(self) -> float:
        return (self.punto_lance_wins / self.punto_lance_count * 100) if self.punto_lance_count > 0 else 0.0


def run_simulation_2v2(
    user_ranks: List[int],
    user_pos: int = 1,
    num_simulations: int = 50_000,
    seed: int = 42
) -> Tuple[HandEvaluation, Simulation2v2Result]:
    """
    Ejecuta una simulación Monte Carlo 2 vs 2 de alta velocidad para una mano dada y una posición.
    
    Posiciones:
    1: Mano
    2: Postre de la Mano
    3: Compañero (si el usuario es 1)
    4: Postre
    
    El compañero siempre está enfrente: partner_pos = ((user_pos - 1 + 2) % 4) + 1.
    Los rivales son las otras dos posiciones.
    """
    lut = get_global_lut()
    deck = lut.deck
    
    # 1. Obtener cartas del usuario y baraja restante
    user_cards, remaining_deck = get_actual_cards_from_ranks(user_ranks, deck)
    user_eval = HandEvaluation(user_ranks)
    
    # Precomputar datos del usuario
    user_combo_ids = tuple(sorted([c.id for c in user_cards]))
    user_lut = lut.evaluate_combo(user_combo_ids)
    
    # Identificar posiciones
    partner_pos = ((user_pos - 1 + 2) % 4) + 1
    all_positions = {1, 2, 3, 4}
    rival_positions = sorted(list(all_positions - {user_pos, partner_pos}))
    
    result = Simulation2v2Result(num_simulations, user_pos, partner_pos, rival_positions)
    
    rem_card_ids = np.array([c.id for c in remaining_deck], dtype=np.int32)
    n_rem = len(rem_card_ids)  # 36
    
    rng = np.random.default_rng(seed)
    
    # Extraer valores del usuario
    u_grande = user_lut["grande"]
    u_chica = user_lut["chica"]
    u_pares_tier = user_lut["pares_tier"]
    u_pares_score = user_lut["pares_score"]
    u_has_juego = user_lut["has_juego"]
    u_juego_rank = user_lut["juego_rank"]
    u_punto_val = user_lut["punto_val"]
    
    # Generamos lotes para equilibrar memoria y velocidad (batches de 10.000)
    batch_size = 10_000
    remaining_sims = num_simulations
    
    lut_dict = lut.lut
    
    while remaining_sims > 0:
        cur_batch = min(batch_size, remaining_sims)
        remaining_sims -= cur_batch
        
        # Muestreamos 12 cartas para los otros 3 jugadores (4 compañero, 4 rival1, 4 rival2)
        # Usamos permutaciones aleatorias de los índices 0..35
        # Para cada simulación tomamos los primeros 12 elementos
        rand_floats = rng.random((cur_batch, n_rem))
        sampled_indices = np.argpartition(rand_floats, 12, axis=1)[:, :12]
        
        # Mapear a IDs de cartas reales
        sampled_card_ids = rem_card_ids[sampled_indices]
        
        for i in range(cur_batch):
            deal = sampled_card_ids[i]
            
            # Compañero: deal[0:4]
            p_combo = (deal[0], deal[1], deal[2], deal[3])
            if p_combo[0] > p_combo[1]: p_combo = tuple(sorted(p_combo))
            else: p_combo = tuple(sorted(p_combo))
            p_lut = lut_dict[p_combo]
            
            # Rival 1: deal[4:8]
            r1_combo = tuple(sorted((deal[4], deal[5], deal[6], deal[7])))
            r1_lut = lut_dict[r1_combo]
            
            # Rival 2: deal[8:12]
            r2_combo = tuple(sorted((deal[8], deal[9], deal[10], deal[11])))
            r2_lut = lut_dict[r2_combo]
            
            # --- 1. EVALUAR A GRANDE ---
            # Mejor del equipo 1 (Usuario vs Compañero)
            p_grande = p_lut["grande"]
            if u_grande > p_grande:
                t1_g_score, t1_g_pos = u_grande, user_pos
            elif p_grande > u_grande:
                t1_g_score, t1_g_pos = p_grande, partner_pos
            else:
                t1_g_score = u_grande
                t1_g_pos = user_pos if user_pos < partner_pos else partner_pos
                
            # Mejor del equipo 2 (Rival 1 vs Rival 2)
            r1_g = r1_lut["grande"]
            r2_g = r2_lut["grande"]
            if r1_g > r2_g:
                t2_g_score, t2_g_pos = r1_g, rival_positions[0]
            elif r2_g > r1_g:
                t2_g_score, t2_g_pos = r2_g, rival_positions[1]
            else:
                t2_g_score = r1_g
                t2_g_pos = rival_positions[0] if rival_positions[0] < rival_positions[1] else rival_positions[1]
                
            if t1_g_score > t2_g_score or (t1_g_score == t2_g_score and t1_g_pos < t2_g_pos):
                result.grande_wins += 1
            else:
                result.grande_losses += 1

            # --- 2. EVALUAR A CHICA ---
            p_chica = p_lut["chica"]
            if u_chica > p_chica:
                t1_c_score, t1_c_pos = u_chica, user_pos
            elif p_chica > u_chica:
                t1_c_score, t1_c_pos = p_chica, partner_pos
            else:
                t1_c_score = u_chica
                t1_c_pos = user_pos if user_pos < partner_pos else partner_pos
                
            r1_c = r1_lut["chica"]
            r2_c = r2_lut["chica"]
            if r1_c > r2_c:
                t2_c_score, t2_c_pos = r1_c, rival_positions[0]
            elif r2_c > r1_c:
                t2_c_score, t2_c_pos = r2_c, rival_positions[1]
            else:
                t2_c_score = r1_c
                t2_c_pos = rival_positions[0] if rival_positions[0] < rival_positions[1] else rival_positions[1]
                
            if t1_c_score > t2_c_score or (t1_c_score == t2_c_score and t1_c_pos < t2_c_pos):
                result.chica_wins += 1
            else:
                result.chica_losses += 1

            # --- 3. EVALUAR A PARES ---
            # Team 1 pares
            p_p_tier = p_lut["pares_tier"]
            p_p_score = p_lut["pares_score"]
            t1_has_pares = (u_pares_tier > 0) or (p_p_tier > 0)
            
            # Team 2 pares
            r1_p_tier = r1_lut["pares_tier"]
            r1_p_score = r1_lut["pares_score"]
            r2_p_tier = r2_lut["pares_tier"]
            r2_p_score = r2_lut["pares_score"]
            t2_has_pares = (r1_p_tier > 0) or (r2_p_tier > 0)
            
            if t1_has_pares:
                result.pares_team_has_count += 1
                
            if not t1_has_pares and not t2_has_pares:
                result.pares_no_lance += 1
            elif t1_has_pares and not t2_has_pares:
                result.pares_wins += 1
                result.pares_team_has_wins += 1
            elif not t1_has_pares and t2_has_pares:
                result.pares_losses += 1
            else:
                # Ambos equipos tienen pares: comparar mejores pares
                # Mejor T1
                if u_pares_score > p_p_score:
                    t1_p_best, t1_p_pos = u_pares_score, user_pos
                elif p_p_score > u_pares_score:
                    t1_p_best, t1_p_pos = p_p_score, partner_pos
                else:
                    t1_p_best = u_pares_score
                    t1_p_pos = user_pos if user_pos < partner_pos else partner_pos
                    
                # Mejor T2
                if r1_p_score > r2_p_score:
                    t2_p_best, t2_p_pos = r1_p_score, rival_positions[0]
                elif r2_p_score > r1_p_score:
                    t2_p_best, t2_p_pos = r2_p_score, rival_positions[1]
                else:
                    t2_p_best = r1_p_score
                    t2_p_pos = rival_positions[0] if rival_positions[0] < rival_positions[1] else rival_positions[1]
                    
                if t1_p_best > t2_p_best or (t1_p_best == t2_p_best and t1_p_pos < t2_p_pos):
                    result.pares_wins += 1
                    result.pares_team_has_wins += 1
                else:
                    result.pares_losses += 1

            # --- 4. EVALUAR A JUEGO / PUNTO ---
            p_has_j = p_lut["has_juego"]
            r1_has_j = r1_lut["has_juego"]
            r2_has_j = r2_lut["has_juego"]
            
            table_has_juego = u_has_juego or p_has_j or r1_has_j or r2_has_j
            
            if table_has_juego:
                result.juego_lance_count += 1
                t1_has_j = u_has_juego or p_has_j
                t2_has_j = r1_has_j or r2_has_j
                
                if t1_has_j and not t2_has_j:
                    result.juego_lance_wins += 1
                    result.juego_punto_total_wins += 1
                elif not t1_has_j and t2_has_j:
                    result.juego_lance_losses += 1
                    result.juego_punto_total_losses += 1
                else:
                    # Ambos equipos tienen jugadores con juego
                    p_j_rank = p_lut["juego_rank"]
                    if u_has_juego and p_has_j:
                        if u_juego_rank > p_j_rank:
                            t1_j_best, t1_j_pos = u_juego_rank, user_pos
                        elif p_j_rank > u_juego_rank:
                            t1_j_best, t1_j_pos = p_j_rank, partner_pos
                        else:
                            t1_j_best = u_juego_rank
                            t1_j_pos = user_pos if user_pos < partner_pos else partner_pos
                    elif u_has_juego:
                        t1_j_best, t1_j_pos = u_juego_rank, user_pos
                    else:
                        t1_j_best, t1_j_pos = p_j_rank, partner_pos
                        
                    r1_j_rank = r1_lut["juego_rank"]
                    r2_j_rank = r2_lut["juego_rank"]
                    if r1_has_j and r2_has_j:
                        if r1_j_rank > r2_j_rank:
                            t2_j_best, t2_j_pos = r1_j_rank, rival_positions[0]
                        elif r2_j_rank > r1_j_rank:
                            t2_j_best, t2_j_pos = r2_j_rank, rival_positions[1]
                        else:
                            t2_j_best = r1_j_rank
                            t2_j_pos = rival_positions[0] if rival_positions[0] < rival_positions[1] else rival_positions[1]
                    elif r1_has_j:
                        t2_j_best, t2_j_pos = r1_j_rank, rival_positions[0]
                    else:
                        t2_j_best, r2_j_rank = r2_j_rank, rival_positions[1]
                        t2_j_pos = rival_positions[1]
                        
                    if t1_j_best > t2_j_best or (t1_j_best == t2_j_best and t1_j_pos < t2_j_pos):
                        result.juego_lance_wins += 1
                        result.juego_punto_total_wins += 1
                    else:
                        result.juego_lance_losses += 1
                        result.juego_punto_total_losses += 1
            else:
                # Nadie tiene juego -> se juega a Punto
                result.punto_lance_count += 1
                p_punto = p_lut["punto_val"]
                r1_punto = r1_lut["punto_val"]
                r2_punto = r2_lut["punto_val"]
                
                # Mejor punto T1
                if u_punto_val > p_punto:
                    t1_pt_best, t1_pt_pos = u_punto_val, user_pos
                elif p_punto > u_punto_val:
                    t1_pt_best, t1_pt_pos = p_punto, partner_pos
                else:
                    t1_pt_best = u_punto_val
                    t1_pt_pos = user_pos if user_pos < partner_pos else partner_pos
                    
                # Mejor punto T2
                if r1_punto > r2_punto:
                    t2_pt_best, t2_pt_pos = r1_punto, rival_positions[0]
                elif r2_punto > r1_punto:
                    t2_pt_best, t2_pt_pos = r2_punto, rival_positions[1]
                else:
                    t2_pt_best = r1_punto
                    t2_pt_pos = rival_positions[0] if rival_positions[0] < rival_positions[1] else rival_positions[1]
                    
                if t1_pt_best > t2_pt_best or (t1_pt_best == t2_pt_best and t1_pt_pos < t2_pt_pos):
                    result.punto_lance_wins += 1
                    result.juego_punto_total_wins += 1
                else:
                    result.punto_lance_losses += 1
                    result.juego_punto_total_losses += 1
                    
    return user_eval, result


def analyze_position_sensitivity(user_ranks: List[int], num_simulations: int = 30_000) -> Dict[int, Simulation2v2Result]:
    """
    Calcula las probabilidades de la misma mano en las 4 posiciones posibles de la mesa:
    1 (Mano), 2, 3, 4 (Postre).
    """
    results = {}
    for pos in [1, 2, 3, 4]:
        _, res = run_simulation_2v2(user_ranks, user_pos=pos, num_simulations=num_simulations, seed=100 + pos)
        results[pos] = res
    return results
