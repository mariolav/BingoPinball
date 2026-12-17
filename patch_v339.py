#!/usr/bin/env python3
"""
v3.6.0 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Adds a brand-new modern-vector Pinball table inspired by classic 1980s space
ramp machines, keeping the existing cabinet frame intact:
  1. New table: GALACTIC RAMP (www/tables/galactic-ramp-1982/config.js)
     registered in www/tables/registry.js.
  2. True 2-layer Elevated Wireform Ramp physics (physics.js) & 3D-layered
     chrome twin-rail + cross-rung rendering (renderer.js) where the ball
     rides OVER the playfield and drops cleanly onto the right inlane/flipper.
  3. 3rd Upper-Left Mini-Flipper (controlled by Left Flipper key/button).
  4. Glowing Center Galactic Bonus Wheel (1K-10K segments + 2X/3X/5X rings),
     ringed Saturn, retro Space Rocket, nebula Pop Bumpers & Star Orbit.
  5. Subtler recessed screw on the upper-left side-profile rubber donut.
  6. Bumps version badge and cache-busters in www/index.html to v3.6.0.

Usage:
  python3 patch_v360.py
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
# 1. NEW TABLE CONFIG: GALACTIC RAMP (1982)
# =============================================================================
TABLE_GALACTIC_RAMP = r"""
export default {
  id: 'galactic-ramp-1982',
  name: 'GALACTIC RAMP',
  manufacturer: 'SPACE ARCADE 1982',
  mode: 'pinball',
  artStyle: 'galacticRamp',
  description: 'Modern-vector Space Pinball with an Elevated Wireform Ramp, 3rd Upper Mini-Flipper, Glowing Center Bonus Wheel, Nebula Pop Bumpers, Spinner & Kickback!',

  theme: {
    glassBg: 'linear-gradient(180deg, #0b1622 0%, #162b3d 42%, #1d2238 78%, #0a0d17 100%)',
    marqueeBg: 'linear-gradient(180deg, #c73232 0%, #8a1924 55%, #4a0c14 100%)'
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

    // Center OUTHOLE below flippers
    returnHole: { x: 214, y: 696, r: 15.0, isOuthole: true },

    starTargets: [],

    // Elevated Chrome Wireform Ramp (rides OVER the playfield & drops onto right inlane!)
    wireRamps: [
      {
        id: 'galaxy_ramp',
        label: 'WARP RAMP',
        entryX: 112,
        entryY: 316,
        entryR: 22,
        minEntryVy: -3.6,
        points: 2500,
        exitVx: -0.35,
        exitVy: 3.4,
        // Control points from ramp mouth -> upper-left loop -> sweeping diagonal across wheel -> right inlane
        path: [
          { x: 112, y: 316 },
          { x: 126, y: 244 },
          { x: 96,  y: 162 },
          { x: 54,  y: 126 },
          { x: 74,  y: 78  },
          { x: 142, y: 74  },
          { x: 164, y: 126 },
          { x: 120, y: 186 },
          { x: 114, y: 272 },
          { x: 172, y: 374 },
          { x: 266, y: 454 },
          { x: 356, y: 492 }
        ]
      }
    ],

    // Top A-B-C Rollover Lanes
    rolloverLanes: [
      { id: 'A', label: 'A', x: 188, y: 112, r: 12.5 },
      { id: 'B', label: 'B', x: 234, y: 108, r: 12.5 },
      { id: 'C', label: 'C', x: 280, y: 114, r: 12.5 }
    ],

    // Left Orbit Whirring Spinner
    spinner: {
      x: 56,
      y: 248,
      w: 28,
      points: 100
    },

    // Left & Right Outlane Rollovers (Left has 1x-per-ball Kickback Ejector)
    outlanes: [
      { id: 'L_OUT', x: 40, y: 546, r: 12, points: 1000, kickback: true },
      { id: 'R_OUT', x: 388, y: 546, r: 12, points: 1000, kickback: false }
    ],

    // 3 Nebula Pop Bumpers clustered in upper-center
    popBumpers: [
      { id: 'pb1', x: 204, y: 196, r: 20, color: '#e63946', cap: '#fff5d6', points: 100 },
      { id: 'pb2', x: 274, y: 198, r: 20, color: '#f4a261', cap: '#fff5d6', points: 100 },
      { id: 'pb3', x: 238, y: 256, r: 20, color: '#2ec4b6', cap: '#e0fbfc', points: 100 }
    ],

    // Right 4-Bank Drop Targets (aimed cleanly from both main flippers & upper mini-flipper!)
    dropTargets: [
      { id: 0, bank: 'right', x: 342, y: 244, r: 9.8, points: 500 },
      { id: 1, bank: 'right', x: 334, y: 274, r: 9.8, points: 500 },
      { id: 2, bank: 'right', x: 326, y: 304, r: 9.8, points: 500 },
      { id: 3, bank: 'right', x: 318, y: 334, r: 9.8, points: 500 }
    ],

    // Center-Upper Kickout Saucer (Warp Core)
    saucer: {
      x: 214,
      y: 338,
      r: 15.0,
      points: 1000,
      label: 'WARP CORE 1K',
      ejectVx: -3.2,
      ejectVy: 4.2
    },

    // Left & Right Triangular Slingshot Kickers
    slingshots: [
      {
        side: 'left',
        ax: 82, ay: 484,
        bx: 122, by: 554,
        cx: 82, cy: 542,
        kickX: 5.0, kickY: -3.4,
        points: 10
      },
      {
        side: 'right',
        ax: 346, ay: 484,
        bx: 306, by: 554,
        cx: 346, cy: 542,
        kickX: -5.0, kickY: -3.4,
        points: 10
      }
    ],

    // Main Left & Right Flippers + 3rd Upper-Left Mini-Flipper!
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
      },
      {
        side: 'left',
        x: 42, y: 408,
        length: 44,
        restAngle: 0.58,
        activeAngle: -0.42
      }
    ],

    // Guide posts
    posts: [
      { x: 43, y: 148, r: 10.5, color: 'red' },
      { x: 164, y: 92, r: 5.0, color: 'yellow' },
      { x: 211, y: 86, r: 5.0, color: 'yellow' },
      { x: 257, y: 86, r: 5.0, color: 'yellow' },
      { x: 304, y: 94, r: 5.0, color: 'yellow' },
      { x: 164, y: 138, r: 5.0, color: 'yellow' },
      { x: 211, y: 134, r: 5.0, color: 'yellow' },
      { x: 257, y: 134, r: 5.0, color: 'yellow' },
      { x: 304, y: 138, r: 5.0, color: 'yellow' },
      { x: 364, y: 184, r: 7.4, color: 'red' },
      { x: 372, y: 410, r: 7.4, color: 'red' },
      { x: 56, y: 478, r: 5.4, color: 'yellow' },
      { x: 372, y: 478, r: 5.4, color: 'yellow' }
    ],

    // Playfield walls, inlanes/outlanes, A-B-C dividers, slingshot backs
    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 594 },
      { x1: 24, y1: 594, x2: 122, y2: 668 },
      { x1: 122, y1: 668, x2: 198, y2: 694 },
      { x1: 404, y1: 205, x2: 404, y2: 594 },
      { x1: 404, y1: 594, x2: 306, y2: 668 },
      { x1: 306, y1: 668, x2: 230, y2: 694 },
      // Inlane / Outlane chrome guides
      { x1: 56, y1: 478, x2: 56, y2: 552 },
      { x1: 56, y1: 552, x2: 120, y2: 610 },
      { x1: 372, y1: 478, x2: 372, y2: 552 },
      { x1: 372, y1: 552, x2: 308, y2: 610 },
      // A-B-C lane dividers
      { x1: 164, y1: 92, x2: 164, y2: 138 },
      { x1: 211, y1: 86, x2: 211, y2: 134 },
      { x1: 257, y1: 86, x2: 257, y2: 134 },
      { x1: 304, y1: 94, x2: 304, y2: 138 },
      // Slingshot passive backs
      { x1: 82, y1: 484, x2: 82, y2: 542 },
      { x1: 82, y1: 542, x2: 122, y2: 554 },
      { x1: 346, y1: 484, x2: 346, y2: 542 },
      { x1: 346, y1: 542, x2: 306, y2: 554 }
    ],

    bottomCover: {
      enabled: true,
      style: 'match',
      pts: [
        { x: 22, y: 604 },
        { x: 122, y: 670 },
        { x: 192, y: 712 },
        { x: 236, y: 712 },
        { x: 306, y: 670 },
        { x: 406, y: 604 }
      ],
      curveDy: 24
    },

    apronCards: [
      {
        id: 'magic', x: 28, y: 698, w: 122, h: 58,
        title: 'GALACTIC RAMP • 1982',
        lines: ['SHOOT LEFT WARP RAMP', 'FOR +2,500 + 2K BONUS!', 'USE UPPER MINI-FLIPPER', 'TO CLEAR DROP BANK!'],
        cta: '5 BALLS • 999,999 MAX', accent: '#c73232'
      },
      {
        id: 'stars', x: 278, y: 698, w: 122, h: 58,
        title: 'GALAXY BONUS WHEEL',
        lines: ['CENTER WHEEL LIGHTS', '1K-10K & 2X/3X/5X!', 'LEFT OUTLANE KICKBACK', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#1d6f8a'
      }
    ]
  }
};
"""


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.6.0."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.0", html)
    write_text("index.html", html)


def patch_registry_js() -> None:
    """Register GALACTIC RAMP (1982) in www/tables/registry.js."""
    rel = "tables/registry.js"
    code = read_text(rel)

    if "galactic-ramp-1982" not in code:
        imp_line = "import galacticRamp1982 from './galactic-ramp-1982/config.js';\n"
        code = imp_line + code
        code = re.sub(
            r"(export const TABLES = \[[\s\S]*?)(\n\];)",
            r"\1,\n  galacticRamp1982\2",
            code,
            count=1,
        )
        print("  [OK] Registered galacticRamp1982 in tables/registry.js")
    else:
        print("  [OK] galacticRamp1982 already registered in tables/registry.js")

    write_text(rel, code)


def patch_physics_js() -> None:
    """Add elevated 2nd-layer wireform ramp physics to physics.js."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Declare wireRamps array
    if "const wireRamps = [];" not in code:
        code = code.replace(
            "const outlanes = [];",
            "const outlanes = [];\n  const wireRamps = [];",
            1,
        )

    # 2. Add helper to pre-sample smooth spline points for any wireRamp
    if "function buildRampSamples" not in code:
        ramp_helper = r"""
  // Pre-sample smooth polyline/Catmull-Rom points along an elevated wireform ramp
  function buildRampSamples(rawPts) {
    if (!Array.isArray(rawPts) || rawPts.length < 2) return [];
    const samples = [];
    const sub = 8;
    for (let i = 0; i < rawPts.length - 1; i++) {
      const p0 = rawPts[Math.max(0, i - 1)];
      const p1 = rawPts[i];
      const p2 = rawPts[i + 1];
      const p3 = rawPts[Math.min(rawPts.length - 1, i + 2)];
      for (let s = 0; s < sub; s++) {
        const t = s / sub;
        const t2 = t * t;
        const t3 = t2 * t;
        const x = 0.5 * ((2 * p1.x) + (-p0.x + p2.x) * t + (2 * p0.x - 5 * p1.x + 4 * p2.x - p3.x) * t2 + (-p0.x + 3 * p1.x - 3 * p2.x + p3.x) * t3);
        const y = 0.5 * ((2 * p1.y) + (-p0.y + p2.y) * t + (2 * p0.y - 5 * p1.y + 4 * p2.y - p3.y) * t2 + (-p0.y + 3 * p1.y - 3 * p2.y + p3.y) * t3);
        samples.push({ x, y });
      }
    }
    samples.push({ ...rawPts[rawPts.length - 1] });
    let totalLen = 0;
    samples[0].d = 0;
    for (let i = 1; i < samples.length; i++) {
      totalLen += Math.hypot(samples[i].x - samples[i - 1].x, samples[i].y - samples[i - 1].y);
      samples[i].d = totalLen;
    }
    return { samples, totalLen };
  }

  function syncWireRamps(g) {
    wireRamps.length = 0;
    for (const wr of (g.wireRamps || [])) {
      const built = buildRampSamples(wr.path || []);
      wireRamps.push({
        ...wr,
        samples: built.samples || [],
        totalLen: built.totalLen || 1,
        cooldown: 0,
        flash: 0
      });
    }
  }
"""
        code = code.replace(
            "  function loadTable(nextTable) {",
            ramp_helper + "\n  function loadTable(nextTable) {",
            1,
        )
        # Call syncWireRamps in loadTable() and reloadGeometry()
        code = code.replace(
            "for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });",
            "for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });\n    syncWireRamps(g);",
        )
        # Clear ball.onRamp on reset & spawn
        code = code.replace(
            "ball.stuckTimer = 0;",
            "ball.stuckTimer = 0;\n    ball.onRamp = null;",
        )
        print("  [OK] Added wireRamp spline sampler & sync to physics.js")

    # 3. Decay wireRamp timers & advance ball while riding elevated wireform ramp
    if "if (ball.onRamp)" not in code:
        ramp_update_block = r"""    for (const wr of wireRamps) {
      wr.flash = Math.max(0, wr.flash - dt * 2.5);
      wr.cooldown = Math.max(0, wr.cooldown - dt);
    }

    // Elevated Wireform Ramp Ride (2nd Z-layer: ball glides above playfield targets!)
    if (ball.onRamp) {
      const rState = ball.onRamp;
      const wr = rState.ramp;
      rState.dist += rState.speed * dt;
      if (rState.dist >= wr.totalLen || wr.samples.length < 2) {
        const lastPt = wr.samples[wr.samples.length - 1] || { x: ball.x, y: ball.y };
        ball.x = lastPt.x;
        ball.y = lastPt.y;
        ball.vx = wr.exitVx ?? -0.35;
        ball.vy = wr.exitVy ?? 3.4;
        ball.onRamp = null;
        wr.cooldown = 1.1;
        audio.playPostThud(0.55);
      } else {
        const samps = wr.samples;
        let idx = rState.idx || 0;
        while (idx < samps.length - 2 && samps[idx + 1].d < rState.dist) idx++;
        rState.idx = idx;
        const a = samps[idx];
        const b = samps[idx + 1];
        const segLen = Math.max(0.001, b.d - a.d);
        const f = Math.max(0, Math.min(1, (rState.dist - a.d) / segLen));
        ball.x = a.x + (b.x - a.x) * f;
        ball.y = a.y + (b.y - a.y) * f;
        ball.vx = 0;
        ball.vy = 0;
      }
      return;
    }

"""
        code = code.replace(
            "    const rad = (state.inclinationDeg * Math.PI) / 180;",
            ramp_update_block + "    const rad = (state.inclinationDeg * Math.PI) / 180;",
            1,
        )
        print("  [OK] Added elevated wireform ramp movement physics to physics.js")

    # 4. Trigger ramp entry when ball shoots up into ramp mouth with upward velocity
    if "for (const wr of wireRamps)" not in code.split("if (!ball.inLane)")[-1]:
        ramp_entry_block = r"""        // Elevated Wireform Ramp Entrance (requires a solid upward shot!)
        for (const wr of wireRamps) {
          if (!state.tilted && wr.cooldown <= 0 && wr.samples.length >= 2) {
            const dist = Math.hypot(ball.x - wr.entryX, ball.y - wr.entryY);
            if (dist < (wr.entryR || 22) && ball.vy < (wr.minEntryVy ?? -3.6)) {
              wr.flash = 1.0;
              wr.cooldown = 1.4;
              ball.onRamp = {
                ramp: wr,
                dist: 0,
                idx: 0,
                speed: Math.max(320, Math.min(520, Math.hypot(ball.vx, ball.vy) * 34))
              };
              audio.playStarSpot();
              if (onPinballEvent) onPinballEvent({ type: 'ramp', points: wr.points || 2500, x: wr.entryX, y: wr.entryY, label: wr.label || 'RAMP' });
              return;
            }
          }
        }

"""
        anchor = "        // Left Orbit Whirring Spinner trigger"
        if anchor in code:
            code = code.replace(anchor, ramp_entry_block + anchor, 1)
            print("  [OK] Added wireform ramp entrance trigger to physics.js")
        else:
            print("  [WARN] Could not locate spinner trigger anchor for ramp entry in physics.js", file=sys.stderr)

    # 5. Export wireRamps in returned API object
    if "wireRamps," not in code:
        code = code.replace("outlanes,", "outlanes,\n    wireRamps,", 1)

    write_text(rel, code)


