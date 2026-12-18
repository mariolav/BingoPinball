import {
  getCellNumber,
  getMagicSquareInfo,
  evaluateWins,
  areKnobsUnlocked,
  isAllMaxed
} from '../engine/bingoRules.js';

const FLASH_LAMP_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds4x', 'odds5x', 'odds6x', 'odds7x', 'odds8x',
  'bigOdds1x', 'bigOdds2x', 'bigOdds3x', 'bigOdds4x', 'bigOdds5x', 'bigOdds6x', 'bigOdds7x', 'bigOdds8x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10',
  'lampExtra1', 'lampExtra2', 'lampExtra3'
];
const BET_SCAN_IDS = [
  'bigOdds1x', 'bigOdds2x', 'bigOdds3x', 'bigOdds4x',
  'bigOdds5x', 'bigOdds6x', 'bigOdds7x', 'bigOdds8x',
  'odds1x', 'odds2x', 'odds3x', 'odds4x', 'odds5x', 'odds6x', 'odds7x', 'odds8x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10'
];
const BIG_ODDS_IDS = [
  'bigOdds1x', 'bigOdds2x', 'bigOdds3x', 'bigOdds4x',
  'bigOdds5x', 'bigOdds6x', 'bigOdds7x', 'bigOdds8x'
];
const BIG_ODDS_THEMES = [
  'big-odds-lit-ruby',
  'big-odds-lit-amber',
  'big-odds-lit-emerald',
  'big-odds-lit-cyan',
  'big-odds-lit-ruby',
  'big-odds-lit-amber',
  'big-odds-lit-magenta',
  'big-odds-lit-gold'
];
const EXTRA_SCAN_IDS = ['lampExtra1', 'lampExtra2', 'lampExtra3'];
const SQ_NAMES = ['A', 'B', 'C', 'D'];

