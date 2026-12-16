#!/usr/bin/env python3
"""
v3.1.0 Standalone Patcher for BingoPinball (Modular www/ version).

Upgrades the Visual Table Editor (🛠️ EDIT) with:
  1. Duplicator (📋 DUP) for pins, pop bumpers, drop targets, wall lines & slingshots.
  2. Shrink / Grow (➖ / ➕) to resize pins, bumpers, targets, lines & slingshots.
  3. Assign Hit Points & Lit Points (HIT / LIT / 💡 LIT toggle) on any part;
     physics.js awards the custom values and renderer.js shows the glow & value.
  4. Add Slingshot (📐 +SLING) tool + full slingshot corner/body dragging.
  5. Toggle Background Drawings (🎨 BG ART / CLEAN BG) persisted in SQLite.

Usage:
  python3 patch_v310.py
"""

import re
import sys
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")


def read_text(rel_path: str) -> str:
    p = WWW_DIR / rel_path
    if not p.is_file():
        print(f"Error: Missing required file {p}", file=sys.stderr)
        sys.exit(1)
    return p.read_text(encoding="utf-8")


def write_text(rel_path: str, content: str) -> None:
    p = WWW_DIR / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


# =============================================================================
# 1. UPDATED TABLE EDITOR TOOLBAR HTML (injected into www/index.html)
# =============================================================================
EDITOR_BAR_HTML = r"""
      <!-- Visual Table Editor Toolbar (v3.1.0 Workbench) -->
      <div id="tableEditorBar" class="hidden flex-col gap-1.5 rounded-xl bg-stone-950/95 border-2 border-cyan-400/80 p-2 shadow-lg shrink-0">
        <!-- Row 1: Placement & Selection Tools -->
        <div class="flex flex-wrap items-center justify-between gap-1">
          <div class="flex flex-wrap items-center gap-1">
            <button data-edtool="move" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-cyan-400 text-stone-950">✋ MOVE</button>
            <button data-edtool="addRedPin" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-rose-300 border border-rose-500/50">🔴 +PIN</button>
            <button data-edtool="addYellowPin" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-300 border border-amber-500/50">🟡 +PIN</button>
            <button data-edtool="addPop" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-orange-300 border border-orange-500/50">💥 +POP</button>
            <button data-edtool="addSling" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-red-300 border border-red-400/50">📐 +SLING</button>
            <button data-edtool="addWall" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-sky-300 border border-sky-500/50">📏 +LINE</button>
            <button data-edtool="delete" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-red-300 border border-red-500/50">🗑️ DEL</button>
            <button data-edtool="dropBall" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-emerald-300 border border-emerald-500/50">🎱 BALL</button>
          </div>
          <div class="flex items-center gap-1">
            <button id="edToggleBgArt" title="Remove or restore painted background drawings"
              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-purple-200 border border-purple-400/60 hover:brightness-110">🎨 BG ART: ON</button>
            <button id="edSaveBtn" class="px-2.5 py-1 rounded text-[11px] font-oswald font-bold bg-emerald-500 text-stone-950 hover:brightness-110">💾 SAVE</button>
            <button id="edSaveAsBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-amber-400 text-stone-950 hover:brightness-110">SAVE AS</button>
            <button id="edResetBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-700 text-amber-100 hover:brightness-110">↺ RESET</button>
          </div>
        </div>

        <!-- Row 2: Selected Part Inspector (Duplicate, Shrink/Grow, Hit & Lit Values) -->
        <div id="edInspectorRow" class="flex flex-wrap items-center justify-between gap-1.5 pt-1.5 border-t border-cyan-500/30 text-[11px] font-oswald">
          <div class="flex items-center gap-1">
            <span id="edSelLabel" class="text-cyan-300 tracking-wider px-1">SELECT A PART</span>
            <button id="edDupBtn" disabled title="Duplicate selected part"
              class="px-2 py-0.5 rounded bg-stone-800 text-cyan-200 border border-cyan-500/50 disabled:opacity-35 hover:brightness-110">📋 DUP</button>
            <button id="edShrinkBtn" disabled title="Shrink selected part"
              class="px-2 py-0.5 rounded bg-stone-800 text-amber-200 border border-amber-500/50 disabled:opacity-35 hover:brightness-110">➖ SHRINK</button>
            <button id="edGrowBtn" disabled title="Grow selected part"
              class="px-2 py-0.5 rounded bg-stone-800 text-amber-200 border border-amber-500/50 disabled:opacity-35 hover:brightness-110">➕ GROW</button>
          </div>
          <div class="flex items-center gap-1.5">
            <label class="flex items-center gap-1 text-amber-200">
              <span>HIT:</span>
              <input id="edHitPts" type="number" min="0" max="50000" step="10" disabled
                class="w-16 px-1.5 py-0.5 rounded bg-stone-900 border border-amber-500/50 text-amber-100 font-mono-retro text-xs disabled:opacity-35" />
            </label>
            <label class="flex items-center gap-1 text-emerald-200">
              <span>LIT:</span>
              <input id="edLitPts" type="number" min="0" max="50000" step="50" disabled
                class="w-16 px-1.5 py-0.5 rounded bg-stone-900 border border-emerald-500/50 text-emerald-100 font-mono-retro text-xs disabled:opacity-35" />
            </label>
            <button id="edToggleLitBtn" disabled title="Toggle Lit lamp state on selected part"
              class="px-2 py-0.5 rounded bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110">💡 LIT: OFF</button>
          </div>
        </div>
      </div>
"""

