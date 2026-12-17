#!/usr/bin/env python3
"""
v3.9.6 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Fixes 🚀 PULL & LAUNCH inside Edit Mode by adding startEditPlunger() and
     releaseEditPlunger() directly inside js/engine/physics.js so holding the
     button loads a ball, compresses the real plunger spring + % gauge, and
     launches the ball live on release.
  2. Fixes the two v3.9.5 renderer.js warnings:
       - Locates the upper-left rubber donut by 'const stopperX =' and upgrades
         it to the thicker 95-degree outward-tilted rubber donut.
       - Locates 'for (const sl of physics.slingshots)' using balanced braces
         and installs the 3D molded acrylic slingshot covers so 🎨 SLING cycles
         live through CLASSIC, MATCH, AMBER, CYAN, RUBY, and EMERALD.
  3. Removes the redundant center ★ SUPER ODDS ★ box and spreads MAGIC LINES /
     MAGIC SQUARES and HIT WHEN LIT into a sleek, low-profile 2-box row styled
     with the rich indigo-purple Super Odds background — reclaiming ~60px of
     vertical height so iPad & extra-wide Mac screens fit down to BET / ADVANCE.
  4. Bumps version badge and cache-busters in www/index.html to v3.9.6.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v396.py
  python3 patch_v396.py && ./Deploy.sh push "v3.9.6: Fix Edit Pull, 3D Sling colors, 95-deg donut & compact 2-box iPad layout"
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


def find_balanced_div_bounds(html: str, start_pos: int) -> tuple[int, int] | None:
    """Return (start_pos, end_pos_after_closing_div) for the <div starting at start_pos."""
    tag_re = re.compile(r"<div\b|</div>", re.IGNORECASE)
    pos = html.find(">", start_pos)
    if pos == -1:
        return None
    pos += 1
    depth = 1
    while depth > 0:
        m = tag_re.search(html, pos)
        if not m:
            return None
        depth += 1 if m.group(0).lower().startswith("<div") else -1
        pos = m.end()
    return start_pos, pos


def replace_balanced_braces(code: str, start_idx: int, replacement: str) -> tuple[str, bool]:
    """Replace from start_idx through the matching closing '}' of the first '{' after start_idx."""
    brace_open = code.find("{", start_idx)
    if brace_open == -1:
        return code, False

    depth = 0
    pos = brace_open
    in_single = False
    in_double = False
    in_template = False
    in_line_comment = False
    in_block_comment = False
    escaped = False

    while pos < len(code):
        ch = code[pos]
        nxt = code[pos + 1] if pos + 1 < len(code) else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
            pos += 1
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                pos += 2
                continue
            pos += 1
            continue
        if escaped:
            escaped = False
            pos += 1
            continue
        if ch == "\\" and (in_single or in_double or in_template):
            escaped = True
            pos += 1
            continue
        if in_single:
            if ch == "'":
                in_single = False
        elif in_double:
            if ch == '"':
                in_double = False
        elif in_template:
            if ch == "`":
                in_template = False
        else:
            if ch == "/" and nxt == "/":
                in_line_comment = True
                pos += 2
                continue
            if ch == "/" and nxt == "*":
                in_block_comment = True
                pos += 2
                continue
            if ch == "'":
                in_single = True
            elif ch == '"':
                in_double = True
            elif ch == "`":
                in_template = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return code[:start_idx] + replacement + code[pos + 1:], True
        pos += 1

    return code, False


def replace_ctx_block_containing(code: str, needle: str, replacement: str) -> tuple[str, bool]:
    """Find the enclosing ctx.save() ... ctx.restore() block containing `needle` and replace it."""
    idx = code.find(needle)
    if idx == -1:
        return code, False

    # Walk backward to the nearest ctx.save(); before needle
    save_idx = code.rfind("    ctx.save();", 0, idx)
    if save_idx == -1:
        save_idx = code.rfind("ctx.save();", 0, idx)
    if save_idx == -1:
        return code, False

    # Include an immediately preceding // comment line if present
    start_idx = save_idx
    line_start = code.rfind("\n", 0, save_idx)
    if line_start != -1:
        prev_line_start = code.rfind("\n", 0, line_start)
        prev_line = code[prev_line_start + 1:line_start]
        if prev_line.strip().startswith("//"):
            start_idx = prev_line_start + 1

    # Walk forward matching nested ctx.save() / ctx.restore()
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
# 1. CSS: COMPACT 2-BOX FEATURE ROW & CLEAN IPAD HEIGHT BUDGET
# =============================================================================
V396_CSS = r'''
/* === v3.9.6 Compact 2-Box Magic & Hit-When-Lit Row + True iPad Fit === */
#bingoFeatureRow .super-box-bg {
  background: linear-gradient(180deg, rgba(30, 27, 75, 0.92) 0%, rgba(59, 7, 100, 0.86) 52%, rgba(12, 10, 9, 0.94) 100%);
  border: 1.5px solid rgba(251, 191, 36, 0.8);
  box-shadow: inset 0 0 14px rgba(139, 92, 246, 0.22), 0 2px 8px rgba(0, 0, 0, 0.4);
}

#bingoFeatureRow .feature-lamp {
  min-height: 0 !important;
  padding-top: 3px !important;
  padding-bottom: 3px !important;
  line-height: 1.1 !important;
}

@media (max-height: 820px) {
  .bingo-card-sizer {
    max-width: clamp(168px, 31dvh, 226px) !important;
  }
  #bingoFeatureRow {
    margin-top: 3px !important;
  }
  #bingoFeatureRow .super-box-bg {
    padding: 4px 5px !important;
  }
}

@media (max-height: 700px) {
  .bingo-card-sizer {
    max-width: clamp(146px, 26dvh, 186px) !important;
  }
  .odds-medallion {
    min-height: 28px !important;
  }
}
'''


def patch_cabinet_css() -> None:
    """Append v3.9.6 compact 2-box feature row & iPad CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.6 Compact 2-Box Magic & Hit-When-Lit Row + True iPad Fit === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + V396_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Added v3.9.6 compact 2-box Super-Odds-themed CSS to cabinet.css")


