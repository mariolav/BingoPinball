#!/usr/bin/env python3
"""
v3.7.0 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.9 - v3.6.14 (100% standalone, idempotent):
  1. Isolates all Bally SP-112A spring-rail logic into a dedicated zero-while
     module: www/js/engine/springRail.js (rendering, wall hit-test, toggling,
     and lively spring bounce physics).
  2. Adds a removable timestamped diagnostic logger (// [SPRING_DEBUG_LOG])
     that logs every spring-toggle step with ISO time + elapsed ms to both
     F12 Console and localStorage.__springTrace (survives tab hangs/kills and
     prints the previous session's trace on reload).
  3. Adds a dedicated one-click 〰️ SPRING tool button in Row 1 of 🛠️ EDIT
     (next to 📏 +LINE) that ignores all pins/posts/holes and highlights every
     wall line so clicking any rail (including the right-hand wall) is instant.
  4. Updates ⊞ ALIGN so Item #1 (the FIRST item clicked, marked ★1 in gold)
     is always the Master reference and all other selected items align to #1.
  5. Bumps version badge and asset cache-busters in www/index.html to v3.7.0.

Usage:
  python3 patch_v370.py
"""

import re
import sys
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")


def read_text(rel_path: str) -> str:
    """Read a UTF-8 file from www/ or exit with a clear error."""
    p = WWW_DIR / rel_path
    if not p.is_file():
        print(f"Error: Missing required file {p}", file=sys.stderr)
        sys.exit(1)
    return p.read_text(encoding="utf-8")


def write_text(rel_path: str, content: str) -> None:
    """Write a UTF-8 file to www/ with clean Unix (LF) line endings."""
    p = WWW_DIR / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


# =============================================================================
# 1. ISOLATED SPRING-RAIL MODULE (www/js/engine/springRail.js)
# =============================================================================
SPRING_RAIL_JS = r'''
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
'''


def replace_js_function(code: str, func_sig: str, replacement: str) -> tuple[str, bool]:
    """Replace a JS function block using balanced brace counting (safe with nested parens)."""
    idx = code.find(func_sig)
    if idx == -1:
        return code, False
    brace_start = code.find("{", idx)
    if brace_start == -1:
        return code, False
    depth = 0
    pos = brace_start
    while pos < len(code):
        ch = code[pos]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return code[:idx] + replacement + code[pos + 1:], True
        pos += 1
    return code, False


