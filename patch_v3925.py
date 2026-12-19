#!/usr/bin/env python3
"""
v3.9.66 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Upgrades the electromechanical planetary-gear Magic Squares rotation (560ms)
     so the 4 glass panes stay fixed while 4 upright number discs orbit smoothly
     90° CLOCKWISE behind the glass with zero 1-frame snap and a faint backlit
     2x2 square highlight.
  2. Keeps the flush Brushed-Metal Lockdown Bar & "🖥️ 3D ➔ 2D" label intact.
  3. Bumps www/index.html to v3.9.66.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3925.py
  python3 patch_v3925.py && ./Deploy.sh push "v3.9.66: Smooth clockwise planetary-gear number discs behind fixed glass"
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
# 1. CSS: 3D CABINET, LOCKDOWN BAR & CLOCKWISE PLANETARY-GEAR DISCS
# =============================================================================
CABINET_3D_CSS = r'''
/* === v3.9.59 Hide Glass Action Row & v3.9.66 Planetary-Gear Discs === */
/* Mechanical Planetary-Gear Magic Squares Orbiting Discs Behind Fixed Glass */
#bingoGrid {
  position: relative !important;
  overflow: hidden !important;
}
#bingoGrid .bingo-cell.ms-gear-cell-hidden {
  color: transparent !important;
  text-shadow: none !important;
}
.ms-gear-square-halo {
  position: absolute;
  pointer-events: none;
  z-index: 22;
  overflow: hidden;
  border-radius: 10px;
  border: 1.5px solid rgba(253, 224, 71, 0.52);
  background: radial-gradient(circle at 50% 50%, rgba(251, 191, 36, 0.18) 0%, rgba(251, 191, 36, 0.06) 62%, rgba(251, 191, 36, 0) 100%);
  box-shadow: 0 0 16px rgba(251, 191, 36, 0.24), inset 0 0 12px rgba(254, 240, 138, 0.14);
  transition: opacity 0.2s ease;
}
.ms-gear-disc {
  position: absolute;
  top: 0;
  left: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 9999px;
  font-family: 'Oswald', sans-serif;
  font-weight: 800;
  line-height: 1;
  pointer-events: none;
  will-change: transform;
  background: radial-gradient(circle at 38% 32%, rgba(255, 255, 255, 0.14) 0%, rgba(15, 23, 42, 0.42) 72%, rgba(0, 0, 0, 0.55) 100%);
  border: 1px solid rgba(253, 224, 71, 0.34);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.55);
}
#bingoExtraStrip > *.eb-awarded,
#bingoExtraStrip .eb-awarded,
#bingoExtraStrip > *.lamp-amber-lit,
#bingoExtraStrip .lamp-amber-lit {
  background: linear-gradient(180deg, #fef08a 0%, #f59e0b 60%, #b45309 100%) !important;
  color: #1c1917 !important;
  border-color: #fef9c3 !important;
  box-shadow: 0 0 10px rgba(251, 191, 36, 0.88), inset 0 1px 0 rgba(255, 255, 255, 0.65) !important;
  text-shadow: none !important;
  font-weight: 900 !important;
}

/* Completely hide BET / ADVANCE, EXTRA BALL, COLLECT WIN & +10 CREDITS from the Backglass */
#bottomActionRow,
#backglassPanel div:has(> #btnBet),
#backglassPanel div:has(> #btnCollect),
#backglassPanel div:has(> #btnInsertCoin),
#btnBet,
#btnExtraBall,
#btnCollect,
#btnInsertCoin {
  display: none !important;
}

/* Squeezed Top Marquee + Clean Left-Corner Compact 4-Digit Credit Counter */
.marquee-header {
  padding-top: 3px !important;
  padding-bottom: 3px !important;
  min-height: 30px !important;
}
.marquee-header #tableTitle,
.marquee-header h1,
.marquee-header h2 {
  display: none !important;
}
/* Snug symmetrical 4-digit credit counter backplate (no empty right-side gap!) */
#creditCounterBox,
.credit-counter-box,
div:has(> div > .credit-wheel) {
  width: fit-content !important;
  max-width: max-content !important;
  transform: scale(0.84);
  transform-origin: center center;
}
div:has(> .credit-wheel) {
  width: fit-content !important;
  transform: none !important;
}

/* Compact Machine Info Plaque seated cleanly inside the bottom of #backglassPanel in 2D */
#machineInfoPlaque {
  margin-top: 4px;
  padding: 3px 8px;
  border-radius: 6px;
  background: linear-gradient(180deg, rgba(16, 12, 22, 0.88) 0%, rgba(8, 6, 12, 0.94) 100%);
  border: 1px solid rgba(251, 191, 36, 0.35);
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-family: 'Oswald', sans-serif;
  font-size: 10px;
  letter-spacing: 0.08em;
  color: #fde68a;
  flex-shrink: 0;
}
body.view-3d-cabinet #machineInfoPlaque,
body.edit-workbench-open #machineInfoPlaque {
  display: none !important;
}
/* === Exact Table-Sized Backglass + Visible Edge-to-Edge Lockdown Bar in Edit (2D) Mode === */
@media (min-width: 1024px) {
  body.edit-workbench-open main,
  body.edit-workbench-open .cabinet-grid-host {
    width: 100vw !important;
    max-width: 100vw !important;
    grid-template-columns: auto minmax(272px, 294px) auto !important;
    justify-content: center !important;
    gap: 10px !important;
  }
  body.edit-workbench-open #backglassPanel {
    width: calc((100dvh - 70px) * 0.60) !important;
    min-width: 340px !important;
    max-width: 44vw !important;
    opacity: 1 !important;
    overflow-y: auto !important;
  }
  /* Override v3.9.4's max-width: 100% blow-up so the 5x5 Bingo Card & 1X-8X wings stay crisp! */
  body.edit-workbench-open #backglassPanel .bingo-card-sizer {
    max-width: clamp(172px, 26dvh, 236px) !important;
  }
  body.edit-workbench-open #backglassPanel #oddsLeftWing,
  body.edit-workbench-open #backglassPanel #oddsRightWing {
    display: flex !important;
  }
  /* Keep the Brushed-Metal Lockdown Bar visible & playable edge-to-edge at the bottom in Edit Mode! */
  body.edit-workbench-open section:has(#playfieldWrapper) {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: flex-start !important;
    overflow: hidden !important;
    padding: 4px 6px !important;
    gap: 0 !important;
  }
  body.edit-workbench-open #playfieldWrapper {
    flex: 1 1 auto !important;
    min-height: 0 !important;
    height: calc(100% - 34px) !important;
    max-height: calc(100% - 34px) !important;
    width: auto !important;
    max-width: 100% !important;
    aspect-ratio: 468 / 780 !important;
    margin: 0 auto !important;
    border-radius: 10px 10px 2px 2px !important;
  }
  /* High-specificity override beating v3.9.4's hide rule so the Lockdown Bar ALWAYS shows in Edit Mode */
  html body.edit-workbench-open section:has(#playfieldCanvas):has(#playfieldWrapper) > div:not(#playfieldWrapper):not(#tableEditorBar):has(#btnPlunger),
  html body.edit-workbench-open section:has(#playfieldCanvas):has(#playfieldWrapper) > div:not(#playfieldWrapper):not(#tableEditorBar):has(#btnLaunch),
  html body.edit-workbench-open #cabLockdownBar {
    display: flex !important;
  }
}

/* === 2D Playfield: Zero Bottom Bleed & Exact 468/780 Native Ratio (Slim 1-in Wood Side Rails) === */
body:not(.view-3d-cabinet):not(.edit-workbench-open) section:has(#playfieldWrapper) {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  height: 100% !important;
  max-height: 100% !important;
  min-height: 0 !important;
  overflow: hidden !important;
  padding: 4px 6px 4px 6px !important;
  gap: 0 !important;
}
body:not(.view-3d-cabinet):not(.edit-workbench-open) #playfieldWrapper {
  flex: 1 1 auto !important;
  min-height: 0 !important;
  height: calc(100% - 34px) !important;
  max-height: calc(100% - 34px) !important;
  width: auto !important;
  max-width: 100% !important;
  aspect-ratio: 468 / 780 !important;
  margin: 0 auto !important;
  border-radius: 10px 10px 2px 2px !important;
}

/* Always-accessible Top-Left 3D & Fullscreen Controls */
#cab3dTopControls {
  position: absolute;
  top: 6px;
  left: 8px;
  z-index: 45;
  display: flex;
  align-items: center;
  gap: 5px;
  pointer-events: auto;
}
body.edit-workbench-open #cab3dTopControls {
  display: none !important;
}

/* === Roomy Edge-to-Edge Brushed-Metal Front Lockdown Bar in BOTH 2D & 3D Modes === */
section:has(#playfieldWrapper) > div:has(#btnPlunger),
section:has(#playfieldWrapper) > div:has(#btnLaunch) {
  position: relative !important;
  z-index: 40 !important;
  margin-top: -22px !important;
  margin-left: auto !important;
  margin-right: auto !important;
  border-radius: 5px 5px 10px 10px !important;
  padding: 4px 10px !important;
  min-height: 48px !important;
  height: 48px !important;
  flex-shrink: 0 !important;
  box-sizing: border-box !important;
  display: flex !important;
  align-items: center !important;
  justify-content: flex-start !important;
  gap: 8px !important;
  background:
    linear-gradient(180deg, #f5f8fb 0%, #d4dce4 14%, #a2aeb9 48%, #c6d0d9 80%, #6d7883 100%) !important;
  border: 2px solid #3c4650 !important;
  border-top: 2px solid #f8fafc !important;
  box-shadow:
    inset 0 2px 0 rgba(255, 255, 255, 0.85),
    inset 0 -3px 4px rgba(0, 0, 0, 0.48),
    0 -2px 8px rgba(0, 0, 0, 0.48),
    0 4px 12px rgba(0, 0, 0, 0.6) !important;
}

/* Machined Brushed-Metal Embedded Buttons (Nudge ←L ↑UP R→, 1st/2nd/3rd ▲▼, A B C D) */
section:has(#playfieldWrapper) > div:has(#btnPlunger) button:not(#btnPlunger):not(#btnLaunch):not(#btnLockdownStart),
section:has(#playfieldWrapper) > div:has(#btnLaunch) button:not(#btnPlunger):not(#btnLaunch):not(#btnLockdownStart) {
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
section:has(#playfieldWrapper) > div:has(#btnPlunger) button:not(#btnPlunger):not(#btnLaunch):not(#btnLockdownStart):active,
section:has(#playfieldWrapper) > div:has(#btnLaunch) button:not(#btnPlunger):not(#btnLaunch):not(#btnLockdownStart):active {
  transform: translateY(1px) !important;
  box-shadow: inset 0 2px 4px rgba(15, 23, 42, 0.55) !important;
}

/* Classic Glowing Round Arcade START / CREDIT Button on the FAR LEFT of the Lockdown Bar */
#btnLockdownStart {
  flex: 0 0 auto !important;
  order: -2 !important;
  width: 34px !important;
  height: 34px !important;
  min-width: 34px !important;
  padding: 0 !important;
  border-radius: 9999px !important;
  font-family: 'Oswald', sans-serif !important;
  font-size: 8.5px !important;
  font-weight: 900 !important;
  line-height: 1 !important;
  letter-spacing: -0.02em !important;
  color: #f0fdf4 !important;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.88) !important;
  background: radial-gradient(circle at 32% 28%, #86efac 0%, #16a34a 52%, #14532d 100%) !important;
  border: 2.5px solid #e2e8f0 !important;
  box-shadow:
    0 0 0 1.5px #334155,
    inset 0 2px 3px rgba(255, 255, 255, 0.58),
    0 0 8px rgba(34, 197, 94, 0.55),
    0 2px 5px rgba(0, 0, 0, 0.78) !important;
  cursor: pointer !important;
}
#btnLockdownStart:active {
  transform: scale(0.92) !important;
}
#btnLockdownStart:disabled {
  opacity: 0.45 !important;
  filter: grayscale(0.45) !important;
  box-shadow: 0 0 0 1.5px #334155, 0 1px 3px rgba(0, 0, 0, 0.7) !important;
  cursor: not-allowed !important;
}

/* Recessed Metal Socket Housing for 1st/2nd/3rd Line & A B C D — Slightly Off-Center Left (Bingo Only) */
#magicLinesControls,
#magicSquaresControls {
  margin-left: 8px !important;
  margin-right: auto !important;
  background: linear-gradient(180deg, #475569 0%, #1e293b 100%) !important;
  border: 1.5px solid #cbd5e1 !important;
  border-radius: 6px !important;
  padding: 2px 5px !important;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.7), 0 1px 0 rgba(255, 255, 255, 0.5) !important;
}
body.mode-pinball #magicLinesControls,
body.mode-pinball #magicSquaresControls {
  display: none !important;
}

/* Dark Stationary Round Plunger Knob seated inside a Chrome Plunger Cover on the FAR RIGHT */
#btnPlunger,
#btnLaunch {
  flex: 0 0 auto !important;
  margin-left: auto !important;
  width: 36px !important;
  height: 36px !important;
  min-width: 36px !important;
  padding: 0 !important;
  border-radius: 9999px !important;
  font-size: 0 !important;
  color: transparent !important;
  text-shadow: none !important;
  overflow: hidden !important;
  background: radial-gradient(circle at 35% 30%, #4b5563 0%, #1f2937 46%, #030712 100%) !important;
  border: 3px solid #e2e8f0 !important;
  box-shadow:
    0 0 0 2px #334155,
    inset 0 2px 4px rgba(255, 255, 255, 0.28),
    inset 0 -3px 5px rgba(0, 0, 0, 0.9),
    0 3px 6px rgba(0, 0, 0, 0.75) !important;
  cursor: pointer !important;
}
#btnPlunger:active,
#btnLaunch:active {
  transform: scale(0.92) !important;
  box-shadow:
    0 0 0 2px #f59e0b,
    inset 0 3px 6px rgba(0, 0, 0, 0.95) !important;
}

/* === Mode 1: Gentle 11° 3D Tilt (2-Column Side-by-Side) === */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper {
  transform: perspective(1200px) rotateX(11deg) scale(0.96);
  transform-origin: 50% 56%;
  box-shadow: 0 10px 0 #3f210f, 0 14px 0 #241107, 0 24px 36px rgba(0, 0, 0, 0.76);
}
body.view-3d-tilt:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnPlunger),
body.view-3d-tilt:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnLaunch) {
  transform-origin: 50% 0% !important;
  transform: perspective(1200px) rotateX(12deg) !important;
  border-radius: 5px 5px 12px 12px !important;
  box-shadow:
    inset 0 2px 0 rgba(255, 255, 255, 0.9),
    inset 0 -3px 4px rgba(0, 0, 0, 0.45),
    0 2px 0 #8a96a3,
    0 4px 0 #64707d,
    0 6px 0 #3d4650,
    0 8px 0 #222830,
    0 14px 20px rgba(0, 0, 0, 0.72) !important;
}

/* === Mode 2: Full-Screen 3D Arcade Cabinet (Baked-In v3.9.42 Tuned Defaults) === */
:root {
  --cab-tilt: 48deg;
  --cab-ty: 0px;
  --cab-pf-w: 26.2dvh;
  --cab-sx: 1.68;
  --cab-pf-h: 46.5dvh;
  --cab-persp: 128dvh;
  --cab-top-w: 43dvh;
  --cab-glass-h: 51dvh;
}

body.view-3d-cabinet:not(.edit-workbench-open) {
  background: radial-gradient(circle at 50% 34%, #1e162a 0%, #0d0914 68%, #050308 100%) !important;
  overflow: hidden !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) main,
body.view-3d-cabinet:not(.edit-workbench-open) .cabinet-grid-host,
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #backglassPanel) {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  width: 100vw !important;
  max-width: 100vw !important;
  height: 100dvh !important;
  max-height: 100dvh !important;
  padding: 2px 0 0 0 !important;
  margin: 0 !important;
  gap: 0 !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  overflow: hidden !important;
}

/* Backglass Headbox centered straight above the 3D Playfield */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel {
  width: var(--cab-top-w) !important;
  max-width: 94vw !important;
  height: var(--cab-glass-h) !important;
  max-height: var(--cab-glass-h) !important;
  flex: 0 0 auto !important;
  overflow: hidden !important;
  margin: 0 auto !important;
  padding: 4px 6px !important;
  border-radius: 8px 8px 2px 2px !important;
  box-shadow: 0 6px 24px rgba(0, 0, 0, 0.85) !important;
  z-index: 20 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #bingoShowtimePanel {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) .bingo-card-sizer {
  max-width: clamp(172px, 24dvh, 232px) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) .bingo-cell {
  font-size: 0.82rem !important;
}

/* 3D Cabinet Playfield Section (no perspective on parent so fixed Lockdown Bar & Coin Door never trap!) */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) {
  position: relative !important;
  flex: 1 1 auto !important;
  width: 100% !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
  margin: 0 !important;
  overflow: visible !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper {
  position: relative !important;
  width: var(--cab-pf-w) !important;
  height: var(--cab-pf-h) !important;
  max-height: var(--cab-pf-h) !important;
  margin: 0 auto !important;
  transform-origin: 50% 0% !important;
  transform: perspective(var(--cab-persp)) translateY(var(--cab-ty)) rotateX(var(--cab-tilt)) scaleX(var(--cab-sx)) !important;
  border-radius: 6px 6px 14px 14px !important;
  box-shadow:
    0 12px 0 #3f210f,
    0 17px 0 #241107,
    0 28px 46px rgba(0, 0, 0, 0.88) !important;
  z-index: 15 !important;
}

/* 3D Wooden-Side Red Arcade Flipper Buttons (shown only on Pinball tables in 3D Cabinet) */
.cab-side-flipper {
  display: none;
}
body.view-3d-cabinet.mode-pinball:not(.edit-workbench-open) .cab-side-flipper {
  display: block;
  position: absolute;
  bottom: 14%;
  width: 14px;
  height: 36px;
  border-radius: 6px;
  background: radial-gradient(circle at 40% 35%, #fca5a5 0%, #dc2626 55%, #7f1d1d 100%);
  border: 1.5px solid #fef2f2;
  box-shadow: 0 3px 8px rgba(0, 0, 0, 0.78);
  z-index: 30;
  cursor: pointer;
}
#cabSideFlipLeft { left: -10px; }
#cabSideFlipRight { right: -10px; }

/* Fixed Edge-to-Edge 3D Perspective Brushed-Metal Lockdown Bar in 3D Cabinet */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnPlunger),
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnLaunch) {
  position: fixed !important;
  left: 50% !important;
  bottom: 22px !important;
  transform-origin: 50% 0% !important;
  transform: translateX(-50%) perspective(880px) rotateX(20deg) !important;
  width: min(95vw, calc(var(--cab-pf-w) * var(--cab-sx) * 1.48)) !important;
  min-width: 440px !important;
  height: 54px !important;
  min-height: 54px !important;
  padding: 5px 14px !important;
  border-radius: 7px 7px 14px 14px !important;
  border-top: 2.5px solid #ffffff !important;
  border-bottom: 2px solid #2b333c !important;
  background:
    linear-gradient(180deg, #ffffff 0%, #e4ebf2 12%, #bcc7d2 36%, #94a1ae 62%, #c8d2dc 84%, #6a7682 100%) !important;
  box-shadow:
    inset 0 2px 1px rgba(255, 255, 255, 0.94),
    inset 0 -4px 6px rgba(15, 23, 42, 0.42),
    0 2px 0 #94a1ae,
    0 5px 0 #6e7b88,
    0 8px 0 #48525d,
    0 11px 0 #262c33,
    0 18px 30px rgba(0, 0, 0, 0.9) !important;
  z-index: 65 !important;
  margin: 0 !important;
}

/* Raised 3D keycap depth on Lockdown Bar buttons while in 3D Cabinet mode */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnPlunger) button:not(#btnPlunger):not(#btnLaunch):not(#btnLockdownStart),
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:has(#btnLaunch) button:not(#btnPlunger):not(#btnLaunch):not(#btnLockdownStart) {
  box-shadow:
    inset 0 1px 0 rgba(255, 255, 255, 0.92),
    0 3px 0 #334155,
    0 5px 0 #0f172a,
    0 6px 8px rgba(0, 0, 0, 0.6) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #btnLockdownStart {
  box-shadow:
    0 0 0 1.5px #334155,
    inset 0 2px 3px rgba(255, 255, 255, 0.65),
    0 0 10px rgba(34, 197, 94, 0.65),
    0 3px 0 #14532d,
    0 5px 8px rgba(0, 0, 0, 0.82) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #btnPlunger,
body.view-3d-cabinet:not(.edit-workbench-open) #btnLaunch {
  box-shadow:
    0 0 0 2px #334155,
    inset 0 2px 4px rgba(255, 255, 255, 0.34),
    inset 0 -3px 5px rgba(0, 0, 0, 0.92),
    0 3px 0 #1e293b,
    0 6px 10px rgba(0, 0, 0, 0.85) !important;
}

/* Coin Door strip hidden (START is on Lockdown Bar; +10 CREDITS & COLLECT WIN are in ☰ MENU) */
#cabApronCoinPad {
  display: none !important;
}

/* Flat Top-Left Portaled 3D Bar when in 3D Cabinet */
body.view-3d-cabinet:not(.edit-workbench-open) #cab3dTopControls {
  position: fixed !important;
  top: 8px !important;
  left: 10px !important;
  z-index: 95 !important;
}

/* Floating Live 3D Cabinet Tuner Panel (Hidden unless toggled from ☰ MENU in 3D Cabinet!) */
#cab3dTuner {
  display: none;
}
body.view-3d-cabinet.tuner-open:not(.edit-workbench-open) #cab3dTuner {
  display: flex;
  flex-direction: column;
  gap: 5px;
  position: fixed;
  top: 10px;
  right: 10px;
  width: 236px;
  z-index: 120;
  padding: 8px 10px;
  border-radius: 10px;
  background: rgba(12, 9, 18, 0.94);
  border: 1.5px solid rgba(251, 191, 36, 0.72);
  box-shadow: 0 14px 36px rgba(0, 0, 0, 0.88);
  color: #f8fafc;
  font-family: 'Oswald', sans-serif;
}
#cab3dTuner .tune-row {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
#cab3dTuner .tune-head {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  letter-spacing: 0.05em;
  color: #fde68a;
}
#cab3dTuner .tune-ctrl {
  display: flex;
  align-items: center;
  gap: 4px;
}
#cab3dTuner input[type="range"] {
  flex: 1;
  accent-color: #f59e0b;
  height: 14px;
}
#cab3dTuner .tune-step {
  background: #1f2937;
  color: #fde68a;
  border: 1px solid rgba(251, 191, 36, 0.45);
  border-radius: 4px;
  padding: 0 5px;
  font-size: 10px;
  line-height: 16px;
  cursor: pointer;
}
#cab3dTuner .tune-step:hover {
  background: #374151;
}
'''


def _verify_css_braces(css_text: str) -> bool:
    """Verify balanced { and } outside comments/strings so a clipped CSS rule is never written."""
    clean = re.sub(r"/\*[\s\S]*?\*/", "", css_text)
    depth = 0
    for ch in clean:
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth < 0:
                return False
    return depth == 0


def patch_cabinet_css() -> None:
    """Install/refresh v3.9.63 CSS in www/css/cabinet.css with brace-balance verification."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    # Cleanly strip any prior v3.9.24..v3.9.63 3D CSS block before appending
    for marker in [
        "/* === v3.9.59 Hide Glass Action Row",
        "/* === v3.9.58 Credit-Fed Extra Ball",
        "/* === v3.9.57 Credit-Fed Extra Ball",
        "/* === v3.9.56 Locked Edit Size",
        "/* === v3.9.55 Exact Table-Sized Edit Glass",
        "/* === v3.9.54 Full-Size Edit Glass",
        "/* === v3.9.53 Authentic Lockdown Bar",
        "/* === v3.9.52 Fix 2D Bottom Bleed",
        "/* === v3.9.51 1-in Wood Rails",
        "/* === v3.9.50",
        "/* === v3.9.49",
        "/* === v3.9.48",
        "/* === v3.9.47",
        "/* === v3.9.46",
        "/* === v3.9.45",
        "/* === v3.9.44",
        "/* === v3.9.43",
        "/* === v3.9.42",
        "/* === v3.9.41",
        "/* === v3.9.40",
        "/* === v3.9.39",
        "/* === v3.9.38",
        "/* === v3.9.37",
        "/* === v3.9.36",
        "/* === v3.9.35",
        "/* === v3.9.34",
        "/* === v3.9.33",
        "/* === v3.9.32",
        "/* === v3.9.31",
        "/* === v3.9.30",
        "/* === v3.9.25",
        "/* === v3.9.24 GPU Fake-3D",
    ]:
        if marker in css:
            css = css[:css.index(marker)].rstrip()

    css = css.rstrip() + "\n\n" + CABINET_3D_CSS.lstrip("\n")
    if not _verify_css_braces(css):
        print("  [ERROR] cabinet.css failed CSS brace-balance verification! Aborting write.", file=sys.stderr)
        sys.exit(1)
    write_text(rel, css)
    print("  [OK] Updated & verified v3.9.66 3D Cabinet + Clockwise Planetary-Gear Discs CSS in cabinet.css")


