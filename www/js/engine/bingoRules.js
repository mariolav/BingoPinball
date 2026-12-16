export function createGameState() {
  return {
    credits: 15,
    displayedCredits: 15,
    gamesPlayed: 1,
    ballsRemaining: 5,
    ballsShot: 0,
    extraBallsAwarded: 0,
    extraBallAttempts: 0,
    oddsIndex: 0,
    magicLinesLevel: 0,
    spot25Lit: false,
    spot10Lit: false,
    litNumbers: new Set(),
    lastLitNumber: null,
    winCells: new Set(),
    currentWin: 0,
    colOffsets: [0, 0, 0],
    cardCols: [[], [], [], [], []],
    phase: 'BETTING',
    currentBallShot: false,
    tilted: false,
    tiltMeter: 0,
    inclinationDeg: 0.7,
    leftArchRubber: 0.90,     // 0.0 (tight/bouncy) .. 1.0 (loose/soft billiard rebound)
    testMode: false,          // "Glass Off" operator test mode
    heldBall: false,          // True when user picked up a ball from a hole in test mode
    stopWhenMaxed: true,
    freePlay: false
  };
}

export function generateBingoCard(state) {
  const nums = Array.from({ length: 25 }, (_, i) => i + 1);
  for (let i = nums.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [nums[i], nums[j]] = [nums[j], nums[i]];
  }
  state.cardCols = [[], [], [], [], []];
  for (let c = 0; c < 5; c++) {
    for (let r = 0; r < 5; r++) {
      state.cardCols[c].push(nums[c * 5 + r]);
    }
  }
  state.colOffsets = [0, 0, 0];
}

export function getCellNumber(state, r, c) {
  const off = c < 3 ? state.colOffsets[c] : 0;
  const idx = ((r - off) % 5 + 5) % 5;
  return state.cardCols[c][idx];
}

export function evaluateWins(state, table) {
  state.winCells.clear();
  if (state.tilted) {
    state.currentWin = 0;
    return;
  }

  const lines = [];
  for (let r = 0; r < 5; r++) lines.push([[r,0],[r,1],[r,2],[r,3],[r,4]]);
  for (let c = 0; c < 5; c++) lines.push([[0,c],[1,c],[2,c],[3,c],[4,c]]);
  lines.push([[0,0],[1,1],[2,2],[3,3],[4,4]]);
  lines.push([[0,4],[1,3],[2,2],[3,1],[4,0]]);

  let totalWin = 0;
  const mult = table.oddsSteps[state.oddsIndex];

  for (const line of lines) {
    let run = [];
    for (let i = 0; i < line.length; i++) {
      const [r, c] = line[i];
      const num = getCellNumber(state, r, c);
      if (state.litNumbers.has(num)) {
        run.push(`${r},${c}`);
      } else {
        if (run.length >= 3) {
          totalWin += table.payouts[run.length] * mult;
          run.forEach(k => state.winCells.add(k));
        }
        run = [];
      }
    }
    if (run.length >= 3) {
      totalWin += table.payouts[run.length] * mult;
      run.forEach(k => state.winCells.add(k));
    }
  }

  state.currentWin = totalWin;
}

export function areKnobsUnlocked(state, table) {
  if (!table.features.magicLines) return false;
  if (state.testMode) return true; // Always allow sliding columns in Glass-Off Test Mode
  if (state.tilted || state.magicLinesLevel === 0) return false;
  if (state.phase === 'PAYING') return false;
  if (state.magicLinesLevel === 1) return state.ballsShot < 4;
  if (state.magicLinesLevel === 2) return state.ballsShot < 5;
  return false;
}

export function isAllMaxed(state, table) {
  const oddsMax = state.oddsIndex >= table.oddsSteps.length - 1;
  const magicMax = !table.features.magicLines || state.magicLinesLevel >= 2;
  const starsMax = state.spot25Lit && state.spot10Lit;
  return oddsMax && magicMax && starsMax;
}
