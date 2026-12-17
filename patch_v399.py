#!/usr/bin/env python3
"""
v3.9.9 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Aligns the upper-left rubber stopper steel bracket and both mounting screw
     holes smoothly along the exact wooden arch curve (~17° tangent at
     stopperX=33.5, stopperY=148) so it hugs the gold arch trim cleanly while
     the thick vulcanized rubber pad projects inward.
  2. Adds Standup Target Rotation (↻ ROT button in the inspector + 'R' key in
     Edit Mode) in 15-degree steps so you can build angled/curved standup
     target banks (with full Undo & SQLite persistence).
  3. Upgrades 🎨 SLING to smartly cycle Standup Target face colors (YELLOW,
     RED, CYAN, EMERALD, WHITE) whenever a Standup Target is selected, while
     continuing to cycle 3D Slingshot cover colors otherwise.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.9.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v399.py
  python3 patch_v399.py && ./Deploy.sh push "v3.9.9: Align rubber stopper screws to arch curve & add Standup Target rotate/colors"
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


def replace_ctx_block_containing(code: str, needle: str, replacement: str) -> tuple[str, bool]:
    """Find the enclosing ctx.save() ... ctx.restore() block containing `needle` and replace it."""
    idx = code.find(needle)
    if idx == -1:
        return code, False

    save_idx = code.rfind("    ctx.save();", 0, idx)
    if save_idx == -1:
        save_idx = code.rfind("ctx.save();", 0, idx)
    if save_idx == -1:
        return code, False

    start_idx = save_idx
    line_start = code.rfind("\n", 0, save_idx)
    if line_start != -1:
        prev_line_start = code.rfind("\n", 0, line_start)
        prev_line = code[prev_line_start + 1:line_start]
        if prev_line.strip().startswith("//"):
            start_idx = prev_line_start + 1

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


# =============================================================================
# 1. HTML: BUMP TO v3.9.9 & ADD COMPACT ↻ ROT BUTTON FOR STANDUP TARGETS
# =============================================================================
def patch_index_html() -> None:
    """Bump to v3.9.9 and add compact ↻ ROT button next to ➕ Grow in #tableEditorBar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.9", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.9", html)

    if 'id="edRotateBtn"' not in html:
        rot_btn = (
            '\n            <button type="button" id="edRotateBtn" disabled '
            'title="Rotate Selected Standup Target by 15° (or press R key)" '
            'class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-yellow-200 border border-yellow-400/50 disabled:opacity-35 hover:brightness-110">'
            '↻ ROT</button>'
        )
        anchor = 'id="edGrowBtn"'
        idx = html.find(anchor)
        if idx != -1:
            end_btn = html.find("</button>", idx)
            if end_btn != -1:
                insert_at = end_btn + len("</button>")
                html = html[:insert_at] + rot_btn + html[insert_at:]
                print("  [OK] Added ↻ ROT button next to ➕ Grow in #tableEditorBar")
        else:
            print("  [WARN] Could not locate #edGrowBtn in index.html", file=sys.stderr)
    else:
        print("  [OK] ↻ ROT button already present in index.html")

    write_text("index.html", html)


