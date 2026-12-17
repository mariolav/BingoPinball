#!/usr/bin/env python3
"""
v3.9.3 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Fixes the MAGIC / ACTIVE Showtime medallion (#showMed3) so it lights up
     in magenta whenever MAGIC LINES or MAGIC SQUARES is active/unlocked.
  2. Stops Backglass screen jumping by locking the status message bar to a
     fixed single-line height with compact, readable Proper/Sentence Case text
     (no more 2-line wrapping jumps).
  3. Fixes iPad landscape & extra-wide/short Mac bottom cutoff by forcing the
     cabinet shell to 100dvh (instead of iPad Safari's oversized 100vh) and
     proportionally scaling the Bingo card & backglass spacing on screens
     <= 820px / <= 720px tall so BET / ADVANCE, EXTRA BALL, COLLECT WIN, and
     +10 CREDITS are always 100% visible without scrolling.
  4. Bumps version badge and cache-busters in www/index.html to v3.9.3.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v393.py
  python3 patch_v393.py && ./Deploy.sh push "v3.9.3: Fix Magic Showtime light, 1-line Proper-case status & iPad bottom fit"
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
# 1. CSS: 100dvh IPAD/MAC FIT + FIXED 1-LINE STATUS BAR (ZERO JUMPING)
# =============================================================================
V393_CSS = r'''
/* === v3.9.3 True iPad/Wide-Mac 100dvh Fit & Zero-Jump 1-Line Status Bar === */
@media (min-width: 1024px) {
  html, body {
    height: 100dvh !important;
    max-height: 100dvh !important;
    overflow: hidden !important;
  }
  body > main,
  body > div.lg\:h-screen,
  .lg\:h-screen {
    height: 100dvh !important;
    max-height: 100dvh !important;
  }
  #backglassPanel {
    min-height: 0 !important;
    height: 100% !important;
    max-height: 100% !important;
    overflow-y: auto !important;
    overflow-x: hidden !important;
  }
}

/* Lock status message bar to a strict single line so the Backglass NEVER jumps! */
#statusBar,
#statusText,
#statusDisplay,
#statusLine {
  height: 22px !important;
  min-height: 22px !important;
  max-height: 22px !important;
  line-height: 20px !important;
  padding-top: 0 !important;
  padding-bottom: 0 !important;
  font-size: 11px !important;
  letter-spacing: 0.02em !important;
  text-transform: none !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
  display: block !important;
  flex-shrink: 0 !important;
}

/* Compact vertical scaling for iPad landscape & wide/short Mac viewports (<= 820px tall) */
@media (max-height: 820px) {
  #backglassPanel {
    padding: 6px 8px !important;
    gap: 3px !important;
  }
  .marquee-header {
    padding-top: 4px !important;
    padding-bottom: 4px !important;
    margin-bottom: 3px !important;
  }
  #tableTitle {
    font-size: 1.25rem !important;
    line-height: 1.05 !important;
  }
  .bingo-card-sizer {
    max-width: 248px !important;
  }
  .odds-medallion {
    padding: 3px 4px !important;
    min-height: 44px !important;
  }
  .odds-medallion .odds-mult {
    font-size: 10px !important;
  }
  .odds-medallion .odds-p5 {
    font-size: 11px !important;
  }
  #bingoFeatureRow {
    margin-top: 3px !important;
    gap: 4px !important;
  }
  #bingoExtraStrip {
    margin-top: 3px !important;
    padding: 2px !important;
  }
  #bingoShowtimePanel {
    flex: 0 0 auto !important;
    min-height: 0 !important;
    margin-top: 3px !important;
    padding: 4px 6px !important;
    gap: 3px !important;
  }
  #bingoShowtimePanel .show-medallion {
    padding: 2px 3px !important;
  }
  #bingoShowtimePanel .show-bulb {
    width: 7px !important;
    height: 7px !important;
  }
  #bottomActionRow {
    margin-top: 4px !important;
  }
  #bottomActionRow button {
    padding-top: 6px !important;
    padding-bottom: 6px !important;
    font-size: 11px !important;
  }
}

/* Extra-compact tier for iPad Safari with tab bar (~620px-725px usable height) */
@media (max-height: 725px) {
  .bingo-card-sizer {
    max-width: 206px !important;
  }
  .bingo-cell {
    font-size: 0.95rem !important;
  }
  .odds-medallion {
    min-height: 36px !important;
    padding: 2px 3px !important;
  }
  .odds-medallion .odds-p4,
  .odds-medallion .odds-p3 {
    font-size: 9px !important;
  }
  #bingoShowtimePanel .font-mono-retro.tracking-widest {
    display: none !important;
  }
  #bottomActionRow button {
    padding-top: 5px !important;
    padding-bottom: 5px !important;
  }
}
'''


def patch_cabinet_css() -> None:
    """Append v3.9.3 iPad 100dvh fit & zero-jump status bar CSS to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.9.3 True iPad/Wide-Mac 100dvh Fit & Zero-Jump 1-Line Status Bar === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip()
    css = css.rstrip() + "\n\n" + V393_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Added v3.9.3 iPad 100dvh fit & 1-line status bar CSS to cabinet.css")


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.9.3."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.3", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.3", html)
    write_text("index.html", html)


