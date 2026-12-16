#!/usr/bin/env python3
"""
v3.4.2 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.4.1:
  1. Disables all gameplay keyboard shortcuts (Space, Arrows, WASD, Z, /, Shift)
     whenever 🛠️ EDIT mode is open or an <input> field has focus.
  2. Adds millimetric keyboard editing in tableEditor.js:
     - Arrow Keys (↑ ↓ ← →): move the selected item/corner/endpoint by 1px
     - Shift + Arrow Keys: resize the selected item in fine steps
       (for Help Cards, Shift+Left/Right changes width & Shift+Up/Down changes height)
     - Escape: clear selection or cancel Align / Same-Size mode
  3. Fixes Help Card text overlap (e.g. "LIGHT A-B-C FOR 5X!" vs "5 BALLS • 999,999 MAX")
     in renderer.js by spacing and scaling typography dynamically inside card.h.
  4. Bumps version badge and cache-busting query params to v3.4.2.

Usage:
  python3 patch_v342.py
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


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.4.2."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.4.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.4.2", html)
    write_text("index.html", html)


def patch_input_js() -> None:
    """Disable gameplay keyboard shortcuts whenever Edit Mode is active or typing in an input."""
    rel = "js/engine/input.js"
    code = read_text(rel)

    guard = (
        "    const tag = document.activeElement?.tagName;\n"
        "    if (state.editMode || isTableEditorOpen() || tag === 'INPUT' || tag === 'TEXTAREA') return;\n"
    )

    if "if (state.editMode || isTableEditorOpen() || tag === 'INPUT'" not in code:
        code, kdown_cnt = re.subn(
            r"window\.addEventListener\('keydown',\s*\(e\)\s*=>\s*\{\n",
            "window.addEventListener('keydown', (e) => {\n" + guard,
            code,
            count=1,
        )
        code, kup_cnt = re.subn(
            r"window\.addEventListener\('keyup',\s*\(e\)\s*=>\s*\{\n",
            "window.addEventListener('keyup', (e) => {\n" + guard,
            code,
            count=1,
        )
        if kdown_cnt and kup_cnt:
            print("  [OK] Disabled gameplay keyboard shortcuts during Edit Mode in input.js")
        else:
            print("  [WARN] Could not patch both keydown/keyup listeners in input.js", file=sys.stderr)
    else:
        print("  [OK] input.js already guards gameplay keyboard in Edit Mode")

    write_text(rel, code)


OVERLAP_FREE_CARDS_DRAW = r'''    for (const card of physics.apronCards) {
      ctx.save();
      ctx.fillStyle = 'rgba(0, 0, 0, 0.25)';
      ctx.beginPath();
      ctx.roundRect(card.x + 2, card.y + 3, card.w, card.h, 6);
      ctx.fill();

      ctx.fillStyle = card.hover ? '#fff9e6' : '#f7eed2';
      ctx.beginPath();
      ctx.roundRect(card.x, card.y, card.w, card.h, 6);
      ctx.fill();

      ctx.lineWidth = card.hover ? 2.5 : 1.5;
      ctx.strokeStyle = card.hover ? '#f0b835' : card.accent;
      ctx.stroke();

      // Clip text neatly inside the card & scale spacing proportionally so lines never overlap
      ctx.beginPath();
      ctx.roundRect(card.x + 2, card.y + 1, card.w - 4, card.h - 2, 5);
      ctx.clip();

      const hScale = Math.max(0.68, Math.min(1.15, card.h / 74));
      const wScale = Math.max(0.72, Math.min(1.15, card.w / 122));
      const tScale = Math.min(hScale, wScale);
      const titlePx = Math.max(6.8, Math.min(10.0, 9.2 * tScale));
      const bodyPx = Math.max(5.4, Math.min(7.8, 7.2 * tScale));
      const ctaPx = Math.max(5.6, Math.min(7.8, 7.2 * tScale));

      const cx = card.x + card.w / 2;
      const titleY = card.y + titlePx * 0.72 + 2.5;
      const ctaY = card.y + card.h - ctaPx * 0.65 - 2.5;

      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = card.accent;
      ctx.font = `bold ${titlePx.toFixed(1)}px Oswald, sans-serif`;
      ctx.fillText(card.title || '', cx, titleY, card.w - 8);

      const lines = Array.isArray(card.lines) ? card.lines : [];
      if (lines.length > 0) {
        const bodyTop = titleY + titlePx * 0.6 + 2;
        const bodyBot = ctaY - ctaPx * 0.6 - 2;
        const availH = Math.max(8, bodyBot - bodyTop);
        const slotH = availH / lines.length;
        const fittedBodyPx = Math.min(bodyPx, Math.max(5.0, slotH * 0.84));
        ctx.fillStyle = '#332417';
        ctx.font = `600 ${fittedBodyPx.toFixed(1)}px Inter, sans-serif`;
        lines.forEach((line, idx) => {
          const ly = bodyTop + slotH * (idx + 0.5);
          ctx.fillText(line, cx, ly, card.w - 8);
        });
      }

      ctx.fillStyle = card.accent;
      ctx.font = `bold ${ctaPx.toFixed(1)}px Oswald, sans-serif`;
      ctx.fillText(card.cta || '', cx, ctaY, card.w - 8);
      ctx.restore();
    }'''


def patch_renderer_js() -> None:
    """Fix Help Card text overlap in renderer.js with proportional dynamic spacing."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    card_loop_re = re.compile(
        r"    for \(const card of physics\.apronCards\) \{[\s\S]*?ctx\.restore\(\);\n    \}",
        re.MULTILINE,
    )
    if card_loop_re.search(code):
        code = card_loop_re.sub(OVERLAP_FREE_CARDS_DRAW, code, count=1)
        print("  [OK] Fixed Help Card text overlap with proportional spacing in renderer.js")
    else:
        print("  [WARN] Could not locate physics.apronCards draw loop in renderer.js", file=sys.stderr)

    write_text(rel, code)


