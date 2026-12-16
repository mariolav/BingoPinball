#!/usr/bin/env python3
"""
v2.1.1 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v2.1.0:
  1. Widens both Left & Right Outlanes on ROYAL TIGER (1977) so balls never wedge.
  2. Adds a 1x-per-ball Left Outlane Kickback Ejector (green ▲ lamp) that fires
     the ball back up into play with +1,000 PTS & +1K Bonus.
  3. Injects the illuminated center Bonus Ladder (1,000–10,000), 2X/3X/5X diamonds,
     SHOOT AGAIN diamond, flashing directional arrows, and left spinner gate on
     ROYAL TIGER in renderer.js.
  4. Bumps version badge & cache-busting to v2.1.1.

Usage:
  python3 patch_v211.py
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
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v2.1.3", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=2.1.3", html)
    write_text("index.html", html)


def patch_royal_tiger_config() -> None:
    rel = "tables/royal-tiger-1977/config.js"
    cfg = read_text(rel)

    # 1. Update outlanes so L_OUT has kickback: true and sits cleanly in the widened chute
    new_outlanes = """    outlanes: [
      { id: 'L_OUT', x: 40, y: 546, r: 12, points: 1000, kickback: true },
      { id: 'R_OUT', x: 388, y: 546, r: 12, points: 1000, kickback: false }
    ],"""
    cfg, count_ol = re.subn(
        r"    outlanes:\s*\[[\s\S]*?\],",
        new_outlanes,
        cfg,
        count=1,
    )
    if count_ol == 0:
        print("  [WARN] Could not locate outlanes block in royal-tiger-1977/config.js", file=sys.stderr)

    # 2. Drop outer lower rails well below both flipper pivots (39px+ clearance) so balls never wedge
    new_walls = """    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 594 },
      { x1: 24, y1: 594, x2: 122, y2: 668 },
      { x1: 122, y1: 668, x2: 198, y2: 694 },
      { x1: 404, y1: 205, x2: 404, y2: 594 },
      { x1: 404, y1: 594, x2: 306, y2: 668 },
      { x1: 306, y1: 668, x2: 230, y2: 694 },
      { x1: 56, y1: 468, x2: 56, y2: 548 },
      { x1: 56, y1: 548, x2: 120, y2: 610 },
      { x1: 372, y1: 468, x2: 372, y2: 548 },
      { x1: 372, y1: 548, x2: 308, y2: 610 },
      { x1: 136, y1: 94, x2: 136, y2: 146 },
      { x1: 188, y1: 88, x2: 188, y2: 142 },
      { x1: 240, y1: 88, x2: 240, y2: 142 },
      { x1: 292, y1: 94, x2: 292, y2: 146 },
      { x1: 82, y1: 472, x2: 82, y2: 536 },
      { x1: 82, y1: 536, x2: 122, y2: 548 },
      { x1: 346, y1: 472, x2: 346, y2: 536 },
      { x1: 346, y1: 536, x2: 306, y2: 548 }
    ],"""
    cfg, count_w = re.subn(
        r"    wallSegments:\s*\[[\s\S]*?\],",
        new_walls,
        cfg,
        count=1,
    )
    if count_w == 0:
        print("  [WARN] Could not locate wallSegments block in royal-tiger-1977/config.js", file=sys.stderr)

    write_text(rel, cfg)


def patch_physics_js() -> None:
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Initialize kickReady on outlanes
    if "kickReady: Boolean(ol.kickback)" not in code:
        code = code.replace(
            "outlanes.push({ ...ol, flash: 0, cooldown: 0 });",
            "outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });",
            1,
        )

    # 2. Re-arm left outlane kickback ejector when spawning each new ball
    if "ol.kickReady = Boolean(ol.kickback);" not in code:
        code = code.replace(
            "state.currentBallShot = false;",
            "state.currentBallShot = false;\n    for (const ol of outlanes) ol.kickReady = Boolean(ol.kickback);",
            1,
        )

    # 3. Upgrade outlane collision handler to fire the kickback ejector when ready
    if "type: 'kickback'" not in code:
        new_outlane_loop = """for (const ol of outlanes) {
          if (!state.tilted && ol.cooldown <= 0) {
            const dist = Math.hypot(ball.x - ol.x, ball.y - ol.y);
            if (dist < ol.r + g.BALL_R * 0.35) {
              ol.flash = 1.0;
              ol.cooldown = 1.2;
              if (ol.kickReady) {
                ol.kickReady = false;
                ball.vy = -14.5;
                ball.vx = 0.7;
                if (audio.playSlingshot) audio.playSlingshot();
                if (onPinballEvent) onPinballEvent({ type: 'kickback', id: ol.id, points: ol.points, x: ol.x, y: ol.y });
              } else {
                audio.playStarSpot();
                if (onPinballEvent) onPinballEvent({ type: 'outlane', id: ol.id, points: ol.points, x: ol.x, y: ol.y });
              }
            }
          }
        }"""
        code, count = re.subn(
            r"for \(const ol of outlanes\) \{[\s\S]*?onPinballEvent\(\{ type: 'outlane'[^\n]*\n\s*\}\n\s*\}\n\s*\}",
            new_outlane_loop,
            code,
            count=1,
        )
        if count == 0:
            print("  [WARN] Could not locate outlanes loop in physics.js!", file=sys.stderr)

    # 4. Remove old aggressive y > 644 outhole magnet pull so balls roll naturally with gravity
    code, removed_magnet = re.subn(
        r"\s*if \(!ball\.inLane && ball\.y > 644\) \{\s*ball\.vx \+= \(214 - ball\.x\) \* 0\.018;\s*ball\.vy = Math\.max\(ball\.vy, 0\.85\);\s*\}",
        "",
        code,
    )
    if removed_magnet:
        print("  [OK] Removed aggressive y > 644 outhole magnet pull from physics.js")

    write_text(rel, code)


ROYAL_TIGER_DYNAMIC_LIGHTS = r"""
    // ROYAL TIGER (1977) Illuminated Playfield Bonus Ladder, Multipliers, Arrows, Kickback & Spinner
    if (table.artStyle === 'royalTiger') {
      const pulse = 0.5 + 0.5 * Math.sin(nowMs * 0.009);

      // Center Vertical Bonus Ladder Inserts (1,000 - 10,000)
      ctx.save();
      for (let i = 0; i < 10; i++) {
        const step = 10 - i;
        const bx = 214;
        const by = 374 + i * 17.5;
        const isLit = !state.tilted && state.pinballBonus >= step;
        if (isLit) {
          ctx.fillStyle = 'rgba(255, 208, 72, 0.35)';
          ctx.beginPath();
          ctx.roundRect(bx - 24, by - 9, 48, 18, 4);
          ctx.fill();
        }
        ctx.fillStyle = isLit ? '#ffe875' : 'rgba(26, 12, 16, 0.85)';
        ctx.strokeStyle = isLit ? '#ffffff' : '#c99c45';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.roundRect(bx - 20, by - 7, 40, 14, 3);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = isLit ? '#3b0a04' : '#c29c5c';
        ctx.font = 'bold 9px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`${step * 1000}`, bx, by + 0.5);
      }

      // 2X / 3X / 5X Multiplier Diamonds
      const multDefs = [
        { val: 2, label: '2X', x: 164, y: 468 },
        { val: 3, label: '3X', x: 264, y: 468 },
        { val: 5, label: '5X', x: 214, y: 562 }
      ];
      for (const m of multDefs) {
        const lit = !state.tilted && state.bonusMultiplier >= m.val;
        ctx.save();
        ctx.translate(m.x, m.y);
        if (lit) {
          ctx.fillStyle = 'rgba(255, 198, 64, 0.45)';
          ctx.beginPath();
          ctx.arc(0, 0, 17, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.fillStyle = lit ? '#ffdf5e' : 'rgba(24, 10, 14, 0.88)';
        ctx.strokeStyle = lit ? '#ffffff' : '#d4a64a';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(0, -13); ctx.lineTo(13, 0); ctx.lineTo(0, 13); ctx.lineTo(-13, 0);
        ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.fillStyle = lit ? '#3b0a04' : '#d4a64a';
        ctx.font = 'bold 9.5px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(m.label, 0, 0.5);
        ctx.restore();
      }

      // SHOOT AGAIN Diamond between Flippers
      const saLit = !state.tilted && state.shootAgain;
      ctx.save();
      ctx.translate(214, 616);
      if (saLit) {
        ctx.fillStyle = `rgba(255, 168, 42, ${0.35 + pulse * 0.35})`;
        ctx.beginPath();
        ctx.arc(0, 0, 20, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.fillStyle = saLit ? '#ffcf48' : 'rgba(28, 10, 14, 0.85)';
      ctx.strokeStyle = saLit ? '#ffffff' : '#c99c45';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, -14); ctx.lineTo(16, 0); ctx.lineTo(0, 14); ctx.lineTo(-16, 0);
      ctx.closePath();
      ctx.fill(); ctx.stroke();
      ctx.fillStyle = saLit ? '#3b0a04' : '#a8844c';
      ctx.font = 'bold 7.2px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('AGAIN', 0, 0.5);
      ctx.restore();

      // Flashing Directional Arrow Inserts
      const drawArrowInsert = (ax, ay, rot, litColor) => {
        ctx.save();
        ctx.translate(ax, ay);
        ctx.rotate(rot);
        ctx.fillStyle = litColor;
        ctx.strokeStyle = '#fff5cc';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(0, -11); ctx.lineTo(8, 7); ctx.lineTo(0, 3); ctx.lineTo(-8, 7);
        ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.restore();
      };
      const arrowGlow = !state.tilted ? `rgba(255, 224, 92, ${0.45 + pulse * 0.5})` : 'rgba(60, 20, 20, 0.5)';
      drawArrowInsert(56, 260, 0, arrowGlow);
      drawArrowInsert(144, 392, -0.55, arrowGlow);
      drawArrowInsert(284, 392, 0.55, arrowGlow);
      drawArrowInsert(320, 446, 0.65, arrowGlow);
      ctx.restore();

      // Outlane Rollover Lamps (Green ▲ when Left Kickback Ejector is armed)
      for (const ol of (physics.outlanes || [])) {
        ctx.save();
        const kbLit = !state.tilted && ol.kickReady;
        ctx.fillStyle = ol.flash > 0.05 ? '#ffffff' : (kbLit ? '#42e87a' : 'rgba(180, 32, 32, 0.72)');
        ctx.strokeStyle = kbLit ? '#ffffff' : '#f5d27a';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(ol.x, ol.y, 8.0, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        if (kbLit) {
          ctx.fillStyle = '#062912';
          ctx.font = 'bold 8px Oswald, sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('▲', ol.x, ol.y + 0.5);
        }
        ctx.restore();
      }
    }

    // Left Orbit Whirring Spinner Gate
    const spinner = physics.getSpinner ? physics.getSpinner() : null;
    if (spinner) {
      ctx.save();
      const plateH = Math.max(2.5, Math.abs(Math.cos(spinner.angle)) * 12);
      ctx.strokeStyle = '#e6eef5';
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(spinner.x - spinner.w / 2, spinner.y);
      ctx.lineTo(spinner.x + spinner.w / 2, spinner.y);
      ctx.stroke();

      ctx.fillStyle = spinner.flash > 0.1 ? '#ffffff' : '#ffcf48';
      ctx.strokeStyle = '#6e1212';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(spinner.x - 10, spinner.y - plateH / 2, 20, plateH, 2);
      ctx.fill(); ctx.stroke();
      ctx.restore();
    }
"""


def patch_renderer_js() -> None:
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "if (table.artStyle === 'royalTiger')" not in code:
        code, count = re.subn(
            r"(for \(const pb of physics\.popBumpers\))",
            ROYAL_TIGER_DYNAMIC_LIGHTS.lstrip("\n") + "\n    \\1",
            code,
            count=1,
        )
        if count == 0:
            print("  [WARN] Could not inject Royal Tiger dynamic lights in renderer.js!", file=sys.stderr)
    elif "ol.kickReady" not in code:
        # Upgrade existing outlane lamp renderer to show the green ▲ kickback lamp
        code = re.sub(
            r"for \(const ol of \(physics\.outlanes \|\| \[\]\)\) \{[\s\S]*?ctx\.restore\(\);\n      \}",
            """for (const ol of (physics.outlanes || [])) {
        ctx.save();
        const kbLit = !state.tilted && ol.kickReady;
        ctx.fillStyle = ol.flash > 0.05 ? '#ffffff' : (kbLit ? '#42e87a' : 'rgba(180, 32, 32, 0.72)');
        ctx.strokeStyle = kbLit ? '#ffffff' : '#f5d27a';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(ol.x, ol.y, 8.0, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        if (kbLit) {
          ctx.fillStyle = '#062912';
          ctx.font = 'bold 8px Oswald, sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('▲', ol.x, ol.y + 0.5);
        }
        ctx.restore();
      }""",
            code,
            count=1,
        )

    write_text(rel, code)


def patch_main_js() -> None:
    rel = "js/main.js"
    code = read_text(rel)

    if "ev.type === 'kickback'" not in code:
        kickback_case = """  } else if (ev.type === 'kickback') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, 'KICKBACK! +1,000', '#42e87a', 14);
    backglass.setStatus('LEFT KICKBACK SAVE! +1,000 PTS & BALL FIRED BACK IN PLAY!');"""
        code = code.replace(
            "  } else if (ev.type === 'outlane') {",
            kickback_case + "\n  } else if (ev.type === 'outlane') {",
            1,
        )

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v2.1.3 — Smooth Natural Outhole Drain, Kickback & Royal Tiger Lights...")
    patch_index_html()
    patch_royal_tiger_config()
    patch_physics_js()
    patch_renderer_js()
    patch_main_js()

    print("\n✅ Updated to v2.1.3! Now run:")
    print('  ./Deploy.sh push "v2.1.3: Remove aggressive outhole magnet pull for natural drain speed"')


if __name__ == "__main__":
    main()