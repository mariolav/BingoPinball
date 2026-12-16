#!/usr/bin/env python3
"""
v2.1.0 Patcher for BingoPinball (Modular www/ version).

Upgrades SILVER COMET (1974/1977) into a deluxe Bally Mata Hari-inspired Pinball machine:
  - 6-digit mechanical rolling score reels (up to 999,999) + BALL X / 5 indicator
  - Symmetrical Left & Right angled 4-Bank Drop Targets (8 targets total)
  - 3 Ornate Starburst Pop Bumpers, Left Orbit Whirring Spinner, Kickout Saucer
  - Authentic Left & Right Inlanes + Outlanes + Glowing Triangular Slingshots
  - Glowing Playfield Bonus Ladder Inserts (1K-10K), 2X/3X/5X & SHOOT AGAIN diamond
  - Impact spark particles, floating score popups, spinner whirr & replay knocker!

Usage:
  python3 patch_v200.py
"""
# ... existing code ...
# =============================================================================
# 1. NEW TABLE CONFIG: SILVER COMET (1977 DELUXE) — MATA HARI INSPIRED PINBALL
# =============================================================================
TABLE_SILVER_COMET = r"""
export default {
  id: 'silver-comet-1974',
  name: 'SILVER COMET',
  manufacturer: 'BALLY 1977 STYLE',
  mode: 'pinball',
  artStyle: 'pinball70s',
  description: 'Deluxe 1977 Bally-style Pinball (6-Digit Score)! Dual Angled 4-Bank Drop Targets, 3 Pop Bumpers, Left Orbit Spinner, Inlanes/Outlanes, Playfield Bonus Ladder & Saucer.',

  theme: {
    glassBg: 'linear-gradient(180deg, #3b0912 0%, #6e121f 40%, #2a0a16 78%, #12040a 100%)',
    marqueeBg: 'linear-gradient(180deg, #d9381e 0%, #991810 55%, #590a06 100%)'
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

    holeRows: [],

    // Center OUTHOLE below the flippers
    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [],

    // Top A-B-C Rollover Lanes
    rolloverLanes: [
      { id: 'A', label: 'A', x: 162, y: 118, r: 13 },
      { id: 'B', label: 'B', x: 214, y: 112, r: 13 },
      { id: 'C', label: 'C', x: 266, y: 118, r: 13 }
    ],

    // Left Orbit Whirring Spinner (classic 1977 right-flipper rip!)
    spinner: {
      x: 56,
      y: 222,
      w: 28,
      points: 100
    },

    // Left & Right Outlane Rollover Triggers
    outlanes: [
      { id: 'L_OUT', x: 40, y: 540, r: 12, points: 1000 },
      { id: 'R_OUT', x: 388, y: 540, r: 12, points: 1000 }
    ],

    // 3 Ornate Pop Bumpers in tight Mata Hari upper triangle
    popBumpers: [
      { id: 'pb1', x: 152, y: 212, r: 21, color: '#e62e24', cap: '#fff5c2', points: 100 },
      { id: 'pb2', x: 276, y: 212, r: 21, color: '#e62e24', cap: '#fff5c2', points: 100 },
      { id: 'pb3', x: 214, y: 274, r: 21, color: '#f09c16', cap: '#fff8d4', points: 100 }
    ],

    // Symmetrical Angled 4-Bank Drop Targets (Left: 0-3, Right: 4-7) like Mata Hari!
    dropTargets: [
      // Left 4-Bank (angled inward)
      { id: 0, bank: 'left',  x: 102, y: 268, r: 9.8, points: 500 },
      { id: 1, bank: 'left',  x: 112, y: 298, r: 9.8, points: 500 },
      { id: 2, bank: 'left',  x: 122, y: 328, r: 9.8, points: 500 },
      { id: 3, bank: 'left',  x: 132, y: 358, r: 9.8, points: 500 },
      // Right 4-Bank (mirrored)
      { id: 4, bank: 'right', x: 326, y: 268, r: 9.8, points: 500 },
      { id: 5, bank: 'right', x: 316, y: 298, r: 9.8, points: 500 },
      { id: 6, bank: 'right', x: 306, y: 328, r: 9.8, points: 500 },
      { id: 7, bank: 'right', x: 296, y: 358, r: 9.8, points: 500 }
    ],

    // Mid-Right Kickout Saucer below right drop bank
    saucer: {
      x: 344,
      y: 416,
      r: 15.0,
      points: 1000,
      ejectVx: -5.4,
      ejectVy: 2.6
    },

    // Left & Right Glowing Triangular Slingshot Kickers above the flippers
    slingshots: [
      {
        side: 'left',
        ax: 82, ay: 472,
        bx: 122, by: 548,
        cx: 82, cy: 536,
        kickX: 5.0, kickY: -3.4,
        points: 10
      },
      {
        side: 'right',
        ax: 346, ay: 472,
        bx: 306, by: 548,
        cx: 346, cy: 536,
        kickX: -5.0, kickY: -3.4,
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
      // Top A-B-C Lane dividers
      { x: 136, y: 94, r: 5.2, color: 'yellow' },
      { x: 188, y: 88, r: 5.2, color: 'yellow' },
      { x: 240, y: 88, r: 5.2, color: 'yellow' },
      { x: 292, y: 94, r: 5.2, color: 'yellow' },
      { x: 136, y: 146, r: 5.2, color: 'yellow' },
      { x: 188, y: 142, r: 5.2, color: 'yellow' },
      { x: 240, y: 142, r: 5.2, color: 'yellow' },
      { x: 292, y: 146, r: 5.2, color: 'yellow' },
      // Side orbit & mid-playfield rebound posts
      { x: 350, y: 178, r: 7.5, color: 'red' },
      { x: 70, y: 398, r: 7.5, color: 'red' },
      { x: 56, y: 468, r: 5.6, color: 'yellow' },
      { x: 372, y: 468, r: 5.6, color: 'yellow' }
    ],

    // Outer walls, A-B-C dividers, inlane/outlane dividers, slingshot backs, and outhole funnel
    wallSegments: [
      // Outer left & right rails + wide-mouth outhole funnel
      { x1: 24, y1: 205, x2: 24, y2: 566 },
      { x1: 24, y1: 566, x2: 122, y2: 634 },
      { x1: 122, y1: 634, x2: 202, y2: 688 },
      { x1: 404, y1: 205, x2: 404, y2: 566 },
      { x1: 404, y1: 566, x2: 306, y2: 634 },
      { x1: 306, y1: 634, x2: 226, y2: 688 },
      // Left & Right Inlane / Outlane chrome dividers feeding directly onto flippers
      { x1: 56, y1: 468, x2: 56, y2: 556 },
      { x1: 56, y1: 556, x2: 122, y2: 616 },
      { x1: 372, y1: 468, x2: 372, y2: 556 },
      { x1: 372, y1: 556, x2: 306, y2: 616 },
      // Top A-B-C lane divider walls
      { x1: 136, y1: 94, x2: 136, y2: 146 },
      { x1: 188, y1: 88, x2: 188, y2: 142 },
      { x1: 240, y1: 88, x2: 240, y2: 142 },
      { x1: 292, y1: 94, x2: 292, y2: 146 },
      // Slingshot passive back/bottom edges
      { x1: 82, y1: 472, x2: 82, y2: 536 },
      { x1: 82, y1: 536, x2: 122, y2: 548 },
      { x1: 346, y1: 472, x2: 346, y2: 536 },
      { x1: 346, y1: 536, x2: 306, y2: 548 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 676, w: 122, h: 74,
        title: 'SILVER COMET • 1977',
        lines: ['CLEAR L OR R 4-BANK', 'FOR 5,000 + EXTRA BALL!', 'RIP LEFT SPINNER &', 'LIGHT A-B-C FOR 5X!'],
        cta: '5 BALLS • 999,999 MAX', accent: '#9e1924'
      },
      {
        id: 'stars', x: 286, y: 676, w: 122, h: 74,
        title: 'LIGHTS & BONUS',
        lines: ['POP BUMPERS: 100 PTS', 'SAUCER: 1,000 + BONUS', 'OUTLANES: 1,000 PTS', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#b83214'
      }
    ]
  }
};
"""
# ... existing code ...
.score-reel-wheel {
  width: 30px;
  height: 44px;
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
  height: 44px;
  line-height: 44px;
  text-align: center;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  font-size: 30px;
  color: #111111;
}
# ... existing code ...
def patch_cabinet_css() -> None:
    css = read_text("css/cabinet.css")
    if ".score-reel-bezel" not in css:
        css = css.rstrip() + "\n\n" + PINBALL_CSS_ADDON.lstrip("\n")
        write_file("css/cabinet.css", css)
    else:
        css = re.sub(
            r"/\* === 1970s Electromechanical Pinball Score Glass[\s\S]*$",
            PINBALL_CSS_ADDON.lstrip("\n"),
            css,
        )
        write_file("css/cabinet.css", css)


