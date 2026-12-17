#!/usr/bin/env python3
"""
v3.9.5 Complete Standalone Patcher (Step 3 + Edit Launch + Slim iPad Fit)
for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Edit Mode 🚀 PULL & LAUNCH button: hold to pull the real plunger & release
     to fire a live test ball right inside the side-docked Edit Workbench
     (auto-feeds a ball into the shooter lane if none is active).
  2. Ultra-Compact iPad / Short-Screen Fit: slims ★ BALLY SHOWTIME LIGHTS ★ into
     a sleek 1-row light strip on shorter screens (<= 780px tall) and scales the
     5x5 Bingo card via dvh so BET / ADVANCE, EXTRA BALL, COLLECT WIN & +10 CR
     stay 100% visible even with iPad Safari's tab bar open.
  3. Authentic Gate Door Spring (Item 5): removes the floating inner bumper block
     from the upper-right gate and replaces it with a clean coiled chrome
     dog-door spring line inside the gate frame.
  4. Thicker 95-Degree Outward-Tilted Left Rubber Donut (Item 6): thickens the
     side-profile rubber donut and tilts it +5° outward past vertical (95°).
  5. New 🧱 +STANDUP Targets in Housing (Item 7): places vintage standup targets
     mounted inside a 2-bolt protective housing with full physics bounce,
     scoring (500 / 1,000 lit), 36x36 preview, drag, resize, dup, align & SQLite.
  6. 3D Molded Acrylic Slingshot Covers + 🎨 SLING Color Cycling (Item 8):
     beveled 3D cover plate with corner hex screws, glossy sheen & color presets
     (CLASSIC, MATCH, AMBER, CYAN, RUBY, EMERALD) persisted in SQLite.
  7. Bumps version badge and cache-busters in www/index.html to v3.9.5.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v395.py
  python3 patch_v395.py && ./Deploy.sh push "v3.9.5: Edit Launch, slim iPad fit, gate spring, 95-deg donut, standup targets & 3D sling covers"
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


# =============================================================================
# 1. CSS: ULTRA-COMPACT IPAD / SHORT-SCREEN FIT + EDIT LAUNCH BUTTON STYLING
# =============================================================================
V395_CSS = r'''
/* === v3.9.5 Ultra-Compact iPad / Short-Screen Fit & Edit Workbench Launch Button === */
#edLaunchBtn {
  touch-action: none;
  user-select: none;
}

/* Slim down ★ BALLY SHOWTIME LIGHTS ★ & backglass rhythm on iPad / short-wide screens (<= 780px tall) */
@media (max-height: 780px) {
  #backglassPanel {
    padding: 4px 6px !important;
    gap: 2px !important;
  }
  .marquee-header {
    padding: 3px 6px !important;
    margin-bottom: 2px !important;
  }
  #tableTitle {
    font-size: 1.05rem !important;
    line-height: 1.0 !important;
  }
  .bingo-card-sizer {
    max-width: clamp(164px, 28dvh, 215px) !important;
  }
  .credit-wheel {
    height: 22px !important;
  }
  .odds-medallion {
    min-height: 30px !important;
    padding: 1px 3px !important;
  }
  .odds-medallion .odds-mult {
    font-size: 9px !important;
  }
  .odds-medallion .odds-p5 {
    font-size: 10px !important;
  }
  .odds-medallion .odds-p4,
  .odds-medallion .odds-p3 {
    font-size: 8px !important;
    line-height: 1.05 !important;
  }
  #bingoFeatureRow {
    margin-top: 2px !important;
    gap: 3px !important;
  }
  #bingoFeatureRow .p-1\.5,
  #bingoFeatureRow .p-2 {
    padding: 3px !important;
  }
  #bingoExtraStrip {
    margin-top: 2px !important;
    padding: 2px !important;
  }
  /* Turn Showtime panel into an ultra-slim single-row light bar (~34px tall) to reclaim ~65px! */
  #bingoShowtimePanel {
    flex: 0 0 auto !important;
    min-height: 0 !important;
    margin-top: 2px !important;
    padding: 3px 5px !important;
    gap: 2px !important;
  }
  #bingoShowtimePanel > div:nth-child(1) {
    padding: 0 4px !important;
  }
  #bingoShowtimePanel > div:nth-child(3) {
    display: none !important;
  }
  #bingoShowtimePanel .show-medallion {
    padding: 2px 2px !important;
    border-radius: 5px !important;
  }
  #bingoShowtimePanel .show-medallion > div:nth-child(2) {
    display: none !important;
  }
  #bingoShowtimePanel .show-bulb {
    width: 6px !important;
    height: 6px !important;
  }
  #statusBar,
  #statusText,
  #statusDisplay,
  #statusLine {
    height: 18px !important;
    min-height: 18px !important;
    max-height: 18px !important;
    line-height: 17px !important;
    font-size: 10px !important;
  }
  #bottomActionRow {
    margin-top: 2px !important;
    padding-top: 2px !important;
  }
  #bottomActionRow button {
    padding-top: 4px !important;
    padding-bottom: 4px !important;
    font-size: 10px !important;
  }
}

/* Even tighter tier for iPad Safari with address + bookmark + tab bars (~620px-680px usable height) */
@media (max-height: 685px) {
  .bingo-card-sizer {
    max-width: clamp(148px, 25dvh, 184px) !important;
  }
  .bingo-cell {
    font-size: 0.85rem !important;
  }
  #bingoShowtimePanel > div:nth-child(1) {
    display: none !important;
  }
}
'''


def patch_cabinet_css() -> None:
    """Append v3.9.5 ultra-compact iPad CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.5 Ultra-Compact iPad / Short-Screen Fit & Edit Workbench Launch Button === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + V395_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Added v3.9.5 ultra-compact iPad & Edit Launch CSS to cabinet.css")


