#!/usr/bin/env python3
"""
v1.5.0 Patcher for BingoPinball (Modular www/ version).

Adds a 3rd playable vintage machine to the TABLES switcher:
  - BALLY 1961 — FLIPPER BINGO (flipper-bingo-1961)
    * Working Left & Right mechanical flippers with angular-velocity aiming
      and ball-cradling physics.
    * Dedicated LEFT FLIP / RIGHT FLIP apron buttons, keyboard controls
      (Z / Left Shift & / / Right Shift), and left/right playfield tap zones.
    * 1961 Emerald & Gold Arcade playfield artwork + classic OUTHOLE drain
      between the flippers.
    * Keeps Magic Lines (1955) and Magic Squares (1957) intact.

Usage:
  python3 patch_v150.py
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
# 1. NEW TABLE CONFIG: BALLY 1961 FLIPPER BINGO
# =============================================================================
TABLE_FLIPPER_BINGO = r"""
export default {
  id: 'flipper-bingo-1961',
  name: 'FLIPPER BINGO',
  manufacturer: 'BALLY 1961',
  artStyle: 'arcade',
  description: '5-ball 1-25 Bingo with working Left & Right mechanical flippers! Aim shots back up the table and keep the ball out of the center outhole.',

  theme: {
    glassBg: 'linear-gradient(180deg, #0d4a3a 0%, #156b53 38%, #104d3c 72%, #082b22 100%)',
    marqueeBg: 'linear-gradient(180deg, #c26a11 0%, #8f4608 55%, #5c2b04 100%)'
  },

  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 4, 4: 16, 5: 75 },
  oddsSteps: [1, 2, 3, 5],

  features: {
    magicLines: true,
    magicSquares: false,
    flippers: true,
    starSpots: [25, 10],
    extraBallsMax: 3
  },

  geometry: {
    PF_W: 460,
    PF_H: 760,
    LANE_X: 412,
    LANE_CENTER: 434,
    GATE_PIVOT_Y: 158,
    BALL_R: 9.0,
    HOLE_R: 12.8,

    // Shifted slightly upward to open a generous lower flipper arena
    holeRows: [
      { y: 192, xs: [64, 114, 164, 214, 264, 314, 364], nums: [1, 2, 3, 4, 5, 6, 7], colors: ['red','red','amber','amber','amber','amber','red'] },
      { y: 274, xs: [82, 134, 187, 240, 293, 346], nums: [8, 9, 10, 11, 12, 13], colors: ['amber','red','amber','amber','red','amber'] },
      { y: 356, xs: [100, 157, 214, 271, 328], nums: [14, 15, 16, 17, 18], colors: ['red','red','red','red','red'] },
      { y: 438, xs: [122, 183, 245, 306], nums: [19, 20, 21, 22], colors: ['red','red','red','red'] },
      { y: 516, xs: [156, 214, 272], nums: [23, 24, 25], colors: ['red','red','red'] }
    ],

    // Center drain below flippers (consumes ball instead of free return)
    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [
      { id: 'spot25', num: 25, x: 74, y: 452, r: 18, label: 'SPOTS 25' },
      { id: 'spot10', num: 10, x: 350, y: 452, r: 18, label: 'SPOTS 10' }
    ],

    // Left & Right Mechanical Flippers
    flippers: [
      {
        side: 'left',
        x: 126, y: 622,
        length: 66,
        restAngle: 0.44,       // +25 deg downward
        activeAngle: -0.52     // -30 deg upward
      },
      {
        side: 'right',
        x: 302, y: 622,
        length: 66,
        restAngle: Math.PI - 0.44,
        activeAngle: Math.PI + 0.52
      }
    ],

    posts: [
      { x: 152, y: 82, r: 6.0, color: 'yellow' },
      { x: 212, y: 72, r: 6.0, color: 'yellow' },
      { x: 272, y: 82, r: 6.0, color: 'yellow' },
      { x: 120, y: 124, r: 6.0, color: 'yellow' },
      { x: 182, y: 116, r: 6.0, color: 'yellow' },
      { x: 242, y: 116, r: 6.0, color: 'yellow' },
      { x: 304, y: 124, r: 6.0, color: 'yellow' },
      { x: 82, y: 150, r: 6.0, color: 'yellow' },
      { x: 342, y: 150, r: 6.0, color: 'yellow' },
      { x: 35, y: 178, r: 10.5, color: 'red' },
      { x: 29, y: 270, r: 7.8, color: 'red' },
      { x: 395, y: 270, r: 7.8, color: 'red' },
      { x: 29, y: 368, r: 7.8, color: 'yellow' },
      { x: 395, y: 368, r: 7.8, color: 'yellow' },
      { x: 92, y: 234, r: 5.4, color: 'yellow' },
      { x: 142, y: 234, r: 5.4, color: 'yellow' },
      { x: 192, y: 234, r: 5.4, color: 'yellow' },
      { x: 242, y: 234, r: 5.4, color: 'yellow' },
      { x: 292, y: 234, r: 5.4, color: 'yellow' },
      { x: 340, y: 234, r: 5.4, color: 'yellow' },
      { x: 68, y: 316, r: 7.6, color: 'red' },
      { x: 142, y: 316, r: 5.4, color: 'yellow' },
      { x: 214, y: 316, r: 5.4, color: 'yellow' },
      { x: 286, y: 316, r: 5.4, color: 'yellow' },
      { x: 360, y: 316, r: 7.6, color: 'red' },
      { x: 88, y: 398, r: 7.6, color: 'red' },
      { x: 168, y: 398, r: 6.2, color: 'red' },
      { x: 260, y: 398, r: 6.2, color: 'red' },
      { x: 340, y: 398, r: 7.6, color: 'red' },
      // Lively lower slingshot posts above the flipper inlanes
      { x: 92, y: 542, r: 9.0, color: 'red' },
      { x: 336, y: 542, r: 9.0, color: 'red' }
    ],

    // Side rails angle cleanly into the left & right flipper pivots
    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 540 },
      { x1: 24, y1: 540, x2: 122, y2: 618 },
      { x1: 404, y1: 205, x2: 404, y2: 540 },
      { x1: 404, y1: 540, x2: 306, y2: 618 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 654, w: 132, h: 88,
        title: '5 BALLS • FLIPPER BINGO',
        lines: ['USE L & R FLIPPERS', '(Z / SHIFT OR BUTTONS)', 'TO SHOOT BACK INTO', '1-25 HOLES!'],
        cta: 'CLICK CARD FOR RULES', accent: '#0d5e48'
      },
      {
        id: 'stars', x: 270, y: 654, w: 132, h: 88,
        title: 'STAR SPOTS & OUTHOLE',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10.', 'DON\'T DRAIN BETWEEN', 'THE FLIPPERS!'],
        cta: 'CLICK CARD FOR RULES', accent: '#9e4709'
      }
    ]
  }
};
"""

# =============================================================================
# 2. UPDATED TABLE REGISTRY (3 tables)
# =============================================================================
TABLE_REGISTRY = r"""
import magicLines1955 from './magic-lines-1955/config.js';
import magicSquares1957 from './magic-squares-1957/config.js';
import flipperBingo1961 from './flipper-bingo-1961/config.js';

