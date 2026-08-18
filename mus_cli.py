#!/usr/bin/env python3
"""
CLI interactivo para el cálculo de probabilidades en el Mus (8 Reyes y 8 Ases).
"""

import sys
import random
from colorama import init, Fore, Style

# Asegurar encoding UTF-8 en Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from mus.cards import parse_card_ranks, RANK_SYMBOLS, RANK_NAMES, create_deck
from mus.evaluator import compute_deck_frequencies, HandEvaluation
from mus.engine import run_simulation_2v2, analyze_position_sensitivity
from mus.discard import advise_mus_decision
from mus.display import (
    print_hand_summary, print_simulation_results,
    print_position_comparison_table, print_global_deck_statistics,
    print_discard_and_mus_advice, POSITION_NAMES
)

init(autoreset=True)


def banner():
    print(f"""{Fore.YELLOW}{Style.BRIGHT}
  +===============================================================+
  |                CALCULADOR DE PROBABILIDADES                   |
  |             MUS ESPANOL (8 REYES Y 8 ASES - 2v2)              |
  +===============================================================+{Style.RESET_ALL}
  {Fore.LIGHTBLACK_EX}Variante: 8 Reyes (12 y 3) y 8 Ases (1 y 2) | Baraja de 40 cartas{Style.RESET_ALL}
  {Fore.LIGHTBLACK_EX}Orden de juego tradicional: 31 > 32 > 40 > 37 > 36 > 35 > 34 > 33{Style.RESET_ALL}
    """)



def ask_hand() -> list:
    """Solicita al usuario que introduzca las 4 cartas con validación."""
    while True:
        print(f"\n{Fore.WHITE}{Style.BRIGHT}Introduce tus 4 cartas:{Style.RESET_ALL}")
        print(f"{Fore.LIGHTBLACK_EX}  Ejemplos válidos: 'R R C A', '12 3 11 1', 'R,3,C,2', 'rey rey caballo as'{Style.RESET_ALL}")
        raw = input(f"{Fore.CYAN}Cartas > {Style.RESET_ALL}").strip()
        
        if not raw:
            continue
        try:
            ranks = parse_card_ranks(raw)
            return ranks
        except ValueError as e:
            print(f"{Fore.RED}❌ Error: {e}{Style.RESET_ALL}")


def ask_position() -> int:
    """Solicita la posición en la mesa (1 a 4)."""
    while True:
        print(f"\n{Fore.WHITE}{Style.BRIGHT}Selecciona tu posición en la mesa:{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}1. Mano (P1){Style.RESET_ALL}           - Tienes ventaja absoluta en todos los empates")
        print(f"  {Fore.YELLOW}2. Posición 2 (P2){Style.RESET_ALL}     - Rival 1")
        print(f"  {Fore.CYAN}3. Posición 3 (P3){Style.RESET_ALL}     - Tu compañero si 1 es mano")
        print(f"  {Fore.RED}4. Postre (P4){Style.RESET_ALL}         - Último turno, pierdes todos los empates")
        
        raw = input(f"{Fore.CYAN}Posición (1-4, por defecto 1) > {Style.RESET_ALL}").strip()
        if not raw:
            return 1
        if raw in ("1", "2", "3", "4"):
            return int(raw)
        print(f"{Fore.RED}❌ Por favor, introduce un número del 1 al 4.{Style.RESET_ALL}")


def analyze_hand_flow():
    ranks = ask_hand()
    pos = ask_position()
    
    print(f"\n{Fore.LIGHTBLACK_EX}Simulando 50.000 partidas en mesa 2 vs 2...{Style.RESET_ALL}")
    user_eval, res = run_simulation_2v2(ranks, user_pos=pos, num_simulations=50_000)
    
    print_hand_summary(user_eval, pos)
    print_simulation_results(user_eval, res)
    
    # Asistente de Descarte y Mus
    discard_advice = advise_mus_decision(ranks, pos)
    print_discard_and_mus_advice(discard_advice)
    
    # Preguntar si desea ver la comparativa de posiciones
    sub_raw = input(f"{Fore.YELLOW}¿Deseas ver la comparativa de esta mano en las 4 posiciones (Mano vs Postre)? (s/N) > {Style.RESET_ALL}").strip().lower()
    if sub_raw in ("s", "si", "sí", "y", "yes"):
        print(f"{Fore.LIGHTBLACK_EX}Calculando comparativa en todas las posiciones...{Style.RESET_ALL}")
        pos_res = analyze_position_sensitivity(ranks, num_simulations=30_000)
        print_position_comparison_table(pos_res)


