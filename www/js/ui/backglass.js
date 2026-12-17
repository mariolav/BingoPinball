import {
  getCellNumber,
  getMagicSquareInfo,
  evaluateWins,
  areKnobsUnlocked,
  isAllMaxed
} from '../engine/bingoRules.js';

const FLASH_LAMP_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds5x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10',
  'lampExtra1', 'lampExtra2', 'lampExtra3'
];
const BET_SCAN_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds5x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10'
];
const EXTRA_SCAN_IDS = ['lampExtra1', 'lampExtra2', 'lampExtra3'];
const SQ_NAMES = ['A', 'B', 'C', 'D'];

export function createBackglassUI({ state, getTable, audio, physics, onStartNewGame }) {
  let creditAnimTimer = null;
  let betFlashTimer = null;
  let pendingBetCommit = null;

  function initCreditWheels() {
    for (let w = 0; w < 3; w++) {
      const strip = document.getElementById(`creditWheel${w}`);
      if (!strip) continue;
      strip.innerHTML = '';
      for (let d = 0; d <= 9; d++) {
        const div = document.createElement('div');
        div.className = 'credit-digit';
        div.textContent = d;
        strip.appendChild(div);
      }
    }
    renderCreditWheels(state.credits);

    // Initialize 5-digit mechanical Pinball score reels (0-9)
    for (let r = 0; r < 6; r++) {
      const strip = document.getElementById(`scoreReel${r}`);
      if (!strip) continue;
      strip.innerHTML = '';
      for (let d = 0; d <= 9; d++) {
        const div = document.createElement('div');
        div.className = 'score-reel-digit';
        div.textContent = d;
        strip.appendChild(div);
      }
    }
    renderScoreReels(0);
  }

  function renderCreditWheels(val) {
    const clamped = Math.max(0, Math.min(999, Math.floor(val)));
    const str = String(clamped).padStart(3, '0');
    for (let w = 0; w < 3; w++) {
      const digit = parseInt(str[w], 10);
      const strip = document.getElementById(`creditWheel${w}`);
      if (strip) strip.style.transform = `translateY(${-digit * 28}px)`;
    }
  }

  function renderScoreReels(val) {
    const clamped = Math.max(0, Math.min(999999, Math.floor(val)));
    const str = String(clamped).padStart(6, '0');
    for (let r = 0; r < 6; r++) {
      const digit = parseInt(str[r], 10);
      const strip = document.getElementById(`scoreReel${r}`);
      if (strip) strip.style.transform = `translateY(${-digit * 46}px)`;
    }
  }

  function saveTableCredits(val) {
    const t = getTable();
    if (!t || !t.id) return;
    const clean = Math.max(0, Math.min(999, Math.floor(val)));
    if (t.geometry) t.geometry._savedCredits = clean;
    try {
      localStorage.setItem(`bingoPinballCredits_${t.id}`, String(clean));
    } catch (_) {}
  }

  function setCreditsImmediate(val) {
    const clean = Math.max(0, Math.min(999, Math.floor(val)));
    if (creditAnimTimer) {
      clearInterval(creditAnimTimer);
      creditAnimTimer = null;
    }
    state.credits = clean;
    state.displayedCredits = clean;
    renderCreditWheels(clean);
  }

  function animateCreditsTo(target, withSound = false) {
    saveTableCredits(target);
    if (creditAnimTimer) clearInterval(creditAnimTimer);
    creditAnimTimer = setInterval(() => {
      if (state.displayedCredits === target) {
        clearInterval(creditAnimTimer);
        creditAnimTimer = null;
        return;
      }
      state.displayedCredits += state.displayedCredits < target ? 1 : -1;
      renderCreditWheels(state.displayedCredits);
      if (withSound) audio.playCounterStep();
    }, 65);
  }

  function setStatus(msg) {
    const el = document.getElementById('statusTicker');
    if (el) el.textContent = msg;
  }

  function clearBetFlashClasses() {
    FLASH_LAMP_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.classList.remove('lamp-flash-step');
    });
  }

  function flushPendingBetFlash() {
    if (betFlashTimer) {
      clearInterval(betFlashTimer);
      betFlashTimer = null;
    }
    clearBetFlashClasses();
    if (pendingBetCommit) {
      const commitFn = pendingBetCommit;
      pendingBetCommit = null;
      commitFn();
    }
  }

  function triggerAwardBurst(lampIds) {
    lampIds.forEach(id => {
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.remove('lamp-flash-award');
      void el.offsetWidth;
      el.classList.add('lamp-flash-award');
    });
  }

  function applyTableTheme(table) {
    const isPinball = table.mode === 'pinball';
    document.title = `${table.manufacturer} — ${table.name} ${isPinball ? 'Pinball' : 'Bingo Pinball'}`;
    const titleEl = document.getElementById('marqueeTitle');
    const mfgEl = document.getElementById('marqueeMfg');
    if (titleEl) titleEl.textContent = table.name;
    if (mfgEl) mfgEl.textContent = table.manufacturer;

    const root = document.documentElement.style;
    if (table.theme?.glassBg) root.setProperty('--glass-bg', table.theme.glassBg);
    if (table.theme?.marqueeBg) root.setProperty('--marquee-bg', table.theme.marqueeBg);

    const panel = document.getElementById('backglassPanel');
    if (panel) {
      panel.style.backgroundImage = table.assets?.backglassImage ? `url('${table.assets.backglassImage}')` : '';
    }

    // Swap Bingo Card <-> 1970s EM Pinball Score Glass
    const bingoFrameBox = document.getElementById('bingoFrameBox');
    const bingoFeatureRow = document.getElementById('bingoFeatureRow');
    const bingoExtraStrip = document.getElementById('bingoExtraStrip');
    const pinballView = document.getElementById('pinballBackglassView');
    if (bingoFrameBox) bingoFrameBox.classList.toggle('hidden', isPinball);
    if (bingoFeatureRow) bingoFeatureRow.classList.toggle('hidden', isPinball);
    if (bingoExtraStrip) bingoExtraStrip.classList.toggle('hidden', isPinball);
    if (pinballView) {
      pinballView.classList.toggle('hidden', !isPinball);
      pinballView.classList.toggle('flex', isPinball);
    }

    const isSq = Boolean(table.features?.magicSquares);
    const hasFlippers = Boolean(table.features?.flippers);
    const linesHdr = document.getElementById('magicLinesHeader');
    const sqHdr = document.getElementById('magicSquaresHeader');
    const linesTray = document.getElementById('magicKnobsTray');
    const sqTray = document.getElementById('magicSquaresTray');
    const flipperBar = document.getElementById('flipperBar');

    if (linesHdr) linesHdr.classList.toggle('hidden', isSq || isPinball);
    if (sqHdr) sqHdr.classList.toggle('hidden', !isSq || isPinball);
    if (linesTray) {
      linesTray.classList.toggle('hidden', isSq || isPinball);
      linesTray.classList.toggle('flex', !isSq && !isPinball);
    }
    if (sqTray) {
      sqTray.classList.toggle('hidden', !isSq || isPinball);
      sqTray.classList.toggle('flex', isSq && !isPinball);
    }
    if (flipperBar) {
      flipperBar.classList.toggle('hidden', !hasFlippers);
      flipperBar.classList.toggle('grid', hasFlippers);
    }
  }

  function openModal(id, focusSectionId = null) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    if (focusSectionId) {
      const sec = document.getElementById(focusSectionId);
      if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function closeModal(id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }

  function applyInclination(deg) {
    const clamped = Math.max(0.2, Math.min(6.0, parseFloat(deg) || 0.7));
    state.inclinationDeg = Math.round(clamped * 10) / 10;
    document.getElementById('inclinationSlider').value = state.inclinationDeg;
    document.getElementById('inclinationReadout').textContent = `${state.inclinationDeg.toFixed(1)}°`;
    document.getElementById('inclinationBadge').textContent = `${state.inclinationDeg.toFixed(1)}°`;
    const pct = ((state.inclinationDeg - 0.2) / (6.0 - 0.2)) * 84;
    document.getElementById('spiritBubble').style.left = `${Math.max(4, Math.min(84, pct))}%`;
  }

  function applyLeftRubber(pctVal) {
    const pct = Math.max(0, Math.min(100, parseInt(pctVal, 10) || 0));
    state.leftArchRubber = pct / 100;
    const slider = document.getElementById('leftRubberSlider');
    const readout = document.getElementById('leftRubberReadout');
    if (slider) slider.value = pct;
    if (readout) readout.textContent = `${pct}%`;
  }

  function updatePinballUI() {
    renderScoreReels(state.tilted ? 0 : state.pinballScore);
    const hsEl = document.getElementById('pinballHighScore');
    if (hsEl) hsEl.textContent = String(state.highScore).padStart(6, '0');
    const ballNumEl = document.getElementById('pinballBallNum');
    if (ballNumEl) ballNumEl.textContent = String(Math.min(5, Math.max(1, state.ballsShot || (6 - state.ballsRemaining))));

    const bonusTxt = document.getElementById('pinballBonusText');
    if (bonusTxt) bonusTxt.textContent = `${(state.pinballBonus * 1000).toLocaleString()} × ${state.bonusMultiplier}X`;

    const lampSA = document.getElementById('lampShootAgain');
    if (lampSA) lampSA.classList.toggle('lamp-amber-lit', !state.tilted && state.shootAgain);
    const lampBR = document.getElementById('lampBonusReady');
    if (lampBR) lampBR.classList.toggle('lamp-green-lit', !state.tilted && state.countingBonus);

    ['A', 'B', 'C'].forEach(k => {
      const el = document.getElementById(`lampLane${k}`);
      if (el) el.classList.toggle('lamp-amber-lit', !state.tilted && state.abcLit[k]);
    });
    const dtCount = (getTable()?.geometry?.dropTargets || []).length || 5;
    const dtGrid = document.getElementById('dropTargetsGrid');
    if (dtGrid) dtGrid.style.gridTemplateColumns = `repeat(${dtCount}, minmax(0, 1fr))`;
    for (let i = 0; i < 8; i++) {
      const el = document.getElementById(`lampDrop${i}`);
      if (!el) continue;
      el.style.display = i < dtCount ? '' : 'none';
      el.classList.toggle('lamp-red-lit', !state.tilted && state.dropTargetsDown[i]);
    }
    const m2 = document.getElementById('lampMult2x');
    const m3 = document.getElementById('lampMult3x');
    const m5 = document.getElementById('lampMult5x');
    if (m2) m2.classList.toggle('lamp-amber-lit', !state.tilted && state.bonusMultiplier >= 2);
    if (m3) m3.classList.toggle('lamp-amber-lit', !state.tilted && state.bonusMultiplier >= 3);
    if (m5) m5.classList.toggle('lamp-red-lit', !state.tilted && state.bonusMultiplier >= 5);

    for (let s = 1; s <= 10; s++) {
      const pill = document.getElementById(`bonusStep${s}`);
      if (pill) pill.classList.toggle('lit', !state.tilted && state.pinballBonus >= s);
    }

    document.getElementById('gamesPlayedDisplay').textContent = String(state.gamesPlayed).padStart(3, '0');
    document.getElementById('ballsLeftDisplay').textContent = String(state.ballsRemaining).padStart(2, '0');
    document.getElementById('winDisplay').textContent = String(Math.floor(state.pinballScore / 100)).padStart(3, '0');
    document.getElementById('lampDanger').classList.toggle('lamp-amber-lit', state.tiltMeter >= 55 && !state.tilted);
    document.getElementById('lampTilt').classList.toggle('lamp-red-lit', state.tilted);
    document.getElementById('tiltBar').style.width = `${state.tiltMeter}%`;

    const btnBet = document.getElementById('btnBet');
    btnBet.textContent = 'NEW GAME (1 CR)';
    btnBet.disabled = state.countingBonus;

    document.getElementById('btnExtraBall').disabled = true;
    document.getElementById('btnCollect').disabled = true;
    document.getElementById('btnLaunch').disabled = !(physics.ball.active && physics.ball.inLane);
  }

  function updateUI() {
    const table = getTable();
    const btnTest = document.getElementById('btnTestMode');
    if (btnTest) {
      btnTest.textContent = state.testMode ? '🔧 GLASS OFF' : '🔧 TEST';
      btnTest.className = state.testMode
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-emerald-300 to-emerald-500 text-stone-950 font-oswald font-bold text-[11px] border border-emerald-100 shadow ring-2 ring-emerald-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }

    if (table.mode === 'pinball') {
      updatePinballUI();
      return;
    }

    const isSq = Boolean(table.features?.magicSquares);
    const knobsOk = areKnobsUnlocked(state, table);

    const grid = document.getElementById('bingoGrid');
    grid.innerHTML = '';
    for (let r = 0; r < 5; r++) {
      for (let c = 0; c < 5; c++) {
        const num = getCellNumber(state, r, c, table);
        const cell = document.createElement('div');
        cell.className = 'bingo-cell text-lg sm:text-2xl';

        if (isSq) {
          const sqInfo = getMagicSquareInfo(r, c);
          if (sqInfo) {
            cell.classList.add(`magic-sq-${sqInfo.sq}`);
            if (knobsOk) {
              cell.classList.add('sq-clickable');
              cell.title = `Click to rotate Square ${SQ_NAMES[sqInfo.sq]} clockwise`;
              cell.addEventListener('click', () => rotateMagicSquare(sqInfo.sq));
            }
          } else {
            cell.classList.add('fixed-cross');
            // center-16 applied to all Bingo tables below
          }
        } else if (c < 3 && table.features.magicLines) {
          cell.classList.add('magic-col');
        }

        if (r === 2 && c === 2) cell.classList.add('center-16');
        if (!state.tilted && state.litNumbers.has(num)) cell.classList.add('lit');
        if (!state.tilted && state.winCells.has(`${r},${c}`)) cell.classList.add('win-line');
        // Disabled per user request to save computation (kept commented for future use)
        // if (!state.tilted && state.lastLitNumber === num) cell.classList.add('last-drop');
        cell.textContent = num;

        if (isSq) {
          if (r === 0 && c === 0) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-amber-300">A</span>');
          if (r === 0 && c === 4) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-sky-300">B</span>');
          if (r === 4 && c === 0) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-emerald-300">C</span>');
          if (r === 4 && c === 4) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-rose-300">D</span>');
        }
        grid.appendChild(cell);
      }
    }

    const dirLabels5 = ['UP', '↓1', '↓2', '↑2', '↑1'];
    const dirLabels4 = ['UP', '↓1', '↓2', '↑1'];
    for (let c = 0; c < 3; c++) {
      const el = document.getElementById(`colDir${c}`);
      if (el) el.textContent = (c === 2 ? dirLabels4 : dirLabels5)[state.colOffsets[c]] || 'UP';
    }

    const lampMagic = document.getElementById('lampMagicLines');
    const lampTurn = document.getElementById('lampTurnKnobs');
    if (lampMagic) lampMagic.textContent = isSq ? 'MAGIC SQUARES' : 'MAGIC LINES';
    if (lampTurn) lampTurn.textContent = isSq ? 'ROTATE SQUARES NOW' : 'TURN KNOBS NOW';

    lampMagic.classList.toggle('lamp-amber-lit', !state.tilted && state.magicLinesLevel > 0);
    document.getElementById('lampBefore4th').classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 1);
    document.getElementById('lampBefore5th').classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 2);
    lampTurn.classList.toggle('lamp-green-lit', knobsOk);

    for (let c = 0; c < 3; c++) {
      document.getElementById(`knob${c}Up`).disabled = !knobsOk;
      document.getElementById(`knob${c}Down`).disabled = !knobsOk;
    }
    for (let s = 0; s < 4; s++) {
      const sqBtn = document.getElementById(`sq${s}Btn`);
      if (sqBtn) sqBtn.disabled = !knobsOk;
    }

    const mult = table.oddsSteps[state.oddsIndex];
    table.oddsSteps.forEach((m, idx) => {
      const el = document.getElementById(`odds${m}x`);
      if (el) el.classList.toggle('lamp-amber-lit', !state.tilted && idx <= state.oddsIndex);
    });
    document.getElementById('pay3').textContent = `${table.payouts[3] * mult} CR`;
    document.getElementById('pay4').textContent = `${table.payouts[4] * mult} CR`;
    document.getElementById('pay5').textContent = `${table.payouts[5] * mult} CR`;

    document.getElementById('lampSpot25').classList.toggle('lamp-amber-lit', !state.tilted && state.spot25Lit);
    document.getElementById('lampSpot10').classList.toggle('lamp-red-lit', !state.tilted && state.spot10Lit);

    for (let i = 1; i <= 3; i++) {
      document.getElementById(`lampExtra${i}`).classList.toggle('lamp-amber-lit', state.extraBallsAwarded >= i);
    }

    document.getElementById('gamesPlayedDisplay').textContent = String(state.gamesPlayed).padStart(3, '0');
    document.getElementById('ballsLeftDisplay').textContent = String(state.ballsRemaining).padStart(2, '0');
    document.getElementById('winDisplay').textContent = String(state.currentWin).padStart(3, '0');
    document.getElementById('lampDanger').classList.toggle('lamp-amber-lit', state.tiltMeter >= 55 && !state.tilted);
    document.getElementById('lampTilt').classList.toggle('lamp-red-lit', state.tilted);
    document.getElementById('tiltBar').style.width = `${state.tiltMeter}%`;

    const btnBet = document.getElementById('btnBet');
    btnBet.textContent = state.phase === 'EXTRA_OR_COLLECT' ? 'NEW GAME (1 CR)' : 'BET / ADVANCE (1 CR)';
    btnBet.disabled = state.phase === 'PLAYING' || state.phase === 'PAYING';

    const btnExtra = document.getElementById('btnExtraBall');
    btnExtra.disabled = !(state.phase === 'EXTRA_OR_COLLECT' && state.extraBallsAwarded < table.features.extraBallsMax && !state.tilted);

    const btnCollect = document.getElementById('btnCollect');
    btnCollect.disabled = !(state.currentWin > 0 && (state.phase === 'EXTRA_OR_COLLECT' || state.testMode));

    const btnLaunch = document.getElementById('btnLaunch');
    btnLaunch.disabled = !(physics.ball.active && physics.ball.inLane);
  }

  function handleBetAdvance() {
    const table = getTable();
    audio.ensureContext();
    flushPendingBetFlash();

    if (table.mode === 'pinball') {
      onStartNewGame(true);
      return;
    }

    const isSq = Boolean(table.features?.magicSquares);
    const featureLabel = isSq ? 'MAGIC SQUARES' : 'MAGIC LINES';

    if (state.phase === 'EXTRA_OR_COLLECT') {
      if (state.currentWin > 0) {
        collectWin(true);
        return;
      }
      onStartNewGame(true);
      return;
    }

    if (state.phase !== 'BETTING' || state.ballsShot > 0) {
      setStatus('BETTING LOCKED AFTER BALL 1 IS SHOT!');
      return;
    }

    if (state.stopWhenMaxed && isAllMaxed(state, table)) {
      setStatus('ALL FEATURES & ODDS MAXED OUT! READY TO LAUNCH BALL 1!');
      return;
    }

    if (!state.freePlay && state.credits < 1) {
      setStatus('NO CREDITS LEFT! PRESS +10 CREDITS TO CONTINUE.');
      return;
    }

    if (!state.freePlay) {
      state.credits -= 1;
      animateCreditsTo(state.credits, true);
    }

    audio.playRelayClick(1.15);

    const upgrades = [];
    if (state.oddsIndex < table.oddsSteps.length - 1) upgrades.push('odds');
    if ((table.features.magicLines || table.features.magicSquares) && state.magicLinesLevel < 2) upgrades.push('magic');
    if (!state.spot25Lit) upgrades.push('spot25');
    if (!state.spot10Lit) upgrades.push('spot10');

    if (upgrades.length === 0) {
      setStatus('ALL FEATURES MAXED! SHOOT BALL 1!');
      updateUI();
      return;
    }

    const earnedCount =
      state.oddsIndex +
      state.magicLinesLevel +
      (state.spot25Lit ? 1 : 0) +
      (state.spot10Lit ? 1 : 0);
    const advanceChance = Math.max(0.32, 0.62 - earnedCount * 0.05);
    const didAdvance = Math.random() < advanceChance;
    const pick = didAdvance ? upgrades[Math.floor(Math.random() * upgrades.length)] : null;

    const commitAward = () => {
      if (!pick) {
        audio.playRelayClick(0.82);
        setStatus('NO ADVANCE THIS CREDIT — FEED ANOTHER (1 CR) OR SHOOT BALL 1!');
        updateUI();
        return;
      }

      let awardLampIds = [];
      let dingPitch = 1.0;

      if (pick === 'odds') {
        state.oddsIndex++;
        const m = table.oddsSteps[state.oddsIndex];
        awardLampIds = [`odds${m}x`];
        dingPitch = 0.96 + state.oddsIndex * 0.08;
        setStatus(`ODDS STEPPED UP TO ${m}X!`);
      } else if (pick === 'magic') {
        state.magicLinesLevel++;
        awardLampIds = state.magicLinesLevel === 1
          ? ['lampMagicLines', 'lampBefore4th', 'lampTurnKnobs']
          : ['lampMagicLines', 'lampBefore5th', 'lampTurnKnobs'];
        dingPitch = state.magicLinesLevel === 1 ? 1.08 : 1.18;
        setStatus(state.magicLinesLevel === 1
          ? `${featureLabel} LIT! ADJUST BEFORE 4TH BALL!`
          : `${featureLabel} UPGRADED! ADJUST BEFORE 5TH BALL!`);
      } else if (pick === 'spot25') {
        state.spot25Lit = true;
        awardLampIds = ['lampSpot25'];
        dingPitch = 1.12;
        setStatus('★ SPOTS 25 LIT! ROLL OVER LEFT STAR TO SPOT #25 FREE!');
      } else if (pick === 'spot10') {
        state.spot10Lit = true;
        awardLampIds = ['lampSpot10'];
        dingPitch = 1.22;
        setStatus('★ SPOTS 10 LIT! ROLL OVER RIGHT STAR TO SPOT #10 FREE!');
      }

      updateUI();
      triggerAwardBurst(awardLampIds);
      audio.playStepperDing(dingPitch);
    };

    pendingBetCommit = commitAward;
    let step = 0;
    const totalSteps = 5;
    const scanPool = [...BET_SCAN_IDS];
    setStatus('STEPPING RELAY...');

    const flashOneStep = () => {
      clearBetFlashClasses();
      const id1 = scanPool[(step * 2 + Math.floor(Math.random() * 3)) % scanPool.length];
      const id2 = scanPool[(step * 2 + 4) % scanPool.length];
      const el1 = document.getElementById(id1);
      const el2 = document.getElementById(id2);
      if (el1) el1.classList.add('lamp-flash-step');
      if (el2) el2.classList.add('lamp-flash-step');
      audio.playStepperTick(step);
      step++;

      if (step >= totalSteps) {
        clearInterval(betFlashTimer);
        betFlashTimer = null;
        setTimeout(() => flushPendingBetFlash(), 45);
      }
    };

    flashOneStep();
    betFlashTimer = setInterval(flashOneStep, 55);
  }

  function handleExtraBall() {
    const table = getTable();
    if (table.mode === 'pinball') return;
    audio.ensureContext();
    flushPendingBetFlash();

    if (state.phase !== 'EXTRA_OR_COLLECT' || state.extraBallsAwarded >= table.features.extraBallsMax || state.tilted) return;
    if (!state.freePlay && state.credits < 1) {
      setStatus('OUT OF CREDITS FOR EXTRA BALL! PRESS +10 CREDITS.');
      return;
    }

    if (!state.freePlay) {
      state.credits -= 1;
      animateCreditsTo(state.credits, true);
    }

    state.extraBallAttempts++;
    audio.playRelayClick(1.22);

    const awardChances = [0.55, 0.45, 0.35];
    const wonExtra = Math.random() < (awardChances[state.extraBallsAwarded] ?? 0.35);

    const commitExtraBall = () => {
      if (wonExtra) {
        state.extraBallsAwarded++;
        state.ballsRemaining = 1;
        state.phase = 'PLAYING';
        physics.spawnBallInLane();
        updateUI();
        triggerAwardBurst([`lampExtra${state.extraBallsAwarded}`]);
        audio.playStepperDing(1.12 + state.extraBallsAwarded * 0.08);
        setStatus(`EXTRA BALL #${state.extraBallsAwarded} LIT! LAUNCH NOW!`);
      } else {
        audio.playRelayClick(0.85);
        setStatus('NO EXTRA BALL THIS CREDIT — TRY AGAIN (1 CR), COLLECT WIN, OR NEW GAME.');
        updateUI();
      }
    };

    pendingBetCommit = commitExtraBall;
    let step = 0;
    const totalSteps = 6;
    setStatus('CHECKING EXTRA BALL RELAY...');

    const flashExtraStep = () => {
      clearBetFlashClasses();
      const activeIdx = (step + Math.floor(Math.random() * 2)) % EXTRA_SCAN_IDS.length;
      const el = document.getElementById(EXTRA_SCAN_IDS[activeIdx]);
      if (el) el.classList.add('lamp-flash-step');
      audio.playStepperTick(step);
      step++;

      if (step >= totalSteps) {
        clearInterval(betFlashTimer);
        betFlashTimer = null;
        setTimeout(() => flushPendingBetFlash(), 55);
      }
    };

    flashExtraStep();
    betFlashTimer = setInterval(flashExtraStep, 60);
  }

  function collectWin(autoNewGame = false) {
    if (state.currentWin <= 0 || state.phase === 'PAYING') return;
    const prize = state.currentWin;
    state.phase = 'PAYING';
    state.credits = Math.min(999, state.credits + prize);
    state.currentWin = 0;
    animateCreditsTo(state.credits, true);
    audio.playWinChime();
    setStatus(`PAID ${prize} CREDITS! PRESS BET / ADVANCE FOR NEXT GAME.`);
    updateUI();

    setTimeout(() => {
      state.phase = 'EXTRA_OR_COLLECT';
      if (autoNewGame) onStartNewGame(true);
      else updateUI();
    }, 650);
  }

  function slideMagicColumn(colIndex, dir) {
    const table = getTable();
    if (!areKnobsUnlocked(state, table)) return;
    const mod = colIndex === 2 ? 4 : 5;
    state.colOffsets[colIndex] = (state.colOffsets[colIndex] + dir + mod) % mod;
    audio.playKnobSlide();
    evaluateWins(state, table);
    updateUI();
  }

  function rotateMagicSquare(sqIndex) {
    const table = getTable();
    if (!table.features?.magicSquares || !areKnobsUnlocked(state, table)) return;
    state.squareRotations[sqIndex] = (state.squareRotations[sqIndex] + 1) % 4;
    audio.playKnobSlide();
    evaluateWins(state, table);
    updateUI();
  }

  return {
    initCreditWheels,
    animateCreditsTo,
    setCreditsImmediate,
    saveTableCredits,
    setStatus,
    flushPendingBetFlash,
    applyTableTheme,
    openModal,
    closeModal,
    applyInclination,
    applyLeftRubber,
    updateUI,
    handleBetAdvance,
    handleExtraBall,
    collectWin,
    slideMagicColumn,
    rotateMagicSquare
  };
}