# =============================================================================
# 2. HTML: BUMP TO v3.9.5, ADD 🧱 +STANDUP, 🚀 PULL & LAUNCH, AND 🎨 SLING
# =============================================================================
def patch_index_html() -> None:
    """Bump to v3.9.5 and add Standup Target, Edit Pull & Launch, and 3D Sling Color buttons."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.5", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.5", html)

    # 1. Add 🧱 +STANDUP button right after 🎯 +DROP in Row 1 of #tableEditorBar
    if 'data-edtool="addStandup"' not in html:
        standup_btn = (
            '\n            <button type="button" data-edtool="addStandup" '
            'title="Place a Vintage Standup Target in Housing (500 PTS / 1,000 LIT)" '
            'class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-yellow-300 border border-yellow-400/70">🧱 +STANDUP</button>'
        )
        anchor = 'data-edtool="addDropTarget"'
        idx = html.find(anchor)
        if idx != -1:
            end_btn = html.find("</button>", idx)
            if end_btn != -1:
                insert_at = end_btn + len("</button>")
                html = html[:insert_at] + standup_btn + html[insert_at:]
                print("  [OK] Added 🧱 +STANDUP tool button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate addDropTarget button in index.html", file=sys.stderr)
    else:
        print("  [OK] 🧱 +STANDUP tool button already present in index.html")

    # 2. Add 🚀 PULL & LAUNCH button inside the Edit Workbench action group (right before #edCloseBtn)
    if 'id="edLaunchBtn"' not in html:
        launch_btn = (
            '<button type="button" id="edLaunchBtn" '
            'title="Hold to Pull Plunger & Release to Launch a Live Test Ball while Editing!" '
            'class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-gradient-to-b from-amber-300 to-amber-500 '
            'text-stone-950 border border-amber-100 shadow hover:brightness-110 active:scale-95">🚀 PULL &amp; LAUNCH</button>\n            '
        )
        anchor = '<button type="button" id="edCloseBtn"'
        if anchor in html:
            html = html.replace(anchor, launch_btn + anchor, 1)
            print("  [OK] Added 🚀 PULL & LAUNCH test button inside #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate #edCloseBtn in index.html", file=sys.stderr)
    else:
        print("  [OK] 🚀 PULL & LAUNCH button already present in index.html")

    # 3. Add 🎨 SLING 3D cover color cycle button next to 🎨 APRON in Row 2
    if 'id="edSlingStyleBtn"' not in html:
        sling_style_btn = (
            '            <button type="button" id="edSlingStyleBtn" '
            'title="Cycle 3D Slingshot Cover Plate Colors (Selected Slingshot or All Slingshots)"\n'
            '              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-rose-200 border border-rose-400/60 hover:brightness-110">\n'
            '              🎨 SLING: CLASSIC\n'
            '            </button>\n'
        )
        if 'id="edApronStyleBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edApronStyleBtn"',
                sling_style_btn + '            <button type="button" id="edApronStyleBtn"',
                1,
            )
            print("  [OK] Added 🎨 SLING 3D cover color button to #tableEditorBar in index.html")
        elif 'id="edGenThemeBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edGenThemeBtn"',
                sling_style_btn + '            <button type="button" id="edGenThemeBtn"',
                1,
            )
            print("  [OK] Added 🎨 SLING 3D cover color button to #tableEditorBar in index.html")
    else:
        print("  [OK] 🎨 SLING button already present in index.html")

    write_text("index.html", html)


# =============================================================================
# 3. PHYSICS.JS: STANDUP TARGETS IN HOUSING COLLISION, BOUNCE & TOUCH-TESTING
# =============================================================================
def patch_physics_js() -> None:
    """Add standupTargets array, live reload, bounce physics & held-ball touch testing."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Declare standupTargets array
    if "const standupTargets = [];" not in code:
        code = code.replace(
            "const dropTargets = [];",
            "const dropTargets = [];\n  const standupTargets = [];",
            1,
        )
        print("  [OK] Declared standupTargets[] in physics.js")

    # 2. Load & reload standupTargets in loadTable() and reloadGeometry()
    if "standupTargets.length = 0;" not in code:
        code = code.replace(
            "dropTargets.length = 0;",
            "dropTargets.length = 0;\n    standupTargets.length = 0;",
        )
        code = code.replace(
            "for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });",
            "for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });\n"
            "    for (const su of (g.standupTargets || [])) standupTargets.push({ ...su, flash: 0, cooldown: 0 });",
        )
        print("  [OK] Synced standupTargets in loadTable() & reloadGeometry() in physics.js")

    # 3. Decay flash & cooldown each frame
    if "for (const su of standupTargets)" not in code:
        decay_code = (
            "    for (const su of standupTargets) {\n"
            "      su.flash = Math.max(0, su.flash - dt * 4.5);\n"
            "      su.cooldown = Math.max(0, su.cooldown - dt);\n"
            "    }\n"
        )
        code = code.replace(
            "    for (const dtItem of dropTargets) dtItem.flash = Math.max(0, dtItem.flash - dt * 4);",
            "    for (const dtItem of dropTargets) dtItem.flash = Math.max(0, dtItem.flash - dt * 4);\n" + decay_code,
            1,
        )

    # 4. Touch-testing when holding ball in Edit Mode (ball.heldByEditor)
    if "type: 'standup'" not in code:
        held_su = r"""      for (const su of standupTargets) {
        if (su.cooldown <= 0 && Math.hypot(ball.x - su.x, ball.y - su.y) < gBallR + (su.r || 11)) {
          su.cooldown = 0.35;
          su.flash = 1.0;
          const pts = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
          if (audio.playDropTarget) audio.playDropTarget();
          else audio.playPostThud(0.8);
          if (onPinballEvent) onPinballEvent({ type: 'standup', points: pts, x: su.x, y: su.y });
        }
      }
"""
        code = code.replace(
            "      for (const rl of rolloverLanes) {",
            held_su + "      for (const rl of rolloverLanes) {",
            1,
        )

        # 5. Live ball collision & crisp rebound off Standup Targets in housing
        live_su = r"""        // Vintage Standup Targets in Housing (firm face rebound + score & flash!)
        for (const su of standupTargets) {
          const sr = su.r || 11;
          const dx = ball.x - su.x;
          const dy = ball.y - su.y;
          const dist = Math.hypot(dx, dy);
          const minD = g.BALL_R + sr;
          if (dist < minD && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = su.x + nx * (minD + 0.4);
            ball.y = su.y + ny * (minD + 0.4);
            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              ball.vx -= 1.82 * dot * nx;
              ball.vy -= 1.82 * dot * ny;
            }
            if (!state.tilted && su.cooldown <= 0) {
              su.cooldown = 0.18;
              su.flash = 1.0;
              const pts = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
              if (audio.playDropTarget) audio.playDropTarget();
              else audio.playPostThud(0.85);
              if (onPinballEvent) onPinballEvent({ type: 'standup', points: pts, x: su.x, y: su.y });
            }
          }
        }

"""
        anchor = "        // Drop Targets"
        if anchor in code:
            code = code.replace(anchor, live_su + anchor, 1)
            print("  [OK] Added live Standup Target collision, bounce & scoring in physics.js")
        else:
            # Fallback right before popBumpers or rolloverLanes
            fallback = "        for (const dtItem of dropTargets)"
            if fallback in code:
                code = code.replace(fallback, live_su + fallback, 1)
                print("  [OK] Added live Standup Target collision, bounce & scoring in physics.js")
            else:
                print("  [WARN] Could not locate dropTargets collision loop in physics.js", file=sys.stderr)

    # 6. Export standupTargets in returned physics API object
    if "standupTargets," not in code:
        code = code.replace("dropTargets,", "dropTargets,\n    standupTargets,", 1)

    write_text(rel, code)


