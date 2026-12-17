#!/usr/bin/env python3
"""
v3.9.0 Standalone Patcher (Step 1 of 3) for BingoPinball (Modular www/ version).

100% non-destructive — NEVER modifies your SQLite database or shared_tables.json.
Applies cleanly on top of v3.8.5 or v3.8.6:
  1. iPad & Extra-Wide Mac Layout Fix:
     - Uses 100dvh, compact vertical spacing on #bingoShowtimePanel and backglass
       rows, and sticky/shrink-0 protection on #bottomActionRow so BET / ADVANCE,
       EXTRA BALL, COLLECT WIN, and +10 CREDITS are always visible.
  2. Bally Showtime Lights Fix:
     - Computes the longest contiguous lit Bingo line (3, 4, or 5 in a line)
       directly from the live 5x5 #bingoGrid so 3 IN LINE (BONUS), 4 IN LINE
       (SUPER), and ★ 5 LINE ★ (JACKPOT) light up reliably in both live play
       and Glass Off testing.
     - Triggers the full 5-box Showtime light show & sequential 1X->8X chase
       when pressing BET / ADVANCE (just like +10 CREDITS).
  3. Clean ☰ MENU Pull-Down in Top Marquee:
     - Consolidates 🛠️ EDIT, 🔧 TEST, Tilt/Settings (0.7°), Sound, and 📜 HISTORY
       into a single clean ☰ MENU dropdown button so the marquee stays neat at
       every screen resolution.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.0.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v390.py
  python3 patch_v390.py && ./Deploy.sh push "v3.9.0: iPad/Mac action-row fix, Showtime 4/5-line & Bet light show, and Menu dropdown"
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
    p.write_text(content, encoding="utf-8", newline="\n")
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
# 1. CSS: iPad & Extra-Wide Mac Safe Layout + Clean Dropdown Menu
# =============================================================================
V390_CSS = r'''
/* === v3.9.0 Responsive iPad / Extra-Wide Mac Layout & Clean Dropdown Menu === */
@media (min-width: 768px) {
  body {
    height: 100dvh;
    max-height: 100dvh;
  }
  #backglassPanel {
    max-height: 100%;
    overflow-y: auto;
    scrollbar-width: thin;
  }
  #bottomActionRow {
    position: sticky;
    bottom: 0;
    z-index: 15;
    margin-top: 6px !important;
    padding-top: 4px;
    padding-bottom: 2px;
    background: linear-gradient(180deg, rgba(16, 12, 24, 0) 0%, rgba(16, 12, 24, 0.94) 30%);
  }
  #bingoShowtimePanel {
    flex: 0 1 auto !important;
    min-height: 0 !important;
    margin-top: 6px !important;
    padding: 5px 6px !important;
    gap: 4px !important;
  }
  #bingoShowtimePanel .show-medallion {
    padding: 3px 3px !important;
  }
  #bingoShowtimePanel .show-bulb {
    width: 7px;
    height: 7px;
  }
}

/* Compact vertical tuning for shorter landscape viewports (iPad Safari & wide/short Mac windows) */
@media (min-width: 768px) and (max-height: 820px) {
  #backglassPanel {
    padding: 6px 8px !important;
  }
  #bingoCardStage {
    margin-top: 2px !important;
    margin-bottom: 2px !important;
  }
  .odds-wing-card {
    padding: 2px 4px !important;
  }
  #bingoFeatureRow {
    margin-top: 4px !important;
  }
  #bingoExtraStrip {
    margin-top: 4px !important;
  }
  #bingoShowtimePanel {
    margin-top: 4px !important;
    padding: 4px 5px !important;
    gap: 3px !important;
  }
  #statusBanner {
    margin-top: 4px !important;
    padding-top: 2px !important;
    padding-bottom: 2px !important;
    font-size: 10px !important;
  }
  #bottomActionRow button {
    padding-top: 5px !important;
    padding-bottom: 5px !important;
  }
}

/* Clean Top-Marquee Pull-Down Menu */
#cabMenuDropdown {
  box-shadow: 0 14px 32px rgba(0, 0, 0, 0.82);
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
    """Add v3.9.0 responsive iPad/wide-Mac layout protection & menu dropdown styles."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    # Remove older v3.8.6 block if present so v3.9.0 rules are the single clean source of truth
    old_v386 = "/* === v3.8.6 Wide/Short Viewport Protection for Bottom Action Bar (BET / NEW GAME) === */"
    if old_v386 in css:
        css = css[:css.index(old_v386)].rstrip()

    marker = "/* === v3.9.0 Responsive iPad / Extra-Wide Mac Layout & Clean Dropdown Menu === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n\n" + V390_CSS.lstrip("\n")
        print("  [OK] Refreshed v3.9.0 responsive & menu CSS in cabinet.css")
    else:
        css = css.rstrip() + "\n\n" + V390_CSS.lstrip("\n")
        print("  [OK] Added v3.9.0 responsive & menu CSS to cabinet.css")

    write_text(rel, css)


