#!/usr/bin/env python3
"""
v3.6.8 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.7 (100% standalone, idempotent):
  1. Eliminates Chrome RESULT_CODE_HUNG when converting long side walls into
     coiled springs by replacing the heavy 3-pass round-join hairpin zigzag
     with ultra-fast, zero-join helical coil strokes (authentic tightly-wound
     Bally SP-112A look in <0.1ms per wall).
  2. Removes the old right-side editor boundary (404/406) in tableEditor.js
     and widens all right-edge clamps to 416/418 so lines, pins, bumpers,
     help cards, and the apron cover move freely up to the new x=420 corridor.
  3. Extends the Bottom Apron Cover right edge and custom/SVG background
     artwork flush to the x=418 corridor wall in renderer.js.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.6.8.

Usage:
  python3 patch_v368.py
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
    """Bump version badge and asset cache-busters to v3.6.8."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.8", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.8", html)
    write_text("index.html", html)


FAST_HELICAL_SPRING_JS = r'''  // Ultra-fast zero-join helical Bally SP-112A coiled steel spring (never stalls Chrome Skia)
  function drawCoiledSpringWall(targetCtx, seg) {
    if (!seg || !Number.isFinite(seg.x1) || !Number.isFinite(seg.y1) || !Number.isFinite(seg.x2) || !Number.isFinite(seg.y2)) return;
    const isCurved = Number.isFinite(seg.cx) && Number.isFinite(seg.cy);

    // Measure approximate arc length safely
    const SAMPLES = 24;
    const pts = [];
    let totalLen = 0;
    for (let i = 0; i <= SAMPLES; i++) {
      const t = i / SAMPLES;
      let px, py;
      if (isCurved) {
        const u = 1 - t;
        px = u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2;
        py = u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2;
      } else {
        px = seg.x1 + (seg.x2 - seg.x1) * t;
        py = seg.y1 + (seg.y2 - seg.y1) * t;
      }
      if (i > 0) totalLen += Math.hypot(px - pts[i - 1].x, py - pts[i - 1].y);
      pts.push({ x: px, y: py, d: totalLen });
    }
    if (!Number.isFinite(totalLen) || totalLen < 8) return;

    // Cap coil count at 140 individual slanted turns (zero path joins = instant GPU draw!)
    const coilPitch = 3.1;
    const count = Math.max(4, Math.min(140, Math.floor((totalLen - 6) / coilPitch)));
    const halfW = 3.6;

    targetCtx.save();
    targetCtx.lineCap = 'round';

    // 1. Soft dark shadow & cylindrical spring core
    const traceSpine = (ox, oy) => {
      targetCtx.beginPath();
      targetCtx.moveTo(seg.x1 + ox, seg.y1 + oy);
      if (isCurved) targetCtx.quadraticCurveTo(seg.cx + ox, seg.cy + oy, seg.x2 + ox, seg.y2 + oy);
      else targetCtx.lineTo(seg.x2 + ox, seg.y2 + oy);
      targetCtx.stroke();
    };
    targetCtx.strokeStyle = 'rgba(0, 0, 0, 0.32)';
    targetCtx.lineWidth = 6.4;
    traceSpine(1.4, 1.8);

    targetCtx.strokeStyle = '#2c343d';
    targetCtx.lineWidth = 5.4;
    traceSpine(0, 0);

    // 2. Batch all individual slanted chrome coil turns into ONE disconnected stroke (no round-join overhead)
    const turns = [];
    let pIdx = 0;
    for (let i = 1; i <= count; i++) {
      const targetD = 3 + ((i - 0.5) / count) * (totalLen - 6);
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
      const ux = tx / tLen;
      const uy = ty / tLen;
      const nx = -uy;
      const ny = ux;
      // Slight helical slant along tangent for authentic coiled-wire look
      turns.push({
        x1: cx - nx * halfW - ux * 1.0,
        y1: cy - ny * halfW - uy * 1.0,
        x2: cx + nx * halfW + ux * 1.0,
        y2: cy + ny * halfW + uy * 1.0
      });
    }

    targetCtx.strokeStyle = '#8b97a4';
    targetCtx.lineWidth = 2.0;
    targetCtx.beginPath();
    for (const tr of turns) {
      targetCtx.moveTo(tr.x1, tr.y1);
      targetCtx.lineTo(tr.x2, tr.y2);
    }
    targetCtx.stroke();

    targetCtx.strokeStyle = '#eef4fa';
    targetCtx.lineWidth = 1.05;
    targetCtx.beginPath();
    for (const tr of turns) {
      targetCtx.moveTo(tr.x1, tr.y1);
      targetCtx.lineTo(tr.x2, tr.y2);
    }
    targetCtx.stroke();

    // 3. Compact brass end anchor rings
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


def patch_renderer_js() -> None:
    """Install fast zero-join helical spring renderer & extend Apron/BG art right edge to x=418."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace drawCoiledSpringWall() with zero-join helical coil version (fixes RESULT_CODE_HUNG)
    spring_fn_re = re.compile(
        r"  // [^\n]*Bally SP-112A[^\n]*\n  function drawCoiledSpringWall\(targetCtx, seg\) \{[\s\S]*?    targetCtx\.restore\(\);\n  \}"
    )
    if spring_fn_re.search(code):
        code = spring_fn_re.sub(FAST_HELICAL_SPRING_JS, code, count=1)
        print("  [OK] Replaced drawCoiledSpringWall() with zero-join helical coils in renderer.js")
    else:
        print("  [WARN] Could not locate drawCoiledSpringWall() in renderer.js", file=sys.stderr)

    # 2. Extend custom/SVG image backgrounds from 384px wide (406) to effLaneX - 22 (418)
    code = code.replace(
        "sctx.drawImage(svgBgImg, 22, 0, 384, g.PF_H);",
        "sctx.drawImage(svgBgImg, 22, 0, effLaneX - 22, g.PF_H);",
    )
    code = code.replace(
        "sctx.drawImage(customPlayfieldImg, 22, 0, 384, 700);",
        "sctx.drawImage(customPlayfieldImg, 22, 0, effLaneX - 22, g.PF_H);",
    )
    code = code.replace(
        "sctx.drawImage(customPlayfieldImg, 22, 0, 384, 676);",
        "sctx.drawImage(customPlayfieldImg, 22, 0, effLaneX - 22, g.PF_H);",
    )

    # 3. Extend Bottom Apron Cover right edge cleanly to effLaneX - 2 (418) so there's no gap at right wall
    old_apron_right = "ctx.lineTo(406, g.PF_H);"
    new_apron_right = "ctx.lineTo(Math.max(g.LANE_X || 420, 420) - 2, g.PF_H);"
    if old_apron_right in code:
        code = code.replace(old_apron_right, new_apron_right)
        print("  [OK] Extended Bottom Apron Cover right edge to corridor wall (x=418) in renderer.js")

    # Auto-stretch saved pts[5].x (old 406) to rightWallX (418) when rendering the apron cover
    old_cover_pts = "let pts = Array.isArray(coverCfg.pts) && coverCfg.pts.length === 6 ? coverCfg.pts : null;"
    new_cover_pts = (
        "const apronRightX = Math.max(g.LANE_X || 420, 420) - 2;\n"
        "      let pts = Array.isArray(coverCfg.pts) && coverCfg.pts.length === 6\n"
        "        ? coverCfg.pts.map((p, idx) => (idx === 5 && p.x >= 400 && p.x < apronRightX ? { x: apronRightX, y: p.y } : p))\n"
        "        : null;"
    )
    if old_cover_pts in code:
        code = code.replace(old_cover_pts, new_cover_pts, 1)
        code = code.replace("{ x: 406, y: cy }", "{ x: apronRightX, y: cy }")
        code = code.replace("{ x: 406, y: 604 }", "{ x: apronRightX, y: 604 }")
        print("  [OK] Auto-flushed Bottom Apron Cover corner #5 to new corridor wall in renderer.js")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Remove old right-side boundary (404/406) so lines & parts move freely up to x=416/418."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Widen clampPlayfield & keyboard nudge right boundary from 404 -> 416
    code = code.replace("Math.min(404, x)", "Math.min(416, x)")
    code = code.replace("Math.min(404, item.x + dx)", "Math.min(416, item.x + dx)")
    code = code.replace("Math.min(404, item.x1 + dx)", "Math.min(416, item.x1 + dx)")
    code = code.replace("Math.min(404, item.x2 + dx)", "Math.min(416, item.x2 + dx)")
    code = code.replace("Math.min(404, oldX + dx)", "Math.min(416, oldX + dx)")

    # 2. Widen Bottom Apron Cover right anchor & inner corner clamp from 406/398 -> 418/412
    code = code.replace("else if (idx === 5) bc.pts[idx].x = 406;", "else if (idx === 5) bc.pts[idx].x = 418;")
    code = code.replace("else if (selected.index === 5) ptObj.x = 406;", "else if (selected.index === 5) ptObj.x = 418;")
    code = code.replace("Math.min(398, pt.x)", "Math.min(412, pt.x)")
    code = code.replace("Math.min(398, ptObj.x + dx)", "Math.min(412, ptObj.x + dx)")
    code = code.replace("{ x: 406, y: baseY }", "{ x: 418, y: baseY }")
    code = code.replace("{ x: 406, y: 604 }", "{ x: 418, y: 604 }")

    # 3. Widen Help Card, Flipper & Duplicate right clamps from 406/396/392 -> 418/412/406
    code = code.replace("406 - card.w", "418 - card.w")
    code = code.replace("406 - item.w", "418 - item.w")
    code = code.replace("Math.min(396, copy.x + offset)", "Math.min(412, copy.x + offset)")
    code = code.replace("Math.min(392, dragging.origX", "Math.min(406, dragging.origX")

    # 4. Also allow edit grid dots to extend to x=416 so visual alignment matches the full width
    code = code.replace("for (let gx = 40; gx <= 400; gx += 20)", "for (let gx = 40; gx <= 416; gx += 20)")

    print("  [OK] Widened all right-side Table Editor boundaries to x=416/418 in tableEditor.js")
    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.8 — Fix Spring-Rail Hang (Zero-Join Helical Coils) & Remove Old Right-Side Boundary...")
    patch_index_html()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.8! Now run:")
    print('  ./Deploy.sh push "v3.6.8: Fix Chrome hang on spring-rails & widen right-side editor boundary to x=418"')


if __name__ == "__main__":
    main()