SAVE_TABLE_MODAL_HTML = r"""
  <!-- MODAL: SAVE CUSTOM TABLE TO SQLITE -->
  <div id="saveTableModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-sm rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-cyan-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-cyan-500/40 pb-2.5 mb-3">
        <h2 class="font-oswald text-lg tracking-wider text-cyan-300">💾 SAVE CUSTOM TABLE</h2>
        <button id="closeSaveTableBtn" class="px-2 py-0.5 rounded bg-stone-800 hover:bg-stone-700 text-cyan-200 font-bold text-sm">✕</button>
      </div>
      <label class="block text-xs font-oswald tracking-wider text-amber-200 mb-1.5">NEW TABLE NAME</label>
      <input id="saveTableNameInput" type="text" maxlength="32"
        class="w-full px-3 py-2 rounded-lg bg-stone-950 border border-cyan-500/60 text-amber-100 font-oswald tracking-wider text-sm mb-4" />
      <div class="flex justify-end gap-2">
        <button id="cancelSaveTableBtn" class="px-3 py-1.5 rounded bg-stone-800 text-stone-300 font-oswald text-xs">CANCEL</button>
        <button id="confirmSaveTableBtn" class="retro-btn px-4 py-1.5 text-xs bg-gradient-to-b from-cyan-300 to-cyan-500 text-stone-950 border border-cyan-100">SAVE TO SQLITE</button>
      </div>
    </div>
  </div>
"""


def patch_index_html() -> None:
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.1.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.1.1", html)

    # 1. Ensure 🛠️ EDIT toggle button exists next to 🔧 TEST
    if 'id="btnEditMode"' not in html and 'id="btnTestMode"' in html:
        edit_btn = (
            '          <button id="btnEditMode" title="Open Visual Table Editor (SQLite)"\n'
            '            class="px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px">\n'
            '            🛠️ EDIT\n'
            '          </button>\n'
        )
        html = html.replace('<button id="btnTestMode"', edit_btn + '          <button id="btnTestMode"', 1)

    # 2. Replace existing editor toolbar OR insert it cleanly right before #flipperBar / after #playfieldWrapper
    replaced = False
    for pattern in [
        r"<!-- Visual Table Editor Toolbar[\s\S]*?<div id=\"edInspectorRow\"[\s\S]*?</div>\s*</div>\s*</div>",
        r"<!-- Visual Table Editor Toolbar[\s\S]*?<div id=\"tableEditorBar\"[\s\S]*?id=\"edResetBtn\"[\s\S]*?</div>\s*</div>",
        r"<div id=\"tableEditorBar\"[\s\S]*?id=\"edResetBtn\"[\s\S]*?</div>\s*</div>",
    ]:
        new_html, count = re.subn(pattern, EDITOR_BAR_HTML.strip(), html, count=1)
        if count:
            html = new_html
            replaced = True
            break

    if not replaced:
        if 'id="flipperBar"' in html:
            html = html.replace(
                '<!-- Dedicated Flipper Bar',
                EDITOR_BAR_HTML.strip() + '\n\n      <!-- Dedicated Flipper Bar',
                1,
            )
            if 'id="tableEditorBar"' not in html:
                html = html.replace(
                    '<div id="flipperBar"',
                    EDITOR_BAR_HTML.strip() + '\n\n      <div id="flipperBar"',
                    1,
                )
            print("  [OK] Inserted #tableEditorBar above #flipperBar in index.html")
        elif 'id="playfieldCanvas"></canvas>' in html:
            html = html.replace(
                '<canvas id="playfieldCanvas"></canvas>\n      </div>',
                '<canvas id="playfieldCanvas"></canvas>\n      </div>\n\n' + EDITOR_BAR_HTML.strip(),
                1,
            )
            print("  [OK] Inserted #tableEditorBar below #playfieldWrapper in index.html")
        else:
            print("  [WARN] Could not locate insertion anchor for #tableEditorBar in index.html", file=sys.stderr)

    # 3. Ensure Save Custom Table modal exists
    if 'id="saveTableModal"' not in html and '<script type="module"' in html:
        html = html.replace('<script type="module"', SAVE_TABLE_MODAL_HTML.strip() + '\n\n  <script type="module"', 1)

    write_text("index.html", html)


