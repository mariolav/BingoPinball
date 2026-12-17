#!/usr/bin/env python3
"""
v3.6.5 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.3 or v3.6.4 (100% standalone, idempotent):
  1. Silences the 〰️ SPRING toggle button completely (removes the harsh
     square-wave amp-pop click).
  2. Fixes the 〰️ SPRING: ON / OFF toggle in js/ui/tableEditor.js so clicking
     it reliably flips item.isSpring, updates the button label/color, and
     redraws the playfield immediately (with full Undo & SQLite persistence).
  3. Installs/verifies Bally SP-112A coiled steel extension spring rendering
     in js/engine/renderer.js (supports both straight and curved guide lines)
     and lively spring-rail bounce physics in js/engine/physics.js.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.6.5.

Usage:
  python3 patch_v365.py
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
    """Bump version to v3.6.5 and ensure #edToggleSpringBtn exists in #tableEditorBar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.5", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.5", html)

    if 'id="edToggleSpringBtn"' not in html:
        spring_btn = (
            '\n            <button type="button" id="edToggleSpringBtn" disabled '
            'title="Convert Selected Guide Line into a Bally Coiled Extension Spring-Rail (SP-112A)" '
            'class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110">'
            '〰️ SPRING: OFF</button>'
        )
        anchor = 'id="edToggleLitBtn"'
        idx = html.find(anchor)
        if idx != -1:
            end_btn = html.find("</button>", idx)
            if end_btn != -1:
                insert_at = end_btn + len("</button>")
                html = html[:insert_at] + spring_btn + html[insert_at:]
                print("  [OK] Added 〰️ SPRING toggle button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate #edToggleLitBtn in index.html", file=sys.stderr)
    else:
        print("  [OK] #edToggleSpringBtn already present in index.html")

    write_text("index.html", html)


