/**
 * Módulo de Descarte y Asesor de Mus para PWA (8 Reyes y 8 Ases).
 * Cálculo 100% analítico exacto de probabilidades Post-Mus.
 */

(function() {
  const DECK_COUNTS = { 8: 8, 7: 4, 6: 4, 5: 4, 4: 4, 3: 4, 2: 4, 1: 8 };
  const RANKS_DESC = [8, 7, 6, 5, 4, 3, 2, 1];

  function comb(n, k) {
    if (k < 0 || k > n) return 0;
    if (k === 0 || k === n) return 1;
    let c = 1;
    for (let i = 1; i <= k; i++) {
      c = (c * (n - (k - i))) / i;
    }
    return c;
  }

  function getRemainingCounts(heldRanks) {
    const rem = { ...DECK_COUNTS };
    for (const r of heldRanks) {
      rem[r]--;
    }
    return rem;
  }

  function getCompositeWinScore(ranks, userPos = 1) {
    const key = [...ranks].sort((a, b) => b - a).join("");
    const ev = new window.MusEvaluator.HandEvaluation(ranks);

    if (window.MUS_EXACT_DATA && window.MUS_EXACT_DATA[key]) {
      const d = window.MUS_EXACT_DATA[key][String(userPos)];
      if (d) {
        return (d.g * 0.30) + (d.c * 0.10) + (d.p * 0.35) + (d.jp * 0.25);
      }
    }

    const gScore = (ev.grandeScore[0] / 8.0) * 100.0;
    const cScore = ((9 - ev.chicaScore[0]) / 8.0) * 100.0;
    let pScore = 20.0;
    if (ev.paresTier === window.MusEvaluator.PARES_TIER_DUPLEX) pScore = 90.0 + (ev.paresSub[0] / 8.0) * 10.0;
    else if (ev.paresTier === window.MusEvaluator.PARES_TIER_MEDIAS) pScore = 65.0 + (ev.paresSub[0] / 8.0) * 15.0;
    else if (ev.paresTier === window.MusEvaluator.PARES_TIER_PAR) pScore = 40.0 + (ev.paresSub[0] / 8.0) * 15.0;

    let jScore = (ev.totalPoints / 30.0) * 45.0;
    if (ev.hasJuego) {
      if (ev.totalPoints === 31) jScore = 100.0;
      else if (ev.totalPoints === 32) jScore = 88.0;
      else if (ev.totalPoints === 40) jScore = 82.0;
      else jScore = 65.0 + ((ev.totalPoints - 33) / 5.0) * 15.0;
    }

    const posMod = { 1: 1.05, 2: 0.98, 3: 1.02, 4: 0.95 }[userPos] || 1.0;
    return Math.min(99.9, Math.max(5.0, ((gScore * 0.30) + (cScore * 0.10) + (pScore * 0.35) + (jScore * 0.25)) * posMod));
  }

  function evaluateDiscardOption(heldRanks, keepIndices, userPos = 1) {
    const keepRanks = keepIndices.map(i => heldRanks[i]).sort((a, b) => b - a);
    const discardRanks = heldRanks.filter((_, i) => !keepIndices.includes(i));
    const numToDraw = discardRanks.length;
    const remCounts = getRemainingCounts(heldRanks);

    if (numToDraw === 0) {
      const ev = new window.MusEvaluator.HandEvaluation(keepRanks);
      const expectedValue = getCompositeWinScore(keepRanks, userPos);

      return {
        keepRanks,
        discardRanks,
        keepIndices,
        numDraw: 0,
        totalWays: 1,
        prob31: ev.hasJuego && ev.totalPoints === 31 ? 100.0 : 0.0,
        probJuego: ev.hasJuego ? 100.0 : 0.0,
        probDuplex: ev.paresTier === window.MusEvaluator.PARES_TIER_DUPLEX ? 100.0 : 0.0,
        probMedias: ev.paresTier === window.MusEvaluator.PARES_TIER_MEDIAS ? 100.0 : 0.0,
        probParesPlus: ev.hasPares ? 100.0 : 0.0,
        probPuntoHigh: !ev.hasJuego && ev.totalPoints >= 29 ? 100.0 : 0.0,
        expectedValue
      };
    }

    const totalWays = comb(36, numToDraw);
    let count31 = 0, countJuego = 0, countDuplex = 0, countMedias = 0, countParesPlus = 0, countPuntoHigh = 0;
    let totalWinScore = 0;

    function generateDraws(currRankIdx, needed, currentDraw, currentWays) {
      if (needed === 0) {
        const finalRanks = [...keepRanks, ...currentDraw].sort((a, b) => b - a);
        const ev = new window.MusEvaluator.HandEvaluation(finalRanks);

        if (ev.hasJuego && ev.totalPoints === 31) count31 += currentWays;
        if (ev.hasJuego) countJuego += currentWays;
        if (ev.paresTier === window.MusEvaluator.PARES_TIER_DUPLEX) countDuplex += currentWays;
        if (ev.paresTier === window.MusEvaluator.PARES_TIER_MEDIAS) countMedias += currentWays;
        if (ev.hasPares) countParesPlus += currentWays;
        if (!ev.hasJuego && ev.totalPoints >= 29) countPuntoHigh += currentWays;

        totalWinScore += getCompositeWinScore(finalRanks, userPos) * currentWays;
        return;
      }

      if (currRankIdx >= RANKS_DESC.length) return;

      const r = RANKS_DESC[currRankIdx];
      const maxFromThis = Math.min(needed, remCounts[r]);

      for (let take = 0; take <= maxFromThis; take++) {
        if (take === 0) {
          generateDraws(currRankIdx + 1, needed, currentDraw, currentWays);
        } else {
          const ways = comb(remCounts[r], take);
          const added = Array(take).fill(r);
          generateDraws(currRankIdx + 1, needed - take, [...currentDraw, ...added], currentWays * ways);
        }
      }
    }

    generateDraws(0, numToDraw, [], 1);

    const prob31 = (count31 / totalWays) * 100;
    const probJuego = (countJuego / totalWays) * 100;
    const probDuplex = (countDuplex / totalWays) * 100;
    const probMedias = (countMedias / totalWays) * 100;
    const probParesPlus = (countParesPlus / totalWays) * 100;
    const probPuntoHigh = (countPuntoHigh / totalWays) * 100;
    const expectedValue = totalWinScore / totalWays;

    return {
      keepRanks,
      discardRanks,
      keepIndices,
      numDraw: numToDraw,
      totalWays,
      prob31,
      probJuego,
      probDuplex,
      probMedias,
      probParesPlus,
      probPuntoHigh,
      expectedValue
    };
  }

  function analyzeAllDiscards(heldRanks, userPos = 1) {
    const sortedHeld = [...heldRanks].sort((a, b) => b - a);
    const options = [];

    // Combinaciones de 0 a 4 cartas a conservar
    function getSubsets(arr) {
      return arr.reduce((subsets, value) => subsets.concat(subsets.map(set => [value, ...set])), [[]]);
    }

    const allSubsets = getSubsets([0, 1, 2, 3]);
    for (const subset of allSubsets) {
      options.push(evaluateDiscardOption(sortedHeld, subset, userPos));
    }

    // Filtrar opciones duplicadas
    const unique = [];
    const seen = new Set();
    for (const opt of options) {
      const key = opt.keepRanks.join(",");
      if (!seen.has(key)) {
        seen.add(key);
        unique.push(opt);
      }
    }

    unique.sort((a, b) => b.expectedValue - a.expectedValue);
    return unique;
  }

  function adviseMusDecision(heldRanks, userPos = 1) {
    const ev = new window.MusEvaluator.HandEvaluation(heldRanks);
    const discards = analyzeAllDiscards(heldRanks, userPos);
    const bestDiscard = discards[0];

    // 1. Probabilidad compuesta base de victoria cortando ya
    const wCortarBase = getCompositeWinScore(heldRanks, userPos);

    // Modelo Bayesiano de Inferencia con 5% de Mus Negro por rival:
    // Cuenta cuántos RIVALES han pedido mus antes que tú (P1=0, P2=1, P3=1, P4=2)
    const rivalsBefore = { 1: 0, 2: 1, 3: 1, 4: 2 }[userPos] || 0;
    const pMusNegroRival = 1.0 - Math.pow(1.0 - 0.05, rivalsBefore); // 0% en P1, 5% en P2/P3, 9.75% en P4

    const isTopHand = (ev.hasJuego && ev.totalPoints === 31) || (ev.paresTier === window.MusEvaluator.PARES_TIER_DUPLEX && ev.paresSub[0] === 8);

    let wCortar = wCortarBase;
    if (userPos === 4) {
      // En postre: 90.25% de que los rivales vayan flojos (+15%), pero 9.75% de riesgo de trampa/mus negro
      const wHonest = Math.min(99.9, wCortarBase * 1.15);
      wCortar = isTopHand ? wHonest : (wHonest * (1.0 - pMusNegroRival)) + (15.0 * pMusNegroRival);
    } else if (userPos === 2 || userPos === 3) {
      const wHonest = Math.min(99.9, wCortarBase * (userPos === 3 ? 1.08 : 1.04));
      wCortar = isTopHand ? wHonest : (wHonest * (1.0 - pMusNegroRival)) + (15.0 * pMusNegroRival);
    }
    wCortar = Math.min(99.9, Math.max(5.0, wCortar));

    // 2. Probabilidad esperada si se da Mus (obligado a descartarse de >= 1 carta)
    const validMusDiscards = discards.filter(d => d.numDraw >= 1);
    const bestMusDiscard = validMusDiscards.length > 0 ? validMusDiscards[0] : discards[0];

    const numDraw = bestMusDiscard.numDraw;
    const remCounts = getRemainingCounts(heldRanks);
    const totalWays = comb(36, numDraw);
    let totalW = 0;
    const kRanks = bestMusDiscard.keepRanks;

    function exploreDraws(currIdx, needed, currDraw, currentWays) {
      if (needed === 0) {
        const finalRanks = [...kRanks, ...currDraw].sort((a, b) => b - a);
        totalW += getCompositeWinScore(finalRanks, userPos) * currentWays;
        return;
      }
      if (currIdx >= RANKS_DESC.length) return;

      const r = RANKS_DESC[currIdx];
      const maxFromThis = Math.min(needed, remCounts[r]);

      for (let take = 0; take <= maxFromThis; take++) {
        if (take === 0) {
          exploreDraws(currIdx + 1, needed, currDraw, currentWays);
        } else {
          const ways = comb(remCounts[r], take);
          const added = Array(take).fill(r);
          exploreDraws(currIdx + 1, needed - take, [...currDraw, ...added], currentWays * ways);
        }
      }
    }

    exploreDraws(0, numDraw, [], 1);
    const wPost = totalW / totalWays;
    const diff = wPost - wCortar;

    const kSyms = bestMusDiscard.keepRanks.length > 0 
      ? bestMusDiscard.keepRanks.map(r => window.MusCards.RANK_SYMBOLS[r]).join(" ") 
      : "ninguna";
    const dSyms = bestMusDiscard.discardRanks.length > 0 
      ? bestMusDiscard.discardRanks.map(r => window.MusCards.RANK_SYMBOLS[r]).join(" ") 
      : "ninguna";

    let action = "CORTAR";
    let title = "";
    let reason = "";

    // Regla de jugadas cerradas
    if ((ev.hasJuego && ev.totalPoints === 31) || (ev.paresTier === window.MusEvaluator.PARES_TIER_DUPLEX && ev.paresSub[0] === 8)) {
      action = "CORTAR";
      title = "Jugada Ganadora Consolidada";
      reason = `Llevas jugada reina (${ev.hasJuego ? "31 al Juego" : "Dúplex de Reyes"}). Ganas más jugando ya (${wCortar.toFixed(1)}%) que dando mus (te obligaría a tirar [${dSyms}] bajando a ${wPost.toFixed(1)}%).`;
    } else if (diff > 2.0) {
      action = "PEDIR";
      title = `Mejora de +${diff.toFixed(1)}% tras el descarte`;
      reason = `Ganas más pidiendo Mus (${wPost.toFixed(1)}%) que jugando ya (${wCortar.toFixed(1)}%). Descarte óptimo: conservar [${kSyms}] y tirar [${dSyms}] buscando 31 (${bestMusDiscard.prob31.toFixed(1)}%) o Dúplex (${bestMusDiscard.probDuplex.toFixed(1)}%).`;
    } else {
      action = "CORTAR";
      title = `Ganas más cortando (+${(-diff).toFixed(1)}%) que dando mus`;
      const posTxt = userPos === 4 
        ? "Siendo Postre sabes que los 3 anteriores van flojos" 
        : `Siendo ${userPos === 1 ? "Mano" : "P" + userPos} tu ventaja se diluye si permites que los rivales se descarten`;
      reason = `Ganas más jugando ya (${wCortar.toFixed(1)}%) que dando mus (bajarías a ${wPost.toFixed(1)}% tirando [${dSyms}]). ${posTxt}.`;
    }

    return {
      action,
      actionText: action === "CORTAR" ? "🛑 CORTAR MUS" : "🟢 PEDIR MUS",
      actionClass: action === "CORTAR" ? "action-cortar" : "action-pedir",
      title,
      reason,
      wCortar: Number(wCortar.toFixed(1)),
      wPost: Number(wPost.toFixed(1)),
      diffEV: Number(diff.toFixed(1)),
      bestDiscard: bestMusDiscard,
      allDiscards: validMusDiscards
    };
  }

  window.MusDiscard = {
    evaluateDiscardOption,
    analyzeAllDiscards,
    adviseMusDecision,
    getCompositeWinScore
  };
})();
