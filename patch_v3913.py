#!/usr/bin/env python3
"""
v3.9.13 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Removes the misplaced standupCorner/standupTarget (+ dx / + dy) block that
     v3.9.11 accidentally injected into updateInspectorUI() in
     www/js/ui/tableEditor.js (which threw `ReferenceError: dx is not defined`
     and aborted onPointerDown before dragging could start).
  2. Properly inserts that 1px Arrow-key nudge block strictly inside
     nudgeSelectedByKey(dx, dy) so both mouse dragging AND 1px Arrow nudging
     work seamlessly on Standup Banks and their 4 molding corners.
  3. Bumps version badge and asset cache-busters in www/index.html to v3.9.13.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3913.py
  python3 patch_v3913.py && ./Deploy.sh push "v3.9.13: Fix ReferenceError dx in updateInspectorUI & restore Standup Bank dragging"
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
    """Bump version badge and asset cache-busters to v3.9.13."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.13", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.13", html)
    write_text("index.html", html)


def patch_table_editor_js() -> None:
    """Remove misplaced +dx/+dy block from updateInspectorUI() and place it inside nudgeSelectedByKey()."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Remove the misplaced standupCorner/standupTarget nudge snippet from updateInspectorUI()
    insp_start = code.find("function updateInspectorUI(")
    sync_start = code.find("function syncLiveTable(", insp_start if insp_start != -1 else 0)
    if insp_start == -1 or sync_start == -1:
        print("  [ERROR] Could not locate updateInspectorUI() bounds in tableEditor.js", file=sys.stderr)
        sys.exit(1)

    insp_chunk = code[insp_start:sync_start]
    misplaced_re = re.compile(
        r"([ \t]*)\} else if \(selected\.kind === 'standupCorner'\) \{[\s\S]*?"
        r"syncStandupCenter\(item\);\n[ \t]*\} else if \(selected\.kind === 'helpCard'\) \{"
    )
    cleaned_insp, removed_cnt = misplaced_re.subn(
        r"\1} else if (selected.kind === 'helpCard') {",
        insp_chunk,
        count=1,
    )
    if removed_cnt:
        code = code[:insp_start] + cleaned_insp + code[sync_start:]
        print("  [OK] Removed misplaced +dx/+dy Standup nudge block from updateInspectorUI() in tableEditor.js")
    else:
        print("  [OK] updateInspectorUI() is already clean (no misplaced dx/dy block)")

    # 2. Insert the 1px Arrow-key nudge branches strictly inside nudgeSelectedByKey(dx, dy)
    nudge_start = code.find("function nudgeSelectedByKey(")
    resize_start = code.find("function resizeSelectedByKey(", nudge_start if nudge_start != -1 else 0)
    if nudge_start != -1 and resize_start != -1:
        nudge_chunk = code[nudge_start:resize_start]
        if "selected.kind === 'standupTarget'" not in nudge_chunk:
            anchor = "    } else if (selected.kind === 'helpCard') {"
            standup_nudge = (
                "    } else if (selected.kind === 'standupCorner') {\n"
                "      const pts = ensureStandupPts(item);\n"
                "      if (pts[selected.corner]) {\n"
                "        pts[selected.corner].x = Math.round(Math.max(24, Math.min(416, pts[selected.corner].x + dx)));\n"
                "        pts[selected.corner].y = Math.round(Math.max(26, Math.min(710, pts[selected.corner].y + dy)));\n"
                "        syncStandupCenter(item);\n"
                "      }\n"
                "    } else if (selected.kind === 'standupTarget') {\n"
                "      const pts = ensureStandupPts(item);\n"
                "      item.pts = pts.map(p => clampPlayfield(p.x + dx, p.y + dy));\n"
                "      syncStandupCenter(item);\n"
                "    } else if (selected.kind === 'helpCard') {"
            )
            if anchor in nudge_chunk:
                nudge_chunk = nudge_chunk.replace(anchor, standup_nudge, 1)
                code = code[:nudge_start] + nudge_chunk + code[resize_start:]
                print("  [OK] Placed standupTarget & standupCorner 1px Arrow nudge cleanly inside nudgeSelectedByKey()")
            else:
                print("  [WARN] Could not locate helpCard anchor inside nudgeSelectedByKey()", file=sys.stderr)
        else:
            print("  [OK] nudgeSelectedByKey() already handles standupTarget & standupCorner")
    else:
        print("  [WARN] Could not locate nudgeSelectedByKey() bounds in tableEditor.js", file=sys.stderr)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.13 — Fix ReferenceError dx in updateInspectorUI & Restore Standup Dragging...")
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.13! Now run:")
    print('  ./Deploy.sh push "v3.9.13: Fix ReferenceError dx in updateInspectorUI & restore Standup Bank dragging"')


if __name__ == "__main__":
    main()