def patch_physics_js() -> None:
    """Preserve isSpring on straight/curved wallSegments and apply lively Bally spring bounce."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Ensure pushWallWithCurve preserves isSpring on both curved and straight segments
    if "function pushWallWithCurve" in code:
        code = code.replace(
            "wallSegments.push({ x1: px, y1: py, x2: nx, y2: ny });",
            "wallSegments.push({ x1: px, y1: py, x2: nx, y2: ny, isSpring: Boolean(seg.isSpring) });",
        )
        code = code.replace(
            "wallSegments.push({ ...seg });",
            "wallSegments.push({ ...seg, isSpring: Boolean(seg.isSpring) });",
        )
        print("  [OK] Preserved seg.isSpring inside pushWallWithCurve() in physics.js")

    # 2. Apply lively coiled-spring bounce restitution (1.92 vs 1.58) when seg.isSpring is true
    if "const wBounce = seg.isSpring" not in code:
        wall_bounce_re = re.compile(
            r"if \(dot < 0\) \{\s*ball\.vx -= 1\.(?:58|65) \* dot \* nx;\s*ball\.vy -= 1\.(?:58|65) \* dot \* ny;\s*\}"
        )
        spring_bounce = (
            "if (dot < 0) {\n"
            "              const wBounce = seg.isSpring ? 1.92 : 1.58;\n"
            "              ball.vx -= wBounce * dot * nx;\n"
            "              ball.vy -= wBounce * dot * ny;\n"
            "              if (seg.isSpring && Math.abs(dot) > 0.6) {\n"
            "                audio.playPostThud(Math.min(1, Math.abs(dot) / 6));\n"
            "              }\n"
            "            }"
        )
        code, count = wall_bounce_re.subn(spring_bounce, code, count=1)
        if count:
            print("  [OK] Added Bally coiled spring-rail bounce physics to physics.js")
        else:
            print("  [INFO] Wall bounce block already customized in physics.js")
    else:
        print("  [OK] Spring-rail bounce physics already active in physics.js")

    write_text(rel, code)


SPRING_WALL_HELPER_JS = r'''
  // Draw an authentic Bally SP-112A undulated/coiled steel extension spring along any straight or curved rail
  function drawCoiledSpringWall(targetCtx, seg) {
    const isCurved = typeof seg.cx === 'number' && typeof seg.cy === 'number';
    const pts = [];
    const sampleCount = 32;
    let totalLen = 0;

    for (let i = 0; i <= sampleCount; i++) {
      const t = i / sampleCount;
      let px, py;
      if (isCurved) {
        const u = 1 - t;
        px = u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2;
        py = u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2;
      } else {
        px = seg.x1 + (seg.x2 - seg.x1) * t;
        py = seg.y1 + (seg.y2 - seg.y1) * t;
      }
      if (i > 0) {
        totalLen += Math.hypot(px - pts[i - 1].x, py - pts[i - 1].y);
      }
      pts.push({ x: px, y: py, d: totalLen });
    }

    if (totalLen < 6) return;

    // Resample evenly every ~4px so coils stay tight and uniform
    const coilStep = 4.0;
    const steps = Math.max(6, Math.round(totalLen / coilStep));
    const coilPts = [];
    let pIdx = 0;

    for (let i = 0; i <= steps; i++) {
      const targetD = (i / steps) * totalLen;
      while (pIdx < pts.length - 2 && pts[pIdx + 1].d < targetD) pIdx++;
      const a = pts[pIdx];
      const b = pts[pIdx + 1];
      const segD = Math.max(0.0001, b.d - a.d);
      const f = Math.max(0, Math.min(1, (targetD - a.d) / segD));
      const cx = a.x + (b.x - a.x) * f;
      const cy = a.y + (b.y - a.y) * f;
      const tx = b.x - a.x;
      const ty = b.y - a.y;
      const tLen = Math.hypot(tx, ty) || 1;
      const nx = -ty / tLen;
      const ny = tx / tLen;

      // Taper coil amplitude at the very ends so it hooks cleanly onto anchor posts
      const amp = (i === 0 || i === steps) ? 0 : (i % 2 === 0 ? 4.2 : -4.2);
      coilPts.push({ x: cx + nx * amp, y: cy + ny * amp });
    }

    targetCtx.save();
    targetCtx.lineCap = 'round';
    targetCtx.lineJoin = 'round';

    // Subtle drop shadow
    targetCtx.strokeStyle = 'rgba(0, 0, 0, 0.34)';
    targetCtx.lineWidth = 4.0;
    targetCtx.beginPath();
    targetCtx.moveTo(coilPts[0].x + 1.5, coilPts[0].y + 2);
    for (let i = 1; i < coilPts.length; i++) targetCtx.lineTo(coilPts[i].x + 1.5, coilPts[i].y + 2);
    targetCtx.stroke();

    // Dark steel outer coil outline
    targetCtx.strokeStyle = '#3b444e';
    targetCtx.lineWidth = 3.2;
    targetCtx.beginPath();
    targetCtx.moveTo(coilPts[0].x, coilPts[0].y);
    for (let i = 1; i < coilPts.length; i++) targetCtx.lineTo(coilPts[i].x, coilPts[i].y);
    targetCtx.stroke();

    // Bright metallic chrome spring wire core
    targetCtx.strokeStyle = '#e5edf4';
    targetCtx.lineWidth = 1.6;
    targetCtx.beginPath();
    targetCtx.moveTo(coilPts[0].x, coilPts[0].y);
    for (let i = 1; i < coilPts.length; i++) targetCtx.lineTo(coilPts[i].x, coilPts[i].y);
    targetCtx.stroke();

    // Brass-capped end anchor posts
    for (const [ax, ay] of [[seg.x1, seg.y1], [seg.x2, seg.y2]]) {
      targetCtx.fillStyle = '#e3b859';
      targetCtx.strokeStyle = '#3b2410';
      targetCtx.lineWidth = 1.2;
      targetCtx.beginPath();
      targetCtx.arc(ax, ay, 3.8, 0, Math.PI * 2);
      targetCtx.fill();
      targetCtx.stroke();
    }
    targetCtx.restore();
  }
'''


def patch_renderer_js() -> None:
    """Install drawCoiledSpringWall() and use it for any wallSegment with seg.isSpring === true."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Add drawCoiledSpringWall helper if not present
    if "function drawCoiledSpringWall" not in code:
        code = code.replace(
            "  function buildStaticCache()",
            SPRING_WALL_HELPER_JS.lstrip("\n") + "\n  function buildStaticCache()",
            1,
        )
        print("  [OK] Added drawCoiledSpringWall() helper to renderer.js")

    # 2. Update the wallSegments loop in buildStaticCache() to render coiled springs when seg.isSpring is true
    new_wall_loop = """    for (const seg of (g.wallSegments || physics.wallSegments)) {
      if (seg.isSpring) {
        drawCoiledSpringWall(sctx, seg);
      } else {
        sctx.beginPath();
        sctx.moveTo(seg.x1, seg.y1);
        if (typeof seg.cx === 'number' && typeof seg.cy === 'number') {
          sctx.quadraticCurveTo(seg.cx, seg.cy, seg.x2, seg.y2);
        } else {
          sctx.lineTo(seg.x2, seg.y2);
        }
        sctx.stroke();
      }
    }"""

    wall_loop_re = re.compile(
        r"    for \(const seg of (?:\(g\.wallSegments \|\| physics\.wallSegments\)|physics\.wallSegments)\) \{[\s\S]*?\n    \}"
    )
    if wall_loop_re.search(code):
        code = wall_loop_re.sub(new_wall_loop, code, count=1)
        print("  [OK] Hooked seg.isSpring -> drawCoiledSpringWall() into buildStaticCache() in renderer.js")
    else:
        print("  [ERROR] Could not locate wallSegments draw loop in renderer.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Fix & silence the 〰️ SPRING toggle button in js/ui/tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Ensure toggleSpringBtn DOM ref is declared
    if "const toggleSpringBtn = document.getElementById('edToggleSpringBtn');" not in code:
        code = code.replace(
            "const toggleLitBtn = document.getElementById('edToggleLitBtn');",
            "const toggleLitBtn = document.getElementById('edToggleLitBtn');\n  const toggleSpringBtn = document.getElementById('edToggleSpringBtn');",
            1,
        )
        print("  [OK] Added toggleSpringBtn DOM ref in tableEditor.js")

    # 2. Ensure updateInspectorUI() cleanly updates toggleSpringBtn disabled state, label, and color
    spring_inspector_block = r"""    if (toggleSpringBtn) {
      const isWall = hasSel && ['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind);
      toggleSpringBtn.disabled = !isWall;
      const isSp = isWall && Boolean(item.isSpring);
      toggleSpringBtn.textContent = isSp ? '〰️ SPRING: ON' : '〰️ SPRING: OFF';
      toggleSpringBtn.className = isSp
        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-emerald-400 text-stone-950 border border-emerald-100 hover:brightness-110'
        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }"""

    existing_insp_re = re.compile(r"    if \(toggleSpringBtn\) \{[\s\S]*?SPRING: OFF'[\s\S]*?\n    \}")
    if existing_insp_re.search(code):
        code = existing_insp_re.sub(spring_inspector_block, code, count=1)
        print("  [OK] Refreshed toggleSpringBtn state sync inside updateInspectorUI()")
    else:
        anchor = "    if (labelTextInput) {"
        if anchor in code:
            code = code.replace(anchor, spring_inspector_block + "\n" + anchor, 1)
            print("  [OK] Added toggleSpringBtn state sync to updateInspectorUI()")
        else:
            print("  [ERROR] Could not locate labelTextInput block in updateInspectorUI()", file=sys.stderr)
            sys.exit(1)

    # 3. Replace or insert a 100% SILENT, rock-solid click handler for #edToggleSpringBtn
    silent_spring_click = r"""  if (toggleSpringBtn) {
    toggleSpringBtn.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      const item = getSelectedItem();
      if (!item || !selected || !['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind)) return;
      pushUndo();
      item.isSpring = !Boolean(item.isSpring);
      syncLiveTable();
      backglass.setStatus(
        item.isSpring
          ? '〰️ COILED SPRING-RAIL ON (BALLY SP-112A SPRINGY BOUNCE) — CLICK 💾 SAVE TO KEEP!'
          : '📏 REVERTED TO RIGID CHROME GUIDE RAIL.'
      );
    });
  }"""

    existing_click_re = re.compile(
        r"  if \(toggleSpringBtn\) \{\s*toggleSpringBtn\.addEventListener\('click',[\s\S]*?\n  \}"
    )
    if existing_click_re.search(code):
        code = existing_click_re.sub(silent_spring_click, code, count=1)
        print("  [OK] Replaced toggleSpringBtn click handler with clean silent version in tableEditor.js")
    else:
        anchor = "  if (labelTextInput) {"
        if anchor in code:
            code = code.replace(anchor, silent_spring_click + "\n\n" + anchor, 1)
            print("  [OK] Bound clean silent toggleSpringBtn click handler in tableEditor.js")
        else:
            print("  [ERROR] Could not locate labelTextInput listener anchor in tableEditor.js", file=sys.stderr)
            sys.exit(1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.5 — Silent & Fixed Bally Coiled Spring-Rails...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.5! Now run:")
    print('  ./Deploy.sh push "v3.6.5: Silence & fix Bally coiled spring-rail toggle"')


if __name__ == "__main__":
    main()