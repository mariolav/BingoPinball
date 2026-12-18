#!/usr/bin/env python3
"""
v3.9.24 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Adds a GPU-accelerated Fake-3D Cabinet Perspective View to the playfield:
       - FLAT (2D): classic top-down view
       - 3D TILT (14°): natural standing-at-the-cabinet perspective
       - 3D DEEP (22°): dramatic arcade cabinet depth
  2. Adds a subtle tempered-glass diagonal reflection sheen and 3D wooden front
     cabinet rail thickness beneath the tilted playfield (zero CPU overhead).
  3. Automatically flattens back to exact 2D whenever 🛠️ EDIT Mode is open so
     dragging, corner molding & 1px nudging remain pixel-accurate, then glides
     smoothly back into 3D when closing Edit Mode.
  4. Adds a sleek 📐 3D VIEW toggle button at the top-left of the playfield
     (symmetrical to 📜 HISTORY) and persists your chosen mode in localStorage.
  5. Bumps version badge and asset cache-busters in www/index.html to v3.9.24.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3924.py
  python3 patch_v3924.py && ./Deploy.sh push "v3.9.24: Add GPU fake-3D tilted pinball table view (Flat / 3D Tilt / 3D Deep)"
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


# =============================================================================
# 1. CSS: GPU 3D PERSPECTIVE TILT, WOOD CABINET FRONT EDGE & GLASS SHEEN
# =============================================================================
FAKE_3D_TABLE_CSS = r'''
/* === v3.9.24 GPU Fake-3D Tilted Pinball Cabinet View === */
section:has(#playfieldWrapper),
div:has(> #playfieldWrapper) {
  perspective: 1150px;
  perspective-origin: 50% 42%;
}

#playfieldWrapper {
  position: relative;
  transform-origin: 50% 56%;
  transition: transform 0.36s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.36s ease;
  will-change: transform;
}

/* Mode 1: Classic 3D Cabinet Tilt (14 degrees — comfortable everyday play) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper {
  transform: rotateX(14deg) scale(0.955);
  border-radius: 14px;
  box-shadow:
    0 9px 0 #3f210f,
    0 13px 0 #241107,
    0 24px 36px rgba(0, 0, 0, 0.76);
}

/* Mode 2: Deep Arcade 3D Cabinet Tilt (22 degrees — dramatic standing perspective) */
body.view-3d-deep:not(.edit-workbench-open) #playfieldWrapper {
  transform: rotateX(22deg) scale(0.915);
  transform-origin: 50% 58%;
  border-radius: 16px;
  box-shadow:
    0 13px 0 #472511,
    0 18px 0 #261207,
    0 32px 44px rgba(0, 0, 0, 0.84);
}

/* Subtle diagonal tempered-glass reflection sheen while in 3D view (pure CSS, zero CPU) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper::after,
body.view-3d-deep:not(.edit-workbench-open) #playfieldWrapper::after {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: inherit;
  pointer-events: none;
  z-index: 15;
  background: linear-gradient(
    122deg,
    rgba(255, 255, 255, 0.11) 0%,
    rgba(255, 255, 255, 0.03) 22%,
    rgba(255, 255, 255, 0) 40%,
    rgba(255, 255, 255, 0.04) 62%,
    rgba(255, 255, 255, 0) 76%
  );
  box-shadow: inset 0 1px 0 rgba(255, 245, 215, 0.28);
}

/* Always stay 100% flat 2D & hide the 3D toggle button while inside 🛠️ EDIT Mode */
body.edit-workbench-open #playfieldWrapper {
  transform: none !important;
  box-shadow: none !important;
}
body.edit-workbench-open #btnToggle3DView {
  display: none !important;
}
'''


def patch_cabinet_css() -> None:
    """Append v3.9.24 GPU Fake-3D table CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.24 GPU Fake-3D Tilted Pinball Cabinet View === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + FAKE_3D_TABLE_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Added GPU Fake-3D perspective & glass sheen CSS to cabinet.css")


