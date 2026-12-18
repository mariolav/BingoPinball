import { applyTableOrder, getStartupTableId, attachTableRankingUI, initTablePrefsWatcher } from './ui/tablePrefs.js';
import { TABLES, DEFAULT_TABLE_ID, getTableById } from '../tables/registry.js';
import { VintageAudioEngine } from './engine/audio.js';
import { createGameState, generateBingoCard, evaluateWins } from './engine/bingoRules.js';
import { createPhysicsEngine } from './engine/physics.js';
import { createPlayfieldRenderer } from './engine/renderer.js';
import { bindInputs } from './engine/input.js';
import { createBackglassUI } from './ui/backglass.js';
import { initTableSelector } from './ui/tableSelector.js';
import { createTableEditor } from './ui/tableEditor.js';

const audio = new VintageAudioEngine();
const state = createGameState();
let activeTable = getTableById(DEFAULT_TABLE_ID);

const canvas = document.getElementById('playfieldCanvas');
const wrapper = document.getElementById('playfieldWrapper');

let backglass = null;
let bonusTimer = null;

function addPinballScore(pts) {
  if (state.tilted) return;
  state.pinballScore = Math.min(999999, state.pinballScore + pts);
  if (state.pinballScore > state.highScore) {
    state.highScore = state.pinballScore;
    try {
      localStorage.setItem('silverCometHighScore', String(state.highScore));
    } catch (_) {}
  }
}

function advancePinballBonus(steps = 1) {
  state.pinballBonus = Math.min(10, state.pinballBonus + steps);
}

function handlePinballEvent(ev) {
  if (state.tilted || activeTable.mode !== 'pinball') return;

  if (ev.type === 'bumper') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+100', '#ffe875', 7);
    backglass.setStatus(`POP BUMPER! +${ev.points} PTS — SCORE: ${state.pinballScore.toLocaleString()}`);
  } else if (ev.type === 'slingshot') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+10', '#ffd27a', 5);
  } else if (ev.type === 'ramp') {
    addPinballScore(ev.points);
    advancePinballBonus(2);
    audio.playWinChime();
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, 'WARP RAMP! +2,500', '#7df9ff', 16);
    backglass.setStatus(`🚀 WARP RAMP SHOT! +${ev.points.toLocaleString()} PTS & +2,000 BONUS!`);
  } else if (ev.type === 'standup') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, `+${ev.points}`, '#ffe566', 13);
    backglass.setStatus(`STANDUP TARGET HIT! +${ev.points.toLocaleString()} PTS`);
  } else if (ev.type === 'spinner') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+100', '#7df9ff', 4);
  } else if (ev.type === 'kickback') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, 'KICKBACK! +1,000', '#42e87a', 14);
    backglass.setStatus('LEFT KICKBACK SAVE! +1,000 PTS & BALL FIRED BACK IN PLAY!');
  } else if (ev.type === 'outlane') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+1,000', '#ff9a8a', 10);
    backglass.setStatus(`OUTLANE ROLLOVER! +1,000 PTS & +1K BONUS!`);
  } else if (ev.type === 'rollover') {
    addPinballScore(ev.points);
    state.abcLit[ev.id] = true;
    advancePinballBonus(1);
    if (state.abcLit.A && state.abcLit.B && state.abcLit.C) {
      addPinballScore(2000);
      const nextMult = state.bonusMultiplier === 1 ? 2 : (state.bonusMultiplier === 2 ? 3 : 5);
      state.bonusMultiplier = nextMult;
      state.abcLit = { A: false, B: false, C: false };
      audio.playWinChime();
      if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, `${nextMult}X BONUS!`, '#42e87a', 16);
      backglass.setStatus(`A-B-C COMPLETE! +2,000 PTS & BONUS MULTIPLIER NOW ${nextMult}X!`);
    } else {
      if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+500', '#ffe875', 8);
      backglass.setStatus(`LANE ${ev.id} LIT! +500 PTS & +1,000 BONUS!`);
    }
  } else if (ev.type === 'dropTarget') {
    addPinballScore(ev.points);
    state.dropTargetsDown[ev.id] = true;
    const isDualBank = ev.bank === 'left' || ev.bank === 'right';
    const bankIndices = ev.bank === 'left' ? [0, 1, 2, 3] : (ev.bank === 'right' ? [4, 5, 6, 7] : [0, 1, 2, 3, 4]);
    const bankCleared = bankIndices.every(idx => state.dropTargetsDown[idx]);
    if (bankCleared) {
      addPinballScore(5000);
      advancePinballBonus(2);
      state.shootAgain = true;
      if (audio.playKnocker) audio.playKnocker();
      audio.playWinChime();
      if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '5,000 + EXTRA BALL!', '#42e87a', 18);
      backglass.setStatus(`${isDualBank ? ev.bank.toUpperCase() + ' 4-BANK' : '5-BANK'} CLEARED! +5,000 PTS, +2K BONUS & SHOOT AGAIN!`);
      setTimeout(() => {
        if (activeTable.mode === 'pinball') {
          physics.resetDropTargets(isDualBank ? ev.bank : null);
          backglass.updateUI();
        }
      }, 950);
    } else {
      if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+500', '#ffe36e', 8);
      backglass.setStatus(`DROP TARGET #${ev.id + 1} DOWN! +500 PTS`);
    }
  } else if (ev.type === 'rolloverStar') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, `+${ev.points.toLocaleString()}`, ev.lit ? '#7df9ff' : '#ffe875', ev.lit ? 12 : 7);
    backglass.setStatus(`${ev.lit ? 'LIT ' : ''}STAR ROLLOVER! +${ev.points.toLocaleString()} PTS`);
  } else if (ev.type === 'textHit') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, `+${ev.points.toLocaleString()}`, '#ffe875', 6);
    backglass.setStatus(`${ev.text || 'TARGET'}! +${ev.points.toLocaleString()} PTS`);
  } else if (ev.type === 'saucer') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+1,000', '#ffcf54', 12);
    backglass.setStatus(`SAUCER HIT! +1,000 PTS & BONUS NOW ${(state.pinballBonus * 1000).toLocaleString()}!`);
  }

  backglass.updateUI();
}

