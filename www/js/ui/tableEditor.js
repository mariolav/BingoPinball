import {
  findWallAt,
  toggleSpringWall,
  springLogReset,
  springLog,
  getSpringLogText,
  checkPreviousSpringCrash,
  dumpPreviousSpringLog
} from '../engine/springRail.js';

function distToSegment(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1;
  const vy = y2 - y1;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 0.0001) return Math.hypot(px - x1, py - y1);
  let t = ((px - x1) * vx + (py - y1) * vy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy));
}


function distToWall(px, py, w) {
  if (!w) return Infinity;
  if (typeof w.cx === 'number' && typeof w.cy === 'number') {
    let minD = Infinity;
    let ax = w.x1, ay = w.y1;
    const STEPS = 8;
    for (let i = 1; i <= STEPS; i++) {
      const t = i / STEPS;
      const u = 1 - t;
      const bx = u * u * w.x1 + 2 * u * t * w.cx + t * t * w.x2;
      const by = u * u * w.y1 + 2 * u * t * w.cy + t * t * w.y2;
      const d = distToSegment(px, py, ax, ay, bx, by);
      if (d < minD) minD = d;
      ax = bx; ay = by;
    }
    return minD;
  }
  return distToSegment(px, py, w.x1, w.y1, w.x2, w.y2);
}

function pointInTriangle(px, py, ax, ay, bx, by, cx, cy) {
  const d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by);
  const d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy);
  const d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay);
  const hasNeg = (d1 < 0) || (d2 < 0) || (d3 < 0);
  const hasPos = (d1 > 0) || (d2 > 0) || (d3 > 0);
  return !(hasNeg && hasPos);
}

const MAX_DROP_TARGETS = 8;

const VECTOR_BG_PRESETS = {
  sofiaTigerSoccer: {
    name: 'SOFIA TIGER SOCCER',
    glassBg: 'linear-gradient(180deg, #1b5e20 0%, #2e7d32 45%, #e65100 84%, #4e2204 100%)',
    marqueeBg: 'linear-gradient(180deg, #ff8f00 0%, #e65100 55%, #8c2d04 100%)',
    bgGradient: [[0, '#2e7d32'], [0.48, '#388e3c'], [0.78, '#f57c00'], [1, '#bf360c']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 420, r: 580, rays: 20, colorA: 'rgba(255,243,176,0.16)', colorB: 'rgba(14,56,22,0.10)' },
      // Soccer pitch center circle & halfway line
      { type: 'circle', x: 214, y: 420, r: 78, fill: 'rgba(255,255,255,0.06)', stroke: 'rgba(255,255,255,0.45)', lineWidth: 2.5 },
      { type: 'rect', x: 214, y: 420, w: 360, h: 3, r: 1, fill: 'rgba(255,255,255,0.38)' },
      // Playful tiger stripes along left & right borders
      { type: 'ellipse', x: 46, y: 210, rx: 28, ry: 7, rot: 0.25, fill: '#261408' },
      { type: 'ellipse', x: 44, y: 260, rx: 32, ry: 7, rot: 0.18, fill: '#261408' },
      { type: 'ellipse', x: 48, y: 312, rx: 26, ry: 7, rot: 0.22, fill: '#261408' },
      { type: 'ellipse', x: 382, y: 210, rx: 28, ry: 7, rot: -0.25, fill: '#261408' },
      { type: 'ellipse', x: 384, y: 260, rx: 32, ry: 7, rot: -0.18, fill: '#261408' },
      { type: 'ellipse', x: 380, y: 312, rx: 26, ry: 7, rot: -0.22, fill: '#261408' },
      // Cute golden tiger face badge in center-upper playfield
      { type: 'circle', x: 184, y: 272, r: 14, fill: '#ff9800', stroke: '#3e1f08', lineWidth: 2 },
      { type: 'circle', x: 244, y: 272, r: 14, fill: '#ff9800', stroke: '#3e1f08', lineWidth: 2 },
      { type: 'circle', x: 214, y: 306, r: 38, fill: '#ffa726', stroke: '#3e1f08', lineWidth: 2.5 },
      { type: 'ellipse', x: 214, y: 318, rx: 20, ry: 14, fill: '#fff3e0' },
      { type: 'circle', x: 200, y: 298, r: 4.5, fill: '#261408' },
      { type: 'circle', x: 228, y: 298, r: 4.5, fill: '#261408' },
      { type: 'polygon', pts: [[208, 311], [220, 311], [214, 318]], fill: '#d84315' },
      // Classic black & white soccer ball in center circle
      { type: 'circle', x: 214, y: 420, r: 28, fill: '#ffffff', stroke: '#1b2631', lineWidth: 2.5 },
      { type: 'polygon', pts: [[214, 408], [225, 416], [221, 429], [207, 429], [203, 416]], fill: '#1b2631' },
      // Sparkling stars & Sofia banner
      { type: 'stars', fill: '#fff59d', pts: [[92, 92, 7], [214, 58, 9], [336, 92, 7], [96, 510, 6], [332, 510, 6]] },
      { type: 'text', x: 214, y: 368, text: 'SOFIA TIGER GOAL!', size: 15, fill: '#fff59d', stroke: '#4e2204' }
    ]
  },
  goldVault: {
    name: 'GOLD VAULT',
    glassBg: 'linear-gradient(180deg, #0b2b1d 0%, #165438 45%, #0f3825 80%, #061a11 100%)',
    marqueeBg: 'linear-gradient(180deg, #d99b18 0%, #996408 55%, #543403 100%)',
    bgGradient: [[0, '#0f3624'], [0.45, '#1b5c3e'], [0.85, '#133b2a'], [1, '#091f16']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 445, r: 560, rays: 24, colorA: 'rgba(255,224,110,0.12)', colorB: 'rgba(0,0,0,0.08)' },
      { type: 'radial', cx: 148, cy: 105, r: 95, stops: [[0, 'rgba(255,210,70,0.45)'], [1, 'rgba(0,0,0,0)']] },
      { type: 'arc', cx: 214, cy: 230, r: 122, start: -2.4, end: -0.7, stroke: 'rgba(255,218,112,0.35)', lineWidth: 18 },
      { type: 'vaultDial', x: 214, y: 445, r: 66 },
      { type: 'goldStack', x: 84, y: 482, rot: -0.18 },
      { type: 'goldStack', x: 344, y: 482, rot: 0.18 },
      { type: 'chevrons', x: 86, y: 295, rot: -0.22, count: 5, step: 15, fill: '#ffbe3b' },
      { type: 'chevrons', x: 342, y: 295, rot: 0.22, count: 5, step: 15, fill: '#ffbe3b' },
      { type: 'stars', fill: '#ffe57f', pts: [[92, 92, 6], [336, 92, 6], [214, 58, 7], [68, 370, 5], [360, 370, 5]] },
      { type: 'text', x: 214, y: 342, text: 'GOLD VAULT', size: 15, fill: '#ffe57f', stroke: '#0a2417' }
    ]
  },
  redRocket: {
    name: 'RED ROCKET',
    glassBg: 'linear-gradient(180deg, #2b0912 0%, #781322 48%, #102542 84%, #081224 100%)',
    marqueeBg: 'linear-gradient(180deg, #d93829 0%, #991810 55%, #590a06 100%)',
    bgGradient: [[0, '#c73232'], [0.48, '#a82228'], [0.85, '#19355c'], [1, '#0e1d36']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 480, r: 560, rays: 20, colorA: 'rgba(255,240,190,0.14)', colorB: 'rgba(15,28,58,0.12)' },
      { type: 'circle', x: 214, y: 475, r: 84, fill: 'rgba(18,38,72,0.55)', stroke: '#ffe588', lineWidth: 2.5 },
      { type: 'planet', x: 96, y: 186, r: 16, rot: -0.35, colorA: '#ffd166', colorB: '#e76f51', ringColor: '#fff3b0' },
      { type: 'rocket', x: 214, y: 448, rot: 0, scale: 1.55, bodyColor: '#f4f1de', finColor: '#e63946', windowColor: '#48d6f0' },
      { type: 'stars', fill: '#ffffff', pts: [[74, 88, 6], [140, 58, 5], [288, 58, 5], [354, 88, 6], [64, 340, 6], [364, 340, 6], [108, 536, 5], [320, 536, 5]] },
      { type: 'text', x: 214, y: 356, text: 'BLAST OFF', size: 14, fill: '#fff3b0', stroke: '#4a0c12' }
    ]
  },
  blueRocket: {
    name: 'BLUE ROCKET',
    glassBg: 'linear-gradient(180deg, #0b1e3d 0%, #16407a 46%, #8f1d2c 84%, #3d0912 100%)',
    marqueeBg: 'linear-gradient(180deg, #1d5fa8 0%, #0f3666 55%, #071c38 100%)',
    bgGradient: [[0, '#102b54'], [0.55, '#19457d'], [0.88, '#9e232e'], [1, '#5c1018']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 260, r: 560, rays: 22, colorA: 'rgba(110,230,255,0.12)', colorB: 'rgba(0,0,0,0.08)' },
      { type: 'radial', cx: 214, cy: 230, r: 110, stops: [[0, 'rgba(72,214,240,0.34)'], [1, 'rgba(0,0,0,0)']] },
      { type: 'planet', x: 328, y: 176, r: 15, rot: 0.32, colorA: '#6ef3ff', colorB: '#1d6f8a', ringColor: '#ffe588' },
      { type: 'rocket', x: 214, y: 454, rot: 0, scale: 1.5, bodyColor: '#eef6fc', finColor: '#ffcf54', windowColor: '#e63946' },
      { type: 'arrow', x: 96, y: 382, rot: -0.45, scale: 1.1, fill: '#ffe588', stroke: '#0c1c36' },
      { type: 'arrow', x: 332, y: 382, rot: 0.45, scale: 1.1, fill: '#ffe588', stroke: '#0c1c36' },
      { type: 'stars', fill: '#fff3b0', pts: [[82, 92, 6], [214, 52, 7], [346, 92, 6], [70, 290, 5], [358, 290, 5]] }
    ]
  },
  neonCyber: {
    name: 'NEON CYBER',
    glassBg: 'linear-gradient(180deg, #120426 0%, #3a0b5e 48%, #7a145c 82%, #14041f 100%)',
    marqueeBg: 'linear-gradient(180deg, #d9269d 0%, #7a0f66 55%, #380536 100%)',
    bgGradient: [[0, '#0d041f'], [0.48, '#280a4a'], [0.82, '#5c1054'], [1, '#1a0624']],
    shapes: [
      { type: 'radial', cx: 214, cy: 250, r: 130, stops: [[0, 'rgba(255,70,210,0.38)'], [1, 'rgba(0,0,0,0)']] },
      { type: 'circle', x: 214, y: 465, r: 78, fill: 'rgba(18,6,42,0.7)', stroke: '#38e8ff', lineWidth: 3 },
      { type: 'circle', x: 214, y: 465, r: 54, stroke: '#ff47c2', lineWidth: 2.2 },
      { type: 'arc', cx: 214, cy: 245, r: 118, start: -2.5, end: -0.64, stroke: '#38e8ff', lineWidth: 5 },
      { type: 'chevrons', x: 100, y: 390, rot: -0.35, count: 4, step: 14, fill: '#38e8ff' },
      { type: 'chevrons', x: 328, y: 390, rot: 0.35, count: 4, step: 14, fill: '#ff47c2' },
      { type: 'stars', fill: '#7df9ff', pts: [[76, 86, 6], [160, 54, 5], [268, 54, 5], [352, 86, 6], [214, 465, 16]] },
      { type: 'text', x: 214, y: 358, text: 'HYPERDRIVE', size: 15, fill: '#7df9ff', stroke: '#240538' }
    ]
  }
};

const PRESET_THEMES = [
  { id: 'default', name: 'DEFAULT', customTheme: null, hideBgArt: false },
  { id: 'clean', name: 'CLEAN', customTheme: null, hideBgArt: true },
  {
    id: 'cosmic',
    name: 'COSMIC',
    hideBgArt: false,
    customTheme: {
      name: 'COSMIC',
      pattern: 'sunburst',
      skyTop: '#0b0624', skyBot: '#311068',
      bodyTop: '#160936', bodyMid: '#2e1163', bodyBot: '#e85d75',
      accent: '#7df9ff',
      glassBg: 'linear-gradient(180deg, #0d0726 0%, #2b1063 46%, #4a156e 78%, #140624 100%)',
      marqueeBg: 'linear-gradient(180deg, #b81d68 0%, #6e0f4c 55%, #38072b 100%)'
    }
  },
  {
    id: 'vegas',
    name: 'VEGAS',
    hideBgArt: false,
    customTheme: {
      name: 'VEGAS',
      pattern: 'diamonds',
      skyTop: '#1c1204', skyBot: '#663c08',
      bodyTop: '#291506', bodyMid: '#6e1414', bodyBot: '#f0b835',
      accent: '#ffe57f',
      glassBg: 'linear-gradient(180deg, #2e1206 0%, #751812 45%, #4a0e0a 78%, #1c0704 100%)',
      marqueeBg: 'linear-gradient(180deg, #d98218 0%, #994d08 55%, #542603 100%)'
    }
  },
  {
    id: 'emerald',
    name: 'EMERALD',
    hideBgArt: false,
    customTheme: {
      name: 'EMERALD',
      pattern: 'chevrons',
      skyTop: '#041f18', skyBot: '#0f5c48',
      bodyTop: '#072e24', bodyMid: '#12634d', bodyBot: '#d9b44a',
      accent: '#6dffb3',
      glassBg: 'linear-gradient(180deg, #05261e 0%, #0f5c47 45%, #093b2e 78%, #031712 100%)',
      marqueeBg: 'linear-gradient(180deg, #1b8c5a 0%, #0f5c3a 55%, #06301d 100%)'
    }
  },
  {
    id: 'ocean',
    name: 'OCEAN',
    hideBgArt: false,
    customTheme: {
      name: 'OCEAN',
      pattern: 'rings',
      skyTop: '#051937', skyBot: '#004d7a',
      bodyTop: '#072247', bodyMid: '#006d8f', bodyBot: '#4fd1c5',
      accent: '#a8f9ff',
      glassBg: 'linear-gradient(180deg, #051937 0%, #004d7a 48%, #003459 80%, #031124 100%)',
      marqueeBg: 'linear-gradient(180deg, #0077b6 0%, #023e8a 55%, #03045e 100%)'
    }
  }
];

function generateProceduralTheme() {
  const hue1 = Math.floor(Math.random() * 360);
  const hue2 = (hue1 + 38 + Math.floor(Math.random() * 55)) % 360;
  const accentHue = (hue1 + 165 + Math.floor(Math.random() * 40)) % 360;
  const patterns = ['sunburst', 'diamonds', 'chevrons', 'rings'];
  const pattern = patterns[Math.floor(Math.random() * patterns.length)];
  const tag = `GEN-${String(hue1).padStart(3, '0')}`;

  return {
    name: tag,
    pattern,
    skyTop: `hsl(${hue1}, 62%, 11%)`,
    skyBot: `hsl(${hue1}, 58%, 28%)`,
    bodyTop: `hsl(${hue1}, 55%, 15%)`,
    bodyMid: `hsl(${hue2}, 52%, 26%)`,
    bodyBot: `hsl(${accentHue}, 64%, 48%)`,
    accent: `hsl(${accentHue}, 92%, 74%)`,
    glassBg: `linear-gradient(180deg, hsl(${hue1}, 60%, 14%) 0%, hsl(${hue2}, 54%, 26%) 46%, hsl(${hue1}, 58%, 18%) 80%, hsl(${hue1}, 65%, 9%) 100%)`,
    marqueeBg: `linear-gradient(180deg, hsl(${hue2}, 70%, 38%) 0%, hsl(${hue2}, 72%, 24%) 55%, hsl(${hue2}, 75%, 14%) 100%)`
  };
}

const ITEM_DESCRIPTIONS = {
  post: 'Deflection rubber post/pin. Bounces the ball and can award custom points.',
  popBumper: 'Active solenoid bumper — kicks ball hard in all directions & scores on hit.',
  standupCorner: 'Standup Housing Corner — drag yellow front corners to aim targets, or purple back corners to mold against walls!',
  standupTarget: 'Standup Target in 2-bolt housing — firm bounce + 500 PTS (1,000 when lit)!',
  dropTarget: 'Numbered drop target (max 8 to fit Backglass). Clear bank for 5,000 + Extra Ball!',
  rolloverStar: 'Rollover Star — scores HIT points when unlit or LIT points when glowing!',
  textItem: 'Playfield Text Decal — display-only by default (HIT: 0), or set HIT > 0 to score!',
  saucer: 'Kickout saucer hole — catches ball, awards points + bonus, then kicks back out.',
  spinner: 'Whirring orbit spinner — spins fast when ripped and scores on every half-turn.',
  rollover: 'Top A-B-C lane rollover — light all 3 to boost your End-of-Ball Bonus Multiplier!',
  outlane: 'Side outlane rollover — Left outlane has a 1x-per-ball Kickback Ejector save!',
  star: 'Bingo Star Spot — rolling over when lit spots #25 or #10 free on the Bingo Card.',
  wallLine: 'Chrome guide rail — directs the ball cleanly along lanes and funnels.',
  wallEnd: 'Chrome guide rail endpoint — drag to change angle or length.',
  slingBody: 'Triangular slingshot kicker — snaps ball diagonally across the lower playfield.',
  flipper: 'Mechanical Flipper — drag anywhere to move, use ➖ / ➕ to resize length, or Align & =Size!',
  slingCorner: 'Slingshot corner — drag to reshape the kicker and its attached back walls.',
  coverCurve: 'Apron Drop Curve — drag DOWN/UP (or ↑/↓ keys) to curve around BALL RETURN / OUTHOLE!',
  wallCurve: 'Guide Line Curve Handle — drag to bend this chrome rail into a smooth curve!',
  coverPt: 'Apron Cover Corner — drag to sculpt the brass edge around your drain rails & outhole!',
  helpCard: 'Help / Instruction Card — drag anywhere on the apron, resize with ➖ / ➕, or align!',
  bingoHole: 'Bingo Number Hole (1-25) — drag to rearrange, Arrow keys 1px, or ⊞ ALIGN! (Cannot delete; always 25 holes)',
  returnHole: 'Ball Return / Outhole Pocket — drag to reposition anywhere on the lower playfield!',
  bgBottom: 'Bottom Apron Cover — drag UP/DOWN to adjust height, or toggle 🛡️ COVER: ON/OFF!'
};

