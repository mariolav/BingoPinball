#!/usr/bin/env python3
"""
v3.9.16 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Backlit Targets That Go Dark When Hit (physics.js + renderer.js):
     - Active Standup Target discs glow from behind with warm backlit
       illumination and GO DARK the moment the ball hits them (discHitDark[k]).
     - Completing all discs in a 2- or 3-target bank awards a bank-clear flash
       and relights the bank after 1.2s; single targets stay dark until the
       next ball / new game (all discs reset cleanly on resetBalls()).
     - Standing Drop Targets also show a subtle warm backlight that goes dark
       when knocked down.
  2. Classic Target Face Varieties (index.html + renderer.js + tableEditor.js):
     - Adds a 🎯 FACE button in the Edit Inspector cycling 4 vintage target
       face designs: BULLSEYE (classic white with red concentric rings),
       STAR, STRIPE, and SOLID — persisted in SQLite with Undo & Lock support.
     - Press C while a Standup Bank is selected to cycle target accent colors.
  3. Bumps version badge and asset cache-busters in www/index.html to v3.9.16.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3916.py
  python3 patch_v3916.py && ./Deploy.sh push "v3.9.16: Backlit targets going dark on hit & classic target face styles"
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
# 1. HTML: BUMP TO v3.9.16 & ADD 🎯 FACE TARGET STYLE BUTTON
# =============================================================================
def patch_index_html() -> None:
    """Bump version to v3.9.16 and add 🎯 FACE target style button in #tableEditorBar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.16", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.16", html)

    if 'id="edTargetStyleBtn"' not in html:
        style_btn = (
            '\n            <button type="button" id="edTargetStyleBtn" disabled '
            'title="Cycle Classic Target Face Design: BULLSEYE, STAR, STRIPE, SOLID" '
            'class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-rose-200 border border-rose-400/60 disabled:opacity-35 hover:brightness-110">'
            '🎯 FACE: BULLSEYE</button>'
        )
        anchor = 'id="edStandupCountBtn"'
        if anchor not in html:
            anchor = 'id="edRotateBtn"'
        idx = html.find(anchor)
        if idx != -1:
            end_btn = html.find("</button>", idx)
            if end_btn != -1:
                insert_at = end_btn + len("</button>")
                html = html[:insert_at] + style_btn + html[insert_at:]
                print("  [OK] Added 🎯 FACE target style button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate #edStandupCountBtn/#edRotateBtn in index.html", file=sys.stderr)
    else:
        print("  [OK] #edTargetStyleBtn already present in index.html")

    write_text("index.html", html)


