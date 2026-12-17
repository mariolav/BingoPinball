#!/usr/bin/env python3
"""
v3.8.3 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.8.2 (100% self-contained & idempotent):
  1. Sequential 1X -> 8X Payout Chase: during Coin Insert (+10 CR) and Bet/Advance,
     the 8 glowing side medallions chase strictly in order (1X -> 2X -> ... -> 8X)
     like a real Bally step-up payout ladder, while the other feature lamps keep
     their classic random arcade twinkle.
  2. Preserves (comments out) the redundant center 1X-8X box inside #bingoFeatureRow
     and replaces it with a glowing ★ SUPER ODDS ★ centerpiece featuring a large
     live multiplier readout, compact 5/4/3 payout pills, and a 4-arrow chase strip.
  3. Adds a vintage backlit SHOWTIME LIGHT-SHOW Marquee (#bingoShowtimePanel) in
     the open lower backglass area below the Extra Ball strip with 12 jeweled
     marquee bulbs and 5 glowing show medallions (hidden on Pinball tables).
  4. Bumps version badge and cache-busters to v3.8.3.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v383.py
  python3 patch_v383.py && ./Deploy.sh push "v3.8.3: Sequential 1X-8X chase, Super Odds centerpiece & Showtime light-box"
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


def find_balanced_div_bounds(html: str, start_pos: int) -> tuple[int, int] | None:
    """Given the index of an opening '<div', return (start_pos, end_pos_after_closing_div)."""
    tag_re = re.compile(r"<div\b|</div>", re.IGNORECASE)
    pos = html.find(">", start_pos)
    if pos == -1:
        return None
    pos += 1
    depth = 1
    while depth > 0:
        m = tag_re.search(html, pos)
        if not m:
            return None
        depth += 1 if m.group(0).lower().startswith("<div") else -1
        pos = m.end()
    return start_pos, pos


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
# 1. CSS ADDITIONS FOR SUPER ODDS CENTERPIECE & SHOWTIME LIGHT-BOX
# =============================================================================
SHOWTIME_CSS = r'''
/* === v3.8.3 Super Odds Centerpiece & Bottom Showtime Light-Box === */
.super-odds-val {
  font-family: 'Oswald', sans-serif;
  font-weight: 900;
  line-height: 1;
  color: #ffe98a;
  text-shadow: 0 0 10px rgba(255, 196, 46, 0.85), 0 0 22px rgba(255, 102, 26, 0.55);
  transition: transform 0.14s ease, color 0.14s ease;
}
.super-odds-val.tier-high {
  color: #fff6c2;
  text-shadow: 0 0 12px rgba(255, 224, 92, 0.95), 0 0 26px rgba(255, 56, 132, 0.75);
}

.arrow-chase-lamp {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  height: 18px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 900;
  color: rgba(255, 214, 130, 0.35);
  background: rgba(18, 8, 8, 0.72);
  border: 1px solid rgba(255, 190, 80, 0.25);
  transition: background 0.08s ease, color 0.08s ease, box-shadow 0.08s ease, transform 0.08s ease;
}
.arrow-chase-lamp.arrow-lit {
  color: #2b0a02;
  background: linear-gradient(180deg, #fff4a8 0%, #ffb726 55%, #e65c12 100%);
  border-color: #ffffff;
  box-shadow: 0 0 10px rgba(255, 212, 72, 0.95), 0 0 18px rgba(255, 112, 32, 0.7);
  transform: scale(1.06);
}

.showtime-panel {
  position: relative;
  background: radial-gradient(ellipse at 50% 45%, rgba(44, 18, 56, 0.88) 0%, rgba(16, 12, 34, 0.94) 68%, rgba(9, 7, 20, 0.97) 100%);
  border: 2px solid rgba(245, 196, 82, 0.82);
  box-shadow: inset 0 0 22px rgba(255, 196, 64, 0.14), 0 4px 14px rgba(0, 0, 0, 0.48);
  overflow: hidden;
}

.show-bulb {
  width: 9px;
  height: 9px;
  border-radius: 9999px;
  border: 1px solid rgba(255, 255, 255, 0.45);
  opacity: 0.34;
  transition: opacity 0.1s ease, transform 0.1s ease, box-shadow 0.1s ease;
}
.show-bulb.bulb-ruby    { background: #ff453a; }
.show-bulb.bulb-gold    { background: #ffd644; }
.show-bulb.bulb-emerald { background: #34e87a; }
.show-bulb.bulb-cyan    { background: #38e8ff; }
.show-bulb.bulb-magenta { background: #ff52c8; }

.show-bulb.bulb-lit {
  opacity: 1;
  transform: scale(1.24);
  border-color: #ffffff;
}
.show-bulb.bulb-ruby.bulb-lit    { box-shadow: 0 0 8px #ff453a, 0 0 14px rgba(255, 69, 58, 0.9); }
.show-bulb.bulb-gold.bulb-lit    { box-shadow: 0 0 8px #ffd644, 0 0 14px rgba(255, 214, 68, 0.95); }
.show-bulb.bulb-emerald.bulb-lit { box-shadow: 0 0 8px #34e87a, 0 0 14px rgba(52, 232, 122, 0.9); }
.show-bulb.bulb-cyan.bulb-lit    { box-shadow: 0 0 8px #38e8ff, 0 0 14px rgba(56, 232, 255, 0.9); }
.show-bulb.bulb-magenta.bulb-lit { box-shadow: 0 0 8px #ff52c8, 0 0 14px rgba(255, 82, 200, 0.9); }

.show-medallion {
  position: relative;
  border-radius: 8px;
  padding: 5px 4px;
  text-align: center;
  border: 1.5px solid rgba(255, 215, 120, 0.32);
  background: linear-gradient(180deg, rgba(24, 18, 42, 0.85) 0%, rgba(12, 9, 24, 0.92) 100%);
  color: rgba(255, 232, 180, 0.45);
  transition: transform 0.12s ease, box-shadow 0.12s ease, background 0.12s ease, color 0.12s ease, border-color 0.12s ease;
}
.show-medallion.med-lit-gold {
  color: #2b1002;
  border-color: #ffffff;
  background: linear-gradient(180deg, #fff6b8 0%, #ffc93c 55%, #d9780a 100%);
  box-shadow: 0 0 12px rgba(255, 212, 72, 0.95), 0 0 22px rgba(255, 148, 24, 0.6);
  transform: translateY(-1px) scale(1.03);
}
.show-medallion.med-lit-ruby {
  color: #ffffff;
  border-color: #ffe3b8;
  background: linear-gradient(180deg, #ff6b57 0%, #d92323 58%, #800b10 100%);
  box-shadow: 0 0 12px rgba(255, 76, 64, 0.92), 0 0 22px rgba(217, 35, 35, 0.65);
  transform: translateY(-1px) scale(1.03);
}
.show-medallion.med-lit-emerald {
  color: #042914;
  border-color: #e8ffef;
  background: linear-gradient(180deg, #8effb8 0%, #24d66b 58%, #0e7a3a 100%);
  box-shadow: 0 0 12px rgba(52, 232, 122, 0.92), 0 0 22px rgba(20, 184, 88, 0.6);
  transform: translateY(-1px) scale(1.03);
}
.show-medallion.med-lit-cyan {
  color: #041d2e;
  border-color: #e6fbff;
  background: linear-gradient(180deg, #9ef7ff 0%, #22c7f0 58%, #0c6996 100%);
  box-shadow: 0 0 12px rgba(56, 232, 255, 0.92), 0 0 22px rgba(18, 168, 224, 0.6);
  transform: translateY(-1px) scale(1.03);
}
.show-medallion.med-lit-magenta {
  color: #ffffff;
  border-color: #ffe6f8;
  background: linear-gradient(180deg, #ff85df 0%, #d9269d 58%, #750c56 100%);
  box-shadow: 0 0 12px rgba(255, 82, 200, 0.92), 0 0 22px rgba(217, 38, 157, 0.65);
  transform: translateY(-1px) scale(1.03);
}
'''


def patch_cabinet_css() -> None:
    """Append Super Odds & Showtime Light-Box styles to www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    marker = "/* === v3.8.3 Super Odds Centerpiece & Bottom Showtime Light-Box === */"
    if marker in css:
        css = css[:css.index(marker)].rstrip() + "\n\n" + SHOWTIME_CSS.lstrip("\n")
        print("  [OK] Refreshed v3.8.3 Showtime Light-Box CSS in cabinet.css")
    else:
        css = css.rstrip() + "\n\n" + SHOWTIME_CSS.lstrip("\n")
        print("  [OK] Added v3.8.3 Showtime Light-Box CSS to cabinet.css")

    write_text(rel, css)


