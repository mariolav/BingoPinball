#!/usr/bin/env python3
"""
v2.0.0 Patcher for BingoPinball (Modular www/ version).

Adds a true Non-Bingo 1970s Electromechanical Pinball machine to the TABLES switcher:
  - SILVER COMET (1974) — mode: 'pinball'
    * 5-digit mechanical rolling score reels + persistent High Score
    * 3 active Pop Bumpers, L/R triangular Slingshot Kickers, Top A-B-C Rollover Lanes
    * 5-Bank Drop Targets (clear all 5 for 5,000 pts + Shoot Again!)
    * Right Kickout Saucer (holds ball, scores 1,000 + Bonus, kicks back out)
    * End-of-Ball Bonus Ladder (1K-10K) with 2X / 3X / 5X multipliers & chime countdown
    * Preserves all existing Bingo tables, Glass-Off Test Mode (live ball drop),
      upper-left rubber stopper clearance (43, 148), and TILT game-over rules.

Usage:
  python3 patch_v200.py
"""

import re
import sys
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")


def read_text(rel_path: str) -> str:
    p = WWW_DIR / rel_path
    if not p.is_file():
        print(f"Error: Missing required file {p}", file=sys.stderr)
        sys.exit(1)
    return p.read_text(encoding="utf-8")


def write_file(rel_path: str, content: str) -> None:
    target = WWW_DIR / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"  [OK] {target}")


# =============================================================================
# 1. NEW TABLE CONFIG: SILVER COMET (1974) — NON-BINGO 1970s EM PINBALL
# =============================================================================
TABLE_SILVER_COMET = r"""
export default {
  id: 'silver-comet-1974',
  name: 'SILVER COMET',
  manufacturer: 'CLASSIC 1974',
  mode: 'pinball',
  artStyle: 'pinball70s',
  description: '1970s Electromechanical Pinball (Non-Bingo)! 3 Pop Bumpers, A-B-C Top Lanes, 5-Bank Drop Targets, Kickout Saucer, Slingshots & 5-Reel Score Glass.',

  theme: {
    glassBg: 'linear-gradient(180deg, #1b1038 0%, #311a5c 42%, #1d123d 76%, #0f0824 100%)',
    marqueeBg: 'linear-gradient(180deg, #c93818 0%, #8f1d0e 55%, #540c06 100%)'
  },

  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 0, 4: 0, 5: 0 },
  oddsSteps: [1],

  features: {
    pinball: true,
    flippers: true,
    magicLines: false,
    magicSquares: false,
    ballsPerGame: 5,
    extraBallsMax: 0
  },

  geometry: {
    PF_W: 460,
    PF_H: 760,
    LANE_X: 412,
    LANE_CENTER: 434,
    GATE_PIVOT_Y: 158,
    BALL_R: 9.0,
    HOLE_R: 12.8,

    // No 1-25 Bingo holes on classic pinball
    holeRows: [],

    // Center OUTHOLE below the flippers
    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [],

    // Top A-B-C Rollover Lanes
    rolloverLanes: [
      { id: 'A', label: 'A', x: 152, y: 128, r: 14 },
      { id: 'B', label: 'B', x: 204, y: 128, r: 14 },
      { id: 'C', label: 'C', x: 256, y: 128, r: 14 }
    ],

    // 3 Active Pop Bumpers in classic triangle formation
    popBumpers: [
      { id: 'pb1', x: 142, y: 236, r: 21, color: '#e63928', cap: '#fff1a8', points: 100 },
      { id: 'pb2', x: 282, y: 236, r: 21, color: '#288ce6', cap: '#d6f4ff', points: 100 },
      { id: 'pb3', x: 212, y: 314, r: 21, color: '#f09e1f', cap: '#fff5c2', points: 100 }
    ],

    // 5-Bank Drop Targets along the left side (classic right-flipper shot!)
    dropTargets: [
      { id: 0, x: 54, y: 280, r: 10.5, points: 500 },
      { id: 1, x: 59, y: 312, r: 10.5, points: 500 },
      { id: 2, x: 64, y: 344, r: 10.5, points: 500 },
      { id: 3, x: 69, y: 376, r: 10.5, points: 500 },
      { id: 4, x: 74, y: 408, r: 10.5, points: 500 }
    ],

    // Mid-Right Kickout Saucer (classic left-flipper shot!)
    saucer: {
      x: 342,
      y: 336,
      r: 15.5,
      points: 1000,
      ejectVx: -5.6,
      ejectVy: 3.1
    },

    // Left & Right Triangular Slingshot Kickers above the flippers
    slingshots: [
      {
        side: 'left',
        ax: 66, ay: 472,
        bx: 112, by: 546,
        cx: 66, cy: 534,
        kickX: 4.8, kickY: -3.2,
        points: 10
      },
      {
        side: 'right',
        ax: 362, ay: 472,
        bx: 316, by: 546,
        cx: 362, cy: 534,
        kickX: -4.8, kickY: -3.2,
        points: 10
      }
    ],

    // Left & Right Mechanical Flippers
    flippers: [
      {
        side: 'left',
        x: 126, y: 622,
        length: 66,
        restAngle: 0.44,
        activeAngle: -0.52
      },
      {
        side: 'right',
        x: 302, y: 622,
        length: 66,
        restAngle: Math.PI - 0.44,
        activeAngle: Math.PI + 0.52
      }
    ],

    // Guide posts (including upper-left adjustable rubber stopper at 43, 148)
    posts: [
      { x: 43, y: 148, r: 10.5, color: 'red' },
      { x: 126, y: 104, r: 5.5, color: 'yellow' },
      { x: 178, y: 104, r: 5.5, color: 'yellow' },
      { x: 230, y: 104, r: 5.5, color: 'yellow' },
      { x: 282, y: 104, r: 5.5, color: 'yellow' },
      { x: 126, y: 156, r: 5.5, color: 'yellow' },
      { x: 178, y: 156, r: 5.5, color: 'yellow' },
      { x: 230, y: 156, r: 5.5, color: 'yellow' },
      { x: 282, y: 156, r: 5.5, color: 'yellow' },
      { x: 344, y: 186, r: 7.5, color: 'red' },
      { x: 374, y: 266, r: 7.5, color: 'yellow' },
      { x: 368, y: 404, r: 8.0, color: 'red' },
      { x: 64, y: 444, r: 7.5, color: 'yellow' }
    ],

    // Outer walls, A-B-C lane dividers, slingshot side walls, and under-flipper funnel
    wallSegments: [
      // Outer left & right rails + wide-mouth outhole funnel
      { x1: 24, y1: 205, x2: 24, y2: 540 },
      { x1: 24, y1: 540, x2: 122, y2: 618 },
      { x1: 122, y1: 626, x2: 202, y2: 688 },
      { x1: 404, y1: 205, x2: 404, y2: 540 },
      { x1: 404, y1: 540, x2: 306, y2: 618 },
      { x1: 306, y1: 626, x2: 226, y2: 688 },
      // Top A-B-C lane divider walls
      { x1: 126, y1: 104, x2: 126, y2: 156 },
      { x1: 178, y1: 104, x2: 178, y2: 156 },
      { x1: 230, y1: 104, x2: 230, y2: 156 },
      { x1: 282, y1: 104, x2: 282, y2: 156 },
      // Slingshot passive back/bottom edges
      { x1: 66, y1: 472, x2: 66, y2: 534 },
      { x1: 66, y1: 534, x2: 112, y2: 546 },
      { x1: 362, y1: 472, x2: 362, y2: 534 },
      { x1: 362, y1: 534, x2: 316, y2: 546 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 676, w: 122, h: 74,
        title: 'SILVER COMET • 1974',
        lines: ['LIGHT A-B-C LANES', 'FOR 2X-5X BONUS.', 'CLEAR 5 DROP TARGETS', 'FOR 5,000 & EXTRA BALL!'],
        cta: '5 BALLS PER GAME', accent: '#7c24a8'
      },
      {
        id: 'stars', x: 286, y: 676, w: 122, h: 74,
        title: 'SAUCER & BUMPERS',
        lines: ['POP BUMPERS: 100 PTS', 'SAUCER: 1,000 + BONUS', 'SLINGSHOTS: 10 PTS', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#b83214'
      }
    ]
  }
};
"""


