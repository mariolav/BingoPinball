#!/usr/bin/env python3
"""
v3.5.3 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.5.1 or v3.5.2 (idempotent, zero external deps):
  1. Removes the wire bouncing stick completely and mounts the brushed-metal
     Bally mechanical one-way spring gate high on the upper-right wooden arch
     rim (~1:45 position), matching the real hardware photo.
  2. Ensures the upper-left frame-mounted 2-screw bracket & sideways rubber
     donut bumper are installed cleanly.
  3. Softens the playfield-side rebound at the spring gate in physics.js to a
     gentle mechanical leaf-spring bounce.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.5.3.

Usage:
  python3 patch_v353.py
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
    """Bump version badge and asset cache-busters to v3.5.3."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.5.3", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.5.3", html)
    write_text("index.html", html)


def patch_physics_js() -> None:
    """Soften the one-way spring gate rebound to a gentle mechanical spring bounce."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    old_bounce = (
        "          ball.vx = -Math.max(3.4, Math.abs(ball.vx) * 0.95);\n"
        "          ball.vy = Math.max(ball.vy * 0.82, 0.48);"
    )
    new_bounce = (
        "          // Soft mechanical leaf-spring rebound (authentic Bally one-way gate)\n"
        "          ball.vx = -Math.max(1.8, Math.abs(ball.vx) * 0.62);\n"
        "          ball.vy = Math.max(ball.vy * 0.72, 0.35);"
    )

    if old_bounce in code:
        code = code.replace(old_bounce, new_bounce, 1)
        print("  [OK] Softened one-way gate rebound to gentle mechanical spring bounce in physics.js")
    elif "Soft mechanical leaf-spring rebound" in code:
        print("  [OK] Mechanical spring gate physics already applied in physics.js")
    else:
        print("  [INFO] Gate rebound block already customized in physics.js; skipping")

    write_text(rel, code)


SIDEWAYS_RUBBER_DONUT_RENDER_JS = r'''    // Authentic Frame-Mounted Sideways Rubber Donut Bumper with 2-Screw Arch Bracket
    ctx.save();
    const stopperX = 43;
    const stopperY = 148;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.2;

    ctx.translate(stopperX, stopperY);
    ctx.rotate(-0.62); // Mounted along the upper-left wooden arch curve

    // Drop shadow beneath bracket & sideways rubber donut
    ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
    ctx.beginPath();
    ctx.ellipse(2, 4, 15, 11, 0, 0, Math.PI * 2);
    ctx.fill();

    // Brushed steel 2-screw mounting bracket seated on the wooden arch rim
    const brkGrad = ctx.createLinearGradient(-14, -14, 14, -2);
    brkGrad.addColorStop(0, '#eef2f5');
    brkGrad.addColorStop(0.5, '#c2cbd3');
    brkGrad.addColorStop(1, '#7d8894');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#313942';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(-14, -15, 28, 12, 5);
    ctx.fill();
    ctx.stroke();

    // Two mounting screws on the upper arch flange
    for (const sx of [-7.5, 7.5]) {
      ctx.fillStyle = '#505a64';
      ctx.beginPath();
      ctx.arc(sx, -9, 2.3, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1f2429';
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.moveTo(sx - 1.7, -9);
      ctx.lineTo(sx + 1.7, -9);
      ctx.stroke();
    }

    // Sideways vintage amber-tan rubber donut cylinder (compresses on impact)
    const donutW = 11.8 + (1 - softness) * 1.4;
    const donutH = Math.max(6.2, 8.6 - compress);
    const donutY = 2.5 - compress * 0.4;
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
    ctx.arc(0, donutY, 3.3, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#2d343b';
    ctx.lineWidth = 1.2;
    const screwAngle = (1 - softness) * Math.PI * 1.5;
    ctx.save();
    ctx.translate(0, donutY);
    ctx.rotate(screwAngle);
    ctx.beginPath();
    ctx.moveTo(-2.4, 0);
    ctx.lineTo(2.4, 0);
    ctx.stroke();
    ctx.restore();

    ctx.restore();'''


MECHANICAL_SPRING_GATE_RENDER_JS = r'''    // Authentic Bally Upper-Right Arch-Mounted Mechanical One-Way Spring Gate (No Wire Stick)
    ctx.save();
    // Mounted high on the upper-right wooden arch rim (~1:45 position), matching real Bally hardware
    const gateX = 406;
    const gateY = 104;
    ctx.translate(gateX, gateY);
    ctx.rotate(-0.74); // Housing extends outward up-right onto the wood arch frame; tab faces inward

    // Subtle mechanical flex when ball exits shooter lane or bounces off gate
    const flex = gateOpen * 0.08 - gateSpringAnim * 0.12;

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
    """Install the sideways rubber donut and upper-right arch-mounted Bally spring gate."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace Upper-Left Rubber Stopper with Sideways Rubber Donut + 2-Screw Bracket
    code, ok_donut = replace_ctx_block(
        code,
        r"    // [^\n]*(?:Upper-Left Rubber Stopper|Sideways Rubber Donut)[^\n]*\n    ctx\.save\(\);",
        SIDEWAYS_RUBBER_DONUT_RENDER_JS,
    )
    if ok_donut:
        print("  [OK] Updated upper-left bumper to sideways rubber donut & bracket in renderer.js")
    else:
        print("  [ERROR] Could not locate upper-left rubber stopper block in renderer.js", file=sys.stderr)
        sys.exit(1)

    # 2. Replace One-Way Spring Gate with Upper-Right Arch-Mounted Bally Metal Gate (No Stick)
    code, ok_gate = replace_ctx_block(
        code,
        r"    (?:// [^\n]*(?:One-Way Spring Gate|Mechanical One-Way Spring Gate|Arch-Mounted)[^\n]*\n)?    ctx\.save\(\);\n    (?:ctx\.translate\(g\.LANE_X, g\.GATE_PIVOT_Y\);|// Mounted high on the upper-right|const gateX = )",
        MECHANICAL_SPRING_GATE_RENDER_JS,
    )
    if ok_gate:
        print("  [OK] Replaced gate with upper-right arch-mounted Bally metal gate (no stick) in renderer.js")
    else:
        print("  [ERROR] Could not locate one-way spring gate block in renderer.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.5.3 — Authentic Bally Arch-Mounted Spring Gate (No Stick) & Sideways Rubber Donut...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()

    print("\n✅ Updated to v3.5.3! Now run:")
    print('  ./Deploy.sh push "v3.5.3: Mount Bally spring gate on upper-right arch & remove wire stick"')


if __name__ == "__main__":
    main()