GALACTIC_ARTWORK_FN = r'''
  function drawGalacticRampArtwork(g) {
    // Deep Obsidian-Space Vector Playfield (inspired by modern Space Rocket & Ramp tables)
    const skyGrad = sctx.createLinearGradient(0, 0, 0, g.PF_H);
    skyGrad.addColorStop(0, '#101d28');
    skyGrad.addColorStop(0.32, '#182b3a');
    skyGrad.addColorStop(0.68, '#1a2433');
    skyGrad.addColorStop(1, '#111622');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, g.PF_H);

    // Subtle deep-space starfield dots
    sctx.fillStyle = 'rgba(255, 248, 220, 0.35)';
    const stars = [
      [54, 62], [88, 44], [148, 52], [312, 48], [362, 74], [384, 134],
      [62, 314], [92, 358], [358, 372], [386, 444], [64, 446], [156, 412]
    ];
    for (const [sx, sy] of stars) {
      sctx.beginPath();
      sctx.arc(sx, sy, 1.4, 0, Math.PI * 2);
      sctx.fill();
    }

    // Glowing Cyan-Blue Space Nebula halo around the 3 Pop Bumpers
    sctx.save();
    const neb = sctx.createRadialGradient(238, 218, 12, 238, 218, 92);
    neb.addColorStop(0, 'rgba(72, 214, 240, 0.36)');
    neb.addColorStop(0.55, 'rgba(42, 118, 178, 0.18)');
    neb.addColorStop(1, 'rgba(16, 29, 40, 0)');
    sctx.fillStyle = neb;
    sctx.beginPath();
    sctx.arc(238, 218, 92, 0, Math.PI * 2);
    sctx.fill();
    sctx.restore();

    // Right Curved Star-Orbit Track Ribbon (matching the dark space ramp graphic)
    sctx.save();
    sctx.strokeStyle = 'rgba(235, 245, 255, 0.28)';
    sctx.lineWidth = 22;
    sctx.lineCap = 'round';
    sctx.beginPath();
    sctx.arc(238, 224, 126, -0.92, 0.62, false);
    sctx.stroke();

    sctx.strokeStyle = '#182b3a';
    sctx.lineWidth = 17;
    sctx.beginPath();
    sctx.arc(238, 224, 126, -0.92, 0.62, false);
    sctx.stroke();

    sctx.fillStyle = '#ffe588';
    for (let i = 0; i < 6; i++) {
      const a = -0.80 + i * 0.26;
      const sx = 238 + Math.cos(a) * 126;
      const sy = 224 + Math.sin(a) * 126;
      drawStarOn(sctx, sx, sy, 5, 4.6, 2.0);
      sctx.fill();
    }
    sctx.restore();

    // Ringed Saturn Planet on Mid-Left
    sctx.save();
    sctx.translate(92, 424);
    sctx.rotate(-0.34);
    sctx.strokeStyle = '#f4a261';
    sctx.lineWidth = 3.2;
    sctx.beginPath();
    sctx.ellipse(0, 0, 26, 7.5, 0, 0, Math.PI * 2);
    sctx.stroke();
    const satGrad = sctx.createRadialGradient(-4, -4, 2, 0, 0, 14);
    satGrad.addColorStop(0, '#ffd166');
    satGrad.addColorStop(0.6, '#e76f51');
    satGrad.addColorStop(1, '#9e2a2b');
    sctx.fillStyle = satGrad;
    sctx.beginPath();
    sctx.arc(0, 0, 13.5, 0, Math.PI * 2);
    sctx.fill();
    sctx.strokeStyle = '#ffe8a3';
    sctx.lineWidth = 2.0;
    sctx.beginPath();
    sctx.ellipse(0, 0, 26, 7.5, 0, 0.15, Math.PI - 0.15);
    sctx.stroke();
    sctx.restore();

    // Retro Red & Ivory Space Rocket on Mid-Right
    sctx.save();
    sctx.translate(334, 386);
    sctx.rotate(0.42);
    // Exhaust flame
    sctx.fillStyle = '#ffbe3b';
    sctx.beginPath();
    sctx.moveTo(-5, 18);
    sctx.lineTo(0, 32);
    sctx.lineTo(5, 18);
    sctx.closePath();
    sctx.fill();
    // Fins
    sctx.fillStyle = '#c73232';
    sctx.beginPath();
    sctx.moveTo(-9, 6); sctx.lineTo(-17, 19); sctx.lineTo(-7, 16); sctx.closePath();
    sctx.moveTo(9, 6); sctx.lineTo(17, 19); sctx.lineTo(7, 16); sctx.closePath();
    sctx.fill();
    // Fuselage
    sctx.fillStyle = '#f4f1de';
    sctx.strokeStyle = '#26323d';
    sctx.lineWidth = 1.4;
    sctx.beginPath();
    sctx.ellipse(0, 0, 9.5, 19, 0, 0, Math.PI * 2);
    sctx.fill();
    sctx.stroke();
    // Red nose cone
    sctx.fillStyle = '#c73232';
    sctx.beginPath();
    sctx.arc(0, -11, 7.2, Math.PI, 0, false);
    sctx.lineTo(0, -21);
    sctx.closePath();
    sctx.fill();
    // Porthole window
    sctx.fillStyle = '#48d6f0';
    sctx.strokeStyle = '#26323d';
    sctx.lineWidth = 1.3;
    sctx.beginPath();
    sctx.arc(0, -1, 4.2, 0, Math.PI * 2);
    sctx.fill();
    sctx.stroke();
    sctx.restore();

    // Ramp Entrance Chevrons painted on the deck pointing into WARP RAMP
    sctx.save();
    sctx.fillStyle = 'rgba(244, 162, 97, 0.85)';
    for (let i = 0; i < 3; i++) {
      const cy = 358 - i * 15;
      sctx.beginPath();
      sctx.moveTo(112, cy - 8);
      sctx.lineTo(124, cy + 4);
      sctx.lineTo(112, cy);
      sctx.lineTo(100, cy + 4);
      sctx.closePath();
      sctx.fill();
    }
    sctx.fillStyle = '#ffe588';
    sctx.font = 'bold 8.5px Oswald, sans-serif';
    sctx.textAlign = 'center';
    sctx.fillText('WARP RAMP 2.5K', 112, 374);
    sctx.restore();

    // Big Bold Cyan Arrow pointing toward Right Drop Bank
    sctx.save();
    sctx.translate(296, 424);
    sctx.rotate(0.55);
    sctx.fillStyle = '#48d6f0';
    sctx.strokeStyle = '#0d1b26';
    sctx.lineWidth = 1.6;
    sctx.beginPath();
    sctx.moveTo(0, -16);
    sctx.lineTo(12, 0);
    sctx.lineTo(5, 0);
    sctx.lineTo(5, 14);
    sctx.lineTo(-5, 14);
    sctx.lineTo(-5, 0);
    sctx.lineTo(-12, 0);
    sctx.closePath();
    sctx.fill();
    sctx.stroke();
    sctx.restore();
  }
'''

