"""
Módulo de visualización en consola para el analizador de Mus.
Formato limpio con colores ANSI y tablas comparativas.
"""

import sys
from typing import List, Dict, Tuple, Any
from colorama import init, Fore, Back, Style
from .cards import Card, RANK_NAMES, RANK_SYMBOLS, RANK_VALUES
from .evaluator import (
    HandEvaluation, PARES_NAMES,
    PARES_TIER_DUPLEX, PARES_TIER_MEDIAS, PARES_TIER_PAR, PARES_TIER_NONE
)
from .engine import Simulation2v2Result

# Asegurar encoding UTF-8 en stdout en Windows
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

init(autoreset=True)

POSITION_NAMES = {
    1: "Mano (P1)",
    2: "Posición 2 (P2)",
    3: "Compañero (P3)",
    4: "Postre (P4)"
}

POSITION_BADGES = {
    1: f"{Fore.GREEN}{Style.BRIGHT}[ MANO ]{Style.RESET_ALL}",
    2: f"{Fore.YELLOW}[ P2 ]{Style.RESET_ALL}",
    3: f"{Fore.CYAN}[ P3 ]{Style.RESET_ALL}",
    4: f"{Fore.RED}{Style.BRIGHT}[ POSTRE ]{Style.RESET_ALL}"
}


def make_progress_bar(pct: float, length: int = 24) -> str:
    """Crea una barra de progreso visual con colores según el porcentaje."""
    filled = int(round(length * pct / 100))
    empty = length - filled
    
    if pct >= 70:
        bar_color = Fore.GREEN + Style.BRIGHT
    elif pct >= 45:
        bar_color = Fore.YELLOW + Style.BRIGHT
    else:
        bar_color = Fore.RED + Style.BRIGHT
        
    bar_chars = "#" * filled
    empty_chars = "-" * empty
    return f"{bar_color}[{bar_chars}{Fore.LIGHTBLACK_EX}{empty_chars}{bar_color}]{Style.RESET_ALL}"


def render_cards_visual(ranks: List[int]) -> str:
    """Renderiza visualmente las 4 cartas en horizontal compatible con cualquier terminal."""
    lines = ["", "", "", ""]
    
    for r in ranks:
        sym = RANK_SYMBOLS[r]
        name = RANK_NAMES[r]
        val = RANK_VALUES[r]
        
        # Color según jerarquía
        if r == 8:
            color = Fore.YELLOW + Style.BRIGHT
        elif r in (7, 6):
            color = Fore.CYAN + Style.BRIGHT
        elif r == 1:
            color = Fore.MAGENTA + Style.BRIGHT
        else:
            color = Fore.WHITE
            
        lines[0] += f" {Fore.WHITE}+------+{Style.RESET_ALL}"
        lines[1] += f" {Fore.WHITE}|{color}{sym:<2}{Fore.WHITE}    |{Style.RESET_ALL}"
        lines[2] += f" {Fore.WHITE}| {color}{val:>2}pts{Fore.WHITE}|{Style.RESET_ALL}"
        lines[3] += f" {Fore.WHITE}+------+{Style.RESET_ALL}"
        
    return "\n".join(lines)



def print_hand_summary(user_eval: HandEvaluation, user_pos: int):
    """Imprime un resumen detallado de la jugada del usuario."""
    ranks_str = " - ".join([f"{RANK_SYMBOLS[r]} ({RANK_NAMES[r]})" for r in user_eval.ranks])
    
    print("\n" + "=" * 65)
    print(f"{Fore.CYAN}{Style.BRIGHT}  RESUMEN DE TU MANO  {Style.RESET_ALL}{POSITION_BADGES[user_pos]}")
    print("=" * 65)
    print(render_cards_visual(user_eval.ranks))
    print(f"\n{Fore.LIGHTBLACK_EX}Cartas:{Style.RESET_ALL}   {ranks_str}")
    print(f"{Fore.LIGHTBLACK_EX}Posición:{Style.RESET_ALL} {POSITION_NAMES[user_pos]} (Tu compañero es {POSITION_NAMES[((user_pos - 1 + 2) % 4) + 1]})")
    print(f"{Fore.LIGHTBLACK_EX}Pares:{Style.RESET_ALL}    {Fore.YELLOW}{user_eval.pares_desc()}{Style.RESET_ALL}")
    print(f"{Fore.LIGHTBLACK_EX}Juego:{Style.RESET_ALL}    {Fore.MAGENTA}{user_eval.juego_desc()}{Style.RESET_ALL} (Suma total: {user_eval.total_points} pts)")
    print("-" * 65)