# =============================================================================
# 2. HTML: ADD 📐 3D VIEW BUTTON & PERSISTENT SELF-CONTAINED TOGGLE SCRIPT
# =============================================================================
VIEW_3D_SCRIPT_HTML = r'''
  <!-- v3.9.24 Persistent Fake-3D Tilted Table View Toggle -->
  <script id="view3dToggleScript">
    (function () {
      const STORAGE_KEY = 'bingoPinball_view3d_v1';
      const MODES = [
        { id: 'off',  label: '📐 3D: OFF',  cls: null },
        { id: 'tilt', label: '📐 3D: TILT', cls: 'view-3d-tilt' },
        { id: 'deep', label: '📐 3D: DEEP', cls: 'view-3d-deep' }
      ];

      function applyMode(modeId) {
        const idx = MODES.findIndex(m => m.id === modeId);
        const active = MODES[idx >= 0 ? idx : 0];
        document.body.classList.remove('view-3d-tilt', 'view-3d-deep');
        if (active.cls) document.body.classList.add(active.cls);

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.textContent = active.label;
          btn.classList.toggle('from-cyan-200', active.id !== 'off');
          btn.classList.toggle('to-cyan-400', active.id !== 'off');
          btn.classList.toggle('from-amber-100', active.id === 'off');
          btn.classList.toggle('to-amber-300', active.id === 'off');
        }
        try { localStorage.setItem(STORAGE_KEY, active.id); } catch (_) {}
        return active.id;
      }

      function initView3D() {
        let current = 'off';
        try { current = localStorage.getItem(STORAGE_KEY) || 'off'; } catch (_) {}
        current = applyMode(current);

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            const curIdx = MODES.findIndex(m => m.id === current);
            const next = MODES[(curIdx + 1) % MODES.length];
            current = applyMode(next.id);
          });
        }
      }

      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initView3D);
      } else {
        initView3D();
      }
    })();
  </script>
'''


def patch_index_html() -> None:
    """Bump to v3.9.24, add 📐 3D VIEW button at top-left of playfield & wire toggle script."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.24", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.24", html)

    # 1. Add 📐 3D VIEW button at top-left of playfield (symmetrical to 📜 HISTORY on top-right)
    if 'id="btnToggle3DView"' not in html:
        btn_3d = (
            '\n        <button type="button" id="btnToggle3DView" title="Toggle Fake-3D Tilted Cabinet View (OFF / TILT 14° / DEEP 22°)"\n'
            '          class="absolute top-2 left-2 z-20 px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 '
            'text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 '
            'shadow-md hover:brightness-105 active:translate-y-px">\n'
            '          📐 3D: OFF\n'
            '        </button>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + btn_3d, 1)
            print("  [OK] Added 📐 3D VIEW button at top-left of playfield in index.html")
        else:
            print("  [ERROR] Could not locate #playfieldCanvas in index.html", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] 📐 3D VIEW button already present in index.html")

    # 2. Inject/refresh #view3dToggleScript right before </body>
    html = re.sub(
        r'\s*<!-- v3\.9\.24 Persistent Fake-3D Tilted Table View Toggle -->\s*<script id="view3dToggleScript">[\s\S]*?</script>\s*',
        "\n",
        html,
    )
    if "</body>" in html:
        html = html.replace("</body>", VIEW_3D_SCRIPT_HTML.rstrip() + "\n</body>", 1)
        print("  [OK] Injected #view3dToggleScript into index.html")
    else:
        print("  [ERROR] Could not locate </body> in index.html", file=sys.stderr)
        sys.exit(1)

    write_text("index.html", html)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.24 — GPU Fake-3D Tilted Pinball Table View...")
    patch_cabinet_css()
    patch_index_html()

    print("\n✅ Updated to v3.9.24! Now run:")
    print('  ./Deploy.sh push "v3.9.24: Add GPU fake-3D tilted pinball table view (Flat / 3D Tilt / 3D Deep)"')


if __name__ == "__main__":
    main()