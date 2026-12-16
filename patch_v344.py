#!/usr/bin/env python3
"""
v3.4.4 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.4.3:
  1. Fixes live flipper refresh in physics.js reloadGeometry() so moving,
     resizing, or deleting a flipper immediately updates the rendered flipper
     (no ghost flipper left behind until save).
  2. Adds Undo (↩ UNDO button + Ctrl+Z / Cmd+Z, 40-step history) in tableEditor.js
     covering delete, add, drag, duplicate, resize, align, spacing, and themes.
  3. Protects ↺ RESET with a custom confirmation modal (#resetConfirmModal) so
     an accidental click can never delete your custom SQLite table.
  4. Adds 15-degree angle snapping (hold Shift or Ctrl) when creating a new line
     (📏 +LINE) or dragging a line endpoint, with a live angle badge on canvas.
  5. Adds Equal Horizontal Spacing (⬌ EVEN-H) and Equal Vertical Spacing
     (⬍ EVEN-V) for 3+ selected items inside the ⊞ ALIGN bar.
  6. Bumps version badge and cache-busting query params to v3.4.4.

Usage:
  python3 patch_v344.py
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


RESET_MODAL_HTML = r'''
  <!-- MODAL: CONFIRM RESET / DELETE CUSTOM TABLE -->
  <div id="resetConfirmModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-sm rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-red-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-red-500/40 pb-2.5 mb-3">
        <h2 class="font-oswald text-lg tracking-wider text-red-300">⚠️ CONFIRM RESET TABLE</h2>
        <button type="button" id="closeResetModalBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-red-200 font-bold text-sm">✕</button>
      </div>
      <p id="resetConfirmMsg" class="text-xs text-stone-200 leading-relaxed">
        Are you sure you want to reset this table? This removes its saved layout from SQLite.
      </p>
      <div class="mt-4 flex justify-end gap-2">
        <button type="button" id="cancelResetModalBtn" class="px-3.5 py-1.5 rounded-lg bg-stone-800 hover:bg-stone-700 text-stone-200 font-oswald text-xs font-bold">CANCEL</button>
        <button type="button" id="confirmResetModalBtn" class="retro-btn px-4 py-1.5 text-xs bg-gradient-to-b from-red-500 to-red-700 text-white border border-red-300">YES, RESET</button>
      </div>
    </div>
  </div>
'''


def patch_index_html() -> None:
    """Bump to v3.4.4, add ↩ UNDO, ⬌ EVEN-H / ⬍ EVEN-V, and Reset Confirm modal."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.4.4", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.4.4", html)

    # 1. Add ↩ UNDO button right before 💾 SAVE
    if 'id="edUndoBtn"' not in html:
        undo_btn = (
            '<button type="button" id="edUndoBtn" disabled title="Undo Last Edit (Ctrl+Z)" '
            'class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-200 '
            'border border-amber-400/60 disabled:opacity-35 hover:brightness-110">↩ UNDO</button>\n            '
        )
        anchor = '<button type="button" id="edSaveBtn"'
        if anchor in html:
            html = html.replace(anchor, undo_btn + anchor, 1)
            print("  [OK] Added ↩ UNDO button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate #edSaveBtn anchor in index.html", file=sys.stderr)

    # 2. Add Equal Horizontal (⬌ EVEN-H) and Equal Vertical (⬍ EVEN-V) spacing buttons to #edAlignBar
    if 'data-aligndir="distH"' not in html:
        dist_btns = (
            '\n            <button type="button" data-aligndir="distH" title="Equal Horizontal Spacing (3+ items)" '
            'class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">⬌ EVEN-H</button>'
            '\n            <button type="button" data-aligndir="distV" title="Equal Vertical Spacing (3+ items)" '
            'class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">⬍ EVEN-V</button>'
        )
        anchor = 'data-aligndir="centerY" class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">↕ CTR-Y</button>'
        if anchor in html:
            html = html.replace(anchor, anchor + dist_btns, 1)
            print("  [OK] Added ⬌ EVEN-H and ⬍ EVEN-V spacing buttons to #edAlignBar")
        else:
            print("  [WARN] Could not locate CTR-Y button in #edAlignBar", file=sys.stderr)

    # 3. Add custom Reset Confirmation Modal (never uses browser confirm())
    if 'id="resetConfirmModal"' not in html:
        if '<script type="module"' in html:
            html = html.replace('<script type="module"', RESET_MODAL_HTML.strip() + '\n\n  <script type="module"', 1)
            print("  [OK] Added #resetConfirmModal to index.html")
        else:
            print("  [WARN] Could not locate <script type='module'> anchor for #resetConfirmModal", file=sys.stderr)

    write_text("index.html", html)