export const TABLES = [
  magicLines1955,
  magicSquares1957,
  flipperBingo1961
];

export const DEFAULT_TABLE_ID = 'magic-lines-1955';

export function getTableById(id) {
  return TABLES.find(t => t.id === id) || TABLES[0];
}
"""

# =============================================================================
# 3. UPDATED AUDIO ENGINE (Adds crisp mechanical flipper solenoid snap)
# =============================================================================
AUDIO_JS = r"""
export class VintageAudioEngine {
  constructor() {
    this.ctx = null;
    this.muted = false;
  }

  ensureContext() {
    if (this.muted) return null;
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return null;
      this.ctx = new AudioCtx();
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  }

  playFlipperSnap(up = true) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    if (up) {
      osc.frequency.setValueAtTime(160, now);
      osc.frequency.exponentialRampToValueAtTime(420, now + 0.025);
      osc.frequency.exponentialRampToValueAtTime(95, now + 0.065);
      gain.gain.setValueAtTime(0.11, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.07);
    } else {
      osc.frequency.setValueAtTime(130, now);
      osc.frequency.exponentialRampToValueAtTime(65, now + 0.035);
      gain.gain.setValueAtTime(0.045, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);
    }
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.075);
  }

  playRelayClick(pitch = 1.0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'square';
    osc.frequency.setValueAtTime(220 * pitch, now);
    osc.frequency.exponentialRampToValueAtTime(75 * pitch, now + 0.038);
    gain.gain.setValueAtTime(0.08, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.042);
  }

  playCounterStep() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(520, now);
    osc.frequency.exponentialRampToValueAtTime(160, now + 0.025);
    gain.gain.setValueAtTime(0.045, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.028);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.03);
  }

  playStepperTick(step = 0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(340 + (step % 4) * 45, now);
    osc.frequency.exponentialRampToValueAtTime(120, now + 0.022);
    gain.gain.setValueAtTime(0.032, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.025);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.028);
  }

  playStepperDing(pitch = 1.0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;

    const osc1 = ctx.createOscillator();
    const gain1 = ctx.createGain();
    osc1.type = 'sine';
    osc1.frequency.setValueAtTime(1568 * pitch, now);
    gain1.gain.setValueAtTime(0.001, now);
    gain1.gain.linearRampToValueAtTime(0.052, now + 0.006);
    gain1.gain.exponentialRampToValueAtTime(0.0008, now + 0.34);
    osc1.connect(gain1).connect(ctx.destination);
    osc1.start(now);
    osc1.stop(now + 0.36);

    const osc2 = ctx.createOscillator();
    const gain2 = ctx.createGain();
    osc2.type = 'sine';
    osc2.frequency.setValueAtTime(3136 * pitch, now);
    gain2.gain.setValueAtTime(0.001, now);
    gain2.gain.linearRampToValueAtTime(0.02, now + 0.004);
    gain2.gain.exponentialRampToValueAtTime(0.0008, now + 0.16);
    osc2.connect(gain2).connect(ctx.destination);
    osc2.start(now);
    osc2.stop(now + 0.18);
  }

  playPostThud(intensity = 0.5) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const vol = Math.min(0.14, 0.03 + intensity * 0.09);
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(185 + intensity * 90, now);
    osc.frequency.exponentialRampToValueAtTime(62, now + 0.055);
    gain.gain.setValueAtTime(vol, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.06);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.065);
  }

  playGateSpringBounce() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(360, now);
    osc.frequency.exponentialRampToValueAtTime(680, now + 0.04);
    osc.frequency.exponentialRampToValueAtTime(240, now + 0.12);
    gain.gain.setValueAtTime(0.08, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.13);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.135);
  }

  playLaunch(power = 0.7) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(95, now);
    osc.frequency.exponentialRampToValueAtTime(260 + power * 180, now + 0.09);
    gain.gain.setValueAtTime(0.09, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.13);
  }

  playHoleDrop() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    [523.25, 659.25].forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + idx * 0.055);
      gain.gain.setValueAtTime(0.09, now + idx * 0.055);
      gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.055 + 0.18);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now + idx * 0.055);
      osc.stop(now + idx * 0.055 + 0.2);
    });
  }

  playStarSpot() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    [660, 880, 1175].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + i * 0.05);
      gain.gain.setValueAtTime(0.09, now + i * 0.05);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.05 + 0.22);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now + i * 0.05);
      osc.stop(now + i * 0.05 + 0.24);
    });
  }

  playKnobSlide() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(320, now);
    osc.frequency.linearRampToValueAtTime(420, now + 0.045);
    gain.gain.setValueAtTime(0.07, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.06);
  }

  playWinChime() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    [523.25, 659.25, 783.99, 1046.5].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + i * 0.08);
      gain.gain.setValueAtTime(0.11, now + i * 0.08);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.08 + 0.35);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now + i * 0.08);
      osc.stop(now + i * 0.08 + 0.36);
    });
  }

  playTiltBuzz() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(92, now);
    gain.gain.setValueAtTime(0.14, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.45);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.46);
  }
}
"""

# =============================================================================
# 4. UPDATED INDEX.HTML (v1.5.0 badge + Flipper Buttons bar on Flipper tables)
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
  <link rel="stylesheet" href="./css/cabinet.css?v=1.5.0" />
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
              v1.5.0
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

      <!-- Dedicated Flipper Bar (Auto-shown on Flipper tables like 1961 Flipper Bingo) -->
      <div id="flipperBar" class="hidden grid-cols-2 gap-2 shrink-0">
        <button id="btnFlipLeft" title="Left Flipper (Z or Left Shift)"
          class="retro-btn py-3 text-sm sm:text-base bg-gradient-to-b from-red-500 via-red-600 to-red-800 text-amber-50 border-2 border-amber-300 tracking-wider">
          ⚡ LEFT FLIP (Z)
        </button>
        <button id="btnFlipRight" title="Right Flipper (/ or Right Shift)"
          class="retro-btn py-3 text-sm sm:text-base bg-gradient-to-b from-red-500 via-red-600 to-red-800 text-amber-50 border-2 border-amber-300 tracking-wider">
          RIGHT FLIP (/) ⚡
        </button>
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
          <p class="mt-1">Press <strong>BET / ADVANCE (1 CR)</strong> before shooting your first ball to raise <strong>Odds (1X–5X)</strong>, light <strong>MAGIC LINES / MAGIC SQUARES</strong>, and light <strong>★ SPOTS 25</strong> / <strong>★ SPOTS 10</strong>.</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">2. FLIPPER BINGO (1961)</h3>
          <p class="mt-1">Use the <strong>LEFT FLIP (Z / Left Shift)</strong> and <strong>RIGHT FLIP (/ / Right Shift)</strong> buttons—or tap the left/right side of the playfield—to bat the ball back up into the 1–25 holes! Hold a flipper up to trap &amp; aim, and keep the ball out of the center <strong>OUTHOLE</strong>.</p>
        </div>
        <div id="ruleSectionStars" class="p-3 rounded-lg bg-red-50 border-2 border-[#b81d18]/40">
          <h3 class="font-oswald font-bold text-base text-[#b81d18] tracking-wide">3. WHAT "★ SPOTS 25" &amp; "★ SPOTS 10" DO</h3>
          <p class="mt-1">When lit from betting, rolling a ball over a glowing star immediately lights #25 or #10 on your Bingo Card for free—while the ball keeps rolling into another hole!</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">4. OPERATOR TEST MODE (🔧 TEST)</h3>
          <p class="mt-1">Press <strong>🔧 TEST</strong> in the marquee to take the playfield glass off: click any empty hole to drop a ball, click an occupied hole to pick up and move it, and test payouts anytime!</p>
        </div>
      </div>

      <div class="mt-4 flex justify-end">
        <button id="doneHelpBtn" class="retro-btn px-5 py-2 text-xs bg-gradient-to-b from-[#a82620] to-[#781410] text-amber-50 border border-amber-200">
          GOT IT — BACK TO TABLE
        </button>
      </div>
    </div>
  </div>

  <script type="module" src="./js/main.js?v=1.5.0"></script>
</body>
</html>
"""

