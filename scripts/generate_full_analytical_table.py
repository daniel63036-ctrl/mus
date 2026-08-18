"""
Generador analítico exhaustivo para las 330 manos de Mus (8R / 8A).
Calcula las 330 manos completas y guarda en pwa/js/mus_data.js.
"""

import os
import sys
import time
import json
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mus.evaluator import (
    eval_grande_tuple, eval_chica_tuple, eval_pares_tuple, eval_juego_punto
)
from mus.engine import run_simulation_2v2

RANKS = [8, 7, 6, 5, 4, 3, 2, 1]
ALL_HANDS = []

for i in range(8):
    for j in range(i, 8):
        for k in range(j, 8):
            for l in range(k, 8):
                ALL_HANDS.append((RANKS[i], RANKS[j], RANKS[k], RANKS[l]))


def compute_hand_full(args):
    hand_idx, hand_ranks = args
    pos_results = {}
    
    # 500.000 simulaciones idénticas por posición con semilla determinista
    for pos in [1, 2, 3, 4]:
        _, res = run_simulation_2v2(
            list(hand_ranks),
            user_pos=pos,
            num_simulations=500_000,
            seed=123456 + (hand_ranks[0] * 1000000) + (hand_ranks[1] * 10000) + (hand_ranks[2] * 100) + hand_ranks[3]
        )
        pos_results[str(pos)] = {
            "g": round(res.grande_win_pct, 2),
            "c": round(res.chica_win_pct, 2),
            "p": round(res.pares_win_pct, 2),
            "p_pw": round(res.pares_win_when_played_pct, 2),
            "p_nl": round(res.pares_no_lance_pct, 2),
            "jp": round(res.juego_punto_win_pct, 2),
            "j_freq": round(res.juego_frequency_pct, 2),
            "pt_freq": round(res.punto_frequency_pct, 2),
            "j_win": round(res.juego_win_when_juego_pct, 2),
            "pt_win": round(res.punto_win_when_punto_pct, 2)
        }
        
    key = "".join(map(str, hand_ranks))
    return key, pos_results


if __name__ == "__main__":
    t0 = time.time()
    print(f"Iniciando cálculo analítico masivo de 330 manos con 6 núcleos (500k por posición = 660M de partidas)...")
    tasks = [(i, h) for i, h in enumerate(ALL_HANDS)]
    
    with Pool(processes=6) as pool:
        results = pool.map(compute_hand_full, tasks)
        
    exact_table = dict(results)
    
    js_content = f"// Tabla precalculada analítica para las 330 manos de Mus 8R/8A\nwindow.MUS_EXACT_DATA = {json.dumps(exact_table, separators=(',', ':'))};\n"
    
    with open("pwa/js/mus_data.js", "w", encoding="utf-8") as f:
        f.write(js_content)
        
    with open("mus/mus_data.json", "w", encoding="utf-8") as f:
        json.dump(exact_table, f, indent=2)
        
    print(f"✔ Generación analítica completada en {time.time() - t0:.2f}s.")