# =============================================================================
# 2. PHYSICS.JS: TRACK discHitDark[k] (GOES DARK ON HIT) & MULTI-TARGET RELIGHT
# =============================================================================
def patch_physics_js() -> None:
    """Track per-disc dark state on Standup Target hits and reset lights on new ball/game."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Initialize discHitDark & relightTimer in syncStandupTargets(g)
    if "discHitDark:" not in code:
        old_push = "        discFlashes: [0, 0, 0],\n        cooldown: 0"
        new_push = (
            "        discFlashes: [0, 0, 0],\n"
            "        discHitDark: [false, false, false],\n"
            "        relightTimer: 0,\n"
            "        cooldown: 0"
        )
        if old_push in code:
            code = code.replace(old_push, new_push, 1)
            print("  [OK] Added discHitDark[] & relightTimer to syncStandupTargets() in physics.js")
        else:
            print("  [WARN] Could not locate discFlashes in syncStandupTargets() in physics.js", file=sys.stderr)

    # 2. Tick relightTimer in frame decay loop so completed 2/3-target banks relight cleanly
    if "su.relightTimer > 0" not in code:
        old_decay = (
            "      if (su.discFlashes) {\n"
            "        for (let k = 0; k < su.discFlashes.length; k++) su.discFlashes[k] = Math.max(0, su.discFlashes[k] - dt * 4.5);\n"
            "      }"
        )
        new_decay = (
            "      if (su.discFlashes) {\n"
            "        for (let k = 0; k < su.discFlashes.length; k++) su.discFlashes[k] = Math.max(0, su.discFlashes[k] - dt * 4.5);\n"
            "      }\n"
            "      if (su.relightTimer > 0) {\n"
            "        su.relightTimer = Math.max(0, su.relightTimer - dt);\n"
            "        if (su.relightTimer === 0 && su.discHitDark) {\n"
            "          su.discHitDark = [false, false, false];\n"
            "          su.flash = 0.7;\n"
            "        }\n"
            "      }"
        )
        if old_decay in code:
            code = code.replace(old_decay, new_decay, 1)
            print("  [OK] Added multi-target bank relightTimer decay in physics.js")

    # 3. Turn disc k DARK when hit (both direct disc hit and front-face hit between discs)
    if "su.discHitDark[k] = true;" not in code:
        old_hit_k = "                if (su.discFlashes) su.discFlashes[k] = 1.0;"
        new_hit_k = (
            "                if (su.discFlashes) su.discFlashes[k] = 1.0;\n"
            "                if (su.discHitDark) {\n"
            "                  su.discHitDark[k] = true;\n"
            "                  const cnt = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));\n"
            "                  if (cnt >= 2 && su.discHitDark.slice(0, cnt).every(Boolean)) {\n"
            "                    su.relightTimer = 1.25;\n"
            "                  }\n"
            "                }"
        )
        if old_hit_k in code:
            code = code.replace(old_hit_k, new_hit_k, 1)
            print("  [OK] Wired Standup disc hits to turn target dark in physics.js")

    if "su.discHitDark[nearK] = true;" not in code:
        old_hit_near = "                    if (su.discFlashes) su.discFlashes[nearK] = 1.0;"
        new_hit_near = (
            "                    if (su.discFlashes) su.discFlashes[nearK] = 1.0;\n"
            "                    if (su.discHitDark) {\n"
            "                      su.discHitDark[nearK] = true;\n"
            "                      const cnt = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));\n"
            "                      if (cnt >= 2 && su.discHitDark.slice(0, cnt).every(Boolean)) {\n"
            "                        su.relightTimer = 1.25;\n"
            "                      }\n"
            "                    }"
        )
        if old_hit_near in code:
            code = code.replace(old_hit_near, new_hit_near, 1)

    # 4. Relight all standup target discs when starting a new game / resetting balls
    if "for (const su of standupTargets) { su.discHitDark = [false, false, false];" not in code:
        reset_anchor = "  function resetBalls() {"
        if reset_anchor in code:
            code = code.replace(
                reset_anchor,
                reset_anchor + "\n    for (const su of standupTargets) { su.discHitDark = [false, false, false]; su.relightTimer = 0; }",
                1,
            )
            print("  [OK] Relit all Standup Target discs on resetBalls() in physics.js")

    write_text(rel, code)


# =============================================================================
# 3. RENDERER.JS: BACKLIT GLOW THAT GOES DARK WHEN HIT + CLASSIC TARGET FACES
# =============================================================================
BACKLIT_STANDUP_RENDER_JS = r'''    // Moldable 1/2/3-Target Standup Banks — Backlit While Active, Goes Dark When Hit (v3.9.16)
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

      // Inherit active Slingshot cover style by default so Standups & Slingshots match cleanly!
      const slingDefaultStyle = (physics.slingshots && physics.slingshots[0] && physics.slingshots[0].coverStyle) || 'match';
      const styleId = su.coverStyle || slingDefaultStyle;
      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);

      const faceStyle = su.targetStyle || 'bullseye';
      const discR = Math.max(5.5, Math.min((su.r || 10) * 0.80, fLen / (count * 2.3)));
      const faceAngle = Math.atan2(fy, fx);
      const pulse = 0.86 + 0.14 * Math.sin(nowMs * 0.006);

      ctx.save();

      // 1. Backlit lamp halo BEHIND each un-hit target disc (goes DARK the moment it is hit!)
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const isDark = Boolean(su.discHitDark && su.discHitDark[k]);
        const gx = p0.x + fx * t + nx * (discR * 0.65);
        const gy = p0.y + fy * t + ny * (discR * 0.65);

        if (!state.tilted && (!isDark || dFlash > 0.12)) {
          const glowR = discR * (dFlash > 0.12 ? 2.15 : 1.75);
          const glow = ctx.createRadialGradient(gx, gy, 1.2, gx, gy, glowR);
          if (dFlash > 0.12) {
            glow.addColorStop(0, 'rgba(255, 255, 235, 0.96)');
            glow.addColorStop(0.55, 'rgba(255, 224, 110, 0.58)');
            glow.addColorStop(1, 'rgba(255, 180, 40, 0)');
          } else {
            glow.addColorStop(0, `rgba(255, 246, 185, ${(0.82 * pulse).toFixed(2)})`);
            glow.addColorStop(0.5, `rgba(255, 206, 84, ${(0.42 * pulse).toFixed(2)})`);
            glow.addColorStop(1, 'rgba(255, 170, 30, 0)');
          }
          ctx.fillStyle = glow;
          ctx.beginPath();
          ctx.arc(gx, gy, glowR, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // 2. 1, 2, or 3 Classic Backlit Target Discs (BULLSEYE / STAR / STRIPE / SOLID)
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const isDark = Boolean(su.discHitDark && su.discHitDark[k]) && dFlash <= 0.12;
        const dx = p0.x + fx * t + nx * (discR * 0.45);
        const dy = p0.y + fy * t + ny * (discR * 0.45);

        // Leaf-switch backing shadow
        ctx.fillStyle = 'rgba(0, 0, 0, 0.45)';
        ctx.beginPath();
        ctx.arc(dx + 1.4, dy + 2.0, discR + 0.7, 0, Math.PI * 2);
        ctx.fill();

        const accentCol = su.color || '#ffd000';

        if (faceStyle === 'bullseye') {
          // Classic Bally White Bullseye Target (bright backlit ivory when active, dim shadowed when hit!)
          const ringCol = (accentCol.toLowerCase() === '#ffd000' || accentCol.toLowerCase() === '#f8fafc')
            ? '#d91e2a'
            : accentCol;
          const bGrad = ctx.createRadialGradient(dx - discR * 0.22, dy - discR * 0.22, 1, dx, dy, discR);
          if (dFlash > 0.12) {
            bGrad.addColorStop(0, '#ffffff');
            bGrad.addColorStop(1, '#fff5c2');
          } else if (isDark) {
            bGrad.addColorStop(0, '#78716c');
            bGrad.addColorStop(1, '#3f3a36');
          } else {
            bGrad.addColorStop(0, '#ffffff');
            bGrad.addColorStop(0.7, '#faf3e0');
            bGrad.addColorStop(1, '#d6c8a8');
          }
          ctx.fillStyle = bGrad;
          ctx.strokeStyle = isDark ? '#1c1917' : '#3b2408';
          ctx.lineWidth = 1.3;
          ctx.beginPath();
          ctx.arc(dx, dy, discR, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          // Concentric Bullseye Rings (dims cleanly when hit dark)
          ctx.save();
          ctx.globalAlpha = isDark ? 0.45 : 0.96;
          ctx.strokeStyle = ringCol;
          ctx.lineWidth = Math.max(1.2, discR * 0.19);
          ctx.beginPath();
          ctx.arc(dx, dy, discR * 0.68, 0, Math.PI * 2);
          ctx.stroke();
          ctx.beginPath();
          ctx.arc(dx, dy, discR * 0.36, 0, Math.PI * 2);
          ctx.stroke();
          ctx.fillStyle = ringCol;
          ctx.beginPath();
          ctx.arc(dx, dy, Math.max(1.4, discR * 0.16), 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        } else {
          // Translucent Colored Target Disc (STAR / STRIPE / SOLID) — backlit bright vs dark matte
          const fGrad = ctx.createRadialGradient(dx - discR * 0.28, dy - discR * 0.28, 1.2, dx, dy, discR);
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
          ctx.arc(dx, dy, discR, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          if (faceStyle === 'star') {
            ctx.save();
            ctx.fillStyle = isDark ? 'rgba(200, 195, 185, 0.35)' : '#ffffff';
            drawStarOn(ctx, dx, dy, 5, discR * 0.66, discR * 0.29);
            ctx.fill();
            ctx.restore();
          } else if (faceStyle === 'stripe') {
            ctx.save();
            ctx.translate(dx, dy);
            ctx.rotate(faceAngle);
            ctx.strokeStyle = isDark ? 'rgba(200, 195, 185, 0.32)' : '#ffffff';
            ctx.lineWidth = Math.max(1.5, discR * 0.26);
            ctx.beginPath();
            ctx.moveTo(-discR * 0.68, 0);
            ctx.lineTo(discR * 0.68, 0);
            ctx.stroke();
            ctx.restore();
          } else {
            // Classic center chrome rivet
            ctx.fillStyle = isDark ? '#64748b' : '#d0dbe6';
            ctx.strokeStyle = '#2d353d';
            ctx.lineWidth = 0.85;
            ctx.beginPath();
            ctx.arc(dx, dy, Math.max(1.5, discR * 0.24), 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          }
        }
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
    """Upgrade Standup Targets to backlit-dark-on-hit + classic face styles & add backlight to standing Drop Targets."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace Standup Banks draw loop in renderer.js
    su_idx = code.find("for (const su of (physics.standupTargets || []))")
    if su_idx != -1:
        line_start = code.rfind("\n", 0, su_idx) + 1
        prev_nl = code.rfind("\n", 0, line_start - 1)
        if prev_nl != -1 and code[prev_nl + 1:line_start].strip().startswith("//"):
            line_start = prev_nl + 1
        code, ok_su = replace_balanced_braces(code, line_start, BACKLIT_STANDUP_RENDER_JS)
        if ok_su:
            print("  [OK] Upgraded Standup Targets to backlit-dark-on-hit & classic target face styles in renderer.js")
        else:
            print("  [ERROR] Could not replace standupTargets draw loop in renderer.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [ERROR] Could not locate physics.standupTargets draw loop in renderer.js", file=sys.stderr)
        sys.exit(1)

    # 2. Add warm backlit glow behind standing (un-hit) Drop Targets that goes dark when knocked down
    if "v3.9.16 Drop Target Backlight" not in code:
        dt_anchor = "    for (const dt of physics.dropTargets) {"
        if dt_anchor in code:
            dt_backlight = (
                dt_anchor + "\n"
                "      // v3.9.16 Drop Target Backlight (glows warmly while up, goes dark when dropped!)\n"
                "      if (!state.tilted && !dt.down) {\n"
                "        ctx.save();\n"
                "        const dtGlow = ctx.createRadialGradient(dt.x, dt.y, 1.5, dt.x, dt.y, (dt.r || 10) * 1.75);\n"
                "        dtGlow.addColorStop(0, 'rgba(255, 244, 170, 0.72)');\n"
                "        dtGlow.addColorStop(0.55, 'rgba(255, 198, 66, 0.30)');\n"
                "        dtGlow.addColorStop(1, 'rgba(255, 160, 20, 0)');\n"
                "        ctx.fillStyle = dtGlow;\n"
                "        ctx.beginPath();\n"
                "        ctx.arc(dt.x, dt.y, (dt.r || 10) * 1.75, 0, Math.PI * 2);\n"
                "        ctx.fill();\n"
                "        ctx.restore();\n"
                "      }"
            )
            code = code.replace(dt_anchor, dt_backlight, 1)
            print("  [OK] Added backlit glow to standing Drop Targets (goes dark when knocked down) in renderer.js")

    write_text(rel, code)