def patch_index_html() -> None:
    """Bump version to v3.7.1, add 〰️ SPRING tool & removable on-screen Spring Log strip."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.7.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.7.1", html)

    if 'data-edtool="toggleSpring"' not in html:
        spring_tool_btn = (
            '\n            <button type="button" data-edtool="toggleSpring" '
            'title="One-Click Spring Tool: click ANY guide line (ignores pins/posts) to toggle Bally SP-112A coiled spring!" '
            'class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold '
            'bg-stone-800 text-emerald-300 border border-emerald-400/70">〰️ SPRING</button>'
        )
        anchor = 'data-edtool="addWall"'
        idx = html.find(anchor)
        if idx != -1:
            end_btn = html.find("</button>", idx)
            if end_btn != -1:
                insert_at = end_btn + len("</button>")
                html = html[:insert_at] + spring_tool_btn + html[insert_at:]
                print("  [OK] Added dedicated one-click 〰️ SPRING tool button in Row 1 of index.html")
        else:
            print("  [WARN] Could not locate addWall button in index.html", file=sys.stderr)
    else:
        print("  [OK] Dedicated 〰️ SPRING tool button already present in index.html")

    # Add removable on-screen Spring Debug Log bar inside #tableEditorBar (shown when 〰️ SPRING is used)
    if 'id="edSpringLogBar"' not in html:
        log_bar_html = (
            '\n        <!-- [SPRING_DEBUG_LOG] Removable on-screen timestamped spring trace -->\n'
            '        <div id="edSpringLogBar" class="hidden items-start justify-between gap-2 pt-1.5 border-t border-emerald-400/40">\n'
            '          <pre id="edSpringLogText" class="flex-1 text-[10px] leading-tight font-mono-retro text-emerald-200 bg-black/70 rounded px-2 py-1 overflow-x-auto whitespace-pre-wrap select-text">SPRING LOG READY — CLICK ANY WALL LINE (W1, W2, W3...)</pre>\n'
            '          <button type="button" id="edCopySpringLogBtn" class="px-2 py-1 rounded text-[10px] font-oswald font-bold bg-emerald-500 text-stone-950 border border-emerald-200 shrink-0 hover:brightness-110">📋 COPY LOG</button>\n'
            '        </div>\n'
        )
        anchor = 'id="edSizeBar"'
        idx = html.find(anchor)
        if idx != -1:
            # Insert right before #edSizeBar
            div_start = html.rfind("<div", 0, idx)
            if div_start != -1:
                html = html[:div_start] + log_bar_html + "        " + html[div_start:]
                print("  [OK] Added removable on-screen Spring Debug Log strip to #tableEditorBar")

    write_text("index.html", html)


def patch_renderer_js() -> None:
    """Delegate spring-rail drawing in renderer.js to isolated springRail.js module."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "from './springRail.js'" not in code:
        code = "import { drawSpringRail, springLog } from './springRail.js';\n\n" + code
        print("  [OK] Imported drawSpringRail & springLog into renderer.js")

    # Replace any inline drawCoiledSpringWall() implementation with a clean 1-line delegate
    spring_fn_re = re.compile(
        r"(?:  // [^\n]*(?:Bally SP-112A|Loop-safe|coiled|Ultra-fast)[^\n]*\n)?  function drawCoiledSpringWall\(targetCtx, seg\) \{[\s\S]*?\n  \}"
    )
    if spring_fn_re.search(code):
        code = spring_fn_re.sub(
            "  function drawCoiledSpringWall(targetCtx, seg) {\n    drawSpringRail(targetCtx, seg);\n  }",
            code,
            count=1,
        )
        print("  [OK] Delegated drawCoiledSpringWall() to isolated springRail.js in renderer.js")

    # Also call drawSpringRail directly inside buildStaticCache()
    code = code.replace("drawCoiledSpringWall(sctx, seg);", "drawSpringRail(sctx, seg);")

    # Add optional trace logging around buildStaticCache when a spring toggle is in progress
    if "window.__springTraceActive" not in code:
        code = code.replace(
            "  function buildStaticCache() {\n    if (!table) return;",
            "  function buildStaticCache() {\n    if (!table) return;\n    if (window.__springTraceActive) springLog('RENDERER_BUILD_CACHE_START', { walls: (table.geometry?.wallSegments || []).length });",
            1,
        )
        # Log right after the wallSegments draw loop inside buildStaticCache
        code = code.replace(
            "      if (seg.isSpring) {\n        drawSpringRail(sctx, seg);",
            "      if (seg.isSpring) {\n        if (window.__springTraceActive) springLog('RENDERER_DRAW_SPRING_WALL', { x1: seg.x1, y1: seg.y1, x2: seg.x2, y2: seg.y2 });\n        drawSpringRail(sctx, seg);",
            1,
        )

    write_text(rel, code)