export function createTableEditor({
  state,
  tables = [],
  getActiveTable,
  getTable,
  physics,
  renderer,
  audio,
  backglass,
  onReloadTable,
  onSelectTable,
  onTablesChanged
}) {
  dumpPreviousSpringLog();
  checkPreviousSpringCrash();
  let active = false;
  let activeTool = 'move';
  let selected = null;
  let dragging = null;
  let holdingTestBall = false;
  let wallStart = null;
  let snapKeyHeld = false;
  let preDragSnapshot = null;
  let lastKeyUndoTs = 0;
  const undoStack = [];
  const MAX_UNDO = 40;
  let pointerPt = { x: -999, y: -999 };
  let themePresetIdx = 0;

  // Multi-select Alignment & Same-Size state
  let alignMode = false;
  let alignDir = 'top';
  let alignSelection = [];

  let sizeMode = false;
  let sizeRule = 'first'; // 'first' | 'avg' | 'min' | 'max'
  let sizeSelection = [];

  const barEl = document.getElementById('tableEditorBar');
  const alignBarEl = document.getElementById('edAlignBar');
  const alignBtn = document.getElementById('edAlignBtn');
  const alignCountEl = document.getElementById('edAlignCount');
  const sizeBarEl = document.getElementById('edSizeBar');
  const sizeBtn = document.getElementById('edSizeBtn');
  const sizeCountEl = document.getElementById('edSizeCount');
  const toggleBtn = document.getElementById('btnEditMode');
  const undoBtn = document.getElementById('edUndoBtn');
  const saveModal = document.getElementById('saveTableModal');
  const resetModal = document.getElementById('resetConfirmModal');
  const resetConfirmMsg = document.getElementById('resetConfirmMsg');
  const saveNameInput = document.getElementById('saveTableNameInput');

  const previewCanvas = document.getElementById('edPreviewCanvas');
  const selLabelEl = document.getElementById('edSelLabel');
  const dupBtn = document.getElementById('edDupBtn');
  const shrinkBtn = document.getElementById('edShrinkBtn');
  const growBtn = document.getElementById('edGrowBtn');
  const hitPtsInput = document.getElementById('edHitPts');
  const litPtsInput = document.getElementById('edLitPts');
  const toggleLitBtn = document.getElementById('edToggleLitBtn');
  const toggleSpringBtn = document.getElementById('edToggleSpringBtn');
  const labelTextInput = document.getElementById('edLabelText');
  const zoomBtn = document.getElementById('edZoomBtn');
  const toggleCoverBtn = document.getElementById('edToggleCoverBtn');
  const apronStyleBtn = document.getElementById('edApronStyleBtn');
  const APRON_STYLES = ['classic', 'match', 'stars', 'ruby', 'emerald', 'chrome'];
  let zoomMode = 'off';
  const ZOOM_CYCLE = ['off', 'bottom', 'mid', 'top'];
  const ZOOM_LABELS = { off: '🔍 ZOOM: 1X', bottom: '🔍 ZOOM: BOT', mid: '🔍 ZOOM: MID', top: '🔍 ZOOM: TOP' };
  const genThemeBtn = document.getElementById('edGenThemeBtn');
  const cycleThemeBtn = document.getElementById('edCycleThemeBtn');

  function resolveTable() {
    if (typeof getActiveTable === 'function') return getActiveTable();
    if (typeof getTable === 'function') return getTable();
    if (physics && typeof physics.getTable === 'function') return physics.getTable();
    return null;
  }

  function getGeom() {
    const t = resolveTable();
    return t ? t.geometry : null;
  }

  function clampPlayfield(x, y) {
    return {
      x: Math.round(Math.max(24, Math.min(416, x))),
      y: Math.round(Math.max(26, Math.min(710, y)))
    };
  }

  function defaultCoverPts(baseY = null) {
    if (typeof baseY === 'number') {
      const notchY = Math.max(baseY + 42, 712);
      const shoulderY = Math.min(baseY + 26, notchY - 6);
      return [
        { x: 22, y: baseY },
        { x: 126, y: shoulderY },
        { x: 192, y: notchY },
        { x: 236, y: notchY },
        { x: 302, y: shoulderY },
        { x: 418, y: baseY }
      ];
    }
    return [
      { x: 22, y: 604 },
      { x: 122, y: 670 },
      { x: 192, y: 712 },
      { x: 236, y: 712 },
      { x: 306, y: 670 },
      { x: 418, y: 604 }
    ];
  }


  function captureTableSnapshot() {
    const t = resolveTable();
    if (!t || !t.geometry) return null;
    return JSON.stringify({
      geometry: t.geometry,
      hideBgArt: Boolean(t.hideBgArt),
      customTheme: t.customTheme || null,
      vectorBg: t.vectorBg || null,
      svgBg: t.svgBg || null
    });
  }

  function updateUndoButton() {
    if (!undoBtn) return;
    undoBtn.disabled = undoStack.length === 0;
    undoBtn.textContent = undoStack.length > 0 ? `↩ UNDO (${undoStack.length})` : '↩ UNDO';
  }

  function pushUndo(explicitSnap = null) {
    const snap = explicitSnap || captureTableSnapshot();
    if (!snap) return;
    if (undoStack.length > 0 && undoStack[undoStack.length - 1] === snap) return;
    undoStack.push(snap);
    if (undoStack.length > MAX_UNDO) undoStack.shift();
    updateUndoButton();
  }

  function performUndo() {
    const t = resolveTable();
    if (!t || undoStack.length === 0) {
      backglass.setStatus('↩ NOTHING TO UNDO.');
      return;
    }
    try {
      const snap = JSON.parse(undoStack.pop());
      t.geometry = snap.geometry;
      t.hideBgArt = Boolean(snap.hideBgArt);
      t.customTheme = snap.customTheme || null;
      t.vectorBg = snap.vectorBg || null;
      t.svgBg = snap.svgBg || null;
      selected = null;
      dragging = null;
      wallStart = null;
      syncLiveTable();
      updateUndoButton();
      backglass.setStatus(`↩ UNDONE! (${undoStack.length} STEP${undoStack.length === 1 ? '' : 'S'} LEFT IN HISTORY)`);
    } catch (err) {
      backglass.setStatus(`UNDO ERROR: ${err.message}`);
    }
  }

  function snapPointTo15Deg(anchorX, anchorY, targetX, targetY) {
    const dx = targetX - anchorX;
    const dy = targetY - anchorY;
    const dist = Math.hypot(dx, dy);
    if (dist < 2) return clampPlayfield(targetX, targetY);
    const step = Math.PI / 12; // 15 degrees
    const snappedAngle = Math.round(Math.atan2(dy, dx) / step) * step;
    return clampPlayfield(
      anchorX + Math.cos(snappedAngle) * dist,
      anchorY + Math.sin(snappedAngle) * dist
    );
  }


  // v3.9.11 Moldable 1/2/3-Target Standup Bank Geometry Helpers (4 corners: FL, FR, BR, BL)
  function ensureStandupPts(su) {
    if (!su) return [];
    if (Array.isArray(su.pts) && su.pts.length === 4) return su.pts;
    const cx = Number.isFinite(su.x) ? su.x : 214;
    const cy = Number.isFinite(su.y) ? su.y : 300;
    const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
    const r = su.r || 10;
    const halfW = count === 1 ? r * 1.45 : (count === 2 ? r * 2.35 : r * 3.25);
    const frontD = r * 0.55;
    const backD = r * 1.05;
    const rot = su.rot || 0;
    const cos = Math.cos(rot);
    const sin = Math.sin(rot);
    const rotPt = (lx, ly) => ({
      x: Math.round((cx + lx * cos - ly * sin) * 10) / 10,
      y: Math.round((cy + lx * sin + ly * cos) * 10) / 10
    });
    su.count = count;
    su.pts = [
      rotPt(-halfW, frontD),
      rotPt(halfW, frontD),
      rotPt(halfW * 0.92, -backD),
      rotPt(-halfW * 0.92, -backD)
    ];
    syncStandupCenter(su);
    return su.pts;
  }

  function syncStandupCenter(su) {
    if (!su || !Array.isArray(su.pts) || su.pts.length !== 4) return;
    su.x = Math.round((su.pts[0].x + su.pts[1].x + su.pts[2].x + su.pts[3].x) / 4);
    su.y = Math.round((su.pts[0].y + su.pts[1].y + su.pts[2].y + su.pts[3].y) / 4);
  }

  function pointInQuad(px, py, pts) {
    if (!Array.isArray(pts) || pts.length !== 4) return false;
    return pointInTriangle(px, py, pts[0].x, pts[0].y, pts[1].x, pts[1].y, pts[2].x, pts[2].y)
      || pointInTriangle(px, py, pts[0].x, pts[0].y, pts[2].x, pts[2].y, pts[3].x, pts[3].y);
  }


  // === v3.9.15 Persistent Item Lock & Unified Item Searcher (Pills + ◀/▶) ===
  function isRefLocked(ref) {
    if (!ref) return false;
    const g = getGeom();
    if (!g) return false;
    if (ref.kind === 'coverPt' || ref.kind === 'bgBottom' || ref.kind === 'coverCurve') {
      return Boolean(g.bottomCover && g.bottomCover.locked);
    }
    const obj = getItemByRef(ref);
    return Boolean(obj && obj.locked);
  }

  function setRefLocked(ref, lockedVal) {
    if (!ref) return false;
    const g = getGeom();
    if (!g) return false;
    if (ref.kind === 'coverPt' || ref.kind === 'bgBottom' || ref.kind === 'coverCurve') {
      const bc = ensureBottomCover();
      if (bc) bc.locked = Boolean(lockedVal);
      return true;
    }
    const obj = getItemByRef(ref);
    if (!obj) return false;
    obj.locked = Boolean(lockedVal);
    return true;
  }

  function setAllItemsLocked(lockedVal) {
    const g = getGeom();
    if (!g) return 0;
    pushUndo();
    let count = 0;
    const arrays = [
      g.standupTargets, g.slingshots, g.textItems, g.flippers,
      g.popBumpers, g.dropTargets, g.rolloverStars, g.rolloverLanes,
      g.outlanes, g.starTargets, g.apronCards, g.wallSegments, g.posts, g.holes
    ];
    for (const arr of arrays) {
      if (!Array.isArray(arr)) continue;
      for (const it of arr) {
        if (it && typeof it === 'object') {
          it.locked = Boolean(lockedVal);
          count++;
        }
      }
    }
    if (g.saucer) { g.saucer.locked = Boolean(lockedVal); count++; }
    if (g.spinner) { g.spinner.locked = Boolean(lockedVal); count++; }
    if (g.returnHole) { g.returnHole.locked = Boolean(lockedVal); count++; }
    if (g.bottomCover) { g.bottomCover.locked = Boolean(lockedVal); count++; }
    syncLiveTable(false);
    backglass.setStatus(
      lockedVal
        ? `🔒 Locked all ${count} items on table — click Save to keep!`
        : `🔓 Unlocked all ${count} items on table!`
    );
    return count;
  }

  // Build unified list of all table objects (Slingshot = 1 item, Standup Bank = 1 item)
  function getUnifiedTableItems() {
    const g = getGeom();
    if (!g) return [];
    const list = [];
    const shortTxt = (s) => {
      const clean = String(s || '').replace(/\/n|\\n/gi, ' ').trim();
      return clean.length > 12 ? clean.slice(0, 11) + '…' : clean;
    };

    (g.standupTargets || []).forEach((su, i) => {
      const lbl = shortTxt(su.label);
      list.push({
        kind: 'standupTarget', index: i, locked: Boolean(su.locked),
        pill: `🧱 SU${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'standup'
      });
    });
    (g.textItems || []).forEach((ti, i) => {
      const lbl = shortTxt(ti.text);
      list.push({
        kind: 'textItem', index: i, locked: Boolean(ti.locked),
        pill: `🔤 T${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'text'
      });
    });
    (g.slingshots || []).forEach((sl, i) => {
      const lbl = shortTxt(sl.label);
      list.push({
        kind: 'slingBody', index: i, locked: Boolean(sl.locked),
        pill: `📐 SL${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'sling'
      });
    });
    (g.flippers || []).forEach((fl, i) => {
      list.push({
        kind: 'flipper', index: i, locked: Boolean(fl.locked),
        pill: `⚡ FL${i + 1}`,
        cat: 'flipper'
      });
    });
    (g.popBumpers || []).forEach((pb, i) => {
      const lbl = shortTxt(pb.label);
      list.push({
        kind: 'popBumper', index: i, locked: Boolean(pb.locked),
        pill: `💥 P${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'pop'
      });
    });
    (g.dropTargets || []).forEach((dt, i) => {
      const lbl = shortTxt(dt.label);
      list.push({
        kind: 'dropTarget', index: i, locked: Boolean(dt.locked),
        pill: `🎯 D${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'drop'
      });
    });
    if (g.saucer) {
      const lbl = shortTxt(g.saucer.label);
      list.push({
        kind: 'saucer', index: 0, locked: Boolean(g.saucer.locked),
        pill: `🕳️ SAUCER${lbl ? ` "${lbl}"` : ''}`,
        cat: 'saucer'
      });
    }
    if (g.spinner) {
      list.push({ kind: 'spinner', index: 0, locked: Boolean(g.spinner.locked), pill: '🌀 SPIN', cat: 'spinner' });
    }
    (g.rolloverStars || []).forEach((rs, i) => {
      list.push({ kind: 'rolloverStar', index: i, locked: Boolean(rs.locked), pill: `⭐ ST${i + 1}`, cat: 'star' });
    });
    (g.rolloverLanes || []).forEach((rl, i) => {
      list.push({ kind: 'rollover', index: i, locked: Boolean(rl.locked), pill: `🅰️ ${rl.label || (i + 1)}`, cat: 'lane' });
    });
    (g.outlanes || []).forEach((ol, i) => {
      list.push({ kind: 'outlane', index: i, locked: Boolean(ol.locked), pill: `⚡ OUT${i + 1}`, cat: 'lane' });
    });
    (g.apronCards || []).forEach((card, i) => {
      list.push({ kind: 'helpCard', index: i, locked: Boolean(card.locked), pill: `📋 HELP${i + 1}`, cat: 'card' });
    });
    (g.wallSegments || []).forEach((w, i) => {
      const lbl = shortTxt(w.label);
      list.push({
        kind: 'wallLine', index: i, locked: Boolean(w.locked),
        pill: `${w.isSpring ? '〰️' : '📏'} W${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'wall'
      });
    });
    (g.posts || []).forEach((p, i) => {
      const lbl = shortTxt(p.label);
      list.push({
        kind: 'post', index: i, locked: Boolean(p.locked),
        pill: `${p.color === 'red' ? '🔴' : '🟡'} PIN${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'post'
      });
    });
    return list;
  }

  function normSelectedForSearch(sel) {
    if (!sel) return null;
    if (sel.kind === 'standupCorner') return { kind: 'standupTarget', index: sel.index };
    if (sel.kind === 'slingCorner') return { kind: 'slingBody', index: sel.index };
    if (sel.kind === 'wallEnd' || sel.kind === 'wallCurve') return { kind: 'wallLine', index: sel.index };
    return sel;
  }

  function renderItemSearcherUI() {
    const host = document.getElementById('edItemPills');
    const counterEl = document.getElementById('edItemSearchCounter');
    if (!host) return;
    const list = getUnifiedTableItems();
    const normSel = normSelectedForSearch(selected);
    const curIdx = normSel ? list.findIndex(x => x.kind === normSel.kind && x.index === normSel.index) : -1;

    if (counterEl) {
      counterEl.textContent = curIdx >= 0 ? `${curIdx + 1}/${list.length}` : `0/${list.length}`;
    }

    host.innerHTML = '';
    list.forEach((entry, i) => {
      const isActive = i === curIdx;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = `${entry.locked ? '🔒 ' : ''}${entry.pill}`;
      btn.className = isActive
        ? 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-cyan-400 text-stone-950 border border-white shadow'
        : (entry.locked
          ? 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-amber-950/80 text-amber-200 border border-amber-500/60 hover:brightness-110'
          : 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600 hover:border-cyan-400');
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        selected = { kind: entry.kind, index: entry.index };
        if (activeTool !== 'move') setTool('move');
        updateInspectorUI();
        backglass.setStatus(`Selected ${entry.pill}${entry.locked ? ' (🔒 LOCKED)' : ''}`);
      });
      host.appendChild(btn);
      if (isActive && typeof btn.scrollIntoView === 'function') {
        btn.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      }
    });
  }

  function stepItemSearch(delta) {
    const list = getUnifiedTableItems();
    if (list.length === 0) return;
    const normSel = normSelectedForSearch(selected);
    let idx = normSel ? list.findIndex(x => x.kind === normSel.kind && x.index === normSel.index) : -1;
    idx = idx < 0 ? (delta > 0 ? 0 : list.length - 1) : (idx + delta + list.length) % list.length;
    const pick = list[idx];
    selected = { kind: pick.kind, index: pick.index };
    if (activeTool !== 'move') setTool('move');
    updateInspectorUI();
    backglass.setStatus(`Item ${idx + 1}/${list.length}: ${pick.pill}${pick.locked ? ' (🔒 LOCKED)' : ''}`);
  }

  function ensureBottomCover() {
    const g = getGeom();
    if (!g) return null;
    if (!g.bottomCover || typeof g.bottomCover !== 'object') {
      g.bottomCover = { enabled: true, pts: defaultCoverPts() };
    }
    if (!Array.isArray(g.bottomCover.pts) || g.bottomCover.pts.length !== 6) {
      g.bottomCover.pts = defaultCoverPts(typeof g.bottomCover.y === 'number' ? g.bottomCover.y : null);
    }
    return g.bottomCover;
  }

  function getCoverPts() {
    const g = getGeom();
    if (!g) return defaultCoverPts();
    if (g.bottomCover && Array.isArray(g.bottomCover.pts) && g.bottomCover.pts.length === 6) {
      return g.bottomCover.pts;
    }
    return defaultCoverPts(g.bottomCover && typeof g.bottomCover.y === 'number' ? g.bottomCover.y : null);
  }


  function getCoverCurveHandle() {
    const g = getGeom();
    const pts = getCoverPts();
    const dy = (g && g.bottomCover && typeof g.bottomCover.curveDy === 'number') ? g.bottomCover.curveDy : 0;
    return {
      x: (pts[2].x + pts[3].x) / 2,
      y: (pts[2].y + pts[3].y) / 2 + dy * 0.5
    };
  }

  function getWallCurveHandle(w) {
    if (!w) return null;
    if (typeof w.cx === 'number' && typeof w.cy === 'number') {
      return {
        x: 0.25 * w.x1 + 0.5 * w.cx + 0.25 * w.x2,
        y: 0.25 * w.y1 + 0.5 * w.cy + 0.25 * w.y2
      };
    }
    return { x: (w.x1 + w.x2) / 2, y: (w.y1 + w.y2) / 2 };
  }


  function ensureEditableHoles(g) {
    if (!g) return [];
    if (Array.isArray(g.holes) && g.holes.length > 0) return g.holes;
    if (!Array.isArray(g.holeRows) || g.holeRows.length === 0) return [];
    const list = [];
    for (const row of g.holeRows) {
      row.xs.forEach((x, idx) => {
        list.push({
          x,
          y: row.y,
          r: g.HOLE_R || 12.8,
          num: row.nums[idx],
          badgeColor: row.colors[idx] || 'red'
        });
      });
    }
    g.holes = list;
    return g.holes;
  }

  function getHolesList(g) {
    if (!g) return [];
    if (Array.isArray(g.holes) && g.holes.length > 0) return g.holes;
    if (!Array.isArray(g.holeRows) || g.holeRows.length === 0) return [];
    return ensureEditableHoles(g);
  }

  function getBgBottomY() {
    const pts = getCoverPts();
    return Math.round((pts[2].y + pts[3].y) / 2);
  }

  function getItemByRef(ref) {
    const g = getGeom();
    if (!g || !ref) return null;
    if (ref.kind === 'bgBottom') return { y: getBgBottomY(), isBgBottom: true };
    if (ref.kind === 'coverPt') return getCoverPts()[ref.index] || null;
    if (ref.kind === 'coverCurve') return getCoverCurveHandle();
    if (ref.kind === 'wallCurve') return (g.wallSegments || [])[ref.index] || null;
    if (ref.kind === 'helpCard') return (g.apronCards || [])[ref.index] || null;
    if (ref.kind === 'flipper') return (g.flippers || [])[ref.index] || null;
    if (ref.kind === 'bingoHole') return getHolesList(g)[ref.index] || null;
    if (ref.kind === 'returnHole') return g.returnHole || null;
    if (ref.kind === 'post') return (g.posts || [])[ref.index] || null;
    if (ref.kind === 'popBumper') return (g.popBumpers || [])[ref.index] || null;
    if (ref.kind === 'dropTarget') return (g.dropTargets || [])[ref.index] || null;
    if (ref.kind === 'standupTarget' || ref.kind === 'standupCorner') return (g.standupTargets || [])[ref.index] || null;
    if (ref.kind === 'rolloverStar') return (g.rolloverStars || [])[ref.index] || null;
    if (ref.kind === 'textItem') return (g.textItems || [])[ref.index] || null;
    if (ref.kind === 'rollover') return (g.rolloverLanes || [])[ref.index] || null;
    if (ref.kind === 'outlane') return (g.outlanes || [])[ref.index] || null;
    if (ref.kind === 'star') return (g.starTargets || [])[ref.index] || null;
    if (ref.kind === 'saucer') return g.saucer || null;
    if (ref.kind === 'spinner') return g.spinner || null;
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') return (g.wallSegments || [])[ref.index] || null;
    if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') return (g.slingshots || [])[ref.index] || null;
    return null;
  }

  function getSelectedItem() {
    return getItemByRef(selected);
  }

  function getItemCenter(ref) {
    const item = getItemByRef(ref);
    if (!item) return null;
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      return { x: (item.x1 + item.x2) / 2, y: (item.y1 + item.y2) / 2, r: 10 };
    }
    if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      return { x: (item.ax + item.bx + item.cx) / 3, y: (item.ay + item.by + item.cy) / 3, r: 18 };
    }
    if (ref.kind === 'flipper') {
      const len = item.length || 66;
      const ang = item.restAngle ?? (item.side === 'right' ? Math.PI - 0.44 : 0.44);
      return { x: item.x + Math.cos(ang) * len * 0.5, y: item.y + Math.sin(ang) * len * 0.5, r: 16 };
    }
    if (ref.kind === 'helpCard') return { x: item.x + item.w / 2, y: item.y + item.h / 2, r: Math.max(item.w, item.h) * 0.42 };
    return { x: item.x, y: item.y, r: item.r || 14 };
  }

  function moveItemByDelta(ref, dx, dy) {
    const g = getGeom();
    const item = getItemByRef(ref);
    if (!g || !item || isRefLocked(ref)) return;
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      item.x1 = Math.round(item.x1 + dx);
      item.y1 = Math.round(item.y1 + dy);
      item.x2 = Math.round(item.x2 + dx);
      item.y2 = Math.round(item.y2 + dy);
    } else if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      const oldA = [item.ax, item.ay];
      const oldB = [item.bx, item.by];
      const oldC = [item.cx, item.cy];
      item.ax = Math.round(item.ax + dx); item.ay = Math.round(item.ay + dy);
      item.bx = Math.round(item.bx + dx); item.by = Math.round(item.by + dy);
      item.cx = Math.round(item.cx + dx); item.cy = Math.round(item.cy + dy);
      moveAttachedWalls(g, oldA[0], oldA[1], item.ax, item.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], item.bx, item.by);
      moveAttachedWalls(g, oldC[0], oldC[1], item.cx, item.cy);
    } else if (typeof item.x === 'number' && typeof item.y === 'number') {
      item.x = Math.round(item.x + dx);
      item.y = Math.round(item.y + dy);
    }
  }

  function applyThemeToBackglass(t) {
    if (!t) return;
    const root = document.documentElement.style;
    const glassBg = t.vectorBg?.glassBg || t.customTheme?.glassBg || t.theme?.glassBg;
    const marqueeBg = t.vectorBg?.marqueeBg || t.customTheme?.marqueeBg || t.theme?.marqueeBg;
    if (glassBg) root.setProperty('--glass-bg', glassBg);
    if (marqueeBg) root.setProperty('--marquee-bg', marqueeBg);
    if (backglass && backglass.renderMatchingBackglassArt) backglass.renderMatchingBackglassArt(t);
  }

  function getMatchingToolForSelection(sel, item) {
    if (!sel || !item) return null;
    if (sel.kind === 'post') return item.color === 'red' ? 'addRedPin' : 'addYellowPin';
    if (sel.kind === 'popBumper') return 'addPop';
    if (sel.kind === 'dropTarget') return 'addDropTarget';
    if (sel.kind === 'standupTarget') return 'addStandup';
    if (sel.kind === 'rolloverStar') return 'addStar';
    if (sel.kind === 'textItem') return 'addText';
    if (sel.kind === 'saucer') return 'addSaucer';
    if (sel.kind === 'flipper') return 'addFlipper';
    if (sel.kind === 'slingBody' || sel.kind === 'slingCorner') return 'addSling';
    if (sel.kind === 'wallLine' || sel.kind === 'wallEnd') return 'addWall';
    return null;
  }

  function drawItemPreview() {
    if (!previewCanvas) return;
    const pctx = previewCanvas.getContext('2d');
    const W = previewCanvas.width;
    const H = previewCanvas.height;
    pctx.clearRect(0, 0, W, H);

    pctx.fillStyle = '#14110f';
    pctx.fillRect(0, 0, W, H);

    const item = getSelectedItem();
    let mode = null;
    if (alignMode) mode = 'align';
    else if (sizeMode) mode = 'size';
    else if (selected && item) mode = selected.kind;
    else if (activeTool && activeTool !== 'move') mode = activeTool;

    const cx = W / 2;
    const cy = H / 2;

    const drawMiniStar = (rOut, rIn, fill, stroke) => {
      let rot = (Math.PI / 2) * 3;
      const step = Math.PI / 5;
      pctx.beginPath();
      pctx.moveTo(cx, cy - rOut);
      for (let i = 0; i < 5; i++) {
        pctx.lineTo(cx + Math.cos(rot) * rOut, cy + Math.sin(rot) * rOut);
        rot += step;
        pctx.lineTo(cx + Math.cos(rot) * rIn, cy + Math.sin(rot) * rIn);
        rot += step;
      }
      pctx.closePath();
      pctx.fillStyle = fill;
      pctx.fill();
      pctx.strokeStyle = stroke;
      pctx.lineWidth = 1.6;
      pctx.stroke();
    };

    if (mode === 'post' || mode === 'addRedPin' || mode === 'addYellowPin') {
      const isRed = mode === 'addRedPin' || (item && item.color === 'red');
      pctx.fillStyle = '#f8f0d8';
      pctx.beginPath();
      pctx.arc(cx, cy, 12, 0, Math.PI * 2);
      pctx.fill();
      pctx.strokeStyle = '#5c3416';
      pctx.lineWidth = 1.6;
      pctx.stroke();
      pctx.fillStyle = isRed ? '#e02820' : '#f5be2e';
      pctx.beginPath();
      pctx.arc(cx, cy, 7.6, 0, Math.PI * 2);
      pctx.fill();
      pctx.fillStyle = 'rgba(255,255,255,0.75)';
      pctx.beginPath();
      pctx.arc(cx - 2.6, cy - 2.6, 2.4, 0, Math.PI * 2);
      pctx.fill();
    } else if (mode === 'popBumper' || mode === 'addPop') {
      pctx.fillStyle = '#fff5d8';
      pctx.beginPath();
      pctx.arc(cx, cy, 14, 0, Math.PI * 2);
      pctx.fill();
      pctx.fillStyle = (item && item.color) || '#e62e24';
      pctx.beginPath();
      pctx.arc(cx, cy, 11, 0, Math.PI * 2);
      pctx.fill();
      drawMiniStar(8.5, 4.5, '#fff5c2', '#4a0c06');
    } else if (mode === 'standupTarget' || mode === 'addStandup') {
      pctx.fillStyle = '#221c1e';
      pctx.strokeStyle = '#ff6b4a';
      pctx.lineWidth = 1.6;
      pctx.beginPath();
      pctx.roundRect(cx - 13, cy - 9, 26, 12, 3);
      pctx.fill();
      pctx.stroke();
      pctx.fillStyle = '#ffd000';
      pctx.strokeStyle = '#3b2408';
      pctx.lineWidth = 1.4;
      pctx.beginPath();
      pctx.arc(cx, cy + 4, 8.5, 0, Math.PI * 2);
      pctx.fill();
      pctx.stroke();
    } else if (mode === 'dropTarget' || mode === 'addDropTarget') {
      pctx.fillStyle = '#ffe36e';
      pctx.strokeStyle = '#8f1414';
      pctx.lineWidth = 2;
      pctx.beginPath();
      pctx.roundRect(cx - 7, cy - 12, 14, 24, 3);
      pctx.fill();
      pctx.stroke();
      pctx.fillStyle = '#8f1414';
      pctx.font = 'bold 12px Oswald, sans-serif';
      pctx.textAlign = 'center';
      pctx.textBaseline = 'middle';
      pctx.fillText(String(((item && item.id) ?? 0) + 1), cx, cy + 0.5);
    } else if (mode === 'bingoHole' || mode === 'returnHole') {
      pctx.fillStyle = '#f3d47d';
      pctx.beginPath();
      pctx.arc(cx, cy, 13, 0, Math.PI * 2);
      pctx.fill();
      pctx.fillStyle = '#0c0806';
      pctx.beginPath();
      pctx.arc(cx, cy, 9.5, 0, Math.PI * 2);
      pctx.fill();
      pctx.fillStyle = '#ffe588';
      pctx.font = 'bold 10px Oswald, sans-serif';
      pctx.textAlign = 'center';
      pctx.textBaseline = 'middle';
      pctx.fillText(mode === 'bingoHole' ? String((item && item.num) || '16') : 'RET', cx, cy + 0.5);
    } else if (mode === 'saucer' || mode === 'addSaucer') {
      pctx.fillStyle = '#f3d47d';
      pctx.beginPath();
      pctx.arc(cx, cy, 13, 0, Math.PI * 2);
      pctx.fill();
      pctx.fillStyle = '#0c0806';
      pctx.beginPath();
      pctx.arc(cx, cy, 9.5, 0, Math.PI * 2);
      pctx.fill();
      pctx.strokeStyle = '#ffcf54';
      pctx.lineWidth = 1.4;
      pctx.stroke();
    } else if (mode === 'rolloverStar' || mode === 'star' || mode === 'addStar') {
      drawMiniStar(13.5, 6.2, (item && item.lit) ? '#fff199' : '#f2c94c', '#8f241e');
    } else if (mode === 'helpCard') {
      pctx.fillStyle = '#f7eed2';
      pctx.strokeStyle = '#b81d18';
      pctx.lineWidth = 1.6;
      pctx.beginPath();
      pctx.roundRect(5, 8, W - 10, H - 16, 3);
      pctx.fill();
      pctx.stroke();
      pctx.fillStyle = '#5c3416';
      pctx.fillRect(9, 13, W - 18, 2.2);
      pctx.fillRect(9, 18, W - 22, 1.8);
      pctx.fillRect(9, 22, W - 18, 1.8);
    } else if (mode === 'textItem' || mode === 'addText') {
      pctx.fillStyle = '#ffe88a';
      pctx.font = 'bold 13px Oswald, sans-serif';
      pctx.textAlign = 'center';
      pctx.textBaseline = 'middle';
      pctx.fillText('ABC', cx, cy + 1);
    } else if (mode === 'flipper' || mode === 'addFlipper') {
      pctx.save();
      pctx.translate(8, cy - 3);
      pctx.rotate(0.32);
      pctx.fillStyle = '#cf241d';
      pctx.beginPath();
      pctx.arc(0, 0, 5.5, Math.PI * 0.5, Math.PI * 1.5);
      pctx.lineTo(22, -3.2);
      pctx.arc(22, 0, 3.2, -Math.PI * 0.5, Math.PI * 0.5);
      pctx.closePath();
      pctx.fill();
      pctx.fillStyle = '#faf0d2';
      pctx.beginPath();
      pctx.arc(0, 0, 3.5, Math.PI * 0.5, Math.PI * 1.5);
      pctx.lineTo(21, -1.8);
      pctx.arc(21, 0, 1.8, -Math.PI * 0.5, Math.PI * 0.5);
      pctx.closePath();
      pctx.fill();
      pctx.fillStyle = '#cfd8e0';
      pctx.beginPath();
      pctx.arc(0, 0, 2.4, 0, Math.PI * 2);
      pctx.fill();
      pctx.restore();
    } else if (mode === 'slingBody' || mode === 'slingCorner' || mode === 'addSling') {
      pctx.fillStyle = '#c9221c';
      pctx.strokeStyle = '#faf0d2';
      pctx.lineWidth = 2.6;
      pctx.lineJoin = 'round';
      pctx.beginPath();
      pctx.moveTo(cx - 8, cy - 12);
      pctx.lineTo(cx + 11, cy + 12);
      pctx.lineTo(cx - 8, cy + 8);
      pctx.closePath();
      pctx.fill();
      pctx.stroke();
    } else if (mode === 'wallLine' || mode === 'wallEnd' || mode === 'addWall') {
      pctx.strokeStyle = '#eef2f6';
      pctx.lineWidth = 4;
      pctx.lineCap = 'round';
      pctx.beginPath();
      pctx.moveTo(8, H - 8);
      pctx.lineTo(W - 8, 8);
      pctx.stroke();
      pctx.fillStyle = '#ffcf54';
      pctx.beginPath();
      pctx.arc(8, H - 8, 3.2, 0, Math.PI * 2);
      pctx.arc(W - 8, 8, 3.2, 0, Math.PI * 2);
      pctx.fill();
    } else if (mode === 'dropBall') {
      const gBall = pctx.createRadialGradient(cx - 4, cy - 4, 2, cx, cy, 12);
      gBall.addColorStop(0, '#ffffff');
      gBall.addColorStop(0.4, '#cfd8e0');
      gBall.addColorStop(1, '#3b444d');
      pctx.fillStyle = gBall;
      pctx.beginPath();
      pctx.arc(cx, cy, 12, 0, Math.PI * 2);
      pctx.fill();
    } else if (mode === 'bgBottom') {
      pctx.strokeStyle = '#c084fc';
      pctx.lineWidth = 2.5;
      pctx.setLineDash([4, 3]);
      pctx.beginPath();
      pctx.moveTo(4, cy);
      pctx.lineTo(W - 4, cy);
      pctx.stroke();
      pctx.setLineDash([]);
    } else if (mode === 'align') {
      pctx.strokeStyle = '#a3e635';
      pctx.lineWidth = 2;
      pctx.beginPath();
      pctx.moveTo(6, 8); pctx.lineTo(W - 6, 8);
      pctx.stroke();
      pctx.fillStyle = '#a3e635';
      pctx.fillRect(8, 12, 7, 16);
      pctx.fillRect(21, 12, 7, 11);
    } else if (mode === 'size') {
      pctx.strokeStyle = '#fbbf24';
      pctx.lineWidth = 3;
      pctx.beginPath();
      pctx.moveTo(10, 7); pctx.lineTo(10, 29);
      pctx.moveTo(18, 7); pctx.lineTo(18, 29);
      pctx.moveTo(26, 7); pctx.lineTo(26, 29);
      pctx.stroke();
    } else if (mode === 'delete') {
      pctx.strokeStyle = '#fb7185';
      pctx.lineWidth = 3;
      pctx.beginPath();
      pctx.moveTo(9, 9); pctx.lineTo(W - 9, H - 9);
      pctx.moveTo(W - 9, 9); pctx.lineTo(9, H - 9);
      pctx.stroke();
    } else {
      pctx.strokeStyle = '#38e8ff';
      pctx.lineWidth = 2;
      pctx.beginPath();
      pctx.moveTo(cx, 7); pctx.lineTo(cx, H - 7);
      pctx.moveTo(7, cy); pctx.lineTo(W - 7, cy);
      pctx.stroke();
    }
  }

  function updateToolButtonHighlights() {
    const item = getSelectedItem();
    const matchedTool = (alignMode || sizeMode) ? null : getMatchingToolForSelection(selected, item);
    (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
      const isActiveTool = !alignMode && !sizeMode && btn.dataset.edtool === activeTool;
      const isMatchedPart = !isActiveTool && matchedTool && btn.dataset.edtool === matchedTool;

      btn.classList.toggle('bg-cyan-400', isActiveTool);
      btn.classList.toggle('text-stone-950', isActiveTool);
      btn.classList.toggle('ring-2', isActiveTool || isMatchedPart);
      btn.classList.toggle('ring-cyan-200', isActiveTool);
      btn.classList.toggle('ring-amber-300', isMatchedPart);
      btn.classList.toggle('bg-amber-500/30', isMatchedPart);
      btn.classList.toggle('bg-stone-800', !isActiveTool && !isMatchedPart);
    });

    if (alignBtn) {
      alignBtn.classList.toggle('bg-lime-400', alignMode);
      alignBtn.classList.toggle('text-stone-950', alignMode);
      alignBtn.classList.toggle('ring-2', alignMode);
      alignBtn.classList.toggle('ring-lime-200', alignMode);
      alignBtn.classList.toggle('bg-stone-800', !alignMode);
    }
    if (sizeBtn) {
      sizeBtn.classList.toggle('bg-amber-400', sizeMode);
      sizeBtn.classList.toggle('text-stone-950', sizeMode);
      sizeBtn.classList.toggle('ring-2', sizeMode);
      sizeBtn.classList.toggle('ring-amber-200', sizeMode);
      sizeBtn.classList.toggle('bg-stone-800', !sizeMode);
    }
  }

  function updateThemeButton() {
    const t = resolveTable();
        if (zoomBtn) {
    zoomBtn.addEventListener('click', () => {
      const nextIdx = (ZOOM_CYCLE.indexOf(zoomMode) + 1) % ZOOM_CYCLE.length;
      zoomMode = ZOOM_CYCLE[nextIdx];
      window.__editorZoomMode = zoomMode;
      zoomBtn.textContent = ZOOM_LABELS[zoomMode];
      zoomBtn.className = zoomMode === 'off'
        ? 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-sky-200 border border-sky-400/60 hover:brightness-110'
        : 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-sky-400 text-stone-950 border border-sky-100 ring-2 ring-sky-200 hover:brightness-110';
      backglass.setStatus(
        zoomMode === 'off'
          ? '🔍 ZOOM RESET TO 1X (FULL TABLE).'
          : `🔍 ZOOMED 1.3X ON ${zoomMode.toUpperCase()} PLAYFIELD — CLICK AGAIN TO CYCLE OR RESET.`
      );
    });
  }

  if (toggleCoverBtn) {
      const gCur = getGeom();
      const on = !(gCur && gCur.bottomCover && gCur.bottomCover.enabled === false);
      toggleCoverBtn.textContent = on ? '🛡️ COVER: ON' : '🛡️ COVER: OFF';
      toggleCoverBtn.className = on
        ? 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-amber-400 text-stone-950 border border-amber-200 hover:brightness-110'
        : 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-400 border border-stone-600 hover:brightness-110';
    }
        if (apronStyleBtn) {
      const gCur = getGeom();
      const st = (gCur && gCur.bottomCover && gCur.bottomCover.style) || 'classic';
      apronStyleBtn.textContent = `🎨 APRON: ${st.toUpperCase()}`;
    }
    if (!cycleThemeBtn || !t) return;
    let lbl = 'DEFAULT';
    if (t.hideBgArt) lbl = 'CLEAN';
    else if (t.customTheme?.name) lbl = t.customTheme.name;
    cycleThemeBtn.textContent = `🎨 BG: ${lbl}`;
  }

  function updateAlignBarUI() {
    if (alignBarEl) {
      alignBarEl.classList.toggle('hidden', !alignMode);
      alignBarEl.classList.toggle('flex', alignMode);
    }
    if (alignCountEl) {
      alignCountEl.textContent = `${alignSelection.length} SEL`;
    }
    (alignBarEl || document).querySelectorAll('.ed-align-dir').forEach(btn => {
      const isSel = btn.dataset.aligndir === alignDir;
      btn.classList.toggle('bg-lime-400', isSel);
      btn.classList.toggle('text-stone-950', isSel);
      btn.classList.toggle('border-lime-200', isSel);
      btn.classList.toggle('bg-stone-800', !isSel);
      btn.classList.toggle('text-stone-200', !isSel);
      btn.classList.toggle('border-stone-600', !isSel);
    });
    updateToolButtonHighlights();
    drawItemPreview();
  }

  function exitAlignMode(msg = null) {
    alignMode = false;
    alignSelection = [];
    updateAlignBarUI();
    if (msg) backglass.setStatus(msg);
  }

  function getItemBounds(ref) {
    const item = getItemByRef(ref);
    if (!item) return null;
    if (ref.kind === 'helpCard') {
      const w = item.w || 122, h = item.h || 58;
      return { left: item.x, right: item.x + w, top: item.y, bottom: item.y + h, cx: item.x + w / 2, cy: item.y + h / 2 };
    }
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd' || ref.kind === 'wallCurve') {
      const left = Math.min(item.x1, item.x2);
      const right = Math.max(item.x1, item.x2);
      const top = Math.min(item.y1, item.y2);
      const bottom = Math.max(item.y1, item.y2);
      return { left, right, top, bottom, cx: (item.x1 + item.x2) / 2, cy: (item.y1 + item.y2) / 2 };
    }
    if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      const left = Math.min(item.ax, item.bx, item.cx);
      const right = Math.max(item.ax, item.bx, item.cx);
      const top = Math.min(item.ay, item.by, item.cy);
      const bottom = Math.max(item.ay, item.by, item.cy);
      return { left, right, top, bottom, cx: (item.ax + item.bx + item.cx) / 3, cy: (item.ay + item.by + item.cy) / 3 };
    }
    if (ref.kind === 'flipper') {
      const len = item.length || 66;
      const ang = item.restAngle ?? (item.side === 'right' ? Math.PI - 0.44 : 0.44);
      const tx = item.x + Math.cos(ang) * len;
      const ty = item.y + Math.sin(ang) * len;
      return {
        left: Math.min(item.x, tx), right: Math.max(item.x, tx),
        top: Math.min(item.y, ty), bottom: Math.max(item.y, ty),
        cx: (item.x + tx) / 2, cy: (item.y + ty) / 2
      };
    }
    const r = item.r || 12;
    return { left: item.x - r, right: item.x + r, top: item.y - r, bottom: item.y + r, cx: item.x, cy: item.y };
  }

  function applyAlignment() {
    if (alignSelection.length < 2) {
      backglass.setStatus('ALIGN: CLICK YOUR MASTER ITEM FIRST (★1), THEN 1+ OTHER ITEMS!');
      return;
    }
    const pts = alignSelection.map(ref => ({ ref, c: getItemCenter(ref) })).filter(x => x.c);
    if (pts.length < 2) return;

    const master = pts[0];

    if (alignDir === 'distH' || alignDir === 'distV') {
      if (pts.length < 3) {
        backglass.setStatus('EQUAL SPACING: SELECT AT LEAST 3 ITEMS ON THE PLAYFIELD FIRST!');
        return;
      }
      pushUndo();
      if (alignDir === 'distH') {
        const sorted = [...pts].sort((a, b) => a.c.x - b.c.x);
        const firstX = sorted[0].c.x;
        const lastX = sorted[sorted.length - 1].c.x;
        const stepX = (lastX - firstX) / (sorted.length - 1);
        for (let i = 1; i < sorted.length - 1; i++) {
          moveItemByDelta(sorted[i].ref, (firstX + stepX * i) - sorted[i].c.x, 0);
        }
      } else {
        const sorted = [...pts].sort((a, b) => a.c.y - b.c.y);
        const firstY = sorted[0].c.y;
        const lastY = sorted[sorted.length - 1].c.y;
        const stepY = (lastY - firstY) / (sorted.length - 1);
        for (let i = 1; i < sorted.length - 1; i++) {
          moveItemByDelta(sorted[i].ref, 0, (firstY + stepY * i) - sorted[i].c.y);
        }
      }
    } else {
      // Master = Item #1 (★1): Item #1 NEVER moves; all other items align directly to Master #1!
      pushUndo();
      for (let i = 1; i < pts.length; i++) {
        const { ref, c } = pts[i];
        if (alignDir === 'top') moveItemByDelta(ref, 0, (master.c.y - master.c.r) - (c.y - c.r));
        else if (alignDir === 'bottom') moveItemByDelta(ref, 0, (master.c.y + master.c.r) - (c.y + c.r));
        else if (alignDir === 'left') moveItemByDelta(ref, (master.c.x - master.c.r) - (c.x - c.r), 0);
        else if (alignDir === 'right') moveItemByDelta(ref, (master.c.x + master.c.r) - (c.x + c.r), 0);
        else if (alignDir === 'centerX') moveItemByDelta(ref, master.c.x - c.x, 0);
        else if (alignDir === 'centerY') moveItemByDelta(ref, 0, master.c.y - c.y);
      }
    }

    audio.playWinChime();
    syncLiveTable(false);
    exitAlignMode(`ALIGNED ${pts.length - 1} ITEM(S) TO MASTER ★1 (${alignDir.toUpperCase()})!`);
  }

  function updateSizeBarUI() {
    if (sizeBarEl) {
      sizeBarEl.classList.toggle('hidden', !sizeMode);
      sizeBarEl.classList.toggle('flex', sizeMode);
    }
    if (sizeCountEl) {
      sizeCountEl.textContent = `${sizeSelection.length} SEL`;
    }
    (sizeBarEl || document).querySelectorAll('.ed-size-rule').forEach(btn => {
      const isSel = btn.dataset.sizerule === sizeRule;
      btn.classList.toggle('bg-amber-400', isSel);
      btn.classList.toggle('text-stone-950', isSel);
      btn.classList.toggle('border-amber-200', isSel);
      btn.classList.toggle('bg-stone-800', !isSel);
      btn.classList.toggle('text-stone-200', !isSel);
      btn.classList.toggle('border-stone-600', !isSel);
    });
    updateToolButtonHighlights();
    drawItemPreview();
  }

  function exitSizeMode(msg = null) {
    sizeMode = false;
    sizeSelection = [];
    updateSizeBarUI();
    if (msg) backglass.setStatus(msg);
  }

  function getItemSizeMetric(ref) {
    const item = getItemByRef(ref);
    if (!item) return null;
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      return Math.hypot(item.x2 - item.x1, item.y2 - item.y1);
    }
    if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      const d1 = Math.hypot(item.bx - item.ax, item.by - item.ay);
      const d2 = Math.hypot(item.cx - item.bx, item.cy - item.by);
      const d3 = Math.hypot(item.ax - item.cx, item.ay - item.cy);
      return d1 + d2 + d3;
    }
    if (ref.kind === 'flipper') return item.length || 66;
    if (ref.kind === 'textItem') return item.size || 13;
    return item.r || 12;
  }

  function setItemSizeMetric(ref, targetVal) {
    const g = getGeom();
    const item = getItemByRef(ref);
    if (!g || !item || !targetVal || targetVal <= 0) return;

    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      const curLen = Math.hypot(item.x2 - item.x1, item.y2 - item.y1);
      if (curLen < 0.001) return;
      const oldX1 = item.x1, oldY1 = item.y1;
      const oldX2 = item.x2, oldY2 = item.y2;
      const mx = (item.x1 + item.x2) / 2;
      const my = (item.y1 + item.y2) / 2;
      const ux = (item.x2 - item.x1) / curLen;
      const uy = (item.y2 - item.y1) / curLen;
      const half = targetVal / 2;
      item.x1 = Math.round(mx - ux * half);
      item.y1 = Math.round(my - uy * half);
      item.x2 = Math.round(mx + ux * half);
      item.y2 = Math.round(my + uy * half);

      // Keep cap pins seated on endpoints attached to the resized line
      for (const p of (g.posts || [])) {
        if (Math.hypot(p.x - oldX1, p.y - oldY1) <= 4.5) {
          p.x = item.x1;
          p.y = item.y1;
        } else if (Math.hypot(p.x - oldX2, p.y - oldY2) <= 4.5) {
          p.x = item.x2;
          p.y = item.y2;
        }
      }
    } else if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      const curPerim = getItemSizeMetric(ref);
      if (!curPerim || curPerim < 1) return;
      const factor = targetVal / curPerim;
      const mx = (item.ax + item.bx + item.cx) / 3;
      const my = (item.ay + item.by + item.cy) / 3;
      const oldA = [item.ax, item.ay];
      const oldB = [item.bx, item.by];
      const oldC = [item.cx, item.cy];
      item.ax = Math.round(mx + (item.ax - mx) * factor);
      item.ay = Math.round(my + (item.ay - my) * factor);
      item.bx = Math.round(mx + (item.bx - mx) * factor);
      item.by = Math.round(my + (item.by - my) * factor);
      item.cx = Math.round(mx + (item.cx - mx) * factor);
      item.cy = Math.round(my + (item.cy - my) * factor);
      moveAttachedWalls(g, oldA[0], oldA[1], item.ax, item.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], item.bx, item.by);
      moveAttachedWalls(g, oldC[0], oldC[1], item.cx, item.cy);
    } else if (ref.kind === 'flipper') {
      item.length = Math.round(Math.max(36, Math.min(100, targetVal)));
    } else if (ref.kind === 'textItem') {
      item.size = Math.round(Math.max(5, Math.min(34, targetVal)));
    } else if (typeof item.r === 'number' || ['post', 'popBumper', 'dropTarget', 'standupTarget', 'rolloverStar', 'saucer', 'rollover', 'outlane'].includes(ref.kind)) {
      item.r = Math.round(Math.max(3.5, Math.min(34, targetVal)) * 10) / 10;
    }
  }

  function applySameSize() {
    if (sizeSelection.length < 2) {
      backglass.setStatus('SAME SIZE: CLICK AT LEAST 2 ITEMS ON THE PLAYFIELD FIRST!');
      return;
    }
    const entries = sizeSelection
      .map(ref => ({ ref, val: getItemSizeMetric(ref) }))
      .filter(e => e.val !== null && e.val > 0);
    if (entries.length < 2) return;

    let target = entries[0].val;
    if (sizeRule === 'avg') target = entries.reduce((a, b) => a + b.val, 0) / entries.length;
    else if (sizeRule === 'min') target = Math.min(...entries.map(e => e.val));
    else if (sizeRule === 'max') target = Math.max(...entries.map(e => e.val));

    pushUndo();
    for (const { ref } of entries) {
      setItemSizeMetric(ref, target);
    }

    audio.playWinChime();
    syncLiveTable();
    exitSizeMode(`MATCHED ${entries.length} ITEMS TO SAME SIZE (${Math.round(target)}px)!`);
  }

  function updateInspectorUI() {
    updateThemeButton();
    if (typeof updateSlingStyleButton === 'function') updateSlingStyleButton();
    updateToolButtonHighlights();
    drawItemPreview();
    const item = getSelectedItem();
    const hasSel = Boolean(item && selected);
    const kindNames = {
      post: 'PIN',
      popBumper: 'POP BUMPER',
      standupCorner: 'HOUSING CORNER',
      standupTarget: 'STANDUP BANK',
      dropTarget: 'DROP TARGET',
      rolloverStar: 'STAR TARGET',
      textItem: 'TEXT DECAL',
      rollover: 'ROLLOVER',
      outlane: 'OUTLANE',
      star: 'BINGO STAR',
      saucer: 'SAUCER',
      spinner: 'SPINNER',
      wallLine: 'GUIDE LINE',
      wallEnd: 'GUIDE LINE',
      slingBody: 'SLINGSHOT',
      flipper: 'FLIPPER',
      slingCorner: 'SLINGSHOT',
      coverCurve: 'DROP CURVE',
      wallCurve: 'LINE CURVE',
      coverPt: 'COVER CORNER',
      helpCard: 'HELP CARD',
      bingoHole: 'BINGO HOLE',
      returnHole: 'RETURN / OUTHOLE',
      bgBottom: 'BOTTOM COVER'
    };

    const toolNames = {
      move: 'MOVE / SELECT',
      addRedPin: 'ADD RED PIN',
      addYellowPin: 'ADD YELLOW PIN',
      addPop: 'ADD POP BUMPER',
      addStandup: 'ADD STANDUP TARGET',
      addDropTarget: 'ADD DROP TARGET',
      addSaucer: 'ADD SAUCER HOLE',
      addStar: 'ADD ROLLOVER STAR',
      addText: 'ADD TEXT DECAL',
      addFlipper: 'ADD FLIPPER',
      addSling: 'ADD SLINGSHOT',
      addWall: 'ADD GUIDE LINE',
      toggleSpring: 'SPRING TOOL',
      delete: 'DELETE PART',
      dropBall: 'TEST BALL'
    };

    if (selLabelEl) {
      if (alignMode) selLabelEl.textContent = 'ALIGN MODE';
      else if (sizeMode) selLabelEl.textContent = 'SAME SIZE MODE';
      else if (hasSel) selLabelEl.textContent = kindNames[selected.kind] || 'SELECTED';
      else selLabelEl.textContent = toolNames[activeTool] || 'NONE SELECTED';
    }

    const canDup = hasSel && ['post', 'popBumper', 'dropTarget', 'standupTarget', 'rolloverStar', 'textItem', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'flipper'].includes(selected.kind);
    const canResize = hasSel && ['post', 'popBumper', 'dropTarget', 'standupTarget', 'rolloverStar', 'textItem', 'helpCard', 'flipper', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);
    const canScore = hasSel && ['post', 'popBumper', 'dropTarget', 'standupTarget', 'rolloverStar', 'textItem', 'rollover', 'outlane', 'saucer', 'spinner', 'slingBody', 'slingCorner'].includes(selected.kind);

    if (dupBtn) dupBtn.disabled = !canDup;
    if (shrinkBtn) shrinkBtn.disabled = !canResize;
    if (growBtn) growBtn.disabled = !canResize;
    const _rotBtn = document.getElementById('edRotateBtn');
    const isSu = hasSel && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner');
    const canRot = isSu || (hasSel && selected.kind === 'textItem');
    if (_rotBtn) _rotBtn.disabled = !canRot;
    const _lockBtn = document.getElementById('edLockBtn');
    const isLockedSel = hasSel && isRefLocked(selected);
    if (_lockBtn) {
      _lockBtn.disabled = !hasSel;
      _lockBtn.textContent = isLockedSel ? '🔒 LOCKED' : '🔓 UNLOCKED';
      _lockBtn.className = isLockedSel
        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-amber-400 text-stone-950 border border-white hover:brightness-110'
        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }
    if (!dragging) renderItemSearcherUI();
    const _cntBtn = document.getElementById('edStandupCountBtn');
    if (_cntBtn) {
      _cntBtn.disabled = !isSu;
      const curCnt = isSu ? Math.max(1, Math.min(3, parseInt(item.count, 10) || 1)) : 2;
      _cntBtn.textContent = `🎯 ${curCnt} TGT`;
    }
    const _styleBtn = document.getElementById('edTargetStyleBtn');
    if (_styleBtn) {
      _styleBtn.disabled = !isSu;
      const curSt = isSu ? String(item.targetStyle || 'bullseye').toUpperCase() : 'BULLSEYE';
      _styleBtn.textContent = `🎯 FACE: ${curSt}`;
    }

    if (hitPtsInput) {
      hitPtsInput.disabled = !canScore;
      hitPtsInput.value = canScore ? String(item.points ?? 0) : '';
    }
    if (litPtsInput) {
      litPtsInput.disabled = !canScore;
      litPtsInput.value = canScore ? String(item.litPoints ?? (item.points ? item.points * 2 : 0)) : '';
    }
    if (toggleLitBtn) {
      toggleLitBtn.disabled = !canScore;
      const isLit = canScore && Boolean(item.lit);
      toggleLitBtn.textContent = isLit ? '💡 LIT: ON' : '💡 LIT: OFF';
      toggleLitBtn.className = isLit
        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-amber-300 text-stone-950 border border-white hover:brightness-110'
        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }
    if (toggleSpringBtn) {
      const isWall = hasSel && ['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind);
      toggleSpringBtn.disabled = !isWall;
      const isSp = isWall && Boolean(item.isSpring);
      toggleSpringBtn.textContent = isSp ? '〰️ SPRING: ON' : '〰️ SPRING: OFF';
      toggleSpringBtn.className = isSp
        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-emerald-400 text-stone-950 border border-emerald-100 hover:brightness-110'
        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }
    if (toggleSpringBtn) {
    toggleSpringBtn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (!selected || !['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind)) return;
      applySpringToggleToWall(selected.index, 'row2Button');
    });
  }

  if (labelTextInput) {
      labelTextInput.disabled = !hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt' || selected.kind === 'coverCurve';
      if (!hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt' || selected.kind === 'coverCurve') {
        labelTextInput.value = '';
      } else if (selected.kind === 'textItem') {
        labelTextInput.value = item.text ?? '';
      } else if (selected.kind === 'helpCard') {
        labelTextInput.value = item.title ?? '';
      } else if (selected.kind === 'saucer') {
        labelTextInput.value = item.label ?? 'SAUCER 1000';
      } else {
        labelTextInput.value = item.label ?? '';
      }
    }
  }


  function sanitizeApronCards(g, tbl = null) {
    if (!g) return;
    const defaults = [
      {
        id: 'magic', x: 28, y: 698, w: 122, h: 58,
        title: `${(tbl && tbl.name) || 'PINBALL'} • RULES`,
        lines: ['HIT TARGETS & BUMPERS', 'TO BUILD BONUS!', 'KEEP BALL IN PLAY', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#9e1924'
      },
      {
        id: 'stars', x: 278, y: 698, w: 122, h: 58,
        title: 'LIGHTS & BONUS',
        lines: ['POP BUMPERS: 100 PTS', 'SAUCER: 1,000 + BONUS', 'OUTLANES: 1,000 PTS', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#b83214'
      }
    ];
    if (!Array.isArray(g.apronCards) || g.apronCards.length === 0) {
      g.apronCards = defaults.map(d => ({ ...d, lines: [...d.lines] }));
    }
    g.apronCards.forEach((card, i) => {
      const def = defaults[i] || defaults[0];
      if (!card || typeof card !== 'object') {
        g.apronCards[i] = { ...def, lines: [...def.lines] };
        return;
      }
      if (!Number.isFinite(card.w) || card.w < 60 || card.w > 220) card.w = def.w;
      if (!Number.isFinite(card.h) || card.h < 36 || card.h > 130) card.h = def.h;
      if (!Number.isFinite(card.x) || card.x < 10 || card.x > 418 - card.w) card.x = def.x;
      if (!Number.isFinite(card.y) || card.y < 10 || card.y > 758 - card.h) card.y = def.y;
      if (!Array.isArray(card.lines)) card.lines = [...def.lines];
      if (!card.title) card.title = def.title;
      if (!card.cta) card.cta = def.cta;
      if (!card.accent) card.accent = def.accent;
    });
    if (g.apronCards.length >= 2) {
      const c0 = g.apronCards[0];
      const c1 = g.apronCards[1];
      if (Math.hypot(c0.x - c1.x, c0.y - c1.y) < 16 && c0.y < 160) {
        c0.x = defaults[0].x; c0.y = defaults[0].y; c0.w = defaults[0].w; c0.h = defaults[0].h;
        c1.x = defaults[1].x; c1.y = defaults[1].y; c1.w = defaults[1].w; c1.h = defaults[1].h;
      }
    }
  }

  function syncLiveTable() {
    const t = resolveTable();
    if (!t) return;
    sanitizeApronCards(t.geometry);
    applyThemeToBackglass(t);
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    renderer.loadTable(t);
    updateInspectorUI();
  }


  // [SPRING_DEBUG_LOG] Unified isolated spring toggle with timestamped step-by-step trace
  // [SPRING_DEBUG_LOG] Render direct clickable W1, W2, W3... wall toggle pills in #edSpringWallPills
  // [SPRING_DEBUG_LOG] Render direct clickable W1, W2, W3... wall toggle pills in #edSpringWallPills
  // [SPRING_DEBUG_LOG] Render direct clickable W1, W2, W3... wall toggle pills in #edSpringWallPills
  function renderSpringWallPills() {
    const host = document.getElementById('edSpringWallPills');
    const g = getGeom();
    if (!host || !g) return;
    const walls = g.wallSegments || [];
    host.innerHTML = '<span class="font-oswald text-[10px] font-bold text-emerald-300 mr-0.5">WALLS:</span>';
    walls.forEach((w, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      const on = Boolean(w.isSpring);
      btn.textContent = `W${idx + 1}: ${on ? 'ON' : 'OFF'}`;
      btn.className = on
        ? 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-emerald-400 text-stone-950 border border-emerald-100 hover:brightness-110'
        : 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-amber-200 border border-amber-400/60 hover:brightness-110';
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        applySpringToggleToWall(idx, 'wallPill');
      });
      host.appendChild(btn);
    });
  }

  // [SPRING_DEBUG_LOG] Unified isolated spring toggle with timestamped step-by-step trace
  // [SPRING_DEBUG_LOG] Unified isolated spring toggle with timestamped step-by-step trace
  // [SPRING_DEBUG_LOG] Unified isolated spring toggle with timestamped step-by-step trace
  function applySpringToggleToWall(wallIndex, source = 'tool') {
    const g = getGeom();
    const walls = g?.wallSegments || [];
    const wall = walls[wallIndex];
    if (!wall) {
      springLog('ABORT_MISSING_WALL', { wallIndex, count: walls.length });
      return false;
    }

    springLogReset(`SPRING_TOGGLE via ${source} (W${wallIndex + 1})`);
    const logBar = document.getElementById('edSpringLogBar');
    if (logBar) { logBar.classList.remove('hidden'); logBar.classList.add('flex'); }
    window.__springTraceActive = true;
    try {
      springLog('STEP_1_PUSH_UNDO');
      pushUndo();

      springLog('STEP_2_TOGGLE_FLAG');
      const nowSpring = toggleSpringWall(wall, wallIndex);

      selected = { kind: 'wallLine', index: wallIndex };

      springLog('STEP_3_SYNC_LIVE_TABLE_BEGIN');
      syncLiveTable(false);
      springLog('STEP_4_SYNC_LIVE_TABLE_END');

      renderSpringWallPills();

      backglass.setStatus(
        nowSpring
          ? `〰️ W${wallIndex + 1} -> COILED SPRING ON (BALLY SP-112A) — CLICK 💾 SAVE TO KEEP!`
          : `📏 W${wallIndex + 1} -> RIGID CHROME RAIL.`
      );
      springLog('DONE', {
        wall: `W${wallIndex + 1}`,
        isSpring: nowSpring,
        allWalls: walls.map((w, i) => `W${i + 1}:${w.isSpring ? 'ON' : 'OFF'}`).join(' ')
      });
      return true;
    } catch (err) {
      springLog('ERROR_CAUGHT', err?.message || String(err));
      console.error('[SpringRail] Error:', err);
      backglass.setStatus(`SPRING ERROR: ${err?.message || err}`);
      return false;
    } finally {
      window.__springTraceActive = false;
    }
  }

  function setTool(tool) {
    if (!tool) return;
    if (alignMode) exitAlignMode();
    if (sizeMode) exitSizeMode();
    activeTool = tool;
    wallStart = null;
    const _sLogBar = document.getElementById('edSpringLogBar');
    if (_sLogBar && tool === 'toggleSpring') { _sLogBar.classList.remove('hidden'); _sLogBar.classList.add('flex'); renderSpringWallPills(); }
    updateInspectorUI();
    const labels = {
      move: 'MOVE: DRAG ITEMS OR THE ↕ COVER LINE — LABELS HIDE WHILE MOVING & SHOW ON DROP.',
      addRedPin: 'CLICK PLAYFIELD TO PLACE A RED REBOUND PIN.',
      addYellowPin: 'CLICK PLAYFIELD TO PLACE A YELLOW GUIDE PIN.',
      addPop: 'CLICK PLAYFIELD TO PLACE AN ACTIVE POP BUMPER (100 PTS).',
      addStandup: 'CLICK PLAYFIELD TO PLACE A VINTAGE STANDUP TARGET IN HOUSING (500 PTS).',
      addDropTarget: `CLICK PLAYFIELD TO PLACE A DROP TARGET (MAX ${MAX_DROP_TARGETS} TO FIT BACKGLASS).`,
      addSaucer: 'CLICK PLAYFIELD TO PLACE A KICKOUT SAUCER HOLE (SAUCER 1000).',
      addStar: 'CLICK PLAYFIELD TO PLACE A ROLLOVER STAR (100 PTS OFF / 1,000 PTS WHEN LIT).',
      addText: 'CLICK PLAYFIELD TO PLACE A TEXT DECAL (0 PTS DISPLAY-ONLY BY DEFAULT, OR SET HIT > 0).',
      addFlipper: 'CLICK PLAYFIELD TO PLACE A LEFT OR RIGHT MECHANICAL FLIPPER.',
      addSling: 'CLICK PLAYFIELD TO PLACE A TRIANGULAR SLINGSHOT KICKER.',
      addWall: 'CLICK START POINT, THEN CLICK END POINT TO DRAW A CHROME GUIDE LINE.',
      toggleSpring: 'ONE-CLICK SPRING TOOL: CLICK ANY WALL LINE (IGNORES PINS/POSTS) TO TOGGLE COILED SPRING!',
      delete: 'CLICK ANY PIN, BUMPER, DROP TARGET, STAR, TEXT, SAUCER, SLINGSHOT, OR LINE TO DELETE.',
      dropBall: 'HOLD BUTTON TO DRAG STEEL BALL & TEST TOUCHING TARGETS/SCORE — RELEASE TO DROP!'
    };
    backglass.setStatus(`🛠️ EDIT — ${labels[tool] || ''}`);
  }

  // v3.9.4 Side-Docked Full-Height Workbench Portal (moves #tableEditorBar beside the huge playfield)
  let editorOrigParent = null;
  let editorOrigNext = null;

  function applyWorkbenchDock(isOpen) {
    const bgPanel = document.getElementById('backglassPanel');
    const gridHost = bgPanel ? bgPanel.parentElement : null;
    if (gridHost) gridHost.classList.add('cabinet-grid-host');

    if (barEl && gridHost) {
      if (isOpen) {
        if (!editorOrigParent) {
          editorOrigParent = barEl.parentElement;
          editorOrigNext = barEl.nextSibling;
        }
        if (barEl.parentElement !== gridHost) {
          gridHost.insertBefore(barEl, bgPanel.nextSibling);
        }
      } else if (editorOrigParent && barEl.parentElement !== editorOrigParent) {
        if (editorOrigNext && editorOrigNext.parentElement === editorOrigParent) {
          editorOrigParent.insertBefore(barEl, editorOrigNext);
        } else {
          editorOrigParent.appendChild(barEl);
        }
      }
    }

    document.body.classList.toggle('edit-workbench-open', Boolean(isOpen));
    requestAnimationFrame(() => {
      if (renderer && renderer.resize) renderer.resize();
      const t = resolveTable();
      if (t && backglass && backglass.renderMatchingBackglassArt) {
        backglass.renderMatchingBackglassArt(t);
      }
    });
    setTimeout(() => {
      if (renderer && renderer.resize) renderer.resize();
    }, 80);
  }

  function toggle(forceState = null) {
    active = forceState === null ? !active : Boolean(forceState);
    if (state) {
      state.editMode = active;
      if (active && state.testMode) {
        state.testMode = false;
        state.heldBall = false;
      }
    }
    dragging = null;
    holdingTestBall = false;
    window.__tableEditorDraggingItem = null;
    wallStart = null;
    exitAlignMode();
    exitSizeMode();
    if (!active) {
      selected = null;
      zoomMode = 'off';
      window.__editorZoomMode = 'off';
      if (zoomBtn) {
        zoomBtn.textContent = ZOOM_LABELS.off;
        zoomBtn.className = 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-sky-200 border border-sky-400/60 hover:brightness-110';
      }
    }
    if (barEl) {
      barEl.classList.toggle('hidden', !active);
      barEl.classList.toggle('flex', active);
    }
    if (toggleBtn) {
      toggleBtn.textContent = active ? '🛠️ EDITING' : '🛠️ EDIT';
      toggleBtn.className = active
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-cyan-300 to-cyan-500 text-stone-950 font-oswald font-bold text-[11px] border border-cyan-100 shadow ring-2 ring-cyan-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }
    if (active) {
      if (physics.setFlipper) {
        physics.setFlipper('left', false);
        physics.setFlipper('right', false);
      }
      setTool('move');
      updateInspectorUI();
    } else {
      backglass.setStatus('TABLE EDITOR CLOSED — NORMAL PLAY RESUMED.');
    }
    backglass.updateUI();
    applyWorkbenchDock(active);
    renderer.resize();
  }

  function moveAttachedWalls(g, oldX, oldY, newX, newY) {
    for (const w of (g.wallSegments || [])) {
      if (Math.hypot(w.x1 - oldX, w.y1 - oldY) <= 3.5) {
        w.x1 = newX;
        w.y1 = newY;
      }
      if (Math.hypot(w.x2 - oldX, w.y2 - oldY) <= 3.5) {
        w.x2 = newX;
        w.y2 = newY;
      }
    }
  }

  function hitTest(pt) {
    const g = getGeom();
    if (!g) return null;

    // -1. Bottom Apron Cover 6 Corner Handles (highest priority when cover is visible)
    const covEnabled = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covEnabled) {
      const cch = getCoverCurveHandle();
      if (Math.hypot(pt.x - cch.x, pt.y - cch.y) <= 11) {
        return { kind: 'coverCurve', index: 0 };
      }
      const cpts = getCoverPts();
      for (let i = 0; i < cpts.length; i++) {
        if (Math.hypot(pt.x - cpts[i].x, pt.y - cpts[i].y) <= 11) {
          return { kind: 'coverPt', index: i };
        }
      }
    }

    // -0.5. Moveable Help / Instruction Cards
    for (let i = (g.apronCards || []).length - 1; i >= 0; i--) {
      const card = g.apronCards[i];
      if (pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h) {
        return { kind: 'helpCard', index: i };
      }
    }

    // 0.2. Mechanical Flippers (click pivot or anywhere along the bat)
    for (let i = (g.flippers || []).length - 1; i >= 0; i--) {
      const fl = g.flippers[i];
      const len = fl.length || 66;
      const ang = fl.restAngle ?? (fl.side === 'right' ? Math.PI - 0.44 : 0.44);
      const tx = fl.x + Math.cos(ang) * len;
      const ty = fl.y + Math.sin(ang) * len;
      if (distToSegment(pt.x, pt.y, fl.x, fl.y, tx, ty) <= 14) {
        return { kind: 'flipper', index: i };
      }
    }

    // 0. Slingshot Triangle Corners
    const slings = g.slingshots || [];
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (Math.hypot(pt.x - sl.ax, pt.y - sl.ay) <= 12) return { kind: 'slingCorner', index: i, corner: 'a' };
      if (Math.hypot(pt.x - sl.bx, pt.y - sl.by) <= 12) return { kind: 'slingCorner', index: i, corner: 'b' };
      if (Math.hypot(pt.x - sl.cx, pt.y - sl.cy) <= 12) return { kind: 'slingCorner', index: i, corner: 'c' };
    }

    // 0.9. Selected Guide Line's Curve Bend Diamond (drag to curve the rail!)
    if (selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd' || selected.kind === 'wallCurve')) {
      const sw = (g.wallSegments || [])[selected.index];
      const wh = getWallCurveHandle(sw);
      if (wh && Math.hypot(pt.x - wh.x, pt.y - wh.y) <= 11) {
        return { kind: 'wallCurve', index: selected.index };
      }
    }

    // 0.5. Moldable 1/2/3-Target Standup Banks (above walls so banks molded against walls always move!)
    for (let i = (g.standupTargets || []).length - 1; i >= 0; i--) {
      const su = g.standupTargets[i];
      const pts = ensureStandupPts(su);
      for (let ci = 0; ci < 4; ci++) {
        if (Math.hypot(pt.x - pts[ci].x, pt.y - pts[ci].y) <= 9.5) {
          return { kind: 'standupCorner', index: i, corner: ci };
        }
      }
      // Check quad interior OR generous bounding-box/disc area around the bank
      const minX = Math.min(pts[0].x, pts[1].x, pts[2].x, pts[3].x) - 8;
      const maxX = Math.max(pts[0].x, pts[1].x, pts[2].x, pts[3].x) + 8;
      const minY = Math.min(pts[0].y, pts[1].y, pts[2].y, pts[3].y) - 8;
      const maxY = Math.max(pts[0].y, pts[1].y, pts[2].y, pts[3].y) + 8;
      if (
        pointInQuad(pt.x, pt.y, pts) ||
        (pt.x >= minX && pt.x <= maxX && pt.y >= minY && pt.y <= maxY) ||
        Math.hypot(pt.x - su.x, pt.y - su.y) <= (su.r || 10) + 12
      ) {
        return { kind: 'standupTarget', index: i };
      }
    }

    // 1. Wall line endpoints
    const walls = g.wallSegments || [];
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (Math.hypot(pt.x - w.x1, pt.y - w.y1) <= 11) return { kind: 'wallEnd', index: i, end: 1 };
      if (Math.hypot(pt.x - w.x2, pt.y - w.y2) <= 11) return { kind: 'wallEnd', index: i, end: 2 };
    }

    // 1.2. Direct Guide Line Body (tight 6px hit so nearby posts don't block selecting side walls)
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToWall(pt.x, pt.y, w) <= 12) {
        return { kind: 'wallLine', index: i };
      }
    }

    // 2. Pop Bumpers
    for (let i = (g.popBumpers || []).length - 1; i >= 0; i--) {
      const pb = g.popBumpers[i];
      if (Math.hypot(pt.x - pb.x, pt.y - pb.y) <= pb.r + 6) return { kind: 'popBumper', index: i };
    }

    // 3. Drop Targets
    for (let i = (g.dropTargets || []).length - 1; i >= 0; i--) {
      const dt = g.dropTargets[i];
      if (Math.hypot(pt.x - dt.x, pt.y - dt.y) <= (dt.r || 10) + 6) return { kind: 'dropTarget', index: i };
    }

    // 4. Custom Rollover Stars & Text Decals
    for (let i = (g.rolloverStars || []).length - 1; i >= 0; i--) {
      const rs = g.rolloverStars[i];
      if (Math.hypot(pt.x - rs.x, pt.y - rs.y) <= (rs.r || 16) + 6) return { kind: 'rolloverStar', index: i };
    }
    for (let i = (g.textItems || []).length - 1; i >= 0; i--) {
      const ti = g.textItems[i];
      const lines = String(ti.text || 'TEXT').split(/\/n|\\n/i);
      const maxChars = Math.max(4, ...lines.map(l => l.trim().length));
      const halfW = Math.max(22, maxChars * (ti.size || 12) * 0.38);
      const halfH = Math.max((ti.size || 12) + 6, lines.length * (ti.size || 12) * 0.65 + 6);
      const rot = ti.rot || 0;
      const dx = pt.x - ti.x;
      const dy = pt.y - ti.y;
      const lx = dx * Math.cos(-rot) - dy * Math.sin(-rot);
      const ly = dx * Math.sin(-rot) + dy * Math.cos(-rot);
      if (Math.abs(lx) <= halfW && Math.abs(ly) <= halfH) {
        return { kind: 'textItem', index: i };
      }
    }

    // 5. Saucer & Spinner
    if (g.saucer && Math.hypot(pt.x - g.saucer.x, pt.y - g.saucer.y) <= (g.saucer.r || 15) + 6) {
      return { kind: 'saucer', index: 0 };
    }
    if (g.spinner && Math.abs(pt.x - g.spinner.x) <= 20 && Math.abs(pt.y - g.spinner.y) <= 16) {
      return { kind: 'spinner', index: 0 };
    }

    // 6. Rollover Lanes & Outlanes
    for (let i = (g.rolloverLanes || []).length - 1; i >= 0; i--) {
      const rl = g.rolloverLanes[i];
      if (Math.hypot(pt.x - rl.x, pt.y - rl.y) <= (rl.r || 13) + 5) return { kind: 'rollover', index: i };
    }
    for (let i = (g.outlanes || []).length - 1; i >= 0; i--) {
      const ol = g.outlanes[i];
      if (Math.hypot(pt.x - ol.x, pt.y - ol.y) <= (ol.r || 12) + 5) return { kind: 'outlane', index: i };
    }

    // 7. Bingo Star Targets
    for (let i = (g.starTargets || []).length - 1; i >= 0; i--) {
      const st = g.starTargets[i];
      if (Math.hypot(pt.x - st.x, pt.y - st.y) <= (st.r || 18) + 5) return { kind: 'star', index: i };
    }

    // 8. Posts / Pins
    for (let i = (g.posts || []).length - 1; i >= 0; i--) {
      const p = g.posts[i];
      if (Math.hypot(pt.x - p.x, pt.y - p.y) <= p.r + 7) return { kind: 'post', index: i };
    }

    // 8.5. Rearrangeable Bingo Holes (1-25) & Return / Outhole Pocket (movable, never deletable)
    const bHoles = getHolesList(g);
    for (let i = bHoles.length - 1; i >= 0; i--) {
      const bh = bHoles[i];
      if (Math.hypot(pt.x - bh.x, pt.y - bh.y) <= (bh.r || 12.8) + 5) {
        return { kind: 'bingoHole', index: i };
      }
    }
    if (g.returnHole && Math.hypot(pt.x - g.returnHole.x, pt.y - g.returnHole.y) <= (g.returnHole.r || 14.5) + 5) {
      return { kind: 'returnHole', index: 0 };
    }

    // 9. Wall Segment Mid-Bodies
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToWall(pt.x, pt.y, w) <= 14) {
        return { kind: 'wallLine', index: i };
      }
    }

    // 10. Slingshot Triangle Interior
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (pointInTriangle(pt.x, pt.y, sl.ax, sl.ay, sl.bx, sl.by, sl.cx, sl.cy)) {
        return { kind: 'slingBody', index: i };
      }
    }

    // 11. Bottom Apron Cover Slide Pill (tucked cleanly at bottom edge y=744)
    const covVisible = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covVisible && Math.abs(pt.x - 214) <= 44 && Math.abs(pt.y - 744) <= 10) {
      return { kind: 'bgBottom', index: 0 };
    }

    return null;
  }

  function duplicateSelected() {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return;

    pushUndo();
    const copy = JSON.parse(JSON.stringify(item));
    const offset = 22;

    if (selected.kind === 'post') {
      copy.x = Math.min(412, copy.x + offset);
      copy.y = Math.min(690, copy.y + offset);
      g.posts.push(copy);
      selected = { kind: 'post', index: g.posts.length - 1 };
    } else if (selected.kind === 'popBumper') {
      copy.id = `pb_${Date.now()}`;
      copy.x = Math.min(380, copy.x + offset);
      copy.y = Math.min(620, copy.y + offset);
      g.popBumpers.push(copy);
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
    } else if (selected.kind === 'dropTarget') {
      if ((g.dropTargets || []).length >= MAX_DROP_TARGETS) {
        backglass.setStatus(`MAX ${MAX_DROP_TARGETS} DROP TARGETS ALLOWED SO THEY FIT ON THE BACKGLASS!`);
        return;
      }
      copy.id = g.dropTargets.length;
      copy.x = Math.min(385, copy.x + offset);
      copy.y = Math.min(640, copy.y + offset);
      g.dropTargets.push(copy);
      selected = { kind: 'dropTarget', index: g.dropTargets.length - 1 };
    } else if (selected.kind === 'standupTarget' || selected.kind === 'standupCorner') {
      if (!g.standupTargets) g.standupTargets = [];
      copy.id = `su_${Date.now()}`;
      const cPts = ensureStandupPts(copy);
      copy.pts = cPts.map(p => clampPlayfield(p.x + offset, p.y + offset));
      syncStandupCenter(copy);
      g.standupTargets.push(copy);
      selected = { kind: 'standupTarget', index: g.standupTargets.length - 1 };
    } else if (selected.kind === 'standupTarget' || selected.kind === 'standupCorner') {
      const pts = ensureStandupPts(item);
      syncStandupCenter(item);
      item.pts = pts.map(p => ({
        x: Math.round((item.x + (p.x - item.x) * factor) * 10) / 10,
        y: Math.round((item.y + (p.y - item.y) * factor) * 10) / 10
      }));
      item.r = Math.round(Math.max(7, Math.min(20, (item.r || 10) * factor)) * 10) / 10;
    } else if (selected.kind === 'rolloverStar') {
      copy.id = `rstar_${Date.now()}`;
      copy.x = Math.min(385, copy.x + offset);
      copy.y = Math.min(640, copy.y + offset);
      g.rolloverStars.push(copy);
      selected = { kind: 'rolloverStar', index: g.rolloverStars.length - 1 };
    } else if (selected.kind === 'textItem') {
      copy.id = `txt_${Date.now()}`;
      copy.x = Math.min(380, copy.x + offset);
      copy.y = Math.min(650, copy.y + offset);
      g.textItems.push(copy);
      selected = { kind: 'textItem', index: g.textItems.length - 1 };
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      copy.x1 += offset; copy.y1 += offset;
      copy.x2 += offset; copy.y2 += offset;
      g.wallSegments.push(copy);
      selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
    } else if (selected.kind === 'flipper') {
      copy.x = Math.min(392, copy.x + offset);
      copy.y = Math.max(120, copy.y - offset);
      g.flippers.push(copy);
      selected = { kind: 'flipper', index: g.flippers.length - 1 };
    } else if (selected.kind === 'flipper') {
      item.length = Math.round(Math.max(36, Math.min(100, (item.length || 66) * factor)));
    } else if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      copy.ax += offset; copy.ay += offset;
      copy.bx += offset; copy.by += offset;
      copy.cx += offset; copy.cy += offset;
      g.slingshots.push(copy);
      if (!g.wallSegments) g.wallSegments = [];
      g.wallSegments.push(
        { x1: copy.ax, y1: copy.ay, x2: copy.cx, y2: copy.cy },
        { x1: copy.cx, y1: copy.cy, x2: copy.bx, y2: copy.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
    }

    audio.playRelayClick(1.25);
    syncLiveTable();
    backglass.setStatus('DUPLICATED SELECTED PART!');
  }

  function resizeSelected(factor) {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return;
    if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to resize.'); return; }

    pushUndo();
    if (selected.kind === 'post') {
      item.r = Math.round(Math.max(3.5, Math.min(18, (item.r || 6) * factor)) * 10) / 10;
    } else if (selected.kind === 'popBumper') {
      item.r = Math.round(Math.max(12, Math.min(34, (item.r || 20) * factor)) * 10) / 10;
    } else if (selected.kind === 'dropTarget') {
      item.r = Math.round(Math.max(6, Math.min(18, (item.r || 10) * factor)) * 10) / 10;
    } else if (selected.kind === 'rolloverStar') {
      item.r = Math.round(Math.max(9, Math.min(28, (item.r || 16) * factor)) * 10) / 10;
    } else if (selected.kind === 'textItem') {
      item.size = Math.round(Math.max(5, Math.min(34, (item.size || 13) + (factor > 1 ? 1 : -1))));
    } else if (selected.kind === 'helpCard') {
      const oldW = item.w || 122;
      const oldH = item.h || 58;
      const cx = item.x + oldW / 2;
      const cy = item.y + oldH / 2;
      item.w = Math.round(Math.max(84, Math.min(180, oldW * factor)));
      item.h = Math.round(Math.max(46, Math.min(104, oldH * factor)));
      item.x = Math.round(Math.max(22, Math.min(418 - item.w, cx - item.w / 2)));
      item.y = Math.round(Math.max(40, Math.min(758 - item.h, cy - item.h / 2)));
    } else if (selected.kind === 'saucer' || selected.kind === 'rollover' || selected.kind === 'outlane') {
      item.r = Math.round(Math.max(8, Math.min(26, (item.r || 13) * factor)) * 10) / 10;
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      const mx = (item.x1 + item.x2) / 2;
      const my = (item.y1 + item.y2) / 2;
      item.x1 = Math.round(mx + (item.x1 - mx) * factor);
      item.y1 = Math.round(my + (item.y1 - my) * factor);
      item.x2 = Math.round(mx + (item.x2 - mx) * factor);
      item.y2 = Math.round(my + (item.y2 - my) * factor);
    } else if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      const mx = (item.ax + item.bx + item.cx) / 3;
      const my = (item.ay + item.by + item.cy) / 3;
      const oldA = [item.ax, item.ay];
      const oldB = [item.bx, item.by];
      const oldC = [item.cx, item.cy];
      item.ax = Math.round(mx + (item.ax - mx) * factor);
      item.ay = Math.round(my + (item.ay - my) * factor);
      item.bx = Math.round(mx + (item.bx - mx) * factor);
      item.by = Math.round(my + (item.by - my) * factor);
      item.cx = Math.round(mx + (item.cx - mx) * factor);
      item.cy = Math.round(my + (item.cy - my) * factor);
      moveAttachedWalls(g, oldA[0], oldA[1], item.ax, item.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], item.bx, item.by);
      moveAttachedWalls(g, oldC[0], oldC[1], item.cx, item.cy);
    }

    audio.playRelayClick(factor > 1 ? 1.2 : 0.9);
    syncLiveTable();
  }

  function onPointerDown(pt, e = null) {
    if (!active) return false;
    pointerPt = pt;
    if (e) snapKeyHeld = Boolean(e.shiftKey || e.ctrlKey);
    const g = getGeom();
    if (!g) return false;

    // Multi-Select Same-Size Mode (works identically to Align: click any 2+ items)
    if (sizeMode) {
      const hit = hitTest(pt);
      if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt' || hit.kind === 'coverCurve') return true;
      const norm = {
        kind: hit.kind === 'wallEnd' ? 'wallLine' : (hit.kind === 'slingCorner' ? 'slingBody' : hit.kind),
        index: hit.index
      };
      const existingIdx = sizeSelection.findIndex(s => s.kind === norm.kind && s.index === norm.index);
      if (existingIdx >= 0) {
        sizeSelection.splice(existingIdx, 1);
        audio.playRelayClick(0.9);
      } else {
        sizeSelection.push(norm);
        audio.playRelayClick(1.25);
      }
      updateSizeBarUI();
      const summary = sizeSelection
        .map((ref, idx) => `#${idx + 1}:${Math.round(getItemSizeMetric(ref) || 0)}px`)
        .join(' ');
      backglass.setStatus(
        sizeSelection.length > 0
          ? `📏 =SIZE (${sizeSelection.length} SEL): ${summary} — CLICK MORE ITEMS OR PRESS ✓ OK!`
          : '📏 =SIZE: CLICK 2+ ITEMS ON THE TABLE, THEN PRESS ✓ OK!'
      );
      return true;
    }

    // Multi-Select Alignment Mode: click any 2+ items
    if (alignMode) {
      const hit = hitTest(pt);
      if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt' || hit.kind === 'coverCurve') return true;
      const norm = {
        kind: hit.kind === 'wallEnd' ? 'wallLine' : (hit.kind === 'slingCorner' ? 'slingBody' : hit.kind),
        index: hit.index
      };
      const existingIdx = alignSelection.findIndex(s => s.kind === norm.kind && s.index === norm.index);
      if (existingIdx >= 0) {
        alignSelection.splice(existingIdx, 1);
        audio.playRelayClick(0.9);
      } else {
        alignSelection.push(norm);
        audio.playRelayClick(1.25);
      }
      updateAlignBarUI();
      return true;
    }

    // Hold-to-Test & Release-to-Drop Steel Ball
    if (activeTool === 'dropBall') {
      holdingTestBall = true;
      if (physics.holdTestBallAt) physics.holdTestBallAt(pt.x, pt.y);
      else if (physics.dropLiveTestBallAt) physics.dropLiveTestBallAt(pt.x, pt.y);
      return true;
    }

    if (activeTool === 'addRedPin' || activeTool === 'addYellowPin') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.posts) g.posts = [];
      g.posts.push({
        x: c.x, y: c.y,
        r: activeTool === 'addRedPin' ? 7.8 : 5.6,
        color: activeTool === 'addRedPin' ? 'red' : 'yellow',
        points: 10, litPoints: 100, lit: false, label: ''
      });
      selected = { kind: 'post', index: g.posts.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      backglass.setStatus(`ADDED ${activeTool === 'addRedPin' ? 'RED' : 'YELLOW'} PIN AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addPop') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.popBumpers) g.popBumpers = [];
      g.popBumpers.push({
        id: `pb_${Date.now()}`,
        x: c.x, y: c.y, r: 20,
        color: '#e62e24', cap: '#fff5c2',
        points: 100, litPoints: 1000, lit: false, label: ''
      });
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED POP BUMPER AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addStandup') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.standupTargets) g.standupTargets = [];
      const newSu = {
        id: `su_${Date.now()}`,
        x: c.x, y: c.y, r: 10,
        count: 2,
        rot: 0,
        color: '#ffd000',
        targetStyle: 'bullseye',
        coverStyle: (g.slingshots && g.slingshots[0] && g.slingshots[0].coverStyle) || 'classic',
        points: 500, litPoints: 1000, lit: false, label: ''
      };
      ensureStandupPts(newSu);
      g.standupTargets.push(newSu);
      selected = { kind: 'standupTarget', index: g.standupTargets.length - 1 };
      audio.playRelayClick(1.25);
      syncLiveTable();
      backglass.setStatus('Added 2-Target Standup Bank! Drag corners to mold to walls, or click 🎯 1/2/3.');
      return true;
    }

    if (activeTool === 'addDropTarget') {
      pushUndo();
      if (!g.dropTargets) g.dropTargets = [];
      if (g.dropTargets.length >= MAX_DROP_TARGETS) {
        audio.playRelayClick(0.7);
        backglass.setStatus(`MAX ${MAX_DROP_TARGETS} DROP TARGETS REACHED (FITS 1-8 ON THE BACKGLASS)!`);
        return true;
      }
      const c = clampPlayfield(pt.x, pt.y);
      const nextId = g.dropTargets.length;
      g.dropTargets.push({
        id: nextId,
        bank: c.x < 214 ? 'left' : 'right',
        x: c.x, y: c.y, r: 9.8,
        points: 500, litPoints: 1000, lit: false, label: ''
      });
      selected = { kind: 'dropTarget', index: g.dropTargets.length - 1 };
      audio.playRelayClick(1.25);
      syncLiveTable();
      backglass.setStatus(`ADDED DROP TARGET #${nextId + 1} OF ${MAX_DROP_TARGETS} AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addStar') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.rolloverStars) g.rolloverStars = [];
      g.rolloverStars.push({
        id: `rstar_${Date.now()}`,
        x: c.x, y: c.y, r: 16,
        points: 100, litPoints: 1000, lit: false, label: 'STAR'
      });
      selected = { kind: 'rolloverStar', index: g.rolloverStars.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED ROLLOVER STAR AT (${c.x}, ${c.y}) — OFF: 100 PTS | LIT: 1,000 PTS!`);
      return true;
    }

    if (activeTool === 'addText') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.textItems) g.textItems = [];
      g.textItems.push({
        id: `txt_${Date.now()}`,
        x: c.x, y: c.y,
        text: 'BONUS X2',
        size: 13,
        color: '#ffe88a',
        points: 0, litPoints: 100, lit: false
      });
      selected = { kind: 'textItem', index: g.textItems.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      backglass.setStatus('ADDED TEXT DECAL (DISPLAY-ONLY BY DEFAULT — EDIT IN "TEXT" OR SET HIT > 0 TO SCORE).');
      return true;
    }

    if (activeTool === 'addSaucer') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      g.saucer = {
        x: c.x, y: c.y, r: 15.0,
        points: 1000, litPoints: 2000, lit: false,
        label: 'SAUCER 1000',
        ejectVx: c.x > 214 ? -5.4 : 5.4,
        ejectVy: 2.6
      };
      selected = { kind: 'saucer', index: 0 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`PLACED KICKOUT SAUCER AT (${c.x}, ${c.y}) — EDIT ITS TEXT IN THE "TEXT" BOX!`);
      return true;
    }

    if (activeTool === 'addFlipper') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.flippers) g.flippers = [];
      const isRight = c.x >= 214;
      g.flippers.push({
        side: isRight ? 'right' : 'left',
        x: c.x,
        y: c.y,
        length: 66,
        restAngle: isRight ? Math.PI - 0.44 : 0.44,
        activeAngle: isRight ? Math.PI + 0.52 : -0.52
      });
      const t = resolveTable();
      if (t) {
        if (!t.features) t.features = {};
        t.features.flippers = true;
      }
      selected = { kind: 'flipper', index: g.flippers.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED ${isRight ? 'RIGHT' : 'LEFT'} FLIPPER AT (${c.x}, ${c.y}) — USE ➖/➕ TO RESIZE!`);
      return true;
    }

    if (activeTool === 'addSling') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.slingshots) g.slingshots = [];
      if (!g.wallSegments) g.wallSegments = [];
      const isRight = c.x > 214;
      const sl = isRight
        ? { side: 'right', ax: c.x + 16, ay: c.y - 34, bx: c.x - 20, by: c.y + 34, cx: c.x + 16, cy: c.y + 24, kickX: -5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false, label: '' }
        : { side: 'left', ax: c.x - 16, ay: c.y - 34, bx: c.x + 20, by: c.y + 34, cx: c.x - 16, cy: c.y + 24, kickX: 5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false, label: '' };
      g.slingshots.push(sl);
      g.wallSegments.push(
        { x1: sl.ax, y1: sl.ay, x2: sl.cx, y2: sl.cy },
        { x1: sl.cx, y1: sl.cy, x2: sl.bx, y2: sl.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED SLINGSHOT AT (${c.x}, ${c.y}).`);
      return true;
    }

    // Dedicated One-Click 〰️ SPRING Tool (ignores all pins, bumpers, holes & cards)
    if (activeTool === 'toggleSpring') {
      const found = findSpringWallAt(g.wallSegments || [], pt, 20);
      if (!found) {
        backglass.setStatus('〰️ SPRING TOOL: CLICK DIRECTLY ON ANY WALL LINE TO TOGGLE COILED SPRING.');
        return true;
      }
      applySpringToggleToWall(found.index, 'oneClickTool');
      return true;
    }

    if (activeTool === 'addWall') {
      const useSnap = Boolean((e && (e.shiftKey || e.ctrlKey)) || snapKeyHeld);
      const c = (wallStart && useSnap)
        ? snapPointTo15Deg(wallStart.x, wallStart.y, pt.x, pt.y)
        : clampPlayfield(pt.x, pt.y);
      if (!wallStart) {
        wallStart = c;
        audio.playRelayClick(1.1);
        backglass.setStatus(`WALL START (${c.x}, ${c.y}) — CLICK END POINT (HOLD SHIFT OR CTRL FOR 15° SNAP).`);
      } else {
        pushUndo();
        if (!g.wallSegments) g.wallSegments = [];
        g.wallSegments.push({ x1: wallStart.x, y1: wallStart.y, x2: c.x, y2: c.y, label: '' });
        selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
        wallStart = null;
        audio.playRelayClick(1.35);
        syncLiveTable();
        backglass.setStatus(useSnap ? 'ADDED 15°-LOCKED CHROME GUIDE LINE.' : 'ADDED CHROME GUIDE LINE.');
      }
      return true;
    }

    const hit = hitTest(pt);

    if (activeTool === 'delete') {
      if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt' || hit.kind === 'coverCurve') return true;
      if (isRefLocked(hit)) {
        backglass.setStatus('🔒 Item is LOCKED — unlock it first to delete.');
        return true;
      }
      pushUndo();
      if (hit.kind === 'post') g.posts.splice(hit.index, 1);
      else if (hit.kind === 'popBumper') g.popBumpers.splice(hit.index, 1);
      else if (hit.kind === 'dropTarget') {
        g.dropTargets.splice(hit.index, 1);
        g.dropTargets.forEach((dt, idx) => { dt.id = idx; });
      }
      else if (hit.kind === 'standupTarget' || hit.kind === 'standupCorner') g.standupTargets.splice(hit.index, 1);
      else if (hit.kind === 'rolloverStar') g.rolloverStars.splice(hit.index, 1);
      else if (hit.kind === 'textItem') g.textItems.splice(hit.index, 1);
      else if (hit.kind === 'saucer') g.saucer = null;
      else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);
      else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);
      else if (hit.kind === 'flipper') g.flippers.splice(hit.index, 1);
      else if (hit.kind === 'bingoHole' || hit.kind === 'returnHole') {
        backglass.setStatus('BINGO HOLES (1-25) & RETURN CAN BE MOVED OR ALIGNED, NOT DELETED!');
        return true;
      } else {
        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');
        return true;
      }
      selected = null;
      audio.playRelayClick(0.8);
      syncLiveTable();
      backglass.setStatus('REMOVED ELEMENT FROM PLAYFIELD.');
      return true;
    }

    // Default MOVE / SELECT
    selected = hit;
    updateInspectorUI();
    if (!hit) return true;

    if (isRefLocked(hit)) {
      dragging = null;
      backglass.setStatus('🔒 Item is LOCKED — click 🔒 LOCKED to unlock before moving or editing.');
      return true;
    }
    window.__tableEditorDraggingItem = getSelectedItem();
    preDragSnapshot = captureTableSnapshot();

    if (hit.kind === 'bgBottom') {
      const bc = ensureBottomCover();
      dragging = { ...hit, startY: pt.y, origPts: bc.pts.map(p => ({ ...p })) };
    } else if (hit.kind === 'helpCard') {
      sanitizeApronCards(g);
      const card = g.apronCards[hit.index];
      if (card) {
        dragging = { ...hit, startX: pt.x, startY: pt.y, origX: card.x, origY: card.y };
      }
    } else if (hit.kind === 'flipper') {
      const fl = g.flippers[hit.index];
      if (fl) dragging = { ...hit, startX: pt.x, startY: pt.y, origX: fl.x, origY: fl.y };
    } else if (hit.kind === 'standupTarget') {
      const su = (g.standupTargets || [])[hit.index];
      const pts = ensureStandupPts(su);
      dragging = { ...hit, startX: pt.x, startY: pt.y, origPts: pts.map(p => ({ ...p })) };
    } else if (hit.kind === 'standupCorner') {
      const su = (g.standupTargets || [])[hit.index];
      ensureStandupPts(su);
      dragging = { ...hit };
    } else if (hit.kind === 'wallLine') {
      const w = g.wallSegments[hit.index];
      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };
    } else if (hit.kind === 'slingBody') {
      const sl = g.slingshots[hit.index];
      dragging = { ...hit, lastX: pt.x, lastY: pt.y, orig: { ...sl } };
    } else {
      dragging = { ...hit };
    }
    return true;
  }

  function onPointerMove(pt, e = null) {
    pointerPt = pt;
    if (e) snapKeyHeld = Boolean(e.shiftKey || e.ctrlKey);
    if (!active) return false;

    if (holdingTestBall && activeTool === 'dropBall') {
      if (physics.holdTestBallAt) physics.holdTestBallAt(pt.x, pt.y);
      return true;
    }

    if (!dragging) return false;
    const g = getGeom();
    if (!g) return false;
    const c = clampPlayfield(pt.x, pt.y);

    if (dragging.kind === 'coverCurve') {
      const bc = ensureBottomCover();
      if (bc && bc.pts && bc.pts.length === 6) {
        const baseMidY = (bc.pts[2].y + bc.pts[3].y) / 2;
        let dy = Math.round((pt.y - baseMidY) * 2);
        if (Math.abs(dy) <= 4) dy = 0; // Easy snap back to flat if desired
        bc.curveDy = Math.max(-50, Math.min(84, dy));
      }
    } else if (dragging.kind === 'wallCurve') {
      const w = (g.wallSegments || [])[dragging.index];
      if (w) {
        const midX = (w.x1 + w.x2) / 2;
        const midY = (w.y1 + w.y2) / 2;
        if (Math.hypot(c.x - midX, c.y - midY) <= 5) {
          delete w.cx;
          delete w.cy;
        } else {
          w.cx = Math.round(2 * c.x - midX);
          w.cy = Math.round(2 * c.y - midY);
        }
      }
    } else if (dragging.kind === 'coverPt') {
      const bc = ensureBottomCover();
      if (bc && bc.pts[dragging.index]) {
        const idx = dragging.index;
        const ny = Math.round(Math.max(540, Math.min(752, pt.y)));
        bc.pts[idx].y = ny;
        // Outer left (0) and outer right (5) stay anchored to the cabinet walls; inner 4 corners move freely in X & Y
        if (idx === 0) bc.pts[idx].x = 22;
        else if (idx === 5) bc.pts[idx].x = 418;
        else bc.pts[idx].x = Math.round(Math.max(30, Math.min(412, pt.x)));
      }
    } else if (dragging.kind === 'bgBottom') {
      const bc = ensureBottomCover();
      if (bc && dragging.origPts) {
        const dy = Math.round(pt.y - dragging.startY);
        const minOrig = Math.min(...dragging.origPts.map(p => p.y));
        const maxOrig = Math.max(...dragging.origPts.map(p => p.y));
        const clampedDy = Math.max(540 - minOrig, Math.min(754 - maxOrig, dy));
        bc.enabled = true;
        bc.pts = dragging.origPts.map(p => ({ x: p.x, y: p.y + clampedDy }));
      }
    } else if (dragging.kind === 'slingCorner') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const xKey = `${dragging.corner}x`;
        const yKey = `${dragging.corner}y`;
        const oldX = sl[xKey];
        const oldY = sl[yKey];
        sl[xKey] = c.x;
        sl[yKey] = c.y;
        moveAttachedWalls(g, oldX, oldY, c.x, c.y);
      }
    } else if (dragging.kind === 'slingBody') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const dx = Math.round(pt.x - dragging.lastX);
        const dy = Math.round(pt.y - dragging.lastY);
        if (dx !== 0 || dy !== 0) {
          dragging.lastX += dx;
          dragging.lastY += dy;
          const oldA = [sl.ax, sl.ay];
          const oldB = [sl.bx, sl.by];
          const oldC = [sl.cx, sl.cy];
          sl.ax += dx; sl.ay += dy;
          sl.bx += dx; sl.by += dy;
          sl.cx += dx; sl.cy += dy;
          moveAttachedWalls(g, oldA[0], oldA[1], sl.ax, sl.ay);
          moveAttachedWalls(g, oldB[0], oldB[1], sl.bx, sl.by);
          moveAttachedWalls(g, oldC[0], oldC[1], sl.cx, sl.cy);
        }
      }
    } else if (dragging.kind === 'helpCard') {
      const card = (g.apronCards || [])[dragging.index];
      if (card && Number.isFinite(dragging.origX) && Number.isFinite(dragging.origY)) {
        const nextX = dragging.origX + (pt.x - dragging.startX);
        const nextY = dragging.origY + (pt.y - dragging.startY);
        if (Number.isFinite(nextX) && Number.isFinite(nextY)) {
          card.x = Math.round(Math.max(22, Math.min(418 - card.w, nextX)));
          card.y = Math.round(Math.max(40, Math.min(758 - card.h, nextY)));
        }
      }
    } else if (dragging.kind === 'flipper') {
      const fl = (g.flippers || [])[dragging.index];
      if (fl && Number.isFinite(dragging.origX) && Number.isFinite(dragging.origY)) {
        fl.x = Math.round(Math.max(36, Math.min(406, dragging.origX + (pt.x - dragging.startX))));
        fl.y = Math.round(Math.max(120, Math.min(710, dragging.origY + (pt.y - dragging.startY))));
      }
    } else if (dragging.kind === 'bingoHole') {
      const bHoles = ensureEditableHoles(g);
      if (bHoles[dragging.index]) {
        bHoles[dragging.index].x = c.x;
        bHoles[dragging.index].y = c.y;
      }
    } else if (dragging.kind === 'returnHole' && g.returnHole) {
      g.returnHole.x = c.x;
      g.returnHole.y = Math.round(Math.max(520, Math.min(726, pt.y)));
    } else if (dragging.kind === 'post') {
      g.posts[dragging.index].x = c.x;
      g.posts[dragging.index].y = c.y;
    } else if (dragging.kind === 'popBumper') {
      g.popBumpers[dragging.index].x = c.x;
      g.popBumpers[dragging.index].y = c.y;
    } else if (dragging.kind === 'standupCorner') {
      const su = (g.standupTargets || [])[dragging.index];
      if (su && Array.isArray(su.pts) && su.pts[dragging.corner]) {
        su.pts[dragging.corner].x = c.x;
        su.pts[dragging.corner].y = c.y;
        syncStandupCenter(su);
      }
    } else if (dragging.kind === 'standupTarget') {
      const su = (g.standupTargets || [])[dragging.index];
      if (su) {
        if (!Array.isArray(dragging.origPts) || !Number.isFinite(dragging.startX)) {
          dragging.startX = pt.x;
          dragging.startY = pt.y;
          dragging.origPts = ensureStandupPts(su).map(p => ({ ...p }));
        }
        const dx = Math.round(pt.x - dragging.startX);
        const dy = Math.round(pt.y - dragging.startY);
        su.pts = dragging.origPts.map(p => clampPlayfield(p.x + dx, p.y + dy));
        syncStandupCenter(su);
      }
    } else if (dragging.kind === 'dropTarget') {
      g.dropTargets[dragging.index].x = c.x;
      g.dropTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'rolloverStar') {
      g.rolloverStars[dragging.index].x = c.x;
      g.rolloverStars[dragging.index].y = c.y;
    } else if (dragging.kind === 'textItem') {
      g.textItems[dragging.index].x = c.x;
      g.textItems[dragging.index].y = c.y;
    } else if (dragging.kind === 'rollover') {
      g.rolloverLanes[dragging.index].x = c.x;
      g.rolloverLanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'outlane') {
      g.outlanes[dragging.index].x = c.x;
      g.outlanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'star') {
      g.starTargets[dragging.index].x = c.x;
      g.starTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'saucer' && g.saucer) {
      g.saucer.x = c.x;
      g.saucer.y = c.y;
    } else if (dragging.kind === 'spinner' && g.spinner) {
      g.spinner.x = c.x;
      g.spinner.y = c.y;
    } else if (dragging.kind === 'wallEnd') {
      const w = g.wallSegments[dragging.index];
      const useSnap = Boolean((e && (e.shiftKey || e.ctrlKey)) || snapKeyHeld);
      if (dragging.end === 1) {
        const p1 = useSnap ? snapPointTo15Deg(w.x2, w.y2, pt.x, pt.y) : c;
        w.x1 = p1.x; w.y1 = p1.y;
      } else {
        const p2 = useSnap ? snapPointTo15Deg(w.x1, w.y1, pt.x, pt.y) : c;
        w.x2 = p2.x; w.y2 = p2.y;
      }
    } else if (dragging.kind === 'wallLine') {
      const w = g.wallSegments[dragging.index];
      const dx = Math.round(pt.x - dragging.startX);
      const dy = Math.round(pt.y - dragging.startY);
      w.x1 = dragging.orig.x1 + dx;
      w.y1 = dragging.orig.y1 + dy;
      w.x2 = dragging.orig.x2 + dx;
      w.y2 = dragging.orig.y2 + dy;
      if (typeof dragging.orig.cx === 'number' && typeof dragging.orig.cy === 'number') {
        w.cx = dragging.orig.cx + dx;
        w.cy = dragging.orig.cy + dy;
      }
      if (typeof dragging.orig.cx === 'number' && typeof dragging.orig.cy === 'number') {
        w.cx = dragging.orig.cx + dx;
        w.cy = dragging.orig.cy + dy;
      }
    }

    syncLiveTable();
    return true;
  }

  function onPointerUp() {
    if (holdingTestBall) {
      holdingTestBall = false;
      if (physics.releaseHeldTestBall) {
        physics.releaseHeldTestBall(pointerPt.x, pointerPt.y);
      }
      return true;
    }
    if (!dragging) return false;
    dragging = null;
    window.__tableEditorDraggingItem = null;
    if (preDragSnapshot && preDragSnapshot !== captureTableSnapshot()) {
      pushUndo(preDragSnapshot);
    }
    preDragSnapshot = null;
    syncLiveTable();
    return true;
  }

  function drawOverlay(ctx) {
    if (!active) return;
    const g = getGeom();
    if (!g) return;

    ctx.save();
    ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
    for (let gx = 40; gx <= 416; gx += 20) {
      for (let gy = 40; gy <= 700; gy += 20) {
        ctx.fillRect(gx - 0.8, gy - 0.8, 1.6, 1.6);
      }
    }

    // Highlight all walls when 〰️ SPRING tool is active (emerald = spring, amber = chrome + W# badges)
    if (activeTool === 'toggleSpring' && !alignMode && !sizeMode) {
      for (let i = 0; i < (g.wallSegments || []).length; i++) {
        const w = g.wallSegments[i];
        ctx.save();
        ctx.strokeStyle = w.isSpring ? 'rgba(52, 211, 153, 0.88)' : 'rgba(251, 191, 36, 0.78)';
        ctx.lineWidth = 3.2;
        ctx.setLineDash([5, 4]);
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        if (Number.isFinite(w.cx) && Number.isFinite(w.cy)) ctx.quadraticCurveTo(w.cx, w.cy, w.x2, w.y2);
        else ctx.lineTo(w.x2, w.y2);
        ctx.stroke();
        ctx.setLineDash([]);
        const mx = Number.isFinite(w.cx) ? (0.25 * w.x1 + 0.5 * w.cx + 0.25 * w.x2) : (w.x1 + w.x2) / 2;
        const my = Number.isFinite(w.cy) ? (0.25 * w.y1 + 0.5 * w.cy + 0.25 * w.y2) : (w.y1 + w.y2) / 2;
        ctx.fillStyle = w.isSpring ? '#10b981' : '#f59e0b';
        ctx.beginPath();
        ctx.roundRect(mx - 15, my - 7, 30, 14, 4);
        ctx.fill();
        ctx.fillStyle = '#09090b';
        ctx.font = 'bold 8.5px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`W${i + 1}`, mx, my + 0.5);
        ctx.restore();
      }
    }

    // Wall handles
    for (let i = 0; i < (g.wallSegments || []).length; i++) {
      const w = g.wallSegments[i];
      const isSel = !alignMode && !sizeMode && selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd' || selected.kind === 'wallCurve') && selected.index === i;
      if (isSel) {
        ctx.save();
        ctx.strokeStyle = 'rgba(56, 232, 255, 0.72)';
        ctx.lineWidth = 2.4;
        ctx.setLineDash([6, 4]);
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        if (typeof w.cx === 'number' && typeof w.cy === 'number') {
          ctx.quadraticCurveTo(w.cx, w.cy, w.x2, w.y2);
        } else {
          ctx.lineTo(w.x2, w.y2);
        }
        ctx.stroke();
        ctx.restore();

        // Emerald diamond curve-bend handle at line midpoint
        const wh = getWallCurveHandle(w);
        if (wh) {
          ctx.save();
          ctx.translate(wh.x, wh.y);
          ctx.fillStyle = selected.kind === 'wallCurve' ? '#38e8ff' : '#34d399';
          ctx.strokeStyle = '#062912';
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(0, -5.5); ctx.lineTo(5.5, 0); ctx.lineTo(0, 5.5); ctx.lineTo(-5.5, 0);
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
          ctx.restore();
        }
      }
      for (const [ex, ey] of [[w.x1, w.y1], [w.x2, w.y2]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ffcf54';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(ex, ey, 4.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    // Standup Bank 4 moldable corner handles (yellow=front target face, purple=back wall edge)
    for (let i = 0; i < (g.standupTargets || []).length; i++) {
      const su = g.standupTargets[i];
      const pts = ensureStandupPts(su);
      const isSuSel = !alignMode && !sizeMode && selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner') && selected.index === i;
      ctx.save();
      if (isSuSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y); ctx.lineTo(pts[1].x, pts[1].y);
        ctx.lineTo(pts[2].x, pts[2].y); ctx.lineTo(pts[3].x, pts[3].y);
        ctx.closePath();
        ctx.stroke();
      }
      for (let ci = 0; ci < 4; ci++) {
        const cp = pts[ci];
        const isCornerSel = isSuSel && selected.kind === 'standupCorner' && selected.corner === ci;
        // Front target-face corners (0,1) = bright yellow; back wall-molding corners (2,3) = purple
        ctx.fillStyle = isCornerSel ? '#38e8ff' : (ci < 2 ? '#ffd000' : '#d946ef');
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(cp.x, cp.y, isCornerSel ? 5.6 : 4.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }

    // Slingshot handles
    for (let i = 0; i < (g.slingshots || []).length; i++) {
      const sl = g.slingshots[i];
      const isSel = !alignMode && !sizeMode && selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(sl.ax, sl.ay);
        ctx.lineTo(sl.bx, sl.by);
        ctx.lineTo(sl.cx, sl.cy);
        ctx.closePath();
        ctx.stroke();
      }
      for (const [sx, sy] of [[sl.ax, sl.ay], [sl.bx, sl.by], [sl.cx, sl.cy]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ff7b47';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    // Bottom Apron Cover 6 draggable corner handles (reshape to match any drain rails!)
    const covOnNow = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covOnNow) {
      const cpts = getCoverPts();
      ctx.save();
      for (let i = 0; i < cpts.length; i++) {
        const cp = cpts[i];
        const isPtSel = !alignMode && !sizeMode && selected && selected.kind === 'coverPt' && selected.index === i;
        ctx.fillStyle = isPtSel ? '#38e8ff' : '#d946ef';
        ctx.strokeStyle = '#faf5ff';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(cp.x, cp.y, isPtSel ? 6.2 : 5.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      // Drop Curve diamond handle (drag down/up to curve the center notch around BALL RETURN / OUTHOLE)
      const cch = getCoverCurveHandle();
      const isCurveSel = !alignMode && !sizeMode && selected && selected.kind === 'coverCurve';
      ctx.save();
      ctx.translate(cch.x, cch.y);
      ctx.fillStyle = isCurveSel ? '#38e8ff' : '#f472b6';
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(0, -6.5); ctx.lineTo(6.5, 0); ctx.lineTo(0, 6.5); ctx.lineTo(-6.5, 0);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
      ctx.restore();
    }

    // Flipper edit pivot handles & selection outline
    for (let i = 0; i < (g.flippers || []).length; i++) {
      const fl = g.flippers[i];
      const len = fl.length || 66;
      const ang = fl.restAngle ?? (fl.side === 'right' ? Math.PI - 0.44 : 0.44);
      const tx = fl.x + Math.cos(ang) * len;
      const ty = fl.y + Math.sin(ang) * len;
      const isFlSel = !alignMode && !sizeMode && selected && selected.kind === 'flipper' && selected.index === i;
      ctx.save();
      if (isFlSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 4;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(fl.x, fl.y);
        ctx.lineTo(tx, ty);
        ctx.stroke();
      }
      ctx.fillStyle = isFlSel ? '#38e8ff' : '#ffcf54';
      ctx.strokeStyle = '#140c06';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(fl.x, fl.y, isFlSel ? 6.2 : 5.0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    // Moveable Help Cards edit outline (click & drag to reposition anywhere)
    for (let i = 0; i < (g.apronCards || []).length; i++) {
      const card = g.apronCards[i];
      const isCardSel = !alignMode && !sizeMode && selected && selected.kind === 'helpCard' && selected.index === i;
      ctx.save();
      ctx.strokeStyle = isCardSel ? '#38e8ff' : 'rgba(56, 232, 255, 0.35)';
      ctx.lineWidth = isCardSel ? 2.6 : 1.2;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.roundRect(card.x - 1, card.y - 1, card.w + 2, card.h + 2, 6);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    }

    // Compact Bottom Apron Cover Slide Pill tucked at y=744 (never covers corner handles!)
    const covShown = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covShown) {
      const isBgSel = !alignMode && !sizeMode && selected && selected.kind === 'bgBottom';
      ctx.save();
      ctx.fillStyle = isBgSel ? '#38e8ff' : 'rgba(147, 51, 234, 0.9)';
      ctx.strokeStyle = '#faf5ff';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.roundRect(172, 736, 84, 15, 4);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = isBgSel ? '#0c0a09' : '#ffffff';
      ctx.font = 'bold 8px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('↕ SLIDE COVER', 214, 744);
      ctx.restore();
    }

    // Multi-Select Alignment (lime) or Same-Size (amber) numbered badges (1, 2, 3, 4...)
    if (alignMode || sizeMode) {
      const list = alignMode ? alignSelection : sizeSelection;
      const ringColor = alignMode ? '#a3e635' : '#fbbf24';
      const txtColor = alignMode ? '#142605' : '#291502';
      list.forEach((ref, idx) => {
        const c = getItemCenter(ref);
        if (!c) return;
        const itemObj = getItemByRef(ref);
        if ((ref.kind === 'wallLine' || ref.kind === 'wallEnd') && itemObj) {
          ctx.strokeStyle = ringColor;
          ctx.lineWidth = 5;
          ctx.beginPath();
          ctx.moveTo(itemObj.x1, itemObj.y1);
          ctx.lineTo(itemObj.x2, itemObj.y2);
          ctx.stroke();
        } else if ((ref.kind === 'slingBody' || ref.kind === 'slingCorner') && itemObj) {
          ctx.strokeStyle = ringColor;
          ctx.lineWidth = 3.5;
          ctx.beginPath();
          ctx.moveTo(itemObj.ax, itemObj.ay);
          ctx.lineTo(itemObj.bx, itemObj.by);
          ctx.lineTo(itemObj.cx, itemObj.cy);
          ctx.closePath();
          ctx.stroke();
        }
        ctx.strokeStyle = ringColor;
        ctx.lineWidth = 2.8;
        ctx.beginPath();
        ctx.arc(c.x, c.y, c.r + 7, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = ringColor;
        ctx.beginPath();
        ctx.arc(c.x + c.r + 4, c.y - c.r - 2, 7.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = txtColor;
        ctx.font = 'bold 9px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        const isMaster = alignMode && idx === 0;
        if (isMaster) {
          ctx.fillStyle = '#fde047';
          ctx.beginPath();
          ctx.arc(c.x + c.r + 4, c.y - c.r - 2, 9, 0, Math.PI * 2);
          ctx.fill();
          ctx.fillStyle = '#291502';
        }
        ctx.fillText(isMaster ? '★1' : String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);
      });
    } else {
      const selItem = getSelectedItem();
      if (selItem && selected && !['wallLine', 'wallEnd', 'wallCurve', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt', 'coverCurve', 'helpCard', 'flipper', 'standupTarget', 'standupCorner'].includes(selected.kind)) {
        const sr = selected.kind === 'textItem'
          ? Math.max(20, (selItem.text || 'TEXT').length * (selItem.size || 12) * 0.36)
          : (selItem.r || 14) + 6;
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 2.6;
        ctx.setLineDash([5, 3]);
        ctx.beginPath();
        ctx.arc(selItem.x, selItem.y, sr, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }

    if (wallStart && activeTool === 'addWall') {
      const endPt = snapKeyHeld
        ? snapPointTo15Deg(wallStart.x, wallStart.y, pointerPt.x, pointerPt.y)
        : clampPlayfield(pointerPt.x, pointerPt.y);
      ctx.strokeStyle = snapKeyHeld ? '#42e87a' : '#38e8ff';
      ctx.lineWidth = 3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(wallStart.x, wallStart.y);
      ctx.lineTo(endPt.x, endPt.y);
      ctx.stroke();
      ctx.setLineDash([]);

      const deg = Math.round(((Math.atan2(endPt.y - wallStart.y, endPt.x - wallStart.x) * 180 / Math.PI) + 360) % 180);
      const lenPx = Math.round(Math.hypot(endPt.x - wallStart.x, endPt.y - wallStart.y));
      const mx = (wallStart.x + endPt.x) / 2;
      const my = (wallStart.y + endPt.y) / 2 - 12;
      ctx.fillStyle = 'rgba(12, 18, 28, 0.9)';
      ctx.strokeStyle = snapKeyHeld ? '#42e87a' : '#38e8ff';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.roundRect(mx - 36, my - 8, 72, 16, 4);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = snapKeyHeld ? '#8affb0' : '#7ef4ff';
      ctx.font = 'bold 8.5px Share Tech Mono, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${deg}°${snapKeyHeld ? '🔒' : ''} ${lenPx}px`, mx, my);
    }

    // v3.9.15 Pulsing Target Highlight & Lock Badge for Selected Item (great for finding hidden items!)
    const hlItem = getSelectedItem();
    if (!alignMode && !sizeMode && hlItem && selected) {
      const cPos = getItemCenter(selected);
      if (cPos && Number.isFinite(cPos.x) && Number.isFinite(cPos.y)) {
        const pulse = 0.5 + 0.5 * Math.sin(performance.now() * 0.008);
        const hr = Math.max(16, (cPos.r || 14) + 8 + pulse * 4);
        const lockedNow = isRefLocked(selected);
        ctx.save();
        ctx.strokeStyle = lockedNow ? '#facc15' : '#38e8ff';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(cPos.x, cPos.y, hr, 0, Math.PI * 2);
        ctx.stroke();

        // Short crosshair ticks at N/S/E/W so even tiny or hidden items jump right out!
        for (const [tx1, ty1, tx2, ty2] of [
          [cPos.x - hr - 5, cPos.y, cPos.x - hr + 2, cPos.y],
          [cPos.x + hr - 2, cPos.y, cPos.x + hr + 5, cPos.y],
          [cPos.x, cPos.y - hr - 5, cPos.x, cPos.y - hr + 2],
          [cPos.x, cPos.y + hr - 2, cPos.x, cPos.y + hr + 5]
        ]) {
          ctx.beginPath();
          ctx.moveTo(tx1, ty1);
          ctx.lineTo(tx2, ty2);
          ctx.stroke();
        }

        if (lockedNow) {
          ctx.fillStyle = '#facc15';
          ctx.strokeStyle = '#1c1917';
          ctx.lineWidth = 1.4;
          ctx.beginPath();
          ctx.roundRect(cPos.x - 10, cPos.y - hr - 15, 20, 14, 4);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = '#1c1917';
          ctx.font = 'bold 9px sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('🔒', cPos.x, cPos.y - hr - 8);
        }
        ctx.restore();
      }
    }

    // High Crown Info Banner (y = -30..0, stays clear of working playfield)
    const selItem = getSelectedItem();
    if (!alignMode && !sizeMode && holdingTestBall) {
      ctx.fillStyle = 'rgba(10, 26, 20, 0.94)';
      ctx.strokeStyle = '#42e87a';
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.roundRect(14, -30, 432, 29, 6);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#8affb0';
      ctx.font = 'bold 10px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('🎱 HOLDING BALL — TOUCH PARTS TO TEST SCORE & LIGHTS | RELEASE TO DROP', 230, -15.5);
    } else if (!alignMode && !sizeMode && selItem && selected) {
      const titleMap = {
        post: selItem.color === 'red' ? '🔴 RED PIN' : '🟡 YELLOW PIN',
        popBumper: '💥 POP BUMPER',
        standupCorner: '🧱 MOLD HOUSING CORNER',
        standupTarget: `🧱 STANDUP BANK (${(selItem.count || 1)} TGT)`,
        dropTarget: `🎯 DROP TARGET #${(selItem.id ?? selected.index) + 1}`,
        rolloverStar: '⭐ ROLLOVER STAR',
        textItem: '🔤 TEXT DECAL',
        saucer: '🕳️ SAUCER HOLE',
        spinner: '🌀 SPINNER',
        rollover: `🅰️ LANE ${selItem.label || ''}`,
        outlane: '⚡ OUTLANE',
        star: '★ BINGO STAR',
        wallLine: '📏 GUIDE LINE',
        wallEnd: '📏 LINE END',
        slingBody: '📐 SLINGSHOT',
        flipper: `⚡ ${(selItem.side || 'left').toUpperCase()} FLIPPER (LEN:${Math.round(selItem.length || 66)})`,
        slingCorner: '📐 SLINGSHOT',
        coverCurve: '⌒ APRON DROP CURVE',
        wallCurve: '⌒ GUIDE LINE CURVE',
        coverPt: '🛡️ APRON COVER CORNER',
        helpCard: '📋 HELP / INSTRUCTION CARD',
        bingoHole: `🕳️ BINGO HOLE #${selItem.num || ''}`,
        returnHole: selItem.isOuthole ? '🕳️ OUTHOLE DRAIN' : '🕳️ BALL RETURN HOLE',
        bgBottom: '🛡️ BOTTOM APRON COVER'
      };
      const title = titleMap[selected.kind] || 'SELECTED';
      const ptsInfo = (selItem.points !== undefined)
        ? ` • HIT:${selItem.points} LIT:${selItem.litPoints ?? selItem.points * 2}${selItem.lit ? ' (LIT)' : ''}`
        : '';
      const desc = ITEM_DESCRIPTIONS[selected.kind] || '';

      ctx.fillStyle = 'rgba(12, 18, 28, 0.94)';
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.roundRect(14, -30, 432, 29, 6);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#7ef4ff';
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${title}${ptsInfo}`, 230, -21);

      ctx.fillStyle = '#f5ebd6';
      ctx.font = '600 8px Inter, sans-serif';
      ctx.fillText(desc, 230, -9);
    }

    ctx.restore();
  }

  // Load saved custom & modified tables from persistent SQLite (/api/tables)
  function applyTableRows(rows, targetList, isShared = false) {
    for (const row of rows) {
      if (!row || !row.id || !row.geometry) continue;
      sanitizeApronCards(row.geometry);
      const idx = targetList.findIndex(t => t.id === row.id);
      if (idx >= 0) {
        targetList[idx].geometry = row.geometry;
        targetList[idx].hideBgArt = Boolean(row.geometry._hideBgArt);
        targetList[idx].vectorBg = row.geometry._vectorBg || null;
        targetList[idx].svgBg = row.geometry._svgBg || null;
        if (row.geometry._customTheme) {
          targetList[idx].customTheme = row.geometry._customTheme;
          targetList[idx].theme = {
            ...(targetList[idx].theme || {}),
            glassBg: row.geometry._customTheme.glassBg,
            marqueeBg: row.geometry._customTheme.marqueeBg
          };
        }
        targetList[idx]._hasSavedMod = true;
      } else {
        const base = targetList.find(t => t.id === row.baseTableId) || targetList[0];
        if (!base) continue;
        const clone = JSON.parse(JSON.stringify(base));
        clone.id = row.id;
        clone.name = row.name || 'CUSTOM TABLE';
        clone.manufacturer = isShared ? 'SHARED TABLE' : 'CUSTOM SQLITE';
        clone.description = row.description || `Custom mod based on ${base.name}.`;
        clone.geometry = row.geometry;
        clone.hideBgArt = Boolean(row.geometry._hideBgArt);
        clone.vectorBg = row.geometry._vectorBg || null;
        clone.svgBg = row.geometry._svgBg || null;
        if (row.geometry._customTheme) {
          clone.customTheme = row.geometry._customTheme;
          clone.theme = {
            ...(clone.theme || {}),
            glassBg: row.geometry._customTheme.glassBg,
            marqueeBg: row.geometry._customTheme.marqueeBg
          };
        }
        clone._isCustom = true;
        clone._baseTableId = row.baseTableId || base.id;
        targetList.push(clone);
      }
    }
  }

  // Load shared GitHub tables (www/tables/shared_tables.json) first, then overlay local SQLite (/api/tables)
  async function loadSavedTables(tableList = tables) {
    const targetList = Array.isArray(tableList) ? tableList : [];
    let allRows = [];

    try {
      const sharedResp = await fetch(`./tables/shared_tables.json?v=3.5.0&_=${Date.now()}`);
      if (sharedResp.ok) {
        const sharedData = await sharedResp.json();
        const sharedRows = Array.isArray(sharedData.tables) ? sharedData.tables : [];
        applyTableRows(sharedRows, targetList, true);
        allRows = sharedRows;
      }
    } catch (_) {}

    try {
      const resp = await fetch('/api/tables');
      if (resp.ok) {
        const data = await resp.json();
        const rows = Array.isArray(data.tables) ? data.tables : [];
        applyTableRows(rows, targetList, false);
        allRows = rows;
      }
    } catch (_) {}

    if (onTablesChanged) onTablesChanged();
    return allRows;
  }

  // Export all saved SQLite tables to a downloadable shared_tables.json file
  async function exportAllTablesToJson() {
    try {
      const resp = await fetch('/api/tables');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      const rows = Array.isArray(data.tables) ? data.tables : [];
      if (rows.length === 0) {
        backglass.setStatus('NO SAVED EDITS IN SQLITE YET — CLICK 💾 SAVE ON A TABLE FIRST!');
        return;
      }
      const bundle = {
        ok: true,
        exportedAt: new Date().toISOString(),
        tables: rows
      };
      const blob = new Blob([JSON.stringify(bundle, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'shared_tables.json';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      audio.playWinChime();
      backglass.setStatus(`📤 EXPORTED ${rows.length} TABLE${rows.length === 1 ? '' : 'S'} TO shared_tables.json!`);
    } catch (err) {
      backglass.setStatus(`EXPORT ERROR: ${err.message}`);
    }
  }

  // Import a shared_tables.json file directly into persistent SQLite (/api/tables)
  async function importTablesFromFile(file) {
    if (!file) return;
    try {
      const sharedResp = await fetch(`./tables/shared_tables.json?v=3.5.1&_=${Date.now()}`);
      if (sharedResp.ok) {
        const sharedData = await sharedResp.json();
        const sharedRows = Array.isArray(sharedData.tables) ? sharedData.tables : [];
        applyTableRows(sharedRows, targetList, true);
        allRows = sharedRows;
      }
    } catch (_) {}

    try {
      const resp = await fetch('/api/tables');
      if (resp.ok) {
        const data = await resp.json();
        const rows = Array.isArray(data.tables) ? data.tables : [];
        applyTableRows(rows, targetList, false);
        allRows = rows;
      }
    } catch (_) {}

    if (onTablesChanged) onTablesChanged();
    return allRows;
  }

  let lastExportJsonStr = '';

  function openShareModal(jsonText) {
    const modal = document.getElementById('shareJsonModal');
    const box = document.getElementById('shareJsonBox');
    if (box) box.value = jsonText || '';
    if (modal) {
      modal.classList.remove('hidden');
      modal.classList.add('flex');
      if (box) {
        box.focus();
        box.select();
      }
    }
  }

  function closeShareModal() {
    const modal = document.getElementById('shareJsonModal');
    if (!modal) return;
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }

  // Open HTTP-safe Share Modal (Copy JSON directly or Download shared_tables.json)
  async function exportAllTablesToJson() {
    try {
      const resp = await fetch('/api/tables');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      const rows = Array.isArray(data.tables) ? data.tables : [];
      if (rows.length === 0) {
        backglass.setStatus('NO SAVED EDITS IN SQLITE YET — CLICK 💾 SAVE ON A TABLE FIRST!');
        return;
      }
      const bundle = {
        ok: true,
        exportedAt: new Date().toISOString(),
        tables: rows
      };
      lastExportJsonStr = JSON.stringify(bundle, null, 2);
      backglass.closeModal('tablesModal');
      openShareModal(lastExportJsonStr);
      backglass.setStatus(`📤 READY TO SHARE ${rows.length} TABLE${rows.length === 1 ? '' : 'S'} — CLICK 📋 COPY JSON OR 💾 DOWNLOAD!`);
    } catch (err) {
      backglass.setStatus(`EXPORT ERROR: ${err.message}`);
    }
  }

  function downloadShareJsonFile() {
    const box = document.getElementById('shareJsonBox');
    const text = (box && box.value.trim()) || lastExportJsonStr;
    if (!text) return;
    const blob = new Blob([text], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'shared_tables.json';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    backglass.setStatus('💾 DOWNLOADING shared_tables.json (IF CHROME WARNS ON HTTP, CLICK "KEEP").');
  }

  async function copyShareJsonToClipboard() {
    const box = document.getElementById('shareJsonBox');
    const text = (box && box.value.trim()) || lastExportJsonStr;
    if (!text) return;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
      } else if (box) {
        box.select();
        document.execCommand('copy');
      }
      audio.playWinChime();
      backglass.setStatus('📋 COPIED ALL TABLES JSON TO CLIPBOARD! SEND IT TO YOUR BROTHER TO PASTE & IMPORT.');
    } catch (_) {
      if (box) {
        box.select();
        document.execCommand('copy');
      }
      backglass.setStatus('📋 SELECTED JSON — PRESS CTRL+C TO COPY!');
    }
  }

  async function importTablesFromJsonText(text) {
    try {
      const parsed = JSON.parse(text);
      const rows = Array.isArray(parsed)
        ? parsed
        : (Array.isArray(parsed.tables) ? parsed.tables : []);

      if (rows.length === 0) {
        backglass.setStatus('IMPORT FAILED: NO TABLES FOUND IN THAT JSON.');
        return;
      }

      let importedCount = 0;
      for (const row of rows) {
        if (!row || !row.id || !row.geometry) continue;
        const resp = await fetch('/api/tables', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            id: row.id,
            baseTableId: row.baseTableId || row.id,
            name: row.name || 'IMPORTED TABLE',
            description: row.description || 'Imported custom table.',
            geometry: row.geometry
          })
        });
        if (resp.ok) importedCount++;
      }

      await loadSavedTables(tables);
      if (typeof onReloadTable === 'function') onReloadTable();
      closeShareModal();
      backglass.closeModal('tablesModal');
      audio.playWinChime();
      backglass.setStatus(`📥 IMPORTED ${importedCount} TABLE${importedCount === 1 ? '' : 'S'} INTO SQLITE! OPEN "TABLES" TO PLAY.`);
    } catch (err) {
      backglass.setStatus(`IMPORT ERROR: ${err.message}`);
    }
  }

  // Import a shared_tables.json file directly into persistent SQLite (/api/tables)
  async function importTablesFromFile(file) {
    if (!file) return;
    const text = await file.text();
    await importTablesFromJsonText(text);
  }
  // Save current table geometry (+ hideBgArt + customTheme + bgBottomY) to server.py SQLite API
  async function saveToServer(targetId, targetName, isCustom = false) {
    const t = resolveTable();
    if (!t) return;

    const geomPayload = JSON.parse(JSON.stringify(t.geometry));
    geomPayload._hideBgArt = Boolean(t.hideBgArt);
    geomPayload._customTheme = t.customTheme || null;
    geomPayload._vectorBg = t.vectorBg || null;
    geomPayload._svgBg = t.svgBg || null;
    geomPayload._savedCredits = typeof state?.credits === 'number' ? state.credits : 15;
    const baseTableId = t._baseTableId || t.id;

    try {
      const resp = await fetch('/api/tables', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: targetId,
          baseTableId,
          name: targetName,
          description: isCustom ? `Custom table based on ${t.name} (SQLite).` : (t.description || ''),
          geometry: geomPayload
        })
      });
      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.error || `HTTP ${resp.status}`);
      }

      if (isCustom && Array.isArray(tables)) {
        const existingIdx = tables.findIndex(x => x.id === targetId);
        const clone = JSON.parse(JSON.stringify(t));
        clone.id = targetId;
        clone.name = targetName;
        clone.manufacturer = 'CUSTOM SQLITE';
        clone.description = `Custom table based on ${t.name} (SQLite).`;
        clone.geometry = geomPayload;
        clone.hideBgArt = Boolean(t.hideBgArt);
        clone.customTheme = t.customTheme || null;
        clone._isCustom = true;
        clone._baseTableId = baseTableId;
        if (existingIdx >= 0) tables[existingIdx] = clone;
        else tables.push(clone);
        if (typeof onSelectTable === 'function') onSelectTable(targetId);
      } else if (typeof onReloadTable === 'function') {
        t._hasSavedMod = true;
      }

      audio.playWinChime();
      backglass.setStatus(`💾 SAVED "${targetName}" TO PERSISTENT SQLITE!`);
      if (onTablesChanged) await onTablesChanged(targetId);
    } catch (err) {
      backglass.setStatus(`SAVE ERROR: ${err.message}`);
    }
  }

  async function resetCurrentTable() {
    const t = resolveTable();
    if (!t) return;
    try {
      await fetch(`/api/tables/${encodeURIComponent(t.id)}`, { method: 'DELETE' });
      backglass.setStatus('RESET TO FACTORY DEFAULT — RELOADING...');
      setTimeout(() => window.location.reload(), 350);
    } catch (err) {
      backglass.setStatus(`RESET ERROR: ${err.message}`);
    }
  }

  // Register global input & overlay hooks expected by input.js and renderer.js
  window.__tableEditorInput = {
    onDown: (pt, e) => onPointerDown(pt, e),
    onMove: (pt, e) => onPointerMove(pt, e),
    onUp: () => onPointerUp()
  };
  window.__tableEditorOverlay = (ctx) => drawOverlay(ctx);

  // Bind toolbar & inspector buttons
  if (toggleBtn) toggleBtn.addEventListener('click', () => toggle());
  (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      audio.playRelayClick(1.1);
      setTool(btn.dataset.edtool);
    });
  });

  // Align button & Bottom Align Bar handlers
  if (alignBtn) {
    alignBtn.addEventListener('click', () => {
      audio.playRelayClick(1.2);
      if (sizeMode) exitSizeMode();
      if (alignMode) {
        exitAlignMode('ALIGN MODE CANCELLED.');
      } else {
        alignMode = true;
        alignSelection = [];
        updateAlignBarUI();
        backglass.setStatus('⊞ ALIGN: PICK TOP/BOT/LEFT/RIGHT/CTR, CLICK 2+ ITEMS ON TABLE, THEN CLICK ✓ OK!');
      }
    });
  }
  (alignBarEl || document).querySelectorAll('.ed-align-dir').forEach(btn => {
    btn.addEventListener('click', () => {
      alignDir = btn.dataset.aligndir || 'top';
      audio.playRelayClick(1.15);
      updateAlignBarUI();
    });
  });
  document.getElementById('edAlignOkBtn')?.addEventListener('click', applyAlignment);
  document.getElementById('edAlignCancelBtn')?.addEventListener('click', () => exitAlignMode('ALIGN CANCELLED.'));

  // Same-Size button & Bottom Same-Size Bar handlers
  if (sizeBtn) {
    sizeBtn.addEventListener('click', () => {
      audio.playRelayClick(1.2);
      if (alignMode) exitAlignMode();
      if (sizeMode) {
        exitSizeMode('SAME-SIZE MODE CANCELLED.');
      } else {
        sizeMode = true;
        sizeSelection = [];
        updateSizeBarUI();
        backglass.setStatus('📏 =SIZE: CLICK 2+ ITEMS ON THE TABLE, PICK 1ST/AVG/MIN/MAX, THEN CLICK ✓ OK!');
      }
    });
  }
  (sizeBarEl || document).querySelectorAll('.ed-size-rule').forEach(btn => {
    btn.addEventListener('click', () => {
      sizeRule = btn.dataset.sizerule || 'first';
      audio.playRelayClick(1.15);
      updateSizeBarUI();
    });
  });
  document.getElementById('edSizeOkBtn')?.addEventListener('click', applySameSize);
  document.getElementById('edSizeCancelBtn')?.addEventListener('click', () => exitSizeMode('SAME-SIZE CANCELLED.'));

  if (dupBtn) dupBtn.addEventListener('click', duplicateSelected);
  if (shrinkBtn) shrinkBtn.addEventListener('click', () => resizeSelected(0.85));
  if (growBtn) growBtn.addEventListener('click', () => resizeSelected(1.18));

  if (hitPtsInput) {
    hitPtsInput.addEventListener('change', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.points = Math.max(0, parseInt(hitPtsInput.value, 10) || 0);
      syncLiveTable();
      backglass.setStatus(`SET HIT VALUE TO ${item.points} PTS.`);
    });
  }

  if (litPtsInput) {
    litPtsInput.addEventListener('change', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.litPoints = Math.max(0, parseInt(litPtsInput.value, 10) || 0);
      syncLiveTable();
      backglass.setStatus(`SET LIT VALUE TO ${item.litPoints} PTS.`);
    });
  }

  if (toggleLitBtn) {
    toggleLitBtn.addEventListener('click', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.lit = !item.lit;
      audio.playRelayClick(item.lit ? 1.25 : 0.9);
      syncLiveTable();
      backglass.setStatus(item.lit ? 'ELEMENT LIT! WILL SCORE ITS LIT VALUE.' : 'ELEMENT UNLIT.');
    });
  }

  if (labelTextInput) {
    labelTextInput.addEventListener('input', () => {
      const item = getSelectedItem();
      if (!item || !selected) return;
      if (isRefLocked(selected)) { updateInspectorUI(); backglass.setStatus('🔒 Item is LOCKED — unlock to edit text.'); return; }
      const val = labelTextInput.value.toUpperCase();
      if (selected.kind === 'textItem') item.text = val;
      else if (selected.kind === 'helpCard') item.title = val;
      else item.label = val;
      syncLiveTable();
    });
  }

  if (toggleCoverBtn) {
    toggleCoverBtn.addEventListener('click', () => {
      const bc = ensureBottomCover();
      if (!bc) return;
      pushUndo();
      bc.enabled = bc.enabled === false ? true : false;
      audio.playRelayClick(bc.enabled ? 1.2 : 0.9);
      syncLiveTable();
      backglass.setStatus(bc.enabled ? '🛡️ BOTTOM APRON COVER SHOWN (DRAG ↕ COVER LINE TO ADJUST HEIGHT).' : '🛡️ BOTTOM APRON COVER HIDDEN.');
    });
  }

  if (apronStyleBtn) {
    apronStyleBtn.addEventListener('click', () => {
      const bc = ensureBottomCover();
      if (!bc) return;
      bc.enabled = true;
      const cur = bc.style || 'classic';
      const next = APRON_STYLES[(APRON_STYLES.indexOf(cur) + 1) % APRON_STYLES.length];
      pushUndo();
      bc.style = next;
      audio.playRelayClick(1.22);
      syncLiveTable();
      backglass.setStatus(`🎨 APRON STYLE: ${next.toUpperCase()} — CLICK 💾 SAVE TO PERSIST IN SQLITE!`);
    });
  }

  if (genThemeBtn) {
    genThemeBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (!t) return;
      t.hideBgArt = false;
      pushUndo();
      t.customTheme = generateProceduralTheme();
      audio.playWinChime();
      syncLiveTable();
      backglass.setStatus(`🎲 GENERATED MATCHING PLAYFIELD & BACKGLASS THEME "${t.customTheme.name}" — CLICK SAVE TO KEEP IT!`);
    });
  }

  if (cycleThemeBtn) {
    cycleThemeBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (!t) return;
      themePresetIdx = (themePresetIdx + 1) % PRESET_THEMES.length;
      const preset = PRESET_THEMES[themePresetIdx];
      t.hideBgArt = preset.hideBgArt;
      t.customTheme = preset.customTheme ? JSON.parse(JSON.stringify(preset.customTheme)) : null;
      audio.playRelayClick(1.15);
      syncLiveTable();
      backglass.setStatus(`🎨 THEME SET TO "${preset.name}" (MATCHING PLAYFIELD + GLASS).`);
    });
  }

  const saveBtn = document.getElementById('edSaveBtn');
  if (saveBtn) {
    saveBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (t) saveToServer(t.id, t.name, Boolean(t._isCustom));
    });
  }

  const saveAsBtn = document.getElementById('edSaveAsBtn');
  if (saveAsBtn && saveModal) {
    saveAsBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (saveNameInput) saveNameInput.value = `${t ? t.name : 'CUSTOM'} MOD`;
      saveModal.classList.remove('hidden');
      saveModal.classList.add('flex');
      if (saveNameInput) saveNameInput.focus();
    });
  }

  const closeSaveModal = () => {
    if (!saveModal) return;
    saveModal.classList.add('hidden');
    saveModal.classList.remove('flex');
  };
  document.getElementById('closeSaveTableBtn')?.addEventListener('click', closeSaveModal);
  document.getElementById('cancelSaveTableBtn')?.addEventListener('click', closeSaveModal);
  document.getElementById('confirmSaveTableBtn')?.addEventListener('click', () => {
    const rawName = (saveNameInput?.value || '').trim();
    if (!rawName) return;
    const slug = 'custom-' + rawName.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '-' + String(Date.now()).slice(-4);
    closeSaveModal();
    saveToServer(slug, rawName.toUpperCase(), true);
  });

  if (undoBtn) undoBtn.addEventListener('click', performUndo);

  const openResetConfirm = () => {
    const t = resolveTable();
    if (!t || !resetModal) return;
    if (resetConfirmMsg) {
      resetConfirmMsg.textContent = t._isCustom
        ? `Are you sure you want to permanently DELETE your custom table "${t.name}" from SQLite?`
        : `Are you sure you want to reset "${t.name}" back to its factory default layout? Any unsaved/saved edits to this table will be removed.`;
    }
    resetModal.classList.remove('hidden');
    resetModal.classList.add('flex');
  };
  const closeResetConfirm = () => {
    if (!resetModal) return;
    resetModal.classList.add('hidden');
    resetModal.classList.remove('flex');
  };
  document.getElementById('edResetBtn')?.addEventListener('click', openResetConfirm);
  document.getElementById('closeResetModalBtn')?.addEventListener('click', closeResetConfirm);
  document.getElementById('cancelResetModalBtn')?.addEventListener('click', closeResetConfirm);
  document.getElementById('confirmResetModalBtn')?.addEventListener('click', () => {
    closeResetConfirm();
    resetCurrentTable();
  });
  document.getElementById('btnExportTables')?.addEventListener('click', exportAllTablesToJson);
  const importFileInput = document.getElementById('importTablesFile');
  document.getElementById('btnImportTables')?.addEventListener('click', () => {
    if (importFileInput) {
      importFileInput.value = '';
      importFileInput.click();
    }
  });
  importFileInput?.addEventListener('change', (e) => {
    const f = e.target.files && e.target.files[0];
    if (f) importTablesFromFile(f);
  });

  document.getElementById('closeShareJsonBtn')?.addEventListener('click', closeShareModal);
  document.getElementById('btnCopyShareJson')?.addEventListener('click', copyShareJsonToClipboard);
  document.getElementById('btnDownloadShareJson')?.addEventListener('click', downloadShareJsonFile);
  document.getElementById('btnApplyPastedJson')?.addEventListener('click', () => {
    const box = document.getElementById('shareJsonBox');
    if (box && box.value.trim()) importTablesFromJsonText(box.value.trim());
  });

  // 🖼️ BG JSON / SVG Modal Wiring
  const bgJsonModal = document.getElementById('bgJsonModal');
  const bgJsonTextarea = document.getElementById('bgJsonTextarea');
  const closeBgJsonModal = () => {
    if (!bgJsonModal) return;
    bgJsonModal.classList.add('hidden');
    bgJsonModal.classList.remove('flex');
  };
  document.getElementById('edBgJsonBtn')?.addEventListener('click', () => {
    const t = resolveTable();
    if (!bgJsonModal || !t) return;
    if (bgJsonTextarea) {
      if (t.svgBg) bgJsonTextarea.value = t.svgBg;
      else if (t.vectorBg) bgJsonTextarea.value = JSON.stringify(t.vectorBg, null, 2);
      else bgJsonTextarea.value = JSON.stringify(VECTOR_BG_PRESETS.goldVault, null, 2);
    }
    bgJsonModal.classList.remove('hidden');
    bgJsonModal.classList.add('flex');
  });
  document.getElementById('closeBgJsonBtn')?.addEventListener('click', closeBgJsonModal);
  document.querySelectorAll('.bg-json-preset').forEach(btn => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.bgpreset;
      const preset = VECTOR_BG_PRESETS[key];
      if (preset && bgJsonTextarea) {
        bgJsonTextarea.value = JSON.stringify(preset, null, 2);
        audio.playRelayClick(1.15);
      }
    });
  });
  document.getElementById('btnCopyBgJson')?.addEventListener('click', async () => {
    const txt = bgJsonTextarea?.value || '';
    if (!txt) return;
    try {
      if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(txt);
      else { bgJsonTextarea.select(); document.execCommand('copy'); }
      backglass.setStatus('📋 COPIED BACKGROUND JSON/SVG TO CLIPBOARD!');
    } catch (_) {
      bgJsonTextarea?.select();
      document.execCommand('copy');
    }
  });
  document.getElementById('btnClearBgJson')?.addEventListener('click', () => {
    const t = resolveTable();
    if (!t) return;
    pushUndo();
    t.vectorBg = null;
    t.svgBg = null;
    syncLiveTable();
    closeBgJsonModal();
    backglass.setStatus('↺ CLEARED CUSTOM JSON/SVG BACKGROUND (RESTORED DEFAULT ART).');
  });
  document.getElementById('btnApplyBgJson')?.addEventListener('click', () => {
    const t = resolveTable();
    const raw = (bgJsonTextarea?.value || '').trim();
    if (!t || !raw) return;
    try {
      pushUndo();
      if (raw.startsWith('<svg')) {
        t.svgBg = raw;
        t.vectorBg = null;
        t.hideBgArt = false;
        syncLiveTable();
        closeBgJsonModal();
        audio.playWinChime();
        backglass.setStatus('🖼️ APPLIED CUSTOM SVG BACKGROUND — CLICK 💾 SAVE TO STORE IN SQLITE!');
      } else {
        const parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== 'object') throw new Error('JSON must be an object');
        t.vectorBg = parsed;
        t.svgBg = null;
        t.hideBgArt = false;
        syncLiveTable();
        closeBgJsonModal();
        audio.playWinChime();
        backglass.setStatus(`🖼️ APPLIED JSON BACKGROUND "${parsed.name || 'CUSTOM'}" — CLICK 💾 SAVE TO STORE IN SQLITE!`);
      }
    } catch (err) {
      backglass.setStatus(`BG JSON ERROR: ${err.message}`);
    }
  });

  document.getElementById('edCopySpringLogBtn')?.addEventListener('click', async () => {
    const txt = getSpringLogText() || document.getElementById('edSpringLogText')?.textContent || '';
    if (!txt) return;
    let copied = false;
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(txt);
        copied = true;
      }
    } catch (_) {}
    if (!copied) {
      try {
        const ta = document.createElement('textarea');
        ta.value = txt;
        ta.style.position = 'fixed';
        ta.style.left = '-9999px';
        document.body.appendChild(ta);
        ta.focus();
        ta.select();
        copied = document.execCommand('copy');
        document.body.removeChild(ta);
      } catch (_) {}
    }
    backglass.setStatus(copied ? '📋 COPIED FULL SPRING TRACE LOG TO CLIPBOARD!' : 'SELECT & COPY THE GREEN LOG TEXT ABOVE.');
  });


  // v3.9.5 🎨 SLING 3D Cover Color Cycling & 🚀 PULL & LAUNCH Test Button in Edit Workbench
  const slingStyleBtn = document.getElementById('edSlingStyleBtn');
  const SLING_STYLES = ['classic', 'match', 'amber', 'cyan', 'ruby', 'emerald'];

  function updateSlingStyleButton() {
    if (!slingStyleBtn) return;
    const gCur = getGeom();
    if (selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner')) {
      const su = (gCur?.standupTargets || [])[selected.index];
      slingStyleBtn.textContent = `🎨 COVER: ${(su?.coverStyle || 'classic').toUpperCase()}`;
      return;
    }
    let st = 'classic';
    if (selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner')) {
      const sl = (gCur?.slingshots || [])[selected.index];
      if (sl && sl.coverStyle) st = sl.coverStyle;
    } else if (gCur?.slingshots?.length) {
      st = gCur.slingshots[0].coverStyle || 'classic';
    }
    slingStyleBtn.textContent = `🎨 SLING: ${st.toUpperCase()}`;
  }

  if (slingStyleBtn) {
    slingStyleBtn.addEventListener('click', () => {
      const gCur = getGeom();
      if (selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner')) {
        const su = (gCur?.standupTargets || [])[selected.index];
        if (!su) return;
        pushUndo();
        const cur = su.coverStyle || 'classic';
        const next = SLING_STYLES[(SLING_STYLES.indexOf(cur) + 1) % SLING_STYLES.length];
        su.coverStyle = next;
        syncLiveTable(false);
        updateSlingStyleButton();
        backglass.setStatus(`Standup 3D housing cover set to ${next.toUpperCase()} (press C for target disc color).`);
        return;
      }
      if (!gCur || !gCur.slingshots || gCur.slingshots.length === 0) {
        backglass.setStatus('NO SLINGSHOTS ON THIS TABLE — ADD ONE WITH 📐 +SLING FIRST!');
        return;
      }
      pushUndo();
      const isSlingSel = selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner');
      const targets = isSlingSel ? [gCur.slingshots[selected.index]].filter(Boolean) : gCur.slingshots;
      const cur = targets[0]?.coverStyle || 'classic';
      const next = SLING_STYLES[(SLING_STYLES.indexOf(cur) + 1) % SLING_STYLES.length];
      for (const sl of targets) sl.coverStyle = next;
      if (!isSlingSel && Array.isArray(gCur.standupTargets)) {
        for (const su of gCur.standupTargets) su.coverStyle = next;
      }
      syncLiveTable(false);
      updateSlingStyleButton();
      backglass.setStatus(`🎨 3D SLINGSHOT COVER SET TO "${next.toUpperCase()}" — CLICK 💾 SAVE TO KEEP!`);
    });
  }

  // 🚀 PULL & LAUNCH Button inside Edit Mode: hold to pull real plunger, release to fire live ball!
  const edLaunchBtn = document.getElementById('edLaunchBtn');
  if (edLaunchBtn) {
    let edLaunching = false;
    const startEdPull = (e) => {
      e.preventDefault();
      audio.ensureContext();
      edLaunching = true;
      if (physics.startEditPlunger) physics.startEditPlunger();
      edLaunchBtn.textContent = '🚀 PULLING...';
    };
    const endEdPull = (e) => {
      if (!edLaunching) return;
      if (e) e.preventDefault();
      edLaunching = false;
      if (physics.releaseEditPlunger) physics.releaseEditPlunger();
      edLaunchBtn.textContent = '🚀 PULL & LAUNCH';
      backglass.setStatus('Launched live test ball from shooter lane!');
    };
    edLaunchBtn.addEventListener('pointerdown', startEdPull);
    edLaunchBtn.addEventListener('pointerup', endEdPull);
    edLaunchBtn.addEventListener('pointerleave', endEdPull);
    edLaunchBtn.addEventListener('pointercancel', endEdPull);
    window.addEventListener('pointerup', endEdPull);
  }


  // v3.9.9 Standup Target Rotation (↻ ROT button + 'R' key) & Face Color Cycling
  const rotBtn = document.getElementById('edRotateBtn');
  const STANDUP_COLORS = [
    { name: 'YELLOW', hex: '#ffd000' },
    { name: 'RED',    hex: '#ef4444' },
    { name: 'CYAN',   hex: '#38bdf8' },
    { name: 'GREEN',  hex: '#34d399' },
    { name: 'WHITE',  hex: '#f8fafc' }
  ];

  function rotateSelectedStandup(stepDeg = 15) {
    const item = getSelectedItem();
    if (!item || !selected) return false;
    if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to rotate.'); return false; }

    if (selected.kind === 'textItem') {
      pushUndo();
      const curDeg = Math.round(((item.rot || 0) * 180) / Math.PI);
      const nextDeg = (curDeg + stepDeg + 360) % 360;
      item.rot = (nextDeg * Math.PI) / 180;
      syncLiveTable(false);
      backglass.setStatus(`Rotated text decal to ${nextDeg}° (click Save to keep).`);
      return true;
    }

    if (selected.kind !== 'standupTarget' && selected.kind !== 'standupCorner') return false;
    pushUndo();
    const pts = ensureStandupPts(item);
    syncStandupCenter(item);
    const rad = (stepDeg * Math.PI) / 180;
    const cos = Math.cos(rad);
    const sin = Math.sin(rad);
    item.pts = pts.map(p => ({
      x: Math.round((item.x + (p.x - item.x) * cos - (p.y - item.y) * sin) * 10) / 10,
      y: Math.round((item.y + (p.x - item.x) * sin + (p.y - item.y) * cos) * 10) / 10
    }));
    const curDeg = Math.round(((item.rot || 0) * 180) / Math.PI);
    const nextDeg = (curDeg + stepDeg + 360) % 360;
    item.rot = (nextDeg * Math.PI) / 180;
    syncStandupCenter(item);
    syncLiveTable(false);
    backglass.setStatus(`Rotated standup bank to ${nextDeg}° (click Save to keep).`);
    return true;
  }

  if (rotBtn) {
    rotBtn.addEventListener('click', (e) => {
      e.preventDefault();
      rotateSelectedStandup(15);
    });
  }

  window.addEventListener('keydown', (e) => {
    if (!active) return;
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (e.key && e.key.toLowerCase() === 'r' && selected && ['standupTarget', 'standupCorner', 'textItem'].includes(selected.kind)) {
      e.preventDefault();
      rotateSelectedStandup(e.shiftKey ? -15 : 15);
    }
  });


  // v3.9.11 🎯 1/2/3 Target Count Toggle & 'C' Key Target Disc Color Cycle
  const standupCountBtn = document.getElementById('edStandupCountBtn');
  if (standupCountBtn) {
    standupCountBtn.addEventListener('click', (e) => {
      e.preventDefault();
      const item = getSelectedItem();
      if (!item || !selected || (selected.kind !== 'standupTarget' && selected.kind !== 'standupCorner')) return;
      pushUndo();
      const cur = Math.max(1, Math.min(3, parseInt(item.count, 10) || 1));
      const next = (cur % 3) + 1; // 1 -> 2 -> 3 -> 1
      item.count = next;
      // Rebuild clean default width for the new target count while preserving center & rotation
      syncStandupCenter(item);
      delete item.pts;
      ensureStandupPts(item);
      syncLiveTable(false);
      backglass.setStatus(`Standup housing set to ${next} target${next > 1 ? 's' : ''}! Drag corners to mold to wall.`);
    });
  }

  window.addEventListener('keydown', (e) => {
    if (!active) return;
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (e.key && e.key.toLowerCase() === 'c' && selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner')) {
      e.preventDefault();
      const su = getSelectedItem();
      if (!su) return;
      pushUndo();
      const curIdx = STANDUP_COLORS.findIndex(c => c.hex.toLowerCase() === String(su.color || '#ffd000').toLowerCase());
      const nextCol = STANDUP_COLORS[(curIdx + 1) % STANDUP_COLORS.length];
      su.color = nextCol.hex;
      syncLiveTable(false);
      backglass.setStatus(`Standup target disc color set to ${nextCol.name}!`);
    }
  });


  // v3.9.15 Bind Lock/Unlock & Item Searcher (◀ / ▶) Buttons
  document.getElementById('edLockBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    if (!selected) return;
    pushUndo();
    const nextLocked = !isRefLocked(selected);
    setRefLocked(selected, nextLocked);
    syncLiveTable(false);
    backglass.setStatus(nextLocked ? '🔒 Locked selected item (click Save to persist).' : '🔓 Unlocked selected item.');
  });
  document.getElementById('edLockAllBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    setAllItemsLocked(true);
  });
  document.getElementById('edUnlockAllBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    setAllItemsLocked(false);
  });
  document.getElementById('edPrevItemBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    stepItemSearch(-1);
  });
  document.getElementById('edNextItemBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    stepItemSearch(1);
  });


  // v3.9.16 🎯 FACE Classic Target Style Cycler (BULLSEYE / STAR / STRIPE / SOLID)
  const TARGET_FACE_STYLES = ['bullseye', 'star', 'stripe', 'solid'];
  document.getElementById('edTargetStyleBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    const item = getSelectedItem();
    if (!item || !selected || (selected.kind !== 'standupTarget' && selected.kind !== 'standupCorner')) return;
    if (isRefLocked(selected)) {
      backglass.setStatus('🔒 Item is LOCKED — unlock it first to change target face style.');
      return;
    }
    pushUndo();
    const cur = item.targetStyle || 'bullseye';
    const next = TARGET_FACE_STYLES[(TARGET_FACE_STYLES.indexOf(cur) + 1) % TARGET_FACE_STYLES.length];
    item.targetStyle = next;
    syncLiveTable(false);
    backglass.setStatus(`Target face style set to ${next.toUpperCase()} (press C for color, Save to keep).`);
  });

  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));

  // Precision Keyboard Controls in 🛠️ EDIT mode:
  //   - Arrow Keys: move selected item/corner/endpoint millimetrically (1px)
  //   - Shift + Arrow Keys: resize selected item in fine steps
  //   - Space: blocked from feeding/launching a ball
  //   - Escape: deselect or cancel Align / Same-Size mode
  function nudgeSelectedByKey(dx, dy) {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return false;
    if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to move.'); return false; }
    if (Date.now() - lastKeyUndoTs > 700) { pushUndo(); }
    lastKeyUndoTs = Date.now();

    if (selected.kind === 'coverPt') {
      const bc = ensureBottomCover();
      const ptObj = bc?.pts?.[selected.index];
      if (!ptObj) return false;
      ptObj.y = Math.round(Math.max(540, Math.min(752, ptObj.y + dy)));
      if (selected.index === 0) ptObj.x = 22;
      else if (selected.index === 5) ptObj.x = 418;
      else ptObj.x = Math.round(Math.max(30, Math.min(412, ptObj.x + dx)));
    } else if (selected.kind === 'bgBottom') {
      const bc = ensureBottomCover();
      if (!bc || !Array.isArray(bc.pts)) return false;
      const minY = Math.min(...bc.pts.map(p => p.y));
      const maxY = Math.max(...bc.pts.map(p => p.y));
      const cdy = Math.max(540 - minY, Math.min(754 - maxY, dy));
      bc.enabled = true;
      bc.pts = bc.pts.map(p => ({ x: p.x, y: p.y + cdy }));
    } else if (selected.kind === 'standupCorner') {
      const pts = ensureStandupPts(item);
      if (pts[selected.corner]) {
        pts[selected.corner].x = Math.round(Math.max(24, Math.min(416, pts[selected.corner].x + dx)));
        pts[selected.corner].y = Math.round(Math.max(26, Math.min(710, pts[selected.corner].y + dy)));
        syncStandupCenter(item);
      }
    } else if (selected.kind === 'standupTarget') {
      const pts = ensureStandupPts(item);
      item.pts = pts.map(p => clampPlayfield(p.x + dx, p.y + dy));
      syncStandupCenter(item);
    } else if (selected.kind === 'helpCard') {
      item.x = Math.round(Math.max(22, Math.min(418 - item.w, item.x + dx)));
      item.y = Math.round(Math.max(40, Math.min(758 - item.h, item.y + dy)));
    } else if (selected.kind === 'wallEnd') {
      if (selected.end === 1) {
        item.x1 = Math.round(Math.max(24, Math.min(416, item.x1 + dx)));
        item.y1 = Math.round(Math.max(26, Math.min(710, item.y1 + dy)));
      } else {
        item.x2 = Math.round(Math.max(24, Math.min(416, item.x2 + dx)));
        item.y2 = Math.round(Math.max(26, Math.min(710, item.y2 + dy)));
      }
    } else if (selected.kind === 'wallLine') {
      item.x1 = Math.round(item.x1 + dx);
      item.y1 = Math.round(item.y1 + dy);
      item.x2 = Math.round(item.x2 + dx);
      item.y2 = Math.round(item.y2 + dy);
    } else if (selected.kind === 'slingCorner') {
      const xKey = `${selected.corner}x`;
      const yKey = `${selected.corner}y`;
      const oldX = item[xKey];
      const oldY = item[yKey];
      const nx = Math.round(Math.max(24, Math.min(416, oldX + dx)));
      const ny = Math.round(Math.max(26, Math.min(710, oldY + dy)));
      item[xKey] = nx;
      item[yKey] = ny;
      moveAttachedWalls(g, oldX, oldY, nx, ny);
    } else if (selected.kind === 'slingBody') {
      const oldA = [item.ax, item.ay];
      const oldB = [item.bx, item.by];
      const oldC = [item.cx, item.cy];
      item.ax += dx; item.ay += dy;
      item.bx += dx; item.by += dy;
      item.cx += dx; item.cy += dy;
      moveAttachedWalls(g, oldA[0], oldA[1], item.ax, item.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], item.bx, item.by);
      moveAttachedWalls(g, oldC[0], oldC[1], item.cx, item.cy);
    } else if (typeof item.x === 'number' && typeof item.y === 'number') {
      item.x = Math.round(Math.max(24, Math.min(416, item.x + dx)));
      item.y = Math.round(Math.max(26, Math.min(710, item.y + dy)));
    } else {
      return false;
    }

    syncLiveTable();
    const posStr = (typeof item.x === 'number' && typeof item.y === 'number')
      ? `(${item.x}, ${item.y})`
      : '';
    backglass.setStatus(`🛠️ NUDGED 1PX ${posStr} — ARROWS: MOVE 1PX | SHIFT+ARROWS: RESIZE`);
    return true;
  }

  function resizeSelectedByKey(key) {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return false;
    if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to resize.'); return false; }
    if (Date.now() - lastKeyUndoTs > 700) { pushUndo(); }
    lastKeyUndoTs = Date.now();

    const grow = key === 'ArrowRight' || key === 'ArrowUp';
    const delta = grow ? 1 : -1;

    if (selected.kind === 'helpCard') {
      // Shift+Left/Right adjusts width; Shift+Up/Down adjusts height
      const oldW = item.w || 122;
      const oldH = item.h || 58;
      if (key === 'ArrowRight' || key === 'ArrowLeft') {
        const dw = key === 'ArrowRight' ? 2 : -2;
        const cx = item.x + oldW / 2;
        item.w = Math.round(Math.max(76, Math.min(196, oldW + dw)));
        item.x = Math.round(Math.max(22, Math.min(418 - item.w, cx - item.w / 2)));
      } else {
        const dh = key === 'ArrowDown' ? 2 : -2;
        const cy = item.y + oldH / 2;
        item.h = Math.round(Math.max(42, Math.min(116, oldH + dh)));
        item.y = Math.round(Math.max(40, Math.min(758 - item.h, cy - item.h / 2)));
      }
      syncLiveTable();
      backglass.setStatus(`🛠️ HELP CARD SIZE: ${item.w}×${item.h}px (SHIFT+←/→ WIDTH, SHIFT+↑/↓ HEIGHT)`);
      return true;
    }

    if (selected.kind === 'flipper') {
      item.length = Math.round(Math.max(36, Math.min(100, (item.length || 66) + delta * 2)));
      syncLiveTable();
      backglass.setStatus(`🛠️ FLIPPER LENGTH: ${item.length}px`);
      return true;
    }

    if (selected.kind === 'textItem') {
      item.size = Math.round(Math.max(5, Math.min(34, (item.size || 13) + delta)));
      syncLiveTable();
      backglass.setStatus(`🛠️ TEXT SIZE: ${item.size}px`);
      return true;
    }

    if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      const curLen = Math.hypot(item.x2 - item.x1, item.y2 - item.y1);
      if (curLen >= 4) {
        const nextLen = Math.max(8, curLen + delta * 2);
        setItemSizeMetric(selected, nextLen);
        syncLiveTable();
        backglass.setStatus(`🛠️ LINE LENGTH: ${Math.round(nextLen)}px`);
      }
      return true;
    }

    if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      resizeSelected(grow ? 1.03 : 0.97);
      backglass.setStatus(`🛠️ RESIZED SLINGSHOT (${grow ? '+3%' : '-3%'})`);
      return true;
    }

    if (['post', 'popBumper', 'dropTarget', 'standupTarget', 'rolloverStar', 'saucer', 'rollover', 'outlane'].includes(selected.kind)) {
      const stepR = 0.5 * delta;
      item.r = Math.round(Math.max(3.5, Math.min(34, (item.r || 10) + stepR)) * 10) / 10;
      syncLiveTable();
      backglass.setStatus(`🛠️ RADIUS: ${item.r}px`);
      return true;
    }

    return false;
  }

  window.addEventListener('keydown', (e) => {
    if (!active) return;
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') {
      if (e.key === 'Escape') document.activeElement.blur();
      return;
    }

    if (e.key === 'Shift' || e.key === 'Control') {
      snapKeyHeld = true;
    }

    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') {
      e.preventDefault();
      performUndo();
      return;
    }

    // Block Spacebar completely in Edit Mode so it never feeds a ball or scrolls
    if (e.code === 'Space') {
      e.preventDefault();
      return;
    }

    if (e.key === 'Escape') {
      e.preventDefault();
      if (alignMode) exitAlignMode('ALIGN CANCELLED.');
      else if (sizeMode) exitSizeMode('SAME-SIZE CANCELLED.');
      else {
        selected = null;
        updateInspectorUI();
      }
      return;
    }

    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
      e.preventDefault();
      if (!selected) {
        backglass.setStatus('🛠️ CLICK AN ITEM FIRST — THEN USE ARROWS TO MOVE 1PX OR SHIFT+ARROWS TO RESIZE.');
        return;
      }
      if (e.shiftKey) {
        resizeSelectedByKey(e.key);
      } else {
        const dx = e.key === 'ArrowLeft' ? -1 : (e.key === 'ArrowRight' ? 1 : 0);
        const dy = e.key === 'ArrowUp' ? -1 : (e.key === 'ArrowDown' ? 1 : 0);
        nudgeSelectedByKey(dx, dy);
      }
    }
  });


  window.addEventListener('keyup', (e) => {
    if (e.key === 'Shift' || e.key === 'Control') {
      snapKeyHeld = Boolean(e.shiftKey || e.ctrlKey);
    }
  });

  return {
    isActive: () => active,
    toggle,
    setTool,
    loadSavedTables,
    onPointerDown,
    onPointerMove,
    onPointerUp,
    drawOverlay
  };
}
