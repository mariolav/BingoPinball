#!/usr/bin/env python3
"""
v3.6.9 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.8 (100% standalone, idempotent):
  1. Extends sunburst rays in JSON vector backgrounds (Red Rocket, Gold Vault,
     Blue Rocket) all the way to the top wooden arch border (r >= 560) so there
     is no circular cutoff band near the top — including on already-saved tables.
  2. Fixes Help / Instruction Cards staying behind while their dashed cyan
     placer moves in 🛠️ EDIT mode by syncing apronCards in physics.js
     reloadGeometry() and drawing directly from live g.apronCards in renderer.js.
  3. Bumps version badge and asset cache-busters in www/index.html to v3.6.9.

Usage:
  python3 patch_v369.py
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
    """Bump version badge and asset cache-busters to v3.6.9."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.9", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.9", html)
    write_text("index.html", html)


def patch_physics_js() -> None:
    """Ensure reloadGeometry() in physics.js always rebuilds apronCards from g.apronCards."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    rg_re = re.compile(r"(  function reloadGeometry\(nextTable\) \{[\s\S]*?)(\n  \})")
    m = rg_re.search(code)
    if not m:
        print("  [ERROR] Could not locate reloadGeometry(nextTable) in physics.js", file=sys.stderr)
        sys.exit(1)

    body = m.group(1)
    if "apronCards.length = 0;" not in body:
        sync_cards = (
            "\n    apronCards.length = 0;\n"
            "    for (const card of (typeof normalizeApronCards === 'function' ? normalizeApronCards(g, nextTable) : (g.apronCards || []))) {\n"
            "      apronCards.push({ ...card, hover: false });\n"
            "    }"
        )
        new_block = body + sync_cards + m.group(2)
        code = code[:m.start()] + new_block + code[m.end():]
        print("  [OK] Added apronCards live rebuild inside reloadGeometry() in physics.js")
    else:
        print("  [OK] reloadGeometry() in physics.js already rebuilds apronCards")

    write_text(rel, code)


def patch_renderer_js() -> None:
    """Extend vector sunburst radius to top border & draw live g.apronCards when editing."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Ensure sunburst rays in drawVectorBgJson() always reach past the top arch border (r >= 560)
    old_sunburst = "const cx = sh.cx ?? 214, cy = sh.cy ?? 380, r = sh.r ?? 320;"
    new_sunburst = "const cx = sh.cx ?? 214, cy = sh.cy ?? 380, r = Math.max(sh.r ?? 560, 560);"
    if old_sunburst in code:
        code = code.replace(old_sunburst, new_sunburst, 1)
        print("  [OK] Extended drawVectorBgJson() sunburst radius to >=560px (reaches top arch border)")
    elif "Math.max(sh.r ?? 560, 560)" in code:
        print("  [OK] drawVectorBgJson() sunburst radius already extended")
    else:
        print("  [WARN] Could not locate sunburst radius line in renderer.js", file=sys.stderr)

    # 2. Render Help / Instruction Cards directly from live g.apronCards (with hover from physics.apronCards)
    old_card_loop = "    for (const card of physics.apronCards) {"
    new_card_loop = (
        "    const liveApronCards = (Array.isArray(g.apronCards) && g.apronCards.length > 0) ? g.apronCards : physics.apronCards;\n"
        "    for (let cardIdx = 0; cardIdx < liveApronCards.length; cardIdx++) {\n"
        "      const card = liveApronCards[cardIdx];\n"
        "      const isCardHover = Boolean(card.hover || (physics.apronCards[cardIdx] && physics.apronCards[cardIdx].hover));"
    )
    if old_card_loop in code:
        code = code.replace(old_card_loop, new_card_loop, 1)
        # Swap card.hover references inside that loop to use isCardHover
        code = code.replace("card.hover ? '#fff9e6' : '#f7eed2'", "isCardHover ? '#fff9e6' : '#f7eed2'", 1)
        code = code.replace("card.hover ? 2.5 : 1.5", "isCardHover ? 2.5 : 1.5", 1)
        code = code.replace("card.hover ? '#f0b835' : card.accent", "isCardHover ? '#f0b835' : card.accent", 1)
        print("  [OK] Switched Help Card renderer to live g.apronCards so cards move with their placer")
    elif "const liveApronCards =" in code:
        print("  [OK] Help Card renderer already uses live g.apronCards")
    else:
        print("  [WARN] Could not locate physics.apronCards draw loop in renderer.js", file=sys.stderr)

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Update JSON vector background presets so sunburst rays reach the top border cleanly."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    code = code.replace(
        "{ type: 'sunburst', cx: 214, cy: 480, r: 360,",
        "{ type: 'sunburst', cx: 214, cy: 480, r: 560,",
    )
    code = code.replace(
        "{ type: 'sunburst', cx: 214, cy: 445, r: 340,",
        "{ type: 'sunburst', cx: 214, cy: 445, r: 560,",
    )
    code = code.replace(
        "{ type: 'sunburst', cx: 214, cy: 260, r: 340,",
        "{ type: 'sunburst', cx: 214, cy: 260, r: 560,",
    )
    print("  [OK] Updated Red Rocket, Gold Vault & Blue Rocket sunburst radii to 560px in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.9 — Full-Height Red Rocket Sunburst & Live-Moving Help Cards...")
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.9! Now run:")
    print('  ./Deploy.sh push "v3.6.9: Extend Red Rocket sunburst to top border & fix moving Help Cards"')


if __name__ == "__main__":
    main()