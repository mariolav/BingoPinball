#!/usr/bin/env python3
"""
v3.6.4 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.3:
  1. Adds a Coiled Extension Spring-Rail toggle (〰️ SPRING: OFF/ON) inside the
     Visual Table Editor inspector for any straight or curved guide line:
     - Renders realistic tightly-wound Bally SP-112A galvanized steel coils
       with anchor posts at both endpoints in js/engine/renderer.js.
     - Gives spring-rails lively Bally perimeter-spring rebound physics in
       js/engine/physics.js (persists in SQLite & supports ↩ UNDO).
  2. Updates the upper-left arch rebound bumper in js/engine/renderer.js to
     match the authentic #38-1110 1-1/2" OD x 1/2" thick brown rebound rubber
     donut viewed edge-on inside its 2-screw steel bracket (no exposed screw
     on the rubber face).
  3. Bumps version badge and asset cache-busters in www/index.html to v3.6.4.

Usage:
  python3 patch_v364.py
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


def replace_ctx_block(code: str, start_pattern: str, replacement: str) -> tuple[str, bool]:
    """Replace a balanced ctx.save() ... ctx.restore() block starting at start_pattern."""
    m = re.search(start_pattern, code)
    if not m:
        return code, False
    start_idx = m.start()
    save_idx = code.find("ctx.save();", start_idx)
    if save_idx == -1:
        return code, False

    pos = save_idx + len("ctx.save();")
    depth = 1
    token_re = re.compile(r"ctx\.(save|restore)\(\);")
    while depth > 0:
        tm = token_re.search(code, pos)
        if not tm:
            return code, False
        depth += 1 if tm.group(1) == "save" else -1
        pos = tm.end()

    return code[:start_idx] + replacement + code[pos:], True


def patch_index_html() -> None:
    """Bump version to v3.6.4 and add 〰️ SPRING toggle button in #tableEditorBar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.4", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.4", html)

    if 'id="edToggleSpringBtn"' not in html:
        spring_btn = (
            '\n            <button type="button" id="edToggleSpringBtn" disabled '
            'title="Convert Selected Guide Line into a Bally Coiled Spring-Rail (SP-112A)" '
            'class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 '
            'border border-stone-500 disabled:opacity-35 hover:brightness-110">〰️ SPRING: OFF</button>'
        )
        anchor = (
            '<button type="button" id="edToggleLitBtn" disabled title="Toggle Lit State" '
            'class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 '
            'border border-stone-500 disabled:opacity-35 hover:brightness-110">💡 LIT: OFF</button>'
        )
        if anchor in html:
            html = html.replace(anchor, anchor + spring_btn, 1)
            print("  [OK] Added 〰️ SPRING toggle button to #tableEditorBar in index.html")
        else:
            # Fallback anchor if classes differ slightly
            m = re.search(r'<button[^>]*id="edToggleLitBtn"[^>]*>.*?</button>', html)
            if m:
                html = html[:m.end()] + spring_btn + html[m.end():]
                print("  [OK] Added 〰️ SPRING toggle button after #edToggleLitBtn in index.html")
            else:
                print("  [WARN] Could not locate #edToggleLitBtn in index.html", file=sys.stderr)

    write_text("index.html", html)