# =============================================================================
# 2. RENDERER.JS: UNTRANSFORMED 3D RESIZE, SHARP 3D DPR & COMPACT APRON DECALS
# =============================================================================
def patch_renderer_js() -> None:
    """Fix 3D canvas resize (no extra side wood), sharp 3D DPR & compact apron decals in renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Measure untransformed clientWidth x clientHeight in 3D view & exclude edit-workbench-open
    old_rect = "    const rect = canvas.parentElement.getBoundingClientRect();"
    new_rect = (
        "    const is3dView = (document.body.classList.contains('view-3d-cabinet') || document.body.classList.contains('view-3d-tilt'))\n"
        "      && !document.body.classList.contains('edit-workbench-open');\n"
        "    const rect = is3dView\n"
        "      ? { width: canvas.parentElement.clientWidth, height: canvas.parentElement.clientHeight }\n"
        "      : canvas.parentElement.getBoundingClientRect();"
    )
    if old_rect in code:
        code = code.replace(old_rect, new_rect, 1)
        print("  [OK] Updated renderer.js resize() to measure untransformed clientWidth/Height in 3D")
    elif "const is3dView = document.body.classList.contains('view-3d-cabinet')" in code:
        code = code.replace(
            "const is3dView = document.body.classList.contains('view-3d-cabinet') || document.body.classList.contains('view-3d-tilt');",
            "const is3dView = (document.body.classList.contains('view-3d-cabinet') || document.body.classList.contains('view-3d-tilt')) && !document.body.classList.contains('edit-workbench-open');",
            1,
        )
        print("  [OK] Excluded edit-workbench-open from is3dView in renderer.js")

    # 2. Supersample 3D Cabinet DPR up to 3.0 for razor-sharp tilted text & artwork
    old_dpr = "    const dpr = Math.min(window.devicePixelRatio || 1, isTouchDev ? 1.5 : 2);"
    new_dpr = (
        "    const isCab3D = document.body.classList.contains('view-3d-cabinet') && !document.body.classList.contains('edit-workbench-open');\n"
        "    const dpr = isCab3D\n"
        "      ? Math.min(Math.max((window.devicePixelRatio || 1) * 1.75, 2.25), 3.0)\n"
        "      : Math.min(window.devicePixelRatio || 1, isTouchDev ? 1.5 : 2);"
    )
    if old_dpr in code and "const isCab3D =" not in code:
        code = code.replace(old_dpr, new_dpr, 1)
        print("  [OK] Enabled sharp 3D Cabinet supersampled DPR in renderer.js")

    # 3. Shrink oversized white apron help cards down into compact retro decals
    old_card_loop = "    for (const card of (g.apronCards || physics.apronCards || [])) {"
    if old_card_loop in code and "v3.9.52 Compact Apron Decal" not in code:
        compact_card_prefix = (
            old_card_loop + "\n"
            "      // v3.9.52 Compact Apron Decal scaling so cards sit cleanly above the Lockdown Bar\n"
            "      const __decalScale = 0.72;\n"
            "      const __cxCard = card.x + (card.w || 120) * 0.5;\n"
            "      const __cyCard = card.y + (card.h || 60) * 0.42;\n"
            "      ctx.save();\n"
            "      ctx.translate(__cxCard, __cyCard);\n"
            "      ctx.scale(__decalScale, __decalScale);\n"
            "      ctx.translate(-__cxCard, -__cyCard);\n"
        )
        # Find the matching ctx.restore() at end of the apronCards loop cleanly
        loop_idx = code.find(old_card_loop)
        end_loop_idx = code.find("\n    }", loop_idx)
        if end_loop_idx != -1:
            code = (
                code[:loop_idx]
                + compact_card_prefix
                + code[loop_idx + len(old_card_loop):end_loop_idx]
                + "\n      ctx.restore();"
                + code[end_loop_idx:]
            )
            print("  [OK] Compacted apron help cards into sleek low-profile retro decals in renderer.js")

    write_text(rel, code)


# =============================================================================
# 2B. PHYSICS.JS: ONE-WAY BOUNCING UPPER-RIGHT GATE SPRING DOOR
# =============================================================================
GATE_SPRING_BOUNCE_JS = r'''        // === v3.9.61 START Upper-Right Gate Spring Door Bounce ===
        // One-way gate spring from arch housing (410, 100.5) to tip (395.5, 113.5):
        // balls exit the shooter lane freely, but bounce crisply off the spring from the playfield side!
        if (!ball.inLane) {
          const gx1 = 410.0, gy1 = 100.5;
          const gx2 = 395.5, gy2 = 113.5;
          const gvx = gx2 - gx1;
          const gvy = gy2 - gy1;
          const gLenSq = gvx * gvx + gvy * gvy;
          let gt = ((ball.x - gx1) * gvx + (ball.y - gy1) * gvy) / gLenSq;
          gt = Math.max(0, Math.min(1, gt));
          const gqx = gx1 + gt * gvx;
          const gqy = gy1 + gt * gvy;
          const gdx = ball.x - gqx;
          const gdy = ball.y - gqy;
          const gDist = Math.hypot(gdx, gdy);
          const gMinD = g.BALL_R + 3.2;
          if (gDist < gMinD && gDist > 0.001) {
            // Normal pointing toward the playfield side (up-left: ~(-0.667, -0.744))
            const gLen = Math.sqrt(gLenSq);
            const pnx = -gvy / gLen;
            const pny = gvx / gLen;
            const side = gdx * pnx + gdy * pny;
            const dot = ball.vx * pnx + ball.vy * pny;
            // Only bounce when ball approaches from the playfield side (never blocks shooter-lane exit!)
            if (side >= -3.5 && dot < 0) {
              ball.x = gqx + pnx * (gMinD + 0.5);
              ball.y = gqy + pny * (gMinD + 0.5);
              ball.vx -= 1.84 * dot * pnx;
              ball.vy -= 1.84 * dot * pny;
              if (typeof gateSpringAnim !== 'undefined') gateSpringAnim = 1.0;
              if (Math.abs(dot) > 0.5 && audio && audio.playPostThud) {
                audio.playPostThud(Math.min(0.95, Math.abs(dot) / 6));
              }
            }
          }
        }
        // === v3.9.61 END Upper-Right Gate Spring Door Bounce ===
'''


def patch_physics_js() -> None:
    """Make the upper-right arch gate spring door a real one-way bouncing spring in physics.js."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # Strip any prior v3.9.61 block for idempotency
    code = re.sub(
        r"\n?[ \t]*// === v3\.9\.61 START Upper-Right Gate Spring Door Bounce ===[\s\S]*?"
        r"// === v3\.9\.61 END Upper-Right Gate Spring Door Bounce ===\n?",
        "\n",
        code,
    )

    anchor = "        // v3.9.11 Moldable 1/2/3-Target Standup Banks"
    if anchor in code:
        code = code.replace(anchor, GATE_SPRING_BOUNCE_JS + "\n" + anchor, 1)
        print("  [OK] Added one-way bouncing upper-right gate spring door physics in physics.js")
    else:
        fallback = "        // v3.9.10 Standup Targets live collision"
        if fallback in code:
            code = code.replace(fallback, GATE_SPRING_BOUNCE_JS + "\n" + fallback, 1)
            print("  [OK] Added one-way bouncing upper-right gate spring door physics in physics.js")
        else:
            print("  [ERROR] Could not locate standupTargets collision anchor in physics.js", file=sys.stderr)
            sys.exit(1)

    if not _verify_js_delimiters(code):
        print("  [ERROR] physics.js failed JS delimiter verification! Aborting write.", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


# =============================================================================
# 3. CREDIT-FED ASCENDING EXTRA BALLS (1ST -> 2ND -> 3RD) IN BACKGLASS.JS
# =============================================================================
def _detect_extra_ball_lamp_ids(html: str) -> list[str]:
    """Extract the exact 3 Extra Ball lamp IDs inside #bingoExtraStrip from www/index.html."""
    strip_idx = html.find('id="bingoExtraStrip"')
    if strip_idx != -1:
        chunk = html[strip_idx:strip_idx + 1200]
        ids = [i for i in re.findall(r'\bid="([^"]+)"', chunk) if i != "bingoExtraStrip"]
        if len(ids) >= 3:
            return ids[:3]
    return ["lampExtra1", "lampExtra2", "lampExtra3"]


def patch_credit_fed_extra_balls() -> None:
    """Wire flashing Extra Ball lamps & pre-Ball-1 ascending Extra Ball awards directly into handleBetAdvance()."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)
    html = read_text("index.html")
    eb_ids = _detect_extra_ball_lamp_ids(html)
    print(f"  [INFO] Detected #bingoExtraStrip lamp IDs: {eb_ids}")

    # 1. Strip any prior v3.9.45 / v3.9.48 / v3.9.57 / v3.9.58 Extra Ball blocks cleanly for idempotency
    code = re.sub(
        r"\n?\s*// === v3\.9\.57 START Credit-Fed Extra Ball Helper ===[\s\S]*?"
        r"// === v3\.9\.57 END Credit-Fed Extra Ball Helper ===\n?",
        "\n",
        code,
    )
    code = re.sub(
        r"\n?\s*// === v3\.9\.57 START Pre-Ball-1 Extra Ball ===[\s\S]*?"
        r"// === v3\.9\.57 END Pre-Ball-1 Extra Ball ===\n?",
        "\n",
        code,
    )
    code = re.sub(
        r"\n?\s*// v3\.9\.58 Pre-Ball-1 Extra Ball Pool\n[^\n]*\n[^\n]*\n?",
        "\n",
        code,
    )
    # Strip ONLY the extraBall branch without ever removing spot10's preceding closing '}'
    code = re.sub(
        r"\s*else if \(pick === 'extraBall'\) \{[\s\S]*?// END v3\.9\.58 extraBall",
        "",
        code,
    )
    code = re.sub(
        r"\n?\s*// v3\.9\.48 Ascending Credit-Fed Extra Ball[\s\S]*?// END v3\.9\.48 Extra Ball\n?",
        "\n",
        code,
    )
    code = re.sub(
        r"\n?\s*// v3\.9\.45 Ascending Credit-Fed Extra Ball[\s\S]*?setStatus\([^\n]*EXTRA BALL LIT[^\n]*\);\s*\}\s*\}\s*\}\n?",
        "\n",
        code,
    )
    code = code.replace("\n    syncCreditFedExtraBallLamps();", "")
    code = code.replace("\n    maybeAwardCreditFedExtraBall();", "")
    code = code.replace(
        "const scanPool = [...BET_SCAN_IDS, 'lampExtra1', 'lampExtra2', 'lampExtra3'];",
        "const scanPool = [...BET_SCAN_IDS];",
    )

    # 2. Guarantee the exact 3 Extra Ball lamp IDs are inside RANDOM_FEATURE_IDS too
    rf_re = re.compile(r"(const\s+RANDOM_FEATURE_IDS\s*=\s*\[)([\s\S]*?)(\];)")
    rf_m = rf_re.search(code)
    if rf_m:
        body = rf_m.group(2)
        existing = re.findall(r"['\"]([^'\"]+)['\"]", body)
        changed_rf = False
        for eid in eb_ids:
            if eid not in existing:
                existing.append(eid)
                changed_rf = True
        if changed_rf:
            new_rf = rf_m.group(1) + ", ".join(f"'{x}'" for x in existing) + rf_m.group(3)
            code = code[:rf_m.start()] + new_rf + code[rf_m.end():]
            print(f"  [OK] Added {eb_ids} to RANDOM_FEATURE_IDS in backglass.js")

    # 3. Add 'extraBall' into handleBetAdvance()'s live upgrades pool (can hit at ANY time in ascending order!)
    pool_anchor = "if (!state.spot10Lit) upgrades.push('spot10');"
    if pool_anchor in code:
        pool_addon = (
            pool_anchor + "\n"
            "      // v3.9.58 Pre-Ball-1 Extra Ball Pool\n"
            "      const maxEB = table.features?.extraBallsMax ?? 3;\n"
            "      if ((state.extraBallsAwarded || 0) < maxEB) upgrades.push('extraBall');"
        )
        code = code.replace(pool_anchor, pool_addon, 1)
        print("  [OK] Added 'extraBall' directly into handleBetAdvance() upgrades pool in backglass.js")
    else:
        print("  [ERROR] Could not locate upgrades pool in handleBetAdvance() in backglass.js", file=sys.stderr)
        sys.exit(1)

    # 4. Handle pick === 'extraBall' inside commitAward() (ascending 1ST -> 2ND -> 3RD, +1 ball before Ball 1!)
    commit_anchor = "setStatus('★ SPOTS 10 LIT! ROLL OVER RIGHT STAR TO SPOT #10 FREE!');"
    commit_idx = code.find(commit_anchor)
    if commit_idx != -1:
        after_anchor = commit_idx + len(commit_anchor)
        # Self-heal if v3.9.59 previously stripped spot10's closing brace
        if not code[after_anchor:].lstrip().startswith("}"):
            code = code[:after_anchor] + "\n        }" + code[after_anchor:]
            print("  [OK] Repaired missing closing brace after spot10 branch in backglass.js")
        close_brace_idx = code.find("}", after_anchor)
        if close_brace_idx != -1:
            eb_branch = (
                " else if (pick === 'extraBall') {\n"
                "          const baseBalls = table.features?.ballsPerGame || 5;\n"
                "          state.extraBallsAwarded = Math.min(3, (state.extraBallsAwarded || 0) + 1);\n"
                "          state.ballsRemaining = baseBalls + state.extraBallsAwarded;\n"
                "          const ord = state.extraBallsAwarded === 1 ? '1ST' : (state.extraBallsAwarded === 2 ? '2ND' : '3RD');\n"
                "          awardLampIds = [`lampExtra${state.extraBallsAwarded}`];\n"
                "          dingPitch = 1.14 + state.extraBallsAwarded * 0.08;\n"
                "          setStatus(`★ ${ord} EXTRA BALL LIT! (${state.ballsRemaining} BALLS READY BEFORE BALL 1)`);\n"
                "        } // END v3.9.58 extraBall"
            )
            code = code[:close_brace_idx + 1] + eb_branch + code[close_brace_idx + 1:]
            print("  [OK] Wired ascending 1ST->2ND->3RD Extra Ball commitAward() branch in backglass.js")
        else:
            print("  [ERROR] Could not locate closing brace of spot10 branch in backglass.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [ERROR] Could not locate spot10 commitAward() branch in backglass.js", file=sys.stderr)
        sys.exit(1)

    # 5. Include lampExtra1..3 in handleBetAdvance()'s scanPool so they visibly flash on every credit fed!
    scan_anchor = "const scanPool = [...BET_SCAN_IDS];"
    if scan_anchor in code:
        eb_ids_js = ", ".join(f"'{x}'" for x in eb_ids)
        code = code.replace(
            scan_anchor,
            f"const scanPool = [...BET_SCAN_IDS, {eb_ids_js}];",
            1,
        )
        print(f"  [OK] Added {eb_ids} to handleBetAdvance() scanPool for relay-step flashing")

    # 6. Re-enable START (btnBet) whenever a game ends by ANY means (all balls played, EXTRA_OR_COLLECT, GAME_OVER, or TILT)
    old_pinball_dis = "btnBet.disabled = state.countingBonus;"
    new_pinball_dis = "btnBet.disabled = !state.tilted && state.countingBonus;"
    if old_pinball_dis in code:
        code = code.replace(old_pinball_dis, new_pinball_dis, 1)

    old_bingo_btn = (
        "    const btnBet = document.getElementById('btnBet');\n"
        "    btnBet.textContent = state.phase === 'EXTRA_OR_COLLECT' ? 'NEW GAME (1 CR)' : 'BET / ADVANCE (1 CR)';\n"
        "    btnBet.disabled = state.phase === 'PLAYING' || state.phase === 'PAYING';"
    )
    new_bingo_btn = (
        "    const btnBet = document.getElementById('btnBet');\n"
        "    const isGameEnded = Boolean(\n"
        "      state.tilted ||\n"
        "      state.phase === 'EXTRA_OR_COLLECT' ||\n"
        "      state.phase === 'GAME_OVER' ||\n"
        "      (state.ballsRemaining <= 0 && !physics.ball?.active)\n"
        "    );\n"
        "    btnBet.textContent = isGameEnded ? 'NEW GAME (1 CR)' : 'BET / ADVANCE (1 CR)';\n"
        "    btnBet.disabled = state.phase === 'PAYING' || (!isGameEnded && state.phase === 'PLAYING');"
    )
    if old_bingo_btn in code:
        code = code.replace(old_bingo_btn, new_bingo_btn, 1)
        print("  [OK] Fixed btnBet/START to re-enable on game end (all balls or TILT) in updateUI()")
    elif "const isGameEnded = Boolean(" in code:
        print("  [OK] updateUI() already re-enables btnBet/START on game end or TILT")
    else:
        print("  [WARN] Could not locate bingo btnBet.disabled block in updateUI()", file=sys.stderr)

    old_handle_end = (
        "    if (state.phase === 'EXTRA_OR_COLLECT') {\n"
        "      if (state.currentWin > 0) {\n"
        "        collectWin(true);\n"
        "        return;\n"
        "      }\n"
        "      onStartNewGame(true);\n"
        "      return;\n"
        "    }"
    )
    new_handle_end = (
        "    const isGameEndedNow = Boolean(\n"
        "      state.tilted ||\n"
        "      state.phase === 'EXTRA_OR_COLLECT' ||\n"
        "      state.phase === 'GAME_OVER' ||\n"
        "      (state.ballsRemaining <= 0 && !physics.ball?.active)\n"
        "    );\n"
        "    if (isGameEndedNow) {\n"
        "      if (state.currentWin > 0 && !state.tilted) {\n"
        "        collectWin(true);\n"
        "        return;\n"
        "      }\n"
        "      onStartNewGame(true);\n"
        "      return;\n"
        "    }"
    )
    if old_handle_end in code:
        code = code.replace(old_handle_end, new_handle_end, 1)
        print("  [OK] Updated handleBetAdvance() so START launches a new game after all balls or TILT")
    elif "const isGameEndedNow = Boolean(" in code:
        print("  [OK] handleBetAdvance() already handles new game after all balls or TILT")
    else:
        print("  [WARN] Could not locate EXTRA_OR_COLLECT check in handleBetAdvance()", file=sys.stderr)

    # 7. Replace "BET / ADVANCE" with "Start" in Backglass status text & formatStatusText()
    if "replace(/BET\\s*\\/\\s*ADVANCE/gi, 'START')" not in code:
        old_fmt = "const s = String(raw || '').trim();"
        new_fmt = "const s = String(raw || '').trim().replace(/BET\\s*\\/\\s*ADVANCE/gi, 'START');"
        if old_fmt in code:
            code = code.replace(old_fmt, new_fmt, 1)
        code = code.replace(
            "'magic': 'Magic',",
            "'magic': 'Magic', 'start': 'Start',",
            1,
        )
    code = re.sub(r"BET\s*/\s*ADVANCE\s*\(1\s*CR\)", "START (1 CR)", code, flags=re.IGNORECASE)
    code = re.sub(r"BET\s*/\s*ADVANCE", "START", code, flags=re.IGNORECASE)
    print("  [OK] Replaced 'BET / ADVANCE' glass messages with 'Start' in backglass.js")

    if not _verify_js_delimiters(code):
        print("  [ERROR] backglass.js failed JS delimiter verification! Aborting write.", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


# =============================================================================
# 4. HTML + SELF-CONTAINED 3D CABINET, LOCKDOWN BAR & LIVE TUNER SCRIPT
# =============================================================================
CAB_3D_TOP_CONTROLS_HTML = r'''
        <div id="cab3dTopControls">
          <button type="button" id="btnToggle3DView" title="Cycle View: 2D / 3D Tilt / 3D Cabinet"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 shadow-md hover:brightness-105 active:translate-y-px">
            📐 3D: OFF
          </button>
          <button type="button" id="btnCabFullscreen" title="Toggle Fullscreen Cabinet"
            class="px-1.5 py-1 rounded-md bg-stone-900/90 text-amber-200 font-bold text-[11px] leading-none border border-amber-400/60 shadow-md hover:brightness-125">
            ⛶
          </button>
        </div>'''

CAB_SIDE_FLIPPERS_HTML = r'''
        <button type="button" id="cabSideFlipLeft" class="cab-side-flipper" title="Left Flipper" aria-label="Left Flipper"></button>
        <button type="button" id="cabSideFlipRight" class="cab-side-flipper" title="Right Flipper" aria-label="Right Flipper"></button>'''

CAB_OVERLAYS_AND_SCRIPT_HTML = r'''
  <!-- v3.9.53 Vintage Front Coin Door Strip (3D Cabinet) -->
  <div id="cabApronCoinPad" aria-label="Cabinet Coin Door">
    <span class="cab-coin-slot" aria-hidden="true"></span>
  </div>

  <!-- v3.9.53 Live 3D Cabinet Tuner (Opened from ☰ MENU in 3D Cabinet Mode) -->
  <div id="cab3dTuner" aria-label="3D Cabinet Live Tuner">
    <div style="display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid rgba(251,191,36,0.35);padding-bottom:4px;margin-bottom:2px;">
      <span style="font-size:11px;font-weight:900;color:#fcd34d;letter-spacing:0.08em;">🎛️ 3D CABINET TUNER</span>
      <button type="button" id="btnCloseCabTuner" style="background:#7f1d1d;color:#fff;border:1px solid #fca5a5;border-radius:4px;padding:0 6px;font-size:10px;cursor:pointer;">✕</button>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>TILT ANGLE</span><span id="valTilt">48°</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="tilt" data-d="-1">◀</button>
        <input type="range" id="rngTilt" min="0" max="58" step="1" value="48" />
        <button type="button" class="tune-step" data-step="tilt" data-d="1">▶</button>
      </div>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>SLIDE TABLE UP / DOWN</span><span id="valTy">0px</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="ty" data-d="-4">◀</button>
        <input type="range" id="rngTy" min="-120" max="160" step="2" value="0" />
        <button type="button" class="tune-step" data-step="ty" data-d="4">▶</button>
      </div>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>WOOD BORDER WIDTH</span><span id="valPfW">26.2vh</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="pfW" data-d="-0.4">◀</button>
        <input type="range" id="rngPfW" min="18" max="60" step="0.2" value="26.2" />
        <button type="button" class="tune-step" data-step="pfW" data-d="0.4">▶</button>
      </div>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>EXPAND FIELD (LEFT/RIGHT)</span><span id="valSx">1.68x</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="sx" data-d="-0.02">◀</button>
        <input type="range" id="rngSx" min="0.80" max="1.90" step="0.02" value="1.68" />
        <button type="button" class="tune-step" data-step="sx" data-d="0.02">▶</button>
      </div>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>TABLE HEIGHT</span><span id="valPfH">46.5vh</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="pfH" data-d="-0.5">◀</button>
        <input type="range" id="rngPfH" min="30" max="72" step="0.5" value="46.5" />
        <button type="button" class="tune-step" data-step="pfH" data-d="0.5">▶</button>
      </div>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>3D BOTTOM FLARE</span><span id="valPersp">128vh</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="persp" data-d="-4">◀</button>
        <input type="range" id="rngPersp" min="45" max="160" step="2" value="128" />
        <button type="button" class="tune-step" data-step="persp" data-d="4">▶</button>
      </div>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>BACKGLASS WIDTH</span><span id="valTopW">43.0vh</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="topW" data-d="-1">◀</button>
        <input type="range" id="rngTopW" min="25" max="75" step="0.5" value="43" />
        <button type="button" class="tune-step" data-step="topW" data-d="1">▶</button>
      </div>
    </div>

    <div class="tune-row">
      <div class="tune-head"><span>SHOW MORE GLASS (HEIGHT)</span><span id="valGlassH">51vh</span></div>
      <div class="tune-ctrl">
        <button type="button" class="tune-step" data-step="glassH" data-d="-1">◀</button>
        <input type="range" id="rngGlassH" min="18" max="62" step="1" value="51" />
        <button type="button" class="tune-step" data-step="glassH" data-d="1">▶</button>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:4px;margin-top:4px;">
      <button type="button" id="btnTuneRegister" style="background:#f59e0b;color:#111827;border:none;border-radius:5px;padding:3px;font-size:10px;font-weight:900;cursor:pointer;">💾 SAVE</button>
      <button type="button" id="btnTuneCopy" style="background:#0284c7;color:#fff;border:none;border-radius:5px;padding:3px;font-size:10px;font-weight:900;cursor:pointer;">📋 COPY</button>
      <button type="button" id="btnTuneReset" style="background:#374151;color:#fff;border:none;border-radius:5px;padding:3px;font-size:10px;font-weight:900;cursor:pointer;">↺ RESET</button>
    </div>
  </div>

  <!-- v3.9.53 Persistent 3D Tilt / Full-Screen 3D Cabinet / Authentic Lockdown Bar Sync -->
  <script id="view3dToggleScript">
    (function () {
      const STORAGE_KEY = 'bingoPinball_view3d_v1';
      const TUNE_KEY = 'bingoPinball_cab3dTune_v4';
      const DEFAULTS = {
        tilt: 48,
        ty: 0,
        pfW: 26.2,
        sx: 1.68,
        pfH: 46.5,
        persp: 128,
        topW: 43,
        glassH: 51
      };
      const MODES = [
        { id: 'off', label: '📐 3D: OFF', cls: null },
        { id: 'tilt', label: '📐 3D: TILT', cls: 'view-3d-tilt' },
        { id: 'cabinet', label: '🖥️ 3D ➔ 2D', cls: 'view-3d-cabinet' }
      ];

      let tuneState = { ...DEFAULTS };
      let syncBusy = false;
      let lastSyncSig = '';
      let coinOrigParent = null;
      let coinOrigNext = null;
      let topCtrlOrigParent = null;
      let topCtrlOrigNext = null;

      function loadTuneState() {
        try {
          const raw = localStorage.getItem(TUNE_KEY);
          if (raw) {
            const parsed = JSON.parse(raw);
            if (parsed && typeof parsed === 'object') {
              tuneState = { ...DEFAULTS, ...parsed };
            }
          }
        } catch (_) {}
      }

      function saveTuneState() {
        try {
          localStorage.setItem(TUNE_KEY, JSON.stringify(tuneState));
        } catch (_) {}
      }

      function applyTuneVars() {
        const root = document.documentElement;
        root.style.setProperty('--cab-tilt', `${tuneState.tilt}deg`);
        root.style.setProperty('--cab-ty', `${tuneState.ty}px`);
        root.style.setProperty('--cab-pf-w', `${tuneState.pfW}dvh`);
        root.style.setProperty('--cab-sx', String(tuneState.sx));
        root.style.setProperty('--cab-pf-h', `${tuneState.pfH}dvh`);
        root.style.setProperty('--cab-persp', `${tuneState.persp}dvh`);
        root.style.setProperty('--cab-top-w', `${tuneState.topW}dvh`);
        root.style.setProperty('--cab-glass-h', `${tuneState.glassH}dvh`);

        const setTxt = (id, v) => {
          const el = document.getElementById(id);
          if (el) el.textContent = v;
        };
        const setVal = (id, v) => {
          const el = document.getElementById(id);
          if (el) el.value = String(v);
        };
        setTxt('valTilt', `${tuneState.tilt}°`); setVal('rngTilt', tuneState.tilt);
        setTxt('valTy', `${tuneState.ty}px`); setVal('rngTy', tuneState.ty);
        setTxt('valPfW', `${Number(tuneState.pfW).toFixed(1)}vh`); setVal('rngPfW', tuneState.pfW);
        setTxt('valSx', `${Number(tuneState.sx).toFixed(2)}x`); setVal('rngSx', tuneState.sx);
        setTxt('valPfH', `${Number(tuneState.pfH).toFixed(1)}vh`); setVal('rngPfH', tuneState.pfH);
        setTxt('valPersp', `${tuneState.persp}vh`); setVal('rngPersp', tuneState.persp);
        setTxt('valTopW', `${Number(tuneState.topW).toFixed(1)}vh`); setVal('rngTopW', tuneState.topW);
        setTxt('valGlassH', `${tuneState.glassH}vh`); setVal('rngGlassH', tuneState.glassH);
      }

      function triggerCanvasResize() {
        window.dispatchEvent(new Event('resize'));
        setTimeout(() => window.dispatchEvent(new Event('resize')), 120);
        setTimeout(() => window.dispatchEvent(new Event('resize')), 380);
      }

      function findTestButton() {
        const byId = document.getElementById('btnTestMode') || document.getElementById('btnGlassOff');
        if (byId) return byId;
        const dd = document.getElementById('cabMenuDropdown');
        if (!dd) return null;
        return Array.from(dd.querySelectorAll('button')).find(b => /TEST|GLASS/i.test(b.textContent || '')) || null;
      }

      // Smart lookup for real Backglass action buttons (works regardless of exact DOM ID)
      function findActionBtn(preferredIds, textRegex, fallbackIndex = -1) {
        for (const id of preferredIds) {
          const el = document.getElementById(id);
          if (el) return el;
        }
        const row = document.getElementById('bottomActionRow');
        if (row) {
          const btns = Array.from(row.querySelectorAll('button'));
          const byText = btns.find(b => textRegex.test(b.textContent || ''));
          if (byText) return byText;
          if (fallbackIndex >= 0 && btns[fallbackIndex]) return btns[fallbackIndex];
        }
        return null;
      }

      function getRealStartBtn() {
        return findActionBtn(
          ['btnBet', 'btnStart', 'btnStartGame', 'btnNewGame', 'btnAdvance'],
          /BET|ADVANCE|NEW\s*GAME|START/i,
          0
        );
      }

      function getRealCollectBtn() {
        return findActionBtn(
          ['btnCollect', 'btnCollectWin'],
          /COLLECT/i
        );
      }

      function getRealInsertCoinBtn() {
        return findActionBtn(
          ['btnInsertCoin', 'btnAddCredits', 'btnCoin'],
          /\+10|CREDIT|COIN/i
        );
      }

      let autoCollectTimer = null;
      function syncActionProxiesAndAutoCollect() {
        const realStart = getRealStartBtn();
        const lockStart = document.getElementById('btnLockdownStart');
        if (lockStart && realStart) {
          lockStart.disabled = Boolean(realStart.disabled);
          const lbl = (realStart.textContent || '').trim();
          lockStart.title = lbl || 'Start / Bet / Advance (1 CR)';
        }

        const realCollect = getRealCollectBtn();
        const menuCollect = document.getElementById('btnMenuCollectWin');
        const canCollect = Boolean(realCollect && !realCollect.disabled);
        if (menuCollect) {
          menuCollect.disabled = !canCollect;
          menuCollect.style.opacity = canCollect ? '1' : '0.42';
        }

        // Auto-collect win at the end of the game (just like a real machine!)
        const isEdit = document.body.classList.contains('edit-workbench-open');
        const ballsEl = document.getElementById('ballsLeftDisplay') || document.getElementById('ballsDisplay');
        const ballsNum = ballsEl ? parseInt(String(ballsEl.textContent || '').replace(/\D/g, ''), 10) : 0;
        const winEl = document.getElementById('winDisplay');
        const winNum = winEl ? parseInt(String(winEl.textContent || '').replace(/\D/g, ''), 10) : 1;
        const gameEndedWithWin = canCollect && !isEdit && (!ballsEl || ballsNum === 0) && (!winEl || winNum > 0);

        if (gameEndedWithWin) {
          if (!autoCollectTimer) {
            autoCollectTimer = setTimeout(() => {
              autoCollectTimer = null;
              const btnNow = getRealCollectBtn();
              if (btnNow && !btnNow.disabled && !document.body.classList.contains('edit-workbench-open')) {
                btnNow.click();
              }
            }, 900);
          }
        } else if (autoCollectTimer) {
          clearTimeout(autoCollectTimer);
          autoCollectTimer = null;
        }
      }

      function syncTableModeAndPlaque() {
        const flipperBar = document.getElementById('flipperBar');
        const bingoGrid = document.getElementById('bingoGrid');
        const isPinball = Boolean(
          (flipperBar && !flipperBar.classList.contains('hidden')) ||
          (bingoGrid && bingoGrid.closest('.hidden'))
        );
        document.body.classList.toggle('mode-pinball', isPinball);

        const titleEl = document.getElementById('tableTitle');
        const subEl = document.getElementById('tableSubtitle');
        const pName = document.getElementById('plaqueTableName');
        const pEra = document.getElementById('plaqueTableEra');
        if (pName && titleEl && titleEl.textContent) {
          pName.textContent = titleEl.textContent.trim();
        }
        if (pEra && subEl && subEl.textContent) {
          pEra.textContent = subEl.textContent.trim();
        }
      }

      function syncCabinetLayout() {
        if (syncBusy) return;
        const inCab = document.body.classList.contains('view-3d-cabinet')
          && !document.body.classList.contains('edit-workbench-open');
        const inAny3D = (document.body.classList.contains('view-3d-cabinet')
          || document.body.classList.contains('view-3d-tilt'))
          && !document.body.classList.contains('edit-workbench-open');

        const sig = `${inCab ? 1 : 0}:${inAny3D ? 1 : 0}`;
        if (sig === lastSyncSig) return;
        lastSyncSig = sig;
        syncBusy = true;

        try {
          if (!inCab && document.body.classList.contains('tuner-open')) {
            document.body.classList.remove('tuner-open');
          }

          // 1. Portal #cab3dTopControls to document.body while in 3D Cabinet so it stays flat
          const topCtrl = document.getElementById('cab3dTopControls');
          if (topCtrl) {
            if (!topCtrlOrigParent) {
              topCtrlOrigParent = topCtrl.parentElement;
              topCtrlOrigNext = topCtrl.nextSibling;
            }
            if (inCab && topCtrl.parentElement !== document.body) {
              document.body.appendChild(topCtrl);
            } else if (!inCab && topCtrlOrigParent && topCtrl.parentElement !== topCtrlOrigParent) {
              if (topCtrlOrigNext && topCtrlOrigNext.parentElement === topCtrlOrigParent) {
                topCtrlOrigParent.insertBefore(topCtrl, topCtrlOrigNext);
              } else {
                topCtrlOrigParent.appendChild(topCtrl);
              }
            }
          }

          // 2. Dock #bottomActionRow into #cabApronCoinPad in 3D Cabinet, restore in 2D/Edit
          const coinPad = document.getElementById('cabApronCoinPad');
          const actionRow = document.getElementById('bottomActionRow');
          if (coinPad && actionRow) {
            if (!coinOrigParent) {
              coinOrigParent = actionRow.parentElement;
              coinOrigNext = actionRow.nextSibling;
            }
            if (inCab && actionRow.parentElement !== coinPad) {
              coinPad.insertBefore(actionRow, coinPad.firstChild);
            } else if (!inCab && coinOrigParent && actionRow.parentElement !== coinOrigParent) {
              if (coinOrigNext && coinOrigNext.parentElement === coinOrigParent) {
                coinOrigParent.insertBefore(actionRow, coinOrigNext);
              } else {
                coinOrigParent.appendChild(actionRow);
              }
            }
          }

          // 3. Ghost 🎛️ 3D TUNER inside ☰ MENU unless in 3D Cabinet
          const menuTunerBtn = document.getElementById('btnMenuCabTuner');
          if (menuTunerBtn) {
            menuTunerBtn.disabled = !inCab;
            menuTunerBtn.style.opacity = inCab ? '1' : '0.38';
            menuTunerBtn.style.pointerEvents = inCab ? 'auto' : 'none';
          }

          // 4. Ghost 🔧 TEST (Glass Off) in 3D modes and auto-exit Glass Off if active
          const testBtn = findTestButton();
          if (testBtn) {
            if (inAny3D && /ON|ACTIVE/i.test(testBtn.textContent || '')) {
              testBtn.click();
            }
            testBtn.disabled = inAny3D;
            testBtn.style.opacity = inAny3D ? '0.38' : '1';
            testBtn.style.pointerEvents = inAny3D ? 'none' : 'auto';
          }
        } finally {
          syncBusy = false;
        }
      }

      function applyMode(modeId, doResize) {
        const idx = MODES.findIndex(m => m.id === modeId);
        const active = MODES[idx >= 0 ? idx : 0];
        document.body.classList.remove('view-3d-tilt', 'view-3d-cabinet', 'view-3d-deep');
        if (active.cls) document.body.classList.add(active.cls);

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.textContent = active.label;
          btn.classList.toggle('from-purple-200', active.id === 'cabinet');
          btn.classList.toggle('to-purple-400', active.id === 'cabinet');
          btn.classList.toggle('from-cyan-200', active.id === 'tilt');
          btn.classList.toggle('to-cyan-400', active.id === 'tilt');
          btn.classList.toggle('from-amber-100', active.id === 'off');
          btn.classList.toggle('to-amber-300', active.id === 'off');
        }
        const menu3d = document.getElementById('btnMenuToggle3D');
        if (menu3d) menu3d.textContent = active.label;

        try {
          localStorage.setItem(STORAGE_KEY, active.id);
        } catch (_) {}

        lastSyncSig = '';
        syncCabinetLayout();
        if (doResize) triggerCanvasResize();
        return active.id;
      }

      function wireLiveTuner() {
        const bindings = [
          ['rngTilt', 'tilt', false],
          ['rngTy', 'ty', false],
          ['rngPfW', 'pfW', true],
          ['rngSx', 'sx', true],
          ['rngPfH', 'pfH', true],
          ['rngPersp', 'persp', false],
          ['rngTopW', 'topW', true],
          ['rngGlassH', 'glassH', false]
        ];
        bindings.forEach(([id, key, isFloat]) => {
          const el = document.getElementById(id);
          if (!el) return;
          el.addEventListener('input', () => {
            tuneState[key] = isFloat ? parseFloat(el.value) : parseInt(el.value, 10);
            applyTuneVars();
            saveTuneState();
            triggerCanvasResize();
          });
        });

        document.querySelectorAll('#cab3dTuner .tune-step').forEach((btn) => {
          btn.addEventListener('click', (e) => {
            e.preventDefault();
            const key = btn.dataset.step;
            const d = parseFloat(btn.dataset.d || '0');
            if (!key || !Number.isFinite(d)) return;
            tuneState[key] = Math.round((Number(tuneState[key]) + d) * 100) / 100;
            applyTuneVars();
            saveTuneState();
            triggerCanvasResize();
          });
        });

        document.getElementById('btnCloseCabTuner')?.addEventListener('click', () => {
          document.body.classList.remove('tuner-open');
        });
        document.getElementById('btnTuneRegister')?.addEventListener('click', () => {
          saveTuneState();
        });
        document.getElementById('btnTuneReset')?.addEventListener('click', () => {
          tuneState = { ...DEFAULTS };
          applyTuneVars();
          saveTuneState();
          triggerCanvasResize();
        });
        document.getElementById('btnTuneCopy')?.addEventListener('click', () => {
          const txt = JSON.stringify(tuneState);
          if (navigator.clipboard && window.isSecureContext) {
            navigator.clipboard.writeText(txt).catch(() => {});
          } else {
            const ta = document.createElement('textarea');
            ta.value = txt;
            ta.style.position = 'fixed';
            ta.style.opacity = '0';
            document.body.appendChild(ta);
            ta.select();
            try { document.execCommand('copy'); } catch (_) {}
            document.body.removeChild(ta);
          }
        });
      }

      function initView3D() {
        loadTuneState();
        applyTuneVars();
        wireLiveTuner();

        // Tag outer cabinet wrapper immediately on startup
        const bgPanel = document.getElementById('backglassPanel');
        if (bgPanel && bgPanel.parentElement) {
          bgPanel.parentElement.classList.add('cabinet-grid-host');
        }

        // Inject classic glowing round START / CREDIT button on the FAR LEFT of the Lockdown Bar
        const plungerBtn = document.getElementById('btnPlunger') || document.getElementById('btnLaunch');
        const lockdownBar = plungerBtn ? plungerBtn.parentElement : null;
        if (lockdownBar && !lockdownBar.id) {
          lockdownBar.id = 'cabLockdownBar';
        }
        if (lockdownBar && !document.getElementById('btnLockdownStart')) {
          const oldCr = document.getElementById('btnMetalCredit');
          if (oldCr) oldCr.remove();
          const startBtn = document.createElement('button');
          startBtn.type = 'button';
          startBtn.id = 'btnLockdownStart';
          startBtn.title = 'Start / Bet / Advance (1 CR)';
          startBtn.textContent = 'START';
          startBtn.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            const origStart = getRealStartBtn();
            if (origStart && !origStart.disabled) origStart.click();
          });
          lockdownBar.insertBefore(startBtn, lockdownBar.firstChild);
        }

        // Wire 🪙 +10 CREDITS & 💰 COLLECT WIN inside ☰ MENU
        document.getElementById('btnMenuInsertCoin')?.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          const origCoin = getRealInsertCoinBtn();
          if (origCoin) origCoin.click();
          const dd = document.getElementById('cabMenuDropdown');
          if (dd) dd.classList.add('hidden');
        });
        document.getElementById('btnMenuCollectWin')?.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          const origCollect = getRealCollectBtn();
          if (origCollect && !origCollect.disabled) origCollect.click();
          const dd = document.getElementById('cabMenuDropdown');
          if (dd) dd.classList.add('hidden');
        });

        // Allow the Lockdown Bar's dark round Plunger button to fire live test balls in Edit Mode!
        if (plungerBtn && !plungerBtn.dataset.editLaunchWired) {
          plungerBtn.dataset.editLaunchWired = '1';
          const relayEditPlunger = (type) => (e) => {
            if (!document.body.classList.contains('edit-workbench-open')) return;
            const edBtn = document.getElementById('edLaunchBtn');
            if (!edBtn) return;
            e.preventDefault();
            e.stopPropagation();
            edBtn.dispatchEvent(new PointerEvent(type, { bubbles: true }));
          };
          plungerBtn.addEventListener('pointerdown', relayEditPlunger('pointerdown'), true);
          plungerBtn.addEventListener('pointerup', relayEditPlunger('pointerup'), true);
          plungerBtn.addEventListener('pointerleave', relayEditPlunger('pointerleave'), true);
          plungerBtn.addEventListener('pointercancel', relayEditPlunger('pointercancel'), true);
        }

        // Keep Brushed-Metal Lockdown Bar & Edit Backglass matched pixel-for-pixel to the table width
        const pfWrapper = document.getElementById('playfieldWrapper');
        const syncLockdownBarWidth = () => {
          if (!pfWrapper) return;
          const isEdit = document.body.classList.contains('edit-workbench-open');
          const inCab = document.body.classList.contains('view-3d-cabinet') && !isEdit;
          const w = pfWrapper.offsetWidth;
          if (lockdownBar) {
            if (inCab) {
              // Match the flared bottom wooden edge of the 3D cabinet exact edge-to-edge!
              const cabRect = pfWrapper.getBoundingClientRect();
              const cabW = Math.round(Math.max(440, Math.min(window.innerWidth * 0.95, cabRect.width + 6)));
              if (cabRect.width > 200) {
                lockdownBar.style.setProperty('width', `${cabW}px`, 'important');
              } else {
                lockdownBar.style.removeProperty('width');
              }
            } else if (w > 120) {
              lockdownBar.style.setProperty('width', `${w}px`, 'important');
            }
          }
          if (bgPanel) {
            if (isEdit && w > 220) {
              bgPanel.style.setProperty('width', `${w}px`, 'important');
            } else if (!isEdit) {
              bgPanel.style.removeProperty('width');
            }
          }
        };
        if (pfWrapper && typeof ResizeObserver !== 'undefined') {
          new ResizeObserver(syncLockdownBarWidth).observe(pfWrapper);
        }
        window.addEventListener('resize', syncLockdownBarWidth);
        setTimeout(syncLockdownBarWidth, 120);
        setTimeout(syncLockdownBarWidth, 420);

        let current = 'off';
        try {
          current = localStorage.getItem(STORAGE_KEY) || 'off';
        } catch (_) {}
        current = applyMode(current, true);

        const cycle3DMode = (e) => {
          e.preventDefault();
          e.stopPropagation();
          const dd = document.getElementById('cabMenuDropdown');
          if (dd) dd.classList.add('hidden');

          // If triggered from ☰ MENU while in Edit Mode, close Edit Mode cleanly first and enter 3D!
          if (document.body.classList.contains('edit-workbench-open')) {
            const targetId = current === 'off' ? 'cabinet' : current;
            const edClose = document.getElementById('edCloseBtn');
            if (edClose) edClose.click();
            setTimeout(() => {
              current = applyMode(targetId, true);
              syncLockdownBarWidth();
            }, 60);
            return;
          }

          const curIdx = MODES.findIndex(m => m.id === current);
          const next = MODES[(curIdx + 1) % MODES.length];
          current = applyMode(next.id, true);
          syncLockdownBarWidth();
        };

        document.getElementById('btnToggle3DView')?.addEventListener('click', cycle3DMode);
        document.getElementById('btnMenuToggle3D')?.addEventListener('click', cycle3DMode);

        // Open/close 🎛️ 3D TUNER from ☰ MENU
        document.getElementById('btnMenuCabTuner')?.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          if (!document.body.classList.contains('view-3d-cabinet')) return;
          document.body.classList.toggle('tuner-open');
          const dd = document.getElementById('cabMenuDropdown');
          if (dd) dd.classList.add('hidden');
        });

        // Cross-browser Fullscreen toggle
        document.getElementById('btnCabFullscreen')?.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          const doc = document;
          const el = doc.documentElement;
          const fsEl = doc.fullscreenElement || doc.webkitFullscreenElement;
          if (!fsEl) {
            if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
            else if (el.webkitRequestFullscreen) el.webkitRequestFullscreen();
          } else {
            if (doc.exitFullscreen) doc.exitFullscreen().catch(() => {});
            else if (doc.webkitExitFullscreen) doc.webkitExitFullscreen();
          }
        });

        // Wire 3D wooden-side red flipper buttons to real flipper buttons
        for (const [sideId, targetId] of [['cabSideFlipLeft', 'btnFlipLeft'], ['cabSideFlipRight', 'btnFlipRight']]) {
          const sBtn = document.getElementById(sideId);
          if (!sBtn) continue;
          const relay = (type) => {
            const t = document.getElementById(targetId);
            if (t) t.dispatchEvent(new PointerEvent(type, { bubbles: true }));
          };
          sBtn.addEventListener('pointerdown', (e) => { e.preventDefault(); relay('pointerdown'); });
          sBtn.addEventListener('pointerup', () => relay('pointerup'));
          sBtn.addEventListener('pointercancel', () => relay('pointercancel'));
          sBtn.addEventListener('pointerleave', () => relay('pointerup'));
        }

        // Authentic Electromechanical Planetary-Gear Magic Squares Orbit Animation:
        // Keeps the 4 glass panes fixed while 4 upright number discs smoothly orbit
        // 90° CLOCKWISE behind the glass with zero 1-frame snap and a faint 2x2 highlight!
        const CORNER_SQUARES = [
          [0, 1, 5, 6],
          [3, 4, 8, 9],
          [15, 16, 20, 21],
          [18, 19, 23, 24]
        ];
        const getCellNum = (el) => {
          const m = String(el?.textContent || '').match(/\d+/);
          return m ? m[0] : '';
        };
        const bingoGridEl = document.getElementById('bingoGrid');
        if (bingoGridEl && !bingoGridEl.dataset.gearAnimWired) {
          bingoGridEl.dataset.gearAnimWired = '1';
          let lastGridNums = Array.from(bingoGridEl.querySelectorAll('.bingo-cell')).map(getCellNum);
          let activeOrbitRaf = null;
          let activeHaloEl = null;
          let hiddenCells = [];

          const cleanupOrbit = () => {
            if (activeOrbitRaf) {
              cancelAnimationFrame(activeOrbitRaf);
              activeOrbitRaf = null;
            }
            if (activeHaloEl) {
              activeHaloEl.remove();
              activeHaloEl = null;
            }
            hiddenCells.forEach(c => c.classList.remove('ms-gear-cell-hidden'));
            hiddenCells = [];
          };

          const runPlanetaryOrbit = (cells, sqIndices, prevNums, nextNums) => {
            cleanupOrbit();

            const gridRect = bingoGridEl.getBoundingClientRect();
            const centers = cells.map(c => {
              const r = c.getBoundingClientRect();
              return { x: r.left + r.width * 0.5, y: r.top + r.height * 0.5, r };
            });

            let minL = Infinity;
            let minT = Infinity;
            let maxR = -Infinity;
            let maxB = -Infinity;
            for (const idx of sqIndices) {
              const r = centers[idx].r;
              minL = Math.min(minL, r.left);
              minT = Math.min(minT, r.top);
              maxR = Math.max(maxR, r.right);
              maxB = Math.max(maxB, r.bottom);
            }

            const boxW = maxR - minL;
            const boxH = maxB - minT;
            if (boxW < 20 || boxH < 20) return;

            const hubX = boxW * 0.5;
            const hubY = boxH * 0.5;

            const halo = document.createElement('div');
            halo.className = 'ms-gear-square-halo';
            halo.dataset.msHalo = '1';
            halo.style.left = `${Math.round(minL - gridRect.left)}px`;
            halo.style.top = `${Math.round(minT - gridRect.top)}px`;
            halo.style.width = `${Math.round(boxW)}px`;
            halo.style.height = `${Math.round(boxH)}px`;
            halo.style.opacity = '1';

            const tracks = [];
            for (const dstIdx of sqIndices) {
              const numStr = nextNums[dstIdx];
              const srcIdx = sqIndices.find(j => prevNums[j] === numStr);
              if (srcIdx === undefined) return;

              const sx = centers[srcIdx].x - minL;
              const sy = centers[srcIdx].y - minT;
              const dx = centers[dstIdx].x - minL;
              const dy = centers[dstIdx].y - minT;

              const a0 = Math.atan2(sy - hubY, sx - hubX);
              const a1 = Math.atan2(dy - hubY, dx - hubX);
              const da = Math.atan2(Math.sin(a1 - a0), Math.cos(a1 - a0));
              const rx = Math.abs(dx - hubX) * Math.SQRT2;
              const ry = Math.abs(dy - hubY) * Math.SQRT2;

              const cellEl = cells[dstIdx];
              const cs = window.getComputedStyle(cellEl);
              const discSize = Math.round(Math.min(centers[dstIdx].r.width, centers[dstIdx].r.height) * 0.80);

              const disc = document.createElement('div');
              disc.className = 'ms-gear-disc';
              disc.dataset.msHalo = '1';
              disc.textContent = numStr;
              disc.style.width = `${discSize}px`;
              disc.style.height = `${discSize}px`;
              disc.style.fontSize = cs.fontSize || '18px';
              disc.style.color = cs.color || '#ffffff';
              disc.style.textShadow = cs.textShadow || 'none';
              halo.appendChild(disc);

              tracks.push({ disc, cellEl, discHalf: discSize * 0.5, a0, da, rx, ry });
            }
            if (tracks.length !== 4) return;

            const placeAt = (ease) => {
              for (const tr of tracks) {
                const ang = tr.a0 + tr.da * ease;
                const cx = hubX + Math.cos(ang) * tr.rx;
                const cy = hubY + Math.sin(ang) * tr.ry;
                tr.disc.style.transform = `translate3d(${(cx - tr.discHalf).toFixed(1)}px, ${(cy - tr.discHalf).toFixed(1)}px, 0)`;
              }
            };

            // Hide static text on the 4 panes & position discs synchronously at t=0 (ZERO 1-frame snap!)
            hiddenCells = tracks.map(tr => tr.cellEl);
            hiddenCells.forEach(c => c.classList.add('ms-gear-cell-hidden'));
            placeAt(0);
            bingoGridEl.appendChild(halo);
            activeHaloEl = halo;

            const DURATION = 560;
            let startTs = null;

            const stepOrbit = (nowTs) => {
              if (startTs === null) startTs = nowTs;
              const rawT = Math.max(0, Math.min(1, (nowTs - startTs) / DURATION));
              const ease = rawT < 0.5
                ? 2 * rawT * rawT
                : 1 - Math.pow(-2 * rawT + 2, 2) / 2;

              placeAt(ease);

              if (rawT < 1) {
                activeOrbitRaf = requestAnimationFrame(stepOrbit);
              } else {
                activeOrbitRaf = null;
                hiddenCells.forEach(c => c.classList.remove('ms-gear-cell-hidden'));
                hiddenCells = [];
                if (activeHaloEl) {
                  const dyingHalo = activeHaloEl;
                  activeHaloEl = null;
                  dyingHalo.style.opacity = '0';
                  setTimeout(() => dyingHalo.remove(), 210);
                }
              }
            };
            activeOrbitRaf = requestAnimationFrame(stepOrbit);
          };

          const gridObs = new MutationObserver((muts) => {
            const onlyHalo = muts.every(m =>
              Array.from(m.addedNodes).every(n => n.dataset && n.dataset.msHalo) &&
              Array.from(m.removedNodes).every(n => n.dataset && n.dataset.msHalo)
            );
            if (onlyHalo) return;

            const cells = Array.from(bingoGridEl.querySelectorAll('.bingo-cell'));
            if (cells.length < 25) return;
            const curNums = cells.map(getCellNum);

            if (lastGridNums.length === 25) {
              const changed = [];
              for (let i = 0; i < 25; i++) {
                if (lastGridNums[i] !== curNums[i]) changed.push(i);
              }
              if (changed.length === 4) {
                const matchedSq = CORNER_SQUARES.find(sq => sq.every(idx => changed.includes(idx)));
                if (matchedSq) {
                  const prevSet = matchedSq.map(i => lastGridNums[i]).sort().join(',');
                  const nextSet = matchedSq.map(i => curNums[i]).sort().join(',');
                  if (prevSet === nextSet) {
                    const prevSnap = [...lastGridNums];
                    lastGridNums = curNums;
                    runPlanetaryOrbit(cells, matchedSq, prevSnap, curNums);
                    return;
                  }
                }
              }
            }
            lastGridNums = curNums;
          });
          gridObs.observe(bingoGridEl, { childList: true, subtree: true, characterData: true });
        }

        // Watch body class changes cleanly (with re-entrancy & signature guard — zero freeze!)
        const bodyObs = new MutationObserver(() => {
          syncCabinetLayout();
          syncLockdownBarWidth();
          setTimeout(syncLockdownBarWidth, 120);
        });
        bodyObs.observe(document.body, { attributes: true, attributeFilter: ['class'] });

        // Periodically keep Pinball vs Bingo mode, Machine Plaque, Start sync & Auto-Collect synced
        syncTableModeAndPlaque();
        syncActionProxiesAndAutoCollect();
        setInterval(() => {
          syncTableModeAndPlaque();
          syncActionProxiesAndAutoCollect();
        }, 450);
      }

      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initView3D);
      } else {
        initView3D();
      }
    })();
  </script>
'''


def _is_html_balanced(html: str) -> bool:
    """Verify balanced <div> and <section> tags so corrupted HTML is never written."""
    for tag in ("div", "section"):
        opens = len(re.findall(rf"<{tag}\b", html, re.IGNORECASE))
        closes = len(re.findall(rf"</{tag}>", html, re.IGNORECASE))
        if opens != closes:
            return False
    return True


def _verify_js_delimiters(js_code: str) -> bool:
    """Verify balanced {}, (), and [] outside strings/comments to prevent JS SyntaxError."""
    stack = []
    pairs = {")": "(", "}": "{", "]": "["}
    i, n = 0, len(js_code)
    in_s = in_d = in_t = in_lc = in_bc = False
    while i < n:
        ch = js_code[i]
        nxt = js_code[i + 1] if i + 1 < n else ""
        if in_lc:
            if ch == "\n":
                in_lc = False
            i += 1
            continue
        if in_bc:
            if ch == "*" and nxt == "/":
                in_bc = False
                i += 2
                continue
            i += 1
            continue
        if in_s:
            if ch == "\\":
                i += 2
                continue
            if ch == "'":
                in_s = False
        elif in_d:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_d = False
        elif in_t:
            if ch == "\\":
                i += 2
                continue
            if ch == "`":
                in_t = False
        else:
            if ch == "/" and nxt == "/":
                in_lc = True
                i += 2
                continue
            if ch == "/" and nxt == "*":
                in_bc = True
                i += 2
                continue
            if ch == "'":
                in_s = True
            elif ch == '"':
                in_d = True
            elif ch == "`":
                in_t = True
            elif ch in "({[":
                stack.append(ch)
            elif ch in ")}]":
                if not stack or stack[-1] != pairs[ch]:
                    return False
                stack.pop()
        i += 1
    return len(stack) == 0


def _recover_clean_index_html_from_git() -> str | None:
    """Recover the latest balanced www/index.html from local Git if corrupted."""
    git_bin = shutil.which("git")
    docker_bin = shutil.which("docker")
    cmd_base = None
    if git_bin:
        cmd_base = [git_bin, "-C", str(REPO_DIR)]
    elif docker_bin:
        cmd_base = [
            docker_bin, "run", "--rm",
            "-v", f"{REPO_DIR}:/git", "-w", "/git",
            "alpine/git", "-c", "safe.directory=/git",
        ]
    if not cmd_base:
        return None
    log_p = subprocess.run(
        [*cmd_base, "log", "-n", "25", "--format=%H", "--", "www/index.html"],
        capture_output=True, text=True, check=False,
    )
    if log_p.returncode != 0:
        return None
    for sha in [ln.strip() for ln in log_p.stdout.splitlines() if ln.strip()]:
        show_p = subprocess.run(
            [*cmd_base, "show", f"{sha}:www/index.html"],
            capture_output=True, text=True, check=False,
        )
        if show_p.returncode == 0 and _is_html_balanced(show_p.stdout):
            if "TUNE" not in show_p.stdout or 'id="cab3dTuner"' not in show_p.stdout:
                print(f"  [OK] Recovered clean balanced www/index.html from commit {sha[:8]}")
                return show_p.stdout
    return None


def patch_index_html() -> None:
    """Update www/index.html to v3.9.66 with verified HTML & JS balance."""
    html = read_text("index.html")
    if not _is_html_balanced(html):
        print("  [INFO] Detected unbalanced tags in index.html — restoring clean Git baseline...")
        recovered = _recover_clean_index_html_from_git()
        if recovered:
            html = recovered

    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.66", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.66", html)
    html = re.sub(r"BET\s*/\s*ADVANCE\s*\(1\s*CR\)", "START (1 CR)", html, flags=re.IGNORECASE)
    html = re.sub(r"BET\s*/\s*ADVANCE", "START", html, flags=re.IGNORECASE)

    # 1. Strip any prior 3D top controls, stray TUNE/Fullscreen buttons, side flippers, coin pad, tuner, or script
    html = re.sub(r'\s*<div id="cab3dTopControls"[\s\S]*?</div>\s*', "\n", html)
    html = re.sub(r'\s*<button\b[^>]*\bid="(?:btnToggle3DView|btnCabFullscreen|btnCab3dTuner|cabSideFlipLeft|cabSideFlipRight|btnMenuInsertCoin|btnMenuCollectWin)"[^>]*>[\s\S]*?</button>\s*', "\n", html)
    html = re.sub(r'\s*<!--[^>]*Coin Door[^>]*-->\s*<div id="cabApronCoinPad"[\s\S]*?</div>\s*', "\n", html)
    html = re.sub(r'\s*<div id="cabApronCoinPad"[\s\S]*?</div>\s*', "\n", html)
    html = re.sub(r'\s*<!--[^>]*3D Cabinet[^>]*Tuner[^>]*-->\s*<div id="cab3dTuner"[\s\S]*?↺ RESET</button>\s*</div>\s*</div>\s*', "\n", html)
    html = re.sub(r'\s*<!--[^>]*Persistent[^>]*3D[^>]*-->\s*<script id="view3dToggleScript">[\s\S]*?</script>\s*', "\n", html)
    html = re.sub(r'\s*<script id="view3dToggleScript">[\s\S]*?</script>\s*', "\n", html)

    # 2. Inject clean #cab3dTopControls & side flippers right after <canvas id="playfieldCanvas"></canvas>
    canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
    if canvas_anchor in html:
        html = html.replace(
            canvas_anchor,
            canvas_anchor + CAB_3D_TOP_CONTROLS_HTML + CAB_SIDE_FLIPPERS_HTML,
            1,
        )
        print("  [OK] Installed clean #cab3dTopControls (📐 3D & ⛶) and 3D side flippers in index.html")

    # 3. Add 🪙 +10 CREDITS, 💰 COLLECT WIN, 📐 3D VIEW & 🎛️ 3D TUNER inside #cabMenuDropdown (idempotent)
    if 'id="cabMenuDropdown"' in html:
        dd_idx = html.find('id="cabMenuDropdown"')
        dd_open_end = html.find(">", dd_idx) + 1
        menu_items = ""
        if 'id="btnMenuInsertCoin"' not in html:
            menu_items += '\n          <button type="button" id="btnMenuInsertCoin" class="px-2 py-1 rounded text-xs font-oswald font-bold bg-amber-500 text-stone-950 border border-amber-200 hover:brightness-110">🪙 +10 CREDITS</button>'
        if 'id="btnMenuCollectWin"' not in html:
            menu_items += '\n          <button type="button" id="btnMenuCollectWin" class="px-2 py-1 rounded text-xs font-oswald font-bold bg-emerald-800 text-emerald-100 border border-emerald-400/60 hover:brightness-110">💰 COLLECT WIN</button>'
        if 'id="btnMenuToggle3D"' not in html:
            menu_items += '\n          <button type="button" id="btnMenuToggle3D" class="px-2 py-1 rounded text-xs font-oswald font-bold bg-stone-800 text-amber-200 border border-amber-400/50 hover:brightness-110">📐 3D: OFF</button>'
        if 'id="btnMenuCabTuner"' not in html:
            menu_items += '\n          <button type="button" id="btnMenuCabTuner" disabled class="px-2 py-1 rounded text-xs font-oswald font-bold bg-stone-800 text-cyan-200 border border-cyan-400/50 hover:brightness-110">🎛️ 3D TUNER</button>'
        if menu_items:
            html = html[:dd_open_end] + menu_items + html[dd_open_end:]
            print("  [OK] Updated #cabMenuDropdown with 🪙 +10 CREDITS, 💰 COLLECT WIN, 📐 3D VIEW & 🎛️ 3D TUNER")

    # 4. Ensure compact #machineInfoPlaque sits safely inside #backglassPanel (right after #bottomActionRow)
    if 'id="machineInfoPlaque"' not in html and 'id="bottomActionRow"' in html:
        ar_idx = html.find('id="bottomActionRow"')
        ar_div_start = html.rfind("<div", 0, ar_idx)
        pos = html.find(">", ar_div_start) + 1
        depth = 1
        tag_re = re.compile(r"<div\b|</div>", re.IGNORECASE)
        while depth > 0:
            m = tag_re.search(html, pos)
            if not m:
                break
            depth += 1 if m.group(0).lower().startswith("<div") else -1
            pos = m.end()
        if depth == 0:
            plaque_html = (
                '\n        <div id="machineInfoPlaque">'
                '<span id="plaqueTableName">BINGO PINBALL</span>'
                '<span id="plaqueTableEra" class="opacity-75">VINTAGE ARCADE CABINET</span>'
                '</div>'
            )
            html = html[:pos] + plaque_html + html[pos:]
            print("  [OK] Added #machineInfoPlaque safely inside #backglassPanel")

    # 5. Inject Coin Door, Live 3D Tuner & #view3dToggleScript right before </body>
    if "</body>" not in html:
        print("  [ERROR] Could not locate </body> in index.html", file=sys.stderr)
        sys.exit(1)
    html = html.replace("</body>", CAB_OVERLAYS_AND_SCRIPT_HTML.rstrip() + "\n</body>", 1)

    # 6. Final HTML tag-balance & JS delimiter verification before writing!
    if not _is_html_balanced(html):
        print("  [ERROR] Final index.html failed tag-balance verification! Aborting write.", file=sys.stderr)
        sys.exit(1)

    m_js = re.search(r'<script\b[^>]*\bid="view3dToggleScript"[^>]*>([\s\S]*?)</script>', html)
    if not m_js or not _verify_js_delimiters(m_js.group(1)):
        print("  [ERROR] #view3dToggleScript failed JS delimiter verification! Aborting write.", file=sys.stderr)
        sys.exit(1)

    write_text("index.html", html)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.66 — Smooth Clockwise Planetary-Gear Discs Behind Fixed Glass...")
    patch_cabinet_css()
    patch_renderer_js()
    patch_physics_js()
    patch_credit_fed_extra_balls()
    patch_index_html()

    print("\n✅ Updated to v3.9.66! Now run:")
    print('  ./Deploy.sh push "v3.9.66: Smooth clockwise planetary-gear number discs behind fixed glass"')


if __name__ == "__main__":
    main()