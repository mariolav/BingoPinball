#!/usr/bin/env python3
"""
v3.1.5 Standalone Patcher for BingoPinball (Modular www/ version).

Fixes the two root causes found in the live NAS files:
  1. Reconnects www/js/ui/tableEditor.js to state.editMode,
     window.__tableEditorInput (onDown/onMove/onUp), and
     window.__tableEditorOverlay (drawOverlay) so all tools work immediately.
  2. Aligns saveToServer() and loadSavedTables() with server.py's exact SQLite
     JSON schema ({ id, baseTableId, name, description, geometry }) and stores
     hideBgArt inside geometry._hideBgArt so Clean BG persists in SQLite.
  3. Verifies renderer.js invokes window.__tableEditorOverlay(ctx) and bumps
     www/index.html to v3.1.5.

Usage:
  python3 patch_v315.py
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
# 1. FIXED TABLE EDITOR (www/js/ui/tableEditor.js)
# =============================================================================
TABLE_EDITOR_JS = r'''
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
  tables = [],
  getActiveTable,
  getTable,
  physics,
  renderer,
  audio,
  backglass,
  onReloadTable,
  onSelectTable,
  onTablesChanged
}) {
  let active = false;
  let activeTool = 'move';
  let selected = null;
  let dragging = null;
  let wallStart = null;
  let pointerPt = { x: -999, y: -999 };

  const barEl = document.getElementById('tableEditorBar');
  const toggleBtn = document.getElementById('btnEditMode');
  const saveModal = document.getElementById('saveTableModal');
  const saveNameInput = document.getElementById('saveTableNameInput');

  const selLabelEl = document.getElementById('edSelLabel');
  const dupBtn = document.getElementById('edDupBtn');
  const shrinkBtn = document.getElementById('edShrinkBtn');
  const growBtn = document.getElementById('edGrowBtn');
  const hitPtsInput = document.getElementById('edHitPts');
  const litPtsInput = document.getElementById('edLitPts');
  const toggleLitBtn = document.getElementById('edToggleLitBtn');
  const toggleBgArtBtn = document.getElementById('edToggleBgArt');

  function resolveTable() {
    if (typeof getActiveTable === 'function') return getActiveTable();
    if (typeof getTable === 'function') return getTable();
    if (physics && typeof physics.getTable === 'function') return physics.getTable();
    return null;
  }

  function getGeom() {
    const t = resolveTable();
    return t ? t.geometry : null;
  }

  function clampPlayfield(x, y) {
    return {
      x: Math.round(Math.max(24, Math.min(404, x))),
      y: Math.round(Math.max(26, Math.min(710, y)))
    };
  }

  function getSelectedItem() {
    const g = getGeom();
    if (!g || !selected) return null;
    if (selected.kind === 'post') return (g.posts || [])[selected.index] || null;
    if (selected.kind === 'popBumper') return (g.popBumpers || [])[selected.index] || null;
    if (selected.kind === 'dropTarget') return (g.dropTargets || [])[selected.index] || null;
    if (selected.kind === 'rollover') return (g.rolloverLanes || [])[selected.index] || null;
    if (selected.kind === 'outlane') return (g.outlanes || [])[selected.index] || null;
    if (selected.kind === 'star') return (g.starTargets || [])[selected.index] || null;
    if (selected.kind === 'saucer') return g.saucer || null;
    if (selected.kind === 'spinner') return g.spinner || null;
    if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') return (g.wallSegments || [])[selected.index] || null;
    if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') return (g.slingshots || [])[selected.index] || null;
    return null;
  }

  function updateBgArtButton() {
    const t = resolveTable();
    if (!toggleBgArtBtn || !t) return;
    const hidden = Boolean(t.hideBgArt);
    toggleBgArtBtn.textContent = hidden ? '🎨 BG ART: OFF' : '🎨 BG ART: ON';
    toggleBgArtBtn.className = hidden
      ? 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-purple-400 text-stone-950 border border-purple-200 hover:brightness-110'
      : 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-purple-200 border border-purple-400/60 hover:brightness-110';
  }

  function updateInspectorUI() {
    updateBgArtButton();
    const item = getSelectedItem();
    const hasSel = Boolean(item && selected);
    const kindNames = {
      post: 'PIN',
      popBumper: 'POP BUMPER',
      dropTarget: 'DROP TARGET',
      rollover: 'ROLLOVER',
      outlane: 'OUTLANE',
      star: 'STAR',
      saucer: 'SAUCER',
      spinner: 'SPINNER',
      wallLine: 'GUIDE LINE',
      wallEnd: 'GUIDE LINE',
      slingBody: 'SLINGSHOT',
      slingCorner: 'SLINGSHOT'
    };

    if (selLabelEl) {
      selLabelEl.textContent = hasSel ? (kindNames[selected.kind] || 'SELECTED') : 'NONE SELECTED';
    }

    const canDup = hasSel && ['post', 'popBumper', 'dropTarget', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);
    const canResize = hasSel && ['post', 'popBumper', 'dropTarget', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);
    const canScore = hasSel && ['post', 'popBumper', 'dropTarget', 'rollover', 'outlane', 'saucer', 'spinner', 'slingBody', 'slingCorner'].includes(selected.kind);

    if (dupBtn) dupBtn.disabled = !canDup;
    if (shrinkBtn) shrinkBtn.disabled = !canResize;
    if (growBtn) growBtn.disabled = !canResize;

    if (hitPtsInput) {
      hitPtsInput.disabled = !canScore;
      hitPtsInput.value = canScore ? String(item.points ?? 0) : '';
    }
    if (litPtsInput) {
      litPtsInput.disabled = !canScore;
      litPtsInput.value = canScore ? String(item.litPoints ?? (item.points ? item.points * 2 : 0)) : '';
    }
    if (toggleLitBtn) {
      toggleLitBtn.disabled = !canScore;
      const isLit = canScore && Boolean(item.lit);
      toggleLitBtn.textContent = isLit ? '💡 LIT: ON' : '💡 LIT: OFF';
      toggleLitBtn.className = isLit
        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-amber-300 text-stone-950 border border-white hover:brightness-110'
        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }
  }

  function syncLiveTable() {
    const t = resolveTable();
    if (!t) return;
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    renderer.loadTable(t);
    updateInspectorUI();
  }

  function setTool(tool) {
    if (!tool) return;
    activeTool = tool;
    wallStart = null;
    (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
      const isMatch = btn.dataset.edtool === tool;
      btn.classList.toggle('bg-cyan-400', isMatch);
      btn.classList.toggle('text-stone-950', isMatch);
      btn.classList.toggle('ring-2', isMatch);
      btn.classList.toggle('ring-cyan-200', isMatch);
      btn.classList.toggle('bg-stone-800', !isMatch);
    });
    const labels = {
      move: 'MOVE: DRAG ANY PART, SLINGSHOT, OR LINE ENDPOINT — USE DUP / SHRINK / GROW / HIT & LIT BELOW.',
      addRedPin: 'CLICK PLAYFIELD TO PLACE A RED REBOUND PIN.',
      addYellowPin: 'CLICK PLAYFIELD TO PLACE A YELLOW GUIDE PIN.',
      addPop: 'CLICK PLAYFIELD TO PLACE AN ACTIVE POP BUMPER (100 PTS).',
      addSling: 'CLICK PLAYFIELD TO PLACE A TRIANGULAR SLINGSHOT KICKER.',
      addWall: 'CLICK START POINT, THEN CLICK END POINT TO DRAW A CHROME GUIDE LINE.',
      delete: 'CLICK ANY PIN, BUMPER, SLINGSHOT, TARGET, OR LINE TO DELETE IT.',
      dropBall: 'CLICK PLAYFIELD TO DROP A LIVE STEEL BALL & TEST BOUNCES!'
    };
    backglass.setStatus(`🛠️ EDIT — ${labels[tool] || ''}`);
  }

  function toggle(forceState = null) {
    active = forceState === null ? !active : Boolean(forceState);
    if (state) {
      state.editMode = active;
      if (active && state.testMode) {
        state.testMode = false;
        state.heldBall = false;
      }
    }
    dragging = null;
    wallStart = null;
    if (!active) selected = null;
    if (barEl) {
      barEl.classList.toggle('hidden', !active);
      barEl.classList.toggle('flex', active);
    }
    if (toggleBtn) {
      toggleBtn.textContent = active ? '🛠️ EDITING' : '🛠️ EDIT';
      toggleBtn.className = active
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-cyan-300 to-cyan-500 text-stone-950 font-oswald font-bold text-[11px] border border-cyan-100 shadow ring-2 ring-cyan-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }
    if (active) {
      if (physics.setFlipper) {
        physics.setFlipper('left', false);
        physics.setFlipper('right', false);
      }
      setTool('move');
      updateInspectorUI();
    } else {
      backglass.setStatus('TABLE EDITOR CLOSED — NORMAL PLAY RESUMED.');
    }
    backglass.updateUI();
    renderer.resize();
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

  function hitTest(pt) {
    const g = getGeom();
    if (!g) return null;

    // 0. Slingshot Triangle Corners
    const slings = g.slingshots || [];
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (Math.hypot(pt.x - sl.ax, pt.y - sl.ay) <= 12) return { kind: 'slingCorner', index: i, corner: 'a' };
      if (Math.hypot(pt.x - sl.bx, pt.y - sl.by) <= 12) return { kind: 'slingCorner', index: i, corner: 'b' };
      if (Math.hypot(pt.x - sl.cx, pt.y - sl.cy) <= 12) return { kind: 'slingCorner', index: i, corner: 'c' };
    }

    // 1. Wall line endpoints
    const walls = g.wallSegments || [];
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (Math.hypot(pt.x - w.x1, pt.y - w.y1) <= 11) return { kind: 'wallEnd', index: i, end: 1 };
      if (Math.hypot(pt.x - w.x2, pt.y - w.y2) <= 11) return { kind: 'wallEnd', index: i, end: 2 };
    }

    // 2. Pop Bumpers
    for (let i = (g.popBumpers || []).length - 1; i >= 0; i--) {
      const pb = g.popBumpers[i];
      if (Math.hypot(pt.x - pb.x, pt.y - pb.y) <= pb.r + 6) return { kind: 'popBumper', index: i };
    }

    // 3. Drop Targets
    for (let i = (g.dropTargets || []).length - 1; i >= 0; i--) {
      const dt = g.dropTargets[i];
      if (Math.hypot(pt.x - dt.x, pt.y - dt.y) <= (dt.r || 10) + 6) return { kind: 'dropTarget', index: i };
    }

    // 4. Saucer & Spinner
    if (g.saucer && Math.hypot(pt.x - g.saucer.x, pt.y - g.saucer.y) <= (g.saucer.r || 15) + 6) {
      return { kind: 'saucer', index: 0 };
    }
    if (g.spinner && Math.abs(pt.x - g.spinner.x) <= 20 && Math.abs(pt.y - g.spinner.y) <= 16) {
      return { kind: 'spinner', index: 0 };
    }

    // 5. Rollover Lanes & Outlanes
    for (let i = (g.rolloverLanes || []).length - 1; i >= 0; i--) {
      const rl = g.rolloverLanes[i];
      if (Math.hypot(pt.x - rl.x, pt.y - rl.y) <= (rl.r || 13) + 5) return { kind: 'rollover', index: i };
    }
    for (let i = (g.outlanes || []).length - 1; i >= 0; i--) {
      const ol = g.outlanes[i];
      if (Math.hypot(pt.x - ol.x, pt.y - ol.y) <= (ol.r || 12) + 5) return { kind: 'outlane', index: i };
    }

    // 6. Star Targets
    for (let i = (g.starTargets || []).length - 1; i >= 0; i--) {
      const st = g.starTargets[i];
      if (Math.hypot(pt.x - st.x, pt.y - st.y) <= (st.r || 18) + 5) return { kind: 'star', index: i };
    }

    // 7. Posts / Pins
    for (let i = (g.posts || []).length - 1; i >= 0; i--) {
      const p = g.posts[i];
      if (Math.hypot(pt.x - p.x, pt.y - p.y) <= p.r + 7) return { kind: 'post', index: i };
    }

    // 8. Wall Segment Mid-Bodies
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8) {
        return { kind: 'wallLine', index: i };
      }
    }

    // 9. Slingshot Triangle Interior
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (pointInTriangle(pt.x, pt.y, sl.ax, sl.ay, sl.bx, sl.by, sl.cx, sl.cy)) {
        return { kind: 'slingBody', index: i };
      }
    }

    return null;
  }

  function duplicateSelected() {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return;

    const copy = JSON.parse(JSON.stringify(item));
    const offset = 22;

    if (selected.kind === 'post') {
      copy.x = Math.min(396, copy.x + offset);
      copy.y = Math.min(690, copy.y + offset);
      g.posts.push(copy);
      selected = { kind: 'post', index: g.posts.length - 1 };
    } else if (selected.kind === 'popBumper') {
      copy.id = `pb_${Date.now()}`;
      copy.x = Math.min(380, copy.x + offset);
      copy.y = Math.min(620, copy.y + offset);
      g.popBumpers.push(copy);
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
    } else if (selected.kind === 'dropTarget') {
      copy.id = (g.dropTargets || []).length;
      copy.x = Math.min(385, copy.x + offset);
      copy.y = Math.min(640, copy.y + offset);
      g.dropTargets.push(copy);
      selected = { kind: 'dropTarget', index: g.dropTargets.length - 1 };
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      copy.x1 += offset; copy.y1 += offset;
      copy.x2 += offset; copy.y2 += offset;
      g.wallSegments.push(copy);
      selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
    } else if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      copy.ax += offset; copy.ay += offset;
      copy.bx += offset; copy.by += offset;
      copy.cx += offset; copy.cy += offset;
      g.slingshots.push(copy);
      if (!g.wallSegments) g.wallSegments = [];
      g.wallSegments.push(
        { x1: copy.ax, y1: copy.ay, x2: copy.cx, y2: copy.cy },
        { x1: copy.cx, y1: copy.cy, x2: copy.bx, y2: copy.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
    }

    audio.playRelayClick(1.25);
    syncLiveTable();
    backglass.setStatus('DUPLICATED SELECTED PART!');
  }

  function resizeSelected(factor) {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return;

    if (selected.kind === 'post') {
      item.r = Math.round(Math.max(3.5, Math.min(18, (item.r || 6) * factor)) * 10) / 10;
    } else if (selected.kind === 'popBumper') {
      item.r = Math.round(Math.max(12, Math.min(34, (item.r || 20) * factor)) * 10) / 10;
    } else if (selected.kind === 'dropTarget') {
      item.r = Math.round(Math.max(6, Math.min(18, (item.r || 10) * factor)) * 10) / 10;
    } else if (selected.kind === 'saucer' || selected.kind === 'rollover' || selected.kind === 'outlane') {
      item.r = Math.round(Math.max(8, Math.min(26, (item.r || 13) * factor)) * 10) / 10;
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      const mx = (item.x1 + item.x2) / 2;
      const my = (item.y1 + item.y2) / 2;
      item.x1 = Math.round(mx + (item.x1 - mx) * factor);
      item.y1 = Math.round(my + (item.y1 - my) * factor);
      item.x2 = Math.round(mx + (item.x2 - mx) * factor);
      item.y2 = Math.round(my + (item.y2 - my) * factor);
    } else if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      const mx = (item.ax + item.bx + item.cx) / 3;
      const my = (item.ay + item.by + item.cy) / 3;
      const oldA = [item.ax, item.ay];
      const oldB = [item.bx, item.by];
      const oldC = [item.cx, item.cy];
      item.ax = Math.round(mx + (item.ax - mx) * factor);
      item.ay = Math.round(my + (item.ay - my) * factor);
      item.bx = Math.round(mx + (item.bx - mx) * factor);
      item.by = Math.round(my + (item.by - my) * factor);
      item.cx = Math.round(mx + (item.cx - mx) * factor);
      item.cy = Math.round(my + (item.cy - my) * factor);
      moveAttachedWalls(g, oldA[0], oldA[1], item.ax, item.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], item.bx, item.by);
      moveAttachedWalls(g, oldC[0], oldC[1], item.cx, item.cy);
    }

    audio.playRelayClick(factor > 1 ? 1.2 : 0.9);
    syncLiveTable();
  }

  function onPointerDown(pt) {
    if (!active) return false;
    const g = getGeom();
    if (!g) return false;

    if (activeTool === 'dropBall') {
      if (physics.dropLiveTestBallAt) physics.dropLiveTestBallAt(pt.x, pt.y);
      return true;
    }

    if (activeTool === 'addRedPin' || activeTool === 'addYellowPin') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.posts) g.posts = [];
      g.posts.push({
        x: c.x,
        y: c.y,
        r: activeTool === 'addRedPin' ? 7.8 : 5.6,
        color: activeTool === 'addRedPin' ? 'red' : 'yellow',
        points: 10,
        litPoints: 100,
        lit: false
      });
      selected = { kind: 'post', index: g.posts.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      backglass.setStatus(`ADDED ${activeTool === 'addRedPin' ? 'RED' : 'YELLOW'} PIN AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addPop') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.popBumpers) g.popBumpers = [];
      g.popBumpers.push({
        id: `pb_${Date.now()}`,
        x: c.x,
        y: c.y,
        r: 20,
        color: '#e62e24',
        cap: '#fff5c2',
        points: 100,
        litPoints: 1000,
        lit: false
      });
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED POP BUMPER AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addSling') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.slingshots) g.slingshots = [];
      if (!g.wallSegments) g.wallSegments = [];
      const isRight = c.x > 214;
      const sl = isRight
        ? { side: 'right', ax: c.x + 16, ay: c.y - 34, bx: c.x - 20, by: c.y + 34, cx: c.x + 16, cy: c.y + 24, kickX: -5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false }
        : { side: 'left', ax: c.x - 16, ay: c.y - 34, bx: c.x + 20, by: c.y + 34, cx: c.x - 16, cy: c.y + 24, kickX: 5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false };
      g.slingshots.push(sl);
      g.wallSegments.push(
        { x1: sl.ax, y1: sl.ay, x2: sl.cx, y2: sl.cy },
        { x1: sl.cx, y1: sl.cy, x2: sl.bx, y2: sl.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED SLINGSHOT AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addWall') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!wallStart) {
        wallStart = c;
        audio.playRelayClick(1.1);
        backglass.setStatus(`WALL START (${c.x}, ${c.y}) — CLICK END POINT.`);
      } else {
        if (!g.wallSegments) g.wallSegments = [];
        g.wallSegments.push({ x1: wallStart.x, y1: wallStart.y, x2: c.x, y2: c.y });
        selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
        wallStart = null;
        audio.playRelayClick(1.35);
        syncLiveTable();
        backglass.setStatus('ADDED CHROME GUIDE LINE.');
      }
      return true;
    }

    const hit = hitTest(pt);

    if (activeTool === 'delete') {
      if (!hit) return true;
      if (hit.kind === 'post') g.posts.splice(hit.index, 1);
      else if (hit.kind === 'popBumper') g.popBumpers.splice(hit.index, 1);
      else if (hit.kind === 'dropTarget') g.dropTargets.splice(hit.index, 1);
      else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);
      else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);
      else {
        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');
        return true;
      }
      selected = null;
      audio.playRelayClick(0.8);
      syncLiveTable();
      backglass.setStatus('REMOVED ELEMENT FROM PLAYFIELD.');
      return true;
    }

    // Default MOVE / SELECT
    selected = hit;
    updateInspectorUI();
    if (!hit) return true;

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
    return true;
  }

  function onPointerMove(pt) {
    pointerPt = pt;
    if (!active || !dragging) return false;
    const g = getGeom();
    if (!g) return false;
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
    } else if (dragging.kind === 'rollover') {
      g.rolloverLanes[dragging.index].x = c.x;
      g.rolloverLanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'outlane') {
      g.outlanes[dragging.index].x = c.x;
      g.outlanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'star') {
      g.starTargets[dragging.index].x = c.x;
      g.starTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'saucer' && g.saucer) {
      g.saucer.x = c.x;
      g.saucer.y = c.y;
    } else if (dragging.kind === 'spinner' && g.spinner) {
      g.spinner.x = c.x;
      g.spinner.y = c.y;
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
    return true;
  }

  function onPointerUp() {
    if (!dragging) return false;
    dragging = null;
    syncLiveTable();
    return true;
  }

  function drawOverlay(ctx) {
    if (!active) return;
    const g = getGeom();
    if (!g) return;

    ctx.save();
    ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
    for (let gx = 40; gx <= 400; gx += 20) {
      for (let gy = 40; gy <= 700; gy += 20) {
        ctx.fillRect(gx - 0.8, gy - 0.8, 1.6, 1.6);
      }
    }

    // Wall handles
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

    // Slingshot handles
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

    // Selection ring around circular parts
    const selItem = getSelectedItem();
    if (selItem && selected && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind)) {
      const sr = (selItem.r || 14) + 6;
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 2.6;
      ctx.setLineDash([5, 3]);
      ctx.beginPath();
      ctx.arc(selItem.x, selItem.y, sr, 0, Math.PI * 2);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    if (wallStart && activeTool === 'addWall') {
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(wallStart.x, wallStart.y);
      ctx.lineTo(pointerPt.x, pointerPt.y);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    ctx.restore();
  }

  // Load saved custom & modified tables from persistent SQLite (/api/tables)
  async function loadSavedTables(tableList = tables) {
    try {
      const resp = await fetch('/api/tables');
      if (!resp.ok) return [];
      const data = await resp.json();
      const rows = Array.isArray(data.tables) ? data.tables : [];
      const targetList = Array.isArray(tableList) ? tableList : [];

      for (const row of rows) {
        if (!row || !row.id || !row.geometry) continue;
        const idx = targetList.findIndex(t => t.id === row.id);
        if (idx >= 0) {
          targetList[idx].geometry = row.geometry;
          targetList[idx].hideBgArt = Boolean(row.geometry._hideBgArt);
          targetList[idx]._hasSavedMod = true;
        } else {
          const base = targetList.find(t => t.id === row.baseTableId) || targetList[0];
          if (!base) continue;
          const clone = JSON.parse(JSON.stringify(base));
          clone.id = row.id;
          clone.name = row.name || 'CUSTOM TABLE';
          clone.manufacturer = 'CUSTOM SQLITE';
          clone.description = row.description || `Custom mod based on ${base.name}.`;
          clone.geometry = row.geometry;
          clone.hideBgArt = Boolean(row.geometry._hideBgArt);
          clone._isCustom = true;
          clone._baseTableId = row.baseTableId || base.id;
          targetList.push(clone);
        }
      }
      if (onTablesChanged) onTablesChanged();
      return rows;
    } catch (_) {
      return [];
    }
  }

  // Save current table geometry (+ hideBgArt flag) to server.py SQLite API
  async function saveToServer(targetId, targetName, isCustom = false) {
    const t = resolveTable();
    if (!t) return;

    const geomPayload = JSON.parse(JSON.stringify(t.geometry));
    geomPayload._hideBgArt = Boolean(t.hideBgArt);
    const baseTableId = t._baseTableId || t.id;

    try {
      const resp = await fetch('/api/tables', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: targetId,
          baseTableId,
          name: targetName,
          description: isCustom ? `Custom table based on ${t.name} (SQLite).` : (t.description || ''),
          geometry: geomPayload
        })
      });
      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.error || `HTTP ${resp.status}`);
      }

      if (isCustom && Array.isArray(tables)) {
        const existingIdx = tables.findIndex(x => x.id === targetId);
        const clone = JSON.parse(JSON.stringify(t));
        clone.id = targetId;
        clone.name = targetName;
        clone.manufacturer = 'CUSTOM SQLITE';
        clone.description = `Custom table based on ${t.name} (SQLite).`;
        clone.geometry = geomPayload;
        clone.hideBgArt = Boolean(t.hideBgArt);
        clone._isCustom = true;
        clone._baseTableId = baseTableId;
        if (existingIdx >= 0) tables[existingIdx] = clone;
        else tables.push(clone);
        if (typeof onSelectTable === 'function') onSelectTable(targetId);
      } else if (typeof onReloadTable === 'function') {
        t._hasSavedMod = true;
      }

      audio.playWinChime();
      backglass.setStatus(`💾 SAVED "${targetName}" TO PERSISTENT SQLITE!`);
      if (onTablesChanged) await onTablesChanged(targetId);
    } catch (err) {
      backglass.setStatus(`SAVE ERROR: ${err.message}`);
    }
  }

  async function resetCurrentTable() {
    const t = resolveTable();
    if (!t) return;
    try {
      await fetch(`/api/tables/${encodeURIComponent(t.id)}`, { method: 'DELETE' });
      backglass.setStatus('RESET TO FACTORY DEFAULT — RELOADING...');
      setTimeout(() => window.location.reload(), 350);
    } catch (err) {
      backglass.setStatus(`RESET ERROR: ${err.message}`);
    }
  }

  // Register global input & overlay hooks expected by input.js and renderer.js
  window.__tableEditorInput = {
    onDown: (pt) => onPointerDown(pt),
    onMove: (pt) => onPointerMove(pt),
    onUp: () => onPointerUp()
  };
  window.__tableEditorOverlay = (ctx) => drawOverlay(ctx);

  // Bind toolbar & inspector buttons
  if (toggleBtn) toggleBtn.addEventListener('click', () => toggle());
  (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      audio.playRelayClick(1.1);
      setTool(btn.dataset.edtool);
    });
  });

  if (dupBtn) dupBtn.addEventListener('click', duplicateSelected);
  if (shrinkBtn) shrinkBtn.addEventListener('click', () => resizeSelected(0.85));
  if (growBtn) growBtn.addEventListener('click', () => resizeSelected(1.18));

  if (hitPtsInput) {
    hitPtsInput.addEventListener('change', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.points = Math.max(0, parseInt(hitPtsInput.value, 10) || 0);
      syncLiveTable();
      backglass.setStatus(`SET HIT VALUE TO ${item.points} PTS.`);
    });
  }

  if (litPtsInput) {
    litPtsInput.addEventListener('change', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.litPoints = Math.max(0, parseInt(litPtsInput.value, 10) || 0);
      syncLiveTable();
      backglass.setStatus(`SET LIT VALUE TO ${item.litPoints} PTS.`);
    });
  }

  if (toggleLitBtn) {
    toggleLitBtn.addEventListener('click', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.lit = !item.lit;
      audio.playRelayClick(item.lit ? 1.25 : 0.9);
      syncLiveTable();
      backglass.setStatus(item.lit ? 'ELEMENT LIT! WILL SCORE ITS LIT VALUE.' : 'ELEMENT UNLIT.');
    });
  }

  if (toggleBgArtBtn) {
    toggleBgArtBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (!t) return;
      t.hideBgArt = !t.hideBgArt;
      audio.playRelayClick(1.1);
      syncLiveTable();
      backglass.setStatus(t.hideBgArt ? 'BACKGROUND DRAWINGS REMOVED — CLEAN DECK ACTIVE.' : 'BACKGROUND DRAWINGS RESTORED.');
    });
  }

  const saveBtn = document.getElementById('edSaveBtn');
  if (saveBtn) {
    saveBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (t) saveToServer(t.id, t.name, Boolean(t._isCustom));
    });
  }

  const saveAsBtn = document.getElementById('edSaveAsBtn');
  if (saveAsBtn && saveModal) {
    saveAsBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (saveNameInput) saveNameInput.value = `${t ? t.name : 'CUSTOM'} MOD`;
      saveModal.classList.remove('hidden');
      saveModal.classList.add('flex');
      if (saveNameInput) saveNameInput.focus();
    });
  }

  const closeSaveModal = () => {
    if (!saveModal) return;
    saveModal.classList.add('hidden');
    saveModal.classList.remove('flex');
  };
  document.getElementById('closeSaveTableBtn')?.addEventListener('click', closeSaveModal);
  document.getElementById('cancelSaveTableBtn')?.addEventListener('click', closeSaveModal);
  document.getElementById('confirmSaveTableBtn')?.addEventListener('click', () => {
    const rawName = (saveNameInput?.value || '').trim();
    if (!rawName) return;
    const slug = 'custom-' + rawName.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '-' + String(Date.now()).slice(-4);
    closeSaveModal();
    saveToServer(slug, rawName.toUpperCase(), true);
  });

  document.getElementById('edResetBtn')?.addEventListener('click', resetCurrentTable);
  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));

  return {
    isActive: () => active,
    toggle,
    setTool,
    loadSavedTables,
    onPointerDown,
    onPointerMove,
    onPointerUp,
    drawOverlay
  };
}
'''


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.1.5."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.1.5", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.1.5", html)
    write_text("index.html", html)


def patch_renderer_js() -> None:
    """Ensure renderer.js calls window.__tableEditorOverlay(ctx) in draw()."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "__tableEditorOverlay" not in code:
        # Insert right before the final ctx.restore() at the end of draw()
        target = "      if (state.heldBall && pointerPos.x > 0 && pointerPos.y > 0) {\n        drawSteelBall(pointerPos.x, pointerPos.y, g.BALL_R * 1.15, 0.92);\n      }\n    }"
        replacement = (
            target
            + "\n\n    if (window.__tableEditorOverlay) {\n      window.__tableEditorOverlay(ctx);\n    }"
        )
        if target in code:
            code = code.replace(target, replacement, 1)
            write_text(rel, code)
        else:
            print("  [WARN] Could not auto-inject __tableEditorOverlay into renderer.js", file=sys.stderr)
    else:
        print("  [OK] renderer.js already calls __tableEditorOverlay(ctx)")


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.1.5 — Reconnect Table Editor to input.js, overlay & SQLite server.py...")
    patch_index_html()
    write_text("js/ui/tableEditor.js", TABLE_EDITOR_JS)
    patch_renderer_js()

    print("\n✅ Updated to v3.1.5! Now run:")
    print('  ./Deploy.sh push "v3.1.5: Fix Table Editor input hook & SQLite save/load schema"')


if __name__ == "__main__":
    main()