function finishPinballDrain() {
  if (bonusTimer) {
    clearInterval(bonusTimer);
    bonusTimer = null;
  }

  const serveNextOrEnd = () => {
    state.countingBonus = false;
    state.pinballBonus = 1;
    state.bonusMultiplier = 1;

    if (state.shootAgain && !state.tilted) {
      state.shootAgain = false;
      state.ballsRemaining += 1;
      backglass.setStatus('SAME PLAYER SHOOTS AGAIN! FREE BALL SERVED!');
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 450);
      return;
    }

    if (state.ballsRemaining > 0 && !state.tilted) {
      backglass.setStatus(`BALL ${6 - state.ballsRemaining} UP — PULL & LAUNCH!`);
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 450);
    } else {
      state.phase = 'EXTRA_OR_COLLECT';
      backglass.setStatus(
        state.tilted
          ? 'GAME OVER (TILT). PRESS NEW GAME (1 CR) TO PLAY AGAIN.'
          : `GAME OVER! FINAL SCORE: ${state.pinballScore.toLocaleString()} — PRESS NEW GAME (1 CR)!`
      );
      backglass.updateUI();
    }
  };

  if (state.tilted || state.pinballBonus <= 0) {
    serveNextOrEnd();
    return;
  }

  // End-of-Ball mechanical bonus countdown with chimes
  state.countingBonus = true;
  let ticksLeft = state.pinballBonus * state.bonusMultiplier;
  let stepIdx = 0;
  backglass.setStatus(`BONUS COUNTDOWN: ${(ticksLeft * 1000).toLocaleString()} PTS!`);
  backglass.updateUI();

  bonusTimer = setInterval(() => {
    if (ticksLeft <= 0) {
      clearInterval(bonusTimer);
      bonusTimer = null;
      serveNextOrEnd();
      return;
    }
    ticksLeft--;
    addPinballScore(1000);
    if (audio.playBonusTick) audio.playBonusTick(stepIdx++);
    backglass.updateUI();
  }, 150);
}

