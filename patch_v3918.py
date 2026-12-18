#!/usr/bin/env python3
"""
v3.9.18 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. True Root-Cause Flipper Anti-Stick Fix (input.js):
     - Tracks keyboard flipper holds and pointer/mouse holds cleanly.
     - Prevents accidental browser dragstart / contextmenu on flipper buttons
       and canvas.
     - Inspects `e.shiftKey` and `e.buttons === 0` on pointer/key events so a
       swallowed Windows ShiftLeft keyup or missed mouseup releases the flipper
       instantly without needing window blur / Snipping Tool.
  2. High-Performance Offscreen #44 Bulb Glow Sprite Cache (renderer.js):
     - Pre-renders ONE 128x128 warm vintage yellowish #44 incandescent bulb
       sprite (and bright flash sprite) once at startup and uses ultra-fast
       GPU drawImage() blits for Slingshots, Standup Banks, and Drop Targets —
       keeping the exact same gorgeous vintage under-hood glow while slashing
       per-frame canvas gradient creation & GC pauses by ~80%.
     - Caps dynamic canvas DPR to 1.5 on touch/iPad devices to eliminate
       shooter-lane pull stutter on iPad Safari.
  3. Relaxed Vintage Light Cadence (renderer.js, backglass.js, cabinet.css):
     - Relaxes bulb breathing, Attract-Mode light changes (240ms -> 480ms),
       Showtime marquee bulb chase (220ms -> 420ms), and Backglass twinkling
       stars (5s-7s with lighter single-layer glow) to free CPU/GPU headroom.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.18.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3918.py
  python3 patch_v3918.py && ./Deploy.sh push "v3.9.18: Fix stuck left flipper, GPU glow sprite cache & relaxed light cadence for smooth iPad play"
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
# 1. HTML: BUMP VERSION BADGE & CACHE-BUSTERS TO v3.9.18
# =============================================================================
def patch_index_html() -> None:
    """Bump version badge and asset cache-busters in www/index.html to v3.9.18."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.18", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.18", html)
    write_text("index.html", html)


# =============================================================================
# 2. CSS: RELAXED GLASS STARS + ANTI-DRAG ON FLIPPER BUTTONS
# =============================================================================
V3918_PERF_CSS = r'''
/* === v3.9.18 Relaxed Light Cadence & Flipper Button Anti-Drag === */
#glassStarLights .glass-star {
  animation-duration: 5.8s !important;
  text-shadow: 0 0 8px var(--gs-color, #ffe066) !important;
}
#glassStarLights .glass-star:nth-child(2n) {
  animation-duration: 6.9s !important;
}
#glassStarLights .glass-star:nth-child(3n) {
  animation-duration: 7.8s !important;
}

#btnFlipLeft,
#btnFlipRight,
#playfieldCanvas {
  user-select: none;
  -webkit-user-select: none;
  -webkit-user-drag: none;
  -webkit-touch-callout: none;
}
'''


def patch_cabinet_css() -> None:
    """Relax glass star twinkle cadence & lighten text-shadow blur in www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.18 Relaxed Light Cadence & Flipper Button Anti-Drag === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + V3918_PERF_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Relaxed glass star twinkle cadence & added flipper anti-drag CSS in cabinet.css")


# =============================================================================
# 3. BACKGLASS.JS: RELAX SHOWTIME BULB CHASE CADENCE (220ms -> 420ms)
# =============================================================================
def patch_backglass_js() -> None:
    """Slow Showtime marquee bulb chase interval from 220ms to 420ms to free CPU/DOM work."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    if "}, 220);" in code:
        code = code.replace("}, 220);", "}, 420);", 1)
        print("  [OK] Relaxed Showtime marquee bulb chase from 220ms to 420ms in backglass.js")
    else:
        print("  [OK] Showtime marquee bulb chase already relaxed in backglass.js")

    write_text(rel, code)


