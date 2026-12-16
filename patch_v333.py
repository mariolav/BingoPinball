#!/usr/bin/env python3
"""
v3.3.3 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.3.2:
  1. Hooks multi-select `sizeMode` into `onPointerDown()` in tableEditor.js so
     clicking 2+ lines (like the 4 vertical A-B-C divider lines) highlights them
     in amber (1, 2, 3, 4) and updates the selection counter (4 SEL).
  2. Automatically moves any yellow/red cap pins seated on a resized line's
     endpoints so they stay attached when making lines the exact same length.
  3. Hides the cyan single-selection ring while Same-Size or Align mode is active.
  4. Bumps the version badge and asset cache-busters in index.html to v3.3.3.

Usage:
  python3 patch_v333.py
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
    p.write_text(content, encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.3.3."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.3", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.3", html)
    write_text("index.html", html)


def patch_table_editor_js() -> None:
    """Fix multi-select Same-Size clicks and keep end-posts synced with resized lines."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Keep cap pins/posts seated on a wall line's endpoints attached when resizing
    old_wall_resize = r"""    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      const curLen = Math.hypot(item.x2 - item.x1, item.y2 - item.y1);
      if (curLen < 0.001) return;
      const mx = (item.x1 + item.x2) / 2;
      const my = (item.y1 + item.y2) / 2;
      const ux = (item.x2 - item.x1) / curLen;
      const uy = (item.y2 - item.y1) / curLen;
      const half = targetVal / 2;
      item.x1 = Math.round(mx - ux * half);
      item.y1 = Math.round(my - uy * half);
      item.x2 = Math.round(mx + ux * half);
      item.y2 = Math.round(my + uy * half);
    }"""

    new_wall_resize = r"""    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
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

      // Keep any cap pins/posts seated on this line's endpoints attached to the resized line
      for (const p of (g.posts || [])) {
        if (Math.hypot(p.x - oldX1, p.y - oldY1) <= 4.5) {
          p.x = item.x1;
          p.y = item.y1;
        } else if (Math.hypot(p.x - oldX2, p.y - oldY2) <= 4.5) {
          p.x = item.x2;
          p.y = item.y2;
        }
      }
    }"""

    if "Keep any cap pins/posts seated on this line" not in code:
        if old_wall_resize in code:
            code = code.replace(old_wall_resize, new_wall_resize, 1)
            print("  [OK] Updated setItemSizeMetric() to move attached line end-posts")
        else:
            print("  [WARN] Could not find wallLine resize block in setItemSizeMetric()", file=sys.stderr)

    # 2. Hook multi-select sizeMode into onPointerDown() directly before alignMode
    size_click_block = r"""    // Multi-Select Same-Size Mode: click 2+ lines or parts to match their length/size
    if (sizeMode) {
      let hit = null;
      // Prioritize wallSegments when clicking near a line or after selecting a line (easy 4-line selection)
      const walls = g.wallSegments || [];
      const preferLines = sizeSelection.some(s => s.kind === 'wallLine');
      const lineTol = preferLines ? 14 : 9;
      for (let i = walls.length - 1; i >= 0; i--) {
        const w = walls[i];
        if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= lineTol) {
          hit = { kind: 'wallLine', index: i };
          break;
        }
      }
      if (!hit) hit = hitTest(pt);
      if (!hit || hit.kind === 'bgBottom') return true;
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
      return true;
    }

    if (alignMode) {"""

    if "if (sizeMode) {" not in code:
        if "    if (alignMode) {" in code:
            code = code.replace("    if (alignMode) {", size_click_block, 1)
            print("  [OK] Hooked multi-select sizeMode into onPointerDown()")
        else:
            print("  [ERROR] Could not locate 'if (alignMode) {' in tableEditor.js!", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [INFO] sizeMode click handler already present in tableEditor.js")

    # 3. Ignore bgBottom inside alignMode clicks as well
    code = code.replace(
        "if (!hit) return true;\n      const norm = {",
        "if (!hit || hit.kind === 'bgBottom') return true;\n      const norm = {",
    )

    # 4. Hide the single-selection cyan ring while sizeMode or alignMode is active
    code = code.replace(
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind)",
        "!sizeMode && !alignMode && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
    )
    code = code.replace(
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
        "!sizeMode && !alignMode && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
    )
    code = code.replace("if (!alignMode && holdingTestBall)", "if (!alignMode && !sizeMode && holdingTestBall)")

    # 5. Clear single-selection when entering Same-Size mode so the old cyan ring disappears immediately
    code = code.replace(
        "sizeMode = true;\n        sizeSelection = [];",
        "sizeMode = true;\n        sizeSelection = [];\n        selected = null;",
    )

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.3 — Fix Multi-Select Same-Size & Sync Line End-Posts...")
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.3.3! Now run:")
    print('  ./Deploy.sh push "v3.3.3: Fix multi-select Same-Size & move line end-posts together"')


if __name__ == "__main__":
    main()