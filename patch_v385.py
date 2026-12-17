#!/usr/bin/env python3
"""
v3.8.5 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.8.4 (100% self-contained & idempotent):
  1. Keeps the 18 jeweled bulbs in ★ BALLY SHOWTIME LIGHTS ★ chasing smoothly
     throughout active gameplay (not stopping on game start).
  2. Exports your fixed standard tables from http://localhost:8190/api/tables,
     automatically filtering out all custom-* MOD tables, and writes them to
     www/tables/shared_tables.json so every Dockhand update automatically loads
     your fixed layouts as the default for your brother.
  3. Bumps version badge and asset cache-busters in www/index.html to v3.8.5.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v385.py
  python3 patch_v385.py && ./Deploy.sh push "v3.8.5: Continuous Showtime lights & bundle 6 fixed tables as default"
"""

import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")
API_URL = "http://localhost:8190/api/tables"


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
    """Bump version badge and asset cache-busters to v3.8.5."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.8.5", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.8.5", html)
    write_text("index.html", html)


def patch_backglass_js() -> None:
    """Keep ★ BALLY SHOWTIME LIGHTS ★ bulbs chasing continuously during active gameplay."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    old_branch = """        } else {
          // Subtle steady glow on every 4th bulb during active ball play
          b.classList.toggle('bulb-lit', i % 4 === 0);
        }"""

    new_branch = """        } else {
          // Keep jeweled Showtime bulbs chasing smoothly throughout active gameplay!
          b.classList.toggle('bulb-lit', (i + attractTick) % 3 === 0);
        }"""

    if old_branch in code:
        code = code.replace(old_branch, new_branch, 1)
        print("  [OK] Updated Showtime bulbs to keep chasing continuously during active gameplay")
    elif "Keep jeweled Showtime bulbs chasing smoothly" in code:
        print("  [OK] Continuous Showtime bulb chase already enabled in backglass.js")
    else:
        print("  [WARN] Could not locate Showtime bulb play-state branch in backglass.js", file=sys.stderr)

    write_text(rel, code)


def bundle_fixed_tables_for_brother() -> None:
    """Fetch live SQLite tables, exclude custom-* MODs, and save to www/tables/shared_tables.json."""
    try:
        with urllib.request.urlopen(API_URL, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"  [WARN] Could not reach {API_URL} ({exc}); skipping shared_tables.json bundle.", file=sys.stderr)
        return

    all_rows = data.get("tables", []) if isinstance(data, dict) else []
    kept = []
    skipped = []

    for row in all_rows:
        if not isinstance(row, dict) or not row.get("id"):
            continue
        tid = str(row["id"])
        tname = str(row.get("name", tid))
        # Exclude any custom-* MOD tables so only the clean fixed standard tables are bundled
        if tid.startswith("custom-"):
            skipped.append(f"{tname} ({tid})")
        else:
            kept.append(row)

    bundle = {
        "ok": True,
        "exportedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "tables": kept,
    }
    write_text("tables/shared_tables.json", json.dumps(bundle, indent=2) + "\n")

    print(f"  [OK] Bundled {len(kept)} fixed standard table(s) into www/tables/shared_tables.json:")
    for r in kept:
        print(f"       + {r.get('name')} ({r.get('id')})")
    if skipped:
        print(f"  [OK] Excluded {len(skipped)} MOD table(s):")
        for s in skipped:
            print(f"       - {s}")


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.8.5 — Continuous Showtime Lights & Bundle Fixed Tables as Default...")
    patch_index_html()
    patch_backglass_js()
    bundle_fixed_tables_for_brother()

    print("\n✅ Updated to v3.8.5! Now run:")
    print('  ./Deploy.sh push "v3.8.5: Continuous Showtime lights & bundle 6 fixed tables as default"')


if __name__ == "__main__":
    main()