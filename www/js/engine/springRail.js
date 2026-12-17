// =============================================================================
// ISOLATED BALLY SP-112A COILED SPRING-RAIL MODULE (v3.7.0)
// Self-contained, zero-while-loop geometry, rendering, physics & debug trace.
// =============================================================================

// [SPRING_DEBUG_LOG] Removable timestamped diagnostic tracer (survives Chrome tab hangs)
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
  if (box) box.textContent = traceEntries.slice(-4).join('\n');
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
  if (box) box.textContent = traceEntries.slice(-4).join('\n');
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

export function dumpPreviousSpringLog() {
  try {
    const raw = localStorage.getItem(TRACE_STORAGE_KEY);
    if (!raw) return;
    const parsed = JSON.parse(raw);
    if (parsed && Array.isArray(parsed.entries) && parsed.entries.length > 0) {
      const header = parsed.active
        ? '[SPRING_LOG] ⚠️ PREVIOUS SESSION STOPPED MID-SPRING (POSSIBLE HANG TRAP):'
        : '[SPRING_LOG] Last completed spring toggle trace:';
      console.groupCollapsed(header);
      for (const entry of parsed.entries) console.info(entry);
      console.groupEnd();
    }
  } catch (_) {}
}
// [/SPRING_DEBUG_LOG]

function distToSegmentSimple(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1;
  const vy = y2 - y1;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 0.0001) return Math.hypot(px - x1, py - y1);
  const t = Math.max(0, Math.min(1, ((px - x1) * vx + (py - y1) * vy) / lenSq));
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy));
}

export function distToSpringWall(px, py, w) {
  if (!w || !Number.isFinite(w.x1) || !Number.isFinite(w.y1) || !Number.isFinite(w.x2) || !Number.isFinite(w.y2)) {
    return Infinity;
  }
  if (Number.isFinite(w.cx) && Number.isFinite(w.cy)) {
    let minD = Infinity;
    let ax = w.x1;
    let ay = w.y1;
    const STEPS = 8;
    for (let i = 1; i <= STEPS; i++) {
      const t = i / STEPS;
      const u = 1 - t;
      const bx = u * u * w.x1 + 2 * u * t * w.cx + t * t * w.x2;
      const by = u * u * w.y1 + 2 * u * t * w.cy + t * t * w.y2;
      const d = distToSegmentSimple(px, py, ax, ay, bx, by);
      if (d < minD) minD = d;
      ax = bx;
      ay = by;
    }
    return minD;
  }
  return distToSegmentSimple(px, py, w.x1, w.y1, w.x2, w.y2);
}

/**
 * Find the closest wallSegment to a pointer click (ignores all pins, posts, holes, cards).
 */
export function findSpringWallAt(walls, pt, tolerance = 16) {
  if (!Array.isArray(walls) || !pt) return null;
  let bestIdx = -1;
  let bestDist = tolerance;
  for (let i = 0; i < walls.length; i++) {
    const d = distToSpringWall(pt.x, pt.y, walls[i]);
    if (d <= bestDist) {
      bestDist = d;
      bestIdx = i;
    }
  }
  return bestIdx >= 0 ? { index: bestIdx, wall: walls[bestIdx], dist: bestDist } : null;
}

/**
 * Flip isSpring on a single wallSegment with full validation & timestamped tracing.
 */
export function toggleSpringWall(wall, wallIndex = -1) {
  if (!wall || typeof wall !== 'object') {
    springLog('TOGGLE_ABORT', 'Invalid wall object');
    return false;
  }
  const before = Boolean(wall.isSpring);
  wall.isSpring = !before;
  springLog('TOGGLE_FLIPPED', {
    index: wallIndex,
    before,
    after: wall.isSpring,
    x1: wall.x1, y1: wall.y1, x2: wall.x2, y2: wall.y2,
    cx: wall.cx ?? null, cy: wall.cy ?? null
  });
  return wall.isSpring;
}

