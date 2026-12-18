#!/usr/bin/env python3
"""
v3.9.36 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Embeds the front Coin/Bet/Extra/Collect and Nudge/Launch buttons directly
     into a solid Walnut Wood Front Apron Deck (recessed chrome sockets).
  2. Fixes 3D Cabinet blurriness by supersampling the playfield canvas backing
     store in 3D Cabinet mode and adds directional 3D drop shadows beneath
     posts, pop bumpers, and flippers for true tabletop depth.
  3. Minimizes the Backglass height in BOTH 3D Cabinet and 2D mode:
       - Smaller marquee banner & title font, compact credit counter moved to
         the top-left corner.
       - Clean minimal Pinball (non-Bingo) glass: hides secondary bonus/lane
         clutter so only Score Reels, Ball/High & Credits show.
       - Compact Bingo glass leaving open space below in 2D mode for future use.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.36.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3925.py
  python3 patch_v3925.py && ./Deploy.sh push "v3.9.36: Walnut-embedded controls, sharp 3D canvas, item shadows & minimal glass"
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
# 1. CSS: GENTLE 11° TILT + FULL-WIDTH 3D CABINET (LIVE TUNABLE VARIABLES)
# =============================================================================
CABINET_3D_CSS = r'''
/* === v3.9.36 Minimal Backglass (2D & 3D), Sharp 3D Cabinet & Walnut-Embedded Apron === */

/* Compact, lower-profile Backglass in BOTH 2D (leaves space below for future widgets) & 3D */
#backglassPanel {
  height: auto !important;
  align-self: flex-start !important;
}
#backglassPanel .marquee-header {
  padding: 2px 6px !important;
  margin-bottom: 2px !important;
}
#backglassPanel #tableTitle {
  font-size: 0.98rem !important;
  line-height: 1.05 !important;
}

/* Move credit counter row to the left corner & slim the 4 mechanical wheels */
#backglassPanel div:has(> .credit-wheel),
#backglassPanel div:has(> div > .credit-wheel) {
  justify-content: flex-start !important;
}
#backglassPanel .credit-wheel {
  height: 20px !important;
  width: 16px !important;
}

/* Minimal Non-Bingo (Pinball) Glass: keep Score Reels + Ball/High + Credits, hide extra light clutter */
body.mode-pinball #pinballPanel > div:nth-child(n+2),
body.mode-pinball #pinballBonusLadder,
body.mode-pinball #pinballRolloverRow,
body.mode-pinball #pinballDropRow {
  display: none !important;
}
body.mode-pinball #backglassPanel .marquee-header + div {
  margin-top: 1px !important;
  margin-bottom: 1px !important;
}

/* Compact Bingo Glass in 2D mode (gives clean open area beneath the glass) */
#backglassPanel .bingo-card-sizer {
  max-width: clamp(150px, 24dvh, 215px) !important;
}
#backglassPanel .odds-medallion {
  min-height: 24px !important;
  padding: 1px 3px !important;
}
#backglassPanel #bingoShowtimePanel {
  min-height: 0 !important;
  padding: 3px 5px !important;
  gap: 2px !important;
}

section:has(#playfieldWrapper),
div:has(> #playfieldWrapper) {
  perspective: 1150px;
  perspective-origin: 50% 42%;
}

#playfieldWrapper {
  position: relative;
  transform-origin: 50% 56%;
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease;
  will-change: transform;
}

/* Mode 1: Gentle Lower-Degree 3D Tilt (11° side-by-side play) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper {
  transform: rotateX(11deg) scale(0.965);
  border-radius: 14px;
  box-shadow:
    0 8px 0 #3f210f,
    0 12px 0 #241107,
    0 22px 34px rgba(0, 0, 0, 0.74);
}

/* Mode 2: FULL-SCREEN 3D ARCADE CABINET (Controlled by Live 🎛️ TUNE 3D Variables) */
body.view-3d-cabinet:not(.edit-workbench-open) {
  --cab-pf-h: 52dvh;
  --cab-pf-w: 31.2dvh;
  --cab-top-w: 41.5dvh;
  --cab-persp: 68dvh;
  --cab-tilt: 36deg;
  --cab-sx: 1.34;
  --cab-ty: 0px;
  --cab-bot-w: min(740px, 96vw);
  background: radial-gradient(ellipse at 50% 24%, #1f162b 0%, #0a070f 68%, #030205 100%) !important;
  overflow: hidden !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) main,
body.view-3d-cabinet:not(.edit-workbench-open) .cabinet-grid-host,
body.view-3d-cabinet:not(.edit-workbench-open) body > div.lg\:h-screen {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  gap: 0 !important;
  padding: 4px 6px 4px !important;
  height: 100dvh !important;
  max-height: 100dvh !important;
  overflow: hidden !important;
}

/* Compact Upright Backglass Headbox standing behind top arch (gives 65%+ height to the table!) */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel {
  flex: 0 0 auto !important;
  align-self: center !important;
  width: var(--cab-top-w) !important;
  max-width: var(--cab-top-w) !important;
  height: auto !important;
  max-height: 32dvh !important;
  min-height: 0 !important;
  padding: 3px 6px !important;
  gap: 2px !important;
  overflow: hidden !important;
  border-radius: 10px 10px 2px 2px !important;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.85), inset 0 0 18px rgba(255, 210, 95, 0.16) !important;
  z-index: 25 !important;
}
body.view-3d-cabinet.mode-pinball:not(.edit-workbench-open) #backglassPanel {
  max-height: 22dvh !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #tableTitle {
  font-size: 0.88rem !important;
  line-height: 1.0 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-card-sizer {
  max-width: clamp(114px, 16dvh, 152px) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-cell {
  font-size: 0.70rem !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion {
  min-height: 19px !important;
  padding: 1px 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-mult {
  font-size: 7.5px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p5 {
  font-size: 8.5px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p4,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p3 {
  font-size: 7px !important;
  line-height: 1.0 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoShowtimePanel {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoFeatureRow,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoExtraStrip {
  margin-top: 1px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusBar,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusText,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusDisplay,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusLine {
  height: 15px !important;
  min-height: 15px !important;
  max-height: 15px !important;
  line-height: 14px !important;
  font-size: 9px !important;
}

/* Playfield Cabinet Host: deep 3D perspective so bottom flares wide toward the player */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas),
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #playfieldWrapper) {
  flex: 1 1 auto !important;
  width: 100% !important;
  min-height: 0 !important;
  padding: 0 !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  perspective: var(--cab-persp) !important;
  perspective-origin: 50% 0% !important;
  overflow: visible !important;
  position: relative !important;
}

/* Live-tunable 3D Cabinet Playfield wrapper */
body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper {
  flex: 0 0 var(--cab-pf-h) !important;
  height: var(--cab-pf-h) !important;
  min-height: 0 !important;
  width: var(--cab-pf-w) !important;
  max-width: 96vw !important;
  overflow: visible !important;
  background: #2b1307 !important;
  border-left: 2px solid #2b1307 !important;
  border-right: 2px solid #2b1307 !important;
  transform-origin: 50% 0% !important;
  transform: translateY(var(--cab-ty)) rotateX(var(--cab-tilt)) scaleX(var(--cab-sx)) !important;
  border-radius: 3px 3px 14px 14px;
  box-shadow:
    0 14px 0 #472511,
    0 19px 0 #261207,
    0 34px 52px rgba(0, 0, 0, 0.92);
}

/* Hide the top red flipper bar over the apron in 3D Cabinet mode (use wooden-side buttons or Z / /) */
body.view-3d-cabinet:not(.edit-workbench-open) #flipperBar {
  display: none !important;
}

/* Solid Walnut Wood Front Apron Control Deck — Upper Row (Coin / Bet / Extra / Collect embedded in wood) */
#cabApronCoinPad {
  display: none;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  position: fixed !important;
  left: 50% !important;
  bottom: 43px !important;
  transform: translateX(-50%) !important;
  width: var(--cab-bot-w) !important;
  max-width: 96vw !important;
  min-height: 36px !important;
  z-index: 55 !important;
  padding: 6px 16px 5px !important;
  border-radius: 10px 10px 0 0 !important;
  background:
    radial-gradient(circle at 12px 12px, #fde68a 0%, #b45309 2.3px, #2b1307 3.5px, transparent 4px),
    radial-gradient(circle at calc(100% - 12px) 12px, #fde68a 0%, #b45309 2.3px, #2b1307 3.5px, transparent 4px),
    repeating-linear-gradient(
      90deg,
      rgba(48, 22, 8, 0.22) 0px,
      rgba(48, 22, 8, 0.22) 2px,
      rgba(180, 108, 52, 0.14) 2px,
      rgba(180, 108, 52, 0.14) 7px
    ),
    linear-gradient(180deg, #a86432 0%, #834920 48%, #633414 100%) !important;
  border-top: 2px solid #d4965b !important;
  border-left: 3px solid #3f1d0b !important;
  border-right: 3px solid #3f1d0b !important;
  border-bottom: none !important;
  box-shadow:
    inset 0 2px 4px rgba(255, 224, 178, 0.28),
    0 -5px 18px rgba(0, 0, 0, 0.72) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad > div {
  position: static !important;
  width: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
  gap: 8px !important;
  background: transparent !important;
}

/* Recessed Chrome-Bezel Arcade Buttons sunk directly into the Walnut Wood */
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad button {
  padding-top: 4px !important;
  padding-bottom: 4px !important;
  font-size: 10.5px !important;
  border-radius: 9999px !important;
  border: 2px solid rgba(255, 240, 210, 0.55) !important;
  box-shadow:
    inset 0 2px 3px rgba(255, 255, 255, 0.42),
    inset 0 -3px 5px rgba(0, 0, 0, 0.45),
    0 0 0 2px #261005,
    0 0 0 3.5px #cbd5e1,
    0 4px 8px rgba(0, 0, 0, 0.78) !important;
  transition: transform 0.06s ease, filter 0.08s ease !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad button:active {
  transform: translateY(1.5px) scale(0.97) !important;
  filter: brightness(1.18) !important;
}

/* Solid Walnut Wood Front Apron Control Deck — Lower Row (L/R Nudge, A-B-C-D / Line 1-2-3, Pull & Launch) */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas) > div:not(#playfieldWrapper):not(#tableEditorBar):not(#flipperBar) {
  position: fixed !important;
  left: 50% !important;
  bottom: 3px !important;
  transform: translateX(-50%) !important;
  width: var(--cab-bot-w) !important;
  max-width: 96vw !important;
  min-height: 40px !important;
  z-index: 54 !important;
  margin: 0 !important;
  padding: 4px 16px 6px !important;
  border-radius: 0 0 12px 12px !important;
  background:
    radial-gradient(circle at 12px calc(100% - 11px), #fde68a 0%, #b45309 2.3px, #2b1307 3.5px, transparent 4px),
    radial-gradient(circle at calc(100% - 12px) calc(100% - 11px), #fde68a 0%, #b45309 2.3px, #2b1307 3.5px, transparent 4px),
    repeating-linear-gradient(
      90deg,
      rgba(48, 22, 8, 0.24) 0px,
      rgba(48, 22, 8, 0.24) 2px,
      rgba(165, 96, 44, 0.12) 2px,
      rgba(165, 96, 44, 0.12) 7px
    ),
    linear-gradient(180deg, #633414 0%, #4d260d 62%, #361907 100%) !important;
  border-top: 1px solid rgba(40, 16, 5, 0.55) !important;
  border-left: 3px solid #3f1d0b !important;
  border-right: 3px solid #3f1d0b !important;
  border-bottom: 3px solid #261005 !important;
  box-shadow:
    inset 0 -2px 5px rgba(0, 0, 0, 0.55),
    0 10px 26px rgba(0, 0, 0, 0.9) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas) > div:not(#playfieldWrapper):not(#tableEditorBar):not(#flipperBar) button {
  border-radius: 9999px !important;
  box-shadow:
    inset 0 2px 3px rgba(255, 255, 255, 0.35),
    inset 0 -2px 4px rgba(0, 0, 0, 0.45),
    0 0 0 1.8px #261005,
    0 0 0 3px #cbd5e1,
    0 3px 6px rgba(0, 0, 0, 0.78) !important;
}

#playfieldWrapper {
  position: relative;
  transform-origin: 50% 56%;
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.25s ease;
  will-change: transform;
}

/* Mode 1: Gentle Lower-Degree 3D Tilt (11° side-by-side play) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper {
  transform: rotateX(11deg) scale(0.965);
  border-radius: 14px;
  box-shadow:
    0 8px 0 #3f210f,
    0 12px 0 #241107,
    0 22px 34px rgba(0, 0, 0, 0.74);
}

/* Mode 2: FULL-SCREEN 3D ARCADE CABINET (Controlled by Live 🎛️ TUNE 3D Variables) */
body.view-3d-cabinet:not(.edit-workbench-open) {
  --cab-pf-h: 45dvh;
  --cab-pf-w: 27dvh;
  --cab-top-w: 39dvh;
  --cab-persp: 66dvh;
  --cab-tilt: 38deg;
  --cab-sx: 1.38;
  --cab-ty: 0px;
  --cab-bot-w: min(740px, 96vw);
  background: radial-gradient(ellipse at 50% 24%, #1f162b 0%, #0a070f 68%, #030205 100%) !important;
  overflow: hidden !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) main,
body.view-3d-cabinet:not(.edit-workbench-open) .cabinet-grid-host,
body.view-3d-cabinet:not(.edit-workbench-open) body > div.lg\:h-screen {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  gap: 0 !important;
  padding: 4px 6px 4px !important;
  height: 100dvh !important;
  max-height: 100dvh !important;
  overflow: hidden !important;
}

/* Upright Glowing Backglass Headbox standing behind the top arch (flush 1:1 width match) */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel {
  flex: 0 0 auto !important;
  width: var(--cab-top-w) !important;
  max-width: var(--cab-top-w) !important;
  height: auto !important;
  max-height: 41dvh !important;
  min-height: 0 !important;
  padding: 4px 6px !important;
  gap: 2px !important;
  overflow: hidden !important;
  border-radius: 10px 10px 2px 2px !important;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.85), inset 0 0 18px rgba(255, 210, 95, 0.16) !important;
  z-index: 25 !important;
}

/* Keep the full bottom of the Backglass (GAMES / BALLS / WON) cleanly visible with zero scrollbar */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .marquee-header {
  padding: 2px 6px !important;
  margin-bottom: 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #tableTitle {
  font-size: 1.0rem !important;
  line-height: 1.0 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-card-sizer {
  max-width: clamp(132px, 19dvh, 180px) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-cell {
  font-size: 0.76rem !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion {
  min-height: 23px !important;
  padding: 1px 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-mult {
  font-size: 8px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p5 {
  font-size: 9px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p4,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p3 {
  font-size: 7.5px !important;
  line-height: 1.0 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoShowtimePanel {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoFeatureRow,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoExtraStrip {
  margin-top: 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusBar,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusText,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusDisplay,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusLine {
  height: 16px !important;
  min-height: 16px !important;
  max-height: 16px !important;
  line-height: 15px !important;
  font-size: 9.5px !important;
}

/* Playfield Cabinet Host: deep 3D perspective so bottom flares wide toward the player */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas),
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #playfieldWrapper) {
  flex: 1 1 auto !important;
  width: 100% !important;
  min-height: 0 !important;
  padding: 0 !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  perspective: var(--cab-persp) !important;
  perspective-origin: 50% 0% !important;
  overflow: visible !important;
  position: relative !important;
}

/* Live-tunable 3D Cabinet Playfield wrapper */
body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper {
  flex: 0 0 var(--cab-pf-h) !important;
  height: var(--cab-pf-h) !important;
  min-height: 0 !important;
  width: var(--cab-pf-w) !important;
  max-width: 96vw !important;
  overflow: visible !important;
  background: #2b1307 !important;
  border-left: 2px solid #2b1307 !important;
  border-right: 2px solid #2b1307 !important;
  transform-origin: 50% 0% !important;
  transform: translateY(var(--cab-ty)) rotateX(var(--cab-tilt)) scaleX(var(--cab-sx)) !important;
  border-radius: 3px 3px 14px 14px;
  box-shadow:
    0 14px 0 #472511,
    0 19px 0 #261207,
    0 34px 52px rgba(0, 0, 0, 0.92);
}

/* Hide the top red flipper bar over the apron in 3D Cabinet mode (use wooden-side buttons or Z / /) */
body.view-3d-cabinet:not(.edit-workbench-open) #flipperBar {
  display: none !important;
}

/* Unified Front Wood Apron Control Deck — Upper Recessed Arcade Insert Plate (Coin / Bet / Extra / Collect) */
#cabApronCoinPad {
  display: none;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  position: fixed !important;
  left: 50% !important;
  bottom: 43px !important;
  transform: translateX(-50%) !important;
  width: var(--cab-bot-w) !important;
  max-width: 96vw !important;
  min-height: 36px !important;
  z-index: 55 !important;
  padding: 6px 14px 5px !important;
  border-radius: 10px 10px 0 0 !important;
  /* Walnut wood outer apron frame with recessed dark-slate arcade faceplate & vintage pinstripes */
  background:
    radial-gradient(circle at 12px 12px, #e2e8f0 0%, #94a3b8 2.2px, #1e293b 3.4px, transparent 4px),
    radial-gradient(circle at calc(100% - 12px) 12px, #e2e8f0 0%, #94a3b8 2.2px, #1e293b 3.4px, transparent 4px),
    linear-gradient(180deg, #1b222c 0%, #11161d 100%) padding-box,
    linear-gradient(90deg, #6e3b1b 0%, #9c5b2e 8%, #7a421e 50%, #9c5b2e 92%, #6e3b1b 100%) border-box !important;
  border-top: 5px solid transparent !important;
  border-left: 7px solid transparent !important;
  border-right: 7px solid transparent !important;
  border-bottom: none !important;
  box-shadow:
    inset 0 0 0 1.5px rgba(56, 210, 255, 0.55),
    inset 0 0 0 3.5px rgba(220, 58, 58, 0.42),
    0 -4px 16px rgba(0, 0, 0, 0.72) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad > div {
  position: static !important;
  width: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
  gap: 8px !important;
  background: transparent !important;
}

/* Recessed Chrome-Bezel Arcade Dome Buttons embedded into the Front Apron Deck */
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad button {
  padding-top: 4px !important;
  padding-bottom: 4px !important;
  font-size: 10.5px !important;
  border-radius: 9999px !important;
  border: 2px solid rgba(255, 240, 210, 0.55) !important;
  box-shadow:
    inset 0 2px 3px rgba(255, 255, 255, 0.42),
    inset 0 -3px 5px rgba(0, 0, 0, 0.45),
    0 0 0 2px #0c0a09,
    0 0 0 3.5px #94a3b8,
    0 4px 8px rgba(0, 0, 0, 0.85) !important;
  transition: transform 0.06s ease, filter 0.08s ease !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad button:active {
  transform: translateY(1.5px) scale(0.97) !important;
  filter: brightness(1.18) !important;
}

/* Unified Front Wood Apron Control Deck — Lower Walnut Lockbar Rail (L/R Nudge, A-B-C-D / Line 1-2-3, Pull & Launch) */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas) > div:not(#playfieldWrapper):not(#tableEditorBar):not(#flipperBar) {
  position: fixed !important;
  left: 50% !important;
  bottom: 3px !important;
  transform: translateX(-50%) !important;
  width: var(--cab-bot-w) !important;
  max-width: 96vw !important;
  min-height: 40px !important;
  z-index: 54 !important;
  margin: 0 !important;
  padding: 4px 14px 6px !important;
  border-radius: 0 0 12px 12px !important;
  background:
    radial-gradient(circle at 12px calc(100% - 11px), #e2e8f0 0%, #94a3b8 2.2px, #1e293b 3.4px, transparent 4px),
    radial-gradient(circle at calc(100% - 12px) calc(100% - 11px), #e2e8f0 0%, #94a3b8 2.2px, #1e293b 3.4px, transparent 4px),
    linear-gradient(180deg, #11161d 0%, #0b0e14 100%) padding-box,
    linear-gradient(90deg, #6e3b1b 0%, #9c5b2e 8%, #7a421e 50%, #9c5b2e 92%, #6e3b1b 100%) border-box !important;
  border-top: 1px solid rgba(56, 210, 255, 0.25) !important;
  border-left: 7px solid transparent !important;
  border-right: 7px solid transparent !important;
  border-bottom: 6px solid transparent !important;
  box-shadow:
    inset 0 -1.5px 0 rgba(56, 210, 255, 0.55),
    inset 0 -3.5px 0 rgba(220, 58, 58, 0.42),
    0 10px 26px rgba(0, 0, 0, 0.9) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas) > div:not(#playfieldWrapper):not(#tableEditorBar):not(#flipperBar) button {
  border-radius: 9999px !important;
  box-shadow:
    inset 0 2px 3px rgba(255, 255, 255, 0.35),
    inset 0 -2px 4px rgba(0, 0, 0, 0.45),
    0 0 0 1.5px #0c0a09,
    0 0 0 2.8px #94a3b8,
    0 3px 6px rgba(0, 0, 0, 0.8) !important;
}

/* 3D Wooden-Side Red Arcade Flipper Buttons (shown ONLY in Cabinet mode on flipper tables) */
.cab-side-flip-btn {
  display: none;
  position: absolute;
  bottom: 13%;
  width: 13px;
  height: 44px;
  z-index: 30;
  padding: 0;
  cursor: pointer;
  border: 2px solid #2b1307;
  background: linear-gradient(180deg, #ff6b57 0%, #d92323 52%, #7d0c0c 100%);
  box-shadow:
    inset 0 2px 3px rgba(255, 235, 210, 0.65),
    0 5px 10px rgba(0, 0, 0, 0.78);
  transition: transform 0.06s ease, filter 0.06s ease;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}
#cabSideFlipLeft {
  left: -13px;
  border-radius: 7px 2px 2px 7px;
}
#cabSideFlipRight {
  right: -13px;
  border-radius: 2px 7px 7px 2px;
}
body.view-3d-cabinet.has-flippers-cab:not(.edit-workbench-open) .cab-side-flip-btn {
  display: block;
}
#cabSideFlipLeft.pressed {
  transform: translateX(3px) scaleX(0.76);
  filter: brightness(1.22);
}
#cabSideFlipRight.pressed {
  transform: translateX(-3px) scaleX(0.76);
  filter: brightness(1.22);
}

/* Tempered-glass reflection sheen while in 3D view (pure GPU CSS) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper::after,
body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper::after {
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

/* Always flatten to exact 2D & hide 3D/Fullscreen controls inside 🛠️ EDIT Mode */
body.edit-workbench-open #playfieldWrapper {
  transform: none !important;
  box-shadow: none !important;
}
body.edit-workbench-open #btnToggle3DView,
body.edit-workbench-open #btnToggleFullscreen,
body.edit-workbench-open #btnToggleTune3D,
body.edit-workbench-open #cab3dTuner,
body.edit-workbench-open .cab-side-flip-btn,
body.edit-workbench-open #cabApronCoinPad {
  display: none !important;
}

/* Show 🎛️ TUNE button & floating tuner panel ONLY in 🖥️ 3D: CABINET mode */
#btnToggleTune3D,
#cab3dTuner {
  display: none;
}
body.view-3d-cabinet:not(.edit-workbench-open) #btnToggleTune3D {
  display: inline-flex !important;
  align-items: center;
}
body.view-3d-cabinet.tune-3d-open:not(.edit-workbench-open) #cab3dTuner {
  display: flex !important;
}
#cab3dTuner {
  position: fixed;
  top: 12px;
  right: 12px;
  z-index: 90;
  width: 248px;
  flex-direction: column;
  gap: 7px;
  padding: 10px;
  border-radius: 12px;
  background: rgba(14, 10, 22, 0.90);
  border: 1.5px solid rgba(251, 191, 36, 0.65);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.85);
  color: #fef3c7;
  font-family: 'Oswald', sans-serif;
}
#cab3dTuner .tuner-row {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
#cab3dTuner .tuner-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 10.5px;
  letter-spacing: 0.05em;
}
#cab3dTuner .tuner-ctrl {
  display: flex;
  align-items: center;
  gap: 4px;
}
#cab3dTuner .tuner-step {
  width: 22px;
  height: 20px;
  border-radius: 5px;
  background: #292524;
  border: 1px solid rgba(251, 191, 36, 0.45);
  color: #fde68a;
  font-size: 10px;
  font-weight: 700;
  cursor: pointer;
  flex: 0 0 auto;
}
#cab3dTuner .tuner-step:hover {
  background: #44403c;
}
#cab3dTuner input[type="range"] {
  flex: 1 1 auto;
  accent-color: #fbbf24;
  height: 16px;
  cursor: pointer;
}
'''


def patch_cabinet_css() -> None:
    """Install/refresh v3.9.36 3D Cabinet CSS in www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    # Cleanly strip any prior v3.9.24..v3.9.36 3D view CSS block before appending
    for marker in [
        "/* === v3.9.36 Minimal Backglass",
        "/* === v3.9.33 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.32 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.31 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.30 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.29 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.28 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.27 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.26 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.25 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.24 GPU Fake-3D Tilted Pinball Cabinet View === */",
    ]:
        if marker in css:
            css = css[:css.index(marker)].rstrip()

    css = css.rstrip() + "\n\n" + CABINET_3D_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Updated v3.9.36 Walnut-Embedded Controls & Minimal Backglass CSS in cabinet.css")


