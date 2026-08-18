"""
Módulo de análisis de descarte y estrategia de Mus (8 Reyes y 8 Ases).
Cálculo exacto analítico de probabilidades Post-Mus y recomendación de acción.
"""

from typing import List, Dict, Tuple, Any
from math import comb
from itertools import combinations
from collections import Counter

from .cards import RANK_NAMES, RANK_SYMBOLS, RANK_VALUES, MAX_CARDS_PER_RANK
from .evaluator import (
    HandEvaluation, eval_grande_tuple, eval_chica_tuple, eval_pares_tuple, eval_juego_punto,
    PARES_TIER_DUPLEX, PARES_TIER_MEDIAS, PARES_TIER_PAR, PARES_TIER_NONE
)

# Conteos base de la baraja en 8 Reyes y 8 Ases
DECK_COUNTS = {8: 8, 7: 4, 6: 4, 5: 4, 4: 4, 3: 4, 2: 4, 1: 8}
RANKS_DESC = [8, 7, 6, 5, 4, 3, 2, 1]

POSITION_NAMES = {
    1: "Mano",
    2: "P2",
    3: "P3 (Compañero)",
    4: "Postre"
}


def get_remaining_counts(held_ranks: List[int]) -> Dict[int, int]:
    """Calcula cuántas cartas de cada jerarquía quedan en la baraja (36 cartas)."""
    rem = dict(DECK_COUNTS)
    for r in held_ranks:
        rem[r] -= 1
    return rem


_EXACT_TABLE = None

def _get_exact_table():
    global _EXACT_TABLE
    if _EXACT_TABLE is None:
        try:
            import json
            import os
            p = os.path.join(os.path.dirname(__file__), "mus_data.json")
            if os.path.exists(p):
                with open(p, "r", encoding="utf-8") as f:
                    _EXACT_TABLE = json.load(f)
            else:
                _EXACT_TABLE = {}
        except Exception:
            _EXACT_TABLE = {}
    return _EXACT_TABLE


def get_composite_win_score(ranks: List[int], user_pos: int = 1) -> float:
    """
    Calcula la probabilidad compuesta ponderada de victoria de una mano
    ajustada a la economía real de piedras del Mus (8 Reyes y 8 Ases):
    - Grande: 30% (lance continuo de iniciativa y envites frecuentes)
    - Chica: 10% (lance marginal de paso con riesgo alto)
    - Pares: 35% (lance mayor con cobro doble de ley y órdagos)
    - Juego/Punto: 25% (lance rey cuando hay 31/32, pero ~30% de manos van a punto)
    """
    key = "".join(map(str, sorted(ranks, reverse=True)))
    tbl = _get_exact_table()
    from .evaluator import HandEvaluation
    ev = HandEvaluation(ranks)

    if key in tbl and str(user_pos) in tbl[key]:
        d = tbl[key][str(user_pos)]
        g, c, p, jp = d["g"], d["c"], d["p"], d["jp"]
        return (g * 0.30) + (c * 0.10) + (p * 0.35) + (jp * 0.25)

    # Fallback si no está el archivo json
    g_score = (ev.grande_score[0] / 8.0) * 50.0 + 20.0
    c_score = ((9 - ev.chica_score[0]) / 8.0) * 50.0 + 20.0
    
    p_score = 30.0
    if ev.pares_tier == PARES_TIER_DUPLEX:
        p_score = 90.0 + (ev.pares_subscore[0] / 8.0) * 10.0
    elif ev.pares_tier == PARES_TIER_MEDIAS:
        p_score = 65.0 + (ev.pares_subscore[0] / 8.0) * 15.0
    elif ev.pares_tier == PARES_TIER_PAR:
        p_score = 40.0 + (ev.pares_subscore[0] / 8.0) * 15.0
        
    j_score = (ev.total_points / 30.0) * 35.0
    if ev.has_juego:
        if ev.total_points == 31:
            j_score = 100.0
        elif ev.total_points == 32:
            j_score = 88.0
        elif ev.total_points == 40:
            j_score = 82.0
        else:
            j_score = 65.0 + ((ev.total_points - 33) / 5.0) * 15.0
            
    pos_mod = {1: 1.05, 2: 0.98, 3: 1.02, 4: 0.95}.get(user_pos, 1.0)
    composite = ((g_score * 0.30) + (c_score * 0.10) + (p_score * 0.35) + (j_score * 0.25)) * pos_mod
    return min(99.9, max(5.0, composite))


