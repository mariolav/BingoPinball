#!/usr/bin/env python3
"""
v1.4.0 Patcher for BingoPinball (Modular www/ version).

Adds a second playable vintage machine to the TABLES switcher:
  - BALLY 1957 — MAGIC SQUARES (magic-squares-1957)
    * Same 25-hole playfield geometry, bumpers, 90% rubber stopper, skill-shot
      plunger, and cumulative scoring.
    * Fresh Midnight Starlight & Ballroom playfield artwork + royal-indigo glass.
    * Fixed center cross with #16 always dead center (2,2).
    * Four 2x2 corner squares (A, B, C, D) that rotate clockwise via the front
      apron buttons or by clicking directly on any corner square when unlocked.

Usage:
  python3 patch_v140.py
"""

import sys
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")


def write_file(rel_path: str, content: str) -> None:
    """Write a UTF-8 file with clean Unix (LF) line endings."""
    target = WWW_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"  [OK] {target}")


# =============================================================================
# 1. NEW TABLE CONFIG: BALLY 1957 MAGIC SQUARES
# =============================================================================
TABLE_MAGIC_SQUARES = r"""
import magicLines1955 from '../magic-lines-1955/config.js';

export default {
  id: 'magic-squares-1957',
  name: 'MAGIC SQUARES',
  manufacturer: 'BALLY 1957',
  artStyle: 'starlight',
  description: 'Classic 5-ball 1-25 Bingo with 4 clockwise-rotating corner 2x2 squares, fixed center cross, and #16 always dead center.',

  theme: {
    glassBg: 'linear-gradient(180deg, #1b285c 0%, #263c7a 36%, #1f2e63 68%, #131c40 100%)',
    marqueeBg: 'linear-gradient(180deg, #a81c3a 0%, #781028 55%, #4d0818 100%)'
  },

  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 4, 4: 16, 5: 75 },
  oddsSteps: [1, 2, 3, 5],

  features: {
    magicLines: false,
    magicSquares: true,
    fixedCenterNum: 16,
    starSpots: [25, 10],
    extraBallsMax: 3
  },

  // Reuse the exact same proven 25-hole playfield layout, posts, stars, and walls
  geometry: {
    ...magicLines1955.geometry,
    apronCards: [
      {
        id: 'magic', x: 26, y: 650, w: 132, h: 92,
        title: '5 BALLS • MAGIC SQUARES',
        lines: ['BET BEFORE BALL 1', 'TO RAISE ODDS & LIGHT', 'MAGIC SQUARES.', 'ROTATE 4 CORNERS', 'AROUND FIXED #16.'],
        cta: 'CLICK CARD FOR RULES', accent: '#9e1938'
      },
      {
        id: 'stars', x: 270, y: 650, w: 132, h: 92,
        title: 'STAR SPOTS & RETURN',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10', 'FREE ON BINGO CARD!', 'RETURN SHOOTS AGAIN.'],
        cta: 'CLICK CARD FOR RULES', accent: '#1d4c8f'
      }
    ]
  }
};
"""

# =============================================================================
# 2. UPDATED TABLE REGISTRY (www/tables/registry.js)
# =============================================================================
TABLE_REGISTRY = r"""
import magicLines1955 from './magic-lines-1955/config.js';
import magicSquares1957 from './magic-squares-1957/config.js';

export const TABLES = [
  magicLines1955,
  magicSquares1957
];

export const DEFAULT_TABLE_ID = 'magic-lines-1955';

export function getTableById(id) {
  return TABLES.find(t => t.id === id) || TABLES[0];
}
"""

# =============================================================================
# 3. UPDATED CABINET CSS (Adds Magic Squares 2x2 corner & fixed cross styles)
# =============================================================================
CABINET_CSS = r"""
:root {
  --cabinet-wood-dark: #2c1608;
  --cabinet-wood-mid: #4a2410;
  --brass-bright: #f2cf78;
  --brass-deep: #9e7123;
  --lamp-amber: #ffcf54;
  --lamp-red: #ff3b2f;
  --lamp-green: #42e87a;
  --glass-bg: linear-gradient(180deg, #1b6d67 0%, #24847a 36%, #1f766d 68%, #154e48 100%);
  --marquee-bg: linear-gradient(180deg, #9c1614 0%, #730e0c 55%, #510908 100%);
}

* {
  box-sizing: border-box;
  -webkit-tap-highlight-color: transparent;
  user-select: none;
}

html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow-x: hidden;
  font-family: 'Inter', system-ui, sans-serif;
  background: radial-gradient(circle at 50% 25%, #2a180d 0%, #140b06 70%, #090503 100%);
  color: #f8eed8;
}

.font-oswald { font-family: 'Oswald', sans-serif; }
.font-serif-retro { font-family: 'Playfair Display', Georgia, serif; }
.font-mono-retro { font-family: 'Share Tech Mono', monospace; }

.cabinet-shell {
  background: linear-gradient(145deg, #4b2511 0%, #2b1408 55%, #1c0c04 100%);
  border: 3px solid #b58435;
  box-shadow:
    0 20px 55px rgba(0, 0, 0, 0.78),
    inset 0 1px 0 rgba(255, 232, 168, 0.35),
    inset 0 0 18px rgba(0, 0, 0, 0.6);
}

.backglass-panel {
  position: relative;
  background:
    radial-gradient(circle at 50% 44%, rgba(255, 240, 178, 0.24) 0%, rgba(255, 200, 95, 0.06) 44%, rgba(8, 34, 34, 0.35) 100%),
    repeating-conic-gradient(from -90deg at 50% 44%, rgba(255, 235, 168, 0.11) 0deg 8deg, rgba(22, 92, 86, 0.04) 8deg 16deg),
    var(--glass-bg);
  background-size: cover;
  background-position: center;
  border: 2px solid #d4a64a;
  box-shadow:
    inset 0 0 24px rgba(0, 0, 0, 0.45),
    inset 0 0 60px rgba(255, 224, 130, 0.1);
  overflow: hidden;
}

@keyframes starTwinkle {
  0%, 100% { opacity: 0.42; transform: scale(0.92) rotate(0deg); }
  50% { opacity: 1; transform: scale(1.12) rotate(8deg); }
}
.bg-star {
  position: absolute;
  pointer-events: none;
  will-change: opacity, transform;
  animation: starTwinkle var(--dur, 2.4s) ease-in-out infinite;
  animation-delay: var(--del, 0s);
}

.marquee-banner {
  background: var(--marquee-bg);
  border: 2px solid #e5bd62;
  box-shadow:
    0 4px 14px rgba(0, 0, 0, 0.48),
    inset 0 1px 0 rgba(255, 210, 140, 0.35),
    inset 0 -3px 8px rgba(0, 0, 0, 0.45);
}

.marquee-title {
  color: #fff3c4;
  text-shadow:
    0 0 10px rgba(255, 198, 72, 0.85),
    0 2px 0 #5b0907,
    0 4px 8px rgba(0, 0, 0, 0.65);
  letter-spacing: 0.14em;
}

@keyframes bulbPulse {
  0%, 100% { opacity: 0.32; transform: scale(0.84); }
  50% { opacity: 1; transform: scale(1.18); }
}
.chaser-bulb {
  width: 6.5px;
  height: 6.5px;
  border-radius: 9999px;
  background: #fff6cc;
  box-shadow: 0 0 7px #ffcb47;
  animation: bulbPulse 1.1s ease-in-out infinite;
  will-change: opacity, transform;
}
.chaser-bulb.warm {
  background: #ffd166;
  box-shadow: 0 0 7px #ff922b;
}
.chaser-bulb.ruby {
  background: #ff9e8a;
  box-shadow: 0 0 7px #ff4733;
}

.lamp-flash-step {
  background: linear-gradient(180deg, #fffbe0 0%, #ffd559 55%, #e68a19 100%) !important;
  border-color: #ffffff !important;
  color: #2b1103 !important;
  box-shadow: 0 0 16px rgba(255, 224, 110, 0.95), inset 0 1px 6px rgba(255, 255, 255, 0.9) !important;
  transform: scale(1.03);
}
@keyframes awardFlashBurst {
  0%, 100% { filter: brightness(1); transform: scale(1); }
  25%, 75% { filter: brightness(1.45); transform: scale(1.05); }
  50% { filter: brightness(0.88); transform: scale(1); }
}
.lamp-flash-award {
  animation: awardFlashBurst 0.42s ease-in-out 2;
}

.credit-bezel {
  background: linear-gradient(180deg, #cfd6dc 0%, #7d8790 48%, #475057 100%);
  border: 2px solid #23282c;
  border-radius: 6px;
  padding: 3px;
  box-shadow:
    0 3px 8px rgba(0, 0, 0, 0.55),
    inset 0 1px 0 rgba(255, 255, 255, 0.65);
}
.credit-window {
  display: flex;
  gap: 2px;
  background: #14171a;
  padding: 2px 3px;
  border-radius: 3px;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.85);
}
.credit-wheel {
  width: 22px;
  height: 28px;
  overflow: hidden;
  position: relative;
  border-radius: 2px;
  background: linear-gradient(180deg, #b8b8b0 0%, #ffffff 22%, #ffffff 78%, #aba9a0 100%);
  box-shadow: inset 0 2px 3px rgba(0, 0, 0, 0.35), inset 0 -2px 3px rgba(0, 0, 0, 0.35);
}
.credit-strip {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1);
  will-change: transform;
}
.credit-digit {
  height: 28px;
  line-height: 28px;
  text-align: center;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  font-size: 19px;
  color: #121212;
}

.bingo-frame {
  background: rgba(11, 41, 41, 0.78);
  border: 2px solid #d4a64a;
  box-shadow:
    inset 0 0 18px rgba(0, 0, 0, 0.65),
    0 6px 18px rgba(0, 0, 0, 0.4);
}
.bingo-card-sizer {
  width: 100%;
  max-width: 400px;
}
@media (min-width: 1024px) {
  .bingo-card-sizer {
    max-width: min(370px, 38vh);
  }
}
.bingo-cell {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  aspect-ratio: 1 / 1;
  border-radius: 6px;
  background: linear-gradient(180deg, #274444 0%, #193031 100%);
  border: 1.5px solid #4d706e;
  color: #c3dbd8;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  transition: background 0.16s ease, border-color 0.16s ease, color 0.16s ease, transform 0.14s ease;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.55);
}
.bingo-cell.magic-col {
  border-color: #d9a843;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.55), 0 0 0 1px rgba(217, 168, 67, 0.25);
}

/* Magic Squares 4 rotating corner 2x2 groups + fixed center cross */
.bingo-cell.magic-sq-0 { border-color: #f5b942; background: linear-gradient(180deg, #3c3420 0%, #241f12 100%); }
.bingo-cell.magic-sq-1 { border-color: #53c9ff; background: linear-gradient(180deg, #1d394f 0%, #122436 100%); }
.bingo-cell.magic-sq-2 { border-color: #59e38c; background: linear-gradient(180deg, #1d3f2e 0%, #11291d 100%); }
.bingo-cell.magic-sq-3 { border-color: #ff7a8a; background: linear-gradient(180deg, #47212b 0%, #2b1219 100%); }
.bingo-cell.sq-clickable { cursor: pointer; }
.bingo-cell.sq-clickable:hover { filter: brightness(1.18); }
.bingo-cell.fixed-cross {
  border-color: #9ba8bd;
  background: linear-gradient(180deg, #22293d 0%, #131826 100%);
}
.bingo-cell.center-16 {
  border: 2px solid #f2cf78;
  box-shadow: inset 0 0 10px rgba(242, 207, 120, 0.35);
}
.sq-tag {
  position: absolute;
  top: 2px;
  left: 3px;
  font-size: 8px;
  line-height: 1;
  font-weight: 700;
  opacity: 0.85;
  pointer-events: none;
}

.bingo-cell.lit {
  background: radial-gradient(circle at 50% 42%, #fff8c8 0%, #ffd24c 52%, #e08d16 100%) !important;
  border-color: #fff2b0 !important;
  color: #2c1004 !important;
  box-shadow:
    0 0 14px rgba(255, 206, 72, 0.85),
    inset 0 0 8px rgba(255, 255, 255, 0.75);
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.6);
}
.bingo-cell.win-line {
  background: radial-gradient(circle at 50% 42%, #ffffff 0%, #ffef6b 45%, #ff5722 100%) !important;
  border-color: #ffffff !important;
  color: #210702 !important;
  box-shadow:
    0 0 18px rgba(255, 118, 42, 0.95),
    inset 0 0 10px rgba(255, 255, 255, 0.9);
  transform: scale(1.03);
}
@keyframes lastDropBeacon {
  0%, 100% { box-shadow: 0 0 16px rgba(255, 255, 255, 0.95), 0 0 26px rgba(255, 45, 35, 0.9), inset 0 0 10px #ffffff; }
  50% { box-shadow: 0 0 24px rgba(255, 255, 255, 1), 0 0 34px rgba(255, 65, 45, 1), inset 0 0 14px #ffffff; }
}
.bingo-cell.last-drop {
  background: radial-gradient(circle at 50% 42%, #ffffff 0%, #fffbe0 48%, #ffd859 100%) !important;
  border: 2.5px solid #ff2e22 !important;
  color: #8f0a06 !important;
  z-index: 5;
  transform: scale(1.06);
  animation: lastDropBeacon 1.1s ease-in-out infinite;
}
.bingo-cell.last-drop::after {
  content: '';
  position: absolute;
  top: 3px;
  right: 3px;
  width: 7px;
  height: 7px;
  border-radius: 9999px;
  background: #ff251a;
  border: 1.5px solid #ffffff;
  box-shadow: 0 0 6px #ff251a;
}

.lamp-box {
  background: linear-gradient(180deg, #1b3132 0%, #102021 100%);
  border: 1.5px solid #4a6b6b;
  color: #8eb0ae;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.65);
  transition: all 0.16s ease;
}
.lamp-amber-lit {
  background: linear-gradient(180deg, #fff1a8 0%, #ffbe3b 52%, #d87c11 100%) !important;
  border-color: #fff5c4 !important;
  color: #2b1103 !important;
  box-shadow: 0 0 14px rgba(255, 192, 58, 0.85), inset 0 1px 4px rgba(255, 255, 255, 0.8) !important;
}
.lamp-red-lit {
  background: linear-gradient(180deg, #ff998a 0%, #eb3528 52%, #a6140c 100%) !important;
  border-color: #ffd0c7 !important;
  color: #ffffff !important;
  box-shadow: 0 0 14px rgba(255, 62, 48, 0.88), inset 0 1px 4px rgba(255, 255, 255, 0.55) !important;
}
.lamp-green-lit {
  background: linear-gradient(180deg, #b8ffcf 0%, #2dd96c 52%, #138a3f 100%) !important;
  border-color: #e0ffea !important;
  color: #062912 !important;
  box-shadow: 0 0 14px rgba(56, 232, 118, 0.88), inset 0 1px 4px rgba(255, 255, 255, 0.7) !important;
}

.drum-box {
  background: linear-gradient(180deg, #0c1213 0%, #1b2426 50%, #0b1011 100%);
  border: 1.5px solid #c99c45;
  box-shadow: inset 0 3px 6px rgba(0, 0, 0, 0.9);
}

.retro-btn {
  position: relative;
  border-radius: 8px;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  letter-spacing: 0.04em;
  transition: transform 0.08s ease, filter 0.12s ease, opacity 0.15s ease;
  box-shadow:
    0 4px 0 rgba(0, 0, 0, 0.55),
    0 6px 12px rgba(0, 0, 0, 0.4),
    inset 0 1px 1px rgba(255, 255, 255, 0.45);
}
.retro-btn:active:not(:disabled) {
  transform: translateY(2px);
  box-shadow:
    0 2px 0 rgba(0, 0, 0, 0.55),
    0 3px 6px rgba(0, 0, 0, 0.35),
    inset 0 1px 1px rgba(255, 255, 255, 0.35);
}
.retro-btn:disabled {
  opacity: 0.42;
  cursor: not-allowed;
  filter: grayscale(0.35);
}

.chrome-knob-btn {
  background: linear-gradient(180deg, #f3f6f8 0%, #c1cad1 48%, #8b96a0 100%);
  border: 1.5px solid #3c464f;
  color: #161c22;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.85);
}
.chrome-knob-btn:hover:not(:disabled) {
  filter: brightness(1.08);
}
.chrome-knob-btn:active:not(:disabled) {
  transform: translateY(1px);
}
.chrome-knob-btn:disabled {
  opacity: 0.38;
  cursor: not-allowed;
}

.playfield-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  border: 2px solid #d4a64a;
  border-radius: 10px;
  overflow: hidden;
  background: linear-gradient(180deg, #c98d4a 0%, #b57736 50%, #9b5f26 100%);
  box-shadow: inset 0 0 22px rgba(0, 0, 0, 0.45);
  touch-action: none;
}
#playfieldCanvas {
  display: block;
  width: 100%;
  height: 100%;
  cursor: default;
}
"""

