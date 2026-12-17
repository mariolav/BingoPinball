#!/usr/bin/env python3
"""
v3.6.13 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Self-contained, idempotent patcher that cleanly applies:
  - v3.6.9: Full-height Red Rocket / Gold Vault / Blue Rocket sunburst & live-moving Help Cards
  - v3.6.11: Sofia Tiger Soccer JSON preset & matching Backglass artwork
  - v3.6.13: Loop-safe, zero-while helical Bally SP-112A coiled spring renderer
             (prevents Chrome Page Unresponsive / RESULT_CODE_HUNG on spring-rails)

Usage:
  python3 patch_v369.py
"""

import re
import sys
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")

# =============================================================================
# SOFIA TIGER & SOCCER VECTOR BACKGROUND PRESET (for 3-year-old Sofia!)
# =============================================================================
SOFIA_TIGER_SOCCER_PRESET_JS = r"""  sofiaTigerSoccer: {
    name: 'SOFIA TIGER SOCCER',
    glassBg: 'linear-gradient(180deg, #1b5e20 0%, #2e7d32 45%, #e65100 84%, #4e2204 100%)',
    marqueeBg: 'linear-gradient(180deg, #ff8f00 0%, #e65100 55%, #8c2d04 100%)',
    bgGradient: [[0, '#2e7d32'], [0.48, '#388e3c'], [0.78, '#f57c00'], [1, '#bf360c']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 420, r: 580, rays: 20, colorA: 'rgba(255,243,176,0.16)', colorB: 'rgba(14,56,22,0.10)' },
      // Soccer pitch center circle & halfway line
      { type: 'circle', x: 214, y: 420, r: 78, fill: 'rgba(255,255,255,0.06)', stroke: 'rgba(255,255,255,0.45)', lineWidth: 2.5 },
      { type: 'rect', x: 214, y: 420, w: 360, h: 3, r: 1, fill: 'rgba(255,255,255,0.38)' },
      // Playful tiger stripes along left & right borders
      { type: 'ellipse', x: 46, y: 210, rx: 28, ry: 7, rot: 0.25, fill: '#261408' },
      { type: 'ellipse', x: 44, y: 260, rx: 32, ry: 7, rot: 0.18, fill: '#261408' },
      { type: 'ellipse', x: 48, y: 312, rx: 26, ry: 7, rot: 0.22, fill: '#261408' },
      { type: 'ellipse', x: 382, y: 210, rx: 28, ry: 7, rot: -0.25, fill: '#261408' },
      { type: 'ellipse', x: 384, y: 260, rx: 32, ry: 7, rot: -0.18, fill: '#261408' },
      { type: 'ellipse', x: 380, y: 312, rx: 26, ry: 7, rot: -0.22, fill: '#261408' },
      // Cute golden tiger face badge in center-upper playfield
      { type: 'circle', x: 184, y: 272, r: 14, fill: '#ff9800', stroke: '#3e1f08', lineWidth: 2 },
      { type: 'circle', x: 244, y: 272, r: 14, fill: '#ff9800', stroke: '#3e1f08', lineWidth: 2 },
      { type: 'circle', x: 214, y: 306, r: 38, fill: '#ffa726', stroke: '#3e1f08', lineWidth: 2.5 },
      { type: 'ellipse', x: 214, y: 318, rx: 20, ry: 14, fill: '#fff3e0' },
      { type: 'circle', x: 200, y: 298, r: 4.5, fill: '#261408' },
      { type: 'circle', x: 228, y: 298, r: 4.5, fill: '#261408' },
      { type: 'polygon', pts: [[208, 311], [220, 311], [214, 318]], fill: '#d84315' },
      // Classic black & white soccer ball in center circle
      { type: 'circle', x: 214, y: 420, r: 28, fill: '#ffffff', stroke: '#1b2631', lineWidth: 2.5 },
      { type: 'polygon', pts: [[214, 408], [225, 416], [221, 429], [207, 429], [203, 416]], fill: '#1b2631' },
      // Sparkling stars & Sofia banner
      { type: 'stars', fill: '#fff59d', pts: [[92, 92, 7], [214, 58, 9], [336, 92, 7], [96, 510, 6], [332, 510, 6]] },
      { type: 'text', x: 214, y: 368, text: 'SOFIA TIGER GOAL!', size: 15, fill: '#fff59d', stroke: '#4e2204' }
    ]
  },
"""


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
    """Bump version to v3.6.14 and add the 🐯⚽ SOFIA TIGER preset button to #bgJsonModal."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.14", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.14", html)

    if 'data-bgpreset="sofiaTigerSoccer"' not in html:
        sofia_btn = (
            '<button type="button" data-bgpreset="sofiaTigerSoccer" '
            'class="bg-json-preset px-2 py-1 rounded text-[11px] font-oswald font-bold '
            'bg-orange-700 hover:bg-orange-600 text-amber-100 border border-amber-300/60">'
            '🐯⚽ SOFIA TIGER</button>\n        '
        )
        anchor = '<button type="button" data-bgpreset="goldVault"'
        if anchor in html:
            html = html.replace(anchor, sofia_btn + anchor, 1)
            print("  [OK] Added 🐯⚽ SOFIA TIGER preset button to #bgJsonModal in index.html")
        else:
            print("  [WARN] Could not locate goldVault preset button in index.html", file=sys.stderr)

    write_text("index.html", html)


def patch_physics_js() -> None:
    """Ensure reloadGeometry() in physics.js live-syncs apronCards."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "apronCards.length = 0;" not in code:
        anchor = "    posts.length = 0;"
        if anchor in code:
            code = code.replace(
                anchor,
                "    apronCards.length = 0;\n"
                "    for (const card of (g.apronCards || [])) apronCards.push({ ...card, hover: false });\n"
                + anchor,
                1,
            )
            print("  [OK] Added apronCards rebuild to reloadGeometry() in physics.js")
    else:
        print("  [OK] reloadGeometry() in physics.js already rebuilds apronCards")

    write_text(rel, code)