# =============================================================================
# 2. PATCH REGISTRY.JS (Preserves all existing tables, appends Silver Comet)
# =============================================================================
def patch_registry_js() -> None:
    code = read_text("tables/registry.js")
    if "silverComet1974" not in code:
        code = "import silverComet1974 from './silver-comet-1974/config.js';\n" + code
        code = re.sub(
            r"(export const TABLES\s*=\s*\[[\s\S]*?)(\n\];)",
            r"\1,\n  silverComet1974\2",
            code,
            count=1,
        )
        write_file("tables/registry.js", code)
    else:
        print("  [SKIP] silverComet1974 already in tables/registry.js")


# =============================================================================
# 3. PATCH CABINET.CSS (Adds 1970s Mechanical Score Reel & EM Lamp styles)
# =============================================================================
PINBALL_CSS_ADDON = r"""
/* === 1970s Electromechanical Pinball Score Glass (v2.0.0) === */
.score-reel-bezel {
  background: linear-gradient(180deg, #d7dfe6 0%, #7f8a94 48%, #424a52 100%);
  border: 2.5px solid #1e2328;
  border-radius: 9px;
  padding: 5px;
  box-shadow: 0 5px 14px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.7);
}
.score-reel-window {
  display: flex;
  gap: 3px;
  background: #0d1013;
  padding: 4px 5px;
  border-radius: 5px;
  box-shadow: inset 0 3px 8px rgba(0, 0, 0, 0.92);
}
.score-reel-wheel {
  width: 34px;
  height: 46px;
  overflow: hidden;
  position: relative;
  border-radius: 3px;
  background: linear-gradient(180deg, #aba89d 0%, #ffffff 20%, #ffffff 80%, #9c998e 100%);
  box-shadow: inset 0 3px 4px rgba(0, 0, 0, 0.4), inset 0 -3px 4px rgba(0, 0, 0, 0.4);
}
.score-reel-strip {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  transition: transform 0.12s cubic-bezier(0.22, 1, 0.36, 1);
  will-change: transform;
}
.score-reel-digit {
  height: 46px;
  line-height: 46px;
  text-align: center;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  font-size: 32px;
  color: #111111;
}
.pinball-bonus-pill {
  background: linear-gradient(180deg, #1b1733 0%, #100d21 100%);
  border: 1.5px solid #5c4b8a;
  color: #8f84b8;
  transition: all 0.14s ease;
}
.pinball-bonus-pill.lit {
  background: linear-gradient(180deg, #fff3ad 0%, #ffbe3b 55%, #d97706 100%);
  border-color: #ffffff;
  color: #260d02;
  box-shadow: 0 0 12px rgba(255, 198, 72, 0.9);
}
"""


def patch_cabinet_css() -> None:
    css = read_text("css/cabinet.css")
    if ".score-reel-bezel" not in css:
        css = css.rstrip() + "\n\n" + PINBALL_CSS_ADDON.lstrip("\n")
        write_file("css/cabinet.css", css)
    else:
        print("  [SKIP] Pinball CSS already in css/cabinet.css")


# =============================================================================
# 4. PATCH INDEX.HTML (v2.0.0 badge + 1970s EM Score Glass View)
# =============================================================================
PINBALL_BACKGLASS_HTML = r"""
        <!-- 1970s EM PINBALL SCORE GLASS VIEW (Auto-shown on mode: 'pinball' tables) -->
        <div id="pinballBackglassView" class="hidden w-full flex-col items-center gap-2.5 mt-1">
          <!-- 5-Digit Mechanical Rolling Score Reels -->
          <div class="w-full rounded-xl bg-black/45 border-2 border-amber-400/80 p-3 flex flex-col items-center shadow-inner">
            <div class="flex items-center justify-between w-full px-1 mb-1.5">
              <span class="font-oswald text-xs tracking-widest text-amber-300 font-bold">PLAYER 1 SCORE</span>
              <span class="font-mono-retro text-xs text-purple-200">HIGH: <strong id="pinballHighScore" class="text-amber-300">00000</strong></span>
            </div>
            <div class="score-reel-bezel">
              <div class="score-reel-window" id="scoreReels">
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel0"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel1"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel2"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel3"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel4"></div></div>
              </div>
            </div>
            <div class="grid grid-cols-2 gap-2 w-full mt-2.5">
              <div id="lampShootAgain" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs tracking-wider">
                SAME PLAYER SHOOTS AGAIN
              </div>
              <div id="lampBonusReady" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs tracking-wider">
                BONUS: <span id="pinballBonusText">1,000 × 1X</span>
              </div>
            </div>
          </div>

          <!-- Top Lanes (A-B-C) & 5-Bank Drop Targets Status -->
          <div class="w-full grid grid-cols-12 gap-2">
            <div class="col-span-5 rounded-lg bg-indigo-950/80 border border-amber-400/70 p-2 flex flex-col gap-1.5">
              <div class="text-center font-oswald text-[10px] tracking-widest text-amber-200">TOP LANES (ADVANCE X)</div>
              <div class="grid grid-cols-3 gap-1.5">
                <div id="lampLaneA" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-sm">A</div>
                <div id="lampLaneB" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-sm">B</div>
                <div id="lampLaneC" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-sm">C</div>
              </div>
            </div>

            <div class="col-span-7 rounded-lg bg-indigo-950/80 border border-amber-400/70 p-2 flex flex-col gap-1.5">
              <div class="text-center font-oswald text-[10px] tracking-widest text-amber-200">5-BANK DROP TARGETS (5,000 + EB)</div>
              <div class="grid grid-cols-5 gap-1">
                <div id="lampDrop0" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">1</div>
                <div id="lampDrop1" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">2</div>
                <div id="lampDrop2" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">3</div>
                <div id="lampDrop3" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">4</div>
                <div id="lampDrop4" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">5</div>
              </div>
            </div>
          </div>

          <!-- End-of-Ball Bonus Ladder & Multipliers -->
          <div class="w-full rounded-lg bg-indigo-950/80 border border-amber-400/75 p-2 flex flex-col gap-1.5">
            <div class="flex items-center justify-between px-1">
              <span class="font-oswald text-[10px] tracking-widest text-amber-200">END-OF-BALL BONUS LADDER</span>
              <div class="flex gap-1">
                <span id="lampMult2x" class="lamp-box rounded px-2 py-0.5 font-oswald font-bold text-[10px]">2X</span>
                <span id="lampMult3x" class="lamp-box rounded px-2 py-0.5 font-oswald font-bold text-[10px]">3X</span>
                <span id="lampMult5x" class="lamp-box rounded px-2 py-0.5 font-oswald font-bold text-[10px]">5X</span>
              </div>
            </div>
            <div class="grid grid-cols-5 gap-1">
              <div id="bonusStep1" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">1K</div>
              <div id="bonusStep2" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">2K</div>
              <div id="bonusStep3" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">3K</div>
              <div id="bonusStep4" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">4K</div>
              <div id="bonusStep5" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">5K</div>
              <div id="bonusStep6" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">6K</div>
              <div id="bonusStep7" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">7K</div>
              <div id="bonusStep8" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">8K</div>
              <div id="bonusStep9" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">9K</div>
              <div id="bonusStep10" class="pinball-bonus-pill rounded py-1 text-center font-oswald font-bold text-[11px]">10K</div>
            </div>
          </div>
        </div>
"""


