#!/usr/bin/env python3
"""
v3.9.17 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. 3D Tilted Standup Targets (renderer.js):
     - Renders each Standup Target face in foreshortened 3D perspective (~35°
       tilt) with a visible 3D extruded plastic rim, leaf-switch mounting stem,
       and tilted Bullseye / Star / Stripe / Solid face graphics.
     - Preserves the v3.9.16 backlit-to-dark-on-hit lamp behavior.
  2. Old-Fashioned Yellowish #44 Incandescent Under-Hood Bulb Glow (renderer.js):
     - Adds warm vintage #44 incandescent bulb light spilling out from under
       the skirts of both Slingshots AND Standup Banks onto the playfield.
     - Illuminates the translucent 3D molded acrylic covers from underneath
       with twin warm yellowish bulb hotspots (dims on Tilt, flashes on hit).
  3. Bulletproof Flipper Anti-Stick Fix (input.js):
     - Prevents flippers from ever getting stuck up by:
         * Releasing by physical `e.code` (KeyZ, ShiftLeft, Slash, ShiftRight,
           ArrowLeft, ArrowRight) on `keyup` so Shift+key combos never miss.
         * Preventing `contextmenu` on flipper buttons & releasing on `pointerup`,
           `pointercancel`, `lostpointercapture`, `mouseup`, `touchend`, and `blur`.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.17.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3917.py
  python3 patch_v3917.py && ./Deploy.sh push "v3.9.17: 3D tilted targets, vintage under-hood #44 bulb glow & flipper anti-stick fix"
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
# 1. HTML: BUMP VERSION BADGE & CACHE-BUSTERS TO v3.9.17
# =============================================================================
def patch_index_html() -> None:
    """Bump version badge and asset cache-busters in www/index.html to v3.9.17."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.17", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.17", html)
    write_text("index.html", html)


# =============================================================================
# 2. INPUT.JS: BULLETPROOF FLIPPER ANTI-STICK PROTECTION
# =============================================================================
FLIPPER_ANTISTICK_JS = r'''
  // === v3.9.17 Bulletproof Flipper Anti-Stick Guards (Keyboard e.code + Pointer/Touch Failsafe) ===
  const LEFT_FLIP_CODES = new Set(['KeyZ', 'ShiftLeft', 'ArrowLeft', 'KeyA']);
  const RIGHT_FLIP_CODES = new Set(['Slash', 'ShiftRight', 'ArrowRight', 'KeyD', 'Period']);

  // Always release flippers on keyup using physical e.code (never misses on Shift+Z or Shift+/ combos!)
  window.addEventListener('keyup', (e) => {
    if (LEFT_FLIP_CODES.has(e.code)) {
      physics.setFlipper('left', false);
    }
    if (RIGHT_FLIP_CODES.has(e.code)) {
      physics.setFlipper('right', false);
    }
  }, true);

  // Guard on-screen flipper buttons against lost pointer capture / long-press contextmenu
  for (const [btnId, side] of [['btnFlipLeft', 'left'], ['btnFlipRight', 'right']]) {
    const fBtn = document.getElementById(btnId);
    if (!fBtn) continue;
    fBtn.addEventListener('contextmenu', (e) => e.preventDefault());
    fBtn.addEventListener('lostpointercapture', () => physics.setFlipper(side, false));
    fBtn.addEventListener('pointerleave', () => physics.setFlipper(side, false));
    fBtn.addEventListener('pointercancel', () => physics.setFlipper(side, false));
  }

  // Global mouseup / touchend failsafe so canvas or button holds can never stick up
  const releasePointerFlippers = () => {
    physics.setFlipper('left', false);
    physics.setFlipper('right', false);
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
  };
  window.addEventListener('mouseup', releasePointerFlippers);
  window.addEventListener('touchend', releasePointerFlippers);
  window.addEventListener('touchcancel', releasePointerFlippers);
'''


