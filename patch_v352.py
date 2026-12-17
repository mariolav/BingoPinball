#!/usr/bin/env python3
"""
v3.5.2 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.5.1 without affecting any saved SQLite tables:
  1. Replaces the upper-left rubber stopper graphic in renderer.js with the
     authentic frame-mounted 2-screw bracket and sideways vintage rubber donut
     (with compression on hit and screw-tension animation).
  2. Replaces the upper-right one-way wire gate in renderer.js with the
     authentic angled brushed-metal spring-gate housing, rivets, pivot hinge,
     internal coil spring, and hinged steel gate leaf.
  3. Softens the playfield-side gate rebound in physics.js to a gentle
     mechanical spring bounce (no hard electronic kick).
  4. Bumps version badge and cache-busting query params in index.html to v3.5.2.

Usage:
  python3 patch_v352.py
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
    """Bump version badge and asset cache-busters to v3.5.2."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.5.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.5.2", html)
    write_text("index.html", html)


def patch_physics_js() -> None:
    """Soften the one-way gate rebound to a true mechanical spring bounce."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    old_gate_re = re.compile(
        r"if \(ball\.vx > -0\.2\) \{\n"
        r"\s*ball\.vx = -Math\.max\((?:3\.4|3\.8), Math\.abs\(ball\.vx\) \* (?:0\.95|1\.05)\);\n"
        r"\s*ball\.vy = Math\.max\(ball\.vy \* 0\.82, 0\.48\);\n"
        r"\s*gateSpringAnim = 1\.0;\n"
        r"\s*audio\.playGateSpringBounce\(\);\n"
        r"\s*\}"
    )

    new_gate_block = (
        "if (ball.vx > -0.2) {\n"
        "          // Gentle mechanical coil-spring rebound (not an electronic kicker)\n"
        "          const softRebound = Math.max(1.35, Math.min(3.5, Math.abs(ball.vx) * 0.62 + 0.55));\n"
        "          ball.vx = -softRebound;\n"
        "          ball.vy = ball.vy * 0.78 + 0.32;\n"
        "          gateSpringAnim = 1.0;\n"
        "          audio.playGateSpringBounce();\n"
        "        }"
    )

    if "Gentle mechanical coil-spring rebound" in code:
        print("  [OK] physics.js already has gentle mechanical spring-gate bounce")
    elif old_gate_re.search(code):
        code = old_gate_re.sub(new_gate_block, code, count=1)
        print("  [OK] Softened one-way gate rebound to mechanical spring bounce in physics.js")
    else:
        print("  [WARN] Could not locate gate rebound block in physics.js", file=sys.stderr)

    write_text(rel, code)


SIDEWAYS_DONUT_RENDER_JS = r'''    // Authentic Bally Frame-Mounted Sideways Rubber Donut Stopper (Upper-Left Arch)
    ctx.save();
    const stopperX = 43;
    const stopperY = 148;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.2;

    ctx.translate(stopperX, stopperY);
    ctx.rotate(0.46); // Hugs upper-left arch frame; donut faces inward into playfield

    // Drop shadow beneath bracket & sideways rubber donut
    ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';
    ctx.beginPath();
    ctx.roundRect(-14, -10.5, 29 - compress, 23, 6);
    ctx.fill();

    // 1. Frame-mounted white/chrome rounded 2-screw bracket hugging the arch rail
    const brkGrad = ctx.createLinearGradient(-17, -13, -5, 13);
    brkGrad.addColorStop(0, '#f5f7f9');
    brkGrad.addColorStop(0.55, '#cfd6dc');
    brkGrad.addColorStop(1, '#8c96a0');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#363c42';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(-17, -13, 12, 26, 5);
    ctx.fill();
    ctx.stroke();

    // Two frame-mounting screws on the white/chrome flange
    for (const sy of [-7.5, 7.5]) {
      ctx.fillStyle = '#525b63';
      ctx.beginPath();
      ctx.arc(-11.5, sy, 2.1, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1e2226';
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.moveTo(-13, sy - 0.8);
      ctx.lineTo(-10, sy + 0.8);
      ctx.stroke();
    }

    // 2. Sideways cylindrical vintage rubber donut (seen edge-on protruding inward)
    const donutLen = 15.5 - compress;
    const donutH = 20.0 + compress * 0.7;
    const donutGrad = ctx.createLinearGradient(0, -donutH / 2, 0, donutH / 2);
    donutGrad.addColorStop(0, leftRubberFlash > 0.1 ? '#f5e6cf' : '#c7b59e');
    donutGrad.addColorStop(0.32, '#9c856d');
    donutGrad.addColorStop(0.72, '#695544');
    donutGrad.addColorStop(1, '#3b2d22');
    ctx.fillStyle = donutGrad;
    ctx.strokeStyle = '#2b2017';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(-5.5, -donutH / 2, donutLen, donutH, 4.5);
    ctx.fill();
    ctx.stroke();

    // Molded sidewall rib on the rubber donut
    ctx.strokeStyle = 'rgba(255, 240, 220, 0.28)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(-0.5, -donutH / 2 + 2);
    ctx.lineTo(-0.5, donutH / 2 - 2);
    ctx.stroke();

    // Front bevel face of the sideways rubber donut
    ctx.fillStyle = '#4f3e31';
    ctx.strokeStyle = '#2b2017';
    ctx.lineWidth = 1.0;
    ctx.beginPath();
    ctx.ellipse(-5.5 + donutLen - 1.5, 0, 2.8, donutH * 0.44, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Inner recessed donut hole + tension-adjustment screw tip (shifts slightly with tension)
    const screwStick = 1.0 + softness * 2.2;
    ctx.fillStyle = '#211812';
    ctx.beginPath();
    ctx.ellipse(-5.5 + donutLen - 1.2, 0, 1.4, donutH * 0.2, 0, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = '#d4dce3';
    ctx.strokeStyle = '#3c444c';
    ctx.lineWidth = 0.9;
    ctx.beginPath();
    ctx.roundRect(-5.5 + donutLen - 1.6, -2.1, screwStick, 4.2, 1.2);
    ctx.fill();
    ctx.stroke();

    ctx.restore();'''


MECHANICAL_SPRING_GATE_RENDER_JS = r'''    // Authentic Bally Upper-Right Mechanical One-Way Spring Gate (Brushed Metal Housing + Leaf)
    ctx.save();
    ctx.translate(g.LANE_X, g.GATE_PIVOT_Y);

    // 1. Hinged thin steel one-way gate leaf (opens into playfield on launch, flexes softly on bounce)
    ctx.save();
    const swingAngle = -0.24 - gateOpen * 0.62 + gateSpringAnim * 0.16;
    ctx.rotate(swingAngle);

    // Soft shadow under steel leaf
    ctx.strokeStyle = 'rgba(0, 0, 0, 0.28)';
    ctx.lineWidth = 4.2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(1.5, 1.5);
    ctx.lineTo(1.5, -52);
    ctx.stroke();

    // Brushed spring-steel gate arm
    const leafGrad = ctx.createLinearGradient(-2.2, 0, 2.2, 0);
    leafGrad.addColorStop(0, '#8d99a6');
    leafGrad.addColorStop(0.5, '#f2f6fa');
    leafGrad.addColorStop(1, '#6c7782');
    ctx.strokeStyle = leafGrad;
    ctx.lineWidth = 3.2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0, -53);
    ctx.stroke();

    // Rolled steel tip (no red plastic bead)
    ctx.fillStyle = '#dce4ec';
    ctx.strokeStyle = '#3e4750';
    ctx.lineWidth = 1.0;
    ctx.beginPath();
    ctx.arc(0, -53, 2.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
    ctx.restore();

    // 2. Angled brushed-aluminum mechanical spring-gate housing bracket mounted on the right arch frame
    ctx.save();
    ctx.rotate(0.66); // Angles diagonally across the upper-right arch frame just like the real hardware

    // Housing drop shadow
    ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';
    ctx.beginPath();
    ctx.roundRect(-7, -14, 42, 24, 3);
    ctx.fill();

    // Side mounting flange with 3 tiny frame rivets
    ctx.fillStyle = '#cfd7df';
    ctx.strokeStyle = '#3c454e';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.roundRect(4, -17, 29, 6, 1.5);
    ctx.fill();
    ctx.stroke();
    for (const rx of [9, 18.5, 28]) {
      ctx.fillStyle = '#47515c';
      ctx.beginPath();
      ctx.arc(rx, -14, 1.3, 0, Math.PI * 2);
      ctx.fill();
    }

    // Main brushed-metal rectangular spring housing
    const housingGrad = ctx.createLinearGradient(0, -12, 0, 10);
    housingGrad.addColorStop(0, '#f4f7fa');
    housingGrad.addColorStop(0.45, '#c4cdd6');
    housingGrad.addColorStop(1, '#848f9a');
    ctx.fillStyle = housingGrad;
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(5, -12, 28, 20, 2);
    ctx.fill();
    ctx.stroke();

    // Pivot collar tab extending to the hinge pin at (0, 0)
    ctx.fillStyle = '#d8e0e8';
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(-8, -9, 15, 16, 4);
    ctx.fill();
    ctx.stroke();

    // Subtle mechanical spring coil hint inside the pivot slot
    ctx.strokeStyle = '#525d68';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.arc(0, -1, 4.4, -Math.PI * 0.7, Math.PI * 0.8);
    ctx.stroke();

    // Steel hinge pivot pin
    ctx.fillStyle = '#262d34';
    ctx.beginPath();
    ctx.arc(0, -1, 2.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    ctx.restore();'''


def patch_renderer_js() -> None:
    """Replace the upper-left rubber stopper and upper-right one-way gate visuals in renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace the Upper-Left Rubber Stopper draw block
    stopper_re = re.compile(
        r"    // [^\n]*(?:Upper-Left Rubber Stopper|Sideways Rubber Donut)[\s\S]*?    ctx\.restore\(\);\n(?:    ctx\.restore\(\);\n)?"
    )
    if stopper_re.search(code):
        code = stopper_re.sub(SIDEWAYS_DONUT_RENDER_JS + "\n", code, count=1)
        print("  [OK] Replaced upper-left stopper with frame-mounted sideways rubber donut in renderer.js")
    else:
        print("  [ERROR] Could not locate upper-left rubber stopper block in renderer.js", file=sys.stderr)
        sys.exit(1)

    # 2. Replace the One-Way Spring Gate draw block
    gate_re = re.compile(
        r"    (?:// [^\n]*(?:One-Way Spring Gate|Mechanical One-Way Spring Gate)[^\n]*\n)?    ctx\.save\(\);\n    ctx\.translate\(g\.LANE_X, g\.GATE_PIVOT_Y\);[\s\S]*?    ctx\.restore\(\);"
    )
    if gate_re.search(code):
        code = gate_re.sub(MECHANICAL_SPRING_GATE_RENDER_JS, code, count=1)
        print("  [OK] Replaced upper-right wire gate with mechanical metal-bracket spring gate in renderer.js")
    else:
        print("  [ERROR] Could not locate one-way gate draw block in renderer.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.5.2 — Authentic Bally Mechanical Spring Gate & Sideways Rubber Donut...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()

    print("\n✅ Updated to v3.5.2! Now run:")
    print('  ./Deploy.sh push "v3.5.2: Authentic Bally metal spring gate & sideways rubber donut"')


if __name__ == "__main__":
    main()