def patch_physics_js() -> None:
    """Delegate spring-rail bounce physics in physics.js to isolated springRail.js module."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "from './springRail.js'" not in code:
        code = "import { applySpringWallBounce, springLog } from './springRail.js';\n\n" + code
        print("  [OK] Imported applySpringWallBounce & springLog into physics.js")

    # Replace inline wall spring bounce with applySpringWallBounce()
    inline_bounce_re = re.compile(
        r"const wBounce = seg\.isSpring \? 1\.92 : 1\.58;\s*ball\.vx -= wBounce \* dot \* nx;\s*ball\.vy -= wBounce \* dot \* ny;\s*if \(seg\.isSpring && Math\.abs\(dot\) > 0\.6\) \{\s*audio\.playPostThud\(Math\.min\(1, Math\.abs\(dot\) / 6\)\);\s*\}"
    )
    if inline_bounce_re.search(code):
        code = inline_bounce_re.sub("applySpringWallBounce(ball, nx, ny, dot, seg, audio);", code, count=1)
        print("  [OK] Delegated wall bounce to applySpringWallBounce() in physics.js")

    # Add trace logging inside reloadGeometry() when triggered by a spring toggle
    if "PHYSICS_RELOAD_GEOM_START" not in code:
        code = code.replace(
            "  function reloadGeometry(nextTable) {\n    table = nextTable;",
            "  function reloadGeometry(nextTable) {\n    if (window.__springTraceActive) springLog('PHYSICS_RELOAD_GEOM_START');\n    table = nextTable;",
            1,
        )

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Wire isolated spring tool, timestamped logging, and Master #1 Alignment in tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Import isolated springRail.js helpers at top of tableEditor.js
    if "from '../engine/springRail.js'" not in code:
        code = (
            "import { findSpringWallAt, toggleSpringWall, springLogReset, springLog, getSpringLogText, dumpPreviousSpringLog } from '../engine/springRail.js';\n\n"
            + code
        )
        print("  [OK] Imported isolated springRail.js helpers into tableEditor.js")
    elif "getSpringLogText" not in code:
        code = code.replace(
            "springLog, dumpPreviousSpringLog",
            "springLog, getSpringLogText, dumpPreviousSpringLog",
            1,
        )

    # Dump any previous session's spring trace on boot so a prior hang is immediately visible in F12
    if "dumpPreviousSpringLog();" not in code:
        code = code.replace(
            "  let active = false;",
            "  dumpPreviousSpringLog();\n  let active = false;",
            1,
        )

    # 2. Add toggleSpring label to setTool() & toolNames
    if "toggleSpring:" not in code:
        code = code.replace(
            "addWall: 'ADD GUIDE LINE',",
            "addWall: 'ADD GUIDE LINE',\n      toggleSpring: 'SPRING TOOL',",
            1,
        )
        code = code.replace(
            "addWall: 'CLICK START POINT, THEN CLICK END POINT TO DRAW A CHROME GUIDE LINE.',",
            "addWall: 'CLICK START POINT, THEN CLICK END POINT TO DRAW A CHROME GUIDE LINE.',\n      toggleSpring: 'ONE-CLICK SPRING TOOL: CLICK ANY WALL LINE (IGNORES PINS/POSTS) TO TOGGLE COILED SPRING!',",
            1,
        )

    # 3. Add a unified, traced applySpringToggleToWall(wallIndex, source) helper right after syncLiveTable()
    if "function applySpringToggleToWall" not in code:
        traced_helper = r'''
  // [SPRING_DEBUG_LOG] Unified isolated spring toggle with timestamped step-by-step trace
  function applySpringToggleToWall(wallIndex, source = 'tool') {
    const g = getGeom();
    const walls = g?.wallSegments || [];
    const wall = walls[wallIndex];
    if (!wall) {
      springLog('ABORT_MISSING_WALL', { wallIndex, count: walls.length });
      return false;
    }

    springLogReset(`SPRING_TOGGLE via ${source} (wall #${wallIndex})`);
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

      backglass.setStatus(
        nowSpring
          ? `〰️ WALL #${wallIndex + 1} -> COILED SPRING ON (BALLY SP-112A) — CLICK 💾 SAVE TO KEEP!`
          : `📏 WALL #${wallIndex + 1} -> RIGID CHROME RAIL.`
      );
      springLog('DONE', { wallIndex, isSpring: nowSpring });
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
'''
        anchor = "  function setTool(tool) {"
        if anchor in code:
            code = code.replace(anchor, traced_helper + "\n" + anchor, 1)
            print("  [OK] Added traced applySpringToggleToWall() helper in tableEditor.js")
        else:
            print("  [ERROR] Could not locate setTool() in tableEditor.js", file=sys.stderr)
            sys.exit(1)

    # 4. Handle dedicated one-click `activeTool === 'toggleSpring'` in onPointerDown()
    if "activeTool === 'toggleSpring'" not in code:
        spring_tool_click = r"""    // Dedicated One-Click 〰️ SPRING Tool (ignores all pins, bumpers, holes & cards)
    if (activeTool === 'toggleSpring') {
      const found = findSpringWallAt(g.wallSegments || [], pt, 20);
      if (!found) {
        springLog('CLICK_MISS', { x: Math.round(pt.x), y: Math.round(pt.y), walls: (g.wallSegments || []).length });
        backglass.setStatus('〰️ SPRING TOOL: CLICK DIRECTLY ON ANY WALL LINE (W1, W2, W3...) TO TOGGLE SPRING.');
        return true;
      }
      applySpringToggleToWall(found.index, 'oneClickTool');
      return true;
    }

