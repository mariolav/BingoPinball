#!/usr/bin/env python3
"""
v3.9.51 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Guarantees 3D View switching is always accessible: locks #cab3dTopControls
     visible above the playfield in 2D (z-index: 45) AND adds a 📐 3D VIEW
     toggle button directly inside ☰ MENU.
  2. Eliminates excess side wood: locks the playfield to its exact 468/780
     (0.60) native aspect ratio so only a thin ~1-inch (scaled) wood rail
     shows on each side of the working table.
  3. Compacts the lower apron and seats a roomy 54px brushed-metal lockdown
     bar edge-to-edge across the wood frame with embedded metal controls
     (←L ↑UP R→, 1st-3rd ▲▼ / A B C D, and dark round Plunger), while keeping
     gameplay controls cleanly hidden in 🛠️ EDIT Mode.
  4. Bumps version badge and cache-busters in www/index.html to v3.9.51.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3925.py
  python3 patch_v3925.py && ./Deploy.sh push "v3.9.51: 1-in wood rails, edge-to-edge metal bar, smaller apron & 3D menu toggle"
"""

import re
import shutil
import subprocess
import sys
import zlib
from pathlib import Path

REPO_DIR = Path("/Volume1/MNPpc/BingoPinball")
WWW_DIR = REPO_DIR / "www"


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
# 1. CSS: GENTLE 11° TILT + FULL-WIDTH 3D CABINET + METAL BEZEL + COIN DOOR
# =============================================================================
CABINET_3D_CSS = r'''
/* === v3.9.51 1-in Wood Rails, Edge-to-Edge Metal Bar, Smaller Apron & Always-Visible 3D Switch === */

/* Remove separate EXTRA BALL button everywhere (Extra Balls are now awarded by feeding credits!) */
#btnExtraBall {
  display: none !important;
}
#bottomActionRow {
  grid-template-columns: repeat(3, minmax(0, 1fr)) !important;
}

/* Always keep top-left 3D & Fullscreen controls visible above the canvas in 2D / Tilt */
#cab3dTopControls {
  position: absolute !important;
  top: 8px !important;
  left: 8px !important;
  z-index: 45 !important;
  display: flex !important;
  align-items: center !important;
  gap: 4px !important;
}

/* Bright incandescent flicker on 1ST / 2ND / 3RD EXTRA BALL lamps when feeding credits */
#bingoExtraStrip .bet-flash,
#lampExtra1.bet-flash,
#lampExtra2.bet-flash,
#lampExtra3.bet-flash {
  background: linear-gradient(180deg, #fff6b8 0%, #fbbf24 55%, #d97706 100%) !important;
  color: #1c1005 !important;
  border-color: #ffffff !important;
  box-shadow: 0 0 12px rgba(251, 191, 36, 0.95), inset 0 1px 0 rgba(255, 255, 255, 0.7) !important;
}

/* Ghosted menu button state (used for 🔧 TEST in 3D & 🎛️ 3D TUNER in 2D) */
.cab-ghosted-btn,
#cabMenuDropdown button.cab-ghosted-btn {
  opacity: 0.34 !important;
  filter: grayscale(0.85) !important;
  pointer-events: none !important;
  cursor: not-allowed !important;
}

/* === 2D Mode: Exact 468/780 Ratio (Thin 1-in Wood Rails Only) + Smaller Apron + Edge-to-Edge Metal Bar === */
body:not(.view-3d-cabinet):not(.edit-workbench-open) section:has(#playfieldWrapper) {
  --pf2d-h: calc(100dvh - 58px);
  --pf2d-w: min(100%, calc(var(--pf2d-h) * 0.60));
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  padding-top: 2px !important;
  padding-bottom: 2px !important;
}
body:not(.view-3d-cabinet):not(.edit-workbench-open) #playfieldWrapper {
  width: var(--pf2d-w) !important;
  max-width: 100% !important;
  height: var(--pf2d-h) !important;
  flex: 0 0 auto !important;
  margin: 0 auto !important;
  border-radius: 12px 12px 0 0 !important;
  overflow: hidden !important;
}
body:not(.view-3d-cabinet):not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnPlunger),
body:not(.view-3d-cabinet):not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnLaunch) {
  width: var(--pf2d-w) !important;
  max-width: 100% !important;
  margin: -16px auto 0 auto !important;
  position: relative !important;
  z-index: 30 !important;
}

/* === Roomy Edge-to-Edge Brushed-Metal Front Lockdown Bar in BOTH 2D & 3D Modes === */
section:has(#playfieldWrapper) > div:has(#btnPlunger),
section:has(#playfieldWrapper) > div:has(#btnLaunch) {
  border-radius: 5px 5px 10px 10px !important;
  padding: 7px 12px !important;
  min-height: 54px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 8px !important;
  background:
    linear-gradient(180deg, #f5f8fb 0%, #d4dce4 12%, #a2aeb9 46%, #c6d0d9 78%, #6d7883 100%) !important;
  border: 2px solid #3c4650 !important;
  border-top: 2px solid #f8fafc !important;
  box-shadow:
    inset 0 2px 0 rgba(255, 255, 255, 0.85),
    inset 0 -3px 4px rgba(0, 0, 0, 0.48),
    0 -3px 10px rgba(0, 0, 0, 0.55),
    0 5px 14px rgba(0, 0, 0, 0.65) !important;
}

/* Machined Brushed-Metal Embedded Buttons (Nudge ←L ↑UP R→, 1st/2nd/3rd ▲▼, A B C D) */
section:has(#playfieldWrapper) > div:has(#btnPlunger) button:not(#btnPlunger):not(#btnLaunch),
section:has(#playfieldWrapper) > div:has(#btnLaunch) button:not(#btnPlunger):not(#btnLaunch) {
  border-radius: 4px !important;
  background: linear-gradient(180deg, #f1f5f9 0%, #cbd5e1 46%, #94a3b8 88%, #64748b 100%) !important;
  color: #111827 !important;
  font-weight: 900 !important;
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.75) !important;
  border: 1.5px solid #334155 !important;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.85),
    inset 0 -1px 2px rgba(15, 23, 42, 0.35),
    0 2px 0 #1e293b,
    0 3px 4px rgba(0, 0, 0, 0.48) !important;
}
section:has(#playfieldWrapper) > div:has(#btnPlunger) button:not(#btnPlunger):not(#btnLaunch):active,
section:has(#playfieldWrapper) > div:has(#btnLaunch) button:not(#btnPlunger):not(#btnLaunch):active {
  transform: translateY(1px) !important;
  box-shadow: inset 0 2px 4px rgba(15, 23, 42, 0.55) !important;
}

/* Recessed Metal Socket Housing around 1st/2nd/3rd Line & A B C D Buttons */
#magicLinesControls,
#magicSquaresControls {
  background: linear-gradient(180deg, #475569 0%, #1e293b 100%) !important;
  border: 1.5px solid #cbd5e1 !important;
  border-radius: 6px !important;
  padding: 2px 5px !important;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.7), 0 1px 0 rgba(255, 255, 255, 0.5) !important;
}

/* Dark Stationary Round Plunger Knob seated inside a Chrome Plunger Cover (BOTH 2D & 3D!) */
#btnPlunger,
#btnLaunch {
  flex: 0 0 auto !important;
  width: 38px !important;
  height: 38px !important;
  min-width: 38px !important;
  max-width: 38px !important;
  padding: 0 !important;
  border-radius: 9999px !important;
  font-size: 0 !important;
  color: transparent !important;
  background: radial-gradient(circle at 36% 32%, #525964 0%, #262a30 48%, #101216 86%, #050608 100%) !important;
  border: 4px solid #dce4ec !important;
  box-shadow:
    0 0 0 2px #334155,
    inset 0 2px 4px rgba(255, 255, 255, 0.28),
    inset 0 -3px 6px rgba(0, 0, 0, 0.88),
    0 3px 8px rgba(0, 0, 0, 0.82) !important;
  position: relative !important;
  cursor: pointer !important;
}
#btnPlunger::after,
#btnLaunch::after {
  content: "";
  position: absolute;
  inset: 6px;
  border-radius: 9999px;
  background: radial-gradient(circle at 40% 35%, #3a404a 0%, #15181d 70%, #090b0e 100%);
  border: 1.5px solid rgba(255, 255, 255, 0.16);
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.8);
}
#btnPlunger:active,
#btnLaunch:active {
  transform: scale(0.92) !important;
  border-color: #fbbf24 !important;
  box-shadow:
    0 0 0 2px #78350f,
    inset 0 3px 6px rgba(0, 0, 0, 0.9),
    0 0 12px rgba(251, 191, 36, 0.72) !important;
}

/* Compact, lower-profile Backglass in BOTH 2D (leaves space below for Machine Info Plaque) & 3D */
#backglassPanel {
  height: auto !important;
  align-self: flex-start !important;
}
#backglassPanel .marquee-header {
  padding: 2px 6px !important;
  margin-bottom: 2px !important;
  min-height: 26px !important;
}
/* Squeeze top marquee: hide machine name & subtitle inside header (moved to plaque under Glass!) */
#backglassPanel #tableTitle,
#backglassPanel #tableSubtitle,
#backglassPanel .marquee-header h1,
#backglassPanel .marquee-header h2,
#backglassPanel .marquee-header p {
  display: none !important;
}

/* Compact Machine Info Plaque sitting directly under the Backglass in 2D mode */
#machineInfoPlaque {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  width: 100%;
  margin-top: 6px;
  padding: 6px 12px;
  border-radius: 10px;
  background: linear-gradient(180deg, rgba(28, 20, 38, 0.92) 0%, rgba(14, 10, 22, 0.96) 100%);
  border: 1.5px solid rgba(251, 191, 36, 0.45);
  box-shadow: inset 0 1px 0 rgba(255, 240, 190, 0.16), 0 4px 12px rgba(0, 0, 0, 0.55);
  color: #fde68a;
}
body.view-3d-cabinet #machineInfoPlaque,
body.edit-workbench-open #machineInfoPlaque {
  display: none !important;
}

/* Move credit counter to the left corner & scale cleanly (keeps digits centered inside reels!) */
#backglassPanel div:has(> .credit-wheel) {
  transform: scale(0.68) !important;
  transform-origin: left center !important;
  margin-top: -4px !important;
  margin-bottom: -4px !important;
}
#backglassPanel div:has(> div > .credit-wheel) {
  justify-content: flex-start !important;
  align-items: center !important;
}

/* Minimal Non-Bingo (Pinball) Glass: keep Score Reels + Ball/High + Credits, hide extra light clutter */
body.mode-pinball #pinballGlassPanel > div:nth-child(n+2) {
  display: none !important;
}
body.mode-pinball #pinballGlassPanel {
  gap: 2px !important;
  padding-bottom: 2px !important;
}
body.mode-pinball #backglassPanel .mt-1\.5:has(#gamesDisplay),
body.mode-pinball #backglassPanel div:has(> #gamesDisplay) {
  display: none !important;
}

/* Playfield 3D container */
section:has(#playfieldWrapper),
div:has(> #playfieldWrapper) {
  perspective: 1150px;
  perspective-origin: 50% 42%;
}

#playfieldWrapper {
  position: relative;
  transform-origin: 50% 56%;
  transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.32s ease;
  will-change: transform;
}

/* Mode 1: Gentle Lower-Degree 3D Tilt (11 degrees — comfortable side-by-side play) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper {
  transform: rotateX(11deg) scale(0.965);
  border-radius: 14px;
  box-shadow:
    0 8px 0 #3f210f,
    0 12px 0 #241107,
    0 22px 32px rgba(0, 0, 0, 0.72);
}

/* Mode 2: FULL-SCREEN 3D ARCADE CABINET (Controlled by Live 🎛️ TUNE 3D Variables) */
body.view-3d-cabinet:not(.edit-workbench-open) {
  --cab-pf-h: 46.5dvh;
  --cab-pf-w: 28.0dvh;
  --cab-top-w: 43.0dvh;
  --cab-glass-h: 51dvh;
  --cab-persp: 128dvh;
  --cab-tilt: 48deg;
  --cab-sx: 1.48;
  --cab-ty: 0px;
  --cab-bot-w: min(760px, 96vw);
  background: radial-gradient(ellipse at 50% 24%, #1f162b 0%, #0a070f 68%, #030205 100%) !important;
  overflow: hidden !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) main,
body.view-3d-cabinet:not(.edit-workbench-open) .cabinet-grid-host,
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #backglassPanel) {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  gap: 0 !important;
  padding: 2px 6px 86px 6px !important;
  height: 100dvh !important;
  max-height: 100dvh !important;
  max-width: 100vw !important;
  width: 100vw !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  overflow: hidden !important;
}

/* Compact Upright Backglass Headbox standing behind top arch (live-tunable via SHOW MORE GLASS slider!) */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel {
  flex: 0 0 auto !important;
  align-self: center !important;
  width: var(--cab-top-w) !important;
  max-width: var(--cab-top-w) !important;
  height: auto !important;
  max-height: var(--cab-glass-h) !important;
  min-height: 0 !important;
  padding: 3px 6px !important;
  gap: 2px !important;
  overflow: hidden !important;
  border-radius: 10px 10px 2px 2px !important;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.85), inset 0 0 18px rgba(255, 210, 95, 0.16) !important;
  z-index: 25 !important;
}
body.view-3d-cabinet.mode-pinball:not(.edit-workbench-open) #backglassPanel {
  max-height: var(--cab-glass-h) !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .marquee-header {
  padding: 2px 6px !important;
  margin-bottom: 1px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #tableTitle {
  font-size: 0.94rem !important;
  line-height: 1.04 !important;
}

/* Wider 5x5 Bingo Grid in 3D Cabinet mode */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-card-sizer {
  max-width: clamp(172px, 27dvh, 232px) !important;
  width: 100% !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-cell {
  font-size: 0.84rem !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion {
  min-height: 22px !important;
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
  font-size: 7px !important;
  line-height: 1.0 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #bingoShowtimePanel {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #statusBar,
body.view-3d-cabinet:not(.edit-workbench-open) #statusText,
body.view-3d-cabinet:not(.edit-workbench-open) #statusDisplay,
body.view-3d-cabinet:not(.edit-workbench-open) #statusLine {
  height: 15px !important;
  min-height: 15px !important;
  max-height: 15px !important;
  line-height: 14px !important;
  font-size: 9px !important;
}

/* Playfield Cabinet Stage directly under the Backglass Headbox */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper),
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #playfieldWrapper) {
  flex: 1 1 auto !important;
  width: 100% !important;
  max-width: 100% !important;
  min-height: 0 !important;
  padding: 0 !important;
  margin-top: -1px !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  overflow: visible !important;
  perspective: none !important;
  z-index: 20 !important;
}

/* 3D Sloped Playfield Deck with Live-Tunable Dimensions, Tilt, Slide & Stretch (perspective on self so fixed bezel never traps!) */
body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper {
  flex: 0 0 auto !important;
  width: var(--cab-pf-w) !important;
  max-width: 96vw !important;
  height: var(--cab-pf-h) !important;
  min-height: 0 !important;
  transform-origin: 50% 0% !important;
  transform-style: preserve-3d !important;
  transform: perspective(var(--cab-persp)) translateY(var(--cab-ty)) rotateX(var(--cab-tilt)) scaleX(var(--cab-sx)) !important;
  border-radius: 3px 3px 16px 16px !important;
  border-left: 3px solid #3c1f0e !important;
  border-right: 3px solid #3c1f0e !important;
  border-top: 2px solid #261207 !important;
  box-shadow:
    0 12px 0 #4f2b14,
    0 18px 0 #261207,
    0 34px 52px rgba(0, 0, 0, 0.92) !important;
  overflow: visible !important;
}

/* Hide the red overlay flipper bar on top of the apron in 3D Cabinet mode */
body.view-3d-cabinet:not(.edit-workbench-open) #flipperBar {
  display: none !important;
}

/* Hide the empty #bottomActionRow inside Backglass once buttons dock to Metal Bezel & Coin Door */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bottomActionRow {
  display: none !important;
}

/* === Roomy Brushed-Metal Front Lockdown Bezel (3D Cabinet Fixed Edge-to-Edge Position) === */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnPlunger),
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnLaunch) {
  position: fixed !important;
  bottom: 38px !important;
  left: 50% !important;
  transform: translateX(-50%) !important;
  width: var(--cab-bot-w) !important;
  max-width: 98vw !important;
  min-height: 54px !important;
  margin: 0 !important;
  padding: 7px 16px !important;
  display: flex !important;
  align-items: center !important;
  justify-content: space-between !important;
  gap: 8px !important;
  border-radius: 8px 8px 0 0 !important;
  border-bottom: 2px solid #23292f !important;
  box-shadow:
    inset 0 2px 0 rgba(255, 255, 255, 0.8),
    inset 0 -2px 3px rgba(0, 0, 0, 0.45),
    0 -5px 18px rgba(0, 0, 0, 0.78) !important;
  z-index: 60 !important;
}

/* === Vintage Front Coin-Door Strip (Directly Beneath Metal Bezel) w/ Bet Button, Collect & Round Coin Button === */
#cabApronCoinPad {
  display: none;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad {
  display: flex !important;
  align-items: center;
  justify-content: center;
  gap: 10px;
  position: fixed;
  bottom: 2px;
  left: 50%;
  transform: translateX(-50%);
  width: var(--cab-bot-w);
  max-width: 98vw;
  min-height: 36px;
  padding: 3px 14px;
  border-radius: 0 0 10px 10px;
  /* Hammered Dark-Steel Vintage Coin Door Panel */
  background:
    radial-gradient(circle at 20% 50%, rgba(255, 255, 255, 0.04) 0%, transparent 50%),
    linear-gradient(180deg, #2b2f35 0%, #1a1d21 55%, #111316 100%);
  border: 2px solid #434d56;
  border-top: none;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.14),
    0 10px 24px rgba(0, 0, 0, 0.9);
  z-index: 58;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad button {
  padding: 4px 12px !important;
  font-size: 10px !important;
  line-height: 1.1 !important;
  border-radius: 5px !important;
  border: 1.5px solid #596570 !important;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.25), 0 2px 4px rgba(0, 0, 0, 0.65) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad #btnStartGame {
  min-width: 148px !important;
  font-weight: 900 !important;
  border-color: #fca5a5 !important;
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.4),
    0 0 10px rgba(239, 68, 68, 0.4),
    0 2px 5px rgba(0, 0, 0, 0.75) !important;
}

/* Round Vintage Red Plastic Feed Coin Button (+10 CREDITS) right next to a recessed Chrome Coin Slot! */
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad #btnInsertCoin {
  flex: 0 0 auto !important;
  position: relative !important;
  width: 30px !important;
  height: 30px !important;
  min-width: 30px !important;
  padding: 0 !important;
  margin-left: 24px !important;
  border-radius: 9999px !important;
  font-size: 7.5px !important;
  font-weight: 900 !important;
  line-height: 1 !important;
  letter-spacing: -0.02em !important;
  color: #fff8e6 !important;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.85) !important;
  background: radial-gradient(circle at 32% 28%, #ff7b6b 0%, #e02216 55%, #870c06 100%) !important;
  border: 2.5px solid #cfd8e0 !important;
  box-shadow:
    inset 0 2px 3px rgba(255, 255, 255, 0.55),
    0 2px 6px rgba(0, 0, 0, 0.85),
    0 0 8px rgba(255, 72, 54, 0.45) !important;
}
/* Chrome vertical Coin Slot sitting immediately to the left of the Round Red Plastic Coin Button */
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad #btnInsertCoin::before {
  content: "";
  position: absolute;
  left: -20px;
  top: 50%;
  transform: translateY(-50%);
  width: 13px;
  height: 24px;
  border-radius: 3px;
  background: linear-gradient(90deg, #9aa6b2 0%, #e8eef3 30%, #111316 42%, #111316 58%, #e8eef3 70%, #7d8894 100%);
  border: 1.5px solid #4b5563;
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.85), 0 1px 3px rgba(0, 0, 0, 0.7);
  pointer-events: none;
}

/* === 3D Wooden-Side Cabinet Flipper Buttons (Shown ONLY on Flipper Tables in 3D Cabinet Mode!) === */
.cab-side-flip-btn {
  display: none;
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) .cab-side-flip-btn {
  display: flex !important;
  align-items: center;
  justify-content: center;
  position: absolute;
  bottom: 13%;
  width: 18px;
  height: 50px;
  padding: 0;
  cursor: pointer;
  z-index: 45;
  touch-action: none;
  user-select: none;
  border: 2px solid #f7d996;
  background: linear-gradient(180deg, #ff5f4d 0%, #d41c14 55%, #7c0b07 100%);
  box-shadow:
    inset 0 2px 3px rgba(255, 255, 255, 0.55),
    0 5px 10px rgba(0, 0, 0, 0.78);
  transition: transform 0.06s ease, filter 0.06s ease;
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) .cab-side-flip-btn::before {
  content: "";
  position: absolute;
  top: -7px;
  bottom: -7px;
  width: 9px;
  background: linear-gradient(180deg, #703e1d 0%, #44210c 60%, #241005 100%);
  border: 1.5px solid #241005;
  z-index: -1;
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) .cab-side-flip-btn::after {
  content: "";
  width: 4px;
  height: 24px;
  border-radius: 99px;
  background: rgba(255, 240, 210, 0.75);
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) #cabSideFlipLeft {
  left: -17px;
  border-radius: 10px 2px 2px 10px;
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) #cabSideFlipLeft::before {
  right: -3px;
  border-radius: 4px 0 0 4px;
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) #cabSideFlipRight {
  right: -17px;
  border-radius: 2px 10px 10px 2px;
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) #cabSideFlipRight::before {
  left: -3px;
  border-radius: 0 4px 4px 0;
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) #cabSideFlipLeft.pressed {
  transform: translateX(5px);
  filter: brightness(1.25);
}
body.view-3d-cabinet.has-flippers:not(.edit-workbench-open) #cabSideFlipRight.pressed {
  transform: translateX(-5px);
  filter: brightness(1.25);
}

/* === Live 3D Cabinet Tuner Floating Panel (Opened from ☰ MENU in 3D Cabinet Mode) === */
#cab3dTuner {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cab3dTopControls {
  position: fixed !important;
  top: 8px !important;
  left: 10px !important;
  z-index: 95 !important;
  transform: none !important;
}
body.view-3d-cabinet.tuner-open:not(.edit-workbench-open) #cab3dTuner {
  display: flex !important;
}
#cab3dTuner {
  position: fixed;
  top: 10px;
  right: 10px;
  width: 242px;
  max-height: calc(100dvh - 108px);
  overflow-y: auto;
  flex-direction: column;
  gap: 6px;
  padding: 10px;
  border-radius: 12px;
  background: rgba(12, 9, 18, 0.94);
  border: 1.5px solid rgba(251, 191, 36, 0.72);
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.88);
  backdrop-filter: blur(8px);
  z-index: 90;
  color: #fef3c7;
}
#cab3dTuner .tuner-row {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
#cab3dTuner .tuner-head {
  display: flex;
  justify-content: space-between;
  font-family: 'Oswald', sans-serif;
  font-size: 10px;
  letter-spacing: 0.04em;
}
#cab3dTuner .tuner-ctrl {
  display: flex;
  align-items: center;
  gap: 4px;
}
#cab3dTuner input[type="range"] {
  flex: 1 1 auto;
  accent-color: #fbbf24;
  height: 14px;
  cursor: pointer;
}
#cab3dTuner .tuner-step {
  width: 20px;
  height: 18px;
  border-radius: 4px;
  background: #292524;
  border: 1px solid rgba(251, 191, 36, 0.45);
  color: #fde68a;
  font-size: 10px;
  font-weight: 800;
  line-height: 1;
  cursor: pointer;
}
#cab3dTuner .tuner-step:hover {
  background: #44403c;
}

/* Subtle tempered-glass reflection sheen while in 3D view (pure CSS, zero CPU) */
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
    rgba(255, 255, 255, 0.09) 0%,
    rgba(255, 255, 255, 0.025) 22%,
    rgba(255, 255, 255, 0) 40%,
    rgba(255, 255, 255, 0.035) 62%,
    rgba(255, 255, 255, 0) 76%
  );
  box-shadow: inset 0 1px 0 rgba(255, 245, 215, 0.26);
}

body.view-3d-cabinet:not(.edit-workbench-open) #btnTableHistory {
  display: none !important;
}

/* Wider Backglass in Edit (2D) Mode so the full glass & ☰ MENU stay spacious & unclipped! */
@media (min-width: 1024px) {
  body.edit-workbench-open main,
  body.edit-workbench-open .cabinet-grid-host,
  body.edit-workbench-open div:has(> #backglassPanel) {
    max-width: 100vw !important;
    width: 100vw !important;
    grid-template-columns: minmax(290px, 27%) minmax(280px, 304px) 1fr !important;
  }
  body.edit-workbench-open #backglassPanel {
    width: 100% !important;
    max-width: none !important;
    overflow-y: auto !important;
    overflow-x: visible !important;
  }
  body.edit-workbench-open #tableEditorBar {
    grid-column: 2 / 3 !important;
    display: flex !important;
    visibility: visible !important;
  }
}

/* Always stay 100% flat 2D & hide gameplay/3D controls while inside 🛠️ EDIT Mode */
body.edit-workbench-open #playfieldWrapper {
  transform: none !important;
  box-shadow: none !important;
  width: 100% !important;
  height: 100% !important;
  max-width: none !important;
  border: none !important;
}
body.edit-workbench-open section:has(#playfieldWrapper) > div:has(#btnPlunger),
body.edit-workbench-open section:has(#playfieldWrapper) > div:has(#btnLaunch),
body.edit-workbench-open #cab3dTopControls,
body.edit-workbench-open #btnToggle3DView,
body.edit-workbench-open #btnFullscreenCab,
body.edit-workbench-open #btnCab3dTuner,
body.edit-workbench-open #cab3dTuner,
body.edit-workbench-open #cabApronCoinPad,
body.edit-workbench-open .cab-side-flip-btn {
  display: none !important;
}
'''