# =============================================================================
# 4. UPDATED INDEX.HTML (v1.4.0 badge + Magic Squares apron tray)
# =============================================================================
INDEX_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Bally Vintage Bingo Pinball</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Oswald:wght@500;600;700&family=Playfair+Display:ital,wght@0,700;0,900;1,700&family=Share+Tech+Mono&display=swap" rel="stylesheet" />
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Ccircle cx='32' cy='32' r='30' fill='%239c1614' stroke='%23f2cf78' stroke-width='4'/%3E%3Ctext x='32' y='43' font-family='Georgia,serif' font-size='34' font-weight='bold' text-anchor='middle' fill='%23fff3c4'%3EB%3C/text%3E%3C/svg%3E" />
  <link rel="stylesheet" href="./css/cabinet.css?v=1.4.0" />
</head>
<body class="min-h-[100dvh] flex items-start lg:items-center justify-center p-1.5 sm:p-2">

  <!-- Main Vintage Cabinet Container -->
  <div class="cabinet-shell w-full max-w-[1240px] rounded-2xl p-2 sm:p-2.5 grid grid-cols-1 lg:grid-cols-12 gap-2.5 sm:gap-3 lg:h-[98dvh] lg:max-h-[1120px]">

    <!-- LEFT PANEL: SCORE GLASS (BACKGLASS) -->
    <section id="backglassPanel" class="backglass-panel lg:col-span-6 rounded-xl p-2 sm:p-2.5 flex flex-col min-h-[680px] lg:min-h-0 lg:h-full">

      <svg class="bg-star w-7 h-7 left-2 top-20" style="--dur:2.2s;--del:0s" viewBox="0 0 24 24"><path fill="#ffd94a" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 right-3 top-24" style="--dur:2.7s;--del:0.5s" viewBox="0 0 24 24"><path fill="#ff5c52" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-4 h-4 left-[28%] top-20" style="--dur:1.9s;--del:0.8s" viewBox="0 0 24 24"><path fill="#6ef3ff" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 left-2 top-[44%]" style="--dur:2.5s;--del:0.3s" viewBox="0 0 24 24"><path fill="#ff73c8" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 right-2 top-[46%]" style="--dur:2.1s;--del:1.1s" viewBox="0 0 24 24"><path fill="#6dff89" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-4 h-4 left-3 bottom-36" style="--dur:2.6s;--del:0.4s" viewBox="0 0 24 24"><path fill="#fff3b0" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 right-4 bottom-36" style="--dur:2.3s;--del:0.9s" viewBox="0 0 24 24"><path fill="#ffcb47" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>

      <!-- 1. MARQUEE BANNER -->
      <header class="marquee-banner relative z-10 rounded-lg px-2.5 sm:px-3 py-2.5 sm:py-3 flex items-center justify-between gap-1.5 shrink-0">
        <div class="absolute inset-x-2.5 top-1 flex justify-between pointer-events-none opacity-95">
          <span class="chaser-bulb" style="animation-delay:0.00s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.12s"></span>
          <span class="chaser-bulb" style="animation-delay:0.24s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.36s"></span>
          <span class="chaser-bulb" style="animation-delay:0.48s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.60s"></span>
          <span class="chaser-bulb" style="animation-delay:0.72s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.84s"></span>
          <span class="chaser-bulb" style="animation-delay:0.96s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.18s"></span>
          <span class="chaser-bulb" style="animation-delay:0.30s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.42s"></span>
          <span class="chaser-bulb" style="animation-delay:0.54s"></span>
        </div>
        <div class="absolute inset-x-2.5 bottom-1 flex justify-between pointer-events-none opacity-95">
          <span class="chaser-bulb warm" style="animation-delay:0.54s"></span>
          <span class="chaser-bulb" style="animation-delay:0.42s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.30s"></span>
          <span class="chaser-bulb" style="animation-delay:0.18s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.96s"></span>
          <span class="chaser-bulb" style="animation-delay:0.84s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.72s"></span>
          <span class="chaser-bulb" style="animation-delay:0.60s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.48s"></span>
          <span class="chaser-bulb" style="animation-delay:0.36s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.24s"></span>
          <span class="chaser-bulb" style="animation-delay:0.12s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.00s"></span>
        </div>
        <div class="absolute left-1 inset-y-2.5 flex flex-col justify-between pointer-events-none opacity-90">
          <span class="chaser-bulb ruby" style="animation-delay:0.22s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.77s"></span>
        </div>
        <div class="absolute right-1 inset-y-2.5 flex flex-col justify-between pointer-events-none opacity-90">
          <span class="chaser-bulb warm" style="animation-delay:0.44s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.92s"></span>
        </div>

        <div class="flex items-center gap-1.5 shrink-0">
          <button id="openTablesBtn" title="Switch Bingo Pinball Table"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 text-stone-900 font-oswald font-bold text-[11px] border border-amber-50 shadow hover:brightness-105 active:translate-y-px">
            TABLES
          </button>
          <span id="marqueeMfg" class="hidden sm:inline font-oswald text-[11px] tracking-widest text-amber-200/90 uppercase">
            BALLY 1955
          </span>
        </div>

        <h1 id="marqueeTitle" class="marquee-title font-serif-retro font-black text-lg sm:text-3xl tracking-widest text-center leading-none">
          MAGIC LINES
        </h1>

        <div class="flex items-center gap-1 shrink-0">
          <button id="btnTestMode" title="Glass-Off Operator Test Mode (Drop / Move Balls)"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px">
            🔧 TEST
          </button>
          <button id="openSettingsBtn" title="Table Inclination, Left Rubber Pad & Settings"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-200 to-amber-400 text-stone-900 font-oswald font-bold text-xs border border-amber-100 shadow hover:brightness-105 active:translate-y-px flex items-center gap-0.5">
            <span>⚙</span><span id="inclinationBadge">0.7°</span>
          </button>
          <button id="muteBtn" title="Toggle Sound"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-stone-100 to-stone-300 text-stone-900 font-bold text-xs border border-white shadow hover:brightness-105 active:translate-y-px">
            🔊
          </button>
        </div>
      </header>

      <div class="flex-1 min-h-[4px]"></div>

      <!-- 2. CENTERED MIDDLE GROUP: Version + Credits + 5x5 Card + Features + Extra Balls -->
      <div class="relative z-10 w-full flex flex-col items-center shrink-0">
        <div class="bingo-card-sizer flex flex-col">
          <div class="flex items-end justify-between mb-1 px-0.5">
            <span id="appVersionBadge" title="App Version"
              class="font-mono-retro text-[11px] px-1.5 py-0.5 rounded bg-black/45 border border-amber-400/50 text-amber-200/90 tracking-wider">
              v1.4.0
            </span>
            <div class="credit-bezel" title="Credits">
              <div class="credit-window" id="creditWheels">
                <div class="credit-wheel"><div class="credit-strip" id="creditWheel0"></div></div>
                <div class="credit-wheel"><div class="credit-strip" id="creditWheel1"></div></div>
                <div class="credit-wheel"><div class="credit-strip" id="creditWheel2"></div></div>
              </div>
            </div>
          </div>

          <div class="bingo-frame rounded-xl p-1.5 sm:p-2">
            <!-- Header for Magic Lines -->
            <div id="magicLinesHeader" class="grid grid-cols-5 gap-1.5 mb-1 text-center font-oswald text-[10px] sm:text-[11px] font-bold tracking-wider">
              <div class="flex flex-col items-center">
                <span id="colDir0" class="w-full py-0.5 rounded bg-slate-900/80 border border-slate-500/60 text-teal-200 text-[9px] leading-none">UP</span>
                <span class="text-amber-300 mt-0.5">1ST</span>
              </div>
              <div class="flex flex-col items-center">
                <span id="colDir1" class="w-full py-0.5 rounded bg-slate-900/80 border border-slate-500/60 text-teal-200 text-[9px] leading-none">UP</span>
                <span class="text-amber-300 mt-0.5">2ND</span>
              </div>
              <div class="flex flex-col items-center">
                <span id="colDir2" class="w-full py-0.5 rounded bg-slate-900/80 border border-slate-500/60 text-teal-200 text-[9px] leading-none">UP</span>
                <span class="text-amber-300 mt-0.5">3RD</span>
              </div>
              <div class="flex flex-col items-center justify-end">
                <span class="text-teal-200/80 mt-auto">4TH</span>
              </div>
              <div class="flex flex-col items-center justify-end">
                <span class="text-teal-200/80 mt-auto">5TH</span>
              </div>
            </div>

            <!-- Header for Magic Squares -->
            <div id="magicSquaresHeader" class="hidden grid grid-cols-5 gap-1.5 mb-1 text-center font-oswald text-[10px] font-bold tracking-wider">
              <div class="col-span-2 py-0.5 rounded bg-amber-950/70 border border-amber-400/60 text-amber-300">SQ A / C ↻</div>
              <div class="col-span-1 py-0.5 rounded bg-slate-900/80 border border-slate-400/60 text-slate-200">FIXED</div>
              <div class="col-span-2 py-0.5 rounded bg-sky-950/70 border border-sky-400/60 text-sky-300">SQ B / D ↻</div>
            </div>

            <div id="bingoGrid" class="grid grid-cols-5 gap-1.5"></div>
          </div>
        </div>

        <!-- 3. FEATURE ROW -->
        <div class="w-full grid grid-cols-12 gap-1.5 sm:gap-2 mt-2 min-h-[104px] sm:min-h-[114px]">
          <div class="col-span-4 rounded-lg bg-teal-950/75 border border-amber-400/75 p-1.5 sm:p-2 flex flex-col justify-between gap-1 shadow-inner">
            <div id="lampMagicLines" class="lamp-box rounded px-1.5 py-1.5 text-center font-oswald font-bold text-xs sm:text-sm tracking-wider">
              MAGIC LINES
            </div>
            <div class="grid grid-cols-2 gap-1">
              <div id="lampBefore4th" class="lamp-box rounded px-1 py-1 text-center font-oswald font-bold text-[10px] sm:text-[11px] leading-tight">
                BEFORE 4TH
              </div>
              <div id="lampBefore5th" class="lamp-box rounded px-1 py-1 text-center font-oswald font-bold text-[10px] sm:text-[11px] leading-tight">
                BEFORE 5TH
              </div>
            </div>
            <div id="lampTurnKnobs" class="lamp-box rounded px-1.5 py-1.5 text-center font-oswald font-bold text-[11px] sm:text-xs tracking-wide">
              TURN KNOBS NOW
            </div>
          </div>

          <div class="col-span-5 rounded-lg bg-teal-950/75 border border-amber-400/75 p-1.5 sm:p-2 flex flex-col justify-between gap-1 shadow-inner">
            <div class="grid grid-cols-4 gap-1">
              <div id="odds1x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">1X</div>
              <div id="odds2x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">2X</div>
              <div id="odds3x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">3X</div>
              <div id="odds5x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">5X</div>
            </div>
            <div class="flex flex-col gap-0.5 font-mono-retro text-[11px] sm:text-xs">
              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">
                <span class="text-teal-100">3 IN LINE</span>
                <span id="pay3" class="text-amber-300 font-bold">4 CR</span>
              </div>
              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">
                <span class="text-teal-100">4 IN LINE</span>
                <span id="pay4" class="text-amber-300 font-bold">16 CR</span>
              </div>
              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">
                <span class="text-teal-100">5 IN LINE</span>
                <span id="pay5" class="text-amber-300 font-bold">75 CR</span>
              </div>
            </div>
          </div>

          <div class="col-span-3 rounded-lg bg-teal-950/75 border border-amber-400/75 p-1.5 sm:p-2 flex flex-col justify-between gap-1 shadow-inner">
            <div class="text-center font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider text-amber-200 leading-none">
              HIT WHEN LIT
            </div>
            <div id="lampSpot25" class="lamp-box rounded px-1 py-2 text-center font-oswald font-bold text-[11px] sm:text-xs">
              ★ SPOTS 25
            </div>
            <div id="lampSpot10" class="lamp-box rounded px-1 py-2 text-center font-oswald font-bold text-[11px] sm:text-xs">
              ★ SPOTS 10
            </div>
          </div>
        </div>

        <!-- 4. EXTRA BALLS STRIP -->
        <div class="w-full mt-1.5 rounded-lg bg-red-950/85 border border-amber-400/80 p-1 grid grid-cols-3 gap-1.5 shadow">
          <div id="lampExtra1" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">1ST EXTRA BALL</div>
          <div id="lampExtra2" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">2ND EXTRA BALL</div>
          <div id="lampExtra3" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">3RD EXTRA BALL</div>
        </div>
      </div>

      <div class="flex-1 min-h-[6px]"></div>

      <!-- 5. BOTTOM COUNTERS, STATUS TICKER & CONTROL TRAY -->
      <div class="relative z-10 w-full pt-1.5 border-t border-amber-400/40 flex flex-col gap-1.5 shrink-0">
        <div class="grid grid-cols-12 gap-1.5 items-stretch">
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 text-center">
            <div class="font-oswald text-[9px] text-amber-200/90 tracking-widest leading-none">GAMES</div>
            <div id="gamesPlayedDisplay" class="drum-box rounded font-mono-retro text-sm sm:text-base text-amber-100 py-0.5 mt-0.5 leading-tight">001</div>
          </div>
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 text-center">
            <div class="font-oswald text-[9px] text-amber-200/90 tracking-widest leading-none">BALLS</div>
            <div id="ballsLeftDisplay" class="drum-box rounded font-mono-retro text-sm sm:text-base text-amber-100 py-0.5 mt-0.5 leading-tight">05</div>
          </div>
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 text-center">
            <div class="font-oswald text-[9px] text-amber-200/90 tracking-widest leading-none">WON</div>
            <div id="winDisplay" class="drum-box rounded font-mono-retro text-sm sm:text-base text-amber-300 py-0.5 mt-0.5 leading-tight">000</div>
          </div>
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 flex flex-col justify-between">
            <div class="grid grid-cols-2 gap-1">
              <div id="lampDanger" class="lamp-box rounded text-center font-oswald text-[9px] py-0.5 leading-none">DANGER</div>
              <div id="lampTilt" class="lamp-box rounded text-center font-oswald text-[9px] py-0.5 leading-none">TILT</div>
            </div>
            <div class="w-full h-1.5 bg-black/75 rounded-full overflow-hidden mt-1 border border-teal-800">
              <div id="tiltBar" class="h-full bg-gradient-to-r from-emerald-400 via-amber-400 to-red-500 transition-all duration-150" style="width:0%"></div>
            </div>
          </div>
        </div>

        <div id="statusTicker" class="w-full rounded-md bg-stone-950/95 border border-amber-400/75 px-2.5 py-1.5 text-center font-oswald text-xs sm:text-[13px] tracking-wider text-amber-200 leading-snug">
          NEW GAME! PRESS BET / ADVANCE (1 CR) FOR FEATURES &amp; ODDS, OR SHOOT!
        </div>

        <div class="grid grid-cols-4 gap-1.5">
          <button id="btnBet" class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-red-500 to-red-700 text-white border border-red-300">
            BET / ADVANCE (1 CR)
          </button>
          <button id="btnExtraBall" disabled class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-amber-600 to-amber-800 text-amber-50 border border-amber-300">
            EXTRA BALL (1 CR)
          </button>
          <button id="btnCollect" disabled class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-emerald-500 to-emerald-700 text-white border border-emerald-200">
            COLLECT WIN
          </button>
          <button id="btnInsertCoin" class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-stone-100 to-stone-300 text-stone-900 border border-white">
            +10 CREDITS
          </button>
        </div>

        <div class="flex justify-around pt-0.5 pointer-events-none opacity-80">
          <span class="chaser-bulb" style="animation-delay:0.1s"></span>
          <span class="chaser-bulb" style="animation-delay:0.35s"></span>
          <span class="chaser-bulb" style="animation-delay:0.6s"></span>
          <span class="chaser-bulb" style="animation-delay:0.85s"></span>
          <span class="chaser-bulb" style="animation-delay:1.1s"></span>
          <span class="chaser-bulb" style="animation-delay:0.25s"></span>
          <span class="chaser-bulb" style="animation-delay:0.5s"></span>
        </div>
      </div>
    </section>

    <!-- RIGHT PANEL: PLAYFIELD & FRONT APRON -->
    <section class="lg:col-span-6 flex flex-col gap-2 min-h-[82dvh] lg:min-h-0 lg:h-full">
      <div id="playfieldWrapper" class="playfield-wrapper flex-1 min-h-[74dvh] lg:min-h-0">
        <canvas id="playfieldCanvas"></canvas>
      </div>

      <div class="rounded-xl bg-gradient-to-b from-stone-900 to-stone-950 border border-amber-500/60 p-2 flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 shadow-lg shrink-0">
        <div class="flex items-center gap-1">
          <button id="btnNudgeLeft" title="Nudge Left (A / Left Arrow)"
            class="retro-btn px-2.5 py-2 text-xs bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 border border-white">← L</button>
          <button id="btnNudgeUp" title="Nudge Up (W / Up Arrow)"
            class="retro-btn px-2.5 py-2 text-xs bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 border border-white">↑ UP</button>
          <button id="btnNudgeRight" title="Nudge Right (D / Right Arrow)"
            class="retro-btn px-2.5 py-2 text-xs bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 border border-white">R →</button>
        </div>

        <!-- Apron Controls for Magic Lines -->
        <div id="magicKnobsTray" class="flex items-center gap-2 bg-stone-800/90 border border-stone-500/70 rounded-lg px-2 py-1 shadow-inner">
          <div class="flex flex-col items-center">
            <span class="font-oswald text-[9px] text-amber-300 tracking-wider leading-none mb-1">1ST LINE</span>
            <div class="flex gap-1">
              <button id="knob0Up" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▲</button>
              <button id="knob0Down" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▼</button>
            </div>
          </div>
          <div class="flex flex-col items-center">
            <span class="font-oswald text-[9px] text-amber-300 tracking-wider leading-none mb-1">2ND LINE</span>
            <div class="flex gap-1">
              <button id="knob1Up" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▲</button>
              <button id="knob1Down" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▼</button>
            </div>
          </div>
          <div class="flex flex-col items-center">
            <span class="font-oswald text-[9px] text-amber-300 tracking-wider leading-none mb-1">3RD LINE</span>
            <div class="flex gap-1">
              <button id="knob2Up" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▲</button>
              <button id="knob2Down" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▼</button>
            </div>
          </div>
        </div>

        <!-- Apron Controls for Magic Squares (4 Clockwise Corner Buttons) -->
        <div id="magicSquaresTray" class="hidden items-center gap-1.5 bg-stone-800/90 border border-stone-500/70 rounded-lg px-2 py-1 shadow-inner">
          <button id="sq0Btn" disabled title="Rotate Top-Left Square A Clockwise"
            class="chrome-knob-btn rounded px-2 py-1 text-[11px] font-oswald font-bold">A ↻</button>
          <button id="sq1Btn" disabled title="Rotate Top-Right Square B Clockwise"
            class="chrome-knob-btn rounded px-2 py-1 text-[11px] font-oswald font-bold">B ↻</button>
          <button id="sq2Btn" disabled title="Rotate Bottom-Left Square C Clockwise"
            class="chrome-knob-btn rounded px-2 py-1 text-[11px] font-oswald font-bold">C ↻</button>
          <button id="sq3Btn" disabled title="Rotate Bottom-Right Square D Clockwise"
            class="chrome-knob-btn rounded px-2 py-1 text-[11px] font-oswald font-bold">D ↻</button>
        </div>

        <button id="btnLaunch"
          class="retro-btn flex-1 sm:flex-initial px-4 py-2 text-xs sm:text-sm bg-gradient-to-b from-amber-300 via-amber-400 to-amber-600 text-stone-950 border border-amber-100 whitespace-nowrap">
          PULL &amp; LAUNCH
        </button>
      </div>
    </section>
  </div>

  <!-- MODAL 1: SELECT BINGO PINBALL TABLE -->
  <div id="tablesModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-md rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-amber-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-amber-500/40 pb-3 mb-4">
        <h2 class="font-oswald text-xl tracking-wider text-amber-300">SELECT BINGO TABLE</h2>
        <button id="closeTablesBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-amber-200 font-bold text-sm">✕</button>
      </div>
      <div id="tablesList" class="space-y-2.5 max-h-[60vh] overflow-y-auto"></div>
    </div>
  </div>

  <!-- MODAL 2: TABLE INCLINATION, UPPER-LEFT RUBBER PAD & MACHINE SETTINGS -->
  <div id="settingsModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-md rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-amber-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-amber-500/40 pb-3 mb-4">
        <h2 class="font-oswald text-xl tracking-wider text-amber-300">⚙ OPERATOR ADJUSTMENTS</h2>
        <button id="closeSettingsBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-amber-200 font-bold text-sm">✕</button>
      </div>

      <div class="mb-4">
        <div class="flex justify-between items-center text-xs font-oswald tracking-wider mb-1.5">
          <span class="text-amber-200">CABINET PITCH (DOWNHILL SLOPE)</span>
          <span id="inclinationReadout" class="text-amber-300 text-base font-bold">0.7°</span>
        </div>
        <div class="relative h-6 rounded-full bg-gradient-to-b from-emerald-950 to-emerald-900 border border-amber-400/70 overflow-hidden shadow-inner mb-2">
          <div class="absolute inset-y-0 left-1/2 -translate-x-1/2 w-8 border-x border-amber-300/60"></div>
          <div id="spiritBubble" class="absolute top-1 h-4 w-8 rounded-full bg-gradient-to-b from-lime-200 via-lime-400 to-emerald-500 shadow transition-all duration-100" style="left: 20%;"></div>
        </div>
        <input id="inclinationSlider" type="range" min="0.2" max="6.0" step="0.1" value="0.7" class="w-full accent-amber-400 cursor-pointer" />
        <div class="grid grid-cols-4 gap-1.5 mt-2">
          <button data-pitch="0.7" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">0.7° Classic</button>
          <button data-pitch="1.7" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">1.7° Gentle</button>
          <button data-pitch="3.2" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">3.2° Arcade</button>
          <button data-pitch="4.8" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">4.8° Fast</button>
        </div>
      </div>

      <div class="mb-4 border-t border-amber-500/30 pt-3">
        <div class="flex justify-between items-center text-xs font-oswald tracking-wider mb-1">
          <span class="text-amber-200">UPPER-LEFT RUBBER STOPPER (SCREW TENSION)</span>
          <span id="leftRubberReadout" class="text-amber-300 text-sm font-bold">90%</span>
        </div>
        <p class="text-[11px] text-stone-400 mb-1.5">Loosening the top screw (higher %) makes the rubber softer so it cushions the ball and drops it down the left/center instead of bouncing right.</p>
        <input id="leftRubberSlider" type="range" min="0" max="100" step="5" value="90" class="w-full accent-amber-400 cursor-pointer" />
        <div class="grid grid-cols-3 gap-1.5 mt-2">
          <button data-rubber="20" class="rubber-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">20% Tight (Bouncy)</button>
          <button data-rubber="65" class="rubber-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">65% Medium</button>
          <button data-rubber="90" class="rubber-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">90% Loose (Default)</button>
        </div>
      </div>

      <div class="space-y-2.5 border-t border-amber-500/30 pt-3 text-sm">
        <label class="flex items-center justify-between gap-3 cursor-pointer">
          <span>Stop Betting When All Features Maxed</span>
          <input id="chkStopWhenMaxed" type="checkbox" checked class="w-4 h-4 accent-amber-400" />
        </label>
        <label class="flex items-center justify-between gap-3 cursor-pointer">
          <span>Free Play Mode (Unlimited Credits)</span>
          <input id="chkFreePlay" type="checkbox" class="w-4 h-4 accent-amber-400" />
        </label>
      </div>

      <div class="mt-5 flex justify-end">
        <button id="doneSettingsBtn" class="retro-btn px-5 py-2 text-xs bg-gradient-to-b from-amber-300 to-amber-500 text-stone-950 border border-amber-100">
          SAVE &amp; CLOSE
        </button>
      </div>
    </div>
  </div>

  <!-- MODAL 3: VINTAGE MACHINE MECHANICS & RULES -->
  <div id="helpModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-lg max-h-[88vh] overflow-y-auto rounded-2xl bg-[#fbf3de] text-stone-900 border-4 border-[#8f241e] p-5 shadow-2xl">
      <div class="flex items-center justify-between border-b-2 border-[#8f241e]/30 pb-2.5 mb-3">
        <div>
          <div class="font-oswald text-xs tracking-widest text-[#8f241e] font-bold">BALLY VINTAGE INSTRUCTION CARD</div>
          <h2 class="font-serif-retro text-2xl font-black text-stone-900">How to Play</h2>
        </div>
        <button id="closeHelpBtn" class="px-3 py-1 rounded bg-[#8f241e] text-amber-50 font-bold text-sm hover:brightness-110">✕</button>
      </div>

      <div class="space-y-3 text-sm leading-relaxed">
        <div id="ruleSectionMagic" class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">1. BET &amp; ADVANCE (BEFORE BALL 1)</h3>
          <p class="mt-1">Press <strong>BET / ADVANCE (1 CR)</strong> before shooting your first ball to step the internal relay. Each credit can raise your <strong>Odds (1X–5X)</strong>, light <strong>MAGIC LINES / MAGIC SQUARES</strong> (Before 4th or Before 5th Ball), and light the <strong>★ SPOTS 25</strong> / <strong>★ SPOTS 10</strong> stars.</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">2. MAGIC LINES vs. MAGIC SQUARES</h3>
          <p class="mt-1">On <strong>Magic Lines (1955)</strong>, slide columns 1–3 up/down. On <strong>Magic Squares (1957)</strong>, the center cross is fixed with <strong>#16</strong> always dead center, and you rotate the four 2×2 corner squares (<strong>A, B, C, D</strong>) clockwise! Every winning horizontal, vertical, and diagonal line adds together.</p>
        </div>
        <div id="ruleSectionStars" class="p-3 rounded-lg bg-red-50 border-2 border-[#b81d18]/40">
          <h3 class="font-oswald font-bold text-base text-[#b81d18] tracking-wide">3. WHAT "★ SPOTS 25" &amp; "★ SPOTS 10" DO</h3>
          <p class="mt-1">If <strong>★ SPOTS 25</strong> (left star) or <strong>★ SPOTS 10</strong> (right star) is <strong>lit</strong> from betting, rolling a ball over that glowing star immediately lights #25 or #10 on your Bingo Card for free—while the ball keeps rolling into another hole!</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">4. OPERATOR TEST MODE (🔧 TEST)</h3>
          <p class="mt-1">Press <strong>🔧 TEST</strong> in the marquee to take the playfield glass off: click any empty hole to drop a ball, click an occupied hole to pick up and move a ball to another hole, and test payouts or Magic Squares/Lines combinations anytime!</p>
        </div>
      </div>

      <div class="mt-4 flex justify-end">
        <button id="doneHelpBtn" class="retro-btn px-5 py-2 text-xs bg-gradient-to-b from-[#a82620] to-[#781410] text-amber-50 border border-amber-200">
          GOT IT — BACK TO TABLE
        </button>
      </div>
    </div>
  </div>

  <script type="module" src="./js/main.js?v=1.4.0"></script>
