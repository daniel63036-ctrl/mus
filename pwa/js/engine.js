/**
 * Motor de simulación 2 vs 2 en JavaScript de alta velocidad para Mus (8 Reyes y 8 Ases).
 */

class Simulation2v2Result {
  constructor(numSimulations, userPos, partnerPos, rivalPositions) {
    this.numSims = numSimulations;
    this.userPos = userPos;
    this.partnerPos = partnerPos;
    this.rivalPositions = rivalPositions;

    this.grandeWins = 0;
    this.grandeLosses = 0;

    this.chicaWins = 0;
    this.chicaLosses = 0;

    this.paresWins = 0;
    this.paresLosses = 0;
    this.paresNoLance = 0;

    this.juegoLanceCount = 0;
    this.juegoLanceWins = 0;
    this.juegoLanceLosses = 0;

    this.puntoLanceCount = 0;
    this.puntoLanceWins = 0;
    this.puntoLanceLosses = 0;

    this.juegoPuntoTotalWins = 0;
    this.juegoPuntoTotalLosses = 0;
  }

  get grandeWinPct() { return (this.grandeWins / this.numSims) * 100; }
  get chicaWinPct() { return (this.chicaWins / this.numSims) * 100; }
  get paresWinPct() { return (this.paresWins / this.numSims) * 100; }
  get paresNoLancePct() { return (this.paresNoLance / this.numSims) * 100; }
  get paresWinWhenPlayedPct() {
    const played = this.paresWins + this.paresLosses;
    return played > 0 ? (this.paresWins / played) * 100 : 0;
  }
  get juegoPuntoWinPct() { return (this.juegoPuntoTotalWins / this.numSims) * 100; }
  get juegoFrequencyPct() { return (this.juegoLanceCount / this.numSims) * 100; }
  get puntoFrequencyPct() { return (this.puntoLanceCount / this.numSims) * 100; }
  get juegoWinWhenJuegoPct() {
    return this.juegoLanceCount > 0 ? (this.juegoLanceWins / this.juegoLanceCount) * 100 : 0;
  }
  get puntoWinWhenPuntoPct() {
    return this.puntoLanceCount > 0 ? (this.puntoLanceWins / this.puntoLanceCount) * 100 : 0;
  }
}

