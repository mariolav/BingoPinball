import { applySpringWallBounce, springLog } from './springRail.js';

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
  const standupTargets = [];
  const outlanes = [];
  const wireRamps = [];
  const rolloverStars = [];
  const textItems = [];
  let spinner = null;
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


  function normalizeApronCards(g, tbl) {
    if (!g) return [];
    const defaults = [
      {
        id: 'magic', x: 28, y: 698, w: 122, h: 58,
        title: `${(tbl && tbl.name) || 'PINBALL'} • RULES`,
        lines: ['HIT TARGETS & BUMPERS', 'TO BUILD BONUS!', 'KEEP BALL IN PLAY', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#9e1924'
      },
      {
        id: 'stars', x: 278, y: 698, w: 122, h: 58,
        title: 'LIGHTS & BONUS',
        lines: ['POP BUMPERS: 100 PTS', 'SAUCER: 1,000 + BONUS', 'OUTLANES: 1,000 PTS', 'Z / SHIFT TO FLIP'],
        cta: 'CLICK FOR RULES', accent: '#b83214'
      }
    ];
    if (!Array.isArray(g.apronCards) || g.apronCards.length === 0) {
      g.apronCards = defaults.map(d => ({ ...d, lines: [...d.lines] }));
    }
    g.apronCards.forEach((card, i) => {
      const def = defaults[i] || defaults[0];
      if (!card || typeof card !== 'object') {
        g.apronCards[i] = { ...def, lines: [...def.lines] };
        return;
      }
      if (!Number.isFinite(card.w) || card.w < 60 || card.w > 220) card.w = def.w;
      if (!Number.isFinite(card.h) || card.h < 36 || card.h > 130) card.h = def.h;
      if (!Number.isFinite(card.x) || card.x < 10 || card.x > 406 - card.w) card.x = def.x;
      if (!Number.isFinite(card.y) || card.y < 10 || card.y > 758 - card.h) card.y = def.y;
      if (!Array.isArray(card.lines)) card.lines = [...def.lines];
      if (!card.title) card.title = def.title;
      if (!card.cta) card.cta = def.cta;
      if (!card.accent) card.accent = def.accent;
    });
    if (g.apronCards.length >= 2) {
      const c0 = g.apronCards[0];
      const c1 = g.apronCards[1];
      if (Math.hypot(c0.x - c1.x, c0.y - c1.y) < 16 && c0.y < 160) {
        c0.x = defaults[0].x; c0.y = defaults[0].y; c0.w = defaults[0].w; c0.h = defaults[0].h;
        c1.x = defaults[1].x; c1.y = defaults[1].y; c1.w = defaults[1].w; c1.h = defaults[1].h;
      }
    }
    return g.apronCards;
  }

  // Expand curved guide lines (quadratic Bezier cx, cy) into smooth 8-segment physics walls
  function pushWallWithCurve(seg) {
    if (typeof seg.cx === 'number' && typeof seg.cy === 'number') {
      const STEPS = 8;
      let px = seg.x1;
      let py = seg.y1;
      for (let i = 1; i <= STEPS; i++) {
        const t = i / STEPS;
        const u = 1 - t;
        const nx = u * u * seg.x1 + 2 * u * t * seg.cx + t * t * seg.x2;
        const ny = u * u * seg.y1 + 2 * u * t * seg.cy + t * t * seg.y2;
        wallSegments.push({ x1: px, y1: py, x2: nx, y2: ny, isSpring: Boolean(seg.isSpring) });
        px = nx;
        py = ny;
      }
    } else {
      wallSegments.push({ ...seg, isSpring: Boolean(seg.isSpring) });
    }
  }

  // Build live holes array from custom per-hole coordinates (g.holes) or legacy g.holeRows
  function syncHolesFromGeom(g, preserveOccupied = false) {
    const prevOccupied = new Set();
    if (preserveOccupied) {
      for (const h of holes) {
        if (h.occupied && !h.isReturn && !h.isOuthole) prevOccupied.add(h.num);
      }
    }
    holes.length = 0;

    if (Array.isArray(g.holes) && g.holes.length > 0) {
      for (const ch of g.holes) {
        holes.push({
          x: ch.x,
          y: ch.y,
          r: ch.r || g.HOLE_R,
          num: ch.num,
          badgeColor: ch.badgeColor || 'red',
          occupied: prevOccupied.has(ch.num),
          isReturn: false,
          isOuthole: false
        });
      }
    } else if (Array.isArray(g.holeRows)) {
      for (const row of g.holeRows) {
        row.xs.forEach((x, idx) => {
          const num = row.nums[idx];
          holes.push({
            x,
            y: row.y,
            r: g.HOLE_R,
            num,
            badgeColor: row.colors[idx],
            occupied: prevOccupied.has(num),
            isReturn: false,
            isOuthole: false
          });
        });
      }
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

    if (preserveOccupied) {
      settledBalls.length = 0;
      for (const h of holes) {
        if (h.occupied) settledBalls.push({ x: h.x, y: h.y, num: h.num });
      }
    }
  }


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

  // v3.9.11 Normalize any Standup Bank into a 4-point moldable housing [FL, FR, BR, BL] + 1/2/3 targets
  function buildDefaultStandupPts(su) {
    const cx = Number.isFinite(su.x) ? su.x : 214;
    const cy = Number.isFinite(su.y) ? su.y : 300;
    const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
    const r = su.r || 10;
    const halfW = count === 1 ? r * 1.45 : (count === 2 ? r * 2.35 : r * 3.25);
    const frontD = r * 0.55;
    const backD = r * 1.05;
    const rot = su.rot || 0;
    const cos = Math.cos(rot);
    const sin = Math.sin(rot);
    const rotPt = (lx, ly) => ({
      x: Math.round((cx + lx * cos - ly * sin) * 10) / 10,
      y: Math.round((cy + lx * sin + ly * cos) * 10) / 10
    });
    // [0]=FL, [1]=FR (active target face), [2]=BR, [3]=BL (wall-molding back edge)
    return [
      rotPt(-halfW, frontD),
      rotPt(halfW, frontD),
      rotPt(halfW * 0.92, -backD),
      rotPt(-halfW * 0.92, -backD)
    ];
  }

  function getStandupDiscs(su) {
    const pts = su.pts;
    const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
    const p0 = pts[0];
    const p1 = pts[1];
    const cx = (pts[0].x + pts[1].x + pts[2].x + pts[3].x) / 4;
    const cy = (pts[0].y + pts[1].y + pts[2].y + pts[3].y) / 4;
    const fx = p1.x - p0.x;
    const fy = p1.y - p0.y;
    const fLen = Math.hypot(fx, fy) || 1;
    let nx = -fy / fLen;
    let ny = fx / fLen;
    const mx = (p0.x + p1.x) / 2;
    const my = (p0.y + p1.y) / 2;
    if ((mx - cx) * nx + (my - cy) * ny < 0) {
      nx = -nx;
      ny = -ny;
    }
    const discR = Math.max(5.5, Math.min((su.r || 10) * 0.78, (fLen / (count * 2.35))));
    const discs = [];
    for (let k = 0; k < count; k++) {
      const t = (k + 0.5) / count;
      discs.push({
        x: p0.x + fx * t + nx * (discR * 0.42),
        y: p0.y + fy * t + ny * (discR * 0.42),
        r: discR,
        nx,
        ny
      });
    }
    return discs;
  }

  function syncStandupTargets(g) {
    standupTargets.length = 0;
    for (const su of (g?.standupTargets || [])) {
      const pts = (Array.isArray(su.pts) && su.pts.length === 4)
        ? su.pts.map(p => ({ x: p.x, y: p.y }))
        : buildDefaultStandupPts(su);
      const count = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
      const cx = (pts[0].x + pts[1].x + pts[2].x + pts[3].x) / 4;
      const cy = (pts[0].y + pts[1].y + pts[2].y + pts[3].y) / 4;
      standupTargets.push({
        ...su,
        x: cx,
        y: cy,
        count,
        pts,
        flash: 0,
        discFlashes: [0, 0, 0],
        discHitDark: [false, false, false],
        relightTimer: 0,
        cooldown: 0
      });
    }
  }

  function loadTable(nextTable) {
    table = nextTable;
    const g = table.geometry;

    holes.length = 0;
    posts.length = 0;
    syncStandupTargets(g);
    starTargets.length = 0;
    wallSegments.length = 0;
    settledBalls.length = 0;
    apronCards.length = 0;
    flippers.length = 0;
    popBumpers.length = 0;
    slingshots.length = 0;
    rolloverLanes.length = 0;
    dropTargets.length = 0;
    standupTargets.length = 0;
    outlanes.length = 0;
    rolloverStars.length = 0;
    textItems.length = 0;
    spinner = null;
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
    for (const seg of (g.wallSegments || [])) pushWallWithCurve(seg);
    for (const card of normalizeApronCards(g, nextTable)) apronCards.push({ ...card, hover: false });
    for (const fl of (g.flippers || [])) flippers.push({ ...fl, angle: fl.restAngle, pressed: false, omega: 0 });
    for (const pb of (g.popBumpers || [])) popBumpers.push({ ...pb, flash: 0 });
    for (const sl of (g.slingshots || [])) slingshots.push({ ...sl, flash: 0, cooldown: 0 });
    for (const rl of (g.rolloverLanes || [])) rolloverLanes.push({ ...rl, flash: 0, cooldown: 0 });
    for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });
    for (const su of (g.standupTargets || [])) standupTargets.push({ ...su, flash: 0, cooldown: 0 });
    for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });
    syncWireRamps(g);
    for (const rs of (g.rolloverStars || [])) rolloverStars.push({ ...rs, flash: 0, cooldown: 0 });
    for (const ti of (g.textItems || [])) textItems.push({ ...ti, flash: 0, cooldown: 0 });
    if (g.spinner) spinner = { ...g.spinner, angle: 0, spinVel: 0, accum: 0, cooldown: 0, flash: 0 };
    saucer = g.saucer ? { ...g.saucer, holdTimer: 0, cooldown: 0, flash: 0 } : null;
  }

  function setFlipper(side, pressed) {
    if ((!table?.features?.flippers && flippers.length === 0) || state.tilted) return;
    for (const fl of flippers) {
      if (fl.side === side && fl.pressed !== pressed) {
        fl.pressed = pressed;
        if (audio.playFlipperSnap) audio.playFlipperSnap(pressed);
      }
    }
  }

  function resetDropTargets(bank = null) {
    dropTargets.forEach((dt, idx) => {
      if (bank && dt.bank !== bank) return;
      dt.down = false;
      dt.flash = 0.8;
      if (state.dropTargetsDown) state.dropTargetsDown[idx] = false;
    });
  }


  // Live-sync edited geometry from the Visual Table Editor without resetting active ball
  function reloadGeometry(nextTable) {
    if (window.__springTraceActive) springLog('PHYSICS_RELOAD_GEOM_START');
    table = nextTable;
    const g = table.geometry;
    syncHolesFromGeom(g, true);
    posts.length = 0;
    syncStandupTargets(g);
    wallSegments.length = 0;
    popBumpers.length = 0;
    slingshots.length = 0;
    dropTargets.length = 0;
    standupTargets.length = 0;
    rolloverLanes.length = 0;
    outlanes.length = 0;
    rolloverStars.length = 0;
    textItems.length = 0;
    starTargets.length = 0;

    for (const p of (g.posts || [])) posts.push({ ...p });
    for (const seg of (g.wallSegments || [])) pushWallWithCurve(seg);
    for (const pb of (g.popBumpers || [])) popBumpers.push({ ...pb, flash: 0 });
    for (const sl of (g.slingshots || [])) slingshots.push({ ...sl, flash: 0, cooldown: 0 });
    for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });
    for (const su of (g.standupTargets || [])) standupTargets.push({ ...su, flash: 0, cooldown: 0 });
    for (const rl of (g.rolloverLanes || [])) rolloverLanes.push({ ...rl, flash: 0, cooldown: 0 });
    for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });
    syncWireRamps(g);
    for (const rs of (g.rolloverStars || [])) rolloverStars.push({ ...rs, flash: 0, cooldown: 0 });
    for (const ti of (g.textItems || [])) textItems.push({ ...ti, flash: 0, cooldown: 0 });
    for (const st of (g.starTargets || [])) starTargets.push({ ...st, flash: 0, cooldown: 0 });
    saucer = g.saucer ? { ...g.saucer, holdTimer: 0, cooldown: 0, flash: 0 } : null;
    if (g.spinner) spinner = { ...g.spinner, angle: 0, spinVel: 0, accum: 0, cooldown: 0, flash: 0 };
    flippers.length = 0;
    for (const fl of (g.flippers || [])) {
      flippers.push({ ...fl, angle: fl.restAngle, pressed: false, omega: 0 });
    }
    apronCards.length = 0;
    for (const card of (typeof normalizeApronCards === 'function' ? normalizeApronCards(g, nextTable) : (g.apronCards || []))) {
      apronCards.push({ ...card, hover: false });
    }
  }

  function resetBalls() {
    for (const su of standupTargets) { su.discHitDark = [false, false, false]; su.relightTimer = 0; }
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
    if (spinner) { spinner.spinVel = 0; spinner.accum = 0; spinner.cooldown = 0; spinner.flash = 0; }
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

    // Hold ball at pointer in Table Editor to touch-test bumpers, targets, lanes & scoring
  // v3.9.6 Dedicated Live Plunger Pull & Launch while inside 🛠️ EDIT Mode
  let editPlungerTimer = null;

  function startEditPlunger() {
    if (!table) return false;
    const g = table.geometry;
    const effLaneX = Math.max(g.LANE_X || 420, 420);
    // Load a live ball into the shooter lane ready to pull & launch
    ball.active = true;
    ball.inLane = true;
    ball.heldByEditor = false;
    ball.onRamp = null;
    ball.x = (effLaneX + 3 + 446) / 2;
    ball.y = g.PF_H - 96;
    ball.vx = 0;
    ball.vy = 0;
    ball.stuckTimer = 0;
    plungerPull = 0.04;

    if (editPlungerTimer) clearInterval(editPlungerTimer);
    editPlungerTimer = setInterval(() => {
      plungerPull = Math.min(1.0, plungerPull + 0.024);
    }, 16);
    return true;
  }

  function releaseEditPlunger() {
    if (editPlungerTimer) {
      clearInterval(editPlungerTimer);
      editPlungerTimer = null;
    }
    if (!table || !ball.active || !ball.inLane) {
      plungerPull = 0;
      return false;
    }
    const power = Math.max(0.22, plungerPull);
    plungerPull = 0;
    ball.vx = (Math.random() - 0.5) * 0.15;
    ball.vy = -(10.8 + power * 13.8);
    if (audio.playPlungerRelease) audio.playPlungerRelease(power);
    else if (audio.playRelayClick) audio.playRelayClick(1.25);
    return true;
  }

  function holdTestBallAt(x, y) {
    if (!table) return false;
    const g = table.geometry;
    const cx = Math.max(24 + g.BALL_R, Math.min(g.LANE_X - g.BALL_R - 2, x));
    const cy = Math.max(24 + g.BALL_R, Math.min(g.PF_H - 40, y));
    ball.active = true;
    ball.inLane = false;
    ball.heldByEditor = true;
    ball.x = cx;
    ball.y = cy;
    ball.vx = 0;
    ball.vy = 0;
    ball.stuckTimer = 0;
    ball.onRamp = null;
    return true;
  }

  function releaseHeldTestBall(x, y) {
    if (!table) return false;
    const g = table.geometry;
    const cx = Math.max(24 + g.BALL_R, Math.min(g.LANE_X - g.BALL_R - 2, x));
    const cy = Math.max(24 + g.BALL_R, Math.min(g.PF_H - 40, y));
    ball.active = true;
    ball.inLane = false;
    ball.heldByEditor = false;
    ball.x = cx;
    ball.y = cy;
    ball.vx = (Math.random() - 0.5) * 0.35;
    ball.vy = 0.25;
    ball.stuckTimer = 0;
    ball.onRamp = null;
    audio.playRelayClick(1.15);
    onStatus(`DROPPED BALL AT (${Math.round(cx)}, ${Math.round(cy)}) — LIVE PHYSICS ACTIVE.`);
    onUiUpdate();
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
    ball.onRamp = null;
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
    const effLaneX = Math.max(g.LANE_X || 420, 420);
    ball.x = (effLaneX + 3 + 446) / 2;
    ball.y = g.PF_H - 96;
    ball.vx = 0;
    ball.vy = 0;
    ball.stuckTimer = 0;
    ball.onRamp = null;
    plungerPull = 0;
    state.currentBallShot = false;
    for (const ol of outlanes) ol.kickReady = Boolean(ol.kickback);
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
    for (const p of posts) { p.flash = Math.max(0, (p.flash || 0) - dt * 3.5); p.cooldown = Math.max(0, (p.cooldown || 0) - dt); }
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

        // When holding a test ball in Table Editor, keep it glued to pointer and test live hits/scores!
    if (ball.heldByEditor) {
      const gBallR = g.BALL_R;
      for (const pb of popBumpers) {
        pb.holdCd = Math.max(0, (pb.holdCd || 0) - dt);
        if (pb.holdCd <= 0 && Math.hypot(ball.x - pb.x, ball.y - pb.y) < gBallR + pb.r) {
          pb.holdCd = 0.32;
          pb.flash = 1.0;
          const pts = pb.lit ? (pb.litPoints ?? pb.points * 2) : (pb.points ?? 100);
          if (audio.playPopBumper) audio.playPopBumper(1.0);
          if (onPinballEvent) onPinballEvent({ type: 'bumper', points: pts, x: pb.x, y: pb.y });
        }
      }
      for (const sl of slingshots) {
        if (sl.cooldown <= 0) {
          const mx = (sl.ax + sl.bx + sl.cx) / 3;
          const my = (sl.ay + sl.by + sl.cy) / 3;
          if (Math.hypot(ball.x - mx, ball.y - my) < 28) {
            sl.cooldown = 0.35;
            sl.flash = 1.0;
            const pts = sl.lit ? (sl.litPoints ?? sl.points * 2) : (sl.points ?? 10);
            if (audio.playSlingshot) audio.playSlingshot();
            if (onPinballEvent) onPinballEvent({ type: 'slingshot', points: pts, x: mx, y: my });
          }
        }
      }
      for (const dtItem of dropTargets) {
        if (!dtItem.down && Math.hypot(ball.x - dtItem.x, ball.y - dtItem.y) < gBallR + (dtItem.r || 10)) {
          dtItem.down = true;
          dtItem.flash = 1.0;
          const pts = dtItem.lit ? (dtItem.litPoints ?? dtItem.points * 2) : (dtItem.points ?? 500);
          if (audio.playDropTarget) audio.playDropTarget();
          if (onPinballEvent) onPinballEvent({ type: 'dropTarget', id: dtItem.id, bank: dtItem.bank, points: pts, x: dtItem.x, y: dtItem.y });
        }
      }
      for (const su of standupTargets) {
        if (su.cooldown <= 0 && Math.hypot(ball.x - su.x, ball.y - su.y) < gBallR + (su.r || 11)) {
          su.cooldown = 0.35;
          su.flash = 1.0;
          const pts = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
          if (audio.playDropTarget) audio.playDropTarget();
          else audio.playPostThud(0.8);
          if (onPinballEvent) onPinballEvent({ type: 'standup', points: pts, x: su.x, y: su.y });
        }
      }
      for (const rl of rolloverLanes) {
        if (rl.cooldown <= 0 && Math.hypot(ball.x - rl.x, ball.y - rl.y) < (rl.r || 13) + gBallR * 0.5) {
          rl.cooldown = 0.55;
          rl.flash = 1.0;
          const pts = rl.lit ? (rl.litPoints ?? 1000) : (rl.points ?? 500);
          audio.playStarSpot();
          if (onPinballEvent) onPinballEvent({ type: 'rollover', id: rl.id, points: pts, x: rl.x, y: rl.y });
        }
      }
      for (const ol of outlanes) {
        if (ol.cooldown <= 0 && Math.hypot(ball.x - ol.x, ball.y - ol.y) < (ol.r || 12) + gBallR * 0.5) {
          ol.cooldown = 0.65;
          ol.flash = 1.0;
          const pts = ol.lit ? (ol.litPoints ?? 2000) : (ol.points ?? 1000);
          audio.playStarSpot();
          if (onPinballEvent) onPinballEvent({ type: 'outlane', id: ol.id, points: pts, x: ol.x, y: ol.y });
        }
      }
      if (spinner && spinner.cooldown <= 0 && Math.abs(ball.x - spinner.x) < (spinner.w || 28) * 0.7 && Math.abs(ball.y - spinner.y) < 14) {
        spinner.cooldown = 0.35;
        spinner.spinVel = 24;
        spinner.flash = 1.0;
      }
      if (saucer && saucer.cooldown <= 0 && Math.hypot(ball.x - saucer.x, ball.y - saucer.y) < (saucer.r || 15) + gBallR * 0.4) {
        saucer.cooldown = 0.65;
        saucer.flash = 1.0;
        const pts = saucer.lit ? (saucer.litPoints ?? 2000) : (saucer.points ?? 1000);
        audio.playHoleDrop();
        if (onPinballEvent) onPinballEvent({ type: 'saucer', points: pts, x: saucer.x, y: saucer.y });
      }
      for (const rs of rolloverStars) {
        if (rs.cooldown <= 0 && Math.hypot(ball.x - rs.x, ball.y - rs.y) < (rs.r || 16) + gBallR * 0.45) {
          rs.cooldown = 0.55;
          rs.flash = 1.0;
          const pts = rs.lit ? (rs.litPoints ?? 1000) : (rs.points ?? 100);
          audio.playStarSpot();
          if (onPinballEvent && pts > 0) onPinballEvent({ type: 'rolloverStar', lit: Boolean(rs.lit), points: pts, x: rs.x, y: rs.y });
        }
      }
      for (const ti of textItems) {
        const pts = ti.lit ? (ti.litPoints ?? 0) : (ti.points ?? 0);
        if (pts > 0 && ti.cooldown <= 0) {
          const halfW = Math.max(20, (ti.text || 'TEXT').length * (ti.size || 12) * 0.34);
          const halfH = Math.max(10, (ti.size || 12) * 0.75);
          if (Math.abs(ball.x - ti.x) < halfW && Math.abs(ball.y - ti.y) < halfH) {
            ti.cooldown = 0.6;
            ti.flash = 1.0;
            audio.playStarSpot();
            if (onPinballEvent) onPinballEvent({ type: 'textHit', text: ti.text, points: pts, x: ti.x, y: ti.y });
          }
        }
      }
      for (const p of posts) {
        p.holdCd = Math.max(0, (p.holdCd || 0) - dt);
        if (p.holdCd <= 0 && (p.points || p.litPoints) && Math.hypot(ball.x - p.x, ball.y - p.y) < gBallR + p.r) {
          p.holdCd = 0.35;
          const pts = p.lit ? (p.litPoints ?? p.points * 2) : (p.points ?? 0);
          if (pts > 0) {
            audio.playPostThud(0.6);
            if (onPinballEvent) onPinballEvent({ type: 'bumper', points: pts, x: p.x, y: p.y });
          }
        }
      }
      return;
    }

    for (const wr of wireRamps) {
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

    for (const su of standupTargets) {
      su.flash = Math.max(0, su.flash - dt * 4.5);
      su.cooldown = Math.max(0, su.cooldown - dt);
      if (su.discFlashes) {
        for (let k = 0; k < su.discFlashes.length; k++) su.discFlashes[k] = Math.max(0, su.discFlashes[k] - dt * 4.5);
      }
      if (su.relightTimer > 0) {
        su.relightTimer = Math.max(0, su.relightTimer - dt);
        if (su.relightTimer === 0 && su.discHitDark) {
          su.discHitDark = [false, false, false];
          su.flash = 0.7;
        }
      }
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

      const effLaneX = Math.max(g.LANE_X || 420, 420);
      const effGateY = Math.max(g.GATE_PIVOT_Y || 158, 192);
      if (ball.inLane) {
        if (ball.y > effGateY && ball.x - g.BALL_R < effLaneX + 3) {
          ball.x = effLaneX + 3 + g.BALL_R;
          ball.vx = Math.abs(ball.vx) * 0.5;
        }
        if (ball.y > g.PF_H - 96 && ball.vy > 0) {
          ball.y = g.PF_H - 96;
          ball.vy = 0;
          ball.vx = 0;
        }
        if (ball.y < effGateY && ball.x < effLaneX - 2) {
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

      const gateLimitX = effLaneX - 4 - g.BALL_R;
      if (!ball.inLane && ball.y < effGateY + 8 && ball.x > gateLimitX) {
        ball.x = gateLimitX;
        if (ball.vx > -0.2) {
          // Gentle mechanical coil-spring rebound (not an electronic kicker)
          const softRebound = Math.max(1.35, Math.min(3.5, Math.abs(ball.vx) * 0.62 + 0.55));
          ball.vx = -softRebound;
          ball.vy = ball.vy * 0.78 + 0.32;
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
              const wBounce = seg.isSpring ? 1.94 : 1.58;
              ball.vx -= wBounce * dot * nx;
              ball.vy -= wBounce * dot * ny;
              if (seg.isSpring) {
                if (Math.abs(dot) < 2.2) {
                  ball.vx += nx * 0.65;
                  ball.vy += ny * 0.45;
                }
                if (Math.abs(dot) > 0.7) audio.playPostThud(Math.min(1, Math.abs(dot) / 5));
              }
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
                if (onPinballEvent) onPinballEvent({ type: 'slingshot', points: (sl.lit && sl.litPoints ? sl.litPoints : (sl.points ?? 10)), x: px, y: py });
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
              if (onPinballEvent) onPinballEvent({ type: 'bumper', points: (pb.lit && pb.litPoints ? pb.litPoints : (pb.points ?? 100)), x: pb.x, y: pb.y });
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
              if (onPinballEvent) onPinballEvent({ type: 'dropTarget', id: dtItem.id, bank: dtItem.bank || 'all', points: dtItem.points, x: dtItem.x, y: dtItem.y });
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
              if (onPinballEvent) onPinballEvent({ type: 'rollover', id: rl.id, points: 500, x: rl.x, y: rl.y });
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
            if (onPinballEvent) onPinballEvent({ type: 'saucer', points: saucer.points, x: saucer.x, y: saucer.y });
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





        // === v3.9.61 START Upper-Right Gate Spring Door Bounce ===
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

        // v3.9.11 Moldable 1/2/3-Target Standup Banks (realistic damped target rebound — NOT bouncy!)
        for (const su of standupTargets) {
          const pts = su.pts;
          if (!pts || pts.length !== 4) continue;
          const discs = getStandupDiscs(su);
          let hitTarget = false;

          // 1. Check the 1, 2, or 3 front target discs first (soft damped leaf-switch target rebound)
          for (let k = 0; k < discs.length; k++) {
            const dObj = discs[k];
            const dx = ball.x - dObj.x;
            const dy = ball.y - dObj.y;
            const dist = Math.hypot(dx, dy);
            const minD = g.BALL_R + dObj.r;
            if (dist < minD && dist > 0.001) {
              const nx = dx / dist;
              const ny = dy / dist;
              ball.x = dObj.x + nx * (minD + 0.35);
              ball.y = dObj.y + ny * (minD + 0.35);
              const dot = ball.vx * nx + ball.vy * ny;
              if (dot < 0) {
                // Realistic non-bouncy standup target absorption (no solenoid kick!)
                ball.vx -= 1.34 * dot * nx;
                ball.vy -= 1.34 * dot * ny;
              }
              if (!state.tilted && su.cooldown <= 0) {
                su.cooldown = 0.16;
                su.flash = 1.0;
                if (su.discFlashes) su.discFlashes[k] = 1.0;
                if (su.discHitDark) {
                  su.discHitDark[k] = true;
                  const cnt = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
                  if (cnt >= 2 && su.discHitDark.slice(0, cnt).every(Boolean)) {
                    su.relightTimer = 1.25;
                  }
                }
                const ptsAward = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
                if (audio.playDropTarget) audio.playDropTarget();
                else audio.playPostThud(0.55);
                if (onPinballEvent) onPinballEvent({ type: 'standup', points: ptsAward, x: dObj.x, y: dObj.y });
              }
              hitTarget = true;
              break;
            }
          }

          // 2. Solid 4-edge molded housing collision (ball never passes through sides or back!)
          if (!hitTarget) {
            for (let ei = 0; ei < 4; ei++) {
              const a = pts[ei];
              const b = pts[(ei + 1) % 4];
              const vx = b.x - a.x;
              const vy = b.y - a.y;
              const lenSq = vx * vx + vy * vy;
              if (lenSq < 0.001) continue;
              let t = ((ball.x - a.x) * vx + (ball.y - a.y) * vy) / lenSq;
              t = Math.max(0, Math.min(1, t));
              const qx = a.x + t * vx;
              const qy = a.y + t * vy;
              const dx = ball.x - qx;
              const dy = ball.y - qy;
              const dist = Math.hypot(dx, dy);
              const minD = g.BALL_R + 1.8;
              if (dist < minD && dist > 0.001) {
                const nx = dx / dist;
                const ny = dy / dist;
                ball.x = qx + nx * (minD + 0.35);
                ball.y = qy + ny * (minD + 0.35);
                const dot = ball.vx * nx + ball.vy * ny;
                if (dot < 0) {
                  ball.vx -= 1.30 * dot * nx;
                  ball.vy -= 1.30 * dot * ny;
                  if (ei === 0 && !state.tilted && su.cooldown <= 0) {
                    // Front housing face hit between discs still scores the nearest disc
                    su.cooldown = 0.16;
                    su.flash = 1.0;
                    const nearK = Math.min(discs.length - 1, Math.floor(t * discs.length));
                    if (su.discFlashes) su.discFlashes[nearK] = 1.0;
                    if (su.discHitDark) {
                      su.discHitDark[nearK] = true;
                      const cnt = Math.max(1, Math.min(3, parseInt(su.count, 10) || 1));
                      if (cnt >= 2 && su.discHitDark.slice(0, cnt).every(Boolean)) {
                        su.relightTimer = 1.25;
                      }
                    }
                    const ptsAward = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
                    if (audio.playDropTarget) audio.playDropTarget();
                    else audio.playPostThud(0.55);
                    if (onPinballEvent) onPinballEvent({ type: 'standup', points: ptsAward, x: qx, y: qy });
                  } else if (Math.abs(dot) > 0.6) {
                    audio.playPostThud(Math.min(0.65, Math.abs(dot) / 8));
                  }
                }
              }
            }
          }
        }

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
              if (!state.tilted && (!p.cooldown || p.cooldown <= 0)) {
                const postPts = p.lit && p.litPoints ? p.litPoints : (p.points || 0);
                if (postPts > 0 && onPinballEvent) {
                  p.flash = 1.0;
                  p.cooldown = 0.16;
                  onPinballEvent({ type: 'bumper', points: postPts, x: p.x, y: p.y });
                }
              }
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
              const pull = ((h.isReturn || h.isOuthole) ? 0.09 : 0.11) / SUBSTEPS;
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
    ball.onRamp = null;
        }
      } else {
        ball.stuckTimer = 0;
    ball.onRamp = null;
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
    standupTargets,
    outlanes,
    wireRamps,
    rolloverStars,
    textItems,
    getSpinner: () => spinner,
    getSaucer: () => saucer,
    loadTable,
    reloadGeometry,
    resetBalls,
    resetDropTargets,
    triggerBallRelease,
    setFlipper,
    placeTestBallInHole,
    removeTestBallFromHole,
    isInsidePlayableArea,
    holdTestBallAt,
    releaseHeldTestBall,
    startEditPlunger,
    releaseEditPlunger,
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
