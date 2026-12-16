#!/usr/bin/env python3
"""
v3.0.1 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.0.0:
  1. Adds slingshot triangle corner & body dragging to js/ui/tableEditor.js so
     reshaping or moving a red slingshot automatically moves its attached back
     and bottom wall lines along with it.
  2. Draws orange draggable corner handles on slingshot triangles in Edit Mode.
  3. Updates reloadGeometry() in js/engine/physics.js to live-sync slingshots.
  4. Bumps the version badge and cache-busting query params to v3.0.1.

Usage:
  python3 patch_v301.py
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
    p.write_text(content, encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.0.1."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.0.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.0.1", html)
    write_text("index.html", html)


def patch_physics_js() -> None:
    """Ensure reloadGeometry() in physics.js live-syncs slingshots."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    reload_fn = r"""  // Live-sync edited geometry from the Visual Table Editor without resetting active ball
  function reloadGeometry(nextTable) {
    table = nextTable;
    const g = table.geometry;
    posts.length = 0;
    wallSegments.length = 0;
    popBumpers.length = 0;
    slingshots.length = 0;
    dropTargets.length = 0;
    rolloverLanes.length = 0;
    outlanes.length = 0;
    starTargets.length = 0;

    for (const p of (g.posts || [])) posts.push({ ...p });
    for (const seg of (g.wallSegments || [])) wallSegments.push({ ...seg });
    for (const pb of (g.popBumpers || [])) popBumpers.push({ ...pb, flash: 0 });
    for (const sl of (g.slingshots || [])) slingshots.push({ ...sl, flash: 0, cooldown: 0 });
    for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });
    for (const rl of (g.rolloverLanes || [])) rolloverLanes.push({ ...rl, flash: 0, cooldown: 0 });
    for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });
    for (const st of (g.starTargets || [])) starTargets.push({ ...st, flash: 0, cooldown: 0 });
    if (g.saucer) saucer = { ...g.saucer, holdTimer: 0, cooldown: 0, flash: 0 };
    if (g.spinner) spinner = { ...g.spinner, angle: 0, spinVel: 0, accum: 0, cooldown: 0, flash: 0 };
  }"""

    if "function reloadGeometry" not in code:
        code = code.replace("  function resetBalls() {", reload_fn + "\n\n  function resetBalls() {", 1)
        code = code.replace("loadTable,", "loadTable,\n    reloadGeometry,", 1)
    else:
        code, count = re.subn(
            r"  // Live-sync edited geometry[\s\S]*?function reloadGeometry\(nextTable\) \{[\s\S]*?\n  \}",
            reload_fn,
            code,
            count=1,
        )
        if count == 0:
            print("  [WARN] Could not replace reloadGeometry() in physics.js", file=sys.stderr)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Add slingshot corner/body dragging, attached wall syncing, and orange handles."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add pointInTriangle helper right after distToSegment
    if "function pointInTriangle" not in code:
        tri_helper = """
