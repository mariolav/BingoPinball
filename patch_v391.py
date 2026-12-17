#!/usr/bin/env python3
"""
v3.9.1 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Raises the top-marquee ☰ MENU dropdown stacking context (z-index: 80/95)
     so the menu floats cleanly ABOVE the 4-digit credit wheels, Bingo Card,
     and 5X-8X side medallions.
  2. Reliably tags the enclosing <div> around #btnStartGame as #bottomActionRow
     (with shrink-0 + sticky bottom positioning) and compacts backglass spacing
     so BET / ADVANCE, EXTRA BALL, COLLECT WIN, and +10 CREDITS stay visible on
     both extra-wide Mac screens and iPads.
  3. Fixes Bally Showtime Lights:
       - Pressing BET / ADVANCE triggers the full 5-box Showtime light show
         just like +10 CREDITS.
       - Computes consecutive 3-, 4-, and 5-in-line runs directly from the 5x5
         Bingo Card cells so 3 IN LINE, 4 IN LINE, and ★ 5 LINE ★ always light
         up accurately (including during Glass Off testing).
  4. Bumps version badge and cache-busters in www/index.html to v3.9.1.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v391.py
  python3 patch_v391.py && ./Deploy.sh push "v3.9.1: Fix Menu z-index, sticky iPad/Mac Bet row & Showtime 4/5-line lights"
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


def replace_js_function(code: str, signature_prefix: str, replacement: str) -> tuple[str, bool]:
    """Replace a JS function block using comment- and string-safe balanced curly braces."""
    start = code.find(signature_prefix)
    if start == -1:
        return code, False
    brace_open = code.find("{", start)
    if brace_open == -1:
        return code, False

    depth = 0
    pos = brace_open
    in_single = False
    in_double = False
    in_template = False
    in_line_comment = False
    in_block_comment = False
    escaped = False

    while pos < len(code):
        ch = code[pos]
        nxt = code[pos + 1] if pos + 1 < len(code) else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
            pos += 1
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                pos += 2
                continue
            pos += 1
            continue
        if escaped:
            escaped = False
            pos += 1
            continue
        if ch == "\\" and (in_single or in_double or in_template):
            escaped = True
            pos += 1
            continue
        if in_single:
            if ch == "'":
                in_single = False
        elif in_double:
            if ch == '"':
                in_double = False
        elif in_template:
            if ch == "`":
                in_template = False
        else:
            if ch == "/" and nxt == "/":
                in_line_comment = True
                pos += 2
                continue
            if ch == "/" and nxt == "*":
                in_block_comment = True
                pos += 2
                continue
            if ch == "'":
                in_single = True
            elif ch == '"':
                in_double = True
            elif ch == "`":
                in_template = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return code[:start] + replacement + code[pos + 1:], True
        pos += 1

    return code, False


# =============================================================================
# 1. CSS: TOP-LAYER ☰ MENU + STICKY IPAD / WIDE-MAC ACTION BAR
# =============================================================================
V391_CSS = r'''
/* === v3.9.1 Responsive iPad/Mac Layout Fix & Top-Layer ☰ MENU Dropdown === */
html, body {
  min-height: 100dvh;
}

#backglassPanel {
  max-height: 100dvh;
  overflow-y: auto;
  overflow-x: hidden;
  scrollbar-width: thin;
}

#bottomActionRow {
  position: sticky;
  bottom: 0;
  z-index: 35;
  flex-shrink: 0;
  padding-top: 4px;
  padding-bottom: 2px;
  background: linear-gradient(180deg, rgba(16, 10, 26, 0) 0%, rgba(16, 10, 26, 0.92) 26%, rgba(12, 8, 20, 0.98) 100%);
}

/* Compact vertical rhythm on iPad landscape & wide/short desktop viewports */
@media (max-height: 860px) {
  #bingoShowtimePanel {
    min-height: 58px !important;
    padding: 4px 6px !important;
    gap: 4px !important;
    margin-top: 4px !important;
  }
  #bingoShowtimePanel .show-medallion {
    padding: 3px 3px !important;
  }
  #bingoFeatureRow {
    margin-top: 4px !important;
  }
  #bingoExtraStrip {
    margin-top: 4px !important;
  }
}

/* Top-Marquee Pull-Down Menu: always floats ABOVE credit wheels, Bingo card & 5X-8X medallions */
.marquee-header {
  position: relative !important;
  z-index: 80 !important;
  overflow: visible !important;
}
#cabMenuWrap {
  position: relative;
  z-index: 85;
}
#cabMenuDropdown {
  position: absolute;
  z-index: 95 !important;
  box-shadow: 0 14px 32px rgba(0, 0, 0, 0.9);
  backdrop-filter: blur(8px);
}
#cabMenuDropdown > button {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: flex-start;
  gap: 6px;
  text-align: left;
  padding: 6px 8px;
  border-radius: 7px;
}
'''


def patch_cabinet_css() -> None:
    """Install/refresh v3.9.1 responsive layout & top-layer menu CSS in www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    # Remove any prior v3.9.0 / v3.9.1 CSS block cleanly before appending
    for marker in [
        "/* === v3.9.1 Responsive iPad/Mac Layout Fix & Top-Layer ☰ MENU Dropdown === */",
        "/* === v3.9.0 Responsive iPad/Mac Layout Fix & Clean Top-Marquee Menu === */",
    ]:
        if marker in css:
            css = css[:css.index(marker)].rstrip()

    css = css.rstrip() + "\n\n" + V391_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Updated top-layer ☰ MENU & sticky iPad/Mac action-row CSS in cabinet.css")