# =============================================================================
# 5. UPDATED PHYSICS ENGINE (Full Flipper Angular-Velocity & Cradle Physics)
# =============================================================================
PHYSICS_JS = r"""
export function createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch,
  onBallDrop,
  onStarHit,
  onUiUpdate,
  onStatus
}) {
  let table = null;
  const holes = [];
  const posts = [];
  const starTargets = [];
  const wallSegments = [];
  const settledBalls = [];
  const apronCards = [];
  const flippers = [];

  const ball = {
    active: false,
    inLane: true,
    x: 434,
    y: 664,
    vx: 0,
    vy: 0,
    stuckTimer: 0
  };

  let plungerPull = 0;
  let isPullingPlunger = false;
  let gateOpen = 0;
  let gateSpringAnim = 0;
  let leftRubberFlash = 0;
  let nudgeShakeX = 0;
  let nudgeShakeY = 0;

  function loadTable(nextTable) {
    table = nextTable;
    const g = table.geometry;

    holes.length = 0;
    posts.length = 0;
    starTargets.length = 0;
    wallSegments.length = 0;
    settledBalls.length = 0;
    apronCards.length = 0;
    flippers.length = 0;

    for (const row of g.holeRows) {
      row.xs.forEach((x, idx) => {
        holes.push({
          x, y: row.y, r: g.HOLE_R,
          num: row.nums[idx],
          badgeColor: row.colors[idx],
          occupied: false,
          isReturn: false,
          isOuthole: false
        });
      });
    }

    holes.push({
      x: g.returnHole.x,
      y: g.returnHole.y,
      r: g.returnHole.r,
      num: 0,
      badgeColor: 'return',
      occupied: false,
      isReturn: !g.returnHole.isOuthole,
      isOuthole: Boolean(g.returnHole.isOuthole)
    });

    for (const st of g.starTargets) {
      starTargets.push({ ...st, flash: 0, cooldown: 0 });
    }
    for (const p of g.posts) {
      posts.push({ ...p });
    }
    for (const seg of g.wallSegments) {
      wallSegments.push({ ...seg });
    }
    for (const card of g.apronCards) {
      apronCards.push({ ...card, hover: false });
    }
    if (g.flippers && g.flippers.length) {
      for (const fl of g.flippers) {
        flippers.push({
          ...fl,
          angle: fl.restAngle,
          pressed: false,
          omega: 0
        });
      }
    }
  }

  function setFlipper(side, pressed) {
    if (!table?.features?.flippers || state.tilted) return;
    for (const fl of flippers) {
      if (fl.side === side && fl.pressed !== pressed) {
        fl.pressed = pressed;
        if (audio.playFlipperSnap) audio.playFlipperSnap(pressed);
      }
    }
  }

  function resetBalls() {
    settledBalls.length = 0;
    holes.forEach(h => { h.occupied = false; });
    flippers.forEach(fl => {
      fl.pressed = false;
      fl.angle = fl.restAngle;
      fl.omega = 0;
    });
  }

  function placeTestBallInHole(hole) {
    if (!hole || hole.isReturn || hole.isOuthole || hole.occupied) return false;
    hole.occupied = true;
    settledBalls.push({ x: hole.x, y: hole.y, num: hole.num });
    return true;
  }

  function removeTestBallFromHole(hole) {
    if (!hole || hole.isReturn || hole.isOuthole || !hole.occupied) return false;
    hole.occupied = false;
    const idx = settledBalls.findIndex(sb => sb.num === hole.num);
    if (idx !== -1) settledBalls.splice(idx, 1);
    return true;
  }

  function spawnBallInLane() {
    const g = table.geometry;
    ball.active = true;
    ball.inLane = true;
    ball.x = g.LANE_CENTER;
    ball.y = g.PF_H - 96;
    ball.vx = 0;
    ball.vy = 0;
    ball.stuckTimer = 0;
    plungerPull = 0;
    state.currentBallShot = false;
  }

  function releasePlunger() {
    if (!ball.active || !ball.inLane) return;
    if (onBeforeLaunch) onBeforeLaunch();
    const p = plungerPull < 0.12 ? 0.28 : Math.max(0.15, Math.min(1, plungerPull));
    ball.vy = -(13.8 + p * 8.4 + (Math.random() - 0.5) * 0.08);
    ball.vx = (Math.random() - 0.5) * 0.05;
    plungerPull = 0;
    isPullingPlunger = false;
    const btnLaunch = document.getElementById('btnLaunch');
    if (btnLaunch) btnLaunch.textContent = 'PULL & LAUNCH';
    audio.playLaunch(p);
    onUiUpdate();
  }

  function applyNudge(dx, dy) {
    if (!ball.active || ball.inLane || state.tilted) return;
    audio.ensureContext();
    state.tiltMeter = Math.min(100, state.tiltMeter + 28);
    nudgeShakeX = dx * 5;
    nudgeShakeY = dy * 5;
    ball.vx += dx * 1.45;
    ball.vy += dy * 1.35;
    audio.playPostThud(0.8);

    if (state.tiltMeter >= 100) {
      state.tilted = true;
      state.currentWin = 0;
      flippers.forEach(fl => { fl.pressed = false; });
      audio.playTiltBuzz();
      onStatus('TILT! GAME VOIDED — WAIT FOR BALL TO SETTLE.');
    } else if (state.tiltMeter >= 55) {
      onStatus('DANGER! EASY ON THE CABINET OR IT WILL TILT!');
    }
    onUiUpdate();
  }

  function update(dt) {
    if (!table) return;
    const g = table.geometry;

    if (isPullingPlunger && ball.active && ball.inLane) {
      plungerPull = Math.min(1, plungerPull + dt * 0.65);
      const btnLaunch = document.getElementById('btnLaunch');
      if (btnLaunch) btnLaunch.textContent = `PULL: ${Math.round(plungerPull * 100)}%`;
    }

    gateOpen = Math.max(0, gateOpen - dt * 3.5);
    gateSpringAnim = Math.max(0, gateSpringAnim - dt * 4.5);
    leftRubberFlash = Math.max(0, leftRubberFlash - dt * 4.0);
    nudgeShakeX *= 0.82;
    nudgeShakeY *= 0.82;

    if (!state.tilted && state.tiltMeter > 0) {
      state.tiltMeter = Math.max(0, state.tiltMeter - dt * 6.5);
      const tiltBar = document.getElementById('tiltBar');
      const lampDanger = document.getElementById('lampDanger');
      if (tiltBar) tiltBar.style.width = `${state.tiltMeter}%`;
      if (lampDanger) lampDanger.classList.toggle('lamp-amber-lit', state.tiltMeter >= 55);
    }

    for (const st of starTargets) {
      st.flash = Math.max(0, st.flash - dt * 2.5);
      st.cooldown = Math.max(0, st.cooldown - dt);
    }

    const SUBSTEPS = flippers.length > 0 ? 6 : 4;
    const subDt = dt / SUBSTEPS;

    // Even if ball is not active, smoothly animate flippers for responsive dry-testing
    if (!ball.active) {
      for (const fl of flippers) {
        const target = fl.pressed && !state.tilted ? fl.activeAngle : fl.restAngle;
        const diff = target - fl.angle;
        const maxStep = (fl.pressed ? 22 : 14) * dt;
        if (Math.abs(diff) <= maxStep) fl.angle = target;
        else fl.angle += Math.sign(diff) * maxStep;
      }
      return;
    }

    const rad = (state.inclinationDeg * Math.PI) / 180;
    // Flipper table uses slightly livelier baseline slope so ball returns smoothly to flippers
    const baseG = flippers.length > 0 ? 0.085 : 0.048;
    const gravity = baseG + Math.sin(rad) * 1.65;
    const subGravity = gravity / SUBSTEPS;
    const subDamp = Math.pow(0.9965, 1 / SUBSTEPS);
    const rubberHold = Math.max(0, Math.min(1, state.leftArchRubber ?? 0.90));

    for (let step = 0; step < SUBSTEPS; step++) {
      if (!ball.active) return;

      // Update flipper angles per substep for rock-solid zero-tunneling collisions
      for (const fl of flippers) {
        const prevAngle = fl.angle;
        const target = fl.pressed && !state.tilted ? fl.activeAngle : fl.restAngle;
        const diff = target - fl.angle;
        const speed = fl.pressed ? 24.0 : 14.0;
        const maxStep = speed * subDt;
        if (Math.abs(diff) <= maxStep) fl.angle = target;
        else fl.angle += Math.sign(diff) * maxStep;
        fl.omega = (fl.angle - prevAngle) / subDt; // rad/sec
      }

      ball.vy += subGravity;
      ball.vx *= subDamp;
      ball.vy *= subDamp;

      ball.x += ball.vx / SUBSTEPS;
      ball.y += ball.vy / SUBSTEPS;

      // 1. Curved Top Arch
      const archCx = 234;
      const archCy = 212;
      const archR = 212;
      if (ball.y < archCy) {
        const dx = ball.x - archCx;
        const dy = ball.y - archCy;
        const dist = Math.hypot(dx, dy);
        if (dist + g.BALL_R > archR && dist > 0.001) {
          const nx = dx / dist;
          const ny = dy / dist;
          ball.x = archCx + nx * (archR - g.BALL_R);
          ball.y = archCy + ny * (archR - g.BALL_R);
          const dot = ball.vx * nx + ball.vy * ny;
          if (dot > 0) {
            const onLeftArch = !ball.inLane && ball.x < 120 && ball.y < 212;
            const archRestitution = ball.inLane
              ? 0.06
              : (onLeftArch ? (0.86 - rubberHold * 0.34) : 0.72);
            const archBounce = 1.0 + archRestitution;
            ball.vx -= archBounce * dot * nx;
            ball.vy -= archBounce * dot * ny;
            if (!ball.inLane && dot > 1.4) audio.playPostThud(dot / 7);
          }
        }
      }

      if (ball.x + g.BALL_R > 446) {
        ball.x = 446 - g.BALL_R;
        ball.vx = -Math.abs(ball.vx) * 0.6;
      }

      if (ball.inLane) {
        if (ball.y > g.GATE_PIVOT_Y && ball.x - g.BALL_R < g.LANE_X + 3) {
          ball.x = g.LANE_X + 3 + g.BALL_R;
          ball.vx = Math.abs(ball.vx) * 0.5;
        }
        if (ball.y > g.PF_H - 96 && ball.vy > 0) {
          ball.y = g.PF_H - 96;
          ball.vy = 0;
          ball.vx = 0;
        }
        if (ball.y < g.GATE_PIVOT_Y && ball.x < g.LANE_X - 2) {
          ball.inLane = false;
          ball.vx = Math.min(ball.vx, -2.35);
          gateOpen = 1;
          if (!state.currentBallShot) {
            state.currentBallShot = true;
            state.ballsShot++;
            state.ballsRemaining = Math.max(0, state.ballsRemaining - 1);
            if (state.phase === 'BETTING') state.phase = 'PLAYING';
          }
          audio.playRelayClick(1.3);
          onUiUpdate();
        }
      }

      const gateLimitX = g.LANE_X - 4 - g.BALL_R;
      if (!ball.inLane && ball.y < g.GATE_PIVOT_Y + 8 && ball.x > gateLimitX) {
        ball.x = gateLimitX;
        if (ball.vx > -0.2) {
          ball.vx = -Math.max(3.4, Math.abs(ball.vx) * 0.95);
          ball.vy = Math.max(ball.vy * 0.82, 0.48);
          gateSpringAnim = 1.0;
          audio.playGateSpringBounce();
        }
      } else if (!ball.inLane && ball.x > gateLimitX) {
        ball.x = gateLimitX;
        if (ball.vx > 0) ball.vx = -Math.abs(ball.vx) * 0.68;
      }

      if (!ball.inLane) {
        // Side wall guides
        for (const seg of wallSegments) {
          const vx = seg.x2 - seg.x1;
          const vy = seg.y2 - seg.y1;
          const lenSq = vx * vx + vy * vy;
          let t = ((ball.x - seg.x1) * vx + (ball.y - seg.y1) * vy) / lenSq;
          t = Math.max(0, Math.min(1, t));
          const px = seg.x1 + t * vx;
          const py = seg.y1 + t * vy;
          const dx = ball.x - px;
          const dy = ball.y - py;
          const dist = Math.hypot(dx, dy);
          const minDist = g.BALL_R + 2.1;
          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = px + nx * minDist;
            ball.y = py + ny * minDist;
            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              ball.vx -= 1.58 * dot * nx;
              ball.vy -= 1.58 * dot * ny;
            }
          }
        }

        // Mechanical Flippers collision (tapered capsule + angular velocity transfer)
        for (const fl of flippers) {
          const tx = fl.x + Math.cos(fl.angle) * fl.length;
          const ty = fl.y + Math.sin(fl.angle) * fl.length;
          const vx = tx - fl.x;
          const vy = ty - fl.y;
          const lenSq = vx * vx + vy * vy;
          let t = ((ball.x - fl.x) * vx + (ball.y - fl.y) * vy) / lenSq;
          t = Math.max(0, Math.min(1, t));
          const cx = fl.x + t * vx;
          const cy = fl.y + t * vy;
          const dx = ball.x - cx;
          const dy = ball.y - cy;
          const dist = Math.hypot(dx, dy);
          const flipR = 8.2 - t * 3.4;
          const minDist = g.BALL_R + flipR;

          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = cx + nx * minDist;
            ball.y = cy + ny * minDist;

            // Surface velocity of rotating flipper blade in px/frame (at 60Hz)
            const rx = cx - fl.x;
            const ry = cy - fl.y;
            const vxSurf = (-fl.omega * ry) / 60;
            const vySurf = (fl.omega * rx) / 60;

            const rvx = ball.vx - vxSurf;
            const rvy = ball.vy - vySurf;
            const vn = rvx * nx + rvy * ny;

            if (vn < 0) {
              const swingingUp = (fl.side === 'left' && fl.omega < -1.0) || (fl.side === 'right' && fl.omega > 1.0);
              const restitution = swingingUp ? 0.88 : 0.42;
              ball.vx -= (1 + restitution) * vn * nx;
              ball.vy -= (1 + restitution) * vn * ny;

              // Extra crisp solenoid kick when flipping upward on the blade
              if (swingingUp) {
                const leverage = 0.55 + t * 0.75;
                ball.vx += nx * 2.2 * leverage;
                ball.vy += ny * 3.4 * leverage;
                audio.playPostThud(0.85);
              } else if (Math.abs(vn) > 1.2) {
                audio.playPostThud(Math.abs(vn) / 8);
              }

              // Cap max ball speed so physics stay crisp and controllable
              const spd = Math.hypot(ball.vx, ball.vy);
              if (spd > 21.5) {
                ball.vx = (ball.vx / spd) * 21.5;
                ball.vy = (ball.vy / spd) * 21.5;
              }
            }
          }
        }

        // Rubber Bumpers & Deflection Posts
        for (const p of posts) {
          const isUpperLeftCushion = p.x < 50 && p.y < 200;
          const postR = isUpperLeftCushion ? 12.2 : p.r;
          const dx = ball.x - p.x;
          const dy = ball.y - p.y;
          const dist = Math.hypot(dx, dy);
          const minDist = g.BALL_R + postR;
          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = p.x + nx * minDist;
            ball.y = p.y + ny * minDist;
            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              let bounce = p.color === 'red' ? 1.85 : 1.72;
              if (isUpperLeftCushion) {
                const restitution = 0.96 - rubberHold * 0.54;
                bounce = 1.0 + restitution;
                leftRubberFlash = 1.0;
              }
              ball.vx -= bounce * dot * nx;
              ball.vy -= bounce * dot * ny;
              if (isUpperLeftCushion) {
                const kick = 0.22 + (1 - rubberHold) * 0.55;
                if (Math.abs(dot) < 1.6) {
                  ball.vx += nx * kick;
                  ball.vy += ny * kick;
                }
              } else if (p.color === 'red' && Math.abs(dot) < 1.8) {
                ball.vx += nx * 0.65;
                ball.vy += ny * 0.58;
              }
              if (Math.abs(dot) > 0.9) audio.playPostThud(Math.abs(dot) / 6);
            }
          }
        }

        // Star Rollover Targets
        for (const st of starTargets) {
          const isLit = !state.tilted && ((st.id === 'spot25' && state.spot25Lit) || (st.id === 'spot10' && state.spot10Lit));
          if (isLit && st.cooldown <= 0) {
            const dist = Math.hypot(ball.x - st.x, ball.y - st.y);
            if (dist < st.r + g.BALL_R * 0.45) {
              st.flash = 1.0;
              st.cooldown = 1.4;
              onStarHit(st);
            }
          }
        }

        // Numbered Holes, BALL RETURN & OUTHOLE
        for (const h of holes) {
          const dx = h.x - ball.x;
          const dy = h.y - ball.y;
          const dist = Math.hypot(dx, dy);
          if (!h.occupied) {
            if (dist < h.r + 3.2 && dist > 0.001) {
              const pull = (h.isReturn || h.isOuthole) ? 0.14 : 0.11;
              ball.vx += (dx / dist) * pull;
              ball.vy += (dy / dist) * pull;
            }
            const speed = Math.hypot(ball.vx, ball.vy);
            if (dist < h.r * 0.68 && (h.isReturn || h.isOuthole || speed < 5.6)) {
              ball.active = false;
              if (!h.isReturn && !h.isOuthole) {
                h.occupied = true;
                settledBalls.push({ x: h.x, y: h.y, num: h.num });
              }
              onBallDrop(h);
              return;
            }
          } else {
            const minDist = g.BALL_R * 1.85;
            if (dist < minDist && dist > 0.001) {
              const nx = -dx / dist;
              const ny = -dy / dist;
              ball.x = h.x + nx * minDist;
              ball.y = h.y + ny * minDist;
              const dot = ball.vx * nx + ball.vy * ny;
              if (dot < 0) {
                ball.vx -= 1.55 * dot * nx;
                ball.vy -= 1.55 * dot * ny;
              }
            }
          }
        }

        // Bottom Safety Guard (drains into BALL RETURN or OUTHOLE)
        if (ball.y > 708) {
          ball.active = false;
          onBallDrop(holes[holes.length - 1]);
          return;
        }
      }
    }

    if (!ball.inLane) {
      const speed = Math.hypot(ball.vx, ball.vy);
      const cradling = flippers.some(fl => fl.pressed);
      if (speed < 0.22 && !cradling) {
        ball.stuckTimer += dt;
        if (ball.stuckTimer > 0.75) {
          ball.vx += (214 - ball.x) * 0.014;
          ball.vy += 0.45;
          ball.stuckTimer = 0;
        }
      } else {
        ball.stuckTimer = 0;
      }
    }
  }

  return {
    ball,
    holes,
    posts,
    starTargets,
    wallSegments,
    settledBalls,
    apronCards,
    flippers,
    loadTable,
    resetBalls,
    setFlipper,
    placeTestBallInHole,
    removeTestBallFromHole,
    spawnBallInLane,
    releasePlunger,
    applyNudge,
    update,
    getTable: () => table,
    setPullingPlunger: (val) => { isPullingPlunger = val; },
    isPullingPlunger: () => isPullingPlunger,
    setPlungerPull: (val) => { plungerPull = Math.max(0, Math.min(1, val)); },
    getRenderState: () => ({ plungerPull, gateOpen, gateSpringAnim, leftRubberFlash, nudgeShakeX, nudgeShakeY })
  };
}
"""