def patch_renderer_js() -> None:
    """Fix sunburst height, live Help Cards, and install loop-safe zero-while spring-rail renderer."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Extend sunburst radius in drawVectorBgJson() so rays always reach the top arch border
    old_sunburst = "const cx = sh.cx ?? 214, cy = sh.cy ?? 380, r = sh.r ?? 320;"
    new_sunburst = "const cx = sh.cx ?? 214, cy = sh.cy ?? 380, r = Math.max(sh.r ?? 560, 560);"
    if old_sunburst in code:
        code = code.replace(old_sunburst, new_sunburst, 1)
        print("  [OK] Extended drawVectorBgJson() sunburst radius to >= 560px in renderer.js")

    # 2. Render Help Cards directly from live g.apronCards so dragging moves the card immediately
    old_cards_loop = "    for (const card of physics.apronCards) {"
    new_cards_loop = "    for (const card of (g.apronCards || physics.apronCards || [])) {"
    if old_cards_loop in code:
        code = code.replace(old_cards_loop, new_cards_loop, 1)
        print("  [OK] Switched Help Card renderer to live g.apronCards in renderer.js")

    # 3. Replace drawCoiledSpringWall() with a 100% loop-safe, zero-while helical spring renderer
    safe_spring_fn = r'''  // Loop-safe zero-while helical Bally SP-112A coiled spring (cannot hang Chrome)
  function drawCoiledSpringWall(targetCtx, seg) {
    if (!seg || !Number.isFinite(seg.x1) || !Number.isFinite(seg.y1) || !Number.isFinite(seg.x2) || !Number.isFinite(seg.y2)) return;
    const isCurved = Number.isFinite(seg.cx) && Number.isFinite(seg.cy);

    const SAMPLES = 24;
    let prevX = seg.x1;
    let prevY = seg.y1;
    let totalLen = 0;
    for (let i = 1; i <= SAMPLES; i++) {
      const t = i / SAMPLES;
      const u = 1 - t;
      const px = isCurved ? (u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2) : (seg.x1 + (seg.x2 - seg.x1) * t);
      const py = isCurved ? (u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2) : (seg.y1 + (seg.y2 - seg.y1) * t);
      totalLen += Math.hypot(px - prevX, py - prevY);
      prevX = px;
      prevY = py;
    }
    if (!Number.isFinite(totalLen) || totalLen < 8) return;

    const count = Math.max(4, Math.min(110, Math.floor((totalLen - 6) / 3.2)));
    const halfW = 4.2;

    targetCtx.save();
    targetCtx.lineCap = 'round';

    // Shadow & dark steel core spine
    targetCtx.strokeStyle = 'rgba(0, 0, 0, 0.30)';
    targetCtx.lineWidth = 6.0;
    targetCtx.beginPath();
    targetCtx.moveTo(seg.x1 + 1.2, seg.y1 + 1.5);
    if (isCurved) targetCtx.quadraticCurveTo(seg.cx + 1.2, seg.cy + 1.5, seg.x2 + 1.2, seg.y2 + 1.5);
    else targetCtx.lineTo(seg.x2 + 1.2, seg.y2 + 1.5);
    targetCtx.stroke();

    targetCtx.strokeStyle = '#2c343d';
    targetCtx.lineWidth = 5.0;
    targetCtx.beginPath();
    targetCtx.moveTo(seg.x1, seg.y1);
    if (isCurved) targetCtx.quadraticCurveTo(seg.cx, seg.cy, seg.x2, seg.y2);
    else targetCtx.lineTo(seg.x2, seg.y2);
    targetCtx.stroke();

    // Direct parametric sampling (zero while loops = guaranteed fast O(count) finish)
    const turns = [];
    for (let i = 1; i <= count; i++) {
      const t = i / (count + 1);
      const u = 1 - t;
      const cx = isCurved ? (u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2) : (seg.x1 + (seg.x2 - seg.x1) * t);
      const cy = isCurved ? (u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2) : (seg.y1 + (seg.y2 - seg.y1) * t);
      const tx = isCurved ? (2 * u * (seg.cx - seg.x1) + 2 * t * (seg.x2 - seg.cx)) : (seg.x2 - seg.x1);
      const ty = isCurved ? (2 * u * (seg.cy - seg.y1) + 2 * t * (seg.y2 - seg.cy)) : (seg.y2 - seg.y1);
      const tLen = Math.hypot(tx, ty) || 1;
      const ux = tx / tLen;
      const uy = ty / tLen;
      const nx = -uy;
      const ny = ux;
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
    targetCtx.lineWidth = 1.0;
    targetCtx.beginPath();
    for (const tr of turns) {
      targetCtx.moveTo(tr.x1, tr.y1);
      targetCtx.lineTo(tr.x2, tr.y2);
    }
    targetCtx.stroke();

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

    spring_fn_re = re.compile(
        r"(?:  // [^\n]*(?:Bally SP-112A|Loop-safe|coiled)[^\n]*\n)?  function drawCoiledSpringWall\(targetCtx, seg\) \{[\s\S]*?    targetCtx\.restore\(\);\n  \}"
    )
    if spring_fn_re.search(code):
        code = spring_fn_re.sub(safe_spring_fn, code, count=1)
        print("  [OK] Replaced drawCoiledSpringWall() with zero-while loop-safe version in renderer.js")
    else:
        print("  [WARN] Could not locate drawCoiledSpringWall() in renderer.js", file=sys.stderr)

    # 4. Clean up any broken __frameSavedDepth try/finally snippet if an earlier partial run injected it
    if "const __frameSavedDepth = true;" in code:
        code = code.replace(
            "  function draw(nowMs) {\n    if (!table) return;\n    const __frameSavedDepth = true;\n    try {",
            "  function draw(nowMs) {\n    if (!table) return;",
            1,
        )
        code = code.replace(
            "    } finally {\n      ctx.setTransform(1, 0, 0, 1, 0, 0);\n    }\n  }\n\n  return {\n    loadTable,",
            "\n  return {\n    loadTable,",
            1,
        )
        print("  [OK] Cleaned up experimental try/finally wrapper in renderer.js")

    write_text(rel, code)


def patch_backglass_js() -> None:
    """Add matching tiger & soccer glass art for Sofia's theme in backglass.js."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    if "SOFIA TIGER" not in code:
        anchor = "else if (vName.includes('NEON CYBER')) motif = 'neonCyber';"
        if anchor in code:
            code = code.replace(
                anchor,
                anchor + "\n    else if (vName.includes('SOFIA TIGER')) motif = 'sofiaTigerSoccer';",
                1,
            )
            print("  [OK] Added SOFIA TIGER motif detection to renderMatchingBackglassArt() in backglass.js")

    if "motif === 'sofiaTigerSoccer'" not in code:
        tiger_bg_block = r"""    if (motif === 'sofiaTigerSoccer') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 22, 'rgba(255, 240, 175, 0.14)', 'rgba(18, 72, 36, 0.12)');
      // Soccer ball & golden tiger stripe accents on the backglass
      gctx.save();
      gctx.translate(w * 0.14, h * 0.26);
      gctx.fillStyle = 'rgba(255, 252, 240, 0.72)';
      gctx.strokeStyle = 'rgba(24, 34, 44, 0.65)';
      gctx.lineWidth = 2;
      gctx.beginPath(); gctx.arc(0, 0, 22, 0, Math.PI * 2); gctx.fill(); gctx.stroke();
      gctx.fillStyle = 'rgba(24, 34, 44, 0.65)';
      gctx.beginPath(); gctx.arc(0, 0, 7, 0, Math.PI * 2); gctx.fill();
      gctx.restore();

      gctx.save();
      gctx.translate(w * 0.86, h * 0.26);
      gctx.fillStyle = 'rgba(255, 198, 64, 0.55)';
      for (let i = -1; i <= 1; i++) {
        gctx.beginPath();
        gctx.ellipse(0, i * 16, 22, 6, -0.2, 0, Math.PI * 2);
        gctx.fill();
      }
      gctx.restore();
    } else if """
        if "    if (motif === 'galacticRamp') {" in code:
            code = code.replace(
                "    if (motif === 'galacticRamp') {",
                tiger_bg_block.lstrip("\n") + "(motif === 'galacticRamp') {",
                1,
            )
            print("  [OK] Added Sofia Tiger & Soccer backglass artwork in backglass.js")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Extend sunburst radii, add Sofia Tiger preset, make selected springs visible & add F12 logs."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    code = code.replace(
        "{ type: 'sunburst', cx: 214, cy: 480, r: 360,",
        "{ type: 'sunburst', cx: 214, cy: 480, r: 560,",
    )
    code = code.replace(
        "{ type: 'sunburst', cx: 214, cy: 445, r: 340,",
        "{ type: 'sunburst', cx: 214, cy: 445, r: 560,",
    )
    code = code.replace(
        "{ type: 'sunburst', cx: 214, cy: 260, r: 340,",
        "{ type: 'sunburst', cx: 214, cy: 260, r: 560,",
    )

    if "sofiaTigerSoccer:" not in code:
        if "  goldVault: {" in code:
            code = code.replace(
                "  goldVault: {",
                SOFIA_TIGER_SOCCER_PRESET_JS + "  goldVault: {",
                1,
            )
            print("  [OK] Added sofiaTigerSoccer preset to VECTOR_BG_PRESETS in tableEditor.js")
        else:
            print("  [WARN] Could not locate goldVault preset in tableEditor.js", file=sys.stderr)

    # 1. Widen direct wall-line click priority (12px) so vertical side walls near posts select cleanly
    code = code.replace("distToWall(pt.x, pt.y, w) <= 8", "distToWall(pt.x, pt.y, w) <= 12")

    # 2. Replace solid 5px cyan selection bar over walls with a dashed translucent halo
    #    so coiled springs are immediately visible the moment you click 〰️ SPRING: ON
    old_sel_stroke = """        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 5;
        ctx.beginPath();"""
    new_sel_stroke = """        ctx.save();
        ctx.strokeStyle = 'rgba(56, 232, 255, 0.72)';
        ctx.lineWidth = 2.4;
        ctx.setLineDash([6, 4]);
        ctx.beginPath();"""
    if old_sel_stroke in code:
        code = code.replace(old_sel_stroke, new_sel_stroke, 1)
        code = code.replace(
            "        ctx.stroke();\n\n        // Emerald diamond curve-bend handle",
            "        ctx.stroke();\n        ctx.restore();\n\n        // Emerald diamond curve-bend handle",
            1,
        )
        print("  [OK] Switched selected-wall highlight to dashed halo so spring coils stay visible")

    # 3. Add clear F12 console logging & try/catch around the 〰️ SPRING toggle button
    if "[SpringRail]" not in code:
        old_toggle_body = """      pushUndo();
      item.isSpring = !Boolean(item.isSpring);
      syncLiveTable();"""
        new_toggle_body = """      try {
        pushUndo();
        item.isSpring = !Boolean(item.isSpring);
        console.info('[SpringRail] Wall #' + selected.index + ' isSpring=' + item.isSpring, {
          x1: item.x1, y1: item.y1, x2: item.x2, y2: item.y2, cx: item.cx, cy: item.cy
        });
        syncLiveTable();
      } catch (err) {
        console.error('[SpringRail] Failed to toggle spring:', err);
        backglass.setStatus('SPRING ERROR: ' + err.message);
        return;
      }"""
        if old_toggle_body in code:
            code = code.replace(old_toggle_body, new_toggle_body, 1)
            print("  [OK] Added F12 console diagnostics to 〰️ SPRING toggle in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.14 — Visible Spring Selection, Easy Wall Click & F12 Logging...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_backglass_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.14! Now run:")
    print('  ./Deploy.sh push "v3.6.14: Make selected spring coils visible, widen wall click & add F12 logging"')


if __name__ == "__main__":
    main()