GALACTIC_WHEEL_DYNAMIC_JS = r'''
    // GALACTIC RAMP: Glowing Center Multi-Ring Bonus Wheel (1K-10K segments + 2X/3X/5X center)
    if (table.artStyle === 'galacticRamp') {
      const pulse = 0.5 + 0.5 * Math.sin(nowMs * 0.008);
      const wx = 214;
      const wy = 486;
      const outerR = 62;
      const midR = 36;
      const innerR = 16;

      ctx.save();
      ctx.translate(wx, wy);

      // Soft ambient wheel glow
      ctx.fillStyle = !state.tilted
        ? `rgba(230, 57, 70, ${0.14 + pulse * 0.08})`
        : 'rgba(10, 14, 22, 0.3)';
      ctx.beginPath();
      ctx.arc(0, 0, outerR + 8, 0, Math.PI * 2);
      ctx.fill();

      // 10 Bonus Wheel Wedges (1K .. 10K)
      const segCount = 10;
      const segStep = (Math.PI * 2) / segCount;
      for (let i = 0; i < segCount; i++) {
        const a0 = -Math.PI / 2 + i * segStep;
        const a1 = a0 + segStep;
        const stepNum = i + 1;
        const isLit = !state.tilted && state.pinballBonus >= stepNum;
        ctx.beginPath();
        ctx.arc(0, 0, outerR, a0, a1);
        ctx.arc(0, 0, midR, a1, a0, true);
        ctx.closePath();
        ctx.fillStyle = isLit
          ? (stepNum >= 8 ? '#ffe566' : '#f4a261')
          : (i % 2 === 0 ? 'rgba(158, 36, 36, 0.72)' : 'rgba(116, 22, 28, 0.78)');
        ctx.fill();
        ctx.strokeStyle = isLit ? '#fff8d4' : '#f2c96b';
        ctx.lineWidth = 1.2;
        ctx.stroke();

        // Tiny 1K-10K label inside wedge
        const am = (a0 + a1) / 2;
        ctx.fillStyle = isLit ? '#2b0b04' : 'rgba(255, 232, 178, 0.75)';
        ctx.font = 'bold 7.5px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(`${stepNum}K`, Math.cos(am) * 49, Math.sin(am) * 49);
      }

      // Middle Multiplier Ring (2X, 3X, 5X)
      const mults = [
        { val: 2, label: '2X', a0: -Math.PI / 2, a1: -Math.PI / 2 + (Math.PI * 2) / 3 },
        { val: 3, label: '3X', a0: -Math.PI / 2 + (Math.PI * 2) / 3, a1: -Math.PI / 2 + (Math.PI * 4) / 3 },
        { val: 5, label: '5X', a0: -Math.PI / 2 + (Math.PI * 4) / 3, a1: -Math.PI / 2 + Math.PI * 2 }
      ];
      for (const m of mults) {
        const lit = !state.tilted && state.bonusMultiplier >= m.val;
        ctx.beginPath();
        ctx.arc(0, 0, midR, m.a0, m.a1);
        ctx.arc(0, 0, innerR, m.a1, m.a0, true);
        ctx.closePath();
        ctx.fillStyle = lit ? '#ffdf5e' : 'rgba(32, 48, 66, 0.9)';
        ctx.fill();
        ctx.strokeStyle = '#f2c96b';
        ctx.lineWidth = 1.3;
        ctx.stroke();
        const am = (m.a0 + m.a1) / 2;
        ctx.fillStyle = lit ? '#2b0b04' : '#ffe588';
        ctx.font = 'bold 8.5px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(m.label, Math.cos(am) * 26, Math.sin(am) * 26);
      }

      // Glowing Center Hub (SHOOT AGAIN indicator)
      const saLit = !state.tilted && state.shootAgain;
      ctx.beginPath();
      ctx.arc(0, 0, innerR, 0, Math.PI * 2);
      ctx.fillStyle = saLit ? '#42e87a' : '#ffe588';
      ctx.fill();
      ctx.strokeStyle = '#ffffff';
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.fillStyle = '#1d1208';
      ctx.font = 'bold 7px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(saLit ? 'AGAIN' : 'BONUS', 0, 0.5);
      ctx.restore();

      // Outlane Rollover Lamps (Green ▲ when Left Kickback Ejector is armed)
      for (const ol of (physics.outlanes || [])) {
        ctx.save();
        const kbLit = !state.tilted && ol.kickReady;
        ctx.fillStyle = ol.flash > 0.05 ? '#ffffff' : (kbLit ? '#42e87a' : 'rgba(200, 42, 42, 0.78)');
        ctx.strokeStyle = kbLit ? '#ffffff' : '#f5d27a';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(ol.x, ol.y, 8.0, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        if (kbLit) {
          ctx.fillStyle = '#062912';
          ctx.font = 'bold 8px Oswald, sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('▲', ol.x, ol.y + 0.5);
        }
        ctx.restore();
      }
    }
'''

