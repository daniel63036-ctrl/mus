/**
 * Controlador de Interfaz de Usuario y Lógica Reactiva de la PWA de Mus (Zero-Scroll).
 */

document.addEventListener("DOMContentLoaded", () => {
  // Estado de la aplicación: sin cartas por defecto
  const state = {
    selectedRanks: [],      // Array de hasta 4 enteros (1..8)
    userPos: 1,            // 1 (Mano), 2 (P2), 3 (Compañero), 4 (Postre)
    activeTab: "lances"    // 'lances' | 'matrix' | 'stats'
  };

  // Referencias al DOM
  const dom = {
    cardSlots: document.querySelectorAll(".card-slot"),
    keypadBtns: document.querySelectorAll(".card-btn"),
    seatBtns: document.querySelectorAll(".seat-btn"),
    tabBtns: document.querySelectorAll(".tab-btn"),
    tabContents: document.querySelectorAll(".tab-content"),
    btnClear: document.getElementById("btnClear"),
    btnRandom: document.getElementById("btnRandom"),
    btnEditCards: document.getElementById("btnEditCards"),
    trayCount: document.getElementById("trayCount"),
    trayHint: document.getElementById("trayHint"),
    keypadPromptText: document.getElementById("keypadPromptText"),
    keypadSection: document.getElementById("keypadSection"),
    resultsSection: document.getElementById("resultsSection"),
    handBadgesRow: document.getElementById("handBadgesRow"),
    badgePares: document.getElementById("badgePares"),
    badgeJuego: document.getElementById("badgeJuego"),
    
    // Resultados de lances
    grandePct: document.getElementById("grandePct"),
    grandeBar: document.getElementById("grandeBar"),
    
    chicaPct: document.getElementById("chicaPct"),
    chicaBar: document.getElementById("chicaBar"),
    
    paresPct: document.getElementById("paresPct"),
    paresBar: document.getElementById("paresBar"),
    paresSubinfo: document.getElementById("paresSubinfo"),
    
    juegoTitle: document.getElementById("juegoTitle"),
    juegoPct: document.getElementById("juegoPct"),
    juegoBar: document.getElementById("juegoBar"),
    juegoSubinfo: document.getElementById("juegoSubinfo"),
    
    // Matriz de posiciones
    matrixTbody: document.getElementById("matrixTbody"),
    matrixNote: document.getElementById("matrixNote"),

    // Asistente de Descarte y Post-Mus
    musActionBadge: document.getElementById("musActionBadge"),
    musActionTitle: document.getElementById("musActionTitle"),
    musActionReason: document.getElementById("musActionReason"),
    optKeepCards: document.getElementById("optKeepCards"),
    optDiscardCards: document.getElementById("optDiscardCards"),
    optDrawCount: document.getElementById("optDrawCount"),
    odd31: document.getElementById("odd31"),
    oddDuplex: document.getElementById("oddDuplex"),
    oddMedias: document.getElementById("oddMedias"),
    oddJuego: document.getElementById("oddJuego"),
    evCortarVal: document.getElementById("evCortarVal"),
    evPostVal: document.getElementById("evPostVal"),
    evDiffVal: document.getElementById("evDiffVal"),
    discardsTableBody: document.getElementById("discardsTableBody"),

    // Modal de Ayuda
    btnHelp: document.getElementById("btnHelp"),
    btnCloseHelp: document.getElementById("btnCloseHelp"),
    helpModal: document.getElementById("helpModal")
  };

  // 1. Registro de Service Worker para PWA Offline
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("./sw.js").catch((err) => {
      console.log("ServiceWorker registration failed: ", err);
    });
  }

  // Vibración táctil sutil
  function triggerHaptic(type = "light") {
    if ("vibrate" in navigator) {
      if (type === "light") navigator.vibrate(12);
      else if (type === "medium") navigator.vibrate(22);
    }
  }

  // 2. Manejo de Selección de Cartas
  function addCard(rank) {
    if (state.selectedRanks.length >= 4) return;
    
    // Validar límite de cartas en la baraja (8 Reyes, 8 Ases, 4 de las demás)
    const count = state.selectedRanks.filter(r => r === rank).length;
    const maxAvail = window.MusCards.MAX_CARDS_PER_RANK[rank];
    if (count >= maxAvail) return;

    state.selectedRanks.push(rank);
    state.selectedRanks.sort((a, b) => b - a);
    triggerHaptic("light");
    updateUI();
  }

  function removeCardAtIndex(index) {
    if (index >= 0 && index < state.selectedRanks.length) {
      state.selectedRanks.splice(index, 1);
      triggerHaptic("medium");
      updateUI();
    }
  }

  function clearHand() {
    state.selectedRanks = [];
    triggerHaptic("medium");
    updateUI();
  }

  function dealRandomHand() {
    const deck = window.MusCards.createDeck();
    const chosen = [];
    const pool = [...deck];
    for (let i = 0; i < 4; i++) {
      const idx = Math.floor(Math.random() * pool.length);
      chosen.push(pool.splice(idx, 1)[0].rank);
    }
    state.selectedRanks = chosen.sort((a, b) => b - a);
    triggerHaptic("medium");
    updateUI();
  }

  // 3. Manejo de Posición en Mesa
  function setPosition(pos) {
    state.userPos = pos;
    dom.seatBtns.forEach(btn => {
      const p = Number(btn.dataset.pos);
      if (p === pos) btn.classList.add("active");
      else btn.classList.remove("active");
    });
    triggerHaptic("light");
    if (state.selectedRanks.length === 4) {
      calculateProbabilities();
    }
  }

  // 4. Actualización Visual de Bandeja, Teclado y Resultados
  function updateUI() {
    const ranks = state.selectedRanks;
    const len = ranks.length;

    // Actualizar slots de cartas
    dom.cardSlots.forEach((slot, idx) => {
      if (idx < len) {
        const r = ranks[idx];
        const sym = window.MusCards.RANK_SYMBOLS[r];
        const val = window.MusCards.RANK_VALUES[r];
        
        let symClass = "rank-num";
        if (r === 8) symClass = "rank-8";
        else if (r === 7) symClass = "rank-7";
        else if (r === 6) symClass = "rank-6";
        else if (r === 1) symClass = "rank-1";

        slot.className = "card-slot filled";
        slot.innerHTML = `
          <div class="card-remove-badge">&times;</div>
          <div class="card-rank-sym ${symClass}">${sym}</div>
          <div class="card-val-pts">${val} pts</div>
        `;
      } else {
        slot.className = "card-slot";
        slot.innerHTML = `<span style="opacity:0.3;">+</span>`;
      }
    });

    if (dom.trayCount) dom.trayCount.textContent = `${len}/4`;

    // Actualizar contadores del teclado y deshabilitar si no quedan
    const counts = {};
    for (const r of ranks) counts[r] = (counts[r] || 0) + 1;

    dom.keypadBtns.forEach(btn => {
      const r = Number(btn.dataset.rank);
      const used = counts[r] || 0;
      const max = window.MusCards.MAX_CARDS_PER_RANK[r];
      const left = max - used;

      const badge = btn.querySelector(".card-btn-badge");
      if (badge) badge.textContent = `${left} disp.`;

      if (left <= 0 || len >= 4) {
        btn.classList.add("disabled");
      } else {
        btn.classList.remove("disabled");
      }
    });

    // Actualizar texto del prompt del teclado
    if (dom.keypadPromptText) {
      if (len === 0) dom.keypadPromptText.textContent = "Toca 4 cartas para tu mano";
      else if (len < 4) dom.keypadPromptText.textContent = `Faltan ${4 - len} carta(s) por elegir`;
    }

    // CONTROL DE VISIBILIDAD:
    // Si hay 4 cartas -> Ocultar teclado y mostrar resultados directamente
    // Si hay menos de 4 cartas -> Mostrar teclado y ocultar resultados
    if (len === 4) {
      if (dom.keypadSection) dom.keypadSection.style.display = "none";
      if (dom.resultsSection) dom.resultsSection.style.display = "flex";
      if (dom.handBadgesRow) dom.handBadgesRow.style.display = "flex";
      if (dom.trayHint) dom.trayHint.textContent = "Toca una carta para cambiarla";

      const userEval = new window.MusEvaluator.HandEvaluation(ranks);
      if (dom.badgePares) dom.badgePares.textContent = userEval.paresDesc();
      if (dom.badgeJuego) dom.badgeJuego.textContent = userEval.juegoDesc();
      
      calculateProbabilities();
    } else {
      if (dom.keypadSection) dom.keypadSection.style.display = "flex";
      if (dom.resultsSection) dom.resultsSection.style.display = "none";
      if (dom.handBadgesRow) dom.handBadgesRow.style.display = "none";
      if (dom.trayHint) dom.trayHint.textContent = "Selecciona cartas abajo";
    }
  }

  // 5. Cálculo y Renderizado de Probabilidades Unificado (Lookup en Tabla Precalculada)
  function calculateProbabilities() {
    if (state.selectedRanks.length !== 4) return;

    const ranks = state.selectedRanks;
    const pos = state.userPos;
    const key = ranks.join("");

    let posMap = null;
    // 1. Si existe en la tabla precalculada (las 330 manos), lookup instantáneo en 0.001 ms
    if (window.MUS_EXACT_DATA && window.MUS_EXACT_DATA[key]) {
      const d = window.MUS_EXACT_DATA[key];
      posMap = {};
      for (let p = 1; p <= 4; p++) {
        const pd = d[String(p)];
        posMap[p] = {
          grandeWinPct: pd.g,
          chicaWinPct: pd.c,
          paresWinPct: pd.p,
          paresWinWhenPlayedPct: pd.p_pw,
          paresNoLancePct: pd.p_nl,
          juegoPuntoWinPct: pd.jp,
          juegoFrequencyPct: pd.j_freq,
          puntoFrequencyPct: pd.pt_freq,
          juegoWinWhenJuegoPct: pd.j_win,
          puntoWinWhenPuntoPct: pd.pt_win
        };
      }
    } else {
      // Fallback a motor en vivo si fuese necesario
      posMap = window.MusEngine.analyzePositionSensitivity(ranks, 100000);
    }

    const userEval = new window.MusEvaluator.HandEvaluation(ranks);
    const result = posMap[pos];

    // 1. Grande
    renderLance(dom.grandePct, dom.grandeBar, result.grandeWinPct);

    // 2. Chica
    renderLance(dom.chicaPct, dom.chicaBar, result.chicaWinPct);

    // 3. Pares
    renderLance(dom.paresPct, dom.paresBar, result.paresWinPct);
    if (dom.paresSubinfo) {
      if (userEval.hasPares) {
        dom.paresSubinfo.innerHTML = `
          <span>↳ Victoria a Pares: <b class="lance-highlight">${result.paresWinWhenPlayedPct.toFixed(1)}%</b></span>
        `;
      } else {
        const paresPlayedFreq = (100.0 - result.paresNoLancePct).toFixed(1);
        dom.paresSubinfo.innerHTML = `
          <span>↳ Sin pares (se juega el ${paresPlayedFreq}% de las partidas)</span>
        `;
      }
    }

    // 4. Juego / Punto
    renderLance(dom.juegoPct, dom.juegoBar, result.juegoPuntoWinPct);
    if (dom.juegoTitle) {
      dom.juegoTitle.textContent = userEval.hasJuego ? "Juego" : "Punto";
    }
    if (dom.juegoSubinfo) {
      if (userEval.hasJuego) {
        dom.juegoSubinfo.innerHTML = `
          <span>↳ Victoria en Juego: <b class="lance-highlight">${result.juegoWinWhenJuegoPct.toFixed(1)}%</b></span>
        `;
      } else {
        dom.juegoSubinfo.innerHTML = `
          <span>↳ Victoria a Punto: <b class="lance-highlight">${result.puntoWinWhenPuntoPct.toFixed(1)}%</b>&nbsp; (se juega el ${result.puntoFrequencyPct.toFixed(1)}% de las partidas)</span>
        `;
      }
    }

    // Renderizar Matriz de Posición con exactamente el mismo posMap
    renderPositionMatrixFromMap(posMap);

    // Renderizar Asistente de Descarte y Post-Mus
    renderDiscardAnalysis(ranks, pos);
  }

  function renderDiscardAnalysis(ranks, pos) {
    if (!window.MusDiscard || !dom.musActionBadge) return;

    const advice = window.MusDiscard.adviseMusDecision(ranks, pos);
    
    // Semáforo de Mus
    dom.musActionBadge.textContent = advice.actionText;
    dom.musActionBadge.className = `advice-action-badge ${advice.actionClass}`;
    if (dom.musActionTitle) dom.musActionTitle.textContent = advice.title;
    if (dom.musActionReason) dom.musActionReason.textContent = advice.reason;

    // Descarte Óptimo
    const bd = advice.bestDiscard;
    if (dom.optKeepCards) {
      const kSyms = bd.keepRanks.length > 0 
        ? bd.keepRanks.map(r => window.MusCards.RANK_SYMBOLS[r]).join(" ") 
        : "ninguna";
      dom.optKeepCards.textContent = `[ ${kSyms} ]`;
    }

    if (dom.optDiscardCards) {
      const dSyms = bd.discardRanks.length > 0 
        ? bd.discardRanks.map(r => window.MusCards.RANK_SYMBOLS[r]).join(" ") 
        : "ninguna";
      dom.optDiscardCards.textContent = `[ ${dSyms} ]`;
    }

    if (dom.optDrawCount) dom.optDrawCount.textContent = bd.numDraw;
    if (dom.odd31) dom.odd31.textContent = `${bd.prob31.toFixed(1)}%`;
    if (dom.oddDuplex) dom.oddDuplex.textContent = `${bd.probDuplex.toFixed(1)}%`;
    if (dom.oddMedias) dom.oddMedias.textContent = `${bd.probMedias.toFixed(1)}%`;
    if (dom.oddJuego) dom.oddJuego.textContent = `${bd.probJuego.toFixed(1)}%`;

    // Comparador de Valor Esperado (EV)
    if (dom.evCortarVal) dom.evCortarVal.textContent = `${advice.wCortar.toFixed(1)}%`;
    if (dom.evPostVal) dom.evPostVal.textContent = `${advice.wPost.toFixed(1)}%`;
    if (dom.evDiffVal) {
      const diff = advice.diffEV;
      if (advice.action === "PEDIR") {
        dom.evDiffVal.textContent = `+${diff.toFixed(1)}%`;
        dom.evDiffVal.className = "ev-stat-val text-green";
      } else {
        dom.evDiffVal.textContent = `+${(-diff).toFixed(1)}%`;
        dom.evDiffVal.className = "ev-stat-val text-red";
      }
    }

    // Alternativas de descarte (Opciones 2ª a 5ª, sin duplicar la óptima #1 que ya está arriba)
    if (dom.discardsTableBody) {
      let html = "";
      const otherAlts = advice.allDiscards.slice(1, 5);
      if (otherAlts.length === 0) {
        html = `<div class="discard-opt-row" style="justify-content: center; color: var(--text-muted);">No hay otras alternativas de descarte.</div>`;
      } else {
        otherAlts.forEach((opt, idx) => {
          const kStr = opt.keepRanks.length > 0 ? opt.keepRanks.map(r => window.MusCards.RANK_SYMBOLS[r]).join(" ") : "ninguna";
          const dStr = opt.discardRanks.length > 0 ? opt.discardRanks.map(r => window.MusCards.RANK_SYMBOLS[r]).join(" ") : "ninguna";
          const rankNum = idx + 2;

          html += `
            <div class="discard-opt-row">
              <div class="discard-opt-ranks"><span style="color: var(--gold-accent); font-weight: 700;">#${rankNum}</span> Quedar: <b>[${kStr}]</b> | Tirar: <b>[${dStr}]</b></div>
              <div class="discard-opt-metrics">EV: <b>${opt.expectedValue.toFixed(1)}%</b> | 31: <b>${opt.prob31.toFixed(1)}%</b> | Dúplex: <b>${opt.probDuplex.toFixed(1)}%</b></div>
            </div>
          `;
        });
      }
      dom.discardsTableBody.innerHTML = html;
    }
  }

  function renderLance(pctElem, barElem, pct) {
    if (!pctElem || !barElem) return;
    pctElem.textContent = `${pct.toFixed(1)}%`;
    barElem.style.width = `${pct}%`;

    pctElem.className = "lance-pct";
    barElem.className = "progress-bar-fill";

    if (pct >= 65) {
      pctElem.classList.add("high");
    } else if (pct >= 40) {
      pctElem.classList.add("med");
      barElem.classList.add("med");
    } else {
      pctElem.classList.add("low");
      barElem.classList.add("low");
    }
  }

  function renderPositionMatrixFromMap(posMap) {
    if (!dom.matrixTbody) return;

    const lances = [
      { name: "🏆 Grande", key: "grandeWinPct" },
      { name: "👶 Chica", key: "chicaWinPct" },
      { name: "👥 Pares", key: "paresWinPct" },
      { name: "🎯 Juego", key: "juegoPuntoWinPct" }
    ];

    let html = "";
    lances.forEach(l => {
      const p1 = posMap[1][l.key].toFixed(1);
      const p2 = posMap[2][l.key].toFixed(1);
      const p3 = posMap[3][l.key].toFixed(1);
      const p4 = posMap[4][l.key].toFixed(1);

      html += `
        <tr>
          <td>${l.name}</td>
          <td style="color:${getColorForPct(p1)}">${p1}%</td>
          <td style="color:${getColorForPct(p2)}">${p2}%</td>
          <td style="color:${getColorForPct(p3)}">${p3}%</td>
          <td style="color:${getColorForPct(p4)}">${p4}%</td>
        </tr>
      `;
    });

    dom.matrixTbody.innerHTML = html;

    const diffG = (posMap[1].grandeWinPct - posMap[4].grandeWinPct).toFixed(1);
    const diffJ = (posMap[1].juegoPuntoWinPct - posMap[4].juegoPuntoWinPct).toFixed(1);
    if (dom.matrixNote) {
      dom.matrixNote.innerHTML = `💡 <b>Mano (P1)</b> suma <b>+${diffG}%</b> en Grande y <b>+${diffJ}%</b> en Juego vs <b>Postre (P4)</b>.`;
    }
  }

  function getColorForPct(pctStr) {
    const val = parseFloat(pctStr);
    if (val >= 65) return "var(--win-green)";
    if (val >= 40) return "var(--warn-yellow)";
    return "var(--loss-red)";
  }

  // 6. Listeners
  // Slots de cartas para eliminar al tocar
  dom.cardSlots.forEach((slot, idx) => {
    slot.addEventListener("click", () => {
      if (idx < state.selectedRanks.length) {
        removeCardAtIndex(idx);
      }
    });
  });

  // Botones del teclado de cartas
  dom.keypadBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      const r = Number(btn.dataset.rank);
      addCard(r);
    });
  });

  // Botones de puesto en mesa
  dom.seatBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      const pos = Number(btn.dataset.pos);
      setPosition(pos);
    });
  });

  // Botones de acción
  if (dom.btnClear) dom.btnClear.addEventListener("click", clearHand);
  if (dom.btnRandom) dom.btnRandom.addEventListener("click", dealRandomHand);
  if (dom.btnEditCards) {
    dom.btnEditCards.addEventListener("click", () => {
      // Quitar la última carta para reabrir el teclado inmediatamente
      if (state.selectedRanks.length > 0) {
        removeCardAtIndex(state.selectedRanks.length - 1);
      }
    });
  }

  // Pestañas
  dom.tabBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      dom.tabBtns.forEach(b => b.classList.remove("active"));
      dom.tabContents.forEach(c => c.classList.remove("active"));

      btn.classList.add("active");
      const targetContent = document.getElementById(`tab-${target}`);
      if (targetContent) targetContent.classList.add("active");
      triggerHaptic("light");
    });
  });

  // Modal de Ayuda y Estadísticas
  if (dom.btnHelp && dom.helpModal) {
    dom.btnHelp.addEventListener("click", () => {
      dom.helpModal.style.display = "flex";
      triggerHaptic("light");
    });
  }

  if (dom.btnCloseHelp && dom.helpModal) {
    dom.btnCloseHelp.addEventListener("click", () => {
      dom.helpModal.style.display = "none";
      triggerHaptic("light");
    });
  }

  if (dom.helpModal) {
    dom.helpModal.addEventListener("click", (e) => {
      if (e.target === dom.helpModal) {
        dom.helpModal.style.display = "none";
      }
    });
  }

  // Carga inicial: SIN cartas por defecto
  state.selectedRanks = [];
  updateUI();
});
