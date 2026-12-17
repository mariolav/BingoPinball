#!/usr/bin/env python3
"""
v3.6.7 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.5 or v3.6.6 (100% standalone, idempotent):
  1. Unblocks the shooter-lane exit: lowers the divider cutoff to y=192 (giving
     a wide 22px exit for the 18px ball), removes the round brass ball at the
     bottom of the gate connector, and curves the connector cleanly to the gate.
  2. Fixes Chrome freezing / "Page Unresponsive" during Edit Mode:
     - Stops reallocating 2x HiDPI GPU canvas buffers on every edit/drag.
     - Skips redundant backglass canvas redraws during geometry-only edits.
     - Throttles drag redraws with requestAnimationFrame.
     - Adds curved-line hit-testing (distToWall) so ALL straight and curved
       lines select cleanly and toggle 〰️ SPRING: ON / OFF reliably.
  3. Makes Bally SP-112A coiled spring-rails denser and more realistic
     (coilStep = 2.5px with NaN/length safety guards).
  4. Adds a colorful random Attract-Mode Light Show across playfield lamps,
     holes, bumpers, and stars before game start (turns off on Ball 1 launch).
  5. Bumps version badge and asset cache-busters in www/index.html to v3.6.7.

Usage:
  python3 patch_v367.py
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
    """Bump version badge and asset cache-busters to v3.6.7."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.7", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.7", html)
    write_text("index.html", html)


def patch_physics_js() -> None:
    """Lower shooter-lane divider cutoff to y=192 so the 18px ball exits with full 22px clearance."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    old_lane = """      const effLaneX = Math.max(g.LANE_X || 420, 420);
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

    new_lane = """      const effLaneX = Math.max(g.LANE_X || 420, 420);
      const effGateY = Math.max(g.GATE_PIVOT_Y || 158, 192);
      if (ball.inLane) {
        if (ball.y > effGateY && ball.x - g.BALL_R < effLaneX + 3) {
          ball.x = effLaneX + 3 + g.BALL_R;
          ball.vx = Math.abs(ball.vx) * 0.5;
        }
        if (ball.y > g.PF_H - 96 && ball.vy > 0) {
          ball.y = g.PF_H - 96;
          ball.vy = 0;
          ball.vx = 0;
        }
        if (ball.y < effGateY && ball.x < effLaneX - 2) {"""

    if old_lane in code:
        code = code.replace(old_lane, new_lane, 1)
        code = code.replace(
            "if (!ball.inLane && ball.y < g.GATE_PIVOT_Y + 8 && ball.x > gateLimitX)",
            "if (!ball.inLane && ball.y < effGateY + 8 && ball.x > gateLimitX)",
            1,
        )
        print("  [OK] Lowered shooter divider cutoff to y=192 for unobstructed ball exit in physics.js")
    elif "const effGateY = Math.max(g.GATE_PIVOT_Y || 158, 192);" in code:
        print("  [OK] Unobstructed shooter divider cutoff already active in physics.js")
    else:
        print("  [WARN] Could not locate effLaneX lane block in physics.js", file=sys.stderr)

    write_text(rel, code)


