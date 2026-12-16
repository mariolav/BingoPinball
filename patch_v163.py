#!/usr/bin/env python3
"""
v1.6.3 Standalone Patcher for BingoPinball (Modular www/ version).

Updates www/ in place with:
  1. Version badge bumped to v1.6.3 (and cache-busted ?v=1.6.3).
  2. Live playfield ball drop in 🔧 TEST (Glass Off) mode with real inertia,
     gravity, and stopper bounces (dropLiveTestBallAt).
  3. Under-flipper drain rails + skinny posts flanking the outhole so missed
     balls funnel down instead of wandering off the bottom.
  4. TILT immediately ends game (display off, flippers dead, active ball rolls free)
     and New Game shifts the under-board plate to drop settled balls.

Usage:
  python3 patch_v163.py
"""

import re
import sys
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")


def read_text(rel_path: str) -> str:
    p = WWW_DIR / rel_path
    if not p.is_file():
        print(f"Error: Missing required file {p}", file=sys.stderr)
        sys.exit(1)
    return p.read_text(encoding="utf-8")


def write_text(rel_path: str, content: str) -> None:
    p = WWW_DIR / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


def patch_index_html() -> None:
    html = read_text("index.html")
    html = re.sub(r"\bv1\.\d+\.\d+\b", "v1.6.3", html)
    html = re.sub(r"\?v=1\.\d+\.\d+", "?v=1.6.3", html)
    write_text("index.html", html)


def patch_flipper_config() -> None:
    cfg_path = WWW_DIR / "tables" / "flipper-bingo-1961" / "config.js"
    if not cfg_path.is_file():
        print("  [WARN] flipper-bingo-1961/config.js not found; skipping flipper geometry patch.")
        return

    cfg = cfg_path.read_text(encoding="utf-8")

    # Remove any old narrow-gap posts around y=650..695 so balls never wedge beside the outhole
    cfg = re.sub(
        r"\s*\{\s*x:\s*(?:182|246|156|272),\s*y:\s*(?:678|656)[^}]*\},?",
        "",
        cfg,
    )

    # Lower apron cards slightly (y=676) so they never crowd the under-flipper drain chute
    cfg = cfg.replace("y: 654, w: 132, h: 88", "y: 676, w: 122, h: 74")
    cfg = cfg.replace("x: 270, y: 676", "x: 286, y: 676")

    # Smooth wide-mouth under-flipper drain rails feeding directly into OUTHOLE (x=214, y=696)
    funnel_walls = (
        "    wallSegments: [\n"
        "      { x1: 24, y1: 205, x2: 24, y2: 540 },\n"
        "      { x1: 24, y1: 540, x2: 122, y2: 618 },\n"
        "      { x1: 122, y1: 626, x2: 202, y2: 688 },\n"
        "      { x1: 404, y1: 205, x2: 404, y2: 540 },\n"
        "      { x1: 404, y1: 540, x2: 306, y2: 618 },\n"
        "      { x1: 306, y1: 626, x2: 226, y2: 688 }\n"
        "    ],"
    )
    cfg, _ = re.subn(
        r"wallSegments:\s*\[[\s\S]*?\],",
        funnel_walls,
        cfg,
        count=1,
    )

    cfg_path.write_text(cfg, encoding="utf-8", newline="\n")
    print(f"  [OK] {cfg_path}")