const physics = createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch: () => backglass.flushPendingBetFlash(),
  onUiUpdate: () => backglass.updateUI(),
  onStatus: (msg) => backglass.setStatus(msg),
  onPinballEvent: handlePinballEvent,
  onStarHit: (st) => {
    if (!state.litNumbers.has(st.num)) {
      state.litNumbers.add(st.num);
      state.lastLitNumber = st.num;
      evaluateWins(state, activeTable);
      audio.playStarSpot();
      backglass.setStatus(`★ ${st.label} HIT! #${st.num} SPOTTED FREE ON BINGO CARD!`);
      backglass.updateUI();
    }
  },
  onBallDrop: (hole) => {
    if (activeTable.mode === 'pinball') {
      audio.playRelayClick(0.75);
      finishPinballDrain();
      return;
    }

    if (hole.isReturn) {
      audio.playStarSpot();
      state.ballsRemaining += 1;
      state.ballsShot = Math.max(0, state.ballsShot - 1);
      backglass.setStatus('BALL RETURN! SHOOT AGAIN FOR FREE!');
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 420);
      return;
    }

    if (hole.isOuthole) {
      audio.playRelayClick(0.7);
      if (state.ballsRemaining > 0 && !state.tilted) {
        backglass.setStatus(`OUTHOLE DRAIN! ${state.ballsRemaining} BALL${state.ballsRemaining === 1 ? '' : 'S'} LEFT — KEEP FLIPPING!`);
        backglass.updateUI();
        setTimeout(() => {
          physics.spawnBallInLane();
          backglass.updateUI();
        }, 500);
      } else {
        state.phase = 'EXTRA_OR_COLLECT';
        if (state.tilted) {
          backglass.setStatus('GAME OVER (TILT). PRESS NEW GAME (1 CR) TO PLAY AGAIN.');
        } else if (state.currentWin > 0) {
          audio.playWinChime();
          backglass.setStatus(`WINNER! ${state.currentWin} CREDITS! PRESS COLLECT WIN OR TRY EXTRA BALL!`);
        } else {
          backglass.setStatus('OUTHOLE — 5 BALLS COMPLETE! TRY EXTRA BALL (1 CR) OR NEW GAME.');
        }
        backglass.updateUI();
      }
      return;
    }

    audio.playHoleDrop();
    if (!state.tilted) {
      state.litNumbers.add(hole.num);
      state.lastLitNumber = hole.num;
      evaluateWins(state, activeTable);
    }

    if (state.ballsRemaining > 0 && !state.tilted) {
      backglass.setStatus(`BALL IN #${hole.num}! ${state.ballsRemaining} BALL${state.ballsRemaining === 1 ? '' : 'S'} LEFT.`);
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 420);
    } else {
      state.phase = 'EXTRA_OR_COLLECT';
      if (state.tilted) {
        backglass.setStatus('GAME OVER (TILT). PRESS NEW GAME (1 CR) TO PLAY AGAIN.');
      } else if (state.currentWin > 0) {
        audio.playWinChime();
        backglass.setStatus(`WINNER! ${state.currentWin} CREDITS! PRESS COLLECT WIN OR TRY EXTRA BALL!`);
      } else {
        backglass.setStatus('5 BALLS COMPLETE! TRY EXTRA BALL (1 CR) OR PRESS NEW GAME.');
      }
      backglass.updateUI();
    }
  }
});

const renderer = createPlayfieldRenderer(canvas, wrapper, state, physics);