def print_simulation_results(user_eval: HandEvaluation, res: Simulation2v2Result):
    """Imprime las probabilidades de victoria en 2v2 para los 4 lances."""
    print(f"\n{Fore.GREEN}{Style.BRIGHT}  PROBABILIDADES DE VICTORIA (MESA 2 vs 2 - {res.num_sims:,} simulaciones){Style.RESET_ALL}")
    print("=" * 65)
    
    # 1. GRANDE
    g_pct = res.grande_win_pct
    g_bar = make_progress_bar(g_pct)
    print(f"\n{Fore.WHITE}{Style.BRIGHT}1. GRANDE:{Style.RESET_ALL}")
    print(f"   Victoria Pareja:  {g_pct:6.2f}%  {g_bar}")
    
    # 2. CHICA
    c_pct = res.chica_win_pct
    c_bar = make_progress_bar(c_pct)
    print(f"\n{Fore.WHITE}{Style.BRIGHT}2. CHICA:{Style.RESET_ALL}")
    print(f"   Victoria Pareja:  {c_pct:6.2f}%  {c_bar}")
    
    # 3. PARES
    p_pct = res.pares_win_pct
    p_bar = make_progress_bar(p_pct)
    print(f"\n{Fore.WHITE}{Style.BRIGHT}3. PARES:{Style.RESET_ALL} ({user_eval.pares_desc()})")
    print(f"   Victoria Pareja:  {p_pct:6.2f}%  {p_bar}  (sobre el 100% de manos)")
    if user_eval.has_pares:
        p_played_pct = res.pares_win_when_played_pct
        print(f"   {Fore.LIGHTCYAN_EX}↳ Si se juegan pares en mesa:{Style.RESET_ALL} {Fore.GREEN}{p_played_pct:5.2f}%{Style.RESET_ALL} de ganar")
    else:
        print(f"   {Fore.LIGHTBLACK_EX}↳ (No llevas pares: dependes de que tu compañero lleve mejores pares que los rivales){Style.RESET_ALL}")
    print(f"   {Fore.LIGHTBLACK_EX}↳ Nadie lleva pares en la mesa: {res.pares_no_lance_pct:5.2f}% de las veces{Style.RESET_ALL}")
    
    # 4. JUEGO / PUNTO
    jp_pct = res.juego_punto_win_pct
    jp_bar = make_progress_bar(jp_pct)
    print(f"\n{Fore.WHITE}{Style.BRIGHT}4. JUEGO / PUNTO:{Style.RESET_ALL} ({user_eval.juego_desc()})")
    print(f"   Victoria Total:   {jp_pct:6.2f}%  {jp_bar}")
    
    if user_eval.has_juego:
        j_win_pct = res.juego_win_when_juego_pct
        print(f"   {Fore.LIGHTCYAN_EX}↳ Victoria si hay Juego:{Style.RESET_ALL} {Fore.GREEN}{j_win_pct:5.2f}%{Style.RESET_ALL}  (En el {res.juego_frequency_pct:4.1f}% de las manos se juega al Juego)")
    else:
        pt_win_pct = res.punto_win_when_punto_pct
        print(f"   {Fore.LIGHTCYAN_EX}↳ Si nadie tiene juego (se va a Punto):{Style.RESET_ALL} {Fore.YELLOW}{pt_win_pct:5.2f}%{Style.RESET_ALL} de ganar a Punto")
        print(f"   {Fore.LIGHTBLACK_EX}↳ Frecuencia de irse a Punto en la mesa: {res.punto_frequency_pct:5.2f}%{Style.RESET_ALL}")
        
    print("\n" + "=" * 65)


