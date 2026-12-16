#!/usr/bin/env python3
"""
v3.3.6 Standalone Patcher for BingoPinball (Modular www/ version).

Upgrades the Playfield Bottom Apron & Visual Table Editor:
  1. Lets the painted background artwork run full-height (to PF_H = 760) with no bare wood gap.
  2. Adds an authentic V-notched Bottom Apron Cover plate (with brass bevel & rivets)
     rendered ON TOP of the background artwork and UNDERNEATH the 2 Help/Instruction Cards.
  3. Adds a draggable ↕ COVER handle and 🛡️ COVER: ON/OFF button in Edit Mode (saved in SQLite).
  4. Lowers both Help/Instruction Cards cleanly onto the Bottom Apron Cover (y=696, h=58)
     so they never crowd the drain rails.

Usage:
  python3 patch_v336.py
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
    """Bump version to v3.3.6 and add 🛡️ COVER: ON toggle button in #tableEditorBar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.6", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.6", html)

    if 'id="edToggleCoverBtn"' not in html:
        cover_btn = (
            '            <button type="button" id="edToggleCoverBtn" title="Show/Hide Bottom Apron Cover Plate (drag ↕ COVER line to adjust height)"\n'
            '              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-200 border border-amber-400/60 hover:brightness-110">\n'
            '              🛡️ COVER: ON\n'
            '            </button>\n'
        )
        if 'id="edGenThemeBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edGenThemeBtn"',
                cover_btn + '            <button type="button" id="edGenThemeBtn"',
                1,
            )
        elif 'id="edCycleThemeBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edCycleThemeBtn"',
                cover_btn + '            <button type="button" id="edCycleThemeBtn"',
                1,
            )
        else:
            print("  [WARN] Could not find theme buttons anchor for #edToggleCoverBtn in index.html", file=sys.stderr)

    write_text("index.html", html)


BOTTOM_COVER_DRAW_JS = r'''
    // Bottom Apron Cover Plate (sits ON TOP of background art, UNDERNEATH the 2 Help Cards)
    const coverCfg = g.bottomCover || { enabled: true, y: 658 };
    if (coverCfg.enabled !== false) {
      const cy = typeof coverCfg.y === 'number' ? coverCfg.y : 658;
      const notchY = Math.max(cy + 42, 714);
      const shoulderY = Math.min(cy + 26, notchY - 6);
      const accentGold = table.customTheme?.accent || '#e5bd62';

      ctx.save();
      const apronGrad = ctx.createLinearGradient(0, cy, 0, g.PF_H);
      apronGrad.addColorStop(0, '#3a1612');
      apronGrad.addColorStop(0.45, '#240d0a');
      apronGrad.addColorStop(1, '#140705');
      ctx.fillStyle = apronGrad;

      ctx.beginPath();
      ctx.moveTo(22, cy);
      ctx.lineTo(136, shoulderY);
      ctx.lineTo(190, notchY);
      ctx.lineTo(238, notchY);
      ctx.lineTo(292, shoulderY);
      ctx.lineTo(406, cy);
      ctx.lineTo(406, g.PF_H);
      ctx.lineTo(22, g.PF_H);
      ctx.closePath();
      ctx.fill();

      // Subtle brushed metallic pinstripe sheen
      ctx.strokeStyle = 'rgba(255, 224, 148, 0.14)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(24, cy + 5);
      ctx.lineTo(136, shoulderY + 5);
      ctx.lineTo(188, notchY + 5);
      ctx.lineTo(240, notchY + 5);
      ctx.lineTo(292, shoulderY + 5);
      ctx.lineTo(404, cy + 5);
      ctx.stroke();

      // Crisp vintage brass trim along top edge of Bottom Cover
      ctx.strokeStyle = accentGold;
      ctx.lineWidth = 2.6;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(22, cy);
      ctx.lineTo(136, shoulderY);
      ctx.lineTo(190, notchY);
      ctx.lineTo(238, notchY);
      ctx.lineTo(292, shoulderY);
      ctx.lineTo(406, cy);
      ctx.stroke();

      // Corner brass rivets
      for (const [rx, ry] of [[30, cy + 12], [398, cy + 12], [182, notchY + 12], [246, notchY + 12]]) {
        ctx.fillStyle = '#f2cf78';
        ctx.beginPath();
        ctx.arc(rx, ry, 2.3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
'''