/**
 * Apply lively Bally SP-112A perimeter spring bounce vs rigid chrome rail bounce.
 */
export function applySpringWallBounce(ball, nx, ny, dot, seg, audio) {
  const isSp = Boolean(seg && seg.isSpring);
  const wBounce = isSp ? 1.92 : 1.58;
  ball.vx -= wBounce * dot * nx;
  ball.vy -= wBounce * dot * ny;
  if (isSp && audio && typeof audio.playPostThud === 'function' && Math.abs(dot) > 0.6) {
    audio.playPostThud(Math.min(1, Math.abs(dot) / 6));
  }
}

/**
 * Draw a tightly-wound Bally SP-112A helical steel extension spring.
 * Zero while-loops, zero round-join path tessellation, hard-capped turns (< 0.1ms).
 */
export function drawSpringRail(targetCtx, seg) {
  try {
    if (!targetCtx || !seg) return;
    const x1 = Number(seg.x1), y1 = Number(seg.y1);
    const x2 = Number(seg.x2), y2 = Number(seg.y2);
    if (!Number.isFinite(x1) || !Number.isFinite(y1) || !Number.isFinite(x2) || !Number.isFinite(y2)) return;

    const isCurved = Number.isFinite(seg.cx) && Number.isFinite(seg.cy);
    const cxCtrl = isCurved ? Number(seg.cx) : 0;
    const cyCtrl = isCurved ? Number(seg.cy) : 0;

    // Fast fixed-step arc-length estimate (no while loops)
    const SAMPLES = 20;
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

    if (!Number.isFinite(totalLen) || totalLen < 8 || totalLen > 1200) return;

    const count = Math.max(4, Math.min(115, Math.floor((totalLen - 6) / 3.0)));
    const halfW = 4.0;

    targetCtx.save();
    targetCtx.lineCap = 'round';

    // 1. Soft drop shadow & dark steel spring core spine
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

    // 2. Parametric disconnected helical turns (O(count), zero path joins)
    const turns = [];
    for (let i = 1; i <= count; i++) {
      const t = i / (count + 1);
      const u = 1 - t;
      const px = isCurved ? (u * u * x1 + 2 * u * t * cxCtrl + t * t * x2) : (x1 + (x2 - x1) * t);
      const py = isCurved ? (u * u * y1 + 2 * u * t * cyCtrl + t * t * y2) : (y1 + (y2 - y1) * t);
      const tx = isCurved ? (2 * u * (cxCtrl - x1) + 2 * t * (x2 - cxCtrl)) : (x2 - x1);
      const ty = isCurved ? (2 * u * (cyCtrl - y1) + 2 * t * (y2 - cyCtrl)) : (y2 - y1);
      const tLen = Math.hypot(tx, ty) || 1;
      const ux = tx / tLen;
      const uy = ty / tLen;
      const nx = -uy;
      const ny = ux;
      turns.push({
        ax: px - nx * halfW - ux * 0.9,
        ay: py - ny * halfW - uy * 0.9,
        bx: px + nx * halfW + ux * 0.9,
        by: py + ny * halfW + uy * 0.9
      });
    }

    targetCtx.strokeStyle = '#8b97a4';
    targetCtx.lineWidth = 2.0;
    targetCtx.beginPath();
    for (let i = 0; i < turns.length; i++) {
      targetCtx.moveTo(turns[i].ax, turns[i].ay);
      targetCtx.lineTo(turns[i].bx, turns[i].by);
    }
    targetCtx.stroke();

    targetCtx.strokeStyle = '#eef4fa';
    targetCtx.lineWidth = 1.0;
    targetCtx.beginPath();
    for (let i = 0; i < turns.length; i++) {
      targetCtx.moveTo(turns[i].ax, turns[i].ay);
      targetCtx.lineTo(turns[i].bx, turns[i].by);
    }
    targetCtx.stroke();

    // 3. Compact brass end anchor rings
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
    springLog('DRAW_SPRING_ERROR', err?.message || String(err));
  }
}
