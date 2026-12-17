// =============================================================================
// ISOLATED SPRING-RAIL MODULE (Bally SP-112A Coiled Extension Springs)
// [SPRING_DEBUG_LOG] Removable timestamped diagnostic trace included below.
// =============================================================================

const TRACE_STORAGE_KEY = '__springTrace';
let traceStartPerf = 0;
let traceEntries = [];

export function springLogReset(actionLabel) {
  traceStartPerf = performance.now();
  const stamp = new Date().toISOString().slice(11, 23);
  const line = `[SPRING_LOG ${stamp} +0.00ms] === ${actionLabel} ===`;
  traceEntries = [line];
  console.info(line);
  const box = document.getElementById('edSpringLogText');
  if (box) box.textContent = traceEntries.slice(-12).join('\n');
  try {
    localStorage.setItem(TRACE_STORAGE_KEY, JSON.stringify({
      active: true,
      startedAt: new Date().toISOString(),
      entries: traceEntries
    }));
  } catch (_) {}
}

export function springLog(stage, detail = null) {
  const nowPerf = performance.now();
  const dt = traceStartPerf ? (nowPerf - traceStartPerf).toFixed(2) : '0.00';
  const stamp = new Date().toISOString().slice(11, 23);
  const suffix = detail !== null ? ` | ${typeof detail === 'string' ? detail : JSON.stringify(detail)}` : '';
  const line = `[SPRING_LOG ${stamp} +${dt}ms] ${stage}${suffix}`;
  traceEntries.push(line);
  if (traceEntries.length > 40) traceEntries.shift();
  console.info(line);
  const box = document.getElementById('edSpringLogText');
  if (box) box.textContent = traceEntries.slice(-12).join('\n');
  try {
    localStorage.setItem(TRACE_STORAGE_KEY, JSON.stringify({
      active: stage !== 'DONE',
      updatedAt: new Date().toISOString(),
      entries: traceEntries
    }));
  } catch (_) {}
}

export function getSpringLogText() {
  return traceEntries.join('\n');
}

export function checkPreviousSpringCrash() {
  try {
    const raw = localStorage.getItem(TRACE_STORAGE_KEY);
    if (!raw) return;
    const saved = JSON.parse(raw);
    if (saved && saved.active && Array.isArray(saved.entries) && saved.entries.length > 0) {
      console.warn('[SPRING_LOG] PREVIOUS TAB HUNG/CLOSED MID-SPRING-TOGGLE! Last steps before trap:\n' + saved.entries.join('\n'));
      localStorage.setItem(TRACE_STORAGE_KEY, JSON.stringify({ ...saved, active: false }));
    }
  } catch (_) {}
}

// Backwards-compatible alias for earlier v3.7.0 imports
export const dumpPreviousSpringLog = checkPreviousSpringCrash;

export function distToSegment(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1;
  const vy = y2 - y1;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 0.0001) return Math.hypot(px - x1, py - y1);
  let t = ((px - x1) * vx + (py - y1) * vy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy));
}

export function distToWall(px, py, w) {
  if (!w) return Infinity;
  if (Number.isFinite(w.cx) && Number.isFinite(w.cy)) {
    let minD = Infinity;
    let ax = w.x1;
    let ay = w.y1;
    const STEPS = 10;
    for (let i = 1; i <= STEPS; i++) {
      const t = i / STEPS;
      const u = 1 - t;
      const bx = u * u * w.x1 + 2 * u * t * w.cx + t * t * w.x2;
      const by = u * u * w.y1 + 2 * u * t * w.cy + t * t * w.y2;
      const d = distToSegment(px, py, ax, ay, bx, by);
      if (d < minD) minD = d;
      ax = bx;
      ay = by;
    }
    return minD;
  }
  return distToSegment(px, py, w.x1, w.y1, w.x2, w.y2);
}

export function findWallAt(pt, walls, maxDist = 15) {
  if (!Array.isArray(walls) || !pt) return -1;
  let bestIdx = -1;
  let bestD = maxDist;
  for (let i = 0; i < walls.length; i++) {
    const d = distToWall(pt.x, pt.y, walls[i]);
    if (d <= bestD) {
      bestD = d;
      bestIdx = i;
    }
  }
  return bestIdx;
}

export function toggleSpringWall(wall, wallIndex = -1) {
  if (!wall || typeof wall !== 'object') return false;
  const before = Boolean(wall.isSpring);
  const after = !before;
  wall.isSpring = after;
  springLog('TOGGLE_FLIPPED', {
    wall: wallIndex >= 0 ? `W${wallIndex + 1}` : '?',
    before,
    after,
    x1: wall.x1,
    y1: wall.y1,
    x2: wall.x2,
    y2: wall.y2
  });
  return after;
}

