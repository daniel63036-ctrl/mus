"""
Modelo de cartas y baraja de Mus para la variante de 8 Reyes y 8 Ases.
Baraja española de 40 cartas:
- Reyes (8): 4 Reyes (12) + 4 Treses (3) -> Jerarquía 8, Valor 10
- Caballos (4): 4 Caballos (11)          -> Jerarquía 7, Valor 10
- Sotas (4): 4 Sotas (10)                -> Jerarquía 6, Valor 10
- Sietes (4): 4 Sietes (7)               -> Jerarquía 5, Valor 7
- Seises (4): 4 Seises (6)               -> Jerarquía 4, Valor 6
- Cincos (4): 4 Cincos (5)               -> Jerarquía 3, Valor 5
- Cuatros (4): 4 Cuatros (4)             -> Jerarquía 2, Valor 4
- Ases (8): 4 Ases (1) + 4 Doses (2)     -> Jerarquía 1, Valor 1
"""

from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict

# Jerarquía (8 = Rey .. 1 = As)
RANK_NAMES: Dict[int, str] = {
    8: "Rey",
    7: "Caballo",
    6: "Sota",
    5: "Siete",
    4: "Seis",
    3: "Cinco",
    2: "Cuatro",
    1: "As"
}

RANK_NAMES_PLURAL: Dict[int, str] = {
    8: "Reyes",
    7: "Caballos",
    6: "Sotas",
    5: "Sietes",
    4: "Seises",
    3: "Cincos",
    2: "Cuatros",
    1: "Ases"
}

RANK_SYMBOLS = {
    8: "R",
    7: "C",
    6: "S",
    5: "7",
    4: "6",
    3: "5",
    2: "4",
    1: "A"
}

RANK_VALUES = {
    8: 10,
    7: 10,
    6: 10,
    5: 7,
    4: 6,
    3: 5,
    2: 4,
    1: 1
}

# Palos tradicionales
SUITS = ["Oros", "Copas", "Espadas", "Bastos"]
SUIT_SYMBOLS = {
    "Oros": "🟡",
    "Copas": "🍷",
    "Espadas": "⚔️",
    "Bastos": "🪵"
}

@dataclass(frozen=True)
class Card:
    id: int               # 0 a 39
    original_number: int  # 1, 2, 3, 4, 5, 6, 7, 10, 11, 12
    suit: str             # Oros, Copas, Espadas, Bastos
    rank: int             # 1 a 8
    value: int            # 1 a 10 (puntos para Juego/Punto)
    symbol: str           # 'R', 'C', 'S', '7', '6', '5', '4', 'A'
    name: str             # 'Rey', 'Caballo', etc.

    def __repr__(self) -> str:
        return f"{self.symbol}({self.original_number}{self.suit[0]})"

    def display_str(self) -> str:
        return f"{self.symbol} [{self.original_number} de {self.suit}]"


def create_deck() -> List[Card]:
    """Crea la baraja completa de 40 cartas con las reglas de 8 Reyes y 8 Ases."""
    deck = []
    card_id = 0
    
    # Mapeo de número original de carta española a jerarquía y valor en 8R/8A
    card_specs = [
        (1, 1, 1, "A", "As"),          # As -> As
        (2, 1, 1, "A", "As (Dos)"),    # Dos -> As
        (3, 8, 10, "R", "Rey (Tres)"), # Tres -> Rey
        (4, 2, 4, "4", "Cuatro"),
        (5, 3, 5, "5", "Cinco"),
        (6, 4, 6, "6", "Seis"),
        (7, 5, 7, "7", "Siete"),
        (10, 6, 10, "S", "Sota"),
        (11, 7, 10, "C", "Caballo"),
        (12, 8, 10, "R", "Rey"),
    ]
    
    for suit in SUITS:
        for num, rank, val, sym, name in card_specs:
            deck.append(Card(
                id=card_id,
                original_number=num,
                suit=suit,
                rank=rank,
                value=val,
                symbol=sym,
                name=name
            ))
            card_id += 1
            
    return deck


