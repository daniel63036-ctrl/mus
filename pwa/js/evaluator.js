/**
 * Evaluador de jugadas de Mus y precomputación Look-Up Table (LUT) en JavaScript.
 */

const JUEGO_RANK_MAP = {
  31: 8,
  32: 7,
  40: 6,
  37: 5,
  36: 4,
  35: 3,
  34: 2,
  33: 1
};

const PARES_TIER_NONE = 0;
const PARES_TIER_PAR = 1;
const PARES_TIER_MEDIAS = 2;
const PARES_TIER_DUPLEX = 3;

const PARES_NAMES = {
  0: "Sin Pares",
  1: "Pares",
  2: "Medias",
  3: "Dúplex"
};

function evalGrandeTuple(ranks) {
  const s = [...ranks].sort((a, b) => b - a);
  return (s[0] << 12) | (s[1] << 8) | (s[2] << 4) | s[3];
}

function evalChicaTuple(ranks) {
  const s = [...ranks].sort((a, b) => a - b);
  return ((9 - s[0]) << 12) | ((9 - s[1]) << 8) | ((9 - s[2]) << 4) | (9 - s[3]);
}

function evalParesTuple(ranks) {
  const counts = {};
  for (const r of ranks) {
    counts[r] = (counts[r] || 0) + 1;
  }
  
  const freqItems = Object.entries(counts)
    .map(([r, count]) => ({ rank: Number(r), count }))
    .sort((a, b) => b.count - a.count || b.rank - a.rank);

  if (freqItems[0].count === 4) {
    const r = freqItems[0].rank;
    return {
      tier: PARES_TIER_DUPLEX,
      score: (3 << 8) | (r << 4) | r,
      sub: [r, r]
    };
  } else if (freqItems[0].count === 3) {
    const r = freqItems[0].rank;
    return {
      tier: PARES_TIER_MEDIAS,
      score: (2 << 8) | (r << 4),
      sub: [r]
    };
  } else if (freqItems[0].count === 2) {
    if (freqItems[1] && freqItems[1].count === 2) {
      const r1 = Math.max(freqItems[0].rank, freqItems[1].rank);
      const r2 = Math.min(freqItems[0].rank, freqItems[1].rank);
      return {
        tier: PARES_TIER_DUPLEX,
        score: (3 << 8) | (r1 << 4) | r2,
        sub: [r1, r2]
      };
    } else {
      const r = freqItems[0].rank;
      return {
        tier: PARES_TIER_PAR,
        score: (1 << 8) | (r << 4),
        sub: [r]
      };
    }
  } else {
    return {
      tier: PARES_TIER_NONE,
      score: 0,
      sub: []
    };
  }
}

function evalJuegoPunto(ranks) {
  const totalPts = ranks.reduce((sum, r) => sum + window.MusCards.RANK_VALUES[r], 0);
  if (totalPts >= 31) {
    const jRank = JUEGO_RANK_MAP[totalPts] || 0;
    return {
      hasJuego: 1,
      juegoRank: jRank,
      puntoVal: 0,
      totalPts: totalPts
    };
  } else {
    return {
      hasJuego: 0,
      juegoRank: 0,
      puntoVal: totalPts,
      totalPts: totalPts
    };
  }
}

class HandEvaluation {
  constructor(ranks) {
    this.ranks = [...ranks].sort((a, b) => b - a);
    this.grandeScore = evalGrandeTuple(this.ranks);
    this.chicaScore = evalChicaTuple(this.ranks);
    
    const p = evalParesTuple(this.ranks);
    this.paresTier = p.tier;
    this.paresScore = p.score;
    this.paresSub = p.sub;
    
    const j = evalJuegoPunto(this.ranks);
    this.hasJuego = j.hasJuego;
    this.juegoRank = j.juegoRank;
    this.puntoVal = j.puntoVal;
    this.totalPoints = j.totalPts;
  }

  get hasPares() {
    return this.paresTier > 0;
  }

  paresDesc() {
    const syms = window.MusCards.RANK_SYMBOLS;
    if (this.paresTier === PARES_TIER_DUPLEX) {
      const [r1, r2] = this.paresSub;
      if (r1 === r2) return `Dúplex de ${syms[r1]} (Cuarteto)`;
      return `Dúplex de ${syms[r1]} y ${syms[r2]}`;
    } else if (this.paresTier === PARES_TIER_MEDIAS) {
      return `Medias de ${syms[this.paresSub[0]]}`;
    } else if (this.paresTier === PARES_TIER_PAR) {
      return `Pareja de ${syms[this.paresSub[0]]}`;
    }
    return "No lleva pares";
  }

  juegoDesc() {
    if (this.hasJuego) {
      return `Juego de ${this.totalPoints}`;
    }
    return `Punto de ${this.totalPoints}`;
  }
}

// Generación rápida de Look-Up Table (91.390 combinaciones)
class FastLUT {
  constructor() {
    this.deck = window.MusCards.createDeck();
    this.cardRanks = this.deck.map(c => c.rank);
    this.cardValues = this.deck.map(c => c.value);
    this.lut = new Map();

    const n = 40;
    for (let i = 0; i < n - 3; i++) {
      for (let j = i + 1; j < n - 2; j++) {
        for (let k = j + 1; k < n - 1; k++) {
          for (let l = k + 1; l < n; l++) {
            const ranks = [
              this.cardRanks[i],
              this.cardRanks[j],
              this.cardRanks[k],
              this.cardRanks[l]
            ];

            const gScore = evalGrandeTuple(ranks);
            const cScore = evalChicaTuple(ranks);
            const p = evalParesTuple(ranks);
            const jp = evalJuegoPunto(ranks);

            // Key como entero compactado (4 bytes)
            const key = (i << 18) | (j << 12) | (k << 6) | l;

            this.lut.set(key, {
              grande: gScore,
              chica: cScore,
              paresTier: p.tier,
              paresScore: p.score,
              hasJuego: jp.hasJuego,
              juegoRank: jp.juegoRank,
              puntoVal: jp.puntoVal,
              totalPts: jp.totalPts
            });
          }
        }
      }
    }
  }

  getComboData(c0, c1, c2, c3) {
    const s = [c0, c1, c2, c3].sort((a, b) => a - b);
    const key = (s[0] << 18) | (s[1] << 12) | (s[2] << 6) | s[3];
    return this.lut.get(key);
  }
}

let _globalLUT = null;
function getGlobalLUT() {
  if (!_globalLUT) {
    _globalLUT = new FastLUT();
  }
  return _globalLUT;
}

window.MusEvaluator = {
  JUEGO_RANK_MAP,
  PARES_TIER_NONE,
  PARES_TIER_PAR,
  PARES_TIER_MEDIAS,
  PARES_TIER_DUPLEX,
  PARES_NAMES,
  HandEvaluation,
  getGlobalLUT
};