# =============================================================================
# 4. MAIN.JS: HANDLE 'standup' SCORING EVENTS
# =============================================================================
def patch_main_js() -> None:
    """Handle standup target scoring & visual FX in www/js/main.js."""
    rel = "js/main.js"
    code = read_text(rel)

    if "ev.type === 'standup'" not in code:
        su_case = """  } else if (ev.type === 'standup') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, `+${ev.points}`, '#ffe566', 13);
    backglass.setStatus(`STANDUP TARGET HIT! +${ev.points.toLocaleString()} PTS`);"""
        if "  } else if (ev.type === 'spinner') {" in code:
            code = code.replace(
                "  } else if (ev.type === 'spinner') {",
                su_case + "\n  } else if (ev.type === 'spinner') {",
                1,
            )
            print("  [OK] Added standup target scoring & popup FX to main.js")
        else:
            print("  [WARN] Could not locate spinner event branch in main.js", file=sys.stderr)
    else:
        print("  [OK] main.js already handles standup target events")

    write_text(rel, code)


# =============================================================================
# 5. RENDERER.JS:
#    - Item 5: Clean Dog-Door Spring Gate (No Floating Inner Bouncing Block)
#    - Item 6: Thicker 95° Outward-Tilted Left Rubber Donut
#    - Item 7: Vintage Standup Targets in 2-Bolt Housing
#    - Item 8: 3D Molded Acrylic Slingshot Covers w/ Color Cycling
# =============================================================================
DOG_DOOR_SPRING_GATE_RENDER_JS = r'''    // Authentic Bally Upper-Right Arch-Mounted Gate w/ Clean Hanging Dog-Door Spring Line (v3.9.5)
    ctx.save();
    const gateX = 406;
    const gateY = 104;
    const flex = gateOpen * 0.18 - gateSpringAnim * 0.14;
    const wireFlexX = -gateOpen * 7.5 + gateSpringAnim * 2.5;

    // 1. Sleek flush chrome guide wire from lowered divider top (y=192) to gate housing
    const wallTopX = Math.max(g.LANE_X || 420, 420);
    const wallTopY = Math.max(g.GATE_PIVOT_Y || 158, 192);
    const gateJoinX = 397;
    const gateJoinY = 114;

    ctx.strokeStyle = 'rgba(0, 0, 0, 0.22)';
    ctx.lineWidth = 3.0;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(wallTopX + 1.2, wallTopY + 1.2);
    ctx.quadraticCurveTo(wallTopX - 10 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX + 1.2, gateJoinY + 1.2);
    ctx.stroke();

    ctx.strokeStyle = '#38414a';
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(wallTopX - 11 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    ctx.strokeStyle = '#e8eef3';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(wallTopX - 11 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    // Flush slim brass end-cap on the divider wall
    ctx.fillStyle = '#e3b859';
    ctx.beginPath();
    ctx.roundRect(wallTopX - 2.5, wallTopY - 1.5, 5, 4, 1.5);
    ctx.fill();

    // 2. Arch-mounted brushed-metal Bally spring gate housing (~1:45 position)
    ctx.translate(gateX, gateY);
    ctx.rotate(-0.74);

    // Housing drop shadow on wood arch
    ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';
    ctx.beginPath();
    ctx.roundRect(3, -13, 35, 26, 4);
    ctx.fill();

    // Clean hanging dog-door spring wire & helical torsion coil (NO floating inner bouncing block!)
    ctx.save();
    ctx.rotate(flex);
    // Coiled spring tension line extending smoothly from the housing pivot into the arch
    ctx.strokeStyle = '#313942';
    ctx.lineWidth = 3.4;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(5, 0);
    ctx.lineTo(-14, 0);
    ctx.stroke();

    ctx.strokeStyle = '#eef4fa';
    ctx.lineWidth = 1.7;
    ctx.beginPath();
    ctx.moveTo(5, 0);
    ctx.lineTo(-14, 0);
    ctx.stroke();

    // Fine torsion spring coil ticks along the hanging door wire
    ctx.strokeStyle = '#9aa6b2';
    ctx.lineWidth = 1.2;
    for (let sx = -10; sx <= 2; sx += 3) {
      ctx.beginPath();
      ctx.moveTo(sx, -3.2);
      ctx.lineTo(sx + 1.1, 3.2);
      ctx.stroke();
    }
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

    // Pivot hinge pin seated cleanly at the front seam of the housing
    ctx.fillStyle = '#313942';
    ctx.beginPath();
    ctx.arc(5, 0, 2.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#eef4fa';
    ctx.beginPath();
    ctx.arc(4.5, -0.5, 1.0, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();'''


