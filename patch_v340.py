#!/usr/bin/env python3
"""
v3.4.0 Standalone Patcher for BingoPinball (Modular www/ version).

Fixes two bugs reported on v3.3.9:
  1. Removes the square-wave audio click from 🔍 ZOOM so zooming in/out is
     completely silent with zero speaker/amp pop.
  2. Fixes Help Card (apronCards) and ↕ SLIDE COVER dragging in tableEditor.js
     so startX/startY/origX/origY/origPts are always initialized properly,
     preventing NaN coordinates that caused Help Cards to disappear or stack.
  3. Adds automatic self-healing for any Help Cards whose x/y/w/h became NaN
     or stacked at the top, and keeps cards centered when resizing with ➖ / ➕.
  4. Bumps version badge and cache-busting query params to v3.4.0.

Usage:
  python3 patch_v340.py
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
    """Bump version badge and asset cache-busters to v3.4.0."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.4.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.4.0", html)
    write_text("index.html", html)


def patch_table_editor_js() -> None:
    """Silence zoom, fix Help Card & Cover drag init, and auto-heal NaN card coords."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Silence 🔍 ZOOM button (remove the jarring square-wave relay click on zoom)
    code, silenced = re.subn(
        r"\n\s*audio\.playRelayClick\(zoomMode === 'off' \? 0\.9 : 1\.25\);",
        "",
        code,
        count=1,
    )
    if silenced:
        print("  [OK] Silenced 🔍 ZOOM button click (no more speaker/amp pop)")
    else:
        print("  [INFO] 🔍 ZOOM click audio already removed or not found")

    # 2. Add a sanitizeApronCards() helper so any corrupted/NaN/stacked Help Cards self-heal
    if "function sanitizeApronCards" not in code:
        sanitize_fn = r"""
  function sanitizeApronCards(g) {
    if (!g || !Array.isArray(g.apronCards)) return;
    const defaults = [
      { x: 28, y: 698, w: 122, h: 58 },
      { x: 278, y: 698, w: 122, h: 58 }
    ];
    g.apronCards.forEach((card, i) => {
      const def = defaults[i] || defaults[0];
      if (!Number.isFinite(card.w) || card.w < 60 || card.w > 220) card.w = def.w;
      if (!Number.isFinite(card.h) || card.h < 36 || card.h > 130) card.h = def.h;
      if (!Number.isFinite(card.x) || card.x < 10 || card.x > 406 - card.w) card.x = def.x;
      if (!Number.isFinite(card.y) || card.y < 10 || card.y > 758 - card.h) card.y = def.y;
    });
    // If both cards got stacked on top of each other near the top edge, restore clean bottom layout
    if (g.apronCards.length >= 2) {
      const c0 = g.apronCards[0];
      const c1 = g.apronCards[1];
      if (Math.hypot(c0.x - c1.x, c0.y - c1.y) < 12 && c0.y < 80) {
        c0.x = defaults[0].x; c0.y = defaults[0].y; c0.w = defaults[0].w; c0.h = defaults[0].h;
        c1.x = defaults[1].x; c1.y = defaults[1].y; c1.w = defaults[1].w; c1.h = defaults[1].h;
      }
    }
  }