# =============================================================================
# 2. RENDERER.JS: CURVE-FOLLOWING BRACKET & SCREW HOLES ON UPPER-LEFT STOPPER
# =============================================================================
CURVE_FOLLOWING_RUBBER_PAD_JS = r'''    // Authentic Thick Side-Profile Vulcanized Rubber Bumper Following the Wood Arch Curve (v3.9.9)
    ctx.save();
    const stopperX = 33.5;
    const stopperY = 148;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.0;

    // Follow the exact upper-left arch curve tangent (arch center 234, 212 -> ~17.5° clockwise)
    const inwardAngle = Math.atan2(212 - stopperY, 234 - stopperX);
    ctx.translate(stopperX, stopperY);
    ctx.rotate(inwardAngle);

    // Subtle drop shadow under the curved bracket and thick rubber bumper
    ctx.fillStyle = 'rgba(0, 0, 0, 0.36)';
    ctx.beginPath();
    ctx.roundRect(-8, -14.5, 22, 31, 6);
    ctx.fill();

    // Brushed steel backing bracket gently curved to hug the wooden arch rim
    const brkGrad = ctx.createLinearGradient(-9.5, -15.5, -1, 15.5);
    brkGrad.addColorStop(0, '#eef2f5');
    brkGrad.addColorStop(0.5, '#b8c3cc');
    brkGrad.addColorStop(1, '#737f8a');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(-7.2, -15.5);
    ctx.quadraticCurveTo(-10.2, 0, -7.2, 15.5);
    ctx.lineTo(-1.0, 14.5);
    ctx.quadraticCurveTo(-2.4, 0, -1.0, -14.5);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Two mounting screw holes following the slight arch curvature
    for (const [sx, sy] of [[-4.8, -9.5], [-4.8, 9.5]]) {
      ctx.fillStyle = '#47515c';
      ctx.beginPath();
      ctx.arc(sx, sy, 1.85, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1d2228';
      ctx.lineWidth = 0.85;
      ctx.beginPath();
      ctx.moveTo(sx - 1.2, sy);
      ctx.lineTo(sx + 1.2, sy);
      ctx.stroke();
    }

    // Thick side-profile vulcanized rubber rebound cylinder projecting cleanly inward
    const padThick = Math.max(8.5, 12.2 + (1 - softness) * 1.4 - compress);
    const padHeight = 25.0;
    const padGrad = ctx.createLinearGradient(-1, -padHeight / 2, padThick, padHeight / 2);
    padGrad.addColorStop(0, leftRubberFlash > 0.1 ? '#fff0b8' : '#c9a173');
    padGrad.addColorStop(0.35, '#966b3f');
    padGrad.addColorStop(0.78, '#664322');
    padGrad.addColorStop(1, '#3d2510');
    ctx.fillStyle = padGrad;
    ctx.strokeStyle = '#2b1909';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(-1.5, -padHeight / 2, padThick, padHeight, [2.5, 6.5, 6.5, 2.5]);
    ctx.fill();
    ctx.stroke();

    // Specular highlight strip along the curved front rubber rebound face
    ctx.strokeStyle = leftRubberFlash > 0.1 ? 'rgba(255, 255, 255, 0.85)' : 'rgba(255, 232, 194, 0.36)';
    ctx.lineWidth = 1.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(padThick - 4.0, -padHeight / 2 + 4.5);
    ctx.lineTo(padThick - 4.0, padHeight / 2 - 4.5);
    ctx.stroke();

    ctx.restore();'''