function startNewGame(spendCredit = true) {
  if (bonusTimer) {
    clearInterval(bonusTimer);
    bonusTimer = null;
  }
  backglass.flushPendingBetFlash();

  if (spendCredit && !state.freePlay) {
    if (state.credits < 1) {
      backglass.setStatus('NO CREDITS! PRESS +10 CREDITS TO PLAY.');
      backglass.updateUI();
      return;
    }
    state.credits -= 1;
    backglass.animateCreditsTo(state.credits, true);
  }

  state.gamesPlayed += 1;
  state.ballsRemaining = activeTable.features?.ballsPerGame || 5;
  state.ballsShot = 0;
  state.extraBallsAwarded = 0;
  state.extraBallAttempts = 0;
  state.oddsIndex = 0;
  state.magicLinesLevel = 0;
  state.spot25Lit = false;
  state.spot10Lit = false;
  state.litNumbers.clear();
  state.lastLitNumber = null;
  state.winCells.clear();
  state.currentWin = 0;
  state.heldBall = false;
  state.phase = activeTable.mode === 'pinball' ? 'PLAYING' : 'BETTING';
  state.tilted = false;
  state.tiltMeter = 0;

  // Reset Pinball state
  state.pinballScore = 0;
  state.pinballBonus = 1;
  state.bonusMultiplier = 1;
  state.abcLit = { A: false, B: false, C: false };
  state.dropTargetsDown = [false, false, false, false, false, false, false, false];
  state.shootAgain = false;
  state.countingBonus = false;

  if (physics.settledBalls.length > 0) {
    physics.triggerBallRelease();
  }
  physics.resetBalls();

  if (activeTable.mode !== 'pinball') {
    generateBingoCard(state, activeTable);
  }
  physics.spawnBallInLane();
  audio.playRelayClick(0.95);

  if (activeTable.mode === 'pinball') {
    backglass.setStatus('SILVER COMET (1974) — 5 BALLS! SHOOT A-B-C LANES, POP BUMPERS & DROP TARGETS!');
  } else {
    const feat = activeTable.features?.flippers
      ? 'FLIPPER BINGO (Z & / OR FLIP BUTTONS)'
      : (activeTable.features?.magicSquares ? 'MAGIC SQUARES' : 'MAGIC LINES');
    backglass.setStatus(`NEW GAME! ${feat} — BET / ADVANCE (1 CR) OR SHOOT!`);
  }
  backglass.updateUI();
}

backglass = createBackglassUI({
  state,
  getTable: () => activeTable,
  audio,
  physics,
  onStartNewGame: startNewGame
});

function resolveTableCredits(tbl) {
  if (!tbl || !tbl.id) return 15;
  try {
    const stored = localStorage.getItem(`bingoPinballCredits_${tbl.id}`);
    if (stored !== null && stored !== '') {
      const parsed = parseInt(stored, 10);
      if (Number.isFinite(parsed) && parsed >= 0) return Math.min(9999, parsed);
    }
  } catch (_) {}
  if (tbl.geometry && typeof tbl.geometry._savedCredits === 'number' && Number.isFinite(tbl.geometry._savedCredits)) {
    return Math.max(0, Math.min(9999, Math.floor(tbl.geometry._savedCredits)));
  }
  return 15;
}

function loadActiveTable(tableId) {
  activeTable = getTableById(tableId);
  const savedCr = resolveTableCredits(activeTable);
  if (backglass.setCreditsImmediate) backglass.setCreditsImmediate(savedCr);
  backglass.applyTableTheme(activeTable);
  physics.loadTable(activeTable);
  renderer.loadTable(activeTable);
  renderer.resize();
  startNewGame(false);
}

function handleToggleTestMode() {
  state.testMode = !state.testMode;
  state.heldBall = false;
  audio.playRelayClick(state.testMode ? 1.25 : 0.9);
  if (state.testMode) {
    backglass.setStatus(
      activeTable.mode === 'pinball'
        ? 'GLASS OFF (TEST MODE): CLICK ANYWHERE ON PLAYFIELD TO DROP A LIVE STEEL BALL!'
        : 'GLASS OFF (TEST MODE): CLICK PLAYFIELD FOR LIVE ROLL OR CLICK ANY HOLE!'
    );
  } else {
    backglass.setStatus('GLASS BACK ON — NORMAL PLAY RESUMED.');
  }
  backglass.updateUI();
}