def print_position_comparison_table(pos_results: Dict[int, Simulation2v2Result]):
    """Imprime una tabla comparativa mostrando el impacto de ser Mano, P2, P3 o Postre."""
    print(f"\n{Fore.CYAN}{Style.BRIGHT}  COMPARATIVA DE POSICIÓN EN LA MESA (IMPACTO DE LA MANO / DESEMPATES){Style.RESET_ALL}")
    print("=" * 72)
    print(f"{'Lance':<16} | {'Mano (P1)':<12} | {'Pos 2 (P2)':<12} | {'Pos 3 (P3)':<12} | {'Postre (P4)':<12}")
    print("-" * 72)
    
    # Grande
    g_p1 = pos_results[1].grande_win_pct
    g_p2 = pos_results[2].grande_win_pct
    g_p3 = pos_results[3].grande_win_pct
    g_p4 = pos_results[4].grande_win_pct
    print(f"{Fore.WHITE}{Style.BRIGHT}{'Grande':<16}{Style.RESET_ALL} | {Fore.GREEN}{g_p1:6.2f}%{Style.RESET_ALL}     | {g_p2:6.2f}%     | {g_p3:6.2f}%     | {Fore.RED}{g_p4:6.2f}%{Style.RESET_ALL}")
    
    # Chica
    c_p1 = pos_results[1].chica_win_pct
    c_p2 = pos_results[2].chica_win_pct
    c_p3 = pos_results[3].chica_win_pct
    c_p4 = pos_results[4].chica_win_pct
    print(f"{Fore.WHITE}{Style.BRIGHT}{'Chica':<16}{Style.RESET_ALL} | {Fore.GREEN}{c_p1:6.2f}%{Style.RESET_ALL}     | {c_p2:6.2f}%     | {c_p3:6.2f}%     | {Fore.RED}{c_p4:6.2f}%{Style.RESET_ALL}")
    
    # Pares
    p_p1 = pos_results[1].pares_win_pct
    p_p2 = pos_results[2].pares_win_pct
    p_p3 = pos_results[3].pares_win_pct
    p_p4 = pos_results[4].pares_win_pct
    print(f"{Fore.WHITE}{Style.BRIGHT}{'Pares':<16}{Style.RESET_ALL} | {Fore.GREEN}{p_p1:6.2f}%{Style.RESET_ALL}     | {p_p2:6.2f}%     | {p_p3:6.2f}%     | {Fore.RED}{p_p4:6.2f}%{Style.RESET_ALL}")
    
    # Juego / Punto Total
    jp_p1 = pos_results[1].juego_punto_win_pct
    jp_p2 = pos_results[2].juego_punto_win_pct
    jp_p3 = pos_results[3].juego_punto_win_pct
    jp_p4 = pos_results[4].juego_punto_win_pct
    print(f"{Fore.WHITE}{Style.BRIGHT}{'Juego / Punto':<16}{Style.RESET_ALL} | {Fore.GREEN}{jp_p1:6.2f}%{Style.RESET_ALL}     | {jp_p2:6.2f}%     | {jp_p3:6.2f}%     | {Fore.RED}{jp_p4:6.2f}%{Style.RESET_ALL}")
    
    print("=" * 72)
    diff_g = g_p1 - g_p4
    diff_jp = jp_p1 - jp_p4
    print(f"{Fore.YELLOW}💡 Nota:{Style.RESET_ALL} Ser Mano aporta un {Fore.GREEN}+{diff_g:.2f}%{Style.RESET_ALL} en Grande y {Fore.GREEN}+{diff_jp:.2f}%{Style.RESET_ALL} en Juego respecto a ser Postre.")
    print("=" * 72 + "\n")


