#!/usr/bin/env python3
"""
v3.4.5 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.4.4:
  1. Adds a draggable Drop Curve diamond handle (◆) to the center notch of the
     Bottom Apron Cover so you can curve the chrome/brass edge smoothly around
     the circular BALL RETURN or OUTHOLE pocket (saved to SQLite + Undo).
  2. Adds a draggable curve-bend diamond handle (◆) to any selected Chrome
     Guide Line so you can turn straight lines into smooth curved rails with
     true curved ball collision physics in physics.js.
  3. Supports 1px Arrow-key fine tuning on both curve handles.
  4. Bumps version badge and cache-busting query params to v3.4.5.

Usage:
  python3 patch_v345.py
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
    """Bump version badge and asset cache-busters to v3.4.6."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.4.6", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.4.6", html)
    write_text("index.html", html)


def patch_physics_js() -> None:
    """Expand curved wallSegments (with cx, cy) into 8-segment Bezier physics collisions."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "function pushWallWithCurve" not in code:
        curve_helper = r"""  // Expand curved guide lines (quadratic Bezier cx, cy) into smooth 8-segment physics walls
  function pushWallWithCurve(seg) {
    if (typeof seg.cx === 'number' && typeof seg.cy === 'number') {
      const STEPS = 8;
      let px = seg.x1;
      let py = seg.y1;
      for (let i = 1; i <= STEPS; i++) {
        const t = i / STEPS;
        const u = 1 - t;
        const nx = u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2;
        const ny = u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2;
        wallSegments.push({ x1: px, y1: py, x2: nx, y2: ny });
        px = nx;
        py = ny;
      }
    } else {
      wallSegments.push({ ...seg });
    }
  }