def patch_index_html() -> None:
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v2.0.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=2.0.0", html)

    # Tag the 3 Bingo-specific blocks so backglass.js can hide them in pinball mode
    if 'id="bingoFrameBox"' not in html:
        html = html.replace(
            '<div class="bingo-frame rounded-xl p-1.5 sm:p-2">',
            '<div id="bingoFrameBox" class="bingo-frame rounded-xl p-1.5 sm:p-2">',
            1,
        )
    if 'id="bingoFeatureRow"' not in html:
        html = html.replace(
            '<div class="w-full grid grid-cols-12 gap-1.5 sm:gap-2 mt-2 min-h-[104px] sm:min-h-[114px]">',
            '<div id="bingoFeatureRow" class="w-full grid grid-cols-12 gap-1.5 sm:gap-2 mt-2 min-h-[104px] sm:min-h-[114px]">',
            1,
        )
    if 'id="bingoExtraStrip"' not in html:
        html = html.replace(
            '<div class="w-full mt-1.5 rounded-lg bg-red-950/85 border border-amber-400/80 p-1 grid grid-cols-3 gap-1.5 shadow">',
            '<div id="bingoExtraStrip" class="w-full mt-1.5 rounded-lg bg-red-950/85 border border-amber-400/80 p-1 grid grid-cols-3 gap-1.5 shadow">',
            1,
        )

    # Insert the 1970s EM Pinball Score Glass right after the Extra Balls strip
    if 'id="pinballBackglassView"' not in html:
        marker = '<div id="lampExtra3" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">3RD EXTRA BALL</div>\n        </div>'
        if marker in html:
            html = html.replace(marker, marker + "\n" + PINBALL_BACKGLASS_HTML, 1)
        else:
            print("  [WARN] Could not locate Extra Balls strip marker in index.html!", file=sys.stderr)
            sys.exit(1)

    write_file("index.html", html)


