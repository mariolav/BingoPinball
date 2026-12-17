#!/usr/bin/env python3
"""
v3.9.11 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Moldable 1 / 2 / 3-Target Standup Banks in a 3D Acrylic Housing:
     - 4 draggable corner handles (just like the Bottom Apron Cover):
         * 2 yellow front corners (FL, FR): aim & size the active target face
           in any direction at will.
         * 2 purple back corners (BR, BL): mold the housing flush to any wall.
     - Drag the housing body to move all 4 corners + its text label together.
     - 🎯 1/2/3 button in the Edit Inspector switches between 1, 2, or 3 targets
       inside the housing (each target disc flashes & scores independently).
     - 3D Molded Acrylic Cover Plate (like the Slingshot) with chrome corner
       hex bolts & 🎨 COVER color cycling (CLASSIC, MATCH, AMBER, CYAN, RUBY,
       EMERALD), plus ↻ ROT / R key rotation and C key target disc color cycle.
  2. Non-Bouncy Standup Target Physics:
     - Removes the solenoid pop-kick and uses a crisp, realistic damped
       leaf-switch target rebound (~1.34) on both target discs & housing walls.
  3. Fixes Moving Text Labels:
     - Keeps su.x/su.y synced to the live housing centroid and draws labels
       directly beneath the live bounding box (hiding cleanly while dragging).
  4. Multi-Colored Backlit Twinkling Stars on the Pinball Backglass:
     - 14 crisp jewel-toned stars (Gold, Cyan, Ruby, Emerald, Magenta, Amber)
       animated smoothly via GPU CSS keyframes (zero CPU lag).
  5. Bumps version badge and cache-busters in www/index.html to v3.9.11.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3911.py
  python3 patch_v3911.py && ./Deploy.sh push "v3.9.11: Moldable 1/2/3-target standup banks, non-bouncy targets, moving labels & multi-color glass stars"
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


# =============================================================================
# 1. CSS: MULTI-COLOR BACKLIT TWINKLING STARS ON THE PINBALL GLASS
# =============================================================================
GLASS_STARS_CSS = r'''
/* === v3.9.11 Multi-Colored Backlit Twinkling Stars on the Pinball Glass === */
#glassStarLights {
  position: absolute;
  inset: 0;
  pointer-events: none;
  z-index: 1;
  overflow: hidden;
}

.glass-star {
  position: absolute;
  font-size: var(--gs-size, 15px);
  line-height: 1;
  color: var(--gs-color, #ffe066);
  text-shadow:
    0 0 6px var(--gs-color, #ffe066),
    0 0 14px var(--gs-color, #ffe066),
    0 0 22px rgba(255, 255, 255, 0.55);
  opacity: 0.28;
  transform: scale(0.84) rotate(0deg);
  animation: glassStarTwinkle var(--gs-dur, 2.8s) ease-in-out var(--gs-delay, 0s) infinite;
  will-change: opacity, transform;
}

@keyframes glassStarTwinkle {
  0%, 100% {
    opacity: 0.24;
    transform: scale(0.82) rotate(-6deg);
  }
  48% {
    opacity: 0.96;
    transform: scale(1.18) rotate(8deg);
  }
  60% {
    opacity: 0.72;
    transform: scale(1.04) rotate(4deg);
  }
}

.backglass-panel.tilted #glassStarLights .glass-star {
  animation: none !important;
  opacity: 0.08 !important;
  text-shadow: none !important;
}
'''


def patch_cabinet_css() -> None:
    """Append v3.9.11 multi-colored glass star lights CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.11 Multi-Colored Backlit Twinkling Stars on the Pinball Glass === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + GLASS_STARS_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Added multi-colored backlit glass stars CSS to cabinet.css")


# =============================================================================
# 2. HTML: BUMP v3.9.11, ADD 🎯 1/2/3 TARGET COUNT BUTTON & MULTI-COLOR GLASS STARS
# =============================================================================
GLASS_STARS_HTML = r'''
      <!-- v3.9.11 Multi-Colored Backlit Twinkling Stars on the Pinball Glass -->
      <div id="glassStarLights" aria-hidden="true">
        <span class="glass-star" style="top:10%;left:5%;--gs-color:#ffd84d;--gs-size:15px;--gs-dur:2.4s;--gs-delay:0.0s;">★</span>
        <span class="glass-star" style="top:11%;right:6%;--gs-color:#38e8ff;--gs-size:16px;--gs-dur:2.9s;--gs-delay:0.5s;">✦</span>
        <span class="glass-star" style="top:22%;left:3%;--gs-color:#ff4d6d;--gs-size:13px;--gs-dur:2.2s;--gs-delay:1.1s;">★</span>
        <span class="glass-star" style="top:24%;right:3%;--gs-color:#34e87a;--gs-size:14px;--gs-dur:3.1s;--gs-delay:0.3s;">★</span>
        <span class="glass-star" style="top:37%;left:4%;--gs-color:#e879f9;--gs-size:16px;--gs-dur:2.6s;--gs-delay:0.9s;">✦</span>
        <span class="glass-star" style="top:39%;right:4%;--gs-color:#ff9f43;--gs-size:15px;--gs-dur:2.5s;--gs-delay:1.4s;">★</span>
        <span class="glass-star" style="top:52%;left:3%;--gs-color:#38e8ff;--gs-size:14px;--gs-dur:3.0s;--gs-delay:0.2s;">★</span>
        <span class="glass-star" style="top:54%;right:3%;--gs-color:#ffd84d;--gs-size:16px;--gs-dur:2.3s;--gs-delay:1.7s;">✦</span>
        <span class="glass-star" style="top:66%;left:5%;--gs-color:#34e87a;--gs-size:15px;--gs-dur:2.7s;--gs-delay:0.8s;">★</span>
        <span class="glass-star" style="top:67%;right:5%;--gs-color:#ff4d6d;--gs-size:14px;--gs-dur:2.4s;--gs-delay:1.3s;">★</span>
        <span class="glass-star" style="top:17%;left:26%;--gs-color:#e879f9;--gs-size:12px;--gs-dur:3.2s;--gs-delay:0.6s;">✦</span>
        <span class="glass-star" style="top:17%;right:26%;--gs-color:#ff9f43;--gs-size:12px;--gs-dur:2.8s;--gs-delay:1.5s;">✦</span>
        <span class="glass-star" style="top:79%;left:7%;--gs-color:#ffd84d;--gs-size:14px;--gs-dur:2.5s;--gs-delay:0.4s;">✦</span>
        <span class="glass-star" style="top:79%;right:7%;--gs-color:#38e8ff;--gs-size:14px;--gs-dur:2.9s;--gs-delay:1.2s;">★</span>
      </div>'''