# =============================================================================
# 2. COMPLETE v3.1.0 TABLE EDITOR (www/js/ui/tableEditor.js)
# =============================================================================
TABLE_EDITOR_JS = r"""
/**
 * Visual Playfield Table Editor v3.1.0 (Persistent SQLite Backend)
 *
 * Features:
 *  - Drag & move pins, pop bumpers, drop targets, saucers, spinners, rollovers,
 *    outlanes, stars, wall endpoints, and slingshot triangles (+ attached walls).
 *  - Add Red Pins, Yellow Pins, Active Pop Bumpers, Slingshots, and Wall Lines.
 *  - Duplicate (📋 DUP) & Shrink / Grow (➖ / ➕) any selected element.
 *  - Assign Hit Points, Lit Points, and toggle Lit lamp state on any part.
 *  - Toggle Background Drawings (🎨 BG ART: ON/OFF) saved in SQLite.
 *  - Drop a live ball right inside the editor to test bounces immediately.
 */

function distToSegment(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1;
  const vy = y2 - y1;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 0.0001) return Math.hypot(px - x1, py - y1);
  let t = ((px - x1) * vx + (py - y1) * vy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy));
}

function pointInTriangle(px, py, ax, ay, bx, by, cx, cy) {
  const d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by);
  const d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy);
  const d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay);
  const hasNeg = (d1 < 0) || (d2 < 0) || (d3 < 0);
  const hasPos = (d1 > 0) || (d2 > 0) || (d3 > 0);
  return !(hasNeg && hasPos);
}

export function createTableEditor({
  getActiveTable,
  tables = null,
  physics,
  renderer,
  audio,
  backglass,
  onTablesChanged
}) {
  let active = false;
  let activeTool = 'move';
  let selected = null;
  let dragging = null;
  let wallStart = null;
  let pointerPt = { x: -999, y: -999 };

  const barEl = document.getElementById('tableEditorBar');
  const toggleBtn = document.getElementById('btnEditMode');
  const saveModal = document.getElementById('saveTableModal');
  const saveNameInput = document.getElementById('saveTableNameInput');

  const selLabelEl = document.getElementById('edSelLabel');
  const dupBtn = document.getElementById('edDupBtn');
  const shrinkBtn = document.getElementById('edShrinkBtn');
  const growBtn = document.getElementById('edGrowBtn');
  const hitPtsInput = document.getElementById('edHitPts');
  const litPtsInput = document.getElementById('edLitPts');
  const toggleLitBtn = document.getElementById('edToggleLitBtn');
  const toggleBgArtBtn = document.getElementById('edToggleBgArt');

  function getGeom() {
    const t = getActiveTable();
    return t ? t.geometry : null;
  }

  function clampPlayfield(x, y) {
    return {
      x: Math.round(Math.max(26, Math.min(402, x))),
      y: Math.round(Math.max(28, Math.min(694, y)))
    };
  }

  function getSelectedObject() {
    const g = getGeom();
    if (!g || !selected) return null;
    switch (selected.kind) {
      case 'post': return (g.posts || [])[selected.index] || null;
      case 'popBumper': return (g.popBumpers || [])[selected.index] || null;
      case 'dropTarget': return (g.dropTargets || [])[selected.index] || null;
      case 'slingBody':
      case 'slingCorner': return (g.slingshots || [])[selected.index] || null;
      case 'wallLine':
      case 'wallEnd': return (g.wallSegments || [])[selected.index] || null;
      case 'saucer': return g.saucer || null;
      case 'spinner': return g.spinner || null;
      case 'rollover': return (g.rolloverLanes || [])[selected.index] || null;
      case 'outlane': return (g.outlanes || [])[selected.index] || null;
      case 'star': return (g.starTargets || [])[selected.index] || null;
      default: return null;
    }
  }

  function updateBgArtButton() {
    const t = getActiveTable();
    if (!toggleBgArtBtn || !t) return;
    const hidden = Boolean(t.hideBgArt);
    toggleBgArtBtn.textContent = hidden ? '🎨 BG ART: OFF' : '🎨 BG ART: ON';
    toggleBgArtBtn.className = hidden
      ? 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-purple-400 text-stone-950 border border-purple-200 hover:brightness-110'
      : 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-purple-200 border border-purple-400/60 hover:brightness-110';
  }

  function updateInspectorUI() {
    updateBgArtButton();
    const obj = getSelectedObject();
    const hasObj = Boolean(obj);

    const canDup = hasObj && ['post', 'popBumper', 'dropTarget', 'slingBody', 'slingCorner', 'wallLine', 'wallEnd'].includes(selected.kind);
    const canResize = hasObj && ['post', 'popBumper', 'dropTarget', 'slingBody', 'slingCorner', 'wallLine', 'wallEnd', 'saucer', 'rollover', 'outlane', 'star'].includes(selected.kind);
    const canScore = hasObj && ['post', 'popBumper', 'dropTarget', 'slingBody', 'slingCorner', 'saucer', 'spinner', 'rollover', 'outlane'].includes(selected.kind);

    if (selLabelEl) {
      if (!hasObj) selLabelEl.textContent = 'SELECT A PART';
      else {
        const names = {
          post: 'PIN / POST',
          popBumper: 'POP BUMPER',
          dropTarget: 'DROP TARGET',
          slingBody: 'SLINGSHOT',
          slingCorner: 'SLINGSHOT',
          wallLine: 'GUIDE LINE',
          wallEnd: 'GUIDE LINE',
          saucer: 'SAUCER',
          spinner: 'SPINNER',
          rollover: 'ROLLOVER',
          outlane: 'OUTLANE',
          star: 'STAR SPOT'
        };
        selLabelEl.textContent = names[selected.kind] || 'PART';
      }
    }

    if (dupBtn) dupBtn.disabled = !canDup;
    if (shrinkBtn) shrinkBtn.disabled = !canResize;
    if (growBtn) growBtn.disabled = !canResize;

    if (hitPtsInput) {
      hitPtsInput.disabled = !canScore;
      hitPtsInput.value = canScore ? String(obj.points ?? 0) : '';
    }
    if (litPtsInput) {
      litPtsInput.disabled = !canScore;
      litPtsInput.value = canScore ? String(obj.litPoints ?? 0) : '';
    }
    if (toggleLitBtn) {
      toggleLitBtn.disabled = !canScore;
      const isLit = Boolean(canScore && obj.lit);
      toggleLitBtn.textContent = isLit ? '💡 LIT: ON' : '💡 LIT: OFF';
      toggleLitBtn.className = isLit
        ? 'px-2 py-0.5 rounded bg-amber-300 text-stone-950 border border-amber-100 font-bold hover:brightness-110'
        : 'px-2 py-0.5 rounded bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }
  }

  function syncLiveTable() {
    const t = getActiveTable();
    if (!t) return;
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    renderer.loadTable(t);
    updateInspectorUI();
  }

  function setTool(tool) {
    activeTool = tool;
    wallStart = null;
    document.querySelectorAll('.ed-tool-btn').forEach(btn => {
      const isMatch = btn.dataset.edtool === tool;
      btn.classList.toggle('bg-cyan-400', isMatch);
      btn.classList.toggle('text-stone-950', isMatch);
      btn.classList.toggle('bg-stone-800', !isMatch);
    });
    const labels = {
      move: 'MOVE: DRAG ANY PART, SLINGSHOT, OR LINE ENDPOINT — USE DUP / SHRINK / GROW / HIT & LIT BELOW.',
      addRedPin: 'CLICK PLAYFIELD TO PLACE A RED REBOUND PIN.',
      addYellowPin: 'CLICK PLAYFIELD TO PLACE A YELLOW GUIDE PIN.',
      addPop: 'CLICK PLAYFIELD TO PLACE AN ACTIVE POP BUMPER (100 PTS).',
      addSling: 'CLICK PLAYFIELD TO PLACE A TRIANGULAR SLINGSHOT KICKER.',
      addWall: 'CLICK START POINT, THEN CLICK END POINT TO DRAW A CHROME GUIDE LINE.',
      delete: 'CLICK ANY PIN, BUMPER, SLINGSHOT, TARGET, OR LINE TO DELETE IT.',
      dropBall: 'CLICK PLAYFIELD TO DROP A LIVE STEEL BALL & TEST BOUNCES!'
    };
    backglass.setStatus(`🛠️ EDIT — ${labels[tool] || ''}`);
  }

  function toggle(forceState = null) {
    active = forceState !== null ? Boolean(forceState) : !active;
    dragging = null;
    wallStart = null;
    if (!active) selected = null;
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
    audio.playRelayClick(active ? 1.3 : 0.9);
    if (active) {
      setTool('move');
      updateInspectorUI();
    } else {
      backglass.setStatus('EXITED TABLE EDITOR — PLAY MODE RESUMED.');
    }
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

    // 0. Slingshot Triangle Corners
    const slings = g.slingshots || [];
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (Math.hypot(pt.x - sl.ax, pt.y - sl.ay) <= 12) return { kind: 'slingCorner', index: i, corner: 'a' };
      if (Math.hypot(pt.x - sl.bx, pt.y - sl.by) <= 12) return { kind: 'slingCorner', index: i, corner: 'b' };
      if (Math.hypot(pt.x - sl.cx, pt.y - sl.cy) <= 12) return { kind: 'slingCorner', index: i, corner: 'c' };
    }

    // 1. Wall line endpoints
    const walls = g.wallSegments || [];
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (Math.hypot(pt.x - w.x1, pt.y - w.y1) <= 11) return { kind: 'wallEnd', index: i, end: 1 };
      if (Math.hypot(pt.x - w.x2, pt.y - w.y2) <= 11) return { kind: 'wallEnd', index: i, end: 2 };
    }

    // 2. Pop Bumpers
    const pops = g.popBumpers || [];
    for (let i = pops.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - pops[i].x, pt.y - pops[i].y) <= (pops[i].r || 20) + 4) {
        return { kind: 'popBumper', index: i };
      }
    }

    // 3. Drop Targets
    const drops = g.dropTargets || [];
    for (let i = drops.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - drops[i].x, pt.y - drops[i].y) <= (drops[i].r || 10) + 6) {
        return { kind: 'dropTarget', index: i };
      }
    }

    // 4. Saucer & Spinner
    if (g.saucer && Math.hypot(pt.x - g.saucer.x, pt.y - g.saucer.y) <= (g.saucer.r || 15) + 5) {
      return { kind: 'saucer', index: 0 };
    }
    if (g.spinner && Math.abs(pt.x - g.spinner.x) <= 18 && Math.abs(pt.y - g.spinner.y) <= 14) {
      return { kind: 'spinner', index: 0 };
    }

    // 5. Rollover Lanes & Outlanes
    const lanes = g.rolloverLanes || [];
    for (let i = lanes.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - lanes[i].x, pt.y - lanes[i].y) <= (lanes[i].r || 13) + 4) {
        return { kind: 'rollover', index: i };
      }
    }
    const outs = g.outlanes || [];
    for (let i = outs.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - outs[i].x, pt.y - outs[i].y) <= (outs[i].r || 12) + 4) {
        return { kind: 'outlane', index: i };
      }
    }

    // 6. Star Targets
    const stars = g.starTargets || [];
    for (let i = stars.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - stars[i].x, pt.y - stars[i].y) <= (stars[i].r || 18) + 4) {
        return { kind: 'star', index: i };
      }
    }

    // 7. Posts / Pins
    const posts = g.posts || [];
    for (let i = posts.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - posts[i].x, pt.y - posts[i].y) <= (posts[i].r || 7) + 6) {
        return { kind: 'post', index: i };
      }
    }

    // 8. Wall Segment Mid-Bodies
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8) {
        return { kind: 'wallLine', index: i };
      }
    }

    // 9. Slingshot Triangle Interior
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (pointInTriangle(pt.x, pt.y, sl.ax, sl.ay, sl.bx, sl.by, sl.cx, sl.cy)) {
        return { kind: 'slingBody', index: i };
      }
    }

    return null;
  }

  function duplicateSelected() {
    const g = getGeom();
    const obj = getSelectedObject();
    if (!g || !obj || !selected) return;

    const offset = 22;
    if (selected.kind === 'post') {
      const clone = { ...obj, x: Math.min(396, obj.x + offset), y: Math.min(680, obj.y + offset) };
      g.posts.push(clone);
      selected = { kind: 'post', index: g.posts.length - 1 };
    } else if (selected.kind === 'popBumper') {
      const clone = { ...obj, id: `pb_${Date.now()}`, x: Math.min(384, obj.x + offset), y: Math.min(660, obj.y + offset) };
      g.popBumpers.push(clone);
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
    } else if (selected.kind === 'dropTarget') {
      const clone = { ...obj, id: g.dropTargets.length, x: Math.min(390, obj.x + offset), y: Math.min(660, obj.y + offset) };
      g.dropTargets.push(clone);
      selected = { kind: 'dropTarget', index: g.dropTargets.length - 1 };
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      const clone = {
        x1: Math.min(398, obj.x1 + offset), y1: Math.min(684, obj.y1 + offset),
        x2: Math.min(398, obj.x2 + offset), y2: Math.min(684, obj.y2 + offset)
      };
      g.wallSegments.push(clone);
      selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
    } else if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      const clone = {
        ...obj,
        ax: Math.min(392, obj.ax + offset), ay: Math.min(660, obj.ay + offset),
        bx: Math.min(392, obj.bx + offset), by: Math.min(660, obj.by + offset),
        cx: Math.min(392, obj.cx + offset), cy: Math.min(660, obj.cy + offset)
      };
      g.slingshots.push(clone);
      if (!g.wallSegments) g.wallSegments = [];
      g.wallSegments.push(
        { x1: clone.ax, y1: clone.ay, x2: clone.cx, y2: clone.cy },
        { x1: clone.cx, y1: clone.cy, x2: clone.bx, y2: clone.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
    } else {
      return;
    }

    audio.playRelayClick(1.25);
    syncLiveTable();
    backglass.setStatus('DUPLICATED SELECTED ELEMENT! DRAG IT INTO POSITION.');
  }

  function resizeSelected(delta) {
    const g = getGeom();
    const obj = getSelectedObject();
    if (!g || !obj || !selected) return;

    const scale = delta > 0 ? 1.12 : 0.89;

    if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      const mx = (obj.ax + obj.bx + obj.cx) / 3;
      const my = (obj.ay + obj.by + obj.cy) / 3;
      const oldA = [obj.ax, obj.ay];
      const oldB = [obj.bx, obj.by];
      const oldC = [obj.cx, obj.cy];
      obj.ax = Math.round(mx + (obj.ax - mx) * scale);
      obj.ay = Math.round(my + (obj.ay - my) * scale);
      obj.bx = Math.round(mx + (obj.bx - mx) * scale);
      obj.by = Math.round(my + (obj.by - my) * scale);
      obj.cx = Math.round(mx + (obj.cx - mx) * scale);
      obj.cy = Math.round(my + (obj.cy - my) * scale);
      moveAttachedWalls(g, oldA[0], oldA[1], obj.ax, obj.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], obj.bx, obj.by);
      moveAttachedWalls(g, oldC[0], oldC[1], obj.cx, obj.cy);
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      const mx = (obj.x1 + obj.x2) / 2;
      const my = (obj.y1 + obj.y2) / 2;
      obj.x1 = Math.round(mx + (obj.x1 - mx) * scale);
      obj.y1 = Math.round(my + (obj.y1 - my) * scale);
      obj.x2 = Math.round(mx + (obj.x2 - mx) * scale);
      obj.y2 = Math.round(my + (obj.y2 - my) * scale);
    } else if (typeof obj.r === 'number') {
      const step = delta > 0 ? 1.5 : -1.5;
      obj.r = Math.round(Math.max(3.5, Math.min(36, obj.r + step)) * 10) / 10;
    } else {
      return;
    }

    audio.playRelayClick(delta > 0 ? 1.2 : 0.95);
    syncLiveTable();
  }

  function onPointerDown(pt) {
    if (!active) return false;
    pointerPt = pt;
    const g = getGeom();
    if (!g) return true;

    if (activeTool === 'dropBall') {
      if (physics.dropLiveTestBallAt) physics.dropLiveTestBallAt(pt.x, pt.y);
      return true;
    }

    if (activeTool === 'addRedPin' || activeTool === 'addYellowPin') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.posts) g.posts = [];
      g.posts.push({
        x: c.x,
        y: c.y,
        r: activeTool === 'addRedPin' ? 7.8 : 5.6,
        color: activeTool === 'addRedPin' ? 'red' : 'yellow',
        points: 10,
        litPoints: 100,
        lit: false
      });
      selected = { kind: 'post', index: g.posts.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      return true;
    }

    if (activeTool === 'addPop') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.popBumpers) g.popBumpers = [];
      g.popBumpers.push({
        id: `pb_${Date.now()}`,
        x: c.x,
        y: c.y,
        r: 20,
        color: '#e62e24',
        cap: '#fff5c2',
        points: 100,
        litPoints: 1000,
        lit: false
      });
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      return true;
    }

    if (activeTool === 'addSling') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.slingshots) g.slingshots = [];
      if (!g.wallSegments) g.wallSegments = [];
      const isRight = c.x > 214;
      const sl = isRight
        ? { side: 'right', ax: c.x + 16, ay: c.y - 34, bx: c.x - 20, by: c.y + 34, cx: c.x + 16, cy: c.y + 24, kickX: -5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false }
        : { side: 'left', ax: c.x - 16, ay: c.y - 34, bx: c.x + 20, by: c.y + 34, cx: c.x - 16, cy: c.y + 24, kickX: 5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false };
      g.slingshots.push(sl);
      g.wallSegments.push(
        { x1: sl.ax, y1: sl.ay, x2: sl.cx, y2: sl.cy },
        { x1: sl.cx, y1: sl.cy, x2: sl.bx, y2: sl.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      return true;
    }

    if (activeTool === 'addWall') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!wallStart) {
        wallStart = c;
        audio.playRelayClick(1.1);
        backglass.setStatus(`LINE START (${c.x}, ${c.y}) — CLICK END POINT TO FINISH LINE.`);
      } else {
        if (!g.wallSegments) g.wallSegments = [];
        g.wallSegments.push({ x1: wallStart.x, y1: wallStart.y, x2: c.x, y2: c.y });
        selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
        wallStart = null;
        audio.playRelayClick(1.35);
        syncLiveTable();
        backglass.setStatus('ADDED GUIDE LINE! CLICK START POINT FOR ANOTHER OR SWITCH TO MOVE.');
      }
      return true;
    }

    const hit = hitTest(pt);

    if (activeTool === 'delete') {
      if (!hit) return true;
      if (hit.kind === 'post') g.posts.splice(hit.index, 1);
      else if (hit.kind === 'popBumper') g.popBumpers.splice(hit.index, 1);
      else if (hit.kind === 'dropTarget') g.dropTargets.splice(hit.index, 1);
      else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);
      else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);
      else {
        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');
        return true;
      }
      selected = null;
      audio.playRelayClick(0.8);
      syncLiveTable();
      backglass.setStatus('REMOVED ELEMENT FROM PLAYFIELD (CLICK SAVE TO PERSIST).');
      return true;
    }

    // Default: MOVE / SELECT
    selected = hit;
    updateInspectorUI();
    if (!hit) return true;

    if (hit.kind === 'wallLine') {
      const w = g.wallSegments[hit.index];
      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };
    } else if (hit.kind === 'slingBody') {
      const sl = g.slingshots[hit.index];
      dragging = { ...hit, lastX: pt.x, lastY: pt.y, orig: { ...sl } };
    } else {
      dragging = { ...hit };
    }
    audio.playRelayClick(1.05);
    return true;
  }

  function onPointerMove(pt) {
    pointerPt = pt;
    if (!active || !dragging) return;
    const g = getGeom();
    if (!g) return;
    const c = clampPlayfield(pt.x, pt.y);

    if (dragging.kind === 'slingCorner') {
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
    } else if (dragging.kind === 'post') {
      g.posts[dragging.index].x = c.x;
      g.posts[dragging.index].y = c.y;
    } else if (dragging.kind === 'popBumper') {
      g.popBumpers[dragging.index].x = c.x;
      g.popBumpers[dragging.index].y = c.y;
    } else if (dragging.kind === 'dropTarget') {
      g.dropTargets[dragging.index].x = c.x;
      g.dropTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'saucer' && g.saucer) {
      g.saucer.x = c.x;
      g.saucer.y = c.y;
    } else if (dragging.kind === 'spinner' && g.spinner) {
      g.spinner.x = c.x;
      g.spinner.y = c.y;
    } else if (dragging.kind === 'rollover') {
      g.rolloverLanes[dragging.index].x = c.x;
      g.rolloverLanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'outlane') {
      g.outlanes[dragging.index].x = c.x;
      g.outlanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'star') {
      g.starTargets[dragging.index].x = c.x;
      g.starTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'wallEnd') {
      const w = g.wallSegments[dragging.index];
      if (dragging.end === 1) { w.x1 = c.x; w.y1 = c.y; }
      else { w.x2 = c.x; w.y2 = c.y; }
    } else if (dragging.kind === 'wallLine') {
      const w = g.wallSegments[dragging.index];
      const dx = Math.round(pt.x - dragging.startX);
      const dy = Math.round(pt.y - dragging.startY);
      w.x1 = Math.max(24, Math.min(404, dragging.orig.x1 + dx));
      w.y1 = Math.max(28, Math.min(694, dragging.orig.y1 + dy));
      w.x2 = Math.max(24, Math.min(404, dragging.orig.x2 + dx));
      w.y2 = Math.max(28, Math.min(694, dragging.orig.y2 + dy));
    }

    syncLiveTable();
  }

  function onPointerUp() {
    if (dragging) dragging = null;
  }

  function drawOverlay(ctx) {
    if (!active) return;
    const g = getGeom();
    if (!g) return;

    ctx.save();

    // Subtle 20px alignment grid
    ctx.fillStyle = 'rgba(56, 232, 255, 0.22)';
    for (let x = 40; x <= 390; x += 20) {
      for (let y = 60; y <= 660; y += 20) {
        ctx.fillRect(x - 0.8, y - 0.8, 1.6, 1.6);
      }
    }

    // Wall segment draggable endpoint handles
    for (let i = 0; i < (g.wallSegments || []).length; i++) {
      const w = g.wallSegments[i];
      const isSel = selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        ctx.lineTo(w.x2, w.y2);
        ctx.stroke();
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

    // Slingshot triangle draggable corner handles
    for (let i = 0; i < (g.slingshots || []).length; i++) {
      const sl = g.slingshots[i];
      const isSel = selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner') && selected.index === i;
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

    // Highlight ring on selected circular/point element
    const selObj = getSelectedObject();
    if (selObj && typeof selObj.x === 'number' && typeof selObj.y === 'number') {
      const hr = (selObj.r || 12) + 6;
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 2.6;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.arc(selObj.x, selObj.y, hr, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // Wall drawing preview line
    if (activeTool === 'addWall' && wallStart && pointerPt.x > 0) {
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(wallStart.x, wallStart.y);
      ctx.lineTo(pointerPt.x, pointerPt.y);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // Top editor status pill
    ctx.fillStyle = 'rgba(10, 22, 32, 0.9)';
    ctx.strokeStyle = '#38e8ff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(44, 8, 340, 24, 6);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#8ef5ff';
    ctx.font = 'bold 10.5px Oswald, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`🛠️ TABLE EDITOR (${activeTool.toUpperCase()}) — CHANGES SAVE TO SQLITE`, 214, 20);

    ctx.restore();
  }

  async function saveToServer(targetId, targetName, isCustom = false) {
    const t = getActiveTable();
    if (!t) return;
    const payload = JSON.parse(JSON.stringify(t));
    payload.id = targetId;
    payload.name = targetName;
    if (isCustom) payload.manufacturer = 'CUSTOM WORKBENCH';

    try {
      const res = await fetch('/api/tables', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: targetId,
          name: targetName,
          base_id: t.id,
          is_custom: isCustom,
          config: payload
        })
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      audio.playWinChime();
      backglass.setStatus(`💾 SAVED "${targetName}" TO SQLITE DATABASE!`);
      if (onTablesChanged) await onTablesChanged(targetId);
    } catch (err) {
      console.error('Save table failed:', err);
      backglass.setStatus('ERROR SAVING TO SQLITE — CHECK CONTAINER /data VOLUME.');
    }
  }

  async function resetCurrentTable() {
    const t = getActiveTable();
    if (!t) return;
    try {
      const res = await fetch(`/api/tables/${encodeURIComponent(t.id)}`, { method: 'DELETE' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      audio.playRelayClick(0.85);
      backglass.setStatus(`↺ RESET "${t.name}" TO FACTORY DEFAULT!`);
      if (onTablesChanged) await onTablesChanged(t.id, true);
    } catch (err) {
      console.error('Reset table failed:', err);
      backglass.setStatus('COULD NOT RESET TABLE IN SQLITE.');
    }
  }

  async function loadSavedTables(targetTables = tables) {
    try {
      const res = await fetch('/api/tables', { cache: 'no-store' });
      if (!res.ok) return [];
      const data = await res.json();
      const rows = Array.isArray(data) ? data : (Array.isArray(data.tables) ? data.tables : []);
      const loadedConfigs = [];

      for (const row of rows) {
        let cfg = row.config;
        if (typeof cfg === 'string') {
          try { cfg = JSON.parse(cfg); } catch (_) { continue; }
        }
        if (!cfg || !cfg.id) continue;
        cfg._isCustom = Boolean(row.is_custom);
        loadedConfigs.push(cfg);

        if (Array.isArray(targetTables)) {
          const idx = targetTables.findIndex(item => item.id === cfg.id);
          if (idx >= 0) targetTables[idx] = cfg;
          else targetTables.push(cfg);
        }
      }
      return loadedConfigs;
    } catch (err) {
      console.warn('Could not load saved tables from SQLite:', err);
      return [];
    }
  }

  // Bind toolbar & inspector buttons
  if (toggleBtn) toggleBtn.addEventListener('click', () => toggle());
  document.querySelectorAll('.ed-tool-btn').forEach(btn => {
    btn.addEventListener('click', () => setTool(btn.dataset.edtool));
  });

  if (dupBtn) dupBtn.addEventListener('click', duplicateSelected);
  if (shrinkBtn) shrinkBtn.addEventListener('click', () => resizeSelected(-1));
  if (growBtn) growBtn.addEventListener('click', () => resizeSelected(1));

  if (hitPtsInput) {
    hitPtsInput.addEventListener('input', () => {
      const obj = getSelectedObject();
      if (!obj) return;
      obj.points = Math.max(0, parseInt(hitPtsInput.value, 10) || 0);
      syncLiveTable();
    });
  }
  if (litPtsInput) {
    litPtsInput.addEventListener('input', () => {
      const obj = getSelectedObject();
      if (!obj) return;
      obj.litPoints = Math.max(0, parseInt(litPtsInput.value, 10) || 0);
      syncLiveTable();
    });
  }
  if (toggleLitBtn) {
    toggleLitBtn.addEventListener('click', () => {
      const obj = getSelectedObject();
      if (!obj) return;
      obj.lit = !obj.lit;
      if (obj.lit && (!obj.litPoints || obj.litPoints <= (obj.points || 0))) {
        obj.litPoints = Math.max(100, (obj.points || 100) * 5);
      }
      audio.playRelayClick(obj.lit ? 1.25 : 0.9);
      syncLiveTable();
    });
  }
  if (toggleBgArtBtn) {
    toggleBgArtBtn.addEventListener('click', () => {
      const t = getActiveTable();
      if (!t) return;
      t.hideBgArt = !t.hideBgArt;
      audio.playRelayClick(1.1);
      syncLiveTable();
      backglass.setStatus(t.hideBgArt ? 'BACKGROUND DRAWINGS REMOVED — CLEAN DECK ACTIVE.' : 'BACKGROUND DRAWINGS RESTORED.');
    });
  }

  const saveBtn = document.getElementById('edSaveBtn');
  if (saveBtn) {
    saveBtn.addEventListener('click', () => {
      const t = getActiveTable();
      if (t) saveToServer(t.id, t.name, Boolean(t._isCustom));
    });
  }

  const saveAsBtn = document.getElementById('edSaveAsBtn');
  if (saveAsBtn && saveModal) {
    saveAsBtn.addEventListener('click', () => {
      const t = getActiveTable();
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
    const slug = 'custom-' + rawName.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '-' + Date.now().toString(36).slice(-4);
    closeSaveModal();
    saveToServer(slug, rawName.toUpperCase(), true);
  });

  document.getElementById('edResetBtn')?.addEventListener('click', resetCurrentTable);

  return {
    isActive: () => active,
    toggle,
    loadSavedTables,
    refreshInspector: updateInspectorUI,
    onPointerDown,
    onPointerMove,
    onPointerUp,
    drawOverlay
  };
}
"""


