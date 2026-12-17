#!/usr/bin/env python3
"""
v3.6.3 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.2:
  1. Clarifies Bingo #16 behavior:
     - On Start / New Game / Coin, #16 is ALWAYS placed dead-center at (2, 2).
     - On Magic Squares, the center cross stays fixed so #16 never moves.
     - On Magic Lines, column 3 slides all 5 numbers (mod 5) so #16 moves up
       and down with column 3 while keeping its golden border highlight.
  2. Adds Matching Illustrated Backglass Artwork (#backglassArtCanvas) behind
     the backglass lamps, Bingo card, and score reels that automatically
     matches the active table or 🖼️ BG JSON preset (Galactic Ramp, Gold Vault,
     Red Rocket, Blue Rocket, Neon Cyber, Royal Tiger, Starlight, Arcade,
     and Classic Carnival).
  3. Bumps version badge and asset cache-busters in www/index.html to v3.6.3.

Usage:
  python3 patch_v363.py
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
    """Bump version to v3.6.3 and add #backglassArtCanvas inside #backglassPanel."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.3", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.3", html)

    if 'id="backglassArtCanvas"' not in html:
        anchor = '<section id="backglassPanel" class="backglass-panel lg:col-span-6 rounded-xl p-2 sm:p-2.5 flex flex-col min-h-[680px] lg:min-h-0 lg:h-full">'
        canvas_tag = (
            anchor
            + '\n      <canvas id="backglassArtCanvas" class="absolute inset-0 w-full h-full pointer-events-none z-0 opacity-65"></canvas>'
        )
        if anchor in html:
            html = html.replace(anchor, canvas_tag, 1)
            print("  [OK] Added #backglassArtCanvas layer inside #backglassPanel in index.html")
        else:
            print("  [WARN] Could not locate #backglassPanel opening tag in index.html", file=sys.stderr)

    write_text("index.html", html)