# =============================================================================
# 2. HTML + SELF-CONTAINED 3D CABINET, LIVE TUNER, SIDE FLIPPERS & COIN PAD JS
# =============================================================================
VIEW_3D_SCRIPT_HTML = r'''
  <!-- v3.9.36 Persistent 3D Tilt / Full-Screen 3D Cabinet / Live 3D Tuner / Minimal Mode Sync -->
  <script id="view3dToggleScript">
    (function () {
      const STORAGE_KEY = 'bingoPinball_view3d_v2';
      const TUNE_KEY = 'bingoPinball_cab3dTune_v2';
      const TUNE_DEFAULTS = {
        tilt: 36,
        ty: 0,
        pfW: 31.2,
        sx: 1.34,
        pfH: 52.0,
        persp: 68,
        topW: 41.5
      };
      const MODES = [
        { id: 'off',     label: '📐 3D: OFF',     cls: null },
        { id: 'tilt',    label: '📐 3D: TILT',    cls: 'view-3d-tilt' },
        { id: 'cabinet', label: '🖥️ 3D: CABINET', cls: 'view-3d-cabinet' }
      ];

      let coinOrigParent = null;
      let coinOrigNext = null;
      let tuneResizeRaf = null;
      let tuneState = { ...TUNE_DEFAULTS };

      function loadTuneState() {
        try {
          const raw = localStorage.getItem(TUNE_KEY);
          if (raw) {
            const parsed = JSON.parse(raw);
            if (parsed && typeof parsed === 'object') {
              tuneState = { ...TUNE_DEFAULTS, ...parsed };
            }
          }
        } catch (_) {}
      }

      function saveTuneState() {
        try { localStorage.setItem(TUNE_KEY, JSON.stringify(tuneState)); } catch (_) {}
      }

      function applyTuneVars(triggerResize = true) {
        const s = document.body.style;
        s.setProperty('--cab-tilt', `${tuneState.tilt}deg`);
        s.setProperty('--cab-ty', `${tuneState.ty}px`);
        s.setProperty('--cab-pf-w', `${tuneState.pfW}dvh`);
        s.setProperty('--cab-sx', `${tuneState.sx}`);
        s.setProperty('--cab-pf-h', `${tuneState.pfH}dvh`);
        s.setProperty('--cab-persp', `${tuneState.persp}dvh`);
        s.setProperty('--cab-top-w', `${tuneState.topW}dvh`);

        const fields = [
          ['tuneTilt',  'tuneTiltVal',  tuneState.tilt,  v => `${v}°`],
          ['tuneTy',    'tuneTyVal',    tuneState.ty,    v => `${v}px`],
          ['tunePfW',   'tunePfWVal',   tuneState.pfW,   v => `${Number(v).toFixed(1)}vh`],
          ['tuneSx',    'tuneSxVal',    tuneState.sx,    v => `${Number(v).toFixed(2)}x`],
          ['tunePfH',   'tunePfHVal',   tuneState.pfH,   v => `${Number(v).toFixed(1)}vh`],
          ['tunePersp', 'tunePerspVal', tuneState.persp, v => `${v}vh`],
          ['tuneTopW',  'tuneTopWVal',  tuneState.topW,  v => `${Number(v).toFixed(1)}vh`]
        ];
        for (const [inId, valId, val, fmt] of fields) {
          const inp = document.getElementById(inId);
          const lbl = document.getElementById(valId);
          if (inp && Number(inp.value) !== Number(val)) inp.value = String(val);
          if (lbl) lbl.textContent = fmt(val);
        }

        if (triggerResize && document.body.classList.contains('view-3d-cabinet')) {
          if (tuneResizeRaf) cancelAnimationFrame(tuneResizeRaf);
          tuneResizeRaf = requestAnimationFrame(() => {
            tuneResizeRaf = null;
            window.dispatchEvent(new Event('resize'));
          });
        }
      }

      function initLiveTunerUI() {
        loadTuneState();
        applyTuneVars(false);

        const bindings = [
          { id: 'tuneTilt',  key: 'tilt',  step: 1,    min: 0,    max: 55 },
          { id: 'tuneTy',    key: 'ty',    step: 4,    min: -120, max: 160 },
          { id: 'tunePfW',   key: 'pfW',   step: 0.5,  min: 16,   max: 65 },
          { id: 'tuneSx',    key: 'sx',    step: 0.02, min: 0.8,  max: 1.85 },
          { id: 'tunePfH',   key: 'pfH',   step: 0.5,  min: 30,   max: 75 },
          { id: 'tunePersp', key: 'persp', step: 2,    min: 35,   max: 130 },
          { id: 'tuneTopW',  key: 'topW',  step: 0.5,  min: 25,   max: 75 }
        ];

        for (const b of bindings) {
          const inp = document.getElementById(b.id);
          if (inp) {
            inp.addEventListener('input', () => {
              tuneState[b.key] = Number(inp.value);
              saveTuneState();
              applyTuneVars(true);
            });
          }
          document.querySelectorAll(`[data-tunestep="${b.key}"]`).forEach(btn => {
            btn.addEventListener('click', (e) => {
              e.preventDefault();
              e.stopPropagation();
              const dir = Number(btn.dataset.dir || 1);
              const raw = Number(tuneState[b.key]) + dir * b.step;
              const clamped = Math.max(b.min, Math.min(b.max, Math.round(raw * 100) / 100));
              tuneState[b.key] = clamped;
              saveTuneState();
              applyTuneVars(true);
            });
          });
        }

        const msgEl = document.getElementById('cab3dTuneMsg');
        const showMsg = (txt) => {
          if (!msgEl) return;
          msgEl.textContent = txt;
          setTimeout(() => { if (msgEl.textContent === txt) msgEl.textContent = 'LIVE TUNER • AUTO-SAVED'; }, 2600);
        };

        document.getElementById('btnTuneSave')?.addEventListener('click', (e) => {
          e.preventDefault();
          saveTuneState();
          showMsg('✅ REGISTERED & SAVED!');
        });

        document.getElementById('btnTuneReset')?.addEventListener('click', (e) => {
          e.preventDefault();
          tuneState = { ...TUNE_DEFAULTS };
          saveTuneState();
          applyTuneVars(true);
          showMsg('↺ RESET TO DEFAULTS');
        });

        document.getElementById('btnTuneCopy')?.addEventListener('click', async (e) => {
          e.preventDefault();
          const summary = JSON.stringify(tuneState);
          let ok = false;
          try {
            if (navigator.clipboard && window.isSecureContext) {
              await navigator.clipboard.writeText(summary);
              ok = true;
            }
          } catch (_) {}
          if (!ok) {
            const ta = document.createElement('textarea');
            ta.value = summary;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.focus();
            ta.select();
            try { ok = document.execCommand('copy'); } catch (_) {}
            document.body.removeChild(ta);
          }
          showMsg(ok ? '📋 COPIED! PASTE IN CHAT' : summary);
        });

        document.getElementById('btnTuneClose')?.addEventListener('click', (e) => {
          e.preventDefault();
          document.body.classList.remove('tune-3d-open');
        });

        document.getElementById('btnToggleTune3D')?.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          document.body.classList.toggle('tune-3d-open');
        });
      }

      function getCoinActionRow() {
        return document.getElementById('bottomActionRow')
          || document.getElementById('btnStartGame')?.parentElement
          || document.getElementById('btnInsertCoin')?.parentElement
          || null;
      }

      function syncCoinPadDock() {
        const coinRow = getCoinActionRow();
        const pad = document.getElementById('cabApronCoinPad');
        if (!coinRow || !pad) return;
        const inCabinet = document.body.classList.contains('view-3d-cabinet')
          && !document.body.classList.contains('edit-workbench-open');

        if (inCabinet) {
          if (!coinOrigParent && coinRow.parentElement !== pad) {
            coinOrigParent = coinRow.parentElement;
            coinOrigNext = coinRow.nextSibling;
          }
          if (coinRow.parentElement !== pad) {
            pad.appendChild(coinRow);
          }
        } else if (coinOrigParent && coinRow.parentElement !== coinOrigParent) {
          if (coinOrigNext && coinOrigNext.parentElement === coinOrigParent) {
            coinOrigParent.insertBefore(coinRow, coinOrigNext);
          } else {
            coinOrigParent.appendChild(coinRow);
          }
        }
      }

      function syncFlipperPresence() {
        const flipBar = document.getElementById('flipperBar');
        const hasFlippers = Boolean(flipBar && !flipBar.classList.contains('hidden'));
        document.body.classList.toggle('has-flippers-cab', hasFlippers);

        const pinPanel = document.getElementById('pinballPanel');
        const isPinballMode = Boolean(pinPanel && !pinPanel.classList.contains('hidden'));
        document.body.classList.toggle('mode-pinball', isPinballMode);
      }

      function triggerLayoutResize() {
        requestAnimationFrame(() => window.dispatchEvent(new Event('resize')));
        setTimeout(() => window.dispatchEvent(new Event('resize')), 120);
      }

      function applyMode(modeId) {
        const idx = MODES.findIndex(m => m.id === modeId);
        const active = MODES[idx >= 0 ? idx : 0];
        document.body.classList.remove('view-3d-tilt', 'view-3d-deep', 'view-3d-cabinet');
        if (active.cls) document.body.classList.add(active.cls);

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.textContent = active.label;
          btn.classList.toggle('from-fuchsia-200', active.id === 'cabinet');
          btn.classList.toggle('to-purple-400', active.id === 'cabinet');
          btn.classList.toggle('from-cyan-200', active.id === 'tilt');
          btn.classList.toggle('to-cyan-400', active.id === 'tilt');
          btn.classList.toggle('from-amber-100', active.id === 'off');
          btn.classList.toggle('to-amber-300', active.id === 'off');
        }

        syncFlipperPresence();
        syncCoinPadDock();
        triggerLayoutResize();
        try { localStorage.setItem(STORAGE_KEY, active.id); } catch (_) {}
        return active.id;
      }

      function bindSideFlipperButton(sideBtnId, realBtnId, keyCodes) {
        const sideBtn = document.getElementById(sideBtnId);
        const realBtn = document.getElementById(realBtnId);
        if (!sideBtn || !realBtn) return;

        const forwardEvent = (type) => {
          realBtn.dispatchEvent(new PointerEvent(type, {
            bubbles: true,
            cancelable: true,
            pointerId: 1,
            pointerType: 'mouse',
            buttons: type === 'pointerdown' ? 1 : 0
          }));
        };

        const press = (e) => {
          e.preventDefault();
          e.stopPropagation();
          sideBtn.classList.add('pressed');
          forwardEvent('pointerdown');
        };
        const release = (e) => {
          if (e) e.stopPropagation();
          if (!sideBtn.classList.contains('pressed')) return;
          sideBtn.classList.remove('pressed');
          forwardEvent('pointerup');
        };

        sideBtn.addEventListener('pointerdown', press);
        sideBtn.addEventListener('pointerup', release);
        sideBtn.addEventListener('pointerleave', release);
        sideBtn.addEventListener('pointercancel', release);
        sideBtn.addEventListener('contextmenu', (e) => e.preventDefault());
        window.addEventListener('pointerup', release);
        window.addEventListener('blur', release);

        // Mirror physical keyboard flipper holds onto the 3D wooden-side buttons
        window.addEventListener('keydown', (e) => {
          if (keyCodes.includes(e.code)) sideBtn.classList.add('pressed');
        }, true);
        window.addEventListener('keyup', (e) => {
          if (keyCodes.includes(e.code) || e.key === 'Shift') sideBtn.classList.remove('pressed');
        }, true);
      }

      function initView3D() {
        initLiveTunerUI();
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

        const fsBtn = document.getElementById('btnToggleFullscreen');
        if (fsBtn) {
          fsBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();
            try {
              if (!document.fullscreenElement) {
                await document.documentElement.requestFullscreen();
              } else {
                await document.exitFullscreen();
              }
            } catch (_) {}
          });
          document.addEventListener('fullscreenchange', () => {
            fsBtn.textContent = document.fullscreenElement ? '🗗' : '⛶';
            triggerLayoutResize();
          });
        }

        bindSideFlipperButton('cabSideFlipLeft', 'btnFlipLeft', ['KeyZ', 'ShiftLeft']);
        bindSideFlipperButton('cabSideFlipRight', 'btnFlipRight', ['Slash', 'ShiftRight']);

        // Watch body class (Edit Mode toggle) & #flipperBar class (Bingo vs Pinball switch)
        const bodyObs = new MutationObserver(() => {
          syncCoinPadDock();
          syncFlipperPresence();
        });
        bodyObs.observe(document.body, { attributes: true, attributeFilter: ['class'] });

        const flipBar = document.getElementById('flipperBar');
        if (flipBar) {
          const flipObs = new MutationObserver(syncFlipperPresence);
          flipObs.observe(flipBar, { attributes: true, attributeFilter: ['class'] });
        }
        const pinPanel = document.getElementById('pinballPanel');
        if (pinPanel) {
          const pinObs = new MutationObserver(syncFlipperPresence);
          pinObs.observe(pinPanel, { attributes: true, attributeFilter: ['class'] });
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


CAB3D_TUNER_PANEL_HTML = r'''
  <!-- v3.9.33 Live 3D Cabinet Tuner Panel (Tilt, Slide Y, Wood Width, Stretch X & Register) -->
  <div id="cab3dTuner" aria-label="Live 3D Cabinet Tuner">
    <div class="flex items-center justify-between border-b border-amber-400/40 pb-1">
      <span class="text-xs font-bold tracking-wider text-amber-300">🎛️ 3D CABINET TUNER</span>
      <button type="button" id="btnTuneClose" class="px-1.5 py-0.5 rounded bg-stone-800 hover:bg-stone-700 text-amber-200 text-[10px] font-bold">✕</button>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>TILT ANGLE</span><span id="tuneTiltVal" class="text-cyan-300 font-mono">38°</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="tilt" data-dir="-1">◀</button>
        <input type="range" id="tuneTilt" min="0" max="55" step="1" value="38" />
        <button type="button" class="tuner-step" data-tunestep="tilt" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>SLIDE TABLE UP / DOWN</span><span id="tuneTyVal" class="text-cyan-300 font-mono">0px</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="ty" data-dir="-1">◀</button>
        <input type="range" id="tuneTy" min="-120" max="160" step="2" value="0" />
        <button type="button" class="tuner-step" data-tunestep="ty" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>WOOD BORDER WIDTH</span><span id="tunePfWVal" class="text-cyan-300 font-mono">27.0vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="pfW" data-dir="-1">◀</button>
        <input type="range" id="tunePfW" min="16" max="65" step="0.5" value="27" />
        <button type="button" class="tuner-step" data-tunestep="pfW" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>EXPAND FIELD (LEFT/RIGHT)</span><span id="tuneSxVal" class="text-cyan-300 font-mono">1.38x</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="sx" data-dir="-1">◀</button>
        <input type="range" id="tuneSx" min="0.8" max="1.85" step="0.02" value="1.38" />
        <button type="button" class="tuner-step" data-tunestep="sx" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>TABLE HEIGHT</span><span id="tunePfHVal" class="text-cyan-300 font-mono">45.0vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="pfH" data-dir="-1">◀</button>
        <input type="range" id="tunePfH" min="30" max="75" step="0.5" value="45" />
        <button type="button" class="tuner-step" data-tunestep="pfH" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>3D BOTTOM FLARE</span><span id="tunePerspVal" class="text-cyan-300 font-mono">66vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="persp" data-dir="-1">◀</button>
        <input type="range" id="tunePersp" min="35" max="130" step="2" value="66" />
        <button type="button" class="tuner-step" data-tunestep="persp" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>BACKGLASS WIDTH</span><span id="tuneTopWVal" class="text-cyan-300 font-mono">39.0vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="topW" data-dir="-1">◀</button>
        <input type="range" id="tuneTopW" min="25" max="75" step="0.5" value="39" />
        <button type="button" class="tuner-step" data-tunestep="topW" data-dir="1">▶</button>
      </div>
    </div>

    <div class="grid grid-cols-3 gap-1 pt-1 border-t border-amber-400/30">
      <button type="button" id="btnTuneSave" class="py-1 rounded text-[10px] font-bold bg-amber-400 text-stone-950 hover:brightness-110">💾 REGISTER</button>
      <button type="button" id="btnTuneCopy" class="py-1 rounded text-[10px] font-bold bg-cyan-400 text-stone-950 hover:brightness-110">📋 COPY</button>
      <button type="button" id="btnTuneReset" class="py-1 rounded text-[10px] font-bold bg-stone-800 text-amber-200 border border-stone-600 hover:bg-stone-700">↺ RESET</button>
    </div>
    <div id="cab3dTuneMsg" class="text-center text-[9.5px] tracking-wider text-emerald-300">LIVE TUNER • AUTO-SAVED</div>
  </div>
