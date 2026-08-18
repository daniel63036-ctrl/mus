/**
 * Definición de baraja y cartas para Mus (8 Reyes y 8 Ases).
 * 40 cartas:
 * - 8 Reyes (4 Reyes 12 + 4 Treses 3) -> Jerarquía 8, Valor 10
 * - 4 Caballos (11)                  -> Jerarquía 7, Valor 10
 * - 4 Sotas (10)                     -> Jerarquía 6, Valor 10
 * - 4 Sietes                         -> Jerarquía 5, Valor 7
 * - 4 Seises                         -> Jerarquía 4, Valor 6
 * - 4 Cincos                         -> Jerarquía 3, Valor 5
 * - 4 Cuatros                        -> Jerarquía 2, Valor 4
 * - 8 Ases (4 Ases 1 + 4 Doses 2)     -> Jerarquía 1, Valor 1
 */

const RANK_NAMES = {
  8: "Rey",
  7: "Caballo",
  6: "Sota",
  5: "Siete",
  4: "Seis",
  3: "Cinco",
  2: "Cuatro",
  1: "As"
};

const RANK_NAMES_PLURAL = {
  8: "Reyes",
  7: "Caballos",
  6: "Sotas",
  5: "Sietes",
  4: "Seises",
  3: "Cincos",
  2: "Cuatros",
  1: "Ases"
};

const RANK_SYMBOLS = {
  8: "R",
  7: "C",
  6: "S",
  5: "7",
  4: "6",
  3: "5",
  2: "4",
  1: "A"
};

const RANK_VALUES = {
  8: 10,
  7: 10,
  6: 10,
  5: 7,
  4: 6,
  3: 5,
  2: 4,
  1: 1
};

const MAX_CARDS_PER_RANK = {
  8: 8, // 4 Reyes + 4 Treses
  7: 4,
  6: 4,
  5: 4,
  4: 4,
  3: 4,
  2: 4,
  1: 8  // 4 Ases + 4 Doses
};

const SUITS = ["Oros", "Copas", "Espadas", "Bastos"];
const SUIT_ICONS = {
  "Oros": "🟡",
  "Copas": "🍷",
  "Espadas": "⚔️",
  "Bastos": "🪵"
};

function createDeck() {
  const deck = [];
  let id = 0;

  // Especificación de cartas por palo
  const specs = [
    { num: 1, rank: 1, val: 1, sym: "A", name: "As" },
    { num: 2, rank: 1, val: 1, sym: "A", name: "Dos (As)" },
    { num: 3, rank: 8, val: 10, sym: "R", name: "Tres (Rey)" },
    { num: 4, rank: 2, val: 4, sym: "4", name: "Cuatro" },
    { num: 5, rank: 3, val: 5, sym: "5", name: "Cinco" },
    { num: 6, rank: 4, val: 6, sym: "6", name: "Seis" },
    { num: 7, rank: 5, val: 7, sym: "7", name: "Siete" },
    { num: 10, rank: 6, val: 10, sym: "S", name: "Sota" },
    { num: 11, rank: 7, val: 10, sym: "C", name: "Caballo" },
    { num: 12, rank: 8, val: 10, sym: "R", name: "Rey" }
  ];

  for (const suit of SUITS) {
    for (const s of specs) {
      deck.push({
        id: id++,
        num: s.num,
        suit: suit,
        suitIcon: SUIT_ICONS[suit],
        rank: s.rank,
        value: s.val,
        symbol: s.sym,
        name: s.name
      });
    }
  }

  return deck;
}

window.MusCards = {
  RANK_NAMES,
  RANK_NAMES_PLURAL,
  RANK_SYMBOLS,
  RANK_VALUES,
  MAX_CARDS_PER_RANK,
  SUITS,
  SUIT_ICONS,
  createDeck
};
