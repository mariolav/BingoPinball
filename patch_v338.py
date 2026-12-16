#!/usr/bin/env python3
"""
v3.3.8 Standalone Patcher for BingoPinball (Modular www/ version).

Makes editing the Bottom Apron Cover (and any fine playfield details) effortless:
  1. Removes the horizontal dashed line that overlapped the outhole/help cards
     and moves the compact ↕ COVER slide pill down to the very bottom edge
     (y = 744) so all 6 purple corner handles are completely unobstructed.
  2. Adds a 🔍 ZOOM toggle button in the Table Editor bar that cycles
     1X -> 1.75X BOT (Apron & Flippers) -> 1.75X MID -> 1.75X TOP -> 1X
     with automatic HiDPI rendering and exact pointer coordinate mapping.
  3. Automatically resets zoom back to 1X when closing Edit Mode.

Usage:
  python3 patch_v338.py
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
    """Bump version to v3.3.8 and add 🔍 ZOOM: 1X button to #tableEditorBar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.8", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.8", html)

    if 'id="edZoomBtn"' not in html:
        zoom_btn = (
            '            <button type="button" id="edZoomBtn" title="Zoom In while editing (cycles 1X / Bottom Apron / Mid / Top)"\n'
            '              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-sky-200 border border-sky-400/60 hover:brightness-110">\n'
            '              🔍 ZOOM: 1X\n'
            '            </button>\n'
        )
        if 'id="edToggleCoverBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edToggleCoverBtn"',
                zoom_btn + '            <button type="button" id="edToggleCoverBtn"',
                1,
            )
        elif 'id="edGenThemeBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edGenThemeBtn"',
                zoom_btn + '            <button type="button" id="edGenThemeBtn"',
                1,
            )
        else:
            print("  [WARN] Could not locate insertion anchor for #edZoomBtn in index.html", file=sys.stderr)

    write_text("index.html", html)