TILTED_THICK_DONUT_RENDER_JS = r'''    // Authentic Frame-Mounted Sideways Rubber Donut Bumper — Thicker & Tilted 95° Outward (v3.9.5)
    ctx.save();
    const stopperX = 37;
    const stopperY = 146;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.2;

    // Exact tangent angle + 5° outward tilt past vertical (95° authentic Bally arch-mounted slant)
    const outwardAngle = Math.atan2(stopperY - 212, stopperX - 234);
    ctx.translate(stopperX, stopperY);
    ctx.rotate(outwardAngle + Math.PI / 2 + (5 * Math.PI) / 180);

    // Drop shadow beneath bracket & thicker sideways rubber donut
    ctx.fillStyle = 'rgba(0, 0, 0, 0.36)';
    ctx.beginPath();
    ctx.ellipse(1.5, 4.8, 16.5, 12.2, 0, 0, Math.PI * 2);
    ctx.fill();

    // Brushed steel 2-screw mounting bracket seated flush on the brown wooden arch frame
    const brkGrad = ctx.createLinearGradient(-14, -14.5, 14, -2);
    brkGrad.addColorStop(0, '#eef2f5');
    brkGrad.addColorStop(0.5, '#c2cbd3');
    brkGrad.addColorStop(1, '#7d8894');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#313942';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(-14.5, -14.8, 29, 11.8, 4.5);
    ctx.fill();
    ctx.stroke();

    // Two mounting screws anchored directly into the wooden arch frame
    for (const sx of [-7.6, 7.6]) {
      ctx.fillStyle = '#505a64';
      ctx.beginPath();
      ctx.arc(sx, -8.9, 2.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1f2429';
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.moveTo(sx - 1.6, -8.9);
      ctx.lineTo(sx + 1.6, -8.9);
      ctx.stroke();
    }

    // Thicker sideways vintage rubber donut cylinder projecting inward (compresses on impact)
    const donutW = 13.6 + (1 - softness) * 1.4;
    const donutH = Math.max(7.4, 10.2 - compress);
    const donutY = 3.8 - compress * 0.4;
    const donutGrad = ctx.createLinearGradient(-donutW, donutY - donutH, donutW, donutY + donutH);
    donutGrad.addColorStop(0, leftRubberFlash > 0.1 ? '#fff2c2' : '#d6b48a');
    donutGrad.addColorStop(0.45, '#a88154');
    donutGrad.addColorStop(1, '#5e4225');
    ctx.fillStyle = donutGrad;
    ctx.strokeStyle = '#382513';
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    ctx.ellipse(0, donutY, donutW, donutH, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();

    // Inner bevel & recessed subtle tension screw
    ctx.strokeStyle = 'rgba(255, 238, 200, 0.48)';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.ellipse(0, donutY, donutW * 0.72, donutH * 0.65, 0, 0, Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = '#c8d1d9';
    ctx.beginPath();
    ctx.arc(0, donutY, 2.1, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#2d343b';
    ctx.lineWidth = 1.1;
    const screwAngle = (1 - softness) * Math.PI * 1.5;
    ctx.save();
    ctx.translate(0, donutY);
    ctx.rotate(screwAngle);
    ctx.beginPath();
    ctx.moveTo(-1.4, 0);
    ctx.lineTo(1.4, 0);
    ctx.stroke();
    ctx.restore();

    ctx.restore();'''


