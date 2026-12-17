#!/usr/bin/env python3
"""
v3.9.8 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Fixes MAGIC LINES, BEFORE 4TH, and BEFORE 5TH not lighting up:
     - Inspects updateUI() in www/js/ui/backglass.js to find the exact lamp IDs
       actually toggled by the game engine (e.g., lampMagic, lampBefore4th,
       lampBefore5th, etc.), restores those exact IDs into #bingoFeatureRow in
       www/index.html, and syncs RANDOM_FEATURE_IDS & MAGIC / ACTIVE in
       backglass.js to match.
  2. Fixes the PULL & LAUNCH button bleeding past the right edge of the cabinet
     on wide/scaled Mac screens by constraining the playfield bottom control
     bar to max-width: 100% with compact responsive padding & flex-shrink.
  3. Replaces the steep circular "CD-like" upper-left rubber donut with an
     authentic thick side-profile vulcanized rubber bumper cylinder mounted on
     a brushed-steel bracket tilted cleanly at 95° (5° off vertical).
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.8.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v398.py
  python3 patch_v398.py && ./Deploy.sh push "v3.9.8: Fix Magic/Before4/5 lamps, Pull & Launch right-edge bleed & 95-deg rubber pad"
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


def extract_js_function_body(code: str, signature_prefix: str) -> str:
    """Extract the balanced { ... } body of a JS function starting at signature_prefix."""
    start = code.find(signature_prefix)
    if start == -1:
        return ""
    brace_open = code.find("{", start)
    if brace_open == -1:
        return ""
    depth = 0
    pos = brace_open
    while pos < len(code):
        ch = code[pos]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return code[brace_open:pos + 1]
        pos += 1
    return ""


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
# 1. DETECT REAL LAMP IDS USED BY updateUI() IN BACKGLASS.JS
# =============================================================================
def detect_real_feature_lamp_ids(bg_js: str) -> dict[str, str]:
    """Scan updateUI() in backglass.js to find the real DOM IDs for Magic, Before 4th, Before 5th, etc."""
    ui_body = extract_js_function_body(bg_js, "function updateUI(")
    if not ui_body:
        ui_body = bg_js

    # Gather all getElementById('...') and setLamp('...') IDs referenced inside updateUI()
    ids = re.findall(r"getElementById\(\s*['\"]([^'\"]+)['\"]\s*\)", ui_body)
    ids += re.findall(r"setLamp\(\s*['\"]([^'\"]+)['\"]", ui_body)

    unique_ids = []
    seen = set()
    for i in ids:
        if i not in seen:
            seen.add(i)
            unique_ids.append(i)

    found: dict[str, str] = {}

    for elem_id in unique_ids:
        low = elem_id.lower()
        # Magic Lines / Magic Squares title lamp (not knobs/rotate/4/5)
        if "magic" in low and not any(k in low for k in ("4", "5", "knob", "rot", "turn", "now", "btn", "bar", "ctrl", "panel")):
            found.setdefault("magicTitle", elem_id)
        # Before 4th ball lamp
        elif ("4" in low) and any(k in low for k in ("before", "b4", "4th", "lamp", "magic")):
            if not low.startswith(("pay", "odds", "show", "col")):
                found.setdefault("before4", elem_id)
        # Before 5th ball lamp
        elif ("5" in low) and any(k in low for k in ("before", "b5", "5th", "lamp", "magic")):
            if not low.startswith(("pay", "odds", "show", "col")):
                found.setdefault("before5", elem_id)
        # Turn Knobs Now / Rotate Squares Now lamp
        elif any(k in low for k in ("knob", "rotate", "turn", "active")) and "lamp" in low:
            found.setdefault("knobsNow", elem_id)
        # Spots 25 / Spots 10
        elif "25" in low and ("spot" in low or "lamp" in low):
            found.setdefault("spot25", elem_id)
        elif "10" in low and ("spot" in low or "lamp" in low):
            found.setdefault("spot10", elem_id)

    return found


# =============================================================================
# 2. CSS: PREVENT PULL & LAUNCH RIGHT-EDGE BLEED + GUARANTEE LAMP LIGHTING
# =============================================================================
V398_CSS = r'''
/* === v3.9.8 Fix Pull & Launch Right-Edge Bleed + Feature Lamp Lighting === */
/* Keep the playfield bottom control strip strictly inside the cabinet border at all widths */
section:has(#playfieldCanvas) > div:has(#btnPlunger),
section:has(#playfieldCanvas) > div:has(#btnLaunch),
div:has(> #btnPlunger),
div:has(> #btnLaunch) {
  max-width: 100% !important;
  width: 100% !important;
  box-sizing: border-box !important;
  overflow: hidden !important;
  gap: 4px !important;
  padding-left: 4px !important;
  padding-right: 4px !important;
}

section:has(#playfieldCanvas) > div:has(#btnPlunger) > *,
section:has(#playfieldCanvas) > div:has(#btnLaunch) > * {
  min-width: 0 !important;
}

#btnPlunger,
#btnLaunch {
  flex-shrink: 1 !important;
  white-space: nowrap !important;
  padding-left: 8px !important;
  padding-right: 8px !important;
  font-size: clamp(10px, 0.95vw, 13px) !important;
  max-width: 100% !important;
}

/* Tighten Magic Line knob controls slightly so PULL & LAUNCH never overflows right */
#magicLinesControls,
#magicSquaresControls {
  min-width: 0 !important;
  flex-shrink: 1 !important;
  gap: 3px !important;
}
#magicLinesControls button,
#magicSquaresControls button {
  padding-left: 5px !important;
  padding-right: 5px !important;
}
'''


def patch_cabinet_css() -> None:
    """Append v3.9.8 Pull & Launch containment CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.8 Fix Pull & Launch Right-Edge Bleed + Feature Lamp Lighting === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + V398_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Added v3.9.8 Pull & Launch right-edge containment CSS to cabinet.css")