def patch_renderer_js() -> None:
    """Upgrade getCanvasTransform() in renderer.js to support 1.75x Editor Zoom."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    new_transform = r"""  function getCanvasTransform() {
    const g = table ? table.geometry : { PF_W: 460, PF_H: 760 };
    const totalH = g.PF_H + STATIC_TOP_PAD;
    const baseScale = Math.min(canvas.width / g.PF_W, canvas.height / totalH);
    const zMode = window.__editorZoomMode || 'off';
    if (zMode !== 'off') {
      const zoomFactor = 1.75;
      const scale = baseScale * zoomFactor;
      const focusX = 214;
      const focusY = zMode === 'bottom' ? 660 : (zMode === 'mid' ? 400 : 165);
      const offsetX = canvas.width / 2 - focusX * scale;
      const offsetY = canvas.height / 2 - focusY * scale;
      return { scale, offsetX, offsetY };
    }
    const scale = baseScale;
    const offsetX = (canvas.width - g.PF_W * scale) / 2;
    const offsetY = (canvas.height - totalH * scale) / 2 + STATIC_TOP_PAD * scale;
    return { scale, offsetX, offsetY };
  }"""

    transform_re = re.compile(r"  function getCanvasTransform\(\) \{[\s\S]*?\n  \}")
    if transform_re.search(code):
        code = transform_re.sub(new_transform, code, count=1)
        print("  [OK] Enabled 1.75x Editor Zoom in renderer.js getCanvasTransform()")
    else:
        print("  [ERROR] Could not locate getCanvasTransform() in renderer.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Move ↕ COVER pill to bottom edge (y=744) & wire up 🔍 ZOOM button."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Restrict bgBottom hit-testing strictly to the compact bottom pill at (214, 744)
    old_hit_re = re.compile(
        r"    // 11\. Background Bottom Boundary Line\n    const bgBotY = getBgBottomY\(\);\n    if \(Math\.abs\(pt\.y - bgBotY\) <= 10 && pt\.x >= 24 && pt\.x <= 404\) \{\n      return \{ kind: 'bgBottom', index: 0 \};\n    \}"
    )
    new_hit = """    // 11. Bottom Apron Cover Slide Pill (tucked cleanly at bottom edge y=744)
    const covVisible = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covVisible && Math.abs(pt.x - 214) <= 44 && Math.abs(pt.y - 744) <= 10) {
      return { kind: 'bgBottom', index: 0 };
    }"""
    if old_hit_re.search(code):
        code = old_hit_re.sub(new_hit, code, count=1)
        print("  [OK] Moved bgBottom hit-target to bottom pill (214, 744)")
    else:
        print("  [WARN] Could not locate old bgBottom hit-test in tableEditor.js", file=sys.stderr)

    # 2. Replace the old horizontal dashed line + overlapping pill with a clean bottom-edge pill
    old_draw_re = re.compile(
        r"    // Draggable Background Bottom Boundary Line[\s\S]*?    ctx\.restore\(\);"
    )
    new_draw = """    // Compact Bottom Apron Cover Slide Pill tucked at y=744 (never covers corner handles!)
    const covShown = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covShown) {
      const isBgSel = !alignMode && !sizeMode && selected && selected.kind === 'bgBottom';
      ctx.save();
      ctx.fillStyle = isBgSel ? '#38e8ff' : 'rgba(147, 51, 234, 0.9)';
      ctx.strokeStyle = '#faf5ff';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.roundRect(172, 736, 84, 15, 4);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = isBgSel ? '#0c0a09' : '#ffffff';
      ctx.font = 'bold 8px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('↕ SLIDE COVER', 214, 744);
      ctx.restore();
    }"""
    if old_draw_re.search(code):
        code = old_draw_re.sub(new_draw, code, count=1)
        print("  [OK] Moved ↕ SLIDE COVER pill to bottom edge & removed overlapping dashed line")
    else:
        print("  [WARN] Could not locate old Background Bottom Boundary draw block in tableEditor.js", file=sys.stderr)

    # 3. Wire up 🔍 ZOOM button state & click cycling (off -> bottom -> mid -> top -> off)
    if "edZoomBtn" not in code:
        code = code.replace(
            "const toggleCoverBtn = document.getElementById('edToggleCoverBtn');",
            "const zoomBtn = document.getElementById('edZoomBtn');\n  const toggleCoverBtn = document.getElementById('edToggleCoverBtn');\n  let zoomMode = 'off';\n  const ZOOM_CYCLE = ['off', 'bottom', 'mid', 'top'];\n  const ZOOM_LABELS = { off: '🔍 ZOOM: 1X', bottom: '🔍 ZOOM: BOT', mid: '🔍 ZOOM: MID', top: '🔍 ZOOM: TOP' };",
            1,
        )

        # Reset zoom to 1X when closing Edit Mode
        code = code.replace(
            "    if (!active) selected = null;",
            "    if (!active) {\n      selected = null;\n      zoomMode = 'off';\n      window.__editorZoomMode = 'off';\n      if (zoomBtn) {\n        zoomBtn.textContent = ZOOM_LABELS.off;\n        zoomBtn.className = 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-sky-200 border border-sky-400/60 hover:brightness-110';\n      }\n    }",
            1,
        )

        zoom_handler = """  if (zoomBtn) {
    zoomBtn.addEventListener('click', () => {
      const nextIdx = (ZOOM_CYCLE.indexOf(zoomMode) + 1) % ZOOM_CYCLE.length;
      zoomMode = ZOOM_CYCLE[nextIdx];
      window.__editorZoomMode = zoomMode;
      zoomBtn.textContent = ZOOM_LABELS[zoomMode];
      zoomBtn.className = zoomMode === 'off'
        ? 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-sky-200 border border-sky-400/60 hover:brightness-110'
        : 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-sky-400 text-stone-950 border border-sky-100 ring-2 ring-sky-200 hover:brightness-110';
      audio.playRelayClick(zoomMode === 'off' ? 0.9 : 1.25);
      backglass.setStatus(
        zoomMode === 'off'
          ? '🔍 ZOOM RESET TO 1X (FULL TABLE).'
          : `🔍 ZOOMED 1.75X ON ${zoomMode.toUpperCase()} PLAYFIELD — CLICK AGAIN TO CYCLE OR RESET.`
      );
    });
  }

  if (toggleCoverBtn) {"""
        code = code.replace("  if (toggleCoverBtn) {", zoom_handler, 1)
        print("  [OK] Wired up 🔍 ZOOM cycling button in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.8 — Unobstructed Apron Handles & 1.75x Editor Zoom...")
    patch_index_html()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.3.8! Now run:")
    print('  ./Deploy.sh push "v3.3.8: Move COVER pill out of the way & add 1.75x Editor Zoom"')


if __name__ == "__main__":
    main()