#!/usr/bin/env python3
"""
v3.3.4 Standalone Patcher for BingoPinball (Modular www/ version).

Makes 📏 =SIZE work 100% identically to ⊞ ALIGN:
  1. Uses the exact same hitTest(pt) as Align so you can multi-select ANY part
     (lines, pins, pop bumpers, drop targets, slingshots, stars, or text).
  2. Guarantees drawOverlay() draws bright amber highlights & numbered badges
     (1, 2, 3, 4...) on every selected item in Same-Size mode.
  3. Shows live selection count and pixel size readout in the status bar.
  4. Keeps yellow/red cap pins attached when resizing wall lines and bumps
     www/index.html to v3.3.4.

Usage:
  python3 patch_v334.py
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
    """Bump version badge and asset cache-busters to v3.3.4."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.4", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.4", html)
    write_text("index.html", html)


def patch_table_editor_js() -> None:
    """Make multi-select Same-Size work identically to Align and sync line end-posts."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Keep cap pins/posts seated on a wall line's endpoints attached when resizing lines
    if "Keep any cap pins/posts seated on this line's endpoints" not in code:
        old_wall_resize = """    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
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
      item.y2 = Math.round(my + uy * half);"""

        new_wall_resize = """    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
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
      }"""

        if old_wall_resize in code:
            code = code.replace(old_wall_resize, new_wall_resize, 1)
            print("  [OK] Updated setItemSizeMetric() to move attached line end-posts")
        else:
            print("  [INFO] setItemSizeMetric() wallLine block already customized or not found")

    # 2. Replace or insert multi-select sizeMode handler in onPointerDown() matching alignMode hitTest(pt)
    size_click_block = r"""    // Multi-Select Same-Size Mode (works identically to Align: click any 2+ items)
    if (sizeMode) {
      const hit = hitTest(pt);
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
      const summary = sizeSelection
        .map((ref, idx) => `#${idx + 1}:${Math.round(getItemSizeMetric(ref) || 0)}px`)
        .join(' ');
      backglass.setStatus(
        sizeSelection.length > 0
          ? `📏 =SIZE (${sizeSelection.length} SEL): ${summary} — CLICK MORE ITEMS OR PRESS ✓ OK!`
          : '📏 =SIZE: CLICK 2+ ITEMS ON THE TABLE, THEN PRESS ✓ OK!'
      );
      return true;
    }"""

    existing_size_re = re.compile(
        r"    (?://[^\n]*Same-Size[^\n]*\n)?    if \(sizeMode\) \{[\s\S]*?return true;\n    \}"
    )
    if existing_size_re.search(code):
        code = existing_size_re.sub(size_click_block, code, count=1)
        print("  [OK] Replaced sizeMode click handler to match alignMode hitTest(pt)")
    elif "    if (alignMode) {" in code:
        code = code.replace("    if (alignMode) {", size_click_block + "\n\n    if (alignMode) {", 1)
        print("  [OK] Hooked multi-select sizeMode into onPointerDown()")
    else:
        print("  [ERROR] Could not locate 'if (alignMode) {' in tableEditor.js!", file=sys.stderr)
        sys.exit(1)

    # 3. Guarantee drawOverlay() renders numbered amber badges (1, 2, 3, 4...) for sizeMode just like alignMode
    overlay_multi_block = r"""    // Multi-Select Alignment (lime) or Same-Size (amber) numbered badges (1, 2, 3, 4...)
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
        ctx.fillText(String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);
      });
    }"""

    overlay_align_re = re.compile(
        r"    (?://[^\n]*(?:Multi-Select|Align)[^\n]*\n)?    if \(alignMode(?: \|\| sizeMode)?\) \{[\s\S]*?\n      \}\);\n    \}"
    )
    if overlay_align_re.search(code):
        code = overlay_align_re.sub(overlay_multi_block, code, count=1)
        print("  [OK] Updated drawOverlay() to render numbered badges for both Align and Same-Size")
    else:
        print("  [WARN] Could not locate multi-select overlay block in drawOverlay()", file=sys.stderr)

    # 4. Ignore bgBottom inside alignMode clicks as well
    code = code.replace(
        "if (!hit) return true;\n      const norm = {",
        "if (!hit || hit.kind === 'bgBottom') return true;\n      const norm = {",
    )

    # 5. Hide the single-selection cyan ring while sizeMode or alignMode is active
    code = code.replace(
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind)",
        "!sizeMode && !alignMode && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
    )
    code = code.replace(
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
        "!sizeMode && !alignMode && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
    )

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.4 — Make Same-Size work identically to Align...")
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.3.4! Now run:")
    print('  ./Deploy.sh push "v3.3.4: Make Same-Size multi-select & highlights work identically to Align"')


if __name__ == "__main__":
    main()