"""
        code = code.replace(
            "  function syncLiveTable() {",
            sanitize_fn + "\n  function syncLiveTable() {",
            1,
        )
        code = code.replace(
            "  function syncLiveTable() {\n    const t = resolveTable();\n    if (!t) return;",
            "  function syncLiveTable() {\n    const t = resolveTable();\n    if (!t) return;\n    sanitizeApronCards(t.geometry);",
            1,
        )
        code = code.replace(
            "targetList[idx].geometry = row.geometry;",
            "sanitizeApronCards(row.geometry);\n          targetList[idx].geometry = row.geometry;",
        )
        code = code.replace(
            "clone.geometry = row.geometry;",
            "sanitizeApronCards(row.geometry);\n          clone.geometry = row.geometry;",
        )
        print("  [OK] Added sanitizeApronCards() auto-heal helper in tableEditor.js")

    # 3. Fix drag initialization in onPointerDown() cleanly for bgBottom, helpCard, wallLine, slingBody
    drag_init_re = re.compile(
        r"    if \(hit\.kind === '(?:bgBottom|wallLine)'\) \{[\s\S]*?    \} else \{\n      dragging = \{ \.\.\.hit \};\n    \}",
        re.MULTILINE,
    )
    new_drag_init = r"""    if (hit.kind === 'bgBottom') {
      const bc = ensureBottomCover();
      dragging = { ...hit, startY: pt.y, origPts: bc.pts.map(p => ({ ...p })) };
    } else if (hit.kind === 'helpCard') {
      sanitizeApronCards(g);
      const card = g.apronCards[hit.index];
      if (card) {
        dragging = { ...hit, startX: pt.x, startY: pt.y, origX: card.x, origY: card.y };
      }
    } else if (hit.kind === 'wallLine') {
      const w = g.wallSegments[hit.index];
      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };
    } else if (hit.kind === 'slingBody') {
      const sl = g.slingshots[hit.index];
      dragging = { ...hit, lastX: pt.x, lastY: pt.y, orig: { ...sl } };
    } else {
      dragging = { ...hit };
    }"""
    if drag_init_re.search(code):
        code = drag_init_re.sub(new_drag_init, code, count=1)
        print("  [OK] Fixed drag initialization for helpCard & bgBottom in onPointerDown()")
    else:
        print("  [ERROR] Could not locate drag init block in onPointerDown() of tableEditor.js", file=sys.stderr)
        sys.exit(1)

    # 4. Harden helpCard drag math in onPointerMove() against any non-finite values
    old_help_move_re = re.compile(
        r"    \} else if \(dragging\.kind === 'helpCard'\) \{[\s\S]*?    \} else if \(dragging\.kind === 'post'\) \{",
        re.MULTILINE,
    )
    safe_help_move = r"""    } else if (dragging.kind === 'helpCard') {
      const card = (g.apronCards || [])[dragging.index];
      if (card && Number.isFinite(dragging.origX) && Number.isFinite(dragging.origY)) {
        const nextX = dragging.origX + (pt.x - dragging.startX);
        const nextY = dragging.origY + (pt.y - dragging.startY);
        if (Number.isFinite(nextX) && Number.isFinite(nextY)) {
          card.x = Math.round(Math.max(22, Math.min(406 - card.w, nextX)));
          card.y = Math.round(Math.max(40, Math.min(758 - card.h, nextY)));
        }
      }
    } else if (dragging.kind === 'post') {"""
    if old_help_move_re.search(code):
        code = old_help_move_re.sub(safe_help_move, code, count=1)
        print("  [OK] Hardened helpCard drag math in onPointerMove()")
    else:
        print("  [WARN] Could not locate helpCard branch in onPointerMove()", file=sys.stderr)

    # 5. Keep Help Card centered and clamped inside playfield when resizing with ➖ / ➕
    old_help_resize = """    } else if (selected.kind === 'helpCard') {
      item.w = Math.round(Math.max(84, Math.min(180, (item.w || 122) * factor)));
      item.h = Math.round(Math.max(46, Math.min(104, (item.h || 58) * factor)));"""
    new_help_resize = """    } else if (selected.kind === 'helpCard') {
      const oldW = item.w || 122;
      const oldH = item.h || 58;
      const cx = item.x + oldW / 2;
      const cy = item.y + oldH / 2;
      item.w = Math.round(Math.max(84, Math.min(180, oldW * factor)));
      item.h = Math.round(Math.max(46, Math.min(104, oldH * factor)));
      item.x = Math.round(Math.max(22, Math.min(406 - item.w, cx - item.w / 2)));
      item.y = Math.round(Math.max(40, Math.min(758 - item.h, cy - item.h / 2)));"""
    if old_help_resize in code:
        code = code.replace(old_help_resize, new_help_resize, 1)
        print("  [OK] Updated Help Card resize to stay centered and in-bounds")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.4.0 — Silent Zoom & Fixed Moveable/Resizable Help Cards...")
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.4.0! Now run:")
    print('  ./Deploy.sh push "v3.4.0: Silence Zoom button & fix Help Card / Cover dragging"')


if __name__ == "__main__":
    main()