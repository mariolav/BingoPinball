#!/usr/bin/env python3
"""
v3.9.4 Complete Standalone Patcher (Step 2) for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Full-Height Side-Docked Edit Workbench:
     - When 🛠️ EDIT is active on desktop/tablet landscape (>= 1024px), the
       cabinet shifts into a spacious 3-column workbench:
         [ Live Backglass Peek (~19%) ] | [ Side-Docked Tools (~300px) ] | [ HUGE Full-Height Playfield (1fr) ]
     - Hides the bottom gameplay controls (#flipperBar, plunger/nudge bar) during
       editing so the playfield canvas expands to 100% of the screen height.
     - Arranges the side-docked tools logically: Save/Undo/Reset/Close at top,
       uniform 3-column tool grid, Selected Part Inspector, and Layout/Theme tools.
     - Automatically restores the exact normal 50/50 cabinet layout when closing Edit Mode.
  2. Triggers an immediate + follow-up renderer.resize() when opening/closing Edit
     Mode so the playfield snaps crisply to full height at HiDPI resolution.
  3. Bumps version badge and cache-busters in www/index.html to v3.9.4.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v394.py
  python3 patch_v394.py && ./Deploy.sh push "v3.9.4: Full-height side-docked Edit Workbench with live Backglass peek"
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
# 1. CSS: FULL-HEIGHT SIDE-DOCKED EDIT WORKBENCH + LIVE BACKGLASS PEEK
# =============================================================================
V394_WORKBENCH_CSS = r'''
/* === v3.9.4 Full-Height Side-Docked Edit Workbench with Live Backglass Peek === */
@media (min-width: 1024px) {
  /* Shift main cabinet grid into: [Backglass Peek] [Side Workbench Tools] [HUGE Playfield] */
  body.edit-workbench-open main,
  body.edit-workbench-open .cabinet-grid-host {
    display: grid !important;
    grid-template-columns: minmax(150px, 19%) minmax(280px, 304px) 1fr !important;
    gap: 8px !important;
    align-items: stretch !important;
  }

  /* Column 1: Live Backglass Peek (shows real-time glass art & theme updates!) */
  body.edit-workbench-open #backglassPanel {
    grid-column: 1 / 2 !important;
    min-width: 0 !important;
    overflow: hidden !important;
    opacity: 0.92;
    position: relative;
  }
  body.edit-workbench-open #backglassPanel .bingo-card-sizer {
    max-width: 100% !important;
  }
  body.edit-workbench-open #backglassPanel #oddsLeftWing,
  body.edit-workbench-open #backglassPanel #oddsRightWing,
  body.edit-workbench-open #backglassPanel #bingoShowtimePanel,
  body.edit-workbench-open #backglassPanel #bottomActionRow {
    display: none !important;
  }

  /* Column 2: Side-Docked Logical Tool Workbench */
  body.edit-workbench-open #tableEditorBar {
    grid-column: 2 / 3 !important;
    display: flex !important;
    flex-direction: column !important;
    gap: 8px !important;
    height: 100% !important;
    max-height: calc(100dvh - 16px) !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
    padding: 8px !important;
    scrollbar-width: thin;
  }

  /* Row 1 inside sidebar: stack Save/Undo/Reset/Close on TOP, then 3-col Add/Mode Tool Grid */
  body.edit-workbench-open #tableEditorBar > div:nth-child(1) {
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 8px !important;
  }
  body.edit-workbench-open #tableEditorBar > div:nth-child(1) > div:nth-child(2) {
    order: -1 !important;
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 4px !important;
    padding-bottom: 6px;
    border-bottom: 1px solid rgba(56, 232, 255, 0.28);
  }
  body.edit-workbench-open #tableEditorBar > div:nth-child(1) > div:nth-child(2) #edCloseBtn {
    grid-column: span 2 / span 2;
  }
  body.edit-workbench-open #tableEditorBar > div:nth-child(1) > div:nth-child(1) {
    display: grid !important;
    grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
    gap: 4px !important;
  }
  body.edit-workbench-open #tableEditorBar .ed-tool-btn {
    padding: 5px 4px !important;
    text-align: center !important;
    white-space: nowrap !important;
  }

  /* Row 2 inside sidebar: Selected Part Inspector block, then Layout & Artwork block */
  body.edit-workbench-open #tableEditorBar > div:nth-child(2) {
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 8px !important;
  }
  body.edit-workbench-open #tableEditorBar > div:nth-child(2) > div:nth-child(1) {
    display: flex !important;
    flex-wrap: wrap !important;
    align-items: center !important;
    gap: 5px !important;
    background: rgba(0, 0, 0, 0.35);
    border: 1px solid rgba(56, 232, 255, 0.22);
    border-radius: 8px;
    padding: 6px;
  }
  body.edit-workbench-open #tableEditorBar > div:nth-child(2) > div:nth-child(2) {
    display: grid !important;
    grid-template-columns: repeat(2, minmax(0, 1fr)) !important;
    gap: 4px !important;
    background: rgba(0, 0, 0, 0.28);
    border: 1px solid rgba(192, 132, 252, 0.24);
    border-radius: 8px;
    padding: 6px;
  }
  body.edit-workbench-open #tableEditorBar #edLabelText {
    width: 100% !important;
    min-width: 110px;
  }

  /* Contextual sub-bars (Align, Same-Size, Spring Log) fit cleanly inside sidebar */
  body.edit-workbench-open #edAlignBar,
  body.edit-workbench-open #edSizeBar,
  body.edit-workbench-open #edSpringLogBar {
    flex-direction: column !important;
    align-items: stretch !important;
    gap: 6px !important;
  }

  /* Column 3: HUGE Full-Height Playfield Section */
  body.edit-workbench-open section:has(#playfieldCanvas),
  body.edit-workbench-open div:has(> #playfieldWrapper) {
    grid-column: 3 / 4 !important;
    height: 100% !important;
    max-height: calc(100dvh - 16px) !important;
    min-height: 0 !important;
    padding: 4px !important;
    display: flex !important;
    flex-direction: column !important;
  }

  /* Hide gameplay-only bottom controls while editing so the table fills 100% height! */
  body.edit-workbench-open #flipperBar,
  body.edit-workbench-open section:has(#playfieldCanvas) > div:not(#playfieldWrapper):not(#tableEditorBar) {
    display: none !important;
  }

  body.edit-workbench-open #playfieldWrapper {
    flex: 1 1 auto !important;
    height: 100% !important;
    min-height: 0 !important;
    width: 100% !important;
  }
}
'''


def patch_cabinet_css() -> None:
    """Append v3.9.4 Side-Docked Full-Height Edit Workbench CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.4 Full-Height Side-Docked Edit Workbench with Live Backglass Peek === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + V394_WORKBENCH_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Added v3.9.4 Full-Height Side-Docked Edit Workbench CSS to cabinet.css")


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.9.4."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.4", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.4", html)
    write_text("index.html", html)


