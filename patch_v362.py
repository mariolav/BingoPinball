#!/usr/bin/env python3
"""
v3.6.2 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.1:
  1. Comments out (does not delete) the pulsing last-dropped ball ring in
     js/engine/renderer.js and the .last-drop card highlight in
     js/ui/backglass.js to save per-frame computation in Bingo mode.
  2. Fixes playfield artwork bleeding into the shooter corridor by ending the
     upper-arch clip path cleanly at the shooter-lane divider wall.
  3. Moves the shooter-lane divider wall closer to the right frame (LANE_X=420,
     23px corridor for the 18px ball) and makes the % pull progress bar thin
     and tucked neatly against the divider next to the plunger spring.
  4. Fixes the right-side wood frame cutoff by widening the static cache &
     canvas viewport width from 460 to 468 so both 22px side rails are full.
  5. Bumps version badge and asset cache-busters in www/index.html to v3.6.2.

Usage:
  python3 patch_v362.py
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
    """Bump version badge and asset cache-busters to v3.6.2."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.2", html)
    write_text("index.html", html)


def patch_table_configs() -> None:
    """Update LANE_X to 420 across table configs so the shooter corridor is snug."""
    tables_dir = WWW_DIR / "tables"
    if not tables_dir.is_dir():
        return
    for cfg_path in tables_dir.glob("*/config.js"):
        cfg = cfg_path.read_text(encoding="utf-8")
        updated = cfg.replace("LANE_X: 412,", "LANE_X: 420,")
        if updated != cfg:
            cfg_path.write_text(updated, encoding="utf-8", newline="\n")
            print(f"  [OK] Updated LANE_X: 420 in {cfg_path}")


def patch_backglass_js() -> None:
    """Comment out the last-drop cell highlight in backglass.js (preserves code)."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    target = "        if (!state.tilted && state.lastLitNumber === num) cell.classList.add('last-drop');"
    commented = "        // Disabled per user request to save computation (kept commented for future use)\n        // if (!state.tilted && state.lastLitNumber === num) cell.classList.add('last-drop');"

    if target in code and "// if (!state.tilted && state.lastLitNumber === num)" not in code:
        code = code.replace(target, commented, 1)
        print("  [OK] Commented out last-drop Bingo cell highlight in backglass.js")
    else:
        print("  [OK] last-drop Bingo cell highlight already commented out in backglass.js")

    write_text(rel, code)


def patch_physics_js() -> None:
    """Use snug shooter corridor (effLaneX >= 420) for ball spawn and lane collisions."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Center ball in the snug corridor (effLaneX+3 .. 446 -> center 434.5)
    old_spawn = "    ball.x = g.LANE_CENTER;"
    new_spawn = "    const effLaneX = Math.max(g.LANE_X || 420, 420);\n    ball.x = (effLaneX + 3 + 446) / 2;"
    if old_spawn in code:
        code = code.replace(old_spawn, new_spawn, 1)
        print("  [OK] Centered ball spawn in snug shooter corridor in physics.js")

    # 2. Use effLaneX inside update() for lane divider & one-way exit gate
    if "const effLaneX = Math.max(g.LANE_X || 420, 420);" not in code.split("function update(")[-1]:
        old_inlane = """      if (ball.inLane) {
        if (ball.y > g.GATE_PIVOT_Y && ball.x - g.BALL_R < g.LANE_X + 3) {
          ball.x = g.LANE_X + 3 + g.BALL_R;
          ball.vx = Math.abs(ball.vx) * 0.5;
        }
        if (ball.y > g.PF_H - 96 && ball.vy > 0) {
          ball.y = g.PF_H - 96;
          ball.vy = 0;
          ball.vx = 0;
        }
        if (ball.y < g.GATE_PIVOT_Y && ball.x < g.LANE_X - 2) {"""

        new_inlane = """      const effLaneX = Math.max(g.LANE_X || 420, 420);
      if (ball.inLane) {
        if (ball.y > g.GATE_PIVOT_Y && ball.x - g.BALL_R < effLaneX + 3) {
          ball.x = effLaneX + 3 + g.BALL_R;
          ball.vx = Math.abs(ball.vx) * 0.5;
        }
        if (ball.y > g.PF_H - 96 && ball.vy > 0) {
          ball.y = g.PF_H - 96;
          ball.vy = 0;
          ball.vx = 0;
        }
        if (ball.y < g.GATE_PIVOT_Y && ball.x < effLaneX - 2) {"""

        if old_inlane in code:
            code = code.replace(old_inlane, new_inlane, 1)
            code = code.replace(
                "const gateLimitX = g.LANE_X - 4 - g.BALL_R;",
                "const gateLimitX = effLaneX - 4 - g.BALL_R;",
                1,
            )
            print("  [OK] Updated shooter corridor wall physics to effLaneX (>=420) in physics.js")
        else:
            print("  [WARN] Could not locate ball.inLane block in physics.js", file=sys.stderr)

    write_text(rel, code)