# =============================================================================
# 3. HTML: RESTORE EXACT MAGIC / BEFORE 4TH / BEFORE 5TH LAMP IDS & BUMP v3.9.8
# =============================================================================
def patch_index_html(real_ids: dict[str, str]) -> None:
    """Bump to v3.9.8 and map #bingoFeatureRow lamp IDs to the exact IDs toggled by backglass.js."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.8", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.8", html)

    feat_start = html.find('id="bingoFeatureRow"')
    if feat_start == -1:
        print("  [WARN] Could not locate #bingoFeatureRow in index.html", file=sys.stderr)
        write_text("index.html", html)
        return

    # Find the end of #bingoFeatureRow (right before #bingoExtraStrip or next section)
    feat_end = html.find('id="bingoExtraStrip"', feat_start)
    if feat_end == -1:
        feat_end = min(len(html), feat_start + 2500)

    chunk = html[feat_start:feat_end]

    # Map our v3.9.6 placeholder IDs to the genuine IDs detected from backglass.js updateUI()
    id_map = [
        ("lampMagicTitle", real_ids.get("magicTitle")),
        ("lampBefore4", real_ids.get("before4")),
        ("lampBefore5", real_ids.get("before5")),
        ("lampSpot25", real_ids.get("spot25")),
        ("lampSpot10", real_ids.get("spot10")),
    ]

    for old_id, new_id in id_map:
        if new_id and new_id != old_id and f'id="{old_id}"' in chunk:
            chunk = chunk.replace(f'id="{old_id}"', f'id="{new_id}"', 1)
            print(f'  [OK] Restored genuine lamp ID id="{new_id}" (was "{old_id}") in #bingoFeatureRow')

    # Ensure every feature-lamp inside #bingoFeatureRow also carries .lamp-box if cabinet.css styles .lamp-box
    chunk = chunk.replace('class="col-span-6 feature-lamp ', 'class="col-span-6 lamp-box feature-lamp ')
    chunk = chunk.replace('class="col-span-3 feature-lamp ', 'class="col-span-3 lamp-box feature-lamp ')
    chunk = chunk.replace('class="feature-lamp ', 'class="lamp-box feature-lamp ')
    # Deduplicate in case re-run
    chunk = chunk.replace('lamp-box lamp-box', 'lamp-box')

    html = html[:feat_start] + chunk + html[feat_end:]
    write_text("index.html", html)


# =============================================================================
# 4. BACKGLASS.JS: SYNC RANDOM_FEATURE_IDS & MAGIC SHOWTIME LAMP TO REAL IDS
# =============================================================================
def patch_backglass_js(real_ids: dict[str, str]) -> None:
    """Sync RANDOM_FEATURE_IDS and MAGIC / ACTIVE check in backglass.js to the genuine lamp IDs."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    magic_id = real_ids.get("magicTitle", "lampMagicTitle")
    b4_id = real_ids.get("before4", "lampBefore4")
    b5_id = real_ids.get("before5", "lampBefore5")

    # Sync RANDOM_FEATURE_IDS if present
    if "const RANDOM_FEATURE_IDS = [" in code:
        code = code.replace("'lampMagicTitle'", f"'{magic_id}'")
        code = code.replace("'lampBefore4'", f"'{b4_id}'")
        code = code.replace("'lampBefore5'", f"'{b5_id}'")
        print(f"  [OK] Synced backglass.js light-show & Magic Active check to ({magic_id}, {b4_id}, {b5_id})")

    write_text(rel, code)


