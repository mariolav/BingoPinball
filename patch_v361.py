#!/usr/bin/env python3
"""
v3.6.1 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.0:
  1. Fixes stuck Left/Right flippers in js/engine/input.js by releasing
     flippers on window pointerup, canvas pointerleave, and window blur.
  2. Adds a declarative JSON Vector Art Renderer + raw <svg> renderer to
     js/engine/renderer.js so rich playfield backgrounds can be defined in
     plain JSON (or pasted as SVG from Inkscape/Figma/Boxy SVG) without code.
  3. Adds a 🖼️ BG JSON button & modal inside 🛠️ EDIT with 4 ready-to-use JSON
     presets (GOLD VAULT, RED ROCKET, BLUE ROCKET, NEON CYBER), live edit,
     Copy JSON, Clear, Undo support, and persistent SQLite storage.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.6.1.

Usage:
  python3 patch_v361.py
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


BG_JSON_MODAL_HTML = r'''
  <!-- MODAL: JSON / SVG VECTOR BACKGROUND ART IMPORTER -->
  <div id="bgJsonModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/80 p-4 backdrop-blur-xs">
    <div class="w-full max-w-xl rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-fuchsia-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-fuchsia-500/40 pb-2.5 mb-3">
        <h2 class="font-oswald text-lg tracking-wider text-fuchsia-300">🖼️ VECTOR BACKGROUND ART (JSON OR SVG)</h2>
        <button type="button" id="closeBgJsonBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-fuchsia-200 font-bold text-sm">✕</button>
      </div>
      <p class="text-xs text-stone-300 mb-2">
        Pick a built-in JSON art preset below, edit the JSON shapes, or paste an <strong>&lt;svg&gt;...&lt;/svg&gt;</strong> exported from Inkscape / Figma / Boxy SVG!
      </p>
      <div class="flex flex-wrap items-center gap-1.5 mb-2.5">
        <span class="font-oswald text-[10px] text-amber-300 tracking-wider mr-1">PRESETS:</span>
        <button type="button" data-bgpreset="goldVault" class="bg-json-preset px-2 py-1 rounded text-[11px] font-oswald font-bold bg-emerald-800 hover:bg-emerald-700 text-amber-200 border border-amber-300/60">💰 GOLD VAULT</button>
        <button type="button" data-bgpreset="redRocket" class="bg-json-preset px-2 py-1 rounded text-[11px] font-oswald font-bold bg-red-800 hover:bg-red-700 text-amber-100 border border-amber-300/60">🚀 RED ROCKET</button>
        <button type="button" data-bgpreset="blueRocket" class="bg-json-preset px-2 py-1 rounded text-[11px] font-oswald font-bold bg-blue-900 hover:bg-blue-800 text-sky-100 border border-sky-300/60">🛸 BLUE ROCKET</button>
        <button type="button" data-bgpreset="neonCyber" class="bg-json-preset px-2 py-1 rounded text-[11px] font-oswald font-bold bg-purple-900 hover:bg-purple-800 text-fuchsia-200 border border-fuchsia-300/60">⚡ NEON CYBER</button>
      </div>
      <textarea id="bgJsonTextarea" rows="10" spellcheck="false"
        placeholder='Paste JSON { "bgGradient": [...], "shapes": [...] } or raw <svg>...</svg> here...'
        class="w-full p-2.5 rounded-lg bg-black/80 border border-fuchsia-500/50 text-amber-100 font-mono-retro text-[11px] focus:outline-none focus:border-fuchsia-300 select-text"></textarea>
      <div class="mt-3 flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-1.5">
          <button type="button" id="btnCopyBgJson" class="px-3 py-1.5 rounded-lg bg-stone-800 hover:bg-stone-700 text-cyan-200 font-oswald font-bold text-xs border border-cyan-400/50">📋 COPY</button>
          <button type="button" id="btnClearBgJson" class="px-3 py-1.5 rounded-lg bg-stone-800 hover:bg-stone-700 text-rose-300 font-oswald font-bold text-xs border border-rose-400/50">↺ CLEAR CUSTOM BG</button>
        </div>
        <button type="button" id="btnApplyBgJson" class="retro-btn px-4 py-1.5 text-xs bg-gradient-to-b from-fuchsia-300 to-purple-500 text-stone-950 border border-fuchsia-100">✓ APPLY TO TABLE</button>
      </div>
    </div>
  </div>
'''


def patch_index_html() -> None:
    """Bump version to v3.6.1, add 🖼️ BG JSON button, and inject #bgJsonModal."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.1", html)

    if 'id="edBgJsonBtn"' not in html:
        bg_btn = (
            '            <button type="button" id="edBgJsonBtn" title="Import/Edit Vector Playfield Background as JSON or SVG (with Presets)"\n'
            '              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-fuchsia-200 border border-fuchsia-400/60 hover:brightness-110">\n'
            '              🖼️ BG JSON\n'
            '            </button>\n'
        )
        if 'id="edCycleThemeBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edCycleThemeBtn"',
                bg_btn + '            <button type="button" id="edCycleThemeBtn"',
                1,
            )
            print("  [OK] Added 🖼️ BG JSON button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate #edCycleThemeBtn in index.html", file=sys.stderr)

    if 'id="bgJsonModal"' not in html:
        if '<script type="module"' in html:
            html = html.replace('<script type="module"', BG_JSON_MODAL_HTML.strip() + '\n\n  <script type="module"', 1)
            print("  [OK] Added #bgJsonModal to index.html")

    write_text("index.html", html)