ELEVATED_WIRE_RAMP_RENDER_JS = r'''
    // Elevated 2nd-Layer Chrome Wireform Ramps (drawn ABOVE playfield targets, UNDER elevated ball!)
    if (physics.wireRamps && physics.wireRamps.length > 0) {
      for (const wr of physics.wireRamps) {
        const samps = wr.samples;
        if (!samps || samps.length < 2) continue;
        const railHalf = 10.5;
        const leftPts = [];
        const rightPts = [];

        for (let i = 0; i < samps.length; i++) {
          const prev = samps[Math.max(0, i - 1)];
          const next = samps[Math.min(samps.length - 1, i + 1)];
          const tx = next.x - prev.x;
          const ty = next.y - prev.y;
          const tLen = Math.hypot(tx, ty) || 1;
          const nx = -ty / tLen;
          const ny = tx / tLen;
          leftPts.push({ x: samps[i].x + nx * railHalf, y: samps[i].y + ny * railHalf });
          rightPts.push({ x: samps[i].x - nx * railHalf, y: samps[i].y - ny * railHalf });
        }

        ctx.save();
        // 1. Soft elevated drop shadow on the playfield deck below
        ctx.strokeStyle = 'rgba(0, 0, 0, 0.34)';
        ctx.lineWidth = 22;
        ctx.lineCap = 'round';
        ctx.lineJoin = 'round';
        ctx.beginPath();
        ctx.moveTo(samps[0].x + 5, samps[0].y + 8);
        for (let i = 1; i < samps.length; i++) ctx.lineTo(samps[i].x + 5, samps[i].y + 8);
        ctx.stroke();

        // 2. Wireform metallic cross-rungs every ~16px along the track
        ctx.strokeStyle = wr.flash > 0.1 ? '#fff4b8' : 'rgba(210, 224, 238, 0.78)';
        ctx.lineWidth = 1.6;
        let lastRungD = -10;
        for (let i = 0; i < samps.length; i++) {
          if (samps[i].d - lastRungD >= 16) {
            lastRungD = samps[i].d;
            ctx.beginPath();
            ctx.moveTo(leftPts[i].x, leftPts[i].y);
            ctx.lineTo(rightPts[i].x, rightPts[i].y);
            ctx.stroke();
          }
        }

        // 3. Twin parallel chrome guide rails (outer dark steel edge + bright chrome core)
        for (const rail of [leftPts, rightPts]) {
          ctx.strokeStyle = '#2b3642';
          ctx.lineWidth = 4.0;
          ctx.lineCap = 'round';
          ctx.lineJoin = 'round';
          ctx.beginPath();
          ctx.moveTo(rail[0].x, rail[0].y);
          for (let i = 1; i < rail.length; i++) ctx.lineTo(rail[i].x, rail[i].y);
          ctx.stroke();

          ctx.strokeStyle = wr.flash > 0.1 ? '#ffffff' : '#e8f1f8';
          ctx.lineWidth = 2.1;
          ctx.beginPath();
          ctx.moveTo(rail[0].x, rail[0].y);
          for (let i = 1; i < rail.length; i++) ctx.lineTo(rail[i].x, rail[i].y);
          ctx.stroke();
        }

        // 4. Illuminated ramp mouth gate arch at entry
        ctx.strokeStyle = wr.flash > 0.1 ? '#ffffff' : '#ffcf54';
        ctx.lineWidth = 2.6;
        ctx.beginPath();
        ctx.moveTo(leftPts[0].x, leftPts[0].y);
        ctx.lineTo(rightPts[0].x, rightPts[0].y);
        ctx.stroke();
        ctx.restore();
      }
    }

    // If ball is currently riding an elevated wireform ramp, draw it ABOVE the rails with 3D height!
    if (physics.ball.active && physics.ball.onRamp) {
      ctx.save();
      ctx.fillStyle = 'rgba(0, 0, 0, 0.38)';
      ctx.beginPath();
      ctx.arc(physics.ball.x + 6, physics.ball.y + 9, g.BALL_R * 1.08, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
      drawSteelBall(physics.ball.x, physics.ball.y, g.BALL_R * 1.14);
    }
'''


