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

  // === v3.9.17 Bulletproof Flipper Anti-Stick Guards (Keyboard e.code + Pointer/Touch Failsafe) ===
  const LEFT_FLIP_CODES = new Set(['KeyZ', 'ShiftLeft', 'ArrowLeft', 'KeyA']);
  const RIGHT_FLIP_CODES = new Set(['Slash', 'ShiftRight', 'ArrowRight', 'KeyD', 'Period']);

  // Always release flippers on keyup using physical e.code (never misses on Shift+Z or Shift+/ combos!)
  window.addEventListener('keyup', (e) => {
    if (LEFT_FLIP_CODES.has(e.code)) {
      physics.setFlipper('left', false);
    }
    if (RIGHT_FLIP_CODES.has(e.code)) {
      physics.setFlipper('right', false);
    }
  }, true);

  // Guard on-screen flipper buttons against lost pointer capture / long-press contextmenu
  for (const [btnId, side] of [['btnFlipLeft', 'left'], ['btnFlipRight', 'right']]) {
    const fBtn = document.getElementById(btnId);
    if (!fBtn) continue;
    fBtn.addEventListener('contextmenu', (e) => e.preventDefault());
    fBtn.addEventListener('lostpointercapture', () => physics.setFlipper(side, false));
    fBtn.addEventListener('pointerleave', () => physics.setFlipper(side, false));
    fBtn.addEventListener('pointercancel', () => physics.setFlipper(side, false));
  }

  // Global mouseup / touchend failsafe so canvas or button holds can never stick up
  const releasePointerFlippers = () => {
    physics.setFlipper('left', false);
    physics.setFlipper('right', false);
    if (typeof canvasFlipSide !== 'undefined') canvasFlipSide = null;
  };
  window.addEventListener('mouseup', releasePointerFlippers);
  window.addEventListener('touchend', releasePointerFlippers);
  window.addEventListener('touchcancel', releasePointerFlippers);

  document.addEventListener('visibilitychange', () => {
    if (document.hidden) releaseAllFlippers();
  });

  // Dedicated On-Screen Flipper Buttons (Multi-touch safe)
  const bindFlipperBtn = (id, side) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.addEventListener('pointerdown', (e) => {
      e.preventDefault();
      audio.ensureContext();
      physics.setFlipper(side, true);
    });
    const release = (e) => {
      e.preventDefault();
      physics.setFlipper(side, false);
    };
    el.addEventListener('pointerup', release);
    el.addEventListener('pointerleave', release);
    el.addEventListener('pointercancel', release);
  };
  bindFlipperBtn('btnFlipLeft', 'left');
  bindFlipperBtn('btnFlipRight', 'right');

  document.getElementById('btnBet').addEventListener('click', () => backglass.handleBetAdvance());
  document.getElementById('btnExtraBall').addEventListener('click', () => backglass.handleExtraBall());
  document.getElementById('btnCollect').addEventListener('click', () => backglass.collectWin(false));
  document.getElementById('btnInsertCoin').addEventListener('click', () => {
    audio.ensureContext();
    state.credits = Math.min(9999, state.credits + 10);
    backglass.animateCreditsTo(state.credits, true);
    if (backglass.triggerCoinLightShow) backglass.triggerCoinLightShow();
    backglass.setStatus('+10 CREDITS ADDED! PRESS BET / ADVANCE OR LAUNCH!');
  });

  const btnTestMode = document.getElementById('btnTestMode');
  if (btnTestMode) {
    btnTestMode.addEventListener('click', () => {
      audio.ensureContext();
      onToggleTestMode();
    });
  }

  const btnLaunch = document.getElementById('btnLaunch');
  btnLaunch.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    audio.ensureContext();
    if (physics.ball.active && physics.ball.inLane) physics.setPullingPlunger(true);
  });
  const releaseBtnLaunch = (e) => {
    e.preventDefault();
    if (physics.isPullingPlunger()) physics.releasePlunger();
  };
  btnLaunch.addEventListener('pointerup', releaseBtnLaunch);
  btnLaunch.addEventListener('pointerleave', () => {
    if (physics.isPullingPlunger()) physics.releasePlunger();
  });

  document.getElementById('btnNudgeLeft').addEventListener('click', () => physics.applyNudge(-1, -0.25));
  document.getElementById('btnNudgeUp').addEventListener('click', () => physics.applyNudge(0, -1));
  document.getElementById('btnNudgeRight').addEventListener('click', () => physics.applyNudge(1, -0.25));

  for (let c = 0; c < 3; c++) {
    document.getElementById(`knob${c}Up`).addEventListener('click', () => backglass.slideMagicColumn(c, -1));
    document.getElementById(`knob${c}Down`).addEventListener('click', () => backglass.slideMagicColumn(c, 1));
  }
  for (let s = 0; s < 4; s++) {
    const sqBtn = document.getElementById(`sq${s}Btn`);
    if (sqBtn) sqBtn.addEventListener('click', () => backglass.rotateMagicSquare(s));
  }

  document.getElementById('muteBtn').addEventListener('click', (e) => {
    audio.muted = !audio.muted;
    e.currentTarget.textContent = audio.muted ? '🔇' : '🔊';
  });
  document.getElementById('openSettingsBtn').addEventListener('click', () => backglass.openModal('settingsModal'));
  document.getElementById('closeSettingsBtn').addEventListener('click', () => backglass.closeModal('settingsModal'));
  document.getElementById('doneSettingsBtn').addEventListener('click', () => backglass.closeModal('settingsModal'));
  document.getElementById('closeHelpBtn').addEventListener('click', () => backglass.closeModal('helpModal'));
  document.getElementById('doneHelpBtn').addEventListener('click', () => backglass.closeModal('helpModal'));
  document.getElementById('btnTableHistory')?.addEventListener('click', () => {
    audio.ensureContext();
    audio.playRelayClick(1.15);
    backglass.openModal('historyModal');
  });
  document.getElementById('closeHistoryBtn')?.addEventListener('click', () => backglass.closeModal('historyModal'));
  document.getElementById('doneHistoryBtn')?.addEventListener('click', () => backglass.closeModal('historyModal'));
  document.getElementById('historyModal')?.addEventListener('click', (e) => {
    if (e.target && e.target.id === 'historyModal') backglass.closeModal('historyModal');
  });


  document.getElementById('inclinationSlider').addEventListener('input', (e) => backglass.applyInclination(e.target.value));
  document.querySelectorAll('.pitch-preset').forEach(btn => {
    btn.addEventListener('click', () => backglass.applyInclination(btn.dataset.pitch));
  });

  const leftRubberSlider = document.getElementById('leftRubberSlider');
  if (leftRubberSlider) {
    leftRubberSlider.addEventListener('input', (e) => backglass.applyLeftRubber(e.target.value));
  }
  document.querySelectorAll('.rubber-preset').forEach(btn => {
    btn.addEventListener('click', () => backglass.applyLeftRubber(btn.dataset.rubber));
  });

  document.getElementById('chkStopWhenMaxed').addEventListener('change', (e) => {
    state.stopWhenMaxed = e.target.checked;
  });
  document.getElementById('chkFreePlay').addEventListener('change', (e) => {
    state.freePlay = e.target.checked;
  });

  window.addEventListener('keydown', (e) => {
    const tag = document.activeElement?.tagName;
    if (state.editMode || isTableEditorOpen() || tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (e.code === 'Space' && !e.repeat && physics.ball.active && physics.ball.inLane) {
      e.preventDefault();
      audio.ensureContext();
      physics.setPullingPlunger(true);
    } else if ((e.code === 'KeyZ' || e.code === 'ShiftLeft') && !e.repeat) {
      audio.ensureContext();
      physics.setFlipper('left', true);
    } else if ((e.code === 'Slash' || e.code === 'ShiftRight') && !e.repeat) {
      audio.ensureContext();
      physics.setFlipper('right', true);
    } else if (e.code === 'ArrowLeft' || e.code === 'KeyA') {
      physics.applyNudge(-1, -0.25);
    } else if (e.code === 'ArrowRight' || e.code === 'KeyD') {
      physics.applyNudge(1, -0.25);
    } else if (e.code === 'ArrowUp' || e.code === 'KeyW') {
      physics.applyNudge(0, -1);
    }
  });
  window.addEventListener('keyup', (e) => {
    const tag = document.activeElement?.tagName;
    if (state.editMode || isTableEditorOpen() || tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (e.code === 'Space' && physics.isPullingPlunger()) {
      e.preventDefault();
      physics.releasePlunger();
    } else if (e.code === 'KeyZ' || e.code === 'ShiftLeft') {
      physics.setFlipper('left', false);
    } else if (e.code === 'Slash' || e.code === 'ShiftRight') {
      physics.setFlipper('right', false);
    }
  });

  window.addEventListener('resize', () => renderer.resize());
}