# Diccionario para mapear texto introducido por el usuario a un rank (1..8)
PARSER_ALIASES = {
    # Reyes
    "r": 8, "rey": 8, "reyes": 8, "k": 8, "king": 8, "12": 8, "3": 8, "tres": 8, "treses": 8,
    # Caballos
    "c": 7, "caballo": 7, "caballos": 7, "q": 7, "horse": 7, "knight": 7, "11": 7,
    # Sotas
    "s": 6, "sota": 6, "sotas": 6, "j": 6, "jack": 6, "10": 6,
    # 7
    "7": 5, "siete": 5, "sietes": 5, "seven": 5,
    # 6
    "6": 4, "seis": 4, "seises": 4, "six": 4,
    # 5
    "5": 3, "cinco": 3, "cincos": 3, "five": 3,
    # 4
    "4": 2, "cuatro": 2, "cuatros": 2, "four": 2,
    # Ases
    "a": 1, "as": 1, "ases": 1, "ace": 1, "1": 1, "uno": 1, "2": 1, "dos": 1, "doses": 1, "two": 1,
}

# Límites máximos de cartas de cada jerarquía en una baraja de 40 (8R, 8A)
MAX_CARDS_PER_RANK = {
    8: 8,  # Reyes (4 reyes + 4 treses)
    7: 4,  # Caballos
    6: 4,  # Sotas
    5: 4,  # 7s
    4: 4,  # 6s
    3: 4,  # 5s
    2: 4,  # 4s
    1: 8   # Ases (4 ases + 4 doses)
}


def parse_card_ranks(user_input: str) -> List[int]:
    """
    Parsea una cadena de texto a una lista de 4 jerarquías de cartas (1..8).
    Admite formatos separados por espacios, comas o guiones.
    Ejemplos: 'R R C A', '12 3 11 1', 'R,3,C,2', 'rey rey caballo as', '8 8 7 1'.
    """
    cleaned = user_input.strip().replace(",", " ").replace("-", " ").replace(";", " ")
    tokens = [t.lower() for t in cleaned.split() if t]
    
    if len(tokens) != 4:
        raise ValueError(f"Se requieren exactamente 4 cartas, pero se detectaron {len(tokens)}: {tokens}")
    
    ranks = []
    for token in tokens:
        if token in PARSER_ALIASES:
            ranks.append(PARSER_ALIASES[token])
        else:
            raise ValueError(f"No se reconoce la carta '{token}'. Usa valores como R, C, S, 7, 6, 5, 4, A o 12, 11, 10, 7, 6, 5, 4, 3, 2, 1.")
            
    # Validar que no se superen las cartas existentes en la baraja
    counts = {}
    for r in ranks:
        counts[r] = counts.get(r, 0) + 1
        if counts[r] > MAX_CARDS_PER_RANK[r]:
            name = RANK_NAMES[r]
            max_avail = MAX_CARDS_PER_RANK[r]
            raise ValueError(f"Imposible: Has introducido {counts[r]} {name}s, pero en la baraja solo hay {max_avail}.")
            
    return sorted(ranks, reverse=True)


def get_actual_cards_from_ranks(ranks: List[int], deck: List[Card]) -> Tuple[List[Card], List[Card]]:
    """
    Dada una lista de 4 jerarquías (ej. [8, 8, 7, 1]), extrae 4 cartas reales de la baraja
    y devuelve (cartas_mano, baraja_restante).
    """
    remaining_deck = list(deck)
    hand_cards = []
    
    for r in ranks:
        found = False
        for i, card in enumerate(remaining_deck):
            if card.rank == r:
                hand_cards.append(remaining_deck.pop(i))
                found = True
                break
        if not found:
            raise ValueError(f"No quedan cartas de jerarquía {RANK_NAMES[r]} en la baraja.")
            
    return hand_cards, remaining_deck