def evaluate_discard_option(held_ranks: List[int], keep_indices: List[int], user_pos: int = 1) -> Dict[str, Any]:
    """
    Evalúa exactamente una opción de descarte.
    - held_ranks: las 4 cartas actuales del jugador.
    - keep_indices: índices (0..3) de las cartas que el jugador SE QUEDA.
    - user_pos: posición en mesa (1..4).
    
    Devuelve las probabilidades exactas analíticas de la mano resultante Post-Mus y su EV real.
    """
    keep_ranks = [held_ranks[i] for i in sorted(keep_indices)]
    discard_ranks = [held_ranks[i] for i in range(4) if i not in keep_indices]
    num_to_draw = len(discard_ranks)
    
    rem_counts = get_remaining_counts(held_ranks)
    
    if num_to_draw == 0:
        ev = HandEvaluation(keep_ranks)
        ev_score = get_composite_win_score(keep_ranks, user_pos)
            
        return {
            "keep_ranks": keep_ranks,
            "discard_ranks": discard_ranks,
            "num_draw": 0,
            "total_ways": 1,
            "prob_31": 100.0 if ev.has_juego and ev.total_points == 31 else 0.0,
            "prob_juego": 100.0 if ev.has_juego else 0.0,
            "prob_duplex": 100.0 if ev.pares_tier == PARES_TIER_DUPLEX else 0.0,
            "prob_medias": 100.0 if ev.pares_tier == PARES_TIER_MEDIAS else 0.0,
            "prob_pares_plus": 100.0 if ev.has_pares else 0.0,
            "prob_punto_30_29": 100.0 if not ev.has_juego and ev.total_points >= 29 else 0.0,
            "expected_value": ev_score
        }
        
    total_ways = comb(36, num_to_draw)
    
    count_31 = 0
    count_juego = 0
    count_duplex = 0
    count_medias = 0
    count_pares_plus = 0
    count_punto_high = 0
    total_w = 0.0
    
    def generate_draws(curr_rank_idx, needed, current_draw, current_ways):
        nonlocal count_31, count_juego, count_duplex, count_medias, count_pares_plus, count_punto_high, total_w
        
        if needed == 0:
            final_ranks = sorted(keep_ranks + current_draw, reverse=True)
            ev = HandEvaluation(final_ranks)
            
            if ev.has_juego and ev.total_points == 31:
                count_31 += current_ways
            if ev.has_juego:
                count_juego += current_ways
            if ev.pares_tier == PARES_TIER_DUPLEX:
                count_duplex += current_ways
            if ev.pares_tier == PARES_TIER_MEDIAS:
                count_medias += current_ways
            if ev.has_pares:
                count_pares_plus += current_ways
            if not ev.has_juego and ev.total_points >= 29:
                count_punto_high += current_ways
            
            total_w += get_composite_win_score(final_ranks, user_pos) * current_ways
            return

        if curr_rank_idx >= len(RANKS_DESC):
            return

        r = RANKS_DESC[curr_rank_idx]
        max_from_this = min(needed, rem_counts[r])
        
        for take in range(max_from_this + 1):
            if take == 0:
                generate_draws(curr_rank_idx + 1, needed, current_draw, current_ways)
            else:
                ways = comb(rem_counts[r], take)
                generate_draws(
                    curr_rank_idx + 1,
                    needed - take,
                    current_draw + [r] * take,
                    current_ways * ways
                )

    generate_draws(0, num_to_draw, [], 1)
    
    prob_31 = (count_31 / total_ways) * 100
    prob_juego = (count_juego / total_ways) * 100
    prob_duplex = (count_duplex / total_ways) * 100
    prob_medias = (count_medias / total_ways) * 100
    prob_pares_plus = (count_pares_plus / total_ways) * 100
    prob_punto_30_29 = (count_punto_high / total_ways) * 100
    expected_val = total_w / total_ways
    
    return {
        "keep_ranks": keep_ranks,
        "discard_ranks": discard_ranks,
        "num_draw": num_to_draw,
        "total_ways": total_ways,
        "prob_31": prob_31,
        "prob_juego": prob_juego,
        "prob_duplex": prob_duplex,
        "prob_medias": prob_medias,
        "prob_pares_plus": prob_pares_plus,
        "prob_punto_30_29": prob_punto_30_29,
        "expected_value": expected_val
    }