# =============================================================================
# 4. TABLEEDITOR.JS: WIRE 🎯 FACE STYLE CYCLING & DEFAULT BULLSEYE ON NEW BANKS
# =============================================================================
def patch_table_editor_js() -> None:
    """Wire 🎯 FACE target style cycling (BULLSEYE / STAR / STRIPE / SOLID) in tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Default newly placed Standup Banks to classic 'bullseye' target face
    if "targetStyle: 'bullseye'," not in code:
        code = code.replace(
            "        color: '#ffd000',",
            "        color: '#ffd000',\n        targetStyle: 'bullseye',",
            1,
        )

    # 2. Sync #edTargetStyleBtn state inside updateInspectorUI()
    if "edTargetStyleBtn" not in code.split("function updateInspectorUI")[1].split("function syncLiveTable")[0]:
        cnt_anchor = "      _cntBtn.textContent = `🎯 ${curCnt} TGT`;\n    }"
        style_sync = (
            cnt_anchor + "\n"
            "    const _styleBtn = document.getElementById('edTargetStyleBtn');\n"
            "    if (_styleBtn) {\n"
            "      _styleBtn.disabled = !isSu;\n"
            "      const curSt = isSu ? String(item.targetStyle || 'bullseye').toUpperCase() : 'BULLSEYE';\n"
            "      _styleBtn.textContent = `🎯 FACE: ${curSt}`;\n"
            "    }"
        )
        if cnt_anchor in code:
            code = code.replace(cnt_anchor, style_sync, 1)
            print("  [OK] Synced #edTargetStyleBtn inside updateInspectorUI() in tableEditor.js")
        else:
            print("  [WARN] Could not locate _cntBtn inside updateInspectorUI()", file=sys.stderr)

    # 3. Bind #edTargetStyleBtn click handler (with Lock guard & Undo)
    if "const TARGET_FACE_STYLES =" not in code:
        style_handler = r'''
  // v3.9.16 🎯 FACE Classic Target Style Cycler (BULLSEYE / STAR / STRIPE / SOLID)
  const TARGET_FACE_STYLES = ['bullseye', 'star', 'stripe', 'solid'];
  document.getElementById('edTargetStyleBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    const item = getSelectedItem();
    if (!item || !selected || (selected.kind !== 'standupTarget' && selected.kind !== 'standupCorner')) return;
    if (isRefLocked(selected)) {
      backglass.setStatus('🔒 Item is LOCKED — unlock it first to change target face style.');
      return;
    }
    pushUndo();
    const cur = item.targetStyle || 'bullseye';
    const next = TARGET_FACE_STYLES[(TARGET_FACE_STYLES.indexOf(cur) + 1) % TARGET_FACE_STYLES.length];
    item.targetStyle = next;
    syncLiveTable(false);
    backglass.setStatus(`Target face style set to ${next.toUpperCase()} (press C for color, Save to keep).`);
  });
'''
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            style_handler + "\n  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            1,
        )
        print("  [OK] Bound 🎯 FACE target style cycler in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.16 — Backlit Targets Going Dark on Hit & Classic Target Face Styles...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.16! Now run:")
    print('  ./Deploy.sh push "v3.9.16: Backlit targets going dark on hit & classic target face styles"')


if __name__ == "__main__":
    main()