def patch_physics_js() -> None:
    """Preserve isSpring on curved wall segments and apply lively Bally spring-rail bounce."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Preserve isSpring flag when expanding curved wall segments
    code = code.replace(
        "wallSegments.push({ x1: px, y1: py, x2: nx, y2: ny });",
        "wallSegments.push({ x1: px, y1: py, x2: nx, y2: ny, isSpring: Boolean(seg.isSpring) });",
    )

    # 2. Apply lively Bally SP-112A extension-spring rebound when seg.isSpring is true
    if "const wBounce = seg.isSpring" not in code:
        wall_bounce_re = re.compile(
            r"if \(dot < 0\) \{\s*ball\.vx -= (?:1\.58|1\.65) \* dot \* nx;\s*ball\.vy -= (?:1\.58|1\.65) \* dot \* ny;\s*\}"
        )
        spring_bounce_js = (
            "if (dot < 0) {\n"
            "              const wBounce = seg.isSpring ? 1.94 : 1.58;\n"
            "              ball.vx -= wBounce * dot * nx;\n"
            "              ball.vy -= wBounce * dot * ny;\n"
            "              if (seg.isSpring) {\n"
            "                if (Math.abs(dot) < 2.2) {\n"
            "                  ball.vx += nx * 0.65;\n"
            "                  ball.vy += ny * 0.45;\n"
            "                }\n"
            "                if (Math.abs(dot) > 0.7) audio.playPostThud(Math.min(1, Math.abs(dot) / 5));\n"
            "              }\n"
            "            }"
        )
        code, count = wall_bounce_re.subn(spring_bounce_js, code, count=1)
        if count:
            print("  [OK] Added lively Bally coiled spring-rail bounce physics to physics.js")
        else:
            print("  [WARN] Could not locate wall segment bounce block in physics.js", file=sys.stderr)
    else:
        print("  [OK] physics.js already has coiled spring-rail bounce physics")

    write_text(rel, code)


COILED_SPRING_WALL_LOOP_JS = r'''    // Render Chrome Guide Rails & Bally SP-112A Coiled Extension Spring-Rails
    for (const seg of (g.wallSegments || physics.wallSegments)) {
      const hasCurve = typeof seg.cx === 'number' && typeof seg.cy === 'number';
      if (seg.isSpring) {
        // Sample points along straight or curved segment to draw tightly-wound galvanized steel coils
        const sampleCount = hasCurve
          ? Math.max(18, Math.round((Math.hypot(seg.cx - seg.x1, seg.cy - seg.y1) + Math.hypot(seg.x2 - seg.cx, seg.y2 - seg.cy)) / 3.6))
          : Math.max(10, Math.round(Math.hypot(seg.x2 - seg.x1, seg.y2 - seg.y1) / 3.6));
        const pts = [];
        for (let i = 0; i <= sampleCount; i++) {
          const t = i / sampleCount;
          if (hasCurve) {
            const u = 1 - t;
            pts.push({
              x: u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2,
              y: u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2
            });
          } else {
            pts.push({
              x: seg.x1 + (seg.x2 - seg.x1) * t,
              y: seg.y1 + (seg.y2 - seg.y1) * t
            });
          }
        }

        sctx.save();
        // Soft drop shadow beneath spring coil
        sctx.strokeStyle = 'rgba(0, 0, 0, 0.34)';
        sctx.lineWidth = 6.2;
        sctx.lineCap = 'round';
        sctx.beginPath();
        sctx.moveTo(seg.x1 + 1.5, seg.y1 + 2);
        if (hasCurve) sctx.quadraticCurveTo(seg.cx + 1.5, seg.cy + 2, seg.x2 + 1.5, seg.y2 + 2);
        else sctx.lineTo(seg.x2 + 1.5, seg.y2 + 2);
        sctx.stroke();

        // Dark inner coil core shadow
        sctx.strokeStyle = '#38424d';
        sctx.lineWidth = 4.8;
        sctx.beginPath();
        sctx.moveTo(seg.x1, seg.y1);
        if (hasCurve) sctx.quadraticCurveTo(seg.cx, seg.cy, seg.x2, seg.y2);
        else sctx.lineTo(seg.x2, seg.y2);
        sctx.stroke();

        // Helical galvanized steel spring coils
        const coilW = 3.2;
        sctx.lineJoin = 'round';
        sctx.lineCap = 'round';
        for (let pass = 0; pass < 2; pass++) {
          sctx.strokeStyle = pass === 0 ? '#6e7b88' : '#e6edf4';
          sctx.lineWidth = pass === 0 ? 2.2 : 1.15;
          sctx.beginPath();
          for (let i = 0; i < pts.length; i++) {
            const prev = pts[Math.max(0, i - 1)];
            const next = pts[Math.min(pts.length - 1, i + 1)];
            const dx = next.x - prev.x;
            const dy = next.y - prev.y;
            const len = Math.hypot(dx, dy) || 1;
            const nx = -dy / len;
            const ny = dx / len;
            const side = (i === 0 || i === pts.length - 1) ? 0 : (i % 2 === 0 ? -coilW : coilW);
            const px = pts[i].x + nx * side + (pass === 1 ? -0.35 : 0);
            const py = pts[i].y + ny * side + (pass === 1 ? -0.35 : 0);
            if (i === 0) sctx.moveTo(px, py);
            else sctx.lineTo(px, py);
          }
          sctx.stroke();
        }

        // Steel mounting eyelet anchor posts at both ends of the extension spring
        for (const [ax, ay] of [[seg.x1, seg.y1], [seg.x2, seg.y2]]) {
          sctx.fillStyle = '#c8d1da';
          sctx.strokeStyle = '#2d353e';
          sctx.lineWidth = 1.2;
          sctx.beginPath();
          sctx.arc(ax, ay, 3.4, 0, Math.PI * 2);
          sctx.fill();
          sctx.stroke();
          sctx.fillStyle = '#3c454f';
          sctx.beginPath();
          sctx.arc(ax, ay, 1.3, 0, Math.PI * 2);
          sctx.fill();
        }
        sctx.restore();
      } else {
        sctx.beginPath();
        sctx.moveTo(seg.x1, seg.y1);
        if (hasCurve) {
          sctx.quadraticCurveTo(seg.cx, seg.cy, seg.x2, seg.y2);
        } else {
          sctx.lineTo(seg.x2, seg.y2);
        }
        sctx.stroke();
      }
    }'''


BROWN_38_1110_DONUT_RENDER_JS = r'''    // Authentic #38-1110 Brown 1-1/2" OD x 1/2" Thick Side-Profile Rebound Rubber Donut
    ctx.save();
    const stopperX = 37;
    const stopperY = 146;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.0;

    // Exact tangent angle of the top arch (center 234, 212) so the 2-screw bracket sits flush on the wood rim
    const outwardAngle = Math.atan2(stopperY - 212, stopperX - 234);
    ctx.translate(stopperX, stopperY);
    ctx.rotate(outwardAngle + Math.PI / 2);

    // Drop shadow beneath bracket & sideways brown rubber donut
    ctx.fillStyle = 'rgba(0, 0, 0, 0.36)';
    ctx.beginPath();
    ctx.ellipse(1.5, 4.2, 14.5, 8.8, 0, 0, Math.PI * 2);
    ctx.fill();

    // Brushed steel 2-screw U-bracket seated flush on the brown wooden arch frame
    const brkGrad = ctx.createLinearGradient(-13, -14, 13, -2);
    brkGrad.addColorStop(0, '#eef2f5');
    brkGrad.addColorStop(0.5, '#c2cbd3');
    brkGrad.addColorStop(1, '#7d8894');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#313942';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(-13.5, -14.5, 27, 11, 4.5);
    ctx.fill();
    ctx.stroke();

    // Two mounting screws anchored directly into the wooden arch frame
    for (const sx of [-7.2, 7.2]) {
      ctx.fillStyle = '#505a64';
      ctx.beginPath();
      ctx.arc(sx, -9, 2.1, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1f2429';
      ctx.lineWidth = 0.85;
      ctx.beginPath();
      ctx.moveTo(sx - 1.5, -9);
      ctx.lineTo(sx + 1.5, -9);
      ctx.stroke();
    }

    // Center mounting pin stub holding the rubber donut (screw hidden behind bracket, not on rubber face)
    ctx.fillStyle = '#6f7984';
    ctx.fillRect(-2.6, -4.2, 5.2, 3.2);

    // Side-profile #38-1110 Brown Rebound Rubber Donut (1-1/2" wide x 1/2" thick rounded cylinder edge)
    const donutW = 13.0 + (1 - softness) * 1.0;
    const donutThick = Math.max(5.8, 7.8 - compress);
    const donutY = 2.4 - compress * 0.35;

    const brownGrad = ctx.createLinearGradient(0, donutY - donutThick / 2, 0, donutY + donutThick / 2);
    brownGrad.addColorStop(0, leftRubberFlash > 0.1 ? '#d9a473' : '#9c6840');
    brownGrad.addColorStop(0.35, '#7a4b2a');
    brownGrad.addColorStop(0.75, '#593319');
    brownGrad.addColorStop(1, '#3b200f');

    ctx.fillStyle = brownGrad;
    ctx.strokeStyle = '#261408';
    ctx.lineWidth = 1.25;
    ctx.beginPath();
    ctx.roundRect(-donutW, donutY - donutThick / 2, donutW * 2, donutThick, donutThick / 2);
    ctx.fill();
    ctx.stroke();

    // Subtle matte-rubber specular highlight along the curved outer tread (no exposed screw!)
    ctx.strokeStyle = 'rgba(235, 198, 158, 0.32)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(-donutW + 4, donutY - donutThick * 0.22);
    ctx.lineTo(donutW - 4, donutY - donutThick * 0.22);
    ctx.stroke();

    ctx.restore();'''


def patch_renderer_js() -> None:
    """Add coiled spring-rail rendering and authentic #38-1110 brown side-profile rubber donut."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Replace wallSegments draw loop in buildStaticCache() with Chrome + Coiled Spring renderer
    old_walls_draw = """    for (const seg of (g.wallSegments || physics.wallSegments)) {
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
        code = code.replace(old_walls_draw, COILED_SPRING_WALL_LOOP_JS, 1)
        print("  [OK] Added Bally SP-112A coiled spring-rail rendering to renderer.js")
    elif "Render Chrome Guide Rails & Bally SP-112A Coiled Extension Spring-Rails" in code:
        print("  [OK] renderer.js already renders coiled spring-rails")
    else:
        print("  [WARN] Could not locate wallSegments loop in renderer.js", file=sys.stderr)

    # 2. Update upper-left arch bumper to authentic #38-1110 side-profile brown rubber donut
    code, ok_donut = replace_ctx_block(
        code,
        r"    // [^\n]*(?:Upper-Left Rubber Stopper|Sideways Rubber Donut|#38-1110)[^\n]*\n    ctx\.save\(\);",
        BROWN_38_1110_DONUT_RENDER_JS,
    )
    if ok_donut:
        print("  [OK] Updated upper-left bumper to authentic #38-1110 side-profile brown donut in renderer.js")
    else:
        print("  [WARN] Could not locate upper-left rubber donut block in renderer.js", file=sys.stderr)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Wire up 〰️ SPRING: OFF/ON button in tableEditor.js for any selected guide line."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Grab #edToggleSpringBtn ref
    if "const toggleSpringBtn = document.getElementById('edToggleSpringBtn');" not in code:
        code = code.replace(
            "const toggleLitBtn = document.getElementById('edToggleLitBtn');",
            "const toggleLitBtn = document.getElementById('edToggleLitBtn');\n  const toggleSpringBtn = document.getElementById('edToggleSpringBtn');",
            1,
        )

    # 2. Update button enabled/styled state inside updateInspectorUI()
    if "if (toggleSpringBtn)" not in code:
        spring_ui_block = r"""    if (toggleSpringBtn) {
      const canSpring = hasSel && ['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind);
      toggleSpringBtn.disabled = !canSpring;
      const isSp = canSpring && Boolean(item.isSpring);
      toggleSpringBtn.textContent = isSp ? '〰️ SPRING: ON' : '〰️ SPRING: OFF';
      toggleSpringBtn.className = isSp
        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-cyan-300 text-stone-950 border border-white hover:brightness-110'
        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }
"""
        anchor = "    if (labelTextInput) {"
        if anchor in code:
            code = code.replace(anchor, spring_ui_block + anchor, 1)
            print("  [OK] Added 〰️ SPRING state sync to updateInspectorUI() in tableEditor.js")
        else:
            print("  [WARN] Could not locate labelTextInput block in tableEditor.js", file=sys.stderr)

    # 3. Bind click handler for #edToggleSpringBtn with Undo support
    if "toggleSpringBtn.addEventListener" not in code:
        spring_click = r"""  if (toggleSpringBtn) {
    toggleSpringBtn.addEventListener('click', () => {
      const item = getSelectedItem();
      if (!item || !selected || !['wallLine', 'wallEnd', 'wallCurve'].includes(selected.kind)) return;
      pushUndo();
      item.isSpring = !item.isSpring;
      audio.playRelayClick(item.isSpring ? 1.28 : 0.9);
      syncLiveTable();
      backglass.setStatus(
        item.isSpring
          ? '〰️ COILED SPRING-RAIL ON (BALLY SP-112A SPRINGY BOUNCE) — CLICK 💾 SAVE TO KEEP!'
          : '📏 REVERTED TO RIGID CHROME GUIDE RAIL.'
      );
    });
  }

"""
        anchor = "  if (labelTextInput) {"
        if anchor in code:
            code = code.replace(anchor, spring_click + anchor, 1)
            print("  [OK] Bound 〰️ SPRING toggle click handler in tableEditor.js")
        else:
            print("  [WARN] Could not locate labelTextInput listener anchor in tableEditor.js", file=sys.stderr)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.4 — Bally Coiled Spring-Rails & Authentic #38-1110 Brown Rebound Donut...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.4! Now run:")
    print('  ./Deploy.sh push "v3.6.4: Add Bally coiled spring-rails & authentic #38-1110 brown rebound rubber donut"')


if __name__ == "__main__":
    main()