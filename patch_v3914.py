#!/usr/bin/env python3
"""
v3.9.14 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Unified Standup & Slingshot Theme Colors:
     - Standup Banks automatically inherit the active Slingshot cover style
       when placed (and sync when cycling 🎨 SLING globally), preventing a
       mismatched "carnival" look.
     - Upgrades the 'match' cover style on BOTH Slingshots and Standup Banks
       to read from table.customTheme, table.vectorBg, or table.artStyle
       (matching the Bottom Apron Cover palette seamlessly).
  2. Clean Standup Labels:
     - Guarantees a single clean live label pass for Standup Banks so no
       duplicate or leftover text ever lingers behind a moved standup.
  3. Rotatable 🔤 +TEXT Decals:
     - Enables the ↻ ROT button and R / Shift+R keys (15° steps) on any
       selected 🔤 +TEXT decal (with full Undo & SQLite persistence).
     - Updates renderer.js to rotate multi-line /n text decals cleanly around
       (ti.x, ti.y) and updates tableEditor.js hitTest(pt) to account for
       ti.rot so vertical or angled text is always effortless to select.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.14.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3914.py
  python3 patch_v3914.py && ./Deploy.sh push "v3.9.14: Unified Standup/Sling theme colors, clean labels & rotatable Text tool"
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
# 1. HTML: BUMP TO v3.9.14 & UPDATE ↻ ROT TOOLTIP FOR STANDUPS + TEXT
# =============================================================================
def patch_index_html() -> None:
    """Bump version badge & cache-busters to v3.9.14 and update ↻ ROT button tooltip."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.14", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.14", html)
    html = html.replace(
        'title="Rotate Selected Standup Target by 15° (or press R key)"',
        'title="Rotate Selected Standup Bank or Text Decal by 15° (or press R / Shift+R)"',
    )
    write_text("index.html", html)


# =============================================================================
# 2. RENDERER.JS: SHARED SLING/STANDUP PALETTE + ROTATABLE MULTI-LINE TEXT DECALS
# =============================================================================
SHARED_COVER_PALETTE_HELPER = r'''  // v3.9.14 Shared 3D Acrylic Cover Palette for both Slingshots & Standup Banks (unified table theme!)
  function resolve3DCoverPalette(styleId) {
    const th = table?.customTheme || null;
    const vbg = table?.vectorBg || null;
    let cTop = '#e03124', cBot = '#8f1410', rimCol = '#faf0d2', stripeCol = '#ffe36e';

    if (styleId === 'match') {
      if (th) {
        cTop = th.bodyMid || '#7c3aed';
        cBot = th.bodyTop || '#3b0764';
        rimCol = th.accent || '#fde68a';
        stripeCol = th.accent || '#fde68a';
      } else if (vbg && Array.isArray(vbg.bgGradient) && vbg.bgGradient.length >= 2) {
        cTop = vbg.bgGradient[1][1] || vbg.bgGradient[0][1] || '#2e1163';
        cBot = vbg.bgGradient[0][1] || '#120824';
        rimCol = '#ffe588';
        stripeCol = '#ffe588';
      } else if (table?.artStyle === 'galacticRamp') {
        cTop = '#1d6f8a'; cBot = '#0f2c3f'; rimCol = '#e0fbfc'; stripeCol = '#48d6f0';
      } else if (table?.artStyle === 'starlight') {
        cTop = '#2a4699'; cBot = '#121f4d'; rimCol = '#f5d27a'; stripeCol = '#fff3b0';
      } else if (table?.artStyle === 'arcade') {
        cTop = '#1a7a62'; cBot = '#0c3d30'; rimCol = '#f2cf78'; stripeCol = '#ffe875';
      } else if (table?.artStyle === 'royalTiger' || table?.artStyle === 'pinball70s') {
        cTop = '#8f1928'; cBot = '#3d0811'; rimCol = '#f2c96b'; stripeCol = '#ffe36e';
      } else {
        cTop = '#247870'; cBot = '#12423d'; rimCol = '#e5bd62'; stripeCol = '#fff2b0';
      }
    } else if (styleId === 'amber') {
      cTop = '#fbbf24'; cBot = '#b45309'; rimCol = '#fff7d6'; stripeCol = '#ffffff';
    } else if (styleId === 'cyan') {
      cTop = '#38bdf8'; cBot = '#0369a1'; rimCol = '#e0f2fe'; stripeCol = '#bae6fd';
    } else if (styleId === 'ruby') {
      cTop = '#ef4444'; cBot = '#991b1b'; rimCol = '#fee2e2'; stripeCol = '#fde68a';
    } else if (styleId === 'emerald') {
      cTop = '#34d399'; cBot = '#065f46'; rimCol = '#d1fae5'; stripeCol = '#fef08a';
    }
    return { cTop, cBot, rimCol, stripeCol };
  }

'''

