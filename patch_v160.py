#!/usr/bin/env python3
"""
v1.6.0 Patcher for BingoPinball (Modular www/ version).

Adds:
  1. 4th playable machine: BALLY 1962 — FLIPPER SQUARES (flipper-squares-1962)
     * Working Left & Right mechanical flippers + center OUTHOLE.
     * Four 2x2 clockwise-rotating corner squares (A, B, C, D) around the
       fixed center cross with #16 always dead center.
     * New 1962 Royal Velvet, Ruby & Gold playfield and backglass artwork.
  2. Adds a "Design & 1960s Operator Credit" plaque in the Help / Instruction
     Card modal acknowledging the real-world operator input behind the game.
  3. Bumps version badge & cache-busting to v1.6.0.

Usage:
  python3 patch_v160.py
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
# 1. NEW TABLE CONFIG: BALLY 1962 FLIPPER SQUARES (Flippers + Magic Squares A-D)
# =============================================================================
TABLE_FLIPPER_SQUARES = r"""
import flipperBingo1961 from '../flipper-bingo-1961/config.js';

export default {
  id: 'flipper-squares-1962',
  name: 'FLIPPER SQUARES',
  manufacturer: 'BALLY 1962',
  artStyle: 'vegas',
  description: 'Working Left & Right mechanical flippers paired with 4 clockwise-rotating corner squares (A, B, C, D) around fixed #16!',

  theme: {
    glassBg: 'linear-gradient(180deg, #3b124d 0%, #5a1b6e 38%, #3f1352 72%, #22092e 100%)',
    marqueeBg: 'linear-gradient(180deg, #b81f48 0%, #821230 55%, #52091d 100%)'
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
    flippers: true,
    starSpots: [25, 10],
    extraBallsMax: 3
  },

  // Reuses the proven 1961 Flipper Bingo playfield geometry, flippers & outhole
  geometry: {
    ...flipperBingo1961.geometry,
    apronCards: [
      {
        id: 'magic', x: 26, y: 654, w: 132, h: 88,
        title: 'FLIPPER SQUARES • 1962',
        lines: ['USE L & R FLIPPERS TO', 'AIM FOR 1-25 HOLES &', 'ROTATE SQUARES A-D', 'AROUND FIXED #16!'],
        cta: 'CLICK CARD FOR RULES', accent: '#6d1b85'
      },
      {
        id: 'stars', x: 270, y: 654, w: 132, h: 88,
        title: 'STAR SPOTS & OUTHOLE',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10.', 'DON\'T DRAIN BETWEEN', 'THE FLIPPERS!'],
        cta: 'CLICK CARD FOR RULES', accent: '#9e1938'
      }
    ]
  }
};
"""

# =============================================================================
# 2. UPDATED TABLE REGISTRY (All 4 Vintage Tables)
# =============================================================================
TABLE_REGISTRY = r"""
import magicLines1955 from './magic-lines-1955/config.js';
import magicSquares1957 from './magic-squares-1957/config.js';
import flipperBingo1961 from './flipper-bingo-1961/config.js';
import flipperSquares1962 from './flipper-squares-1962/config.js';

export const TABLES = [
  magicLines1955,
  magicSquares1957,
  flipperBingo1961,
  flipperSquares1962
];

export const DEFAULT_TABLE_ID = 'magic-lines-1955';