"""
        anchor = "    if (activeTool === 'addWall') {"
        if anchor in code:
            code = code.replace(anchor, spring_tool_click + anchor, 1)
            print("  [OK] Wired dedicated one-click 〰️ SPRING tool in onPointerDown()")
    else:
        code = code.replace("findSpringWallAt(g.wallSegments || [], pt, 16);", "findSpringWallAt(g.wallSegments || [], pt, 20);")

    # Show on-screen log bar when toggleSpring tool is selected & wire 📋 COPY LOG button
    if "edCopySpringLogBtn" not in code:
        code = code.replace(
            "    activeTool = tool;\n    wallStart = null;",
            "    activeTool = tool;\n    wallStart = null;\n    const _sLogBar = document.getElementById('edSpringLogBar');\n    if (_sLogBar && tool === 'toggleSpring') { _sLogBar.classList.remove('hidden'); _sLogBar.classList.add('flex'); }",
            1,
        )
        copy_btn_js = r"""  document.getElementById('edCopySpringLogBtn')?.addEventListener('click', async () => {
    const txt = getSpringLogText() || document.getElementById('edSpringLogText')?.textContent || '';
    if (!txt) return;
    try {
      if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(txt);
      backglass.setStatus('📋 COPIED SPRING TRACE LOG TO CLIPBOARD!');
    } catch (_) {
      backglass.setStatus('SELECT & COPY THE GREEN LOG TEXT ABOVE.');
    }
  });

