#!/usr/bin/env python3
"""
v3.5.4 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.5.3 (idempotent, zero external deps):
  1. Rotates & seats the upper-left 2-screw rubber donut bracket flush against
     the wooden arch frame curve so it looks properly screwed into the cabinet.
  2. Connects the upper-right Bally metal spring gate down to the top of the
     shooter-lane corridor wall with a built-in chrome guide rail & brass cap
     automatically on every table (Bingo & Pinball).
  3. Lowers Editor Zoom from 1.75x to 1.30x and centers focusX/focusY so the
     full playfield width (left stopper to right gate) stays visible without
     cropping or needing horizontal scroll.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.5.4.

Usage:
  python3 patch_v354.py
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


def replace_ctx_block(code: str, start_pattern: str, replacement: str) -> tuple[str, bool]:
    """Replace a balanced ctx.save() ... ctx.restore() block starting at start_pattern."""
    m = re.search(start_pattern, code)
    if not m:
        return code, False
    start_idx = m.start()
    save_idx = code.find("ctx.save();", start_idx)
    if save_idx == -1:
        return code, False

    pos = save_idx + len("ctx.save();")
    depth = 1
    token_re = re.compile(r"ctx\.(save|restore)\(\);")
    while depth > 0:
        tm = token_re.search(code, pos)
        if not tm:
            return code, False
        depth += 1 if tm.group(1) == "save" else -1
        pos = tm.end()

    return code[:start_idx] + replacement + code[pos:], True


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.5.4."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.5.4", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.5.4", html)
    write_text("index.html", html)


FLUSH_RUBBER_DONUT_RENDER_JS = r'''    // Authentic Frame-Mounted Sideways Rubber Donut Bumper Screwed Flush Into Wood Arch
    ctx.save();
    const stopperX = 37;
    const stopperY = 146;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.2;

    // Exact tangent angle of the top arch (center 234, 212) so the 2-screw bracket sits flush on the wood rim
    const outwardAngle = Math.atan2(stopperY - 212, stopperX - 234);
    ctx.translate(stopperX, stopperY);
    ctx.rotate(outwardAngle + Math.PI / 2);

    // Drop shadow beneath bracket & sideways rubber donut
    ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
    ctx.beginPath();
    ctx.ellipse(1.5, 4, 14.5, 10.5, 0, 0, Math.PI * 2);
    ctx.fill();

    // Brushed steel 2-screw mounting bracket seated flush on the brown wooden arch frame
    const brkGrad = ctx.createLinearGradient(-13, -14, 13, -2);
    brkGrad.addColorStop(0, '#eef2f5');
    brkGrad.addColorStop(0.5, '#c2cbd3');
    brkGrad.addColorStop(1, '#7d8894');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#313942';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(-13.5, -14.5, 27, 11.5, 4.5);
    ctx.fill();
    ctx.stroke();

    // Two mounting screws anchored directly into the wooden arch frame
    for (const sx of [-7.2, 7.2]) {
      ctx.fillStyle = '#505a64';
      ctx.beginPath();
      ctx.arc(sx, -8.8, 2.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1f2429';
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.moveTo(sx - 1.6, -8.8);
      ctx.lineTo(sx + 1.6, -8.8);
      ctx.stroke();
    }

    // Sideways vintage amber-tan rubber donut cylinder projecting inward (compresses on impact)
    const donutW = 11.4 + (1 - softness) * 1.3;
    const donutH = Math.max(6.0, 8.2 - compress);
    const donutY = 2.6 - compress * 0.4;
    const donutGrad = ctx.createLinearGradient(-donutW, donutY - donutH, donutW, donutY + donutH);
    donutGrad.addColorStop(0, leftRubberFlash > 0.1 ? '#fff2c2' : '#d6b48a');
    donutGrad.addColorStop(0.45, '#a88154');
    donutGrad.addColorStop(1, '#5e4225');
    ctx.fillStyle = donutGrad;
    ctx.strokeStyle = '#382513';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.ellipse(0, donutY, donutW, donutH, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Inner bevel & recessed tension adjustment screw face
    ctx.strokeStyle = 'rgba(255, 238, 200, 0.45)';
    ctx.lineWidth = 1.0;
    ctx.beginPath();
    ctx.ellipse(0, donutY, donutW * 0.72, donutH * 0.65, 0, 0, Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = '#c8d1d9';
    ctx.beginPath();
    ctx.arc(0, donutY, 3.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#2d343b';
    ctx.lineWidth = 1.2;
    const screwAngle = (1 - softness) * Math.PI * 1.5;
    ctx.save();
    ctx.translate(0, donutY);
    ctx.rotate(screwAngle);
    ctx.beginPath();
    ctx.moveTo(-2.3, 0);
    ctx.lineTo(2.3, 0);
    ctx.stroke();
    ctx.restore();

    ctx.restore();'''


CONNECTED_SPRING_GATE_RENDER_JS = r'''    // Authentic Bally Upper-Right Arch-Mounted Mechanical Spring Gate + Corridor Wall Connector
    ctx.save();
    const gateX = 406;
    const gateY = 104;
    const flex = gateOpen * 0.08 - gateSpringAnim * 0.12;
    const wireFlexX = -gateOpen * 4.5 + gateSpringAnim * 2.5;

    // 1. Built-in chrome spring-guide connector joining the shooter corridor wall up to the gate housing
    const wallTopX = g.LANE_X;
    const wallTopY = g.GATE_PIVOT_Y;
    const gateJoinX = 397;
    const gateJoinY = 114;

    // Soft shadow under connecting guide rod
    ctx.strokeStyle = 'rgba(0, 0, 0, 0.28)';
    ctx.lineWidth = 4.6;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(wallTopX + 1.5, wallTopY + 1.5);
    ctx.quadraticCurveTo(408 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX + 1.5, gateJoinY + 1.5);
    ctx.stroke();

    // Brushed steel guide rail connecting corridor wall to gate
    ctx.strokeStyle = '#38414a';
    ctx.lineWidth = 4.4;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(407 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    ctx.strokeStyle = '#e8eef3';
    ctx.lineWidth = 2.4;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(407 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    // Brass mounting collar / bumper post seated cleanly on top of the shooter corridor wall
    ctx.fillStyle = '#e3b859';
    ctx.strokeStyle = '#3b2410';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.arc(wallTopX, wallTopY, 4.8, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#fff5cc';
    ctx.beginPath();
    ctx.arc(wallTopX - 1.2, wallTopY - 1.2, 1.5, 0, Math.PI * 2);
    ctx.fill();

    // 2. Arch-mounted brushed-metal Bally spring gate housing (~1:45 position)
    ctx.translate(gateX, gateY);
    ctx.rotate(-0.74);

    // Housing drop shadow on wood arch & playfield rim
    ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';
    ctx.beginPath();
    ctx.roundRect(-14, -13, 52, 27, 4);
    ctx.fill();

    // Dark spring-loaded inner bumper/gate block peeking out on upper-left side
    ctx.save();
    ctx.rotate(flex);
    ctx.fillStyle = '#1f2428';
    ctx.strokeStyle = '#0d1012';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.roundRect(-10, -15, 16, 8, 2);
    ctx.fill();
    ctx.stroke();

    // Inner rounded steel pivot tab protruding slightly into the arch opening
    const tabGrad = ctx.createLinearGradient(-15, -10, 4, 12);
    tabGrad.addColorStop(0, '#cfd6dc');
    tabGrad.addColorStop(0.55, '#9ea8b2');
    tabGrad.addColorStop(1, '#6f7982');
    ctx.fillStyle = tabGrad;
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(-15, -10, 19, 21, 5);
    ctx.fill();
    ctx.stroke();

    // Center pivot pin on the inner rounded plate
    ctx.fillStyle = '#242a30';
    ctx.beginPath();
    ctx.arc(-5.5, 0.5, 2.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // Upper mounting flange with 3 tiny frame rivets resting on the wood arch
    ctx.fillStyle = '#c5cdd4';
    ctx.strokeStyle = '#3c454e';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.roundRect(6, -16.5, 30, 5.5, 1.5);
    ctx.fill();
    ctx.stroke();
    for (const rx of [11.5, 21, 30.5]) {
      ctx.fillStyle = '#47515c';
      ctx.beginPath();
      ctx.arc(rx, -13.8, 1.3, 0, Math.PI * 2);
      ctx.fill();
    }

    // Main brushed-metal rectangular spring housing resting on the wooden arch frame
    const housingGrad = ctx.createLinearGradient(0, -12, 0, 12);
    housingGrad.addColorStop(0, '#eef2f5');
    housingGrad.addColorStop(0.48, '#c2cbd3');
    housingGrad.addColorStop(1, '#85909b');
    ctx.fillStyle = housingGrad;
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(5, -11.5, 31, 22, 2.5);
    ctx.fill();
    ctx.stroke();

    // Crisp seam line between housing and pivot collar
    ctx.strokeStyle = 'rgba(30, 36, 42, 0.55)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(5, -11);
    ctx.lineTo(5, 10);
    ctx.stroke();

    ctx.restore();'''


def patch_renderer_js() -> None:
    """Fix arch donut angle, connect spring gate to corridor wall, and lower zoom to 1.30x."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Lower Editor Zoom from 1.75x to 1.30x and center horizontally so full width stays visible
    new_transform = r"""  function getCanvasTransform() {
    const g = table ? table.geometry : { PF_W: 460, PF_H: 760 };
    const totalH = g.PF_H + STATIC_TOP_PAD;
    const baseScale = Math.min(canvas.width / g.PF_W, canvas.height / totalH);
    const zMode = window.__editorZoomMode || 'off';
    if (zMode !== 'off') {
      const zoomFactor = 1.30;
      const scale = baseScale * zoomFactor;
      const focusX = 230;
      const focusY = zMode === 'bottom' ? 620 : (zMode === 'mid' ? 380 : 195);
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
        print("  [OK] Lowered Editor Zoom to 1.30x with centered full-width framing in renderer.js")
    else:
        print("  [WARN] Could not locate getCanvasTransform() in renderer.js", file=sys.stderr)

    # 2. Screw upper-left rubber donut bracket flush against the wooden arch curve
    code, ok_donut = replace_ctx_block(
        code,
        r"    // [^\n]*(?:Upper-Left Rubber Stopper|Sideways Rubber Donut)[^\n]*\n    ctx\.save\(\);",
        FLUSH_RUBBER_DONUT_RENDER_JS,
    )
    if ok_donut:
        print("  [OK] Aligned upper-left rubber donut bracket flush onto wooden arch frame")
    else:
        print("  [ERROR] Could not locate upper-left rubber donut block in renderer.js", file=sys.stderr)
        sys.exit(1)

    # 3. Add chrome spring-guide connector from corridor wall to arch-mounted Bally gate
    code, ok_gate = replace_ctx_block(
        code,
        r"    (?:// [^\n]*(?:One-Way Spring Gate|Mechanical One-Way Spring Gate|Arch-Mounted)[^\n]*\n)?    ctx\.save\(\);\n    (?:ctx\.translate\(g\.LANE_X, g\.GATE_PIVOT_Y\);|// Mounted high on the upper-right|const gateX = )",
        CONNECTED_SPRING_GATE_RENDER_JS,
    )
    if ok_gate:
        print("  [OK] Connected Bally spring gate to shooter corridor wall on all tables in renderer.js")
    else:
        print("  [ERROR] Could not locate spring gate block in renderer.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Update zoom status banner text from 1.75X to 1.3X."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)
    if "1.75X" in code:
        code = code.replace("1.75X", "1.3X")
        write_text(rel, code)
        print("  [OK] Updated zoom readout text to 1.3X in tableEditor.js")


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.5.4 — Flush Arch Rubber Donut, Gate-to-Corridor Connector & 1.30x Zoom...")
    patch_index_html()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.5.4! Now run:")
    print('  ./Deploy.sh push "v3.5.4: Flush arch rubber donut, gate-to-corridor connector & 1.3x editor zoom"')


if __name__ == "__main__":
    main()