export function getTableById(id) {
  return TABLES.find(t => t.id === id) || TABLES[0];
}
"""

# =============================================================================
# 3. UPDATED RENDERER (Adds 'vegas' Royal Velvet & Gold Artwork for 1962 Table)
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

  function drawVegasArtwork(g) {
    // 1962 Flipper Squares: Royal Plum, Ruby & Champagne Gold Showtime Art
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 200);
    skyGrad.addColorStop(0, '#240933');
    skyGrad.addColorStop(0.55, '#54186b');
    skyGrad.addColorStop(1, '#cf3e5e');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 205);

    sctx.save();
    sctx.translate(214, 152);
    for (let i = 0; i < 20; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 224, 140, 0.16)' : 'rgba(22, 6, 32, 0.22)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 260, (i * Math.PI) / 10, ((i + 1) * Math.PI) / 10);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Art-Deco Champagne Marquee Arches at Top
    sctx.save();
    sctx.strokeStyle = 'rgba(255, 228, 148, 0.5)';
    sctx.lineWidth = 2.4;
    for (let i = 0; i < 3; i++) {
      sctx.beginPath();
      sctx.arc(214, 165, 118 + i * 24, Math.PI * 1.12, Math.PI * 1.88);
      sctx.stroke();
    }
    sctx.restore();

    // Main Playfield Body Gradient (Ruby -> Royal Velvet -> Warm Champagne Deck)
    const bodyGrad = sctx.createLinearGradient(0, 185, 0, 695);
    bodyGrad.addColorStop(0, '#b8254d');
    bodyGrad.addColorStop(0.09, '#4c1863');
    bodyGrad.addColorStop(0.56, '#39124d');
    bodyGrad.addColorStop(0.66, '#de933c');
    bodyGrad.addColorStop(1, '#f7dc88');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 185, g.PF_W, 520);

    // Subtle Gold Harlequin Diamonds in Upper-Mid Section
    sctx.save();
    sctx.strokeStyle = 'rgba(255, 224, 140, 0.14)';
    sctx.lineWidth = 1.4;
    for (let x = 44; x <= 388; x += 48) {
      for (let y = 228; y <= 380; y += 46) {
        sctx.beginPath();
        sctx.moveTo(x, y - 13);
        sctx.lineTo(x + 13, y);
        sctx.lineTo(x, y + 13);
        sctx.lineTo(x - 13, y);
        sctx.closePath();
        sctx.stroke();
      }
    }
    sctx.restore();

    // Lower Flipper Arena Spotlight Rays
    sctx.save();
    sctx.translate(214, 665);
    for (let i = 0; i < 16; i++) {
      sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 250, 220, 0.25)' : 'rgba(130, 42, 74, 0.10)';
      sctx.beginPath();
      sctx.moveTo(0, 0);
      sctx.arc(0, 0, 240, Math.PI + (i * Math.PI) / 16, Math.PI + ((i + 1) * Math.PI) / 16);
      sctx.closePath();
      sctx.fill();
    }
    sctx.restore();

    // Gold-Trimmed Ruby Ribbon across Mid-Playfield
    sctx.save();
    sctx.fillStyle = '#99123a';
    sctx.beginPath();
    sctx.moveTo(20, 384);
    sctx.quadraticCurveTo(214, 412, 408, 384);
    sctx.lineTo(408, 404);
    sctx.quadraticCurveTo(214, 432, 20, 404);
    sctx.closePath();
    sctx.fill();
    sctx.strokeStyle = '#ffe285';
    sctx.lineWidth = 1.6;
    sctx.stroke();

    sctx.fillStyle = '#fff5c2';
    for (let i = 0; i < 9; i++) {
      const t = (i + 0.5) / 9;
      const sx = 28 + t * 372;
      const sy = 394 + Math.sin(t * Math.PI) * 14;
      drawStarOn(sctx, sx, sy, 4, 5.5, 2.2);
      sctx.fill();
    }
    sctx.restore();

    // Center Flipper Aiming Chevron
    sctx.save();
    sctx.fillStyle = 'rgba(125, 18, 56, 0.28)';
    sctx.beginPath();
    sctx.moveTo(214, 558);
    sctx.lineTo(198, 588);
    sctx.lineTo(230, 588);
    sctx.closePath();
    sctx.fill();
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

    const bodyGrad = sctx.createLinearGradient(0, 185, 0, 690);
    bodyGrad.addColorStop(0, '#c7521e');
    bodyGrad.addColorStop(0.08, '#176652');
    bodyGrad.addColorStop(0.56, '#125444');
    bodyGrad.addColorStop(0.65, '#e8a838');
    bodyGrad.addColorStop(1, '#f2d479');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 185, g.PF_W, 520);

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
    } else if (table.artStyle === 'vegas') {
      drawVegasArtwork(g);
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
      ctx.strokeText('HIT WHEN LIT', st.x, st.y - 34);
      ctx.fillStyle = '#24140a';
      ctx.fillText('HIT WHEN LIT', st.x, st.y - 34);
      ctx.font = 'bold 11px Oswald, sans-serif';
      ctx.strokeText(st.label, st.x, st.y - 22);
      ctx.fillStyle = '#b81d18';
      ctx.fillText(st.label, st.x, st.y - 22);
      ctx.restore();
    }

    for (const fl of physics.flippers) {
      drawFlipper(fl);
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
# 4. UPDATED INDEX.HTML (v1.6.0 + Creator & Operator Credit Plaque in Help)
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
  <link rel="stylesheet" href="./css/cabinet.css?v=1.6.0" />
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
              v1.6.0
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

      <!-- Dedicated Flipper Bar (Auto-shown on Flipper tables) -->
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

  <!-- MODAL 3: VINTAGE MACHINE MECHANICS, RULES & CREDITS -->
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
          <p class="mt-1">Press <strong>BET / ADVANCE (1 CR)</strong> before shooting your first ball to raise <strong>Odds (1X–5X)</strong>, light <strong>MAGIC LINES / MAGIC SQUARES</strong>, and light <strong>★ SPOTS 25</strong> / <strong>★ SPOTS 10</strong>. All winning 3-, 4-, and 5-in-a-line combinations add up cumulatively—even on shared numbers!</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">2. FLIPPER TABLES (1961 &amp; 1962)</h3>
          <p class="mt-1">On <strong>Flipper Bingo (1961)</strong> and <strong>Flipper Squares (1962)</strong>, use <strong>LEFT FLIP (Z / Left Shift)</strong> and <strong>RIGHT FLIP (/ / Right Shift)</strong>—or tap left/right on the playfield—to bat the ball back into the 1–25 holes! Hold a flipper up to cradle and aim, and keep the ball out of the center <strong>OUTHOLE</strong>.</p>
        </div>
        <div id="ruleSectionStars" class="p-3 rounded-lg bg-red-50 border-2 border-[#b81d18]/40">
          <h3 class="font-oswald font-bold text-base text-[#b81d18] tracking-wide">3. WHAT "★ SPOTS 25" &amp; "★ SPOTS 10" DO</h3>
          <p class="mt-1">When lit from betting, rolling a ball over a glowing star immediately lights #25 or #10 on your Bingo Card for free—while the ball keeps rolling into another hole!</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">4. OPERATOR TEST MODE (🔧 TEST)</h3>
          <p class="mt-1">Press <strong>🔧 TEST</strong> in the marquee to take the playfield glass off: click any empty hole to drop a ball, click an occupied hole to pick up and move it, and test payouts anytime!</p>
        </div>

        <!-- Vintage Brass Creator & Operator Credit Plaque -->
        <div class="p-3.5 rounded-lg bg-gradient-to-b from-[#2b1509] to-[#1a0c04] text-amber-100 border-2 border-[#d4a64a] shadow-inner">
          <div class="font-oswald text-[11px] tracking-widest text-amber-300 uppercase">
            ★ DESIGN &amp; 1960s OPERATOR CREDIT ★
          </div>
          <p class="mt-1 text-xs leading-relaxed text-amber-50/95">
            Conceived, directed, and tuned by <strong>Mario Lav (Canada)</strong>—drawing on firsthand memories of playing and owning classic 1950s/60s electromechanical Bingo Pinball machines—built in collaboration with Gemini AI. Authentic cumulative line scoring, adjustable screw-tension rubber stopper physics, calibrated skill-shot plunger, Magic Squares A–D around fixed #16, and Glass-Off operator testing were all designed from real-world machine experience.
          </p>
        </div>
      </div>

      <div class="mt-4 flex justify-end">
        <button id="doneHelpBtn" class="retro-btn px-5 py-2 text-xs bg-gradient-to-b from-[#a82620] to-[#781410] text-amber-50 border border-amber-200">
          GOT IT — BACK TO TABLE
        </button>
      </div>
    </div>
  </div>

  <script type="module" src="./js/main.js?v=1.6.0"></script>
</body>
</html>
"""


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v1.6.0 (Adding Bally 1962 Flipper Squares & Design Credits)...")
    write_file("tables/flipper-squares-1962/config.js", TABLE_FLIPPER_SQUARES)
    write_file("tables/registry.js", TABLE_REGISTRY)
    write_file("js/engine/renderer.js", RENDERER_JS)
    write_file("index.html", INDEX_HTML)

    print("\n✅ Updated to v1.6.0! Now run:")
    print('  ./Deploy.sh push "v1.6.0: Add Bally 1962 Flipper Squares table and design credits"')


if __name__ == "__main__":
    main()