KEYBOARD_EDITOR_HANDLER = r'''
  // Precision Keyboard Controls in 🛠️ EDIT mode:
  //   - Arrow Keys: move selected item/corner/endpoint millimetrically (1px)
  //   - Shift + Arrow Keys: resize selected item in fine steps
  //   - Space: blocked from feeding/launching a ball
  //   - Escape: deselect or cancel Align / Same-Size mode
  function nudgeSelectedByKey(dx, dy) {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return false;

    if (selected.kind === 'coverPt') {
      const bc = ensureBottomCover();
      const ptObj = bc?.pts?.[selected.index];
      if (!ptObj) return false;
      ptObj.y = Math.round(Math.max(540, Math.min(752, ptObj.y + dy)));
      if (selected.index === 0) ptObj.x = 22;
      else if (selected.index === 5) ptObj.x = 406;
      else ptObj.x = Math.round(Math.max(30, Math.min(398, ptObj.x + dx)));
    } else if (selected.kind === 'bgBottom') {
      const bc = ensureBottomCover();
      if (!bc || !Array.isArray(bc.pts)) return false;
      const minY = Math.min(...bc.pts.map(p => p.y));
      const maxY = Math.max(...bc.pts.map(p => p.y));
      const cdy = Math.max(540 - minY, Math.min(754 - maxY, dy));
      bc.enabled = true;
      bc.pts = bc.pts.map(p => ({ x: p.x, y: p.y + cdy }));
    } else if (selected.kind === 'helpCard') {
      item.x = Math.round(Math.max(22, Math.min(406 - item.w, item.x + dx)));
      item.y = Math.round(Math.max(40, Math.min(758 - item.h, item.y + dy)));
    } else if (selected.kind === 'wallEnd') {
      if (selected.end === 1) {
        item.x1 = Math.round(Math.max(24, Math.min(404, item.x1 + dx)));
        item.y1 = Math.round(Math.max(26, Math.min(710, item.y1 + dy)));
      } else {
        item.x2 = Math.round(Math.max(24, Math.min(404, item.x2 + dx)));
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
      const nx = Math.round(Math.max(24, Math.min(404, oldX + dx)));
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
      item.x = Math.round(Math.max(24, Math.min(404, item.x + dx)));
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
        item.x = Math.round(Math.max(22, Math.min(406 - item.w, cx - item.w / 2)));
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
      item.size = Math.round(Math.max(8, Math.min(28, (item.size || 13) + delta)));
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

    if (['post', 'popBumper', 'dropTarget', 'rolloverStar', 'saucer', 'rollover', 'outlane'].includes(selected.kind)) {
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
'''


def patch_table_editor_js() -> None:
    """Inject millimetric Arrow-key move and Shift+Arrow resize into tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    if "function nudgeSelectedByKey" not in code:
        anchor = "  return {\n    isActive: () => active,"
        if anchor in code:
            code = code.replace(anchor, KEYBOARD_EDITOR_HANDLER.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Added precision Arrow move (1px) & Shift+Arrow resize to tableEditor.js")
        else:
            print("  [ERROR] Could not locate return block in tableEditor.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] tableEditor.js already has precision keyboard editing")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.4.2 — Precision Keyboard Editing, Disable Play Keys in Edit & Fix Help Card Overlap...")
    patch_index_html()
    patch_input_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.4.2! Now run:")
    print('  ./Deploy.sh push "v3.4.2: Disable play keys in Edit Mode, add 1px Arrow move & Shift+Arrow resize, fix Help Card text"')


if __name__ == "__main__":
    main()