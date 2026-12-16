#!/usr/bin/env python3
"""
v3.3.7 Standalone Patcher for BingoPinball (Modular www/ version).

Upgrades the Bottom Apron Cover Plate from vertical-only to a fully reshapable
6-point polygon in the Visual Table Editor:
  1. Adds 6 draggable purple corner handles along the top brass edge of the
     Bottom Apron Cover (left/right outer edges, left/right shoulders, and
     center outhole notch corners) so you can sculpt it to hug any drain rail.
  2. Keeps the center ↕ COVER pill handle to slide the entire apron up/down.
  3. Defaults to a clean fit hugging the angled drain rails & outhole, while
     staying backwards-compatible with any existing v3.3.6 SQLite saves.
  4. Persists the exact 6-point apron shape into SQLite on SAVE / SAVE AS.

Usage:
  python3 patch_v337.py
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
    """Bump version badge and asset cache-busters to v3.3.7."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.7", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.7", html)
    write_text("index.html", html)


NEW_BOTTOM_COVER_DRAW_JS = r'''
    // Bottom Apron Cover Plate (6-point reshapable polygon ON TOP of background art, UNDERNEATH Help Cards)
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
          // Default tight fit hugging the angled drain rails & outhole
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

      const topY = Math.min(...pts.map(p => p.y));
      const accentGold = table.customTheme?.accent || '#e5bd62';

      ctx.save();
      const apronGrad = ctx.createLinearGradient(0, topY, 0, g.PF_H);
      apronGrad.addColorStop(0, '#3a1612');
      apronGrad.addColorStop(0.45, '#240d0a');
      apronGrad.addColorStop(1, '#140705');
      ctx.fillStyle = apronGrad;

      ctx.beginPath();
      ctx.moveTo(pts[0].x, pts[0].y);
      for (let i = 1; i < pts.length; i++) {
        ctx.lineTo(pts[i].x, pts[i].y);
      }
      ctx.lineTo(406, g.PF_H);
      ctx.lineTo(22, g.PF_H);
      ctx.closePath();
      ctx.fill();

      // Subtle brushed metallic pinstripe sheen
      ctx.strokeStyle = 'rgba(255, 224, 148, 0.14)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(pts[0].x + 2, pts[0].y + 5);
      for (let i = 1; i < pts.length; i++) {
        const ox = i === pts.length - 1 ? -2 : 0;
        ctx.lineTo(pts[i].x + ox, pts[i].y + 5);
      }
      ctx.stroke();

      // Crisp vintage brass trim along top edge of Bottom Cover
      ctx.strokeStyle = accentGold;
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
        ctx.fillStyle = '#f2cf78';
        ctx.beginPath();
        ctx.arc(rx, ry, 2.3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
'''


