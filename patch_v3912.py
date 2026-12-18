#!/usr/bin/env python3
"""
v3.9.12 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Fixes moving placed Standup Banks in www/js/ui/tableEditor.js:
     - Moves Standup Bank (housing + target discs + 4 molding corners) hit-testing
       ABOVE wall lines so banks placed near or molded flush against walls are
       always selectable and movable instead of the wall stealing the click.
     - Hardens onPointerDown() & onPointerMove() with lazy-init drag protection
       so dragging a placed Standup Bank always moves all 4 corners + its label.
  2. Multi-line `/n` labels & extra spacing in www/js/engine/renderer.js:
     - Splits element labels and 🔤 +TEXT decals on `/n` (case-insensitive, so
       auto-uppercased `/N` works seamlessly) and honors leading `/n` blank lines
       for extra vertical offset (e.g., `/n1000/nWHEN LIT`).
     - Increases default Standup Bank label vertical clearance below the housing
       and target discs (+14px).
  3. Expands #edLabelText maxlength to 48 characters & bumps version to v3.9.12.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3912.py
  python3 patch_v3912.py && ./Deploy.sh push "v3.9.12: Fix moving placed Standup Banks & add /n multi-line labels"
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


# =============================================================================
# 1. HTML: BUMP TO v3.9.12 & EXPAND #edLabelText MAXLENGTH FOR MULTI-LINE /n
# =============================================================================
def patch_index_html() -> None:
    """Bump version to v3.9.12 and allow longer multi-line /n text in #edLabelText."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.12", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.12", html)

    # Expand maxlength on #edLabelText from 22/24 -> 48 and add /n hint
    label_re = re.compile(r'(<input\b[^>]*\bid="edLabelText"[^>]*?)maxlength="\d+"([^>]*>)')
    if label_re.search(html):
        html = label_re.sub(r'\1maxlength="48"\2', html, count=1)
        print("  [OK] Expanded #edLabelText maxlength to 48 for multi-line /n labels")

    html = html.replace(
        'placeholder="e.g. SAUCER 1000"',
        'placeholder="Use /n for new line (e.g. 1000/nWHEN LIT)"',
    )

    write_text("index.html", html)


# =============================================================================
# 2. RENDERER.JS: MULTI-LINE /n LABELS + EXTRA CLEARANCE BELOW STANDUP BANKS
# =============================================================================
MULTILINE_LABEL_DRAW_JS = r'''    const drawElementLabel = (text, lx, ly, isDraggingThis) => {
      if (!text || isDraggingThis) return;
      const lines = String(text).split(/\/n|\\n/i);
      const lineH = 10.5;
      ctx.save();
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.lineWidth = 3;
      ctx.strokeStyle = 'rgba(18, 8, 6, 0.88)';
      ctx.fillStyle = '#ffe588';
      for (let i = 0; i < lines.length; i++) {
        const ln = lines[i].trim();
        if (!ln) continue; // Leading or empty /n adds clean vertical breathing room!
        const yPos = ly + i * lineH;
        ctx.strokeText(ln, lx, yPos);
        ctx.fillText(ln, lx, yPos);
      }
      ctx.restore();
    };'''