# =============================================================================
# 6. UPDATED RENDERER (Draws 1961 Arcade Art, Tapered Flippers & OUTHOLE)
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

  function drawArcadeArtwork(g) {
    // 1961 Flipper Bingo: Deep Emerald & Golden Sunburst Arcade Artwork
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 200);
    skyGrad.addColorStop(0, '#09332a');
    skyGrad.addColorStop(0.55, '#13614e');
    skyGrad.addColorStop(1, '#e69b32');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 205);

    sctx.save();
    sctx.translate(214, 155);
    for (let i = 0; i < 18; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 232, 148, 0.16)' : 'rgba(6, 36, 28, 0.18)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 260, (i * Math.PI) / 9, ((i + 1) * Math.PI) / 9);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Retro Neon-Style Racing Chevrons at Top
    sctx.save();
    sctx.strokeStyle = 'rgba(255, 224, 128, 0.45)';
    sctx.lineWidth = 3;
    for (let i = 0; i < 3; i++) {
      const y = 62 + i * 24;
      sctx.beginPath();
      sctx.moveTo(94, y + 18);
      sctx.lineTo(214, y);
      sctx.lineTo(334, y + 18);
      sctx.stroke();
    }
    sctx.restore();

    // Main Playfield Body Gradient (Emerald -> Teal -> Warm Gold Flipper Deck)
    const bodyGrad = sctx.createLinearGradient(0, 185, 0, 690);
    bodyGrad.addColorStop(0, '#c7521e');
    bodyGrad.addColorStop(0.08, '#176652');
    bodyGrad.addColorStop(0.56, '#125444');
    bodyGrad.addColorStop(0.65, '#e8a838');
    bodyGrad.addColorStop(1, '#f2d479');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 185, g.PF_W, 520);

    // Lower Flipper Arena Spotlight Rays
    sctx.save();
    sctx.translate(214, 665);
    for (let i = 0; i < 16; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 252, 224, 0.24)' : 'rgba(166, 84, 16, 0.10)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 240, Math.PI + (i * Math.PI) / 16, Math.PI + ((i + 1) * Math.PI) / 16);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Bold Crimson & Gold Center Ribbon
    sctx.save();
    sctx.fillStyle = '#9e1c1c';
    sctx.beginPath();
    sctx.moveTo(20, 384);
    sctx.quadraticCurveTo(214, 412, 408, 384);
    sctx.lineTo(408, 404);
    sctx.quadraticCurveTo(214, 432, 20, 404);
    sctx.closePath();
    sctx.fill();
    sctx.strokeStyle = '#ffdf78';
    sctx.lineWidth = 1.5;
    sctx.stroke();

    sctx.fillStyle = '#fff3b0';
    for (let i = 0; i < 9; i++) {
      const t = (i + 0.5) / 9;
      const sx = 28 + t * 372;
      const sy = 394 + Math.sin(t * Math.PI) * 14;
      drawStarOn(sctx, sx, sy, 5, 5.0, 2.2);
      sctx.fill();
    }
    sctx.restore();

    // Flipper Aiming Arrows painted on the lower deck
    sctx.save();
    sctx.fillStyle = 'rgba(158, 28, 28, 0.28)';
    sctx.beginPath();
    sctx.moveTo(214, 558);
    sctx.lineTo(198, 588);
    sctx.lineTo(230, 588);
    sctx.closePath();
    sctx.fill();
    sctx.restore();
  }

  function drawStarlightArtwork(g) {
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 200);
    skyGrad.addColorStop(0, '#0f1c47');
    skyGrad.addColorStop(0.55, '#253b80');
    skyGrad.addColorStop(1, '#c94c5c');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 205);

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

    const bodyGrad = sctx.createLinearGradient(0, 188, 0, 680);
    bodyGrad.addColorStop(0, '#c2364d');
    bodyGrad.addColorStop(0.10, '#2a468c');
    bodyGrad.addColorStop(0.48, '#213a75');
    bodyGrad.addColorStop(0.55, '#f29f4b');
    bodyGrad.addColorStop(1, '#f4cf6e');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 188, g.PF_W, 500);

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
    if (table.features?.flippers) {
      sctx.moveTo(24, 540);
      sctx.lineTo(24, 212);
      sctx.arc(234, 212, 212, Math.PI, 0, false);
      sctx.lineTo(404, 212);
      sctx.lineTo(404, 540);
      sctx.lineTo(306, 618);
      sctx.lineTo(240, 704);
      sctx.lineTo(188, 704);
      sctx.lineTo(122, 618);
    } else {
      sctx.moveTo(24, 520);
      sctx.lineTo(24, 212);
      sctx.arc(234, 212, 212, Math.PI, 0, false);
      sctx.lineTo(404, 212);
      sctx.lineTo(404, 520);
      sctx.lineTo(234, 674);
      sctx.lineTo(194, 674);
    }
    sctx.closePath();
    sctx.clip();

    if (customPlayfieldImg && customPlayfieldImg.complete && customPlayfieldImg.naturalWidth > 0) {
      sctx.drawImage(customPlayfieldImg, 22, 0, 384, 700);
    } else if (table.artStyle === 'arcade') {
      drawArcadeArtwork(g);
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

      if (h.isReturn || h.isOuthole) {
        sctx.fillStyle = h.isOuthole ? '#781010' : '#a81814';
        sctx.font = 'bold 11px Oswald, sans-serif';
        sctx.textAlign = 'center';
        sctx.textBaseline = 'alphabetic';
        sctx.fillText(h.isOuthole ? 'OUTHOLE' : 'BALL RETURN', h.x, h.y - 20);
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

  function drawFlipper(fl) {
    ctx.save();
    ctx.translate(fl.x, fl.y);
    ctx.rotate(fl.angle);

    const len = fl.length;
    const r0 = 8.4;
    const r1 = 4.6;

    // Drop shadow
    ctx.fillStyle = 'rgba(0, 0, 0, 0.32)';
    ctx.beginPath();
    ctx.arc(2, 3, r0, Math.PI * 0.5, Math.PI * 1.5);
    ctx.lineTo(len + 2, -r1 + 3);
    ctx.arc(len + 2, 3, r1, -Math.PI * 0.5, Math.PI * 0.5);
    ctx.closePath();
    ctx.fill();

    // Classic vintage red rubber ring around the flipper bat
    ctx.fillStyle = '#cf241d';
    ctx.beginPath();
    ctx.arc(0, 0, r0, Math.PI * 0.5, Math.PI * 1.5);
    ctx.lineTo(len, -r1);
    ctx.arc(len, 0, r1, -Math.PI * 0.5, Math.PI * 0.5);
    ctx.closePath();
    ctx.fill();
    ctx.strokeStyle = '#5e0e0a';
    ctx.lineWidth = 1.2;
    ctx.stroke();

    // Inner cream-ivory Bakelite flipper core
    ctx.fillStyle = '#faf0d2';
    ctx.beginPath();
    ctx.arc(0, 0, r0 - 2.3, Math.PI * 0.5, Math.PI * 1.5);
    ctx.lineTo(len - 1, -(r1 - 1.8));
    ctx.arc(len - 1, 0, Math.max(1.8, r1 - 1.8), -Math.PI * 0.5, Math.PI * 0.5);
    ctx.closePath();
    ctx.fill();

    // Chrome pivot post
    ctx.fillStyle = '#cfd8e0';
    ctx.beginPath();
    ctx.arc(0, 0, 4.2, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#3b444d';
    ctx.lineWidth = 1;
    ctx.stroke();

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

    // Apron Rule Cards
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

    // One-Way Spring Gate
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

    // Star Rollover Targets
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
      ctx.strokeText('HIT WHEN LIT', st.x, st.y - 34);
      ctx.fillStyle = '#24140a';
      ctx.fillText('HIT WHEN LIT', st.x, st.y - 34);
      ctx.font = 'bold 11px Oswald, sans-serif';
      ctx.strokeText(st.label, st.x, st.y - 22);
      ctx.fillStyle = '#b81d18';
      ctx.fillText(st.label, st.x, st.y - 22);
      ctx.restore();
    }

    // Mechanical Flippers (drawn when table has flippers)
    for (const fl of physics.flippers) {
      drawFlipper(fl);
    }

    // Settled Balls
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
      const hh = physics.holes.find(h => !h.isReturn && !h.isOuthole && h.num === hoveredHoleNum);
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

    // Calibrated Skill-Shot Plunger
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
# 7. UPDATED INPUT CONTROLLER (Flipper Buttons, Keys Z/Shift & Playfield Taps)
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
  let canvasFlipSide = null;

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
      if (h.isReturn || h.isOuthole) continue;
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

    const table = physics.getTable();
    const g = table.geometry;
    if (physics.ball.active && physics.ball.inLane && pt.x >= g.LANE_X - 8 && pt.y >= 460) {
      isDraggingPlunger = true;
      dragStartY = pt.y;
      canvas.setPointerCapture(e.pointerId);
      return;
    }

    // On Flipper tables, tapping the left or right half of the playfield triggers that flipper
    if (table.features?.flippers && !state.testMode && pt.x < g.LANE_X) {
      canvasFlipSide = pt.x < 214 ? 'left' : 'right';
      physics.setFlipper(canvasFlipSide, true);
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
    if (canvasFlipSide) {
      physics.setFlipper(canvasFlipSide, false);
      canvasFlipSide = null;
    }
  };
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);

  // Dedicated On-Screen Flipper Buttons (Multi-touch safe)
  const bindFlipperBtn = (id, side) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      audio.ensureContext();
      physics.setFlipper(side, true);
    });
    const release = (e) => {
      e.preventDefault();
      physics.setFlipper(side, false);
    };
    el.addEventListener('pointerup', release);
    el.addEventListener('pointerleave', release);
    el.addEventListener('pointercancel', release);
  };
  bindFlipperBtn('btnFlipLeft', 'left');
  bindFlipperBtn('btnFlipRight', 'right');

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
    } else if ((e.code === 'KeyZ' || e.code === 'ShiftLeft') && !e.repeat) {
      audio.ensureContext();
      physics.setFlipper('left', true);
    } else if ((e.code === 'Slash' || e.code === 'ShiftRight') && !e.repeat) {
      audio.ensureContext();
      physics.setFlipper('right', true);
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
    } else if (e.code === 'KeyZ' || e.code === 'ShiftLeft') {
      physics.setFlipper('left', false);
    } else if (e.code === 'Slash' || e.code === 'ShiftRight') {
      physics.setFlipper('right', false);
    }
  });

  window.addEventListener('resize', () => renderer.resize());
}
"""

# =============================================================================
# 8. UPDATED BACKGLASS UI (Toggles Flipper Bar visibility per table)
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
    const hasFlippers = Boolean(table.features?.flippers);
    const linesHdr = document.getElementById('magicLinesHeader');
    const sqHdr = document.getElementById('magicSquaresHeader');
    const linesTray = document.getElementById('magicKnobsTray');
    const sqTray = document.getElementById('magicSquaresTray');
    const flipperBar = document.getElementById('flipperBar');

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
    if (flipperBar) {
      flipperBar.classList.toggle('hidden', !hasFlippers);
      flipperBar.classList.toggle('grid', hasFlippers);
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
# 9. UPDATED MAIN.JS (Handles OUTHOLE drain on Flipper tables cleanly)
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
    // Classic BALL RETURN (free re-shoot)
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

    // Flipper Table OUTHOLE (ball drained between flippers without lighting a number)
    if (hole.isOuthole) {
      audio.playRelayClick(0.7);
      if (state.ballsRemaining > 0) {
        backglass.setStatus(`OUTHOLE DRAIN! ${state.ballsRemaining} BALL${state.ballsRemaining === 1 ? '' : 'S'} LEFT — KEEP FLIPPING!`);
        backglass.updateUI();
        setTimeout(() => {
          physics.spawnBallInLane();
          backglass.updateUI();
        }, 500);
      } else {
        state.phase = 'EXTRA_OR_COLLECT';
        if (state.tilted) {
          backglass.setStatus('GAME OVER (TILT). PRESS NEW GAME (1 CR) TO PLAY AGAIN.');
        } else if (state.currentWin > 0) {
          audio.playWinChime();
          backglass.setStatus(`WINNER! ${state.currentWin} CREDITS! PRESS COLLECT WIN OR TRY EXTRA BALL!`);
        } else {
          backglass.setStatus('OUTHOLE — 5 BALLS COMPLETE! TRY EXTRA BALL (1 CR) OR NEW GAME.');
        }
        backglass.updateUI();
      }
      return;
    }

    // Regular 1-25 Numbered Hole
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
  const feat = activeTable.features?.flippers
    ? 'FLIPPER BINGO (Z & / OR FLIP BUTTONS)'
    : (activeTable.features?.magicSquares ? 'MAGIC SQUARES' : 'MAGIC LINES');
  backglass.setStatus(`NEW GAME! ${feat} — BET / ADVANCE (1 CR) OR SHOOT!`);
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

    print("Applying v1.5.0 (Adding Bally 1961 Flipper Bingo table)...")
    write_file("tables/flipper-bingo-1961/config.js", TABLE_FLIPPER_BINGO)
    write_file("tables/registry.js", TABLE_REGISTRY)
    write_file("js/engine/audio.js", AUDIO_JS)
    write_file("index.html", INDEX_HTML)
    write_file("js/engine/physics.js", PHYSICS_JS)
    write_file("js/engine/renderer.js", RENDERER_JS)
    write_file("js/engine/input.js", INPUT_JS)
    write_file("js/ui/backglass.js", BACKGLASS_JS)
    write_file("js/main.js", MAIN_JS)

    print("\n✅ Updated to v1.5.0! Now run:")
    print('  ./Deploy.sh push "v1.5.0: Add Bally 1961 Flipper Bingo table"')


if __name__ == "__main__":
    main()