def patch_input_js() -> None:
    """Fix stuck flippers by releasing on window pointerup, canvas pointerleave, and window blur."""
    rel = "js/engine/input.js"
    code = read_text(rel)

    if "window.addEventListener('blur', releaseAllFlippers)" not in code:
        anchor = "  canvas.addEventListener('pointerup', endDrag);\n  canvas.addEventListener('pointercancel', endDrag);"
        replacement = (
            anchor
            + "\n  window.addEventListener('pointerup', endDrag);\n"
            + "  canvas.addEventListener('pointerleave', () => {\n"
            + "    if (canvasFlipSide) {\n"
            + "      physics.setFlipper(canvasFlipSide, false);\n"
            + "      canvasFlipSide = null;\n"
            + "    }\n"
            + "  });\n"
            + "  const releaseAllFlippers = () => {\n"
            + "    physics.setFlipper('left', false);\n"
            + "    physics.setFlipper('right', false);\n"
            + "    canvasFlipSide = null;\n"
            + "  };\n"
            + "  window.addEventListener('blur', releaseAllFlippers);\n"
            + "  document.addEventListener('visibilitychange', () => {\n"
            + "    if (document.hidden) releaseAllFlippers();\n"
            + "  });"
        )
        if anchor in code:
            code = code.replace(anchor, replacement, 1)
            print("  [OK] Fixed stuck flippers on window blur / pointerleave / pointerup in input.js")
        else:
            print("  [WARN] Could not locate canvas pointerup anchor in input.js", file=sys.stderr)
    else:
        print("  [OK] input.js already has stuck-flipper release guards")

    write_text(rel, code)