def print_global_deck_statistics(stats: Dict[str, Any]):
    """Imprime el desglose estadístico exacto de las 91.390 manos de reparto inicial."""
    tot = stats["total_hands"]
    
    print("\n" + "=" * 65)
    print(f"{Fore.CYAN}{Style.BRIGHT}  DISTRIBUCIÓN GLOBAL DE MANOS (91.390 combinaciones en 8R / 8A){Style.RESET_ALL}")
    print("=" * 65)
    
    # Pares
    print(f"\n{Fore.YELLOW}{Style.BRIGHT}✦ DISTRIBUCIÓN DE PARES:{Style.RESET_ALL}")
    pares_counts = stats["pares_counts"]
    for tier, name in [(PARES_TIER_DUPLEX, "Dúplex (4 iguales o doble pareja)"),
                       (PARES_TIER_MEDIAS, "Medias (3 iguales)"),
                       (PARES_TIER_PAR, "Pares (1 pareja simple)"),
                       (PARES_TIER_NONE, "Sin Pares")]:
        cnt = pares_counts[tier]
        pct = (cnt / tot) * 100
        bar = make_progress_bar(pct, length=18)
        print(f"  • {name:<35}: {cnt:5d} manos ({pct:5.2f}%)  {bar}")
        
    # Juego
    print(f"\n{Fore.MAGENTA}{Style.BRIGHT}✦ DISTRIBUCIÓN DE JUEGO Y PUNTO:{Style.RESET_ALL}")
    cj_cnt = stats["total_con_juego"]
    cj_pct = (cj_cnt / tot) * 100
    pt_cnt = stats["total_punto"]
    pt_pct = (pt_cnt / tot) * 100
    print(f"  • {Fore.WHITE}{Style.BRIGHT}{'TIENE JUEGO (Suma ≥ 31)':<35}: {cj_cnt:5d} manos ({cj_pct:5.2f}%){Style.RESET_ALL}")
    
    # Detalle de juegos en orden tradicional
    j_order = [31, 32, 40, 37, 36, 35, 34, 33]
    for j_val in j_order:
        cnt = stats["juego_counts"].get(j_val, 0)
        pct = (cnt / tot) * 100
        print(f"    ↳ Juego de {j_val:<2}: {cnt:5d} manos ({pct:5.2f}%)")
        
    print(f"\n  • {Fore.WHITE}{Style.BRIGHT}{'NO TIENE JUEGO (Punto ≤ 30)':<35}: {pt_cnt:5d} manos ({pt_pct:5.2f}%){Style.RESET_ALL}")
    # Mostrar principales puntos
    for pt_val in sorted(stats["punto_counts"].keys(), reverse=True):
        cnt = stats["punto_counts"][pt_val]
        pct = (cnt / tot) * 100
        if pct >= 1.0:  # Mostrar puntos con al menos 1% de probabilidad
            print(f"    ↳ Punto {pt_val:<2}:  {cnt:5d} manos ({pct:5.2f}%)")
            
    print("\n" + "=" * 65 + "\n")