"""
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            copy_btn_js + "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            1,
        )
        print("  [OK] Wired on-screen Spring Log strip & 📋 COPY LOG button in tableEditor.js")

    # 5. Route the Row-2 #edToggleSpringBtn click handler through applySpringToggleToWall()
    row2_spring_click = r"""  if (toggleSpringBtn) {
    toggleSpringBtn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (!selected || !['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind)) return;
      applySpringToggleToWall(selected.index, 'row2Button');
    });
  }"""
    old_row2_re = re.compile(
        r"  if \(toggleSpringBtn\) \{\s*toggleSpringBtn\.addEventListener\('click',[\s\S]*?\n  \}"
    )
    if old_row2_re.search(code):
        code = old_row2_re.sub(row2_spring_click, code, count=1)
        print("  [OK] Routed Row-2 〰️ SPRING button through isolated applySpringToggleToWall()")

    # 6. Highlight all walls with W1/W2/W3 badges when the dedicated 〰️ SPRING tool is active
    spring_overlay = r"""    // Highlight all walls when 〰️ SPRING tool is active (emerald = spring, amber = chrome + W# badges)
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
    }"""

    old_overlay_re = re.compile(
        r"    // Highlight all walls when 〰️ SPRING tool is active[^\n]*\n    if \(activeTool === 'toggleSpring' && !alignMode && !sizeMode\) \{[\s\S]*?\n    \}"
    )
    if old_overlay_re.search(code):
        code = old_overlay_re.sub(spring_overlay, code, count=1)
        print("  [OK] Upgraded 〰️ SPRING tool overlay with W1/W2/W3... wall badges")
    elif "    // Wall handles" in code:
        code = code.replace("    // Wall handles", spring_overlay + "\n\n    // Wall handles", 1)
        print("  [OK] Added wall-line highlighting & W# badges for dedicated 〰️ SPRING tool in drawOverlay()")

    # 7. Upgrade ⊞ ALIGN so Item #1 (first clicked) is ALWAYS the MASTER reference!
    if "function getItemBounds(ref)" not in code:
        bounds_helper = r'''  function getItemBounds(ref) {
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

'''
        code = code.replace("  function applyAlignment() {", bounds_helper + "  function applyAlignment() {", 1)

    new_apply_alignment = r'''  function applyAlignment() {
    if (alignSelection.length < 2) {
      backglass.setStatus('ALIGN: CLICK MASTER (#1) FIRST, THEN CLICK OTHER ITEMS TO ALIGN TO IT!');
      return;
    }
    const pts = alignSelection
      .map(ref => ({ ref, c: getItemCenter(ref), b: getItemBounds(ref) }))
      .filter(x => x.c && x.b);
    if (pts.length < 2) return;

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
      audio.playWinChime();
      syncLiveTable();
      exitAlignMode(`SPACED ${pts.length} ITEMS EVENLY (${alignDir === 'distH' ? 'HORIZONTAL' : 'VERTICAL'})!`);
      return;
    }

    // Master = Item #1 (first selected item stays locked; all others align to #1's edge/center)
    pushUndo();
    const master = pts[0].b;
    for (let i = 1; i < pts.length; i++) {
      const { ref, b } = pts[i];
      if (alignDir === 'top') moveItemByDelta(ref, 0, master.top - b.top);
      else if (alignDir === 'bottom') moveItemByDelta(ref, 0, master.bottom - b.bottom);
      else if (alignDir === 'left') moveItemByDelta(ref, master.left - b.left, 0);
      else if (alignDir === 'right') moveItemByDelta(ref, master.right - b.right, 0);
      else if (alignDir === 'centerX') moveItemByDelta(ref, master.cx - b.cx, 0);
      else if (alignDir === 'centerY') moveItemByDelta(ref, 0, master.cy - b.cy);
    }

    audio.playWinChime();
    syncLiveTable();
    exitAlignMode(`ALIGNED ${pts.length - 1} ITEM${pts.length - 1 === 1 ? '' : 'S'} TO MASTER ★#1 (${alignDir.toUpperCase()})!`);
  }'''

    code, ok_align = replace_js_function(code, "  function applyAlignment() {", new_apply_alignment)
    if ok_align:
        print("  [OK] Updated applyAlignment() so Item #1 (first selected) is the Master reference")
    else:
        print("  [WARN] Could not locate applyAlignment() in tableEditor.js", file=sys.stderr)

    # 8. Mark Item #1 with a gold ★1 Master badge in drawOverlay() during alignMode
    old_badge_txt = "ctx.fillText(String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);"
    new_badge_txt = (
        "const isMaster = alignMode && idx === 0;\n"
        "        if (isMaster) {\n"
        "          ctx.fillStyle = '#fde047';\n"
        "          ctx.beginPath();\n"
        "          ctx.arc(c.x + c.r + 4, c.y - c.r - 2, 9, 0, Math.PI * 2);\n"
        "          ctx.fill();\n"
        "          ctx.fillStyle = '#291502';\n"
        "        }\n"
        "        ctx.fillText(isMaster ? '★1' : String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);"
    )
    if old_badge_txt in code and "const isMaster = alignMode && idx === 0;" not in code:
        code = code.replace(old_badge_txt, new_badge_txt, 1)
        print("  [OK] Highlighted Item #1 as Master (★1 gold badge) in Align Mode")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.7.1 — Fix Master #1 Align, On-Screen Spring Log & Wall Badges...")
    write_text("js/engine/springRail.js", SPRING_RAIL_JS)
    patch_index_html()
    patch_renderer_js()
    patch_physics_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.7.1! Now run:")
    print('  ./Deploy.sh push "v3.7.1: Fix Master #1 Align, add on-screen spring log & W1/W2/W3 wall badges"')


if __name__ == "__main__":
    main()