def patch_renderer_js() -> None:
    """Align the upper-left rubber stopper bracket & screw holes smoothly to the wooden arch curve."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    code, ok_pad = replace_ctx_block_containing(
        code,
        "const stopperX =",
        CURVE_FOLLOWING_RUBBER_PAD_JS,
    )
    if ok_pad:
        print("  [OK] Aligned upper-left rubber stopper bracket & screw holes to follow the arch curve in renderer.js")
    else:
        print("  [WARN] Could not locate 'const stopperX =' block in renderer.js", file=sys.stderr)

    write_text(rel, code)


# =============================================================================
# 3. TABLEEDITOR.JS: STANDUP TARGET ROTATION (↻ ROT / R KEY) + FACE COLORS
# =============================================================================
STANDUP_POLISH_JS = r'''
  // v3.9.9 Standup Target Rotation (↻ ROT button + 'R' key) & Face Color Cycling
  const rotBtn = document.getElementById('edRotateBtn');
  const STANDUP_COLORS = [
    { name: 'YELLOW', hex: '#ffd000' },
    { name: 'RED',    hex: '#ef4444' },
    { name: 'CYAN',   hex: '#38bdf8' },
    { name: 'GREEN',  hex: '#34d399' },
    { name: 'WHITE',  hex: '#f8fafc' }
  ];

  function rotateSelectedStandup(stepDeg = 15) {
    const item = getSelectedItem();
    if (!item || !selected || selected.kind !== 'standupTarget') return false;
    pushUndo();
    const curDeg = Math.round(((item.rot || 0) * 180) / Math.PI);
    const nextDeg = (curDeg + stepDeg + 360) % 360;
    item.rot = (nextDeg * Math.PI) / 180;
    syncLiveTable(false);
    backglass.setStatus(`Rotated standup target to ${nextDeg}° (click Save to keep).`);
    return true;
  }

  if (rotBtn) {
    rotBtn.addEventListener('click', (e) => {
      e.preventDefault();
      rotateSelectedStandup(15);
    });
  }

  window.addEventListener('keydown', (e) => {
    if (!active) return;
    const tag = document.activeElement?.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (e.key && e.key.toLowerCase() === 'r' && selected && selected.kind === 'standupTarget') {
      e.preventDefault();
      rotateSelectedStandup(e.shiftKey ? -15 : 15);
    }
  });
'''


def patch_table_editor_js() -> None:
    """Wire ↻ ROT button, 'R' key rotation, and Standup Target color cycling in tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Inject rotateSelectedStandup() & 'R' key listener right before edCloseBtn
    if "function rotateSelectedStandup(" not in code:
        anchor = "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));"
        if anchor in code:
            code = code.replace(anchor, STANDUP_POLISH_JS + "\n" + anchor, 1)
            print("  [OK] Added ↻ ROT button & 'R' key 15° rotation for Standup Targets in tableEditor.js")
        else:
            print("  [WARN] Could not locate #edCloseBtn anchor in tableEditor.js", file=sys.stderr)
    else:
        print("  [OK] rotateSelectedStandup() already present in tableEditor.js")

    # 2. Enable/disable #edRotateBtn inside updateInspectorUI()
    if "edRotateBtn" not in code.split("function updateInspectorUI")[1].split("function syncLiveTable")[0]:
        code = code.replace(
            "if (growBtn) growBtn.disabled = !canResize;",
            "if (growBtn) growBtn.disabled = !canResize;\n"
            "    const _rotBtn = document.getElementById('edRotateBtn');\n"
            "    if (_rotBtn) _rotBtn.disabled = !(hasSel && selected.kind === 'standupTarget');",
            1,
        )
        print("  [OK] Synced ↻ ROT button enabled state in updateInspectorUI()")

    # 3. Make 🎨 SLING smartly cycle Standup Target face colors when a Standup Target is selected
    old_sling_btn_update = """  function updateSlingStyleButton() {
    if (!slingStyleBtn) return;
    const gCur = getGeom();
    let st = 'classic';"""

    new_sling_btn_update = """  function updateSlingStyleButton() {
    if (!slingStyleBtn) return;
    const gCur = getGeom();
    if (selected && selected.kind === 'standupTarget') {
      const su = (gCur?.standupTargets || [])[selected.index];
      const match = STANDUP_COLORS.find(c => c.hex.toLowerCase() === String(su?.color || '#ffd000').toLowerCase());
      slingStyleBtn.textContent = `🎨 TARGET: ${match ? match.name : 'YELLOW'}`;
      return;
    }
    let st = 'classic';"""

    if old_sling_btn_update in code:
        code = code.replace(old_sling_btn_update, new_sling_btn_update, 1)

    old_sling_click = """  if (slingStyleBtn) {
    slingStyleBtn.addEventListener('click', () => {
      const gCur = getGeom();"""

    new_sling_click = """  if (slingStyleBtn) {
    slingStyleBtn.addEventListener('click', () => {
      const gCur = getGeom();
      if (selected && selected.kind === 'standupTarget') {
        const su = (gCur?.standupTargets || [])[selected.index];
        if (!su) return;
        pushUndo();
        const curIdx = STANDUP_COLORS.findIndex(c => c.hex.toLowerCase() === String(su.color || '#ffd000').toLowerCase());
        const nextCol = STANDUP_COLORS[(curIdx + 1) % STANDUP_COLORS.length];
        su.color = nextCol.hex;
        syncLiveTable(false);
        updateSlingStyleButton();
        backglass.setStatus(`Standup target color set to ${nextCol.name} — click Save to keep!`);
        return;
      }"""

    if old_sling_click in code and "Standup target color set to" not in code:
        code = code.replace(old_sling_click, new_sling_click, 1)
        print("  [OK] Enabled Standup Target face color cycling via 🎨 TARGET / 🎨 SLING button")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.9 — Curved-Arch Rubber Stopper & Standup Target Rotate/Color Polish...")
    patch_index_html()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.9! Now run:")
    print('  ./Deploy.sh push "v3.9.9: Align rubber stopper screws to arch curve & add Standup Target rotate/colors"')


if __name__ == "__main__":
    main()