# =============================================================================
# 3. PATCH PHYSICS.JS (Honor custom hit/lit points on bumpers, slings, targets, pins)
# =============================================================================
def patch_physics_js() -> None:
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Ensure reloadGeometry live-syncs slingshots & post cooldowns
    reload_fn = r"""  // Live-sync edited geometry from the Visual Table Editor without resetting active ball
  function reloadGeometry(nextTable) {
    table = nextTable;
    const g = table.geometry;
    posts.length = 0;
    wallSegments.length = 0;
    popBumpers.length = 0;
    slingshots.length = 0;
    dropTargets.length = 0;
    rolloverLanes.length = 0;
    outlanes.length = 0;
    starTargets.length = 0;

    for (const p of (g.posts || [])) posts.push({ ...p, flash: 0, cooldown: 0 });
    for (const seg of (g.wallSegments || [])) wallSegments.push({ ...seg });
    for (const pb of (g.popBumpers || [])) popBumpers.push({ ...pb, flash: 0 });
    for (const sl of (g.slingshots || [])) slingshots.push({ ...sl, flash: 0, cooldown: 0 });
    for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });
    for (const rl of (g.rolloverLanes || [])) rolloverLanes.push({ ...rl, flash: 0, cooldown: 0 });
    for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });
    for (const st of (g.starTargets || [])) starTargets.push({ ...st, flash: 0, cooldown: 0 });
    if (g.saucer) saucer = { ...g.saucer, holdTimer: 0, cooldown: 0, flash: 0 };
    if (g.spinner) spinner = { ...g.spinner, angle: 0, spinVel: 0, accum: 0, cooldown: 0, flash: 0 };
  }"""

    if "function reloadGeometry" not in code:
        code = code.replace("  function resetBalls() {", reload_fn + "\n\n  function resetBalls() {", 1)
        code = code.replace("loadTable,", "loadTable,\n    reloadGeometry,", 1)
    else:
        code = re.sub(
            r"  // Live-sync edited geometry[\s\S]*?function reloadGeometry\(nextTable\) \{[\s\S]*?\n  \}",
            reload_fn,
            code,
            count=1,
        )

    # 2. Initialize flash/cooldown on posts in loadTable and decay them in update()
    code = code.replace(
        "for (const p of g.posts) {\n      posts.push({ ...p });",
        "for (const p of g.posts) {\n      posts.push({ ...p, flash: 0, cooldown: 0 });",
    )
    if "for (const p of posts) { p.flash" not in code:
        code = code.replace(
            "for (const dtItem of dropTargets)",
            "for (const p of posts) { p.flash = Math.max(0, (p.flash || 0) - dt * 3.5); p.cooldown = Math.max(0, (p.cooldown || 0) - dt); }\n    for (const dtItem of dropTargets)",
            1,
        )

    # 3. Award custom litPoints when lit on pop bumpers, slingshots, drop targets & posts
    code = code.replace(
        "onPinballEvent({ type: 'bumper', points: pb.points, x: pb.x, y: pb.y })",
        "onPinballEvent({ type: 'bumper', points: (pb.lit && pb.litPoints ? pb.litPoints : (pb.points ?? 100)), x: pb.x, y: pb.y })",
    )
    code = code.replace(
        "onPinballEvent({ type: 'slingshot', points: sl.points, x: px, y: py })",
        "onPinballEvent({ type: 'slingshot', points: (sl.lit && sl.litPoints ? sl.litPoints : (sl.points ?? 10)), x: px, y: py })",
    )
    code = code.replace(
        "onPinballEvent({ type: 'dropTarget', id: dtItem.id, bank: dtItem.bank, points: dtItem.points, x: dtItem.x, y: dtItem.y })",
        "onPinballEvent({ type: 'dropTarget', id: dtItem.id, bank: dtItem.bank, points: (dtItem.lit && dtItem.litPoints ? dtItem.litPoints : (dtItem.points ?? 500)), x: dtItem.x, y: dtItem.y })",
    )

    # 4. Award points on custom-valued posts/pins when hit
    if "const postPts = p.lit && p.litPoints" not in code:
        post_score_hook = """if (Math.abs(dot) > 0.9) audio.playPostThud(Math.abs(dot) / 6);
              if (!state.tilted && (!p.cooldown || p.cooldown <= 0)) {
                const postPts = p.lit && p.litPoints ? p.litPoints : (p.points || 0);
                if (postPts > 0 && onPinballEvent) {
                  p.flash = 1.0;
                  p.cooldown = 0.16;
                  onPinballEvent({ type: 'bumper', points: postPts, x: p.x, y: p.y });
                }
              }"""
        code = code.replace(
            "if (Math.abs(dot) > 0.9) audio.playPostThud(Math.abs(dot) / 6);",
            post_score_hook,
            1,
        )

    write_text(rel, code)