def patch_renderer_js() -> None:
    """Extend background clip to full PF_H and draw Bottom Apron Cover underneath Help Cards."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Always extend the background clip to full height (g.PF_H = 760) so no bare wood gap shows
    full_clip = """    sctx.beginPath();
    sctx.moveTo(24, g.PF_H);
    sctx.lineTo(24, 212);
    sctx.arc(234, 212, 212, Math.PI, 0, false);
    sctx.lineTo(404, 212);
    sctx.lineTo(404, g.PF_H);
    sctx.closePath();
    sctx.clip();"""

    code, replaced = re.subn(
        r"    sctx\.beginPath\(\);\n    const bgBot = typeof g\.bgBottomY[\s\S]*?sctx\.closePath\(\);\n    sctx\.clip\(\);",
        full_clip,
        code,
        count=1,
    )
    if replaced == 0 and "sctx.moveTo(24, g.PF_H);" not in code:
        code, _ = re.subn(
            r"    sctx\.beginPath\(\);\n    if \(table\.features\?\.flippers\) \{[\s\S]*?sctx\.closePath\(\);\n    sctx\.clip\(\);",
            full_clip,
            code,
            count=1,
        )

    # Ensure painted decks extend all the way to PF_H
    code = code.replace("sctx.fillRect(0, 200, g.PF_W, 510);", "sctx.fillRect(0, 200, g.PF_W, g.PF_H - 200);")
    code = code.replace("sctx.fillRect(0, 185, g.PF_W, 520);", "sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);")
    code = code.replace("sctx.fillRect(0, 185, g.PF_W, 500);", "sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);")
    code = code.replace("sctx.fillRect(0, 188, g.PF_W, 500);", "sctx.fillRect(0, 188, g.PF_W, g.PF_H - 188);")

    # 2. Inject Bottom Apron Cover right BEFORE drawing physics.apronCards so Help Cards sit ON TOP
    if "const coverCfg = g.bottomCover" not in code:
        anchor = "    for (const card of physics.apronCards) {"
        if anchor in code:
            code = code.replace(anchor, BOTTOM_COVER_DRAW_JS.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Injected Bottom Apron Cover plate under Help Cards in renderer.js")
        else:
            print("  [WARN] Could not find physics.apronCards loop in renderer.js", file=sys.stderr)

    # 3. Tighten Help Card typography slightly when card.h <= 62 so 4 lines + CTA fit cleanly
    code = code.replace(
        "const stepY = card.h <= 66 ? 8.8 : 10.2;\n        const startY = card.h <= 66 ? 24 : 28;",
        "const stepY = card.h <= 62 ? 8.0 : (card.h <= 66 ? 8.8 : 10.2);\n        const startY = card.h <= 62 ? 22 : (card.h <= 66 ? 24 : 28);",
    )
    code = code.replace(
        "ctx.fillText(card.title, card.x + card.w / 2, card.y + 15);",
        "ctx.fillText(card.title, card.x + card.w / 2, card.y + (card.h <= 62 ? 12.5 : 15));",
    )
    code = code.replace(
        "ctx.fillText(card.cta, card.x + card.w / 2, card.y + card.h - 6);",
        "ctx.fillText(card.cta, card.x + card.w / 2, card.y + card.h - (card.h <= 62 ? 4.5 : 6));",
    )

    write_text(rel, code)


def patch_apron_cards() -> None:
    """Lower both Help/Instruction Cards onto the Bottom Apron Cover (y=698, h=58)."""
    tables_dir = WWW_DIR / "tables"
    if not tables_dir.is_dir():
        return
    for cfg_path in tables_dir.glob("*/config.js"):
        cfg = cfg_path.read_text(encoding="utf-8")
        updated = cfg
        updated = re.sub(r"y:\s*(?:650|654|676|692),\s*w:\s*(?:122|132),\s*h:\s*(?:64|74|88|92)", "y: 698, w: 122, h: 58", updated)
        updated = updated.replace("x: 286, y: 698", "x: 278, y: 698")
        updated = updated.replace("x: 270, y: 698", "x: 278, y: 698")
        updated = updated.replace("x: 26, y: 698", "x: 28, y: 698")
        if updated != cfg:
            cfg_path.write_text(updated, encoding="utf-8", newline="\n")
            print(f"  [OK] Positioned Help Cards cleanly on Bottom Cover in {cfg_path}")


def patch_table_editor_js() -> None:
    """Upgrade the draggable BG-Bottom line in tableEditor.js to control the Bottom Apron Cover."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Update description & UI label
    code = code.replace(
        "bgBottom: 'Background Bottom Boundary — drag UP or DOWN to control where painted art ends!'",
        "bgBottom: 'Bottom Apron Cover — drag UP/DOWN to adjust height, or toggle 🛡️ COVER: ON/OFF!'",
    )
    code = code.replace("bgBottom: 'BG BOTTOM'", "bgBottom: 'BOTTOM COVER'")
    code = code.replace("bgBottom: '↕ BACKGROUND BOTTOM BOUNDARY'", "bgBottom: '🛡️ BOTTOM APRON COVER'")
    code = code.replace("MOVE: DRAG ITEMS OR THE PURPLE BG-BOTTOM LINE", "MOVE: DRAG ITEMS OR THE ↕ COVER LINE")

    # 2. Wire getBgBottomY() to read/write g.bottomCover.y (default 658)
    old_get_bg = """  function getBgBottomY() {
    const t = resolveTable();
    const g = t ? t.geometry : null;
    if (!g) return 708;
    if (typeof g.bgBottomY === 'number') return g.bgBottomY;
    return t.features?.flippers ? 708 : 674;
  }"""
    new_get_bg = """  function ensureBottomCover() {
    const g = getGeom();
    if (!g) return null;
    if (!g.bottomCover || typeof g.bottomCover !== 'object') {
      g.bottomCover = { enabled: true, y: 658 };
    }
    return g.bottomCover;
  }

  function getBgBottomY() {
    const g = getGeom();
    if (!g) return 658;
    if (g.bottomCover && typeof g.bottomCover.y === 'number') return g.bottomCover.y;
    return 658;
  }"""
    if old_get_bg in code:
        code = code.replace(old_get_bg, new_get_bg, 1)

    # 3. Update dragging of bgBottom to adjust g.bottomCover.y smoothly (590..736)
    code = code.replace(
        "if (dragging.kind === 'bgBottom') {\n      g.bgBottomY = Math.round(Math.max(400, Math.min(756, pt.y)));",
        "if (dragging.kind === 'bgBottom') {\n      const bc = ensureBottomCover();\n      if (bc) { bc.enabled = true; bc.y = Math.round(Math.max(590, Math.min(736, pt.y))); }",
    )

    # 4. Update pill handle label on canvas from "↕ BG BOT" to "↕ COVER" (only when cover is enabled)
    code = code.replace(
        "ctx.fillText(`↕ BG BOT (${Math.round(bgBotY)})`, 214, bgBotY + 0.5);",
        "const covOn = !(g.bottomCover && g.bottomCover.enabled === false);\n    ctx.fillText(covOn ? `↕ COVER (${Math.round(bgBotY)})` : 'COVER: OFF', 214, bgBotY + 0.5);",
    )

    # 5. Bind the new 🛡️ COVER: ON/OFF button in Row 2
    if "edToggleCoverBtn" not in code:
        code = code.replace(
            "const genThemeBtn = document.getElementById('edGenThemeBtn');",
            "const toggleCoverBtn = document.getElementById('edToggleCoverBtn');\n  const genThemeBtn = document.getElementById('edGenThemeBtn');",
            1,
        )
        cover_sync_snippet = """    if (toggleCoverBtn) {
      const gCur = getGeom();
      const on = !(gCur && gCur.bottomCover && gCur.bottomCover.enabled === false);
      toggleCoverBtn.textContent = on ? '🛡️ COVER: ON' : '🛡️ COVER: OFF';
      toggleCoverBtn.className = on
        ? 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-amber-400 text-stone-950 border border-amber-200 hover:brightness-110'
        : 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-400 border border-stone-600 hover:brightness-110';
    }
    if (!cycleThemeBtn || !t) return;"""
        code = code.replace("if (!cycleThemeBtn || !t) return;", cover_sync_snippet, 1)

        cover_click_handler = """  if (toggleCoverBtn) {
    toggleCoverBtn.addEventListener('click', () => {
      const bc = ensureBottomCover();
      if (!bc) return;
      bc.enabled = bc.enabled === false ? true : false;
      audio.playRelayClick(bc.enabled ? 1.2 : 0.9);
      syncLiveTable();
      backglass.setStatus(bc.enabled ? '🛡️ BOTTOM APRON COVER SHOWN (DRAG ↕ COVER LINE TO ADJUST HEIGHT).' : '🛡️ BOTTOM APRON COVER HIDDEN.');
    });
  }

  if (genThemeBtn) {"""
        code = code.replace("  if (genThemeBtn) {", cover_click_handler, 1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.6 — Bottom Apron Cover Plate & Lowered Help Cards...")
    patch_index_html()
    patch_renderer_js()
    patch_apron_cards()
    patch_table_editor_js()

    print("\n✅ Updated to v3.3.6! Now run:")
    print('  ./Deploy.sh push "v3.3.6: Add draggable Bottom Apron Cover plate & lower Help Cards on top"')


if __name__ == "__main__":
    main()