// Loop-safe zero-while helical Bally SP-112A coiled steel spring renderer
export function drawSpringRail(targetCtx, seg) {
  try {
    if (!targetCtx || !seg) return;
    const x1 = Number(seg.x1);
    const y1 = Number(seg.y1);
    const x2 = Number(seg.x2);
    const y2 = Number(seg.y2);
    if (!Number.isFinite(x1) || !Number.isFinite(y1) || !Number.isFinite(x2) || !Number.isFinite(y2)) {
      if (window.__springTraceActive) springLog('SPRING_RAIL_SKIP_NAN', seg);
      return;
    }

    const isCurved = Number.isFinite(seg.cx) && Number.isFinite(seg.cy);
    const cxCtrl = isCurved ? Number(seg.cx) : 0;
    const cyCtrl = isCurved ? Number(seg.cy) : 0;

    // Measure length with fixed O(24) loop (zero while loops!)
    const SAMPLES = 24;
    let prevX = x1;
    let prevY = y1;
    let totalLen = 0;
    for (let i = 1; i <= SAMPLES; i++) {
      const t = i / SAMPLES;
      const u = 1 - t;
      const px = isCurved ? (u * u * x1 + 2 * u * t * cxCtrl + t * t * x2) : (x1 + (x2 - x1) * t);
      const py = isCurved ? (u * u * y1 + 2 * u * t * cyCtrl + t * t * y2) : (y1 + (y2 - y1) * t);
      totalLen += Math.hypot(px - prevX, py - prevY);
      prevX = px;
      prevY = py;
    }

    if (!Number.isFinite(totalLen) || totalLen < 8 || totalLen > 1200) {
      if (window.__springTraceActive) springLog('SPRING_RAIL_SKIP_LEN', { x1, y1, x2, y2, totalLen });
      return;
    }

    const count = Math.max(4, Math.min(115, Math.floor((totalLen - 6) / 3.0)));
    if (window.__springTraceActive) {
      springLog('SPRING_RAIL_DRAW', { x1, y1, x2, y2, len: Math.round(totalLen), turns: count });
    }
    const halfW = 4.0;

    targetCtx.save();
    targetCtx.lineCap = 'round';

    // 1. Soft shadow & dark steel core spine
    targetCtx.strokeStyle = 'rgba(0, 0, 0, 0.30)';
    targetCtx.lineWidth = 6.0;
    targetCtx.beginPath();
    targetCtx.moveTo(x1 + 1.2, y1 + 1.5);
    if (isCurved) targetCtx.quadraticCurveTo(cxCtrl + 1.2, cyCtrl + 1.5, x2 + 1.2, y2 + 1.5);
    else targetCtx.lineTo(x2 + 1.2, y2 + 1.5);
    targetCtx.stroke();

    targetCtx.strokeStyle = '#2c343d';
    targetCtx.lineWidth = 5.0;
    targetCtx.beginPath();
    targetCtx.moveTo(x1, y1);
    if (isCurved) targetCtx.quadraticCurveTo(cxCtrl, cyCtrl, x2, y2);
    else targetCtx.lineTo(x2, y2);
    targetCtx.stroke();

    // 2. Disconnected helical coil turns (zero round-join tessellation = instant GPU draw)
    const turns = [];
    for (let i = 1; i <= count; i++) {
      const t = i / (count + 1);
      const u = 1 - t;
      const mx = isCurved ? (u * u * x1 + 2 * u * t * cxCtrl + t * t * x2) : (x1 + (x2 - x1) * t);
      const my = isCurved ? (u * u * y1 + 2 * u * t * cyCtrl + t * t * y2) : (y1 + (y2 - y1) * t);
      const tx = isCurved ? (2 * u * (cxCtrl - x1) + 2 * t * (x2 - cxCtrl)) : (x2 - x1);
      const ty = isCurved ? (2 * u * (cyCtrl - y1) + 2 * t * (y2 - cyCtrl)) : (y2 - y1);
      const tLen = Math.hypot(tx, ty) || 1;
      const ux = tx / tLen;
      const uy = ty / tLen;
      const nx = -uy;
      const ny = ux;
      turns.push({
        ax: mx - nx * halfW - ux * 1.0,
        ay: my - ny * halfW - uy * 1.0,
        bx: mx + nx * halfW + ux * 1.0,
        by: my + ny * halfW + uy * 1.0
      });
    }

    targetCtx.strokeStyle = '#8b97a4';
    targetCtx.lineWidth = 2.0;
    targetCtx.beginPath();
    for (const tr of turns) {
      targetCtx.moveTo(tr.ax, tr.ay);
      targetCtx.lineTo(tr.bx, tr.by);
    }
    targetCtx.stroke();

    targetCtx.strokeStyle = '#eef4fa';
    targetCtx.lineWidth = 1.05;
    targetCtx.beginPath();
    for (const tr of turns) {
      targetCtx.moveTo(tr.ax, tr.ay);
      targetCtx.lineTo(tr.bx, tr.by);
    }
    targetCtx.stroke();

    // 3. Compact brass anchor rings at both ends
    for (const [ax, ay] of [[x1, y1], [x2, y2]]) {
      targetCtx.fillStyle = '#e3b859';
      targetCtx.strokeStyle = '#3b2410';
      targetCtx.lineWidth = 1.1;
      targetCtx.beginPath();
      targetCtx.arc(ax, ay, 3.2, 0, Math.PI * 2);
      targetCtx.fill();
      targetCtx.stroke();
    }
    targetCtx.restore();
  } catch (err) {
    springLog('SPRING_RAIL_DRAW_ERROR', err?.message || String(err));
  }
}

export function applySpringWallBounce(ball, seg, dot, nx, ny, audio) {
  const isSpring = Boolean(seg && seg.isSpring);
  const wBounce = isSpring ? 1.92 : 1.58;
  ball.vx -= wBounce * dot * nx;
  ball.vy -= wBounce * dot * ny;
  if (isSpring && Math.abs(dot) > 0.6 && audio && audio.playPostThud) {
    audio.playPostThud(Math.min(1, Math.abs(dot) / 6));
  }
}