def patch_index_html() -> None:
    """Bump to v3.9.11, add 🎯 1/2/3 button in Edit Inspector & #glassStarLights on Backglass."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.11", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.11", html)

    # 1. Add 🎯 1/2/3 Target Count button right after #edRotateBtn
    if 'id="edStandupCountBtn"' not in html:
        count_btn = (
            '\n            <button type="button" id="edStandupCountBtn" disabled '
            'title="Cycle 1, 2, or 3 Standup Targets inside this Moldable Housing" '
            'class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-amber-200 border border-amber-400/60 disabled:opacity-35 hover:brightness-110">'
            '🎯 2 TGT</button>'
        )
        anchor = 'id="edRotateBtn"'
        idx = html.find(anchor)
        if idx != -1:
            end_btn = html.find("</button>", idx)
            if end_btn != -1:
                insert_at = end_btn + len("</button>")
                html = html[:insert_at] + count_btn + html[insert_at:]
                print("  [OK] Added 🎯 2 TGT (1/2/3 target count) button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate #edRotateBtn in index.html", file=sys.stderr)
    else:
        print("  [OK] #edStandupCountBtn already present in index.html")

    # 2. Add #glassStarLights right after #backglassArtCanvas inside #backglassPanel
    if 'id="glassStarLights"' not in html:
        canvas_anchor = '<canvas id="backglassArtCanvas" class="absolute inset-0 w-full h-full pointer-events-none z-0 opacity-65"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + GLASS_STARS_HTML, 1)
            print("  [OK] Added #glassStarLights (14 multi-colored backlit stars) to #backglassPanel in index.html")
        else:
            bg_idx = html.find('id="backglassPanel"')
            if bg_idx != -1:
                tag_end = html.find(">", bg_idx)
                html = html[:tag_end + 1] + GLASS_STARS_HTML + html[tag_end + 1:]
                print("  [OK] Added #glassStarLights inside #backglassPanel in index.html")
            else:
                print("  [WARN] Could not locate #backglassPanel in index.html", file=sys.stderr)
    else:
        print("  [OK] #glassStarLights already present in index.html")

    write_text("index.html", html)


# =============================================================================
# 3. PHYSICS.JS: NON-BOUNCY MOLDABLE 1/2/3-TARGET STANDUP BANK COLLISION
# =============================================================================
NEW_SYNC_STANDUPS_JS = r'''  // v3.9.11 Normalize any Standup Bank into a 4-point moldable housing [FL, FR, BR, BL] + 1/2/3 targets
  function buildDefaultStandupPts(su) {
    const cx = Number.isFinite(su.x) ? su.x : 214;
    const cy = Number.isFinite(su.y) ? su.y : 300;
    const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
    const r = su.r || 10;
    const halfW = count === 1 ? r * 1.45 : (count === 2 ? r * 2.35 : r * 3.25);
    const frontD = r * 0.55;
    const backD = r * 1.05;
    const rot = su.rot || 0;
    const cos = Math.cos(rot);
    const sin = Math.sin(rot);
    const rotPt = (lx, ly) => ({
      x: Math.round((cx + lx * cos - ly * sin) * 10) / 10,
      y: Math.round((cy + lx * sin + ly * cos) * 10) / 10
    });
    // [0]=FL, [1]=FR (active target face), [2]=BR, [3]=BL (wall-molding back edge)
    return [
      rotPt(-halfW, frontD),
      rotPt(halfW, frontD),
      rotPt(halfW * 0.92, -backD),
      rotPt(-halfW * 0.92, -backD)
    ];
  }

  function getStandupDiscs(su) {
    const pts = su.pts;
    const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
    const p0 = pts[0];
    const p1 = pts[1];
    const cx = (pts[0].x + pts[1].x + pts[2].x + pts[3].x) / 4;
    const cy = (pts[0].y + pts[1].y + pts[2].y + pts[3].y) / 4;
    const fx = p1.x - p0.x;
    const fy = p1.y - p0.y;
    const fLen = Math.hypot(fx, fy) || 1;
    let nx = -fy / fLen;
    let ny = fx / fLen;
    const mx = (p0.x + p1.x) / 2;
    const my = (p0.y + p1.y) / 2;
    if ((mx - cx) * nx + (my - cy) * ny < 0) {
      nx = -nx;
      ny = -ny;
    }
    const discR = Math.max(5.5, Math.min((su.r || 10) * 0.78, (fLen / (count * 2.35))));
    const discs = [];
    for (let k = 0; k < count; k++) {
      const t = (k + 0.5) / count;
      discs.push({
        x: p0.x + fx * t + nx * (discR * 0.42),
        y: p0.y + fy * t + ny * (discR * 0.42),
        r: discR,
        nx,
        ny
      });
    }
    return discs;
  }

  function syncStandupTargets(g) {
    standupTargets.length = 0;
    for (const su of (g?.standupTargets || [])) {
      const pts = (Array.isArray(su.pts) && su.pts.length === 4)
        ? su.pts.map(p => ({ x: p.x, y: p.y }))
        : buildDefaultStandupPts(su);
      const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
      const cx = (pts[0].x + pts[1].x + pts[2].x + pts[3].x) / 4;
      const cy = (pts[0].y + pts[1].y + pts[2].y + pts[3].y) / 4;
      standupTargets.push({
        ...su,
        x: cx,
        y: cy,
        count,
        pts,
        flash: 0,
        discFlashes: [0, 0, 0],
        cooldown: 0
      });
    }
  }'''


NON_BOUNCY_STANDUP_COLLISION_JS = r'''        // v3.9.11 Moldable 1/2/3-Target Standup Banks (realistic damped target rebound — NOT bouncy!)
        for (const su of standupTargets) {
          const pts = su.pts;
          if (!pts || pts.length !== 4) continue;
          const discs = getStandupDiscs(su);
          let hitTarget = false;

          // 1. Check the 1, 2, or 3 front target discs first (soft damped leaf-switch target rebound)
          for (let k = 0; k < discs.length; k++) {
            const dObj = discs[k];
            const dx = ball.x - dObj.x;
            const dy = ball.y - dObj.y;
            const dist = Math.hypot(dx, dy);
            const minD = g.BALL_R + dObj.r;
            if (dist < minD && dist > 0.001) {
              const nx = dx / dist;
              const ny = dy / dist;
              ball.x = dObj.x + nx * (minD + 0.35);
              ball.y = dObj.y + ny * (minD + 0.35);
              const dot = ball.vx * nx + ball.vy * ny;
              if (dot < 0) {
                // Realistic non-bouncy standup target absorption (no solenoid kick!)
                ball.vx -= 1.34 * dot * nx;
                ball.vy -= 1.34 * dot * ny;
              }
              if (!state.tilted && su.cooldown <= 0) {
                su.cooldown = 0.16;
                su.flash = 1.0;
                if (su.discFlashes) su.discFlashes[k] = 1.0;
                const ptsAward = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
                if (audio.playDropTarget) audio.playDropTarget();
                else audio.playPostThud(0.55);
                if (onPinballEvent) onPinballEvent({ type: 'standup', points: ptsAward, x: dObj.x, y: dObj.y });
              }
              hitTarget = true;
              break;
            }
          }

          // 2. Solid 4-edge molded housing collision (ball never passes through sides or back!)
          if (!hitTarget) {
            for (let ei = 0; ei < 4; ei++) {
              const a = pts[ei];
              const b = pts[(ei + 1) % 4];
              const vx = b.x - a.x;
              const vy = b.y - a.y;
              const lenSq = vx * vx + vy * vy;
              if (lenSq < 0.001) continue;
              let t = ((ball.x - a.x) * vx + (ball.y - a.y) * vy) / lenSq;
              t = Math.max(0, Math.min(1, t));
              const qx = a.x + t * vx;
              const qy = a.y + t * vy;
              const dx = ball.x - qx;
              const dy = ball.y - qy;
              const dist = Math.hypot(dx, dy);
              const minD = g.BALL_R + 1.8;
              if (dist < minD && dist > 0.001) {
                const nx = dx / dist;
                const ny = dy / dist;
                ball.x = qx + nx * (minD + 0.35);
                ball.y = qy + ny * (minD + 0.35);
                const dot = ball.vx * nx + ball.vy * ny;
                if (dot < 0) {
                  ball.vx -= 1.30 * dot * nx;
                  ball.vy -= 1.30 * dot * ny;
                  if (ei === 0 && !state.tilted && su.cooldown <= 0) {
                    // Front housing face hit between discs still scores the nearest disc
                    su.cooldown = 0.16;
                    su.flash = 1.0;
                    const nearK = Math.min(discs.length - 1, Math.floor(t * discs.length));
                    if (su.discFlashes) su.discFlashes[nearK] = 1.0;
                    const ptsAward = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
                    if (audio.playDropTarget) audio.playDropTarget();
                    else audio.playPostThud(0.55);
                    if (onPinballEvent) onPinballEvent({ type: 'standup', points: ptsAward, x: qx, y: qy });
                  } else if (Math.abs(dot) > 0.6) {
                    audio.playPostThud(Math.min(0.65, Math.abs(dot) / 8));
                  }
                }
              }
            }
          }
        }'''


def patch_physics_js() -> None:
    """Upgrade Standup Targets in physics.js to non-bouncy 1/2/3-target moldable 4-corner banks."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Replace syncStandupTargets(g) with v3.9.11 moldable 4-point version
    sync_idx = code.find("function syncStandupTargets(g)")
    if sync_idx != -1:
        line_start = code.rfind("\n", 0, sync_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        code, ok_sync = replace_balanced_braces(code, line_start, NEW_SYNC_STANDUPS_JS)
        if ok_sync:
            print("  [OK] Upgraded syncStandupTargets(g) to 4-point moldable 1/2/3-target banks in physics.js")
        else:
            print("  [ERROR] Could not replace syncStandupTargets(g) in physics.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [ERROR] Could not locate syncStandupTargets(g) in physics.js", file=sys.stderr)
        sys.exit(1)

    # 2. Decay per-disc flashes alongside su.flash
    old_decay = "      su.flash = Math.max(0, su.flash - dt * 4.5);\n      su.cooldown = Math.max(0, su.cooldown - dt);"
    new_decay = (
        "      su.flash = Math.max(0, su.flash - dt * 4.5);\n"
        "      su.cooldown = Math.max(0, su.cooldown - dt);\n"
        "      if (su.discFlashes) {\n"
        "        for (let k = 0; k < su.discFlashes.length; k++) su.discFlashes[k] = Math.max(0, su.discFlashes[k] - dt * 4.5);\n"
        "      }"
    )
    if old_decay in code:
        code = code.replace(old_decay, new_decay, 1)

    # 3. Replace v3.9.10 bouncy collision loop with v3.9.11 non-bouncy 1/2/3-target + 4-edge housing collision
    col_marker = "// v3.9.10 Standup Targets live collision"
    col_idx = code.find(col_marker)
    if col_idx == -1:
        col_marker = "// v3.9.11 Moldable 1/2/3-Target Standup Banks"
        col_idx = code.find(col_marker)
    if col_idx != -1:
        line_start = code.rfind("\n", 0, col_idx) + 1
        for_idx = code.find("for (const su of standupTargets)", col_idx)
        if for_idx != -1:
            code, ok_col = replace_balanced_braces(code, line_start, NON_BOUNCY_STANDUP_COLLISION_JS)
            if ok_col:
                print("  [OK] Replaced bouncy standup collision with realistic non-bouncy 1/2/3-target bank physics")
            else:
                print("  [ERROR] Could not replace standupTargets collision loop in physics.js", file=sys.stderr)
                sys.exit(1)
    else:
        print("  [ERROR] Could not locate v3.9.10 standupTargets collision block in physics.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


# =============================================================================
# 4. RENDERER.JS: 3D MOLDED ACRYLIC STANDUP HOUSING + 1/2/3 TARGET DISCS + MOVING LABEL
# =============================================================================
MOLDABLE_3D_STANDUP_RENDER_JS = r'''    // Moldable 1/2/3-Target Standup Banks in 3D Acrylic Housing (v3.9.11)
    for (const su of (physics.standupTargets || [])) {
      const pts = su.pts;
      if (!pts || pts.length !== 4) continue;
      const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
      const p0 = pts[0], p1 = pts[1], p2 = pts[2], p3 = pts[3];
      const cxH = (p0.x + p1.x + p2.x + p3.x) / 4;
      const cyH = (p0.y + p1.y + p2.y + p3.y) / 4;
      const minX = Math.min(p0.x, p1.x, p2.x, p3.x);
      const maxX = Math.max(p0.x, p1.x, p2.x, p3.x);
      const minY = Math.min(p0.y, p1.y, p2.y, p3.y);
      const maxY = Math.max(p0.y, p1.y, p2.y, p3.y);

      // Compute outward front normal along target face (p0 -> p1)
      const fx = p1.x - p0.x;
      const fy = p1.y - p0.y;
      const fLen = Math.hypot(fx, fy) || 1;
      let nx = -fy / fLen;
      let ny = fx / fLen;
      const mx = (p0.x + p1.x) / 2;
      const my = (p0.y + p1.y) / 2;
      if ((mx - cxH) * nx + (my - cyH) * ny < 0) {
        nx = -nx;
        ny = -ny;
      }

      // Resolve 3D Acrylic Cover Plate palette (just like Slingshot!)
      const styleId = su.coverStyle || 'classic';
      const th = table.customTheme || null;
      let cTop = '#e03124', cBot = '#7f110d', rimCol = '#faf0d2', stripeCol = '#ffe36e';
      if (styleId === 'match' && th) {
        cTop = th.bodyMid || '#7c3aed';
        cBot = th.bodyTop || '#3b0764';
        rimCol = th.accent || '#fde68a';
        stripeCol = th.accent || '#fde68a';
      } else if (styleId === 'amber') {
        cTop = '#fbbf24'; cBot = '#b45309'; rimCol = '#fff7d6'; stripeCol = '#ffffff';
      } else if (styleId === 'cyan') {
        cTop = '#38bdf8'; cBot = '#0369a1'; rimCol = '#e0f2fe'; stripeCol = '#bae6fd';
      } else if (styleId === 'ruby') {
        cTop = '#ef4444'; cBot = '#991b1b'; rimCol = '#fee2e2'; stripeCol = '#fde68a';
      } else if (styleId === 'emerald') {
        cTop = '#34d399'; cBot = '#065f46'; rimCol = '#d1fae5'; stripeCol = '#fef08a';
      }

      const discR = Math.max(5.5, Math.min((su.r || 10) * 0.78, fLen / (count * 2.35)));
      const isLitBank = Boolean(su.lit) || su.flash > 0.1;

      ctx.save();

      // 1. Backlit playfield insert glow rings in front of each standup target disc
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const gx = p0.x + fx * t + nx * (discR * 1.45);
        const gy = p0.y + fy * t + ny * (discR * 1.45);
        if (!state.tilted && (isLitBank || dFlash > 0.08)) {
          const glow = ctx.createRadialGradient(gx, gy, 1.5, gx, gy, discR * 1.6);
          glow.addColorStop(0, dFlash > 0.1 ? 'rgba(255, 255, 220, 0.92)' : 'rgba(255, 225, 110, 0.65)');
          glow.addColorStop(1, 'rgba(255, 180, 40, 0)');
          ctx.fillStyle = glow;
          ctx.beginPath();
          ctx.arc(gx, gy, discR * 1.6, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // 2. 1, 2, or 3 Circular Standup Target Discs projecting cleanly from the front face!
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const dx = p0.x + fx * t + nx * (discR * 0.45);
        const dy = p0.y + fy * t + ny * (discR * 0.45);

        // Leaf-switch backing shadow
        ctx.fillStyle = 'rgba(0, 0, 0, 0.42)';
        ctx.beginPath();
        ctx.arc(dx + 1.5, dy + 2.2, discR + 0.8, 0, Math.PI * 2);
        ctx.fill();

        const fGrad = ctx.createRadialGradient(dx - discR * 0.28, dy - discR * 0.28, 1.2, dx, dy, discR);
        if (dFlash > 0.1) {
          fGrad.addColorStop(0, '#ffffff');
          fGrad.addColorStop(0.55, '#fff5a8');
          fGrad.addColorStop(1, '#ffb703');
        } else {
          fGrad.addColorStop(0, '#fff7c2');
          fGrad.addColorStop(0.55, su.color || '#ffd000');
          fGrad.addColorStop(1, '#9a6200');
        }
        ctx.fillStyle = fGrad;
        ctx.strokeStyle = '#3b2408';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(dx, dy, discR, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Center chrome rivet on each target disc
        ctx.fillStyle = '#d0dbe6';
        ctx.strokeStyle = '#2d353d';
        ctx.lineWidth = 0.85;
        ctx.beginPath();
        ctx.arc(dx, dy, Math.max(1.5, discR * 0.24), 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }

      // 3. 3D Elevated Drop Shadow of the Molded Acrylic Housing Cover
      ctx.fillStyle = 'rgba(0, 0, 0, 0.44)';
      ctx.beginPath();
      ctx.moveTo(p0.x + 2.5, p0.y + 4);
      ctx.lineTo(p1.x + 2.5, p1.y + 4);
      ctx.lineTo(p2.x + 2.5, p2.y + 4);
      ctx.lineTo(p3.x + 2.5, p3.y + 4);
      ctx.closePath();
      ctx.fill();

      // 4. Molded Acrylic Cover Plate base rim & gradient fill
      ctx.lineJoin = 'round';
      ctx.lineWidth = 3.2;
      ctx.strokeStyle = su.flash > 0.1 ? '#ffffff' : rimCol;
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.stroke();

      const hGrad = ctx.createLinearGradient(cxH, minY, cxH, maxY);
      if (su.flash > 0.1) {
        hGrad.addColorStop(0, '#fff7cc');
        hGrad.addColorStop(1, '#ffcf54');
      } else {
        hGrad.addColorStop(0, cTop);
        hGrad.addColorStop(1, cBot);
      }
      ctx.fillStyle = hGrad;
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.fill();

      // 5. Inner glossy acrylic sheen & decorative pinstripe
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.clip();

      const sheen = ctx.createLinearGradient(p0.x, p0.y, p2.x, p2.y);
      sheen.addColorStop(0, 'rgba(255, 255, 255, 0.34)');
      sheen.addColorStop(0.5, 'rgba(255, 255, 255, 0.05)');
      sheen.addColorStop(1, 'rgba(0, 0, 0, 0.25)');
      ctx.fillStyle = sheen;
      ctx.fillRect(minX - 4, minY - 4, (maxX - minX) + 8, (maxY - minY) + 8);

      ctx.strokeStyle = stripeCol;
      ctx.globalAlpha = 0.78;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo((p0.x + p3.x) * 0.5, (p0.y + p3.y) * 0.5);
      ctx.lineTo((p1.x + p2.x) * 0.5, (p1.y + p2.y) * 0.5);
      ctx.stroke();
      ctx.restore();

      // 6. Crisp dark acrylic edge outline & 2 chrome mounting hex bolts inside corners
      ctx.strokeStyle = 'rgba(18, 10, 8, 0.72)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.stroke();

      const boltL = { x: p0.x * 0.25 + p3.x * 0.55 + cxH * 0.2, y: p0.y * 0.25 + p3.y * 0.55 + cyH * 0.2 };
      const boltR = { x: p1.x * 0.25 + p2.x * 0.55 + cxH * 0.2, y: p1.y * 0.25 + p2.y * 0.55 + cyH * 0.2 };
      for (const b of [boltL, boltR]) {
        ctx.fillStyle = '#e2e8f0';
        ctx.strokeStyle = '#27303a';
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        ctx.arc(b.x, b.y, 2.7, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#64748b';
        ctx.beginPath();
        ctx.arc(b.x, b.y, 0.95, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.restore();
    }'''


def patch_renderer_js() -> None:
    """Upgrade Standup Target renderer to 3D Molded Acrylic 1/2/3-Target Banks & fix moving labels."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace Standup Targets draw loop in renderer.js
    su_idx = code.find("for (const su of (physics.standupTargets || []))")
    if su_idx != -1:
        line_start = code.rfind("\n", 0, su_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        code, ok_su = replace_balanced_braces(code, line_start, MOLDABLE_3D_STANDUP_RENDER_JS)
        if ok_su:
            print("  [OK] Upgraded Standup Targets to 3D Molded Acrylic 1/2/3-Target Banks in renderer.js")
        else:
            print("  [ERROR] Could not replace standupTargets draw loop in renderer.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [ERROR] Could not locate physics.standupTargets draw loop in renderer.js", file=sys.stderr)
        sys.exit(1)

    # 2. Fix Standup Target moving label: compute live (cx, maxY + 6) from pts so text NEVER stays behind!
    old_su_lbl = (
        "    for (const su of (gLive.standupTargets || [])) {\n"
        "      if (su.label) drawElementLabel(su.label, su.x, su.y + (su.r || 11) + 7, dragItem === su);\n"
        "    }"
    )
    new_su_lbl = (
        "    for (const su of (gLive.standupTargets || [])) {\n"
        "      if (!su.label) continue;\n"
        "      let lx = su.x;\n"
        "      let ly = su.y + (su.r || 11) + 7;\n"
        "      if (Array.isArray(su.pts) && su.pts.length === 4) {\n"
        "        lx = (su.pts[0].x + su.pts[1].x + su.pts[2].x + su.pts[3].x) / 4;\n"
        "        ly = Math.max(su.pts[0].y, su.pts[1].y, su.pts[2].y, su.pts[3].y) + 8;\n"
        "      }\n"
        "      drawElementLabel(su.label, lx, ly, dragItem === su);\n"
        "    }"
    )
    if old_su_lbl in code:
        code = code.replace(old_su_lbl, new_su_lbl, 1)
        print("  [OK] Fixed Standup Bank moving label to track live 4-corner bounding box in renderer.js")

    write_text(rel, code)


# =============================================================================
# 5. TABLEEDITOR.JS: 4-CORNER MOLDING, 1/2/3 TARGETS, 3D COVER COLOR & MOVING LABELS
# =============================================================================
STANDUP_EDITOR_HELPERS_JS = r'''
  // v3.9.11 Moldable 1/2/3-Target Standup Bank Geometry Helpers (4 corners: FL, FR, BR, BL)
  function ensureStandupPts(su) {
    if (!su) return [];
    if (Array.isArray(su.pts) && su.pts.length === 4) return su.pts;
    const cx = Number.isFinite(su.x) ? su.x : 214;
    const cy = Number.isFinite(su.y) ? su.y : 300;
    const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
    const r = su.r || 10;
    const halfW = count === 1 ? r * 1.45 : (count === 2 ? r * 2.35 : r * 3.25);
    const frontD = r * 0.55;
    const backD = r * 1.05;
    const rot = su.rot || 0;
    const cos = Math.cos(rot);
    const sin = Math.sin(rot);
    const rotPt = (lx, ly) => ({
      x: Math.round((cx + lx * cos - ly * sin) * 10) / 10,
      y: Math.round((cy + lx * sin + ly * cos) * 10) / 10
    });
    su.count = count;
    su.pts = [
      rotPt(-halfW, frontD),
      rotPt(halfW, frontD),
      rotPt(halfW * 0.92, -backD),
      rotPt(-halfW * 0.92, -backD)
    ];
    syncStandupCenter(su);
    return su.pts;
  }

  function syncStandupCenter(su) {
    if (!su || !Array.isArray(su.pts) || su.pts.length !== 4) return;
    su.x = Math.round((su.pts[0].x + su.pts[1].x + su.pts[2].x + su.pts[3].x) / 4);
    su.y = Math.round((su.pts[0].y + su.pts[1].y + su.pts[2].y + su.pts[3].y) / 4);
  }

  function pointInQuad(px, py, pts) {
    if (!Array.isArray(pts) || pts.length !== 4) return false;
    return pointInTriangle(px, py, pts[0].x, pts[0].y, pts[1].x, pts[1].y, pts[2].x, pts[2].y)
      || pointInTriangle(px, py, pts[0].x, pts[0].y, pts[2].x, pts[2].y, pts[3].x, pts[3].y);
  }
'''


def patch_table_editor_js() -> None:
    """Upgrade tableEditor.js with 4-corner Standup molding, 1/2/3 targets, 3D cover colors & moving labels."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Inject geometry helpers right after clampPlayfield()
    if "function ensureStandupPts(" not in code:
        code = code.replace(
            "  function ensureBottomCover() {",
            STANDUP_EDITOR_HELPERS_JS + "\n  function ensureBottomCover() {",
            1,
        )
        print("  [OK] Added 4-corner Standup Bank geometry helpers to tableEditor.js")

    # 2. Add standupCorner descriptions & labels
    if "standupCorner:" not in code:
        code = code.replace(
            "standupTarget: 'Standup Target",
            "standupCorner: 'Standup Housing Corner — drag yellow front corners to aim targets, or purple back corners to mold against walls!',\n  standupTarget: 'Standup Target",
            1,
        )
        code = code.replace(
            "standupTarget: 'STANDUP TARGET',",
            "standupCorner: 'HOUSING CORNER',\n      standupTarget: 'STANDUP BANK',",
            1,
        )
        code = code.replace(
            "standupTarget: '🧱 STANDUP TARGET',",
            "standupCorner: '🧱 MOLD HOUSING CORNER',\n        standupTarget: `🧱 STANDUP BANK (${(selItem.count || 1)} TGT)`,",
            1,
        )

    # 3. Resolve standupCorner in getItemByRef()
    if "ref.kind === 'standupCorner'" not in code:
        code = code.replace(
            "if (ref.kind === 'standupTarget') return (g.standupTargets || [])[ref.index] || null;",
            "if (ref.kind === 'standupTarget' || ref.kind === 'standupCorner') return (g.standupTargets || [])[ref.index] || null;",
            1,
        )

    # 4. Update hitTest(pt) to detect 4 moldable corners (standupCorner) & quad interior (standupTarget)
    old_su_hit_re = re.compile(
        r"    // 3\.2\. Standup Targets in Housing[\s\S]*?    // 4\. Custom Rollover Stars"
    )
    new_su_hit = r"""    // 3.2. Moldable 1/2/3-Target Standup Banks (4 corner handles + quad body)
    for (let i = (g.standupTargets || []).length - 1; i >= 0; i--) {
      const su = g.standupTargets[i];
      const pts = ensureStandupPts(su);
      for (let ci = 0; ci < 4; ci++) {
        if (Math.hypot(pt.x - pts[ci].x, pt.y - pts[ci].y) <= 9.5) {
          return { kind: 'standupCorner', index: i, corner: ci };
        }
      }
      if (pointInQuad(pt.x, pt.y, pts) || Math.hypot(pt.x - su.x, pt.y - su.y) <= (su.r || 11) + 7) {
        return { kind: 'standupTarget', index: i };
      }
    }

    // 4. Custom Rollover Stars"""
    if old_su_hit_re.search(code):
        code = old_su_hit_re.sub(new_su_hit, code, count=1)
        print("  [OK] Upgraded hitTest(pt) for 4-corner Standup Bank molding in tableEditor.js")
    else:
        print("  [WARN] Could not locate 3.2 Standup Targets hitTest block in tableEditor.js", file=sys.stderr)

    # 5. Place new Standup Bank as a 2-Target moldable housing by default (can switch 1/2/3 anytime!)
    old_add_su_re = re.compile(
        r"    if \(activeTool === 'addStandup'\) \{[\s\S]*?return true;\n    \}"
    )
    new_add_su = r"""    if (activeTool === 'addStandup') {
      pushUndo();
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.standupTargets) g.standupTargets = [];
      const newSu = {
        id: `su_${Date.now()}`,
        x: c.x, y: c.y, r: 10,
        count: 2,
        rot: 0,
        color: '#ffd000',
        coverStyle: 'classic',
        points: 500, litPoints: 1000, lit: false, label: ''
      };
      ensureStandupPts(newSu);
      g.standupTargets.push(newSu);
      selected = { kind: 'standupTarget', index: g.standupTargets.length - 1 };
      audio.playRelayClick(1.25);
      syncLiveTable();
      backglass.setStatus('Added 2-Target Standup Bank! Drag corners to mold to walls, or click 🎯 1/2/3.');
      return true;
    }"""
    if old_add_su_re.search(code):
        code = old_add_su_re.sub(new_add_su, code, count=1)
        print("  [OK] Updated 🧱 +STANDUP placement to create a 2-Target moldable 3D housing")

    # 6. Support smooth body drag & corner molding drag in onPointerDown() / onPointerMove()
    if "hit.kind === 'standupTarget'" not in code.split("window.__tableEditorDraggingItem")[1].split("function onPointerMove")[0]:
        code = code.replace(
            "    } else if (hit.kind === 'wallLine') {",
            "    } else if (hit.kind === 'standupTarget') {\n"
            "      const su = g.standupTargets[hit.index];\n"
            "      const pts = ensureStandupPts(su);\n"
            "      dragging = { ...hit, startX: pt.x, startY: pt.y, origPts: pts.map(p => ({ ...p })) };\n"
            "    } else if (hit.kind === 'standupCorner') {\n"
            "      const su = g.standupTargets[hit.index];\n"
            "      ensureStandupPts(su);\n"
            "      dragging = { ...hit };\n"
            "    } else if (hit.kind === 'wallLine') {",
            1,
        )

    old_su_move = (
        "} else if (dragging.kind === 'standupTarget') {\n"
        "      g.standupTargets[dragging.index].x = c.x;\n"
        "      g.standupTargets[dragging.index].y = c.y;"
    )
    new_su_move = (
        "} else if (dragging.kind === 'standupCorner') {\n"
        "      const su = (g.standupTargets || [])[dragging.index];\n"
        "      if (su && Array.isArray(su.pts) && su.pts[dragging.corner]) {\n"
        "        su.pts[dragging.corner].x = c.x;\n"
        "        su.pts[dragging.corner].y = c.y;\n"
        "        syncStandupCenter(su);\n"
        "      }\n"
        "    } else if (dragging.kind === 'standupTarget') {\n"
        "      const su = (g.standupTargets || [])[dragging.index];\n"
        "      if (su && Array.isArray(dragging.origPts)) {\n"
        "        const dx = Math.round(pt.x - dragging.startX);\n"
        "        const dy = Math.round(pt.y - dragging.startY);\n"
        "        su.pts = dragging.origPts.map(p => clampPlayfield(p.x + dx, p.y + dy));\n"
        "        syncStandupCenter(su);\n"
        "      }"
    )
    if old_su_move in code:
        code = code.replace(old_su_move, new_su_move, 1)
        print("  [OK] Upgraded Standup Bank body & corner drag (keeps label synced!) in tableEditor.js")

    # 7. Support deleting standupCorner as well as standupTarget
    code = code.replace(
        "else if (hit.kind === 'standupTarget') g.standupTargets.splice(hit.index, 1);",
        "else if (hit.kind === 'standupTarget' || hit.kind === 'standupCorner') g.standupTargets.splice(hit.index, 1);",
    )

    # 8. Support Duplicate & Resize (scales all 4 corners around centroid!) for Standup Banks
    old_dup_su = (
        "    } else if (selected.kind === 'standupTarget') {\n"
        "      if (!g.standupTargets) g.standupTargets = [];\n"
        "      copy.id = `su_${Date.now()}`;\n"
        "      copy.x = Math.min(410, copy.x + offset);\n"
        "      copy.y = Math.min(640, copy.y + offset);\n"
        "      g.standupTargets.push(copy);\n"
        "      selected = { kind: 'standupTarget', index: g.standupTargets.length - 1 };"
    )
    new_dup_su = (
        "    } else if (selected.kind === 'standupTarget' || selected.kind === 'standupCorner') {\n"
        "      if (!g.standupTargets) g.standupTargets = [];\n"
        "      copy.id = `su_${Date.now()}`;\n"
        "      const cPts = ensureStandupPts(copy);\n"
        "      copy.pts = cPts.map(p => clampPlayfield(p.x + offset, p.y + offset));\n"
        "      syncStandupCenter(copy);\n"
        "      g.standupTargets.push(copy);\n"
        "      selected = { kind: 'standupTarget', index: g.standupTargets.length - 1 };"
    )
    if old_dup_su in code:
        code = code.replace(old_dup_su, new_dup_su, 1)

    old_res_su = (
        "    } else if (selected.kind === 'standupTarget') {\n"
        "      item.r = Math.round(Math.max(7, Math.min(20, (item.r || 11) * factor)) * 10) / 10;"
    )
    new_res_su = (
        "    } else if (selected.kind === 'standupTarget' || selected.kind === 'standupCorner') {\n"
        "      const pts = ensureStandupPts(item);\n"
        "      syncStandupCenter(item);\n"
        "      item.pts = pts.map(p => ({\n"
        "        x: Math.round((item.x + (p.x - item.x) * factor) * 10) / 10,\n"
        "        y: Math.round((item.y + (p.y - item.y) * factor) * 10) / 10\n"
        "      }));\n"
        "      item.r = Math.round(Math.max(7, Math.min(20, (item.r || 10) * factor)) * 10) / 10;"
    )
    if old_res_su in code:
        code = code.replace(old_res_su, new_res_su, 1)

    # 9. Support 1px Arrow-key nudging for standupTarget & standupCorner
    if "selected.kind === 'standupTarget'" not in code.split("function nudgeSelectedByKey")[1].split("function resizeSelectedByKey")[0]:
        code = code.replace(
            "    } else if (selected.kind === 'helpCard') {",
            "    } else if (selected.kind === 'standupCorner') {\n"
            "      const pts = ensureStandupPts(item);\n"
            "      if (pts[selected.corner]) {\n"
            "        pts[selected.corner].x = Math.round(Math.max(24, Math.min(416, pts[selected.corner].x + dx)));\n"
            "        pts[selected.corner].y = Math.round(Math.max(26, Math.min(710, pts[selected.corner].y + dy)));\n"
            "        syncStandupCenter(item);\n"
            "      }\n"
            "    } else if (selected.kind === 'standupTarget') {\n"
            "      const pts = ensureStandupPts(item);\n"
            "      item.pts = pts.map(p => clampPlayfield(p.x + dx, p.y + dy));\n"
            "      syncStandupCenter(item);\n"
            "    } else if (selected.kind === 'helpCard') {",
            1,
        )

    # 10. Upgrade rotateSelectedStandup() to rotate all 4 corners around the housing center!
    rot_idx = code.find("function rotateSelectedStandup(")
    if rot_idx != -1:
        new_rot_fn = r"""function rotateSelectedStandup(stepDeg = 15) {
    const item = getSelectedItem();
    if (!item || !selected || (selected.kind !== 'standupTarget' && selected.kind !== 'standupCorner')) return false;
    pushUndo();
    const pts = ensureStandupPts(item);
    syncStandupCenter(item);
    const rad = (stepDeg * Math.PI) / 180;
    const cos = Math.cos(rad);
    const sin = Math.sin(rad);
    item.pts = pts.map(p => ({
      x: Math.round((item.x + (p.x - item.x) * cos - (p.y - item.y) * sin) * 10) / 10,
      y: Math.round((item.y + (p.x - item.x) * sin + (p.y - item.y) * cos) * 10) / 10
    }));
    const curDeg = Math.round(((item.rot || 0) * 180) / Math.PI);
    const nextDeg = (curDeg + stepDeg + 360) % 360;
    item.rot = (nextDeg * Math.PI) / 180;
    syncStandupCenter(item);
    syncLiveTable(false);
    backglass.setStatus(`Rotated standup bank to ${nextDeg}° (click Save to keep).`);
    return true;
  }"""
        code, ok_rot = replace_balanced_braces(code, rot_idx, new_rot_fn)
        if ok_rot:
            print("  [OK] Upgraded rotateSelectedStandup() to rotate all 4 molded corners cleanly")

    # 11. Draw the 4 draggable molding corner handles (yellow=front target face, purple=back wall edge) in drawOverlay()
    if "Standup Bank 4 moldable corner handles" not in code:
        su_overlay_draw = r"""    // Standup Bank 4 moldable corner handles (yellow=front target face, purple=back wall edge)
    for (let i = 0; i < (g.standupTargets || []).length; i++) {
      const su = g.standupTargets[i];
      const pts = ensureStandupPts(su);
      const isSuSel = !alignMode && !sizeMode && selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner') && selected.index === i;
      ctx.save();
      if (isSuSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y); ctx.lineTo(pts[1].x, pts[1].y);
        ctx.lineTo(pts[2].x, pts[2].y); ctx.lineTo(pts[3].x, pts[3].y);
        ctx.closePath();
        ctx.stroke();
      }
      for (let ci = 0; ci < 4; ci++) {
        const cp = pts[ci];
        const isCornerSel = isSuSel && selected.kind === 'standupCorner' && selected.corner === ci;
        // Front target-face corners (0,1) = bright yellow; back wall-molding corners (2,3) = purple
        ctx.fillStyle = isCornerSel ? '#38e8ff' : (ci < 2 ? '#ffd000' : '#d946ef');
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(cp.x, cp.y, isCornerSel ? 5.6 : 4.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }

    // Slingshot handles"""
        code = code.replace("    // Slingshot handles", su_overlay_draw, 1)
        print("  [OK] Added 4-corner Standup Bank handles to drawOverlay() in tableEditor.js")

    # Exclude standupTarget / standupCorner from circular selection ring (it has its own quad outline)
    code = code.replace(
        "'helpCard', 'flipper']",
        "'helpCard', 'flipper', 'standupTarget', 'standupCorner']",
    )

    # 12. Wire 🎯 1/2/3 button (#edStandupCountBtn), 3D Housing Cover Color cycling & 'C' key disc colors
    if "edStandupCountBtn" not in code:
        code = code.replace(
            "if (_rotBtn) _rotBtn.disabled = !(hasSel && selected.kind === 'standupTarget');",
            "const isSu = hasSel && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner');\n"
            "    if (_rotBtn) _rotBtn.disabled = !isSu;\n"
            "    const _cntBtn = document.getElementById('edStandupCountBtn');\n"
            "    if (_cntBtn) {\n"
            "      _cntBtn.disabled = !isSu;\n"
            "      const curCnt = isSu ? Math.max(1, Math.min(3, parseInt(item.count, 10) || 1)) : 2;\n"
            "      _cntBtn.textContent = `🎯 ${curCnt} TGT`;\n"
            "    }",
            1,
        )

        # Let 🎨 SLING cycle the 3D Acrylic Housing Cover Color when a Standup Bank is selected!
        code = code.replace(
            "if (selected && selected.kind === 'standupTarget') {\n      const su = (gCur?.standupTargets || [])[selected.index];\n      const match = STANDUP_COLORS.find(c => c.hex.toLowerCase() === String(su?.color || '#ffd000').toLowerCase());\n      slingStyleBtn.textContent = `🎨 TARGET: ${match ? match.name : 'YELLOW'}`;",
            "if (selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner')) {\n      const su = (gCur?.standupTargets || [])[selected.index];\n      slingStyleBtn.textContent = `🎨 COVER: ${(su?.coverStyle || 'classic').toUpperCase()}`;",
            1,
        )
        code = code.replace(
            "if (selected && selected.kind === 'standupTarget') {\n        const su = (gCur?.standupTargets || [])[selected.index];\n        if (!su) return;\n        pushUndo();\n        const curIdx = STANDUP_COLORS.findIndex(c => c.hex.toLowerCase() === String(su.color || '#ffd000').toLowerCase());\n        const nextCol = STANDUP_COLORS[(curIdx + 1) % STANDUP_COLORS.length];\n        su.color = nextCol.hex;\n        syncLiveTable(false);\n        updateSlingStyleButton();\n        backglass.setStatus(`Standup target color set to ${nextCol.name} — click Save to keep!`);\n        return;\n      }",
            "if (selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner')) {\n        const su = (gCur?.standupTargets || [])[selected.index];\n        if (!su) return;\n        pushUndo();\n        const cur = su.coverStyle || 'classic';\n        const next = SLING_STYLES[(SLING_STYLES.indexOf(cur) + 1) % SLING_STYLES.length];\n        su.coverStyle = next;\n        syncLiveTable(false);\n        updateSlingStyleButton();\n        backglass.setStatus(`Standup 3D housing cover set to ${next.toUpperCase()} (press C for target disc color).`);\n        return;\n      }",
            1,
        )

        count_and_c_key = r'''
  // v3.9.11 🎯 1/2/3 Target Count Toggle & 'C' Key Target Disc Color Cycle
  const standupCountBtn = document.getElementById('edStandupCountBtn');
  if (standupCountBtn) {
    standupCountBtn.addEventListener('click', (e) => {
      e.preventDefault();
      const item = getSelectedItem();
      if (!item || !selected || (selected.kind !== 'standupTarget' && selected.kind !== 'standupCorner')) return;
      pushUndo();
      const cur = Math.max(1, Math.min(3, parseInt(item.count, 10) || 1));
      const next = (cur % 3) + 1; // 1 -> 2 -> 3 -> 1
      item.count = next;
      // Rebuild clean default width for the new target count while preserving center & rotation
      syncStandupCenter(item);
      delete item.pts;
      ensureStandupPts(item);
      syncLiveTable(false);
      backglass.setStatus(`Standup housing set to ${next} target${next > 1 ? 's' : ''}! Drag corners to mold to wall.`);
    });
  }

  window.addEventListener('keydown', (e) => {
    if (!active) return;
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (e.key && e.key.toLowerCase() === 'c' && selected && (selected.kind === 'standupTarget' || selected.kind === 'standupCorner')) {
      e.preventDefault();
      const su = getSelectedItem();
      if (!su) return;
      pushUndo();
      const curIdx = STANDUP_COLORS.findIndex(c => c.hex.toLowerCase() === String(su.color || '#ffd000').toLowerCase());
      const nextCol = STANDUP_COLORS[(curIdx + 1) % STANDUP_COLORS.length];
      su.color = nextCol.hex;
      syncLiveTable(false);
      backglass.setStatus(`Standup target disc color set to ${nextCol.name}!`);
    }
  });
'''
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            count_and_c_key + "\n  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            1,
        )
        print("  [OK] Wired 🎯 1/2/3 Target Count toggle, 3D Housing Cover colors & 'C' key disc colors")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.11 — Moldable 1/2/3-Target Standup Banks, Non-Bouncy Physics, Moving Labels & Multi-Color Glass Stars...")
    patch_cabinet_css()
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.11! Now run:")
    print('  ./Deploy.sh push "v3.9.11: Moldable 1/2/3-target standup banks, non-bouncy targets, moving labels & multi-color glass stars"')


if __name__ == "__main__":
    main()