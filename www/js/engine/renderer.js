import { drawSpringRail, springLog } from './springRail.js';

export function createPlayfieldRenderer(canvas, wrapper, state, physics) {
  const ctx = canvas.getContext('2d');
  const staticCanvas = document.createElement('canvas');
  const sctx = staticCanvas.getContext('2d');
  const STATIC_SCALE = 2;
  const STATIC_TOP_PAD = 32;

  let table = null;
  let customPlayfieldImg = null;
  let svgBgImg = null;
  let lastSvgBgStr = null;
  let pointerPos = { x: -999, y: -999 };
  let hoveredHoleNum = null;
  const fxPopups = [];
  const fxSparks = [];

  function spawnFx(x, y, text, color = '#ffe56b', sparks = 8) {
    if (text) fxPopups.push({ x, y: y - 6, text, color, life: 1.0 });
    for (let i = 0; i < sparks; i++) {
      const a = Math.random() * Math.PI * 2;
      const spd = 1.2 + Math.random() * 2.8;
      fxSparks.push({ x, y, vx: Math.cos(a) * spd, vy: Math.sin(a) * spd, color, life: 0.7 + Math.random() * 0.4 });
    }
  }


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


  function drawRoyalTigerArtwork(g) {
    // 1977 Bally Mata Hari-Inspired Crimson, Obsidian & Gold Art-Deco Playfield
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 210);
    skyGrad.addColorStop(0, '#1a060c');
    skyGrad.addColorStop(0.55, '#5e0e1e');
    skyGrad.addColorStop(1, '#b82520');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 215);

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

    const bodyGrad = sctx.createLinearGradient(0, 200, 0, 704);
    bodyGrad.addColorStop(0, '#240812');
    bodyGrad.addColorStop(0.32, '#4a0c1b');
    bodyGrad.addColorStop(0.62, '#8c1622');
    bodyGrad.addColorStop(0.84, '#d98a2b');
    bodyGrad.addColorStop(1, '#f5d984');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 200, g.PF_W, g.PF_H - 200);

    // Ornate Gold Art-Deco Medallion Frame around Center Bonus Ladder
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

    sctx.save();
    sctx.fillStyle = 'rgba(255, 224, 122, 0.88)';
    sctx.font = 'bold 9px Oswald, sans-serif';
    sctx.textAlign = 'center';
    sctx.fillText('SPINNER', 56, 200);
    // Dynamic saucer label rendered in draw()
    sctx.fillText('1,000', 40, 520);
    sctx.fillText('1,000', 388, 520);
    sctx.restore();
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
    sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);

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
    sctx.fillRect(0, 188, g.PF_W, g.PF_H - 188);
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
    sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);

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

    function drawCustomThemeArtwork(g, th) {
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 210);
    skyGrad.addColorStop(0, th.skyTop || '#12082e');
    skyGrad.addColorStop(0.55, th.skyMid || '#2b1366');
    skyGrad.addColorStop(1, th.skyBot || '#8c225c');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 215);

    const bodyGrad = sctx.createLinearGradient(0, 200, 0, 704);
    bodyGrad.addColorStop(0, th.bodyTop || '#160936');
    bodyGrad.addColorStop(0.45, th.bodyMid || '#2e1163');
    bodyGrad.addColorStop(1, th.bodyBot || '#e85d75');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 200, g.PF_W, g.PF_H - 200);

    sctx.save();
    if (th.pattern === 'sunburst') {
      sctx.translate(214, 240);
      for (let i = 0; i < 22; i++) {
        sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 255, 255, 0.09)' : 'rgba(0, 0, 0, 0.14)';
        sctx.beginPath();
        sctx.moveTo(0, 0);
        sctx.arc(0, 0, 420, (i * Math.PI) / 11, ((i + 1) * Math.PI) / 11);
        sctx.closePath();
        sctx.fill();
      }
    } else if (th.pattern === 'rings') {
      for (let r = 45; r <= 340; r += 36) {
        sctx.strokeStyle = 'rgba(255, 255, 255, 0.11)';
        sctx.lineWidth = 4;
        sctx.beginPath();
        sctx.arc(214, 340, r, 0, Math.PI * 2);
        sctx.stroke();
      }
    } else if (th.pattern === 'diamonds') {
      sctx.strokeStyle = 'rgba(255, 255, 255, 0.12)';
      sctx.lineWidth = 1.6;
      for (let x = 36; x <= 400; x += 42) {
        for (let y = 80; y <= 660; y += 42) {
          sctx.beginPath();
          sctx.moveTo(x, y - 15);
          sctx.lineTo(x + 15, y);
          sctx.lineTo(x, y + 15);
          sctx.lineTo(x - 15, y);
          sctx.closePath();
          sctx.stroke();
        }
      }
    } else if (th.pattern === 'chevrons') {
      sctx.strokeStyle = 'rgba(255, 255, 255, 0.13)';
      sctx.lineWidth = 4;
      for (let y = 70; y <= 650; y += 46) {
        sctx.beginPath();
        sctx.moveTo(30, y + 26);
        sctx.lineTo(214, y);
        sctx.lineTo(398, y + 26);
        sctx.stroke();
      }
    } else {
      // Starfield
      for (let i = 0; i < 42; i++) {
        const sx = 34 + ((i * 89) % 360);
        const sy = 34 + ((i * 137) % 620);
        const sr = (i % 3 === 0) ? 5.5 : 3.2;
        sctx.fillStyle = i % 2 === 0 ? (th.accent || '#ffe588') : 'rgba(255,255,255,0.45)';
        drawStarOn(sctx, sx, sy, 5, sr, sr * 0.45);
        sctx.fill();
      }
    }
    sctx.restore();

    // Accent Ribbon Arch across mid-playfield
    sctx.save();
    sctx.fillStyle = th.ribbon || '#8f1636';
    sctx.globalAlpha = 0.72;
    sctx.beginPath();
    sctx.moveTo(20, 408);
    sctx.quadraticCurveTo(214, 442, 408, 408);
    sctx.lineTo(408, 428);
    sctx.quadraticCurveTo(214, 462, 20, 428);
    sctx.closePath();
    sctx.fill();
    sctx.globalAlpha = 1;
    sctx.strokeStyle = th.accent || '#ffe588';
    sctx.lineWidth = 1.8;
    sctx.stroke();
    sctx.restore();
  }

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

  // Declarative JSON Vector Background Art Renderer (draws rich layered playfield art from JSON)
  function drawVectorBgJson(g, vbg) {
    if (!vbg || typeof vbg !== 'object') return;
    const bgGrad = sctx.createLinearGradient(0, 0, 0, g.PF_H);
    const stops = Array.isArray(vbg.bgGradient) && vbg.bgGradient.length >= 2
      ? vbg.bgGradient
      : [[0, '#101d28'], [1, '#182b3a']];
    for (const [pos, col] of stops) {
      bgGrad.addColorStop(Math.max(0, Math.min(1, Number(pos) || 0)), String(col || '#111'));
    }
    sctx.fillStyle = bgGrad;
    sctx.fillRect(0, 0, g.PF_W, g.PF_H);

    for (const sh of (vbg.shapes || [])) {
      if (!sh || !sh.type) continue;
      sctx.save();
      if (typeof sh.alpha === 'number') sctx.globalAlpha = sh.alpha;

      if (sh.type === 'sunburst') {
        const cx = sh.cx ?? 214, cy = sh.cy ?? 380, r = Math.max(sh.r ?? 560, 560);
        const rays = Math.max(4, sh.rays || 18);
        sctx.translate(cx, cy);
        for (let i = 0; i < rays; i++) {
          sctx.fillStyle = i % 2 === 0 ? (sh.colorA || 'rgba(255,240,180,0.14)') : (sh.colorB || 'rgba(0,0,0,0.08)');
          sctx.beginPath();
          sctx.moveTo(0, 0);
          sctx.arc(0, 0, r, (i * Math.PI * 2) / rays, ((i + 1) * Math.PI * 2) / rays);
          sctx.closePath();
          sctx.fill();
        }
      } else if (sh.type === 'radial') {
        const cx = sh.cx ?? 214, cy = sh.cy ?? 240, r = sh.r ?? 90;
        const rg = sctx.createRadialGradient(cx, cy, sh.innerR ?? 6, cx, cy, r);
        for (const [p, c] of (sh.stops || [[0, 'rgba(255,230,120,0.35)'], [1, 'rgba(0,0,0,0)']])) {
          rg.addColorStop(p, c);
        }
        sctx.fillStyle = rg;
        sctx.beginPath();
        sctx.arc(cx, cy, r, 0, Math.PI * 2);
        sctx.fill();
      } else if (sh.type === 'circle') {
        sctx.beginPath();
        sctx.arc(sh.x ?? 214, sh.y ?? 300, sh.r ?? 20, 0, Math.PI * 2);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'ellipse') {
        sctx.translate(sh.x ?? 214, sh.y ?? 300);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.beginPath();
        sctx.ellipse(0, 0, sh.rx ?? 30, sh.ry ?? 16, 0, 0, Math.PI * 2);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'rect') {
        sctx.translate(sh.x ?? 100, sh.y ?? 100);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.beginPath();
        sctx.roundRect(-(sh.w ?? 40) / 2, -(sh.h ?? 20) / 2, sh.w ?? 40, sh.h ?? 20, sh.r ?? 4);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'polygon' && Array.isArray(sh.pts) && sh.pts.length >= 2) {
        sctx.beginPath();
        sctx.moveTo(sh.pts[0][0], sh.pts[0][1]);
        for (let i = 1; i < sh.pts.length; i++) sctx.lineTo(sh.pts[i][0], sh.pts[i][1]);
        if (sh.close !== false) sctx.closePath();
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 2; sctx.stroke(); }
      } else if (sh.type === 'arc') {
        sctx.strokeStyle = sh.stroke || '#ffe588';
        sctx.lineWidth = sh.lineWidth ?? 8;
        sctx.lineCap = 'round';
        sctx.beginPath();
        sctx.arc(sh.cx ?? 214, sh.cy ?? 240, sh.r ?? 100, sh.start ?? -1, sh.end ?? 1, Boolean(sh.ccw));
        sctx.stroke();
      } else if (sh.type === 'star') {
        drawStarOn(sctx, sh.x ?? 214, sh.y ?? 200, sh.spikes ?? 5, sh.outerR ?? 12, sh.innerR ?? 5);
        if (sh.fill) { sctx.fillStyle = sh.fill; sctx.fill(); }
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = sh.lineWidth ?? 1.5; sctx.stroke(); }
      } else if (sh.type === 'stars' && Array.isArray(sh.pts)) {
        sctx.fillStyle = sh.fill || '#fff3b0';
        for (const p of sh.pts) {
          drawStarOn(sctx, p[0], p[1], 5, p[2] || 5, (p[2] || 5) * 0.44);
          sctx.fill();
        }
      } else if (sh.type === 'chevrons') {
        const count = sh.count ?? 4;
        const step = sh.step ?? 14;
        sctx.translate(sh.x ?? 214, sh.y ?? 300);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.fillStyle = sh.fill || '#f4a261';
        for (let i = 0; i < count; i++) {
          const cy = -i * step;
          sctx.beginPath();
          sctx.moveTo(0, cy - 8); sctx.lineTo(12, cy + 4); sctx.lineTo(0, cy); sctx.lineTo(-12, cy + 4);
          sctx.closePath();
          sctx.fill();
        }
      } else if (sh.type === 'arrow') {
        const sc = sh.scale ?? 1;
        sctx.translate(sh.x ?? 214, sh.y ?? 400);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.scale(sc, sc);
        sctx.fillStyle = sh.fill || '#48d6f0';
        sctx.strokeStyle = sh.stroke || '#0d1b26';
        sctx.lineWidth = 1.6;
        sctx.beginPath();
        sctx.moveTo(0, -18); sctx.lineTo(13, 0); sctx.lineTo(5, 0); sctx.lineTo(5, 16);
        sctx.lineTo(-5, 16); sctx.lineTo(-5, 0); sctx.lineTo(-13, 0);
        sctx.closePath();
        sctx.fill();
        sctx.stroke();
      } else if (sh.type === 'planet') {
        sctx.translate(sh.x ?? 100, sh.y ?? 400);
        sctx.rotate(sh.rot ?? -0.35);
        const r = sh.r ?? 16;
        sctx.strokeStyle = sh.ringColor || '#f4a261';
        sctx.lineWidth = 3.2;
        sctx.beginPath();
        sctx.ellipse(0, 0, r * 1.9, r * 0.55, 0, 0, Math.PI * 2);
        sctx.stroke();
        const pg = sctx.createRadialGradient(-r * 0.3, -r * 0.3, 2, 0, 0, r);
        pg.addColorStop(0, sh.colorA || '#ffd166');
        pg.addColorStop(1, sh.colorB || '#c73232');
        sctx.fillStyle = pg;
        sctx.beginPath();
        sctx.arc(0, 0, r, 0, Math.PI * 2);
        sctx.fill();
        sctx.strokeStyle = '#fff0b3';
        sctx.lineWidth = 1.8;
        sctx.beginPath();
        sctx.ellipse(0, 0, r * 1.9, r * 0.55, 0, 0.18, Math.PI - 0.18);
        sctx.stroke();
      } else if (sh.type === 'rocket') {
        const sc = sh.scale ?? 1;
        sctx.translate(sh.x ?? 214, sh.y ?? 420);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.scale(sc, sc);
        sctx.fillStyle = '#ffbe3b';
        sctx.beginPath(); sctx.moveTo(-6, 20); sctx.lineTo(0, 38); sctx.lineTo(6, 20); sctx.closePath(); sctx.fill();
        sctx.fillStyle = sh.finColor || '#c73232';
        sctx.beginPath();
        sctx.moveTo(-10, 6); sctx.lineTo(-20, 22); sctx.lineTo(-8, 18); sctx.closePath();
        sctx.moveTo(10, 6); sctx.lineTo(20, 22); sctx.lineTo(8, 18); sctx.closePath();
        sctx.fill();
        sctx.fillStyle = sh.bodyColor || '#f4f1de';
        sctx.strokeStyle = '#1f2933';
        sctx.lineWidth = 1.5;
        sctx.beginPath(); sctx.ellipse(0, 0, 11, 22, 0, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
        sctx.fillStyle = sh.finColor || '#c73232';
        sctx.beginPath(); sctx.arc(0, -13, 8.2, Math.PI, 0, false); sctx.lineTo(0, -25); sctx.closePath(); sctx.fill();
        sctx.fillStyle = sh.windowColor || '#48d6f0';
        sctx.beginPath(); sctx.arc(0, -2, 4.8, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
      } else if (sh.type === 'goldStack') {
        sctx.translate(sh.x ?? 95, sh.y ?? 455);
        if (sh.rot) sctx.rotate(sh.rot);
        const bars = [[0, 12], [-18, 12], [-9, 0], [9, 0], [0, -12]];
        for (const [bx, by] of bars) {
          const gg = sctx.createLinearGradient(bx - 12, by - 6, bx + 12, by + 6);
          gg.addColorStop(0, '#fff4a3');
          gg.addColorStop(0.5, '#f2bc2e');
          gg.addColorStop(1, '#a66e0c');
          sctx.fillStyle = gg;
          sctx.strokeStyle = '#5c3904';
          sctx.lineWidth = 1.2;
          sctx.beginPath();
          sctx.moveTo(bx - 12, by + 5); sctx.lineTo(bx - 8, by - 5);
          sctx.lineTo(bx + 8, by - 5); sctx.lineTo(bx + 12, by + 5);
          sctx.closePath();
          sctx.fill(); sctx.stroke();
        }
      } else if (sh.type === 'vaultDial') {
        const cx = sh.x ?? 214, cy = sh.y ?? 445, r = sh.r ?? 64;
        sctx.translate(cx, cy);
        sctx.fillStyle = '#243442';
        sctx.strokeStyle = '#f2cf78';
        sctx.lineWidth = 3;
        sctx.beginPath(); sctx.arc(0, 0, r, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
        for (let i = 0; i < 16; i++) {
          const a = (i * Math.PI * 2) / 16;
          sctx.strokeStyle = i % 2 === 0 ? '#ffcf54' : '#7b8c9e';
          sctx.lineWidth = 2;
          sctx.beginPath();
          sctx.moveTo(Math.cos(a) * (r * 0.56), Math.sin(a) * (r * 0.56));
          sctx.lineTo(Math.cos(a) * (r * 0.92), Math.sin(a) * (r * 0.92));
          sctx.stroke();
        }
        const hub = sctx.createRadialGradient(-6, -6, 4, 0, 0, r * 0.52);
        hub.addColorStop(0, '#eef4f8'); hub.addColorStop(0.6, '#8b99a6'); hub.addColorStop(1, '#343d46');
        sctx.fillStyle = hub;
        sctx.beginPath(); sctx.arc(0, 0, r * 0.52, 0, Math.PI * 2); sctx.fill(); sctx.stroke();
      } else if (sh.type === 'text') {
        sctx.translate(sh.x ?? 214, sh.y ?? 200);
        if (sh.rot) sctx.rotate(sh.rot);
        sctx.font = `bold ${sh.size ?? 14}px Oswald, sans-serif`;
        sctx.textAlign = 'center';
        sctx.textBaseline = 'middle';
        if (sh.stroke) { sctx.strokeStyle = sh.stroke; sctx.lineWidth = 3; sctx.strokeText(sh.text || '', 0, 0); }
        sctx.fillStyle = sh.fill || '#ffe588';
        sctx.fillText(sh.text || '', 0, 0);
      }

      sctx.restore();
    }
  }

  // Delegated to isolated js/engine/springRail.js
  // Delegated to isolated js/engine/springRail.js
  // Delegated to isolated js/engine/springRail.js
  function drawCoiledSpringWall(targetCtx, seg) {
    drawSpringRail(targetCtx, seg);
  }

  function buildStaticCache() {
    if (!table) return;
    if (window.__springTraceActive) springLog('RENDERER_BUILD_CACHE_START', { walls: (table.geometry?.wallSegments || []).length });
    const g = table.geometry;
    const FRAME_W = Math.max(g.PF_W, 468);
    const effLaneX = Math.max(g.LANE_X || 420, 420);
    const effGateY = Math.max(g.GATE_PIVOT_Y || 158, 192);
    const targetW = FRAME_W * STATIC_SCALE;
    const targetH = (g.PF_H + STATIC_TOP_PAD) * STATIC_SCALE;
    if (staticCanvas.width !== targetW || staticCanvas.height !== targetH) {
      staticCanvas.width = targetW;
      staticCanvas.height = targetH;
    }
    sctx.setTransform(STATIC_SCALE, 0, 0, STATIC_SCALE, 0, STATIC_TOP_PAD * STATIC_SCALE);
    sctx.clearRect(0, -STATIC_TOP_PAD, FRAME_W, g.PF_H + STATIC_TOP_PAD);

    sctx.save();
    sctx.beginPath();
    // Stop top-arch paint clip strictly at the shooter divider wall so zero artwork leaks into the corridor
    const clipRightX = effLaneX;
    const archStopAngle = -Math.acos(Math.min(1, (clipRightX - 234) / 212));
    sctx.moveTo(24, g.PF_H);
    sctx.lineTo(24, 212);
    sctx.arc(234, 212, 212, Math.PI, archStopAngle, false);
    sctx.lineTo(clipRightX, g.PF_H);
    sctx.closePath();
    sctx.clip();

    if (table.hideBgArt) {
      const cleanGrad = sctx.createLinearGradient(0, 0, 0, g.PF_H);
      cleanGrad.addColorStop(0, '#18141c');
      cleanGrad.addColorStop(0.55, '#261e26');
      cleanGrad.addColorStop(1, '#3b2b22');
      sctx.fillStyle = cleanGrad;
      sctx.fillRect(0, 0, g.PF_W, g.PF_H);
    } else if (table.vectorBg) {
      drawVectorBgJson(g, table.vectorBg);
    } else if (svgBgImg && svgBgImg.complete && svgBgImg.naturalWidth > 0) {
      sctx.drawImage(svgBgImg, 22, 0, effLaneX - 22, g.PF_H);
    } else if (table.customTheme) {
      drawCustomThemeArtwork(g, table.customTheme);
    } else if (customPlayfieldImg && customPlayfieldImg.complete && customPlayfieldImg.naturalWidth > 0) {
      sctx.drawImage(customPlayfieldImg, 22, 0, effLaneX - 22, g.PF_H);
    } else if (table.artStyle === 'royalTiger') {
      drawRoyalTigerArtwork(g);
    } else if (table.artStyle === 'pinball70s') {
      drawPinball70sArtwork(g);
    } else if (table.artStyle === 'galacticRamp') {
      drawGalacticRampArtwork(g);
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
    // Render Chrome Guide Rails & Bally SP-112A Coiled Extension Spring-Rails
    for (const seg of (g.wallSegments || physics.wallSegments)) {
      if (seg.isSpring) {
        if (window.__springTraceActive) springLog('RENDERER_DRAW_SPRING_WALL', { x1: seg.x1, y1: seg.y1, x2: seg.x2, y2: seg.y2 });
        drawSpringRail(sctx, seg);
      } else {
        sctx.beginPath();
        sctx.moveTo(seg.x1, seg.y1);
        if (typeof seg.cx === 'number' && typeof seg.cy === 'number') {
          sctx.quadraticCurveTo(seg.cx, seg.cy, seg.x2, seg.y2);
        } else {
          sctx.lineTo(seg.x2, seg.y2);
        }
        sctx.stroke();
      }
    }
    sctx.restore();

    sctx.fillStyle = '#5c3114';
    sctx.fillRect(effLaneX - 3, effGateY, 6, g.PF_H - effGateY);
    sctx.fillStyle = '#e3b859';
    sctx.fillRect(effLaneX - 1, effGateY, 2, g.PF_H - effGateY);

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
        sctx.fillStyle = '#b81d18'; // Unlit classic Bally crimson-red (lights yellow dynamically when hit!)
        sctx.beginPath();
        sctx.arc(h.x, by, 8.8, 0, Math.PI * 2);
        sctx.fill();
        sctx.strokeStyle = '#fff3d1';
        sctx.lineWidth = 1.2;
        sctx.stroke();

        sctx.fillStyle = '#fff5dc';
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
    if (table.svgBg && typeof table.svgBg === 'string' && table.svgBg.trim().startsWith('<svg')) {
      if (lastSvgBgStr !== table.svgBg) {
        lastSvgBgStr = table.svgBg;
        svgBgImg = null;
        const simg = new Image();
        simg.onload = () => {
          svgBgImg = simg;
          buildStaticCache();
        };
        simg.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(table.svgBg);
      }
    } else {
      svgBgImg = null;
      lastSvgBgStr = null;
    }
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
    const frameW = Math.max(g.PF_W || 460, 468);
    const baseScale = Math.min(canvas.width / frameW, canvas.height / totalH);
    const zMode = window.__editorZoomMode || 'off';
    if (zMode !== 'off') {
      const zoomFactor = 1.30;
      const scale = baseScale * zoomFactor;
      const focusX = 234;
      const focusY = zMode === 'bottom' ? 620 : (zMode === 'mid' ? 380 : 195);
      const offsetX = canvas.width / 2 - focusX * scale;
      const offsetY = canvas.height / 2 - focusY * scale;
      return { scale, offsetX, offsetY };
    }
    const scale = baseScale;
    const offsetX = (canvas.width - frameW * scale) / 2;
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

  // v3.9.14 Shared 3D Acrylic Cover Palette for both Slingshots & Standup Banks (unified table theme!)
  function resolve3DCoverPalette(styleId) {
    const th = table?.customTheme || null;
    const vbg = table?.vectorBg || null;
    let cTop = '#e03124', cBot = '#8f1410', rimCol = '#faf0d2', stripeCol = '#ffe36e';

    if (styleId === 'match') {
      if (th) {
        cTop = th.bodyMid || '#7c3aed';
        cBot = th.bodyTop || '#3b0764';
        rimCol = th.accent || '#fde68a';
        stripeCol = th.accent || '#fde68a';
      } else if (vbg && Array.isArray(vbg.bgGradient) && vbg.bgGradient.length >= 2) {
        cTop = vbg.bgGradient[1][1] || vbg.bgGradient[0][1] || '#2e1163';
        cBot = vbg.bgGradient[0][1] || '#120824';
        rimCol = '#ffe588';
        stripeCol = '#ffe588';
      } else if (table?.artStyle === 'galacticRamp') {
        cTop = '#1d6f8a'; cBot = '#0f2c3f'; rimCol = '#e0fbfc'; stripeCol = '#48d6f0';
      } else if (table?.artStyle === 'starlight') {
        cTop = '#2a4699'; cBot = '#121f4d'; rimCol = '#f5d27a'; stripeCol = '#fff3b0';
      } else if (table?.artStyle === 'arcade') {
        cTop = '#1a7a62'; cBot = '#0c3d30'; rimCol = '#f2cf78'; stripeCol = '#ffe875';
      } else if (table?.artStyle === 'royalTiger' || table?.artStyle === 'pinball70s') {
        cTop = '#8f1928'; cBot = '#3d0811'; rimCol = '#f2c96b'; stripeCol = '#ffe36e';
      } else {
        cTop = '#247870'; cBot = '#12423d'; rimCol = '#e5bd62'; stripeCol = '#fff2b0';
      }
    } else if (styleId === 'amber') {
      cTop = '#fbbf24'; cBot = '#b45309'; rimCol = '#fff7d6'; stripeCol = '#ffffff';
    } else if (styleId === 'cyan') {
      cTop = '#38bdf8'; cBot = '#0369a1'; rimCol = '#e0f2fe'; stripeCol = '#bae6fd';
    } else if (styleId === 'ruby') {
      cTop = '#ef4444'; cBot = '#991b1b'; rimCol = '#fee2e2'; stripeCol = '#fde68a';
    } else if (styleId === 'emerald') {
      cTop = '#34d399'; cBot = '#065f46'; rimCol = '#d1fae5'; stripeCol = '#fef08a';
    }
    return { cTop, cBot, rimCol, stripeCol };
  }

  function draw(nowMs) {
    if (!table) return;
    const g = table.geometry;
    const { scale, offsetX, offsetY } = getCanvasTransform();
    const { plungerPull, gateOpen, gateSpringAnim, leftRubberFlash, nudgeShakeX, nudgeShakeY } = physics.getRenderState();

    const topExtra = offsetY / scale;
    const bottomExtra = (canvas.height - (offsetY + g.PF_H * scale)) / scale;
    const leftExtra = offsetX / scale;
    const rightExtra = (canvas.width - (offsetX + Math.max(g.PF_W, 468) * scale)) / scale;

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
      const extLaneX = Math.max(g.LANE_X || 420, 420);
      ctx.fillRect(extLaneX - 3, g.PF_H - 2, 6, fullBot - g.PF_H + 4);
      ctx.fillStyle = '#e3b859';
      ctx.fillRect(extLaneX - 1, g.PF_H - 2, 2, fullBot - g.PF_H + 4);
    }

    const FRAME_W = Math.max(g.PF_W, 468);
    ctx.drawImage(staticCanvas, 0, -STATIC_TOP_PAD, FRAME_W, g.PF_H + STATIC_TOP_PAD);

    // Authentic Thick Side-Profile Vulcanized Rubber Bumper Following the Wood Arch Curve (v3.9.9)
    ctx.save();
    const stopperX = 33.5;
    const stopperY = 148;
    const softness = state.leftArchRubber ?? 0.90;
    const compress = leftRubberFlash * 2.0;

    // Follow the exact upper-left arch curve tangent (arch center 234, 212 -> ~17.5° clockwise)
    const inwardAngle = Math.atan2(212 - stopperY, 234 - stopperX);
    ctx.translate(stopperX, stopperY);
    ctx.rotate(inwardAngle);

    // Subtle drop shadow under the curved bracket and thick rubber bumper
    ctx.fillStyle = 'rgba(0, 0, 0, 0.36)';
    ctx.beginPath();
    ctx.roundRect(-8, -14.5, 22, 31, 6);
    ctx.fill();

    // Brushed steel backing bracket gently curved to hug the wooden arch rim
    const brkGrad = ctx.createLinearGradient(-9.5, -15.5, -1, 15.5);
    brkGrad.addColorStop(0, '#eef2f5');
    brkGrad.addColorStop(0.5, '#b8c3cc');
    brkGrad.addColorStop(1, '#737f8a');
    ctx.fillStyle = brkGrad;
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(-7.2, -15.5);
    ctx.quadraticCurveTo(-10.2, 0, -7.2, 15.5);
    ctx.lineTo(-1.0, 14.5);
    ctx.quadraticCurveTo(-2.4, 0, -1.0, -14.5);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();

    // Two mounting screw holes following the slight arch curvature
    for (const [sx, sy] of [[-4.8, -9.5], [-4.8, 9.5]]) {
      ctx.fillStyle = '#47515c';
      ctx.beginPath();
      ctx.arc(sx, sy, 1.85, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#1d2228';
      ctx.lineWidth = 0.85;
      ctx.beginPath();
      ctx.moveTo(sx - 1.2, sy);
      ctx.lineTo(sx + 1.2, sy);
      ctx.stroke();
    }

    // Thick side-profile vulcanized rubber rebound cylinder projecting cleanly inward
    const padThick = Math.max(8.5, 12.2 + (1 - softness) * 1.4 - compress);
    const padHeight = 25.0;
    const padGrad = ctx.createLinearGradient(-1, -padHeight / 2, padThick, padHeight / 2);
    padGrad.addColorStop(0, leftRubberFlash > 0.1 ? '#fff0b8' : '#c9a173');
    padGrad.addColorStop(0.35, '#966b3f');
    padGrad.addColorStop(0.78, '#664322');
    padGrad.addColorStop(1, '#3d2510');
    ctx.fillStyle = padGrad;
    ctx.strokeStyle = '#2b1909';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(-1.5, -padHeight / 2, padThick, padHeight, [2.5, 6.5, 6.5, 2.5]);
    ctx.fill();
    ctx.stroke();

    // Specular highlight strip along the curved front rubber rebound face
    ctx.strokeStyle = leftRubberFlash > 0.1 ? 'rgba(255, 255, 255, 0.85)' : 'rgba(255, 232, 194, 0.36)';
    ctx.lineWidth = 1.5;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(padThick - 4.0, -padHeight / 2 + 4.5);
    ctx.lineTo(padThick - 4.0, padHeight / 2 - 4.5);
    ctx.stroke();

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
    // 3D Tilted Standup Banks + Vintage Yellowish #44 Under-Hood Bulb Glow (v3.9.17)
    for (let suIdx = 0; suIdx < (physics.standupTargets || []).length; suIdx++) {
      const su = physics.standupTargets[suIdx];
      const pts = su.pts;
      if (!pts || pts.length !== 4) continue;
      const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
      const p0 = pts[0], p1 = pts[1], p2 = pts[2], p3 = pts[3];
      const cxH = (p0.x + p1.x + p2.x + p3.x) / 4;
      const cyH = (p0.y + p1.y + p2.y + p3.y) / 4;
      const minX = Math.min(p0.x, p1.x, p2.x, p3.x);
      const maxX = Math.max(p0.x, p1.x, p2.x, p3.x);
      const minY = Math.min(p0.y, p1.y, p2.y, p3.y);
      const maxY = Math.max(p0.y, p1.y, p2.y, p3.y);

      // Compute outward front normal along target face (p0 -> p1)
      const fx = p1.x - p0.x;
      const fy = p1.y - p0.y;
      const fLen = Math.hypot(fx, fy) || 1;
      let nx = -fy / fLen;
      let ny = fx / fLen;
      const mx = (p0.x + p1.x) / 2;
      const my = (p0.y + p1.y) / 2;
      if ((mx - cxH) * nx + (my - cyH) * ny < 0) {
        nx = -nx;
        ny = -ny;
      }

      // Inherit active Slingshot cover style by default so Standups & Slingshots match cleanly
      const slingDefaultStyle = (physics.slingshots && physics.slingshots[0] && physics.slingshots[0].coverStyle) || 'match';
      const styleId = su.coverStyle || slingDefaultStyle;
      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);

      const faceStyle = su.targetStyle || 'bullseye';
      const discR = Math.max(5.5, Math.min((su.r || 10) * 0.80, fLen / (count * 2.25)));
      // Local angle where +X runs along target bank and +Y points outward toward the ball
      const outAngle = Math.atan2(ny, nx) - Math.PI / 2;
      const bulbPulse = 0.92 + 0.08 * Math.sin(nowMs * 0.007 + suIdx * 1.7);

      ctx.save();

      // 0. Old-fashioned yellowish #44 incandescent bulb glow spilling OUT from under the standup hood!
      if (!state.tilted) {
        const spillR = Math.max(26, Math.hypot(maxX - minX, maxY - minY) * 0.72);
        const spillGrad = ctx.createRadialGradient(cxH, cyH, 3, cxH, cyH, spillR);
        const boost = su.flash > 0.1 ? 1.35 : 1.0;
        spillGrad.addColorStop(0, `rgba(255, 224, 118, ${(0.42 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(0.55, `rgba(255, 186, 62, ${(0.24 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(1, 'rgba(255, 152, 24, 0)');
        ctx.fillStyle = spillGrad;
        ctx.beginPath();
        ctx.arc(cxH, cyH, spillR, 0, Math.PI * 2);
        ctx.fill();
      }

      // 1. Backlit lamp halo behind each un-hit 3D target (goes DARK when hit!)
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const isDark = Boolean(su.discHitDark && su.discHitDark[k]);
        const gx = p0.x + fx * t + nx * (discR * 0.65);
        const gy = p0.y + fy * t + ny * (discR * 0.65);

        if (!state.tilted && (!isDark || dFlash > 0.12)) {
          const glowR = discR * (dFlash > 0.12 ? 2.0 : 1.65);
          const glow = ctx.createRadialGradient(gx, gy, 1.2, gx, gy, glowR);
          if (dFlash > 0.12) {
            glow.addColorStop(0, 'rgba(255, 255, 235, 0.92)');
            glow.addColorStop(0.55, 'rgba(255, 220, 100, 0.52)');
            glow.addColorStop(1, 'rgba(255, 175, 35, 0)');
          } else {
            glow.addColorStop(0, `rgba(255, 236, 148, ${(0.74 * bulbPulse).toFixed(2)})`);
            glow.addColorStop(0.55, `rgba(255, 194, 68, ${(0.34 * bulbPulse).toFixed(2)})`);
            glow.addColorStop(1, 'rgba(255, 160, 24, 0)');
          }
          ctx.fillStyle = glow;
          ctx.beginPath();
          ctx.arc(gx, gy, glowR, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      // 2. 1, 2, or 3 Tilted 3D Standup Targets (foreshortened ~35° perspective + extruded 3D rim!)
      for (let k = 0; k < count; k++) {
        const t = (k + 0.5) / count;
        const dFlash = (su.discFlashes && su.discFlashes[k]) || 0;
        const isDark = Boolean(su.discHitDark && su.discHitDark[k]) && dFlash <= 0.12;
        const dx = p0.x + fx * t + nx * (discR * 0.52);
        const dy = p0.y + fy * t + ny * (discR * 0.52);
        const accentCol = su.color || '#ffd000';

        ctx.save();
        ctx.translate(dx, dy);
        ctx.rotate(outAngle);

        // Metal leaf-switch stem connecting tilted target back under the hood
        ctx.fillStyle = '#64748b';
        ctx.strokeStyle = '#1e293b';
        ctx.lineWidth = 0.85;
        ctx.fillRect(-discR * 0.28, -discR * 0.85, discR * 0.56, discR * 0.65);
        ctx.strokeRect(-discR * 0.28, -discR * 0.85, discR * 0.56, discR * 0.65);

        // Cast shadow under the tilted target face
        ctx.fillStyle = 'rgba(0, 0, 0, 0.45)';
        ctx.beginPath();
        ctx.ellipse(0.8, 3.2, discR * 1.02, discR * 0.72, 0, 0, Math.PI * 2);
        ctx.fill();

        // 3D Extruded plastic side/bottom rim (gives immediate 3D tilted standup depth!)
        ctx.fillStyle = isDark ? '#1c1917' : '#573711';
        ctx.strokeStyle = '#18110b';
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        ctx.ellipse(0, 2.3, discR, discR * 0.70, 0, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();

        // Foreshorten Y to 0.70 so the target face & Bullseye/Star/Stripe artwork sit in 3D tilt!
        ctx.save();
        ctx.scale(1, 0.70);

        if (faceStyle === 'bullseye') {
          const ringCol = (accentCol.toLowerCase() === '#ffd000' || accentCol.toLowerCase() === '#f8fafc')
            ? '#d91e2a'
            : accentCol;
          const bGrad = ctx.createRadialGradient(-discR * 0.25, -discR * 0.28, 1, 0, 0, discR);
          if (dFlash > 0.12) {
            bGrad.addColorStop(0, '#ffffff');
            bGrad.addColorStop(1, '#fff3b8');
          } else if (isDark) {
            bGrad.addColorStop(0, '#78716c');
            bGrad.addColorStop(1, '#3f3a36');
          } else {
            bGrad.addColorStop(0, '#ffffff');
            bGrad.addColorStop(0.68, '#faf2dc');
            bGrad.addColorStop(1, '#cfc09b');
          }
          ctx.fillStyle = bGrad;
          ctx.strokeStyle = isDark ? '#1c1917' : '#3b2408';
          ctx.lineWidth = 1.3;
          ctx.beginPath();
          ctx.arc(0, 0, discR, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          ctx.save();
          ctx.globalAlpha = isDark ? 0.42 : 0.96;
          ctx.strokeStyle = ringCol;
          ctx.lineWidth = Math.max(1.2, discR * 0.19);
          ctx.beginPath();
          ctx.arc(0, 0, discR * 0.68, 0, Math.PI * 2);
          ctx.stroke();
          ctx.beginPath();
          ctx.arc(0, 0, discR * 0.36, 0, Math.PI * 2);
          ctx.stroke();
          ctx.fillStyle = ringCol;
          ctx.beginPath();
          ctx.arc(0, 0, Math.max(1.4, discR * 0.16), 0, Math.PI * 2);
          ctx.fill();
          ctx.restore();
        } else {
          const fGrad = ctx.createRadialGradient(-discR * 0.28, -discR * 0.28, 1.2, 0, 0, discR);
          if (dFlash > 0.12) {
            fGrad.addColorStop(0, '#ffffff');
            fGrad.addColorStop(0.55, '#fff5a8');
            fGrad.addColorStop(1, '#ffb703');
          } else if (isDark) {
            fGrad.addColorStop(0, '#57534e');
            fGrad.addColorStop(0.55, '#332e2a');
            fGrad.addColorStop(1, '#1c1917');
          } else {
            fGrad.addColorStop(0, '#fffce0');
            fGrad.addColorStop(0.52, accentCol);
            fGrad.addColorStop(1, '#7a4b00');
          }
          ctx.fillStyle = fGrad;
          ctx.strokeStyle = isDark ? '#1c1917' : '#3b2408';
          ctx.lineWidth = 1.35;
          ctx.beginPath();
          ctx.arc(0, 0, discR, 0, Math.PI * 2);
          ctx.fill();
          ctx.stroke();

          if (faceStyle === 'star') {
            ctx.fillStyle = isDark ? 'rgba(200, 195, 185, 0.35)' : '#ffffff';
            drawStarOn(ctx, 0, 0, 5, discR * 0.66, discR * 0.29);
            ctx.fill();
          } else if (faceStyle === 'stripe') {
            ctx.strokeStyle = isDark ? 'rgba(200, 195, 185, 0.32)' : '#ffffff';
            ctx.lineWidth = Math.max(1.5, discR * 0.26);
            ctx.beginPath();
            ctx.moveTo(-discR * 0.68, 0);
            ctx.lineTo(discR * 0.68, 0);
            ctx.stroke();
          } else {
            ctx.fillStyle = isDark ? '#64748b' : '#d0dbe6';
            ctx.strokeStyle = '#2d353d';
            ctx.lineWidth = 0.85;
            ctx.beginPath();
            ctx.arc(0, 0, Math.max(1.5, discR * 0.24), 0, Math.PI * 2);
            ctx.fill();
            ctx.stroke();
          }
        }

        // Crisp 3D top-edge specular rim highlight along tilted lip
        ctx.strokeStyle = isDark ? 'rgba(255, 255, 255, 0.14)' : 'rgba(255, 255, 255, 0.62)';
        ctx.lineWidth = 1.15;
        ctx.beginPath();
        ctx.arc(0, 0, discR - 0.8, Math.PI * 1.15, Math.PI * 1.85);
        ctx.stroke();

        ctx.restore(); // end foreshortened scale
        ctx.restore(); // end target transform
      }

      // 3. 3D Elevated Drop Shadow of the Molded Acrylic Housing Cover
      ctx.fillStyle = 'rgba(0, 0, 0, 0.44)';
      ctx.beginPath();
      ctx.moveTo(p0.x + 2.5, p0.y + 4);
      ctx.lineTo(p1.x + 2.5, p1.y + 4);
      ctx.lineTo(p2.x + 2.5, p2.y + 4);
      ctx.lineTo(p3.x + 2.5, p3.y + 4);
      ctx.closePath();
      ctx.fill();

      // 4. Molded Acrylic Cover Plate base rim & gradient fill
      ctx.lineJoin = 'round';
      ctx.lineWidth = 3.2;
      ctx.strokeStyle = su.flash > 0.1 ? '#ffffff' : rimCol;
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.stroke();

      const hGrad = ctx.createLinearGradient(cxH, minY, cxH, maxY);
      if (su.flash > 0.1) {
        hGrad.addColorStop(0, '#fff7cc');
        hGrad.addColorStop(1, '#ffcf54');
      } else {
        hGrad.addColorStop(0, cTop);
        hGrad.addColorStop(1, cBot);
      }
      ctx.fillStyle = hGrad;
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.fill();

      // 5. Inner glossy acrylic sheen, decorative pinstripe & UNDER-HOOD #44 BULB HOTSPOTS!
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.clip();

      // Warm yellowish #44 incandescent bulb glow shining UP through the translucent acrylic cover
      if (!state.tilted) {
        const b1x = (p0.x + p3.x) * 0.35 + cxH * 0.3;
        const b1y = (p0.y + p3.y) * 0.35 + cyH * 0.3;
        const b2x = (p1.x + p2.x) * 0.35 + cxH * 0.3;
        const b2y = (p1.y + p2.y) * 0.35 + cyH * 0.3;
        const hoodR = Math.max(14, fLen * 0.42);
        for (const [bx, by] of [[b1x, b1y], [b2x, b2y]]) {
          const underBulb = ctx.createRadialGradient(bx, by, 1, bx, by, hoodR);
          underBulb.addColorStop(0, `rgba(255, 240, 155, ${(0.56 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(0.5, `rgba(255, 198, 72, ${(0.24 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(1, 'rgba(255, 160, 20, 0)');
          ctx.fillStyle = underBulb;
          ctx.beginPath();
          ctx.arc(bx, by, hoodR, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      const sheen = ctx.createLinearGradient(p0.x, p0.y, p2.x, p2.y);
      sheen.addColorStop(0, 'rgba(255, 255, 255, 0.30)');
      sheen.addColorStop(0.5, 'rgba(255, 255, 255, 0.04)');
      sheen.addColorStop(1, 'rgba(0, 0, 0, 0.22)');
      ctx.fillStyle = sheen;
      ctx.fillRect(minX - 4, minY - 4, (maxX - minX) + 8, (maxY - minY) + 8);

      ctx.strokeStyle = stripeCol;
      ctx.globalAlpha = 0.78;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo((p0.x + p3.x) * 0.5, (p0.y + p3.y) * 0.5);
      ctx.lineTo((p1.x + p2.x) * 0.5, (p1.y + p2.y) * 0.5);
      ctx.stroke();
      ctx.restore();

      // 6. Crisp dark acrylic edge outline & 2 chrome mounting hex bolts inside corners
      ctx.strokeStyle = 'rgba(18, 10, 8, 0.72)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      ctx.moveTo(p0.x, p0.y); ctx.lineTo(p1.x, p1.y); ctx.lineTo(p2.x, p2.y); ctx.lineTo(p3.x, p3.y);
      ctx.closePath();
      ctx.stroke();

      const boltL = { x: p0.x * 0.25 + p3.x * 0.55 + cxH * 0.2, y: p0.y * 0.25 + p3.y * 0.55 + cyH * 0.2 };
      const boltR = { x: p1.x * 0.25 + p2.x * 0.55 + cxH * 0.2, y: p1.y * 0.25 + p2.y * 0.55 + cyH * 0.2 };
      for (const b of [boltL, boltR]) {
        ctx.fillStyle = '#e2e8f0';
        ctx.strokeStyle = '#27303a';
        ctx.lineWidth = 1.1;
        ctx.beginPath();
        ctx.arc(b.x, b.y, 2.7, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#64748b';
        ctx.beginPath();
        ctx.arc(b.x, b.y, 0.95, 0, Math.PI * 2);
        ctx.fill();
      }

      ctx.restore();
    }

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
      ctx.fillText(String(pb.lit && pb.litPoints ? pb.litPoints : (pb.points ?? 100)), pb.x, pb.y + 0.5);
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

    // 3D Molded Acrylic Slingshots + Vintage Yellowish #44 Under-Hood Bulb Glow (v3.9.17)
    for (let slIdx = 0; slIdx < physics.slingshots.length; slIdx++) {
      const sl = physics.slingshots[slIdx];
      const styleId = sl.coverStyle || 'classic';
      const { cTop, cBot, rimCol, stripeCol } = resolve3DCoverPalette(styleId);

      const cxS = (sl.ax + sl.bx + sl.cx) / 3;
      const cyS = (sl.ay + sl.by + sl.cy) / 3;
      const minX = Math.min(sl.ax, sl.bx, sl.cx);
      const maxX = Math.max(sl.ax, sl.bx, sl.cx);
      const minY = Math.min(sl.ay, sl.by, sl.cy);
      const maxY = Math.max(sl.ay, sl.by, sl.cy);
      const bulbPulse = 0.92 + 0.08 * Math.sin(nowMs * 0.0065 + slIdx * 2.1);

      ctx.save();

      // 0. Old-fashioned yellowish #44 incandescent bulb glow spilling OUT from under the slingshot hood!
      if (!state.tilted) {
        const spillR = Math.max(42, Math.hypot(maxX - minX, maxY - minY) * 0.78);
        const spillGrad = ctx.createRadialGradient(cxS, cyS, 5, cxS, cyS, spillR);
        const boost = sl.flash > 0.1 ? 1.45 : 1.0;
        spillGrad.addColorStop(0, `rgba(255, 226, 118, ${(0.48 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(0.55, `rgba(255, 184, 56, ${(0.25 * bulbPulse * boost).toFixed(2)})`);
        spillGrad.addColorStop(1, 'rgba(255, 148, 22, 0)');
        ctx.fillStyle = spillGrad;
        ctx.beginPath();
        ctx.arc(cxS, cyS, spillR, 0, Math.PI * 2);
        ctx.fill();
      }

      // 1. 3D Elevated Drop Shadow cast onto playfield
      ctx.fillStyle = 'rgba(0, 0, 0, 0.44)';
      ctx.beginPath();
      ctx.moveTo(sl.ax + 3, sl.ay + 4.5);
      ctx.lineTo(sl.bx + 3, sl.by + 4.5);
      ctx.lineTo(sl.cx + 3, sl.cy + 4.5);
      ctx.closePath();
      ctx.fill();

      // 2. White/cream rubber ring base stretched around the 3 corner posts (warmly backlit!)
      ctx.lineJoin = 'round';
      ctx.lineWidth = 7.6;
      ctx.strokeStyle = sl.flash > 0.1 ? '#ffffff' : rimCol;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.stroke();

      // 3. 3D Molded Acrylic Cover Plate gradient fill
      const covGrad = ctx.createLinearGradient(cxS, minY, cxS, maxY);
      if (sl.flash > 0.1) {
        covGrad.addColorStop(0, '#fff7cc');
        covGrad.addColorStop(1, '#ffcf54');
      } else {
        covGrad.addColorStop(0, cTop);
        covGrad.addColorStop(1, cBot);
      }
      ctx.fillStyle = covGrad;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.fill();

      // 4. Translucent Under-Hood #44 Bulb Hotspots + Beveled Sheen + Pinstripe + Star
      ctx.save();
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.clip();

      // Twin vintage yellowish #44 incandescent bulbs glowing UP through the acrylic slingshot cover!
      if (!state.tilted) {
        const bTopX = cxS * 0.62 + sl.ax * 0.38;
        const bTopY = cyS * 0.62 + sl.ay * 0.38;
        const bBotX = cxS * 0.62 + ((sl.bx + sl.cx) * 0.5) * 0.38;
        const bBotY = cyS * 0.62 + ((sl.by + sl.cy) * 0.5) * 0.38;
        const bRad = Math.max(18, (maxY - minY) * 0.42);
        for (const [bx, by] of [[bTopX, bTopY], [bBotX, bBotY]]) {
          const underBulb = ctx.createRadialGradient(bx, by, 1.5, bx, by, bRad);
          underBulb.addColorStop(0, `rgba(255, 242, 164, ${(0.62 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(0.5, `rgba(255, 198, 72, ${(0.28 * bulbPulse).toFixed(2)})`);
          underBulb.addColorStop(1, 'rgba(255, 160, 24, 0)');
          ctx.fillStyle = underBulb;
          ctx.beginPath();
          ctx.arc(bx, by, bRad, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      const sheenGrad = ctx.createLinearGradient(sl.ax, sl.ay, sl.bx, sl.by);
      sheenGrad.addColorStop(0, 'rgba(255, 255, 255, 0.32)');
      sheenGrad.addColorStop(0.45, 'rgba(255, 255, 255, 0.05)');
      sheenGrad.addColorStop(1, 'rgba(0, 0, 0, 0.22)');
      ctx.fillStyle = sheenGrad;
      ctx.fillRect(minX - 6, minY - 6, (maxX - minX) + 12, (maxY - minY) + 12);

      ctx.strokeStyle = stripeCol;
      ctx.globalAlpha = 0.78;
      ctx.lineWidth = 2.0;
      ctx.beginPath();
      ctx.moveTo(sl.ax + (cxS - sl.ax) * 0.28, sl.ay + (cyS - sl.ay) * 0.28);
      ctx.lineTo(sl.bx + (cxS - sl.bx) * 0.28, sl.by + (cyS - sl.by) * 0.28);
      ctx.stroke();

      ctx.fillStyle = stripeCol;
      ctx.globalAlpha = 0.88;
      drawStarOn(ctx, cxS, cyS, 5, 5.2, 2.3);
      ctx.fill();
      ctx.restore();

      // 5. Crisp dark acrylic bevel edge
      ctx.strokeStyle = 'rgba(18, 10, 8, 0.65)';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(sl.ax, sl.ay);
      ctx.lineTo(sl.bx, sl.by);
      ctx.lineTo(sl.cx, sl.cy);
      ctx.closePath();
      ctx.stroke();

      // 6. 3 Chrome corner hex screws anchoring the 3D cover plate
      for (const [px, py] of [[sl.ax, sl.ay], [sl.bx, sl.by], [sl.cx, sl.cy]]) {
        ctx.fillStyle = '#e2e8f0';
        ctx.strokeStyle = '#27303a';
        ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.arc(px, py, 3.1, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
        ctx.fillStyle = '#64748b';
        ctx.beginPath();
        ctx.arc(px, py, 1.1, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    // Apron Rule Cards
    // Bottom Apron Cover Plate (6-point reshapable polygon with Colors, Matching Theme & Stars)
    const coverCfg = g.bottomCover || { enabled: true };
    if (coverCfg.enabled !== false) {
      const apronRightX = Math.max(g.LANE_X || 420, 420) - 2;
      let pts = Array.isArray(coverCfg.pts) && coverCfg.pts.length === 6
        ? coverCfg.pts.map((p, idx) => (idx === 5 && p.x >= 400 && p.x < apronRightX ? { x: apronRightX, y: p.y } : p))
        : null;
      if (!pts) {
        if (typeof coverCfg.y === 'number') {
          const cy = coverCfg.y;
          const notchY = Math.max(cy + 42, 712);
          const shoulderY = Math.min(cy + 26, notchY - 6);
          pts = [
            { x: 22, y: cy },
            { x: 126, y: shoulderY },
            { x: 192, y: notchY },
            { x: 236, y: notchY },
            { x: 302, y: shoulderY },
            { x: apronRightX, y: cy }
          ];
        } else {
          pts = [
            { x: 22, y: 604 },
            { x: 122, y: 670 },
            { x: 192, y: 712 },
            { x: 236, y: 712 },
            { x: 306, y: 670 },
            { x: apronRightX, y: 604 }
          ];
        }
      }

      const styleId = coverCfg.style || 'classic';
      const topY = Math.min(...pts.map(p => p.y));
      const th = table.customTheme || null;

      // Resolve color palette & decorative motif by apron style
      let c0 = '#3a1612', c1 = '#240d0a', c2 = '#140705';
      let trimColor = th?.accent || '#e5bd62';
      let starColor = '#ffe588';
      let showStars = false;
      let showSunburst = false;
      let showDiamonds = false;

      if (styleId === 'match') {
        if (th) {
          c0 = th.bodyMid || '#2e1163';
          c1 = th.bodyTop || '#160936';
          c2 = th.skyTop || '#0b0624';
          trimColor = th.accent || '#ffe588';
          starColor = th.accent || '#ffe588';
        } else if (table.artStyle === 'starlight') {
          c0 = '#253b80'; c1 = '#162454'; c2 = '#0b1230'; trimColor = '#f5d27a'; starColor = '#fff3b0';
        } else if (table.artStyle === 'arcade') {
          c0 = '#176652'; c1 = '#0e4235'; c2 = '#07241c'; trimColor = '#f2cf78'; starColor = '#ffe875';
        } else if (table.artStyle === 'royalTiger' || table.artStyle === 'pinball70s') {
          c0 = '#6e121f'; c1 = '#3b0912'; c2 = '#1a0408'; trimColor = '#f2c96b'; starColor = '#ffe36e';
        } else {
          c0 = '#247870'; c1 = '#164d47'; c2 = '#0b2b28'; trimColor = '#e5bd62'; starColor = '#fff2b0';
        }
        showStars = true;
        showSunburst = true;
      } else if (styleId === 'stars') {
        c0 = '#1e2f6e'; c1 = '#111b45'; c2 = '#070b21';
        trimColor = '#ffd966'; starColor = '#fff3a8';
        showStars = true;
        showSunburst = true;
      } else if (styleId === 'ruby') {
        c0 = '#8f1622'; c1 = '#570c14'; c2 = '#290509';
        trimColor = '#f5d27a'; starColor = '#ffe88a';
        showStars = true;
        showDiamonds = true;
      } else if (styleId === 'emerald') {
        c0 = '#145c43'; c1 = '#0b3b2a'; c2 = '#051f16';
        trimColor = '#e8c468'; starColor = '#fff0a6';
        showStars = true;
      } else if (styleId === 'chrome') {
        c0 = '#5c6670'; c1 = '#323940'; c2 = '#171b1f';
        trimColor = '#e2e8f0'; starColor = '#ff594d';
        showStars = true;
        showDiamonds = true;
      }

      ctx.save();
      // Define apron top-edge path with optional Drop Curve (coverCfg.curveDy) between pts[2] & pts[3]
      const curveDy = typeof coverCfg.curveDy === 'number' ? coverCfg.curveDy : 0;
      const traceApronTop = (offsetY = 0, insetEnds = false) => {
        const x0 = insetEnds ? pts[0].x + 2 : pts[0].x;
        const x5 = insetEnds ? pts[5].x - 2 : pts[5].x;
        ctx.moveTo(x0, pts[0].y + offsetY);
        ctx.lineTo(pts[1].x, pts[1].y + offsetY);
        ctx.lineTo(pts[2].x, pts[2].y + offsetY);
        if (Math.abs(curveDy) > 0.5) {
          const midX = (pts[2].x + pts[3].x) / 2;
          const midY = (pts[2].y + pts[3].y) / 2 + curveDy;
          ctx.quadraticCurveTo(midX, midY + offsetY, pts[3].x, pts[3].y + offsetY);
        } else {
          ctx.lineTo(pts[3].x, pts[3].y + offsetY);
        }
        ctx.lineTo(pts[4].x, pts[4].y + offsetY);
        ctx.lineTo(x5, pts[5].y + offsetY);
      };

      const traceApron = () => {
        ctx.beginPath();
        traceApronTop(0, false);
        ctx.lineTo(Math.max(g.LANE_X || 420, 420) - 2, g.PF_H);
        ctx.lineTo(22, g.PF_H);
        ctx.closePath();
      };

      const apronGrad = ctx.createLinearGradient(0, topY, 0, g.PF_H);
      apronGrad.addColorStop(0, c0);
      apronGrad.addColorStop(0.5, c1);
      apronGrad.addColorStop(1, c2);
      ctx.fillStyle = apronGrad;
      traceApron();
      ctx.fill();

      // Clip inside the apron polygon for starbursts, art-deco diamonds & stars
      ctx.save();
      traceApron();
      ctx.clip();

      if (showSunburst) {
        ctx.save();
        ctx.translate(214, g.PF_H + 10);
        for (let i = 0; i < 18; i++) {
          ctx.fillStyle = i % 2 === 0 ? 'rgba(255, 240, 185, 0.09)' : 'rgba(0, 0, 0, 0.08)';
          ctx.beginPath();
          ctx.moveTo(0, 0);
          ctx.arc(0, 0, 260, Math.PI + (i * Math.PI) / 18, Math.PI + ((i + 1) * Math.PI) / 18);
          ctx.closePath();
          ctx.fill();
        }
        ctx.restore();
      }

      if (showDiamonds) {
        ctx.strokeStyle = 'rgba(255, 232, 168, 0.16)';
        ctx.lineWidth = 1.2;
        for (let dx = 34; dx <= 394; dx += 28) {
          for (let dy = Math.max(580, topY + 12); dy <= g.PF_H - 8; dy += 26) {
            ctx.beginPath();
            ctx.moveTo(dx, dy - 8);
            ctx.lineTo(dx + 8, dy);
            ctx.lineTo(dx, dy + 8);
            ctx.lineTo(dx - 8, dy);
            ctx.closePath();
            ctx.stroke();
          }
        }
      }

      if (showStars) {
        const starSpots = [
          [48, pts[0].y + 24, 6.2],
          [82, pts[0].y + 42, 4.4],
          [112, pts[1].y + 20, 5.2],
          [166, pts[2].y + 20, 4.8],
          [214, pts[2].y + 22, 6.6],
          [262, pts[3].y + 20, 4.8],
          [316, pts[4].y + 20, 5.2],
          [346, pts[5].y + 42, 4.4],
          [380, pts[5].y + 24, 6.2],
          [158, g.PF_H - 14, 4.2],
          [270, g.PF_H - 14, 4.2]
        ];
        for (const [sx, sy, sr] of starSpots) {
          ctx.fillStyle = starColor;
          ctx.globalAlpha = 0.82;
          drawStarOn(ctx, sx, sy, 5, sr, sr * 0.44);
          ctx.fill();
        }
        ctx.globalAlpha = 1;
      }

      ctx.restore(); // end apron interior clip

      // Subtle brushed metallic pinstripe sheen (follows Drop Curve)
      ctx.strokeStyle = 'rgba(255, 224, 148, 0.18)';
      ctx.lineWidth = 1.2;
      ctx.beginPath();
      traceApronTop(5, true);
      ctx.stroke();

      // Crisp vintage trim along top edge of Bottom Cover (follows Drop Curve)
      ctx.strokeStyle = trimColor;
      ctx.lineWidth = 2.6;
      ctx.lineJoin = 'round';
      ctx.beginPath();
      traceApronTop(0, false);
      ctx.stroke();

      // Corner brass rivets
      const rivets = [
        [pts[0].x + 8, pts[0].y + 12],
        [pts[5].x - 8, pts[5].y + 12],
        [pts[2].x - 8, pts[2].y + 12],
        [pts[3].x + 8, pts[3].y + 12]
      ];
      for (const [rx, ry] of rivets) {
        ctx.fillStyle = trimColor;
        ctx.beginPath();
        ctx.arc(rx, ry, 2.3, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    const liveApronCards = (Array.isArray(g.apronCards) && g.apronCards.length > 0) ? g.apronCards : physics.apronCards;
    for (let cardIdx = 0; cardIdx < liveApronCards.length; cardIdx++) {
      const card = liveApronCards[cardIdx];
      const isCardHover = Boolean(card.hover || (physics.apronCards[cardIdx] && physics.apronCards[cardIdx].hover));
      ctx.save();
      ctx.fillStyle = 'rgba(0, 0, 0, 0.25)';
      ctx.beginPath();
      ctx.roundRect(card.x + 2, card.y + 3, card.w, card.h, 6);
      ctx.fill();

      ctx.fillStyle = isCardHover ? '#fff9e6' : '#f7eed2';
      ctx.beginPath();
      ctx.roundRect(card.x, card.y, card.w, card.h, 6);
      ctx.fill();

      ctx.lineWidth = isCardHover ? 2.5 : 1.5;
      ctx.strokeStyle = isCardHover ? '#f0b835' : card.accent;
      ctx.stroke();

      // Clip text neatly inside the card & scale spacing proportionally so lines never overlap
      ctx.beginPath();
      ctx.roundRect(card.x + 2, card.y + 1, card.w - 4, card.h - 2, 5);
      ctx.clip();

      const hScale = Math.max(0.68, Math.min(1.15, card.h / 74));
      const wScale = Math.max(0.72, Math.min(1.15, card.w / 122));
      const tScale = Math.min(hScale, wScale);
      const titlePx = Math.max(6.8, Math.min(10.0, 9.2 * tScale));
      const bodyPx = Math.max(5.4, Math.min(7.8, 7.2 * tScale));
      const ctaPx = Math.max(5.6, Math.min(7.8, 7.2 * tScale));

      const cx = card.x + card.w / 2;
      const titleY = card.y + titlePx * 0.72 + 2.5;
      const ctaY = card.y + card.h - ctaPx * 0.65 - 2.5;

      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = card.accent;
      ctx.font = `bold ${titlePx.toFixed(1)}px Oswald, sans-serif`;
      ctx.fillText(card.title || '', cx, titleY, card.w - 8);

      const lines = Array.isArray(card.lines) ? card.lines : [];
      if (lines.length > 0) {
        const bodyTop = titleY + titlePx * 0.6 + 2;
        const bodyBot = ctaY - ctaPx * 0.6 - 2;
        const availH = Math.max(8, bodyBot - bodyTop);
        const slotH = availH / lines.length;
        const fittedBodyPx = Math.min(bodyPx, Math.max(5.0, slotH * 0.84));
        ctx.fillStyle = '#332417';
        ctx.font = `600 ${fittedBodyPx.toFixed(1)}px Inter, sans-serif`;
        lines.forEach((line, idx) => {
          const ly = bodyTop + slotH * (idx + 0.5);
          ctx.fillText(line, cx, ly, card.w - 8);
        });
      }

      ctx.fillStyle = card.accent;
      ctx.font = `bold ${ctaPx.toFixed(1)}px Oswald, sans-serif`;
      ctx.fillText(card.cta || '', cx, ctaY, card.w - 8);
      ctx.restore();
    }

    // Authentic Bally Upper-Right Arch-Mounted Gate w/ Clean Hanging Dog-Door Spring Line (v3.9.5)
    ctx.save();
    const gateX = 406;
    const gateY = 104;
    const flex = gateOpen * 0.18 - gateSpringAnim * 0.14;
    const wireFlexX = -gateOpen * 7.5 + gateSpringAnim * 2.5;

    // 1. Sleek flush chrome guide wire from lowered divider top (y=192) to gate housing
    const wallTopX = Math.max(g.LANE_X || 420, 420);
    const wallTopY = Math.max(g.GATE_PIVOT_Y || 158, 192);
    const gateJoinX = 397;
    const gateJoinY = 114;

    ctx.strokeStyle = 'rgba(0, 0, 0, 0.22)';
    ctx.lineWidth = 3.0;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(wallTopX + 1.2, wallTopY + 1.2);
    ctx.quadraticCurveTo(wallTopX - 10 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX + 1.2, gateJoinY + 1.2);
    ctx.stroke();

    ctx.strokeStyle = '#38414a';
    ctx.lineWidth = 2.8;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(wallTopX - 11 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    ctx.strokeStyle = '#e8eef3';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(wallTopX, wallTopY);
    ctx.quadraticCurveTo(wallTopX - 11 + wireFlexX, (wallTopY + gateJoinY) * 0.5, gateJoinX, gateJoinY);
    ctx.stroke();

    // Flush slim brass end-cap on the divider wall
    ctx.fillStyle = '#e3b859';
    ctx.beginPath();
    ctx.roundRect(wallTopX - 2.5, wallTopY - 1.5, 5, 4, 1.5);
    ctx.fill();

    // 2. Arch-mounted brushed-metal Bally spring gate housing (~1:45 position)
    ctx.translate(gateX, gateY);
    ctx.rotate(-0.74);

    // Housing drop shadow on wood arch
    ctx.fillStyle = 'rgba(0, 0, 0, 0.34)';
    ctx.beginPath();
    ctx.roundRect(3, -13, 35, 26, 4);
    ctx.fill();

    // Clean hanging dog-door spring wire & helical torsion coil (NO floating inner bouncing block!)
    ctx.save();
    ctx.rotate(flex);
    // Coiled spring tension line extending smoothly from the housing pivot into the arch
    ctx.strokeStyle = '#313942';
    ctx.lineWidth = 3.4;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(5, 0);
    ctx.lineTo(-14, 0);
    ctx.stroke();

    ctx.strokeStyle = '#eef4fa';
    ctx.lineWidth = 1.7;
    ctx.beginPath();
    ctx.moveTo(5, 0);
    ctx.lineTo(-14, 0);
    ctx.stroke();

    // Fine torsion spring coil ticks along the hanging door wire
    ctx.strokeStyle = '#9aa6b2';
    ctx.lineWidth = 1.2;
    for (let sx = -10; sx <= 2; sx += 3) {
      ctx.beginPath();
      ctx.moveTo(sx, -3.2);
      ctx.lineTo(sx + 1.1, 3.2);
      ctx.stroke();
    }
    ctx.restore();

    // Upper mounting flange with 3 tiny frame rivets resting on the wood arch
    ctx.fillStyle = '#c5cdd4';
    ctx.strokeStyle = '#3c454e';
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.roundRect(6, -16.5, 30, 5.5, 1.5);
    ctx.fill();
    ctx.stroke();
    for (const rx of [11.5, 21, 30.5]) {
      ctx.fillStyle = '#47515c';
      ctx.beginPath();
      ctx.arc(rx, -13.8, 1.3, 0, Math.PI * 2);
      ctx.fill();
    }

    // Main brushed-metal rectangular spring housing resting on the wooden arch frame
    const housingGrad = ctx.createLinearGradient(0, -12, 0, 12);
    housingGrad.addColorStop(0, '#eef2f5');
    housingGrad.addColorStop(0.48, '#c2cbd3');
    housingGrad.addColorStop(1, '#85909b');
    ctx.fillStyle = housingGrad;
    ctx.strokeStyle = '#2d353d';
    ctx.lineWidth = 1.3;
    ctx.beginPath();
    ctx.roundRect(5, -11.5, 31, 22, 2.5);
    ctx.fill();
    ctx.stroke();

    // Pivot hinge pin seated cleanly at the front seam of the housing
    ctx.fillStyle = '#313942';
    ctx.beginPath();
    ctx.arc(5, 0, 2.6, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#eef4fa';
    ctx.beginPath();
    ctx.arc(4.5, -0.5, 1.0, 0, Math.PI * 2);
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

    // Draw lit glow halos on custom-lit posts
    for (const p of physics.posts) {
      if (p.lit || (p.flash && p.flash > 0.05)) {
        ctx.save();
        ctx.fillStyle = 'rgba(255, 226, 92, 0.55)';
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r + 7, 0, Math.PI * 2);
        ctx.fill();
        ctx.restore();
      }
    }

    // Mechanical Flippers
    for (const fl of physics.flippers) drawFlipper(fl);

    // Settled Balls (Bingo tables)
    // Dynamic Incandescent Lit Bingo Hole Number Circles (classic Bally #44 yellow bulb glow!)
    if (!state.tilted && state.litNumbers && state.litNumbers.size > 0) {
      for (const h of physics.holes) {
        if (h.isReturn || h.isOuthole || !state.litNumbers.has(h.num)) continue;
        const by = h.y + h.r + 8.5;
        ctx.save();
        // Warm incandescent bulb halo around the lit number circle
        const glow = ctx.createRadialGradient(h.x, by, 2, h.x, by, 17);
        glow.addColorStop(0, 'rgba(255, 245, 160, 0.92)');
        glow.addColorStop(0.55, 'rgba(255, 198, 56, 0.45)');
        glow.addColorStop(1, 'rgba(255, 170, 20, 0)');
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(h.x, by, 17, 0, Math.PI * 2);
        ctx.fill();

        // Subtle warm rim glow around the hole bezel itself
        ctx.strokeStyle = 'rgba(255, 224, 110, 0.65)';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(h.x, h.y, h.r + 3.2, 0, Math.PI * 2);
        ctx.stroke();

        // Bright lit yellow-gold number circle
        const badgeGrad = ctx.createRadialGradient(h.x - 2, by - 2, 1.5, h.x, by, 9.2);
        badgeGrad.addColorStop(0, '#fffce0');
        badgeGrad.addColorStop(0.55, '#ffd84d');
        badgeGrad.addColorStop(1, '#e08e12');
        ctx.fillStyle = badgeGrad;
        ctx.beginPath();
        ctx.arc(h.x, by, 9.1, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.4;
        ctx.stroke();

        // Crisp dark-brown illuminated number
        ctx.fillStyle = '#2b1004';
        ctx.font = 'bold 9.8px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(h.num), h.x, by + 0.5);
        ctx.restore();
      }
    }

    for (const sb of physics.settledBalls) {
      // Disabled per user request to save per-frame computation (kept commented for future use)
      /*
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
      */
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
    const effLaneX = Math.max(g.LANE_X || 420, 420);
    const laneCenter = (effLaneX + 3 + 446) / 2;
    const rodTopY = g.PF_H - 84 + plungerPull * 46;
    ctx.save();
    const gaugeTop = g.PF_H - 84;
    const gaugeBot = g.PF_H - 38;
    // Compact calibration ticks tucked right against the divider wall
    for (let i = 0; i <= 10; i++) {
      const ty = gaugeTop + (i / 10) * (gaugeBot - gaugeTop);
      const isMajor = i % 2 === 0;
      ctx.strokeStyle = isMajor ? 'rgba(255, 224, 130, 0.85)' : 'rgba(255, 224, 130, 0.4)';
      ctx.lineWidth = isMajor ? 1.2 : 0.8;
      ctx.beginPath();
      ctx.moveTo(effLaneX + 3, ty);
      ctx.lineTo(effLaneX + (isMajor ? 6.5 : 5.0), ty);
      ctx.stroke();
    }

    // Thin % pull progress bar hugging the divider wall right beside the spring
    if (plungerPull > 0.01) {
      const fillH = plungerPull * (gaugeBot - gaugeTop);
      const barGrad = ctx.createLinearGradient(0, gaugeTop, 0, gaugeBot);
      barGrad.addColorStop(0, '#42e87a');
      barGrad.addColorStop(0.55, '#ffcf54');
      barGrad.addColorStop(1, '#ff3b2f');
      ctx.fillStyle = barGrad;
      ctx.fillRect(effLaneX + 3.2, gaugeTop, 2.2, fillH);
    }

    // Coiled compression spring fitted cleanly inside the snug corridor
    ctx.strokeStyle = '#9aa6b2';
    ctx.lineWidth = 1.5;
    const springTop = rodTopY + 10;
    const springBot = g.PF_H - 42;
    const coils = 7;
    if (springBot > springTop + 4) {
      ctx.beginPath();
      for (let i = 0; i <= coils; i++) {
        const sy = springTop + (i / coils) * (springBot - springTop);
        const sx = laneCenter + (i % 2 === 0 ? -4.2 : 4.2);
        if (i === 0) ctx.moveTo(laneCenter, sy);
        else ctx.lineTo(sx, sy);
      }
      ctx.stroke();
    }

    ctx.fillStyle = '#d4dce3';
    ctx.fillRect(laneCenter - 2.5, rodTopY + 8, 5, g.PF_H - rodTopY);
    ctx.fillStyle = '#242220';
    ctx.beginPath();
    ctx.roundRect(laneCenter - 6, rodTopY, 12, 10, 3);
    ctx.fill();
    ctx.fillStyle = '#4a240e';
    ctx.beginPath();
    ctx.roundRect(laneCenter - 10, g.PF_H - 42, 20, 44, 4);
    ctx.fill();
    ctx.strokeStyle = '#e3b859';
    ctx.lineWidth = 1.6;
    ctx.stroke();

    if (plungerPull > 0.01) {
      const pct = Math.round(plungerPull * 100);
      ctx.fillStyle = 'rgba(18, 12, 6, 0.9)';
      ctx.strokeStyle = '#ffcf54';
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.roundRect(effLaneX - 36, rodTopY - 12, 33, 18, 4);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = '#fff0b3';
      ctx.font = 'bold 10px Share Tech Mono, monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${pct}%`, effLaneX - 19.5, rodTopY - 3);
    }
    ctx.restore();

                // Custom Rollover Stars (like Bingo 25/10, with separate OFF and LIT point values)
    for (const rs of (physics.rolloverStars || [])) {
      const isLit = !state.tilted && Boolean(rs.lit);
      ctx.save();
      if (isLit || rs.flash > 0.05) {
        ctx.fillStyle = isLit ? 'rgba(255, 224, 92, 0.46)' : 'rgba(255, 190, 80, 0.35)';
        ctx.beginPath();
        ctx.arc(rs.x, rs.y, (rs.r || 16) + 7 + (rs.flash || 0) * 5, 0, Math.PI * 2);
        ctx.fill();
      }
      drawStarOn(ctx, rs.x, rs.y, 5, rs.r || 16, (rs.r || 16) * 0.48);
      ctx.fillStyle = rs.flash > 0.15 ? '#ffffff' : (isLit ? '#fff08a' : '#c99c45');
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = isLit ? '#ff3b2f' : '#5e2112';
      ctx.stroke();
      ctx.restore();
    }

    if (physics.ball.active && !physics.ball.onRamp) {
      drawSteelBall(physics.ball.x, physics.ball.y, g.BALL_R);
    }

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


    for (let i = fxSparks.length - 1; i >= 0; i--) {
      const sp = fxSparks[i];
      sp.x += sp.vx;
      sp.y += sp.vy;
      sp.life -= 0.045;
      if (sp.life <= 0) { fxSparks.splice(i, 1); continue; }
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
      if (pop.life <= 0) { fxPopups.splice(i, 1); continue; }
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
    // Custom Playfield Text Decals (display-only when 0 pts, glows if rollover-scored)
    for (const ti of (physics.textItems || [])) {
      const tiLines = String(ti.text || 'TEXT').split(/\/n|\\n/i);
      const tiStep = (ti.size || 13) * 1.15;
      const tiStartY = -((tiLines.length - 1) * tiStep) / 2;
      ctx.save();
      ctx.translate(ti.x, ti.y);
      if (ti.rot) ctx.rotate(ti.rot);
      ctx.font = `bold ${ti.size || 13}px Oswald, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.lineWidth = 3.2;
      ctx.strokeStyle = 'rgba(18, 8, 6, 0.9)';
      ctx.fillStyle = ti.lit ? '#ffffff' : (ti.color || '#ffe88a');
      for (let li = 0; li < tiLines.length; li++) {
        const ln = tiLines[li].trim();
        if (!ln) continue;
        ctx.strokeText(ln, 0, tiStartY + li * tiStep);
        ctx.fillText(ln, 0, tiStartY + li * tiStep);
      }
      ctx.restore();
    }

    // Dynamic Custom Labels under Elements (moves with part; hides while dragging, shows on drop!)
    const dragItem = window.__tableEditorDraggingItem || null;
    const drawElementLabel = (text, lx, ly, isDraggingThis) => {
      if (!text || isDraggingThis) return;
      const lines = String(text).split(/\/n|\n/i);
      const lineH = 10.5;
      ctx.save();
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      ctx.lineWidth = 3;
      ctx.strokeStyle = 'rgba(18, 8, 6, 0.88)';
      ctx.fillStyle = '#ffe588';
      for (let i = 0; i < lines.length; i++) {
        const ln = lines[i].trim();
        if (!ln) continue; // Leading or empty /n adds clean vertical breathing room!
        const yPos = ly + i * lineH;
        ctx.strokeText(ln, lx, yPos);
        ctx.fillText(ln, lx, yPos);
      }
      ctx.restore();
    };

    const gLive = table.geometry || {};
    for (const rs of (gLive.rolloverStars || [])) {
      if (rs.label) drawElementLabel(rs.label, rs.x, rs.y + (rs.r || 16) + 5, dragItem === rs);
    }
    for (const su of (gLive.standupTargets || [])) {
      if (!su.label) continue;
      let lx = su.x;
      let ly = su.y + (su.r || 11) + 7;
      if (Array.isArray(su.pts) && su.pts.length === 4) {
        lx = (su.pts[0].x + su.pts[1].x + su.pts[2].x + su.pts[3].x) / 4;
        const discPad = Math.max(6, (su.r || 10) * 0.85);
        ly = Math.max(su.pts[0].y, su.pts[1].y, su.pts[2].y, su.pts[3].y) + discPad + 6;
      }
      drawElementLabel(su.label, lx, ly, dragItem === su);
    }
    for (const p of (gLive.posts || [])) {
      if (p.label) drawElementLabel(p.label, p.x, p.y + (p.r || 6) + 5, dragItem === p);
    }
    for (const pb of (gLive.popBumpers || [])) {
      if (pb.label) drawElementLabel(pb.label, pb.x, pb.y + (pb.r || 20) + 5, dragItem === pb);
    }
    for (const dtItem of (gLive.dropTargets || [])) {
      if (dtItem.label) drawElementLabel(dtItem.label, dtItem.x, dtItem.y + (dtItem.r || 10) + 6, dragItem === dtItem);
    }
    for (const sl of (gLive.slingshots || [])) {
      if (sl.label) {
        const mx = (sl.ax + sl.bx + sl.cx) / 3;
        const maxY = Math.max(sl.ay, sl.by, sl.cy);
        drawElementLabel(sl.label, mx, maxY + 5, dragItem === sl);
      }
    }
    for (const w of (gLive.wallSegments || [])) {
      if (w.label) drawElementLabel(w.label, (w.x1 + w.x2) / 2, Math.max(w.y1, w.y2) + 5, dragItem === w);
    }
    if (gLive.saucer) {
      const sLbl = gLive.saucer.label !== undefined ? gLive.saucer.label : 'SAUCER 1000';
      drawElementLabel(sLbl, gLive.saucer.x, gLive.saucer.y + (gLive.saucer.r || 15) + 6, dragItem === gLive.saucer);
    }
    if (gLive.spinner && gLive.spinner.label) {
      drawElementLabel(gLive.spinner.label, gLive.spinner.x, gLive.spinner.y + 12, dragItem === gLive.spinner);
    }

    // Colorful Random Attract-Mode Light Show before Game Start (turns off on Ball 1 launch!)
    const isAttractMode = !state.tilted && !state.editMode && (
      (state.phase === 'BETTING' && state.ballsShot === 0) ||
      state.phase === 'EXTRA_OR_COLLECT'
    );
    if (isAttractMode) {
      const attractPalette = [
        [255, 220, 72],   // Warm Gold
        [64, 232, 255],   // Electric Cyan
        [255, 78, 196],   // Neon Magenta
        [72, 245, 132],   // Emerald
        [255, 112, 67]    // Arcade Coral
      ];
      const tick = Math.floor(nowMs / 240);
      const drawAttractGlow = (ax, ay, ar, seed) => {
        // Pseudo-random twinkling per lamp so lights dance playfully across the table
        const h = ((tick * 37 + seed * 97) ^ (seed * 17)) & 255;
        if (h % 5 > 1) return;
        const [r, gr, b] = attractPalette[(seed + Math.floor(tick / 2)) % attractPalette.length];
        const pulse = 0.55 + 0.45 * Math.sin(nowMs * 0.008 + seed);
        const grad = ctx.createRadialGradient(ax, ay, 1, ax, ay, ar);
        grad.addColorStop(0, `rgba(${r}, ${gr}, ${b}, ${(0.72 * pulse).toFixed(2)})`);
        grad.addColorStop(0.55, `rgba(${r}, ${gr}, ${b}, ${(0.28 * pulse).toFixed(2)})`);
        grad.addColorStop(1, `rgba(${r}, ${gr}, ${b}, 0)`);
        ctx.fillStyle = grad;
        ctx.beginPath();
        ctx.arc(ax, ay, ar, 0, Math.PI * 2);
        ctx.fill();
      };

      ctx.save();
      let lampIdx = 0;
      for (const h of physics.holes) {
        if (h.isReturn || h.isOuthole) continue;
        drawAttractGlow(h.x, h.y + h.r + 8.5, 16, lampIdx++);
      }
      for (const pb of (physics.popBumpers || [])) {
        drawAttractGlow(pb.x, pb.y, pb.r + 16, lampIdx++);
      }
      for (const st of (physics.starTargets || [])) {
        drawAttractGlow(st.x, st.y, st.r + 14, lampIdx++);
      }
      for (const rl of (physics.rolloverLanes || [])) {
        drawAttractGlow(rl.x, rl.y, (rl.r || 13) + 12, lampIdx++);
      }
      for (const rs of (physics.rolloverStars || [])) {
        drawAttractGlow(rs.x, rs.y, (rs.r || 16) + 12, lampIdx++);
      }
      if (physics.getSaucer && physics.getSaucer()) {
        const sc = physics.getSaucer();
        drawAttractGlow(sc.x, sc.y, (sc.r || 15) + 16, lampIdx++);
      }
      ctx.restore();
    }

    if (window.__tableEditorOverlay) {
      window.__tableEditorOverlay(ctx);
    }


    if (state.editMode && typeof window.__tableEditorDraw === 'function') {
      window.__tableEditorDraw(ctx, g, nowMs);
    }

    ctx.restore();
  }

  return {
    loadTable,
    rebuildStatic: buildStaticCache,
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