def patch_cabinet_css() -> None:
    """Install/refresh v3.9.51 3D Cabinet & 2D Metal Bezel CSS in www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    # Cleanly strip any prior v3.9.24..v3.9.51 3D view CSS block before appending
    for marker in [
        "/* === v3.9.51 1-in Wood Rails",
        "/* === v3.9.50 2D/3D Metal Bezel",
        "/* === v3.9.49 2D/3D Metal Bezel",
        "/* === v3.9.48 2D/3D Metal Bezel",
        "/* === v3.9.47 Minimal Backglass",
        "/* === v3.9.46 Minimal Backglass",
        "/* === v3.9.45 Minimal Backglass",
        "/* === v3.9.44 Minimal Backglass",
        "/* === v3.9.39 Minimal Backglass",
        "/* === v3.9.38 Minimal Backglass",
        "/* === v3.9.37 Minimal Backglass",
        "/* === v3.9.36 Minimal Backglass",
        "/* === v3.9.35 Walnut-Embedded",
        "/* === v3.9.34",
        "/* === v3.9.33",
        "/* === v3.9.32",
        "/* === v3.9.31",
        "/* === v3.9.30",
        "/* === v3.9.29",
        "/* === v3.9.28",
        "/* === v3.9.27",
        "/* === v3.9.26",
        "/* === v3.9.25",
        "/* === v3.9.24",
    ]:
        if marker in css:
            css = css[:css.index(marker)].rstrip()

    css = css.rstrip() + "\n\n" + CABINET_3D_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Updated v3.9.51 1-in Wood Rails, Edge-to-Edge Metal Bar & 3D Access CSS in cabinet.css")


# =============================================================================
# 2. HTML + SELF-CONTAINED 3D CABINET, LIVE TUNER, SIDE FLIPPERS & COIN PAD JS
# =============================================================================
VIEW_3D_SCRIPT_HTML = r'''
  <!-- v3.9.51 Persistent 3D Tilt / Full-Screen 3D Cabinet / Menu Tuner / Safe Edit Sync -->
  <script id="view3dToggleScript">
    (function () {
      const STORAGE_KEY = 'bingoPinball_view3d_v2';
      const TUNE_KEY = 'bingoPinball_cab3dTune_v4';
      const TUNE_DEFAULTS = {
        tilt: 48,
        ty: 0,
        pfW: 28.0,
        sx: 1.48,
        pfH: 46.5,
        persp: 128,
        topW: 43.0,
        glassH: 51
      };

      const MODES = [
        { id: 'off',     label: '📐 3D: OFF',     cls: null },
        { id: 'tilt',    label: '📐 3D: TILT',    cls: 'view-3d-tilt' },
        { id: 'cabinet', label: '🖥️ 3D: CABINET', cls: 'view-3d-cabinet' }
      ];

      const origSlots = new Map();
      let topCtrlOrigParent = null;
      let topCtrlOrigNext = null;
      let tuneState = { ...TUNE_DEFAULTS };
      let bodyObs = null;
      let isSyncing3D = false;
      let lastSyncKey = '';

      function loadTuneState() {
        try {
          const raw = localStorage.getItem(TUNE_KEY);
          if (raw) {
            const parsed = JSON.parse(raw);
            if (parsed && typeof parsed === 'object') {
              tuneState = { ...TUNE_DEFAULTS, ...parsed };
            }
          }
        } catch (_) {
          tuneState = { ...TUNE_DEFAULTS };
        }
      }

      function saveTuneState() {
        try {
          localStorage.setItem(TUNE_KEY, JSON.stringify(tuneState));
        } catch (_) {}
      }

      function triggerCanvasResize() {
        requestAnimationFrame(() => window.dispatchEvent(new Event('resize')));
        setTimeout(() => window.dispatchEvent(new Event('resize')), 140);
        setTimeout(() => window.dispatchEvent(new Event('resize')), 380);
      }

      function applyTuneVars(shouldResize = false) {
        const s = document.body.style;
        s.setProperty('--cab-tilt', `${tuneState.tilt}deg`);
        s.setProperty('--cab-ty', `${tuneState.ty}px`);
        s.setProperty('--cab-pf-w', `${tuneState.pfW}dvh`);
        s.setProperty('--cab-sx', String(tuneState.sx));
        s.setProperty('--cab-pf-h', `${tuneState.pfH}dvh`);
        s.setProperty('--cab-persp', `${tuneState.persp}dvh`);
        s.setProperty('--cab-top-w', `${tuneState.topW}dvh`);
        s.setProperty('--cab-glass-h', `${tuneState.glassH}dvh`);

        const setEl = (id, val, txt) => {
          const inp = document.getElementById(id);
          if (inp && inp.value !== String(val)) inp.value = String(val);
          const lbl = document.getElementById(`${id}Val`);
          if (lbl) lbl.textContent = txt;
        };
        setEl('tuneTilt', tuneState.tilt, `${tuneState.tilt}°`);
        setEl('tuneTy', tuneState.ty, `${tuneState.ty}px`);
        setEl('tunePfW', tuneState.pfW, `${Number(tuneState.pfW).toFixed(1)}vh`);
        setEl('tuneSx', tuneState.sx, `${Number(tuneState.sx).toFixed(2)}x`);
        setEl('tunePfH', tuneState.pfH, `${Number(tuneState.pfH).toFixed(1)}vh`);
        setEl('tunePersp', tuneState.persp, `${tuneState.persp}vh`);
        setEl('tuneTopW', tuneState.topW, `${Number(tuneState.topW).toFixed(1)}vh`);
        setEl('tuneGlassH', tuneState.glassH, `${tuneState.glassH}vh`);

        if (shouldResize) triggerCanvasResize();
      }

      function syncTableModeClasses() {
        const flipBar = document.getElementById('flipperBar');
        const hasFlippers = Boolean(flipBar && !flipBar.classList.contains('hidden'));
        if (document.body.classList.contains('has-flippers') !== hasFlippers) {
          document.body.classList.toggle('has-flippers', hasFlippers);
        }

        const pinPanel = document.getElementById('pinballGlassPanel');
        const isPinball = Boolean(pinPanel && !pinPanel.classList.contains('hidden'));
        if (document.body.classList.contains('mode-pinball') !== isPinball) {
          document.body.classList.toggle('mode-pinball', isPinball);
        }
      }

      function rememberSlot(el) {
        if (!el || origSlots.has(el) || !el.parentElement) return;
        origSlots.set(el, { parent: el.parentElement, next: el.nextSibling });
      }

      function restoreSlot(el) {
        if (!el || !origSlots.has(el)) return;
        const slot = origSlots.get(el);
        if (!slot || !slot.parent || el.parentElement === slot.parent) return;
        if (slot.next && slot.next.parentElement === slot.parent) {
          slot.parent.insertBefore(el, slot.next);
        } else {
          slot.parent.appendChild(el);
        }
      }

      function findTestButton() {
        const direct = document.getElementById('btnTestMode')
          || document.getElementById('btnGlassOff')
          || document.getElementById('btnToggleTest');
        if (direct) return direct;
        const dd = document.getElementById('cabMenuDropdown');
        if (dd) {
          for (const b of dd.querySelectorAll('button')) {
            const t = (b.textContent || '').toUpperCase();
            if (t.includes('TEST') || t.includes('GLASS')) return b;
          }
        }
        return null;
      }

      function findActionButtons() {
        const byId = (id) => document.getElementById(id);
        let btnBet = byId('btnStartGame');
        let btnCollect = byId('btnCollectWin');
        let btnCoin = byId('btnInsertCoin');

        const bg = document.getElementById('backglassPanel');
        if (bg && (!btnBet || !btnCollect || !btnCoin)) {
          bg.querySelectorAll('button').forEach((b) => {
            const t = (b.textContent || '').toUpperCase();
            if (!btnBet && (t.includes('BET') || t.includes('NEW GAME'))) btnBet = b;
            else if (!btnCollect && t.includes('COLLECT')) btnCollect = b;
            else if (!btnCoin && t.includes('CREDITS')) btnCoin = b;
          });
        }
        return { btnBet, btnCollect, btnCoin };
      }

      function syncMenuAndTestControls(allowAutoExitTest = false) {
        const in3dAny = document.body.classList.contains('view-3d-tilt')
          || document.body.classList.contains('view-3d-cabinet');
        const inEdit = document.body.classList.contains('edit-workbench-open');
        const inCab = document.body.classList.contains('view-3d-cabinet') && !inEdit;

        // 1. Ghost 🔧 TEST (Glass Off) in 3D modes (only auto-exit on explicit 3D button click!)
        const testBtn = findTestButton();
        if (testBtn) {
          if (in3dAny && !inEdit) {
            if (allowAutoExitTest && !testBtn.disabled) {
              const txt = (testBtn.textContent || '').toUpperCase();
              const isTestOn = txt.includes('GLASS: OFF') || txt.includes('TEST: ON') || testBtn.classList.contains('bg-emerald-500');
              if (isTestOn) {
                try { testBtn.click(); } catch (_) {}
              }
            }
            testBtn.disabled = true;
            testBtn.classList.add('cab-ghosted-btn');
            testBtn.title = 'Glass-Off Test Mode is 2D-only (switch to 3D: OFF)';
          } else {
            testBtn.disabled = false;
            testBtn.classList.remove('cab-ghosted-btn');
            testBtn.title = 'Toggle Glass-Off Test Mode';
          }
        }

        // 2. 🎛️ 3D TUNER inside ☰ MENU: ghosted in 2D / Tilt / Edit, active in 🖥️ 3D: CABINET
        const tunerBtn = document.getElementById('btnCab3dTuner');
        if (tunerBtn) {
          tunerBtn.disabled = !inCab;
          tunerBtn.classList.toggle('cab-ghosted-btn', !inCab);
          tunerBtn.title = inCab
            ? 'Open Live 3D Cabinet Tuner (Tilt, Slide, Width, Stretch, Glass Height)'
            : 'Switch to 🖥️ 3D: CABINET mode to use the 3D Tuner';
        }
        if (!inCab && document.body.classList.contains('tuner-open')) {
          document.body.classList.remove('tuner-open');
        }
      }

      function syncCoinPadDock(force = false, allowAutoExitTest = false) {
        if (isSyncing3D) return;
        const in3dAny = document.body.classList.contains('view-3d-tilt')
          || document.body.classList.contains('view-3d-cabinet');
        const inEdit = document.body.classList.contains('edit-workbench-open');
        const inCab = document.body.classList.contains('view-3d-cabinet') && !inEdit;
        const key = `${inCab}|${in3dAny}|${inEdit}`;
        if (!force && key === lastSyncKey) return;

        isSyncing3D = true;
        if (bodyObs) bodyObs.disconnect();
        try {
          lastSyncKey = key;
          const pad = document.getElementById('cabApronCoinPad');
          const topCtrl = document.getElementById('cab3dTopControls');
          const { btnBet, btnCollect, btnCoin } = findActionButtons();

          // Portal #cab3dTopControls to document.body in 3D Cabinet so 3D & ⛶ stay flat at top-left
          if (topCtrl) {
            if (inCab) {
              if (!topCtrlOrigParent && topCtrl.parentElement !== document.body) {
                topCtrlOrigParent = topCtrl.parentElement;
                topCtrlOrigNext = topCtrl.nextSibling;
              }
              if (topCtrl.parentElement !== document.body) {
                document.body.appendChild(topCtrl);
              }
            } else if (topCtrlOrigParent && topCtrl.parentElement === document.body) {
              if (topCtrlOrigNext && topCtrlOrigNext.parentElement === topCtrlOrigParent) {
                topCtrlOrigParent.insertBefore(topCtrl, topCtrlOrigNext);
              } else {
                topCtrlOrigParent.appendChild(topCtrl);
              }
            }
          }

          syncMenuAndTestControls(allowAutoExitTest);

          if (!pad) return;
          const allBtns = [btnBet, btnCollect, btnCoin].filter(Boolean);
          if (allBtns.length === 0) return;

          allBtns.forEach((b) => rememberSlot(b));
          const origRow = origSlots.get(allBtns[0])?.parent;
          if (origRow && !origRow.id) origRow.id = 'bottomActionRow';

          if (inCab) {
            for (const b of allBtns) {
              if (b && b.parentElement !== pad) {
                pad.appendChild(b);
              }
            }
          } else {
            for (const b of allBtns) {
              restoreSlot(b);
            }
          }
          triggerCanvasResize();
        } finally {
          isSyncing3D = false;
          if (bodyObs) {
            bodyObs.takeRecords();
            bodyObs.observe(document.body, { attributes: true, attributeFilter: ['class'] });
          }
        }
      }

      function applyMode(modeId, fromUserClick = false) {
        const idx = MODES.findIndex(m => m.id === modeId);
        const active = MODES[idx >= 0 ? idx : 0];
        if (bodyObs) bodyObs.disconnect();
        document.body.classList.remove('view-3d-tilt', 'view-3d-deep', 'view-3d-cabinet');
        if (active.cls) document.body.classList.add(active.cls);

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.textContent = active.label;
          btn.classList.remove('from-amber-100', 'to-amber-300', 'from-cyan-200', 'to-cyan-400', 'from-fuchsia-200', 'to-purple-400');
          if (active.id === 'cabinet') {
            btn.classList.add('from-fuchsia-200', 'to-purple-400');
          } else if (active.id === 'tilt') {
            btn.classList.add('from-cyan-200', 'to-cyan-400');
          } else {
            btn.classList.add('from-amber-100', 'to-amber-300');
          }
        }
        const menu3dBtn = document.getElementById('btnMenuToggle3D');
        if (menu3dBtn) {
          menu3dBtn.textContent = active.label;
        }

        try { localStorage.setItem(STORAGE_KEY, active.id); } catch (_) {}
        applyTuneVars(false);
        syncTableModeClasses();
        syncCoinPadDock(true, fromUserClick);
        triggerCanvasResize();
        return active.id;
      }

      function wireSideFlippers() {
        const pairs = [
          { cabId: 'cabSideFlipLeft',  targetId: 'btnFlipLeft',  codes: new Set(['KeyZ', 'ShiftLeft', 'ArrowLeft', 'KeyA']) },
          { cabId: 'cabSideFlipRight', targetId: 'btnFlipRight', codes: new Set(['Slash', 'ShiftRight', 'ArrowRight', 'KeyD', 'Period']) }
        ];
        for (const p of pairs) {
          const cabBtn = document.getElementById(p.cabId);
          if (!cabBtn) continue;
          const fire = (type) => {
            const target = document.getElementById(p.targetId);
            if (!target) return;
            target.dispatchEvent(new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: 1 }));
          };
          const press = (e) => {
            e.preventDefault();
            e.stopPropagation();
            cabBtn.classList.add('pressed');
            fire('pointerdown');
          };
          const release = (e) => {
            if (e) { e.preventDefault(); e.stopPropagation(); }
            if (!cabBtn.classList.contains('pressed')) return;
            cabBtn.classList.remove('pressed');
            fire('pointerup');
          };
          cabBtn.addEventListener('pointerdown', press);
          cabBtn.addEventListener('pointerup', release);
          cabBtn.addEventListener('pointercancel', release);
          cabBtn.addEventListener('pointerleave', release);
          cabBtn.addEventListener('contextmenu', (e) => e.preventDefault());
          window.addEventListener('pointerup', () => release(null));

          window.addEventListener('keydown', (e) => {
            if (p.codes.has(e.code) && !document.body.classList.contains('edit-workbench-open')) {
              cabBtn.classList.add('pressed');
            }
          }, true);
          window.addEventListener('keyup', (e) => {
            if (p.codes.has(e.code) || e.key === 'Shift') {
              cabBtn.classList.remove('pressed');
            }
          }, true);
          window.addEventListener('blur', () => cabBtn.classList.remove('pressed'));
        }
      }

      function wireLiveTuner() {
        const toggleBtn = document.getElementById('btnCab3dTuner');
        const closeBtn = document.getElementById('btnCloseCab3dTuner');
        const saveBtn = document.getElementById('btnSaveCab3dTuner');
        const copyBtn = document.getElementById('btnCopyCab3dTuner');
        const resetBtn = document.getElementById('btnResetCab3dTuner');
        const msgEl = document.getElementById('cab3dTunerMsg');

        const setMsg = (txt) => {
          if (msgEl) msgEl.textContent = txt;
        };

        toggleBtn?.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          if (toggleBtn.disabled || !document.body.classList.contains('view-3d-cabinet')) return;
          document.body.classList.toggle('tuner-open');
          const dd = document.getElementById('cabMenuDropdown');
          if (dd) dd.classList.add('hidden');
        });
        closeBtn?.addEventListener('click', (e) => {
          e.preventDefault();
          document.body.classList.remove('tuner-open');
        });

        const bindings = [
          { key: 'tilt',   id: 'tuneTilt',   min: 0,    max: 55,   step: 1,    resize: false },
          { key: 'ty',     id: 'tuneTy',     min: -120, max: 160,  step: 4,    resize: false },
          { key: 'pfW',    id: 'tunePfW',    min: 16,   max: 65,   step: 0.5,  resize: true  },
          { key: 'sx',     id: 'tuneSx',     min: 0.80, max: 1.85, step: 0.02, resize: false },
          { key: 'pfH',    id: 'tunePfH',    min: 30,   max: 75,   step: 0.5,  resize: true  },
          { key: 'persp',  id: 'tunePersp',  min: 35,   max: 130,  step: 2,    resize: false },
          { key: 'topW',   id: 'tuneTopW',   min: 25,   max: 75,   step: 0.5,  resize: false },
          { key: 'glassH', id: 'tuneGlassH', min: 18,   max: 58,   step: 1,    resize: false }
        ];

        const updateVal = (b, nextVal) => {
          const clamped = Math.max(b.min, Math.min(b.max, nextVal));
          tuneState[b.key] = Math.round(clamped * 100) / 100;
          applyTuneVars(b.resize);
          saveTuneState();
        };

        for (const b of bindings) {
          const inp = document.getElementById(b.id);
          if (inp) {
            inp.addEventListener('input', () => updateVal(b, parseFloat(inp.value)));
          }
        }

        document.querySelectorAll('#cab3dTuner .tuner-step').forEach((stepBtn) => {
          stepBtn.addEventListener('click', (e) => {
            e.preventDefault();
            const key = stepBtn.dataset.tunestep;
            const dir = parseFloat(stepBtn.dataset.dir || '0');
            const b = bindings.find(x => x.key === key);
            if (!b || !dir) return;
            updateVal(b, Number(tuneState[b.key]) + dir * b.step);
          });
        });

        saveBtn?.addEventListener('click', (e) => {
          e.preventDefault();
          saveTuneState();
          setMsg('SAVED & REGISTERED!');
          setTimeout(() => setMsg('LIVE TUNER • AUTO-SAVED'), 1800);
        });

        resetBtn?.addEventListener('click', (e) => {
          e.preventDefault();
          tuneState = { ...TUNE_DEFAULTS };
          saveTuneState();
          applyTuneVars(true);
          setMsg('RESET TO DEFAULTS');
          setTimeout(() => setMsg('LIVE TUNER • AUTO-SAVED'), 1800);
        });

        copyBtn?.addEventListener('click', async (e) => {
          e.preventDefault();
          const txt = JSON.stringify(tuneState);
          let ok = false;
          try {
            if (navigator.clipboard && window.isSecureContext) {
              await navigator.clipboard.writeText(txt);
              ok = true;
            }
          } catch (_) {}
          if (!ok) {
            const ta = document.createElement('textarea');
            ta.value = txt;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            try { ok = document.execCommand('copy'); } catch (_) {}
            document.body.removeChild(ta);
          }
          setMsg(ok ? 'COPIED VALUES!' : txt);
          setTimeout(() => setMsg('LIVE TUNER • AUTO-SAVED'), 2200);
        });
      }

      function initView3D() {
        const bgHost = document.getElementById('backglassPanel')?.parentElement;
        if (bgHost) bgHost.classList.add('cabinet-grid-host');
        loadTuneState();
        let current = 'off';
        try {
          current = localStorage.getItem(STORAGE_KEY) || localStorage.getItem('bingoPinball_view3d_v1') || 'off';
          if (current === 'deep') current = 'cabinet';
        } catch (_) {}

        current = applyMode(current, false);
        wireSideFlippers();
        wireLiveTuner();

        // Watch body class (Edit Mode) safely with re-entrancy & state-key protection
        bodyObs = new MutationObserver(() => syncCoinPadDock(false, false));
        bodyObs.observe(document.body, { attributes: true, attributeFilter: ['class'] });

        const flipBar = document.getElementById('flipperBar');
        if (flipBar) {
          const flipObs = new MutationObserver(() => syncTableModeClasses());
          flipObs.observe(flipBar, { attributes: true, attributeFilter: ['class'] });
        }
        const pinPanel = document.getElementById('pinballGlassPanel');
        if (pinPanel) {
          const pinObs = new MutationObserver(() => syncTableModeClasses());
          pinObs.observe(pinPanel, { attributes: true, attributeFilter: ['class'] });
        const cycle3DMode = (e) => {
          e.preventDefault();
          e.stopPropagation();
          const curIdx = MODES.findIndex(m => m.id === current);
          const next = MODES[(curIdx + 1) % MODES.length];
          current = applyMode(next.id, true);
          const dd = document.getElementById('cabMenuDropdown');
          if (dd) dd.classList.add('hidden');
        };

        const btn = document.getElementById('btnToggle3DView');
        if (btn) btn.addEventListener('click', cycle3DMode);
        const menu3dBtn = document.getElementById('btnMenuToggle3D');
        if (menu3dBtn) menu3dBtn.addEventListener('click', cycle3DMode);

        const fsBtn = document.getElementById('btnFullscreenCab');
        if (fsBtn) {
          const getFsEl = () => document.fullscreenElement || document.webkitFullscreenElement || null;
          const syncFsIcon = () => {
            fsBtn.textContent = getFsEl() ? '🗗' : '⛶';
            triggerCanvasResize();
          };
          fsBtn.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            const el = document.documentElement;
            if (!getFsEl()) {
              const req = el.requestFullscreen || el.webkitRequestFullscreen || el.msRequestFullscreen;
              if (req) {
                try {
                  const p = req.call(el);
                  if (p && p.catch) p.catch(() => {});
                } catch (_) {}
              }
            } else {
              const ex = document.exitFullscreen || document.webkitExitFullscreen || document.msExitFullscreen;
              if (ex) {
                try {
                  const p = ex.call(document);
                  if (p && p.catch) p.catch(() => {});
                } catch (_) {}
              }
            }
          });
          document.addEventListener('fullscreenchange', syncFsIcon);
          document.addEventListener('webkitfullscreenchange', syncFsIcon);
        }

        // Sync compact Machine Info Plaque under the Backglass in 2D mode
        const syncMachinePlaque = () => {
          const titleEl = document.getElementById('tableTitle');
          const subEl = document.getElementById('tableSubtitle');
          const nameOut = document.getElementById('machinePlaqueName');
          const subOut = document.getElementById('machinePlaqueSub');
          if (nameOut && titleEl) nameOut.textContent = (titleEl.textContent || 'BINGO PINBALL').trim();
          if (subOut) {
            const subTxt = subEl ? (subEl.textContent || '').trim() : '';
            subOut.textContent = subTxt || 'VINTAGE ARCADE CABINET';
          }
        };
        syncMachinePlaque();
        const tTitle = document.getElementById('tableTitle');
        if (tTitle) {
          new MutationObserver(syncMachinePlaque).observe(tTitle, { childList: true, characterData: true, subtree: true });
        }
        setTimeout(syncMachinePlaque, 450);
      }

      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initView3D);
      } else {
        initView3D();
      }
    })();
  </script>
'''

CABINET_TUNER_HTML = r'''
  <!-- v3.9.42 Live 3D Cabinet Tuner Floating Panel -->
  <div id="cab3dTuner">
    <div class="flex items-center justify-between border-b border-amber-400/40 pb-1">
      <span class="font-oswald text-xs font-bold tracking-wider text-amber-300">🎛️ 3D CABINET TUNER</span>
      <button type="button" id="btnCloseCab3dTuner" class="px-1.5 py-0.5 rounded bg-stone-800 hover:bg-stone-700 text-amber-200 text-[10px] font-bold">✕</button>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>TILT ANGLE</span><span id="tuneTiltVal" class="text-cyan-300 font-mono">48°</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="tilt" data-dir="-1">◀</button>
        <input type="range" id="tuneTilt" min="0" max="55" step="1" value="48" />
        <button type="button" class="tuner-step" data-tunestep="tilt" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>SLIDE TABLE UP / DOWN</span><span id="tuneTyVal" class="text-cyan-300 font-mono">0px</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="ty" data-dir="-1">◀</button>
        <input type="range" id="tuneTy" min="-120" max="160" step="4" value="0" />
        <button type="button" class="tuner-step" data-tunestep="ty" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>WOOD BORDER WIDTH</span><span id="tunePfWVal" class="text-cyan-300 font-mono">26.2vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="pfW" data-dir="-1">◀</button>
        <input type="range" id="tunePfW" min="16" max="65" step="0.5" value="26.2" />
        <button type="button" class="tuner-step" data-tunestep="pfW" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>EXPAND FIELD (LEFT/RIGHT)</span><span id="tuneSxVal" class="text-cyan-300 font-mono">1.68x</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="sx" data-dir="-1">◀</button>
        <input type="range" id="tuneSx" min="0.80" max="1.85" step="0.02" value="1.68" />
        <button type="button" class="tuner-step" data-tunestep="sx" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>TABLE HEIGHT</span><span id="tunePfHVal" class="text-cyan-300 font-mono">46.5vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="pfH" data-dir="-1">◀</button>
        <input type="range" id="tunePfH" min="30" max="75" step="0.5" value="46.5" />
        <button type="button" class="tuner-step" data-tunestep="pfH" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>3D BOTTOM FLARE</span><span id="tunePerspVal" class="text-cyan-300 font-mono">128vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="persp" data-dir="-1">◀</button>
        <input type="range" id="tunePersp" min="35" max="130" step="2" value="128" />
        <button type="button" class="tuner-step" data-tunestep="persp" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>BACKGLASS WIDTH</span><span id="tuneTopWVal" class="text-cyan-300 font-mono">43.0vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="topW" data-dir="-1">◀</button>
        <input type="range" id="tuneTopW" min="25" max="75" step="0.5" value="43.0" />
        <button type="button" class="tuner-step" data-tunestep="topW" data-dir="1">▶</button>
      </div>
    </div>

    <div class="tuner-row">
      <div class="tuner-head"><span>SHOW MORE GLASS (HEIGHT)</span><span id="tuneGlassHVal" class="text-cyan-300 font-mono">51vh</span></div>
      <div class="tuner-ctrl">
        <button type="button" class="tuner-step" data-tunestep="glassH" data-dir="-1">◀</button>
        <input type="range" id="tuneGlassH" min="18" max="58" step="1" value="51" />
        <button type="button" class="tuner-step" data-tunestep="glassH" data-dir="1">▶</button>
      </div>
    </div>

    <div class="grid grid-cols-3 gap-1 pt-1 border-t border-amber-400/30">
      <button type="button" id="btnSaveCab3dTuner" class="px-1.5 py-1 rounded text-[10px] font-oswald font-bold bg-amber-400 text-stone-950 hover:brightness-110">💾 REGISTER</button>
      <button type="button" id="btnCopyCab3dTuner" class="px-1.5 py-1 rounded text-[10px] font-oswald font-bold bg-cyan-400 text-stone-950 hover:brightness-110">📋 COPY</button>
      <button type="button" id="btnResetCab3dTuner" class="px-1.5 py-1 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600 hover:brightness-110">↺ RESET</button>
    </div>
    <div id="cab3dTunerMsg" class="text-center font-mono text-[9px] text-amber-200/80">LIVE TUNER • AUTO-SAVED</div>
  </div>
'''


def strip_balanced_div_by_id(html: str, elem_id: str) -> str:
    """Remove all occurrences of <div ... id="elem_id" ...>...</div> cleanly."""
    tag_re = re.compile(r"<div\b|</div>", re.IGNORECASE)
    while True:
        m = re.search(rf'<div\b[^>]*\bid="{re.escape(elem_id)}"[^>]*>', html)
        if not m:
            break
        start = m.start()
        pos = m.end()
        depth = 1
        while depth > 0:
            tm = tag_re.search(html, pos)
            if not tm:
                return html[:start] + html[m.end():]
            depth += 1 if tm.group(0).lower().startswith("<div") else -1
            pos = tm.end()
        html = html[:start] + html[pos:]
    return html


def _is_html_balanced(html: str) -> bool:
    """Verify critical containers exist and <div>/<section> tags are strictly balanced."""
    for req in ('id="backglassPanel"', 'id="playfieldWrapper"', 'id="playfieldCanvas"', 'id="cabMenuDropdown"'):
        if req not in html:
            return False
    div_open = len(re.findall(r"<div\b", html, re.IGNORECASE))
    div_close = len(re.findall(r"</div>", html, re.IGNORECASE))
    sec_open = len(re.findall(r"<section\b", html, re.IGNORECASE))
    sec_close = len(re.findall(r"</section>", html, re.IGNORECASE))
    return div_open == div_close and sec_open == sec_close


def _run_git_cmd(args: list[str]) -> str | None:
    """Run git either natively or via Docker alpine/git (TNAS) and return stdout."""
    git_bin = shutil.which("git")
    if git_bin:
        p = subprocess.run([git_bin, "-C", str(REPO_DIR), *args], capture_output=True, text=True, check=False)
        if p.returncode == 0:
            return p.stdout
    docker_bin = shutil.which("docker") or ("/usr/bin/docker" if Path("/usr/bin/docker").is_file() else None)
    if docker_bin:
        p = subprocess.run(
            [docker_bin, "run", "--rm", "-v", f"{REPO_DIR}:/git", "-w", "/git", "alpine/git", "-c", "safe.directory=/git", *args],
            capture_output=True, text=True, check=False, timeout=25,
        )
        if p.returncode == 0:
            return p.stdout
    return None


def _read_git_loose_obj(git_dir: Path, sha: str) -> tuple[str, bytes] | None:
    obj_path = git_dir / "objects" / sha[:2] / sha[2:]
    if not obj_path.is_file():
        return None
    raw = zlib.decompress(obj_path.read_bytes())
    nul = raw.find(b"\x00")
    if nul == -1:
        return None
    return raw[:nul].decode("ascii", errors="replace").split(" ", 1)[0], raw[nul + 1:]


def _recover_clean_index_html_from_git() -> str | None:
    """Recover the most recent clean pre-tuner (balanced, zero stray TUNE) www/index.html from Git."""
    log_out = _run_git_cmd(["log", "-n", "40", "--format=%H", "--", "www/index.html"])
    if log_out:
        for sha in [ln.strip() for ln in log_out.splitlines() if ln.strip()]:
            cand = _run_git_cmd(["show", f"{sha}:www/index.html"])
            if cand and _is_html_balanced(cand) and "cab3dTuner" not in cand and "machineInfoPlaque" not in cand:
                print(f"  [OK] Recovered pristine balanced www/index.html baseline from Git commit {sha[:8]}")
                return cand
        # Secondary pass: any balanced commit
        for sha in [ln.strip() for ln in log_out.splitlines() if ln.strip()]:
            cand = _run_git_cmd(["show", f"{sha}:www/index.html"])
            if cand and _is_html_balanced(cand):
                print(f"  [OK] Recovered balanced www/index.html from Git commit {sha[:8]}")
                return cand

    # Pure-Python loose .git object fallback
    git_dir = REPO_DIR / ".git"
    head_file = git_dir / "HEAD"
    if not head_file.is_file():
        return None
    head = head_file.read_text(encoding="utf-8").strip()
    sha = head.split(":", 1)[1].strip() if head.startswith("ref:") else head
    if head.startswith("ref:") and (git_dir / sha).is_file():
        sha = (git_dir / sha).read_text(encoding="utf-8").strip()
    for _ in range(35):
        if not sha or len(sha) != 40:
            break
        c_obj = _read_git_loose_obj(git_dir, sha)
        if not c_obj or c_obj[0] != "commit":
            break
        tree_sha = parent_sha = None
        for ln in c_obj[1].decode("utf-8", errors="replace").splitlines():
            if ln.startswith("tree ") and not tree_sha:
                tree_sha = ln.split(" ", 1)[1].strip()
            elif ln.startswith("parent ") and not parent_sha:
                parent_sha = ln.split(" ", 1)[1].strip()
            elif ln == "":
                break
        if tree_sha:
            cur = tree_sha
            for part in ("www", "index.html"):
                t_obj = _read_git_loose_obj(git_dir, cur)
                cur = None
                if t_obj and t_obj[0] == "tree":
                    data, pos = t_obj[1], 0
                    while pos < len(data):
                        sp = data.find(b" ", pos)
                        nul = data.find(b"\x00", sp + 1)
                        if sp == -1 or nul == -1:
                            break
                        if data[sp + 1:nul].decode("utf-8", errors="replace") == part:
                            cur = data[nul + 1:nul + 21].hex()
                            break
                        pos = nul + 21
                if not cur:
                    break
            if cur:
                b_obj = _read_git_loose_obj(git_dir, cur)
                if b_obj and b_obj[0] == "blob":
                    cand = b_obj[1].decode("utf-8", errors="replace")
                    if _is_html_balanced(cand) and "cab3dTuner" not in cand and "machineInfoPlaque" not in cand:
                        print(f"  [OK] Recovered pristine balanced www/index.html baseline from .git {sha[:8]}")
                        return cand
        sha = parent_sha
    return None


def patch_index_html() -> None:
    """Recover clean baseline if corrupted, bump to v3.9.51, wire Menu 3D/Tuner & safe Machine Info Plaque."""
    html = read_text("index.html")
    if not _is_html_balanced(html) or re.search(r'<button\b[^>]*>(?:(?!</button>)[\s\S])*?\bTUNE\b(?:(?!</button>)[\s\S])*?</button>', html, re.IGNORECASE):
        print("  [INFO] Detected unbalanced tags or legacy TUNE button in index.html — restoring clean Git baseline...")
        recovered = _recover_clean_index_html_from_git()
        if recovered:
            html = recovered

    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.51", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.51", html)

    # 1. Strip any existing/duplicate 3D top control bar or standalone 3D/TUNE buttons safely (never crossing </button>!)
    html = strip_balanced_div_by_id(html, "cab3dTopControls")
    for btn_id in ("btnToggle3DView", "btnFullscreenCab", "btnCab3dTuner", "btnMenuToggle3D"):
        html = re.sub(
            rf'\s*<button\b[^>]*\bid="{btn_id}"[^>]*>(?:(?!</button>)[\s\S])*?</button>\s*',
            "\n",
            html,
        )
    # Remove any empty leftover wrapper div around old top-left 3D controls
    html = re.sub(
        r'\s*<div class="absolute top-2 left-2 z-20 flex items-center gap-1">\s*</div>\s*',
        "\n",
        html,
    )

    controls_3d = (
        '\n        <div id="cab3dTopControls" class="absolute top-2 left-2 z-20 flex items-center gap-1">\n'
        '          <button type="button" id="btnToggle3DView" title="Cycle 3D View: OFF / 3D TILT (11°) / FULL-SCREEN 3D CABINET"\n'
        '            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 '
        'text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 '
        'shadow-md hover:brightness-105 active:translate-y-px whitespace-nowrap">\n'
        '            📐 3D: OFF\n'
        '          </button>\n'
        '          <button type="button" id="btnFullscreenCab" title="Toggle Fullscreen Cabinet Mode"\n'
        '            class="px-1.5 py-1 rounded-md bg-stone-900/85 hover:bg-stone-800 '
        'text-amber-200 font-bold text-[11px] leading-none border border-amber-400/50 shadow-md">\n'
        '            ⛶\n'
        '          </button>\n'
        '        </div>'
    )
    canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
    if canvas_anchor in html:
        html = html.replace(canvas_anchor, canvas_anchor + controls_3d, 1)
    # 1b. Inject 📐 3D VIEW + 🎛️ 3D TUNER buttons inside #cabMenuDropdown
    menu_3d_btns = (
        '\n            <button type="button" id="btnMenuToggle3D" '
        'title="Cycle 3D View: OFF / 3D TILT (11°) / FULL-SCREEN 3D CABINET" '
        'class="px-2 py-1 rounded text-[11px] font-oswald font-bold '
        'bg-stone-800 hover:bg-stone-700 text-cyan-300 border border-cyan-400/50">'
        '📐 3D: OFF</button>'
        '\n            <button type="button" id="btnCab3dTuner" disabled '
        'title="Switch to 🖥️ 3D: CABINET mode to use the 3D Tuner" '
        'class="cab-ghosted-btn px-2 py-1 rounded text-[11px] font-oswald font-bold '
        'bg-stone-800 hover:bg-stone-700 text-amber-300 border border-amber-400/50">'
        '🎛️ 3D TUNER</button>'
    )
    dd_m = re.search(r'<div\b[^>]*\bid="cabMenuDropdown"[^>]*>', html)
    if dd_m:
        html = html[:dd_m.end()] + menu_3d_btns + html[dd_m.end():]
        print("  [OK] Added 📐 3D VIEW & 🎛️ 3D TUNER buttons inside #cabMenuDropdown")

    # 1c. Add compact Machine Info Plaque cleanly INSIDE #backglassPanel at the bottom (never breaks 2-col 2D grid!)
    html = strip_balanced_div_by_id(html, "machineInfoPlaque")
    plaque_html = (
        '\n      <div id="machineInfoPlaque" aria-label="Machine Info Plaque">\n'
        '        <span id="machinePlaqueName" class="font-oswald font-bold text-xs tracking-widest text-amber-300">BINGO PINBALL</span>\n'
        '        <span id="machinePlaqueSub" class="font-mono-retro text-[10px] text-amber-200/75">VINTAGE ARCADE CABINET</span>\n'
        '      </div>\n'
    )
    bg_m = re.search(r'<section\b[^>]*\bid="backglassPanel"[^>]*>|<div\b[^>]*\bid="backglassPanel"[^>]*>', html)
    if bg_m:
        tag_name = "section" if bg_m.group(0).lower().startswith("<section") else "div"
        tag_re = re.compile(rf"<{tag_name}\b|</{tag_name}>", re.IGNORECASE)
        pos = bg_m.end()
        depth = 1
        close_start = -1
        while depth > 0:
            tm = tag_re.search(html, pos)
            if not tm:
                break
            if tm.group(0).lower().startswith(f"<{tag_name}"):
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    close_start = tm.start()
            pos = tm.end()
        if close_start != -1:
            html = html[:close_start] + plaque_html + html[close_start:]
            print("  [OK] Placed #machineInfoPlaque cleanly inside #backglassPanel (preserves 2-col 2D grid)")

    # 2. Deduplicate & inject Left & Right 3D wooden-side cabinet flipper buttons inside #playfieldWrapper
    for side_id in ("cabSideFlipLeft", "cabSideFlipRight"):
        html = re.sub(rf'\s*<button\b[^>]*\bid="{side_id}"[^>]*>(?:(?!</button>)[\s\S])*?</button>\s*', "\n", html)
    side_btns = (
        '\n        <button type="button" id="cabSideFlipLeft" class="cab-side-flip-btn" '
        'title="Left Cabinet Flipper Button (Z / Left Shift)" aria-label="Left Flipper"></button>'
        '\n        <button type="button" id="cabSideFlipRight" class="cab-side-flip-btn" '
        'title="Right Cabinet Flipper Button (/ / Right Shift)" aria-label="Right Flipper"></button>'
    )
    html = html.replace(canvas_anchor, canvas_anchor + side_btns, 1)
    print("  [OK] Installed 3D wooden-side flipper buttons inside #playfieldWrapper")

    # 3. Strip any existing/duplicate #cabApronCoinPad, #cab3dTuner & #view3dToggleScript (comment-independent!)
    html = strip_balanced_div_by_id(html, "cabApronCoinPad")
    html = strip_balanced_div_by_id(html, "cab3dTuner")
    html = re.sub(r'\s*<!-- v3\.9\.\d+ Live 3D Cabinet Tuner Floating Panel -->\s*', "\n", html)
    html = re.sub(r'\s*<!-- v3\.9\.\d+ Persistent [^>]*-->\s*', "\n", html)
    html = re.sub(r'\s*<script\b[^>]*\bid="view3dToggleScript"[^>]*>[\s\S]*?</script>\s*', "\n", html)

    if "</body>" in html:
        injected_footer = (
            '  <div id="cabApronCoinPad" aria-label="Front Coin Door Controls"></div>\n'
            + CABINET_TUNER_HTML.rstrip()
            + "\n"
            + VIEW_3D_SCRIPT_HTML.rstrip()
            + "\n</body>"
        )
        html = html.replace("</body>", injected_footer, 1)
        print("  [OK] Injected clean #cabApronCoinPad, #cab3dTuner & #view3dToggleScript into index.html")
    else:
        print("  [ERROR] Could not locate </body> in index.html", file=sys.stderr)
        sys.exit(1)

    if not _is_html_balanced(html):
        print("  [ERROR] Final index.html failed tag-balance verification! Aborting write.", file=sys.stderr)
        sys.exit(1)

    write_text("index.html", html)


def patch_renderer_js() -> None:
    """Fix 3D resize, supersample 3D canvas for razor sharpness & add 3D raised item cast shadows."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Use untransformed wrapper.clientWidth/clientHeight in 3D view ONLY when NOT in Edit Mode!
    old_is3d = "const is3dView = document.body.classList.contains('view-3d-cabinet') || document.body.classList.contains('view-3d-tilt');"
    new_is3d = "const is3dView = !document.body.classList.contains('edit-workbench-open') && (document.body.classList.contains('view-3d-cabinet') || document.body.classList.contains('view-3d-tilt'));"
    if old_is3d in code:
        code = code.replace(old_is3d, new_is3d, 1)
        print("  [OK] Updated is3dView guard in renderer.js so Edit Mode always measures full 2D width")
    elif "// v3.9.34 3D untransformed size fix" not in code:
        old_rect = "const rect = wrapper.getBoundingClientRect();"
        new_rect = (
            "// v3.9.34 3D untransformed size fix (prevents rotateX/scaleX from tricking canvas into extra wood!)\n"
            "    " + new_is3d + "\n"
            "    const rect = is3dView && wrapper.clientWidth > 50 && wrapper.clientHeight > 50\n"
            "      ? { width: wrapper.clientWidth, height: wrapper.clientHeight }\n"
            "      : wrapper.getBoundingClientRect();"
        )
        if old_rect in code:
            code = code.replace(old_rect, new_rect, 1)
            print("  [OK] Fixed 3D canvas resize in renderer.js to use untransformed wrapper dimensions")

    # 2. Supersample canvas DPR in 3D Cabinet mode (up to 3.25x) so zoomed/flared playfield stays razor-sharp!
    if "isCab3d" not in code:
        old_dpr = "const dpr = Math.min(window.devicePixelRatio || 1, isTouchDev ? 1.5 : 2);"
        new_dpr = (
            "const isCab3d = document.body.classList.contains('view-3d-cabinet') && !document.body.classList.contains('edit-workbench-open');\n"
            "    const dpr = isCab3d\n"
            "      ? Math.min((window.devicePixelRatio || 1) * 1.75, isTouchDev ? 2.2 : 3.25)\n"
            "      : Math.min(window.devicePixelRatio || 1, isTouchDev ? 1.5 : 2);"
        )
        if old_dpr in code:
            code = code.replace(old_dpr, new_dpr, 1)
            print("  [OK] Enabled 3D Cabinet canvas supersampling (up to 3.25x DPR) for sharp artwork in renderer.js")

    # 3. Upgrade all ~1/2-inch raised playfield items with realistic 3D directional cast shadows & vertical depth!
    code = re.sub(
        r"\n      // v3\.9\.36 3D item drop shadow under Pop Bumper[\s\S]*?ctx\.restore\(\);",
        "",
        code,
    )
    code = re.sub(
        r"\n      // v3\.9\.36 3D item drop shadow under Post/Pin[\s\S]*?ctx\.restore\(\);",
        "",
        code,
    )

    # 3a. Pop Bumpers (~1.25" tall): elongated overhead cast shadow + deep base ambient occlusion
    if "// v3.9.39 3D raised Pop Bumper shadow" not in code:
        pb_loop = "    for (const pb of physics.popBumpers) {"
        if pb_loop in code:
            code = code.replace(
                pb_loop,
                pb_loop + "\n"
                "      // v3.9.39 3D raised Pop Bumper shadow (elongated overhead cast + skirt AO)\n"
                "      ctx.save();\n"
                "      ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';\n"
                "      ctx.beginPath();\n"
                "      ctx.ellipse(pb.x + 5.5, pb.y + 8.5, pb.r + 2.8, pb.r + 1.4, 0.25, 0, Math.PI * 2);\n"
                "      ctx.fill();\n"
                "      ctx.fillStyle = 'rgba(0, 0, 0, 0.42)';\n"
                "      ctx.beginPath();\n"
                "      ctx.arc(pb.x + 2.2, pb.y + 3.6, pb.r + 1.2, 0, Math.PI * 2);\n"
                "      ctx.fill();\n"
                "      ctx.restore();",
                1,
            )
            print("  [OK] Upgraded Pop Bumpers with 3D overhead cast shadows in renderer.js")

    # 3b. Posts / Pins (~0.5" tall): directional 3D cast shadow + subtle cylindrical vertical post extrusion
    if "// v3.9.39 3D half-inch Post/Pin shadow" not in code:
        post_loop = "    for (const p of physics.posts) {"
        if post_loop in code:
            code = code.replace(
                post_loop,
                post_loop + "\n"
                "      // v3.9.39 3D half-inch Post/Pin shadow & cylindrical vertical base\n"
                "      ctx.save();\n"
                "      const pr3d = p.r || 6;\n"
                "      ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';\n"
                "      ctx.beginPath();\n"
                "      ctx.ellipse(p.x + 3.4, p.y + 5.8, pr3d * 1.08, pr3d * 0.88, 0.38, 0, Math.PI * 2);\n"
                "      ctx.fill();\n"
                "      ctx.fillStyle = 'rgba(18, 12, 8, 0.58)';\n"
                "      ctx.beginPath();\n"
                "      ctx.arc(p.x + 1.0, p.y + 2.2, pr3d + 0.5, 0, Math.PI * 2);\n"
                "      ctx.fill();\n"
                "      ctx.restore();",
                1,
            )
            print("  [OK] Upgraded Posts/Pins with 3D half-inch cast shadows & cylindrical bases in renderer.js")

    # 3c. Standing Drop Targets (~0.5" tall when UP): directional 3D shadow that vanishes when knocked down
    if "// v3.9.39 3D standing Drop Target shadow" not in code:
        dt_loop = "    for (const dt of physics.dropTargets) {"
        if dt_loop in code:
            code = code.replace(
                dt_loop,
                dt_loop + "\n"
                "      // v3.9.39 3D standing Drop Target shadow (only cast while target is standing UP!)\n"
                "      if (!dt.down) {\n"
                "        const dr3d = dt.r || 9.8;\n"
                "        ctx.save();\n"
                "        ctx.fillStyle = 'rgba(0, 0, 0, 0.44)';\n"
                "        ctx.beginPath();\n"
                "        ctx.ellipse(dt.x + 3.2, dt.y + 5.2, dr3d * 1.12, dr3d * 0.85, 0.3, 0, Math.PI * 2);\n"
                "        ctx.fill();\n"
                "        ctx.restore();\n"
                "      }",
                1,
            )
            print("  [OK] Added 3D cast shadows to standing Drop Targets in renderer.js")

    # 3d. Flippers (~0.5" tall): dynamic rotating 3D bat shadow underneath each flipper
    if "// v3.9.39 3D half-inch Flipper bat shadow" not in code:
        fl_loop = "    for (const fl of physics.flippers) {"
        if fl_loop in code:
            code = code.replace(
                fl_loop,
                fl_loop + "\n"
                "      // v3.9.39 3D half-inch Flipper bat shadow (rotates live with flipper!)\n"
                "      ctx.save();\n"
                "      ctx.translate(fl.x + 3.5, fl.y + 6.0);\n"
                "      ctx.rotate(fl.angle);\n"
                "      ctx.fillStyle = 'rgba(0, 0, 0, 0.42)';\n"
                "      ctx.beginPath();\n"
                "      ctx.moveTo(0, -8.5);\n"
                "      ctx.lineTo(fl.length, -4.5);\n"
                "      ctx.arc(fl.length, 0, 4.5, -Math.PI / 2, Math.PI / 2);\n"
                "      ctx.lineTo(0, 8.5);\n"
                "      ctx.arc(0, 0, 8.5, Math.PI / 2, -Math.PI / 2);\n"
                "      ctx.closePath();\n"
                "      ctx.fill();\n"
                "      ctx.restore();",
                1,
            )
            print("  [OK] Added dynamic 3D rotating shadows under Flippers in renderer.js")

    # 3e. Steel Ball: realistic grounded 3D contact shadow beneath rolling steel balls
    if "// v3.9.39 3D grounded steel ball shadow" not in code:
        ball_fn = "  function drawSteelBall(x, y, r) {"
        if ball_fn in code:
            code = code.replace(
                ball_fn,
                ball_fn + "\n"
                "    // v3.9.39 3D grounded steel ball shadow\n"
                "    ctx.save();\n"
                "    ctx.fillStyle = 'rgba(0, 0, 0, 0.36)';\n"
                "    ctx.beginPath();\n"
                "    ctx.ellipse(x + 2.8, y + 4.4, r * 1.04, r * 0.88, 0.25, 0, Math.PI * 2);\n"
                "    ctx.fill();\n"
                "    ctx.restore();",
                1,
            )
            print("  [OK] Added grounded 3D contact shadow to drawSteelBall() in renderer.js")

    write_text(rel, code)


