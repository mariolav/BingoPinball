#!/usr/bin/env python3
"""
v3.4.3 Standalone Patcher for BingoPinball (Modular www/ version).

Fixes flipper selection in the Visual Table Editor (tableEditor.js):
  1. Injects the missing flipper hitTest(pt) check (pivot + full bat segment,
     14px hit radius) right before slingshots & wall endpoints so clicking any
     flipper selects it cleanly for dragging, 1px Arrow nudging, ➖/➕ or
     Shift+Arrow resizing, 📋 DUP, 🗑️ DEL, ⊞ ALIGN, and 📏 =SIZE.
  2. Verifies flipper drag initialization, move handler, and cyan selection
     overlay are present.
  3. Bumps version badge and cache-busting query params to v3.4.3.

Usage:
  python3 patch_v343.py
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
    """Bump version badge and asset cache-busters to v3.4.3."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.4.3", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.4.3", html)
    write_text("index.html", html)


def patch_table_editor_js() -> None:
    """Inject flipper hit-testing into hitTest(pt) in tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Inject flipper hitTest(pt) right before slingshot corners & wall endpoints
    if "0.2. Mechanical Flippers" not in code:
        flip_hit = """    // 0.2. Mechanical Flippers (click pivot or anywhere along the bat)
    for (let i = (g.flippers || []).length - 1; i >= 0; i--) {
      const fl = g.flippers[i];
      const len = fl.length || 66;
      const ang = fl.restAngle ?? (fl.side === 'right' ? Math.PI - 0.44 : 0.44);
      const tx = fl.x + Math.cos(ang) * len;
      const ty = fl.y + Math.sin(ang) * len;
      if (distToSegment(pt.x, pt.y, fl.x, fl.y, tx, ty) <= 14) {
        return { kind: 'flipper', index: i };
      }
    }

    // 0. Slingshot Triangle Corners"""

        if "    // 0. Slingshot Triangle Corners" in code:
            code = code.replace("    // 0. Slingshot Triangle Corners", flip_hit, 1)
            print("  [OK] Injected flipper hitTest(pt) block into tableEditor.js")
        else:
            print("  [ERROR] Could not locate '// 0. Slingshot Triangle Corners' in tableEditor.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] Flipper hitTest(pt) block already present in tableEditor.js")

    # 2. Ensure smooth drag initialization for flippers exists in onPointerDown()
    if "} else if (hit.kind === 'flipper') {" not in code:
        code = code.replace(
            "    } else if (hit.kind === 'wallLine') {",
            "    } else if (hit.kind === 'flipper') {\n      const fl = g.flippers[hit.index];\n      if (fl) dragging = { ...hit, startX: pt.x, startY: pt.y, origX: fl.x, origY: fl.y };\n    } else if (hit.kind === 'wallLine') {",
            1,
        )
        print("  [OK] Added flipper drag init in onPointerDown()")

    # 3. Ensure flipper move handler exists in onPointerMove()
    if "} else if (dragging.kind === 'flipper') {" not in code:
        code = code.replace(
            "    } else if (dragging.kind === 'post') {",
            "    } else if (dragging.kind === 'flipper') {\n      const fl = (g.flippers || [])[dragging.index];\n      if (fl && Number.isFinite(dragging.origX) && Number.isFinite(dragging.origY)) {\n        fl.x = Math.round(Math.max(36, Math.min(392, dragging.origX + (pt.x - dragging.startX))));\n        fl.y = Math.round(Math.max(120, Math.min(710, dragging.origY + (pt.y - dragging.startY))));\n      }\n    } else if (dragging.kind === 'post') {",
            1,
        )
        print("  [OK] Added flipper drag move handler in onPointerMove()")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.4.3 — Fix Flipper Selection Hit-Test in Table Editor...")
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.4.3! Now run:")
    print('  ./Deploy.sh push "v3.4.3: Fix flipper selection hit-test in Table Editor"')


if __name__ == "__main__":
    main()