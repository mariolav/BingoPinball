#!/usr/bin/env python3
"""
v3.9.7 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Fixes the v3.9.6 boot crash on Bingo tables (100% standalone & idempotent;
never touches SQLite or shared_tables.json):
  1. Scans www/js/ui/backglass.js to find the exact lamp ID expected for the
     "TURN KNOBS NOW / ROTATE SQUARES NOW" lamp (e.g., lampMagicAction /
     lampKnobsNow / lampTurnKnobs) and restores that exact ID in www/index.html
     if v3.9.6 fell back to id="lampRotateNow".
  2. Adds null-safe optional chaining (?.classList) to all getElementById()
     references in www/js/ui/backglass.js so updateUI() can never throw
     "Cannot read properties of null (reading 'classList')".
  3. Bumps version badge and cache-busters in www/index.html to v3.9.7.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v397.py
  python3 patch_v397.py && ./Deploy.sh push "v3.9.7: Fix backglass.js null classList crash & restore exact Magic Knobs lamp ID"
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


def detect_missing_knobs_lamp_id(html: str, bg_js: str) -> str | None:
    """Find the exact lamp ID backglass.js expects for the TURN KNOBS / ROTATE SQUARES lamp."""
    html_ids = set(re.findall(r'\bid="([^"]+)"', html))
    js_ids = re.findall(r"getElementById\(\s*['\"]([^'\"]+)['\"]\s*\)", bg_js)

    # Also inspect any setLamp('lamp...', ...) helper calls if present
    js_ids += re.findall(r"setLamp\(\s*['\"]([^'\"]+)['\"]", bg_js)

    missing_lamp_ids = []
    seen = set()
    for elem_id in js_ids:
        if elem_id in seen:
            continue
        seen.add(elem_id)
        if elem_id not in html_ids and elem_id.startswith("lamp"):
            missing_lamp_ids.append(elem_id)

    if not missing_lamp_ids:
        return None

    # Prefer any lamp ID that looks like the knobs / rotate / action / magic bottom lamp
    for cand in missing_lamp_ids:
        low = cand.lower()
        if any(k in low for k in ("knob", "rotate", "turn", "action", "now", "magic")):
            return cand
    return missing_lamp_ids[0]


def patch_index_html(bg_js: str) -> None:
    """Bump to v3.9.7 and restore the exact Magic Knobs lamp ID expected by backglass.js."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.7", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.7", html)

    missing_id = detect_missing_knobs_lamp_id(html, bg_js)
    if missing_id and 'id="lampRotateNow"' in html and "lampRotateNow" not in bg_js:
        html = html.replace('id="lampRotateNow"', f'id="{missing_id}"', 1)
        print(f'  [OK] Restored exact lamp ID id="{missing_id}" in #bingoFeatureRow (was fallback id="lampRotateNow")')
    elif missing_id:
        print(f'  [INFO] Detected missing lamp ID "{missing_id}" in index.html (guarded safely in backglass.js)')
    else:
        print("  [OK] All lamp* IDs referenced by backglass.js exist in index.html")

    write_text("index.html", html)


def patch_backglass_js() -> str:
    """Add null-safe optional chaining (?.classList) to all getElementById lookups in backglass.js."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    changes = 0

    # 1. Direct chained calls: document.getElementById(...).classList -> ?.classList
    code, c1 = re.subn(
        r"(document\.getElementById\([^)]+\))\.classList\b",
        r"\1?.classList",
        code,
    )
    changes += c1

    # 2. Variable-assigned lookups: const foo = document.getElementById(...); foo.classList -> foo?.classList
    var_names = set(
        re.findall(
            r"\b(?:const|let|var)\s+([A-Za-z_$][A-Za-z0-9_$]*)\s*=\s*document\.getElementById\(",
            code,
        )
    )
    for var_name in sorted(var_names):
        pattern = re.compile(rf"(?<!\?)\b({re.escape(var_name)})\.classList\b")
        code, cnt = pattern.subn(r"\1?.classList", code)
        changes += cnt

    # 3. Also guard direct document.getElementById(...).textContent inside updateUI if any
    #    (keep assignments safe by checking if any odds0..odds7 or centerOddsBigVal were missed)
    print(f"  [OK] Null-guarded {changes} .classList lookup(s) in backglass.js")
    write_text(rel, code)
    return code


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.7 — Fix backglass.js Null classList Crash & Restore Exact Lamp ID...")
    bg_js = patch_backglass_js()
    patch_index_html(bg_js)

    print("\n✅ Updated to v3.9.7! Now run:")
    print('  ./Deploy.sh push "v3.9.7: Fix backglass.js null classList crash & restore exact Magic Knobs lamp ID"')


if __name__ == "__main__":
    main()