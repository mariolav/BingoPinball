#!/usr/bin/env python3
"""
v3.8.0 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Upgrades all BINGO tables to 8X Odds with a Bally Big Show-inspired illuminated
backglass display (no clutter, vibrant glowing medallions):
  1. Adds 4 glowing Odds Payout Medallions on the LEFT of the 5x5 Bingo Card
     (1X, 2X, 3X, 4X) and 4 on the RIGHT (5X, 6X, 7X, 8X), each displaying its
     5-in-line, 4-in-line, and 3-in-line credit payouts.
  2. Keeps the existing Feature Row intact and expands its compact odds grid
     to 1X-8X (automatically hides the 8X side wings on Pinball tables).
  3. Upgrades all Bingo tables (including saved SQLite custom Bingo tables) to
     oddsSteps: [1, 2, 3, 4, 5, 6, 7, 8].
  4. Wires all 8 glowing medallions into both the BET / ADVANCE relay stepper
     AND a vibrant random light show whenever +10 CREDITS (coin) is inserted!
  5. Bumps version badge and asset cache-busters in www/index.html to v3.8.0.

Usage:
  python3 patch_v380.py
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


def find_balanced_div_span(html: str, start_marker: str) -> tuple[int, int] | None:
    """Find the (start, end) character indices of a balanced <div>...</div> block."""
    start = html.find(start_marker)
    if start == -1:
        return None
    open_end = html.find(">", start)
    if open_end == -1:
        return None
    tag_re = re.compile(r"<div\b|</div>", re.IGNORECASE)
    depth = 1
    pos = open_end + 1
    while depth > 0:
        m = tag_re.search(html, pos)
        if not m:
            return None
        depth += 1 if m.group(0).lower().startswith("<div") else -1
        pos = m.end()
    return start, pos


# =============================================================================
# 1. CSS FOR GLOWING 8X BALLY-STYLE SIDE ODDS MEDALLIONS
# =============================================================================
ODDS_8X_CSS = r"""
/* === v3.8.0 8X BINGO ODDS SIDE MEDALLIONS (BALLY BIG SHOW INSPIRED) === */
.bingo-card-stage {
  width: 100%;
  display: flex;
  align-items: stretch;
  justify-content: center;
  gap: 6px;
}
.odds-wing {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 5px;
  width: 66px;
  flex-shrink: 0;
  margin: 0 auto; /* centers each wing midway between the 5x5 card and the outer backglass walls */
  padding-top: 34px; /* aligns neatly with the 5x5 Bingo card frame */
}
@media (min-width: 640px) {
  .odds-wing {
    width: 78px;
    gap: 6px;
  }
}
@media (min-width: 1024px) {
  .bingo-card-stage .bingo-card-sizer {
    max-width: min(334px, 36.5vh);
    flex-shrink: 0;
  }
}
@media (max-width: 479px) {
  .bingo-card-stage {
    flex-direction: column;
    align-items: center;
  }
  .odds-wing {
    width: 100%;
    flex-direction: row;
    margin: 0;
    padding-top: 0;
  }
}

.big-odds-medallion {
  position: relative;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  border-radius: 14px;
  padding: 3px 4px;
  background: linear-gradient(180deg, rgba(18, 34, 38, 0.86) 0%, rgba(10, 20, 24, 0.92) 100%);
  border: 1.5px solid rgba(180, 150, 88, 0.42);
  color: rgba(190, 212, 210, 0.58);
  box-shadow: inset 0 2px 6px rgba(0, 0, 0, 0.7);
  transition: transform 0.16s ease, box-shadow 0.16s ease, filter 0.16s ease, background 0.16s ease;
  overflow: hidden;
}
.big-odds-medallion .odds-mult {
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  font-size: 11px;
  line-height: 1;
  letter-spacing: 0.06em;
  padding: 1px 6px;
  border-radius: 9999px;
  background: rgba(0, 0, 0, 0.42);
  border: 1px solid rgba(255, 224, 130, 0.35);
  margin-bottom: 2px;
}
.big-odds-medallion .odds-pays {
  display: flex;
  flex-direction: column;
  align-items: center;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  line-height: 1.04;
}
.big-odds-medallion .pay-5 { font-size: 13px; }
.big-odds-medallion .pay-4 { font-size: 11px; opacity: 0.92; }
.big-odds-medallion .pay-3 { font-size: 10px; opacity: 0.86; }

