# ... existing code ...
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

    // On TILT, any active ball immediately falls free into playfield without scoring/counting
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

  // Operator Glass-Off Test Mode: drop a live ball onto the playfield with real inertia
  function dropLiveTestBallAt(x, y) {
    if (!table) return;
    const g = table.geometry;
    const clampedX = Math.max(24 + g.BALL_R + 2, Math.min(g.LANE_X - g.BALL_R - 4, x));
    const clampedY = Math.max(40, Math.min(g.PF_H - 95, y));
    ball.active = true;
    ball.inLane = false;
    ball.x = clampedX;
    ball.y = clampedY;
    ball.vx = (Math.random() - 0.5) * 0.4;
    ball.vy = 0.25;
    ball.stuckTimer = 0;
    audio.playRelayClick(1.15);
    onStatus(`DROPPED LIVE TEST BALL AT (${Math.round(clampedX)}, ${Math.round(clampedY)}) — WATCH INERTIA & STOPPER BOUNCES.`);
    onUiUpdate();
  }

  function applyNudge(dx, dy) {
# ... existing code ...
  return {
    ball,
    holes,
    posts,
    starTargets,
    wallSegments,
    settledBalls,
    apronCards,
    flippers,
    loadTable,
    resetBalls,
    triggerBallRelease,
    setFlipper,
    placeTestBallInHole,
    removeTestBallFromHole,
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
"""

# =============================================================================
# 5. UPDATED RENDERER (Draws Shifting Under-Board Ball-Release Plate)
# =============================================================================
# ... existing code ...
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
# ... existing code ...
# =============================================================================
# 7. UPDATED MAIN.JS (New Game Shifts Under-Board Plate to Drop Settled Balls)
# =============================================================================
MAIN_JS = r"""
# ... existing code ...
function handleTestClearHand() {
  state.heldBall = false;
  audio.playRelayClick(0.85);
  backglass.setStatus('GLASS OFF: BALL REMOVED FROM PLAYFIELD.');
  backglass.updateUI();
}

function handleTestPlayfieldDrop(pt) {
  state.heldBall = false;
  physics.dropLiveTestBallAt(pt.x, pt.y);
}

initTableSelector({
  tables: TABLES,
  getActiveId: () => activeTable.id,
  onSelectTable: (id) => loadActiveTable(id),
  openModal: (id) => backglass.openModal(id),
  closeModal: (id) => backglass.closeModal(id)
});

bindInputs({
  canvas,
  audio,
  state,
  physics,
  renderer,
  backglass,
  onTestHoleClick: handleTestHoleClick,
  onTestStarClick: handleTestStarClick,
  onTestClearHand: handleTestClearHand,
  onTestPlayfieldDrop: handleTestPlayfieldDrop,
  onToggleTestMode: handleToggleTestMode
});
# ... existing code ...