def patch_renderer_js() -> None:
    """Fix corridor paint clip, full right wood frame (468px), snug corridor/bar, and comment out last-drop ring."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Widen staticCanvas from g.PF_W (460) to FRAME_W (468) so right wood rail (446..468) is never cut off
    if "const FRAME_W = Math.max(g.PF_W, 468);" not in code:
        code = code.replace(
            "staticCanvas.width = g.PF_W * STATIC_SCALE;",
            "const FRAME_W = Math.max(g.PF_W, 468);\n    const effLaneX = Math.max(g.LANE_X || 420, 420);\n    staticCanvas.width = FRAME_W * STATIC_SCALE;",
            1,
        )
        code = code.replace(
            "sctx.clearRect(0, -STATIC_TOP_PAD, g.PF_W, g.PF_H + STATIC_TOP_PAD);",
            "sctx.clearRect(0, -STATIC_TOP_PAD, FRAME_W, g.PF_H + STATIC_TOP_PAD);",
            1,
        )
        code = code.replace(
            "ctx.drawImage(staticCanvas, 0, -STATIC_TOP_PAD, g.PF_W, g.PF_H + STATIC_TOP_PAD);",
            "const FRAME_W = Math.max(g.PF_W, 468);\n    ctx.drawImage(staticCanvas, 0, -STATIC_TOP_PAD, FRAME_W, g.PF_H + STATIC_TOP_PAD);",
            1,
        )
        print("  [OK] Widened staticCanvas to 468px so right wood frame is never cut off")

    # 2. Update getCanvasTransform() to use FRAME_W = 468 so full right rail fits cleanly on screen
    code = code.replace(
        "const baseScale = Math.min(canvas.width / g.PF_W, canvas.height / totalH);",
        "const frameW = Math.max(g.PF_W || 460, 468);\n    const baseScale = Math.min(canvas.width / frameW, canvas.height / totalH);",
    )
    code = code.replace(
        "const offsetX = (canvas.width - g.PF_W * scale) / 2;",
        "const offsetX = (canvas.width - frameW * scale) / 2;",
    )
    code = code.replace(
        "const focusX = 230;",
        "const focusX = 234;",
    )
    code = code.replace(
        "const rightExtra = (canvas.width - (offsetX + g.PF_W * scale)) / scale;",
        "const rightExtra = (canvas.width - (offsetX + Math.max(g.PF_W, 468) * scale)) / scale;",
    )

    # 3. Stop playfield artwork clip cleanly at the shooter divider wall (zero paint bleeding into corridor!)
    old_clip = """    sctx.beginPath();
    sctx.moveTo(24, g.PF_H);
    sctx.lineTo(24, 212);
    sctx.arc(234, 212, 212, Math.PI, 0, false);
    sctx.lineTo(404, 212);
    sctx.lineTo(404, g.PF_H);
    sctx.closePath();
    sctx.clip();"""

    new_clip = """    sctx.beginPath();
    // Stop top-arch paint clip strictly at the shooter divider wall so zero artwork leaks into the corridor
    const clipRightX = effLaneX;
    const archStopAngle = -Math.acos(Math.min(1, (clipRightX - 234) / 212));
    sctx.moveTo(24, g.PF_H);
    sctx.lineTo(24, 212);
    sctx.arc(234, 212, 212, Math.PI, archStopAngle, false);
    sctx.lineTo(clipRightX, g.PF_H);
    sctx.closePath();
    sctx.clip();"""

    if old_clip in code:
        code = code.replace(old_clip, new_clip, 1)
        print("  [OK] Clipped playfield painting strictly to the left of the shooter corridor wall")
    else:
        print("  [WARN] Could not locate playfield clip block in renderer.js", file=sys.stderr)

    # 4. Draw shooter lane divider wall at effLaneX (both in static cache & bottom extension)
    code = code.replace(
        "sctx.fillRect(g.LANE_X - 3, g.GATE_PIVOT_Y, 6, g.PF_H - g.GATE_PIVOT_Y);\n    sctx.fillStyle = '#e3b859';\n    sctx.fillRect(g.LANE_X - 1, g.GATE_PIVOT_Y, 2, g.PF_H - g.GATE_PIVOT_Y);",
        "sctx.fillRect(effLaneX - 3, g.GATE_PIVOT_Y, 6, g.PF_H - g.GATE_PIVOT_Y);\n    sctx.fillStyle = '#e3b859';\n    sctx.fillRect(effLaneX - 1, g.GATE_PIVOT_Y, 2, g.PF_H - g.GATE_PIVOT_Y);",
    )
    code = code.replace(
        "ctx.fillRect(g.LANE_X - 3, g.PF_H - 2, 6, fullBot - g.PF_H + 4);\n      ctx.fillStyle = '#e3b859';\n      ctx.fillRect(g.LANE_X - 1, g.PF_H - 2, 2, fullBot - g.PF_H + 4);",
        "const extLaneX = Math.max(g.LANE_X || 420, 420);\n      ctx.fillRect(extLaneX - 3, g.PF_H - 2, 6, fullBot - g.PF_H + 4);\n      ctx.fillStyle = '#e3b859';\n      ctx.fillRect(extLaneX - 1, g.PF_H - 2, 2, fullBot - g.PF_H + 4);",
    )
    # Connect spring-gate chrome guide rod to effLaneX
    code = code.replace(
        "const wallTopX = g.LANE_X;",
        "const wallTopX = Math.max(g.LANE_X || 420, 420);",
    )
    code = code.replace(
        "ctx.quadraticCurveTo(408 + wireFlexX,",
        "ctx.quadraticCurveTo(wallTopX - 4 + wireFlexX,",
    )
    code = code.replace(
        "ctx.quadraticCurveTo(407 + wireFlexX,",
        "ctx.quadraticCurveTo(wallTopX - 5 + wireFlexX,",
    )

    # 5. Comment out (preserve!) the pulsing red/white last-dropped ball ring in Bingo mode
    old_last_ring = """    for (const sb of physics.settledBalls) {
      if (!state.tilted && state.lastLitNumber === sb.num) {
        const pulse = 0.5 + 0.5 * Math.sin(nowMs * 0.008);
        ctx.save();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 3.5 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.strokeStyle = '#ff251a';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 6 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
      drawSteelBall(sb.x, sb.y, g.BALL_R * 0.92);
    }"""

    new_last_ring = """    for (const sb of physics.settledBalls) {
      // Disabled per user request to save per-frame computation (kept commented for future use)
      /*
      if (!state.tilted && state.lastLitNumber === sb.num) {
        const pulse = 0.5 + 0.5 * Math.sin(nowMs * 0.008);
        ctx.save();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 3.5 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.strokeStyle = '#ff251a';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 6 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
      */
      drawSteelBall(sb.x, sb.y, g.BALL_R * 0.92);
    }"""

    if old_last_ring in code:
        code = code.replace(old_last_ring, new_last_ring, 1)
        print("  [OK] Commented out pulsing last-dropped ball ring in renderer.js")
    else:
        print("  [INFO] Last-dropped ball ring already commented out or customized")

    # 6. Slim plunger housing/spring & tuck thin % progress bar cleanly against the spring/divider
    old_plunger_re = re.compile(
        r"    const rodTopY = g\.PF_H - 84 \+ plungerPull \* 46;[\s\S]*?ctx\.fillText\(`\$\{pct\}%`, g\.LANE_X - 19, rodTopY - 3\);\n    \}\n    ctx\.restore\(\);"
    )
    new_plunger = r"""    const effLaneX = Math.max(g.LANE_X || 420, 420);
    const laneCenter = (effLaneX + 3 + 446) / 2;
    const rodTopY = g.PF_H - 84 + plungerPull * 46;
    ctx.save();
    const gaugeTop = g.PF_H - 84;
    const gaugeBot = g.PF_H - 38;
    // Compact calibration ticks tucked right against the divider wall
    for (let i = 0; i <= 10; i++) {
      const ty = gaugeTop + (i / 10) * (gaugeBot - gaugeTop);
      const isMajor = i % 2 === 0;
      ctx.strokeStyle = isMajor ? 'rgba(255, 224, 130, 0.85)' : 'rgba(255, 224, 130, 0.4)';
      ctx.lineWidth = isMajor ? 1.2 : 0.8;
      ctx.beginPath();
      ctx.moveTo(effLaneX + 3, ty);
      ctx.lineTo(effLaneX + (isMajor ? 6.5 : 5.0), ty);
      ctx.stroke();
    }

    // Thin % pull progress bar hugging the divider wall right beside the spring
    if (plungerPull > 0.01) {
      const fillH = plungerPull * (gaugeBot - gaugeTop);
      const barGrad = ctx.createLinearGradient(0, gaugeTop, 0, gaugeBot);
      barGrad.addColorStop(0, '#42e87a');
      barGrad.addColorStop(0.55, '#ffcf54');
      barGrad.addColorStop(1, '#ff3b2f');
      ctx.fillStyle = barGrad;
      ctx.fillRect(effLaneX + 3.2, gaugeTop, 2.2, fillH);
    }

    // Coiled compression spring fitted cleanly inside the snug corridor
    ctx.strokeStyle = '#9aa6b2';
    ctx.lineWidth = 1.5;
    const springTop = rodTopY + 10;
    const springBot = g.PF_H - 42;
    const coils = 7;
    if (springBot > springTop + 4) {
      ctx.beginPath();
      for (let i = 0; i <= coils; i++) {
        const sy = springTop + (i / coils) * (springBot - springTop);
        const sx = laneCenter + (i % 2 === 0 ? -4.2 : 4.2);
        if (i === 0) ctx.moveTo(laneCenter, sy);
        else ctx.lineTo(sx, sy);
      }
      ctx.stroke();
    }

    ctx.fillStyle = '#d4dce3';
    ctx.fillRect(laneCenter - 2.5, rodTopY + 8, 5, g.PF_H - rodTopY);
    ctx.fillStyle = '#242220';
    ctx.beginPath();
    ctx.roundRect(laneCenter - 6, rodTopY, 12, 10, 3);
    ctx.fill();
    ctx.fillStyle = '#4a240e';
    ctx.beginPath();
    ctx.roundRect(laneCenter - 10, g.PF_H - 42, 20, 44, 4);
    ctx.fill();
    ctx.strokeStyle = '#e3b859';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    if (plungerPull > 0.01) {
      const pct = Math.round(plungerPull * 100);
      ctx.fillStyle = 'rgba(18, 12, 6, 0.9)';
      ctx.strokeStyle = '#ffcf54';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(effLaneX - 36, rodTopY - 12, 33, 18, 4);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = '#fff0b3';
      ctx.font = 'bold 10px Share Tech Mono, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${pct}%`, effLaneX - 19.5, rodTopY - 3);
    }
    ctx.restore();"""

    if old_plunger_re.search(code):
        code = old_plunger_re.sub(new_plunger, code, count=1)
        print("  [OK] Slimmed plunger & tucked thin % progress bar cleanly against divider/spring")
    else:
        print("  [WARN] Could not locate plunger draw block in renderer.js", file=sys.stderr)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.2 — Clean Corridor Clip, Snug Shooter Lane, Full Right Frame & Comment Out Last-Drop...")
    patch_index_html()
    patch_table_configs()
    patch_backglass_js()
    patch_physics_js()
    patch_renderer_js()

    print("\n✅ Updated to v3.6.2! Now run:")
    print('  ./Deploy.sh push "v3.6.2: Clean corridor paint clip, snug shooter lane, full right frame & comment out last-drop"')


if __name__ == "__main__":
    main()