# =============================================================================
# 2. NEW CENTER SUPER ODDS MARQUEE & BOTTOM SHOWTIME LIGHT-BOX HTML
# =============================================================================
NEW_CENTER_ODDS_HTML = r'''          <div id="centerSuperOddsBox" class="col-span-5 rounded-lg bg-gradient-to-b from-indigo-950/90 via-purple-950/85 to-stone-950/90 border border-amber-400/80 p-1.5 flex flex-col justify-between shadow-inner">
            <div class="flex items-center justify-between px-1">
              <span class="font-oswald text-[10px] tracking-widest text-amber-300 font-bold">★ SUPER ODDS ★</span>
              <span id="centerOddsBigVal" class="super-odds-val text-lg sm:text-xl tracking-wider">1X</span>
            </div>
            <div class="grid grid-cols-3 gap-1 font-mono-retro text-[10px] my-0.5">
              <div class="flex flex-col items-center bg-black/45 rounded py-0.5 border border-amber-400/40">
                <span class="text-[8px] text-amber-200/80">5-LINE</span>
                <span id="pay5" class="text-amber-300 font-bold">75 CR</span>
              </div>
              <div class="flex flex-col items-center bg-black/45 rounded py-0.5 border border-amber-400/30">
                <span class="text-[8px] text-amber-200/80">4-LINE</span>
                <span id="pay4" class="text-amber-200 font-bold">16 CR</span>
              </div>
              <div class="flex flex-col items-center bg-black/45 rounded py-0.5 border border-amber-400/25">
                <span class="text-[8px] text-amber-200/80">3-LINE</span>
                <span id="pay3" class="text-teal-200 font-bold">4 CR</span>
              </div>
            </div>
            <div class="grid grid-cols-4 gap-1 px-0.5">
              <div id="centerArrow0" class="arrow-chase-lamp">➔</div>
              <div id="centerArrow1" class="arrow-chase-lamp">➔</div>
              <div id="centerArrow2" class="arrow-chase-lamp">➔</div>
              <div id="centerArrow3" class="arrow-chase-lamp">➔</div>
            </div>
          </div>'''