# =============================================================================
# 2. INDEX.HTML: Version bump, #bottomActionRow protection & ☰ MENU dropdown
# =============================================================================
def patch_index_html() -> None:
    """Bump to v3.9.0, protect #bottomActionRow, and add ☰ MENU dropdown in header."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.0", html)

    # 1. Ensure #bottomActionRow has id="bottomActionRow" and shrink-0
    old_action_row = '<div class="mt-2 grid grid-cols-2 sm:grid-cols-4 gap-1.5 sm:gap-2">'
    new_action_row = '<div id="bottomActionRow" class="mt-2 shrink-0 grid grid-cols-2 sm:grid-cols-4 gap-1.5 sm:gap-2">'
    if old_action_row in html:
        html = html.replace(old_action_row, new_action_row, 1)
        print("  [OK] Protected #bottomActionRow with shrink-0 in index.html")
    elif 'id="bottomActionRow"' in html:
        print("  [OK] #bottomActionRow already present in index.html")
    else:
        print("  [WARN] Could not locate bottom action row div in index.html", file=sys.stderr)

    # 2. Ensure the marquee header does not clip the dropdown menu (remove overflow-hidden if present on marquee)
    html = html.replace(
        'class="marquee-header relative rounded-lg px-2.5 py-1.5 flex items-center justify-between gap-2 overflow-hidden',
        'class="marquee-header relative rounded-lg px-2.5 py-1.5 flex items-center justify-between gap-2 overflow-visible z-30',
    )

    # 3. Add ☰ MENU dropdown shell next to #btnEditMode (JS moves Edit, Test, Tilt, Sound, History inside it)
    if 'id="btnCabMenu"' not in html:
        menu_shell = (
            '<div id="cabMenuWrap" class="relative inline-block z-40">\n'
            '            <button type="button" id="btnCabMenu" title="Cabinet Menu (Edit, Test, Tilt, Sound, History)"\n'
            '              class="px-2.5 py-1 rounded-md bg-gradient-to-b from-amber-200 to-amber-400 text-stone-950 '
            'font-oswald font-bold text-[11px] tracking-wider border border-amber-50 shadow hover:brightness-105 active:translate-y-px">\n'
            '              ☰ MENU\n'
            '            </button>\n'
            '            <div id="cabMenuDropdown" class="hidden absolute right-0 mt-1.5 w-40 rounded-xl '
            'bg-stone-950/95 border-2 border-amber-400/85 p-1.5 flex-col gap-1.5 z-50">\n'
            '              <button type="button" id="menuItemHistory" '
            'class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-gradient-to-b from-amber-100 to-amber-300 '
            'text-stone-900 border border-amber-50 hover:brightness-105">📜 HISTORY</button>\n'
            '            </div>\n'
            '          </div>\n          '
        )
        if '<button id="btnEditMode"' in html:
            html = html.replace('<button id="btnEditMode"', menu_shell + '<button id="btnEditMode"', 1)
            print("  [OK] Added ☰ MENU dropdown shell in top marquee of index.html")
        else:
            print("  [WARN] Could not locate #btnEditMode in index.html", file=sys.stderr)
    else:
        print("  [OK] ☰ MENU dropdown shell already present in index.html")

    write_text("index.html", html)


# =============================================================================
# 3. BACKGLASS.JS:
#    - Accurate 3 / 4 / 5-in-line detection from live 5x5 #bingoGrid
#    - Full 5-box Showtime light show on BET / ADVANCE
#    - Clean ☰ MENU pull-down wiring (Edit, Test, Tilt, Sound, History)
# =============================================================================
NEW_RESTING_SHOWTIME_JS = r'''  // Compute longest contiguous lit line (3, 4, or 5) directly from the live 5x5 #bingoGrid
  function computeLiveMaxBingoLine() {
    let best = 0;
    const grid = document.getElementById('bingoGrid');
    if (grid) {
      const cells = grid.querySelectorAll('.bingo-cell');
      if (cells.length === 25) {
        const isLit = (r, c) => cells[r * 5 + c]?.classList.contains('lit') || false;
        const scanLine = (coords) => {
          let run = 0;
          for (const [r, c] of coords) {
            if (isLit(r, c)) {
              run++;
              if (run > best) best = run;
            } else {
              run = 0;
            }
          }
        };
        for (let r = 0; r < 5; r++) scanLine([[r, 0], [r, 1], [r, 2], [r, 3], [r, 4]]);
        for (let c = 0; c < 5; c++) scanLine([[0, c], [1, c], [2, c], [3, c], [4, c]]);
        scanLine([[0, 0], [1, 1], [2, 2], [3, 3], [4, 4]]);
        scanLine([[0, 4], [1, 3], [2, 2], [3, 1], [4, 0]]);
      }
    }
    if (typeof state.bestLineLen === 'number' && state.bestLineLen > best) {
      best = state.bestLineLen;
    }
    if (Array.isArray(state.winningLines)) {
      for (const wl of state.winningLines) {
        const len = (wl && (wl.len || wl.length || (Array.isArray(wl.cells) ? wl.cells.length : 0))) || 0;
        if (len > best) best = len;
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

    // Light Showtime medallions accurately from live 5x5 Bingo Grid (works in normal play & Glass Off!)
    const maxLine = computeLiveMaxBingoLine();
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


MENU_AND_BET_SHOW_WIRE_JS = r'''
  // === v3.9.0 Clean ☰ MENU Pull-Down & Bet/Advance Showtime Hook ===
  (function initCabinetMenuDropdown() {
    const menuBtn = document.getElementById('btnCabMenu');
    const menuDrop = document.getElementById('cabMenuDropdown');
    const editBtn = document.getElementById('btnEditMode');
    if (!menuBtn || !menuDrop) return;

    const closeMenu = () => {
      menuDrop.classList.add('hidden');
      menuDrop.classList.remove('flex');
    };

    menuBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = menuDrop.classList.contains('hidden');
      menuDrop.classList.toggle('hidden', !willOpen);
      menuDrop.classList.toggle('flex', willOpen);
    });

    document.addEventListener('click', (e) => {
      if (!menuDrop.contains(e.target) && e.target !== menuBtn) {
        closeMenu();
      }
    });

    // Move all right-side marquee utility buttons (Edit, Test, Tilt 0.7°, Sound) cleanly into the dropdown
    const headerRow = editBtn ? editBtn.parentElement : null;
    if (headerRow) {
      const histItem = document.getElementById('menuItemHistory');
      const toMove = Array.from(headerRow.children).filter(
        el => el.tagName === 'BUTTON' && el.id !== 'btnCabMenu'
      );
      for (const btn of toMove) {
        if (histItem) menuDrop.insertBefore(btn, histItem);
        else menuDrop.appendChild(btn);
        // Close dropdown automatically when clicking Edit or Test
        if (btn.id === 'btnEditMode' || btn.id === 'btnTestMode') {
          btn.addEventListener('click', closeMenu);
        }
      }
    }

    // Wire 📜 HISTORY inside menu & hide the floating playfield History button so the table stays clean
    const histMenuBtn = document.getElementById('menuItemHistory');
    const floatingHistBtn = document.getElementById('btnTableHistory');
    if (floatingHistBtn) floatingHistBtn.classList.add('hidden');
    if (histMenuBtn) {
      histMenuBtn.addEventListener('click', () => {
        closeMenu();
        if (audio?.ensureContext) audio.ensureContext();
        if (audio?.playRelayClick) audio.playRelayClick(1.15);
        openModal('historyModal');
      });
    }
  })();

  // Guarantee BET / ADVANCE button always fires the vivid 5-box Showtime + Sequential 1X->8X light show
  const _startBetBtn = document.getElementById('btnStartGame');
  if (_startBetBtn) {
    _startBetBtn.addEventListener('click', () => {
      setTimeout(() => {
        const tbl = getTable();
        if (tbl && tbl.mode !== 'pinball' && !state.tilted && state.phase === 'BETTING') {
          runSequentialPayoutAndShowtimeShow(14, 58);
        }
      }, 15);
    });
  }
'''


def patch_backglass_js() -> None:
    """Fix 3/4/5-in-line Showtime detection, Bet/Advance 5-box show, and ☰ MENU dropdown."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Replace applyRestingShowtimeState() with live #bingoGrid line-length scanner
    if "function computeLiveMaxBingoLine()" not in code:
        code, ok = replace_js_function(code, "  function applyRestingShowtimeState()", NEW_RESTING_SHOWTIME_JS)
        if ok:
            print("  [OK] Upgraded applyRestingShowtimeState() with live 3/4/5-in-line #bingoGrid scanner")
        else:
            print("  [WARN] Could not locate applyRestingShowtimeState() in backglass.js", file=sys.stderr)
    else:
        print("  [OK] computeLiveMaxBingoLine() already present in backglass.js")

    # 2. Make sure Bet light show runs a vivid 14-step 5-box chase (matching +10 CREDITS)
    code = code.replace("runSequentialPayoutAndShowtimeShow(8, 65);", "runSequentialPayoutAndShowtimeShow(14, 58);")

    # 3. Also ensure updateUI() calls applyRestingShowtimeState() AFTER renderBingoCard() so #bingoGrid is fresh
    if "if (!seqChaseTimer) applyRestingShowtimeState();" in code:
        # Check if applyRestingShowtimeState() is called after renderBingoCard()
        ui_split = code.split("function updateUI()")
        if len(ui_split) > 1:
            ui_body = ui_split[1]
            rbc_idx = ui_body.find("renderBingoCard();")
            ars_idx = ui_body.find("applyRestingShowtimeState();")
            if rbc_idx != -1 and ars_idx != -1 and ars_idx < rbc_idx:
                # Move the call right after renderBingoCard() so it always reads the freshly lit cells
                code = code.replace(
                    "    if (!seqChaseTimer) applyRestingShowtimeState();\n",
                    "",
                    1,
                )
                code = code.replace(
                    "renderBingoCard();",
                    "renderBingoCard();\n    if (!seqChaseTimer) applyRestingShowtimeState();",
                    1,
                )
                print("  [OK] Positioned applyRestingShowtimeState() right after renderBingoCard() in updateUI()")

    # 4. Inject ☰ MENU dropdown wiring & BET/ADVANCE Showtime hook
    if "initCabinetMenuDropdown" not in code:
        anchor = "  window.addEventListener('resize', () => {"
        if anchor not in code:
            anchor = "  return {"
        if anchor in code:
            code = code.replace(anchor, MENU_AND_BET_SHOW_WIRE_JS.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Wired ☰ MENU dropdown & BET/ADVANCE 5-box Showtime light show in backglass.js")
        else:
            print("  [ERROR] Could not locate return block in backglass.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] ☰ MENU dropdown & BET/ADVANCE hook already present in backglass.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.0 (Step 1 of 3) — iPad/Mac Layout Fix, Showtime Lights Fix & ☰ MENU Dropdown...")
    patch_cabinet_css()
    patch_index_html()
    patch_backglass_js()

    print("\n✅ Updated to v3.9.0! Now run:")
    print('  ./Deploy.sh push "v3.9.0: iPad/Mac action-row fix, Showtime 4/5-line & Bet light show, and Menu dropdown"')


if __name__ == "__main__":
    main()