STANDUP_TARGETS_DRAW_JS = r'''
    // Vintage Standup Targets in 2-Bolt Protective Housing (v3.9.5)
    for (const su of (physics.standupTargets || [])) {
      const sr = su.r || 11;
      const isLit = Boolean(su.lit) || su.flash > 0.1;
      const housingW = sr * 2.35;
      const housingH = sr * 1.28;
      ctx.save();
      ctx.translate(su.x, su.y);
      if (su.rot) ctx.rotate(su.rot);

      // Playfield insert glow ring right in front of the standup target
      if (!state.tilted && isLit) {
        const gGlow = ctx.createRadialGradient(0, sr * 0.55, 2, 0, sr * 0.55, sr * 1.45);
        gGlow.addColorStop(0, 'rgba(255, 240, 140, 0.78)');
        gGlow.addColorStop(1, 'rgba(255, 190, 40, 0)');
        ctx.fillStyle = gGlow;
        ctx.beginPath();
        ctx.arc(0, sr * 0.55, sr * 1.45, 0, Math.PI * 2);
        ctx.fill();
      }

      // Drop shadow under housing
      ctx.fillStyle = 'rgba(0, 0, 0, 0.38)';
      ctx.beginPath();
      ctx.roundRect(-housingW / 2 + 1.5, -housingH * 0.72 + 2.5, housingW, housingH, 4);
      ctx.fill();

      // Vintage plastic & steel protective housing plate (dark crimson-black + silver trim)
      const hGrad = ctx.createLinearGradient(0, -housingH * 0.72, 0, housingH * 0.28);
      hGrad.addColorStop(0, '#2a2224');
      hGrad.addColorStop(0.5, '#191416');
      hGrad.addColorStop(1, '#3d2c28');
      ctx.fillStyle = hGrad;
      ctx.strokeStyle = '#ff6b4a';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.roundRect(-housingW / 2, -housingH * 0.72, housingW, housingH, 4);
      ctx.fill();
      ctx.stroke();

      // 2 Chrome mounting hex bolts on left & right shoulders of the housing
      for (const bx of [-housingW * 0.38, housingW * 0.38]) {
        ctx.fillStyle = '#dce4ec';
        ctx.strokeStyle = '#2d353d';
        ctx.lineWidth = 1.0;
        ctx.beginPath();
        ctx.arc(bx, -housingH * 0.22, 2.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }

      // Bright circular standup target face projecting from the front of the housing
      const faceR = sr * 0.78;
      const faceY = sr * 0.22;
      const fGrad = ctx.createRadialGradient(-faceR * 0.25, faceY - faceR * 0.25, 1.5, 0, faceY, faceR);
      if (su.flash > 0.1) {
        fGrad.addColorStop(0, '#ffffff');
        fGrad.addColorStop(0.6, '#fff399');
        fGrad.addColorStop(1, '#ffb703');
      } else {
        fGrad.addColorStop(0, '#fff4a8');
        fGrad.addColorStop(0.55, su.color || '#ffd000');
        fGrad.addColorStop(1, '#b87400');
      }
      ctx.fillStyle = fGrad;
      ctx.strokeStyle = '#3b2408';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.arc(0, faceY, faceR, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Center rivet on target face
      ctx.fillStyle = '#b8c4d0';
      ctx.strokeStyle = '#313942';
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      ctx.arc(0, faceY, 2.1, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.restore();
    }
'''


SLINGSHOT_3D_COVER_DRAW_JS = r'''    // 3D Molded Acrylic Slingshot Covers w/ Corner Hex Screws & Color Cycling (v3.9.5)
    for (const sl of physics.slingshots) {
      const styleId = sl.coverStyle || 'classic';
      const th = table.customTheme || null;
      let cTop = '#f59e0b', cBot = '#b45309', rimCol = '#faf0d2', stripeCol = '#fff3b0';

      if (styleId === 'match' && th) {
        cTop = th.bodyMid || '#7c3aed';
        cBot = th.bodyTop || '#3b0764';
        rimCol = th.accent || '#fde68a';
        stripeCol = th.accent || '#fde68a';
      } else if (styleId === 'amber') {
        cTop = '#fbbf24'; cBot = '#d97706'; rimCol = '#fff7d6'; stripeCol = '#ffffff';
      } else if (styleId === 'cyan') {
        cTop = '#38bdf8'; cBot = '#0369a1'; rimCol = '#e0f2fe'; stripeCol = '#bae6fd';
      } else if (styleId === 'ruby') {
        cTop = '#ef4444'; cBot = '#991b1b'; rimCol = '#fee2e2'; stripeCol = '#fde68a';
      } else if (styleId === 'emerald') {
        cTop = '#34d399'; cBot = '#065f46'; rimCol = '#d1fae5'; stripeCol = '#fef08a';
      } else {
        // Classic 1960s/70s Bally crimson-gold molded slingshot plastic
        cTop = '#e03124'; cBot = '#8f1410'; rimCol = '#faf0d2'; stripeCol = '#ffe36e';
      }

      const cxS = (sl.ax + sl.bx + sl.cx) / 3;
      const cyS = (sl.ay + sl.by + sl.cy) / 3;

      ctx.save();
      // 1. 3D Elevated Drop Shadow cast onto playfield
      ctx.fillStyle = 'rgba(0, 0, 0, 0.42)';
      ctx.beginPath();
      ctx.moveTo(sl.ax + 3, sl.ay + 4.5);
      ctx.lineTo(sl.bx + 3, sl.by + 4.5);
      ctx.lineTo(sl.cx + 3, sl.cy + 4.5);
      ctx.closePath();
      ctx.fill();

      // 2. White/cream rubber ring base stretched around the 3 corner posts
      ctx.lineJoin = 'round';
      ctx.lineWidth = 7.5;
      ctx.strokeStyle = sl.flash > 0.1 ? '#ffffff' : rimCol;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.stroke();

      // 3. 3D Molded Acrylic Cover Plate gradient fill
      const minY = Math.min(sl.ay, sl.by, sl.cy);
      const maxY = Math.max(sl.ay, sl.by, sl.cy);
      const covGrad = ctx.createLinearGradient(cxS, minY, cxS, maxY);
      if (sl.flash > 0.1) {
        covGrad.addColorStop(0, '#fff7cc');
        covGrad.addColorStop(1, '#ffcf54');
      } else {
        covGrad.addColorStop(0, cTop);
        covGrad.addColorStop(1, cBot);
      }
      ctx.fillStyle = covGrad;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.fill();

      // 4. Inner beveled acrylic highlight & decorative retro pinstripe
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.clip();

      // Glossy top-left plastic reflection sheen
      const sheenGrad = ctx.createLinearGradient(sl.ax, sl.ay, sl.bx, sl.by);
      sheenGrad.addColorStop(0, 'rgba(255, 255, 255, 0.34)');
      sheenGrad.addColorStop(0.45, 'rgba(255, 255, 255, 0.06)');
      sheenGrad.addColorStop(1, 'rgba(0, 0, 0, 0.22)');
      ctx.fillStyle = sheenGrad;
      ctx.fillRect(Math.min(sl.ax, sl.bx, sl.cx) - 6, minY - 6, 120, (maxY - minY) + 12);

      // Decorative accent stripe & star emblem in center of cover
      ctx.strokeStyle = stripeCol;
      ctx.globalAlpha = 0.72;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(sl.ax + (cxS - sl.ax) * 0.28, sl.ay + (cyS - sl.ay) * 0.28);
      ctx.lineTo(sl.bx + (cxS - sl.bx) * 0.28, sl.by + (cyS - sl.by) * 0.28);
      ctx.stroke();

      ctx.fillStyle = stripeCol;
      ctx.globalAlpha = 0.85;
      drawStarOn(ctx, cxS, cyS, 5, 5.2, 2.3);
      ctx.fill();
      ctx.restore();

      // 5. Crisp dark acrylic edge outline + active kicker face glow
      ctx.strokeStyle = 'rgba(18, 10, 8, 0.65)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.stroke();

      // 6. 3 Chrome corner hex screws / post caps anchoring the 3D cover plate
      for (const [px, py] of [[sl.ax, sl.ay], [sl.bx, sl.by], [sl.cx, sl.cy]]) {
        ctx.fillStyle = '#e2e8f0';
        ctx.strokeStyle = '#27303a';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.arc(px, py, 3.1, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#64748b';
        ctx.beginPath();
        ctx.arc(px, py, 1.1, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }'''