def patch_renderer_js() -> None:
    """Upgrade drawElementLabel() & textItems to support /n newlines and increase Standup label spacing."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace drawElementLabel with multi-line /n version
    old_lbl_re = re.compile(
        r"    const drawElementLabel = \(text, lx, ly, isDraggingThis\) => \{[\s\S]*?    \};"
    )
    if old_lbl_re.search(code):
        code = old_lbl_re.sub(MULTILINE_LABEL_DRAW_JS, code, count=1)
        print("  [OK] Upgraded drawElementLabel() in renderer.js to support /n multi-line labels")
    else:
        print("  [WARN] Could not locate drawElementLabel() in renderer.js", file=sys.stderr)

    # 2. Give Standup Bank labels extra vertical clearance below both housing & downward-facing target discs
    old_su_ly = "ly = Math.max(su.pts[0].y, su.pts[1].y, su.pts[2].y, su.pts[3].y) + 8;"
    new_su_ly = (
        "const discPad = Math.max(6, (su.r || 10) * 0.85);\n"
        "        ly = Math.max(su.pts[0].y, su.pts[1].y, su.pts[2].y, su.pts[3].y) + discPad + 6;"
    )
    if old_su_ly in code:
        code = code.replace(old_su_ly, new_su_ly, 1)
        print("  [OK] Increased Standup Bank label clearance below target discs in renderer.js")

    # 3. Also support /n multi-line rendering inside 🔤 +TEXT decals (gLive.textItems / physics.textItems)
    old_ti_draw = (
        "      ctx.strokeText(ti.text || 'TEXT', ti.x, ti.y);\n"
        "      ctx.fillText(ti.text || 'TEXT', ti.x, ti.y);"
    )
    new_ti_draw = (
        "      const tiLines = String(ti.text || 'TEXT').split(/\\/n|\\\\n/i);\n"
        "      const tiStep = (ti.size || 13) * 1.15;\n"
        "      const tiStartY = ti.y - ((tiLines.length - 1) * tiStep) / 2;\n"
        "      for (let li = 0; li < tiLines.length; li++) {\n"
        "        const ln = tiLines[li].trim();\n"
        "        if (!ln) continue;\n"
        "        ctx.strokeText(ln, ti.x, tiStartY + li * tiStep);\n"
        "        ctx.fillText(ln, ti.x, tiStartY + li * tiStep);\n"
        "      }"
    )
    if old_ti_draw in code:
        code = code.replace(old_ti_draw, new_ti_draw, 1)
        print("  [OK] Enabled /n multi-line rendering for 🔤 +TEXT decals in renderer.js")

    write_text(rel, code)


# =============================================================================
# 3. TABLEEDITOR.JS: PRIORITY HIT-TEST ABOVE WALLS + BULLETPROOF DRAG MOVE
# =============================================================================
def patch_table_editor_js() -> None:
    """Fix moving placed Standup Banks (priority hit-test above walls & hardened drag)."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Remove the lower-priority 3.2 Standup Banks hitTest block (which sat BELOW walls!)
    low_pri_re = re.compile(
        r"    // 3\.2\. Moldable 1/2/3-Target Standup Banks[\s\S]*?(?=    // 4\. Custom Rollover Stars)"
    )
    code, removed_low = low_pri_re.subn("", code, count=1)

    # Also remove any prior v3.9.12 high-priority block before reinserting cleanly
    hi_pri_re = re.compile(
        r"    // 0\.5\. Moldable 1/2/3-Target Standup Banks[\s\S]*?(?=    // 1\. Wall line endpoints)"
    )
    code = hi_pri_re.sub("", code, count=1)

    # 2. Insert high-priority Standup Bank hit-test RIGHT BEFORE '// 1. Wall line endpoints'
    #    so Standup Banks molded against a wall are ALWAYS grabbed before the wall!
    high_pri_hit = r"""    // 0.5. Moldable 1/2/3-Target Standup Banks (above walls so banks molded against walls always move!)
    for (let i = (g.standupTargets || []).length - 1; i >= 0; i--) {
      const su = g.standupTargets[i];
      const pts = ensureStandupPts(su);
      for (let ci = 0; ci < 4; ci++) {
        if (Math.hypot(pt.x - pts[ci].x, pt.y - pts[ci].y) <= 9.5) {
          return { kind: 'standupCorner', index: i, corner: ci };
        }
      }
      // Check quad interior OR generous bounding-box/disc area around the bank
      const minX = Math.min(pts[0].x, pts[1].x, pts[2].x, pts[3].x) - 8;
      const maxX = Math.max(pts[0].x, pts[1].x, pts[2].x, pts[3].x) + 8;
      const minY = Math.min(pts[0].y, pts[1].y, pts[2].y, pts[3].y) - 8;
      const maxY = Math.max(pts[0].y, pts[1].y, pts[2].y, pts[3].y) + 8;
      if (
        pointInQuad(pt.x, pt.y, pts) ||
        (pt.x >= minX && pt.x <= maxX && pt.y >= minY && pt.y <= maxY) ||
        Math.hypot(pt.x - su.x, pt.y - su.y) <= (su.r || 10) + 12
      ) {
        return { kind: 'standupTarget', index: i };
      }
    }

    // 1. Wall line endpoints"""

    if "    // 1. Wall line endpoints" in code:
        code = code.replace("    // 1. Wall line endpoints", high_pri_hit, 1)
        print("  [OK] Elevated Standup Bank hitTest(pt) above wall lines in tableEditor.js")
    else:
        print("  [ERROR] Could not locate '// 1. Wall line endpoints' in tableEditor.js", file=sys.stderr)
        sys.exit(1)

    # 3. Guarantee onPointerDown() initializes origPts/startX/startY for standupTarget
    drag_section_start = code.find("window.__tableEditorDraggingItem = getSelectedItem();")
    move_fn_start = code.find("function onPointerMove(", drag_section_start)
    if drag_section_start != -1 and move_fn_start != -1:
        down_tail = code[drag_section_start:move_fn_start]
        if "hit.kind === 'standupTarget'" not in down_tail:
            # Insert right before `} else if (hit.kind === 'wallLine')` or `if (hit.kind === 'wallLine')`
            replaced_down = False
            for anchor in [
                "    } else if (hit.kind === 'wallLine') {",
                "    if (hit.kind === 'wallLine') {",
                "    } else {\n      dragging = { ...hit };",
            ]:
                if anchor in down_tail:
                    prefix = "    } else if " if anchor.startswith("    }") else "    if "
                    su_init = (
                        f"{prefix}(hit.kind === 'standupTarget') {{\n"
                        "      const su = (g.standupTargets || [])[hit.index];\n"
                        "      const pts = ensureStandupPts(su);\n"
                        "      dragging = { ...hit, startX: pt.x, startY: pt.y, origPts: pts.map(p => ({ ...p })) };\n"
                        "    } else if (hit.kind === 'standupCorner') {\n"
                        "      const su = (g.standupTargets || [])[hit.index];\n"
                        "      ensureStandupPts(su);\n"
                        "      dragging = { ...hit };\n"
                    )
                    if anchor.startswith("    if "):
                        down_tail = down_tail.replace(anchor, su_init + "    } else if (hit.kind === 'wallLine') {", 1)
                    else:
                        down_tail = down_tail.replace(anchor, su_init + anchor, 1)
                    replaced_down = True
                    break
            if replaced_down:
                code = code[:drag_section_start] + down_tail + code[move_fn_start:]
                print("  [OK] Guaranteed standupTarget drag init (startX/startY/origPts) in onPointerDown()")
            else:
                print("  [WARN] Could not inject standupTarget init in onPointerDown(); relying on lazy-init fallback")
        else:
            print("  [OK] onPointerDown() already initializes standupTarget drag state")

    # 4. Harden onPointerMove() with lazy-init fallback so dragging a Standup Bank ALWAYS moves it!
    old_su_move_re = re.compile(
        r"\} else if \(dragging\.kind === 'standupTarget'\) \{\n"
        r"      const su = \(g\.standupTargets \|\| \[\]\)\[dragging\.index\];\n"
        r"      if \(su && Array\.isArray\(dragging\.origPts\)\) \{\n"
        r"        const dx = Math\.round\(pt\.x - dragging\.startX\);\n"
        r"        const dy = Math\.round\(pt\.y - dragging\.startY\);\n"
        r"        su\.pts = dragging\.origPts\.map\(p => clampPlayfield\(p\.x \+ dx, p\.y \+ dy\)\);\n"
        r"        syncStandupCenter\(su\);\n"
        r"      \}"
    )
    bulletproof_su_move = (
        "} else if (dragging.kind === 'standupTarget') {\n"
        "      const su = (g.standupTargets || [])[dragging.index];\n"
        "      if (su) {\n"
        "        if (!Array.isArray(dragging.origPts) || !Number.isFinite(dragging.startX)) {\n"
        "          dragging.startX = pt.x;\n"
        "          dragging.startY = pt.y;\n"
        "          dragging.origPts = ensureStandupPts(su).map(p => ({ ...p }));\n"
        "        }\n"
        "        const dx = Math.round(pt.x - dragging.startX);\n"
        "        const dy = Math.round(pt.y - dragging.startY);\n"
        "        su.pts = dragging.origPts.map(p => clampPlayfield(p.x + dx, p.y + dy));\n"
        "        syncStandupCenter(su);\n"
        "      }"
    )
    if old_su_move_re.search(code):
        code = old_su_move_re.sub(bulletproof_su_move, code, count=1)
        print("  [OK] Hardened standupTarget drag movement with lazy-init protection in onPointerMove()")
    elif "dragging.kind === 'standupTarget'" not in code:
        # Fallback insertion right before dropTarget drag branch
        code = code.replace(
            "} else if (dragging.kind === 'dropTarget') {",
            "} else if (dragging.kind === 'standupCorner') {\n"
            "      const su = (g.standupTargets || [])[dragging.index];\n"
            "      if (su && Array.isArray(su.pts) && su.pts[dragging.corner]) {\n"
            "        su.pts[dragging.corner].x = c.x;\n"
            "        su.pts[dragging.corner].y = c.y;\n"
            "        syncStandupCenter(su);\n"
            "      }\n"
            "    " + bulletproof_su_move + "\n"
            "    } else if (dragging.kind === 'dropTarget') {",
            1,
        )
        print("  [OK] Added bulletproof standupTarget & standupCorner drag handlers in onPointerMove()")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.12 — Fix Moving Placed Standup Banks & Multi-Line /n Labels...")
    patch_index_html()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.12! Now run:")
    print('  ./Deploy.sh push "v3.9.12: Fix moving placed Standup Banks & add /n multi-line labels"')


if __name__ == "__main__":
    main()