DENSE_SPRING_WALL_JS = r'''  // Draw a dense, realistic Bally SP-112A coiled steel extension spring along any straight or curved rail
  function drawCoiledSpringWall(targetCtx, seg) {
    if (!seg || !Number.isFinite(seg.x1) || !Number.isFinite(seg.y1) || !Number.isFinite(seg.x2) || !Number.isFinite(seg.y2)) return;
    const isCurved = Number.isFinite(seg.cx) && Number.isFinite(seg.cy);
    const pts = [];
    const sampleCount = 32;
    let totalLen = 0;

    for (let i = 0; i <= sampleCount; i++) {
      const t = i / sampleCount;
      let px, py;
      if (isCurved) {
        const u = 1 - t;
        px = u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2;
        py = u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2;
      } else {
        px = seg.x1 + (seg.x2 - seg.x1) * t;
        py = seg.y1 + (seg.y2 - seg.y1) * t;
      }
      if (i > 0) {
        totalLen += Math.hypot(px - pts[i - 1].x, py - pts[i - 1].y);
      }
      pts.push({ x: px, y: py, d: totalLen });
    }

    if (!Number.isFinite(totalLen) || totalLen < 6) return;

    // Dense 2.5px coil pitch (matches real tightly-wound Bally SP-112A perimeter springs)
    const coilStep = 2.5;
    const steps = Math.max(8, Math.min(320, Math.round(totalLen / coilStep)));
    const coilPts = [];
    let pIdx = 0;

    for (let i = 0; i <= steps; i++) {
      const targetD = (i / steps) * totalLen;
      while (pIdx < pts.length - 2 && pts[pIdx + 1].d < targetD) pIdx++;
      const a = pts[pIdx];
      const b = pts[pIdx + 1];
      const segD = Math.max(0.0001, b.d - a.d);
      const f = Math.max(0, Math.min(1, (targetD - a.d) / segD));
      const cx = a.x + (b.x - a.x) * f;
      const cy = a.y + (b.y - a.y) * f;
      const tx = b.x - a.x;
      const ty = b.y - a.y;
      const tLen = Math.hypot(tx, ty) || 1;
      const nx = -ty / tLen;
      const ny = tx / tLen;

      // Taper at the very ends so the coils hook neatly onto the anchor posts
      const amp = (i === 0 || i === steps) ? 0 : (i % 2 === 0 ? 3.8 : -3.8);
      coilPts.push({ x: cx + nx * amp, y: cy + ny * amp });
    }

    targetCtx.save();
    targetCtx.lineCap = 'round';
    targetCtx.lineJoin = 'round';

    // Subtle drop shadow
    targetCtx.strokeStyle = 'rgba(0, 0, 0, 0.34)';
    targetCtx.lineWidth = 3.6;
    targetCtx.beginPath();
    targetCtx.moveTo(coilPts[0].x + 1.4, coilPts[0].y + 1.8);
    for (let i = 1; i < coilPts.length; i++) targetCtx.lineTo(coilPts[i].x + 1.4, coilPts[i].y + 1.8);
    targetCtx.stroke();

    // Dark steel outer coil outline
    targetCtx.strokeStyle = '#313942';
    targetCtx.lineWidth = 2.8;
    targetCtx.beginPath();
    targetCtx.moveTo(coilPts[0].x, coilPts[0].y);
    for (let i = 1; i < coilPts.length; i++) targetCtx.lineTo(coilPts[i].x, coilPts[i].y);
    targetCtx.stroke();

    // Bright chrome wire core
    targetCtx.strokeStyle = '#e8eff5';
    targetCtx.lineWidth = 1.35;
    targetCtx.beginPath();
    targetCtx.moveTo(coilPts[0].x, coilPts[0].y);
    for (let i = 1; i < coilPts.length; i++) targetCtx.lineTo(coilPts[i].x, coilPts[i].y);
    targetCtx.stroke();

    // Compact brass end anchor rings
    for (const [ax, ay] of [[seg.x1, seg.y1], [seg.x2, seg.y2]]) {
      targetCtx.fillStyle = '#e3b859';
      targetCtx.strokeStyle = '#3b2410';
      targetCtx.lineWidth = 1.1;
      targetCtx.beginPath();
      targetCtx.arc(ax, ay, 3.2, 0, Math.PI * 2);
      targetCtx.fill();
      targetCtx.stroke();
    }
    targetCtx.restore();
  }'''