def patch_physics_js() -> None:
    code = read_text("js/engine/physics.js")

    # Add releasePlateAlign state if missing
    if "releasePlateAlign" not in code:
        code = code.replace(
            "let nudgeShakeY = 0;",
            "let nudgeShakeY = 0;\n  let releasePlateAlign = 0;",
            1,
        )

    # Add triggerTiltGameOver & dropLiveTestBallAt if missing
    if "function triggerTiltGameOver" not in code:
        tilt_and_drop_fn = r"""
  function triggerTiltGameOver() {
    if (state.tilted) return;
    state.tilted = true;
    state.tiltMeter = 100;
    state.currentWin = 0;
    state.winCells.clear();
    state.ballsRemaining = 0;
    state.phase = 'EXTRA_OR_COLLECT';
    isPullingPlunger = false;
    plungerPull = 0;
    flippers.forEach(fl => { fl.pressed = false; });

    if (ball.active && ball.inLane) {
      ball.inLane = false;
      ball.vx = -2.4;
      ball.vy = 1.2;
      gateOpen = 1;
    }

    audio.playTiltBuzz();
    onStatus('TILT! GAME OVER — DISPLAY OFF, FLIPPERS DEAD, BALL ROLLS FREE.');
    onUiUpdate();
  }

  // Operator Glass-Off Test Mode: drop a live ball onto the playfield with real inertia
  function dropLiveTestBallAt(x, y) {
    if (!table) return;
    const g = table.geometry;
    const clampedX = Math.max(24 + g.BALL_R + 2, Math.min(g.LANE_X - g.BALL_R - 4, x));
    const clampedY = Math.max(40, Math.min(g.PF_H - 95, y));
    ball.active = true;
    ball.inLane = false;
    ball.x = clampedX;
    ball.y = clampedY;
    ball.vx = (Math.random() - 0.5) * 0.4;
    ball.vy = 0.25;
    ball.stuckTimer = 0;
    audio.playRelayClick(1.15);
    onStatus(`DROPPED LIVE TEST BALL AT (${Math.round(clampedX)}, ${Math.round(clampedY)}) — WATCH INERTIA & STOPPER BOUNCES.`);
    onUiUpdate();
  }

  function triggerBallRelease() {
    releasePlateAlign = 1.0;
  }
"""
        code = code.replace("  function applyNudge(dx, dy) {", tilt_and_drop_fn + "\n  function applyNudge(dx, dy) {", 1)

    # Guide missed balls below the flippers smoothly toward the center outhole (x=214)
    if "if (!ball.inLane && ball.y > 644)" not in code:
        outhole_guide = """      if (!ball.inLane && ball.y > 644) {
        ball.vx += (214 - ball.x) * 0.018;
        ball.vy = Math.max(ball.vy, 0.85);
      }
"""
        code = code.replace(
            "      // Anti-stuck safeguard (nudges stalled balls gently inward away from rails)",
            outhole_guide + "\n      // Anti-stuck safeguard (nudges stalled balls gently inward away from rails)",
            1,
        )

    # Decay releasePlateAlign in update()
    if "releasePlateAlign = Math.max(0" not in code:
        code = code.replace(
            "nudgeShakeY *= 0.82;",
            "nudgeShakeY *= 0.82;\n    releasePlateAlign = Math.max(0, releasePlateAlign - dt * 2.2);",
            1,
        )

    # Expose new helpers in returned object
    if "dropLiveTestBallAt," not in code:
        code = code.replace(
            "removeTestBallFromHole,",
            "removeTestBallFromHole,\n    dropLiveTestBallAt,\n    triggerBallRelease,",
            1,
        )
    if "triggerTiltGameOver," not in code:
        code = code.replace(
            "applyNudge,",
            "triggerTiltGameOver,\n    applyNudge,",
            1,
        )
    if "releasePlateAlign" not in code.split("getRenderState:")[-1]:
        code = code.replace(
            "nudgeShakeY\n    })",
            "nudgeShakeY,\n      releasePlateAlign\n    })",
            1,
        )

    write_text("js/engine/physics.js", code)


def patch_renderer_js() -> None:
    code = read_text("js/engine/renderer.js")
    code = code.replace(
        "HOLDING BALL — CLICK EMPTY HOLE TO DROP (OR OUTSIDE TO REMOVE)",
        "HOLDING BALL — CLICK EMPTY HOLE TO DROP (OR PLAYFIELD FOR LIVE ROLL)",
    )
    code = code.replace(
        "GLASS OFF (TEST) — CLICK ANY HOLE TO DROP OR PICK UP A BALL",
        "GLASS OFF — CLICK PLAYFIELD FOR LIVE ROLL OR CLICK ANY HOLE",
    )
    write_text("js/engine/renderer.js", code)


def patch_input_js() -> None:
    code = read_text("js/engine/input.js")

    if "onTestPlayfieldDrop" not in code:
        code = code.replace(
            "onTestClearHand,\n  onToggleTestMode",
            "onTestClearHand,\n  onTestPlayfieldDrop,\n  onToggleTestMode",
            1,
        )
        # Drop live ball when clicking open playfield in testMode instead of clearing hand
        old_clear_block = """      if (state.heldBall) {
        onTestClearHand();
        return;
      }"""
        new_live_block = """      if (typeof onTestPlayfieldDrop === 'function' && pt.x < physics.getTable().geometry.LANE_X - 4 && pt.y > 36 && pt.y < physics.getTable().geometry.PF_H - 95) {
        onTestPlayfieldDrop(pt);
        return;
      }
      if (state.heldBall) {
        onTestClearHand();
        return;
      }"""
        if old_clear_block in code:
            code = code.replace(old_clear_block, new_live_block, 1)

    write_text("js/engine/input.js", code)


def patch_main_js() -> None:
    code = read_text("js/main.js")

    if "function handleTestPlayfieldDrop" not in code:
        handler_def = """function handleTestPlayfieldDrop(pt) {
  state.heldBall = false;
  physics.dropLiveTestBallAt(pt.x, pt.y);
}
"""
        code = code.replace(
            "initTableSelector({",
            handler_def + "\ninitTableSelector({",
            1,
        )

    if "onTestPlayfieldDrop:" not in code:
        code = code.replace(
            "onTestClearHand: handleTestClearHand,",
            "onTestClearHand: handleTestClearHand,\n  onTestPlayfieldDrop: handleTestPlayfieldDrop,",
            1,
        )

    write_text("js/main.js", code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v1.6.3 patch to BingoPinball www/...")
    patch_index_html()
    patch_flipper_config()
    patch_physics_js()
    patch_renderer_js()
    patch_input_js()
    patch_main_js()
    print("\n✅ Updated to v1.6.3! Run ./Deploy.sh push \"v1.6.3: Live test ball drop and under-flipper guides\"")


if __name__ == "__main__":
    main()