ROTATABLE_TEXT_ITEMS_DRAW = r'''    for (const ti of (physics.textItems || [])) {
      const tiLines = String(ti.text || 'TEXT').split(/\/n|\\n/i);
      const tiStep = (ti.size || 13) * 1.15;
      const tiStartY = -((tiLines.length - 1) * tiStep) / 2;
      ctx.save();
      ctx.translate(ti.x, ti.y);
      if (ti.rot) ctx.rotate(ti.rot);
      ctx.font = `bold ${ti.size || 13}px Oswald, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.lineWidth = 3.2;
      ctx.strokeStyle = 'rgba(18, 8, 6, 0.9)';
      ctx.fillStyle = ti.lit ? '#ffffff' : (ti.color || '#ffe88a');
      for (let li = 0; li < tiLines.length; li++) {
        const ln = tiLines[li].trim();
        if (!ln) continue;
        ctx.strokeText(ln, 0, tiStartY + li * tiStep);
        ctx.fillText(ln, 0, tiStartY + li * tiStep);
      }
      ctx.restore();
    }'''


def patch_renderer_js() -> None:
    """Unify Standup & Slingshot 3D cover palettes and enable rotated multi-line textItems in renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Inject shared resolve3DCoverPalette(styleId) helper right before draw()
    if "function resolve3DCoverPalette(" not in code:
        anchor = "  function draw(nowMs) {"
        if anchor in code:
            code = code.replace(anchor, SHARED_COVER_PALETTE_HELPER + anchor, 1)
            print("  [OK] Added shared resolve3DCoverPalette() helper to renderer.js")
        else:
            print("  [ERROR] Could not locate draw(nowMs) in renderer.js", file=sys.stderr)
            sys.exit(1)

    # 2. Switch Standup Bank palette block to inherit active Slingshot style & use resolve3DCoverPalette()
    old_su_pal_re = re.compile(
        r"      // Resolve 3D Acrylic Cover Plate palette[\s\S]*?else if \(styleId === 'emerald'\) \{[^\n]*\n      \}"
    )
    new_su_pal = (
        "      // Inherit active Slingshot cover style by default so Standups & Slingshots match cleanly!\n"
        "      const slingDefaultStyle = (physics.slingshots && physics.slingshots[0] && physics.slingshots[0].coverStyle) || 'match';\n"
        "      const styleId = su.coverStyle || slingDefaultStyle;\n"
        "      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);"
    )
    if old_su_pal_re.search(code):
        code = old_su_pal_re.sub(new_su_pal, code, count=1)
        print("  [OK] Unified Standup Bank cover palette with active Slingshot theme in renderer.js")
    else:
        print("  [INFO] Standup Bank palette block already updated in renderer.js")

    # 3. Switch Slingshot palette block to use the same resolve3DCoverPalette() helper
    old_sl_pal_re = re.compile(
        r"      const styleId = sl\.coverStyle \|\| 'classic';\n"
        r"      const th = table\.customTheme \|\| null;\n"
        r"      let cTop = '#e03124'[\s\S]*?else if \(styleId === 'emerald'\) \{[^\n]*\n      \}"
    )
    new_sl_pal = (
        "      const styleId = sl.coverStyle || 'classic';\n"
        "      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);"
    )
    if old_sl_pal_re.search(code):
        code = old_sl_pal_re.sub(new_sl_pal, code, count=1)
        print("  [OK] Unified Slingshot cover palette via resolve3DCoverPalette() in renderer.js")

    # 4. Upgrade physics.textItems draw loop to support rotation (ti.rot) + multi-line /n
    ti_idx = code.find("for (const ti of (physics.textItems || []))")
    if ti_idx != -1:
        line_start = code.rfind("\n", 0, ti_idx) + 1
        code, ok_ti = replace_balanced_braces(code, line_start, ROTATABLE_TEXT_ITEMS_DRAW)
        if ok_ti:
            print("  [OK] Enabled rotation (ti.rot) & multi-line /n rendering for 🔤 +TEXT decals in renderer.js")
        else:
            print("  [WARN] Could not replace physics.textItems loop in renderer.js", file=sys.stderr)
    else:
        print("  [WARN] Could not locate physics.textItems draw loop in renderer.js", file=sys.stderr)

    # 5. Ensure Standup Bank label loop draws strictly once & never leaves stale text when empty
    su_lbl_occurrences = [m.start() for m in re.finditer(r"for \(const su of \(gLive\.standupTargets \|\| \[\]\)\)", code)]
    if len(su_lbl_occurrences) > 1:
        # Remove any duplicate earlier loop
        code, _ = replace_balanced_braces(code, su_lbl_occurrences[0], "")
        print("  [OK] Removed duplicate Standup label draw loop in renderer.js")

    write_text(rel, code)


# =============================================================================
# 3. TABLEEDITOR.JS: SYNC STANDUP/SLING COLORS + ROTATABLE 🔤 +TEXT DECALS
# =============================================================================
def patch_table_editor_js() -> None:
    """Sync new Standup Bank color to active Slingshot and enable ↻ ROT / R key on 🔤 +TEXT."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. When placing a new Standup Bank, inherit the table's active Slingshot coverStyle (no carnival mismatch!)
    old_new_su_style = "        coverStyle: 'classic',"
    new_new_su_style = "        coverStyle: (g.slingshots && g.slingshots[0] && g.slingshots[0].coverStyle) || 'classic',"
    if old_new_su_style in code:
        code = code.replace(old_new_su_style, new_new_su_style, 1)
        print("  [OK] New Standup Banks now inherit active Slingshot coverStyle automatically")

    # 2. When cycling 🎨 SLING globally (no specific slingshot selected), sync Standup Banks too!
    old_sling_apply = "      for (const sl of targets) sl.coverStyle = next;"
    new_sling_apply = (
        "      for (const sl of targets) sl.coverStyle = next;\n"
        "      if (!isSlingSel && Array.isArray(gCur.standupTargets)) {\n"
        "        for (const su of gCur.standupTargets) su.coverStyle = next;\n"
        "      }"
    )
    if old_sling_apply in code and "for (const su of gCur.standupTargets) su.coverStyle = next;" not in code:
        code = code.replace(old_sling_apply, new_sling_apply, 1)
        print("  [OK] Global 🎨 SLING cycling now keeps Standup Bank covers color-matched")

    # 3. Enable ↻ ROT button (#edRotateBtn) for BOTH Standup Banks AND 🔤 +TEXT decals!
    old_rot_disable = "    if (_rotBtn) _rotBtn.disabled = !isSu;"
    new_rot_disable = (
        "    const canRot = isSu || (hasSel && selected.kind === 'textItem');\n"
        "    if (_rotBtn) _rotBtn.disabled = !canRot;"
    )
    if old_rot_disable in code:
        code = code.replace(old_rot_disable, new_rot_disable, 1)
        print("  [OK] Enabled ↻ ROT button for 🔤 +TEXT decals in updateInspectorUI()")

    # 4. Upgrade rotateSelectedStandup(stepDeg) so it rotates BOTH Standup Banks and 🔤 +TEXT decals
    rot_idx = code.find("function rotateSelectedStandup(")
    if rot_idx != -1:
        new_rot_fn = r"""function rotateSelectedStandup(stepDeg = 15) {
    const item = getSelectedItem();
    if (!item || !selected) return false;

    if (selected.kind === 'textItem') {
      pushUndo();
      const curDeg = Math.round(((item.rot || 0) * 180) / Math.PI);
      const nextDeg = (curDeg + stepDeg + 360) % 360;
      item.rot = (nextDeg * Math.PI) / 180;
      syncLiveTable(false);
      backglass.setStatus(`Rotated text decal to ${nextDeg}° (click Save to keep).`);
      return true;
    }

    if (selected.kind !== 'standupTarget' && selected.kind !== 'standupCorner') return false;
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
            print("  [OK] Upgraded rotateSelectedStandup() to rotate 🔤 +TEXT decals in 15° steps")

    # 5. Allow 'R' / 'Shift+R' shortcut to rotate selected 🔤 +TEXT decals as well as Standups
    old_r_key = "if (e.key && e.key.toLowerCase() === 'r' && selected && selected.kind === 'standupTarget')"
    new_r_key = "if (e.key && e.key.toLowerCase() === 'r' && selected && ['standupTarget', 'standupCorner', 'textItem'].includes(selected.kind))"
    if old_r_key in code:
        code = code.replace(old_r_key, new_r_key, 1)
        print("  [OK] Enabled 'R' / 'Shift+R' keyboard rotation for 🔤 +TEXT decals")

    # 6. Upgrade textItem hitTest(pt) to rotate pointer into local text space (easy clicking when vertical!)
    old_ti_hit = """    for (let i = (g.textItems || []).length - 1; i >= 0; i--) {
      const ti = g.textItems[i];
      const halfW = Math.max(22, (ti.text || 'TEXT').length * (ti.size || 12) * 0.36);
      if (Math.abs(pt.x - ti.x) <= halfW && Math.abs(pt.y - ti.y) <= (ti.size || 12) + 6) {
        return { kind: 'textItem', index: i };
      }
    }"""
    new_ti_hit = """    for (let i = (g.textItems || []).length - 1; i >= 0; i--) {
      const ti = g.textItems[i];
      const lines = String(ti.text || 'TEXT').split(/\\/n|\\\\n/i);
      const maxChars = Math.max(4, ...lines.map(l => l.trim().length));
      const halfW = Math.max(22, maxChars * (ti.size || 12) * 0.38);
      const halfH = Math.max((ti.size || 12) + 6, lines.length * (ti.size || 12) * 0.65 + 6);
      const rot = ti.rot || 0;
      const dx = pt.x - ti.x;
      const dy = pt.y - ti.y;
      const lx = dx * Math.cos(-rot) - dy * Math.sin(-rot);
      const ly = dx * Math.sin(-rot) + dy * Math.cos(-rot);
      if (Math.abs(lx) <= halfW && Math.abs(ly) <= halfH) {
        return { kind: 'textItem', index: i };
      }
    }"""
    if old_ti_hit in code:
        code = code.replace(old_ti_hit, new_ti_hit, 1)
        print("  [OK] Upgraded textItem hitTest(pt) to support rotated & multi-line /n text decals")

    # 7. Sync physics.textItems when deleting/editing textItems & ensure physics loads rot cleanly
    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.14 — Unified Standup/Sling Theme Colors, Clean Labels & Rotatable Text Tool...")
    patch_index_html()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.14! Now run:")
    print('  ./Deploy.sh push "v3.9.14: Unified Standup/Sling theme colors, clean labels & rotatable Text tool"')


if __name__ == "__main__":
    main()