// Generador pseudoaleatorio determinista (Mulberry32) para reproducibilidad exacta
function createPRNG(seed) {
  let s = (seed >>> 0) || 123456789;
  return function() {
    s = (s + 0x6D2B79F5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function runSimulation2v2(userRanks, userPos = 1, numSimulations = 100000, customSeed = null) {
  const lut = window.MusEvaluator.getGlobalLUT();
  const deck = lut.deck;

  // Semilla fija basada ÚNICAMENTE en las cartas para que las 100.000 partidas repartidas
  // sean EXACTAMENTE IDÉNTICAS en las 4 posiciones (P1, P2, P3, P4) sin sesgo aleatorio
  const seed = customSeed !== null ? customSeed : (
    (userRanks[0] * 1000000) + 
    (userRanks[1] * 10000) + 
    (userRanks[2] * 100) + 
    userRanks[3] + 98765
  );
  const rng = createPRNG(seed);

  // 1. Extraer 4 cartas reales correspondientes a los ranks
  const remDeck = [...deck];
  const userCards = [];
  for (const r of userRanks) {
    const idx = remDeck.findIndex(c => c.rank === r);
    if (idx === -1) throw new Error(`No quedan cartas de jerarquía ${r} en la baraja.`);
    userCards.push(remDeck.splice(idx, 1)[0]);
  }

  const userEval = new window.MusEvaluator.HandEvaluation(userRanks);
  const uData = lut.getComboData(userCards[0].id, userCards[1].id, userCards[2].id, userCards[3].id);

  const partnerPos = ((userPos - 1 + 2) % 4) + 1;
  const allPos = [1, 2, 3, 4];
  const rivalPositions = allPos.filter(p => p !== userPos && p !== partnerPos).sort((a, b) => a - b);

  const result = new Simulation2v2Result(numSimulations, userPos, partnerPos, rivalPositions);

  const remIds = new Int32Array(remDeck.map(c => c.id));
  const nRem = remIds.length; // 36
  const pool = new Int32Array(nRem);

  const uGrande = uData.grande;
  const uChica = uData.chica;
  const uParesTier = uData.paresTier;
  const uParesScore = uData.paresScore;
  const uHasJuego = uData.hasJuego;
  const uJuegoRank = uData.juegoRank;
  const uPuntoVal = uData.puntoVal;

  for (let s = 0; s < numSimulations; s++) {
    // Reset pool
    for (let p = 0; p < nRem; p++) pool[p] = remIds[p];

    // Muestreo parcial Fisher-Yates determinista de 12 cartas
    for (let i = 0; i < 12; i++) {
      const randIdx = i + Math.floor(rng() * (nRem - i));
      const tmp = pool[i];
      pool[i] = pool[randIdx];
      pool[randIdx] = tmp;
    }


    // Compañero
    const pData = lut.getComboData(pool[0], pool[1], pool[2], pool[3]);
    // Rival 1
    const r1Data = lut.getComboData(pool[4], pool[5], pool[6], pool[7]);
    // Rival 2
    const r2Data = lut.getComboData(pool[8], pool[9], pool[10], pool[11]);

    // 1. GRANDE
    let t1GScore = uGrande, t1GPos = userPos;
    if (pData.grande > uGrande) {
      t1GScore = pData.grande;
      t1GPos = partnerPos;
    } else if (pData.grande === uGrande && partnerPos < userPos) {
      t1GPos = partnerPos;
    }

    let t2GScore = r1Data.grande, t2GPos = rivalPositions[0];
    if (r2Data.grande > r1Data.grande) {
      t2GScore = r2Data.grande;
      t2GPos = rivalPositions[1];
    } else if (r2Data.grande === r1Data.grande && rivalPositions[1] < rivalPositions[0]) {
      t2GPos = rivalPositions[1];
    }

    if (t1GScore > t2GScore || (t1GScore === t2GScore && t1GPos < t2GPos)) {
      result.grandeWins++;
    } else {
      result.grandeLosses++;
    }

    // 2. CHICA
    let t1CScore = uChica, t1CPos = userPos;
    if (pData.chica > uChica) {
      t1CScore = pData.chica;
      t1CPos = partnerPos;
    } else if (pData.chica === uChica && partnerPos < userPos) {
      t1CPos = partnerPos;
    }

    let t2CScore = r1Data.chica, t2CPos = rivalPositions[0];
    if (r2Data.chica > r1Data.chica) {
      t2CScore = r2Data.chica;
      t2CPos = rivalPositions[1];
    } else if (r2Data.chica === r1Data.chica && rivalPositions[1] < rivalPositions[0]) {
      t2CPos = rivalPositions[1];
    }

    if (t1CScore > t2CScore || (t1CScore === t2CScore && t1CPos < t2CPos)) {
      result.chicaWins++;
    } else {
      result.chicaLosses++;
    }

    // 3. PARES
    const t1HasPares = (uParesTier > 0) || (pData.paresTier > 0);
    const t2HasPares = (r1Data.paresTier > 0) || (r2Data.paresTier > 0);

    if (!t1HasPares && !t2HasPares) {
      result.paresNoLance++;
    } else if (t1HasPares && !t2HasPares) {
      result.paresWins++;
    } else if (!t1HasPares && t2HasPares) {
      result.paresLosses++;
    } else {
      let t1PBest = uParesScore, t1PPos = userPos;
      if (pData.paresScore > uParesScore) {
        t1PBest = pData.paresScore;
        t1PPos = partnerPos;
      } else if (pData.paresScore === uParesScore && partnerPos < userPos) {
        t1PPos = partnerPos;
      }

      let t2PBest = r1Data.paresScore, t2PPos = rivalPositions[0];
      if (r2Data.paresScore > r1Data.paresScore) {
        t2PBest = r2Data.paresScore;
        t2PPos = rivalPositions[1];
      } else if (r2Data.paresScore === r1Data.paresScore && rivalPositions[1] < rivalPositions[0]) {
        t2PPos = rivalPositions[1];
      }

      if (t1PBest > t2PBest || (t1PBest === t2PBest && t1PPos < t2PPos)) {
        result.paresWins++;
      } else {
        result.paresLosses++;
      }
    }

    // 4. JUEGO / PUNTO
    const tableHasJuego = uHasJuego || pData.hasJuego || r1Data.hasJuego || r2Data.hasJuego;

    if (tableHasJuego) {
      result.juegoLanceCount++;
      const t1HasJ = uHasJuego || pData.hasJuego;
      const t2HasJ = r1Data.hasJuego || r2Data.hasJuego;

      if (t1HasJ && !t2HasJ) {
        result.juegoLanceWins++;
        result.juegoPuntoTotalWins++;
      } else if (!t1HasJ && t2HasJ) {
        result.juegoLanceLosses++;
        result.juegoPuntoTotalLosses++;
      } else {
        let t1JBest = 0, t1JPos = 0;
        if (uHasJuego && pData.hasJuego) {
          if (uJuegoRank > pData.juegoRank) {
            t1JBest = uJuegoRank; t1JPos = userPos;
          } else if (pData.juegoRank > uJuegoRank) {
            t1JBest = pData.juegoRank; t1JPos = partnerPos;
          } else {
            t1JBest = uJuegoRank;
            t1JPos = userPos < partnerPos ? userPos : partnerPos;
          }
        } else if (uHasJuego) {
          t1JBest = uJuegoRank; t1JPos = userPos;
        } else {
          t1JBest = pData.juegoRank; t1JPos = partnerPos;
        }

        let t2JBest = 0, t2JPos = 0;
        if (r1Data.hasJuego && r2Data.hasJuego) {
          if (r1Data.juegoRank > r2Data.juegoRank) {
            t2JBest = r1Data.juegoRank; t2JPos = rivalPositions[0];
          } else if (r2Data.juegoRank > r1Data.juegoRank) {
            t2JBest = r2Data.juegoRank; t2JPos = rivalPositions[1];
          } else {
            t2JBest = r1Data.juegoRank;
            t2JPos = rivalPositions[0] < rivalPositions[1] ? rivalPositions[0] : rivalPositions[1];
          }
        } else if (r1Data.hasJuego) {
          t2JBest = r1Data.juegoRank; t2JPos = rivalPositions[0];
        } else {
          t2JBest = r2Data.juegoRank; t2JPos = rivalPositions[1];
        }

        if (t1JBest > t2JBest || (t1JBest === t2JBest && t1JPos < t2JPos)) {
          result.juegoLanceWins++;
          result.juegoPuntoTotalWins++;
        } else {
          result.juegoLanceLosses++;
          result.juegoPuntoTotalLosses++;
        }
      }
    } else {
      // Punto
      result.puntoLanceCount++;
      let t1PtBest = uPuntoVal, t1PtPos = userPos;
      if (pData.puntoVal > uPuntoVal) {
        t1PtBest = pData.puntoVal; t1PtPos = partnerPos;
      } else if (pData.puntoVal === uPuntoVal && partnerPos < userPos) {
        t1PtPos = partnerPos;
      }

      let t2PtBest = r1Data.puntoVal, t2PtPos = rivalPositions[0];
      if (r2Data.puntoVal > r1Data.puntoVal) {
        t2PtBest = r2Data.puntoVal; t2PtPos = rivalPositions[1];
      } else if (r2Data.puntoVal === r1Data.puntoVal && rivalPositions[1] < rivalPositions[0]) {
        t2PtPos = rivalPositions[1];
      }

      if (t1PtBest > t2PtBest || (t1PtBest === t2PtBest && t1PtPos < t2PtPos)) {
        result.puntoLanceWins++;
        result.juegoPuntoTotalWins++;
      } else {
        result.puntoLanceLosses++;
        result.juegoPuntoTotalLosses++;
      }
    }
  }

  return { userEval, result };
}

function analyzePositionSensitivity(userRanks, numSimulations = 100000) {
  const map = {};
  for (const pos of [1, 2, 3, 4]) {
    const { result } = runSimulation2v2(userRanks, pos, numSimulations);
    map[pos] = result;
  }
  return map;
}

window.MusEngine = {
  runSimulation2v2,
  analyzePositionSensitivity
};
