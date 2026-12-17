#!/usr/bin/env python3
"""
v3.7.2 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Self-contained, idempotent patcher that cleanly installs:
  1. Isolated Spring-Rail module (www/js/engine/springRail.js) with zero-while
     helical Bally SP-112A coil rendering, bounce physics, and removable
     timestamped [SPRING_LOG] diagnostics (console + on-screen + localStorage).
  2. Dedicated Row-1 〰️ SPRING tool + direct clickable W1/W2/W3... wall pills
     and HTTP-safe 📋 COPY LOG button (works over plain http:// LAN IPs).
  3. Align Master = Item #1 (★1 gold badge): the first item selected in ⊞ ALIGN
     stays locked in place and all other selected items align to it.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.7.2.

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


def replace_js_function(code: str, signature_prefix: str, replacement: str) -> tuple[str, bool]:
    """Replace a top-level or nested JS function block using balanced curly braces (comment-safe)."""
    start = code.find(signature_prefix)
    if start == -1:
        return code, False
    brace_open = code.find("{", start)
    if brace_open == -1:
        return code, False

    depth = 0
    pos = brace_open
    in_single = False
    in_double = False
    in_template = False
    in_line_comment = False
    in_block_comment = False
    escaped = False

    while pos < len(code):
        ch = code[pos]
        nxt = code[pos + 1] if pos + 1 < len(code) else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
            pos += 1
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                pos += 2
                continue
            pos += 1
            continue
        if escaped:
            escaped = False
            pos += 1
            continue
        if ch == "\\" and (in_single or in_double or in_template):
            escaped = True
            pos += 1
            continue
        if in_single:
            if ch == "'":
                in_single = False
        elif in_double:
            if ch == '"':
                in_double = False
        elif in_template:
            if ch == "`":
                in_template = False
        else:
            if ch == "/" and nxt == "/":
                in_line_comment = True
                pos += 2
                continue
            if ch == "/" and nxt == "*":
                in_block_comment = True
                pos += 2
                continue
            if ch == "'":
                in_single = True
            elif ch == '"':
                in_double = True
            elif ch == "`":
                in_template = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return code[:start] + replacement + code[pos + 1:], True
        pos += 1

    return code, False


# =============================================================================
# 1. ISOLATED SPRING-RAIL MODULE (www/js/engine/springRail.js)
# =============================================================================
SPRING_RAIL_JS = r'''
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
'''


def patch_index_html() -> None:
    """Bump version to v3.7.4, add 〰️ SPRING tool & removable on-screen Spring Log + Wall Pills."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.7.4", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.7.4", html)

    if 'data-edtool="toggleSpring"' not in html:
        spring_tool_btn = (
            '\n            <button type="button" data-edtool="toggleSpring" '
            'title="One-Click Spring-Rail Tool: click any wall line to toggle coiled Bally SP-112A spring" '
            'class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-emerald-300 border border-emerald-400/60">〰️ SPRING</button>'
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

    # Add or upgrade removable on-screen Spring Debug Log + Direct W1..W6 Wall Pills bar inside #tableEditorBar
    log_bar_html = (
        '        <!-- [SPRING_DEBUG_LOG] Removable on-screen timestamped spring trace & wall pills -->\n'
        '        <div id="edSpringLogBar" class="hidden flex-col gap-1.5 pt-1.5 border-t border-emerald-400/40">\n'
        '          <div class="flex flex-wrap items-center justify-between gap-1">\n'
        '            <div id="edSpringWallPills" class="flex flex-wrap items-center gap-1"></div>\n'
        '            <button type="button" id="edCopySpringLogBtn" class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-emerald-500 text-stone-950 border border-emerald-200 shrink-0 hover:brightness-110">📋 COPY LOG</button>\n'
        '          </div>\n'
        '          <pre id="edSpringLogText" class="w-full max-h-24 overflow-y-auto text-[10px] leading-tight font-mono-retro text-emerald-200 bg-black/70 rounded px-2 py-1 overflow-x-auto whitespace-pre-wrap select-text">SPRING LOG READY — CLICK ANY WALL ON TABLE OR W1/W2/W3 PILL ABOVE</pre>\n'
        '        </div>\n'
    )
    if 'id="edSpringLogBar"' in html:
        html = re.sub(
            r'        <!-- \[SPRING_DEBUG_LOG\][\s\S]*?<div id="edSpringLogBar"[\s\S]*?</pre>\s*</div>\n',
            log_bar_html,
            html,
            count=1,
        )
        # Fallback if older single-row #edSpringLogBar format was present
        if 'id="edSpringWallPills"' not in html:
            html = re.sub(
                r'        <!-- \[SPRING_DEBUG_LOG\][\s\S]*?<div id="edSpringLogBar"[\s\S]*?</div>\n',
                log_bar_html,
                html,
                count=1,
            )
        print("  [OK] Upgraded #edSpringLogBar with direct W1..W6 wall pills & scrollable full trace")
    else:
        anchor = 'id="edSizeBar"'
        idx = html.find(anchor)
        if idx != -1:
            div_start = html.rfind("<div", 0, idx)
            if div_start != -1:
                html = html[:div_start] + log_bar_html + "        " + html[div_start:]
                print("  [OK] Added removable on-screen Spring Debug Log + Wall Pills strip to #tableEditorBar")

    write_text("index.html", html)


def patch_renderer_js() -> None:
    """Delegate drawCoiledSpringWall() to isolated springRail.js and trace buildStaticCache."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "from './springRail.js'" not in code:
        code = "import { drawSpringRail, springLog } from './springRail.js';\n" + code
        print("  [OK] Imported drawSpringRail & springLog into renderer.js")

    delegated_fn = """  // Delegated to isolated js/engine/springRail.js
  function drawCoiledSpringWall(targetCtx, seg) {
    drawSpringRail(targetCtx, seg);
  }"""

    code, replaced = replace_js_function(code, "  function drawCoiledSpringWall(targetCtx, seg) {", delegated_fn)
    if replaced:
        print("  [OK] Delegated drawCoiledSpringWall() to isolated springRail.js in renderer.js")
    else:
        print("  [WARN] Could not locate drawCoiledSpringWall() in renderer.js", file=sys.stderr)

    if "RENDERER_BUILD_CACHE_START" not in code:
        anchor = "  function buildStaticCache() {\n    if (!table) return;"
        if anchor in code:
            code = code.replace(
                anchor,
                anchor + "\n    if (window.__springTraceActive) springLog('RENDERER_BUILD_CACHE_START', { walls: (table.geometry?.wallSegments || []).length });",
                1,
            )

    write_text(rel, code)


def patch_physics_js() -> None:
    """Import isolated springRail.js into physics.js & trace reloadGeometry()."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "from './springRail.js'" not in code:
        code = "import { applySpringWallBounce, springLog } from './springRail.js';\n" + code
        print("  [OK] Imported applySpringWallBounce & springLog into physics.js")

    if "PHYSICS_RELOAD_GEOM_START" not in code:
        anchor = "  function reloadGeometry(nextTable) {"
        if anchor in code:
            code = code.replace(
                anchor,
                anchor + "\n    if (window.__springTraceActive) springLog('PHYSICS_RELOAD_GEOM_START');",
                1,
            )

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Wire isolated springRail.js, direct W1..W6 pills, HTTP-safe Copy Log & Align Master #1."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Import (or normalize existing import of) isolated springRail.js helpers
    imp = (
        "import {\n"
        "  findWallAt,\n"
        "  toggleSpringWall,\n"
        "  springLogReset,\n"
        "  springLog,\n"
        "  getSpringLogText,\n"
        "  checkPreviousSpringCrash,\n"
        "  dumpPreviousSpringLog\n"
        "} from '../engine/springRail.js';"
    )
    existing_imp_re = re.compile(r"import\s*\{[\s\S]*?\}\s*from\s*'../engine/springRail\.js';")
    if existing_imp_re.search(code):
        code = existing_imp_re.sub(imp, code, count=1)
        print("  [OK] Normalized springRail.js import header in tableEditor.js")
    else:
        code = imp + "\n\n" + code
        print("  [OK] Imported isolated springRail.js helpers into tableEditor.js")

    # 2. Check for previous crash trace on boot
    if "checkPreviousSpringCrash();" not in code:
        code = code.replace(
            "  let active = false;",
            "  checkPreviousSpringCrash();\n  let active = false;",
            1,
        )

    # 3. Add or upgrade renderSpringWallPills() + traced applySpringToggleToWall()
    traced_helper = r'''  // [SPRING_DEBUG_LOG] Render direct clickable W1, W2, W3... wall toggle pills in #edSpringWallPills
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
  }'''

    if "function renderSpringWallPills()" in code:
        code, _ = replace_js_function(code, "  function renderSpringWallPills() {", traced_helper.split("\n\n  // [SPRING_DEBUG_LOG] Unified")[0])
        code, _ = replace_js_function(code, "  function applySpringToggleToWall(wallIndex, source = 'tool') {", "  // [SPRING_DEBUG_LOG] Unified" + traced_helper.split("\n\n  // [SPRING_DEBUG_LOG] Unified")[1])
        print("  [OK] Refreshed renderSpringWallPills() & applySpringToggleToWall() in tableEditor.js")
    elif "function applySpringToggleToWall(" in code:
        code, _ = replace_js_function(code, "  function applySpringToggleToWall(wallIndex, source = 'tool') {", traced_helper)
        print("  [OK] Upgraded applySpringToggleToWall() with direct W1..W6 pills in tableEditor.js")
    else:
        anchor = "  function setTool(tool) {"
        if anchor in code:
            code = code.replace(anchor, traced_helper + "\n\n" + anchor, 1)
            print("  [OK] Added renderSpringWallPills() & applySpringToggleToWall() to tableEditor.js")
        else:
            print("  [ERROR] Could not locate setTool() in tableEditor.js", file=sys.stderr)
            sys.exit(1)

    # 4. Wire dedicated one-click 〰️ SPRING tool in onPointerDown() (ignores posts/pins/bumpers)
    if "activeTool === 'toggleSpring'" not in code:
        spring_tool_click = """    // Dedicated isolated 〰️ SPRING tool: ignores pins/bumpers and toggles any clicked wall directly
    if (activeTool === 'toggleSpring') {
      const wIdx = findWallAt(pt, g.wallSegments || [], 16);
      if (wIdx >= 0) {
        applySpringToggleToWall(wIdx, 'springTool');
      } else {
        backglass.setStatus('〰️ SPRING TOOL: CLICK DIRECTLY ON ANY WALL LINE (OR CLICK A W1/W2/W3 PILL BELOW).');
      }
      return true;
    }

"""
        anchor = "    // Hold-to-Test & Release-to-Drop Steel Ball"
        if anchor in code:
            code = code.replace(anchor, spring_tool_click + anchor, 1)
            print("  [OK] Wired dedicated one-click 〰️ SPRING tool in onPointerDown()")
        else:
            print("  [WARN] Could not locate dropBall anchor in onPointerDown()", file=sys.stderr)

    # 5. Route Row-2 #edToggleSpringBtn through isolated applySpringToggleToWall()
    row2_spring_click = r"""  if (toggleSpringBtn) {
    toggleSpringBtn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      if (!selected || !['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind)) return;
      applySpringToggleToWall(selected.index, 'row2Button');
    });
  }"""
    existing_row2_re = re.compile(
        r"  if \(toggleSpringBtn\) \{\s*toggleSpringBtn\.addEventListener\('click',[\s\S]*?\n  \}"
    )
    if existing_row2_re.search(code):
        code = existing_row2_re.sub(row2_spring_click, code, count=1)
        print("  [OK] Routed Row-2 〰️ SPRING button through isolated applySpringToggleToWall()")

    # 6. Show on-screen log bar + W1..W6 pills when toggleSpring tool is selected & wire HTTP-safe 📋 COPY LOG
    if "renderSpringWallPills();" not in code.split("function setTool(")[-1].split("function toggle(")[0]:
        if "if (_sLogBar && tool === 'toggleSpring')" in code:
            code = code.replace(
                "if (_sLogBar && tool === 'toggleSpring') { _sLogBar.classList.remove('hidden'); _sLogBar.classList.add('flex'); }",
                "if (_sLogBar && tool === 'toggleSpring') { _sLogBar.classList.remove('hidden'); _sLogBar.classList.add('flex'); renderSpringWallPills(); }",
                1,
            )
        else:
            code = code.replace(
                "    activeTool = tool;\n    wallStart = null;",
                "    activeTool = tool;\n    wallStart = null;\n    const _sLogBar = document.getElementById('edSpringLogBar');\n    if (_sLogBar && tool === 'toggleSpring') { _sLogBar.classList.remove('hidden'); _sLogBar.classList.add('flex'); renderSpringWallPills(); }",
                1,
            )

    copy_btn_handler = r"""  // [SPRING_DEBUG_LOG] HTTP-safe Copy Log button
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
      const ta = document.createElement('textarea');
      ta.value = txt;
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.focus();
      ta.select();
      try { copied = document.execCommand('copy'); } catch (_) {}
      document.body.removeChild(ta);
    }
    backglass.setStatus(copied ? '📋 COPIED SPRING LOG TO CLIPBOARD!' : '⚠️ SELECT LOG TEXT & PRESS CTRL+C');
  });"""

    if "edCopySpringLogBtn" not in code:
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            copy_btn_handler + "\n  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            1,
        )
        print("  [OK] Wired HTTP-safe 📋 COPY LOG button in tableEditor.js")
    else:
        existing_copy_re = re.compile(
            r"  (?:// \[SPRING_DEBUG_LOG\][^\n]*\n)?  document\.getElementById\('edCopySpringLogBtn'\)\?\.addEventListener\('click',[\s\S]*?\n  \}\);"
        )
        if existing_copy_re.search(code):
            code = existing_copy_re.sub(copy_btn_handler, code, count=1)
            print("  [OK] Upgraded 📋 COPY LOG button with HTTP-safe fallback in tableEditor.js")

    # 7. Highlight all wall lines with W1/W2/W3... badges when dedicated 〰️ SPRING tool is active
    if "activeTool === 'toggleSpring'" not in code.split("function drawOverlay(")[-1]:
        spring_overlay = r"""    // Highlight all walls with W1/W2/W3... badges when dedicated 〰️ SPRING tool is active
    if (activeTool === 'toggleSpring') {
      const wList = g.wallSegments || [];
      for (let i = 0; i < wList.length; i++) {
        const w = wList[i];
        const isSp = Boolean(w.isSpring);
        ctx.save();
        ctx.strokeStyle = isSp ? 'rgba(52, 211, 153, 0.85)' : 'rgba(251, 191, 36, 0.72)';
        ctx.lineWidth = isSp ? 3.5 : 3.0;
        ctx.setLineDash([6, 4]);
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        if (Number.isFinite(w.cx) && Number.isFinite(w.cy)) {
          ctx.quadraticCurveTo(w.cx, w.cy, w.x2, w.y2);
        } else {
          ctx.lineTo(w.x2, w.y2);
        }
        ctx.stroke();
        ctx.setLineDash([]);

        const mx = Number.isFinite(w.cx) ? (0.25 * w.x1 + 0.5 * w.cx + 0.25 * w.x2) : (w.x1 + w.x2) / 2;
        const my = Number.isFinite(w.cy) ? (0.25 * w.y1 + 0.5 * w.cy + 0.25 * w.y2) : (w.y1 + w.y2) / 2;
        ctx.fillStyle = isSp ? '#34d399' : '#fbbf24';
        ctx.strokeStyle = '#0c0a09';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.roundRect(mx - 12, my - 8, 24, 16, 4);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#0c0a09';
        ctx.font = 'bold 9px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`W${i + 1}`, mx, my + 0.5);
        ctx.restore();
      }
    }

"""
        anchor = "    // Wall handles"
        if anchor in code:
            code = code.replace(anchor, spring_overlay + anchor, 1)
            print("  [OK] Added W1/W2/W3... wall badges for 〰️ SPRING tool in drawOverlay()")

    # 8. Repair accidental v3.7.2 splice between applyAlignment() and setItemSizeMetric() if present
    broken_splice = (
        "    exitAlignMode(`ALIGNED ${pts.length - 1} ITEM(S) TO MASTER ★1 (${alignDir.toUpperCase()})!`);\n"
        "  } else if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {"
    )
    repaired_splice = r"""    exitAlignMode(`ALIGNED ${pts.length - 1} ITEM(S) TO MASTER ★1 (${alignDir.toUpperCase()})!`);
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
    } else if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {"""

    if broken_splice in code:
        code = code.replace(broken_splice, repaired_splice, 1)
        print("  [OK] Repaired broken splice between applyAlignment() and setItemSizeMetric() in tableEditor.js")

    # 8b. Make Item #1 the MASTER reference in applyAlignment() (using comment-safe balanced-brace replacer!)
    master_align_fn = r"""  function applyAlignment() {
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
  }"""

    code, replaced_align = replace_js_function(code, "  function applyAlignment() {", master_align_fn)
    if replaced_align:
        print("  [OK] Updated applyAlignment() so Item #1 (★1) is the locked Master reference")
    else:
        print("  [WARN] Could not locate applyAlignment() in tableEditor.js", file=sys.stderr)

    # 9. Badge Item #1 as ★1 in gold in Align Mode
    old_badge_text = "ctx.fillText(String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);"
    new_badge_text = "ctx.fillText(alignMode && idx === 0 ? '★1' : String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);"
    if old_badge_text in code:
        code = code.replace(old_badge_text, new_badge_text, 1)
        code = code.replace(
            "ctx.fillStyle = ringColor;\n        ctx.beginPath();\n        ctx.arc(c.x + c.r + 4, c.y - c.r - 2, 7.5, 0, Math.PI * 2);",
            "ctx.fillStyle = (alignMode && idx === 0) ? '#facc15' : ringColor;\n        ctx.beginPath();\n        ctx.arc(c.x + c.r + 4, c.y - c.r - 2, (alignMode && idx === 0) ? 9.2 : 7.5, 0, Math.PI * 2);",
            1,
        )
        print("  [OK] Highlighted Item #1 as Master (★1 gold badge) in Align Mode")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.7.4 — Fix springRail.js Export, Isolated Spring-Rails, Wall Pills & Align Master #1...")
    write_text("js/engine/springRail.js", SPRING_RAIL_JS)
    patch_index_html()
    patch_renderer_js()
    patch_physics_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.7.4! Now run:")
    print('  ./Deploy.sh push "v3.7.4: Fix springRail.js export alias & normalize tableEditor.js import"')


if __name__ == "__main__":
    main()