</body>
</html>
"""

# =============================================================================
# 5. UPDATED BINGO RULES (Supports both Magic Lines & Magic Squares w/ fixed #16)
# =============================================================================
BINGO_RULES_JS = r"""
// Four 2x2 corner squares in clockwise order: [top-left, top-right, bottom-right, bottom-left]
export const MAGIC_SQUARE_CELLS = [
  [[0, 0], [0, 1], [1, 1], [1, 0]], // Square A (Top-Left)
  [[0, 3], [0, 4], [1, 4], [1, 3]], // Square B (Top-Right)
  [[3, 0], [3, 1], [4, 1], [4, 0]], // Square C (Bottom-Left)
  [[3, 3], [3, 4], [4, 4], [4, 3]]  // Square D (Bottom-Right)
];

export function getMagicSquareInfo(r, c) {
  for (let sq = 0; sq < MAGIC_SQUARE_CELLS.length; sq++) {
    const ring = MAGIC_SQUARE_CELLS[sq];
    for (let pos = 0; pos < 4; pos++) {
      if (ring[pos][0] === r && ring[pos][1] === c) {
        return { sq, pos };
      }
    }
  }
  return null; // Fixed center cross (row 2 or col 2)
}

export function createGameState() {
  return {
    credits: 15,
    displayedCredits: 15,
    gamesPlayed: 1,
    ballsRemaining: 5,
    ballsShot: 0,
    extraBallsAwarded: 0,
    extraBallAttempts: 0,
    oddsIndex: 0,
    magicLinesLevel: 0,
    spot25Lit: false,
    spot10Lit: false,
    litNumbers: new Set(),
    lastLitNumber: null,
    winCells: new Set(),
    currentWin: 0,
    colOffsets: [0, 0, 0],
    squareRotations: [0, 0, 0, 0], // Clockwise steps (0..3) for Magic Squares A, B, C, D
    cardCols: [[], [], [], [], []],
    phase: 'BETTING',
    currentBallShot: false,
    tilted: false,
    tiltMeter: 0,
    inclinationDeg: 0.7,
    leftArchRubber: 0.90,
    testMode: false,
    heldBall: false,
    stopWhenMaxed: true,
    freePlay: false
  };
}