export function createBackglassUI({ state, getTable, audio, physics, onStartNewGame }) {
  let creditAnimTimer = null;
  let betFlashTimer = null;
  let pendingBetCommit = null;

  function initCreditWheels() {
    for (let w = 0; w < 4; w++) {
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

  function renderCreditWheels(val) {
    const clamped = Math.max(0, Math.min(9999, Math.floor(val)));
    const str = String(clamped).padStart(4, '0');
    for (let w = 0; w < 4; w++) {
      const digit = parseInt(str[w], 10);
      const strip = document.getElementById(`creditWheel${w}`);
      if (strip) strip.style.transform = `translateY(${-digit * 28}px)`;
    }
  }

  function renderScoreReels(val) {
    const clamped = Math.max(0, Math.min(999999, Math.floor(val)));
    const str = String(clamped).padStart(6, '0');
    for (let r = 0; r < 6; r++) {
      const digit = parseInt(str[r], 10);
      const strip = document.getElementById(`scoreReel${r}`);
      if (strip) strip.style.transform = `translateY(${-digit * 46}px)`;
    }
  }

  function saveTableCredits(val) {
    const t = getTable();
    if (!t || !t.id) return;
    const clean = Math.max(0, Math.min(9999, Math.floor(val)));
    if (t.geometry) t.geometry._savedCredits = clean;
    try {
      localStorage.setItem(`bingoPinballCredits_${t.id}`, String(clean));
    } catch (_) {}
  }

  function setCreditsImmediate(val) {
    const clean = Math.max(0, Math.min(9999, Math.floor(val)));
    if (creditAnimTimer) {
      clearInterval(creditAnimTimer);
      creditAnimTimer = null;
    }
    state.credits = clean;
    state.displayedCredits = clean;
    renderCreditWheels(clean);
  }

  function animateCreditsTo(target, withSound = false) {
    saveTableCredits(target);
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

  // Format all-caps status messages into compact, readable Proper/Sentence Case so they fit on 1 line
  function formatStatusText(raw) {
    const s = String(raw || '').trim();
    if (!s) return '';
    // Only convert if the message is predominantly uppercase
    const letters = s.replace(/[^A-Za-z]/g, '');
    const uppers = s.replace(/[^A-Z]/g, '');
    if (letters.length < 4 || uppers.length / letters.length < 0.7) return s;

    let out = s.toLowerCase();
    // Capitalize first letter and letter after sentence punctuation (. ! ? — :)
    out = out.replace(/(^|[.!?—:]\s+)([a-z])/g, (_, sep, ch) => sep + ch.toUpperCase());
    // Preserve common pinball/arcade acronyms & odds tokens
    const keepUpper = {
      'cr': 'CR', 'pts': 'PTS', 'ok': 'OK', 'bg': 'BG', 'svg': 'SVG', 'json': 'JSON',
      'sqlite': 'SQLite', 'bally': 'Bally', 'bingo': 'Bingo', 'magic': 'Magic',
      '1x': '1X', '2x': '2X', '3x': '3X', '4x': '4X', '5x': '5X', '6x': '6X', '7x': '7X', '8x': '8X',
      'a-b-c': 'A-B-C', '1st': '1st', '2nd': '2nd', '3rd': '3rd', '4th': '4th', '5th': '5th'
    };
    out = out.replace(/\b([a-z0-9-]+)\b/g, (word) => keepUpper[word] || word);
    return out;
  }

  function setStatus(msg) {
    const el = document.getElementById('statusBar')
      || document.getElementById('statusText')
      || document.getElementById('statusDisplay')
      || document.getElementById('statusLine');
    if (el) {
      el.textContent = formatStatusText(msg);
      el.title = String(msg || '');
    }
  }

  function clearBetFlashClasses() {
    FLASH_LAMP_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el?.classList.remove('lamp-flash-step');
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
      el?.classList.remove('lamp-flash-award');
      void el.offsetWidth;
      el?.classList.add('lamp-flash-award');
    });
  }

  // Vector Matching Backglass Artwork Renderer (paints themed glass art behind lamps & reels)
  function renderMatchingBackglassArt(table) {
    const bgCanvas = document.getElementById('backglassArtCanvas');
    const panel = document.getElementById('backglassPanel');
    if (!bgCanvas || !panel || !table) return;

    const rect = panel.getBoundingClientRect();
    const w = Math.max(320, Math.round(rect.width || 540));
    const h = Math.max(480, Math.round(rect.height || 780));
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const tw = w * dpr;
    const th = h * dpr;
    if (bgCanvas.width !== tw || bgCanvas.height !== th) {
      bgCanvas.width = tw;
      bgCanvas.height = th;
    }

    const gctx = bgCanvas.getContext('2d');
    gctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    gctx.clearRect(0, 0, w, h);

    // Determine active visual motif (JSON vectorBg preset takes priority over table.artStyle)
    const vName = (table.vectorBg?.name || '').toUpperCase();
    let motif = table.artStyle || 'carnival';
    if (vName.includes('GOLD VAULT')) motif = 'goldVault';
    else if (vName.includes('RED ROCKET')) motif = 'redRocket';
    else if (vName.includes('BLUE ROCKET')) motif = 'blueRocket';
    else if (vName.includes('NEON CYBER')) motif = 'neonCyber';
    else if (vName.includes('SOFIA TIGER')) motif = 'sofiaTigerSoccer';

    const drawStar = (cx, cy, outerR, innerR, spikes = 5) => {
      let rot = (Math.PI / 2) * 3;
      const step = Math.PI / spikes;
      gctx.beginPath();
      gctx.moveTo(cx, cy - outerR);
      for (let i = 0; i < spikes; i++) {
        gctx.lineTo(cx + Math.cos(rot) * outerR, cy + Math.sin(rot) * outerR);
        rot += step;
        gctx.lineTo(cx + Math.cos(rot) * innerR, cy + Math.sin(rot) * innerR);
        rot += step;
      }
      gctx.closePath();
    };

    const drawSunburst = (cx, cy, r, rays, colA, colB) => {
      gctx.save();
      gctx.translate(cx, cy);
      for (let i = 0; i < rays; i++) {
        gctx.fillStyle = i % 2 === 0 ? colA : colB;
        gctx.beginPath();
        gctx.moveTo(0, 0);
        gctx.arc(0, 0, r, (i * Math.PI * 2) / rays, ((i + 1) * Math.PI * 2) / rays);
        gctx.closePath();
        gctx.fill();
      }
      gctx.restore();
    };

    const drawPlanet = (x, y, r, rot, colA, colB, ringCol) => {
      gctx.save();
      gctx.translate(x, y);
      gctx.rotate(rot);
      gctx.strokeStyle = ringCol;
      gctx.lineWidth = Math.max(2.5, r * 0.16);
      gctx.beginPath();
      gctx.ellipse(0, 0, r * 1.9, r * 0.52, 0, 0, Math.PI * 2);
      gctx.stroke();
      const pg = gctx.createRadialGradient(-r * 0.3, -r * 0.3, 2, 0, 0, r);
      pg.addColorStop(0, colA);
      pg.addColorStop(1, colB);
      gctx.fillStyle = pg;
      gctx.beginPath();
      gctx.arc(0, 0, r, 0, Math.PI * 2);
      gctx.fill();
      gctx.strokeStyle = '#fff3c4';
      gctx.lineWidth = Math.max(1.6, r * 0.1);
      gctx.beginPath();
      gctx.ellipse(0, 0, r * 1.9, r * 0.52, 0, 0.18, Math.PI - 0.18);
      gctx.stroke();
      gctx.restore();
    };

    const drawRocket = (x, y, sc, rot, bodyCol, finCol, winCol) => {
      gctx.save();
      gctx.translate(x, y);
      gctx.rotate(rot);
      gctx.scale(sc, sc);
      gctx.fillStyle = '#ffbe3b';
      gctx.beginPath(); gctx.moveTo(-7, 22); gctx.lineTo(0, 44); gctx.lineTo(7, 22); gctx.closePath(); gctx.fill();
      gctx.fillStyle = finCol;
      gctx.beginPath();
      gctx.moveTo(-11, 7); gctx.lineTo(-24, 26); gctx.lineTo(-9, 20); gctx.closePath();
      gctx.moveTo(11, 7); gctx.lineTo(24, 26); gctx.lineTo(9, 20); gctx.closePath();
      gctx.fill();
      gctx.fillStyle = bodyCol;
      gctx.strokeStyle = '#18222c';
      gctx.lineWidth = 1.6;
      gctx.beginPath(); gctx.ellipse(0, 0, 12, 25, 0, 0, Math.PI * 2); gctx.fill(); gctx.stroke();
      gctx.fillStyle = finCol;
      gctx.beginPath(); gctx.arc(0, -15, 9.2, Math.PI, 0, false); gctx.lineTo(0, -29); gctx.closePath(); gctx.fill();
      gctx.fillStyle = winCol;
      gctx.beginPath(); gctx.arc(0, -2, 5.2, 0, Math.PI * 2); gctx.fill(); gctx.stroke();
      gctx.restore();
    };

    const maxR = Math.hypot(w, h) * 0.72;

    if (motif === 'sofiaTigerSoccer') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 22, 'rgba(255, 240, 175, 0.14)', 'rgba(18, 72, 36, 0.12)');
      // Soccer ball & golden tiger stripe accents on the backglass
      gctx.save();
      gctx.translate(w * 0.14, h * 0.26);
      gctx.fillStyle = 'rgba(255, 252, 240, 0.72)';
      gctx.strokeStyle = 'rgba(24, 34, 44, 0.65)';
      gctx.lineWidth = 2;
      gctx.beginPath(); gctx.arc(0, 0, 22, 0, Math.PI * 2); gctx.fill(); gctx.stroke();
      gctx.fillStyle = 'rgba(24, 34, 44, 0.65)';
      gctx.beginPath(); gctx.arc(0, 0, 7, 0, Math.PI * 2); gctx.fill();
      gctx.restore();

      gctx.save();
      gctx.translate(w * 0.86, h * 0.26);
      gctx.fillStyle = 'rgba(255, 198, 64, 0.55)';
      for (let i = -1; i <= 1; i++) {
        gctx.beginPath();
        gctx.ellipse(0, i * 16, 22, 6, -0.2, 0, Math.PI * 2);
        gctx.fill();
      }
      gctx.restore();
    } else if (motif === 'galacticRamp') {
      drawSunburst(w * 0.5, h * 0.42, maxR, 24, 'rgba(72, 214, 240, 0.10)', 'rgba(10, 18, 32, 0.08)');
      const neb = gctx.createRadialGradient(w * 0.5, h * 0.36, 18, w * 0.5, h * 0.36, w * 0.55);
      neb.addColorStop(0, 'rgba(72, 214, 240, 0.32)');
      neb.addColorStop(0.55, 'rgba(199, 50, 50, 0.16)');
      neb.addColorStop(1, 'rgba(0, 0, 0, 0)');
      gctx.fillStyle = neb;
      gctx.fillRect(0, 0, w, h);

      // Sweeping orbital rings
      gctx.strokeStyle = 'rgba(255, 229, 136, 0.24)';
      gctx.lineWidth = 2.2;
      gctx.beginPath();
      gctx.ellipse(w * 0.5, h * 0.44, w * 0.46, h * 0.22, -0.25, 0, Math.PI * 2);
      gctx.stroke();

      drawPlanet(w * 0.15, h * 0.26, 26, -0.35, '#ffd166', '#e76f51', '#f4a261');
      drawRocket(w * 0.85, h * 0.28, 1.35, 0.42, '#f4f1de', '#c73232', '#48d6f0');
    } else if (motif === 'goldVault') {
      drawSunburst(w * 0.5, h * 0.42, maxR, 28, 'rgba(255, 224, 110, 0.14)', 'rgba(0, 0, 0, 0.08)');
      // Giant metallic vault wheel silhouette behind center
      gctx.save();
      gctx.translate(w * 0.5, h * 0.43);
      gctx.strokeStyle = 'rgba(255, 215, 100, 0.32)';
      gctx.lineWidth = 8;
      gctx.beginPath(); gctx.arc(0, 0, Math.min(w, h) * 0.34, 0, Math.PI * 2); gctx.stroke();
      gctx.lineWidth = 3;
      for (let i = 0; i < 12; i++) {
        const a = (i * Math.PI * 2) / 12;
        gctx.beginPath();
        gctx.moveTo(Math.cos(a) * Math.min(w, h) * 0.16, Math.sin(a) * Math.min(w, h) * 0.16);
        gctx.lineTo(Math.cos(a) * Math.min(w, h) * 0.34, Math.sin(a) * Math.min(w, h) * 0.34);
        gctx.stroke();
      }
      gctx.restore();
      // Gold bullion bars flanking lower corners
      for (const [gx, gy, rot] of [[w * 0.12, h * 0.72, -0.18], [w * 0.88, h * 0.72, 0.18]]) {
        gctx.save();
        gctx.translate(gx, gy);
        gctx.rotate(rot);
        gctx.fillStyle = 'rgba(242, 188, 46, 0.55)';
        gctx.strokeStyle = '#fff4a3';
        gctx.lineWidth = 1.5;
        for (const [bx, by] of [[0, 14], [-18, 14], [-9, 0], [9, 0], [0, -14]]) {
          gctx.beginPath();
          gctx.moveTo(bx - 13, by + 6); gctx.lineTo(bx - 8, by - 6);
          gctx.lineTo(bx + 8, by - 6); gctx.lineTo(bx + 13, by + 6);
          gctx.closePath();
          gctx.fill(); gctx.stroke();
        }
        gctx.restore();
      }
    } else if (motif === 'redRocket' || motif === 'blueRocket') {
      const isRed = motif === 'redRocket';
      drawSunburst(
        w * 0.5, h * 0.44, maxR, 22,
        isRed ? 'rgba(255, 232, 168, 0.14)' : 'rgba(110, 230, 255, 0.14)',
        'rgba(10, 22, 48, 0.10)'
      );
      drawPlanet(w * 0.16, h * 0.25, 24, -0.3, isRed ? '#ffd166' : '#6ef3ff', isRed ? '#e76f51' : '#1d6f8a', '#fff3b0');
      drawRocket(w * 0.85, h * 0.28, 1.35, 0.35, '#f4f1de', isRed ? '#e63946' : '#ffcf54', isRed ? '#48d6f0' : '#e63946');
      drawRocket(w * 0.15, h * 0.68, 1.05, -0.45, '#f4f1de', isRed ? '#ffcf54' : '#e63946', '#48d6f0');
    } else if (motif === 'neonCyber') {
      // Synthwave neon horizon grid + concentric cyber rings
      const glow = gctx.createRadialGradient(w * 0.5, h * 0.42, 10, w * 0.5, h * 0.42, w * 0.55);
      glow.addColorStop(0, 'rgba(255, 70, 210, 0.34)');
      glow.addColorStop(0.55, 'rgba(56, 232, 255, 0.16)');
      glow.addColorStop(1, 'rgba(0, 0, 0, 0)');
      gctx.fillStyle = glow;
      gctx.fillRect(0, 0, w, h);

      gctx.strokeStyle = 'rgba(56, 232, 255, 0.24)';
      gctx.lineWidth = 1.4;
      for (let i = 1; i <= 6; i++) {
        gctx.beginPath();
        gctx.arc(w * 0.5, h * 0.44, i * 44, 0, Math.PI * 2);
        gctx.stroke();
      }
      gctx.strokeStyle = 'rgba(255, 71, 194, 0.25)';
      for (let y = h * 0.62; y < h; y += 22) {
        gctx.beginPath(); gctx.moveTo(0, y); gctx.lineTo(w, y); gctx.stroke();
      }
    } else if (motif === 'royalTiger' || motif === 'pinball70s') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 26, 'rgba(255, 218, 102, 0.15)', 'rgba(30, 4, 12, 0.12)');
      // Art-deco diamond lattice along left & right borders
      gctx.strokeStyle = 'rgba(242, 201, 107, 0.28)';
      gctx.lineWidth = 1.6;
      for (const x of [w * 0.08, w * 0.92]) {
        for (let y = 96; y < h - 120; y += 44) {
          gctx.beginPath();
          gctx.moveTo(x, y - 14); gctx.lineTo(x + 14, y);
          gctx.lineTo(x, y + 14); gctx.lineTo(x - 14, y);
          gctx.closePath();
          gctx.stroke();
        }
      }
    } else if (motif === 'starlight') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 20, 'rgba(255, 229, 136, 0.12)', 'rgba(12, 20, 56, 0.12)');
      // Crescent moon upper-left
      gctx.save();
      gctx.fillStyle = 'rgba(255, 229, 136, 0.65)';
      gctx.beginPath(); gctx.arc(w * 0.12, h * 0.22, 24, 0, Math.PI * 2); gctx.fill();
      gctx.globalCompositeOperation = 'destination-out';
      gctx.beginPath(); gctx.arc(w * 0.12 + 10, h * 0.22 - 6, 20, 0, Math.PI * 2); gctx.fill();
      gctx.restore();
    } else if (motif === 'arcade') {
      drawSunburst(w * 0.5, h * 0.44, maxR, 20, 'rgba(255, 232, 148, 0.13)', 'rgba(6, 36, 28, 0.10)');
      // 1961 racing chevrons
      gctx.strokeStyle = 'rgba(255, 224, 128, 0.28)';
      gctx.lineWidth = 3;
      for (let i = 0; i < 3; i++) {
        const y = 84 + i * 26;
        gctx.beginPath();
        gctx.moveTo(w * 0.15, y + 20); gctx.lineTo(w * 0.5, y); gctx.lineTo(w * 0.85, y + 20);
        gctx.stroke();
      }
    } else {
      // Classic 1955 Carnival sunburst & corner starbursts
      drawSunburst(w * 0.5, h * 0.44, maxR, 20, 'rgba(255, 240, 178, 0.11)', 'rgba(15, 78, 98, 0.08)');
      for (const [sx, sy, sr, col] of [
        [w * 0.10, h * 0.24, 14, 'rgba(255, 217, 74, 0.45)'],
        [w * 0.90, h * 0.26, 12, 'rgba(255, 110, 96, 0.45)'],
        [w * 0.11, h * 0.68, 11, 'rgba(110, 243, 255, 0.4)'],
        [w * 0.89, h * 0.68, 13, 'rgba(255, 217, 74, 0.45)']
      ]) {
        gctx.fillStyle = col;
        drawStar(sx, sy, sr, sr * 0.42, 5);
        gctx.fill();
      }
    }
  }


  let coinLightTimer = null;
  function triggerCoinLightShow() {
    runSequentialPayoutAndShowtimeShow(16, 62);
  }

  function applyTableTheme(table) {
    // Upgrade any Bingo table (including saved custom Bingo mods) to full 1X-8X odds
    if (table.mode !== 'pinball' && (!Array.isArray(table.oddsSteps) || table.oddsSteps.length < 8)) {
      table.oddsSteps = [1, 2, 3, 4, 5, 6, 7, 8];
    }
    const isPinballMode = table.mode === 'pinball';
    const leftWing = document.getElementById('oddsLeftWing');
    const rightWing = document.getElementById('oddsRightWing');
    if (leftWing) leftWing?.classList.toggle('hidden', isPinballMode);
    if (rightWing) rightWing?.classList.toggle('hidden', isPinballMode);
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
    const bingoShowtimePanel = document.getElementById('bingoShowtimePanel');
    const pinballView = document.getElementById('pinballBackglassView');
    if (bingoFrameBox) bingoFrameBox?.classList.toggle('hidden', isPinball);
    if (bingoFeatureRow) bingoFeatureRow?.classList.toggle('hidden', isPinball);
    if (bingoExtraStrip) bingoExtraStrip?.classList.toggle('hidden', isPinball);
    if (bingoShowtimePanel) bingoShowtimePanel?.classList.toggle('hidden', isPinball);
    if (pinballView) {
      pinballView?.classList.toggle('hidden', !isPinball);
      pinballView?.classList.toggle('flex', isPinball);
    }

    const isSq = Boolean(table.features?.magicSquares);
    const hasFlippers = Boolean(table.features?.flippers);
    const linesHdr = document.getElementById('magicLinesHeader');
    const sqHdr = document.getElementById('magicSquaresHeader');
    const linesTray = document.getElementById('magicKnobsTray');
    const sqTray = document.getElementById('magicSquaresTray');
    const flipperBar = document.getElementById('flipperBar');

    if (linesHdr) linesHdr?.classList.toggle('hidden', isSq || isPinball);
    if (sqHdr) sqHdr?.classList.toggle('hidden', !isSq || isPinball);
    if (linesTray) {
      linesTray?.classList.toggle('hidden', isSq || isPinball);
      linesTray?.classList.toggle('flex', !isSq && !isPinball);
    }
    if (sqTray) {
      sqTray?.classList.toggle('hidden', !isSq || isPinball);
      sqTray?.classList.toggle('flex', isSq && !isPinball);
    }
    if (flipperBar) {
      flipperBar?.classList.toggle('hidden', !hasFlippers);
      flipperBar?.classList.toggle('grid', hasFlippers);
    }
    renderMatchingBackglassArt(table);
  }

  function openModal(id, focusSectionId = null) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal?.classList.remove('hidden');
    modal?.classList.add('flex');
    if (focusSectionId) {
      const sec = document.getElementById(focusSectionId);
      if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function closeModal(id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal?.classList.add('hidden');
    modal?.classList.remove('flex');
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
    if (hsEl) hsEl.textContent = String(state.highScore).padStart(6, '0');
    const ballNumEl = document.getElementById('pinballBallNum');
    if (ballNumEl) ballNumEl.textContent = String(Math.min(5, Math.max(1, state.ballsShot || (6 - state.ballsRemaining))));

    const bonusTxt = document.getElementById('pinballBonusText');
    if (bonusTxt) bonusTxt.textContent = `${(state.pinballBonus * 1000).toLocaleString()} × ${state.bonusMultiplier}X`;

    const lampSA = document.getElementById('lampShootAgain');
    if (lampSA) lampSA?.classList.toggle('lamp-amber-lit', !state.tilted && state.shootAgain);
    const lampBR = document.getElementById('lampBonusReady');
    if (lampBR) lampBR?.classList.toggle('lamp-green-lit', !state.tilted && state.countingBonus);

    ['A', 'B', 'C'].forEach(k => {
      const el = document.getElementById(`lampLane${k}`);
      if (el) el?.classList.toggle('lamp-amber-lit', !state.tilted && state.abcLit[k]);
    });
    const dtCount = (getTable()?.geometry?.dropTargets || []).length || 5;
    const dtGrid = document.getElementById('dropTargetsGrid');
    if (dtGrid) dtGrid.style.gridTemplateColumns = `repeat(${dtCount}, minmax(0, 1fr))`;
    for (let i = 0; i < 8; i++) {
      const el = document.getElementById(`lampDrop${i}`);
      if (!el) continue;
      el.style.display = i < dtCount ? '' : 'none';
      el?.classList.toggle('lamp-red-lit', !state.tilted && state.dropTargetsDown[i]);
    }
    const m2 = document.getElementById('lampMult2x');
    const m3 = document.getElementById('lampMult3x');
    const m5 = document.getElementById('lampMult5x');
    if (m2) m2?.classList.toggle('lamp-amber-lit', !state.tilted && state.bonusMultiplier >= 2);
    if (m3) m3?.classList.toggle('lamp-amber-lit', !state.tilted && state.bonusMultiplier >= 3);
    if (m5) m5?.classList.toggle('lamp-red-lit', !state.tilted && state.bonusMultiplier >= 5);

    for (let s = 1; s <= 10; s++) {
      const pill = document.getElementById(`bonusStep${s}`);
      if (pill) pill?.classList.toggle('lit', !state.tilted && state.pinballBonus >= s);
    }

    document.getElementById('gamesPlayedDisplay').textContent = String(state.gamesPlayed).padStart(3, '0');
    document.getElementById('ballsLeftDisplay').textContent = String(state.ballsRemaining).padStart(2, '0');
    document.getElementById('winDisplay').textContent = String(Math.floor(state.pinballScore / 100)).padStart(3, '0');
    document.getElementById('lampDanger')?.classList.toggle('lamp-amber-lit', state.tiltMeter >= 55 && !state.tilted);
    document.getElementById('lampTilt')?.classList.toggle('lamp-red-lit', state.tilted);
    document.getElementById('tiltBar').style.width = `${state.tiltMeter}%`;

    const btnBet = document.getElementById('btnBet');
    btnBet.textContent = 'NEW GAME (1 CR)';
    btnBet.disabled = state.countingBonus;

    document.getElementById('btnExtraBall').disabled = true;
    document.getElementById('btnCollect').disabled = true;
    document.getElementById('btnLaunch').disabled = !(physics.ball.active && physics.ball.inLane);
  }

  // === v3.8.3 SEQUENTIAL 1X-8X PAYOUT CHASE + SHOWTIME LIGHT-BOX ENGINE ===
  const SIDE_MEDALLION_IDS = [
    'oddsMedallion0', 'oddsMedallion1', 'oddsMedallion2', 'oddsMedallion3',
    'oddsMedallion4', 'oddsMedallion5', 'oddsMedallion6', 'oddsMedallion7'
  ];
  const RANDOM_FEATURE_IDS = [
    'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
    'lampSpot25', 'lampSpot10', 'lampExtra1', 'lampExtra2', 'lampExtra3'
  ];
  const CENTER_ARROW_IDS = ['centerArrow0', 'centerArrow1', 'centerArrow2', 'centerArrow3'];
  const SHOW_MED_IDS = ['showMed0', 'showMed1', 'showMed2', 'showMed3', 'showMed4'];
  const SHOW_MED_CLASSES = ['med-lit-cyan', 'med-lit-emerald', 'med-lit-gold', 'med-lit-magenta', 'med-lit-ruby'];
  const SHOW_BULB_COUNT = 18;

  let seqChaseTimer = null;
  let attractTimer = null;
  let attractTick = 0;

  function clearShowtimeLights() {
    SIDE_MEDALLION_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el?.classList.remove('bet-scan');
    });
    RANDOM_FEATURE_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el?.classList.remove('bet-flash', 'bet-scan');
    });
    CENTER_ARROW_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el?.classList.remove('arrow-lit');
    });
    for (let i = 0; i < SHOW_BULB_COUNT; i++) {
      const b = document.getElementById(`showBulb${i}`);
      if (b) b?.classList.remove('bulb-lit');
    }
    SHOW_MED_IDS.forEach((id, idx) => {
      const m = document.getElementById(id);
      if (m) m?.classList.remove(SHOW_MED_CLASSES[idx]);
    });
  }

  // Compute longest contiguous lit line (3, 4, or 5) directly from the live 5x5 #bingoGrid
  function computeLiveMaxBingoLine() {
    let best = 0;
    const grid = document.getElementById('bingoGrid');
    if (grid) {
      const cells = grid.querySelectorAll('.bingo-cell');
      if (cells.length === 25) {
        const isLit = (r, c) => cells[r * 5 + c]?.classList.contains('lit') || false;
        const scanLine = (coords) => {
          let run = 0;
          for (const [r, c] of coords) {
            if (isLit(r, c)) {
              run++;
              if (run > best) best = run;
            } else {
              run = 0;
            }
          }
        };
        for (let r = 0; r < 5; r++) scanLine([[r, 0], [r, 1], [r, 2], [r, 3], [r, 4]]);
        for (let c = 0; c < 5; c++) scanLine([[0, c], [1, c], [2, c], [3, c], [4, c]]);
        scanLine([[0, 0], [1, 1], [2, 2], [3, 3], [4, 4]]);
        scanLine([[0, 4], [1, 3], [2, 2], [3, 1], [4, 0]]);
      }
    }
    if (typeof state.bestLineLen === 'number' && state.bestLineLen > best) {
      best = state.bestLineLen;
    }
    if (Array.isArray(state.winningLines)) {
      for (const wl of state.winningLines) {
        const len = (wl && (wl.len || wl.length || (Array.isArray(wl.cells) ? wl.cells.length : 0))) || 0;
        if (len > best) best = len;
      }
    }
    return best;
  }

  // Compute the real longest consecutive lit run (3, 4, or 5 in line) directly from the 5x5 Bingo Card
  function computeBestBingoLineRun() {
    const cells = document.querySelectorAll('#bingoGrid .bingo-cell');
    if (cells.length < 25) return state.bestLineLen || 0;

    const litAt = (r, c) => {
      const el = cells[r * 5 + c];
      return Boolean(el && el?.classList.contains('lit'));
    };

    const lines = [];
    for (let r = 0; r < 5; r++) lines.push([[r, 0], [r, 1], [r, 2], [r, 3], [r, 4]]);
    for (let c = 0; c < 5; c++) lines.push([[0, c], [1, c], [2, c], [3, c], [4, c]]);
    lines.push([[0, 0], [1, 1], [2, 2], [3, 3], [4, 4]]);
    lines.push([[0, 4], [1, 3], [2, 2], [3, 1], [4, 0]]);

    let best = 0;
    for (const line of lines) {
      let cur = 0;
      for (const [r, c] of line) {
        if (litAt(r, c)) {
          cur++;
          if (cur > best) best = cur;
        } else {
          cur = 0;
        }
      }
    }
    return best;
  }

  function applyRestingShowtimeState() {
    const tbl = getTable();
    if (!tbl || tbl.mode === 'pinball' || state.tilted) {
      clearShowtimeLights();
      return;
    }

    // Center Super Odds big readout
    const bigOdds = document.getElementById('centerOddsBigVal');
    if (bigOdds) {
      const curMult = (tbl.oddsSteps && tbl.oddsSteps[state.oddsIndex]) || (state.oddsIndex + 1);
      bigOdds.textContent = `${curMult}X`;
      bigOdds?.classList.toggle('tier-high', state.oddsIndex >= 4);
    }

    // Light the 4 center arrows proportionally to odds progress (1X-2X -> 1, 3X-4X -> 2, 5X-6X -> 3, 7X-8X -> 4)
    const litArrows = Math.min(4, Math.floor(state.oddsIndex / 2) + 1);
    CENTER_ARROW_IDS.forEach((id, idx) => {
      const el = document.getElementById(id);
      if (el) el?.classList.toggle('arrow-lit', idx < litArrows);
    });

    // Detect whether MAGIC LINES / MAGIC SQUARES is active via state flags OR the live DOM lamp
    const magicTitleEl = document.getElementById('lampMagicLines');
    const magicLampLit = Boolean(
      magicTitleEl && (
        magicTitleEl?.classList.contains('lit') ||
        magicTitleEl?.classList.contains('lit-amber') ||
        magicTitleEl?.classList.contains('lit-gold') ||
        magicTitleEl?.classList.contains('lit-green') ||
        magicTitleEl?.classList.contains('on')
      )
    );
    const isMagicActive = Boolean(
      state.magicUnlocked ||
      state.magicLinesUnlocked ||
      state.magicBefore4 ||
      state.magicBefore5 ||
      magicLampLit ||
      (typeof areKnobsUnlocked === 'function' && areKnobsUnlocked(state, tbl))
    );

    // Light Showtime medallions accurately for 3, 4, 5 in line, Magic Active, and 8X Max
    const maxLine = Math.max(state.bestLineLen || 0, computeBestBingoLineRun());
    const medStates = [
      maxLine >= 3 || state.currentWin > 0,
      maxLine >= 4,
      maxLine >= 5,
      isMagicActive,
      state.oddsIndex >= 7
    ];
    SHOW_MED_IDS.forEach((id, idx) => {
      const el = document.getElementById(id);
      if (el) el?.classList.toggle(SHOW_MED_CLASSES[idx], Boolean(medStates[idx]));
    });
  }

  // Gentle vintage carnival bulb-chase while waiting for coin/bet or after a win
  function startShowtimeAttractLoop() {
    if (attractTimer) return;
    attractTimer = setInterval(() => {
      const tbl = getTable();
      if (!tbl || tbl.mode === 'pinball' || state.tilted || seqChaseTimer) return;
      const isIdleOrWin = state.phase === 'BETTING' || state.phase === 'EXTRA_OR_COLLECT' || state.currentWin > 0;
      attractTick = (attractTick + 1) % 60;

      for (let i = 0; i < SHOW_BULB_COUNT; i++) {
        const b = document.getElementById(`showBulb${i}`);
        if (!b) continue;
        if (state.currentWin > 0) {
          // Fast celebratory alternating chase on win!
          b?.classList.toggle('bulb-lit', (i + attractTick) % 2 === 0);
        } else if (isIdleOrWin) {
          // Warm classic 3-bulb marquee marquee chase
          b?.classList.toggle('bulb-lit', (i + attractTick) % 3 === 0);
        } else {
          // Keep jeweled Showtime bulbs chasing smoothly throughout active gameplay!
          b?.classList.toggle('bulb-lit', (i + attractTick) % 3 === 0);
        }
      }
    }, 420);
  }
  startShowtimeAttractLoop();

  // Unified light show:
  //   - 1X..8X Side Medallions ALWAYS chase IN SEQUENCE (0 -> 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7)
  //   - Other feature options (Magic, Before 4/5, Spots, Extra Balls) flash RANDOMLY
  //   - Center arrows & Bottom Showtime Marquee run a synchronized carnival chase!
  function runSequentialPayoutAndShowtimeShow(totalSteps = 10, stepMs = 70) {
    if (seqChaseTimer) {
      clearInterval(seqChaseTimer);
      seqChaseTimer = null;
    }
    const tbl = getTable();
    if (!tbl || tbl.mode === 'pinball') return;
    // v3.9.48 Ascending Credit-Fed Extra Ball (flickers with options, can award on ANY credit fed, higher odds with more credits!)
    if (totalSteps === 12) {
      const gameKey = `${state.gamesPlayed || 0}_${state.ballsShot || 0}`;
      if (state._ebGameKey !== gameKey) {
        state._ebGameKey = gameKey;
        state._ebCreditsFed = 0;
      }
      state._ebCreditsFed = (state._ebCreditsFed || 0) + 1;
      const curEB = Math.max(0, Math.min(3, state.extraBalls || 0));
      if (curEB < 3) {
        // Can happen on ANY credit fed (1st credit ~22%, climbing +11% per extra credit fed up to 88%!)
        const ebChance = Math.min(0.88, 0.11 + state._ebCreditsFed * 0.11 - curEB * 0.08);
        if (Math.random() < ebChance) {
          const nextEB = curEB + 1;
          state.extraBalls = nextEB;
          if ('extraBalls' in state && ebPropFallback(state)) state.extraBalls = nextEB;
          if (typeof state.ballsTotal === 'number') state.ballsTotal = Math.max(state.ballsTotal, 5 + nextEB);
          if (typeof state.maxBalls === 'number') state.maxBalls = Math.max(state.maxBalls, 5 + nextEB);
          if (typeof state.ballsRemaining === 'number') state.ballsRemaining += 1;
          if (typeof state.ballsLeft === 'number') state.ballsLeft += 1;
          const ord = nextEB === 1 ? '1ST' : (nextEB === 2 ? '2ND' : '3RD');
          setTimeout(() => {
            if (audio && audio.playWinChime) audio.playWinChime();
            setStatus(`★ ${ord} EXTRA BALL AWARDED!`);
            updateUI();
          }, totalSteps * stepMs + 40);
        }
      }
    }
    function ebPropFallback(st) { return typeof st.extraBalls === 'number'; }
    // END v3.9.48 Extra Ball






    let step = 0;
    const targetOddsIdx = Math.max(0, Math.min(7, state.oddsIndex || 0));

    seqChaseTimer = setInterval(() => {
      // 1. SEQUENTIAL 1X -> 8X payout ladder chase (never random!)
      const seqIdx = step % SIDE_MEDALLION_IDS.length;
      SIDE_MEDALLION_IDS.forEach((id, i) => {
        const el = document.getElementById(id);
        if (el) el?.classList.toggle('bet-scan', i === seqIdx);
      });

      // 2. Center 4-arrow left-to-right sweep
      const arrIdx = step % CENTER_ARROW_IDS.length;
      CENTER_ARROW_IDS.forEach((id, i) => {
        const el = document.getElementById(id);
        if (el) el?.classList.toggle('arrow-lit', i <= arrIdx);
      });

      // 3. RANDOM arcade twinkle on the non-payout feature lamps
      RANDOM_FEATURE_IDS.forEach(id => {
        const el = document.getElementById(id);
        if (el) el?.classList.toggle('bet-flash', Math.random() < 0.42);
      });

      // 4. Bottom Showtime Light-Box bulbs & medallions chase!
      for (let i = 0; i < SHOW_BULB_COUNT; i++) {
        const b = document.getElementById(`showBulb${i}`);
        if (b) b?.classList.toggle('bulb-lit', (i + step) % 2 === 0);
      }
      const medIdx = step % SHOW_MED_IDS.length;
      SHOW_MED_IDS.forEach((id, i) => {
        const m = document.getElementById(id);
        if (m) m?.classList.toggle(SHOW_MED_CLASSES[i], i === medIdx || i === (medIdx + 2) % SHOW_MED_IDS.length);
      });

      step++;
      if (step >= totalSteps) {
        clearInterval(seqChaseTimer);
        seqChaseTimer = null;
        clearShowtimeLights();
        // Brief highlight settle on the player's current odds medallion
        const settledEl = document.getElementById(`oddsMedallion${targetOddsIdx}`);
        if (settledEl) {
          settledEl?.classList.add('bet-scan');
          setTimeout(() => settledEl?.classList.remove('bet-scan'), 220);
        }
        applyRestingShowtimeState();
      }
    }, stepMs);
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
            // center-16 applied to all Bingo tables below
          }
        } else if (c < 3 && table.features.magicLines) {
          cell.classList.add('magic-col');
        }

        if (isSq ? (r === 2 && c === 2) : num === 16) cell.classList.add('center-16');
        if (!state.tilted && state.litNumbers.has(num)) cell.classList.add('lit');
        if (!state.tilted && state.winCells.has(`${r},${c}`)) cell.classList.add('win-line');
        // Disabled per user request to save computation (kept commented for future use)
        // if (!state.tilted && state.lastLitNumber === num) cell.classList.add('last-drop');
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
      if (el) el.textContent = dirLabels[state.colOffsets[c]] || 'UP';
    }

    const lampMagic = document.getElementById('lampMagicLines');
    const lampTurn = document.getElementById('lampTurnKnobs');
    if (lampMagic) lampMagic.textContent = isSq ? 'MAGIC SQUARES' : 'MAGIC LINES';
    if (lampTurn) lampTurn.textContent = isSq ? 'ROTATE SQUARES NOW' : 'TURN KNOBS NOW';

    lampMagic?.classList.toggle('lamp-amber-lit', !state.tilted && state.magicLinesLevel > 0);
    document.getElementById('lampBefore4th')?.classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 1);
    document.getElementById('lampBefore5th')?.classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 2);
    lampTurn?.classList.toggle('lamp-green-lit', knobsOk);

    for (let c = 0; c < 3; c++) {
      document.getElementById(`knob${c}Up`).disabled = !knobsOk;
      document.getElementById(`knob${c}Down`).disabled = !knobsOk;
    }
    for (let s = 0; s < 4; s++) {
      const sqBtn = document.getElementById(`sq${s}Btn`);
      if (sqBtn) sqBtn.disabled = !knobsOk;
    }

    if (table.mode !== 'pinball' && (!Array.isArray(table.oddsSteps) || table.oddsSteps.length < 8)) {
      table.oddsSteps = [1, 2, 3, 4, 5, 6, 7, 8];
    }
    const safeOddsIdx = Math.max(0, Math.min(state.oddsIndex, table.oddsSteps.length - 1));
    const mult = table.oddsSteps[safeOddsIdx];
    table.oddsSteps.forEach((m, idx) => {
      const lit = !state.tilted && idx <= safeOddsIdx;
      const isCurrentTop = !state.tilted && idx === safeOddsIdx;
      const el = document.getElementById(`odds${m}x`);
      if (el) el?.classList.toggle('lamp-amber-lit', lit);

      const bigEl = document.getElementById(`bigOdds${m}x`);
      if (bigEl) {
        const themeCls = BIG_ODDS_THEMES[idx] || 'big-odds-lit-amber';
        BIG_ODDS_THEMES.forEach(cls => bigEl?.classList.remove(cls));
        bigEl?.classList.toggle(themeCls, lit);
        bigEl?.classList.toggle('big-odds-active', isCurrentTop);
        const p5El = document.getElementById(`bigOdds${m}xP5`);
        const p4El = document.getElementById(`bigOdds${m}xP4`);
        const p3El = document.getElementById(`bigOdds${m}xP3`);
        if (p5El && table.payouts) p5El.textContent = String(table.payouts[5] * m);
        if (p4El && table.payouts) p4El.textContent = String(table.payouts[4] * m);
        if (p3El && table.payouts) p3El.textContent = String(table.payouts[3] * m);
      }
    });
    document.getElementById('pay3').textContent = `${table.payouts[3] * mult} CR`;
    document.getElementById('pay4').textContent = `${table.payouts[4] * mult} CR`;
    document.getElementById('pay5').textContent = `${table.payouts[5] * mult} CR`;
    if (!seqChaseTimer) applyRestingShowtimeState();

    document.getElementById('lampSpot25')?.classList.toggle('lamp-amber-lit', !state.tilted && state.spot25Lit);
    document.getElementById('lampSpot10')?.classList.toggle('lamp-red-lit', !state.tilted && state.spot10Lit);

    for (let i = 1; i <= 3; i++) {
      document.getElementById(`lampExtra${i}`)?.classList.toggle('lamp-amber-lit', state.extraBallsAwarded >= i);
    }

    document.getElementById('gamesPlayedDisplay').textContent = String(state.gamesPlayed).padStart(3, '0');
    document.getElementById('ballsLeftDisplay').textContent = String(state.ballsRemaining).padStart(2, '0');
    document.getElementById('winDisplay').textContent = String(state.currentWin).padStart(3, '0');
    document.getElementById('lampDanger')?.classList.toggle('lamp-amber-lit', state.tiltMeter >= 55 && !state.tilted);
    document.getElementById('lampTilt')?.classList.toggle('lamp-red-lit', state.tilted);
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
    const advanceChance = Math.max(0.38, 0.68 - earnedCount * 0.03);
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

    // v3.9.45 Ascending Credit-Fed Extra Ball (1ST -> 2ND -> 3RD as you feed credits!)
    const curEB = Math.max(0, Math.min(3, state.extraBalls || 0));
    if (curEB < 3 && (state.betsCount || state.betCount || state.oddsIndex || 0) >= 2) {
      const ebChance = curEB === 0 ? 0.34 : (curEB === 1 ? 0.24 : 0.16);
      if (Math.random() < ebChance) {
        state.extraBalls = curEB + 1;
        if (typeof state.ballsTotal === 'number') state.ballsTotal = Math.max(state.ballsTotal, 5 + curEB + 1);
        if (typeof state.maxBalls === 'number') state.maxBalls = Math.max(state.maxBalls, 5 + curEB + 1);
        if (typeof backglass !== 'undefined' && backglass?.setStatus) {
          backglass.setStatus(`★ ${curEB + 1}${curEB === 0 ? 'ST' : (curEB === 1 ? 'ND' : 'RD')} EXTRA BALL LIT!`);
        } else if (typeof setStatus === 'function') {
          setStatus(`★ ${curEB + 1}${curEB === 0 ? 'ST' : (curEB === 1 ? 'ND' : 'RD')} EXTRA BALL LIT!`);
        }
      }
    }
        const m = table.oddsSteps[state.oddsIndex];
        awardLampIds = [`odds${m}x`, `bigOdds${m}x`];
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
      const id1 = BIG_ODDS_IDS[Math.floor(Math.random() * 4)];
      const id2 = BIG_ODDS_IDS[4 + Math.floor(Math.random() * 4)];
      const id3 = scanPool[(step * 3 + Math.floor(Math.random() * scanPool.length)) % scanPool.length];
      for (const fid of [id1, id2, id3]) {
        const fel = document.getElementById(fid);
        if (fel) fel?.classList.add('lamp-flash-step');
      }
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
      if (el) el?.classList.add('lamp-flash-step');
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

  let payoutTimer = null;
  function collectWin(autoNewGame = false) {
    if (state.currentWin <= 0 || state.phase === 'PAYING') return;
    if (payoutTimer) {
      clearInterval(payoutTimer);
      payoutTimer = null;
    }
    if (creditAnimTimer) {
      clearInterval(creditAnimTimer);
      creditAnimTimer = null;
    }

    const totalPrize = state.currentWin;
    let paidSoFar = 0;
    state.phase = 'PAYING';
    state.displayedCredits = state.credits;
    audio.playWinChime();
    setStatus(`PAYING ${totalPrize} CREDITS...`);
    updateUI();

    // Brisk mechanical stepping for huge 8X wins so 600 CR pays out smoothly with authentic 'toc' cadence
    const stepMs = totalPrize > 200 ? 22 : (totalPrize > 60 ? 36 : 58);

    const finishPayout = () => {
      if (payoutTimer) {
        clearInterval(payoutTimer);
        payoutTimer = null;
      }
      saveTableCredits(state.credits);
      if (state.currentWin > 0 && state.credits >= 9999) {
        setStatus(`COUNTER FULL (9999)! PAID ${paidSoFar} CR — ${state.currentWin} CR REMAINING IN WON.`);
      } else {
        setStatus(`PAID ${paidSoFar} CREDITS! PRESS BET / ADVANCE FOR NEXT GAME.`);
      }
      state.phase = 'EXTRA_OR_COLLECT';
      updateUI();
      if (autoNewGame && state.currentWin === 0) {
        setTimeout(() => onStartNewGame(true), 260);
      }
    };

    payoutTimer = setInterval(() => {
      if (state.currentWin <= 0 || state.credits >= 9999) {
        finishPayout();
        return;
      }
      // Step 1 credit at a time (or 2 on mega 250+ wins while finishing 1-by-1 at the end)
      const chunk = (state.currentWin > 250 && state.credits + 2 <= 9999) ? 2 : 1;
      state.credits += chunk;
      state.displayedCredits = state.credits;
      state.currentWin -= chunk;
      paidSoFar += chunk;

      renderCreditWheels(state.displayedCredits);
      const winEl = document.getElementById('winDisplay');
      if (winEl) winEl.textContent = String(state.currentWin).padStart(3, '0');
      audio.playCounterStep();

      if (state.currentWin <= 0 || state.credits >= 9999) {
        finishPayout();
      }
    }, stepMs);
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

  // === v3.9.0 Clean ☰ MENU Pull-Down & Bet/Advance Showtime Hook ===
  (function initCabinetMenuDropdown() {
    const menuBtn = document.getElementById('btnCabMenu');
    const menuDrop = document.getElementById('cabMenuDropdown');
    const editBtn = document.getElementById('btnEditMode');
    if (!menuBtn || !menuDrop) return;

    const closeMenu = () => {
      menuDrop?.classList.add('hidden');
      menuDrop?.classList.remove('flex');
    };

    menuBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      const willOpen = menuDrop?.classList.contains('hidden');
      menuDrop?.classList.toggle('hidden', !willOpen);
      menuDrop?.classList.toggle('flex', willOpen);
    });

    document.addEventListener('click', (e) => {
      if (!menuDrop.contains(e.target) && e.target !== menuBtn) {
        closeMenu();
      }
    });

    // Move all right-side marquee utility buttons (Edit, Test, Tilt 0.7°, Sound) cleanly into the dropdown
    const headerRow = editBtn ? editBtn.parentElement : null;
    if (headerRow) {
      const histItem = document.getElementById('menuItemHistory');
      const toMove = Array.from(headerRow.children).filter(
        el => el.tagName === 'BUTTON' && el.id !== 'btnCabMenu'
      );
      for (const btn of toMove) {
        if (histItem) menuDrop.insertBefore(btn, histItem);
        else menuDrop.appendChild(btn);
        // Close dropdown automatically when clicking Edit or Test
        if (btn.id === 'btnEditMode' || btn.id === 'btnTestMode') {
          btn.addEventListener('click', closeMenu);
        }
      }
    }

    // Wire 📜 HISTORY inside menu & hide the floating playfield History button so the table stays clean
    const histMenuBtn = document.getElementById('menuItemHistory');
    const floatingHistBtn = document.getElementById('btnTableHistory');
    if (floatingHistBtn) floatingHistBtn?.classList.add('hidden');
    if (histMenuBtn) {
      histMenuBtn.addEventListener('click', () => {
        closeMenu();
        if (audio?.ensureContext) audio.ensureContext();
        if (audio?.playRelayClick) audio.playRelayClick(1.15);
        openModal('historyModal');
      });
    }
  })();

  // Guarantee BET / ADVANCE button always fires the vivid 5-box Showtime + Sequential 1X->8X light show
  const _startBetBtn = document.getElementById('btnStartGame');
  if (_startBetBtn) {
    _startBetBtn.addEventListener('click', () => {
      setTimeout(() => {
        const tbl = getTable();
        if (tbl && tbl.mode !== 'pinball' && !state.tilted && state.phase === 'BETTING') {
          runSequentialPayoutAndShowtimeShow(14, 58);
        }
      }, 15);
    });
  }

  window.addEventListener('resize', () => {
    const t = getTable && getTable();
    if (t) renderMatchingBackglassArt(t);
  });

  return {
    initCreditWheels,
    renderMatchingBackglassArt,
    animateCreditsTo,
    triggerCoinLightShow,
    setCreditsImmediate,
    saveTableCredits,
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
