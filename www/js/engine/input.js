export function bindInputs({
  canvas,
  audio,
  state,
  physics,
  renderer,
  backglass,
  onTestHoleClick,
  onTestStarClick,
  onTestClearHand,
  onTestPlayfieldDrop,
  onToggleTestMode
}) {
  let isDraggingPlunger = false;
  let dragStartY = 0;
  let canvasFlipSide = null;

  function isTableEditorOpen() {
    const bar = document.getElementById('tableEditorBar');
    return Boolean(bar && !bar.classList.contains('hidden'));
  }

  function getLogicalPointer(e) {
    const rect = canvas.getBoundingClientRect();
    const dpr = canvas.width / Math.max(1, rect.width);
    const cx = (e.clientX - rect.left) * dpr;
    const cy = (e.clientY - rect.top) * dpr;
    const { scale, offsetX, offsetY } = renderer.getCanvasTransform();
    return {
      x: (cx - offsetX) / scale,
      y: (cy - offsetY) / scale
    };
  }

  function findHoleAt(pt) {
    for (const h of physics.holes) {
      if (h.isReturn || h.isOuthole) continue;
      if (Math.hypot(pt.x - h.x, pt.y - h.y) <= h.r + 7) {
        return h;
      }
    }
    return null;
  }

  function findStarAt(pt) {
    for (const st of physics.starTargets) {
      if (Math.hypot(pt.x - st.x, pt.y - st.y) <= st.r + 6) {
        return st;
      }
    }
    return null;
  }

  canvas.addEventListener('pointerdown', (e) => {
    audio.ensureContext();
    const pt = getLogicalPointer(e);

    if (state.editMode && window.__tableEditorInput) {
      window.__tableEditorInput.onDown(pt, e);
      canvas.setPointerCapture(e.pointerId);
      return;
    }

    if (state.testMode) {
      const hole = findHoleAt(pt);
      if (hole) {
        onTestHoleClick(hole);
        return;
      }
      const star = findStarAt(pt);
      if (star) {
        onTestStarClick(star);
        return;
      }
      if (typeof onTestPlayfieldDrop === 'function' && physics.isInsidePlayableArea && physics.isInsidePlayableArea(pt.x, pt.y)) {
        onTestPlayfieldDrop(pt);
        return;
      }
      if (state.heldBall) {
        onTestClearHand();
        return;
      }
    }

    for (const card of physics.apronCards) {
      if (pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h) {
        audio.playRelayClick(1.2);
        backglass.openModal('helpModal', card.id === 'stars' ? 'ruleSectionStars' : 'ruleSectionMagic');
        return;
      }
    }

    const table = physics.getTable();
    const g = table.geometry;
    if (physics.ball.active && physics.ball.inLane && pt.x >= g.LANE_X - 8 && pt.y >= 460) {
      isDraggingPlunger = true;
      dragStartY = pt.y;
      canvas.setPointerCapture(e.pointerId);
      return;
    }

    // On Flipper tables, tapping the left or right half of the playfield triggers that flipper
    if (table.features?.flippers && !state.testMode && !isTableEditorOpen() && pt.x < g.LANE_X) {
      canvasFlipSide = pt.x < 214 ? 'left' : 'right';
      physics.setFlipper(canvasFlipSide, true);
    }
  });

  canvas.addEventListener('pointermove', (e) => {
    const pt = getLogicalPointer(e);
    if (state.editMode && window.__tableEditorInput) {
      window.__tableEditorInput.onMove(pt, e);
      canvas.style.cursor = 'crosshair';
      return;
    }
    let hoveringCard = false;
    for (const card of physics.apronCards) {
      card.hover = pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h;
      if (card.hover) hoveringCard = true;
    }

    const hoveredHole = state.testMode ? findHoleAt(pt) : null;
    renderer.setPointerInfo(pt, hoveredHole ? hoveredHole.num : null);

    const activeTbl = physics.getTable();
    if (!activeTbl) return;
    const g = activeTbl.geometry;
    const hoveringPlunger = physics.ball.active && physics.ball.inLane && pt.x >= g.LANE_X - 8 && pt.y >= 460;

    if (state.testMode && hoveredHole) {
      canvas.style.cursor = state.heldBall ? 'grabbing' : 'pointer';
    } else if (state.testMode && state.heldBall) {
      canvas.style.cursor = 'grabbing';
    } else {
      canvas.style.cursor = hoveringCard ? 'pointer' : (hoveringPlunger || isDraggingPlunger ? 'ns-resize' : 'default');
    }

    if (isDraggingPlunger) {
      const pullVal = Math.max(0, Math.min(1, (pt.y - dragStartY) / 95));
      physics.setPlungerPull(pullVal);
      const btnLaunch = document.getElementById('btnLaunch');
      if (btnLaunch) btnLaunch.textContent = pullVal > 0.01 ? `PULL: ${Math.round(pullVal * 100)}%` : 'PULL & LAUNCH';
    }
  });

  const endDrag = () => {
    if (state.editMode && window.__tableEditorInput) {
      window.__tableEditorInput.onUp();
    }
    if (isDraggingPlunger) {
      isDraggingPlunger = false;
      physics.releasePlunger();
    }
    if (canvasFlipSide) {
      physics.setFlipper(canvasFlipSide, false);
      canvasFlipSide = null;
    }
  };
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);
  window.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointerleave', () => {
    if (canvasFlipSide) {
      physics.setFlipper(canvasFlipSide, false);
      canvasFlipSide = null;
    }
  });
  const releaseAllFlippers = () => {
    physics.setFlipper('left', false);
    physics.setFlipper('right', false);
    canvasFlipSide = null;
  };
  window.addEventListener('blur', releaseAllFlippers);

  // === v3.9.18 Root-Cause Flipper Anti-Stick State Sync (Catches Swallowed Shift & Mouseup!) ===
  const LEFT_FLIP_CODES = new Set(['KeyZ', 'ShiftLeft', 'ArrowLeft', 'KeyA']);
  const RIGHT_FLIP_CODES = new Set(['Slash', 'ShiftRight', 'ArrowRight', 'KeyD', 'Period']);
  const heldLeftKeys = new Set();
  const heldRightKeys = new Set();
  let heldLeftPtr = false;
  let heldRightPtr = false;

  const syncFlipperStates = () => {
    const wantLeft = heldLeftKeys.size > 0 || heldLeftPtr;
    const wantRight = heldRightKeys.size > 0 || heldRightPtr;
    physics.setFlipper('left', wantLeft);
    physics.setFlipper('right', wantRight);
  };

  const clearAllFlipperLocks = () => {
    heldLeftKeys.clear();
    heldRightKeys.clear();
    heldLeftPtr = false;
    heldRightPtr = false;
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
    physics.setFlipper('left', false);
    physics.setFlipper('right', false);
  };

  // Capture-phase key tracking: always knows exact held keys & purges swallowed Shift keys!
  window.addEventListener('keydown', (e) => {
    const tag = document.activeElement?.tagName;
    if (state.editMode || tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (!e.shiftKey) {
      heldLeftKeys.delete('ShiftLeft');
      heldRightKeys.delete('ShiftRight');
    }
    if (LEFT_FLIP_CODES.has(e.code)) {
      heldLeftKeys.add(e.code);
      syncFlipperStates();
    }
    if (RIGHT_FLIP_CODES.has(e.code)) {
      heldRightKeys.add(e.code);
      syncFlipperStates();
    }
  }, true);

  window.addEventListener('keyup', (e) => {
    let changed = false;
    if (LEFT_FLIP_CODES.has(e.code) || e.key === 'z' || e.key === 'Z' || e.key === 'Shift') {
      heldLeftKeys.delete(e.code);
      if (e.key === 'z' || e.key === 'Z') heldLeftKeys.delete('KeyZ');
      if (e.key === 'Shift') { heldLeftKeys.delete('ShiftLeft'); heldRightKeys.delete('ShiftRight'); }
      changed = true;
    }
    if (RIGHT_FLIP_CODES.has(e.code) || e.key === '/' || e.key === '?' || e.key === 'Shift') {
      heldRightKeys.delete(e.code);
      if (e.key === '/' || e.key === '?') heldRightKeys.delete('Slash');
      changed = true;
    }
    if (!e.shiftKey && (heldLeftKeys.has('ShiftLeft') || heldRightKeys.has('ShiftRight'))) {
      heldLeftKeys.delete('ShiftLeft');
      heldRightKeys.delete('ShiftRight');
      changed = true;
    }
    if (changed) syncFlipperStates();
  }, true);

  // Guard on-screen flipper buttons & canvas against dragstart, contextmenu, and missed pointerup
  if (canvas) {
    canvas.addEventListener('dragstart', (e) => e.preventDefault());
  }
  for (const [btnId, side] of [['btnFlipLeft', 'left'], ['btnFlipRight', 'right']]) {
    const fBtn = document.getElementById(btnId);
    if (!fBtn) continue;
    fBtn.addEventListener('dragstart', (e) => e.preventDefault());
    fBtn.addEventListener('contextmenu', (e) => e.preventDefault());
    fBtn.addEventListener('pointerdown', () => {
      if (side === 'left') heldLeftPtr = true;
      else heldRightPtr = true;
      syncFlipperStates();
    }, true);
    const dropBtn = () => {
      if (side === 'left') heldLeftPtr = false;
      else heldRightPtr = false;
      syncFlipperStates();
    };
    fBtn.addEventListener('pointerup', dropBtn, true);
    fBtn.addEventListener('pointercancel', dropBtn, true);
    fBtn.addEventListener('pointerleave', dropBtn, true);
    fBtn.addEventListener('lostpointercapture', dropBtn, true);
  }

  // Self-healing watchdog on pointermove/pointerup:
  //   - If e.buttons === 0 (no mouse button physically down), immediately release any stuck mouse/canvas flipper!
  //   - If !e.shiftKey, immediately purge any swallowed ShiftLeft/ShiftRight key!
  window.addEventListener('pointermove', (e) => {
    let dirty = false;
    if (e.pointerType === 'mouse' && e.buttons === 0) {
      if (heldLeftPtr || heldRightPtr || (typeof canvasFlipSide !== 'undefined' && canvasFlipSide)) {
        heldLeftPtr = false;
        heldRightPtr = false;
        if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
        dirty = true;
      }
    }
    if (!e.shiftKey && (heldLeftKeys.has('ShiftLeft') || heldRightKeys.has('ShiftRight'))) {
      heldLeftKeys.delete('ShiftLeft');
      heldRightKeys.delete('ShiftRight');
      dirty = true;
    }
    if (dirty) syncFlipperStates();
  }, { passive: true });

  window.addEventListener('mouseup', () => {
    heldLeftPtr = false;
    heldRightPtr = false;
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
    syncFlipperStates();
  });
  window.addEventListener('touchend', () => {
    heldLeftPtr = false;
    heldRightPtr = false;
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
    syncFlipperStates();
  });
  window.addEventListener('touchcancel', clearAllFlipperLocks);
  window.addEventListener('blur', clearAllFlipperLocks);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) clearAllFlipperLocks();
  });
}