export function generateBingoCard(state, table = null) {
  const fixedCenter = table?.features?.fixedCenterNum || null;
  const nums = Array.from({ length: 25 }, (_, i) => i + 1).filter(n => n !== fixedCenter);
  for (let i = nums.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [nums[i], nums[j]] = [nums[j], nums[i]];
  }

  state.cardCols = [[], [], [], [], []];
  let idx = 0;
  for (let c = 0; c < 5; c++) {
    for (let r = 0; r < 5; r++) {
      if (fixedCenter && c === 2 && r === 2) {
        state.cardCols[c].push(fixedCenter);
      } else {
        state.cardCols[c].push(nums[idx++]);
      }
    }
  }
  state.colOffsets = [0, 0, 0];
  state.squareRotations = [0, 0, 0, 0];
}

export function getCellNumber(state, r, c, table = null) {
  if (table?.features?.magicSquares) {
    const info = getMagicSquareInfo(r, c);
    if (!info) {
      // Fixed center cross (including #16 at [2,2])
      return state.cardCols[c][r];
    }
    const rot = state.squareRotations[info.sq] || 0;
    const origPos = ((info.pos - rot) % 4 + 4) % 4;
    const [origR, origC] = MAGIC_SQUARE_CELLS[info.sq][origPos];
    return state.cardCols[origC][origR];
  }

  // Default: Magic Lines column slide (cols 0, 1, 2)
  const off = c < 3 ? state.colOffsets[c] : 0;
  const idx = ((r - off) % 5 + 5) % 5;
  return state.cardCols[c][idx];
}

export function evaluateWins(state, table) {
  state.winCells.clear();
  if (state.tilted) {
    state.currentWin = 0;
    return;
  }

  const lines = [];
  for (let r = 0; r < 5; r++) lines.push([[r,0],[r,1],[r,2],[r,3],[r,4]]);
  for (let c = 0; c < 5; c++) lines.push([[0,c],[1,c],[2,c],[3,c],[4,c]]);
  lines.push([[0,0],[1,1],[2,2],[3,3],[4,4]]);
  lines.push([[0,4],[1,3],[2,2],[3,1],[4,0]]);

  let totalWin = 0;
  const mult = table.oddsSteps[state.oddsIndex];

  for (const line of lines) {
    let run = [];
    for (let i = 0; i < line.length; i++) {
      const [r, c] = line[i];
      const num = getCellNumber(state, r, c, table);
      if (state.litNumbers.has(num)) {
        run.push(`${r},${c}`);
      } else {
        if (run.length >= 3) {
          totalWin += table.payouts[run.length] * mult;
          run.forEach(k => state.winCells.add(k));
        }
        run = [];
      }
    }
    if (run.length >= 3) {
      totalWin += table.payouts[run.length] * mult;
      run.forEach(k => state.winCells.add(k));
    }
  }

  state.currentWin = totalWin;
}

export function areKnobsUnlocked(state, table) {
  if (!table.features.magicLines && !table.features.magicSquares) return false;
  if (state.testMode) return true;
  if (state.tilted || state.magicLinesLevel === 0) return false;
  if (state.phase === 'PAYING') return false;
  if (state.magicLinesLevel === 1) return state.ballsShot < 4;
  if (state.magicLinesLevel === 2) return state.ballsShot < 5;
  return false;
}