def patch_physics_js() -> None:
    """Guarantee reloadGeometry() in physics.js clears & rebuilds flippers immediately."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # Find reloadGeometry(nextTable) { ... } and ensure flippers.length = 0 + rebuild is inside it
    rg_re = re.compile(r"(  function reloadGeometry\(nextTable\) \{[\s\S]*?)(\n  \})")
    m = rg_re.search(code)
    if not m:
        print("  [ERROR] Could not locate reloadGeometry(nextTable) in physics.js", file=sys.stderr)
        sys.exit(1)

    body = m.group(1)
    if "flippers.length = 0;" not in body:
        flip_sync = (
            "\n    flippers.length = 0;\n"
            "    for (const fl of (g.flippers || [])) {\n"
            "      flippers.push({ ...fl, angle: fl.restAngle, pressed: false, omega: 0 });\n"
            "    }"
        )
        new_block = body + flip_sync + m.group(2)
        code = code[:m.start()] + new_block + code[m.end():]
        print("  [OK] Injected live flipper rebuild into reloadGeometry() in physics.js")
    else:
        print("  [OK] reloadGeometry() in physics.js already rebuilds flippers")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Add Undo stack, Reset Confirm modal, 15° Shift/Ctrl line snap, and Equal H/V spacing."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add undoStack, snapKeyHeld, and preDragSnapshot state variables
    if "const undoStack = [];" not in code:
        state_anchor = "  let wallStart = null;"
        state_addon = (
            "  let wallStart = null;\n"
            "  let snapKeyHeld = false;\n"
            "  let preDragSnapshot = null;\n"
            "  let lastKeyUndoTs = 0;\n"
            "  const undoStack = [];\n"
            "  const MAX_UNDO = 40;"
        )
        if state_anchor in code:
            code = code.replace(state_anchor, state_addon, 1)
            print("  [OK] Added undoStack & snapKeyHeld state to tableEditor.js")
        else:
            print("  [ERROR] Could not locate wallStart in tableEditor.js", file=sys.stderr)
            sys.exit(1)

    # 2. Grab undoBtn & reset modal DOM refs
    if "const undoBtn = document.getElementById('edUndoBtn');" not in code:
        code = code.replace(
            "const saveModal = document.getElementById('saveTableModal');",
            "const undoBtn = document.getElementById('edUndoBtn');\n"
            "  const saveModal = document.getElementById('saveTableModal');\n"
            "  const resetModal = document.getElementById('resetConfirmModal');\n"
            "  const resetConfirmMsg = document.getElementById('resetConfirmMsg');",
            1,
        )

    # 3. Add Undo helpers & 15-degree angle snap helper right after clampPlayfield()
    if "function snapPointTo15Deg" not in code:
        helpers = r'''
  function captureTableSnapshot() {
    const t = resolveTable();
    if (!t || !t.geometry) return null;
    return JSON.stringify({
      geometry: t.geometry,
      hideBgArt: Boolean(t.hideBgArt),
      customTheme: t.customTheme || null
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
'''
        code = code.replace(
            "  function ensureBottomCover() {",
            helpers + "\n  function ensureBottomCover() {",
            1,
        )
        print("  [OK] Added Undo stack & 15° snap helpers to tableEditor.js")

    # 4. Add Equal Horizontal (distH) & Equal Vertical (distV) spacing to applyAlignment()
    if "alignDir === 'distH'" not in code:
        old_align_loop = """    for (const { ref, c } of pts) {
      if (alignDir === 'top') moveItemByDelta(ref, 0, minY - c.y);
      else if (alignDir === 'bottom') moveItemByDelta(ref, 0, maxY - c.y);
      else if (alignDir === 'left') moveItemByDelta(ref, minX - c.x, 0);
      else if (alignDir === 'right') moveItemByDelta(ref, maxX - c.x, 0);
      else if (alignDir === 'centerX') moveItemByDelta(ref, avgX - c.x, 0);
      else if (alignDir === 'centerY') moveItemByDelta(ref, 0, avgY - c.y);
    }"""

        new_align_loop = """    if (alignDir === 'distH' || alignDir === 'distV') {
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
      pushUndo();
      for (const { ref, c } of pts) {
        if (alignDir === 'top') moveItemByDelta(ref, 0, minY - c.y);
        else if (alignDir === 'bottom') moveItemByDelta(ref, 0, maxY - c.y);
        else if (alignDir === 'left') moveItemByDelta(ref, minX - c.x, 0);
        else if (alignDir === 'right') moveItemByDelta(ref, maxX - c.x, 0);
        else if (alignDir === 'centerX') moveItemByDelta(ref, avgX - c.x, 0);
        else if (alignDir === 'centerY') moveItemByDelta(ref, 0, avgY - c.y);
      }
    }"""
        if old_align_loop in code:
            code = code.replace(old_align_loop, new_align_loop, 1)
            print("  [OK] Added Equal Horizontal & Vertical Spacing (3+ items) to applyAlignment()")
        else:
            print("  [WARN] Could not locate align loop in applyAlignment()", file=sys.stderr)

    # 5. Push Undo before applySameSize, duplicateSelected, resizeSelected
    code = code.replace(
        "    for (const { ref } of entries) {\n      setItemSizeMetric(ref, target);",
        "    pushUndo();\n    for (const { ref } of entries) {\n      setItemSizeMetric(ref, target);",
        1,
    )
    code = code.replace(
        "    const copy = JSON.parse(JSON.stringify(item));\n    const offset = 22;",
        "    pushUndo();\n    const copy = JSON.parse(JSON.stringify(item));\n    const offset = 22;",
        1,
    )
    code = code.replace(
        "    if (selected.kind === 'post') {\n      item.r = Math.round(Math.max(3.5",
        "    pushUndo();\n    if (selected.kind === 'post') {\n      item.r = Math.round(Math.max(3.5",
        1,
    )

    # 6. Forward PointerEvent `e` into onPointerDown(pt, e) & onPointerMove(pt, e)
    code = code.replace("function onPointerDown(pt) {", "function onPointerDown(pt, e = null) {", 1)
    code = code.replace("function onPointerMove(pt) {", "function onPointerMove(pt, e = null) {", 1)
    code = code.replace("onDown: (pt) => onPointerDown(pt),", "onDown: (pt, e) => onPointerDown(pt, e),", 1)
    code = code.replace("onMove: (pt) => onPointerMove(pt),", "onMove: (pt, e) => onPointerMove(pt, e),", 1)

    # Update snapKeyHeld from pointer events
    code = code.replace(
        "    pointerPt = pt;\n    const g = getGeom();",
        "    pointerPt = pt;\n    if (e) snapKeyHeld = Boolean(e.shiftKey || e.ctrlKey);\n    const g = getGeom();",
        1,
    )
    code = code.replace(
        "    pointerPt = pt;\n    if (!active) return false;",
        "    pointerPt = pt;\n    if (e) snapKeyHeld = Boolean(e.shiftKey || e.ctrlKey);\n    if (!active) return false;",
        1,
    )

    # 7. Push Undo before add* and delete tools, and apply 15° snap in addWall
    for tool_name in [
        "addRedPin' || activeTool === 'addYellowPin",
        "addPop",
        "addDropTarget",
        "addStar",
        "addText",
        "addSaucer",
        "addFlipper",
        "addSling",
    ]:
        marker = f"    if (activeTool === '{tool_name}') {{"
        if marker in code and (marker + "\n      pushUndo();") not in code:
            code = code.replace(marker, marker + "\n      pushUndo();", 1)

    # Upgrade addWall to support 15° snapping when Shift or Ctrl is held + pushUndo
    old_add_wall = """    if (activeTool === 'addWall') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!wallStart) {
        wallStart = c;
        audio.playRelayClick(1.1);
        backglass.setStatus(`WALL START (${c.x}, ${c.y}) — CLICK END POINT.`);
      } else {
        if (!g.wallSegments) g.wallSegments = [];
        g.wallSegments.push({ x1: wallStart.x, y1: wallStart.y, x2: c.x, y2: c.y, label: '' });
        selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
        wallStart = null;
        audio.playRelayClick(1.35);
        syncLiveTable();
        backglass.setStatus('ADDED CHROME GUIDE LINE.');
      }
      return true;
    }"""

    new_add_wall = """    if (activeTool === 'addWall') {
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
    }"""

    if old_add_wall in code:
        code = code.replace(old_add_wall, new_add_wall, 1)
        print("  [OK] Upgraded 📏 +LINE with 15° Shift/Ctrl snapping & Undo")
    else:
        print("  [WARN] Could not locate addWall block in tableEditor.js", file=sys.stderr)

    # Push Undo before delete
    code = code.replace(
        "    if (activeTool === 'delete') {\n      if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt') return true;",
        "    if (activeTool === 'delete') {\n      if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt') return true;\n      pushUndo();",
        1,
    )

    # Save preDragSnapshot right before starting a drag, and commit to undoStack on pointerUp if changed
    code = code.replace(
        "    window.__tableEditorDraggingItem = getSelectedItem();",
        "    window.__tableEditorDraggingItem = getSelectedItem();\n    preDragSnapshot = captureTableSnapshot();",
        1,
    )
    code = code.replace(
        "    dragging = null;\n    window.__tableEditorDraggingItem = null;\n    syncLiveTable();",
        "    dragging = null;\n    window.__tableEditorDraggingItem = null;\n    if (preDragSnapshot && preDragSnapshot !== captureTableSnapshot()) {\n      pushUndo(preDragSnapshot);\n    }\n    preDragSnapshot = null;\n    syncLiveTable();",
        1,
    )

    # Also support 15° Shift/Ctrl snapping when dragging an existing wallEnd handle!
    old_wall_end_move = """    } else if (dragging.kind === 'wallEnd') {
      const w = g.wallSegments[dragging.index];
      if (dragging.end === 1) { w.x1 = c.x; w.y1 = c.y; }
      else { w.x2 = c.x; w.y2 = c.y; }"""
    new_wall_end_move = """    } else if (dragging.kind === 'wallEnd') {
      const w = g.wallSegments[dragging.index];
      const useSnap = Boolean((e && (e.shiftKey || e.ctrlKey)) || snapKeyHeld);
      if (dragging.end === 1) {
        const p1 = useSnap ? snapPointTo15Deg(w.x2, w.y2, pt.x, pt.y) : c;
        w.x1 = p1.x; w.y1 = p1.y;
      } else {
        const p2 = useSnap ? snapPointTo15Deg(w.x1, w.y1, pt.x, pt.y) : c;
        w.x2 = p2.x; w.y2 = p2.y;
      }"""
    if old_wall_end_move in code:
        code = code.replace(old_wall_end_move, new_wall_end_move, 1)
        print("  [OK] Added 15° Shift/Ctrl angle snap when dragging wall line endpoints")

    # 8. Show snapped preview line + live degree badge (e.g., "90° LOCK") in drawOverlay()
    old_wall_preview = """    if (wallStart && activeTool === 'addWall') {
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(wallStart.x, wallStart.y);
      ctx.lineTo(pointerPt.x, pointerPt.y);
      ctx.stroke();
      ctx.setLineDash([]);
    }"""
    new_wall_preview = """    if (wallStart && activeTool === 'addWall') {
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
    }"""
    if old_wall_preview in code:
        code = code.replace(old_wall_preview, new_wall_preview, 1)
        print("  [OK] Added live angle & 15°-lock preview badge for 📏 +LINE")

    # 9. Wire ↩ UNDO button, Ctrl+Z shortcut, Shift/Ctrl key tracking, and Reset Confirmation Modal
    code = code.replace(
        "  document.getElementById('edResetBtn')?.addEventListener('click', resetCurrentTable);",
        """  if (undoBtn) undoBtn.addEventListener('click', performUndo);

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
  });""",
        1,
    )

    # Track Shift / Ctrl keys globally for live 15° preview & bind Ctrl+Z / Cmd+Z for Undo
    if "if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z')" not in code:
        key_ctrl_z = """    if (e.key === 'Shift' || e.key === 'Control') {
      snapKeyHeld = true;
    }

    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z') {
      e.preventDefault();
      performUndo();
      return;
    }

    // Block Spacebar completely in Edit Mode"""
        code = code.replace("    // Block Spacebar completely in Edit Mode", key_ctrl_z, 1)

        keyup_snap = """
  window.addEventListener('keyup', (e) => {
    if (e.key === 'Shift' || e.key === 'Control') {
      snapKeyHeld = Boolean(e.shiftKey || e.ctrlKey);
    }
  });
"""
        code = code.replace("  return {\n    isActive: () => active,", keyup_snap + "\n  return {\n    isActive: () => active,", 1)

    # Coalesced Undo snapshot for Arrow / Shift+Arrow keyboard edits (within 700ms counts as 1 undo step)
    code = code.replace(
        "  function nudgeSelectedByKey(dx, dy) {\n    const g = getGeom();\n    const item = getSelectedItem();\n    if (!g || !item || !selected) return false;",
        "  function nudgeSelectedByKey(dx, dy) {\n    const g = getGeom();\n    const item = getSelectedItem();\n    if (!g || !item || !selected) return false;\n    if (Date.now() - lastKeyUndoTs > 700) { pushUndo(); }\n    lastKeyUndoTs = Date.now();",
        1,
    )
    code = code.replace(
        "  function resizeSelectedByKey(key) {\n    const g = getGeom();\n    const item = getSelectedItem();\n    if (!g || !item || !selected) return false;",
        "  function resizeSelectedByKey(key) {\n    const g = getGeom();\n    const item = getSelectedItem();\n    if (!g || !item || !selected) return false;\n    if (Date.now() - lastKeyUndoTs > 700) { pushUndo(); }\n    lastKeyUndoTs = Date.now();",
        1,
    )

    # Push Undo before theme/apron/cover toggles too
    code = code.replace(
        "      bc.enabled = bc.enabled === false ? true : false;",
        "      pushUndo();\n      bc.enabled = bc.enabled === false ? true : false;",
        1,
    )
    code = code.replace(
        "      bc.style = next;",
        "      pushUndo();\n      bc.style = next;",
        1,
    )
    code = code.replace(
        "      t.customTheme = generateProceduralTheme();",
        "      pushUndo();\n      t.customTheme = generateProceduralTheme();",
        1,
    )

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.4.4 — Undo, Reset Confirmation, Instant Flipper Refresh, 15° Line Snap & Equal Spacing...")
    patch_index_html()
    patch_physics_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.4.4! Now run:")
    print('  ./Deploy.sh push "v3.4.4: Add Undo, Reset confirm modal, instant flipper refresh, 15-deg line snap & equal H/V spacing"')


if __name__ == "__main__":
    main()