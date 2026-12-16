/**
 * Visual Playfield Table Editor & Persistent SQLite Storage Manager.
 *
 * Allows operators to drag posts, pop bumpers, drop targets, saucers,
 * spinners, rollover lanes, outlanes, stars, and wall-segment endpoints,
 * add new parts or guide lines, drop a live test ball, and save directly
 * to SQLite (/api/tables) so customizations survive TOS & Docker updates.
 */

function deepClone(obj) {
  return JSON.parse(JSON.stringify(obj));
}

function distToSegment(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1;
  const vy = y2 - y1;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 0.0001) return Math.hypot(px - x1, py - y1);
  let t = ((px - x1) * vx + (py - y1) * vy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy));
}


function pointInTriangle(px, py, ax, ay, bx, by, cx, cy) {
  const d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by);
  const d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy);
  const d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay);
  const hasNeg = (d1 < 0) || (d2 < 0) || (d3 < 0);
  const hasPos = (d1 > 0) || (d2 > 0) || (d3 > 0);
  return !(hasNeg && hasPos);
}

export function createTableEditor({
  state,
  tables,
  getActiveTable,
  audio,
  physics,
  renderer,
  backglass,
  onReloadTable,
  onSelectTable
}) {
  // Preserve factory defaults of built-in tables so Reset always works cleanly
  const factoryGeometries = new Map();
  const builtInIds = new Set();
  tables.forEach(t => {
    builtInIds.add(t.id);
    factoryGeometries.set(t.id, deepClone(t.geometry));
  });

  let activeTool = 'move'; // move | addRedPin | addYellowPin | addPop | addLine | delete | dropBall
  let selected = null;     // { kind, index, end? }
  let dragging = null;     // { kind, index, end?, offsetX, offsetY }
  let lineStart = null;    // { x, y } for addLine tool
  let pointerPt = { x: -999, y: -999 };
  let storageMode = 'sqlite';

  function getGeom() {
    return getActiveTable()?.geometry;
  }

  function syncLiveTable() {
    const t = getActiveTable();
    if (!t) return;
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    if (renderer.rebuildStatic) renderer.rebuildStatic();
  }

  // Hit-test editable playfield items (endpoints first, then parts, then wall lines)
  function hitTest(pt) {
    const g = getGeom();
    if (!g) return null;

    // 0. Slingshot Triangle Corners (highest priority so triangle + attached walls move together)
    const slings = g.slingshots || [];
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (Math.hypot(pt.x - sl.ax, pt.y - sl.ay) <= 12) return { kind: 'slingCorner', index: i, corner: 'a' };
      if (Math.hypot(pt.x - sl.bx, pt.y - sl.by) <= 12) return { kind: 'slingCorner', index: i, corner: 'b' };
      if (Math.hypot(pt.x - sl.cx, pt.y - sl.cy) <= 12) return { kind: 'slingCorner', index: i, corner: 'c' };
    }

    // 1. Wall line endpoints (priority so endpoints are easy to grab)
    const walls = g.wallSegments || [];
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (Math.hypot(pt.x - w.x1, pt.y - w.y1) <= 11) return { kind: 'wallEnd', index: i, end: 1 };
      if (Math.hypot(pt.x - w.x2, pt.y - w.y2) <= 11) return { kind: 'wallEnd', index: i, end: 2 };
    }

    // 2. Pop Bumpers
    const pops = g.popBumpers || [];
    for (let i = pops.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - pops[i].x, pt.y - pops[i].y) <= pops[i].r + 4) {
        return { kind: 'popBumper', index: i };
      }
    }

    // 3. Drop Targets
    const drops = g.dropTargets || [];
    for (let i = drops.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - drops[i].x, pt.y - drops[i].y) <= drops[i].r + 5) {
        return { kind: 'dropTarget', index: i };
      }
    }

    // 4. Kickout Saucer & Spinner
    if (g.saucer && Math.hypot(pt.x - g.saucer.x, pt.y - g.saucer.y) <= g.saucer.r + 5) {
      return { kind: 'saucer', index: 0 };
    }
    if (g.spinner && Math.hypot(pt.x - g.spinner.x, pt.y - g.spinner.y) <= 18) {
      return { kind: 'spinner', index: 0 };
    }

    // 5. Rollover Lanes & Outlanes
    const lanes = g.rolloverLanes || [];
    for (let i = lanes.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - lanes[i].x, pt.y - lanes[i].y) <= lanes[i].r + 4) {
        return { kind: 'rolloverLane', index: i };
      }
    }
    const ols = g.outlanes || [];
    for (let i = ols.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - ols[i].x, pt.y - ols[i].y) <= ols[i].r + 4) {
        return { kind: 'outlane', index: i };
      }
    }

    // 6. Star Targets
    const stars = g.starTargets || [];
    for (let i = stars.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - stars[i].x, pt.y - stars[i].y) <= stars[i].r + 4) {
        return { kind: 'starTarget', index: i };
      }
    }

    // 7. Rubber Posts / Pins
    const posts = g.posts || [];
    for (let i = posts.length - 1; i >= 0; i--) {
      if (Math.hypot(pt.x - posts[i].x, pt.y - posts[i].y) <= Math.max(10, posts[i].r + 4)) {
        return { kind: 'post', index: i };
      }
    }

    // 8. Wall Segment Mid-Bodies (for selecting or deleting a line)
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8) {
        return { kind: 'wallLine', index: i };
      }
    }

    // 9. Slingshot Triangle Interior (drag whole slingshot + attached back walls)
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (pointInTriangle(pt.x, pt.y, sl.ax, sl.ay, sl.bx, sl.by, sl.cx, sl.cy)) {
        return { kind: 'slingBody', index: i };
      }
    }

    return null;
  }

  function moveAttachedWalls(g, oldX, oldY, newX, newY) {
    for (const w of (g.wallSegments || [])) {
      if (Math.hypot(w.x1 - oldX, w.y1 - oldY) <= 3.5) {
        w.x1 = newX;
        w.y1 = newY;
      }
      if (Math.hypot(w.x2 - oldX, w.y2 - oldY) <= 3.5) {
        w.x2 = newX;
        w.y2 = newY;
      }
    }
  }

  function clampPlayfield(x, y) {
    const g = getGeom();
    return {
      x: Math.round(Math.max(22, Math.min((g?.LANE_X || 412) - 4, x))),
      y: Math.round(Math.max(26, Math.min(716, y)))
    };
  }

  function setTool(tool) {
    activeTool = tool;
    lineStart = null;
    document.querySelectorAll('.editor-tool-btn').forEach(btn => {
      const isAct = btn.dataset.tool === tool;
      btn.classList.toggle('ring-2', isAct);
      btn.classList.toggle('ring-amber-300', isAct);
      btn.classList.toggle('bg-amber-500', isAct);
      btn.classList.toggle('text-stone-950', isAct);
    });
    const labels = {
      move: 'MOVE MODE: Drag any Pin, Bumper, Target, or Wall Endpoint.',
      addRedPin: 'ADD RED PIN: Click anywhere on the playfield to place a red rebound bumper.',
      addYellowPin: 'ADD YELLOW PIN: Click anywhere on the playfield to place a yellow guide pin.',
      addPop: 'ADD POP BUMPER: Click playfield to place an active 100-PT Pop Bumper.',
      addLine: 'DRAW GUIDE LINE: Click start point, then click end point.',
      delete: 'DELETE MODE: Click any Pin, Pop Bumper, Drop Target, or Guide Line to remove it.',
      dropBall: 'LIVE TEST DROP: Click playfield to drop a steel ball and test your edits!'
    };
    backglass.setStatus(`EDITOR — ${labels[tool] || ''}`);
  }

  function onPointerDown(pt) {
    pointerPt = pt;
    const g = getGeom();
    if (!g) return;
    const clamped = clampPlayfield(pt.x, pt.y);

    if (activeTool === 'dropBall') {
      if (physics.dropLiveTestBallAt) {
        physics.dropLiveTestBallAt(clamped.x, clamped.y);
      }
      return;
    }

    if (activeTool === 'addRedPin' || activeTool === 'addYellowPin') {
      if (!g.posts) g.posts = [];
      g.posts.push({
        x: clamped.x,
        y: clamped.y,
        r: activeTool === 'addRedPin' ? 7.8 : 5.6,
        color: activeTool === 'addRedPin' ? 'red' : 'yellow'
      });
      selected = { kind: 'post', index: g.posts.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      backglass.setStatus(`ADDED ${activeTool === 'addRedPin' ? 'RED' : 'YELLOW'} PIN AT (${clamped.x}, ${clamped.y}).`);
      return;
    }

    if (activeTool === 'addPop') {
      if (!g.popBumpers) g.popBumpers = [];
      g.popBumpers.push({
        id: `pb_custom_${Date.now()}`,
        x: clamped.x,
        y: clamped.y,
        r: 20,
        color: '#e62e24',
        cap: '#fff5c2',
        points: 100
      });
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
      audio.playRelayClick(1.25);
      syncLiveTable();
      backglass.setStatus(`ADDED POP BUMPER AT (${clamped.x}, ${clamped.y}).`);
      return;
    }

    if (activeTool === 'addLine') {
      if (!lineStart) {
        lineStart = { x: clamped.x, y: clamped.y };
        audio.playRelayClick(1.1);
        backglass.setStatus(`LINE START (${clamped.x}, ${clamped.y}) — CLICK END POINT.`);
      } else {
        if (!g.wallSegments) g.wallSegments = [];
        g.wallSegments.push({ x1: lineStart.x, y1: lineStart.y, x2: clamped.x, y2: clamped.y });
        selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
        lineStart = null;
        audio.playRelayClick(1.3);
        syncLiveTable();
        backglass.setStatus(`ADDED GUIDE WALL LINE! DRAG ENDPOINTS IN MOVE MODE TO FINE-TUNE.`);
      }
      return;
    }

    const hit = hitTest(pt);

    if (activeTool === 'delete') {
      if (!hit) return;
      if (hit.kind === 'post') g.posts.splice(hit.index, 1);
      else if (hit.kind === 'popBumper') g.popBumpers.splice(hit.index, 1);
      else if (hit.kind === 'dropTarget') g.dropTargets.splice(hit.index, 1);
      else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);
      else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);
      else {
        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');
        return;
      }
      selected = null;
      audio.playRelayClick(0.8);
      syncLiveTable();
      backglass.setStatus('REMOVED ELEMENT FROM PLAYFIELD (CLICK SAVE TO PERSIST).');
      return;
    }

    // Default: MOVE / SELECT
    selected = hit;
    if (!hit) return;

    if (hit.kind === 'wallLine') {
      const w = g.wallSegments[hit.index];
      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };
    } else if (hit.kind === 'slingBody') {
      const sl = g.slingshots[hit.index];
      dragging = { ...hit, lastX: pt.x, lastY: pt.y, orig: { ...sl } };
    } else {
      dragging = { ...hit };
    }
    audio.playRelayClick(1.05);
  }

  function onPointerMove(pt) {
    pointerPt = pt;
    if (!dragging) return;
    const g = getGeom();
    if (!g) return;
    const c = clampPlayfield(pt.x, pt.y);

    if (dragging.kind === 'slingCorner') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const xKey = `${dragging.corner}x`;
        const yKey = `${dragging.corner}y`;
        const oldX = sl[xKey];
        const oldY = sl[yKey];
        sl[xKey] = c.x;
        sl[yKey] = c.y;
        moveAttachedWalls(g, oldX, oldY, c.x, c.y);
      }
    } else if (dragging.kind === 'slingBody') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const dx = Math.round(pt.x - dragging.lastX);
        const dy = Math.round(pt.y - dragging.lastY);
        if (dx !== 0 || dy !== 0) {
          dragging.lastX += dx;
          dragging.lastY += dy;
          const oldA = [sl.ax, sl.ay];
          const oldB = [sl.bx, sl.by];
          const oldC = [sl.cx, sl.cy];
          sl.ax += dx; sl.ay += dy;
          sl.bx += dx; sl.by += dy;
          sl.cx += dx; sl.cy += dy;
          moveAttachedWalls(g, oldA[0], oldA[1], sl.ax, sl.ay);
          moveAttachedWalls(g, oldB[0], oldB[1], sl.bx, sl.by);
          moveAttachedWalls(g, oldC[0], oldC[1], sl.cx, sl.cy);
        }
      }
    } else if (dragging.kind === 'post') {
      g.posts[dragging.index].x = c.x;
      g.posts[dragging.index].y = c.y;
    } else if (dragging.kind === 'popBumper') {
      g.popBumpers[dragging.index].x = c.x;
      g.popBumpers[dragging.index].y = c.y;
    } else if (dragging.kind === 'dropTarget') {
      g.dropTargets[dragging.index].x = c.x;
      g.dropTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'saucer' && g.saucer) {
      g.saucer.x = c.x;
      g.saucer.y = c.y;
    } else if (dragging.kind === 'spinner' && g.spinner) {
      g.spinner.x = c.x;
      g.spinner.y = c.y;
    } else if (dragging.kind === 'rolloverLane') {
      g.rolloverLanes[dragging.index].x = c.x;
      g.rolloverLanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'outlane') {
      g.outlanes[dragging.index].x = c.x;
      g.outlanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'starTarget') {
      g.starTargets[dragging.index].x = c.x;
      g.starTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'wallEnd') {
      const w = g.wallSegments[dragging.index];
      if (dragging.end === 1) { w.x1 = c.x; w.y1 = c.y; }
      else { w.x2 = c.x; w.y2 = c.y; }
    } else if (dragging.kind === 'wallLine') {
      const w = g.wallSegments[dragging.index];
      const dx = Math.round(pt.x - dragging.startX);
      const dy = Math.round(pt.y - dragging.startY);
      w.x1 = dragging.orig.x1 + dx;
      w.y1 = dragging.orig.y1 + dy;
      w.x2 = dragging.orig.x2 + dx;
      w.y2 = dragging.orig.y2 + dy;
    }

    syncLiveTable();
  }

  function onPointerUp() {
    if (dragging) {
      dragging = null;
      backglass.setStatus('POSITION UPDATED — TEST WITH 🎱 DROP BALL OR CLICK 💾 SAVE!');
    }
  }

  // Render live visual editor grid, wall endpoints, selection rings & line preview
  function drawOverlay(ctx, g) {
    ctx.save();

    // Subtle alignment grid dots
    ctx.fillStyle = 'rgba(255, 245, 200, 0.14)';
    for (let x = 34; x < g.LANE_X - 6; x += 20) {
      for (let y = 40; y < 700; y += 20) {
        ctx.fillRect(x - 0.8, y - 0.8, 1.6, 1.6);
      }
    }

    // Wall segment draggable endpoint handles
    for (let i = 0; i < (g.wallSegments || []).length; i++) {
      const w = g.wallSegments[i];
      const isSel = selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        ctx.lineTo(w.x2, w.y2);
        ctx.stroke();
      }
      for (const [ex, ey] of [[w.x1, w.y1], [w.x2, w.y2]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ffcf54';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(ex, ey, 4.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    // Slingshot triangle draggable corner handles
    for (let i = 0; i < (g.slingshots || []).length; i++) {
      const sl = g.slingshots[i];
      const isSel = selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(sl.ax, sl.ay);
        ctx.lineTo(sl.bx, sl.by);
        ctx.lineTo(sl.cx, sl.cy);
        ctx.closePath();
        ctx.stroke();
      }
      for (const [sx, sy] of [[sl.ax, sl.ay], [sl.bx, sl.by], [sl.cx, sl.cy]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ff7b47';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }


    // Highlight selected part with glowing cyan ring
    if (selected && selected.kind !== 'wallLine' && selected.kind !== 'wallEnd') {
      let sx = null, sy = null, sr = 14;
      if (selected.kind === 'post' && g.posts[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.posts[selected.index]);
      } else if (selected.kind === 'popBumper' && g.popBumpers[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.popBumpers[selected.index]);
      } else if (selected.kind === 'dropTarget' && g.dropTargets[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.dropTargets[selected.index]);
      } else if (selected.kind === 'saucer' && g.saucer) {
        ({ x: sx, y: sy, r: sr } = g.saucer);
      } else if (selected.kind === 'spinner' && g.spinner) {
        sx = g.spinner.x; sy = g.spinner.y; sr = 16;
      } else if (selected.kind === 'rolloverLane' && g.rolloverLanes[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.rolloverLanes[selected.index]);
      } else if (selected.kind === 'outlane' && g.outlanes[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.outlanes[selected.index]);
      } else if (selected.kind === 'starTarget' && g.starTargets[selected.index]) {
        ({ x: sx, y: sy, r: sr } = g.starTargets[selected.index]);
      }
      if (sx !== null) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 2.6;
        ctx.setLineDash([4, 3]);
        ctx.beginPath();
        ctx.arc(sx, sy, sr + 6, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }

    // Live preview when drawing a new wall segment
    if (activeTool === 'addLine' && lineStart && pointerPt.x > 0) {
      const c = clampPlayfield(pointerPt.x, pointerPt.y);
      ctx.strokeStyle = '#42e87a';
      ctx.lineWidth = 3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(lineStart.x, lineStart.y);
      ctx.lineTo(c.x, c.y);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // Top Editor Mode Banner
    ctx.fillStyle = 'rgba(12, 22, 34, 0.90)';
    ctx.strokeStyle = '#38e8ff';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.roundRect(38, 8, 352, 26, 6);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = '#8ef4ff';
    ctx.font = 'bold 11px Oswald, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(
      `TABLE EDITOR (${activeTool.toUpperCase()}) — ${storageMode === 'sqlite' ? 'SQLITE PERSISTENT' : 'LOCAL STORAGE'}`,
      214,
      21
    );

    ctx.restore();
  }

  // =========================================================================
  // SQLITE API PERSISTENCE (+ graceful localStorage fallback)
  // =========================================================================
  async function loadSavedTables() {
    let savedList = [];
    try {
      const res = await fetch('/api/tables', { cache: 'no-store' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data.ok && Array.isArray(data.tables)) {
        savedList = data.tables;
        storageMode = 'sqlite';
      }
    } catch (_) {
      storageMode = 'local';
      try {
        savedList = JSON.parse(localStorage.getItem('bingoPinballCustomTables') || '[]');
      } catch (__) {
        savedList = [];
      }
    }

    for (const item of savedList) {
      const existing = tables.find(t => t.id === item.id);
      if (existing) {
        existing.geometry = deepClone(item.geometry);
        existing.isModified = true;
      } else {
        const base = tables.find(t => t.id === item.baseTableId) || tables[0];
        if (!base) continue;
        const cloned = deepClone(base);
        cloned.id = item.id;
        cloned.baseTableId = item.baseTableId;
        cloned.name = item.name || 'CUSTOM TABLE';
        cloned.manufacturer = 'CUSTOM (SQLITE)';
        cloned.description = item.description || `Custom layout based on ${base.name}.`;
        cloned.geometry = deepClone(item.geometry);
        cloned.isCustom = true;
        tables.push(cloned);
      }
    }
  }

  async function saveTableRecord({ id, baseTableId, name, description, geometry }) {
    const payload = { id, baseTableId, name, description, geometry };
    try {
      const res = await fetch('/api/tables', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      if (data.ok) {
        storageMode = 'sqlite';
        return { ok: true, mode: 'sqlite' };
      }
      throw new Error(data.error || 'Save failed');
    } catch (_) {
      storageMode = 'local';
      try {
        const list = JSON.parse(localStorage.getItem('bingoPinballCustomTables') || '[]');
        const idx = list.findIndex(x => x.id === id);
        if (idx >= 0) list[idx] = payload;
        else list.push(payload);
        localStorage.setItem('bingoPinballCustomTables', JSON.stringify(list));
        return { ok: true, mode: 'local' };
      } catch (err) {
        return { ok: false, error: String(err) };
      }
    }
  }

  async function deleteTableRecord(id) {
    try {
      const res = await fetch(`/api/tables/${encodeURIComponent(id)}`, { method: 'DELETE' });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      return true;
    } catch (_) {
      try {
        const list = JSON.parse(localStorage.getItem('bingoPinballCustomTables') || '[]');
        localStorage.setItem('bingoPinballCustomTables', JSON.stringify(list.filter(x => x.id !== id)));
        return true;
      } catch (__) {
        return false;
      }
    }
  }

  async function handleSaveCurrent() {
    const t = getActiveTable();
    if (!t) return;
    const res = await saveTableRecord({
      id: t.id,
      baseTableId: t.baseTableId || t.id,
      name: t.name,
      description: t.description,
      geometry: deepClone(t.geometry)
    });
    if (res.ok) {
      t.isModified = true;
      audio.playWinChime();
      backglass.setStatus(`SAVED "${t.name}" TO ${res.mode === 'sqlite' ? 'SQLITE (/data/pinball.db)' : 'BROWSER STORAGE'}!`);
    } else {
      backglass.setStatus(`SAVE ERROR: ${res.error}`);
    }
  }

  async function handleSaveAsNew(newName) {
    const clean = (newName || '').trim().toUpperCase().slice(0, 36);
    if (!clean) return;
    const src = getActiveTable();
    if (!src) return;
    const slug = clean.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'custom';
    const newId = `custom-${slug}-${Date.now().toString(36)}`;
    const baseId = src.baseTableId || src.id;
    const geomClone = deepClone(src.geometry);

    const res = await saveTableRecord({
      id: newId,
      baseTableId: baseId,
      name: clean,
      description: `Custom table based on ${src.name} (saved in SQLite).`,
      geometry: geomClone
    });

    if (res.ok) {
      const newTable = deepClone(src);
      newTable.id = newId;
      newTable.baseTableId = baseId;
      newTable.name = clean;
      newTable.manufacturer = 'CUSTOM (SQLITE)';
      newTable.description = `Custom table based on ${src.name} (saved in SQLite).`;
      newTable.geometry = geomClone;
      newTable.isCustom = true;
      tables.push(newTable);
      audio.playWinChime();
      onSelectTable(newId);
      backglass.setStatus(`CREATED & SAVED "${clean}" IN SQLITE! FIND IT ANYTIME IN TABLES.`);
    }
  }

  async function handleResetCurrent() {
    const t = getActiveTable();
    if (!t) return;
    await deleteTableRecord(t.id);

    if (builtInIds.has(t.id)) {
      t.geometry = deepClone(factoryGeometries.get(t.id));
      t.isModified = false;
      onReloadTable();
      audio.playRelayClick(0.9);
      backglass.setStatus(`RESET "${t.name}" TO FACTORY DEFAULT LAYOUT!`);
    } else {
      const idx = tables.findIndex(x => x.id === t.id);
      if (idx >= 0) tables.splice(idx, 1);
      audio.playRelayClick(0.8);
      onSelectTable(tables[0].id);
      backglass.setStatus(`DELETED CUSTOM TABLE "${t.name}" FROM SQLITE.`);
    }
  }

  function setEditMode(enabled) {
    state.editMode = Boolean(enabled);
    if (state.editMode && state.testMode) {
      state.testMode = false;
      state.heldBall = false;
    }
    selected = null;
    dragging = null;
    lineStart = null;

    const toolbar = document.getElementById('editorToolbar');
    if (toolbar) {
      toolbar.classList.toggle('hidden', !state.editMode);
      toolbar.classList.toggle('flex', state.editMode);
    }
    const btnEdit = document.getElementById('btnEditMode');
    if (btnEdit) {
      btnEdit.textContent = state.editMode ? '🛠️ EDITING' : '🛠️ EDIT';
      btnEdit.className = state.editMode
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-cyan-300 to-sky-500 text-stone-950 font-oswald font-bold text-[11px] border border-cyan-100 shadow ring-2 ring-cyan-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }

    if (state.editMode) {
      setTool('move');
    } else {
      backglass.setStatus('EXITED TABLE EDITOR — NORMAL PLAY RESUMED.');
    }
    backglass.updateUI();
  }

  function bindToolbarUI() {
    const btnEdit = document.getElementById('btnEditMode');
    if (btnEdit) {
      btnEdit.addEventListener('click', () => {
        audio.ensureContext();
        setEditMode(!state.editMode);
      });
    }

    document.querySelectorAll('.editor-tool-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        audio.ensureContext();
        setTool(btn.dataset.tool);
      });
    });

    const btnSave = document.getElementById('btnEditorSave');
    if (btnSave) btnSave.addEventListener('click', () => handleSaveCurrent());

    const btnSaveAs = document.getElementById('btnEditorSaveAs');
    if (btnSaveAs) {
      btnSaveAs.addEventListener('click', () => {
        const input = document.getElementById('saveTableNameInput');
        if (input) input.value = `${getActiveTable()?.name || 'CUSTOM'} MOD`;
        backglass.openModal('saveTableModal');
        if (input) setTimeout(() => input.focus(), 50);
      });
    }

    const btnReset = document.getElementById('btnEditorReset');
    if (btnReset) btnReset.addEventListener('click', () => handleResetCurrent());

    const btnConfirmSaveAs = document.getElementById('confirmSaveTableBtn');
    if (btnConfirmSaveAs) {
      btnConfirmSaveAs.addEventListener('click', () => {
        const input = document.getElementById('saveTableNameInput');
        const val = input ? input.value : '';
        if (val.trim()) {
          backglass.closeModal('saveTableModal');
          handleSaveAsNew(val);
        }
      });
    }
    const btnCloseSaveAs = document.getElementById('closeSaveTableBtn');
    if (btnCloseSaveAs) btnCloseSaveAs.addEventListener('click', () => backglass.closeModal('saveTableModal'));
    const btnCancelSaveAs = document.getElementById('cancelSaveTableBtn');
    if (btnCancelSaveAs) btnCancelSaveAs.addEventListener('click', () => backglass.closeModal('saveTableModal'));
  }

  // Expose lightweight global hooks for renderer & input modules
  window.__tableEditorDraw = (ctx, g) => drawOverlay(ctx, g);
  window.__tableEditorInput = {
    onDown: onPointerDown,
    onMove: onPointerMove,
    onUp: onPointerUp
  };

  bindToolbarUI();

  return {
    loadSavedTables,
    setEditMode
  };
}