export function isAllMaxed(state, table) {
  const oddsMax = state.oddsIndex >= table.oddsSteps.length - 1;
  const hasMagic = Boolean(table.features.magicLines || table.features.magicSquares);
  const magicMax = !hasMagic || state.magicLinesLevel >= 2;
  const starsMax = state.spot25Lit && state.spot10Lit;
  return oddsMax && magicMax && starsMax;
}
"""

# =============================================================================
# 6. UPDATED RENDERER (Adds 'starlight' Playfield Artwork for Magic Squares)
# =============================================================================
RENDERER_JS = r"""
export function createPlayfieldRenderer(canvas, wrapper, state, physics) {
  const ctx = canvas.getContext('2d');
  const staticCanvas = document.createElement('canvas');
  const sctx = staticCanvas.getContext('2d');
  const STATIC_SCALE = 2;
  const STATIC_TOP_PAD = 32;

  let table = null;
  let customPlayfieldImg = null;
  let pointerPos = { x: -999, y: -999 };
  let hoveredHoleNum = null;

  function drawStarOn(targetCtx, cx, cy, spikes, outerR, innerR) {
    let rot = (Math.PI / 2) * 3;
    const step = Math.PI / spikes;
    targetCtx.beginPath();
    targetCtx.moveTo(cx, cy - outerR);
    for (let i = 0; i < spikes; i++) {
      targetCtx.lineTo(cx + Math.cos(rot) * outerR, cy + Math.sin(rot) * outerR);
      rot += step;
      targetCtx.lineTo(cx + Math.cos(rot) * innerR, cy + Math.sin(rot) * innerR);
      rot += step;
    }
    targetCtx.closePath();
  }

  function drawStarlightArtwork(g) {
    // Upper Midnight Sky Gradient
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 200);
    skyGrad.addColorStop(0, '#0f1c47');
    skyGrad.addColorStop(0.55, '#253b80');
    skyGrad.addColorStop(1, '#c94c5c');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 205);

    // Golden Art-Deco Sunburst Rays
    sctx.save();
    sctx.translate(214, 150);
    for (let i = 0; i < 20; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 224, 130, 0.14)' : 'rgba(12, 20, 56, 0.18)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 260, (i * Math.PI) / 10, ((i + 1) * Math.PI) / 10);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Crescent Moon & Twinkling Retro Stars
    sctx.save();
    sctx.fillStyle = '#ffe588';
    sctx.beginPath();
    sctx.arc(106, 62, 22, 0, Math.PI * 2);
    sctx.fill();
    sctx.fillStyle = '#1b2d66';
    sctx.beginPath();
    sctx.arc(116, 56, 19, 0, Math.PI * 2);
    sctx.fill();

    const decoStars = [
      [172, 42, 7], [248, 36, 9], [312, 58, 7], [202, 86, 6],
      [340, 108, 6], [76, 114, 6], [274, 96, 5]
    ];
    for (const [sx, sy, sr] of decoStars) {
      sctx.fillStyle = '#fff3b0';
      drawStarOn(sctx, sx, sy, 5, sr, sr * 0.42);
      sctx.fill();
    }
    sctx.restore();

    // Crimson & Gold Showtime Arch Silhouette
    sctx.fillStyle = '#8f1636';
    sctx.beginPath();
    sctx.moveTo(22, 194);
    sctx.lineTo(22, 152);
    sctx.quadraticCurveTo(118, 120, 214, 148);
    sctx.quadraticCurveTo(310, 120, 410, 152);
    sctx.lineTo(410, 194);
    sctx.closePath();
    sctx.fill();
    sctx.strokeStyle = '#f5d27a';
    sctx.lineWidth = 2.2;
    sctx.stroke();

    // Main Playfield Body Gradient (Royal Indigo -> Warm Coral -> Cream Gold)
    const bodyGrad = sctx.createLinearGradient(0, 188, 0, 680);
    bodyGrad.addColorStop(0, '#c2364d');
    bodyGrad.addColorStop(0.10, '#2a468c');
    bodyGrad.addColorStop(0.48, '#213a75');
    bodyGrad.addColorStop(0.55, '#f29f4b');
    bodyGrad.addColorStop(1, '#f4cf6e');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 188, g.PF_W, 500);

    // Subtle Art-Deco Diamond Lattice in Upper-Mid Section
    sctx.save();
    sctx.strokeStyle = 'rgba(255, 232, 168, 0.14)';
    sctx.lineWidth = 1.4;
    for (let x = 36; x <= 390; x += 44) {
      for (let y = 230; y <= 410; y += 44) {
        sctx.beginPath();
        sctx.moveTo(x, y - 14);
        sctx.lineTo(x + 14, y);
        sctx.lineTo(x, y + 14);
        sctx.lineTo(x - 14, y);
        sctx.closePath();
        sctx.stroke();
      }
    }
    sctx.restore();

    // Lower Sunset Sunburst Rays
    sctx.save();
    sctx.translate(214, 650);
    for (let i = 0; i < 16; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 248, 214, 0.22)' : 'rgba(184, 78, 22, 0.10)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 250, Math.PI + (i * Math.PI) / 16, Math.PI + ((i + 1) * Math.PI) / 16);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Curved Crimson Diamond Ribbon across Mid-Lower Playfield
    sctx.save();
    sctx.fillStyle = '#8f1636';
    sctx.beginPath();
    sctx.moveTo(20, 424);
    sctx.quadraticCurveTo(214, 456, 408, 424);
    sctx.lineTo(408, 446);
    sctx.quadraticCurveTo(214, 478, 20, 446);
    sctx.closePath();
    sctx.fill();
    sctx.strokeStyle = '#f5d27a';
    sctx.lineWidth = 1.4;
    sctx.stroke();

    sctx.fillStyle = '#ffe588';
    for (let i = 0; i < 9; i++) {
      const t = (i + 0.5) / 9;
      const sx = 28 + t * 372;
      const sy = 435 + Math.sin(t * Math.PI) * 16;
      sctx.beginPath();
      sctx.moveTo(sx, sy - 5.5);
      sctx.lineTo(sx + 5.5, sy);
      sctx.lineTo(sx, sy + 5.5);
      sctx.lineTo(sx - 5.5, sy);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();
  }

  function drawCarnivalArtwork(g) {
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 195);
    skyGrad.addColorStop(0, '#1e7794');
    skyGrad.addColorStop(0.55, '#68b7b8');
    skyGrad.addColorStop(1, '#f3df9e');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 200);

    sctx.save();
    sctx.translate(214, 152);
    for (let i = 0; i < 18; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 245, 200, 0.16)' : 'rgba(15, 78, 98, 0.14)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 260, (i * Math.PI) / 9, ((i + 1) * Math.PI) / 9);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    sctx.fillStyle = 'rgba(255, 252, 240, 0.88)';
    const drawCloud = (cx, cy, sc) => {
      sctx.beginPath();
      sctx.arc(cx - 18 * sc, cy, 16 * sc, 0, Math.PI * 2);
      sctx.arc(cx, cy - 8 * sc, 20 * sc, 0, Math.PI * 2);
      sctx.arc(cx + 20 * sc, cy, 16 * sc, 0, Math.PI * 2);
      sctx.fill();
    };
    drawCloud(132, 46, 1.0);
    drawCloud(308, 42, 0.95);

    const pennantColors = ['#eb3428', '#ffcf33', '#38c8ff', '#57d66b', '#ff69b4', '#ffcf33', '#eb3428', '#38c8ff', '#57d66b', '#ff69b4', '#eb3428', '#ffcf33'];
    for (let i = 0; i < pennantColors.length; i++) {
      const px = 48 + i * 28;
      const py = 92 + Math.sin((i / (pennantColors.length - 1)) * Math.PI) * 20;
      sctx.fillStyle = pennantColors[i];
      sctx.beginPath();
      sctx.moveTo(px - 10, py);
      sctx.lineTo(px + 10, py);
      sctx.lineTo(px, py + 17);
      sctx.closePath();
      sctx.fill();
    }

    sctx.fillStyle = '#c42620';
    sctx.beginPath();
    sctx.moveTo(22, 190);
    sctx.lineTo(22, 164);
    sctx.lineTo(84, 144);
    sctx.lineTo(138, 156);
    sctx.lineTo(214, 124);
    sctx.lineTo(290, 156);
    sctx.lineTo(346, 142);
    sctx.lineTo(410, 164);
    sctx.lineTo(410, 190);
    sctx.closePath();
    sctx.fill();
    sctx.strokeStyle = '#fbe8b5';
    sctx.lineWidth = 2;
    sctx.stroke();

    const bodyGrad = sctx.createLinearGradient(0, 185, 0, 680);
    bodyGrad.addColorStop(0, '#e35b4c');
    bodyGrad.addColorStop(0.11, '#32a898');
    bodyGrad.addColorStop(0.50, '#2ea091');
    bodyGrad.addColorStop(0.56, '#f6d84d');
    bodyGrad.addColorStop(1, '#f0bf35');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 185, g.PF_W, 500);

    sctx.save();
    sctx.translate(214, 650);
    for (let i = 0; i < 16; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 250, 210, 0.22)' : 'rgba(214, 145, 16, 0.08)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 250, Math.PI + (i * Math.PI) / 16, Math.PI + ((i + 1) * Math.PI) / 16);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    sctx.save();
    sctx.fillStyle = '#1b3f82';
    sctx.beginPath();
    sctx.moveTo(20, 424);
    sctx.quadraticCurveTo(214, 456, 408, 424);
    sctx.lineTo(408, 446);
    sctx.quadraticCurveTo(214, 478, 20, 446);
    sctx.closePath();
    sctx.fill();

    sctx.fillStyle = '#ffffff';
    for (let i = 0; i < 9; i++) {
      const t = (i + 0.5) / 9;
      const sx = 28 + t * 372;
      const sy = 435 + Math.sin(t * Math.PI) * 16;
      drawStarOn(sctx, sx, sy, 5, 5.2, 2.3);
      sctx.fill();
    }
    sctx.restore();

    sctx.fillStyle = 'rgba(20, 62, 58, 0.22)';
    sctx.font = 'bold 20px Georgia, serif';
    sctx.fillText('♫', 155, 260);
    sctx.fillText('♪', 268, 262);
    sctx.fillStyle = 'rgba(130, 82, 12, 0.22)';
    sctx.fillText('♪', 102, 548);
    sctx.fillText('♫', 322, 548);
  }

  function buildStaticCache() {
    if (!table) return;
    const g = table.geometry;
    staticCanvas.width = g.PF_W * STATIC_SCALE;
    staticCanvas.height = (g.PF_H + STATIC_TOP_PAD) * STATIC_SCALE;
    sctx.setTransform(STATIC_SCALE, 0, 0, STATIC_SCALE, 0, STATIC_TOP_PAD * STATIC_SCALE);
    sctx.clearRect(0, -STATIC_TOP_PAD, g.PF_W, g.PF_H + STATIC_TOP_PAD);

    sctx.save();
    sctx.beginPath();
    sctx.moveTo(24, 520);
    sctx.lineTo(24, 212);
    sctx.arc(234, 212, 212, Math.PI, 0, false);
    sctx.lineTo(404, 212);
    sctx.lineTo(404, 520);
    sctx.lineTo(234, 674);
    sctx.lineTo(194, 674);
    sctx.closePath();
    sctx.clip();

    if (customPlayfieldImg && customPlayfieldImg.complete && customPlayfieldImg.naturalWidth > 0) {
      sctx.drawImage(customPlayfieldImg, 22, 0, 384, 676);
    } else if (table.artStyle === 'starlight') {
      drawStarlightArtwork(g);
    } else {
      drawCarnivalArtwork(g);
    }
    sctx.restore();

    sctx.save();
    sctx.strokeStyle = '#5c3114';
    sctx.lineWidth = 22;
    sctx.beginPath();
    sctx.moveTo(11, g.PF_H);
    sctx.lineTo(11, 212);
    sctx.arc(234, 212, 223, Math.PI, 0, false);
    sctx.lineTo(457, g.PF_H);
    sctx.stroke();

    sctx.strokeStyle = '#e3b859';
    sctx.lineWidth = 3;
    sctx.beginPath();
    sctx.moveTo(22, g.PF_H);
    sctx.lineTo(22, 212);
    sctx.arc(234, 212, 212, Math.PI, 0, false);
    sctx.lineTo(446, g.PF_H);
    sctx.stroke();
    sctx.restore();

    sctx.save();
    sctx.strokeStyle = '#eef2f6';
    sctx.lineWidth = 4.2;
    sctx.lineCap = 'round';
    for (const seg of physics.wallSegments) {
      sctx.beginPath();
      sctx.moveTo(seg.x1, seg.y1);
      sctx.lineTo(seg.x2, seg.y2);
      sctx.stroke();
    }
    sctx.restore();

    sctx.fillStyle = '#5c3114';
    sctx.fillRect(g.LANE_X - 3, g.GATE_PIVOT_Y, 6, g.PF_H - g.GATE_PIVOT_Y);
    sctx.fillStyle = '#e3b859';
    sctx.fillRect(g.LANE_X - 1, g.GATE_PIVOT_Y, 2, g.PF_H - g.GATE_PIVOT_Y);

    sctx.save();
    sctx.translate(374, 608);
    sctx.rotate(-0.16);
    const ballyGrad = sctx.createRadialGradient(-4, -4, 2, 0, 0, 22);
    ballyGrad.addColorStop(0, '#ff594d');
    ballyGrad.addColorStop(1, '#9c120c');
    sctx.fillStyle = ballyGrad;
    sctx.beginPath();
    sctx.ellipse(0, 0, 20, 13, 0, 0, Math.PI * 2);
    sctx.fill();
    sctx.strokeStyle = '#f2cf78';
    sctx.lineWidth = 1.2;
    sctx.stroke();
    sctx.fillStyle = '#fff5d6';
    sctx.font = 'italic bold 10px Playfair Display, Georgia, serif';
    sctx.textAlign = 'center';
    sctx.textBaseline = 'middle';
    sctx.fillText('Bally', 0, 0.5);
    sctx.restore();

    for (const h of physics.holes) {
      sctx.save();
      sctx.fillStyle = '#f3d47d';
      sctx.beginPath();
      sctx.arc(h.x, h.y, h.r + 3.2, 0, Math.PI * 2);
      sctx.fill();
      sctx.strokeStyle = '#5e3410';
      sctx.lineWidth = 1.5;
      sctx.stroke();

      const pocketGrad = sctx.createRadialGradient(h.x, h.y - 2, 2, h.x, h.y, h.r);
      pocketGrad.addColorStop(0, '#070504');
      pocketGrad.addColorStop(0.75, '#17100a');
      pocketGrad.addColorStop(1, '#362312');
      sctx.fillStyle = pocketGrad;
      sctx.beginPath();
      sctx.arc(h.x, h.y, h.r, 0, Math.PI * 2);
      sctx.fill();

      if (h.isReturn) {
        sctx.fillStyle = '#a81814';
        sctx.font = 'bold 11.5px Oswald, sans-serif';
        sctx.textAlign = 'center';
        sctx.textBaseline = 'alphabetic';
        sctx.fillText('BALL RETURN', h.x, h.y - 20);
      } else {
        const by = h.y + h.r + 8.5;
        sctx.fillStyle = h.badgeColor === 'red' ? '#cf231e' : '#e6a022';
        sctx.beginPath();
        sctx.arc(h.x, by, 8.8, 0, Math.PI * 2);
        sctx.fill();
        sctx.strokeStyle = '#fff3d1';
        sctx.lineWidth = 1.2;
        sctx.stroke();

        sctx.fillStyle = h.badgeColor === 'red' ? '#ffffff' : '#241205';
        sctx.font = 'bold 9.5px Oswald, sans-serif';
        sctx.textAlign = 'center';
        sctx.textBaseline = 'middle';
        sctx.fillText(String(h.num), h.x, by + 0.5);
      }
      sctx.restore();
    }

    for (const p of physics.posts) {
      sctx.save();
      sctx.fillStyle = 'rgba(0, 0, 0, 0.25)';
      sctx.beginPath();
      sctx.arc(p.x + 1.5, p.y + 2, p.r + 0.5, 0, Math.PI * 2);
      sctx.fill();

      sctx.fillStyle = '#f8f0d8';
      sctx.beginPath();
      sctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      sctx.fill();
      sctx.strokeStyle = '#472a12';
      sctx.lineWidth = 1.4;
      sctx.stroke();

      sctx.fillStyle = p.color === 'red' ? '#d92620' : '#f2bc2e';
      sctx.beginPath();
      sctx.arc(p.x, p.y, p.r * 0.64, 0, Math.PI * 2);
      sctx.fill();

      sctx.fillStyle = 'rgba(255, 255, 255, 0.72)';
      sctx.beginPath();
      sctx.arc(p.x - p.r * 0.22, p.y - p.r * 0.22, p.r * 0.22, 0, Math.PI * 2);
      sctx.fill();
      sctx.restore();
    }
  }

  function loadTable(nextTable) {
    table = nextTable;
    customPlayfieldImg = null;
    if (table.assets && table.assets.playfieldImage) {
      const img = new Image();
      img.onload = () => {
        customPlayfieldImg = img;
        buildStaticCache();
      };
      img.src = table.assets.playfieldImage;
    }
    buildStaticCache();
  }

  function resize() {
    const rect = wrapper.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.max(1, Math.floor(rect.width * dpr));
    canvas.height = Math.max(1, Math.floor(rect.height * dpr));
  }

  function getCanvasTransform() {
    const g = table ? table.geometry : { PF_W: 460, PF_H: 760 };
    const totalH = g.PF_H + STATIC_TOP_PAD;
    const scale = Math.min(canvas.width / g.PF_W, canvas.height / totalH);
    const offsetX = (canvas.width - g.PF_W * scale) / 2;
    const offsetY = (canvas.height - totalH * scale) / 2 + STATIC_TOP_PAD * scale;
    return { scale, offsetX, offsetY };
  }

  function drawSteelBall(x, y, r, alpha = 1) {
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.fillStyle = 'rgba(0, 0, 0, 0.32)';
    ctx.beginPath();
    ctx.arc(x + 2, y + 2.5, r, 0, Math.PI * 2);
    ctx.fill();

    const grad = ctx.createRadialGradient(x - r * 0.32, y - r * 0.35, r * 0.12, x, y, r);
    grad.addColorStop(0, '#ffffff');
    grad.addColorStop(0.32, '#dce3ea');
    grad.addColorStop(0.75, '#6e7b88');
    grad.addColorStop(1, '#262d34');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function draw(nowMs) {
    if (!table) return;
    const g = table.geometry;
    const { scale, offsetX, offsetY } = getCanvasTransform();
    const { plungerPull, gateOpen, gateSpringAnim, leftRubberFlash, nudgeShakeX, nudgeShakeY } = physics.getRenderState();

    const topExtra = offsetY / scale;
    const bottomExtra = (canvas.height - (offsetY + g.PF_H * scale)) / scale;
    const leftExtra = offsetX / scale;
    const rightExtra = (canvas.width - (offsetX + g.PF_W * scale)) / scale;

    ctx.save();
    ctx.setTransform(scale, 0, 0, scale, offsetX + nudgeShakeX * scale, offsetY + nudgeShakeY * scale);

    const fullTop = -Math.ceil(topExtra) - 6;
    const fullBot = g.PF_H + Math.ceil(bottomExtra) + 6;
    const fullLeft = -Math.ceil(leftExtra) - 6;
    const fullRight = g.PF_W + Math.ceil(rightExtra) + 6;

    const bgWood = ctx.createLinearGradient(0, fullTop, g.PF_W, fullBot);
    bgWood.addColorStop(0, '#d69d5a');
    bgWood.addColorStop(0.5, '#c28340');
    bgWood.addColorStop(1, '#9e6329');
    ctx.fillStyle = bgWood;
    ctx.fillRect(fullLeft, fullTop, fullRight - fullLeft, fullBot - fullTop);

    ctx.strokeStyle = 'rgba(72, 36, 10, 0.1)';
    ctx.lineWidth = 1.5;
    for (let x = fullLeft; x < fullRight; x += 12) {
      ctx.beginPath();
      ctx.moveTo(x, fullTop);
      ctx.lineTo(x + Math.sin(x * 0.2) * 5, fullBot);
      ctx.stroke();
    }

    if (topExtra > STATIC_TOP_PAD) {
      const topShade = ctx.createLinearGradient(0, fullTop, 0, -STATIC_TOP_PAD);
      topShade.addColorStop(0, 'rgba(62, 30, 8, 0.26)');
      topShade.addColorStop(1, 'rgba(62, 30, 8, 0)');
      ctx.fillStyle = topShade;
      ctx.fillRect(fullLeft, fullTop, fullRight - fullLeft, -STATIC_TOP_PAD - fullTop);
    }

    if (bottomExtra > 1) {
      ctx.strokeStyle = '#5c3114';
      ctx.lineWidth = 22;
      ctx.beginPath();
      ctx.moveTo(11, g.PF_H - 2);
      ctx.lineTo(11, fullBot);
      ctx.moveTo(457, g.PF_H - 2);
      ctx.lineTo(457, fullBot);
      ctx.stroke();

      ctx.strokeStyle = '#e3b859';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(22, g.PF_H - 2);
      ctx.lineTo(22, fullBot);
      ctx.moveTo(446, g.PF_H - 2);
      ctx.lineTo(446, fullBot);
      ctx.stroke();

      ctx.fillStyle = '#5c3114';
      ctx.fillRect(g.LANE_X - 3, g.PF_H - 2, 6, fullBot - g.PF_H + 4);
      ctx.fillStyle = '#e3b859';
      ctx.fillRect(g.LANE_X - 1, g.PF_H - 2, 2, fullBot - g.PF_H + 4);
    }

    ctx.drawImage(staticCanvas, 0, -STATIC_TOP_PAD, g.PF_W, g.PF_H + STATIC_TOP_PAD);

    // Cylindrical Upper-Left Rubber Stopper with Wide-Head Screw & Washer
    ctx.save();
    const stopperX = 35;
    const stopperY = 178;
    const softness = state.leftArchRubber ?? 0.90;
    const stopperR = 12.2 + (1 - softness) * 1.4 + leftRubberFlash * 1.2;

    ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';
    ctx.beginPath();
    ctx.arc(stopperX + 2, stopperY + 2.5, stopperR + 0.5, 0, Math.PI * 2);
    ctx.fill();

    const rubberGrad = ctx.createRadialGradient(stopperX - 3, stopperY - 3, 2, stopperX, stopperY, stopperR);
    rubberGrad.addColorStop(0, leftRubberFlash > 0.1 ? '#fff7b0' : '#e6ef8a');
    rubberGrad.addColorStop(0.65, '#c9d65c');
    rubberGrad.addColorStop(1, '#8c9934');
    ctx.fillStyle = rubberGrad;
    ctx.beginPath();
    ctx.arc(stopperX, stopperY, stopperR, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#525c1d';
    ctx.lineWidth = 1.4;
    ctx.stroke();

    ctx.strokeStyle = 'rgba(255, 255, 220, 0.55)';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.arc(stopperX, stopperY, stopperR * 0.78, 0, Math.PI * 2);
    ctx.stroke();

    ctx.fillStyle = '#d4dce3';
    ctx.beginPath();
    ctx.arc(stopperX, stopperY, 5.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#4a535c';
    ctx.lineWidth = 1.1;
    ctx.stroke();

    const screwAngle = (1 - softness) * Math.PI * 1.5;
    ctx.save();
    ctx.translate(stopperX, stopperY);
    ctx.rotate(screwAngle);
    ctx.strokeStyle = '#262b30';
    ctx.lineWidth = 1.6;
    ctx.beginPath();
    ctx.moveTo(-3.8, 0);
    ctx.lineTo(3.8, 0);
    ctx.stroke();
    ctx.restore();
    ctx.restore();

    for (const card of physics.apronCards) {
      ctx.save();
      ctx.fillStyle = 'rgba(0, 0, 0, 0.25)';
      ctx.beginPath();
      ctx.roundRect(card.x + 2, card.y + 3, card.w, card.h, 6);
      ctx.fill();

      ctx.fillStyle = card.hover ? '#fff9e6' : '#f7eed2';
      ctx.beginPath();
      ctx.roundRect(card.x, card.y, card.w, card.h, 6);
      ctx.fill();

      ctx.lineWidth = card.hover ? 2.5 : 1.5;
      ctx.strokeStyle = card.hover ? '#f0b835' : card.accent;
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      ctx.fillStyle = card.accent;
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.fillText(card.title, card.x + card.w / 2, card.y + 15);

      ctx.fillStyle = '#332417';
      ctx.font = '600 7.6px Inter, sans-serif';
      card.lines.forEach((line, idx) => {
        ctx.fillText(line, card.x + card.w / 2, card.y + 28 + idx * 10.2);
      });

      ctx.fillStyle = card.accent;
      ctx.font = 'bold 7.5px Oswald, sans-serif';
      ctx.fillText(card.cta, card.x + card.w / 2, card.y + card.h - 6);
      ctx.restore();
    }

    ctx.save();
    ctx.translate(g.LANE_X, g.GATE_PIVOT_Y);
    ctx.fillStyle = '#d4a64a';
    ctx.beginPath();
    ctx.arc(0, 0, 5.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#3b2410';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    const swingAngle = -0.26 - gateOpen * 0.65 - gateSpringAnim * 0.45;
    ctx.rotate(swingAngle);
    ctx.strokeStyle = '#f2f6fa';
    ctx.lineWidth = 3.2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0, -56);
    ctx.stroke();
    ctx.fillStyle = '#db2b25';
    ctx.beginPath();
    ctx.arc(0, -55, 3.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    for (const st of physics.starTargets) {
      const isLit = !state.tilted && ((st.id === 'spot25' && state.spot25Lit) || (st.id === 'spot10' && state.spot10Lit));
      ctx.save();
      if (isLit || st.flash > 0.1) {
        ctx.fillStyle = st.id === 'spot25' ? 'rgba(255, 190, 59, 0.38)' : 'rgba(255, 77, 59, 0.38)';
        ctx.beginPath();
        ctx.arc(st.x, st.y, st.r + 7 + st.flash * 5, 0, Math.PI * 2);
        ctx.fill();
      }
      drawStarOn(ctx, st.x, st.y, 5, st.r, st.r * 0.48);
      ctx.fillStyle = isLit ? (st.id === 'spot25' ? '#fff099' : '#ff9a8a') : '#e3c766';
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#8f241e';
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      ctx.lineJoin = 'round';
      ctx.lineWidth = 3;
      ctx.strokeStyle = 'rgba(255, 248, 210, 0.92)';
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.strokeText('HIT WHEN LIT', st.x, st.y - 36);
      ctx.fillStyle = '#24140a';
      ctx.fillText('HIT WHEN LIT', st.x, st.y - 36);
      ctx.font = 'bold 11px Oswald, sans-serif';
      ctx.strokeText(st.label, st.x, st.y - 24);
      ctx.fillStyle = '#b81d18';
      ctx.fillText(st.label, st.x, st.y - 24);
      ctx.restore();
    }

    for (const sb of physics.settledBalls) {
      if (!state.tilted && state.lastLitNumber === sb.num) {
        const pulse = 0.5 + 0.5 * Math.sin(nowMs * 0.008);
        ctx.save();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 3.5 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.strokeStyle = '#ff251a';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 6 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
      drawSteelBall(sb.x, sb.y, g.BALL_R * 0.92);
    }

    if (state.testMode && hoveredHoleNum !== null) {
      const hh = physics.holes.find(h => !h.isReturn && h.num === hoveredHoleNum);
      if (hh) {
        ctx.save();
        ctx.strokeStyle = hh.occupied ? '#ffcf54' : '#42e87a';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.arc(hh.x, hh.y, hh.r + 5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
    }

    const rodTopY = g.PF_H - 84 + plungerPull * 46;
    ctx.save();
    const gaugeTop = g.PF_H - 84;
    const gaugeBot = g.PF_H - 38;
    for (let i = 0; i <= 10; i++) {
      const ty = gaugeTop + (i / 10) * (gaugeBot - gaugeTop);
      const isMajor = i % 2 === 0;
      ctx.strokeStyle = isMajor ? 'rgba(255, 224, 130, 0.9)' : 'rgba(255, 224, 130, 0.45)';
      ctx.lineWidth = isMajor ? 1.5 : 1;
      ctx.beginPath();
      ctx.moveTo(g.LANE_X + 3, ty);
      ctx.lineTo(g.LANE_X + (isMajor ? 9 : 6.5), ty);
      ctx.stroke();
    }

    if (plungerPull > 0.01) {
      const fillH = plungerPull * (gaugeBot - gaugeTop);
      const barGrad = ctx.createLinearGradient(0, gaugeTop, 0, gaugeBot);
      barGrad.addColorStop(0, '#42e87a');
      barGrad.addColorStop(0.55, '#ffcf54');
      barGrad.addColorStop(1, '#ff3b2f');
      ctx.fillStyle = barGrad;
      ctx.fillRect(g.LANE_X + 3, gaugeTop, 4, fillH);
    }

    ctx.strokeStyle = '#9aa6b2';
    ctx.lineWidth = 1.6;
    const springTop = rodTopY + 10;
    const springBot = g.PF_H - 42;
    const coils = 7;
    if (springBot > springTop + 4) {
      ctx.beginPath();
      for (let i = 0; i <= coils; i++) {
        const sy = springTop + (i / coils) * (springBot - springTop);
        const sx = g.LANE_CENTER + (i % 2 === 0 ? -5.5 : 5.5);
        if (i === 0) ctx.moveTo(g.LANE_CENTER, sy);
        else ctx.lineTo(sx, sy);
      }
      ctx.stroke();
    }

    ctx.fillStyle = '#d4dce3';
    ctx.fillRect(g.LANE_CENTER - 3, rodTopY + 8, 6, g.PF_H - rodTopY);
    ctx.fillStyle = '#242220';
    ctx.beginPath();
    ctx.roundRect(g.LANE_CENTER - 7, rodTopY, 14, 10, 3);
    ctx.fill();
    ctx.fillStyle = '#4a240e';
    ctx.beginPath();
    ctx.roundRect(g.LANE_CENTER - 13, g.PF_H - 42, 26, 44, 4);
    ctx.fill();
    ctx.strokeStyle = '#e3b859';
    ctx.lineWidth = 1.8;
    ctx.stroke();

    if (plungerPull > 0.01) {
      const pct = Math.round(plungerPull * 100);
      ctx.fillStyle = 'rgba(18, 12, 6, 0.9)';
      ctx.strokeStyle = '#ffcf54';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(g.LANE_X - 36, rodTopY - 12, 34, 18, 4);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = '#fff0b3';
      ctx.font = 'bold 10px Share Tech Mono, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${pct}%`, g.LANE_X - 19, rodTopY - 3);
    }
    ctx.restore();

    if (physics.ball.active) {
      drawSteelBall(physics.ball.x, physics.ball.y, g.BALL_R);
    }

    if (state.testMode) {
      ctx.save();
      ctx.fillStyle = 'rgba(20, 12, 6, 0.86)';
      ctx.strokeStyle = state.heldBall ? '#42e87a' : '#ffcf54';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.roundRect(44, 8, 340, 26, 6);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = state.heldBall ? '#8affb0' : '#ffdf78';
      ctx.font = 'bold 11px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(
        state.heldBall
          ? 'HOLDING BALL — CLICK EMPTY HOLE TO DROP (OR OUTSIDE TO REMOVE)'
          : 'GLASS OFF (TEST) — CLICK ANY HOLE TO DROP OR PICK UP A BALL',
        214,
        21
      );
      ctx.restore();

      if (state.heldBall && pointerPos.x > 0 && pointerPos.y > 0) {
        drawSteelBall(pointerPos.x, pointerPos.y, g.BALL_R * 1.15, 0.92);
      }
    }

    ctx.restore();
  }

  return {
    loadTable,
    resize,
    getCanvasTransform,
    draw,
    setPointerInfo: (pt, holeNum) => {
      pointerPos = pt;
      hoveredHoleNum = holeNum;
    }
  };
}
"""

# =============================================================================
# 7. UPDATED BACKGLASS UI (Renders Magic Squares grid + clockwise rotation)
# =============================================================================
BACKGLASS_JS = r"""
import {
  getCellNumber,
  getMagicSquareInfo,
  evaluateWins,
  areKnobsUnlocked,
  isAllMaxed
} from '../engine/bingoRules.js';

const FLASH_LAMP_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds5x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10',
  'lampExtra1', 'lampExtra2', 'lampExtra3'
];
const BET_SCAN_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds5x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10'
];
const EXTRA_SCAN_IDS = ['lampExtra1', 'lampExtra2', 'lampExtra3'];
const SQ_NAMES = ['A', 'B', 'C', 'D'];

export function createBackglassUI({ state, getTable, audio, physics, onStartNewGame }) {
  let creditAnimTimer = null;
  let betFlashTimer = null;
  let pendingBetCommit = null;

  function initCreditWheels() {
    for (let w = 0; w < 3; w++) {
      const strip = document.getElementById(`creditWheel${w}`);
      if (!strip) continue;
      strip.innerHTML = '';
      for (let d = 0; d <= 9; d++) {
        const div = document.createElement('div');
        div.className = 'credit-digit';
        div.textContent = d;
        strip.appendChild(div);
      }
    }
    renderCreditWheels(state.credits);
  }

  function renderCreditWheels(val) {
    const clamped = Math.max(0, Math.min(999, Math.floor(val)));
    const str = String(clamped).padStart(3, '0');
    for (let w = 0; w < 3; w++) {
      const digit = parseInt(str[w], 10);
      const strip = document.getElementById(`creditWheel${w}`);
      if (strip) strip.style.transform = `translateY(${-digit * 28}px)`;
    }
  }

  function animateCreditsTo(target, withSound = false) {
    if (creditAnimTimer) clearInterval(creditAnimTimer);
    creditAnimTimer = setInterval(() => {
      if (state.displayedCredits === target) {
        clearInterval(creditAnimTimer);
        creditAnimTimer = null;
        return;
      }
      state.displayedCredits += state.displayedCredits < target ? 1 : -1;
      renderCreditWheels(state.displayedCredits);
      if (withSound) audio.playCounterStep();
    }, 65);
  }

  function setStatus(msg) {
    const el = document.getElementById('statusTicker');
    if (el) el.textContent = msg;
  }

  function clearBetFlashClasses() {
    FLASH_LAMP_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.classList.remove('lamp-flash-step');
    });
  }

  function flushPendingBetFlash() {
    if (betFlashTimer) {
      clearInterval(betFlashTimer);
      betFlashTimer = null;
    }
    clearBetFlashClasses();
    if (pendingBetCommit) {
      const commitFn = pendingBetCommit;
      pendingBetCommit = null;
      commitFn();
    }
  }

  function triggerAwardBurst(lampIds) {
    lampIds.forEach(id => {
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.remove('lamp-flash-award');
      void el.offsetWidth;
      el.classList.add('lamp-flash-award');
    });
  }

  function applyTableTheme(table) {
    document.title = `${table.manufacturer} — ${table.name} Bingo Pinball`;
    const titleEl = document.getElementById('marqueeTitle');
    const mfgEl = document.getElementById('marqueeMfg');
    if (titleEl) titleEl.textContent = table.name;
    if (mfgEl) mfgEl.textContent = table.manufacturer;

    const root = document.documentElement.style;
    if (table.theme?.glassBg) root.setProperty('--glass-bg', table.theme.glassBg);
    if (table.theme?.marqueeBg) root.setProperty('--marquee-bg', table.theme.marqueeBg);

    const panel = document.getElementById('backglassPanel');
    if (panel) {
      if (table.assets?.backglassImage) {
        panel.style.backgroundImage = `url('${table.assets.backglassImage}')`;
      } else {
        panel.style.backgroundImage = '';
      }
    }

    const isSq = Boolean(table.features?.magicSquares);
    const linesHdr = document.getElementById('magicLinesHeader');
    const sqHdr = document.getElementById('magicSquaresHeader');
    const linesTray = document.getElementById('magicKnobsTray');
    const sqTray = document.getElementById('magicSquaresTray');

    if (linesHdr) linesHdr.classList.toggle('hidden', isSq);
    if (sqHdr) sqHdr.classList.toggle('hidden', !isSq);
    if (linesTray) {
      linesTray.classList.toggle('hidden', isSq);
      linesTray.classList.toggle('flex', !isSq);
    }
    if (sqTray) {
      sqTray.classList.toggle('hidden', !isSq);
      sqTray.classList.toggle('flex', isSq);
    }
  }

  function openModal(id, focusSectionId = null) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    if (focusSectionId) {
      const sec = document.getElementById(focusSectionId);
      if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function closeModal(id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }

  function applyInclination(deg) {
    const clamped = Math.max(0.2, Math.min(6.0, parseFloat(deg) || 0.7));
    state.inclinationDeg = Math.round(clamped * 10) / 10;
    document.getElementById('inclinationSlider').value = state.inclinationDeg;
    document.getElementById('inclinationReadout').textContent = `${state.inclinationDeg.toFixed(1)}°`;
    document.getElementById('inclinationBadge').textContent = `${state.inclinationDeg.toFixed(1)}°`;
    const pct = ((state.inclinationDeg - 0.2) / (6.0 - 0.2)) * 84;
    document.getElementById('spiritBubble').style.left = `${Math.max(4, Math.min(84, pct))}%`;
  }

  function applyLeftRubber(pctVal) {
    const pct = Math.max(0, Math.min(100, parseInt(pctVal, 10) || 0));
    state.leftArchRubber = pct / 100;
    const slider = document.getElementById('leftRubberSlider');
    const readout = document.getElementById('leftRubberReadout');
    if (slider) slider.value = pct;
    if (readout) readout.textContent = `${pct}%`;
  }

  function updateUI() {
    const table = getTable();
    const isSq = Boolean(table.features?.magicSquares);
    const knobsOk = areKnobsUnlocked(state, table);

    const grid = document.getElementById('bingoGrid');
    grid.innerHTML = '';
    for (let r = 0; r < 5; r++) {
      for (let c = 0; c < 5; c++) {
        const num = getCellNumber(state, r, c, table);
        const cell = document.createElement('div');
        cell.className = 'bingo-cell text-lg sm:text-2xl';

        if (isSq) {
          const sqInfo = getMagicSquareInfo(r, c);
          if (sqInfo) {
            cell.classList.add(`magic-sq-${sqInfo.sq}`);
            if (knobsOk) {
              cell.classList.add('sq-clickable');
              cell.title = `Click to rotate Square ${SQ_NAMES[sqInfo.sq]} clockwise`;
              cell.addEventListener('click', () => rotateMagicSquare(sqInfo.sq));
            }
          } else {
            cell.classList.add('fixed-cross');
            if (r === 2 && c === 2) cell.classList.add('center-16');
          }
        } else if (c < 3 && table.features.magicLines) {
          cell.classList.add('magic-col');
        }

        if (!state.tilted && state.litNumbers.has(num)) cell.classList.add('lit');
        if (!state.tilted && state.winCells.has(`${r},${c}`)) cell.classList.add('win-line');
        if (!state.tilted && state.lastLitNumber === num) cell.classList.add('last-drop');
        cell.textContent = num;

        // Add subtle A/B/C/D corner tag on the outer corner of each 2x2 Magic Square
        if (isSq) {
          if (r === 0 && c === 0) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-amber-300">A</span>');
          if (r === 0 && c === 4) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-sky-300">B</span>');
          if (r === 4 && c === 0) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-emerald-300">C</span>');
          if (r === 4 && c === 4) cell.insertAdjacentHTML('beforeend', '<span class="sq-tag text-rose-300">D</span>');
        }
        grid.appendChild(cell);
      }
    }

    const dirLabels = ['UP', '↓1', '↓2', '↑2', '↑1'];
    for (let c = 0; c < 3; c++) {
      const el = document.getElementById(`colDir${c}`);
      if (el) el.textContent = dirLabels[state.colOffsets[c]];
    }

    const btnTest = document.getElementById('btnTestMode');
    if (btnTest) {
      btnTest.textContent = state.testMode ? '🔧 GLASS OFF' : '🔧 TEST';
      btnTest.className = state.testMode
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-emerald-300 to-emerald-500 text-stone-950 font-oswald font-bold text-[11px] border border-emerald-100 shadow ring-2 ring-emerald-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }

    const lampMagic = document.getElementById('lampMagicLines');
    const lampTurn = document.getElementById('lampTurnKnobs');
    if (lampMagic) lampMagic.textContent = isSq ? 'MAGIC SQUARES' : 'MAGIC LINES';
    if (lampTurn) lampTurn.textContent = isSq ? 'ROTATE SQUARES NOW' : 'TURN KNOBS NOW';

    lampMagic.classList.toggle('lamp-amber-lit', !state.tilted && state.magicLinesLevel > 0);
    document.getElementById('lampBefore4th').classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 1);
    document.getElementById('lampBefore5th').classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 2);
    lampTurn.classList.toggle('lamp-green-lit', knobsOk);

    for (let c = 0; c < 3; c++) {
      document.getElementById(`knob${c}Up`).disabled = !knobsOk;
      document.getElementById(`knob${c}Down`).disabled = !knobsOk;
    }
    for (let s = 0; s < 4; s++) {
      const sqBtn = document.getElementById(`sq${s}Btn`);
      if (sqBtn) sqBtn.disabled = !knobsOk;
    }

    const mult = table.oddsSteps[state.oddsIndex];
    table.oddsSteps.forEach((m, idx) => {
      const el = document.getElementById(`odds${m}x`);
      if (el) el.classList.toggle('lamp-amber-lit', !state.tilted && idx <= state.oddsIndex);
    });
    document.getElementById('pay3').textContent = `${table.payouts[3] * mult} CR`;
    document.getElementById('pay4').textContent = `${table.payouts[4] * mult} CR`;
    document.getElementById('pay5').textContent = `${table.payouts[5] * mult} CR`;

    document.getElementById('lampSpot25').classList.toggle('lamp-amber-lit', !state.tilted && state.spot25Lit);
    document.getElementById('lampSpot10').classList.toggle('lamp-red-lit', !state.tilted && state.spot10Lit);

    for (let i = 1; i <= 3; i++) {
      document.getElementById(`lampExtra${i}`).classList.toggle('lamp-amber-lit', state.extraBallsAwarded >= i);
    }

    document.getElementById('gamesPlayedDisplay').textContent = String(state.gamesPlayed).padStart(3, '0');
    document.getElementById('ballsLeftDisplay').textContent = String(state.ballsRemaining).padStart(2, '0');
    document.getElementById('winDisplay').textContent = String(state.currentWin).padStart(3, '0');
    document.getElementById('lampDanger').classList.toggle('lamp-amber-lit', state.tiltMeter >= 55 && !state.tilted);
    document.getElementById('lampTilt').classList.toggle('lamp-red-lit', state.tilted);
    document.getElementById('tiltBar').style.width = `${state.tiltMeter}%`;

    const btnBet = document.getElementById('btnBet');
    btnBet.textContent = state.phase === 'EXTRA_OR_COLLECT' ? 'NEW GAME (1 CR)' : 'BET / ADVANCE (1 CR)';
    btnBet.disabled = state.phase === 'PLAYING' || state.phase === 'PAYING';

    const btnExtra = document.getElementById('btnExtraBall');
    btnExtra.disabled = !(state.phase === 'EXTRA_OR_COLLECT' && state.extraBallsAwarded < table.features.extraBallsMax && !state.tilted);

    const btnCollect = document.getElementById('btnCollect');
    btnCollect.disabled = !(state.currentWin > 0 && (state.phase === 'EXTRA_OR_COLLECT' || state.testMode));

    const btnLaunch = document.getElementById('btnLaunch');
    btnLaunch.disabled = !(physics.ball.active && physics.ball.inLane);
  }

  function handleBetAdvance() {
    const table = getTable();
    const isSq = Boolean(table.features?.magicSquares);
    const featureLabel = isSq ? 'MAGIC SQUARES' : 'MAGIC LINES';
    audio.ensureContext();
    flushPendingBetFlash();

    if (state.phase === 'EXTRA_OR_COLLECT') {
      if (state.currentWin > 0) {
        collectWin(true);
        return;
      }
      onStartNewGame(true);
      return;
    }

    if (state.phase !== 'BETTING' || state.ballsShot > 0) {
      setStatus('BETTING LOCKED AFTER BALL 1 IS SHOT!');
      return;
    }

    if (state.stopWhenMaxed && isAllMaxed(state, table)) {
      setStatus('ALL FEATURES & ODDS MAXED OUT! READY TO LAUNCH BALL 1!');
      return;
    }

    if (!state.freePlay && state.credits < 1) {
      setStatus('NO CREDITS LEFT! PRESS +10 CREDITS TO CONTINUE.');
      return;
    }

    if (!state.freePlay) {
      state.credits -= 1;
      animateCreditsTo(state.credits, true);
    }

    audio.playRelayClick(1.15);

    const upgrades = [];
    if (state.oddsIndex < table.oddsSteps.length - 1) upgrades.push('odds');
    if ((table.features.magicLines || table.features.magicSquares) && state.magicLinesLevel < 2) upgrades.push('magic');
    if (!state.spot25Lit) upgrades.push('spot25');
    if (!state.spot10Lit) upgrades.push('spot10');

    if (upgrades.length === 0) {
      setStatus('ALL FEATURES MAXED! SHOOT BALL 1!');
      updateUI();
      return;
    }

    const earnedCount =
      state.oddsIndex +
      state.magicLinesLevel +
      (state.spot25Lit ? 1 : 0) +
      (state.spot10Lit ? 1 : 0);
    const advanceChance = Math.max(0.32, 0.62 - earnedCount * 0.05);
    const didAdvance = Math.random() < advanceChance;
    const pick = didAdvance ? upgrades[Math.floor(Math.random() * upgrades.length)] : null;

    const commitAward = () => {
      if (!pick) {
        audio.playRelayClick(0.82);
        setStatus('NO ADVANCE THIS CREDIT — FEED ANOTHER (1 CR) OR SHOOT BALL 1!');
        updateUI();
        return;
      }

      let awardLampIds = [];
      let dingPitch = 1.0;

      if (pick === 'odds') {
        state.oddsIndex++;
        const m = table.oddsSteps[state.oddsIndex];
        awardLampIds = [`odds${m}x`];
        dingPitch = 0.96 + state.oddsIndex * 0.08;
        setStatus(`ODDS STEPPED UP TO ${m}X!`);
      } else if (pick === 'magic') {
        state.magicLinesLevel++;
        awardLampIds = state.magicLinesLevel === 1
          ? ['lampMagicLines', 'lampBefore4th', 'lampTurnKnobs']
          : ['lampMagicLines', 'lampBefore5th', 'lampTurnKnobs'];
        dingPitch = state.magicLinesLevel === 1 ? 1.08 : 1.18;
        setStatus(state.magicLinesLevel === 1
          ? `${featureLabel} LIT! ADJUST BEFORE 4TH BALL!`
          : `${featureLabel} UPGRADED! ADJUST BEFORE 5TH BALL!`);
      } else if (pick === 'spot25') {
        state.spot25Lit = true;
        awardLampIds = ['lampSpot25'];
        dingPitch = 1.12;
        setStatus('★ SPOTS 25 LIT! ROLL OVER LEFT STAR TO SPOT #25 FREE!');
      } else if (pick === 'spot10') {
        state.spot10Lit = true;
        awardLampIds = ['lampSpot10'];
        dingPitch = 1.22;
        setStatus('★ SPOTS 10 LIT! ROLL OVER RIGHT STAR TO SPOT #10 FREE!');
      }

      updateUI();
      triggerAwardBurst(awardLampIds);
      audio.playStepperDing(dingPitch);
    };

    pendingBetCommit = commitAward;
    let step = 0;
    const totalSteps = 5;
    const scanPool = [...BET_SCAN_IDS];
    setStatus('STEPPING RELAY...');

    const flashOneStep = () => {
      clearBetFlashClasses();
      const id1 = scanPool[(step * 2 + Math.floor(Math.random() * 3)) % scanPool.length];
      const id2 = scanPool[(step * 2 + 4) % scanPool.length];
      const el1 = document.getElementById(id1);
      const el2 = document.getElementById(id2);
      if (el1) el1.classList.add('lamp-flash-step');
      if (el2) el2.classList.add('lamp-flash-step');
      audio.playStepperTick(step);
      step++;

      if (step >= totalSteps) {
        clearInterval(betFlashTimer);
        betFlashTimer = null;
        setTimeout(() => flushPendingBetFlash(), 45);
      }
    };

    flashOneStep();
    betFlashTimer = setInterval(flashOneStep, 55);
  }

  function handleExtraBall() {
    const table = getTable();
    audio.ensureContext();
    flushPendingBetFlash();

    if (state.phase !== 'EXTRA_OR_COLLECT' || state.extraBallsAwarded >= table.features.extraBallsMax || state.tilted) return;
    if (!state.freePlay && state.credits < 1) {
      setStatus('OUT OF CREDITS FOR EXTRA BALL! PRESS +10 CREDITS.');
      return;
    }

    if (!state.freePlay) {
      state.credits -= 1;
      animateCreditsTo(state.credits, true);
    }

    state.extraBallAttempts++;
    audio.playRelayClick(1.22);

    const awardChances = [0.55, 0.45, 0.35];
    const wonExtra = Math.random() < (awardChances[state.extraBallsAwarded] ?? 0.35);

    const commitExtraBall = () => {
      if (wonExtra) {
        state.extraBallsAwarded++;
        state.ballsRemaining = 1;
        state.phase = 'PLAYING';
        physics.spawnBallInLane();
        updateUI();
        triggerAwardBurst([`lampExtra${state.extraBallsAwarded}`]);
        audio.playStepperDing(1.12 + state.extraBallsAwarded * 0.08);
        setStatus(`EXTRA BALL #${state.extraBallsAwarded} LIT! LAUNCH NOW!`);
      } else {
        audio.playRelayClick(0.85);
        setStatus('NO EXTRA BALL THIS CREDIT — TRY AGAIN (1 CR), COLLECT WIN, OR NEW GAME.');
        updateUI();
      }
    };

    pendingBetCommit = commitExtraBall;
    let step = 0;
    const totalSteps = 6;
    setStatus('CHECKING EXTRA BALL RELAY...');

    const flashExtraStep = () => {
      clearBetFlashClasses();
      const activeIdx = (step + Math.floor(Math.random() * 2)) % EXTRA_SCAN_IDS.length;
      const el = document.getElementById(EXTRA_SCAN_IDS[activeIdx]);
      if (el) el.classList.add('lamp-flash-step');
      audio.playStepperTick(step);
      step++;

      if (step >= totalSteps) {
        clearInterval(betFlashTimer);
        betFlashTimer = null;
        setTimeout(() => flushPendingBetFlash(), 55);
      }
    };

    flashExtraStep();
    betFlashTimer = setInterval(flashExtraStep, 60);
  }

  function collectWin(autoNewGame = false) {
    if (state.currentWin <= 0 || state.phase === 'PAYING') return;
    const prize = state.currentWin;
    state.phase = 'PAYING';
    state.credits = Math.min(999, state.credits + prize);
    state.currentWin = 0;
    animateCreditsTo(state.credits, true);
    audio.playWinChime();
    setStatus(`PAID ${prize} CREDITS! PRESS BET / ADVANCE FOR NEXT GAME.`);
    updateUI();

    setTimeout(() => {
      state.phase = 'EXTRA_OR_COLLECT';
      if (autoNewGame) onStartNewGame(true);
      else updateUI();
    }, 650);
  }

  function slideMagicColumn(colIndex, dir) {
    const table = getTable();
    if (!areKnobsUnlocked(state, table)) return;
    state.colOffsets[colIndex] = (state.colOffsets[colIndex] + dir + 5) % 5;
    audio.playKnobSlide();
    evaluateWins(state, table);
    updateUI();
  }

  function rotateMagicSquare(sqIndex) {
    const table = getTable();
    if (!table.features?.magicSquares || !areKnobsUnlocked(state, table)) return;
    state.squareRotations[sqIndex] = (state.squareRotations[sqIndex] + 1) % 4;
    audio.playKnobSlide();
    evaluateWins(state, table);
    updateUI();
  }

  return {
    initCreditWheels,
    animateCreditsTo,
    setStatus,
    flushPendingBetFlash,
    applyTableTheme,
    openModal,
    closeModal,
    applyInclination,
    applyLeftRubber,
    updateUI,
    handleBetAdvance,
    handleExtraBall,
    collectWin,
    slideMagicColumn,
    rotateMagicSquare
  };
}
"""

# =============================================================================
# 8. UPDATED INPUT CONTROLLER (Binds the 4 Magic Squares clockwise buttons)
# =============================================================================
INPUT_JS = r"""
export function bindInputs({
  canvas,
  audio,
  state,
  physics,
  renderer,
  backglass,
  onTestHoleClick,
  onTestStarClick,
  onTestClearHand,
  onToggleTestMode
}) {
  let isDraggingPlunger = false;
  let dragStartY = 0;

  function getLogicalPointer(e) {
    const rect = canvas.getBoundingClientRect();
    const dpr = canvas.width / Math.max(1, rect.width);
    const cx = (e.clientX - rect.left) * dpr;
    const cy = (e.clientY - rect.top) * dpr;
    const { scale, offsetX, offsetY } = renderer.getCanvasTransform();
    return {
      x: (cx - offsetX) / scale,
      y: (cy - offsetY) / scale
    };
  }

  function findHoleAt(pt) {
    for (const h of physics.holes) {
      if (h.isReturn) continue;
      if (Math.hypot(pt.x - h.x, pt.y - h.y) <= h.r + 7) {
        return h;
      }
    }
    return null;
  }

  function findStarAt(pt) {
    for (const st of physics.starTargets) {
      if (Math.hypot(pt.x - st.x, pt.y - st.y) <= st.r + 6) {
        return st;
      }
    }
    return null;
  }

  canvas.addEventListener('pointerdown', (e) => {
    audio.ensureContext();
    const pt = getLogicalPointer(e);

    if (state.testMode) {
      const hole = findHoleAt(pt);
      if (hole) {
        onTestHoleClick(hole);
        return;
      }
      const star = findStarAt(pt);
      if (star) {
        onTestStarClick(star);
        return;
      }
      if (state.heldBall) {
        onTestClearHand();
        return;
      }
    }

    for (const card of physics.apronCards) {
      if (pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h) {
        audio.playRelayClick(1.2);
        backglass.openModal('helpModal', card.id === 'stars' ? 'ruleSectionStars' : 'ruleSectionMagic');
        return;
      }
    }

    const g = physics.getTable().geometry;
    if (physics.ball.active && physics.ball.inLane && pt.x >= g.LANE_X - 8 && pt.y >= 460) {
      isDraggingPlunger = true;
      dragStartY = pt.y;
      canvas.setPointerCapture(e.pointerId);
    }
  });

  canvas.addEventListener('pointermove', (e) => {
    const pt = getLogicalPointer(e);
    let hoveringCard = false;
    for (const card of physics.apronCards) {
      card.hover = pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h;
      if (card.hover) hoveringCard = true;
    }

    const hoveredHole = state.testMode ? findHoleAt(pt) : null;
    renderer.setPointerInfo(pt, hoveredHole ? hoveredHole.num : null);

    const g = physics.getTable().geometry;
    const hoveringPlunger = physics.ball.active && physics.ball.inLane && pt.x >= g.LANE_X - 8 && pt.y >= 460;

    if (state.testMode && hoveredHole) {
      canvas.style.cursor = state.heldBall ? 'grabbing' : 'pointer';
    } else if (state.testMode && state.heldBall) {
      canvas.style.cursor = 'grabbing';
    } else {
      canvas.style.cursor = hoveringCard ? 'pointer' : (hoveringPlunger || isDraggingPlunger ? 'ns-resize' : 'default');
    }

    if (isDraggingPlunger) {
      const pullVal = Math.max(0, Math.min(1, (pt.y - dragStartY) / 95));
      physics.setPlungerPull(pullVal);
      const btnLaunch = document.getElementById('btnLaunch');
      if (btnLaunch) btnLaunch.textContent = pullVal > 0.01 ? `PULL: ${Math.round(pullVal * 100)}%` : 'PULL & LAUNCH';
    }
  });

  const endDrag = () => {
    if (isDraggingPlunger) {
      isDraggingPlunger = false;
      physics.releasePlunger();
    }
  };
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);

  document.getElementById('btnBet').addEventListener('click', () => backglass.handleBetAdvance());
  document.getElementById('btnExtraBall').addEventListener('click', () => backglass.handleExtraBall());
  document.getElementById('btnCollect').addEventListener('click', () => backglass.collectWin(false));
  document.getElementById('btnInsertCoin').addEventListener('click', () => {
    audio.ensureContext();
    state.credits = Math.min(999, state.credits + 10);
    backglass.animateCreditsTo(state.credits, true);
    backglass.setStatus('+10 CREDITS ADDED! PRESS BET / ADVANCE OR LAUNCH!');
  });

  const btnTestMode = document.getElementById('btnTestMode');
  if (btnTestMode) {
    btnTestMode.addEventListener('click', () => {
      audio.ensureContext();
      onToggleTestMode();
    });
  }

  const btnLaunch = document.getElementById('btnLaunch');
  btnLaunch.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    audio.ensureContext();
    if (physics.ball.active && physics.ball.inLane) physics.setPullingPlunger(true);
  });
  const releaseBtnLaunch = (e) => {
    e.preventDefault();
    if (physics.isPullingPlunger()) physics.releasePlunger();
  };
  btnLaunch.addEventListener('pointerup', releaseBtnLaunch);
  btnLaunch.addEventListener('pointerleave', () => {
    if (physics.isPullingPlunger()) physics.releasePlunger();
  });

  document.getElementById('btnNudgeLeft').addEventListener('click', () => physics.applyNudge(-1, -0.25));
  document.getElementById('btnNudgeUp').addEventListener('click', () => physics.applyNudge(0, -1));
  document.getElementById('btnNudgeRight').addEventListener('click', () => physics.applyNudge(1, -0.25));

  for (let c = 0; c < 3; c++) {
    document.getElementById(`knob${c}Up`).addEventListener('click', () => backglass.slideMagicColumn(c, -1));
    document.getElementById(`knob${c}Down`).addEventListener('click', () => backglass.slideMagicColumn(c, 1));
  }
  for (let s = 0; s < 4; s++) {
    const sqBtn = document.getElementById(`sq${s}Btn`);
    if (sqBtn) sqBtn.addEventListener('click', () => backglass.rotateMagicSquare(s));
  }

  document.getElementById('muteBtn').addEventListener('click', (e) => {
    audio.muted = !audio.muted;
    e.currentTarget.textContent = audio.muted ? '🔇' : '🔊';
  });
  document.getElementById('openSettingsBtn').addEventListener('click', () => backglass.openModal('settingsModal'));
  document.getElementById('closeSettingsBtn').addEventListener('click', () => backglass.closeModal('settingsModal'));
  document.getElementById('doneSettingsBtn').addEventListener('click', () => backglass.closeModal('settingsModal'));
  document.getElementById('closeHelpBtn').addEventListener('click', () => backglass.closeModal('helpModal'));
  document.getElementById('doneHelpBtn').addEventListener('click', () => backglass.closeModal('helpModal'));

  document.getElementById('inclinationSlider').addEventListener('input', (e) => backglass.applyInclination(e.target.value));
  document.querySelectorAll('.pitch-preset').forEach(btn => {
    btn.addEventListener('click', () => backglass.applyInclination(btn.dataset.pitch));
  });

  const leftRubberSlider = document.getElementById('leftRubberSlider');
  if (leftRubberSlider) {
    leftRubberSlider.addEventListener('input', (e) => backglass.applyLeftRubber(e.target.value));
  }
  document.querySelectorAll('.rubber-preset').forEach(btn => {
    btn.addEventListener('click', () => backglass.applyLeftRubber(btn.dataset.rubber));
  });

  document.getElementById('chkStopWhenMaxed').addEventListener('change', (e) => {
    state.stopWhenMaxed = e.target.checked;
  });
  document.getElementById('chkFreePlay').addEventListener('change', (e) => {
    state.freePlay = e.target.checked;
  });

  window.addEventListener('keydown', (e) => {
    if (e.code === 'Space' && !e.repeat && physics.ball.active && physics.ball.inLane) {
      e.preventDefault();
      audio.ensureContext();
      physics.setPullingPlunger(true);
    } else if (e.code === 'ArrowLeft' || e.code === 'KeyA') {
      physics.applyNudge(-1, -0.25);
    } else if (e.code === 'ArrowRight' || e.code === 'KeyD') {
      physics.applyNudge(1, -0.25);
    } else if (e.code === 'ArrowUp' || e.code === 'KeyW') {
      physics.applyNudge(0, -1);
    }
  });
  window.addEventListener('keyup', (e) => {
    if (e.code === 'Space' && physics.isPullingPlunger()) {
      e.preventDefault();
      physics.releasePlunger();
    }
  });

  window.addEventListener('resize', () => renderer.resize());
}
"""

# =============================================================================
# 9. UPDATED MAIN.JS (Passes activeTable to generateBingoCard)
# =============================================================================
MAIN_JS = r"""
import { TABLES, DEFAULT_TABLE_ID, getTableById } from '../tables/registry.js';
import { VintageAudioEngine } from './engine/audio.js';
import { createGameState, generateBingoCard, evaluateWins } from './engine/bingoRules.js';
import { createPhysicsEngine } from './engine/physics.js';
import { createPlayfieldRenderer } from './engine/renderer.js';
import { bindInputs } from './engine/input.js';
import { createBackglassUI } from './ui/backglass.js';
import { initTableSelector } from './ui/tableSelector.js';