'''


def patch_index_html() -> None:
    """Bump to v3.9.36, add 🎛️ TUNE button, floating #cab3dTuner panel, 3D side flippers & Coin pad."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.36", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.36", html)

    # 1. Ensure #btnToggle3DView exists
    if 'id="btnToggle3DView"' not in html:
        btn_3d = (
            '\n        <button type="button" id="btnToggle3DView" title="Toggle 3D View (OFF / TILT 11° / FULL-SCREEN 3D CABINET)"\n'
            '          class="absolute top-2 left-2 z-20 px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 '
            'text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 '
            'shadow-md hover:brightness-105 active:translate-y-px">\n'
            '          📐 3D: OFF\n'
            '        </button>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + btn_3d, 1)
            print("  [OK] Added #btnToggle3DView button to index.html")
        else:
            print("  [ERROR] Could not locate #playfieldCanvas in index.html", file=sys.stderr)
            sys.exit(1)

    # 2. Ensure compact ⛶ Fullscreen button exists right beside #btnToggle3DView
    if 'id="btnToggleFullscreen"' not in html:
        fs_btn = (
            '\n        <button type="button" id="btnToggleFullscreen" title="Toggle Browser Fullscreen"\n'
            '          class="absolute top-2 left-[106px] z-20 px-1.5 py-1 rounded-md bg-stone-900/85 '
            'text-amber-200 font-bold text-[10px] sm:text-[11px] border border-amber-400/50 '
            'shadow-md hover:brightness-125 active:translate-y-px">\n'
            '          ⛶\n'
            '        </button>'
        )
        idx_3d = html.find('id="btnToggle3DView"')
        end_3d = html.find("</button>", idx_3d)
        if end_3d != -1:
            insert_at = end_3d + len("</button>")
            html = html[:insert_at] + fs_btn + html[insert_at:]
            print("  [OK] Added ⛶ Fullscreen button right beside 📐 3D in index.html")

    # 2b. Ensure compact 🎛️ TUNE button exists right beside ⛶ Fullscreen (visible only in Cabinet mode)
    if 'id="btnToggleTune3D"' not in html:
        tune_btn = (
            '\n        <button type="button" id="btnToggleTune3D" title="Open Live 3D Cabinet Tuner (Tilt, Slide, Width & Register)"\n'
            '          class="absolute top-2 left-[134px] z-20 px-1.5 py-1 rounded-md bg-amber-400/95 '
            'text-stone-950 font-oswald font-bold text-[10px] sm:text-[11px] border border-amber-100 '
            'shadow-md hover:brightness-110 active:translate-y-px">\n'
            '          🎛️ TUNE\n'
            '        </button>'
        )
        idx_fs = html.find('id="btnToggleFullscreen"')
        end_fs = html.find("</button>", idx_fs) if idx_fs != -1 else -1
        if end_fs != -1:
            insert_at = end_fs + len("</button>")
            html = html[:insert_at] + tune_btn + html[insert_at:]
            print("  [OK] Added 🎛️ TUNE button right beside ⛶ Fullscreen in index.html")

    # 3. Ensure 3D wooden-side red arcade flipper buttons exist inside #playfieldWrapper
    if 'id="cabSideFlipLeft"' not in html:
        side_btns = (
            '\n        <button type="button" id="cabSideFlipLeft" class="cab-side-flip-btn" title="Left Flipper (Z / Left Shift)" aria-label="Left Flipper"></button>'
            '\n        <button type="button" id="cabSideFlipRight" class="cab-side-flip-btn" title="Right Flipper (/ / Right Shift)" aria-label="Right Flipper"></button>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + side_btns, 1)
            print("  [OK] Added 3D wooden-side flipper buttons (#cabSideFlipLeft / #cabSideFlipRight) in index.html")

    # 4. Ensure translucent floating apron Coin/Bet pad (#cabApronCoinPad) exists in <body>
    if 'id="cabApronCoinPad"' not in html:
        pad_html = '\n  <div id="cabApronCoinPad" aria-label="Cabinet Coin & Bet Pad"></div>\n'
        if "</body>" in html:
            html = html.replace("</body>", pad_html + "</body>", 1)
            print("  [OK] Added #cabApronCoinPad translucent front apron Coin/Bet pad to index.html")

    # 4b. Inject/refresh floating #cab3dTuner panel before </body>
    html = re.sub(
        r'\s*<!-- v3\.9\.33 Live 3D Cabinet Tuner Panel[^>]*-->\s*<div id="cab3dTuner"[\s\S]*?<div id="cab3dTuneMsg"[\s\S]*?</div>\s*</div>\s*',
        "\n",
        html,
    )
    if "</body>" in html:
        html = html.replace("</body>", CAB3D_TUNER_PANEL_HTML.rstrip() + "\n</body>", 1)
        print("  [OK] Added #cab3dTuner floating live tuner panel to index.html")

    # 5. Inject/refresh #view3dToggleScript cleanly before </body>
    html = re.sub(
        r'\s*(?:<!--[^>]*view3dToggleScript[^>]*-->\s*)?(?:<!--[^>]*3D[^>]*Script[^>]*-->\s*)?(?:<!--[^>]*Tilted Table View Toggle[^>]*-->\s*)?<script id="view3dToggleScript">[\s\S]*?</script>\s*',
        "\n",
        html,
    )
    if "</body>" in html:
        html = html.replace("</body>", VIEW_3D_SCRIPT_HTML.rstrip() + "\n</body>", 1)
        print("  [OK] Refreshed #view3dToggleScript in index.html")
    else:
        print("  [ERROR] Could not locate </body> in index.html", file=sys.stderr)
        sys.exit(1)

    write_text("index.html", html)


def patch_renderer_js() -> None:
    """Use untransformed 3D dimensions + crisp supersampled DPR + 3D item drop shadows in renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "const __in3dView = (document.body.classList.contains('view-3d-cabinet')" not in code:
        # Match `const rect = <parentOrCanvas>.getBoundingClientRect();` inside resize()
        resize_idx = code.find("function resize()")
        if resize_idx != -1:
            tail = code[resize_idx:]
            rect_re = re.compile(r"const rect = ([A-Za-z0-9_.]+)\.getBoundingClientRect\(\);")
            m = rect_re.search(tail)
            if m:
                target_expr = m.group(1)
                replacement = (
                    "const __in3dView = (document.body.classList.contains('view-3d-cabinet') "
                    "|| document.body.classList.contains('view-3d-tilt')) "
                    "&& !document.body.classList.contains('edit-workbench-open');\n"
                    f"    const __el = {target_expr};\n"
                    "    const rect = (__in3dView && __el && __el.clientWidth > 50 && __el.clientHeight > 50)\n"
                    "      ? { width: __el.clientWidth, height: __el.clientHeight }\n"
                    "      : __el.getBoundingClientRect();"
                )
                tail = tail[:m.start()] + replacement + tail[m.end():]
                code = code[:resize_idx] + tail
                print("  [OK] Fixed renderer.js resize() to use untransformed clientWidth/clientHeight in 3D view")
            else:
                print("  [WARN] Could not locate getBoundingClientRect() inside resize() in renderer.js", file=sys.stderr)
        else:
            print("  [WARN] Could not locate function resize() in renderer.js", file=sys.stderr)
    else:
        print("  [OK] renderer.js resize() already uses untransformed 3D dimensions")

    # 2. Supersample canvas DPR in 3D Cabinet mode so flared 3D playfield stays razor-sharp (zero blur!)
    if "__cabSharpDpr" not in code:
        old_dpr = "const dpr = Math.min(window.devicePixelRatio || 1, isTouchDev ? 1.5 : 2);"
        new_dpr = (
            "const __inCab3d = document.body.classList.contains('view-3d-cabinet') && !document.body.classList.contains('edit-workbench-open');\n"
            "    const __cabSharpDpr = __inCab3d ? Math.min(Math.max(window.devicePixelRatio || 1, 1.5) * 1.85, 3.25) : Math.min(window.devicePixelRatio || 1, isTouchDev ? 1.5 : 2);\n"
            "    const dpr = __cabSharpDpr;"
        )
        if old_dpr in code:
            code = code.replace(old_dpr, new_dpr, 1)
            print("  [OK] Enabled crisp 3D Cabinet canvas supersampling (eliminates 3D blur) in renderer.js")
        else:
            print("  [WARN] Could not locate dpr line in renderer.js", file=sys.stderr)
    else:
        print("  [OK] 3D Cabinet canvas supersampling already enabled in renderer.js")

    # 3. Add crisp directional 3D drop shadows under Posts/Pins & Pop Bumpers for real tabletop depth
    if "// v3.9.36 3D item drop shadow" not in code:
        pb_loop = "    for (const pb of physics.popBumpers) {"
        if pb_loop in code:
            code = code.replace(
                pb_loop,
                pb_loop + "\n"
                "      // v3.9.36 3D item drop shadow under Pop Bumper\n"
                "      ctx.save();\n"
                "      ctx.fillStyle = 'rgba(0, 0, 0, 0.42)';\n"
                "      ctx.beginPath();\n"
                "      ctx.arc(pb.x + 3.5, pb.y + 5.5, pb.r + 1.5, 0, Math.PI * 2);\n"
                "      ctx.fill();\n"
                "      ctx.restore();",
                1,
            )
            print("  [OK] Added 3D directional drop shadows under Pop Bumpers in renderer.js")

        post_loop = "    for (const p of physics.posts) {"
        if post_loop in code:
            code = code.replace(
                post_loop,
                post_loop + "\n"
                "      // v3.9.36 3D item drop shadow under Post/Pin\n"
                "      ctx.save();\n"
                "      ctx.fillStyle = 'rgba(0, 0, 0, 0.36)';\n"
                "      ctx.beginPath();\n"
                "      ctx.arc(p.x + 2.4, p.y + 3.6, (p.r || 6) + 0.8, 0, Math.PI * 2);\n"
                "      ctx.fill();\n"
                "      ctx.restore();",
                1,
            )
            print("  [OK] Added 3D directional drop shadows under Posts/Pins in renderer.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.36 — Walnut-Embedded Controls, Sharp 3D Canvas, Item Shadows & Minimal Glass...")
    patch_cabinet_css()
    patch_renderer_js()
    patch_index_html()

    print("\n✅ Updated to v3.9.36! Now run:")
    print('  ./Deploy.sh push "v3.9.36: Walnut-embedded controls, sharp 3D canvas, item shadows & minimal glass"')


if __name__ == "__main__":
    main()