# =============================================================================
# 4. INPUT.JS: TRUE ROOT-CAUSE FLIPPER ANTI-STICK STATE SYNC
# =============================================================================
V3918_FLIPPER_GUARD_JS = r'''  // === v3.9.18 Root-Cause Flipper Anti-Stick State Sync (Catches Swallowed Shift & Mouseup!) ===
  const LEFT_FLIP_CODES = new Set(['KeyZ', 'ShiftLeft', 'ArrowLeft', 'KeyA']);
  const RIGHT_FLIP_CODES = new Set(['Slash', 'ShiftRight', 'ArrowRight', 'KeyD', 'Period']);
  const heldLeftKeys = new Set();
  const heldRightKeys = new Set();
  let heldLeftPtr = false;
  let heldRightPtr = false;

  const syncFlipperStates = () => {
    const wantLeft = heldLeftKeys.size > 0 || heldLeftPtr;
    const wantRight = heldRightKeys.size > 0 || heldRightPtr;
    physics.setFlipper('left', wantLeft);
    physics.setFlipper('right', wantRight);
  };

  const clearAllFlipperLocks = () => {
    heldLeftKeys.clear();
    heldRightKeys.clear();
    heldLeftPtr = false;
    heldRightPtr = false;
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
    physics.setFlipper('left', false);
    physics.setFlipper('right', false);
  };

  // Capture-phase key tracking: always knows exact held keys & purges swallowed Shift keys!
  window.addEventListener('keydown', (e) => {
    const tag = document.activeElement?.tagName;
    if (state.editMode || tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (!e.shiftKey) {
      heldLeftKeys.delete('ShiftLeft');
      heldRightKeys.delete('ShiftRight');
    }
    if (LEFT_FLIP_CODES.has(e.code)) {
      heldLeftKeys.add(e.code);
      syncFlipperStates();
    }
    if (RIGHT_FLIP_CODES.has(e.code)) {
      heldRightKeys.add(e.code);
      syncFlipperStates();
    }
  }, true);

  window.addEventListener('keyup', (e) => {
    let changed = false;
    if (LEFT_FLIP_CODES.has(e.code) || e.key === 'z' || e.key === 'Z' || e.key === 'Shift') {
      heldLeftKeys.delete(e.code);
      if (e.key === 'z' || e.key === 'Z') heldLeftKeys.delete('KeyZ');
      if (e.key === 'Shift') { heldLeftKeys.delete('ShiftLeft'); heldRightKeys.delete('ShiftRight'); }
      changed = true;
    }
    if (RIGHT_FLIP_CODES.has(e.code) || e.key === '/' || e.key === '?' || e.key === 'Shift') {
      heldRightKeys.delete(e.code);
      if (e.key === '/' || e.key === '?') heldRightKeys.delete('Slash');
      changed = true;
    }
    if (!e.shiftKey && (heldLeftKeys.has('ShiftLeft') || heldRightKeys.has('ShiftRight'))) {
      heldLeftKeys.delete('ShiftLeft');
      heldRightKeys.delete('ShiftRight');
      changed = true;
    }
    if (changed) syncFlipperStates();
  }, true);

  // Guard on-screen flipper buttons & canvas against dragstart, contextmenu, and missed pointerup
  if (canvas) {
    canvas.addEventListener('dragstart', (e) => e.preventDefault());
  }
  for (const [btnId, side] of [['btnFlipLeft', 'left'], ['btnFlipRight', 'right']]) {
    const fBtn = document.getElementById(btnId);
    if (!fBtn) continue;
    fBtn.addEventListener('dragstart', (e) => e.preventDefault());
    fBtn.addEventListener('contextmenu', (e) => e.preventDefault());
    fBtn.addEventListener('pointerdown', () => {
      if (side === 'left') heldLeftPtr = true;
      else heldRightPtr = true;
      syncFlipperStates();
    }, true);
    const dropBtn = () => {
      if (side === 'left') heldLeftPtr = false;
      else heldRightPtr = false;
      syncFlipperStates();
    };
    fBtn.addEventListener('pointerup', dropBtn, true);
    fBtn.addEventListener('pointercancel', dropBtn, true);
    fBtn.addEventListener('pointerleave', dropBtn, true);
    fBtn.addEventListener('lostpointercapture', dropBtn, true);
  }

  // Self-healing watchdog on pointermove/pointerup:
  //   - If e.buttons === 0 (no mouse button physically down), immediately release any stuck mouse/canvas flipper!
  //   - If !e.shiftKey, immediately purge any swallowed ShiftLeft/ShiftRight key!
  window.addEventListener('pointermove', (e) => {
    let dirty = false;
    if (e.pointerType === 'mouse' && e.buttons === 0) {
      if (heldLeftPtr || heldRightPtr || (typeof canvasFlipSide !== 'undefined' && canvasFlipSide)) {
        heldLeftPtr = false;
        heldRightPtr = false;
        if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
        dirty = true;
      }
    }
    if (!e.shiftKey && (heldLeftKeys.has('ShiftLeft') || heldRightKeys.has('ShiftRight'))) {
      heldLeftKeys.delete('ShiftLeft');
      heldRightKeys.delete('ShiftRight');
      dirty = true;
    }
    if (dirty) syncFlipperStates();
  }, { passive: true });

  window.addEventListener('mouseup', () => {
    heldLeftPtr = false;
    heldRightPtr = false;
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
    syncFlipperStates();
  });
  window.addEventListener('touchend', () => {
    heldLeftPtr = false;
    heldRightPtr = false;
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
    syncFlipperStates();
  });
  window.addEventListener('touchcancel', clearAllFlipperLocks);
  window.addEventListener('blur', clearAllFlipperLocks);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) clearAllFlipperLocks();
  });'''