const audio = new VintageAudioEngine();
const state = createGameState();
let activeTable = getTableById(DEFAULT_TABLE_ID);

const canvas = document.getElementById('playfieldCanvas');
const wrapper = document.getElementById('playfieldWrapper');

let backglass = null;

const physics = createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch: () => backglass.flushPendingBetFlash(),
  onUiUpdate: () => backglass.updateUI(),
  onStatus: (msg) => backglass.setStatus(msg),
  onStarHit: (st) => {
    if (!state.litNumbers.has(st.num)) {
      state.litNumbers.add(st.num);
      state.lastLitNumber = st.num;
      evaluateWins(state, activeTable);
      audio.playStarSpot();
      backglass.setStatus(`★ ${st.label} HIT! #${st.num} SPOTTED FREE ON BINGO CARD!`);
      backglass.updateUI();
    }
  },
  onBallDrop: (hole) => {
    if (hole.isReturn) {
      audio.playStarSpot();
      state.ballsRemaining += 1;
      state.ballsShot = Math.max(0, state.ballsShot - 1);
      backglass.setStatus('BALL RETURN! SHOOT AGAIN FOR FREE!');
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 420);
      return;
    }

    audio.playHoleDrop();
    if (!state.tilted) {
      state.litNumbers.add(hole.num);
      state.lastLitNumber = hole.num;
      evaluateWins(state, activeTable);
    }

    if (state.ballsRemaining > 0) {
      backglass.setStatus(`BALL IN #${hole.num}! ${state.ballsRemaining} BALL${state.ballsRemaining === 1 ? '' : 'S'} LEFT.`);
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 420);
    } else {
      state.phase = 'EXTRA_OR_COLLECT';
      if (state.tilted) {
        backglass.setStatus('GAME OVER (TILT). PRESS NEW GAME (1 CR) TO PLAY AGAIN.');
      } else if (state.currentWin > 0) {
        audio.playWinChime();
        backglass.setStatus(`WINNER! ${state.currentWin} CREDITS! PRESS COLLECT WIN OR TRY EXTRA BALL!`);
      } else {
        backglass.setStatus('5 BALLS COMPLETE! TRY EXTRA BALL (1 CR) OR PRESS NEW GAME.');
      }
      backglass.updateUI();
    }
  }
});