def analyze_all_discards(held_ranks: List[int], user_pos: int = 1) -> List[Dict[str, Any]]:
    """
    Evalúa las 16 opciones de descarte posibles para una mano de 4 cartas
    y las devuelve ordenadas de mejor a peor según su Valor Esperado (EV Real).
    """
    sorted_held = sorted(held_ranks, reverse=True)
    options = []
    
    # 16 subconjuntos de índices de cartas a conservar
    for k in range(5):  # 0 a 4 cartas conservadas
        for keep_idx in combinations(range(4), k):
            res = evaluate_discard_option(sorted_held, list(keep_idx), user_pos)
            options.append(res)
            
    # Eliminar duplicados si hay cartas de igual valor
    unique_options = []
    seen = set()
    for opt in options:
        k_tuple = tuple(opt["keep_ranks"])
        if k_tuple not in seen:
            seen.add(k_tuple)
            unique_options.append(opt)
            
    unique_options.sort(key=lambda x: x["expected_value"], reverse=True)
    return unique_options


def advise_mus_decision(held_ranks: List[int], user_pos: int = 1) -> Dict[str, Any]:
    """
    Determina si conviene pedir Mus o Cortar Mus (No hay Mus),
    comparando el Valor Esperado (EV) de Cortar Ahora vs Dar Mus y Descartarse,
    incluyendo un factor de riesgo del 5% de 'Mus Negro' (engaño de rivales anteriores).
    """
    ev = HandEvaluation(held_ranks)
    discards = analyze_all_discards(held_ranks, user_pos)
    best_discard = discards[0]
    
    # 1. Probabilidad base de victoria cortando ya
    w_cortar_base = get_composite_win_score(held_ranks, user_pos)
    
    # Modelo Bayesiano de Inferencia con 5% de Mus Negro por rival:
    # Cuenta cuántos RIVALES han pedido mus antes que tú
    rivals_before = {1: 0, 2: 1, 3: 1, 4: 2}.get(user_pos, 0)
    p_mus_negro_rival = 1.0 - ((1.0 - 0.05) ** rivals_before)  # 0% en P1, 5% en P2/P3, 9.75% en P4
    
    # Si eres P2, P3 o P4, la gran mayoría de las veces (90-95%) los anteriores van flojos (sube tu valor de corte),
    # pero se pondera el riesgo del 5% de que un rival haya dado mus negro con jugada máxima.
    is_top_hand = (ev.has_juego and ev.total_points == 31) or (ev.pares_tier == PARES_TIER_DUPLEX and ev.pares_subscore[0] == 8)
    
    if user_pos == 4:
        # En postre: 90.25% de que los rivales vayan flojos (+15%), pero 9.75% de riesgo de trampa/mus negro
        w_cortar_honest = min(99.9, w_cortar_base * 1.15)
        w_cortar = (w_cortar_honest * (1.0 - p_mus_negro_rival)) + (15.0 * p_mus_negro_rival) if not is_top_hand else w_cortar_honest
    elif user_pos in (2, 3):
        w_cortar_honest = min(99.9, w_cortar_base * (1.08 if user_pos == 3 else 1.04))
        w_cortar = (w_cortar_honest * (1.0 - p_mus_negro_rival)) + (15.0 * p_mus_negro_rival) if not is_top_hand else w_cortar_honest
    else:
        w_cortar = w_cortar_base
        
    w_cortar = min(99.9, max(5.0, w_cortar))
    
    # 2. Probabilidad de victoria esperada si se da Mus (obligado a descartarse de >= 1 carta)
    # Por reglamento de Mus, si pides Mus estás obligado a tirar entre 1 y 4 cartas
    valid_mus_discards = [d for d in discards if d["num_draw"] >= 1]
    best_mus_discard = valid_mus_discards[0] if valid_mus_discards else discards[0]
    
    num_draw = best_mus_discard["num_draw"]
    rem_counts = get_remaining_counts(held_ranks)
    tot_ways = comb(36, num_draw)
    tot_w = 0.0
    k_ranks = best_mus_discard["keep_ranks"]
    
    def explore_draws(curr_idx, needed, curr_draw, current_ways):
        nonlocal tot_w
        if needed == 0:
            fin_ranks = sorted(k_ranks + curr_draw, reverse=True)
            score = get_composite_win_score(fin_ranks, user_pos)
            tot_w += score * current_ways
            return
        if curr_idx >= len(RANKS_DESC):
            return
        r = RANKS_DESC[curr_idx]
        max_from_this = min(needed, rem_counts[r])
        for take in range(max_from_this + 1):
            if take == 0:
                explore_draws(curr_idx + 1, needed, curr_draw, current_ways)
            else:
                ways = comb(rem_counts[r], take)
                explore_draws(
                    curr_idx + 1,
                    needed - take,
                    curr_draw + [r] * take,
                    current_ways * ways
                )
                
    explore_draws(0, num_draw, [], 1)
    w_post = tot_w / tot_ways
    diff = w_post - w_cortar
    
    # 3. Decisión basada en EV y reglas del Mus
    k_syms = " ".join([RANK_SYMBOLS[r] for r in best_mus_discard["keep_ranks"]]) if best_mus_discard["keep_ranks"] else "ninguna"
    d_syms = " ".join([RANK_SYMBOLS[r] for r in best_mus_discard["discard_ranks"]]) if best_mus_discard["discard_ranks"] else "ninguna"
    
    # Regla dura: 31 o Dúplex de Reyes siempre cortan
    if (ev.has_juego and ev.total_points == 31) or (ev.pares_tier == PARES_TIER_DUPLEX and ev.pares_subscore[0] == 8):
        action = "CORTAR"
        title = "Jugada Ganadora Consolidada"
        reason = f"Llevas jugada reina ({'31 al Juego' if ev.has_juego else 'Dúplex de Reyes'}). Ganas más jugando ya ({w_cortar:.1f}%) que dando mus (te obligaría a tirar [{d_syms}] bajando a {w_post:.1f}%)."
    elif diff > 2.0:
        action = "PEDIR"
        title = f"Mejora de +{diff:.1f}% tras el descarte"
        reason = f"Ganas más pidiendo Mus ({w_post:.1f}%) que jugando ya ({w_cortar:.1f}%). Descarte óptimo: quedarse [{k_syms}] y tirar [{d_syms}] buscando 31 ({best_mus_discard['prob_31']:.1f}%) o Dúplex ({best_mus_discard['prob_duplex']:.1f}%)."
    else:
        action = "CORTAR"
        title = f"Ganas más cortando (+{(-diff):.1f}%) que dando mus"
        pos_txt = "Siendo Postre sabes que los 3 anteriores van flojos" if user_pos == 4 else f"Siendo {POSITION_NAMES[user_pos]} tu ventaja se diluye si permites descartes rivales"
        reason = f"Ganas más jugando ya ({w_cortar:.1f}%) que dando mus (bajarías a {w_post:.1f}% tirando [{d_syms}]). {pos_txt}."
        
    return {
        "action": action,
        "action_text": "🛑 CORTAR MUS" if action == "CORTAR" else "🟢 PEDIR MUS",
        "title": title,
        "reason": reason,
        "w_cortar": round(w_cortar, 1),
        "w_post": round(w_post, 1),
        "diff_ev": round(diff, 1),
        "best_discard": best_mus_discard,
        "all_discards": valid_mus_discards
    }