# =============================================================================
# 5. UPDATED AUDIO ENGINE (Adds EM Pop Bumper, Chime Bell, Drop Target, Slingshot)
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

  // Authentic 1970s EM Pop Bumper solenoid thump + bright chime bar
  playPopBumper(pitch = 1.0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const thump = ctx.createOscillator();
    const tg = ctx.createGain();
    thump.type = 'triangle';
    thump.frequency.setValueAtTime(210, now);
    thump.frequency.exponentialRampToValueAtTime(55, now + 0.075);
    tg.gain.setValueAtTime(0.16, now);
    tg.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
    thump.connect(tg).connect(ctx.destination);
    thump.start(now);
    thump.stop(now + 0.085);

    const chime = ctx.createOscillator();
    const cg = ctx.createGain();
    chime.type = 'sine';
    chime.frequency.setValueAtTime(1174.66 * pitch, now); // D6 EM chime bar
    cg.gain.setValueAtTime(0.08, now);
    cg.gain.exponentialRampToValueAtTime(0.001, now + 0.28);
    chime.connect(cg).connect(ctx.destination);
    chime.start(now);
    chime.stop(now + 0.3);
  }

  playSlingshot() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(260, now);
    osc.frequency.exponentialRampToValueAtTime(90, now + 0.06);
    gain.gain.setValueAtTime(0.11, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.065);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.07);
  }

  playDropTarget() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    [880, 1318.5].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + i * 0.04);
      gain.gain.setValueAtTime(0.1, now + i * 0.04);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.04 + 0.22);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now + i * 0.04);
      osc.stop(now + i * 0.04 + 0.24);
    });
  }

  playBonusTick(step = 0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const notes = [659.25, 783.99, 987.77, 1174.66];
    const freq = notes[step % notes.length];
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(freq, now);
    gain.gain.setValueAtTime(0.08, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.14);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.15);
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
# 6. UPDATED BINGO RULES (Adds Pinball Score, High Score, Bonus & Target State)
# =============================================================================
BINGO_RULES_JS = r"""
export const MAGIC_SQUARE_CELLS = [
  [[0, 0], [0, 1], [1, 1], [1, 0]],
  [[0, 3], [0, 4], [1, 4], [1, 3]],
  [[3, 0], [3, 1], [4, 1], [4, 0]],
  [[3, 3], [3, 4], [4, 4], [4, 3]]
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
  return null;
}

export function createGameState() {
  let savedHigh = 0;
  try {
    savedHigh = parseInt(localStorage.getItem('silverCometHighScore') || '0', 10) || 0;
  } catch (_) {}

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
    squareRotations: [0, 0, 0, 0],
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
    freePlay: false,

    // 1970s Classic Pinball (Non-Bingo) State
    pinballScore: 0,
    highScore: savedHigh,
    pinballBonus: 1,       // 1..10 (x1,000 pts)
    bonusMultiplier: 1,    // 1, 2, 3, or 5
    abcLit: { A: false, B: false, C: false },
    dropTargetsDown: [false, false, false, false, false],
    shootAgain: false,
    countingBonus: false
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
    if (!info) return state.cardCols[c][r];
    const rot = state.squareRotations[info.sq] || 0;
    const origPos = ((info.pos - rot) % 4 + 4) % 4;
    const [origR, origC] = MAGIC_SQUARE_CELLS[info.sq][origPos];
    return state.cardCols[origC][origR];
  }
  const off = c < 3 ? state.colOffsets[c] : 0;
  const idx = ((r - off) % 5 + 5) % 5;
  return state.cardCols[c][idx];
}

export function evaluateWins(state, table) {
  state.winCells.clear();
  if (state.tilted || table?.mode === 'pinball') {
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
# 7. UPDATED PHYSICS ENGINE (Pop Bumpers, Slingshots, A-B-C, Drop Targets, Saucer)
# =============================================================================
PHYSICS_JS = r"""
export function createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch,
  onBallDrop,
  onStarHit,
  onPinballEvent,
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

  // 1970s Classic Pinball interactive elements
  const popBumpers = [];
  const slingshots = [];
  const rolloverLanes = [];
  const dropTargets = [];
  let saucer = null;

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
  let releasePlateAlign = 0;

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
    popBumpers.length = 0;
    slingshots.length = 0;
    rolloverLanes.length = 0;
    dropTargets.length = 0;
    saucer = null;

    for (const row of (g.holeRows || [])) {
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

    if (g.returnHole) {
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
    }

    for (const st of (g.starTargets || [])) starTargets.push({ ...st, flash: 0, cooldown: 0 });
    for (const p of (g.posts || [])) posts.push({ ...p });
    for (const seg of (g.wallSegments || [])) wallSegments.push({ ...seg });
    for (const card of (g.apronCards || [])) apronCards.push({ ...card, hover: false });
    for (const fl of (g.flippers || [])) flippers.push({ ...fl, angle: fl.restAngle, pressed: false, omega: 0 });
    for (const pb of (g.popBumpers || [])) popBumpers.push({ ...pb, flash: 0 });
    for (const sl of (g.slingshots || [])) slingshots.push({ ...sl, flash: 0, cooldown: 0 });
    for (const rl of (g.rolloverLanes || [])) rolloverLanes.push({ ...rl, flash: 0, cooldown: 0 });
    for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });
    if (g.saucer) saucer = { ...g.saucer, holdTimer: 0, cooldown: 0, flash: 0 };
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

  function resetDropTargets() {
    dropTargets.forEach((dt, idx) => {
      dt.down = false;
      dt.flash = 0.8;
      if (state.dropTargetsDown) state.dropTargetsDown[idx] = false;
    });
  }

  function resetBalls() {
    settledBalls.length = 0;
    holes.forEach(h => { h.occupied = false; });
    flippers.forEach(fl => {
      fl.pressed = false;
      fl.angle = fl.restAngle;
      fl.omega = 0;
    });
    if (saucer) {
      saucer.holdTimer = 0;
      saucer.cooldown = 0;
      saucer.flash = 0;
    }
    resetDropTargets();
  }

  function triggerBallRelease() {
    releasePlateAlign = 1.0;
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

  function isInsidePlayableArea(x, y) {
    if (!table) return false;
    const g = table.geometry;
    const pad = g.BALL_R + 3;
    if (y < 24 || y > 652) return false;
    if (x < 24 + pad || x > g.LANE_X - pad - 2) return false;
    if (y < 212 && Math.hypot(x - 234, y - 212) > 212 - pad) return false;
    if (table.features?.flippers) {
      if (y > 540 && y <= 618) {
        const t = (y - 540) / 78;
        if (x < 24 + t * 98 + pad || x > 404 - t * 98 - pad) return false;
      } else if (y > 618) {
        const t = (y - 618) / 70;
        if (x < 122 + t * 80 + pad || x > 306 - t * 80 - pad) return false;
      }
    } else if (y > 520) {
      const t = (y - 520) / 154;
      if (x < 24 + t * 170 + pad || x > 404 - t * 170 - pad) return false;
    }
    return true;
  }

  function dropLiveTestBallAt(x, y) {
    if (!isInsidePlayableArea(x, y)) return false;
    ball.active = true;
    ball.inLane = false;
    ball.x = x;
    ball.y = y;
    ball.vx = (Math.random() - 0.5) * 0.4;
    ball.vy = 0.25;
    ball.stuckTimer = 0;
    if (saucer) saucer.holdTimer = 0;
    audio.playRelayClick(1.15);
    onStatus(`DROPPED LIVE TEST BALL AT (${Math.round(x)}, ${Math.round(y)}) — WATCH INERTIA & BOUNCES.`);
    onUiUpdate();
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
    if (saucer) saucer.holdTimer = 0;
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

  function triggerTiltGameOver() {
    if (state.tilted) return;
    state.tilted = true;
    state.tiltMeter = 100;
    state.currentWin = 0;
    state.winCells.clear();
    state.ballsRemaining = 0;
    state.phase = 'EXTRA_OR_COLLECT';
    isPullingPlunger = false;
    plungerPull = 0;
    flippers.forEach(fl => { fl.pressed = false; });

    if (ball.active && ball.inLane) {
      ball.inLane = false;
      ball.vx = -2.4;
      ball.vy = 1.2;
      gateOpen = 1;
    }

    audio.playTiltBuzz();
    onStatus('TILT! GAME OVER — DISPLAY OFF, FLIPPERS DEAD, BALL ROLLS FREE.');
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
      triggerTiltGameOver();
    } else if (state.tiltMeter >= 55) {
      onStatus('DANGER! EASY ON THE CABINET OR IT WILL TILT!');
      onUiUpdate();
    }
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
    releasePlateAlign = Math.max(0, releasePlateAlign - dt * 2.2);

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
    for (const pb of popBumpers) pb.flash = Math.max(0, pb.flash - dt * 4.5);
    for (const sl of slingshots) {
      sl.flash = Math.max(0, sl.flash - dt * 4.5);
      sl.cooldown = Math.max(0, sl.cooldown - dt);
    }
    for (const rl of rolloverLanes) {
      rl.flash = Math.max(0, rl.flash - dt * 3.0);
      rl.cooldown = Math.max(0, rl.cooldown - dt);
    }
    for (const dtItem of dropTargets) dtItem.flash = Math.max(0, dtItem.flash - dt * 3.0);

    // Saucer hold & kickout timer
    if (saucer) {
      saucer.flash = Math.max(0, saucer.flash - dt * 2.5);
      saucer.cooldown = Math.max(0, saucer.cooldown - dt);
      if (saucer.holdTimer > 0) {
        saucer.holdTimer -= dt;
        ball.x = saucer.x;
        ball.y = saucer.y;
        ball.vx = 0;
        ball.vy = 0;
        if (saucer.holdTimer <= 0) {
          saucer.holdTimer = 0;
          saucer.cooldown = 0.85;
          saucer.flash = 1.0;
          ball.vx = saucer.ejectVx + (Math.random() - 0.5) * 0.8;
          ball.vy = saucer.ejectVy + (Math.random() - 0.5) * 0.5;
          if (audio.playPopBumper) audio.playPopBumper(0.85);
        }
        return;
      }
    }

    const SUBSTEPS = flippers.length > 0 ? 6 : 4;
    const subDt = dt / SUBSTEPS;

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
    const baseG = table.mode === 'pinball' ? 0.115 : (flippers.length > 0 ? 0.085 : 0.048);
    const gravity = baseG + Math.sin(rad) * 1.65;
    const subGravity = gravity / SUBSTEPS;
    const subDamp = Math.pow(0.9968, 1 / SUBSTEPS);
    const rubberHold = Math.max(0, Math.min(1, state.leftArchRubber ?? 0.90));

    for (let step = 0; step < SUBSTEPS; step++) {
      if (!ball.active) return;

      for (const fl of flippers) {
        const prevAngle = fl.angle;
        const target = fl.pressed && !state.tilted ? fl.activeAngle : fl.restAngle;
        const diff = target - fl.angle;
        const speed = fl.pressed ? 25.0 : 14.5;
        const maxStep = speed * subDt;
        if (Math.abs(diff) <= maxStep) fl.angle = target;
        else fl.angle += Math.sign(diff) * maxStep;
        fl.omega = (fl.angle - prevAngle) / subDt;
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
        // Wall Segments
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

        // Active Slingshot Kicker Faces (1970s EM Pinball)
        for (const sl of slingshots) {
          const vx = sl.bx - sl.ax;
          const vy = sl.by - sl.ay;
          const lenSq = vx * vx + vy * vy;
          let t = ((ball.x - sl.ax) * vx + (ball.y - sl.ay) * vy) / lenSq;
          t = Math.max(0, Math.min(1, t));
          const px = sl.ax + t * vx;
          const py = sl.ay + t * vy;
          const dx = ball.x - px;
          const dy = ball.y - py;
          const dist = Math.hypot(dx, dy);
          const minDist = g.BALL_R + 3.0;
          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = px + nx * minDist;
            ball.y = py + ny * minDist;
            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              ball.vx -= 1.75 * dot * nx;
              ball.vy -= 1.75 * dot * ny;
              if (!state.tilted && sl.cooldown <= 0) {
                ball.vx += sl.kickX;
                ball.vy += sl.kickY;
                sl.flash = 1.0;
                sl.cooldown = 0.2;
                if (audio.playSlingshot) audio.playSlingshot();
                if (onPinballEvent) onPinballEvent({ type: 'slingshot', points: sl.points });
              }
            }
          }
        }

        // Active Pop Bumpers (1970s EM Pinball)
        for (const pb of popBumpers) {
          const dx = ball.x - pb.x;
          const dy = ball.y - pb.y;
          const dist = Math.hypot(dx, dy);
          const minDist = g.BALL_R + pb.r;
          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = pb.x + nx * minDist;
            ball.y = pb.y + ny * minDist;
            const kickSpeed = state.tilted ? 2.5 : 9.8;
            ball.vx = nx * kickSpeed + (Math.random() - 0.5) * 0.9;
            ball.vy = ny * kickSpeed + (Math.random() - 0.5) * 0.9;
            if (!state.tilted) {
              pb.flash = 1.0;
              if (audio.playPopBumper) audio.playPopBumper(pb.id === 'pb1' ? 1.0 : (pb.id === 'pb2' ? 1.15 : 0.9));
              if (onPinballEvent) onPinballEvent({ type: 'bumper', points: pb.points });
            }
          }
        }

        // 5-Bank Drop Targets (1970s EM Pinball)
        for (const dtItem of dropTargets) {
          if (dtItem.down) continue;
          const dx = ball.x - dtItem.x;
          const dy = ball.y - dtItem.y;
          const dist = Math.hypot(dx, dy);
          const minDist = g.BALL_R + dtItem.r;
          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = dtItem.x + nx * minDist;
            ball.y = dtItem.y + ny * minDist;
            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              ball.vx -= 1.8 * dot * nx;
              ball.vy -= 1.8 * dot * ny;
            }
            if (!state.tilted) {
              dtItem.down = true;
              dtItem.flash = 1.0;
              if (audio.playDropTarget) audio.playDropTarget();
              if (onPinballEvent) onPinballEvent({ type: 'dropTarget', id: dtItem.id, points: dtItem.points });
            }
          }
        }

        // Top A-B-C Rollover Lanes (1970s EM Pinball)
        for (const rl of rolloverLanes) {
          if (!state.tilted && rl.cooldown <= 0) {
            const dist = Math.hypot(ball.x - rl.x, ball.y - rl.y);
            if (dist < rl.r + g.BALL_R * 0.4) {
              rl.flash = 1.0;
              rl.cooldown = 0.9;
              audio.playStarSpot();
              if (onPinballEvent) onPinballEvent({ type: 'rollover', id: rl.id, points: 500 });
            }
          }
        }

        // Mid-Right Kickout Saucer (1970s EM Pinball)
        if (saucer && !state.tilted && saucer.cooldown <= 0 && saucer.holdTimer <= 0) {
          const dist = Math.hypot(ball.x - saucer.x, ball.y - saucer.y);
          if (dist < saucer.r * 0.85) {
            saucer.holdTimer = 0.65;
            saucer.flash = 1.0;
            ball.x = saucer.x;
            ball.y = saucer.y;
            ball.vx = 0;
            ball.vy = 0;
            audio.playHoleDrop();
            if (onPinballEvent) onPinballEvent({ type: 'saucer', points: saucer.points });
            return;
          }
        }

        // Mechanical Flippers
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

            const rx = cx - fl.x;
            const ry = cy - fl.y;
            const vxSurf = (-fl.omega * ry) / 60;
            const vySurf = (fl.omega * rx) / 60;

            const rvx = ball.vx - vxSurf;
            const rvy = ball.vy - vySurf;
            const vn = rvx * nx + rvy * ny;

            if (vn < 0) {
              const swingingUp = (fl.side === 'left' && fl.omega < -1.0) || (fl.side === 'right' && fl.omega > 1.0);
              const restitution = swingingUp ? 0.90 : 0.42;
              ball.vx -= (1 + restitution) * vn * nx;
              ball.vy -= (1 + restitution) * vn * ny;

              if (swingingUp) {
                const leverage = 0.58 + t * 0.78;
                ball.vx += nx * 2.4 * leverage;
                ball.vy += ny * 3.7 * leverage;
                audio.playPostThud(0.85);
              } else if (Math.abs(vn) > 1.2) {
                audio.playPostThud(Math.abs(vn) / 8);
              }

              const spd = Math.hypot(ball.vx, ball.vy);
              if (spd > 22.0) {
                ball.vx = (ball.vx / spd) * 22.0;
                ball.vy = (ball.vy / spd) * 22.0;
              }
            }
          }
        }

        // Deflection Posts & Upper-Left Rubber Stopper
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

        // Star Rollover Targets (Bingo tables)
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

        // Holes (1-25 Bingo Holes, BALL RETURN & OUTHOLE)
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

        // Guide missed balls below the flippers smoothly toward center outhole
        if (table.features?.flippers && ball.y > 644) {
          ball.vx += (214 - ball.x) * 0.018;
          ball.vy = Math.max(ball.vy, 0.85);
        }

        if (ball.y > 708 && holes.length > 0) {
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
    popBumpers,
    slingshots,
    rolloverLanes,
    dropTargets,
    getSaucer: () => saucer,
    loadTable,
    resetBalls,
    resetDropTargets,
    triggerBallRelease,
    setFlipper,
    placeTestBallInHole,
    removeTestBallFromHole,
    isInsidePlayableArea,
    dropLiveTestBallAt,
    spawnBallInLane,
    releasePlunger,
    triggerTiltGameOver,
    applyNudge,
    update,
    getTable: () => table,
    setPullingPlunger: (val) => { isPullingPlunger = val; },
    isPullingPlunger: () => isPullingPlunger,
    setPlungerPull: (val) => { plungerPull = Math.max(0, Math.min(1, val)); },
    getRenderState: () => ({
      plungerPull,
      gateOpen,
      gateSpringAnim,
      leftRubberFlash,
      nudgeShakeX,
      nudgeShakeY,
      releasePlateAlign
    })
  };
}
"""

# =============================================================================
# 8. UPDATED RENDERER (Adds 1974 Silver Comet Art, Pop Bumpers, Slingshots, etc.)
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

  function drawPinball70sArtwork(g) {
    // 1974 Silver Comet: Deep Cosmic Purple -> Atomic Sunset Orange -> Cream Gold Deck
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 220);
    skyGrad.addColorStop(0, '#12082b');
    skyGrad.addColorStop(0.55, '#2b1457');
    skyGrad.addColorStop(1, '#b82e3a');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 225);

    // Atomic Sunburst centered on the Pop Bumper triangle
    sctx.save();
    sctx.translate(212, 265);
    for (let i = 0; i < 24; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 224, 130, 0.13)' : 'rgba(18, 8, 43, 0.16)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 320, (i * Math.PI) / 12, ((i + 1) * Math.PI) / 12);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Lower Playfield Gradient (Cosmic Indigo -> Comet Amber -> Vintage Cream)
    const bodyGrad = sctx.createLinearGradient(0, 210, 0, 700);
    bodyGrad.addColorStop(0, '#271452');
    bodyGrad.addColorStop(0.45, '#1d2d66');
    bodyGrad.addColorStop(0.68, '#d97629');
    bodyGrad.addColorStop(1, '#f5d782');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 210, g.PF_W, 500);

    // Sweeping 1970s Comet Arc across center playfield
    sctx.save();
    sctx.strokeStyle = 'rgba(255, 236, 156, 0.32)';
    sctx.lineWidth = 14;
    sctx.beginPath();
    sctx.arc(214, 495, 165, Math.PI * 1.12, Math.PI * 1.88);
    sctx.stroke();

    sctx.strokeStyle = 'rgba(255, 92, 58, 0.42)';
    sctx.lineWidth = 5;
    sctx.beginPath();
    sctx.arc(214, 495, 152, Math.PI * 1.15, Math.PI * 1.85);
    sctx.stroke();
    sctx.restore();

    // Retro 1974 Center Emblem & Bonus Arrow
    sctx.save();
    sctx.fillStyle = 'rgba(255, 240, 180, 0.16)';
    sctx.beginPath();
    sctx.arc(214, 468, 56, 0, Math.PI * 2);
    sctx.fill();
    sctx.strokeStyle = 'rgba(255, 218, 112, 0.45)';
    sctx.lineWidth = 2;
    sctx.stroke();

    sctx.fillStyle = 'rgba(255, 244, 200, 0.78)';
    sctx.font = 'bold 13px Oswald, sans-serif';
    sctx.textAlign = 'center';
    sctx.fillText('SILVER COMET', 214, 464);
    sctx.font = 'bold 9.5px Oswald, sans-serif';
    sctx.fillStyle = 'rgba(255, 206, 86, 0.85)';
    sctx.fillText('1974 • 5 BALLS', 214, 479);
    sctx.restore();

    // Painted Drop Target Arrow & Saucer Arrow
    sctx.save();
    sctx.fillStyle = 'rgba(255, 214, 92, 0.45)';
    sctx.font = 'bold 9px Oswald, sans-serif';
    sctx.textAlign = 'center';
    sctx.fillText('5,000 + EB', 102, 348);
    sctx.fillText('SAUCER 1K', 332, 372);
    sctx.restore();
  }

  function drawArcadeArtwork(g) {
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

    const bodyGrad = sctx.createLinearGradient(0, 185, 0, 690);
    bodyGrad.addColorStop(0, '#c7521e');
    bodyGrad.addColorStop(0.08, '#176652');
    bodyGrad.addColorStop(0.56, '#125444');
    bodyGrad.addColorStop(0.65, '#e8a838');
    bodyGrad.addColorStop(1, '#f2d479');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 185, g.PF_W, 520);

    sctx.save();
    sctx.fillStyle = '#9e1c1c';
    sctx.beginPath();
    sctx.moveTo(20, 384);
    sctx.quadraticCurveTo(214, 412, 408, 384);
    sctx.lineTo(408, 404);
    sctx.quadraticCurveTo(214, 432, 20, 404);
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

    const bodyGrad = sctx.createLinearGradient(0, 188, 0, 680);
    bodyGrad.addColorStop(0, '#c2364d');
    bodyGrad.addColorStop(0.10, '#2a468c');
    bodyGrad.addColorStop(0.48, '#213a75');
    bodyGrad.addColorStop(0.55, '#f29f4b');
    bodyGrad.addColorStop(1, '#f4cf6e');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 188, g.PF_W, 500);
  }

  function drawCarnivalArtwork(g) {
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 195);
    skyGrad.addColorStop(0, '#1e7794');
    skyGrad.addColorStop(0.55, '#68b7b8');
    skyGrad.addColorStop(1, '#f3df9e');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 200);

    const bodyGrad = sctx.createLinearGradient(0, 185, 0, 680);
    bodyGrad.addColorStop(0, '#e35b4c');
    bodyGrad.addColorStop(0.11, '#32a898');
    bodyGrad.addColorStop(0.50, '#2ea091');
    bodyGrad.addColorStop(0.56, '#f6d84d');
    bodyGrad.addColorStop(1, '#f0bf35');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 185, g.PF_W, 500);

    sctx.save();
    sctx.fillStyle = '#1b3f82';
    sctx.beginPath();
    sctx.moveTo(20, 424);
    sctx.quadraticCurveTo(214, 456, 408, 424);
    sctx.lineTo(408, 446);
    sctx.quadraticCurveTo(214, 478, 20, 446);
    sctx.closePath();
    sctx.fill();
    sctx.restore();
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
    } else if (table.artStyle === 'pinball70s') {
      drawPinball70sArtwork(g);
    } else if (table.artStyle === 'arcade') {
      drawArcadeArtwork(g);
    } else if (table.artStyle === 'starlight') {
      drawStarlightArtwork(g);
    } else {
      drawCarnivalArtwork(g);
    }
    sctx.restore();

    // Outer wood & brass cabinet rails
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

    // Chrome wire guides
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

    // Holes (1-25 Bingo Holes, BALL RETURN, or OUTHOLE)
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

    // Deflection Posts (skip upper-left stopper since it is drawn dynamically with tension screw)
    for (const p of physics.posts) {
      if (p.x < 50 && p.y < 200) continue;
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

    ctx.fillStyle = 'rgba(0, 0, 0, 0.32)';
    ctx.beginPath();
    ctx.arc(2, 3, r0, Math.PI * 0.5, Math.PI * 1.5);
    ctx.lineTo(len + 2, -r1 + 3);
    ctx.arc(len + 2, 3, r1, -Math.PI * 0.5, Math.PI * 0.5);
    ctx.closePath();
    ctx.fill();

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

    ctx.fillStyle = '#faf0d2';
    ctx.beginPath();
    ctx.arc(0, 0, r0 - 2.3, Math.PI * 0.5, Math.PI * 1.5);
    ctx.lineTo(len - 1, -(r1 - 1.8));
    ctx.arc(len - 1, 0, Math.max(1.8, r1 - 1.8), -Math.PI * 0.5, Math.PI * 0.5);
    ctx.closePath();
    ctx.fill();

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

    // Cylindrical Upper-Left Rubber Stopper at (43, 148)
    ctx.save();
    const stopperX = 43;
    const stopperY = 148;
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

    // 1970s EM Pinball Elements: Top A-B-C Rollover Lanes
    for (const rl of physics.rolloverLanes) {
      const lit = !state.tilted && state.abcLit && state.abcLit[rl.id];
      ctx.save();
      ctx.fillStyle = lit ? '#ffe66d' : 'rgba(20, 12, 48, 0.78)';
      ctx.beginPath();
      ctx.arc(rl.x, rl.y, rl.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = lit ? '#ffffff' : '#c99c45';
      ctx.stroke();
      ctx.fillStyle = lit ? '#2b1002' : '#f2cf78';
      ctx.font = 'bold 13px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(rl.label, rl.x, rl.y + 0.5);
      ctx.restore();
    }

    // 1970s EM Pinball Elements: 3 Pop Bumpers
    for (const pb of physics.popBumpers) {
      const r = pb.r + pb.flash * 3.0;
      ctx.save();
      if (pb.flash > 0.05) {
        ctx.fillStyle = 'rgba(255, 240, 150, 0.45)';
        ctx.beginPath();
        ctx.arc(pb.x, pb.y, r + 9, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.fillStyle = 'rgba(0, 0, 0, 0.35)';
      ctx.beginPath();
      ctx.arc(pb.x + 2, pb.y + 3, r, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#f8f0d8';
      ctx.beginPath();
      ctx.arc(pb.x, pb.y, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#3b1e0a';
      ctx.lineWidth = 1.8;
      ctx.stroke();

      ctx.fillStyle = pb.flash > 0.2 ? '#ffffff' : pb.color;
      ctx.beginPath();
      ctx.arc(pb.x, pb.y, r * 0.76, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = pb.cap;
      ctx.beginPath();
      ctx.arc(pb.x, pb.y, r * 0.42, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#241105';
      ctx.font = 'bold 9px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('100', pb.x, pb.y + 0.5);
      ctx.restore();
    }

    // 1970s EM Pinball Elements: 5-Bank Drop Targets
    for (const dtItem of physics.dropTargets) {
      ctx.save();
      if (dtItem.down) {
        ctx.fillStyle = 'rgba(10, 8, 20, 0.75)';
        ctx.strokeStyle = '#6b5e8f';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.roundRect(dtItem.x - 5, dtItem.y - 10, 10, 20, 3);
        ctx.fill();
        ctx.stroke();
      } else {
        ctx.fillStyle = dtItem.flash > 0.1 ? '#ffffff' : '#ffdf5c';
        ctx.strokeStyle = '#8f1d14';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(dtItem.x - 7, dtItem.y - 11, 14, 22, 4);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#8f1d14';
        ctx.font = 'bold 10px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(dtItem.id + 1), dtItem.x, dtItem.y + 0.5);
      }
      ctx.restore();
    }

    // 1970s EM Pinball Elements: Kickout Saucer
    const saucer = physics.getSaucer ? physics.getSaucer() : null;
    if (saucer) {
      ctx.save();
      if (saucer.flash > 0.05 || saucer.holdTimer > 0) {
        ctx.fillStyle = 'rgba(255, 224, 102, 0.48)';
        ctx.beginPath();
        ctx.arc(saucer.x, saucer.y, saucer.r + 8, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.fillStyle = '#e5bd62';
      ctx.beginPath();
      ctx.arc(saucer.x, saucer.y, saucer.r + 3.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.fillStyle = '#120b1f';
      ctx.beginPath();
      ctx.arc(saucer.x, saucer.y, saucer.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#ffdf78';
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.restore();
    }

    // 1970s EM Pinball Elements: Left & Right Triangular Slingshots
    for (const sl of physics.slingshots) {
      ctx.save();
      ctx.fillStyle = sl.flash > 0.1 ? '#fff2a6' : '#c92a22';
      ctx.strokeStyle = '#f8f0d8';
      ctx.lineWidth = 4;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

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
      ctx.font = 'bold 9.2px Oswald, sans-serif';
      ctx.fillText(card.title, card.x + card.w / 2, card.y + 14);

      ctx.fillStyle = '#332417';
      ctx.font = '600 7.4px Inter, sans-serif';
      card.lines.forEach((line, idx) => {
        ctx.fillText(line, card.x + card.w / 2, card.y + 26 + idx * 9.8);
      });

      ctx.fillStyle = card.accent;
      ctx.font = 'bold 7.2px Oswald, sans-serif';
      ctx.fillText(card.cta, card.x + card.w / 2, card.y + card.h - 5);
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

    // Star Rollover Targets (Bingo tables)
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

    // Mechanical Flippers
    for (const fl of physics.flippers) drawFlipper(fl);

    // Settled Balls (Bingo tables)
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
        table.mode === 'pinball'
          ? 'GLASS OFF — CLICK ANYWHERE ON PLAYFIELD TO DROP A LIVE TEST BALL'
          : (state.heldBall
              ? 'HOLDING BALL — CLICK EMPTY HOLE TO DROP (OR PLAYFIELD FOR LIVE ROLL)'
              : 'GLASS OFF — CLICK PLAYFIELD FOR LIVE ROLL OR CLICK ANY HOLE'),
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
# 9. UPDATED BACKGLASS UI (Swaps Bingo Card <-> 1970s 5-Reel EM Score Glass)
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

    // Initialize 5-digit mechanical Pinball score reels (0-9)
    for (let r = 0; r < 5; r++) {
      const strip = document.getElementById(`scoreReel${r}`);
      if (!strip) continue;
      strip.innerHTML = '';
      for (let d = 0; d <= 9; d++) {
        const div = document.createElement('div');
        div.className = 'score-reel-digit';
        div.textContent = d;
        strip.appendChild(div);
      }
    }
    renderScoreReels(0);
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

  function renderScoreReels(val) {
    const clamped = Math.max(0, Math.min(99999, Math.floor(val)));
    const str = String(clamped).padStart(5, '0');
    for (let r = 0; r < 5; r++) {
      const digit = parseInt(str[r], 10);
      const strip = document.getElementById(`scoreReel${r}`);
      if (strip) strip.style.transform = `translateY(${-digit * 46}px)`;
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
    const isPinball = table.mode === 'pinball';
    document.title = `${table.manufacturer} — ${table.name} ${isPinball ? 'Pinball' : 'Bingo Pinball'}`;
    const titleEl = document.getElementById('marqueeTitle');
    const mfgEl = document.getElementById('marqueeMfg');
    if (titleEl) titleEl.textContent = table.name;
    if (mfgEl) mfgEl.textContent = table.manufacturer;

    const root = document.documentElement.style;
    if (table.theme?.glassBg) root.setProperty('--glass-bg', table.theme.glassBg);
    if (table.theme?.marqueeBg) root.setProperty('--marquee-bg', table.theme.marqueeBg);

    const panel = document.getElementById('backglassPanel');
    if (panel) {
      panel.style.backgroundImage = table.assets?.backglassImage ? `url('${table.assets.backglassImage}')` : '';
    }

    // Swap Bingo Card <-> 1970s EM Pinball Score Glass
    const bingoFrameBox = document.getElementById('bingoFrameBox');
    const bingoFeatureRow = document.getElementById('bingoFeatureRow');
    const bingoExtraStrip = document.getElementById('bingoExtraStrip');
    const pinballView = document.getElementById('pinballBackglassView');
    if (bingoFrameBox) bingoFrameBox.classList.toggle('hidden', isPinball);
    if (bingoFeatureRow) bingoFeatureRow.classList.toggle('hidden', isPinball);
    if (bingoExtraStrip) bingoExtraStrip.classList.toggle('hidden', isPinball);
    if (pinballView) {
      pinballView.classList.toggle('hidden', !isPinball);
      pinballView.classList.toggle('flex', isPinball);
    }

    const isSq = Boolean(table.features?.magicSquares);
    const hasFlippers = Boolean(table.features?.flippers);
    const linesHdr = document.getElementById('magicLinesHeader');
    const sqHdr = document.getElementById('magicSquaresHeader');
    const linesTray = document.getElementById('magicKnobsTray');
    const sqTray = document.getElementById('magicSquaresTray');
    const flipperBar = document.getElementById('flipperBar');

    if (linesHdr) linesHdr.classList.toggle('hidden', isSq || isPinball);
    if (sqHdr) sqHdr.classList.toggle('hidden', !isSq || isPinball);
    if (linesTray) {
      linesTray.classList.toggle('hidden', isSq || isPinball);
      linesTray.classList.toggle('flex', !isSq && !isPinball);
    }
    if (sqTray) {
      sqTray.classList.toggle('hidden', !isSq || isPinball);
      sqTray.classList.toggle('flex', isSq && !isPinball);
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

  function updatePinballUI() {
    renderScoreReels(state.tilted ? 0 : state.pinballScore);
    const hsEl = document.getElementById('pinballHighScore');
    if (hsEl) hsEl.textContent = String(state.highScore).padStart(5, '0');

    const bonusTxt = document.getElementById('pinballBonusText');
    if (bonusTxt) bonusTxt.textContent = `${(state.pinballBonus * 1000).toLocaleString()} × ${state.bonusMultiplier}X`;

    const lampSA = document.getElementById('lampShootAgain');
    if (lampSA) lampSA.classList.toggle('lamp-amber-lit', !state.tilted && state.shootAgain);
    const lampBR = document.getElementById('lampBonusReady');
    if (lampBR) lampBR.classList.toggle('lamp-green-lit', !state.tilted && state.countingBonus);

    ['A', 'B', 'C'].forEach(k => {
      const el = document.getElementById(`lampLane${k}`);
      if (el) el.classList.toggle('lamp-amber-lit', !state.tilted && state.abcLit[k]);
    });
    for (let i = 0; i < 5; i++) {
      const el = document.getElementById(`lampDrop${i}`);
      if (el) el.classList.toggle('lamp-red-lit', !state.tilted && state.dropTargetsDown[i]);
    }
    const m2 = document.getElementById('lampMult2x');
    const m3 = document.getElementById('lampMult3x');
    const m5 = document.getElementById('lampMult5x');
    if (m2) m2.classList.toggle('lamp-amber-lit', !state.tilted && state.bonusMultiplier >= 2);
    if (m3) m3.classList.toggle('lamp-amber-lit', !state.tilted && state.bonusMultiplier >= 3);
    if (m5) m5.classList.toggle('lamp-red-lit', !state.tilted && state.bonusMultiplier >= 5);

    for (let s = 1; s <= 10; s++) {
      const pill = document.getElementById(`bonusStep${s}`);
      if (pill) pill.classList.toggle('lit', !state.tilted && state.pinballBonus >= s);
    }

    document.getElementById('gamesPlayedDisplay').textContent = String(state.gamesPlayed).padStart(3, '0');
    document.getElementById('ballsLeftDisplay').textContent = String(state.ballsRemaining).padStart(2, '0');
    document.getElementById('winDisplay').textContent = String(Math.floor(state.pinballScore / 100)).padStart(3, '0');
    document.getElementById('lampDanger').classList.toggle('lamp-amber-lit', state.tiltMeter >= 55 && !state.tilted);
    document.getElementById('lampTilt').classList.toggle('lamp-red-lit', state.tilted);
    document.getElementById('tiltBar').style.width = `${state.tiltMeter}%`;

    const btnBet = document.getElementById('btnBet');
    btnBet.textContent = 'NEW GAME (1 CR)';
    btnBet.disabled = state.countingBonus;

    document.getElementById('btnExtraBall').disabled = true;
    document.getElementById('btnCollect').disabled = true;
    document.getElementById('btnLaunch').disabled = !(physics.ball.active && physics.ball.inLane);
  }

  function updateUI() {
    const table = getTable();
    const btnTest = document.getElementById('btnTestMode');
    if (btnTest) {
      btnTest.textContent = state.testMode ? '🔧 GLASS OFF' : '🔧 TEST';
      btnTest.className = state.testMode
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-emerald-300 to-emerald-500 text-stone-950 font-oswald font-bold text-[11px] border border-emerald-100 shadow ring-2 ring-emerald-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }

    if (table.mode === 'pinball') {
      updatePinballUI();
      return;
    }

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
    audio.ensureContext();
    flushPendingBetFlash();

    if (table.mode === 'pinball') {
      onStartNewGame(true);
      return;
    }

    const isSq = Boolean(table.features?.magicSquares);
    const featureLabel = isSq ? 'MAGIC SQUARES' : 'MAGIC LINES';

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
    if (table.mode === 'pinball') return;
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
# 10. UPDATED MAIN.JS (Wires 1970s Pinball Scoring, Bonus Countdown & High Score)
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
let bonusTimer = null;

function addPinballScore(pts) {
  if (state.tilted) return;
  state.pinballScore = Math.min(99999, state.pinballScore + pts);
  if (state.pinballScore > state.highScore) {
    state.highScore = state.pinballScore;
    try {
      localStorage.setItem('silverCometHighScore', String(state.highScore));
    } catch (_) {}
  }
}

function advancePinballBonus(steps = 1) {
  state.pinballBonus = Math.min(10, state.pinballBonus + steps);
}

function handlePinballEvent(ev) {
  if (state.tilted || activeTable.mode !== 'pinball') return;

  if (ev.type === 'bumper') {
    addPinballScore(ev.points);
    backglass.setStatus(`POP BUMPER! +${ev.points} PTS — SCORE: ${state.pinballScore.toLocaleString()}`);
  } else if (ev.type === 'slingshot') {
    addPinballScore(ev.points);
  } else if (ev.type === 'rollover') {
    addPinballScore(ev.points);
    state.abcLit[ev.id] = true;
    advancePinballBonus(1);
    if (state.abcLit.A && state.abcLit.B && state.abcLit.C) {
      addPinballScore(2000);
      const nextMult = state.bonusMultiplier === 1 ? 2 : (state.bonusMultiplier === 2 ? 3 : 5);
      state.bonusMultiplier = nextMult;
      state.abcLit = { A: false, B: false, C: false };
      audio.playWinChime();
      backglass.setStatus(`A-B-C COMPLETE! +2,000 PTS & BONUS MULTIPLIER NOW ${nextMult}X!`);
    } else {
      backglass.setStatus(`LANE ${ev.id} LIT! +500 PTS & +1,000 BONUS!`);
    }
  } else if (ev.type === 'dropTarget') {
    addPinballScore(ev.points);
    state.dropTargetsDown[ev.id] = true;
    if (state.dropTargetsDown.every(Boolean)) {
      addPinballScore(5000);
      advancePinballBonus(2);
      state.shootAgain = true;
      audio.playWinChime();
      backglass.setStatus('5-BANK CLEARED! +5,000 PTS, +2K BONUS & SAME PLAYER SHOOTS AGAIN!');
      setTimeout(() => {
        if (activeTable.mode === 'pinball') {
          physics.resetDropTargets();
          backglass.updateUI();
        }
      }, 950);
    } else {
      backglass.setStatus(`DROP TARGET #${ev.id + 1} DOWN! +500 PTS`);
    }
  } else if (ev.type === 'saucer') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    backglass.setStatus(`SAUCER HIT! +1,000 PTS & BONUS NOW ${state.pinballBonus * 1000}!`);
  }

  backglass.updateUI();
}

function finishPinballDrain() {
  if (bonusTimer) {
    clearInterval(bonusTimer);
    bonusTimer = null;
  }

  const serveNextOrEnd = () => {
    state.countingBonus = false;
    state.pinballBonus = 1;
    state.bonusMultiplier = 1;

    if (state.shootAgain && !state.tilted) {
      state.shootAgain = false;
      state.ballsRemaining += 1;
      backglass.setStatus('SAME PLAYER SHOOTS AGAIN! FREE BALL SERVED!');
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 450);
      return;
    }

    if (state.ballsRemaining > 0 && !state.tilted) {
      backglass.setStatus(`BALL ${6 - state.ballsRemaining} UP — PULL & LAUNCH!`);
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 450);
    } else {
      state.phase = 'EXTRA_OR_COLLECT';
      backglass.setStatus(
        state.tilted
          ? 'GAME OVER (TILT). PRESS NEW GAME (1 CR) TO PLAY AGAIN.'
          : `GAME OVER! FINAL SCORE: ${state.pinballScore.toLocaleString()} — PRESS NEW GAME (1 CR)!`
      );
      backglass.updateUI();
    }
  };

  if (state.tilted || state.pinballBonus <= 0) {
    serveNextOrEnd();
    return;
  }

  // End-of-Ball mechanical bonus countdown with chimes
  state.countingBonus = true;
  let ticksLeft = state.pinballBonus * state.bonusMultiplier;
  let stepIdx = 0;
  backglass.setStatus(`BONUS COUNTDOWN: ${(ticksLeft * 1000).toLocaleString()} PTS!`);
  backglass.updateUI();

  bonusTimer = setInterval(() => {
    if (ticksLeft <= 0) {
      clearInterval(bonusTimer);
      bonusTimer = null;
      serveNextOrEnd();
      return;
    }
    ticksLeft--;
    addPinballScore(1000);
    if (audio.playBonusTick) audio.playBonusTick(stepIdx++);
    backglass.updateUI();
  }, 150);
}

const physics = createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch: () => backglass.flushPendingBetFlash(),
  onUiUpdate: () => backglass.updateUI(),
  onStatus: (msg) => backglass.setStatus(msg),
  onPinballEvent: handlePinballEvent,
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
    if (activeTable.mode === 'pinball') {
      audio.playRelayClick(0.75);
      finishPinballDrain();
      return;
    }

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

    if (hole.isOuthole) {
      audio.playRelayClick(0.7);
      if (state.ballsRemaining > 0 && !state.tilted) {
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

    audio.playHoleDrop();
    if (!state.tilted) {
      state.litNumbers.add(hole.num);
      state.lastLitNumber = hole.num;
      evaluateWins(state, activeTable);
    }

    if (state.ballsRemaining > 0 && !state.tilted) {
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
  if (bonusTimer) {
    clearInterval(bonusTimer);
    bonusTimer = null;
  }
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
  state.ballsRemaining = activeTable.features?.ballsPerGame || 5;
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
  state.phase = activeTable.mode === 'pinball' ? 'PLAYING' : 'BETTING';
  state.tilted = false;
  state.tiltMeter = 0;

  // Reset Pinball state
  state.pinballScore = 0;
  state.pinballBonus = 1;
  state.bonusMultiplier = 1;
  state.abcLit = { A: false, B: false, C: false };
  state.dropTargetsDown = [false, false, false, false, false];
  state.shootAgain = false;
  state.countingBonus = false;

  if (physics.settledBalls.length > 0) {
    physics.triggerBallRelease();
  }
  physics.resetBalls();

  if (activeTable.mode !== 'pinball') {
    generateBingoCard(state, activeTable);
  }
  physics.spawnBallInLane();
  audio.playRelayClick(0.95);

  if (activeTable.mode === 'pinball') {
    backglass.setStatus('SILVER COMET (1974) — 5 BALLS! SHOOT A-B-C LANES, POP BUMPERS & DROP TARGETS!');
  } else {
    const feat = activeTable.features?.flippers
      ? 'FLIPPER BINGO (Z & / OR FLIP BUTTONS)'
      : (activeTable.features?.magicSquares ? 'MAGIC SQUARES' : 'MAGIC LINES');
    backglass.setStatus(`NEW GAME! ${feat} — BET / ADVANCE (1 CR) OR SHOOT!`);
  }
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
    backglass.setStatus(
      activeTable.mode === 'pinball'
        ? 'GLASS OFF (TEST MODE): CLICK ANYWHERE ON PLAYFIELD TO DROP A LIVE STEEL BALL!'
        : 'GLASS OFF (TEST MODE): CLICK PLAYFIELD FOR LIVE ROLL OR CLICK ANY HOLE!'
    );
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

function handleTestPlayfieldDrop(pt) {
  state.heldBall = false;
  physics.dropLiveTestBallAt(pt.x, pt.y);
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
  onTestPlayfieldDrop: handleTestPlayfieldDrop,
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

    print("Applying v2.0.0 — Adding SILVER COMET (1974) Classic EM Pinball...")
    write_file("tables/silver-comet-1974/config.js", TABLE_SILVER_COMET)
    patch_registry_js()
    patch_cabinet_css()
    patch_index_html()
    write_file("js/engine/audio.js", AUDIO_JS)
    write_file("js/engine/bingoRules.js", BINGO_RULES_JS)
    write_file("js/engine/physics.js", PHYSICS_JS)
    write_file("js/engine/renderer.js", RENDERER_JS)
    write_file("js/ui/backglass.js", BACKGLASS_JS)
    write_file("js/main.js", MAIN_JS)

    print("\n✅ Updated to v2.0.0! Now run:")
    print('  ./Deploy.sh push "v2.0.0: Add Silver Comet 1974 Classic EM Pinball"')


if __name__ == "__main__":
    main()