#!/usr/bin/env python3
"""
v3.3.9 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.3.8:
  1. Adds 🎨 APRON style cycling (CLASSIC, MATCH, STARS, RUBY, EMERALD, CHROME)
     so the Bottom Apron Cover can match your table's theme/generated BG or show
     vintage starbursts, diamonds, and 5-point stars (saved in SQLite).
  2. Makes both Help / Instruction Cards fully draggable at will in 🛠️ EDIT mode,
     resizable with ➖ / ➕, alignable with ⊞ ALIGN, and persisted in SQLite.
  3. Syncs apronCards inside physics.reloadGeometry() so moving a Help Box
     updates its live position and click hitbox immediately.
  4. Bumps version badge and cache-busting query params to v3.3.9.

Usage:
  python3 patch_v339.py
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
    """Bump version to v3.3.9 and add 🎨 APRON style button next to 🛡️ COVER."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.9", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.9", html)

    if 'id="edApronStyleBtn"' not in html:
        apron_btn = (
            '            <button type="button" id="edApronStyleBtn" title="Cycle Bottom Apron Color, Matching Theme & Star Designs"\n'
            '              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-200 border border-amber-400/60 hover:brightness-110">\n'
            '              🎨 APRON: CLASSIC\n'
            '            </button>\n'
        )
        if 'id="edGenThemeBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edGenThemeBtn"',
                apron_btn + '            <button type="button" id="edGenThemeBtn"',
                1,
            )
        elif 'id="edToggleCoverBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edToggleCoverBtn"',
                apron_btn + '            <button type="button" id="edToggleCoverBtn"',
                1,
            )
        else:
            print("  [WARN] Could not locate anchor for #edApronStyleBtn in index.html", file=sys.stderr)

    write_text("index.html", html)