def patch_renderer_js() -> None:
    """Add Galactic Ramp artwork, Bonus Wheel, Elevated Wireform Ramp, and sleeker donut screw."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Add drawGalacticRampArtwork(g)
    if "function drawGalacticRampArtwork" not in code:
        code = code.replace(
            "  function buildStaticCache()",
            GALACTIC_ARTWORK_FN.lstrip("\n") + "\n  function buildStaticCache()",
            1,
        )
        code = code.replace(
            "} else if (table.artStyle === 'arcade') {",
            "} else if (table.artStyle === 'galacticRamp') {\n      drawGalacticRampArtwork(g);\n    } else if (table.artStyle === 'arcade') {",
            1,
        )
        print("  [OK] Added drawGalacticRampArtwork() to renderer.js")

    # 2. Add Glowing Center Galactic Bonus Wheel right before popBumpers
    if "table.artStyle === 'galacticRamp'" not in code.split("for (const pb of physics.popBumpers)")[0]:
        code = code.replace(
            "    for (const pb of physics.popBumpers)",
            GALACTIC_WHEEL_DYNAMIC_JS.lstrip("\n") + "\n    for (const pb of physics.popBumpers)",
            1,
        )
        print("  [OK] Added glowing Center Galactic Bonus Wheel renderer to renderer.js")

    # 3. Draw elevated wireform ramps OVER playfield + ground ball, and elevated ball OVER wireform ramp
    if "physics.wireRamps && physics.wireRamps.length > 0" not in code:
        old_ball_draw = """    if (physics.ball.active) {
      drawSteelBall(physics.ball.x, physics.ball.y, g.BALL_R);
    }"""
        new_ball_draw = (
            "    if (physics.ball.active && !physics.ball.onRamp) {\n"
            "      drawSteelBall(physics.ball.x, physics.ball.y, g.BALL_R);\n"
            "    }\n"
            + ELEVATED_WIRE_RAMP_RENDER_JS
        )
        if old_ball_draw in code:
            code = code.replace(old_ball_draw, new_ball_draw, 1)
            print("  [OK] Added 2nd-layer Elevated Wireform Ramp & 3D ball rendering to renderer.js")
        else:
            print("  [WARN] Could not locate active ball draw block in renderer.js", file=sys.stderr)

    # 4. Make the upper-left sideways rubber donut screw much subtler (recessed side-profile look)
    code = code.replace(
        "ctx.arc(0, donutY, 3.2, 0, Math.PI * 2);",
        "ctx.arc(0, donutY, 1.9, 0, Math.PI * 2);",
    )
    code = code.replace(
        "ctx.moveTo(-2.3, 0);\n    ctx.lineTo(2.3, 0);",
        "ctx.moveTo(-1.3, 0);\n    ctx.lineTo(1.3, 0);",
    )

    write_text(rel, code)


def patch_main_js() -> None:
    """Handle 'ramp' scoring events in main.js."""
    rel = "js/main.js"
    code = read_text(rel)

    if "ev.type === 'ramp'" not in code:
        ramp_case = """  } else if (ev.type === 'ramp') {
    addPinballScore(ev.points);
    advancePinballBonus(2);
    audio.playWinChime();
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, 'WARP RAMP! +2,500', '#7df9ff', 16);
    backglass.setStatus(`🚀 WARP RAMP SHOT! +${ev.points.toLocaleString()} PTS & +2,000 BONUS!`);"""
        code = code.replace(
            "  } else if (ev.type === 'spinner') {",
            ramp_case + "\n  } else if (ev.type === 'spinner') {",
            1,
        )
        print("  [OK] Added WARP RAMP scoring & popup handler in main.js")
    else:
        print("  [OK] main.js already handles 'ramp' events")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.0 — GALACTIC RAMP Table (Elevated Wireform Ramp, 3rd Flipper & Bonus Wheel)...")
    write_text("tables/galactic-ramp-1982/config.js", TABLE_GALACTIC_RAMP)
    patch_registry_js()
    patch_index_html()
    patch_physics_js()
    patch_renderer_js()
    patch_main_js()

    print("\n✅ Updated to v3.6.0! Now run:")
    print('  ./Deploy.sh push "v3.6.0: Add Galactic Ramp table with elevated wireform ramp, 3rd flipper & bonus wheel"')


if __name__ == "__main__":
    main()