# =============================================================================
# 2. HTML: BUMP TO v3.9.1, TAG #bottomActionRow & ENSURE UNCLIPPED MARQUEE
# =============================================================================
def patch_index_html() -> None:
    """Bump to v3.9.1, tag #bottomActionRow around #btnStartGame, and unclip marquee header."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.1", html)

    # 1. Reliably tag the enclosing <div> around #btnStartGame as id="bottomActionRow" with shrink-0
    if 'id="bottomActionRow"' not in html:
        start_btn_idx = html.find('id="btnStartGame"')
        div_open = html.rfind("<div", 0, start_btn_idx) if start_btn_idx != -1 else -1
        if div_open != -1:
            div_end = html.find(">", div_open)
            tag_str = html[div_open:div_end + 1]
            if 'class="' in tag_str:
                new_tag = tag_str.replace("<div ", '<div id="bottomActionRow" ', 1)
                if "shrink-0" not in new_tag:
                    new_tag = new_tag.replace('class="', 'class="shrink-0 ', 1)
            else:
                new_tag = tag_str.replace("<div", '<div id="bottomActionRow" class="shrink-0"', 1)
            html = html[:div_open] + new_tag + html[div_end + 1:]
            print("  [OK] Tagged enclosing #btnStartGame container as #bottomActionRow (shrink-0) in index.html")
        else:
            print("  [WARN] Could not locate #btnStartGame in index.html", file=sys.stderr)
    else:
        print("  [OK] #bottomActionRow already present in index.html")

    # 2. Ensure the marquee-header does not have overflow-hidden clipping the ☰ MENU dropdown
    marquee_m = re.search(r'<div[^>]*class="[^"]*marquee-header[^"]*"[^>]*>', html)
    if marquee_m:
        mtag = marquee_m.group(0)
        new_mtag = mtag.replace("overflow-hidden", "overflow-visible")
        if "z-50" not in new_mtag and "z-40" not in new_mtag:
            new_mtag = new_mtag.replace("marquee-header", "marquee-header z-50", 1)
        if new_mtag != mtag:
            html = html[:marquee_m.start()] + new_mtag + html[marquee_m.end():]
            print("  [OK] Set marquee-header to overflow-visible & z-50 in index.html")

    write_text("index.html", html)


# =============================================================================
# 3. BACKGLASS.JS: LIVE 3/4/5-IN-LINE DETECTION & FULL BET/ADVANCE SHOWTIME
# =============================================================================
FIXED_RESTING_SHOWTIME_JS = r'''  // Compute the real longest consecutive lit run (3, 4, or 5 in line) directly from the 5x5 Bingo Card
  function computeBestBingoLineRun() {
    const cells = document.querySelectorAll('#bingoGrid .bingo-cell');
    if (cells.length < 25) return state.bestLineLen || 0;

    const litAt = (r, c) => {
      const el = cells[r * 5 + c];
      return Boolean(el && el.classList.contains('lit'));
    };

    const lines = [];
    for (let r = 0; r < 5; r++) lines.push([[r, 0], [r, 1], [r, 2], [r, 3], [r, 4]]);
    for (let c = 0; c < 5; c++) lines.push([[0, c], [1, c], [2, c], [3, c], [4, c]]);
    lines.push([[0, 0], [1, 1], [2, 2], [3, 3], [4, 4]]);
    lines.push([[0, 4], [1, 3], [2, 2], [3, 1], [4, 0]]);

    let best = 0;
    for (const line of lines) {
      let cur = 0;
      for (const [r, c] of line) {
        if (litAt(r, c)) {
          cur++;
          if (cur > best) best = cur;
        } else {
          cur = 0;
        }
      }
    }
    return best;
  }

  function applyRestingShowtimeState() {
    const tbl = getTable();
    if (!tbl || tbl.mode === 'pinball' || state.tilted) {
      clearShowtimeLights();
      return;
    }

    // Center Super Odds big readout
    const bigOdds = document.getElementById('centerOddsBigVal');
    if (bigOdds) {
      const curMult = (tbl.oddsSteps && tbl.oddsSteps[state.oddsIndex]) || (state.oddsIndex + 1);
      bigOdds.textContent = `${curMult}X`;
      bigOdds.classList.toggle('tier-high', state.oddsIndex >= 4);
    }

    // Light the 4 center arrows proportionally to odds progress (1X-2X -> 1, 3X-4X -> 2, 5X-6X -> 3, 7X-8X -> 4)
    const litArrows = Math.min(4, Math.floor(state.oddsIndex / 2) + 1);
    CENTER_ARROW_IDS.forEach((id, idx) => {
      const el = document.getElementById(id);
      if (el) el.classList.toggle('arrow-lit', idx < litArrows);
    });

    // Light Showtime medallions accurately for 3, 4, and 5 in line (including Glass Off testing!)
    const maxLine = Math.max(state.bestLineLen || 0, computeBestBingoLineRun());
    const medStates = [
      maxLine >= 3 || state.currentWin > 0,
      maxLine >= 4,
      maxLine >= 5,
      Boolean(state.magicUnlocked),
      state.oddsIndex >= 7
    ];
    SHOW_MED_IDS.forEach((id, idx) => {
      const el = document.getElementById(id);
      if (el) el.classList.toggle(SHOW_MED_CLASSES[idx], Boolean(medStates[idx]));
    });
  }'''


def patch_backglass_js() -> None:
    """Fix 4/5-in-line Showtime detection & make BET/ADVANCE trigger the full 5-box Showtime show."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Replace applyRestingShowtimeState() with live 5x5 Bingo line detection
    if "function computeBestBingoLineRun()" not in code:
        code, ok_rest = replace_js_function(
            code,
            "  function applyRestingShowtimeState()",
            FIXED_RESTING_SHOWTIME_JS,
        )
        if ok_rest:
            print("  [OK] Upgraded applyRestingShowtimeState() with live 3/4/5-in-line detection in backglass.js")
        else:
            print("  [WARN] Could not locate applyRestingShowtimeState() in backglass.js", file=sys.stderr)
    else:
        print("  [OK] Live 3/4/5-in-line detection already present in backglass.js")

    # 2. Ensure BET / ADVANCE runs a full, vibrant 5-box Showtime light show (matching +10 CREDITS)
    if "runSequentialPayoutAndShowtimeShow(8, 65)" in code:
        code = code.replace(
            "runSequentialPayoutAndShowtimeShow(8, 65)",
            "runSequentialPayoutAndShowtimeShow(12, 62)",
        )
        print("  [OK] Upgraded BET / ADVANCE light show to full 12-step Showtime chase in backglass.js")

    # 3. Guarantee applyRestingShowtimeState() runs AFTER renderBingoCard() inside updateUI()
    #    so computeBestBingoLineRun() reads the freshly-lit .bingo-cell elements!
    if "renderBingoCard();" in code and "renderBingoCard();\n    if (!seqChaseTimer) applyRestingShowtimeState();" not in code:
        code = code.replace(
            "renderBingoCard();",
            "renderBingoCard();\n    if (!seqChaseTimer) applyRestingShowtimeState();",
            1,
        )
        print("  [OK] Synced Showtime 3/4/5-line medallions right after renderBingoCard() in backglass.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.1 — Top-Layer ☰ MENU, Sticky iPad/Mac Action Bar & Showtime 4/5-Line Lights...")
    patch_cabinet_css()
    patch_index_html()
    patch_backglass_js()

    print("\n✅ Updated to v3.9.1! Now run:")
    print('  ./Deploy.sh push "v3.9.1: Fix Menu z-index, sticky iPad/Mac Bet row & Showtime 4/5-line lights"')


if __name__ == "__main__":
    main()