SHOWTIME_PANEL_HTML = r'''
        <!-- v3.8.3 VINTAGE BACKLIT SHOWTIME LIGHT-SHOW MARQUEE (Bingo Tables) -->
        <div id="bingoShowtimePanel" class="showtime-panel w-full mt-2 rounded-xl p-2 flex flex-col justify-between gap-2 flex-1 min-h-[82px]">
          <!-- Top Jeweled Bulb Chaser Row -->
          <div class="flex items-center justify-between px-2">
            <span id="showBulb0" class="show-bulb bulb-ruby"></span>
            <span id="showBulb1" class="show-bulb bulb-gold"></span>
            <span id="showBulb2" class="show-bulb bulb-emerald"></span>
            <span id="showBulb3" class="show-bulb bulb-cyan"></span>
            <span id="showBulb4" class="show-bulb bulb-magenta"></span>
            <span class="font-oswald text-[10px] sm:text-xs tracking-[0.22em] text-amber-200/90 font-bold px-2">★ BALLY SHOWTIME LIGHTS ★</span>
            <span id="showBulb5" class="show-bulb bulb-magenta"></span>
            <span id="showBulb6" class="show-bulb bulb-cyan"></span>
            <span id="showBulb7" class="show-bulb bulb-emerald"></span>
            <span id="showBulb8" class="show-bulb bulb-gold"></span>
            <span id="showBulb9" class="show-bulb bulb-ruby"></span>
          </div>

          <!-- 5 Glowing Showtime Feature Medallions -->
          <div class="grid grid-cols-5 gap-1.5 px-1 my-auto">
            <div id="showMed0" class="show-medallion">
              <div class="font-oswald font-black text-[11px] sm:text-xs leading-tight">3 IN LINE</div>
              <div class="font-mono-retro text-[9px] opacity-85">BONUS</div>
            </div>
            <div id="showMed1" class="show-medallion">
              <div class="font-oswald font-black text-[11px] sm:text-xs leading-tight">4 IN LINE</div>
              <div class="font-mono-retro text-[9px] opacity-85">SUPER</div>
            </div>
            <div id="showMed2" class="show-medallion">
              <div class="font-oswald font-black text-[11px] sm:text-xs leading-tight">★ 5 LINE ★</div>
              <div class="font-mono-retro text-[9px] opacity-85">JACKPOT</div>
            </div>
            <div id="showMed3" class="show-medallion">
              <div class="font-oswald font-black text-[11px] sm:text-xs leading-tight">MAGIC</div>
              <div class="font-mono-retro text-[9px] opacity-85">ACTIVE</div>
            </div>
            <div id="showMed4" class="show-medallion">
              <div class="font-oswald font-black text-[11px] sm:text-xs leading-tight">8X MAX</div>
              <div class="font-mono-retro text-[9px] opacity-85">600 CR</div>
            </div>
          </div>

          <!-- Bottom Jeweled Bulb Chaser Row -->
          <div class="flex items-center justify-between px-3">
            <span id="showBulb10" class="show-bulb bulb-gold"></span>
            <span id="showBulb11" class="show-bulb bulb-cyan"></span>
            <span id="showBulb12" class="show-bulb bulb-ruby"></span>
            <span id="showBulb13" class="show-bulb bulb-emerald"></span>
            <span class="font-mono-retro text-[9px] tracking-widest text-amber-300/75">INSERT COIN OR BET TO ADVANCE ODDS UP TO 8X</span>
            <span id="showBulb14" class="show-bulb bulb-emerald"></span>
            <span id="showBulb15" class="show-bulb bulb-ruby"></span>
            <span id="showBulb16" class="show-bulb bulb-cyan"></span>
            <span id="showBulb17" class="show-bulb bulb-gold"></span>
          </div>
        </div>
'''