# =============================================================================
# 2. TABLEEDITOR.JS: DOCK #tableEditorBar AS SIDE WORKBENCH & FULL-HEIGHT RESIZE
# =============================================================================
DOCK_HELPER_JS = r'''  // v3.9.4 Side-Docked Full-Height Workbench Portal (moves #tableEditorBar beside the huge playfield)
  let editorOrigParent = null;
  let editorOrigNext = null;

  function applyWorkbenchDock(isOpen) {
    const bgPanel = document.getElementById('backglassPanel');
    const gridHost = bgPanel ? bgPanel.parentElement : null;
    if (gridHost) gridHost.classList.add('cabinet-grid-host');

    if (barEl && gridHost) {
      if (isOpen) {
        if (!editorOrigParent) {
          editorOrigParent = barEl.parentElement;
          editorOrigNext = barEl.nextSibling;
        }
        if (barEl.parentElement !== gridHost) {
          gridHost.insertBefore(barEl, bgPanel.nextSibling);
        }
      } else if (editorOrigParent && barEl.parentElement !== editorOrigParent) {
        if (editorOrigNext && editorOrigNext.parentElement === editorOrigParent) {
          editorOrigParent.insertBefore(barEl, editorOrigNext);
        } else {
          editorOrigParent.appendChild(barEl);
        }
      }
    }

    document.body.classList.toggle('edit-workbench-open', Boolean(isOpen));
    requestAnimationFrame(() => {
      if (renderer && renderer.resize) renderer.resize();
      const t = resolveTable();
      if (t && backglass && backglass.renderMatchingBackglassArt) {
        backglass.renderMatchingBackglassArt(t);
      }
    });
    setTimeout(() => {
      if (renderer && renderer.resize) renderer.resize();
    }, 80);
  }
'''


def patch_table_editor_js() -> None:
    """Wire applyWorkbenchDock(active) into toggle() inside www/js/ui/tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    if "function applyWorkbenchDock(" not in code:
        anchor = "  function toggle(forceState = null) {"
        if anchor in code:
            code = code.replace(anchor, DOCK_HELPER_JS + "\n" + anchor, 1)
            print("  [OK] Added applyWorkbenchDock() side-docking helper to tableEditor.js")
        else:
            print("  [ERROR] Could not locate toggle() in tableEditor.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] applyWorkbenchDock() already present in tableEditor.js")

    # Invoke applyWorkbenchDock(active) inside toggle() right before renderer.resize()
    if "applyWorkbenchDock(active);" not in code:
        target = "    backglass.updateUI();\n    renderer.resize();"
        replacement = "    backglass.updateUI();\n    applyWorkbenchDock(active);\n    renderer.resize();"
        if target in code:
            code = code.replace(target, replacement, 1)
            print("  [OK] Wired applyWorkbenchDock(active) into toggle() in tableEditor.js")
        else:
            print("  [WARN] Could not locate backglass.updateUI()/renderer.resize() in toggle()", file=sys.stderr)
    else:
        print("  [OK] toggle() already calls applyWorkbenchDock(active)")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.4 (Step 2) — Full-Height Side-Docked Edit Workbench with Live Backglass Peek...")
    patch_cabinet_css()
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.4! Now run:")
    print('  ./Deploy.sh push "v3.9.4: Full-height side-docked Edit Workbench with live Backglass peek"')


if __name__ == "__main__":
    main()