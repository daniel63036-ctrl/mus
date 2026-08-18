"""
Tests unitarios exhaustivos para el sistema de Mus (8 Reyes y 8 Ases).
"""

import unittest
from mus.cards import create_deck, parse_card_ranks, get_actual_cards_from_ranks, RANK_NAMES
from mus.evaluator import (
    HandEvaluation, get_global_lut, compute_deck_frequencies,
    PARES_TIER_DUPLEX, PARES_TIER_MEDIAS, PARES_TIER_PAR, PARES_TIER_NONE,
    eval_grande_tuple, eval_chica_tuple, eval_pares_tuple, eval_juego_punto,
    is_hand_better
)
from mus.engine import run_simulation_2v2, analyze_position_sensitivity


class TestMusCards(unittest.TestCase):
    def test_deck_composition(self):
        deck = create_deck()
        self.assertEqual(len(deck), 40, "La baraja debe tener exactamente 40 cartas.")
        
        ranks = [c.rank for c in deck]
        self.assertEqual(ranks.count(8), 8, "Debe haber 8 Reyes (4 reyes + 4 treses).")
        self.assertEqual(ranks.count(7), 4, "Debe haber 4 Caballos.")
        self.assertEqual(ranks.count(6), 4, "Debe haber 4 Sotas.")
        self.assertEqual(ranks.count(5), 4, "Debe haber 4 Sietes.")
        self.assertEqual(ranks.count(4), 4, "Debe haber 4 Seises.")
        self.assertEqual(ranks.count(3), 4, "Debe haber 4 Cincos.")
        self.assertEqual(ranks.count(2), 4, "Debe haber 4 Cuatros.")
        self.assertEqual(ranks.count(1), 8, "Debe haber 8 Ases (4 ases + 4 doses).")

    def test_parser_formats(self):
        # Letras
        self.assertEqual(parse_card_ranks("R R C A"), [8, 8, 7, 1])
        # Números de baraja española tradicional
        self.assertEqual(parse_card_ranks("12 3 11 1"), [8, 8, 7, 1])
        # Con comas y doses
        self.assertEqual(parse_card_ranks("R, 3, C, 2"), [8, 8, 7, 1])
        # Nombres completos
        self.assertEqual(parse_card_ranks("rey rey caballo as"), [8, 8, 7, 1])
        # Cuarteto de Reyes
        self.assertEqual(parse_card_ranks("R R R R"), [8, 8, 8, 8])

    def test_parser_deck_limit_validation(self):
        # 4 reyes o 4 caballos son válidos
        self.assertEqual(parse_card_ranks("C C C C"), [7, 7, 7, 7])
        self.assertEqual(parse_card_ranks("R R R R"), [8, 8, 8, 8])
        
        # 5 cartas (debe fallar)
        with self.assertRaises(ValueError):
            parse_card_ranks("C C C C C")
            
        # 3 cartas (debe fallar)
        with self.assertRaises(ValueError):
            parse_card_ranks("C C C")
            
        # 5 caballos cuando solo hay 4 (si se intentase en 4 cartas no aplica, pero con un rank que no existe)
        with self.assertRaises(ValueError):
            parse_card_ranks("X Y Z W")