VECTOR_BG_RENDERER_FN = r'''
  // Declarative JSON Vector Background Art Renderer (draws rich layered playfield art from JSON)
  function drawVectorBgJson(g, vbg) {
    if (!vbg || typeof vbg !== 'object') return;
    const bgGrad = sctx.createLinearGradient(0, 0, 0, g.PF_H);
    const stops = Array.isArray(vbg.bgGradient) && vbg.bgGradient.length >= 2
      ? vbg.bgGradient
      : [[0, '#101d28'], [1, '#182b3a']];
    for (const [pos, col] of stops) {
      bgGrad.addColorStop(Math.max(0, Math.min(1, Number(pos) || 0)), String(col || '#111'));
    }
    sctx.fillStyle = bgGrad;
    sctx.fillRect(0, 0, g.PF_W, g.PF_H);

    for (const sh of (vbg.shapes || [])) {
      if (!sh || !sh.type) continue;
      sctx.save();
      if (typeof sh.alpha === 'number') sctx.globalAlpha = sh.alpha;

      if (sh.type === 'sunburst') {
        const cx = sh.cx ?? 214, cy = sh.cy ?? 380, r = sh.r ?? 320;
        const rays = Math.max(4, sh.rays || 18);
        sctx.translate(cx, cy);
        for (let i = 0; i < rays; i++) {
          sctx.fillStyle = i % 2 === 0 ? (sh.colorA || 'rgba(255,240,180,0.14)') : (sh.colorB || 'rgba(0,0,0,0.08)');
          sctx.beginPath();
          sctx.moveTo(0, 0);
          sctx.arc(0, 0, r, (i * Math.PI * 2) / rays, ((i + 1) * Math.PI * 2) / rays);
          sctx.closePath();
          sctx.fill();
        }
      } else if (sh.type === 'radial') {
        const cx = sh.cx ?? 214, cy = sh.cy ?? 240, r = sh.r ?? 90;
        const rg = sctx.createRadialGradient(cx, cy, sh.innerR ?? 6, cx, cy, r);
        for (const [p, c] of (sh.stops || [[0, 'rgba(255,230,120,0.35)'], [1, 'rgba(0,0,0,0)']])) {
          rg.addColorStop(p, c);
        }
        sctx.fillStyle = rg;
        sctx.beginPath();
        sctx.arc(cx, cy, r, 0, Math.PI * 2);
        sctx.fill();
      } else if (sh.type === 'circle') {
        sctx.beginPath();
        sctx.arc(sh.x ?? 214, sh.y ?? 300, sh.r ?? 20, 0, Math.PI * 2);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'ellipse') {
        sctx.translate(sh.x ?? 214, sh.y ?? 300);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.beginPath();
        sctx.ellipse(0, 0, sh.rx ?? 30, sh.ry ?? 16, 0, 0, Math.PI * 2);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'rect') {
        sctx.translate(sh.x ?? 100, sh.y ?? 100);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.beginPath();
        sctx.roundRect(-(sh.w ?? 40) / 2, -(sh.h ?? 20) / 2, sh.w ?? 40, sh.h ?? 20, sh.r ?? 4);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'polygon' && Array.isArray(sh.pts) && sh.pts.length >= 2) {
        sctx.beginPath();
        sctx.moveTo(sh.pts[0][0], sh.pts[0][1]);
        for (let i = 1; i < sh.pts.length; i++) sctx.lineTo(sh.pts[i][0], sh.pts[i][1]);
        if (sh.close !== false) sctx.closePath();
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'arc') {
        sctx.strokeStyle = sh.stroke || '#ffe588';
        sctx.lineWidth = sh.lineWidth ?? 8;
        sctx.lineCap = 'round';
        sctx.beginPath();
        sctx.arc(sh.cx ?? 214, sh.cy ?? 240, sh.r ?? 100, sh.start ?? -1, sh.end ?? 1, Boolean(sh.ccw));
        sctx.stroke();
      } else if (sh.type === 'star') {
        drawStarOn(sctx, sh.x ?? 214, sh.y ?? 200, sh.spikes ?? 5, sh.outerR ?? 12, sh.innerR ?? 5);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 1.5; sctx.stroke(); }
      } else if (sh.type === 'stars' && Array.isArray(sh.pts)) {
        sctx.fillStyle = sh.fill || '#fff3b0';
        for (const p of sh.pts) {
          drawStarOn(sctx, p[0], p[1], 5, p[2] || 5, (p[2] || 5) * 0.44);
          sctx.fill();
        }
      } else if (sh.type === 'chevrons') {
        const count = sh.count ?? 4;
        const step = sh.step ?? 14;
        sctx.translate(sh.x ?? 214, sh.y ?? 300);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.fillStyle = sh.fill || '#f4a261';
        for (let i = 0; i < count; i++) {
          const cy = -i * step;
          sctx.beginPath();
          sctx.moveTo(0, cy - 8); sctx.lineTo(12, cy + 4); sctx.lineTo(0, cy); sctx.lineTo(-12, cy + 4);
          sctx.closePath();
          sctx.fill();
        }
      } else if (sh.type === 'arrow') {
        const sc = sh.scale ?? 1;
        sctx.translate(sh.x ?? 214, sh.y ?? 400);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.scale(sc, sc);
        sctx.fillStyle = sh.fill || '#48d6f0';
        sctx.strokeStyle = sh.stroke || '#0d1b26';
        sctx.lineWidth = 1.6;
        sctx.beginPath();
        sctx.moveTo(0, -18); sctx.lineTo(13, 0); sctx.lineTo(5, 0); sctx.lineTo(5, 16);
        sctx.lineTo(-5, 16); sctx.lineTo(-5, 0); sctx.lineTo(-13, 0);
        sctx.closePath();
        sctx.fill();
        sctx.stroke();
      } else if (sh.type === 'planet') {
        sctx.translate(sh.x ?? 100, sh.y ?? 400);
        sctx.rotate(sh.rot ?? -0.35);
        const r = sh.r ?? 16;
        sctx.strokeStyle = sh.ringColor || '#f4a261';
        sctx.lineWidth = 3.2;
        sctx.beginPath();
        sctx.ellipse(0, 0, r * 1.9, r * 0.55, 0, 0, Math.PI * 2);
        sctx.stroke();
        const pg = sctx.createRadialGradient(-r * 0.3, -r * 0.3, 2, 0, 0, r);
        pg.addColorStop(0, sh.colorA || '#ffd166');
        pg.addColorStop(1, sh.colorB || '#c73232');
        sctx.fillStyle = pg;
        sctx.beginPath();
        sctx.arc(0, 0, r, 0, Math.PI * 2);
        sctx.fill();
        sctx.strokeStyle = '#fff0b3';
        sctx.lineWidth = 1.8;
        sctx.beginPath();
        sctx.ellipse(0, 0, r * 1.9, r * 0.55, 0, 0.18, Math.PI - 0.18);
        sctx.stroke();
      } else if (sh.type === 'rocket') {
        const sc = sh.scale ?? 1;
        sctx.translate(sh.x ?? 214, sh.y ?? 420);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.scale(sc, sc);
        sctx.fillStyle = '#ffbe3b';
        sctx.beginPath(); sctx.moveTo(-6, 20); sctx.lineTo(0, 38); sctx.lineTo(6, 20); sctx.closePath(); sctx.fill();
        sctx.fillStyle = sh.finColor || '#c73232';
        sctx.beginPath();
        sctx.moveTo(-10, 6); sctx.lineTo(-20, 22); sctx.lineTo(-8, 18); sctx.closePath();
        sctx.moveTo(10, 6); sctx.lineTo(20, 22); sctx.lineTo(8, 18); sctx.closePath();
        sctx.fill();
        sctx.fillStyle = sh.bodyColor || '#f4f1de';
        sctx.strokeStyle = '#1f2933';
        sctx.lineWidth = 1.5;
        sctx.beginPath(); sctx.ellipse(0, 0, 11, 22, 0, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
        sctx.fillStyle = sh.finColor || '#c73232';
        sctx.beginPath(); sctx.arc(0, -13, 8.2, Math.PI, 0, false); sctx.lineTo(0, -25); sctx.closePath(); sctx.fill();
        sctx.fillStyle = sh.windowColor || '#48d6f0';
        sctx.beginPath(); sctx.arc(0, -2, 4.8, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
      } else if (sh.type === 'goldStack') {
        sctx.translate(sh.x ?? 95, sh.y ?? 455);
        if (sh.rot) sctx.rotate(sh.rot);
        const bars = [[0, 12], [-18, 12], [-9, 0], [9, 0], [0, -12]];
        for (const [bx, by] of bars) {
          const gg = sctx.createLinearGradient(bx - 12, by - 6, bx + 12, by + 6);
          gg.addColorStop(0, '#fff4a3');
          gg.addColorStop(0.5, '#f2bc2e');
          gg.addColorStop(1, '#a66e0c');
          sctx.fillStyle = gg;
          sctx.strokeStyle = '#5c3904';
          sctx.lineWidth = 1.2;
          sctx.beginPath();
          sctx.moveTo(bx - 12, by + 5); sctx.lineTo(bx - 8, by - 5);
          sctx.lineTo(bx + 8, by - 5); sctx.lineTo(bx + 12, by + 5);
          sctx.closePath();
          sctx.fill(); sctx.stroke();
        }
      } else if (sh.type === 'vaultDial') {
        const cx = sh.x ?? 214, cy = sh.y ?? 445, r = sh.r ?? 64;
        sctx.translate(cx, cy);
        sctx.fillStyle = '#243442';
        sctx.strokeStyle = '#f2cf78';
        sctx.lineWidth = 3;
        sctx.beginPath(); sctx.arc(0, 0, r, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
        for (let i = 0; i < 16; i++) {
          const a = (i * Math.PI * 2) / 16;
          sctx.strokeStyle = i % 2 === 0 ? '#ffcf54' : '#7b8c9e';
          sctx.lineWidth = 2;
          sctx.beginPath();
          sctx.moveTo(Math.cos(a) * (r * 0.56), Math.sin(a) * (r * 0.56));
          sctx.lineTo(Math.cos(a) * (r * 0.92), Math.sin(a) * (r * 0.92));
          sctx.stroke();
        }
        const hub = sctx.createRadialGradient(-6, -6, 4, 0, 0, r * 0.52);
        hub.addColorStop(0, '#eef4f8'); hub.addColorStop(0.6, '#8b99a6'); hub.addColorStop(1, '#343d46');
        sctx.fillStyle = hub;
        sctx.beginPath(); sctx.arc(0, 0, r * 0.52, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
      } else if (sh.type === 'text') {
        sctx.translate(sh.x ?? 214, sh.y ?? 200);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.font = `bold ${sh.size ?? 14}px Oswald, sans-serif`;
        sctx.textAlign = 'center';
        sctx.textBaseline = 'middle';
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = 3; sctx.strokeText(sh.text || '', 0, 0); }
        sctx.fillStyle = sh.fill || '#ffe588';
        sctx.fillText(sh.text || '', 0, 0);
      }

      sctx.restore();
    }
  }
'''