function pointInTriangle(px, py, ax, ay, bx, by, cx, cy) {
  const d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by);
  const d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy);
  const d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay);
  const hasNeg = (d1 < 0) || (d2 < 0) || (d3 < 0);
  const hasPos = (d1 > 0) || (d2 > 0) || (d3 > 0);
  return !(hasNeg && hasPos);
}
"""
        code = code.replace(
            "export function createTableEditor({",
            tri_helper + "\nexport function createTableEditor({",
            1,
        )

    # 2. Add slingshot corner hit-testing (highest priority before wall endpoints)
    if "kind: 'slingCorner'" not in code:
        sling_corners_hit = """    // 0. Slingshot Triangle Corners (highest priority so triangle + attached walls move together)
    const slings = g.slingshots || [];
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (Math.hypot(pt.x - sl.ax, pt.y - sl.ay) <= 12) return { kind: 'slingCorner', index: i, corner: 'a' };
      if (Math.hypot(pt.x - sl.bx, pt.y - sl.by) <= 12) return { kind: 'slingCorner', index: i, corner: 'b' };
      if (Math.hypot(pt.x - sl.cx, pt.y - sl.cy) <= 12) return { kind: 'slingCorner', index: i, corner: 'c' };
    }

    // 1. Wall line endpoints"""
        code = code.replace("    // 1. Wall line endpoints", sling_corners_hit, 1)

    # 3. Add slingshot interior hit-testing & moveAttachedWalls helper at end of hitTest()
    if "function moveAttachedWalls" not in code:
        sling_body_and_helper = """    // 9. Slingshot Triangle Interior (drag whole slingshot + attached back walls)
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (pointInTriangle(pt.x, pt.y, sl.ax, sl.ay, sl.bx, sl.by, sl.cx, sl.cy)) {
        return { kind: 'slingBody', index: i };
      }
    }

    return null;
  }

  function moveAttachedWalls(g, oldX, oldY, newX, newY) {
    for (const w of (g.wallSegments || [])) {
      if (Math.hypot(w.x1 - oldX, w.y1 - oldY) <= 3.5) {
        w.x1 = newX;
        w.y1 = newY;
      }
      if (Math.hypot(w.x2 - oldX, w.y2 - oldY) <= 3.5) {
        w.x2 = newX;
        w.y2 = newY;
      }
    }
  }"""
        code = re.sub(
            r"    return null;\n  \}",
            sling_body_and_helper,
            code,
            count=1,
        )

    # 4. Allow deleting slingshots in Delete tool
    if "hit.kind === 'slingBody'" not in code:
        code = code.replace(
            "else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);",
            "else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);\n      else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);",
            1,
        )

    # 5. Track last pointer coordinates when dragging a whole slingshot body
    if "dragging = { ...hit, lastX: pt.x" not in code:
        code = code.replace(
            "    if (hit.kind === 'wallLine') {\n      const w = g.wallSegments[hit.index];\n      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };\n    } else {",
            "    if (hit.kind === 'wallLine') {\n      const w = g.wallSegments[hit.index];\n      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };\n    } else if (hit.kind === 'slingBody') {\n      const sl = g.slingshots[hit.index];\n      dragging = { ...hit, lastX: pt.x, lastY: pt.y, orig: { ...sl } };\n    } else {",
            1,
        )

    # 6. Update onPointerMove to move slingshot corners/body + attached walls
    if "dragging.kind === 'slingCorner'" not in code:
        sling_drag_code = """    if (dragging.kind === 'slingCorner') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const xKey = `${dragging.corner}x`;
        const yKey = `${dragging.corner}y`;
        const oldX = sl[xKey];
        const oldY = sl[yKey];
        sl[xKey] = c.x;
        sl[yKey] = c.y;
        moveAttachedWalls(g, oldX, oldY, c.x, c.y);
      }
    } else if (dragging.kind === 'slingBody') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const dx = Math.round(pt.x - dragging.lastX);
        const dy = Math.round(pt.y - dragging.lastY);
        if (dx !== 0 || dy !== 0) {
          dragging.lastX += dx;
          dragging.lastY += dy;
          const oldA = [sl.ax, sl.ay];
          const oldB = [sl.bx, sl.by];
          const oldC = [sl.cx, sl.cy];
          sl.ax += dx; sl.ay += dy;
          sl.bx += dx; sl.by += dy;
          sl.cx += dx; sl.cy += dy;
          moveAttachedWalls(g, oldA[0], oldA[1], sl.ax, sl.ay);
          moveAttachedWalls(g, oldB[0], oldB[1], sl.bx, sl.by);
          moveAttachedWalls(g, oldC[0], oldC[1], sl.cx, sl.cy);
        }
      }
    } else if (dragging.kind === 'post') {"""
        code = code.replace("    if (dragging.kind === 'post') {", sling_drag_code, 1)

    # 7. Draw orange draggable corner handles on slingshot triangles
    if "Slingshot triangle draggable corner handles" not in code:
        sling_handles_draw = """    // Slingshot triangle draggable corner handles
    for (let i = 0; i < (g.slingshots || []).length; i++) {
      const sl = g.slingshots[i];
      const isSel = selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(sl.ax, sl.ay);
        ctx.lineTo(sl.bx, sl.by);
        ctx.lineTo(sl.cx, sl.cy);
        ctx.closePath();
        ctx.stroke();
      }
      for (const [sx, sy] of [[sl.ax, sl.ay], [sl.bx, sl.by], [sl.cx, sl.cy]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ff7b47';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }
"""
        wall_end_anchor = """      for (const [ex, ey] of [[w.x1, w.y1], [w.x2, w.y2]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ffcf54';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(ex, ey, 4.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }"""
        if wall_end_anchor in code:
            code = code.replace(wall_end_anchor, wall_end_anchor + "\n\n" + sling_handles_draw, 1)
        else:
            print("  [WARN] Could not locate wall handle draw loop in tableEditor.js", file=sys.stderr)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.0.1 — Editable Slingshots & Attached Walls in Table Editor...")
    patch_index_html()
    patch_physics_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.0.1! Now run:")
    print('  ./Deploy.sh push "v3.0.1: Make slingshot triangles and attached walls move together in Table Editor"')


if __name__ == "__main__":
    main()