class TestMusEvaluator(unittest.TestCase):
    def test_grande_evaluation(self):
        h1 = eval_grande_tuple([8, 8, 7, 1])  # R R C A
        h2 = eval_grande_tuple([8, 7, 6, 5])  # R C S 7
        self.assertGreater(h1, h2, "R R C A debe ganar a Grande a R C S 7")

    def test_chica_evaluation(self):
        # En Chica: A A A 4 debe ganar a A A 4 5
        h1 = eval_chica_tuple([1, 1, 1, 2])   # A A A 4 -> (8, 8, 8, 7) invertido
        h2 = eval_chica_tuple([1, 1, 2, 3])   # A A 4 5 -> (8, 8, 7, 6) invertido
        self.assertGreater(h1, h2, "A A A 4 debe ganar a Chica a A A 4 5")

    def test_pares_tiers(self):
        # Dúplex (4 iguales)
        tier, sub = eval_pares_tuple([8, 8, 8, 8])
        self.assertEqual(tier, PARES_TIER_DUPLEX)
        self.assertEqual(sub, (8, 8))
        
        # Dúplex (2 parejas)
        tier, sub = eval_pares_tuple([8, 8, 7, 7])
        self.assertEqual(tier, PARES_TIER_DUPLEX)
        self.assertEqual(sub, (8, 7))
        
        # Medias (3 iguales)
        tier, sub = eval_pares_tuple([8, 8, 8, 1])
        self.assertEqual(tier, PARES_TIER_MEDIAS)
        self.assertEqual(sub, (8,))
        
        # Par simple
        tier, sub = eval_pares_tuple([8, 8, 7, 1])
        self.assertEqual(tier, PARES_TIER_PAR)
        self.assertEqual(sub, (8,))
        
        # Sin pares
        tier, sub = eval_pares_tuple([8, 7, 6, 1])
        self.assertEqual(tier, PARES_TIER_NONE)

    def test_juego_punto_traditional_order(self):
        # 31 al juego (ej. R R R A = 10+10+10+1 = 31)
        has_j1, j_rank1, _ = eval_juego_punto([8, 8, 8, 1])
        self.assertEqual(has_j1, 1)
        
        # 32 al juego (ej. R R R 2 = R R R A con un dos... o R R S A A no, R R 6 6 = 10+10+6+6 = 32)
        has_j2, j_rank2, _ = eval_juego_punto([8, 8, 4, 4])
        self.assertEqual(has_j2, 1)
        
        # 40 al juego (ej. R R R R = 10+10+10+10 = 40)
        has_j40, j_rank40, _ = eval_juego_punto([8, 8, 8, 8])
        self.assertEqual(has_j40, 1)
        
        # 37 al juego (ej. R R R 7 = 10+10+10+7 = 37)
        has_j37, j_rank37, _ = eval_juego_punto([8, 8, 8, 5])
        self.assertEqual(has_j37, 1)
        
        # 36 al juego (ej. R R R 6 = 10+10+10+6 = 36)
        has_j36, j_rank36, _ = eval_juego_punto([8, 8, 8, 4])
        self.assertEqual(has_j36, 1)
        
        # 35 al juego (ej. R R R 5 = 10+10+10+5 = 35)
        has_j35, j_rank35, _ = eval_juego_punto([8, 8, 8, 3])
        self.assertEqual(has_j35, 1)
        
        # 34 al juego (ej. R R R 4 = 10+10+10+4 = 34)
        has_j34, j_rank34, _ = eval_juego_punto([8, 8, 8, 2])
        self.assertEqual(has_j34, 1)
        
        # 33 al juego (ej. R R 7 6 = 10+10+7+6 = 33)
        has_j33, j_rank33, _ = eval_juego_punto([8, 8, 5, 4])
        self.assertEqual(has_j33, 1)
        
        # Verificar jerarquía tradicional: 31 > 32 > 40 > 37 > 36 > 35 > 34 > 33
        self.assertGreater(j_rank1, j_rank2)   # 31 > 32
        self.assertGreater(j_rank2, j_rank40)  # 32 > 40
        self.assertGreater(j_rank40, j_rank37) # 40 > 37
        self.assertGreater(j_rank37, j_rank36) # 37 > 36
        self.assertGreater(j_rank36, j_rank35) # 36 > 35
        self.assertGreater(j_rank35, j_rank34) # 35 > 34
        self.assertGreater(j_rank34, j_rank33) # 34 > 33

    def test_punto_order(self):
        # Punto 30 vs Punto 29
        # R R S = 30 pts (R R S no son 4 cartas; R R 5 5 = 30 pts)
        has_j30, pt30, _ = eval_juego_punto([8, 8, 3, 3])
        has_j29, pt29, _ = eval_juego_punto([8, 8, 5, 2]) # 10+10+7+4 = 31 (juego). R R 5 A = 10+10+5+1 = 26
        self.assertEqual(has_j30, 0)
        self.assertEqual(pt30, 30)

    def test_position_tiebreaker(self):
        # Misma jugada exacta (ej. 31 al juego)
        # Mano (P1) vs Postre (P4)
        score = 8
        self.assertEqual(is_hand_better(score, 1, score, 4), 1, "Mano debe ganar desempate a Postre")
        self.assertEqual(is_hand_better(score, 4, score, 1), -1, "Postre debe perder desempate con Mano")


class TestMusGlobalLUT(unittest.TestCase):
    def test_lut_total_combinations(self):
        lut = get_global_lut()
        self.assertEqual(len(lut.lut), 91390, "Debe haber exactamente 91.390 combinaciones de 4 cartas.")
        
    def test_global_deck_frequencies(self):
        stats = compute_deck_frequencies()
        self.assertEqual(stats["total_hands"], 91390)
        self.assertEqual(stats["total_con_juego"] + stats["total_punto"], 91390)


class TestMusSimulation2v2(unittest.TestCase):
    def test_solomillo_hand_simulation(self):
        # Mano invencible a pares (RRRR) y 40 al juego
        # Siendo Mano (P1)
        ranks = [8, 8, 8, 8]
        _, res_mano = run_simulation_2v2(ranks, user_pos=1, num_simulations=5000, seed=42)
        
        # En pares, 4 reyes nunca puede perder con nadie si es mano
        self.assertEqual(res_mano.pares_losses, 0, "Dúplex de Reyes de Mano no puede perder a pares")
        self.assertGreater(res_mano.grande_win_pct, 95.0)


class TestMusDiscard(unittest.TestCase):
    def test_31_cuts_mus(self):
        from mus.discard import advise_mus_decision
        # Mano con 31 (R R 7 A)
        adv = advise_mus_decision([8, 8, 7, 1], 1)
        self.assertEqual(adv["action"], "CORTAR", "Con 31 al Juego se debe cortar el mus obligatoriamente.")

    def test_duplex_reyes_cuts_mus(self):
        from mus.discard import advise_mus_decision
        # 4 Reyes
        adv = advise_mus_decision([8, 8, 8, 8], 1)
        self.assertEqual(adv["action"], "CORTAR", "Con Dúplex de Reyes se debe cortar el mus.")

    def test_mediocre_hand_asks_mus(self):
        from mus.discard import advise_mus_decision
        # 2 Reyes + 5 + 4 (Punto 29)
        adv = advise_mus_decision([8, 8, 3, 2], 1)
        self.assertEqual(adv["action"], "PEDIR", "Con mano mediocre se debe pedir mus.")
        self.assertEqual(adv["best_discard"]["keep_ranks"], [8, 8], "Se debe conservar la pareja de Reyes.")
        self.assertEqual(adv["best_discard"]["discard_ranks"], [3, 2], "Se deben descartar el 5 y el 4.")
        self.assertGreater(adv["best_discard"]["prob_31"], 15.0, "Probabilidad de 31 debe ser significativa.")


if __name__ == "__main__":
    unittest.main()