def patch_physics_js() -> None:
    """Ensure physics.reloadGeometry() live-syncs moved/resized apronCards."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "for (const card of (g.apronCards || [])) apronCards.push" not in code:
        anchor = "    for (const p of (g.posts || [])) posts.push({ ...p });"
        if anchor in code:
            sync_cards = (
                "    apronCards.length = 0;\n"
                "    for (const card of (g.apronCards || [])) apronCards.push({ ...card, hover: false });\n"
            )
            code = code.replace(anchor, sync_cards + anchor, 1)
            print("  [OK] Added apronCards live-sync to reloadGeometry() in physics.js")
        else:
            print("  [WARN] Could not locate reloadGeometry() posts loop in physics.js", file=sys.stderr)
    else:
        print("  [OK] physics.js already syncs apronCards in reloadGeometry()")

    write_text(rel, code)


STYLABLE_BOTTOM_COVER_DRAW_JS = r'''
    // Bottom Apron Cover Plate (6-point reshapable polygon with Colors, Matching Theme & Stars)
    const coverCfg = g.bottomCover || { enabled: true };
    if (coverCfg.enabled !== false) {
      let pts = Array.isArray(coverCfg.pts) && coverCfg.pts.length === 6 ? coverCfg.pts : null;
      if (!pts) {
        if (typeof coverCfg.y === 'number') {
          const cy = coverCfg.y;
          const notchY = Math.max(cy + 42, 712);
          const shoulderY = Math.min(cy + 26, notchY - 6);
          pts = [
            { x: 22, y: cy },
            { x: 126, y: shoulderY },
            { x: 192, y: notchY },
            { x: 236, y: notchY },
            { x: 302, y: shoulderY },
            { x: 406, y: cy }
          ];
        } else {
          pts = [
            { x: 22, y: 604 },
            { x: 122, y: 670 },
            { x: 192, y: 712 },
            { x: 236, y: 712 },
            { x: 306, y: 670 },
            { x: 406, y: 604 }
          ];
        }
      }

      const styleId = coverCfg.style || 'classic';
      const topY = Math.min(...pts.map(p => p.y));
      const th = table.customTheme || null;

      // Resolve color palette & decorative motif by apron style
      let c0 = '#3a1612', c1 = '#240d0a', c2 = '#140705';
      let trimColor = th?.accent || '#e5bd62';
      let starColor = '#ffe588';
      let showStars = false;
      let showSunburst = false;
      let showDiamonds = false;

      if (styleId === 'match') {
        if (th) {
          c0 = th.bodyMid || '#2e1163';
          c1 = th.bodyTop || '#160936';
          c2 = th.skyTop || '#0b0624';
          trimColor = th.accent || '#ffe588';
          starColor = th.accent || '#ffe588';
        } else if (table.artStyle === 'starlight') {
          c0 = '#253b80'; c1 = '#162454'; c2 = '#0b1230'; trimColor = '#f5d27a'; starColor = '#fff3b0';
        } else if (table.artStyle === 'arcade') {
          c0 = '#176652'; c1 = '#0e4235'; c2 = '#07241c'; trimColor = '#f2cf78'; starColor = '#ffe875';
        } else if (table.artStyle === 'royalTiger' || table.artStyle === 'pinball70s') {
          c0 = '#6e121f'; c1 = '#3b0912'; c2 = '#1a0408'; trimColor = '#f2c96b'; starColor = '#ffe36e';
        } else {
          c0 = '#247870'; c1 = '#164d47'; c2 = '#0b2b28'; trimColor = '#e5bd62'; starColor = '#fff2b0';
        }
        showStars = true;
        showSunburst = true;
      } else if (styleId === 'stars') {
        c0 = '#1e2f6e'; c1 = '#111b45'; c2 = '#070b21';
        trimColor = '#ffd966'; starColor = '#fff3a8';
        showStars = true;
        showSunburst = true;
      } else if (styleId === 'ruby') {
        c0 = '#8f1622'; c1 = '#570c14'; c2 = '#290509';
        trimColor = '#f5d27a'; starColor = '#ffe88a';
        showStars = true;
        showDiamonds = true;
      } else if (styleId === 'emerald') {
        c0 = '#145c43'; c1 = '#0b3b2a'; c2 = '#051f16';
        trimColor = '#e8c468'; starColor = '#fff0a6';
        showStars = true;
      } else if (styleId === 'chrome') {
        c0 = '#5c6670'; c1 = '#323940'; c2 = '#171b1f';
        trimColor = '#e2e8f0'; starColor = '#ff594d';
        showStars = true;
        showDiamonds = true;
      }

      ctx.save();
      // Define apron polygon path
      const traceApron = () => {
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y);
        for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y);
        ctx.lineTo(406, g.PF_H);
        ctx.lineTo(22, g.PF_H);
        ctx.closePath();
      };

      const apronGrad = ctx.createLinearGradient(0, topY, 0, g.PF_H);
      apronGrad.addColorStop(0, c0);
      apronGrad.addColorStop(0.5, c1);
      apronGrad.addColorStop(1, c2);
      ctx.fillStyle = apronGrad;
      traceApron();
      ctx.fill();

      // Clip inside the apron polygon for starbursts, art-deco diamonds & stars
      ctx.save();
      traceApron();
      ctx.clip();

      if (showSunburst) {
        ctx.save();
        ctx.translate(214, g.PF_H + 10);
        for (let i = 0; i < 18; i++) {
          ctx.fillStyle = i % 2 === 0 ? 'rgba(255, 240, 185, 0.09)' : 'rgba(0, 0, 0, 0.08)';
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.arc(0, 0, 260, Math.PI + (i * Math.PI) / 18, Math.PI + ((i + 1) * Math.PI) / 18);
          ctx.closePath();
          ctx.fill();
        }
        ctx.restore();
      }

      if (showDiamonds) {
        ctx.strokeStyle = 'rgba(255, 232, 168, 0.16)';
        ctx.lineWidth = 1.2;
        for (let dx = 34; dx <= 394; dx += 28) {
          for (let dy = Math.max(580, topY + 12); dy <= g.PF_H - 8; dy += 26) {
            ctx.beginPath();
            ctx.moveTo(dx, dy - 8);
            ctx.lineTo(dx + 8, dy);
            ctx.lineTo(dx, dy + 8);
            ctx.lineTo(dx - 8, dy);
            ctx.closePath();
            ctx.stroke();
          }
        }
      }

      if (showStars) {
        const starSpots = [
          [48, pts[0].y + 24, 6.2],
          [82, pts[0].y + 42, 4.4],
          [112, pts[1].y + 20, 5.2],
          [166, pts[2].y + 20, 4.8],
          [214, pts[2].y + 22, 6.6],
          [262, pts[3].y + 20, 4.8],
          [316, pts[4].y + 20, 5.2],
          [346, pts[5].y + 42, 4.4],
          [380, pts[5].y + 24, 6.2],
          [158, g.PF_H - 14, 4.2],
          [270, g.PF_H - 14, 4.2]
        ];
        for (const [sx, sy, sr] of starSpots) {
          ctx.fillStyle = starColor;
          ctx.globalAlpha = 0.82;
          drawStarOn(ctx, sx, sy, 5, sr, sr * 0.44);
          ctx.fill();
        }
        ctx.globalAlpha = 1;
      }

      ctx.restore(); // end apron interior clip

      // Subtle brushed metallic pinstripe sheen
      ctx.strokeStyle = 'rgba(255, 224, 148, 0.18)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(pts[0].x + 2, pts[0].y + 5);
      for (let i = 1; i < pts.length; i++) {
        const ox = i === pts.length - 1 ? -2 : 0;
        ctx.lineTo(pts[i].x + ox, pts[i].y + 5);
      }
      ctx.stroke();

      // Crisp vintage trim along top edge of Bottom Cover
      ctx.strokeStyle = trimColor;
      ctx.lineWidth = 2.6;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(pts[0].x, pts[0].y);
      for (let i = 1; i < pts.length; i++) {
        ctx.lineTo(pts[i].x, pts[i].y);
      }
      ctx.stroke();

      // Corner brass rivets
      const rivets = [
        [pts[0].x + 8, pts[0].y + 12],
        [pts[5].x - 8, pts[5].y + 12],
        [pts[2].x - 8, pts[2].y + 12],
        [pts[3].x + 8, pts[3].y + 12]
      ];
      for (const [rx, ry] of rivets) {
        ctx.fillStyle = trimColor;
        ctx.beginPath();
        ctx.arc(rx, ry, 2.3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
'''


def patch_renderer_js() -> None:
    """Upgrade Bottom Apron Cover drawing in renderer.js to support themes & stars."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    pattern = re.compile(
        r"    // Bottom Apron Cover Plate[\s\S]*?ctx\.restore\(\);\n    \}",
        re.MULTILINE,
    )
    if pattern.search(code):
        code = pattern.sub(STYLABLE_BOTTOM_COVER_DRAW_JS.strip("\n"), code, count=1)
        print("  [OK] Upgraded Bottom Apron Cover in renderer.js with colors, matching theme & stars")
    else:
        print("  [ERROR] Could not locate Bottom Apron Cover block in renderer.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Add 🎨 APRON style cycling & full drag/resize/align support for the 2 Help Boxes."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add helpCard description & labels
    if "helpCard:" not in code:
        code = code.replace(
            "bgBottom: 'Bottom Apron Cover",
            "helpCard: 'Help / Instruction Card — drag anywhere on the apron, resize with ➖ / ➕, or align!',\n  bgBottom: 'Bottom Apron Cover",
            1,
        )
        code = code.replace(
            "bgBottom: 'BOTTOM COVER'",
            "helpCard: 'HELP CARD',\n      bgBottom: 'BOTTOM COVER'",
            1,
        )
        code = code.replace(
            "bgBottom: '🛡️ BOTTOM APRON COVER'",
            "helpCard: '📋 HELP / INSTRUCTION CARD',\n        bgBottom: '🛡️ BOTTOM APRON COVER'",
            1,
        )

    # 2. Resolve helpCard in getItemByRef(), getItemCenter(), and moveItemByDelta()
    if "ref.kind === 'helpCard'" not in code:
        code = code.replace(
            "if (ref.kind === 'coverPt') return getCoverPts()[ref.index] || null;",
            "if (ref.kind === 'coverPt') return getCoverPts()[ref.index] || null;\n    if (ref.kind === 'helpCard') return (g.apronCards || [])[ref.index] || null;",
            1,
        )
        code = code.replace(
            "return { x: item.x, y: item.y, r: item.r || 14 };",
            "if (ref.kind === 'helpCard') return { x: item.x + item.w / 2, y: item.y + item.h / 2, r: Math.max(item.w, item.h) * 0.42 };\n    return { x: item.x, y: item.y, r: item.r || 14 };",
            1,
        )

    # 3. Support helpCard in preview box, resize, and TEXT box (edits card.title)
    if "mode === 'helpCard'" not in code:
        preview_card = """    } else if (mode === 'helpCard') {
      pctx.fillStyle = '#f7eed2';
      pctx.strokeStyle = '#b81d18';
      pctx.lineWidth = 1.6;
      pctx.beginPath();
      pctx.roundRect(5, 8, W - 10, H - 16, 3);
      pctx.fill();
      pctx.stroke();
      pctx.fillStyle = '#5c3416';
      pctx.fillRect(9, 13, W - 18, 2.2);
      pctx.fillRect(9, 18, W - 22, 1.8);
      pctx.fillRect(9, 22, W - 18, 1.8);
    } else if (mode === 'textItem'"""
        code = code.replace("    } else if (mode === 'textItem'", preview_card, 1)

    code = code.replace(
        "const canResize = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);",
        "const canResize = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'helpCard', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);",
    )
    if "selected.kind === 'helpCard'" not in code:
        code = code.replace(
            "} else if (selected.kind === 'textItem') {\n        labelTextInput.value = item.text ?? '';",
            "} else if (selected.kind === 'textItem') {\n        labelTextInput.value = item.text ?? '';\n      } else if (selected.kind === 'helpCard') {\n        labelTextInput.value = item.title ?? '';",
            1,
        )
        code = code.replace(
            "if (selected.kind === 'textItem') item.text = val;",
            "if (selected.kind === 'textItem') item.text = val;\n      else if (selected.kind === 'helpCard') item.title = val;",
            1,
        )
        code = code.replace(
            "} else if (selected.kind === 'textItem') {\n      item.size = Math.round(Math.max(8, Math.min(28, (item.size || 13) * factor)));",
            "} else if (selected.kind === 'textItem') {\n      item.size = Math.round(Math.max(8, Math.min(28, (item.size || 13) * factor)));\n    } else if (selected.kind === 'helpCard') {\n      item.w = Math.round(Math.max(84, Math.min(180, (item.w || 122) * factor)));\n      item.h = Math.round(Math.max(46, Math.min(104, (item.h || 58) * factor)));",
            1,
        )

    # 4. Hit-test the 2 Help / Instruction Cards (right after coverPt corners so both are easy to grab!)
    if "kind: 'helpCard'" not in code:
        help_hit_block = """    // -0.5. Moveable Help / Instruction Cards
    for (let i = (g.apronCards || []).length - 1; i >= 0; i--) {
      const card = g.apronCards[i];
      if (pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h) {
        return { kind: 'helpCard', index: i };
      }
    }

    // 0. Slingshot Triangle Corners"""
        code = code.replace("    // 0. Slingshot Triangle Corners", help_hit_block, 1)

    # 5. Track smooth offset when dragging a Help Card so it never jumps to the cursor
    if "hit.kind === 'helpCard'" not in code:
        code = code.replace(
            "    } else if (hit.kind === 'wallLine') {",
            "    } else if (hit.kind === 'helpCard') {\n      const card = g.apronCards[hit.index];\n      dragging = { ...hit, startX: pt.x, startY: pt.y, origX: card.x, origY: card.y };\n    } else if (hit.kind === 'wallLine') {",
            1,
        )

    if "dragging.kind === 'helpCard'" not in code:
        code = code.replace(
            "    } else if (dragging.kind === 'post') {",
            "    } else if (dragging.kind === 'helpCard') {\n      const card = g.apronCards[dragging.index];\n      if (card) {\n        card.x = Math.round(Math.max(22, Math.min(406 - card.w, dragging.origX + (pt.x - dragging.startX))));\n        card.y = Math.round(Math.max(40, Math.min(758 - card.h, dragging.origY + (pt.y - dragging.startY))));\n      }\n    } else if (dragging.kind === 'post') {",
            1,
        )

    # 6. Draw cyan outline around selected Help Card & subtle grip border in Edit Mode
    code = code.replace(
        "['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt']",
        "['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt', 'helpCard']",
    )
    if "Moveable Help Cards edit outline" not in code:
        help_draw = """    // Moveable Help Cards edit outline (click & drag to reposition anywhere)
    for (let i = 0; i < (g.apronCards || []).length; i++) {
      const card = g.apronCards[i];
      const isCardSel = !alignMode && !sizeMode && selected && selected.kind === 'helpCard' && selected.index === i;
      ctx.save();
      ctx.strokeStyle = isCardSel ? '#38e8ff' : 'rgba(56, 232, 255, 0.35)';
      ctx.lineWidth = isCardSel ? 2.6 : 1.2;
      ctx.setLineDash([4, 3]);
      ctx.beginPath();
      ctx.roundRect(card.x - 1, card.y - 1, card.w + 2, card.h + 2, 6);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.restore();
    }

    // Compact Bottom Apron Cover Slide Pill"""
        code = code.replace("    // Compact Bottom Apron Cover Slide Pill", help_draw, 1)

    # 7. Wire up 🎨 APRON style cycling button
    if "edApronStyleBtn" not in code:
        code = code.replace(
            "const toggleCoverBtn = document.getElementById('edToggleCoverBtn');",
            "const toggleCoverBtn = document.getElementById('edToggleCoverBtn');\n  const apronStyleBtn = document.getElementById('edApronStyleBtn');\n  const APRON_STYLES = ['classic', 'match', 'stars', 'ruby', 'emerald', 'chrome'];",
            1,
        )

        apron_sync = """    if (apronStyleBtn) {
      const gCur = getGeom();
      const st = (gCur && gCur.bottomCover && gCur.bottomCover.style) || 'classic';
      apronStyleBtn.textContent = `🎨 APRON: ${st.toUpperCase()}`;
    }
    if (!cycleThemeBtn || !t) return;"""
        code = code.replace("if (!cycleThemeBtn || !t) return;", apron_sync, 1)

        apron_click = """  if (apronStyleBtn) {
    apronStyleBtn.addEventListener('click', () => {
      const bc = ensureBottomCover();
      if (!bc) return;
      bc.enabled = true;
      const cur = bc.style || 'classic';
      const next = APRON_STYLES[(APRON_STYLES.indexOf(cur) + 1) % APRON_STYLES.length];
      bc.style = next;
      audio.playRelayClick(1.22);
      syncLiveTable();
      backglass.setStatus(`🎨 APRON STYLE: ${next.toUpperCase()} — CLICK 💾 SAVE TO PERSIST IN SQLITE!`);
    });
  }

  if (genThemeBtn) {"""
        code = code.replace("  if (genThemeBtn) {", apron_click, 1)
        print("  [OK] Wired up 🎨 APRON style cycling & Help Card dragging in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.9 — Apron Colors/Stars & Moveable Help Boxes...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.3.9! Now run:")
    print('  ./Deploy.sh push "v3.3.9: Add Apron color/star styles & moveable Help Cards"')


if __name__ == "__main__":
    main()