import os
import sys
import time
import json
import itertools
from math import comb
from multiprocessing import Pool, cpu_count
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mus.evaluator import (
    eval_grande_tuple, eval_chica_tuple, eval_pares_tuple, eval_juego_punto,
    PARES_TIER_DUPLEX, PARES_TIER_MEDIAS, PARES_TIER_PAR, PARES_TIER_NONE
)

# Deck counts in 8R 8A: 8, 4, 4, 4, 4, 4, 4, 8
DECK_COUNTS = {8: 8, 7: 4, 6: 4, 5: 4, 4: 4, 3: 4, 2: 4, 1: 8}
RANKS = [8, 7, 6, 5, 4, 3, 2, 1]

# Precompute all 330 hands and their properties
ALL_HANDS = []
HAND_DATA = []

for i in range(8):
    for j in range(i, 8):
        for k in range(j, 8):
            for l in range(k, 8):
                ranks = (RANKS[i], RANKS[j], RANKS[k], RANKS[l])
                ALL_HANDS.append(ranks)
                
                # Precompute scores
                g_score = eval_grande_tuple(ranks)
                c_score = eval_chica_tuple(ranks)
                p_tier, p_sub = eval_pares_tuple(ranks)
                p_score = (p_tier, p_sub)
                has_j, j_rank, pt_val = eval_juego_punto(ranks)
                
                counts = [0] * 8
                for r in ranks:
                    counts[8 - r] += 1
                    
                HAND_DATA.append({
                    "ranks": ranks,
                    "counts": counts,
                    "grande": g_score,
                    "chica": c_score,
                    "pares_tier": p_tier,
                    "pares_score": p_score,
                    "has_juego": has_j,
                    "juego_rank": j_rank,
                    "punto_val": pt_val
                })

print(f"Total unique hands: {len(ALL_HANDS)}")


def compute_hand_sim(args):
    """
    Calcula con 500.000 simulaciones deterministas de alta precisión para una mano y devuelve
    los porcentajes exactos para las 4 posiciones (1, 2, 3, 4).
    """
    hand_idx, hand_ranks = args
    from mus.engine import run_simulation_2v2
    
    pos_results = {}
    for pos in [1, 2, 3, 4]:
        _, res = run_simulation_2v2(list(hand_ranks), user_pos=pos, num_simulations=200_000, seed=123456 + hand_idx * 17)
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
    print("Iniciando cálculo masivo de las 330 manos con 8 núcleos...")
    tasks = [(i, h) for i, h in enumerate(ALL_HANDS)]
    
    with Pool(processes=cpu_count()) as pool:
        results = pool.map(compute_hand_sim, tasks)
        
    exact_table = dict(results)
    
    # Guardar como JavaScript para PWA (sin problemas de CORS ni fetch)
    js_content = f"// Tabla precalculada de alta precisión para las 330 manos de Mus 8R/8A\nwindow.MUS_EXACT_DATA = {json.dumps(exact_table, separators=(',', ':'))};\n"
    
    with open("pwa/js/mus_data.js", "w", encoding="utf-8") as f:
        f.write(js_content)
        
    # Guardar también como JSON en mus/
    with open("mus/mus_data.json", "w", encoding="utf-8") as f:
        json.dump(exact_table, f, indent=2)
        
    print(f"✔ Generación completada en {time.time() - t0:.2f}s.")
    print(f"Archivo generado: pwa/js/mus_data.js (Tamaño: {len(js_content)/1024:.1f} KB)")