def print_discard_and_mus_advice(advice: Dict):
    """Imprime el análisis de Mus (Pedir vs Cortar) y la recomendación de descarte."""
    action = advice["action"]
    badge = f"{Back.RED}{Fore.WHITE}{Style.BRIGHT} 🛑 CORTAR MUS {Style.RESET_ALL}" if action == "CORTAR" else f"{Back.GREEN}{Fore.BLACK}{Style.BRIGHT} 🟢 PEDIR MUS {Style.RESET_ALL}"
    
    print(f"\n{Fore.WHITE}{Style.BRIGHT}╔═══════════════════════════════════════════════════════════════════════════╗{Style.RESET_ALL}")
    print(f"{Fore.WHITE}{Style.BRIGHT}║            🧠 ASISTENTE TÁCTICO DE MUS Y DESCARTE ÓPTIMO                  ║{Style.RESET_ALL}")
    print(f"{Fore.WHITE}{Style.BRIGHT}╚═══════════════════════════════════════════════════════════════════════════╝{Style.RESET_ALL}")
    
    print(f"\n  Acción recomendada: {badge}")
    print(f"  {Fore.YELLOW}{Style.BRIGHT}Motivo:{Style.RESET_ALL} {advice['reason']}")
    
    # Balance de Valor Esperado (EV)
    wc = advice['w_cortar']
    wp = advice['w_post']
    diff = advice['diff_ev']
    diff_str = f"{Fore.GREEN}{Style.BRIGHT}+{diff:.1f}% a favor de PEDIR MUS" if action == "PEDIR" else f"{Fore.RED}{Style.BRIGHT}+{(-diff):.1f}% a favor de CORTAR MUS"
    print(f"  {Fore.WHITE}{Style.BRIGHT}Balance Táctico (EV):{Style.RESET_ALL} Jugar ya: {wc:.1f}% vs Post-Mus: {wp:.1f}% ➔ {diff_str}{Style.RESET_ALL}")
    
    bd = advice["best_discard"]
    k_syms = " ".join([RANK_SYMBOLS[r] for r in bd["keep_ranks"]]) if bd["keep_ranks"] else "ninguna"
    d_syms = " ".join([RANK_SYMBOLS[r] for r in bd["discard_ranks"]]) if bd["discard_ranks"] else "ninguna"
    
    print(f"\n  {Fore.CYAN}{Style.BRIGHT}🎯 Descarte óptimo recomendado:{Style.RESET_ALL}")
    print(f"    • Quedarse: {Fore.GREEN}{Style.BRIGHT}[ {k_syms} ]{Style.RESET_ALL}")
    print(f"    • Tirar:    {Fore.RED}{Style.BRIGHT}[ {d_syms} ]{Style.RESET_ALL} (Robar {bd['num_draw']} cartas de las 36 restantes)")
    
    print(f"\n  {Fore.WHITE}{Style.BRIGHT}Expectativa Post-Mus al robar {bd['num_draw']} cartas:{Style.RESET_ALL}")
    print(f"    • 🎯 31 al Juego:     {Fore.YELLOW}{Style.BRIGHT}{bd['prob_31']:5.1f}%{Style.RESET_ALL} {make_progress_bar(bd['prob_31'], 16)}")
    print(f"    • 👑 Dúplex:          {Fore.YELLOW}{Style.BRIGHT}{bd['prob_duplex']:5.1f}%{Style.RESET_ALL} {make_progress_bar(bd['prob_duplex'], 16)}")
    print(f"    • 👥 Medias:          {Fore.YELLOW}{Style.BRIGHT}{bd['prob_medias']:5.1f}%{Style.RESET_ALL} {make_progress_bar(bd['prob_medias'], 16)}")
    print(f"    • 📊 Cualquier Juego: {Fore.YELLOW}{Style.BRIGHT}{bd['prob_juego']:5.1f}%{Style.RESET_ALL} {make_progress_bar(bd['prob_juego'], 16)}")

    # Alternativas de descarte (Opciones #2 a #5 sin duplicar la óptima)
    all_discards = advice.get("all_discards", [])
    other_alts = all_discards[1:5]
    if other_alts:
        print(f"\n  {Fore.YELLOW}{Style.BRIGHT}📋 Otras opciones de descarte:{Style.RESET_ALL}")
        for idx, opt in enumerate(other_alts):
            k_str = " ".join([RANK_SYMBOLS[r] for r in opt["keep_ranks"]]) if opt["keep_ranks"] else "ninguna"
            d_str = " ".join([RANK_SYMBOLS[r] for r in opt["discard_ranks"]]) if opt["discard_ranks"] else "ninguna"
            rank_num = idx + 2
            ev_val = opt.get("expected_value", 0.0)
            print(f"    • {Fore.YELLOW}#{rank_num}{Style.RESET_ALL} Quedar: {Fore.GREEN}[ {k_str:<7} ]{Style.RESET_ALL} | Tirar: {Fore.RED}[ {d_str:<7} ]{Style.RESET_ALL} ➔ EV: {Fore.WHITE}{ev_val:5.1f}%{Style.RESET_ALL} | 31: {opt['prob_31']:4.1f}% | Dúplex: {opt['prob_duplex']:4.1f}%")

    print(f"{Fore.LIGHTBLACK_EX}─────────────────────────────────────────────────────────────────────────────{Style.RESET_ALL}\n")