def patch_renderer_js() -> None:
    """Install clean dog-door spring gate, thicker 95° donut, standup targets & 3D slingshot covers."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace Upper-Right Gate with Clean Hanging Dog-Door Spring Line (no floating block)
    code, ok_gate = replace_ctx_block(
        code,
        r"    // Authentic Bally Upper-Right Arch-Mounted[^\n]*\n    ctx\.save\(\);",
        DOG_DOOR_SPRING_GATE_RENDER_JS,
    )
    if ok_gate:
        print("  [OK] Replaced upper-right gate with clean dog-door spring line (no bouncing block) in renderer.js")
    else:
        print("  [WARN] Could not locate upper-right spring gate block in renderer.js", file=sys.stderr)

    # 2. Replace Upper-Left Rubber Donut with Thicker 95° Outward-Tilted Donut
    code, ok_donut = replace_ctx_block(
        code,
        r"    // Authentic Frame-Mounted Sideways Rubber Donut[^\n]*\n    ctx\.save\(\);",
        TILTED_THICK_DONUT_RENDER_JS,
    )
    if ok_donut:
        print("  [OK] Upgraded upper-left rubber donut to thicker 95° outward-tilted angle in renderer.js")
    else:
        print("  [WARN] Could not locate upper-left rubber donut block in renderer.js", file=sys.stderr)

    # 3. Render Standup Targets in Housing right before Drop Targets (or Pop Bumpers)
    if "Vintage Standup Targets in 2-Bolt Protective Housing" not in code:
        anchor = "    for (const dt of physics.dropTargets)"
        if anchor not in code:
            anchor = "    for (const pb of physics.popBumpers)"
        if anchor in code:
            code = code.replace(anchor, STANDUP_TARGETS_DRAW_JS.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Added Standup Targets in 2-bolt housing renderer to renderer.js")
        else:
            print("  [WARN] Could not locate dropTargets/popBumpers draw loop in renderer.js", file=sys.stderr)

    # 4. Also render dynamic custom labels under Standup Targets
    if "for (const su of (gLive.standupTargets || []))" not in code:
        su_lbl = (
            "    for (const su of (gLive.standupTargets || [])) {\n"
            "      if (su.label) drawElementLabel(su.label, su.x, su.y + (su.r || 11) + 7, dragItem === su);\n"
            "    }\n"
        )
        code = code.replace(
            "    for (const p of (gLive.posts || [])) {",
            su_lbl + "    for (const p of (gLive.posts || [])) {",
            1,
        )

    # 5. Upgrade Slingshots loop to 3D Molded Acrylic Cover Plates w/ Color Cycling
    sling_loop_re = re.compile(
        r"    (?:// 3D Molded Acrylic Slingshot Covers[^\n]*\n)?    for \(const sl of physics\.slingshots\) \{[\s\S]*?ctx\.restore\(\);\n    \}"
    )
    if sling_loop_re.search(code):
        code = sling_loop_re.sub(SLINGSHOT_3D_COVER_DRAW_JS, code, count=1)
        print("  [OK] Upgraded slingshots to 3D molded acrylic cover plates w/ color cycling in renderer.js")
    else:
        print("  [WARN] Could not locate physics.slingshots draw loop in renderer.js", file=sys.stderr)

    write_text(rel, code)


# =============================================================================
# 6. TABLEEDITOR.JS: STANDUP TARGETS, 3D SLING COLORS & EDIT PULL & LAUNCH
# =============================================================================
def patch_table_editor_js() -> None:
    """Wire 🧱 +STANDUP tool, 🎨 SLING color cycling, and 🚀 PULL & LAUNCH in Edit Mode."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add standupTarget descriptions, kindNames, toolNames & titleMap
    if "standupTarget:" not in code:
        code = code.replace(
            "dropTarget: 'Numbered drop target",
            "standupTarget: 'Standup Target in 2-bolt housing — firm bounce + 500 PTS (1,000 when lit)!',\n  dropTarget: 'Numbered drop target",
            1,
        )
        code = code.replace(
            "dropTarget: 'DROP TARGET',",
            "standupTarget: 'STANDUP TARGET',\n      dropTarget: 'DROP TARGET',",
            1,
        )
        code = code.replace(
            "addDropTarget: 'ADD DROP TARGET',",
            "addStandup: 'ADD STANDUP TARGET',\n      addDropTarget: 'ADD DROP TARGET',",
            1,
        )
        code = code.replace(
            "addDropTarget: `CLICK PLAYFIELD TO PLACE A DROP TARGET",
            "addStandup: 'CLICK PLAYFIELD TO PLACE A VINTAGE STANDUP TARGET IN HOUSING (500 PTS).',\n      addDropTarget: `CLICK PLAYFIELD TO PLACE A DROP TARGET",
            1,
        )
        code = code.replace(
            "dropTarget: `🎯 DROP TARGET",
            "standupTarget: '🧱 STANDUP TARGET',\n        dropTarget: `🎯 DROP TARGET",
            1,
        )
        print("  [OK] Added standupTarget metadata & labels in tableEditor.js")

    # 2. Resolve standupTarget in getItemByRef() and getMatchingToolForSelection()
    if "ref.kind === 'standupTarget'" not in code:
        code = code.replace(
            "if (ref.kind === 'dropTarget') return (g.dropTargets || [])[ref.index] || null;",
            "if (ref.kind === 'dropTarget') return (g.dropTargets || [])[ref.index] || null;\n    if (ref.kind === 'standupTarget') return (g.standupTargets || [])[ref.index] || null;",
            1,
        )
        code = code.replace(
            "if (sel.kind === 'dropTarget') return 'addDropTarget';",
            "if (sel.kind === 'dropTarget') return 'addDropTarget';\n    if (sel.kind === 'standupTarget') return 'addStandup';",
            1,
        )

    # 3. Draw miniature Standup Target in housing in the 36x36 preview box
    if "mode === 'standupTarget'" not in code:
        su_preview = """    } else if (mode === 'standupTarget' || mode === 'addStandup') {
      pctx.fillStyle = '#221c1e';
      pctx.strokeStyle = '#ff6b4a';
      pctx.lineWidth = 1.6;
      pctx.beginPath();
      pctx.roundRect(cx - 13, cy - 9, 26, 12, 3);
      pctx.fill();
      pctx.stroke();
      pctx.fillStyle = '#ffd000';
      pctx.strokeStyle = '#3b2408';
      pctx.lineWidth = 1.4;
      pctx.beginPath();
      pctx.arc(cx, cy + 4, 8.5, 0, Math.PI * 2);
      pctx.fill();
      pctx.stroke();
    } else if (mode === 'dropTarget'"""
        code = code.replace("    } else if (mode === 'dropTarget'", su_preview, 1)

    # 4. Enable Dup, Resize, Score, =SIZE & Arrow Resize for standupTarget
    for arr_str in [
        "['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'flipper']",
        "['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'helpCard', 'flipper', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner']",
        "['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'rollover', 'outlane', 'saucer', 'spinner', 'slingBody', 'slingCorner']",
        "['post', 'popBumper', 'dropTarget', 'rolloverStar', 'saucer', 'rollover', 'outlane']",
    ]:
        if arr_str in code and "'standupTarget'" not in arr_str:
            code = code.replace(arr_str, arr_str.replace("'dropTarget'", "'dropTarget', 'standupTarget'"))

    if "selected.kind === 'standupTarget'" not in code:
        dup_su = """    } else if (selected.kind === 'standupTarget') {
      if (!g.standupTargets) g.standupTargets = [];
      copy.id = `su_${Date.now()}`;
      copy.x = Math.min(410, copy.x + offset);
      copy.y = Math.min(640, copy.y + offset);
      g.standupTargets.push(copy);
      selected = { kind: 'standupTarget', index: g.standupTargets.length - 1 };
    } else if (selected.kind === 'rolloverStar'"""
        code = code.replace("    } else if (selected.kind === 'rolloverStar'", dup_su, 1)

        resize_su = """    } else if (selected.kind === 'standupTarget') {
      item.r = Math.round(Math.max(7, Math.min(20, (item.r || 11) * factor)) * 10) / 10;
    } else if (selected.kind === 'rolloverStar'"""
        code = code.replace("    } else if (selected.kind === 'rolloverStar'", resize_su, 1)

    # 5. Hit-test Standup Targets in hitTest(pt)
    if "kind: 'standupTarget'" not in code:
        su_hit = """    // 3.2. Standup Targets in Housing
    for (let i = (g.standupTargets || []).length - 1; i >= 0; i--) {
      const su = g.standupTargets[i];
      if (Math.hypot(pt.x - su.x, pt.y - su.y) <= (su.r || 11) + 7) return { kind: 'standupTarget', index: i };
    }

    // 4. Custom Rollover Stars"""
        code = code.replace("    // 4. Custom Rollover Stars", su_hit, 1)

    # 6. Place new Standup Target in onPointerDown(), delete in delete tool, drag in onPointerMove()
    if "activeTool === 'addStandup'" not in code:
        add_su_block = """    if (activeTool === 'addStandup') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.standupTargets) g.standupTargets = [];
      g.standupTargets.push({
        id: `su_${Date.now()}`,
        x: c.x, y: c.y, r: 11,
        color: '#ffd000',
        points: 500, litPoints: 1000, lit: false, label: ''
      });
      selected = { kind: 'standupTarget', index: g.standupTargets.length - 1 };
      audio.playRelayClick(1.25);
      syncLiveTable();
      backglass.setStatus(`ADDED STANDUP TARGET IN HOUSING AT (${c.x}, ${c.y}) — 500 PTS / 1,000 LIT!`);
      return true;
    }

    if (activeTool === 'addDropTarget') {"""
        code = code.replace("    if (activeTool === 'addDropTarget') {", add_su_block, 1)

    if "hit.kind === 'standupTarget'" not in code:
        code = code.replace(
            "else if (hit.kind === 'rolloverStar') g.rolloverStars.splice(hit.index, 1);",
            "else if (hit.kind === 'standupTarget') g.standupTargets.splice(hit.index, 1);\n      else if (hit.kind === 'rolloverStar') g.rolloverStars.splice(hit.index, 1);",
            1,
        )

    if "dragging.kind === 'standupTarget'" not in code:
        code = code.replace(
            "} else if (dragging.kind === 'dropTarget') {",
            "} else if (dragging.kind === 'standupTarget') {\n      g.standupTargets[dragging.index].x = c.x;\n      g.standupTargets[dragging.index].y = c.y;\n    } else if (dragging.kind === 'dropTarget') {",
            1,
        )

    # 7. Wire up 🎨 SLING 3D Cover Color Cycling + 🚀 PULL & LAUNCH button inside Edit Workbench!
    if "edSlingStyleBtn" not in code:
        sling_and_launch_wiring = r'''
  // v3.9.5 🎨 SLING 3D Cover Color Cycling & 🚀 PULL & LAUNCH Test Button in Edit Workbench
  const slingStyleBtn = document.getElementById('edSlingStyleBtn');
  const SLING_STYLES = ['classic', 'match', 'amber', 'cyan', 'ruby', 'emerald'];

  function updateSlingStyleButton() {
    if (!slingStyleBtn) return;
    const gCur = getGeom();
    let st = 'classic';
    if (selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner')) {
      const sl = (gCur?.slingshots || [])[selected.index];
      if (sl && sl.coverStyle) st = sl.coverStyle;
    } else if (gCur?.slingshots?.length) {
      st = gCur.slingshots[0].coverStyle || 'classic';
    }
    slingStyleBtn.textContent = `🎨 SLING: ${st.toUpperCase()}`;
  }

  if (slingStyleBtn) {
    slingStyleBtn.addEventListener('click', () => {
      const gCur = getGeom();
      if (!gCur || !gCur.slingshots || gCur.slingshots.length === 0) {
        backglass.setStatus('NO SLINGSHOTS ON THIS TABLE — ADD ONE WITH 📐 +SLING FIRST!');
        return;
      }
      pushUndo();
      const isSlingSel = selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner');
      const targets = isSlingSel ? [gCur.slingshots[selected.index]].filter(Boolean) : gCur.slingshots;
      const cur = targets[0]?.coverStyle || 'classic';
      const next = SLING_STYLES[(SLING_STYLES.indexOf(cur) + 1) % SLING_STYLES.length];
      for (const sl of targets) sl.coverStyle = next;
      syncLiveTable(false);
      updateSlingStyleButton();
      backglass.setStatus(`🎨 3D SLINGSHOT COVER SET TO "${next.toUpperCase()}" — CLICK 💾 SAVE TO KEEP!`);
    });
  }

  // 🚀 PULL & LAUNCH Button inside Edit Mode: hold to pull plunger, release to fire a live ball!
  const edLaunchBtn = document.getElementById('edLaunchBtn');
  if (edLaunchBtn) {
    let edLaunching = false;
    const startEdPull = (e) => {
      e.preventDefault();
      audio.ensureContext();
      // If no ball is currently waiting in the shooter lane, spawn one cleanly!
      if (!physics.ball.active || !physics.ball.inLane) {
        if (physics.spawnBallInLane) {
          physics.spawnBallInLane();
        } else if (physics.resetBalls) {
          physics.resetBalls();
        }
      }
      edLaunching = true;
      if (physics.setPlungerHeld) physics.setPlungerHeld(true);
      edLaunchBtn.textContent = '🚀 PULLING...';
    };
    const endEdPull = (e) => {
      if (!edLaunching) return;
      if (e) e.preventDefault();
      edLaunching = false;
      if (physics.setPlungerHeld) physics.setPlungerHeld(false);
      edLaunchBtn.textContent = '🚀 PULL & LAUNCH';
      backglass.setStatus('🚀 LAUNCHED LIVE TEST BALL FROM SHOOTER LANE!');
    };
    edLaunchBtn.addEventListener('pointerdown', startEdPull);
    edLaunchBtn.addEventListener('pointerup', endEdPull);
    edLaunchBtn.addEventListener('pointerleave', endEdPull);
    edLaunchBtn.addEventListener('pointercancel', endEdPull);
  }
'''
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            sling_and_launch_wiring + "\n  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            1,
        )
        # Keep button label synced inside updateInspectorUI()
        code = code.replace(
            "    updateThemeButton();",
            "    updateThemeButton();\n    if (typeof updateSlingStyleButton === 'function') updateSlingStyleButton();",
            1,
        )
        print("  [OK] Wired 🎨 SLING 3D cover color cycling & 🚀 PULL & LAUNCH in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.5 — Edit Pull & Launch, Slim iPad Fit, Gate Spring, 95° Donut, Standups & 3D Slings...")
    patch_cabinet_css()
    patch_index_html()
    patch_physics_js()
    patch_main_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.5! Now run:")
    print('  ./Deploy.sh push "v3.9.5: Edit Launch, slim iPad fit, gate spring, 95-deg donut, standup targets & 3D sling covers"')


if __name__ == "__main__":
    main()