"""
Paquete Mus - Calculador de probabilidades para Mus (8 Reyes y 8 Ases).
"""

from .cards import Card, create_deck, parse_card_ranks, RANK_NAMES, RANK_SYMBOLS, RANK_VALUES
from .evaluator import HandEvaluation, get_global_lut
from .engine import run_simulation_2v2, analyze_position_sensitivity, Simulation2v2Result
from .display import (
    print_hand_summary, print_simulation_results, print_position_comparison_table,
    POSITION_NAMES, POSITION_BADGES
)

__all__ = [
    "Card",
    "create_deck",
    "parse_card_ranks",
    "RANK_NAMES",
    "RANK_SYMBOLS",
    "RANK_VALUES",
    "HandEvaluation",
    "get_global_lut",
    "run_simulation_2v2",
    "analyze_position_sensitivity",
    "Simulation2v2Result",
    "print_hand_summary",
    "print_simulation_results",
    "print_position_comparison_table",
    "POSITION_NAMES",
    "POSITION_BADGES"
]