def patch_credit_fed_extra_balls() -> None:
    """Fold 1ST -> 2ND -> 3RD Extra Ball into BET / ADVANCE inside backglass.js with rising credit odds."""
    bg_rel = "js/ui/backglass.js"
    bg_code = read_text(bg_rel)

    # Detect exact Extra Ball state property used by lampExtra1 in backglass.js
    eb_prop = "extraBalls"
    m_prop = re.search(r"lampExtra1['\"][^\n]*?state\.([A-Za-z0-9_]+)", bg_code)
    if m_prop:
        eb_prop = m_prop.group(1)
    print(f"  [INFO] Detected Extra Ball state property: state.{eb_prop}")

    # Strip any older v3.9.45/v3.9.48 Extra Ball hook before installing cleanly inside backglass.js
    bg_code = re.sub(
        r"\n?[ \t]*// v3\.9\.(?:45|48) Ascending Credit-Fed Extra Ball[\s\S]*?// END v3\.9\.48 Extra Ball\n?",
        "\n",
        bg_code,
    )

    eb_bet_hook = (
        "\n    // v3.9.48 Ascending Credit-Fed Extra Ball (flickers with options, can award on ANY credit fed, higher odds with more credits!)\n"
        "    if (totalSteps === 12) {\n"
        "      const gameKey = `${state.gamesPlayed || 0}_${state.ballsShot || 0}`;\n"
        "      if (state._ebGameKey !== gameKey) {\n"
        "        state._ebGameKey = gameKey;\n"
        "        state._ebCreditsFed = 0;\n"
        "      }\n"
        "      state._ebCreditsFed = (state._ebCreditsFed || 0) + 1;\n"
        f"      const curEB = Math.max(0, Math.min(3, state.{eb_prop} || 0));\n"
        "      if (curEB < 3) {\n"
        "        // Can happen on ANY credit fed (1st credit ~22%, climbing +11% per extra credit fed up to 88%!)\n"
        "        const ebChance = Math.min(0.88, 0.11 + state._ebCreditsFed * 0.11 - curEB * 0.08);\n"
        "        if (Math.random() < ebChance) {\n"
        "          const nextEB = curEB + 1;\n"
        f"          state.{eb_prop} = nextEB;\n"
        "          if ('extraBalls' in state && ebPropFallback(state)) state.extraBalls = nextEB;\n"
        "          if (typeof state.ballsTotal === 'number') state.ballsTotal = Math.max(state.ballsTotal, 5 + nextEB);\n"
        "          if (typeof state.maxBalls === 'number') state.maxBalls = Math.max(state.maxBalls, 5 + nextEB);\n"
        "          if (typeof state.ballsRemaining === 'number') state.ballsRemaining += 1;\n"
        "          if (typeof state.ballsLeft === 'number') state.ballsLeft += 1;\n"
        "          const ord = nextEB === 1 ? '1ST' : (nextEB === 2 ? '2ND' : '3RD');\n"
        "          setTimeout(() => {\n"
        "            if (audio && audio.playWinChime) audio.playWinChime();\n"
        "            setStatus(`★ ${ord} EXTRA BALL AWARDED!`);\n"
        "            updateUI();\n"
        "          }, totalSteps * stepMs + 40);\n"
        "        }\n"
        "      }\n"
        "    }\n"
        "    function ebPropFallback(st) { return typeof st.extraBalls === 'number'; }\n"
        "    // END v3.9.48 Extra Ball\n"
    )

    anchor = "  function runSequentialPayoutAndShowtimeShow(totalSteps = 10, stepMs = 70) {"
    if anchor in bg_code:
        # Insert right after `if (!tbl || tbl.mode === 'pinball') return;` inside runSequentialPayoutAndShowtimeShow
        sub_anchor = "if (!tbl || tbl.mode === 'pinball') return;"
        idx_fn = bg_code.find(anchor)
        idx_sub = bg_code.find(sub_anchor, idx_fn)
        if idx_sub != -1:
            insert_at = idx_sub + len(sub_anchor)
            bg_code = bg_code[:insert_at] + eb_bet_hook + bg_code[insert_at:]
            write_text(bg_rel, bg_code)
            print("  [OK] Hooked ascending 1ST->2ND->3RD credit-fed Extra Ball logic directly into BET / ADVANCE in backglass.js")
        else:
            print("  [WARN] Could not locate pinball guard inside runSequentialPayoutAndShowtimeShow()", file=sys.stderr)
    else:
        print("  [WARN] Could not locate runSequentialPayoutAndShowtimeShow() in backglass.js", file=sys.stderr)

    # Neutralize manual Extra Ball button click handler wherever it lives
    for target_rel in ("js/main.js", "js/engine/input.js", "js/ui/backglass.js"):
        p = WWW_DIR / target_rel
        if not p.is_file():
            continue
        src = p.read_text(encoding="utf-8")
        if "btnExtraBall" in src and "// v3.9.45 manual Extra Ball button disabled" not in src:
            src_new = re.sub(
                r"(getElementById\(['\"]btnExtraBall['\"]\)\??\.addEventListener\(['\"]click['\"],\s*(?:\([^)]*\)|[A-Za-z0-9_]+)\s*=>\s*\{)",
                r"\1\n    // v3.9.45 manual Extra Ball button disabled (awarded via BET / ADVANCE credits)\n    return;",
                src,
            )
            if src_new != src:
                write_text(target_rel, src_new)
                print(f"  [OK] Neutralized manual #btnExtraBall buy click in {target_rel}")


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.51 — 1-in Wood Rails, Edge-to-Edge Metal Bar, Smaller Apron & Always-Visible 3D Switch...")
    patch_cabinet_css()
    patch_renderer_js()
    patch_credit_fed_extra_balls()
    patch_index_html()

    print("\n✅ Updated to v3.9.51! Now run:")
    print('  ./Deploy.sh push "v3.9.51: 1-in wood rails, edge-to-edge metal bar, smaller apron & 3D menu toggle"')


if __name__ == "__main__":
    main()