# =============================================================================
# 4. PATCH RENDERER.JS (Clean BG toggle + Lit Glow + Dynamic Bumper Point Labels)
# =============================================================================
def patch_renderer_js() -> None:
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Support table.hideBgArt in buildStaticCache() for a clean deck without painted shapes
    if "if (table.hideBgArt)" not in code:
        clean_bg_branch = """if (table.hideBgArt) {
      const cleanGrad = sctx.createLinearGradient(0, 0, 0, g.PF_H);
      cleanGrad.addColorStop(0, '#18141c');
      cleanGrad.addColorStop(0.55, '#261e26');
      cleanGrad.addColorStop(1, '#3b2b22');
      sctx.fillStyle = cleanGrad;
      sctx.fillRect(0, 0, g.PF_W, g.PF_H);
    } else if (customPlayfieldImg"""
        code = code.replace("if (customPlayfieldImg", clean_bg_branch, 1)

    # 2. Show actual configured points on Pop Bumpers + extra glow when pb.lit is true
    code = code.replace(
        "ctx.fillText('100', pb.x, pb.y + 0.5);",
        "ctx.fillText(String(pb.lit && pb.litPoints ? pb.litPoints : (pb.points ?? 100)), pb.x, pb.y + 0.5);",
    )
    code = code.replace(
        "ctx.fillStyle = pb.flash > 0.05 ? 'rgba(255, 240, 140, 0.62)' : 'rgba(255, 196, 84, 0.22)';",
        "ctx.fillStyle = (pb.flash > 0.05 || pb.lit) ? 'rgba(255, 236, 110, 0.68)' : 'rgba(255, 196, 84, 0.22)';",
    )

    # 3. Render warm glow on Lit Slingshots & Lit Posts
    code = code.replace(
        "if (sl.flash > 0.05) {",
        "if (sl.flash > 0.05 || sl.lit) {",
    )
    if "Draw lit glow halos on custom-lit posts" not in code:
        lit_posts_draw = """    // Draw lit glow halos on custom-lit posts
    for (const p of physics.posts) {
      if (p.lit || (p.flash && p.flash > 0.05)) {
        ctx.save();
        ctx.fillStyle = 'rgba(255, 226, 92, 0.55)';
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r + 7, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }

    // Mechanical Flippers"""
        code = code.replace("    // Mechanical Flippers", lit_posts_draw, 1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.1.1 — Table Editor Workbench Tools + loadSavedTables fix...")
    patch_index_html()
    write_text("js/ui/tableEditor.js", TABLE_EDITOR_JS)
    patch_physics_js()
    patch_renderer_js()

    print("\n✅ Updated to v3.1.1! Now run:")
    print('  ./Deploy.sh push "v3.1.1: Restore loadSavedTables in tableEditor.js"')


if __name__ == "__main__":
    main()