function handleTestHoleClick(hole) {
  if (hole.occupied) {
    physics.removeTestBallFromHole(hole);
    state.litNumbers.delete(hole.num);
    if (state.lastLitNumber === hole.num) state.lastLitNumber = null;
    state.heldBall = true;
    evaluateWins(state, activeTable);
    audio.playRelayClick(1.1);
    backglass.setStatus(`PICKED UP BALL FROM #${hole.num} — CLICK ANY EMPTY HOLE TO DROP IT (WIN: ${state.currentWin} CR).`);
  } else {
    const wasHeld = state.heldBall;
    physics.placeTestBallInHole(hole);
    state.litNumbers.add(hole.num);
    state.lastLitNumber = hole.num;
    state.heldBall = false;
    evaluateWins(state, activeTable);
    audio.playHoleDrop();
    backglass.setStatus(
      `${wasHeld ? 'MOVED' : 'DROPPED'} BALL INTO #${hole.num}! CURRENT WIN: ${state.currentWin} CR.`
    );
  }
  backglass.updateUI();
}

function handleTestStarClick(st) {
  if (state.litNumbers.has(st.num)) {
    state.litNumbers.delete(st.num);
    backglass.setStatus(`GLASS OFF: UN-SPOTTED #${st.num} (${st.label}).`);
  } else {
    state.litNumbers.add(st.num);
    state.lastLitNumber = st.num;
    audio.playStarSpot();
    backglass.setStatus(`GLASS OFF: SPOTTED #${st.num} (${st.label})!`);
  }
  evaluateWins(state, activeTable);
  backglass.updateUI();
}

function handleTestClearHand() {
  state.heldBall = false;
  audio.playRelayClick(0.85);
  backglass.setStatus('GLASS OFF: BALL REMOVED FROM PLAYFIELD.');
  backglass.updateUI();
}

function handleTestPlayfieldDrop(pt) {
  state.heldBall = false;
  physics.dropLiveTestBallAt(pt.x, pt.y);
}


const tableEditor = createTableEditor({
  state,
  tables: TABLES,
  getActiveTable: () => activeTable,
  audio,
  physics,
  renderer,
  backglass,
  onReloadTable: () => loadActiveTable(activeTable.id),
  onSelectTable: (id) => loadActiveTable(id)
});

initTableSelector({
  tables: TABLES,
  getActiveId: () => activeTable.id,
  onSelectTable: (id) => loadActiveTable(id),
  openModal: (id) => backglass.openModal(id),
  closeModal: (id) => backglass.closeModal(id)
});

bindInputs({
  canvas,
  audio,
  state,
  physics,
  renderer,
  backglass,
  onTestHoleClick: handleTestHoleClick,
  onTestStarClick: handleTestStarClick,
  onTestClearHand: handleTestClearHand,
  onTestPlayfieldDrop: handleTestPlayfieldDrop,
  onToggleTestMode: handleToggleTestMode
});

let lastFrameTime = 0;
let accumulator = 0;
const FIXED_DT = 1 / 60;

function gameLoop(nowMs) {
  if (!lastFrameTime) lastFrameTime = nowMs;
  const elapsed = Math.min(0.05, (nowMs - lastFrameTime) / 1000);
  lastFrameTime = nowMs;
  accumulator += elapsed;

  while (accumulator >= FIXED_DT) {
    physics.update(FIXED_DT);
    accumulator -= FIXED_DT;
  }

  renderer.draw(nowMs);
  requestAnimationFrame(gameLoop);
}

async function boot() {
  backglass.initCreditWheels();
  backglass.applyInclination(state.inclinationDeg);
  backglass.applyLeftRubber(Math.round(state.leftArchRubber * 100));
  await tableEditor.loadSavedTables();
  applyTableOrder(TABLES);
  initTablePrefsWatcher(TABLES);
  loadActiveTable(getStartupTableId(TABLES) || activeTable.id);

  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(() => renderer.resize());
    ro.observe(wrapper);
  }
  requestAnimationFrame(() => renderer.resize());
  requestAnimationFrame(gameLoop);
}

if (document.readyState === 'loading') {
  window.addEventListener('DOMContentLoaded', boot, { once: true });
} else {
  boot();
}