def patch_renderer_js() -> None:
    """Replace the Bottom Apron Cover block in renderer.js with the 6-point reshapable version."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    pattern = re.compile(
        r"    // Bottom Apron Cover Plate[\s\S]*?ctx\.restore\(\);\n    \}",
        re.MULTILINE,
    )
    if pattern.search(code):
        code = pattern.sub(NEW_BOTTOM_COVER_DRAW_JS.strip("\n"), code, count=1)
        print("  [OK] Upgraded Bottom Apron Cover renderer to 6-point polygon in renderer.js")
    else:
        anchor = "    for (const card of physics.apronCards) {"
        if anchor in code:
            code = code.replace(anchor, NEW_BOTTOM_COVER_DRAW_JS.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Injected 6-point Bottom Apron Cover renderer into renderer.js")
        else:
            print("  [ERROR] Could not locate Bottom Apron Cover or apronCards anchor in renderer.js", file=sys.stderr)
            sys.exit(1)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Add 6 draggable corner handles for the Bottom Apron Cover in tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add coverPt description & labels
    if "coverPt:" not in code:
        code = code.replace(
            "bgBottom: 'Bottom Apron Cover",
            "coverPt: 'Apron Cover Corner — drag to sculpt the brass edge around your drain rails & outhole!',\n  bgBottom: 'Bottom Apron Cover",
            1,
        )
        code = code.replace(
            "bgBottom: 'BOTTOM COVER'",
            "coverPt: 'COVER CORNER',\n      bgBottom: 'BOTTOM COVER'",
            1,
        )
        code = code.replace(
            "bgBottom: '🛡️ BOTTOM APRON COVER'",
            "coverPt: '🛡️ APRON COVER CORNER',\n        bgBottom: '🛡️ BOTTOM APRON COVER'",
            1,
        )

    # 2. Upgrade ensureBottomCover() & getBgBottomY() to manage the 6-point pts array
    old_ensure_re = re.compile(
        r"  function ensureBottomCover\(\) \{[\s\S]*?  function getBgBottomY\(\) \{[\s\S]*?\n  \}"
    )
    new_ensure_block = r"""  function defaultCoverPts(baseY = null) {
    if (typeof baseY === 'number') {
      const notchY = Math.max(baseY + 42, 712);
      const shoulderY = Math.min(baseY + 26, notchY - 6);
      return [
        { x: 22, y: baseY },
        { x: 126, y: shoulderY },
        { x: 192, y: notchY },
        { x: 236, y: notchY },
        { x: 302, y: shoulderY },
        { x: 406, y: baseY }
      ];
    }
    return [
      { x: 22, y: 604 },
      { x: 122, y: 670 },
      { x: 192, y: 712 },
      { x: 236, y: 712 },
      { x: 306, y: 670 },
      { x: 406, y: 604 }
    ];
  }

  function ensureBottomCover() {
    const g = getGeom();
    if (!g) return null;
    if (!g.bottomCover || typeof g.bottomCover !== 'object') {
      g.bottomCover = { enabled: true, pts: defaultCoverPts() };
    }
    if (!Array.isArray(g.bottomCover.pts) || g.bottomCover.pts.length !== 6) {
      g.bottomCover.pts = defaultCoverPts(typeof g.bottomCover.y === 'number' ? g.bottomCover.y : null);
    }
    return g.bottomCover;
  }

  function getCoverPts() {
    const g = getGeom();
    if (!g) return defaultCoverPts();
    if (g.bottomCover && Array.isArray(g.bottomCover.pts) && g.bottomCover.pts.length === 6) {
      return g.bottomCover.pts;
    }
    return defaultCoverPts(g.bottomCover && typeof g.bottomCover.y === 'number' ? g.bottomCover.y : null);
  }

  function getBgBottomY() {
    const pts = getCoverPts();
    return Math.round((pts[2].y + pts[3].y) / 2);
  }"""

    if old_ensure_re.search(code):
        code = old_ensure_re.sub(new_ensure_block, code, count=1)
        print("  [OK] Upgraded ensureBottomCover() to 6-point geometry in tableEditor.js")
    else:
        print("  [WARN] Could not locate ensureBottomCover() in tableEditor.js", file=sys.stderr)

    # 3. Allow getItemByRef() to resolve coverPt
    if "if (ref.kind === 'coverPt')" not in code:
        code = code.replace(
            "if (ref.kind === 'bgBottom') return { y: getBgBottomY(), isBgBottom: true };",
            "if (ref.kind === 'bgBottom') return { y: getBgBottomY(), isBgBottom: true };\n    if (ref.kind === 'coverPt') return getCoverPts()[ref.index] || null;",
            1,
        )

    # 4. Add coverPt corner hit-testing in hitTest(pt) right before slingshot corners
    if "kind: 'coverPt'" not in code:
        cover_hit_block = """    // -1. Bottom Apron Cover 6 Corner Handles (highest priority when cover is visible)
    const covEnabled = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covEnabled) {
      const cpts = getCoverPts();
      for (let i = 0; i < cpts.length; i++) {
        if (Math.hypot(pt.x - cpts[i].x, pt.y - cpts[i].y) <= 11) {
          return { kind: 'coverPt', index: i };
        }
      }
    }

    // 0. Slingshot Triangle Corners"""
        code = code.replace("    // 0. Slingshot Triangle Corners", cover_hit_block, 1)

    # 5. Ignore coverPt in alignMode / sizeMode / delete / single-selection ring
    code = code.replace(
        "if (!hit || hit.kind === 'bgBottom') return true;",
        "if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt') return true;",
    )
    code = code.replace(
        "labelTextInput.disabled = !hasSel || selected.kind === 'bgBottom';",
        "labelTextInput.disabled = !hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt';",
    )
    code = code.replace(
        "if (!hasSel || selected.kind === 'bgBottom') {",
        "if (!hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt') {",
    )
    code = code.replace(
        "['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom']",
        "['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt']",
    )

    # 6. Track startY & original pts when dragging the whole cover (bgBottom)
    if "hit.kind === 'bgBottom'" not in code:
        code = code.replace(
            "    if (hit.kind === 'wallLine') {",
            "    if (hit.kind === 'bgBottom') {\n      const bc = ensureBottomCover();\n      dragging = { ...hit, startY: pt.y, origPts: bc.pts.map(p => ({ ...p })) };\n    } else if (hit.kind === 'wallLine') {",
            1,
        )

    # 7. Update onPointerMove() for both coverPt (reshape corner) and bgBottom (slide whole cover up/down)
    old_bg_drag = """    if (dragging.kind === 'bgBottom') {
      const bc = ensureBottomCover();
      if (bc) { bc.enabled = true; bc.y = Math.round(Math.max(590, Math.min(736, pt.y))); }"""
    new_bg_drag = """    if (dragging.kind === 'coverPt') {
      const bc = ensureBottomCover();
      if (bc && bc.pts[dragging.index]) {
        const idx = dragging.index;
        const ny = Math.round(Math.max(540, Math.min(752, pt.y)));
        bc.pts[idx].y = ny;
        // Outer left (0) and outer right (5) stay anchored to the cabinet walls; inner 4 corners move freely in X & Y
        if (idx === 0) bc.pts[idx].x = 22;
        else if (idx === 5) bc.pts[idx].x = 406;
        else bc.pts[idx].x = Math.round(Math.max(30, Math.min(398, pt.x)));
      }
    } else if (dragging.kind === 'bgBottom') {
      const bc = ensureBottomCover();
      if (bc && dragging.origPts) {
        const dy = Math.round(pt.y - dragging.startY);
        const minOrig = Math.min(...dragging.origPts.map(p => p.y));
        const maxOrig = Math.max(...dragging.origPts.map(p => p.y));
        const clampedDy = Math.max(540 - minOrig, Math.min(754 - maxOrig, dy));
        bc.enabled = true;
        bc.pts = dragging.origPts.map(p => ({ x: p.x, y: p.y + clampedDy }));
      }"""
    if old_bg_drag in code:
        code = code.replace(old_bg_drag, new_bg_drag, 1)
        print("  [OK] Added coverPt corner dragging & 6-point slide in onPointerMove()")
    else:
        print("  [WARN] Could not locate bgBottom drag branch in tableEditor.js", file=sys.stderr)

    # 8. Draw the 6 draggable purple corner handles along the apron brass edge in drawOverlay()
    if "Bottom Apron Cover 6 draggable corner handles" not in code:
        cover_handles_draw = """    // Bottom Apron Cover 6 draggable corner handles (reshape to match any drain rails!)
    const covOnNow = !(g.bottomCover && g.bottomCover.enabled === false);
    if (covOnNow) {
      const cpts = getCoverPts();
      ctx.save();
      for (let i = 0; i < cpts.length; i++) {
        const cp = cpts[i];
        const isPtSel = !alignMode && !sizeMode && selected && selected.kind === 'coverPt' && selected.index === i;
        ctx.fillStyle = isPtSel ? '#38e8ff' : '#d946ef';
        ctx.strokeStyle = '#faf5ff';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(cp.x, cp.y, isPtSel ? 6.2 : 5.2, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }

    // Draggable Background Bottom Boundary Line"""
        code = code.replace("    // Draggable Background Bottom Boundary Line", cover_handles_draw, 1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.7 — Fully Reshapable 6-Point Bottom Apron Cover...")
    patch_index_html()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.3.7! Now run:")
    print('  ./Deploy.sh push "v3.3.7: Make Bottom Apron Cover fully reshapable with 6 corner handles"')


if __name__ == "__main__":
    main()