UNBLOCKED_SPRING_GATE_RENDER_JS = r'''    // Authentic Bally Upper-Right Arch-Mounted Mechanical Spring Gate (Unblocked Ball Passage)
    ctx.save();
    const gateX = 406;
    const gateY = 104;
    const flex = gateOpen * 0.12 - gateSpringAnim * 0.12;
    const wireFlexX = -gateOpen * 7.5 + gateSpringAnim * 2.5;

    // 1. Sleek flush chrome spring-guide connector from lowered divider top (y=192) to gate housing
    //    (No round brass ball blocking the channel — ball glides freely through the 22px opening!)
    const wallTopX = Math.max(g.LANE_X || 420, 420);
    const wallTopY = Math.max(g.GATE_PIVOT_Y || 158, 192);
    const gateJoinX = 397;
    const gateJoinY = 114;

    ctx.strokeStyle = 'rgba(0, 0, 0, 0.24)';
    ctx.lineWidth = 3.2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(wallTopX + 1.2, wallTopY + 1.2);
    ctx.quadraticCurveTo(wallTopX - 10 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX + 1.2, gateJoinY + 1.2);
    ctx.stroke();

    ctx.strokeStyle = '#38414a';
    ctx.lineWidth = 3.0;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(wallTopX - 11 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    ctx.strokeStyle = '#e8eef3';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(wallTopX - 11 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    // Flush slim brass end-cap on the divider wall (zero protrusion into the ball channel)
    ctx.fillStyle = '#e3b859';
    ctx.beginPath();
    ctx.roundRect(wallTopX - 2.5, wallTopY - 1.5, 5, 4, 1.5);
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


ATTRACT_MODE_LIGHTS_JS = r'''
    // Colorful Random Attract-Mode Light Show before Game Start (turns off on Ball 1 launch!)
    const isAttractMode = !state.tilted && !state.editMode && (
      (state.phase === 'BETTING' && state.ballsShot === 0) ||
      state.phase === 'EXTRA_OR_COLLECT'
    );
    if (isAttractMode) {
      const attractPalette = [
        [255, 220, 72],   // Warm Gold
        [64, 232, 255],   // Electric Cyan
        [255, 78, 196],   // Neon Magenta
        [72, 245, 132],   // Emerald
        [255, 112, 67]    // Arcade Coral
      ];
      const tick = Math.floor(nowMs / 240);
      const drawAttractGlow = (ax, ay, ar, seed) => {
        // Pseudo-random twinkling per lamp so lights dance playfully across the table
        const h = ((tick * 37 + seed * 97) ^ (seed * 17)) & 255;
        if (h % 5 > 1) return;
        const [r, gr, b] = attractPalette[(seed + Math.floor(tick / 2)) % attractPalette.length];
        const pulse = 0.55 + 0.45 * Math.sin(nowMs * 0.008 + seed);
        const grad = ctx.createRadialGradient(ax, ay, 1, ax, ay, ar);
        grad.addColorStop(0, `rgba(${r}, ${gr}, ${b}, ${(0.72 * pulse).toFixed(2)})`);
        grad.addColorStop(0.55, `rgba(${r}, ${gr}, ${b}, ${(0.28 * pulse).toFixed(2)})`);
        grad.addColorStop(1, `rgba(${r}, ${gr}, ${b}, 0)`);
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(ax, ay, ar, 0, Math.PI * 2);
        ctx.fill();
      };

      ctx.save();
      let lampIdx = 0;
      for (const h of physics.holes) {
        if (h.isReturn || h.isOuthole) continue;
        drawAttractGlow(h.x, h.y + h.r + 8.5, 16, lampIdx++);
      }
      for (const pb of (physics.popBumpers || [])) {
        drawAttractGlow(pb.x, pb.y, pb.r + 16, lampIdx++);
      }
      for (const st of (physics.starTargets || [])) {
        drawAttractGlow(st.x, st.y, st.r + 14, lampIdx++);
      }
      for (const rl of (physics.rolloverLanes || [])) {
        drawAttractGlow(rl.x, rl.y, (rl.r || 13) + 12, lampIdx++);
      }
      for (const rs of (physics.rolloverStars || [])) {
        drawAttractGlow(rs.x, rs.y, (rs.r || 16) + 12, lampIdx++);
      }
      if (physics.getSaucer && physics.getSaucer()) {
        const sc = physics.getSaucer();
        drawAttractGlow(sc.x, sc.y, (sc.r || 15) + 16, lampIdx++);
      }
      ctx.restore();
    }