def patch_input_js() -> None:
    """Install bulletproof flipper anti-stick release guards in www/js/engine/input.js."""
    rel = "js/engine/input.js"
    code = read_text(rel)

    if "Bulletproof Flipper Anti-Stick Guards" not in code:
        # Insert right before the closing brace of bindInputs / end of file
        anchor = "  window.addEventListener('blur', releaseAllFlippers);"
        if anchor in code:
            code = code.replace(anchor, anchor + "\n" + FLIPPER_ANTISTICK_JS, 1)
            print("  [OK] Installed bulletproof flipper anti-stick guards in input.js")
        else:
            # Fallback: append before the final closing brace of the exported function
            last_brace = code.rfind("}")
            if last_brace != -1:
                code = code[:last_brace] + "\n" + FLIPPER_ANTISTICK_JS + "\n" + code[last_brace:]
                print("  [OK] Appended bulletproof flipper anti-stick guards in input.js")
            else:
                print("  [WARN] Could not locate insertion point in input.js", file=sys.stderr)
    else:
        print("  [OK] Bulletproof flipper anti-stick guards already present in input.js")

    write_text(rel, code)


# =============================================================================
# 3. RENDERER.JS:
#    - 3D Tilted Standup Targets (~35° foreshortened perspective + extruded rim)
#    - Vintage Yellowish #44 Incandescent Under-Hood Bulb Glow (Standups & Slings)
# =============================================================================
TILTED_3D_STANDUP_RENDER_JS = r'''    // 3D Tilted Standup Banks + Vintage Yellowish #44 Under-Hood Bulb Glow (v3.9.17)
    for (let suIdx = 0; suIdx < (physics.standupTargets || []).length; suIdx++) {
      const su = physics.standupTargets[suIdx];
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

      // Inherit active Slingshot cover style by default so Standups & Slingshots match cleanly
      const slingDefaultStyle = (physics.slingshots && physics.slingshots[0] && physics.slingshots[0].coverStyle) || 'match';
      const styleId = su.coverStyle || slingDefaultStyle;
      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);

      const faceStyle = su.targetStyle || 'bullseye';
      const discR = Math.max(5.5, Math.min((su.r || 10) * 0.80, fLen / (count * 2.25)));
      // Local angle where +X runs along target bank and +Y points outward toward the ball
      const outAngle = Math.atan2(ny, nx) - Math.PI / 2;
      const bulbPulse = 0.92 + 0.08 * Math.sin(nowMs * 0.007 + suIdx * 1.7);

      ctx.save();

      // 0. Old-fashioned yellowish #44 incandescent bulb glow spilling OUT from under the standup hood!
      if (!state.tilted) {
        const spillR = Math.max(26, Math.hypot(maxX - minX, maxY - minY) * 0.72);
        const spillGrad = ctx.createRadialGradient(cxH, cyH, 3, cxH, cyH, spillR);
        const boost = su.flash > 0.1 ? 1.35 : 1.0;
        spillGrad.addColorStop(0, `rgba(255, 224, 118, ${(0.42 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(0.55, `rgba(255, 186, 62, ${(0.24 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(1, 'rgba(255, 152, 24, 0)');
        ctx.fillStyle = spillGrad;
        ctx.beginPath();
        ctx.arc(cxH, cyH, spillR, 0, Math.PI * 2);
        ctx.fill();
      }

      // 1. Backlit lamp halo behind each un-hit 3D target (goes DARK when hit!)
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const isDark = Boolean(su.discHitDark && su.discHitDark[k]);
        const gx = p0.x + fx * t + nx * (discR * 0.65);
        const gy = p0.y + fy * t + ny * (discR * 0.65);

        if (!state.tilted && (!isDark || dFlash > 0.12)) {
          const glowR = discR * (dFlash > 0.12 ? 2.0 : 1.65);
          const glow = ctx.createRadialGradient(gx, gy, 1.2, gx, gy, glowR);
          if (dFlash > 0.12) {
            glow.addColorStop(0, 'rgba(255, 255, 235, 0.92)');
            glow.addColorStop(0.55, 'rgba(255, 220, 100, 0.52)');
            glow.addColorStop(1, 'rgba(255, 175, 35, 0)');
          } else {
            glow.addColorStop(0, `rgba(255, 236, 148, ${(0.74 * bulbPulse).toFixed(2)})`);
            glow.addColorStop(0.55, `rgba(255, 194, 68, ${(0.34 * bulbPulse).toFixed(2)})`);
            glow.addColorStop(1, 'rgba(255, 160, 24, 0)');
          }
          ctx.fillStyle = glow;
          ctx.beginPath();
          ctx.arc(gx, gy, glowR, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // 2. 1, 2, or 3 Tilted 3D Standup Targets (foreshortened ~35° perspective + extruded 3D rim!)
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const isDark = Boolean(su.discHitDark && su.discHitDark[k]) && dFlash <= 0.12;
        const dx = p0.x + fx * t + nx * (discR * 0.52);
        const dy = p0.y + fy * t + ny * (discR * 0.52);
        const accentCol = su.color || '#ffd000';

        ctx.save();
        ctx.translate(dx, dy);
        ctx.rotate(outAngle);

        // Metal leaf-switch stem connecting tilted target back under the hood
        ctx.fillStyle = '#64748b';
        ctx.strokeStyle = '#1e293b';
        ctx.lineWidth = 0.85;
        ctx.fillRect(-discR * 0.28, -discR * 0.85, discR * 0.56, discR * 0.65);
        ctx.strokeRect(-discR * 0.28, -discR * 0.85, discR * 0.56, discR * 0.65);

        // Cast shadow under the tilted target face
        ctx.fillStyle = 'rgba(0, 0, 0, 0.45)';
        ctx.beginPath();
        ctx.ellipse(0.8, 3.2, discR * 1.02, discR * 0.72, 0, 0, Math.PI * 2);
        ctx.fill();

        // 3D Extruded plastic side/bottom rim (gives immediate 3D tilted standup depth!)
        ctx.fillStyle = isDark ? '#1c1917' : '#573711';
        ctx.strokeStyle = '#18110b';
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        ctx.ellipse(0, 2.3, discR, discR * 0.70, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Foreshorten Y to 0.70 so the target face & Bullseye/Star/Stripe artwork sit in 3D tilt!
        ctx.save();
        ctx.scale(1, 0.70);

        if (faceStyle === 'bullseye') {
          const ringCol = (accentCol.toLowerCase() === '#ffd000' || accentCol.toLowerCase() === '#f8fafc')
            ? '#d91e2a'
            : accentCol;
          const bGrad = ctx.createRadialGradient(-discR * 0.25, -discR * 0.28, 1, 0, 0, discR);
          if (dFlash > 0.12) {
            bGrad.addColorStop(0, '#ffffff');
            bGrad.addColorStop(1, '#fff3b8');
          } else if (isDark) {
            bGrad.addColorStop(0, '#78716c');
            bGrad.addColorStop(1, '#3f3a36');
          } else {
            bGrad.addColorStop(0, '#ffffff');
            bGrad.addColorStop(0.68, '#faf2dc');
            bGrad.addColorStop(1, '#cfc09b');
          }
          ctx.fillStyle = bGrad;
          ctx.strokeStyle = isDark ? '#1c1917' : '#3b2408';
          ctx.lineWidth = 1.3;
          ctx.beginPath();
          ctx.arc(0, 0, discR, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          ctx.save();
          ctx.globalAlpha = isDark ? 0.42 : 0.96;
          ctx.strokeStyle = ringCol;
          ctx.lineWidth = Math.max(1.2, discR * 0.19);
          ctx.beginPath();
          ctx.arc(0, 0, discR * 0.68, 0, Math.PI * 2);
          ctx.stroke();
          ctx.beginPath();
          ctx.arc(0, 0, discR * 0.36, 0, Math.PI * 2);
          ctx.stroke();
          ctx.fillStyle = ringCol;
          ctx.beginPath();
          ctx.arc(0, 0, Math.max(1.4, discR * 0.16), 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        } else {
          const fGrad = ctx.createRadialGradient(-discR * 0.28, -discR * 0.28, 1.2, 0, 0, discR);
          if (dFlash > 0.12) {
            fGrad.addColorStop(0, '#ffffff');
            fGrad.addColorStop(0.55, '#fff5a8');
            fGrad.addColorStop(1, '#ffb703');
          } else if (isDark) {
            fGrad.addColorStop(0, '#57534e');
            fGrad.addColorStop(0.55, '#332e2a');
            fGrad.addColorStop(1, '#1c1917');
          } else {
            fGrad.addColorStop(0, '#fffce0');
            fGrad.addColorStop(0.52, accentCol);
            fGrad.addColorStop(1, '#7a4b00');
          }
          ctx.fillStyle = fGrad;
          ctx.strokeStyle = isDark ? '#1c1917' : '#3b2408';
          ctx.lineWidth = 1.35;
          ctx.beginPath();
          ctx.arc(0, 0, discR, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          if (faceStyle === 'star') {
            ctx.fillStyle = isDark ? 'rgba(200, 195, 185, 0.35)' : '#ffffff';
            drawStarOn(ctx, 0, 0, 5, discR * 0.66, discR * 0.29);
            ctx.fill();
          } else if (faceStyle === 'stripe') {
            ctx.strokeStyle = isDark ? 'rgba(200, 195, 185, 0.32)' : '#ffffff';
            ctx.lineWidth = Math.max(1.5, discR * 0.26);
            ctx.beginPath();
            ctx.moveTo(-discR * 0.68, 0);
            ctx.lineTo(discR * 0.68, 0);
            ctx.stroke();
          } else {
            ctx.fillStyle = isDark ? '#64748b' : '#d0dbe6';
            ctx.strokeStyle = '#2d353d';
            ctx.lineWidth = 0.85;
            ctx.beginPath();
            ctx.arc(0, 0, Math.max(1.5, discR * 0.24), 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          }
        }

        // Crisp 3D top-edge specular rim highlight along tilted lip
        ctx.strokeStyle = isDark ? 'rgba(255, 255, 255, 0.14)' : 'rgba(255, 255, 255, 0.62)';
        ctx.lineWidth = 1.15;
        ctx.beginPath();
        ctx.arc(0, 0, discR - 0.8, Math.PI * 1.15, Math.PI * 1.85);
        ctx.stroke();

        ctx.restore(); // end foreshortened scale
        ctx.restore(); // end target transform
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

      // 5. Inner glossy acrylic sheen, decorative pinstripe & UNDER-HOOD #44 BULB HOTSPOTS!
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.clip();

      // Warm yellowish #44 incandescent bulb glow shining UP through the translucent acrylic cover
      if (!state.tilted) {
        const b1x = (p0.x + p3.x) * 0.35 + cxH * 0.3;
        const b1y = (p0.y + p3.y) * 0.35 + cyH * 0.3;
        const b2x = (p1.x + p2.x) * 0.35 + cxH * 0.3;
        const b2y = (p1.y + p2.y) * 0.35 + cyH * 0.3;
        const hoodR = Math.max(14, fLen * 0.42);
        for (const [bx, by] of [[b1x, b1y], [b2x, b2y]]) {
          const underBulb = ctx.createRadialGradient(bx, by, 1, bx, by, hoodR);
          underBulb.addColorStop(0, `rgba(255, 240, 155, ${(0.56 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(0.5, `rgba(255, 198, 72, ${(0.24 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(1, 'rgba(255, 160, 20, 0)');
          ctx.fillStyle = underBulb;
          ctx.beginPath();
          ctx.arc(bx, by, hoodR, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      const sheen = ctx.createLinearGradient(p0.x, p0.y, p2.x, p2.y);
      sheen.addColorStop(0, 'rgba(255, 255, 255, 0.30)');
      sheen.addColorStop(0.5, 'rgba(255, 255, 255, 0.04)');
      sheen.addColorStop(1, 'rgba(0, 0, 0, 0.22)');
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


UNDERHOOD_GLOW_SLING_RENDER_JS = r'''    // 3D Molded Acrylic Slingshots + Vintage Yellowish #44 Under-Hood Bulb Glow (v3.9.17)
    for (let slIdx = 0; slIdx < physics.slingshots.length; slIdx++) {
      const sl = physics.slingshots[slIdx];
      const styleId = sl.coverStyle || 'classic';
      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);

      const cxS = (sl.ax + sl.bx + sl.cx) / 3;
      const cyS = (sl.ay + sl.by + sl.cy) / 3;
      const minX = Math.min(sl.ax, sl.bx, sl.cx);
      const maxX = Math.max(sl.ax, sl.bx, sl.cx);
      const minY = Math.min(sl.ay, sl.by, sl.cy);
      const maxY = Math.max(sl.ay, sl.by, sl.cy);
      const bulbPulse = 0.92 + 0.08 * Math.sin(nowMs * 0.0065 + slIdx * 2.1);

      ctx.save();

      // 0. Old-fashioned yellowish #44 incandescent bulb glow spilling OUT from under the slingshot hood!
      if (!state.tilted) {
        const spillR = Math.max(42, Math.hypot(maxX - minX, maxY - minY) * 0.78);
        const spillGrad = ctx.createRadialGradient(cxS, cyS, 5, cxS, cyS, spillR);
        const boost = sl.flash > 0.1 ? 1.45 : 1.0;
        spillGrad.addColorStop(0, `rgba(255, 226, 118, ${(0.48 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(0.55, `rgba(255, 184, 56, ${(0.25 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(1, 'rgba(255, 148, 22, 0)');
        ctx.fillStyle = spillGrad;
        ctx.beginPath();
        ctx.arc(cxS, cyS, spillR, 0, Math.PI * 2);
        ctx.fill();
      }

      // 1. 3D Elevated Drop Shadow cast onto playfield
      ctx.fillStyle = 'rgba(0, 0, 0, 0.44)';
      ctx.beginPath();
      ctx.moveTo(sl.ax + 3, sl.ay + 4.5);
      ctx.lineTo(sl.bx + 3, sl.by + 4.5);
      ctx.lineTo(sl.cx + 3, sl.cy + 4.5);
      ctx.closePath();
      ctx.fill();

      // 2. White/cream rubber ring base stretched around the 3 corner posts (warmly backlit!)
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

      // 4. Translucent Under-Hood #44 Bulb Hotspots + Beveled Sheen + Pinstripe + Star
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.clip();

      // Twin vintage yellowish #44 incandescent bulbs glowing UP through the acrylic slingshot cover!
      if (!state.tilted) {
        const bTopX = cxS * 0.62 + sl.ax * 0.38;
        const bTopY = cyS * 0.62 + sl.ay * 0.38;
        const bBotX = cxS * 0.62 + ((sl.bx + sl.cx) * 0.5) * 0.38;
        const bBotY = cyS * 0.62 + ((sl.by + sl.cy) * 0.5) * 0.38;
        const bRad = Math.max(18, (maxY - minY) * 0.42);
        for (const [bx, by] of [[bTopX, bTopY], [bBotX, bBotY]]) {
          const underBulb = ctx.createRadialGradient(bx, by, 1.5, bx, by, bRad);
          underBulb.addColorStop(0, `rgba(255, 242, 164, ${(0.62 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(0.5, `rgba(255, 198, 72, ${(0.28 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(1, 'rgba(255, 160, 24, 0)');
          ctx.fillStyle = underBulb;
          ctx.beginPath();
          ctx.arc(bx, by, bRad, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      const sheenGrad = ctx.createLinearGradient(sl.ax, sl.ay, sl.bx, sl.by);
      sheenGrad.addColorStop(0, 'rgba(255, 255, 255, 0.32)');
      sheenGrad.addColorStop(0.45, 'rgba(255, 255, 255, 0.05)');
      sheenGrad.addColorStop(1, 'rgba(0, 0, 0, 0.22)');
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
    """Install 3D tilted Standup Targets & vintage #44 under-hood bulb glow on Standups & Slingshots."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace Standup Banks draw loop (supports both for-of and indexed for-loop)
    su_idx = code.find("for (const su of (physics.standupTargets || []))")
    if su_idx == -1:
        su_idx = code.find("for (let suIdx = 0; suIdx < (physics.standupTargets || []).length; suIdx++)")
    if su_idx != -1:
        line_start = code.rfind("\n", 0, su_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        code, ok_su = replace_balanced_braces(code, line_start, TILTED_3D_STANDUP_RENDER_JS)
        if ok_su:
            print("  [OK] Upgraded Standup Targets to 3D tilted perspective + vintage #44 under-hood glow in renderer.js")
        else:
            print("  [ERROR] Could not replace standupTargets draw loop in renderer.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [ERROR] Could not locate standupTargets draw loop in renderer.js", file=sys.stderr)
        sys.exit(1)

    # 2. Replace Slingshots draw loop (supports both for-of and indexed for-loop)
    sl_idx = code.find("for (const sl of physics.slingshots)")
    if sl_idx == -1:
        sl_idx = code.find("for (let slIdx = 0; slIdx < physics.slingshots.length; slIdx++)")
    if sl_idx != -1:
        line_start = code.rfind("\n", 0, sl_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        code, ok_sl = replace_balanced_braces(code, line_start, UNDERHOOD_GLOW_SLING_RENDER_JS)
        if ok_sl:
            print("  [OK] Added vintage yellowish #44 under-hood bulb glow to Slingshots in renderer.js")
        else:
            print("  [ERROR] Could not replace physics.slingshots draw loop in renderer.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [ERROR] Could not locate physics.slingshots draw loop in renderer.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.17 — 3D Tilted Standup Targets, Vintage #44 Under-Hood Glow & Flipper Anti-Stick Fix...")
    patch_index_html()
    patch_input_js()
    patch_renderer_js()

    print("\n✅ Updated to v3.9.17! Now run:")
    print('  ./Deploy.sh push "v3.9.17: 3D tilted targets, vintage under-hood #44 bulb glow & flipper anti-stick fix"')


if __name__ == "__main__":
    main()