def patch_renderer_js() -> None:
    """Add JSON Vector Art & raw SVG background support to renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "let svgBgImg = null;" not in code:
        code = code.replace(
            "let customPlayfieldImg = null;",
            "let customPlayfieldImg = null;\n  let svgBgImg = null;\n  let lastSvgBgStr = null;",
            1,
        )

    if "function drawVectorBgJson" not in code:
        code = code.replace(
            "  function buildStaticCache()",
            VECTOR_BG_RENDERER_FN.lstrip("\n") + "\n  function buildStaticCache()",
            1,
        )
        print("  [OK] Added drawVectorBgJson() renderer to renderer.js")

    if "else if (table.vectorBg)" not in code:
        code = code.replace(
            "} else if (table.customTheme) {",
            "} else if (table.vectorBg) {\n      drawVectorBgJson(g, table.vectorBg);\n    } else if (svgBgImg && svgBgImg.complete && svgBgImg.naturalWidth > 0) {\n      sctx.drawImage(svgBgImg, 22, 0, 384, g.PF_H);\n    } else if (table.customTheme) {",
            1,
        )
        print("  [OK] Hooked table.vectorBg & table.svgBg into buildStaticCache() in renderer.js")

    if "table.svgBg" not in code.split("function loadTable")[1]:
        old_load = "    customPlayfieldImg = null;"
        new_load = """    customPlayfieldImg = null;
    if (table.svgBg && typeof table.svgBg === 'string' && table.svgBg.trim().startsWith('<svg')) {
      if (lastSvgBgStr !== table.svgBg) {
        lastSvgBgStr = table.svgBg;
        svgBgImg = null;
        const simg = new Image();
        simg.onload = () => {
          svgBgImg = simg;
          buildStaticCache();
        };
        simg.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(table.svgBg);
      }
    } else {
      svgBgImg = null;
      lastSvgBgStr = null;
    }"""
        code = code.replace(old_load, new_load, 1)
        print("  [OK] Added SVG data-URL loader inside loadTable() in renderer.js")

    write_text(rel, code)


BG_JSON_PRESETS_JS = r'''
const VECTOR_BG_PRESETS = {
  goldVault: {
    name: 'GOLD VAULT',
    glassBg: 'linear-gradient(180deg, #0b2b1d 0%, #165438 45%, #0f3825 80%, #061a11 100%)',
    marqueeBg: 'linear-gradient(180deg, #d99b18 0%, #996408 55%, #543403 100%)',
    bgGradient: [[0, '#0f3624'], [0.45, '#1b5c3e'], [0.85, '#133b2a'], [1, '#091f16']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 445, r: 340, rays: 24, colorA: 'rgba(255,224,110,0.12)', colorB: 'rgba(0,0,0,0.08)' },
      { type: 'radial', cx: 148, cy: 105, r: 95, stops: [[0, 'rgba(255,210,70,0.45)'], [1, 'rgba(0,0,0,0)']] },
      { type: 'arc', cx: 214, cy: 230, r: 122, start: -2.4, end: -0.7, stroke: 'rgba(255,218,112,0.35)', lineWidth: 18 },
      { type: 'vaultDial', x: 214, y: 445, r: 66 },
      { type: 'goldStack', x: 84, y: 482, rot: -0.18 },
      { type: 'goldStack', x: 344, y: 482, rot: 0.18 },
      { type: 'chevrons', x: 86, y: 295, rot: -0.22, count: 5, step: 15, fill: '#ffbe3b' },
      { type: 'chevrons', x: 342, y: 295, rot: 0.22, count: 5, step: 15, fill: '#ffbe3b' },
      { type: 'stars', fill: '#ffe57f', pts: [[92, 92, 6], [336, 92, 6], [214, 58, 7], [68, 370, 5], [360, 370, 5]] },
      { type: 'text', x: 214, y: 342, text: 'GOLD VAULT', size: 15, fill: '#ffe57f', stroke: '#0a2417' }
    ]
  },
  redRocket: {
    name: 'RED ROCKET',
    glassBg: 'linear-gradient(180deg, #2b0912 0%, #781322 48%, #102542 84%, #081224 100%)',
    marqueeBg: 'linear-gradient(180deg, #d93829 0%, #991810 55%, #590a06 100%)',
    bgGradient: [[0, '#c73232'], [0.48, '#a82228'], [0.85, '#19355c'], [1, '#0e1d36']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 480, r: 360, rays: 20, colorA: 'rgba(255,240,190,0.14)', colorB: 'rgba(15,28,58,0.12)' },
      { type: 'circle', x: 214, y: 475, r: 84, fill: 'rgba(18,38,72,0.55)', stroke: '#ffe588', lineWidth: 2.5 },
      { type: 'planet', x: 96, y: 186, r: 16, rot: -0.35, colorA: '#ffd166', colorB: '#e76f51', ringColor: '#fff3b0' },
      { type: 'rocket', x: 214, y: 448, rot: 0, scale: 1.55, bodyColor: '#f4f1de', finColor: '#e63946', windowColor: '#48d6f0' },
      { type: 'stars', fill: '#ffffff', pts: [[74, 88, 6], [140, 58, 5], [288, 58, 5], [354, 88, 6], [64, 340, 6], [364, 340, 6], [108, 536, 5], [320, 536, 5]] },
      { type: 'text', x: 214, y: 356, text: 'BLAST OFF', size: 14, fill: '#fff3b0', stroke: '#4a0c12' }
    ]
  },
  blueRocket: {
    name: 'BLUE ROCKET',
    glassBg: 'linear-gradient(180deg, #0b1e3d 0%, #16407a 46%, #8f1d2c 84%, #3d0912 100%)',
    marqueeBg: 'linear-gradient(180deg, #1d5fa8 0%, #0f3666 55%, #071c38 100%)',
    bgGradient: [[0, '#102b54'], [0.55, '#19457d'], [0.88, '#9e232e'], [1, '#5c1018']],
    shapes: [
      { type: 'sunburst', cx: 214, cy: 260, r: 340, rays: 22, colorA: 'rgba(110,230,255,0.12)', colorB: 'rgba(0,0,0,0.08)' },
      { type: 'radial', cx: 214, cy: 230, r: 110, stops: [[0, 'rgba(72,214,240,0.34)'], [1, 'rgba(0,0,0,0)']] },
      { type: 'planet', x: 328, y: 176, r: 15, rot: 0.32, colorA: '#6ef3ff', colorB: '#1d6f8a', ringColor: '#ffe588' },
      { type: 'rocket', x: 214, y: 454, rot: 0, scale: 1.5, bodyColor: '#eef6fc', finColor: '#ffcf54', windowColor: '#e63946' },
      { type: 'arrow', x: 96, y: 382, rot: -0.45, scale: 1.1, fill: '#ffe588', stroke: '#0c1c36' },
      { type: 'arrow', x: 332, y: 382, rot: 0.45, scale: 1.1, fill: '#ffe588', stroke: '#0c1c36' },
      { type: 'stars', fill: '#fff3b0', pts: [[82, 92, 6], [214, 52, 7], [346, 92, 6], [70, 290, 5], [358, 290, 5]] }
    ]
  },
  neonCyber: {
    name: 'NEON CYBER',
    glassBg: 'linear-gradient(180deg, #120426 0%, #3a0b5e 48%, #7a145c 82%, #14041f 100%)',
    marqueeBg: 'linear-gradient(180deg, #d9269d 0%, #7a0f66 55%, #380536 100%)',
    bgGradient: [[0, '#0d041f'], [0.48, '#280a4a'], [0.82, '#5c1054'], [1, '#1a0624']],
    shapes: [
      { type: 'radial', cx: 214, cy: 250, r: 130, stops: [[0, 'rgba(255,70,210,0.38)'], [1, 'rgba(0,0,0,0)']] },
      { type: 'circle', x: 214, y: 465, r: 78, fill: 'rgba(18,6,42,0.7)', stroke: '#38e8ff', lineWidth: 3 },
      { type: 'circle', x: 214, y: 465, r: 54, stroke: '#ff47c2', lineWidth: 2.2 },
      { type: 'arc', cx: 214, cy: 245, r: 118, start: -2.5, end: -0.64, stroke: '#38e8ff', lineWidth: 5 },
      { type: 'chevrons', x: 100, y: 390, rot: -0.35, count: 4, step: 14, fill: '#38e8ff' },
      { type: 'chevrons', x: 328, y: 390, rot: 0.35, count: 4, step: 14, fill: '#ff47c2' },
      { type: 'stars', fill: '#7df9ff', pts: [[76, 86, 6], [160, 54, 5], [268, 54, 5], [352, 86, 6], [214, 465, 16]] },
      { type: 'text', x: 214, y: 358, text: 'HYPERDRIVE', size: 15, fill: '#7df9ff', stroke: '#240538' }
    ]
  }
};
'''


def patch_table_editor_js() -> None:
    """Wire up 🖼️ BG JSON modal, 4 JSON presets, Undo snapshots & SQLite persistence."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Inject VECTOR_BG_PRESETS right before PRESET_THEMES
    if "const VECTOR_BG_PRESETS =" not in code:
        code = code.replace("const PRESET_THEMES =", BG_JSON_PRESETS_JS.lstrip("\n") + "\nconst PRESET_THEMES =", 1)

    # 2. Include vectorBg & svgBg in Undo snapshots
    if "vectorBg: t.vectorBg || null" not in code:
        code = code.replace(
            "customTheme: t.customTheme || null\n    });",
            "customTheme: t.customTheme || null,\n      vectorBg: t.vectorBg || null,\n      svgBg: t.svgBg || null\n    });",
            1,
        )
        code = code.replace(
            "t.customTheme = snap.customTheme || null;",
            "t.customTheme = snap.customTheme || null;\n      t.vectorBg = snap.vectorBg || null;\n      t.svgBg = snap.svgBg || null;",
            1,
        )

    # 3. Include vectorBg & svgBg in applyThemeToBackglass, saveToServer, and applyTableRows
    code = code.replace(
        "const glassBg = t.customTheme?.glassBg || t.theme?.glassBg;",
        "const glassBg = t.vectorBg?.glassBg || t.customTheme?.glassBg || t.theme?.glassBg;",
    )
    code = code.replace(
        "const marqueeBg = t.customTheme?.marqueeBg || t.theme?.marqueeBg;",
        "const marqueeBg = t.vectorBg?.marqueeBg || t.customTheme?.marqueeBg || t.theme?.marqueeBg;",
    )

    if "geomPayload._vectorBg" not in code:
        code = code.replace(
            "geomPayload._customTheme = t.customTheme || null;",
            "geomPayload._customTheme = t.customTheme || null;\n    geomPayload._vectorBg = t.vectorBg || null;\n    geomPayload._svgBg = t.svgBg || null;",
            1,
        )

    if "row.geometry._vectorBg" not in code:
        code = code.replace(
            "targetList[idx].hideBgArt = Boolean(row.geometry._hideBgArt);",
            "targetList[idx].hideBgArt = Boolean(row.geometry._hideBgArt);\n        targetList[idx].vectorBg = row.geometry._vectorBg || null;\n        targetList[idx].svgBg = row.geometry._svgBg || null;",
            1,
        )
        code = code.replace(
            "clone.hideBgArt = Boolean(row.geometry._hideBgArt);",
            "clone.hideBgArt = Boolean(row.geometry._hideBgArt);\n        clone.vectorBg = row.geometry._vectorBg || null;\n        clone.svgBg = row.geometry._svgBg || null;",
            1,
        )

    # 4. Bind 🖼️ BG JSON modal & preset buttons
    if "edBgJsonBtn" not in code:
        bg_modal_wiring = r'''  // 🖼️ BG JSON / SVG Modal Wiring
  const bgJsonModal = document.getElementById('bgJsonModal');
  const bgJsonTextarea = document.getElementById('bgJsonTextarea');
  const closeBgJsonModal = () => {
    if (!bgJsonModal) return;
    bgJsonModal.classList.add('hidden');
    bgJsonModal.classList.remove('flex');
  };
  document.getElementById('edBgJsonBtn')?.addEventListener('click', () => {
    const t = resolveTable();
    if (!bgJsonModal || !t) return;
    if (bgJsonTextarea) {
      if (t.svgBg) bgJsonTextarea.value = t.svgBg;
      else if (t.vectorBg) bgJsonTextarea.value = JSON.stringify(t.vectorBg, null, 2);
      else bgJsonTextarea.value = JSON.stringify(VECTOR_BG_PRESETS.goldVault, null, 2);
    }
    bgJsonModal.classList.remove('hidden');
    bgJsonModal.classList.add('flex');
  });
  document.getElementById('closeBgJsonBtn')?.addEventListener('click', closeBgJsonModal);
  document.querySelectorAll('.bg-json-preset').forEach(btn => {
    btn.addEventListener('click', () => {
      const key = btn.dataset.bgpreset;
      const preset = VECTOR_BG_PRESETS[key];
      if (preset && bgJsonTextarea) {
        bgJsonTextarea.value = JSON.stringify(preset, null, 2);
        audio.playRelayClick(1.15);
      }
    });
  });
  document.getElementById('btnCopyBgJson')?.addEventListener('click', async () => {
    const txt = bgJsonTextarea?.value || '';
    if (!txt) return;
    try {
      if (navigator.clipboard?.writeText) await navigator.clipboard.writeText(txt);
      else { bgJsonTextarea.select(); document.execCommand('copy'); }
      backglass.setStatus('📋 COPIED BACKGROUND JSON/SVG TO CLIPBOARD!');
    } catch (_) {
      bgJsonTextarea?.select();
      document.execCommand('copy');
    }
  });
  document.getElementById('btnClearBgJson')?.addEventListener('click', () => {
    const t = resolveTable();
    if (!t) return;
    pushUndo();
    t.vectorBg = null;
    t.svgBg = null;
    syncLiveTable();
    closeBgJsonModal();
    backglass.setStatus('↺ CLEARED CUSTOM JSON/SVG BACKGROUND (RESTORED DEFAULT ART).');
  });
  document.getElementById('btnApplyBgJson')?.addEventListener('click', () => {
    const t = resolveTable();
    const raw = (bgJsonTextarea?.value || '').trim();
    if (!t || !raw) return;
    try {
      pushUndo();
      if (raw.startsWith('<svg')) {
        t.svgBg = raw;
        t.vectorBg = null;
        t.hideBgArt = false;
        syncLiveTable();
        closeBgJsonModal();
        audio.playWinChime();
        backglass.setStatus('🖼️ APPLIED CUSTOM SVG BACKGROUND — CLICK 💾 SAVE TO STORE IN SQLITE!');
      } else {
        const parsed = JSON.parse(raw);
        if (!parsed || typeof parsed !== 'object') throw new Error('JSON must be an object');
        t.vectorBg = parsed;
        t.svgBg = null;
        t.hideBgArt = false;
        syncLiveTable();
        closeBgJsonModal();
        audio.playWinChime();
        backglass.setStatus(`🖼️ APPLIED JSON BACKGROUND "${parsed.name || 'CUSTOM'}" — CLICK 💾 SAVE TO STORE IN SQLITE!`);
      }
    } catch (err) {
      backglass.setStatus(`BG JSON ERROR: ${err.message}`);
    }
  });

'''
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            bg_modal_wiring + "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            1,
        )
        print("  [OK] Wired up 🖼️ BG JSON modal & 4 presets in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.1 — Fix Stuck Flipper + JSON/SVG Vector Background Art Engine...")
    patch_index_html()
    patch_input_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.1! Now run:")
    print('  ./Deploy.sh push "v3.6.1: Fix stuck flipper & add JSON/SVG Vector Background Art Engine"')


if __name__ == "__main__":
    main()