# =============================================================================
# 2. HTML: REMOVE SUPER ODDS & SPREAD COMPACT 2-BOX MAGIC + HIT WHEN LIT
# =============================================================================
def patch_index_html() -> None:
    """Bump to v3.9.6 and replace #bingoFeatureRow with the sleek 2-box indigo-purple layout."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.6", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.6", html)

    feat_idx = html.find('id="bingoFeatureRow"')
    div_open = html.rfind("<div", 0, feat_idx) if feat_idx != -1 else -1
    bounds = find_balanced_div_bounds(html, div_open) if div_open != -1 else None

    if bounds:
        s, e = bounds
        old_row = html[s:e]

        # Dynamically preserve the exact ID of the "TURN KNOBS NOW" / "ROTATE SQUARES NOW" lamp
        knobs_id = "lampRotateNow"
        knobs_m = re.search(r'id="(lamp(?:Knobs|RotateNow|TurnKnobs)[^"]*)"', old_row)
        if knobs_m:
            knobs_id = knobs_m.group(1)

        new_feature_row = f'''<div id="bingoFeatureRow" class="mt-1.5 grid grid-cols-12 gap-1.5 shrink-0">
          <!-- Hidden compatibility payout spans (odds are shown on the 1X-8X side wings) -->
          <span id="pay5" class="hidden">75 CR</span>
          <span id="pay4" class="hidden">16 CR</span>
          <span id="pay3" class="hidden">4 CR</span>

          <!-- LEFT BOX (7 cols): MAGIC LINES / MAGIC SQUARES with Super Odds indigo-purple glass look -->
          <div class="col-span-7 super-box-bg rounded-lg p-1.5 flex flex-col justify-between gap-1">
            <div class="grid grid-cols-12 gap-1 items-stretch">
              <div id="lampMagicTitle" class="col-span-6 feature-lamp rounded px-1.5 py-1 text-center font-oswald font-bold text-xs tracking-wider">MAGIC LINES</div>
              <div id="lampBefore4" class="col-span-3 feature-lamp rounded px-1 py-1 text-center font-oswald font-bold text-[10px]">BEFORE 4TH</div>
              <div id="lampBefore5" class="col-span-3 feature-lamp rounded px-1 py-1 text-center font-oswald font-bold text-[10px]">BEFORE 5TH</div>
            </div>
            <div id="{knobs_id}" class="feature-lamp rounded px-2 py-1 text-center font-oswald font-bold text-[11px] tracking-wider">TURN KNOBS NOW</div>
          </div>

          <!-- RIGHT BOX (5 cols): HIT WHEN LIT with matching Super Odds indigo-purple glass look -->
          <div class="col-span-5 super-box-bg rounded-lg p-1.5 flex flex-col justify-between gap-1">
            <div class="font-oswald text-[10px] tracking-widest text-amber-300 font-bold text-center leading-none">★ HIT WHEN LIT ★</div>
            <div class="grid grid-cols-2 gap-1 flex-1 items-stretch">
              <div id="lampSpot25" class="feature-lamp rounded px-1 py-1 text-center font-oswald font-bold text-[11px] flex items-center justify-center">★ SPOTS 25</div>
              <div id="lampSpot10" class="feature-lamp rounded px-1 py-1 text-center font-oswald font-bold text-[11px] flex items-center justify-center">★ SPOTS 10</div>
            </div>
          </div>
        </div>'''

        html = html[:s] + new_feature_row + html[e:]
        print(f"  [OK] Replaced #bingoFeatureRow with sleek 2-box Super-Odds-styled row (kept #{knobs_id})")
    else:
        print("  [WARN] Could not locate #bingoFeatureRow in index.html", file=sys.stderr)

    write_text("index.html", html)


# =============================================================================
# 3. PHYSICS.JS: REAL startEditPlunger() & releaseEditPlunger() FOR EDIT MODE
# =============================================================================
EDIT_PLUNGER_METHODS_JS = r'''
  // v3.9.6 Dedicated Live Plunger Pull & Launch while inside 🛠️ EDIT Mode
  let editPlungerTimer = null;

  function startEditPlunger() {
    if (!table) return false;
    const g = table.geometry;
    const effLaneX = Math.max(g.LANE_X || 420, 420);
    // Load a live ball into the shooter lane ready to pull & launch
    ball.active = true;
    ball.inLane = true;
    ball.heldByEditor = false;
    ball.onRamp = null;
    ball.x = (effLaneX + 3 + 446) / 2;
    ball.y = g.PF_H - 96;
    ball.vx = 0;
    ball.vy = 0;
    ball.stuckTimer = 0;
    plungerPull = 0.04;

    if (editPlungerTimer) clearInterval(editPlungerTimer);
    editPlungerTimer = setInterval(() => {
      plungerPull = Math.min(1.0, plungerPull + 0.024);
    }, 16);
    return true;
  }

  function releaseEditPlunger() {
    if (editPlungerTimer) {
      clearInterval(editPlungerTimer);
      editPlungerTimer = null;
    }
    if (!table || !ball.active || !ball.inLane) {
      plungerPull = 0;
      return false;
    }
    const power = Math.max(0.22, plungerPull);
    plungerPull = 0;
    ball.vx = (Math.random() - 0.5) * 0.15;
    ball.vy = -(10.8 + power * 13.8);
    if (audio.playPlungerRelease) audio.playPlungerRelease(power);
    else if (audio.playRelayClick) audio.playRelayClick(1.25);
    return true;
  }
'''


def patch_physics_js() -> None:
    """Inject startEditPlunger() & releaseEditPlunger() into www/js/engine/physics.js."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "function startEditPlunger()" not in code:
        anchor = "  function holdTestBallAt("
        if anchor not in code:
            anchor = "  function dropLiveTestBallAt("
        if anchor in code:
            code = code.replace(anchor, EDIT_PLUNGER_METHODS_JS.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Added startEditPlunger() & releaseEditPlunger() to physics.js")
        else:
            print("  [WARN] Could not locate test-ball anchor in physics.js", file=sys.stderr)
    else:
        print("  [OK] startEditPlunger() already present in physics.js")

    if "startEditPlunger," not in code:
        code = code.replace(
            "dropLiveTestBallAt,",
            "startEditPlunger,\n    releaseEditPlunger,\n    dropLiveTestBallAt,",
            1,
        )
        print("  [OK] Exported startEditPlunger & releaseEditPlunger in physics.js")

    write_text(rel, code)


# =============================================================================
# 4. RENDERER.JS: FIX 95° THICK RUBBER DONUT & 3D COLORED SLINGSHOT COVERS
# =============================================================================
TILTED_THICK_DONUT_RENDER_JS = r'''    // Authentic Frame-Mounted Sideways Rubber Donut Bumper — Thicker & Tilted 95° Outward (v3.9.6)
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
    const donutW = 13.8 + (1 - softness) * 1.4;
    const donutH = Math.max(7.6, 10.6 - compress);
    const donutY = 4.0 - compress * 0.4;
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
    ctx.arc(0, donutY, 2.0, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#2d343b';
    ctx.lineWidth = 1.0;
    const screwAngle = (1 - softness) * Math.PI * 1.5;
    ctx.save();
    ctx.translate(0, donutY);
    ctx.rotate(screwAngle);
    ctx.beginPath();
    ctx.moveTo(-1.3, 0);
    ctx.lineTo(1.3, 0);
    ctx.stroke();
    ctx.restore();

    ctx.restore();'''


SLINGSHOT_3D_COVER_DRAW_JS = r'''    for (const sl of physics.slingshots) {
      // 3D Molded Acrylic Slingshot Cover Plate w/ Corner Hex Screws & Color Cycling (v3.9.6)
      const styleId = sl.coverStyle || 'classic';
      const th = table.customTheme || null;
      let cTop = '#e03124', cBot = '#8f1410', rimCol = '#faf0d2', stripeCol = '#ffe36e';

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
      }

      const cxS = (sl.ax + sl.bx + sl.cx) / 3;
      const cyS = (sl.ay + sl.by + sl.cy) / 3;
      const minX = Math.min(sl.ax, sl.bx, sl.cx);
      const maxX = Math.max(sl.ax, sl.bx, sl.cx);
      const minY = Math.min(sl.ay, sl.by, sl.cy);
      const maxY = Math.max(sl.ay, sl.by, sl.cy);

      ctx.save();
      // 1. 3D Elevated Drop Shadow cast onto playfield
      ctx.fillStyle = 'rgba(0, 0, 0, 0.44)';
      ctx.beginPath();
      ctx.moveTo(sl.ax + 3, sl.ay + 4.5);
      ctx.lineTo(sl.bx + 3, sl.by + 4.5);
      ctx.lineTo(sl.cx + 3, sl.cy + 4.5);
      ctx.closePath();
      ctx.fill();

      // 2. White/cream rubber ring base stretched around the 3 corner posts
      ctx.lineJoin = 'round';
      ctx.lineWidth = 7.6;
      ctx.strokeStyle = sl.flash > 0.1 ? '#ffffff' : rimCol;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.stroke();

      // 3. 3D Molded Acrylic Cover Plate gradient fill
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

      // 4. Inner beveled acrylic sheen, retro pinstripe & star emblem
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.clip();

      const sheenGrad = ctx.createLinearGradient(sl.ax, sl.ay, sl.bx, sl.by);
      sheenGrad.addColorStop(0, 'rgba(255, 255, 255, 0.36)');
      sheenGrad.addColorStop(0.45, 'rgba(255, 255, 255, 0.06)');
      sheenGrad.addColorStop(1, 'rgba(0, 0, 0, 0.24)');
      ctx.fillStyle = sheenGrad;
      ctx.fillRect(minX - 6, minY - 6, (maxX - minX) + 12, (maxY - minY) + 12);

      ctx.strokeStyle = stripeCol;
      ctx.globalAlpha = 0.78;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(sl.ax + (cxS - sl.ax) * 0.28, sl.ay + (cyS - sl.ay) * 0.28);
      ctx.lineTo(sl.bx + (cxS - sl.bx) * 0.28, sl.by + (cyS - sl.by) * 0.28);
      ctx.stroke();

      ctx.fillStyle = stripeCol;
      ctx.globalAlpha = 0.88;
      drawStarOn(ctx, cxS, cyS, 5, 5.2, 2.3);
      ctx.fill();
      ctx.restore();

      // 5. Crisp dark acrylic bevel edge
      ctx.strokeStyle = 'rgba(18, 10, 8, 0.65)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.stroke();

      // 6. 3 Chrome corner hex screws anchoring the 3D cover plate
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
    """Install the thicker 95° tilted left rubber donut and 3D colored slingshot covers reliably."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace upper-left rubber donut block by locating 'const stopperX ='
    code, ok_donut = replace_ctx_block_containing(
        code,
        "const stopperX =",
        TILTED_THICK_DONUT_RENDER_JS,
    )
    if ok_donut:
        print("  [OK] Upgraded upper-left rubber donut to thicker 95° outward-tilted angle in renderer.js")
    else:
        print("  [WARN] Could not locate 'const stopperX =' block in renderer.js", file=sys.stderr)

    # 2. Replace physics.slingshots draw loop using balanced curly braces
    sling_idx = code.find("for (const sl of physics.slingshots)")
    if sling_idx != -1:
        line_start = code.rfind("\n", 0, sling_idx) + 1
        code, ok_sling = replace_balanced_braces(code, line_start, SLINGSHOT_3D_COVER_DRAW_JS)
        if ok_sling:
            print("  [OK] Upgraded physics.slingshots to 3D molded acrylic cover plates w/ color cycling in renderer.js")
        else:
            print("  [WARN] Balanced-brace replacement failed for physics.slingshots in renderer.js", file=sys.stderr)
    else:
        print("  [WARN] Could not locate 'for (const sl of physics.slingshots)' in renderer.js", file=sys.stderr)

    write_text(rel, code)


# =============================================================================
# 5. TABLEEDITOR.JS: WIRE 🚀 PULL & LAUNCH TO REAL startEditPlunger/releaseEditPlunger
# =============================================================================
FIXED_EDIT_LAUNCH_JS = r'''  // 🚀 PULL & LAUNCH Button inside Edit Mode: hold to pull real plunger, release to fire live ball!
  const edLaunchBtn = document.getElementById('edLaunchBtn');
  if (edLaunchBtn) {
    let edLaunching = false;
    const startEdPull = (e) => {
      e.preventDefault();
      audio.ensureContext();
      edLaunching = true;
      if (physics.startEditPlunger) physics.startEditPlunger();
      edLaunchBtn.textContent = '🚀 PULLING...';
    };
    const endEdPull = (e) => {
      if (!edLaunching) return;
      if (e) e.preventDefault();
      edLaunching = false;
      if (physics.releaseEditPlunger) physics.releaseEditPlunger();
      edLaunchBtn.textContent = '🚀 PULL & LAUNCH';
      backglass.setStatus('Launched live test ball from shooter lane!');
    };
    edLaunchBtn.addEventListener('pointerdown', startEdPull);
    edLaunchBtn.addEventListener('pointerup', endEdPull);
    edLaunchBtn.addEventListener('pointerleave', endEdPull);
    edLaunchBtn.addEventListener('pointercancel', endEdPull);
    window.addEventListener('pointerup', endEdPull);
  }'''


def patch_table_editor_js() -> None:
    """Update #edLaunchBtn wiring in tableEditor.js to call physics.startEditPlunger / releaseEditPlunger."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    launch_idx = code.find("const edLaunchBtn = document.getElementById('edLaunchBtn');")
    if launch_idx != -1:
        # Include preceding comment line if present
        line_start = code.rfind("\n", 0, launch_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        if_idx = code.find("if (edLaunchBtn)", launch_idx)
        if if_idx != -1:
            code, ok_launch = replace_balanced_braces(code, line_start, FIXED_EDIT_LAUNCH_JS)
            if ok_launch:
                print("  [OK] Rewired 🚀 PULL & LAUNCH in tableEditor.js to real physics.startEditPlunger()")
            else:
                print("  [WARN] Could not replace if (edLaunchBtn) block in tableEditor.js", file=sys.stderr)
    else:
        print("  [WARN] Could not locate #edLaunchBtn in tableEditor.js", file=sys.stderr)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.6 — Fix Edit Pull, 3D Sling Colors, 95° Donut & Compact 2-Box iPad Layout...")
    patch_cabinet_css()
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.6! Now run:")
    print('  ./Deploy.sh push "v3.9.6: Fix Edit Pull, 3D Sling colors, 95-deg donut & compact 2-box iPad layout"')


if __name__ == "__main__":
    main()