def patch_index_html() -> None:
    """Bump to v3.8.4, comment out old center 1X-8X box, add Super Odds Centerpiece & Showtime Panel."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.8.4", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.8.4", html)

    # 1. Comment out the old center 1X-8X box inside #bingoFeatureRow and replace with #centerSuperOddsBox
    if 'id="centerSuperOddsBox"' not in html:
        feat_idx = html.find('id="bingoFeatureRow"')
        # Anchor on id="pay5" (guaranteed inside the center col-span-5 odds box)
        pay5_idx = html.find('id="pay5"', feat_idx if feat_idx != -1 else 0)
        if feat_idx != -1 and pay5_idx != -1:
            col5_idx = html.rfind('col-span-5', feat_idx, pay5_idx)
            div_open = html.rfind('<div', feat_idx, col5_idx) if col5_idx != -1 else -1
            bounds = find_balanced_div_bounds(html, div_open) if div_open != -1 else None
            if bounds:
                s, e = bounds
                old_block = html[s:e]
                # Escape any accidental '--' inside HTML comments just in case
                safe_comment = old_block.replace("<!--", "<!- -").replace("-->", "- ->")
                replacement = (
                    "<!-- PRESERVED ORIGINAL CENTER 1X-8X ODDS BOX (commented out in v3.8.3)\n"
                    + safe_comment
                    + "\n          -->\n"
                    + NEW_CENTER_ODDS_HTML
                )
                html = html[:s] + replacement + html[e:]
                print("  [OK] Commented out old center 1X-8X box & added ★ SUPER ODDS ★ centerpiece in index.html")
            else:
                print("  [WARN] Could not locate balanced col-span-5 div around #pay5", file=sys.stderr)
        else:
            print("  [WARN] Could not locate #bingoFeatureRow / #pay5 in index.html", file=sys.stderr)
    else:
        print("  [OK] #centerSuperOddsBox already present in index.html")

    # 2. Add bottom #bingoShowtimePanel right after #bingoExtraStrip
    if 'id="bingoShowtimePanel"' not in html:
        strip_idx = html.find('id="bingoExtraStrip"')
        div_open = html.rfind('<div', 0, strip_idx) if strip_idx != -1 else -1
        bounds = find_balanced_div_bounds(html, div_open) if div_open != -1 else None
        if bounds:
            _, end_strip = bounds
            html = html[:end_strip] + "\n" + SHOWTIME_PANEL_HTML + html[end_strip:]
            print("  [OK] Added bottom #bingoShowtimePanel (Showtime Light-Show Marquee) to index.html")
        else:
            print("  [WARN] Could not locate #bingoExtraStrip closing tag in index.html", file=sys.stderr)
    else:
        print("  [OK] #bingoShowtimePanel already present in index.html")

    write_text("index.html", html)


# =============================================================================
# 3. PATCH BACKGLASS.JS (Sequential 1X-8X Chase + Showtime Light Show + Attract)
# =============================================================================
LIGHT_SHOW_ENGINE_JS = r'''  // === v3.8.3 SEQUENTIAL 1X-8X PAYOUT CHASE + SHOWTIME LIGHT-BOX ENGINE ===
  const SIDE_MEDALLION_IDS = [
    'oddsMedallion0', 'oddsMedallion1', 'oddsMedallion2', 'oddsMedallion3',
    'oddsMedallion4', 'oddsMedallion5', 'oddsMedallion6', 'oddsMedallion7'
  ];
  const RANDOM_FEATURE_IDS = [
    'lampMagicTitle', 'lampBefore4', 'lampBefore5',
    'lampSpot25', 'lampSpot10', 'lampExtra1', 'lampExtra2', 'lampExtra3'
  ];
  const CENTER_ARROW_IDS = ['centerArrow0', 'centerArrow1', 'centerArrow2', 'centerArrow3'];
  const SHOW_MED_IDS = ['showMed0', 'showMed1', 'showMed2', 'showMed3', 'showMed4'];
  const SHOW_MED_CLASSES = ['med-lit-cyan', 'med-lit-emerald', 'med-lit-gold', 'med-lit-magenta', 'med-lit-ruby'];
  const SHOW_BULB_COUNT = 18;

  let seqChaseTimer = null;
  let attractTimer = null;
  let attractTick = 0;

  function clearShowtimeLights() {
    SIDE_MEDALLION_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.classList.remove('bet-scan');
    });
    RANDOM_FEATURE_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.classList.remove('bet-flash', 'bet-scan');
    });
    CENTER_ARROW_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.classList.remove('arrow-lit');
    });
    for (let i = 0; i < SHOW_BULB_COUNT; i++) {
      const b = document.getElementById(`showBulb${i}`);
      if (b) b.classList.remove('bulb-lit');
    }
    SHOW_MED_IDS.forEach((id, idx) => {
      const m = document.getElementById(id);
      if (m) m.classList.remove(SHOW_MED_CLASSES[idx]);
    });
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

    // Light Showtime medallions based on active game progress / win
    const maxLine = state.bestLineLen || 0;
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
  }

  // Gentle vintage carnival bulb-chase while waiting for coin/bet or after a win
  function startShowtimeAttractLoop() {
    if (attractTimer) return;
    attractTimer = setInterval(() => {
      const tbl = getTable();
      if (!tbl || tbl.mode === 'pinball' || state.tilted || seqChaseTimer) return;
      const isIdleOrWin = state.phase === 'BETTING' || state.phase === 'EXTRA_OR_COLLECT' || state.currentWin > 0;
      attractTick = (attractTick + 1) % 60;

      for (let i = 0; i < SHOW_BULB_COUNT; i++) {
        const b = document.getElementById(`showBulb${i}`);
        if (!b) continue;
        if (state.currentWin > 0) {
          // Fast celebratory alternating chase on win!
          b.classList.toggle('bulb-lit', (i + attractTick) % 2 === 0);
        } else if (isIdleOrWin) {
          // Warm classic 3-bulb marquee marquee chase
          b.classList.toggle('bulb-lit', (i + attractTick) % 3 === 0);
        } else {
          // Subtle steady glow on every 4th bulb during active ball play
          b.classList.toggle('bulb-lit', i % 4 === 0);
        }
      }
    }, 220);
  }
  startShowtimeAttractLoop();

  // Unified light show:
  //   - 1X..8X Side Medallions ALWAYS chase IN SEQUENCE (0 -> 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7)
  //   - Other feature options (Magic, Before 4/5, Spots, Extra Balls) flash RANDOMLY
  //   - Center arrows & Bottom Showtime Marquee run a synchronized carnival chase!
  function runSequentialPayoutAndShowtimeShow(totalSteps = 10, stepMs = 70) {
    if (seqChaseTimer) {
      clearInterval(seqChaseTimer);
      seqChaseTimer = null;
    }
    const tbl = getTable();
    if (!tbl || tbl.mode === 'pinball') return;

    let step = 0;
    const targetOddsIdx = Math.max(0, Math.min(7, state.oddsIndex || 0));

    seqChaseTimer = setInterval(() => {
      // 1. SEQUENTIAL 1X -> 8X payout ladder chase (never random!)
      const seqIdx = step % SIDE_MEDALLION_IDS.length;
      SIDE_MEDALLION_IDS.forEach((id, i) => {
        const el = document.getElementById(id);
        if (el) el.classList.toggle('bet-scan', i === seqIdx);
      });

      // 2. Center 4-arrow left-to-right sweep
      const arrIdx = step % CENTER_ARROW_IDS.length;
      CENTER_ARROW_IDS.forEach((id, i) => {
        const el = document.getElementById(id);
        if (el) el.classList.toggle('arrow-lit', i <= arrIdx);
      });

      // 3. RANDOM arcade twinkle on the non-payout feature lamps
      RANDOM_FEATURE_IDS.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.classList.toggle('bet-flash', Math.random() < 0.42);
      });

      // 4. Bottom Showtime Light-Box bulbs & medallions chase!
      for (let i = 0; i < SHOW_BULB_COUNT; i++) {
        const b = document.getElementById(`showBulb${i}`);
        if (b) b.classList.toggle('bulb-lit', (i + step) % 2 === 0);
      }
      const medIdx = step % SHOW_MED_IDS.length;
      SHOW_MED_IDS.forEach((id, i) => {
        const m = document.getElementById(id);
        if (m) m.classList.toggle(SHOW_MED_CLASSES[i], i === medIdx || i === (medIdx + 2) % SHOW_MED_IDS.length);
      });

      step++;
      if (step >= totalSteps) {
        clearInterval(seqChaseTimer);
        seqChaseTimer = null;
        clearShowtimeLights();
        // Brief highlight settle on the player's current odds medallion
        const settledEl = document.getElementById(`oddsMedallion${targetOddsIdx}`);
        if (settledEl) {
          settledEl.classList.add('bet-scan');
          setTimeout(() => settledEl.classList.remove('bet-scan'), 220);
        }
        applyRestingShowtimeState();
      }
    }, stepMs);
  }
'''


def patch_backglass_js() -> None:
    """Wire sequential 1X-8X chase, Center Super Odds readout & Showtime panel in backglass.js."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Inject the v3.8.3 light-show engine helper block once right before updateUI()
    if "function runSequentialPayoutAndShowtimeShow" not in code:
        anchor_m = re.search(r"^[ \t]*function\s+updateUI\s*\(", code, re.MULTILINE)
        if anchor_m:
            code = code[:anchor_m.start()] + LIGHT_SHOW_ENGINE_JS + "\n" + code[anchor_m.start():]
            print("  [OK] Added Sequential 1X-8X Chase & Showtime Light-Box engine to backglass.js")
        else:
            print("  [ERROR] Could not locate updateUI() in backglass.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] Sequential 1X-8X Chase & Showtime Light-Box engine already present in backglass.js")

    # 2. Find any Bet/Advance light-show function whose body toggles 'bet-flash' or 'bet-scan'
    skip_fns = {
        "createBackglass",
        "runSequentialPayoutAndShowtimeShow",
        "clearShowtimeLights",
        "triggerCoinLightShow",
        "applyRestingShowtimeState",
        "startShowtimeAttractLoop",
    }
    replaced_bet_fns = []
    for fm in list(re.finditer(r"^[ \t]*function\s+([A-Za-z0-9_]+)\s*\([^)]*\)", code, re.MULTILINE)):
        fname = fm.group(1)
        if fname in skip_fns or fname in replaced_bet_fns:
            continue
        # Extract this function's balanced body to inspect if it drives bet-flash / bet-scan
        sig = fm.group(0)
        start_pos = code.find(sig)
        if start_pos == -1:
            continue
        b_open = code.find("{", start_pos)
        if b_open == -1:
            continue
        depth = 0
        pos = b_open
        while pos < len(code):
            if code[pos] == "{":
                depth += 1
            elif code[pos] == "}":
                depth -= 1
                if depth == 0:
                    break
            pos += 1
        fn_body = code[b_open:pos + 1]
        if ("bet-flash" in fn_body or "bet-scan" in fn_body) and "runSequentialPayoutAndShowtimeShow" not in fn_body:
            new_bet_show = f"  function {fname}() {{\n    runSequentialPayoutAndShowtimeShow(8, 65);\n  }}"
            code, ok_bet = replace_js_function(code, sig, new_bet_show)
            if ok_bet:
                replaced_bet_fns.append(fname)
                print(f"  [OK] Updated {fname}() for sequential 1X-8X chase in backglass.js")

    if not replaced_bet_fns and "runSequentialPayoutAndShowtimeShow(8, 65)" not in code:
        print("  [WARN] Could not auto-detect Bet light-show function in backglass.js", file=sys.stderr)
    elif not replaced_bet_fns:
        print("  [OK] Bet light-show function already updated for sequential 1X-8X chase")

    # 3. Replace triggerCoinLightShow() to run a full 2-pass sequential 1X-8X + Showtime light show
    coin_m = re.search(r"^[ \t]*function\s+triggerCoinLightShow\s*\([^)]*\)", code, re.MULTILINE)
    if coin_m:
        new_coin_show = "  function triggerCoinLightShow() {\n    runSequentialPayoutAndShowtimeShow(16, 62);\n  }"
        code, ok_coin = replace_js_function(code, coin_m.group(0), new_coin_show)
        if ok_coin:
            print("  [OK] Updated triggerCoinLightShow() for sequential 1X-8X chase in backglass.js")
    else:
        print("  [WARN] Could not locate triggerCoinLightShow() in backglass.js", file=sys.stderr)

    # 4. Hide #bingoShowtimePanel on Pinball tables & sync resting Showtime state in updateUI()
    if "bingoShowtimePanel" not in code:
        old_hide = "    const bingoExtraStrip = document.getElementById('bingoExtraStrip');"
        new_hide = (
            "    const bingoExtraStrip = document.getElementById('bingoExtraStrip');\n"
            "    const bingoShowtimePanel = document.getElementById('bingoShowtimePanel');"
        )
        if old_hide in code:
            code = code.replace(old_hide, new_hide, 1)
            code = code.replace(
                "    if (bingoExtraStrip) bingoExtraStrip.classList.toggle('hidden', isPinball);",
                "    if (bingoExtraStrip) bingoExtraStrip.classList.toggle('hidden', isPinball);\n"
                "    if (bingoShowtimePanel) bingoShowtimePanel.classList.toggle('hidden', isPinball);",
                1,
            )
            print("  [OK] Wired #bingoShowtimePanel visibility toggle for Bingo vs Pinball tables")

    if "applyRestingShowtimeState();" not in code.split("function updateUI()")[-1]:
        pay5_re = re.compile(r"([ \t]*[^\n]*['\"]pay5['\"][^\n]*\n)")
        if pay5_re.search(code):
            code = pay5_re.sub(
                r"\1    if (!seqChaseTimer) applyRestingShowtimeState();\n",
                code,
                count=1,
            )
            print("  [OK] Synced Center Super Odds & Showtime panel inside updateUI() in backglass.js")
        else:
            # Fallback: inject right after updateUI() opening brace's bingo branch
            ui_anchor = "  function updateUI() {"
            if ui_anchor in code:
                code = code.replace(
                    ui_anchor,
                    ui_anchor + "\n    if (!seqChaseTimer) applyRestingShowtimeState();",
                    1,
                )
                print("  [OK] Synced Center Super Odds & Showtime panel at start of updateUI() in backglass.js")
            else:
                print("  [WARN] Could not locate updateUI() in backglass.js", file=sys.stderr)
    else:
        print("  [OK] updateUI() already syncs Center Super Odds & Showtime panel")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.8.4 — Sequential 1X-8X Chase, Super Odds Centerpiece & Bottom Showtime Light-Box...")
    patch_cabinet_css()
    patch_index_html()
    patch_backglass_js()

    print("\n✅ Updated to v3.8.4! Now run:")
    print('  ./Deploy.sh push "v3.8.4: Fix sequential 1X-8X bet chase & live Super Odds sync"')


if __name__ == "__main__":
    main()