const renderer = createPlayfieldRenderer(canvas, wrapper, state, physics);

function startNewGame(spendCredit = true) {
  backglass.flushPendingBetFlash();
  if (spendCredit && !state.freePlay) {
    if (state.credits < 1) {
      backglass.setStatus('NO CREDITS! PRESS +10 CREDITS TO PLAY.');
      backglass.updateUI();
      return;
    }
    state.credits -= 1;
    backglass.animateCreditsTo(state.credits, true);
  }

  state.gamesPlayed += 1;
  state.ballsRemaining = 5;
  state.ballsShot = 0;
  state.extraBallsAwarded = 0;
  state.extraBallAttempts = 0;
  state.oddsIndex = 0;
  state.magicLinesLevel = 0;
  state.spot25Lit = false;
  state.spot10Lit = false;
  state.litNumbers.clear();
  state.lastLitNumber = null;
  state.winCells.clear();
  state.currentWin = 0;
  state.heldBall = false;
  state.phase = 'BETTING';
  state.tilted = false;
  state.tiltMeter = 0;

  physics.resetBalls();
  generateBingoCard(state, activeTable);
  physics.spawnBallInLane();
  audio.playRelayClick(0.95);
  const feat = activeTable.features?.magicSquares ? 'MAGIC SQUARES' : 'MAGIC LINES';
  backglass.setStatus(`NEW GAME! PRESS BET / ADVANCE (1 CR) FOR ${feat} & ODDS, OR SHOOT!`);
  backglass.updateUI();
}