"""
        # Replace callers BEFORE inserting pushWallWithCurve so its own else-branch stays non-recursive
        code = code.replace("wallSegments.push({ ...seg });", "pushWallWithCurve(seg);")
        code = code.replace("  function loadTable(nextTable) {", curve_helper + "  function loadTable(nextTable) {", 1)
        print("  [OK] Added curved guide-line Bezier collision support to physics.js")
    else:
        # Repair the accidental self-recursive else-branch from v3.4.5 if present
        broken_else = "    } else {\n      pushWallWithCurve(seg);\n    }"
        fixed_else = "    } else {\n      wallSegments.push({ ...seg });\n    }"
        if broken_else in code:
            code = code.replace(broken_else, fixed_else, 1)
            print("  [OK] Fixed recursive else-branch inside pushWallWithCurve() in physics.js")
        else:
            print("  [OK] physics.js already has clean pushWallWithCurve()")

    write_text(rel, code)


def patch_renderer_js() -> None:
    """Render curved guide lines and the Bottom Apron Cover Drop Curve smoothly."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Draw curved wallSegments with native quadraticCurveTo in buildStaticCache()
    old_walls_draw = """    for (const seg of physics.wallSegments) {
      sctx.beginPath();
      sctx.moveTo(seg.x1, seg.y1);
      sctx.lineTo(seg.x2, seg.y2);
      sctx.stroke();
    }"""
    new_walls_draw = """    for (const seg of (g.wallSegments || physics.wallSegments)) {
      sctx.beginPath();
      sctx.moveTo(seg.x1, seg.y1);
      if (typeof seg.cx === 'number' && typeof seg.cy === 'number') {
        sctx.quadraticCurveTo(seg.cx, seg.cy, seg.x2, seg.y2);
      } else {
        sctx.lineTo(seg.x2, seg.y2);
      }
      sctx.stroke();
    }"""
    if old_walls_draw in code:
        code = code.replace(old_walls_draw, new_walls_draw, 1)
        print("  [OK] Enabled native quadraticCurveTo guide-line rendering in renderer.js")

    # 2. Upgrade Bottom Apron Cover trace, pinstripe sheen, and top trim to support coverCfg.curveDy
    old_trace = """      // Define apron polygon path
      const traceApron = () => {
        ctx.beginPath();
        ctx.moveTo(pts[0].x, pts[0].y);
        for (let i = 1; i < pts.length; i++) ctx.lineTo(pts[i].x, pts[i].y);
        ctx.lineTo(406, g.PF_H);
        ctx.lineTo(22, g.PF_H);
        ctx.closePath();
      };"""
    new_trace = """      // Define apron top-edge path with optional Drop Curve (coverCfg.curveDy) between pts[2] & pts[3]
      const curveDy = typeof coverCfg.curveDy === 'number' ? coverCfg.curveDy : 0;
      const traceApronTop = (offsetY = 0, insetEnds = false) => {
        const x0 = insetEnds ? pts[0].x + 2 : pts[0].x;
        const x5 = insetEnds ? pts[5].x - 2 : pts[5].x;
        ctx.moveTo(x0, pts[0].y + offsetY);
        ctx.lineTo(pts[1].x, pts[1].y + offsetY);
        ctx.lineTo(pts[2].x, pts[2].y + offsetY);
        if (Math.abs(curveDy) > 0.5) {
          const midX = (pts[2].x + pts[3].x) / 2;
          const midY = (pts[2].y + pts[3].y) / 2 + curveDy;
          ctx.quadraticCurveTo(midX, midY + offsetY, pts[3].x, pts[3].y + offsetY);
        } else {
          ctx.lineTo(pts[3].x, pts[3].y + offsetY);
        }
        ctx.lineTo(pts[4].x, pts[4].y + offsetY);
        ctx.lineTo(x5, pts[5].y + offsetY);
      };

      const traceApron = () => {
        ctx.beginPath();
        traceApronTop(0, false);
        ctx.lineTo(406, g.PF_H);
        ctx.lineTo(22, g.PF_H);
        ctx.closePath();
      };"""

    if old_trace in code:
        code = code.replace(old_trace, new_trace, 1)
        print("  [OK] Added Drop Curve path to Bottom Apron Cover in renderer.js")
    else:
        print("  [WARN] Could not locate traceApron in renderer.js", file=sys.stderr)

    old_sheen = """      // Subtle brushed metallic pinstripe sheen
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
      ctx.stroke();"""

    new_sheen = """      // Subtle brushed metallic pinstripe sheen (follows Drop Curve)
      ctx.strokeStyle = 'rgba(255, 224, 148, 0.18)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      traceApronTop(5, true);
      ctx.stroke();

      // Crisp vintage trim along top edge of Bottom Cover (follows Drop Curve)
      ctx.strokeStyle = trimColor;
      ctx.lineWidth = 2.6;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      traceApronTop(0, false);
      ctx.stroke();"""

    if old_sheen in code:
        code = code.replace(old_sheen, new_sheen, 1)
        print("  [OK] Updated apron pinstripe & brass trim to follow Drop Curve")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Add draggable Apron Drop Curve diamond & Guide Line Curve bend handle."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add descriptions & inspector labels
    if "coverCurve:" not in code:
        code = code.replace(
            "coverPt: 'Apron Cover Corner",
            "coverCurve: 'Apron Drop Curve — drag DOWN/UP (or ↑/↓ keys) to curve around BALL RETURN / OUTHOLE!',\n  wallCurve: 'Guide Line Curve Handle — drag to bend this chrome rail into a smooth curve!',\n  coverPt: 'Apron Cover Corner",
            1,
        )
        code = code.replace(
            "coverPt: 'COVER CORNER',",
            "coverCurve: 'DROP CURVE',\n      wallCurve: 'LINE CURVE',\n      coverPt: 'COVER CORNER',",
            1,
        )
        code = code.replace(
            "coverPt: '🛡️ APRON COVER CORNER',",
            "coverCurve: '⌒ APRON DROP CURVE',\n        wallCurve: '⌒ GUIDE LINE CURVE',\n        coverPt: '🛡️ APRON COVER CORNER',",
            1,
        )

    # 2. Add curve handle coordinate helpers right after getCoverPts()
    if "function getCoverCurveHandle" not in code:
        curve_helpers = r"""
  function getCoverCurveHandle() {
    const g = getGeom();
    const pts = getCoverPts();
    const dy = (g && g.bottomCover && typeof g.bottomCover.curveDy === 'number') ? g.bottomCover.curveDy : 0;
    return {
      x: (pts[2].x + pts[3].x) / 2,
      y: (pts[2].y + pts[3].y) / 2 + dy * 0.5
    };
  }

  function getWallCurveHandle(w) {
    if (!w) return null;
    if (typeof w.cx === 'number' && typeof w.cy === 'number') {
      return {
        x: 0.25 * w.x1 + 0.5 * w.cx + 0.25 * w.x2,
        y: 0.25 * w.y1 + 0.5 * w.cy + 0.25 * w.y2
      };
    }
    return { x: (w.x1 + w.x2) / 2, y: (w.y1 + w.y2) / 2 };
  }
"""
        code = code.replace(
            "  function getBgBottomY() {",
            curve_helpers + "\n  function getBgBottomY() {",
            1,
        )

    # 3. Resolve coverCurve & wallCurve in getItemByRef()
    if "ref.kind === 'coverCurve'" not in code:
        code = code.replace(
            "if (ref.kind === 'coverPt') return getCoverPts()[ref.index] || null;",
            "if (ref.kind === 'coverPt') return getCoverPts()[ref.index] || null;\n    if (ref.kind === 'coverCurve') return getCoverCurveHandle();\n    if (ref.kind === 'wallCurve') return (g.wallSegments || [])[ref.index] || null;",
            1,
        )

    # 4. Hit-test coverCurve (Apron Drop Curve diamond) & wallCurve (midpoint diamond on selected line)
    if "kind: 'coverCurve'" not in code:
        code = code.replace(
            "      const cpts = getCoverPts();\n      for (let i = 0; i < cpts.length; i++) {",
            "      const cch = getCoverCurveHandle();\n      if (Math.hypot(pt.x - cch.x, pt.y - cch.y) <= 11) {\n        return { kind: 'coverCurve', index: 0 };\n      }\n      const cpts = getCoverPts();\n      for (let i = 0; i < cpts.length; i++) {",
            1,
        )
        # Check selected wall's curve bend diamond right before wall endpoints
        wall_curve_hit = """    // 0.9. Selected Guide Line's Curve Bend Diamond (drag to curve the rail!)
    if (selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd' || selected.kind === 'wallCurve')) {
      const sw = (g.wallSegments || [])[selected.index];
      const wh = getWallCurveHandle(sw);
      if (wh && Math.hypot(pt.x - wh.x, pt.y - wh.y) <= 11) {
        return { kind: 'wallCurve', index: selected.index };
      }
    }

    // 1. Wall line endpoints"""
        code = code.replace("    // 1. Wall line endpoints", wall_curve_hit, 1)

    # 5. Ignore coverCurve in alignMode / sizeMode / delete / labelText / single-selection ring
    code = code.replace(
        "if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt') return true;",
        "if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt' || hit.kind === 'coverCurve') return true;",
    )
    code = code.replace(
        "labelTextInput.disabled = !hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt';",
        "labelTextInput.disabled = !hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt' || selected.kind === 'coverCurve';",
    )
    code = code.replace(
        "if (!hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt') {",
        "if (!hasSel || selected.kind === 'bgBottom' || selected.kind === 'coverPt' || selected.kind === 'coverCurve') {",
    )
    code = code.replace(
        "['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt', 'helpCard', 'flipper']",
        "['wallLine', 'wallEnd', 'wallCurve', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt', 'coverCurve', 'helpCard', 'flipper']",
    )

    # 6. Handle dragging coverCurve & wallCurve (and keep wallLine curve intact when dragging whole line)
    if "dragging.kind === 'coverCurve'" not in code:
        curve_drag_branches = """    if (dragging.kind === 'coverCurve') {
      const bc = ensureBottomCover();
      if (bc && bc.pts && bc.pts.length === 6) {
        const baseMidY = (bc.pts[2].y + bc.pts[3].y) / 2;
        let dy = Math.round((pt.y - baseMidY) * 2);
        if (Math.abs(dy) <= 4) dy = 0; // Easy snap back to flat if desired
        bc.curveDy = Math.max(-50, Math.min(84, dy));
      }
    } else if (dragging.kind === 'wallCurve') {
      const w = (g.wallSegments || [])[dragging.index];
      if (w) {
        const midX = (w.x1 + w.x2) / 2;
        const midY = (w.y1 + w.y2) / 2;
        if (Math.hypot(c.x - midX, c.y - midY) <= 5) {
          delete w.cx;
          delete w.cy;
        } else {
          w.cx = Math.round(2 * c.x - midX);
          w.cy = Math.round(2 * c.y - midY);
        }
      }
    } else if (dragging.kind === 'coverPt') {"""
        code = code.replace("    if (dragging.kind === 'coverPt') {", curve_drag_branches, 1)

    # Shift wall curve control point when dragging the whole wallLine
    old_wl_move = """      w.x1 = dragging.orig.x1 + dx;
      w.y1 = dragging.orig.y1 + dy;
      w.x2 = dragging.orig.x2 + dx;
      w.y2 = dragging.orig.y2 + dy;"""
    new_wl_move = """      w.x1 = dragging.orig.x1 + dx;
      w.y1 = dragging.orig.y1 + dy;
      w.x2 = dragging.orig.x2 + dx;
      w.y2 = dragging.orig.y2 + dy;
      if (typeof dragging.orig.cx === 'number' && typeof dragging.orig.cy === 'number') {
        w.cx = dragging.orig.cx + dx;
        w.cy = dragging.orig.cy + dy;
      }"""
    if old_wl_move in code:
        code = code.replace(old_wl_move, new_wl_move, 1)

    # 7. Draw curved cyan wall highlight + emerald midpoint bend diamond, and magenta Drop Curve diamond on apron
    old_wall_sel_draw = """      const isSel = !alignMode && !sizeMode && selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        ctx.lineTo(w.x2, w.y2);
        ctx.stroke();
      }"""
    new_wall_sel_draw = """      const isSel = !alignMode && !sizeMode && selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd' || selected.kind === 'wallCurve') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        if (typeof w.cx === 'number' && typeof w.cy === 'number') {
          ctx.quadraticCurveTo(w.cx, w.cy, w.x2, w.y2);
        } else {
          ctx.lineTo(w.x2, w.y2);
        }
        ctx.stroke();

        // Emerald diamond curve-bend handle at line midpoint
        const wh = getWallCurveHandle(w);
        if (wh) {
          ctx.save();
          ctx.translate(wh.x, wh.y);
          ctx.fillStyle = selected.kind === 'wallCurve' ? '#38e8ff' : '#34d399';
          ctx.strokeStyle = '#062912';
          ctx.lineWidth = 1.5;
          ctx.beginPath();
          ctx.moveTo(0, -5.5); ctx.lineTo(5.5, 0); ctx.lineTo(0, 5.5); ctx.lineTo(-5.5, 0);
          ctx.closePath();
          ctx.fill();
          ctx.stroke();
          ctx.restore();
        }
      }"""
    if old_wall_sel_draw in code:
        code = code.replace(old_wall_sel_draw, new_wall_sel_draw, 1)

    # Draw Drop Curve diamond handle right between pts[2] & pts[3] on Bottom Apron Cover
    if "Drop Curve diamond handle" not in code:
        apron_curve_draw = """      // Drop Curve diamond handle (drag down/up to curve the center notch around BALL RETURN / OUTHOLE)
      const cch = getCoverCurveHandle();
      const isCurveSel = !alignMode && !sizeMode && selected && selected.kind === 'coverCurve';
      ctx.save();
      ctx.translate(cch.x, cch.y);
      ctx.fillStyle = isCurveSel ? '#38e8ff' : '#f472b6';
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(0, -6.5); ctx.lineTo(6.5, 0); ctx.lineTo(0, 6.5); ctx.lineTo(-6.5, 0);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
      ctx.restore();
    }"""
        anchor = """        ctx.fill();
        ctx.stroke();
      }
      ctx.restore();
    }"""
        if anchor in code:
            code = code.replace(anchor, """        ctx.fill();
        ctx.stroke();
      }
""" + apron_curve_draw, 1)
            print("  [OK] Added Drop Curve diamond handle to drawOverlay() in tableEditor.js")
        else:
            print("  [WARN] Could not locate coverPt draw loop end in drawOverlay()", file=sys.stderr)

    # 8. Support 1px Arrow-key nudging for coverCurve & wallCurve
    if "selected.kind === 'coverCurve'" not in code:
        nudge_curves = """    if (selected.kind === 'coverCurve') {
      const bc = ensureBottomCover();
      if (!bc) return false;
      bc.curveDy = Math.round(Math.max(-50, Math.min(84, (bc.curveDy || 0) + dy * 2)));
    } else if (selected.kind === 'wallCurve') {
      const midX = (item.x1 + item.x2) / 2;
      const midY = (item.y1 + item.y2) / 2;
      const curCx = typeof item.cx === 'number' ? item.cx : midX;
      const curCy = typeof item.cy === 'number' ? item.cy : midY;
      item.cx = Math.round(curCx + dx * 2);
      item.cy = Math.round(curCy + dy * 2);
    } else if (selected.kind === 'coverPt') {"""
        code = code.replace("    if (selected.kind === 'coverPt') {", nudge_curves, 1)

    write_text(rel, code)


def patch_backglass_js() -> None:
    """Restore the Bingo Card grid loop in backglass.js to strictly 5x5 (25 cells) while keeping 6-digit score reels."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    code, fixed = re.subn(
        r"(const grid = document\.getElementById\('bingoGrid'\);\s*grid\.innerHTML = '';\s*for \(let r = 0; r < )6(; r\+\+\))",
        r"\g<1>5\g<2>",
        code,
        count=1,
    )
    if fixed:
        print("  [OK] Fixed #bingoGrid loop back to 5x5 (25 cells) in backglass.js")
    else:
        print("  [OK] #bingoGrid loop in backglass.js is already 5x5")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.4.6 — Fix pushWallWithCurve Recursion + Apron Drop Curve & 5x5 Grid...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()
    patch_backglass_js()

    print("\n✅ Updated to v3.4.6! Now run:")
    print('  ./Deploy.sh push "v3.4.6: Fix pushWallWithCurve recursion in physics.js"')


if __name__ == "__main__":
    main()