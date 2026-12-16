import { TABLES, DEFAULT_TABLE_ID, getTableById } from '../tables/registry.js';
import { VintageAudioEngine } from './engine/audio.js';
import { createGameState, generateBingoCard, evaluateWins } from './engine/bingoRules.js';
import { createPhysicsEngine } from './engine/physics.js';
import { createPlayfieldRenderer } from './engine/renderer.js';
import { bindInputs } from './engine/input.js';
import { createBackglassUI } from './ui/backglass.js';
import { initTableSelector } from './ui/tableSelector.js';

const audio = new VintageAudioEngine();
const state = createGameState();
let activeTable = getTableById(DEFAULT_TABLE_ID);

const canvas = document.getElementById('playfieldCanvas');
const wrapper = document.getElementById('playfieldWrapper');

let backglass = null;

const physics = createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch: () => backglass.flushPendingBetFlash(),
  onUiUpdate: () => backglass.updateUI(),
  onStatus: (msg) => backglass.setStatus(msg),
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
    // Classic BALL RETURN (free re-shoot)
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

    // Flipper Table OUTHOLE (ball drained between flippers without lighting a number)
    if (hole.isOuthole) {
      audio.playRelayClick(0.7);
      if (state.ballsRemaining > 0) {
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

    // Regular 1-25 Numbered Hole
    audio.playHoleDrop();
    if (!state.tilted) {
      state.litNumbers.add(hole.num);
      state.lastLitNumber = hole.num;
      evaluateWins(state, activeTable);
    }

    if (state.ballsRemaining > 0) {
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
  state.ballsRemaining = 5;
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
  state.phase = 'BETTING';
  state.tilted = false;
  state.tiltMeter = 0;

  physics.resetBalls();
  generateBingoCard(state, activeTable);
  physics.spawnBallInLane();
  audio.playRelayClick(0.95);
  const feat = activeTable.features?.flippers
    ? 'FLIPPER BINGO (Z & / OR FLIP BUTTONS)'
    : (activeTable.features?.magicSquares ? 'MAGIC SQUARES' : 'MAGIC LINES');
  backglass.setStatus(`NEW GAME! ${feat} — BET / ADVANCE (1 CR) OR SHOOT!`);
  backglass.updateUI();
}

backglass = createBackglassUI({
  state,
  getTable: () => activeTable,
  audio,
  physics,
  onStartNewGame: startNewGame
});

function loadActiveTable(tableId) {
  activeTable = getTableById(tableId);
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
    backglass.setStatus('GLASS OFF (TEST MODE): CLICK EMPTY HOLE TO DROP BALL, OR OCCUPIED HOLE TO PICK UP & MOVE!');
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

function boot() {
  backglass.initCreditWheels();
  backglass.applyInclination(state.inclinationDeg);
  backglass.applyLeftRubber(Math.round(state.leftArchRubber * 100));
  loadActiveTable(activeTable.id);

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
