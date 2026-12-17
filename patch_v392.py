#!/usr/bin/env python3
"""
v3.9.2 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Fixes the ☰ MENU dropdown layering permanently (100% standalone & idempotent;
never touches SQLite or shared_tables.json):
  1. Portals #cabMenuDropdown directly to document.body with position: fixed
     and z-index: 99999, dynamically anchored right under #btnCabMenu so it
     escapes every CSS stacking context inside #backglassPanel (credit wheels,
     Bingo Card, and 5X-8X side medallions can never overlap it).
  2. Raises the ancestor marquee header z-index via :has(#cabMenuWrap) in
     www/css/cabinet.css as a secondary CSS safeguard.
  3. Bumps version badge and cache-busters in www/index.html to v3.9.2.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v392.py
  python3 patch_v392.py && ./Deploy.sh push "v3.9.2: Portal ☰ MENU dropdown to top layer above credit wheels & Bingo card"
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


V392_CSS = r'''
/* === v3.9.2 Bulletproof Top-Layer ☰ MENU Portal === */
#backglassPanel > *:has(#cabMenuWrap),
*:has(> #cabMenuWrap) {
  position: relative !important;
  z-index: 90 !important;
  overflow: visible !important;
}

#cabMenuDropdown {
  z-index: 99999 !important;
  background: rgba(16, 11, 22, 0.97) !important;
  box-shadow: 0 18px 42px rgba(0, 0, 0, 0.92), 0 0 0 1px rgba(255, 210, 90, 0.35);
}
'''


PORTAL_SCRIPT_HTML = r'''
  <!-- v3.9.2 Top-Layer Portal for ☰ MENU Dropdown (escapes all backglass stacking contexts) -->
  <script id="cabMenuPortalScript">
    (function () {
      function initCabMenuPortal() {
        const btn = document.getElementById('btnCabMenu');
        const dd = document.getElementById('cabMenuDropdown');
        if (!btn || !dd) return;

        // Move dropdown directly to <body> so credit wheels & Bingo card can never paint over it
        if (dd.parentElement !== document.body) {
          document.body.appendChild(dd);
        }

        function positionDropdown() {
          if (dd.classList.contains('hidden')) return;
          const r = btn.getBoundingClientRect();
          dd.style.position = 'fixed';
          dd.style.top = Math.round(r.bottom + 6) + 'px';
          dd.style.right = Math.max(8, Math.round(window.innerWidth - r.right)) + 'px';
          dd.style.left = 'auto';
          dd.style.zIndex = '99999';
        }

        // Reposition immediately whenever the dropdown's hidden class toggles
        const obs = new MutationObserver(positionDropdown);
        obs.observe(dd, { attributes: true, attributeFilter: ['class'] });

        btn.addEventListener('click', () => requestAnimationFrame(positionDropdown));
        window.addEventListener('resize', positionDropdown);
        window.addEventListener('scroll', positionDropdown, true);
      }

      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initCabMenuPortal);
      } else {
        initCabMenuPortal();
      }
    })();
  </script>
'''


def patch_cabinet_css() -> None:
    """Append v3.9.2 top-layer menu portal CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.2 Bulletproof Top-Layer ☰ MENU Portal === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + V392_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Updated top-layer ☰ MENU CSS in cabinet.css")


def patch_index_html() -> None:
    """Bump to v3.9.2 and inject the top-layer #cabMenuPortalScript before </body>."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.2", html)

    # Remove any prior copy of #cabMenuPortalScript before inserting cleanly
    html = re.sub(
        r'\s*(?:<!--[^>]*cabMenuPortalScript[^>]*-->\s*)?(?:<!--[^>]*Top-Layer Portal[^>]*-->\s*)?<script id="cabMenuPortalScript">[\s\S]*?</script>\s*',
        "\n",
        html,
    )

    if "</body>" in html:
        html = html.replace("</body>", PORTAL_SCRIPT_HTML.rstrip() + "\n</body>", 1)
        print("  [OK] Injected #cabMenuPortalScript (document.body portal) into index.html")
    else:
        print("  [ERROR] Could not locate </body> in index.html", file=sys.stderr)
        sys.exit(1)

    write_text("index.html", html)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.2 — Bulletproof Top-Layer ☰ MENU Portal...")
    patch_cabinet_css()
    patch_index_html()

    print("\n✅ Updated to v3.9.2! Now run:")
    print('  ./Deploy.sh push "v3.9.2: Portal ☰ MENU dropdown to top layer above credit wheels & Bingo card"')


if __name__ == "__main__":
    main()