export const MAGIC_SQUARE_CELLS = [
  [[0, 0], [0, 1], [1, 1], [1, 0]],
  [[0, 3], [0, 4], [1, 4], [1, 3]],
  [[3, 0], [3, 1], [4, 1], [4, 0]],
  [[3, 3], [3, 4], [4, 4], [4, 3]]
];

export function getMagicSquareInfo(r, c) {
  for (let sq = 0; sq < MAGIC_SQUARE_CELLS.length; sq++) {
    const ring = MAGIC_SQUARE_CELLS[sq];
    for (let pos = 0; pos < 4; pos++) {
      if (ring[pos][0] === r && ring[pos][1] === c) {
        return { sq, pos };
      }
    }
  }
  return null;
}

export function createGameState() {
  let savedHigh = 0;
  try {
    savedHigh = parseInt(localStorage.getItem('silverCometHighScore') || '0', 10) || 0;
  } catch (_) {}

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
    squareRotations: [0, 0, 0, 0],
    cardCols: [[], [], [], [], []],
    phase: 'BETTING',
    currentBallShot: false,
    tilted: false,
    tiltMeter: 0,
    inclinationDeg: 0.7,
    leftArchRubber: 0.90,
    testMode: false,
    heldBall: false,
    stopWhenMaxed: true,
    freePlay: false,

    // 1970s Classic Pinball (Non-Bingo) State
    pinballScore: 0,
    highScore: savedHigh,
    pinballBonus: 1,       // 1..10 (x1,000 pts)
    bonusMultiplier: 1,    // 1, 2, 3, or 5
    abcLit: { A: false, B: false, C: false },
    dropTargetsDown: [false, false, false, false, false, false, false, false],
    shootAgain: false,
    countingBonus: false
  };
}

export function generateBingoCard(state, table = null) {
  // Always keep #16 fixed dead-center at (row 2, col 2) on every Bingo table
  const fixedCenter = table?.features?.fixedCenterNum || 16;
  const nums = Array.from({ length: 25 }, (_, i) => i + 1).filter(n => n !== fixedCenter);
  for (let i = nums.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [nums[i], nums[j]] = [nums[j], nums[i]];
  }

  state.cardCols = [[], [], [], [], []];
  let idx = 0;
  for (let c = 0; c < 5; c++) {
    for (let r = 0; r < 5; r++) {
      if (c === 2 && r === 2) {
        state.cardCols[c].push(fixedCenter);
      } else {
        state.cardCols[c].push(nums[idx++]);
      }
    }
  }
  state.colOffsets = [0, 0, 0];
  state.squareRotations = [0, 0, 0, 0];
}

export function getCellNumber(state, r, c, table = null) {
  // #16 is ALWAYS fixed at the center of the cross regardless of Magic Squares or Magic Lines
  if (r === 2 && c === 2) {
    return table?.features?.fixedCenterNum || 16;
  }

  if (table?.features?.magicSquares) {
    const info = getMagicSquareInfo(r, c);
    if (!info) {
      return state.cardCols[c][r];
    }
    const rot = state.squareRotations[info.sq] || 0;
    const origPos = ((info.pos - rot) % 4 + 4) % 4;
    const [origR, origC] = MAGIC_SQUARE_CELLS[info.sq][origPos];
    return state.cardCols[origC][origR];
  }

  // Magic Lines: column 2 (3rd line) slides its 4 non-center numbers around fixed center #16
  if (c === 2) {
    const ringRows = [0, 1, 3, 4];
    const pos = ringRows.indexOf(r);
    const off = state.colOffsets[2] || 0;
    const srcPos = ((pos - off) % 4 + 4) % 4;
    return state.cardCols[2][ringRows[srcPos]];
  }

  // Columns 0 & 1 slide all 5 rows; columns 3 & 4 are fixed
  const off = c < 2 ? (state.colOffsets[c] || 0) : 0;
  const idx = ((r - off) % 5 + 5) % 5;
  return state.cardCols[c][idx];
}

export function evaluateWins(state, table) {
  state.winCells.clear();
  if (state.tilted || table?.mode === 'pinball') {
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
      const num = getCellNumber(state, r, c, table);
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
  if (!table.features.magicLines && !table.features.magicSquares) return false;
  if (state.testMode) return true;
  if (state.tilted || state.magicLinesLevel === 0) return false;
  if (state.phase === 'PAYING') return false;
  if (state.magicLinesLevel === 1) return state.ballsShot < 4;
  if (state.magicLinesLevel === 2) return state.ballsShot < 5;
  return false;
}

export function isAllMaxed(state, table) {
  const oddsMax = state.oddsIndex >= table.oddsSteps.length - 1;
  const hasMagic = Boolean(table.features.magicLines || table.features.magicSquares);
  const magicMax = !hasMagic || state.magicLinesLevel >= 2;
  const starsMax = state.spot25Lit && state.spot10Lit;
  return oddsMax && magicMax && starsMax;
}