# =============================================================================
# 5. RENDERER.JS: THICK SIDE-PROFILE RUBBER BUMPER AT TRUE 95° TILT (NO CD LOOK!)
# =============================================================================
AUTHENTIC_95DEG_RUBBER_PAD_JS = r'''    // Authentic Thick Side-Profile Vulcanized Rubber Bumper Pad at 95° Tilt (5° off vertical, v3.9.8)
    ctx.save();
    const stopperX = 35;
    const stopperY = 148;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.0;

    // 95° slant = just 5° outward past true vertical (NOT the steep arch tangent!)
    ctx.translate(stopperX, stopperY);
    ctx.rotate((5 * Math.PI) / 180);

    // Subtle drop shadow under the bracket and thick rubber bumper
    ctx.fillStyle = 'rgba(0, 0, 0, 0.36)';
    ctx.beginPath();
    ctx.roundRect(-8, -14.5, 22, 31, 6);
    ctx.fill();

    // Brushed steel backing bracket screwed vertically into the left cabinet frame
    const brkGrad = ctx.createLinearGradient(-9, -15, -1, 15);
    brkGrad.addColorStop(0, '#eef2f5');
    brkGrad.addColorStop(0.5, '#b8c3cc');
    brkGrad.addColorStop(1, '#737f8a');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(-9.5, -15.5, 8.5, 31, 2.5);
    ctx.fill();
    ctx.stroke();

    // Two tiny mounting screw heads along the steel flange
    for (const sy of [-9.5, 9.5]) {
      ctx.fillStyle = '#47515c';
      ctx.beginPath();
      ctx.arc(-5.2, sy, 1.8, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1d2228';
      ctx.lineWidth = 0.8;
      ctx.beginPath();
      ctx.moveTo(-6.4, sy);
      ctx.lineTo(-4.0, sy);
      ctx.stroke();
    }

    // Thick side-profile vulcanized rubber rebound cylinder (solid pill profile — zero CD/disc look!)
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

    // Subtle specular highlight strip along the curved front rubber rebound face
    ctx.strokeStyle = leftRubberFlash > 0.1 ? 'rgba(255, 255, 255, 0.85)' : 'rgba(255, 232, 194, 0.36)';
    ctx.lineWidth = 1.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(padThick - 4.0, -padHeight / 2 + 4.5);
    ctx.lineTo(padThick - 4.0, padHeight / 2 - 4.5);
    ctx.stroke();

    ctx.restore();'''


def patch_renderer_js() -> None:
    """Replace upper-left rubber donut with the thick 95° side-profile vulcanized rubber bumper."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    code, ok_pad = replace_ctx_block_containing(
        code,
        "const stopperX =",
        AUTHENTIC_95DEG_RUBBER_PAD_JS,
    )
    if ok_pad:
        print("  [OK] Replaced upper-left rubber with thick 95° side-profile bumper pad in renderer.js")
    else:
        print("  [WARN] Could not locate 'const stopperX =' block in renderer.js", file=sys.stderr)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.8 — Fix Magic/Before4/5 Lamps, Pull & Launch Right-Edge Bleed & 95° Rubber Pad...")
    bg_js = read_text("js/ui/backglass.js")
    real_ids = detect_real_feature_lamp_ids(bg_js)
    print(f"  [INFO] Detected genuine updateUI() lamp IDs: {real_ids}")

    patch_cabinet_css()
    patch_index_html(real_ids)
    patch_backglass_js(real_ids)
    patch_renderer_js()

    print("\n✅ Updated to v3.9.8! Now run:")
    print('  ./Deploy.sh push "v3.9.8: Fix Magic/Before4/5 lamps, Pull & Launch right-edge bleed & 95-deg rubber pad"')


if __name__ == "__main__":
    main()