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
          ? 'HOLDING BALL — CLICK EMPTY HOLE TO DROP (OR PLAYFIELD FOR LIVE ROLL)'
          : 'GLASS OFF — CLICK PLAYFIELD FOR LIVE ROLL OR CLICK ANY HOLE',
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