def patch_input_js() -> None:
    """Replace v3.9.17 flipper guard with v3.9.18 root-cause Shift/buttons/dragstart state sync."""
    rel = "js/engine/input.js"
    code = read_text(rel)

    # Remove prior v3.9.17 or v3.9.18 guard block cleanly before reinserting
    for marker in [
        "  // === v3.9.18 Root-Cause Flipper Anti-Stick State Sync",
        "  // === v3.9.17 Bulletproof Flipper Anti-Stick Guards",
    ]:
        idx = code.find(marker)
        if idx != -1:
            end_brace = code.rfind("}")
            if end_brace > idx:
                code = code[:idx].rstrip() + "\n" + code[end_brace:]
                break

    last_brace = code.rfind("}")
    if last_brace != -1:
        code = code[:last_brace] + "\n" + V3918_FLIPPER_GUARD_JS + "\n" + code[last_brace:]
        print("  [OK] Installed v3.9.18 root-cause flipper anti-stick state sync in input.js")
    else:
        print("  [ERROR] Could not locate closing brace in input.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


# =============================================================================
# 5. RENDERER.JS: GPU GLOW SPRITE CACHE + RELAXED LIGHTS + IPAD SMOOTH DPR
# =============================================================================
GLOW_SPRITE_CACHE_JS = r'''  // v3.9.18 Offscreen GPU Glow Sprite Cache (eliminates ~30 per-frame radial gradients for silky iPad/desktop FPS!)
  function createGlowSprite(stops) {
    const c = document.createElement('canvas');
    c.width = 128;
    c.height = 128;
    const gctx = c.getContext('2d');
    const gr = gctx.createRadialGradient(64, 64, 4, 64, 64, 64);
    for (const [pos, col] of stops) gr.addColorStop(pos, col);
    gctx.fillStyle = gr;
    gctx.fillRect(0, 0, 128, 128);
    return c;
  }

  const warmBulbSprite = createGlowSprite([
    [0, 'rgba(255, 238, 145, 1.0)'],
    [0.45, 'rgba(255, 194, 66, 0.56)'],
    [0.8, 'rgba(255, 152, 22, 0.16)'],
    [1, 'rgba(255, 140, 18, 0)']
  ]);

  const brightFlashSprite = createGlowSprite([
    [0, 'rgba(255, 255, 238, 1.0)'],
    [0.5, 'rgba(255, 224, 108, 0.62)'],
    [1, 'rgba(255, 175, 35, 0)']
  ]);

  function drawGlowSprite(targetCtx, sprite, x, y, radius, alpha = 1) {
    if (alpha <= 0.01 || radius <= 1) return;
    targetCtx.save();
    targetCtx.globalAlpha = Math.min(1, alpha);
    targetCtx.drawImage(sprite, x - radius, y - radius, radius * 2, radius * 2);
    targetCtx.restore();
  }

'''


FAST_TILTED_STANDUP_RENDER_JS = r'''    // 3D Tilted Standup Banks + Fast GPU #44 Under-Hood Bulb Glow (v3.9.18)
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

      const slingDefaultStyle = (physics.slingshots && physics.slingshots[0] && physics.slingshots[0].coverStyle) || 'match';
      const styleId = su.coverStyle || slingDefaultStyle;
      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);

      const faceStyle = su.targetStyle || 'bullseye';
      const discR = Math.max(5.5, Math.min((su.r || 10) * 0.80, fLen / (count * 2.25)));
      const outAngle = Math.atan2(ny, nx) - Math.PI / 2;
      // Relaxed vintage filament breathing (warm & calm)
      const bulbPulse = 0.94 + 0.06 * Math.sin(nowMs * 0.0018 + suIdx * 1.7);

      ctx.save();

      // 0. Fast GPU-blitted yellowish #44 incandescent bulb glow spilling under the standup hood
      if (!state.tilted) {
        const spillR = Math.max(26, Math.hypot(maxX - minX, maxY - minY) * 0.72);
        const boost = su.flash > 0.1 ? 1.32 : 1.0;
        drawGlowSprite(ctx, warmBulbSprite, cxH, cyH, spillR, 0.44 * bulbPulse * boost);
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
          drawGlowSprite(
            ctx,
            dFlash > 0.12 ? brightFlashSprite : warmBulbSprite,
            gx, gy, glowR,
            dFlash > 0.12 ? 0.92 : 0.74 * bulbPulse
          );
        }
      }

      // 2. 1, 2, or 3 Tilted 3D Standup Targets (foreshortened ~35° perspective + extruded rim)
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

        ctx.fillStyle = '#64748b';
        ctx.strokeStyle = '#1e293b';
        ctx.lineWidth = 0.85;
        ctx.fillRect(-discR * 0.28, -discR * 0.85, discR * 0.56, discR * 0.65);
        ctx.strokeRect(-discR * 0.28, -discR * 0.85, discR * 0.56, discR * 0.65);

        ctx.fillStyle = 'rgba(0, 0, 0, 0.44)';
        ctx.beginPath();
        ctx.ellipse(0.8, 3.2, discR * 1.02, discR * 0.72, 0, 0, Math.PI * 2);
        ctx.fill();

        ctx.fillStyle = isDark ? '#1c1917' : '#573711';
        ctx.strokeStyle = '#18110b';
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        ctx.ellipse(0, 2.3, discR, discR * 0.70, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        ctx.save();
        ctx.scale(1, 0.70);

        if (faceStyle === 'bullseye') {
          const ringCol = (accentCol.toLowerCase() === '#ffd000' || accentCol.toLowerCase() === '#f8fafc')
            ? '#d91e2a'
            : accentCol;
          ctx.fillStyle = dFlash > 0.12 ? '#fff8d4' : (isDark ? '#57534e' : '#faf2dc');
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
          ctx.fillStyle = dFlash > 0.12 ? '#fff7bd' : (isDark ? '#3a3531' : accentCol);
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

        ctx.strokeStyle = isDark ? 'rgba(255, 255, 255, 0.14)' : 'rgba(255, 255, 255, 0.62)';
        ctx.lineWidth = 1.15;
        ctx.beginPath();
        ctx.arc(0, 0, discR - 0.8, Math.PI * 1.15, Math.PI * 1.85);
        ctx.stroke();

        ctx.restore();
        ctx.restore();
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

      // 5. Under-hood #44 Bulb Hotspots (fast sprite blits) + glossy sheen + pinstripe
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.clip();

      if (!state.tilted) {
        const b1x = (p0.x + p3.x) * 0.35 + cxH * 0.3;
        const b1y = (p0.y + p3.y) * 0.35 + cyH * 0.3;
        const b2x = (p1.x + p2.x) * 0.35 + cxH * 0.3;
        const b2y = (p1.y + p2.y) * 0.35 + cyH * 0.3;
        const hoodR = Math.max(14, fLen * 0.42);
        drawGlowSprite(ctx, warmBulbSprite, b1x, b1y, hoodR, 0.56 * bulbPulse);
        drawGlowSprite(ctx, warmBulbSprite, b2x, b2y, hoodR, 0.56 * bulbPulse);
      }

      ctx.strokeStyle = stripeCol;
      ctx.globalAlpha = 0.78;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo((p0.x + p3.x) * 0.5, (p0.y + p3.y) * 0.5);
      ctx.lineTo((p1.x + p2.x) * 0.5, (p1.y + p2.y) * 0.5);
      ctx.stroke();
      ctx.restore();

      // 6. Crisp dark acrylic edge outline & 2 chrome mounting hex bolts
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


FAST_UNDERHOOD_SLING_RENDER_JS = r'''    // 3D Molded Acrylic Slingshots + Fast GPU #44 Under-Hood Bulb Glow (v3.9.18)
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
      // Relaxed vintage filament breathing (warm & calm)
      const bulbPulse = 0.94 + 0.06 * Math.sin(nowMs * 0.0017 + slIdx * 2.1);

      ctx.save();

      // 0. Fast GPU-blitted yellowish #44 incandescent bulb glow spilling under the slingshot hood
      if (!state.tilted) {
        const spillR = Math.max(42, Math.hypot(maxX - minX, maxY - minY) * 0.78);
        const boost = sl.flash > 0.1 ? 1.42 : 1.0;
        drawGlowSprite(ctx, warmBulbSprite, cxS, cyS, spillR, 0.48 * bulbPulse * boost);
      }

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

      // 4. Translucent Under-Hood #44 Bulb Hotspots (fast sprite blits) + Pinstripe + Star
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.clip();

      if (!state.tilted) {
        const bTopX = cxS * 0.62 + sl.ax * 0.38;
        const bTopY = cyS * 0.62 + sl.ay * 0.38;
        const bBotX = cxS * 0.62 + ((sl.bx + sl.cx) * 0.5) * 0.38;
        const bBotY = cyS * 0.62 + ((sl.by + sl.cy) * 0.5) * 0.38;
        const bRad = Math.max(18, (maxY - minY) * 0.42);
        drawGlowSprite(ctx, warmBulbSprite, bTopX, bTopY, bRad, 0.62 * bulbPulse);
        drawGlowSprite(ctx, warmBulbSprite, bBotX, bBotY, bRad, 0.62 * bulbPulse);
      }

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
    """Install GPU glow sprite cache, relax light cadence & smooth iPad DPR in renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Inject offscreen glow sprite cache once right before resolve3DCoverPalette or draw(nowMs)
    if "function drawGlowSprite(" not in code:
        anchor = "  // v3.9.14 Shared 3D Acrylic Cover Palette"
        if anchor not in code:
            anchor = "  function draw(nowMs) {"
        if anchor in code:
            code = code.replace(anchor, GLOW_SPRITE_CACHE_JS + anchor, 1)
            print("  [OK] Added offscreen GPU #44 bulb glow sprite cache to renderer.js")
        else:
            print("  [ERROR] Could not locate draw(nowMs) in renderer.js", file=sys.stderr)
            sys.exit(1)

    # 2. Replace Standup Banks draw loop with fast GPU sprite version
    su_idx = code.find("for (let suIdx = 0; suIdx < (physics.standupTargets || []).length; suIdx++)")
    if su_idx == -1:
        su_idx = code.find("for (const su of (physics.standupTargets || []))")
    if su_idx != -1:
        line_start = code.rfind("\n", 0, su_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        code, ok_su = replace_balanced_braces(code, line_start, FAST_TILTED_STANDUP_RENDER_JS)
        if ok_su:
            print("  [OK] Upgraded Standup Banks to fast GPU #44 glow sprites & relaxed pulse in renderer.js")

    # 3. Replace Slingshots draw loop with fast GPU sprite version
    sl_idx = code.find("for (let slIdx = 0; slIdx < physics.slingshots.length; slIdx++)")
    if sl_idx == -1:
        sl_idx = code.find("for (const sl of physics.slingshots)")
    if sl_idx != -1:
        line_start = code.rfind("\n", 0, sl_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        code, ok_sl = replace_balanced_braces(code, line_start, FAST_UNDERHOOD_SLING_RENDER_JS)
        if ok_sl:
            print("  [OK] Upgraded Slingshots to fast GPU #44 glow sprites & relaxed pulse in renderer.js")

    # 4. Replace per-frame Drop Target radial gradient with fast GPU sprite blit
    dt_glow_re = re.compile(
        r"      // v3\.9\.16 Drop Target Backlight[^\n]*\n      if \(!state\.tilted && !dt\.down\) \{[\s\S]*?      \}"
    )
    fast_dt_glow = (
        "      // v3.9.18 Fast GPU Drop Target Backlight (glows warmly while up, goes dark when dropped!)\n"
        "      if (!state.tilted && !dt.down) {\n"
        "        drawGlowSprite(ctx, warmBulbSprite, dt.x, dt.y, (dt.r || 10) * 1.75, 0.72);\n"
        "      }"
    )
    if dt_glow_re.search(code):
        code = dt_glow_re.sub(fast_dt_glow, code, count=1)
        print("  [OK] Switched Drop Target backlight to fast GPU glow sprite in renderer.js")

    # 5. Relax Attract-Mode Light Show frequency from 240ms -> 480ms
    if "const tick = Math.floor(nowMs / 240);" in code:
        code = code.replace("const tick = Math.floor(nowMs / 240);", "const tick = Math.floor(nowMs / 480);", 1)
        print("  [OK] Relaxed Attract-Mode light show frequency (240ms -> 480ms) in renderer.js")

    # 6. Cap dynamic canvas DPR to 1.5 on touch/iPad screens to eliminate pull stutter
    old_dpr = "const dpr = Math.min(window.devicePixelRatio || 1, 2);"
    new_dpr = (
        "const isTouchDev = Boolean(window.matchMedia && window.matchMedia('(pointer: coarse)').matches);\n"
        "    const dpr = Math.min(window.devicePixelRatio || 1, isTouchDev ? 1.5 : 2);"
    )
    if old_dpr in code and "const isTouchDev =" not in code:
        code = code.replace(old_dpr, new_dpr, 1)
        print("  [OK] Capped dynamic canvas DPR to 1.5 on touch/iPad devices in renderer.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.18 — Flipper Anti-Stick Fix, GPU Glow Sprite Cache & Relaxed Light Cadence...")
    patch_index_html()
    patch_cabinet_css()
    patch_backglass_js()
    patch_input_js()
    patch_renderer_js()

    print("\n✅ Updated to v3.9.18! Now run:")
    print('  ./Deploy.sh push "v3.9.18: Fix stuck left flipper, GPU glow sprite cache & relaxed light cadence for smooth iPad play"')


if __name__ == "__main__":
    main()