def patch_bingo_rules_js() -> None:
    """Start with #16 centered on all Bingo tables; let #16 move with col 3 on Magic Lines."""
    rel = "js/engine/bingoRules.js"
    code = read_text(rel)

    new_get_cell = r"""export function getCellNumber(state, r, c, table = null) {
  if (table?.features?.magicSquares) {
    // Magic Squares: fixed center cross so #16 is always dead-center at (2, 2)
    if (r === 2 && c === 2) return table?.features?.fixedCenterNum || 16;
    const info = getMagicSquareInfo(r, c);
    if (!info) {
      return state.cardCols[c][r];
    }
    const rot = state.squareRotations[info.sq] || 0;
    const origPos = ((info.pos - rot) % 4 + 4) % 4;
    const [origR, origC] = MAGIC_SQUARE_CELLS[info.sq][origPos];
    return state.cardCols[origC][origR];
  }

  // Magic Lines: #16 starts centered at (2, 2) on New Game, and moves with column 3 when slid!
  const off = c < 3 ? (state.colOffsets[c] || 0) : 0;
  const idx = ((r - off) % 5 + 5) % 5;
  return state.cardCols[c][idx];
}"""

    cell_re = re.compile(r"export function getCellNumber\(state[^\)]*\) \{[\s\S]*?\n\}")
    if cell_re.search(code):
        code = cell_re.sub(new_get_cell, code, count=1)
        print("  [OK] Updated getCellNumber() so #16 starts centered and slides with col 3 in Magic Lines")
    else:
        print("  [ERROR] Could not locate getCellNumber() in bingoRules.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


MATCHING_BACKGLASS_ART_JS = r'''
  // Vector Matching Backglass Artwork Renderer (paints themed glass art behind lamps & reels)
  function renderMatchingBackglassArt(table) {
    const bgCanvas = document.getElementById('backglassArtCanvas');
    const panel = document.getElementById('backglassPanel');
    if (!bgCanvas || !panel || !table) return;

    const rect = panel.getBoundingClientRect();
    const w = Math.max(320, Math.round(rect.width || 540));
    const h = Math.max(480, Math.round(rect.height || 780));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    bgCanvas.width = w * dpr;
    bgCanvas.height = h * dpr;

    const gctx = bgCanvas.getContext('2d');
    gctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    gctx.clearRect(0, 0, w, h);

    // Determine active visual motif (JSON vectorBg preset takes priority over table.artStyle)
    const vName = (table.vectorBg?.name || '').toUpperCase();
    let motif = table.artStyle || 'carnival';
    if (vName.includes('GOLD VAULT')) motif = 'goldVault';
    else if (vName.includes('RED ROCKET')) motif = 'redRocket';
    else if (vName.includes('BLUE ROCKET')) motif = 'blueRocket';
    else if (vName.includes('NEON CYBER')) motif = 'neonCyber';

    const drawStar = (cx, cy, outerR, innerR, spikes = 5) => {
      let rot = (Math.PI / 2) * 3;
      const step = Math.PI / spikes;
      gctx.beginPath();
      gctx.moveTo(cx, cy - outerR);
      for (let i = 0; i < spikes; i++) {
        gctx.lineTo(cx + Math.cos(rot) * outerR, cy + Math.sin(rot) * outerR);
        rot += step;
        gctx.lineTo(cx + Math.cos(rot) * innerR, cy + Math.sin(rot) * innerR);
        rot += step;
      }
      gctx.closePath();
    };

    const drawSunburst = (cx, cy, r, rays, colA, colB) => {
      gctx.save();
      gctx.translate(cx, cy);
      for (let i = 0; i < rays; i++) {
        gctx.fillStyle = i % 2 === 0 ? colA : colB;
        gctx.beginPath();
        gctx.moveTo(0, 0);
        gctx.arc(0, 0, r, (i * Math.PI * 2) / rays, ((i + 1) * Math.PI * 2) / rays);
        gctx.closePath();
        gctx.fill();
      }
      gctx.restore();
    };

    const drawPlanet = (x, y, r, rot, colA, colB, ringCol) => {
      gctx.save();
      gctx.translate(x, y);
      gctx.rotate(rot);
      gctx.strokeStyle = ringCol;
      gctx.lineWidth = Math.max(2.5, r * 0.16);
      gctx.beginPath();
      gctx.ellipse(0, 0, r * 1.9, r * 0.52, 0, 0, Math.PI * 2);
      gctx.stroke();
      const pg = gctx.createRadialGradient(-r * 0.3, -r * 0.3, 2, 0, 0, r);
      pg.addColorStop(0, colA);
      pg.addColorStop(1, colB);
      gctx.fillStyle = pg;
      gctx.beginPath();
      gctx.arc(0, 0, r, 0, Math.PI * 2);
      gctx.fill();
      gctx.strokeStyle = '#fff3c4';
      gctx.lineWidth = Math.max(1.6, r * 0.1);
      gctx.beginPath();
      gctx.ellipse(0, 0, r * 1.9, r * 0.52, 0, 0.18, Math.PI - 0.18);
      gctx.stroke();
      gctx.restore();
    };

    const drawRocket = (x, y, sc, rot, bodyCol, finCol, winCol) => {
      gctx.save();
      gctx.translate(x, y);
      gctx.rotate(rot);
      gctx.scale(sc, sc);
      gctx.fillStyle = '#ffbe3b';
      gctx.beginPath(); gctx.moveTo(-7, 22); gctx.lineTo(0, 44); gctx.lineTo(7, 22); gctx.closePath(); gctx.fill();
      gctx.fillStyle = finCol;
      gctx.beginPath();
      gctx.moveTo(-11, 7); gctx.lineTo(-24, 26); gctx.lineTo(-9, 20); gctx.closePath();
      gctx.moveTo(11, 7); gctx.lineTo(24, 26); gctx.lineTo(9, 20); gctx.closePath();
      gctx.fill();
      gctx.fillStyle = bodyCol;
      gctx.strokeStyle = '#18222c';
      gctx.lineWidth = 1.6;
      gctx.beginPath(); gctx.ellipse(0, 0, 12, 25, 0, 0, Math.PI * 2); gctx.fill(); gctx.stroke();
      gctx.fillStyle = finCol;
      gctx.beginPath(); gctx.arc(0, -15, 9.2, Math.PI, 0, false); gctx.lineTo(0, -29); gctx.closePath(); gctx.fill();
      gctx.fillStyle = winCol;
      gctx.beginPath(); gctx.arc(0, -2, 5.2, 0, Math.PI * 2); gctx.fill(); gctx.stroke();
      gctx.restore();
    };

    const maxR = Math.hypot(w, h) * 0.72;

    if (motif === 'galacticRamp') {
      drawSunburst(w * 0.5, h * 0.42, maxR, 24, 'rgba(72, 214, 240, 0.10)', 'rgba(10, 18, 32, 0.08)');
      const neb = gctx.createRadialGradient(w * 0.5, h * 0.36, 18, w * 0.5, h * 0.36, w * 0.55);
      neb.addColorStop(0, 'rgba(72, 214, 240, 0.32)');
      neb.addColorStop(0.55, 'rgba(199, 50, 50, 0.16)');
      neb.addColorStop(1, 'rgba(0, 0, 0, 0)');
      gctx.fillStyle = neb;
      gctx.fillRect(0, 0, w, h);

      // Sweeping orbital rings
      gctx.strokeStyle = 'rgba(255, 229, 136, 0.24)';
      gctx.lineWidth = 2.2;
      gctx.beginPath();
      gctx.ellipse(w * 0.5, h * 0.44, w * 0.46, h * 0.22, -0.25, 0, Math.PI * 2);
      gctx.stroke();

      drawPlanet(w * 0.15, h * 0.26, 26, -0.35, '#ffd166', '#e76f51', '#f4a261');
      drawRocket(w * 0.85, h * 0.28, 1.35, 0.42, '#f4f1de', '#c73232', '#48d6f0');
    } else if (motif === 'goldVault') {
      drawSunburst(w * 0.5, h * 0.42, maxR, 28, 'rgba(255, 224, 110, 0.14)', 'rgba(0, 0, 0, 0.08)');
      // Giant metallic vault wheel silhouette behind center
      gctx.save();
      gctx.translate(w * 0.5, h * 0.43);
      gctx.strokeStyle = 'rgba(255, 215, 100, 0.32)';
      gctx.lineWidth = 8;
      gctx.beginPath(); gctx.arc(0, 0, Math.min(w, h) * 0.34, 0, Math.PI * 2); gctx.stroke();
      gctx.lineWidth = 3;
      for (let i = 0; i < 12; i++) {
        const a = (i * Math.PI * 2) / 12;
        gctx.beginPath();
        gctx.moveTo(Math.cos(a) * Math.min(w, h) * 0.16, Math.sin(a) * Math.min(w, h) * 0.16);
        gctx.lineTo(Math.cos(a) * Math.min(w, h) * 0.34, Math.sin(a) * Math.min(w, h) * 0.34);
        gctx.stroke();
      }
      gctx.restore();
      // Gold bullion bars flanking lower corners
      for (const [gx, gy, rot] of [[w * 0.12, h * 0.72, -0.18], [w * 0.88, h * 0.72, 0.18]]) {
        gctx.save();
        gctx.translate(gx, gy);
        gctx.rotate(rot);
        gctx.fillStyle = 'rgba(242, 188, 46, 0.55)';
        gctx.strokeStyle = '#fff4a3';
        gctx.lineWidth = 1.5;
        for (const [bx, by] of [[0, 14], [-18, 14], [-9, 0], [9, 0], [0, -14]]) {
          gctx.beginPath();
          gctx.moveTo(bx - 13, by + 6); gctx.lineTo(bx - 8, by - 6);
          gctx.lineTo(bx + 8, by - 6); gctx.lineTo(bx + 13, by + 6);
          gctx.closePath();
          gctx.fill(); gctx.stroke();
        }
        gctx.restore();
      }
    } else if (motif === 'redRocket' || motif === 'blueRocket') {
      const isRed = motif === 'redRocket';
      drawSunburst(
        w * 0.5, h * 0.44, maxR, 22,
        isRed ? 'rgba(255, 232, 168, 0.14)' : 'rgba(110, 230, 255, 0.14)',
        'rgba(10, 22, 48, 0.10)'
      );
      drawPlanet(w * 0.16, h * 0.25, 24, -0.3, isRed ? '#ffd166' : '#6ef3ff', isRed ? '#e76f51' : '#1d6f8a', '#fff3b0');
      drawRocket(w * 0.85, h * 0.28, 1.35, 0.35, '#f4f1de', isRed ? '#e63946' : '#ffcf54', isRed ? '#48d6f0' : '#e63946');
      drawRocket(w * 0.15, h * 0.68, 1.05, -0.45, '#f4f1de', isRed ? '#ffcf54' : '#e63946', '#48d6f0');
    } else if (motif === 'neonCyber') {
      // Synthwave neon horizon grid + concentric cyber rings
      const glow = gctx.createRadialGradient(w * 0.5, h * 0.42, 10, w * 0.5, h * 0.42, w * 0.55);
      glow.addColorStop(0, 'rgba(255, 70, 210, 0.34)');
      glow.addColorStop(0.55, 'rgba(56, 232, 255, 0.16)');
      glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      gctx.fillStyle = glow;
      gctx.fillRect(0, 0, w, h);

      gctx.strokeStyle = 'rgba(56, 232, 255, 0.24)';
      gctx.lineWidth = 1.4;
      for (let i = 1; i <= 6; i++) {
        gctx.beginPath();
        gctx.arc(w * 0.5, h * 0.44, i * 44, 0, Math.PI * 2);
        gctx.stroke();
      }
      gctx.strokeStyle = 'rgba(255, 71, 194, 0.25)';
      for (let y = h * 0.62; y < h; y += 22) {
        gctx.beginPath(); gctx.moveTo(0, y); gctx.lineTo(w, y); gctx.stroke();
      }
    } else if (motif === 'royalTiger' || motif === 'pinball70s') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 26, 'rgba(255, 218, 102, 0.15)', 'rgba(30, 4, 12, 0.12)');
      // Art-deco diamond lattice along left & right borders
      gctx.strokeStyle = 'rgba(242, 201, 107, 0.28)';
      gctx.lineWidth = 1.6;
      for (const x of [w * 0.08, w * 0.92]) {
        for (let y = 96; y < h - 120; y += 44) {
          gctx.beginPath();
          gctx.moveTo(x, y - 14); gctx.lineTo(x + 14, y);
          gctx.lineTo(x, y + 14); gctx.lineTo(x - 14, y);
          gctx.closePath();
          gctx.stroke();
        }
      }
    } else if (motif === 'starlight') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 20, 'rgba(255, 229, 136, 0.12)', 'rgba(12, 20, 56, 0.12)');
      // Crescent moon upper-left
      gctx.save();
      gctx.fillStyle = 'rgba(255, 229, 136, 0.65)';
      gctx.beginPath(); gctx.arc(w * 0.12, h * 0.22, 24, 0, Math.PI * 2); gctx.fill();
      gctx.globalCompositeOperation = 'destination-out';
      gctx.beginPath(); gctx.arc(w * 0.12 + 10, h * 0.22 - 6, 20, 0, Math.PI * 2); gctx.fill();
      gctx.restore();
    } else if (motif === 'arcade') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 20, 'rgba(255, 232, 148, 0.13)', 'rgba(6, 36, 28, 0.10)');
      // 1961 racing chevrons
      gctx.strokeStyle = 'rgba(255, 224, 128, 0.28)';
      gctx.lineWidth = 3;
      for (let i = 0; i < 3; i++) {
        const y = 84 + i * 26;
        gctx.beginPath();
        gctx.moveTo(w * 0.15, y + 20); gctx.lineTo(w * 0.5, y); gctx.lineTo(w * 0.85, y + 20);
        gctx.stroke();
      }
    } else {
      // Classic 1955 Carnival sunburst & corner starbursts
      drawSunburst(w * 0.5, h * 0.44, maxR, 20, 'rgba(255, 240, 178, 0.11)', 'rgba(15, 78, 98, 0.08)');
      for (const [sx, sy, sr, col] of [
        [w * 0.10, h * 0.24, 14, 'rgba(255, 217, 74, 0.45)'],
        [w * 0.90, h * 0.26, 12, 'rgba(255, 110, 96, 0.45)'],
        [w * 0.11, h * 0.68, 11, 'rgba(110, 243, 255, 0.4)'],
        [w * 0.89, h * 0.68, 13, 'rgba(255, 217, 74, 0.45)']
      ]) {
        gctx.fillStyle = col;
        drawStar(sx, sy, sr, sr * 0.42, 5);
        gctx.fill();
      }
    }
  }
'''


def patch_backglass_js() -> None:
    """Fix col 3 mod-5 sliding, track #16 highlight, and render matching backglass vector art."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Restore col 3 (index 2) to full 5-row sliding (mod 5) so #16 moves with col 3
    code = code.replace(
        "    const mod = colIndex === 2 ? 4 : 5;\n    state.colOffsets[colIndex] = (state.colOffsets[colIndex] + dir + mod) % mod;",
        "    state.colOffsets[colIndex] = (state.colOffsets[colIndex] + dir + 5) % 5;",
    )
    code = code.replace(
        "    const dirLabels5 = ['UP', '↓1', '↓2', '↑2', '↑1'];\n    const dirLabels4 = ['UP', '↓1', '↓2', '↑1'];\n    for (let c = 0; c < 3; c++) {\n      const el = document.getElementById(`colDir${c}`);\n      if (el) el.textContent = (c === 2 ? dirLabels4 : dirLabels5)[state.colOffsets[c]] || 'UP';\n    }",
        "    const dirLabels = ['UP', '↓1', '↓2', '↑2', '↑1'];\n    for (let c = 0; c < 3; c++) {\n      const el = document.getElementById(`colDir${c}`);\n      if (el) el.textContent = dirLabels[state.colOffsets[c]] || 'UP';\n    }",
    )

    # 2. Let the golden .center-16 highlight follow #16 on Magic Lines (and stay centered on Magic Squares)
    code = code.replace(
        "if (r === 2 && c === 2) cell.classList.add('center-16');",
        "if (isSq ? (r === 2 && c === 2) : num === 16) cell.classList.add('center-16');",
    )

    # 3. Inject renderMatchingBackglassArt(table) and call it inside applyTableTheme(table) & resize
    if "function renderMatchingBackglassArt" not in code:
        code = code.replace(
            "  function applyTableTheme(table) {",
            MATCHING_BACKGLASS_ART_JS.lstrip("\n") + "\n  function applyTableTheme(table) {",
            1,
        )
        # Invoke renderMatchingBackglassArt at end of applyTableTheme
        code = code.replace(
            "    if (flipperBar) {\n      flipperBar.classList.toggle('hidden', !hasFlippers);\n      flipperBar.classList.toggle('grid', hasFlippers);\n    }",
            "    if (flipperBar) {\n      flipperBar.classList.toggle('hidden', !hasFlippers);\n      flipperBar.classList.toggle('grid', hasFlippers);\n    }\n    renderMatchingBackglassArt(table);",
            1,
        )
        # Re-render on window resize so canvas stays sharp
        code = code.replace(
            "  return {\n    initCreditWheels,",
            "  window.addEventListener('resize', () => {\n    const t = getTable && getTable();\n    if (t) renderMatchingBackglassArt(t);\n  });\n\n  return {\n    initCreditWheels,\n    renderMatchingBackglassArt,",
            1,
        )
        print("  [OK] Added Matching Illustrated Backglass Artwork renderer to backglass.js")
    else:
        print("  [OK] backglass.js already has renderMatchingBackglassArt()")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Trigger live Backglass artwork redraw when applying a 🖼️ BG JSON preset or theme."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    if "backglass.renderMatchingBackglassArt" not in code:
        anchor = "    if (marqueeBg) root.setProperty('--marquee-bg', marqueeBg);"
        if anchor in code:
            code = code.replace(
                anchor,
                anchor + "\n    if (backglass && backglass.renderMatchingBackglassArt) backglass.renderMatchingBackglassArt(t);",
                1,
            )
            print("  [OK] Wired live Backglass art redraw into applyThemeToBackglass() in tableEditor.js")
        else:
            print("  [WARN] Could not locate marqueeBg line in tableEditor.js", file=sys.stderr)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.3 — Moving #16 on Magic Lines & Matching Illustrated Backglass Art...")
    patch_index_html()
    patch_bingo_rules_js()
    patch_backglass_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.3! Now run:")
    print('  ./Deploy.sh push "v3.6.3: Fix #16 sliding on Magic Lines & add matching illustrated Backglass art"')


if __name__ == "__main__":
    main()