# =============================================================================
# 4. PATCH INDEX.HTML (v2.1.0 badge + 6-Digit 1977 EM Score Glass View)
# =============================================================================
PINBALL_BACKGLASS_HTML = r"""
        <!-- 1977 BALLY-STYLE 6-DIGIT PINBALL SCORE GLASS VIEW -->
        <div id="pinballBackglassView" class="hidden w-full flex-col items-center gap-2.5 mt-1">
          <!-- 6-Digit Mechanical Rolling Score Reels -->
          <div class="w-full rounded-xl bg-black/50 border-2 border-amber-400/85 p-3 flex flex-col items-center shadow-inner">
            <div class="flex items-center justify-between w-full px-1 mb-1.5">
              <span class="font-oswald text-xs tracking-widest text-amber-300 font-bold">
                1UP • BALL <span id="pinballBallNum" class="text-white">1</span> OF 5
              </span>
              <span class="font-mono-retro text-xs text-rose-200">HIGH: <strong id="pinballHighScore" class="text-amber-300">000000</strong></span>
            </div>
            <div class="score-reel-bezel">
              <div class="score-reel-window" id="scoreReels">
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel0"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel1"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel2"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel3"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel4"></div></div>
                <div class="score-reel-wheel"><div class="score-reel-strip" id="scoreReel5"></div></div>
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

          <!-- Top Lanes (A-B-C) & Dual 4-Bank Drop Targets Status -->
          <div class="w-full grid grid-cols-12 gap-2">
            <div class="col-span-4 rounded-lg bg-rose-950/80 border border-amber-400/70 p-2 flex flex-col gap-1.5">
              <div class="text-center font-oswald text-[10px] tracking-widest text-amber-200">A-B-C (ADV X)</div>
              <div class="grid grid-cols-3 gap-1">
                <div id="lampLaneA" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">A</div>
                <div id="lampLaneB" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">B</div>
                <div id="lampLaneC" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-xs">C</div>
              </div>
            </div>

            <div class="col-span-8 rounded-lg bg-rose-950/80 border border-amber-400/70 p-2 flex flex-col gap-1.5">
              <div class="text-center font-oswald text-[10px] tracking-widest text-amber-200">L &amp; R 4-BANK DROP TARGETS (5,000 + EB)</div>
              <div class="grid grid-cols-8 gap-1">
                <div id="lampDrop0" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">1</div>
                <div id="lampDrop1" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">2</div>
                <div id="lampDrop2" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">3</div>
                <div id="lampDrop3" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">4</div>
                <div id="lampDrop4" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">5</div>
                <div id="lampDrop5" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">6</div>
                <div id="lampDrop6" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">7</div>
                <div id="lampDrop7" class="lamp-box rounded py-1.5 text-center font-oswald font-bold text-[11px]">8</div>
              </div>
            </div>
          </div>

          <!-- End-of-Ball Bonus Ladder & Multipliers -->
          <div class="w-full rounded-lg bg-rose-950/80 border border-amber-400/75 p-2 flex flex-col gap-1.5">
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
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v2.1.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=2.1.0", html)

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

    if 'id="pinballBackglassView"' in html:
        html = re.sub(
            r"<!-- 1970s EM PINBALL SCORE GLASS VIEW[\s\S]*?<div id=\"bonusStep10\"[\s\S]*?</div>\s*</div>\s*</div>\s*</div>",
            PINBALL_BACKGLASS_HTML.strip(),
            html,
            count=1,
        )
        html = re.sub(
            r"<!-- 1977 BALLY-STYLE 6-DIGIT PINBALL SCORE GLASS VIEW -->[\s\S]*?<div id=\"bonusStep10\"[\s\S]*?</div>\s*</div>\s*</div>\s*</div>",
            PINBALL_BACKGLASS_HTML.strip(),
            html,
            count=1,
        )
    else:
        marker = '<div id="lampExtra3" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">3RD EXTRA BALL</div>\n        </div>'
        if marker in html:
            html = html.replace(marker, marker + "\n" + PINBALL_BACKGLASS_HTML, 1)
        else:
            print("  [WARN] Could not locate Extra Balls strip marker in index.html!", file=sys.stderr)
            sys.exit(1)

    write_file("index.html", html)
# ... existing code ...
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

  // Whirring mechanical spinner click
  playSpinnerTick() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'square';
    osc.frequency.setValueAtTime(1450, now);
    osc.frequency.exponentialRampToValueAtTime(620, now + 0.018);
    gain.gain.setValueAtTime(0.045, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.02);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.022);
  }

  // Authentic loud wooden-cabinet Bally replay / extra-ball knocker
  playKnocker() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(140, now);
    osc.frequency.exponentialRampToValueAtTime(42, now + 0.09);
    gain.gain.setValueAtTime(0.24, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.11);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.12);
  }

  playRelayClick(pitch = 1.0) {
# ... existing code ...
    // 1970s Classic Pinball (Non-Bingo) State
    pinballScore: 0,
    highScore: savedHigh,
    pinballBonus: 1,       // 1..10 (x1,000 pts)
    bonusMultiplier: 1,    // 1, 2, 3, or 5
    abcLit: { A: false, B: false, C: false },
    dropTargetsDown: [false, false, false, false, false, false, false, false],
    shootAgain: false,
    countingBonus: false
  };
}
# ... existing code ...
  // 1970s Classic Pinball interactive elements
  const popBumpers = [];
  const slingshots = [];
  const rolloverLanes = [];
  const dropTargets = [];
  const outlanes = [];
  let spinner = null;
  let saucer = null;

  const ball = {
# ... existing code ...
    popBumpers.length = 0;
    slingshots.length = 0;
    rolloverLanes.length = 0;
    dropTargets.length = 0;
    outlanes.length = 0;
    spinner = null;
    saucer = null;
# ... existing code ...
    for (const pb of (g.popBumpers || [])) popBumpers.push({ ...pb, flash: 0 });
    for (const sl of (g.slingshots || [])) slingshots.push({ ...sl, flash: 0, cooldown: 0 });
    for (const rl of (g.rolloverLanes || [])) rolloverLanes.push({ ...rl, flash: 0, cooldown: 0 });
    for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });
    for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0 });
    if (g.spinner) spinner = { ...g.spinner, angle: 0, spinVel: 0, accum: 0, cooldown: 0, flash: 0 };
    if (g.saucer) saucer = { ...g.saucer, holdTimer: 0, cooldown: 0, flash: 0 };
  }
# ... existing code ...
  function resetDropTargets(bank = null) {
    dropTargets.forEach((dt, idx) => {
      if (bank && dt.bank !== bank) return;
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
    if (spinner) {
      spinner.spinVel = 0;
      spinner.accum = 0;
      spinner.cooldown = 0;
      spinner.flash = 0;
    }
    resetDropTargets();
  }
# ... existing code ...
    for (const rl of rolloverLanes) {
      rl.flash = Math.max(0, rl.flash - dt * 3.0);
      rl.cooldown = Math.max(0, rl.cooldown - dt);
    }
    for (const ol of outlanes) {
      ol.flash = Math.max(0, ol.flash - dt * 3.0);
      ol.cooldown = Math.max(0, ol.cooldown - dt);
    }
    for (const dtItem of dropTargets) dtItem.flash = Math.max(0, dtItem.flash - dt * 3.0);

    // Whirring Left Orbit Spinner update
    if (spinner) {
      spinner.flash = Math.max(0, spinner.flash - dt * 3.5);
      spinner.cooldown = Math.max(0, spinner.cooldown - dt);
      if (spinner.spinVel > 0.4) {
        const delta = spinner.spinVel * dt;
        spinner.angle += delta;
        spinner.accum += delta;
        spinner.spinVel *= Math.pow(0.28, dt);
        if (spinner.accum >= Math.PI) {
          spinner.accum -= Math.PI;
          spinner.flash = 1.0;
          if (!state.tilted) {
            if (audio.playSpinnerTick) audio.playSpinnerTick();
            if (onPinballEvent) onPinballEvent({ type: 'spinner', points: spinner.points, x: spinner.x, y: spinner.y });
          }
        }
      } else {
        spinner.spinVel = 0;
      }
    }

    // Saucer hold & kickout timer
# ... existing code ...
              if (!state.tilted && sl.cooldown <= 0) {
                ball.vx += sl.kickX;
                ball.vy += sl.kickY;
                sl.flash = 1.0;
                sl.cooldown = 0.2;
                if (audio.playSlingshot) audio.playSlingshot();
                if (onPinballEvent) onPinballEvent({ type: 'slingshot', points: sl.points, x: px, y: py });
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
              if (onPinballEvent) onPinballEvent({ type: 'bumper', points: pb.points, x: pb.x, y: pb.y });
            }
          }
        }

        // Dual 4-Bank Drop Targets (1977 Mata Hari style)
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
              if (onPinballEvent) onPinballEvent({ type: 'dropTarget', id: dtItem.id, bank: dtItem.bank, points: dtItem.points, x: dtItem.x, y: dtItem.y });
            }
          }
        }

        // Top A-B-C Rollover Lanes
        for (const rl of rolloverLanes) {
          if (!state.tilted && rl.cooldown <= 0) {
            const dist = Math.hypot(ball.x - rl.x, ball.y - rl.y);
            if (dist < rl.r + g.BALL_R * 0.4) {
              rl.flash = 1.0;
              rl.cooldown = 0.9;
              audio.playStarSpot();
              if (onPinballEvent) onPinballEvent({ type: 'rollover', id: rl.id, points: 500, x: rl.x, y: rl.y });
            }
          }
        }

        // Left & Right Outlane Rollovers
        for (const ol of outlanes) {
          if (!state.tilted && ol.cooldown <= 0) {
            const dist = Math.hypot(ball.x - ol.x, ball.y - ol.y);
            if (dist < ol.r + g.BALL_R * 0.35) {
              ol.flash = 1.0;
              ol.cooldown = 1.2;
              audio.playStarSpot();
              if (onPinballEvent) onPinballEvent({ type: 'outlane', id: ol.id, points: ol.points, x: ol.x, y: ol.y });
            }
          }
        }

        // Left Orbit Whirring Spinner trigger
        if (spinner && spinner.cooldown <= 0 && Math.abs(ball.x - spinner.x) < spinner.w * 0.65 && Math.abs(ball.y - spinner.y) < 12) {
          const speed = Math.hypot(ball.vx, ball.vy);
          if (speed > 1.8) {
            spinner.spinVel = Math.min(48, spinner.spinVel + speed * 3.8);
            spinner.cooldown = 0.25;
            spinner.flash = 1.0;
          }
        }

        // Mid-Right Kickout Saucer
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
            if (onPinballEvent) onPinballEvent({ type: 'saucer', points: saucer.points, x: saucer.x, y: saucer.y });
            return;
          }
        }
# ... existing code ...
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
    outlanes,
    getSpinner: () => spinner,
    getSaucer: () => saucer,
    loadTable,
# ... existing code ...
  let table = null;
  let customPlayfieldImg = null;
  let pointerPos = { x: -999, y: -999 };
  let hoveredHoleNum = null;
  const fxPopups = [];
  const fxSparks = [];

  function spawnFx(x, y, text, color = '#ffe56b', sparks = 8) {
    if (text) {
      fxPopups.push({ x, y: y - 6, text, color, life: 1.0 });
    }
    for (let i = 0; i < sparks; i++) {
      const a = Math.random() * Math.PI * 2;
      const spd = 1.2 + Math.random() * 2.8;
      fxSparks.push({ x, y, vx: Math.cos(a) * spd, vy: Math.sin(a) * spd, color, life: 0.7 + Math.random() * 0.4 });
    }
  }

  function drawStarOn(targetCtx, cx, cy, spikes, outerR, innerR) {
# ... existing code ...
  function drawPinball70sArtwork(g) {
    // 1977 Bally Mata Hari-Inspired Crimson, Obsidian & Gold Art-Deco Playfield
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 210);
    skyGrad.addColorStop(0, '#1a060c');
    skyGrad.addColorStop(0.55, '#5e0e1e');
    skyGrad.addColorStop(1, '#b82520');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 215);

    // Rich Crimson & Gold Sunburst behind the 3 Pop Bumpers
    sctx.save();
    sctx.translate(214, 240);
    for (let i = 0; i < 24; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 218, 102, 0.16)' : 'rgba(20, 4, 10, 0.22)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 320, (i * Math.PI) / 12, ((i + 1) * Math.PI) / 12);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Lower Playfield Deck: Deep Obsidian -> Rich Ruby -> Warm Gold Flipper Apron
    const bodyGrad = sctx.createLinearGradient(0, 200, 0, 704);
    bodyGrad.addColorStop(0, '#240812');
    bodyGrad.addColorStop(0.32, '#4a0c1b');
    bodyGrad.addColorStop(0.62, '#8c1622');
    bodyGrad.addColorStop(0.84, '#d98a2b');
    bodyGrad.addColorStop(1, '#f5d984');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 200, g.PF_W, 510);

    // Ornate Gold Art-Deco Medallion Frame around Center Bonus Ladder (Mata Hari style)
    sctx.save();
    sctx.fillStyle = 'rgba(214, 34, 46, 0.55)';
    sctx.strokeStyle = '#f2c96b';
    sctx.lineWidth = 2.6;
    sctx.beginPath();
    sctx.ellipse(214, 470, 96, 118, 0, 0, Math.PI * 2);
    sctx.fill();
    sctx.stroke();

    sctx.strokeStyle = 'rgba(255, 236, 168, 0.5)';
    sctx.lineWidth = 1.4;
    sctx.beginPath();
    sctx.ellipse(214, 470, 86, 108, 0, 0, Math.PI * 2);
    sctx.stroke();
    sctx.restore();

    // Painted Angled Target Bank Backing Plates (Left & Right)
    sctx.save();
    sctx.fillStyle = 'rgba(18, 6, 12, 0.68)';
    sctx.strokeStyle = '#f5cf70';
    sctx.lineWidth = 2;
    sctx.beginPath();
    sctx.moveTo(82, 250);
    sctx.lineTo(118, 250);
    sctx.lineTo(152, 372);
    sctx.lineTo(116, 372);
    sctx.closePath();
    sctx.fill();
    sctx.stroke();

    sctx.beginPath();
    sctx.moveTo(346, 250);
    sctx.lineTo(310, 250);
    sctx.lineTo(276, 372);
    sctx.lineTo(312, 372);
    sctx.closePath();
    sctx.fill();
    sctx.stroke();
    sctx.restore();

    // Left Orbit Spinner Lane Markings & Saucer Label
    sctx.save();
    sctx.fillStyle = 'rgba(255, 224, 122, 0.85)';
    sctx.font = 'bold 9px Oswald, sans-serif';
    sctx.textAlign = 'center';
    sctx.fillText('SPINNER', 56, 200);
    sctx.fillText('SAUCER 1K', 344, 444);
    sctx.fillText('1,000', 40, 520);
    sctx.fillText('1,000', 388, 520);
    sctx.restore();
  }
# ... existing code ...
    // 1970s EM Pinball Elements: Top A-B-C Rollover Lanes
    for (const rl of physics.rolloverLanes) {
      const lit = !state.tilted && state.abcLit && state.abcLit[rl.id];
      ctx.save();
      if (lit || rl.flash > 0.05) {
        ctx.fillStyle = 'rgba(255, 224, 102, 0.42)';
        ctx.beginPath();
        ctx.arc(rl.x, rl.y, rl.r + 7, 0, Math.PI * 2);
        ctx.fill();
      }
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

    // 1977 Playfield Illuminated Bonus Ladder, Multipliers & Flashing Arrows
    if (table.mode === 'pinball') {
      const pulse = 0.5 + 0.5 * Math.sin(nowMs * 0.009);

      // Center Vertical Bonus Ladder Inserts (1K to 10K) right on the playfield!
      ctx.save();
      for (let i = 0; i < 10; i++) {
        const step = 10 - i;
        const bx = 214;
        const by = 374 + i * 17.5;
        const isLit = !state.tilted && state.pinballBonus >= step;
        if (isLit) {
          ctx.fillStyle = 'rgba(255, 208, 72, 0.35)';
          ctx.beginPath();
          ctx.roundRect(bx - 24, by - 9, 48, 18, 4);
          ctx.fill();
        }
        ctx.fillStyle = isLit ? '#ffe875' : 'rgba(26, 12, 16, 0.85)';
        ctx.strokeStyle = isLit ? '#ffffff' : '#c99c45';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.roundRect(bx - 20, by - 7, 40, 14, 3);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = isLit ? '#3b0a04' : '#c29c5c';
        ctx.font = 'bold 9px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`${step * 1000}`, bx, by + 0.5);
      }

      // 2X / 3X / 5X Multiplier Diamonds flanking the Bonus Ladder
      const multDefs = [
        { val: 2, label: '2X', x: 164, y: 468 },
        { val: 3, label: '3X', x: 264, y: 468 },
        { val: 5, label: '5X', x: 214, y: 562 }
      ];
      for (const m of multDefs) {
        const lit = !state.tilted && state.bonusMultiplier >= m.val;
        ctx.save();
        ctx.translate(m.x, m.y);
        if (lit) {
          ctx.fillStyle = 'rgba(255, 198, 64, 0.45)';
          ctx.beginPath();
          ctx.arc(0, 0, 17, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.fillStyle = lit ? '#ffdf5e' : 'rgba(24, 10, 14, 0.88)';
        ctx.strokeStyle = lit ? '#ffffff' : '#d4a64a';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(0, -13);
        ctx.lineTo(13, 0);
        ctx.lineTo(0, 13);
        ctx.lineTo(-13, 0);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = lit ? '#3b0a04' : '#d4a64a';
        ctx.font = 'bold 9.5px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(m.label, 0, 0.5);
        ctx.restore();
      }

      // SHOOT AGAIN Diamond between the Flippers
      const saLit = !state.tilted && state.shootAgain;
      ctx.save();
      ctx.translate(214, 616);
      if (saLit) {
        ctx.fillStyle = `rgba(255, 168, 42, ${0.35 + pulse * 0.35})`;
        ctx.beginPath();
        ctx.arc(0, 0, 20, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.fillStyle = saLit ? '#ffcf48' : 'rgba(28, 10, 14, 0.85)';
      ctx.strokeStyle = saLit ? '#ffffff' : '#c99c45';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(0, -14);
      ctx.lineTo(16, 0);
      ctx.lineTo(0, 14);
      ctx.lineTo(-16, 0);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = saLit ? '#3b0a04' : '#a8844c';
      ctx.font = 'bold 7.2px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('AGAIN', 0, 0.5);
      ctx.restore();

      // Flashing Directional Arrow Inserts (Spinner, Left Bank, Right Bank, Saucer)
      const drawArrowInsert = (ax, ay, rot, litColor) => {
        ctx.save();
        ctx.translate(ax, ay);
        ctx.rotate(rot);
        ctx.fillStyle = litColor;
        ctx.strokeStyle = '#fff5cc';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(0, -11);
        ctx.lineTo(8, 7);
        ctx.lineTo(0, 3);
        ctx.lineTo(-8, 7);
        ctx.closePath();
        ctx.fill();
        ctx.stroke();
        ctx.restore();
      };
      const arrowGlow = !state.tilted ? `rgba(255, 224, 92, ${0.45 + pulse * 0.5})` : 'rgba(60, 20, 20, 0.5)';
      drawArrowInsert(56, 260, 0, arrowGlow);              // Spinner arrow
      drawArrowInsert(144, 392, -0.55, arrowGlow);         // Left 4-Bank arrow
      drawArrowInsert(284, 392, 0.55, arrowGlow);          // Right 4-Bank arrow
      drawArrowInsert(320, 446, 0.65, arrowGlow);          // Saucer arrow
      ctx.restore();

      // Outlane Rollover Lamps
      for (const ol of physics.outlanes) {
        ctx.save();
        ctx.fillStyle = ol.flash > 0.05 ? '#ffe875' : 'rgba(180, 32, 32, 0.72)';
        ctx.strokeStyle = '#f5d27a';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(ol.x, ol.y, 7.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.restore();
      }
    }

    // Left Orbit Whirring Spinner Gate
    const spinner = physics.getSpinner ? physics.getSpinner() : null;
    if (spinner) {
      ctx.save();
      const plateH = Math.max(2.5, Math.abs(Math.cos(spinner.angle)) * 12);
      ctx.strokeStyle = '#e6eef5';
      ctx.lineWidth = 2.2;
      ctx.beginPath();
      ctx.moveTo(spinner.x - spinner.w / 2, spinner.y);
      ctx.lineTo(spinner.x + spinner.w / 2, spinner.y);
      ctx.stroke();

      ctx.fillStyle = spinner.flash > 0.1 ? '#ffffff' : '#ffcf48';
      ctx.strokeStyle = '#6e1212';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(spinner.x - 10, spinner.y - plateH / 2, 20, plateH, 2);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    // 1970s EM Pinball Elements: 3 Ornate Starburst Pop Bumpers
    for (const pb of physics.popBumpers) {
      const r = pb.r + pb.flash * 3.5;
      ctx.save();
      // Warm incandescent under-skirt glow
      ctx.fillStyle = pb.flash > 0.05 ? 'rgba(255, 240, 140, 0.62)' : 'rgba(255, 196, 84, 0.22)';
      ctx.beginPath();
      ctx.arc(pb.x, pb.y, r + 9, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = 'rgba(0, 0, 0, 0.38)';
      ctx.beginPath();
      ctx.arc(pb.x + 2, pb.y + 3, r, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#fff5d8';
      ctx.beginPath();
      ctx.arc(pb.x, pb.y, r, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#47150a';
      ctx.lineWidth = 1.8;
      ctx.stroke();

      ctx.fillStyle = pb.flash > 0.2 ? '#ffffff' : pb.color;
      ctx.beginPath();
      ctx.arc(pb.x, pb.y, r * 0.78, 0, Math.PI * 2);
      ctx.fill();

      // Starburst cap petals (Mata Hari style)
      drawStarOn(ctx, pb.x, pb.y, 8, r * 0.64, r * 0.34);
      ctx.fillStyle = pb.cap;
      ctx.fill();

      ctx.fillStyle = '#4a0c06';
      ctx.font = 'bold 8.5px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('100', pb.x, pb.y + 0.5);
      ctx.restore();
    }

    // 1977 Symmetrical Angled Drop Targets (Left & Right 4-Banks)
    for (const dtItem of physics.dropTargets) {
      ctx.save();
      ctx.translate(dtItem.x, dtItem.y);
      ctx.rotate(dtItem.bank === 'left' ? -0.32 : 0.32);
      if (dtItem.down) {
        ctx.fillStyle = 'rgba(12, 6, 10, 0.8)';
        ctx.strokeStyle = '#7a5258';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.roundRect(-5, -10, 10, 20, 3);
        ctx.fill();
        ctx.stroke();
      } else {
        ctx.fillStyle = dtItem.flash > 0.1 ? '#ffffff' : '#ffe36e';
        ctx.strokeStyle = '#8f1414';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.roundRect(-7, -11, 14, 22, 4);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#8f1414';
        ctx.font = 'bold 10px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(dtItem.id + 1), 0, 0.5);
      }
      ctx.restore();
    }
# ... existing code ...
    // 1970s EM Pinball Elements: Left & Right Glowing Triangular Slingshots
    for (const sl of physics.slingshots) {
      ctx.save();
      if (sl.flash > 0.05) {
        ctx.shadowColor = '#ffe56b';
        ctx.shadowBlur = 16;
      }
      ctx.fillStyle = sl.flash > 0.1 ? '#fff6bd' : '#c9221c';
      ctx.strokeStyle = '#faf0d2';
      ctx.lineWidth = 4.2;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      // Inner glowing amber lamp dot inside slingshot plastic
      const mx = (sl.ax + sl.bx + sl.cx) / 3;
      const my = (sl.ay + sl.by + sl.cy) / 3;
      ctx.fillStyle = sl.flash > 0.1 ? '#ffffff' : 'rgba(255, 224, 118, 0.85)';
      ctx.beginPath();
      ctx.arc(mx, my, 5.5, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
# ... existing code ...
    if (physics.ball.active) {
      drawSteelBall(physics.ball.x, physics.ball.y, g.BALL_R);
    }

    // Render Impact Sparks & Floating Score Popups
    for (let i = fxSparks.length - 1; i >= 0; i--) {
      const sp = fxSparks[i];
      sp.x += sp.vx;
      sp.y += sp.vy;
      sp.life -= 0.045;
      if (sp.life <= 0) {
        fxSparks.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.globalAlpha = Math.max(0, sp.life);
      ctx.fillStyle = sp.color;
      ctx.beginPath();
      ctx.arc(sp.x, sp.y, 2.4 * sp.life, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }

    for (let i = fxPopups.length - 1; i >= 0; i--) {
      const pop = fxPopups[i];
      pop.y -= 0.75;
      pop.life -= 0.022;
      if (pop.life <= 0) {
        fxPopups.splice(i, 1);
        continue;
      }
      ctx.save();
      ctx.globalAlpha = Math.min(1, pop.life * 1.4);
      ctx.font = 'bold 13px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.lineWidth = 3;
      ctx.strokeStyle = 'rgba(20, 6, 6, 0.9)';
      ctx.strokeText(pop.text, pop.x, pop.y);
      ctx.fillStyle = pop.color;
      ctx.fillText(pop.text, pop.x, pop.y);
      ctx.restore();
    }

    if (state.testMode) {
# ... existing code ...
  return {
    loadTable,
    resize,
    getCanvasTransform,
    draw,
    spawnFx,
    setPointerInfo: (pt, holeNum) => {
      pointerPos = pt;
      hoveredHoleNum = holeNum;
    }
  };
}
"""
# ... existing code ...
    // Initialize 6-digit mechanical Pinball score reels (0-9)
    for (let r = 0; r < 6; r++) {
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
# ... existing code ...
  function renderScoreReels(val) {
    const clamped = Math.max(0, Math.min(999999, Math.floor(val)));
    const str = String(clamped).padStart(6, '0');
    for (let r = 0; r < 6; r++) {
      const digit = parseInt(str[r], 10);
      const strip = document.getElementById(`scoreReel${r}`);
      if (strip) strip.style.transform = `translateY(${-digit * 44}px)`;
    }
  }
# ... existing code ...
  function updatePinballUI() {
    renderScoreReels(state.tilted ? 0 : state.pinballScore);
    const hsEl = document.getElementById('pinballHighScore');
    if (hsEl) hsEl.textContent = String(state.highScore).padStart(6, '0');

    const ballNumEl = document.getElementById('pinballBallNum');
    if (ballNumEl) {
      const currentBall = Math.min(5, Math.max(1, state.ballsShot || (6 - state.ballsRemaining)));
      ballNumEl.textContent = String(currentBall);
    }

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
    for (let i = 0; i < 8; i++) {
      const el = document.getElementById(`lampDrop${i}`);
      if (el) el.classList.toggle('lamp-red-lit', !state.tilted && state.dropTargetsDown[i]);
    }
# ... existing code ...
function addPinballScore(pts) {
  if (state.tilted) return;
  state.pinballScore = Math.min(999999, state.pinballScore + pts);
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
    if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '+100', '#ffe875', 7);
    backglass.setStatus(`POP BUMPER! +${ev.points} PTS — SCORE: ${state.pinballScore.toLocaleString()}`);
  } else if (ev.type === 'slingshot') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '+10', '#ffd27a', 5);
  } else if (ev.type === 'spinner') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '+100', '#7df9ff', 4);
  } else if (ev.type === 'outlane') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '+1,000', '#ff9a8a', 10);
    backglass.setStatus(`OUTLANE ROLLOVER! +1,000 PTS & +1K BONUS!`);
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
      if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, `${nextMult}X BONUS!`, '#42e87a', 16);
      backglass.setStatus(`A-B-C COMPLETE! +2,000 PTS & BONUS MULTIPLIER NOW ${nextMult}X!`);
    } else {
      if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '+500', '#ffe875', 8);
      backglass.setStatus(`LANE ${ev.id} LIT! +500 PTS & +1,000 BONUS!`);
    }
  } else if (ev.type === 'dropTarget') {
    addPinballScore(ev.points);
    state.dropTargetsDown[ev.id] = true;
    const bankIndices = ev.bank === 'left' ? [0, 1, 2, 3] : [4, 5, 6, 7];
    const bankCleared = bankIndices.every(idx => state.dropTargetsDown[idx]);
    if (bankCleared) {
      addPinballScore(5000);
      advancePinballBonus(2);
      state.shootAgain = true;
      if (audio.playKnocker) audio.playKnocker();
      audio.playWinChime();
      if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '5,000 + EXTRA BALL!', '#42e87a', 18);
      backglass.setStatus(`${ev.bank.toUpperCase()} 4-BANK CLEARED! +5,000 PTS, +2K BONUS & SHOOT AGAIN!`);
      setTimeout(() => {
        if (activeTable.mode === 'pinball') {
          physics.resetDropTargets(ev.bank);
          backglass.updateUI();
        }
      }, 950);
    } else {
      if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '+500', '#ffe36e', 8);
      backglass.setStatus(`DROP TARGET #${ev.id + 1} DOWN! +500 PTS`);
    }
  } else if (ev.type === 'saucer') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx) renderer.spawnFx(ev.x, ev.y, '+1,000', '#ffcf54', 12);
    backglass.setStatus(`SAUCER HIT! +1,000 PTS & BONUS NOW ${(state.pinballBonus * 1000).toLocaleString()}!`);
  }

  backglass.updateUI();
}
# ... existing code ...
  // Reset Pinball state
  state.pinballScore = 0;
  state.pinballBonus = 1;
  state.bonusMultiplier = 1;
  state.abcLit = { A: false, B: false, C: false };
  state.dropTargetsDown = [false, false, false, false, false, false, false, false];
  state.shootAgain = false;
  state.countingBonus = false;
# ... existing code ...
    print("Applying v2.1.0 — Upgrading SILVER COMET to Deluxe 1977 Bally-Style Pinball...")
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

    print("\n✅ Updated to v2.1.0! Now run:")
    print('  ./Deploy.sh push "v2.1.0: Deluxe 1977 Mata Hari-inspired Pinball (6 digits, dual 4-banks, spinner, lights)"')


if __name__ == "__main__":
    main()