backglass = createBackglassUI({
  state,
  getTable: () => activeTable,
  audio,
  physics,
  onStartNewGame: startNewGame
});

function loadActiveTable(tableId) {
  activeTable = getTableById(tableId);
  backglass.applyTableTheme(activeTable);
  physics.loadTable(activeTable);
  renderer.loadTable(activeTable);
  renderer.resize();
  startNewGame(false);
}

function handleToggleTestMode() {
  state.testMode = !state.testMode;
  state.heldBall = false;
  audio.playRelayClick(state.testMode ? 1.25 : 0.9);
  if (state.testMode) {
    backglass.setStatus('GLASS OFF (TEST MODE): CLICK EMPTY HOLE TO DROP BALL, OR OCCUPIED HOLE TO PICK UP & MOVE!');
  } else {
    backglass.setStatus('GLASS BACK ON — NORMAL PLAY RESUMED.');
  }
  backglass.updateUI();
}

function handleTestHoleClick(hole) {
  if (hole.occupied) {
    physics.removeTestBallFromHole(hole);
    state.litNumbers.delete(hole.num);
    if (state.lastLitNumber === hole.num) state.lastLitNumber = null;
    state.heldBall = true;
    evaluateWins(state, activeTable);
    audio.playRelayClick(1.1);
    backglass.setStatus(`PICKED UP BALL FROM #${hole.num} — CLICK ANY EMPTY HOLE TO DROP IT (WIN: ${state.currentWin} CR).`);
  } else {
    const wasHeld = state.heldBall;
    physics.placeTestBallInHole(hole);
    state.litNumbers.add(hole.num);
    state.lastLitNumber = hole.num;
    state.heldBall = false;
    evaluateWins(state, activeTable);
    audio.playHoleDrop();
    backglass.setStatus(
      `${wasHeld ? 'MOVED' : 'DROPPED'} BALL INTO #${hole.num}! CURRENT WIN: ${state.currentWin} CR.`
    );
  }
  backglass.updateUI();
}

function handleTestStarClick(st) {
  if (state.litNumbers.has(st.num)) {
    state.litNumbers.delete(st.num);
    backglass.setStatus(`GLASS OFF: UN-SPOTTED #${st.num} (${st.label}).`);
  } else {
    state.litNumbers.add(st.num);
    state.lastLitNumber = st.num;
    audio.playStarSpot();
    backglass.setStatus(`GLASS OFF: SPOTTED #${st.num} (${st.label})!`);
  }
  evaluateWins(state, activeTable);
  backglass.updateUI();
}

function handleTestClearHand() {
  state.heldBall = false;
  audio.playRelayClick(0.85);
  backglass.setStatus('GLASS OFF: BALL REMOVED FROM PLAYFIELD.');
  backglass.updateUI();
}

initTableSelector({
  tables: TABLES,
  getActiveId: () => activeTable.id,
  onSelectTable: (id) => loadActiveTable(id),
  openModal: (id) => backglass.openModal(id),
  closeModal: (id) => backglass.closeModal(id)
});

bindInputs({
  canvas,
  audio,
  state,
  physics,
  renderer,
  backglass,
  onTestHoleClick: handleTestHoleClick,
  onTestStarClick: handleTestStarClick,
  onTestClearHand: handleTestClearHand,
  onToggleTestMode: handleToggleTestMode
});

let lastFrameTime = 0;
let accumulator = 0;
const FIXED_DT = 1 / 60;

function gameLoop(nowMs) {
  if (!lastFrameTime) lastFrameTime = nowMs;
  const elapsed = Math.min(0.05, (nowMs - lastFrameTime) / 1000);
  lastFrameTime = nowMs;
  accumulator += elapsed;

  while (accumulator >= FIXED_DT) {
    physics.update(FIXED_DT);
    accumulator -= FIXED_DT;
  }

  renderer.draw(nowMs);
  requestAnimationFrame(gameLoop);
}

function boot() {
  backglass.initCreditWheels();
  backglass.applyInclination(state.inclinationDeg);
  backglass.applyLeftRubber(Math.round(state.leftArchRubber * 100));
  loadActiveTable(activeTable.id);

  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(() => renderer.resize());
    ro.observe(wrapper);
  }
  requestAnimationFrame(() => renderer.resize());
  requestAnimationFrame(gameLoop);
}

if (document.readyState === 'loading') {
  window.addEventListener('DOMContentLoaded', boot, { once: true });
} else {
  boot();
}
"""


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v1.4.0 (Adding Bally 1957 Magic Squares table)...")
    write_file("tables/magic-squares-1957/config.js", TABLE_MAGIC_SQUARES)
    write_file("tables/registry.js", TABLE_REGISTRY)
    write_file("css/cabinet.css", CABINET_CSS)
    write_file("index.html", INDEX_HTML)
    write_file("js/engine/bingoRules.js", BINGO_RULES_JS)
    write_file("js/engine/renderer.js", RENDERER_JS)
    write_file("js/ui/backglass.js", BACKGLASS_JS)
    write_file("js/engine/input.js", INPUT_JS)
    write_file("js/main.js", MAIN_JS)

    print("\n✅ Updated to v1.4.0! Now run:")
    print('  ./Deploy.sh push "v1.4.0: Add Bally 1957 Magic Squares table"')


if __name__ == "__main__":
    main()