def position_sensitivity_flow():
    ranks = ask_hand()
    print(f"\n{Fore.LIGHTBLACK_EX}Calculando sensibilidad de posición para {', '.join([RANK_SYMBOLS[r] for r in ranks])}...{Style.RESET_ALL}")
    pos_res = analyze_position_sensitivity(ranks, num_simulations=40_000)
    user_eval = HandEvaluation(ranks)
    print_hand_summary(user_eval, 1)
    print_position_comparison_table(pos_res)


def random_hand_flow():
    deck = create_deck()
    chosen_cards = random.sample(deck, 4)
    ranks = sorted([c.rank for c in chosen_cards], reverse=True)
    pos = random.randint(1, 4)
    
    print(f"\n{Fore.LIGHTMAGENTA_EX}🎲 Mano aleatoria repartida:{Style.RESET_ALL} {', '.join([c.display_str() for c in chosen_cards])}")
    print(f"{Fore.LIGHTMAGENTA_EX}Posición asignada:{Style.RESET_ALL} {POSITION_NAMES[pos]}")
    
    print(f"{Fore.LIGHTBLACK_EX}Simulando 50.000 partidas en mesa 2 vs 2...{Style.RESET_ALL}")
    user_eval, res = run_simulation_2v2(ranks, user_pos=pos, num_simulations=50_000)
    
    print_hand_summary(user_eval, pos)
    print_simulation_results(user_eval, res)
    
    discard_advice = advise_mus_decision(ranks, pos)
    print_discard_and_mus_advice(discard_advice)


def global_stats_flow():
    print(f"\n{Fore.LIGHTBLACK_EX}Calculando frecuencias exactas en las 91.390 manos de la baraja...{Style.RESET_ALL}")
    stats = compute_deck_frequencies()
    print_global_deck_statistics(stats)


def main():
    banner()
    
    while True:
        print(f"\n{Fore.WHITE}{Style.BRIGHT}MENÚ PRINCIPAL:{Style.RESET_ALL}")
        print(f"  {Fore.GREEN}1.{Style.RESET_ALL} Analizar una mano específica (2 vs 2 por parejas)")
        print(f"  {Fore.YELLOW}2.{Style.RESET_ALL} Comparar impacto de la posición (Mano vs Postre)")
        print(f"  {Fore.CYAN}3.{Style.RESET_ALL} Repartir mano aleatoria")
        print(f"  {Fore.MAGENTA}4.{Style.RESET_ALL} Ver estadísticas globales de la baraja (91.390 manos)")
        print(f"  {Fore.RED}5.{Style.RESET_ALL} Salir")
        
        choice = input(f"\n{Fore.CYAN}Opción (1-5) > {Style.RESET_ALL}").strip()
        
        if choice == "1":
            analyze_hand_flow()
        elif choice == "2":
            position_sensitivity_flow()
        elif choice == "3":
            random_hand_flow()
        elif choice == "4":
            global_stats_flow()
        elif choice in ("5", "q", "quit", "exit", "salir"):
            print(f"\n{Fore.YELLOW}¡Buena suerte en el Mus! 👋{Style.RESET_ALL}\n")
            sys.exit(0)
        else:
            print(f"{Fore.RED}❌ Opción no válida. Elige del 1 al 5.{Style.RESET_ALL}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}Programa interrumpido. ¡Hasta pronto! 👋{Style.RESET_ALL}\n")
        sys.exit(0)