# =============================================================================
# 2. BACKGLASS.JS: FIX MAGIC SHOWTIME LAMP + PROPER-CASE 1-LINE STATUS MESSAGES
# =============================================================================
PROPER_CASE_STATUS_JS = r'''  // Format all-caps status messages into compact, readable Proper/Sentence Case so they fit on 1 line
  function formatStatusText(raw) {
    const s = String(raw || '').trim();
    if (!s) return '';
    // Only convert if the message is predominantly uppercase
    const letters = s.replace(/[^A-Za-z]/g, '');
    const uppers = s.replace(/[^A-Z]/g, '');
    if (letters.length < 4 || uppers.length / letters.length < 0.7) return s;

    let out = s.toLowerCase();
    // Capitalize first letter and letter after sentence punctuation (. ! ? — :)
    out = out.replace(/(^|[.!?—:]\s+)([a-z])/g, (_, sep, ch) => sep + ch.toUpperCase());
    // Preserve common pinball/arcade acronyms & odds tokens
    const keepUpper = {
      'cr': 'CR', 'pts': 'PTS', 'ok': 'OK', 'bg': 'BG', 'svg': 'SVG', 'json': 'JSON',
      'sqlite': 'SQLite', 'bally': 'Bally', 'bingo': 'Bingo', 'magic': 'Magic',
      '1x': '1X', '2x': '2X', '3x': '3X', '4x': '4X', '5x': '5X', '6x': '6X', '7x': '7X', '8x': '8X',
      'a-b-c': 'A-B-C', '1st': '1st', '2nd': '2nd', '3rd': '3rd', '4th': '4th', '5th': '5th'
    };
    out = out.replace(/\b([a-z0-9-]+)\b/g, (word) => keepUpper[word] || word);
    return out;
  }

  function setStatus(msg) {
    const el = document.getElementById('statusBar')
      || document.getElementById('statusText')
      || document.getElementById('statusDisplay')
      || document.getElementById('statusLine');
    if (el) {
      el.textContent = formatStatusText(msg);
      el.title = String(msg || '');
    }
  }'''


FIXED_MAGIC_SHOWTIME_JS = r'''  function applyRestingShowtimeState() {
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

    // Detect whether MAGIC LINES / MAGIC SQUARES is active via state flags OR the live DOM lamp
    const magicTitleEl = document.getElementById('lampMagicTitle');
    const magicLampLit = Boolean(
      magicTitleEl && (
        magicTitleEl.classList.contains('lit') ||
        magicTitleEl.classList.contains('lit-amber') ||
        magicTitleEl.classList.contains('lit-gold') ||
        magicTitleEl.classList.contains('lit-green') ||
        magicTitleEl.classList.contains('on')
      )
    );
    const isMagicActive = Boolean(
      state.magicUnlocked ||
      state.magicLinesUnlocked ||
      state.magicBefore4 ||
      state.magicBefore5 ||
      magicLampLit ||
      (typeof areKnobsUnlocked === 'function' && areKnobsUnlocked(state, tbl))
    );

    // Light Showtime medallions accurately for 3, 4, 5 in line, Magic Active, and 8X Max
    const maxLine = Math.max(state.bestLineLen || 0, computeBestBingoLineRun());
    const medStates = [
      maxLine >= 3 || state.currentWin > 0,
      maxLine >= 4,
      maxLine >= 5,
      isMagicActive,
      state.oddsIndex >= 7
    ];
    SHOW_MED_IDS.forEach((id, idx) => {
      const el = document.getElementById(id);
      if (el) el.classList.toggle(SHOW_MED_CLASSES[idx], Boolean(medStates[idx]));
    });
  }'''


def patch_backglass_js() -> None:
    """Fix MAGIC / ACTIVE Showtime lamp detection & Proper-Case single-line setStatus()."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Upgrade applyRestingShowtimeState() so MAGIC / ACTIVE lights up whenever Magic Lines/Squares is lit
    code, ok_magic = replace_js_function(
        code,
        "  function applyRestingShowtimeState()",
        FIXED_MAGIC_SHOWTIME_JS,
    )
    if ok_magic:
        print("  [OK] Fixed MAGIC / ACTIVE Showtime lamp detection in backglass.js")
    else:
        print("  [WARN] Could not locate applyRestingShowtimeState() in backglass.js", file=sys.stderr)

    # 2. Upgrade setStatus() to format messages into compact Proper/Sentence Case
    if "function formatStatusText(" not in code:
        code, ok_status = replace_js_function(
            code,
            "  function setStatus(",
            PROPER_CASE_STATUS_JS,
        )
        if ok_status:
            print("  [OK] Upgraded setStatus() to compact Proper/Sentence Case in backglass.js")
        else:
            print("  [WARN] Could not locate setStatus() in backglass.js", file=sys.stderr)
    else:
        print("  [OK] setStatus() already formats Proper/Sentence Case in backglass.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.3 — Magic Light Fix, Fixed 1-Line Proper-Case Status & True iPad Fit...")
    patch_cabinet_css()
    patch_index_html()
    patch_backglass_js()

    print("\n✅ Updated to v3.9.3! Now run:")
    print('  ./Deploy.sh push "v3.9.3: Fix Magic Showtime light, 1-line Proper-case status & iPad bottom fit"')


if __name__ == "__main__":
    main()