/* Colorful Illuminated Stained-Glass Medallion Themes */
.big-odds-lit-ruby {
  background: radial-gradient(circle at 50% 35%, #ff998a 0%, #e62b22 52%, #8f0f0a 100%) !important;
  border-color: #ffe2a8 !important;
  color: #fffaf0 !important;
  box-shadow: 0 0 14px rgba(255, 62, 48, 0.85), inset 0 1px 6px rgba(255, 255, 255, 0.55) !important;
  text-shadow: 0 1px 2px rgba(60, 0, 0, 0.75);
}
.big-odds-lit-amber {
  background: radial-gradient(circle at 50% 35%, #fff7b8 0%, #ffc436 52%, #c96f0c 100%) !important;
  border-color: #ffffff !important;
  color: #2b1002 !important;
  box-shadow: 0 0 15px rgba(255, 198, 56, 0.9), inset 0 1px 6px rgba(255, 255, 255, 0.85) !important;
}
.big-odds-lit-emerald {
  background: radial-gradient(circle at 50% 35%, #b8ffd6 0%, #24cf6b 52%, #0e7037 100%) !important;
  border-color: #e6fff0 !important;
  color: #052611 !important;
  box-shadow: 0 0 15px rgba(42, 232, 118, 0.88), inset 0 1px 6px rgba(255, 255, 255, 0.75) !important;
}
.big-odds-lit-cyan {
  background: radial-gradient(circle at 50% 35%, #d6fbff 0%, #24c8f0 52%, #0d628c 100%) !important;
  border-color: #ffffff !important;
  color: #041e2e !important;
  box-shadow: 0 0 16px rgba(56, 224, 255, 0.9), inset 0 1px 6px rgba(255, 255, 255, 0.8) !important;
}
.big-odds-lit-magenta {
  background: radial-gradient(circle at 50% 35%, #ffc7f0 0%, #eb38a8 52%, #8a0f5c 100%) !important;
  border-color: #ffe8fa !important;
  color: #ffffff !important;
  box-shadow: 0 0 16px rgba(245, 66, 180, 0.92), inset 0 1px 6px rgba(255, 255, 255, 0.65) !important;
  text-shadow: 0 1px 2px rgba(60, 0, 40, 0.75);
}
.big-odds-lit-gold {
  background: radial-gradient(circle at 50% 35%, #ffffff 0%, #ffef6b 42%, #ff8c1a 82%, #b82914 100%) !important;
  border: 2px solid #ffffff !important;
  color: #260902 !important;
  box-shadow: 0 0 22px rgba(255, 224, 92, 0.98), 0 0 32px rgba(255, 92, 36, 0.75), inset 0 1px 8px #ffffff !important;
}

@keyframes bigOddsPulse {
  0%, 100% { transform: scale(1.02); filter: brightness(1.04); }
  50% { transform: scale(1.06); filter: brightness(1.22); }
}
.big-odds-active {
  animation: bigOddsPulse 1.25s ease-in-out infinite;
  z-index: 4;
}
.big-odds-lit-ruby .odds-mult,
.big-odds-lit-magenta .odds-mult {
  background: rgba(0, 0, 0, 0.34);
  color: #fff6cc;
  border-color: rgba(255, 240, 180, 0.7);
}
.big-odds-lit-amber .odds-mult,
.big-odds-lit-emerald .odds-mult,
.big-odds-lit-cyan .odds-mult,
.big-odds-lit-gold .odds-mult {
  background: rgba(20, 10, 4, 0.78);
  color: #fff3b0;
  border-color: #ffffff;
}
"""


def build_medallion_html(mult: int) -> str:
    """Build one vintage Bally Big Show-style glowing payout medallion."""
    p5 = 75 * mult
    p4 = 16 * mult
    p3 = 4 * mult
    return (
        f'            <div id="bigOdds{mult}x" class="big-odds-medallion" title="{mult}X Odds Payouts (5 / 4 / 3 in line)">\n'
        f'              <span class="odds-mult">{mult}X</span>\n'
        f'              <div class="odds-pays">\n'
        f'                <span class="pay-5" id="bigOdds{mult}xP5">{p5}</span>\n'
        f'                <span class="pay-4" id="bigOdds{mult}xP4">{p4}</span>\n'
        f'                <span class="pay-3" id="bigOdds{mult}xP3">{p3}</span>\n'
        f'              </div>\n'
        f'            </div>'
    )


def patch_cabinet_css() -> None:
    """Append or refresh the 8X side medallion styles in www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)
    marker = "/* === v3.8.0 8X BINGO ODDS SIDE MEDALLIONS"
    if marker in css:
        css = re.sub(r"/\* === v3\.8\.0 8X BINGO ODDS SIDE MEDALLIONS[\s\S]*$", ODDS_8X_CSS.lstrip("\n"), css)
        print("  [OK] Refreshed 8X side medallion styles in cabinet.css")
    else:
        css = css.rstrip() + "\n\n" + ODDS_8X_CSS.lstrip("\n")
        print("  [OK] Added 8X side medallion styles to cabinet.css")
    write_text(rel, css)


def patch_index_html() -> None:
    """Bump version to v3.8.1, add Left (1X-4X) & Right (5X-8X) wings, expand mini odds to 8X & order payouts 5-4-3."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.8.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.8.1", html)

    # 1. Wrap bingo-card-sizer inside #bingoCardStage with Left (1X-4X) and Right (5X-8X) wings
    if 'id="bingoCardStage"' not in html:
        span = find_balanced_div_span(html, '<div class="bingo-card-sizer flex flex-col">')
        if span:
            s_idx, e_idx = span
            card_sizer_html = html[s_idx:e_idx]
            left_wing = (
                '          <!-- Left 4 Odds Medallions (1X - 4X) for Bingo Tables -->\n'
                '          <div id="oddsLeftWing" class="odds-wing">\n'
                + "\n".join(build_medallion_html(m) for m in [1, 2, 3, 4])
                + "\n          </div>\n"
            )
            right_wing = (
                '\n          <!-- Right 4 Odds Medallions (5X - 8X) for Bingo Tables -->\n'
                '          <div id="oddsRightWing" class="odds-wing">\n'
                + "\n".join(build_medallion_html(m) for m in [5, 6, 7, 8])
                + "\n          </div>"
            )
            wrapped = (
                '<div id="bingoCardStage" class="bingo-card-stage">\n'
                + left_wing
                + "          " + card_sizer_html
                + right_wing
                + "\n        </div>"
            )
            html = html[:s_idx] + wrapped + html[e_idx:]
            print("  [OK] Added Left (1X-4X) & Right (5X-8X) Glowing Payout Wings around 5x5 Bingo Card in index.html")
        else:
            print("  [ERROR] Could not locate .bingo-card-sizer block in index.html", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] #bingoCardStage with Left & Right 8X wings already present in index.html")

    # 2. Expand the compact 4-button odds strip inside #bingoFeatureRow to 1X..8X (keeping existing payout rows)
    old_mini_odds_re = re.compile(
        r'<div class="grid grid-cols-4 gap-1">\s*'
        r'<div id="odds1x"[^>]*>1X</div>\s*'
        r'<div id="odds2x"[^>]*>2X</div>\s*'
        r'<div id="odds3x"[^>]*>3X</div>\s*'
        r'<div id="odds5x"[^>]*>5X</div>\s*'
        r'</div>'
    )
    new_mini_odds = (
        '<div class="grid grid-cols-4 gap-0.5">\n'
        '              <div id="odds1x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">1X</div>\n'
        '              <div id="odds2x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">2X</div>\n'
        '              <div id="odds3x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">3X</div>\n'
        '              <div id="odds4x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">4X</div>\n'
        '              <div id="odds5x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">5X</div>\n'
        '              <div id="odds6x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">6X</div>\n'
        '              <div id="odds7x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">7X</div>\n'
        '              <div id="odds8x" class="lamp-box rounded py-0.5 text-center font-oswald font-bold text-[10px] leading-tight">8X</div>\n'
        '            </div>'
    )
    if 'id="odds8x"' not in html:
        html, count = old_mini_odds_re.subn(new_mini_odds, html, count=1)
        if count:
            print("  [OK] Expanded compact Feature Row odds indicator to 1X-8X in index.html")
        else:
            print("  [WARN] Could not locate 4-step mini odds grid in index.html", file=sys.stderr)
    else:
        print("  [OK] Feature Row mini odds grid already upgraded to 1X-8X in index.html")

    # 3. Reorder the Feature Row payout list from 3-4-5 to 5-4-3 (highest payout always at the top)
    old_pay_list_re = re.compile(
        r'<div class="flex flex-col gap-0\.5 font-mono-retro text-\[11px\] sm:text-xs">\s*'
        r'<div class="flex justify-between items-center bg-black/35 rounded px-2 py-0\.5 border border-teal-800/60">\s*'
        r'<span class="text-teal-100">3 IN LINE</span>\s*'
        r'<span id="pay3"[^>]*>[^<]*</span>\s*</div>\s*'
        r'<div class="flex justify-between items-center bg-black/35 rounded px-2 py-0\.5 border border-teal-800/60">\s*'
        r'<span class="text-teal-100">4 IN LINE</span>\s*'
        r'<span id="pay4"[^>]*>[^<]*</span>\s*</div>\s*'
        r'<div class="flex justify-between items-center bg-black/35 rounded px-2 py-0\.5 border border-teal-800/60">\s*'
        r'<span class="text-teal-100">5 IN LINE</span>\s*'
        r'<span id="pay5"[^>]*>[^<]*</span>\s*</div>\s*</div>'
    )
    new_pay_list = (
        '<div class="flex flex-col gap-0.5 font-mono-retro text-[11px] sm:text-xs">\n'
        '              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">\n'
        '                <span class="text-teal-100">5 IN LINE</span>\n'
        '                <span id="pay5" class="text-amber-300 font-bold">75 CR</span>\n'
        '              </div>\n'
        '              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">\n'
        '                <span class="text-teal-100">4 IN LINE</span>\n'
        '                <span id="pay4" class="text-amber-300 font-bold">16 CR</span>\n'
        '              </div>\n'
        '              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">\n'
        '                <span class="text-teal-100">3 IN LINE</span>\n'
        '                <span id="pay3" class="text-amber-300 font-bold">4 CR</span>\n'
        '              </div>\n'
        '            </div>'
    )
    html, reordered = old_pay_list_re.subn(new_pay_list, html, count=1)
    if reordered:
        print("  [OK] Reordered Feature Row payout list to 5, 4, 3 (highest payout at top) in index.html")
    else:
        print("  [OK] Feature Row payout list already ordered 5, 4, 3 in index.html")

    write_text("index.html", html)


def patch_bingo_table_configs() -> None:
    """Upgrade oddsSteps from [1, 2, 3, 5] to [1, 2, 3, 4, 5, 6, 7, 8] on all Bingo table configs."""
    tables_dir = WWW_DIR / "tables"
    if not tables_dir.is_dir():
        return
    for cfg_path in sorted(tables_dir.glob("*/config.js")):
        cfg = cfg_path.read_text(encoding="utf-8")
        if "oddsSteps: [1, 2, 3, 5]" in cfg:
            updated = cfg.replace("oddsSteps: [1, 2, 3, 5]", "oddsSteps: [1, 2, 3, 4, 5, 6, 7, 8]")
            cfg_path.write_text(updated, encoding="utf-8", newline="\n")
            print(f"  [OK] Upgraded oddsSteps to 1X-8X in {cfg_path}")


def patch_backglass_js() -> None:
    """Wire 8X glowing side medallions, Pinball hiding, and random Coin-Insert & Bet light shows."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Expand FLASH_LAMP_IDS & BET_SCAN_IDS to include all 8X mini lamps & 8X side medallions
    new_flash_ids = """const FLASH_LAMP_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds4x', 'odds5x', 'odds6x', 'odds7x', 'odds8x',
  'bigOdds1x', 'bigOdds2x', 'bigOdds3x', 'bigOdds4x', 'bigOdds5x', 'bigOdds6x', 'bigOdds7x', 'bigOdds8x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10',
  'lampExtra1', 'lampExtra2', 'lampExtra3'
];
const BET_SCAN_IDS = [
  'bigOdds1x', 'bigOdds2x', 'bigOdds3x', 'bigOdds4x',
  'bigOdds5x', 'bigOdds6x', 'bigOdds7x', 'bigOdds8x',
  'odds1x', 'odds2x', 'odds3x', 'odds4x', 'odds5x', 'odds6x', 'odds7x', 'odds8x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10'
];
const BIG_ODDS_IDS = [
  'bigOdds1x', 'bigOdds2x', 'bigOdds3x', 'bigOdds4x',
  'bigOdds5x', 'bigOdds6x', 'bigOdds7x', 'bigOdds8x'
];
const BIG_ODDS_THEMES = [
  'big-odds-lit-ruby',
  'big-odds-lit-amber',
  'big-odds-lit-emerald',
  'big-odds-lit-cyan',
  'big-odds-lit-ruby',
  'big-odds-lit-amber',
  'big-odds-lit-magenta',
  'big-odds-lit-gold'
];"""

    flash_re = re.compile(
        r"const FLASH_LAMP_IDS = \[[\s\S]*?\];\s*const BET_SCAN_IDS = \[[\s\S]*?\];"
    )
    if "const BIG_ODDS_IDS =" not in code:
        if flash_re.search(code):
            code = flash_re.sub(new_flash_ids, code, count=1)
            print("  [OK] Expanded FLASH_LAMP_IDS & BET_SCAN_IDS for 8X glowing medallions in backglass.js")
        else:
            print("  [WARN] Could not locate FLASH_LAMP_IDS in backglass.js", file=sys.stderr)

    # 2. Add coinLightTimer + triggerCoinLightShow() helper right after triggerAwardBurst()
    if "function triggerCoinLightShow" not in code:
        coin_show_fn = r"""
  let coinLightTimer = null;
  function triggerCoinLightShow() {
    const table = getTable();
    if (!table || table.mode === 'pinball') return;
    if (coinLightTimer) {
      clearInterval(coinLightTimer);
      coinLightTimer = null;
    }
    const pool = [...BIG_ODDS_IDS, 'lampMagicLines', 'lampSpot25', 'lampSpot10'];
    let tick = 0;
    const totalTicks = 9;
    const runTick = () => {
      clearBetFlashClasses();
      // Light 3 colorful random lamps across Left Wing, Right Wing & features
      const leftId = BIG_ODDS_IDS[Math.floor(Math.random() * 4)];
      const rightId = BIG_ODDS_IDS[4 + Math.floor(Math.random() * 4)];
      const extraId = pool[Math.floor(Math.random() * pool.length)];
      for (const id of [leftId, rightId, extraId]) {
        const el = document.getElementById(id);
        if (el) el.classList.add('lamp-flash-step');
      }
      audio.playStepperTick(tick);
      tick++;
      if (tick >= totalTicks) {
        clearInterval(coinLightTimer);
        coinLightTimer = null;
        clearBetFlashClasses();
      }
    };
    runTick();
    coinLightTimer = setInterval(runTick, 68);
  }
"""
        anchor = "  function applyTableTheme(table) {"
        if anchor in code:
            code = code.replace(anchor, coin_show_fn + "\n" + anchor, 1)
            print("  [OK] Added triggerCoinLightShow() random light show in backglass.js")

    # 3. Auto-upgrade any Bingo table's oddsSteps to 1..8 and toggle Left/Right wings visibility per mode
    if "const leftWing = document.getElementById('oddsLeftWing');" not in code:
        wing_toggle = """    // Upgrade any Bingo table (including saved custom Bingo mods) to full 1X-8X odds
    if (table.mode !== 'pinball' && (!Array.isArray(table.oddsSteps) || table.oddsSteps.length < 8)) {
      table.oddsSteps = [1, 2, 3, 4, 5, 6, 7, 8];
    }
    const isPinballMode = table.mode === 'pinball';
    const leftWing = document.getElementById('oddsLeftWing');
    const rightWing = document.getElementById('oddsRightWing');
    if (leftWing) leftWing.classList.toggle('hidden', isPinballMode);
    if (rightWing) rightWing.classList.toggle('hidden', isPinballMode);
"""
        code = code.replace(
            "  function applyTableTheme(table) {\n",
            "  function applyTableTheme(table) {\n" + wing_toggle,
            1,
        )
        print("  [OK] Wired Bingo-only visibility & 1X-8X auto-upgrade in applyTableTheme()")

    # 4. Update updateUI() to illuminate all 8 side medallions (1X-4X left, 5X-8X right) with payouts
    old_odds_ui = """    const mult = table.oddsSteps[state.oddsIndex];
    table.oddsSteps.forEach((m, idx) => {
      const el = document.getElementById(`odds${m}x`);
      if (el) el.classList.toggle('lamp-amber-lit', !state.tilted && idx <= state.oddsIndex);
    });"""

    new_odds_ui = """    if (table.mode !== 'pinball' && (!Array.isArray(table.oddsSteps) || table.oddsSteps.length < 8)) {
      table.oddsSteps = [1, 2, 3, 4, 5, 6, 7, 8];
    }
    const safeOddsIdx = Math.max(0, Math.min(state.oddsIndex, table.oddsSteps.length - 1));
    const mult = table.oddsSteps[safeOddsIdx];
    table.oddsSteps.forEach((m, idx) => {
      const lit = !state.tilted && idx <= safeOddsIdx;
      const isCurrentTop = !state.tilted && idx === safeOddsIdx;
      const el = document.getElementById(`odds${m}x`);
      if (el) el.classList.toggle('lamp-amber-lit', lit);

      const bigEl = document.getElementById(`bigOdds${m}x`);
      if (bigEl) {
        const themeCls = BIG_ODDS_THEMES[idx] || 'big-odds-lit-amber';
        BIG_ODDS_THEMES.forEach(cls => bigEl.classList.remove(cls));
        bigEl.classList.toggle(themeCls, lit);
        bigEl.classList.toggle('big-odds-active', isCurrentTop);
        const p5El = document.getElementById(`bigOdds${m}xP5`);
        const p4El = document.getElementById(`bigOdds${m}xP4`);
        const p3El = document.getElementById(`bigOdds${m}xP3`);
        if (p5El && table.payouts) p5El.textContent = String(table.payouts[5] * m);
        if (p4El && table.payouts) p4El.textContent = String(table.payouts[4] * m);
        if (p3El && table.payouts) p3El.textContent = String(table.payouts[3] * m);
      }
    });"""

    if "const bigEl = document.getElementById(`bigOdds${m}x`);" not in code:
        if old_odds_ui in code:
            code = code.replace(old_odds_ui, new_odds_ui, 1)
            print("  [OK] Wired live 1X-8X medallion lighting & payouts in updateUI()")
        else:
            print("  [WARN] Could not locate oddsSteps.forEach in updateUI() of backglass.js", file=sys.stderr)

    # 5. Burst BOTH the mini lamp & big side medallion on odds step-up, and keep odds advance lively for 8X
    code = code.replace(
        "awardLampIds = [`odds${m}x`];",
        "awardLampIds = [`odds${m}x`, `bigOdds${m}x`];",
    )
    code = code.replace(
        "const advanceChance = Math.max(0.32, 0.62 - earnedCount * 0.05);",
        "const advanceChance = Math.max(0.38, 0.68 - earnedCount * 0.03);",
    )
    # Flash 3 lamps per stepper tick (left wing + right wing + feature) for an exciting Bally Big Show chase!
    old_step_flash = """      const id1 = scanPool[(step * 2 + Math.floor(Math.random() * 3)) % scanPool.length];
      const id2 = scanPool[(step * 2 + 4) % scanPool.length];
      const el1 = document.getElementById(id1);
      const el2 = document.getElementById(id2);
      if (el1) el1.classList.add('lamp-flash-step');
      if (el2) el2.classList.add('lamp-flash-step');"""
    new_step_flash = """      const id1 = BIG_ODDS_IDS[Math.floor(Math.random() * 4)];
      const id2 = BIG_ODDS_IDS[4 + Math.floor(Math.random() * 4)];
      const id3 = scanPool[(step * 3 + Math.floor(Math.random() * scanPool.length)) % scanPool.length];
      for (const fid of [id1, id2, id3]) {
        const fel = document.getElementById(fid);
        if (fel) fel.classList.add('lamp-flash-step');
      }"""
    if old_step_flash in code:
        code = code.replace(old_step_flash, new_step_flash, 1)
        print("  [OK] Upgraded BET / ADVANCE relay chase to dance across both 8X side wings")

    # 6. Export triggerCoinLightShow from createBackglassUI()
    if "triggerCoinLightShow," not in code:
        code = code.replace(
            "animateCreditsTo,",
            "animateCreditsTo,\n    triggerCoinLightShow,",
            1,
        )

    write_text(rel, code)


def patch_input_js() -> None:
    """Trigger the random 8X backglass light show when inserting credits (+10 CREDITS)."""
    rel = "js/engine/input.js"
    code = read_text(rel)

    if "triggerCoinLightShow" not in code:
        old_coin = "    backglass.animateCreditsTo(state.credits, true);\n    backglass.setStatus('+10 CREDITS ADDED!"
        new_coin = (
            "    backglass.animateCreditsTo(state.credits, true);\n"
            "    if (backglass.triggerCoinLightShow) backglass.triggerCoinLightShow();\n"
            "    backglass.setStatus('+10 CREDITS ADDED!"
        )
        if old_coin in code:
            code = code.replace(old_coin, new_coin, 1)
            print("  [OK] Wired +10 CREDITS coin insert to trigger random 8X light show in input.js")
        else:
            print("  [WARN] Could not locate #btnInsertCoin handler in input.js", file=sys.stderr)
    else:
        print("  [OK] input.js already triggers coin-insert light show")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.8.1 — 8X Bingo Odds, Centered Side Medallions & 5-4-3 Payout Order...")
    patch_cabinet_css()
    patch_index_html()
    patch_bingo_table_configs()
    patch_backglass_js()
    patch_input_js()

    print("\n✅ Updated to v3.8.1! Now run:")
    print('  ./Deploy.sh push "v3.8.1: Center 8X side medallions & order payout list 5-4-3"')


if __name__ == "__main__":
    main()