'''


def patch_renderer_js() -> None:
    """Fix canvas reallocation lag, unblock gate, denser springs & attract-mode light show."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Prevent staticCanvas GPU reallocation on every edit (only assign width/height when changed!)
    old_resize = (
        "const FRAME_W = Math.max(g.PF_W, 468);\n"
        "    const effLaneX = Math.max(g.LANE_X || 420, 420);\n"
        "    staticCanvas.width = FRAME_W * STATIC_SCALE;\n"
        "    staticCanvas.height = (g.PF_H + STATIC_TOP_PAD) * STATIC_SCALE;"
    )
    new_resize = (
        "const FRAME_W = Math.max(g.PF_W, 468);\n"
        "    const effLaneX = Math.max(g.LANE_X || 420, 420);\n"
        "    const effGateY = Math.max(g.GATE_PIVOT_Y || 158, 192);\n"
        "    const targetW = FRAME_W * STATIC_SCALE;\n"
        "    const targetH = (g.PF_H + STATIC_TOP_PAD) * STATIC_SCALE;\n"
        "    if (staticCanvas.width !== targetW || staticCanvas.height !== targetH) {\n"
        "      staticCanvas.width = targetW;\n"
        "      staticCanvas.height = targetH;\n"
        "    }"
    )
    if old_resize in code:
        code = code.replace(old_resize, new_resize, 1)
        print("  [OK] Stopped redundant staticCanvas GPU buffer reallocations in renderer.js")

    # 2. Lower the static shooter divider wall to effGateY (y=192) so ball passes freely
    code = code.replace(
        "sctx.fillRect(effLaneX - 3, g.GATE_PIVOT_Y, 6, g.PF_H - g.GATE_PIVOT_Y);\n    sctx.fillStyle = '#e3b859';\n    sctx.fillRect(effLaneX - 1, g.GATE_PIVOT_Y, 2, g.PF_H - g.GATE_PIVOT_Y);",
        "sctx.fillRect(effLaneX - 3, effGateY, 6, g.PF_H - effGateY);\n    sctx.fillStyle = '#e3b859';\n    sctx.fillRect(effLaneX - 1, effGateY, 2, g.PF_H - effGateY);",
    )

    # 3. Upgrade drawCoiledSpringWall() to denser 2.5px coils with NaN/cap safety guards
    spring_fn_re = re.compile(
        r"  // Draw an authentic Bally SP-112A[\s\S]*?function drawCoiledSpringWall\(targetCtx, seg\) \{[\s\S]*?    targetCtx\.restore\(\);\n  \}"
    )
    if spring_fn_re.search(code):
        code = spring_fn_re.sub(DENSE_SPRING_WALL_JS, code, count=1)
        print("  [OK] Upgraded drawCoiledSpringWall() to denser 2.5px coils with safety caps")
    else:
        print("  [WARN] Could not locate drawCoiledSpringWall() in renderer.js", file=sys.stderr)

    # 4. Replace gate block to remove the blocking round brass ball & open the passage
    code, ok_gate = replace_ctx_block(
        code,
        r"    // Authentic Bally Upper-Right Arch-Mounted Mechanical[^\n]*\n    ctx\.save\(\);",
        UNBLOCKED_SPRING_GATE_RENDER_JS,
    )
    if ok_gate:
        print("  [OK] Removed blocking brass ball & unblocked shooter gate exit in renderer.js")
    else:
        print("  [WARN] Could not locate spring gate render block in renderer.js", file=sys.stderr)

    # 5. Inject colorful random Attract-Mode Light Show before game start
    if "Colorful Random Attract-Mode Light Show" not in code:
        anchor = "    if (window.__tableEditorOverlay) {"
        if anchor in code:
            code = code.replace(anchor, ATTRACT_MODE_LIGHTS_JS.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Added colorful random Attract-Mode Light Show before game start in renderer.js")
        else:
            print("  [WARN] Could not locate __tableEditorOverlay anchor for attract lights", file=sys.stderr)

    write_text(rel, code)


def patch_backglass_js() -> None:
    """Stop reallocating #backglassArtCanvas GPU buffer when dimensions haven't changed."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    old_bg_size = "    bgCanvas.width = w * dpr;\n    bgCanvas.height = h * dpr;"
    new_bg_size = (
        "    const tw = w * dpr;\n"
        "    const th = h * dpr;\n"
        "    if (bgCanvas.width !== tw || bgCanvas.height !== th) {\n"
        "      bgCanvas.width = tw;\n"
        "      bgCanvas.height = th;\n"
        "    }"
    )
    if old_bg_size in code:
        code = code.replace(old_bg_size, new_bg_size, 1)
        print("  [OK] Prevented redundant #backglassArtCanvas GPU reallocations in backglass.js")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Fix Chrome freeze on drag/edit & add curved-line hit-testing so ALL lines toggle spring cleanly."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add distToWall(px, py, w) helper that handles BOTH straight and curved quadratic Bezier lines
    if "function distToWall(" not in code:
        dist_wall_fn = r"""
function distToWall(px, py, w) {
  if (!w) return Infinity;
  if (typeof w.cx === 'number' && typeof w.cy === 'number') {
    let minD = Infinity;
    let ax = w.x1, ay = w.y1;
    const STEPS = 8;
    for (let i = 1; i <= STEPS; i++) {
      const t = i / STEPS;
      const u = 1 - t;
      const bx = u * u * w.x1 + 2 * u * t * w.cx + t * t * w.x2;
      const by = u * u * w.y1 + 2 * u * t * w.cy + t * t * w.y2;
      const d = distToSegment(px, py, ax, ay, bx, by);
      if (d < minD) minD = d;
      ax = bx; ay = by;
    }
    return minD;
  }
  return distToSegment(px, py, w.x1, w.y1, w.x2, w.y2);
}
"""
        code = code.replace(
            "function pointInTriangle(",
            dist_wall_fn + "\nfunction pointInTriangle(",
            1,
        )
        print("  [OK] Added curved-wall distToWall() hit-test helper in tableEditor.js")

    # 2. Use distToWall() for BOTH direct wall hits (8px) and fallback wall body hits (14px)
    code = code.replace(
        "distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 6",
        "distToWall(pt.x, pt.y, w) <= 8",
    )
    code = code.replace(
        "distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 13",
        "distToWall(pt.x, pt.y, w) <= 14",
    )
    code = code.replace(
        "distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8",
        "distToWall(pt.x, pt.y, w) <= 14",
    )

    # 3. Stop redrawing the entire backglass artwork on every geometry move/spring toggle!
    #    Only call applyThemeToBackglass when theme/table changes, and coalesce syncLiveTable with rAF during drag.
    old_sync = """  function syncLiveTable() {
    const t = resolveTable();
    if (!t) return;
    sanitizeApronCards(t.geometry, t);
    applyThemeToBackglass(t);
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    renderer.loadTable(t);
    updateInspectorUI();
  }"""
    new_sync = """  let dragSyncRaf = null;
  function syncLiveTable(includeTheme = false) {
    const t = resolveTable();
    if (!t) return;
    sanitizeApronCards(t.geometry, t);
    if (includeTheme) applyThemeToBackglass(t);
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    renderer.loadTable(t);
    updateInspectorUI();
  }

  function scheduleDragSync() {
    if (dragSyncRaf) return;
    dragSyncRaf = requestAnimationFrame(() => {
      dragSyncRaf = null;
      syncLiveTable(false);
    });
  }"""

    if old_sync in code:
        code = code.replace(old_sync, new_sync, 1)
        # Use rAF-throttled scheduleDragSync() inside onPointerMove() so high-DPI mice never freeze Chrome
        code = code.replace(
            "      w.x2 = dragging.orig.x2 + dx;\n      w.y2 = dragging.orig.y2 + dy;\n      if (typeof dragging.orig.cx === 'number' && typeof dragging.orig.cy === 'number') {\n        w.cx = dragging.orig.cx + dx;\n        w.cy = dragging.orig.cy + dy;\n      }\n    }\n\n    syncLiveTable();\n    return true;",
            "      w.x2 = dragging.orig.x2 + dx;\n      w.y2 = dragging.orig.y2 + dy;\n      if (typeof dragging.orig.cx === 'number' && typeof dragging.orig.cy === 'number') {\n        w.cx = dragging.orig.cx + dx;\n        w.cy = dragging.orig.cy + dy;\n      }\n    }\n\n    scheduleDragSync();\n    return true;",
            1,
        )
        # Keep includeTheme=true on theme/BG JSON buttons
        code = code.replace(
            "t.customTheme = generateProceduralTheme();\n      audio.playWinChime();\n      syncLiveTable();",
            "t.customTheme = generateProceduralTheme();\n      audio.playWinChime();\n      syncLiveTable(true);",
        )
        code = code.replace(
            "t.customTheme = preset.customTheme ? JSON.parse(JSON.stringify(preset.customTheme)) : null;\n      audio.playRelayClick(1.15);\n      syncLiveTable();",
            "t.customTheme = preset.customTheme ? JSON.parse(JSON.stringify(preset.customTheme)) : null;\n      audio.playRelayClick(1.15);\n      syncLiveTable(true);",
        )
        code = code.replace(
            "t.vectorBg = null;\n    t.svgBg = null;\n    syncLiveTable();",
            "t.vectorBg = null;\n    t.svgBg = null;\n    syncLiveTable(true);",
        )
        code = code.replace(
            "t.hideBgArt = false;\n        syncLiveTable();",
            "t.hideBgArt = false;\n        syncLiveTable(true);",
        )
        code = code.replace(
            "t.svgBg = snap.svgBg || null;\n      selected = null;\n      dragging = null;\n      wallStart = null;\n      syncLiveTable();",
            "t.svgBg = snap.svgBg || null;\n      selected = null;\n      dragging = null;\n      wallStart = null;\n      syncLiveTable(true);",
        )
        print("  [OK] Throttled drag sync with rAF & removed redundant backglass redraws in tableEditor.js")
    else:
        print("  [INFO] syncLiveTable() already optimized or customized in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.7 — Unblock Gate Exit, Fix Chrome Hang, Denser Springs & Attract Lights...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_backglass_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.7! Now run:")
    print('  ./Deploy.sh push "v3.6.7: Unblock gate exit, fix Chrome hang, denser springs & attract lights"')


if __name__ == "__main__":
    main()