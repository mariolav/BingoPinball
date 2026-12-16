export function createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch,
  onBallDrop,
  onStarHit,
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

  function loadTable(nextTable) {
    table = nextTable;
    const g = table.geometry;

    holes.length = 0;
    posts.length = 0;
    starTargets.length = 0;
    wallSegments.length = 0;
    settledBalls.length = 0;
    apronCards.length = 0;

    for (const row of g.holeRows) {
      row.xs.forEach((x, idx) => {
        holes.push({
          x, y: row.y, r: g.HOLE_R,
          num: row.nums[idx],
          badgeColor: row.colors[idx],
          occupied: false,
          isReturn: false
        });
      });
    }

    holes.push({
      x: g.returnHole.x, y: g.returnHole.y, r: g.returnHole.r,
      num: 0, badgeColor: 'return', occupied: false, isReturn: true
    });

    for (const st of g.starTargets) {
      starTargets.push({ ...st, flash: 0, cooldown: 0 });
    }
    for (const p of g.posts) {
      posts.push({ ...p });
    }
    for (const seg of g.wallSegments) {
      wallSegments.push({ ...seg });
    }
    for (const card of g.apronCards) {
      apronCards.push({ ...card, hover: false });
    }
  }

  function resetBalls() {
    settledBalls.length = 0;
    holes.forEach(h => { h.occupied = false; });
  }

  // Operator Glass-Off Test helpers: place or remove a ball directly in a hole
  function placeTestBallInHole(hole) {
    if (!hole || hole.isReturn || hole.occupied) return false;
    hole.occupied = true;
    settledBalls.push({ x: hole.x, y: hole.y, num: hole.num });
    return true;
  }

  function removeTestBallFromHole(hole) {
    if (!hole || hole.isReturn || !hole.occupied) return false;
    hole.occupied = false;
    const idx = settledBalls.findIndex(sb => sb.num === hole.num);
    if (idx !== -1) settledBalls.splice(idx, 1);
    return true;
  }

  function spawnBallInLane() {
    const g = table.geometry;
    ball.active = true;
    ball.inLane = true;
    ball.x = g.LANE_CENTER;
    ball.y = g.PF_H - 96;
    ball.vx = 0;
    ball.vy = 0;
    ball.stuckTimer = 0;
    plungerPull = 0;
    state.currentBallShot = false;
  }

  function releasePlunger() {
    if (!ball.active || !ball.inLane) return;
    if (onBeforeLaunch) onBeforeLaunch();
    // Quick click defaults to ~28% (middle); intentional pull/drag gives full 15%-100% skill control
    const p = plungerPull < 0.12 ? 0.28 : Math.max(0.15, Math.min(1, plungerPull));
    // Minimal mechanical variance so players can learn and repeat exact skill shots
    ball.vy = -(13.8 + p * 8.4 + (Math.random() - 0.5) * 0.08);
    ball.vx = (Math.random() - 0.5) * 0.05;
    plungerPull = 0;
    isPullingPlunger = false;
    const btnLaunch = document.getElementById('btnLaunch');
    if (btnLaunch) btnLaunch.textContent = 'PULL & LAUNCH';
    audio.playLaunch(p);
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
      state.tilted = true;
      state.currentWin = 0;
      audio.playTiltBuzz();
      onStatus('TILT! GAME VOIDED — WAIT FOR BALL TO SETTLE.');
    } else if (state.tiltMeter >= 55) {
      onStatus('DANGER! EASY ON THE CABINET OR IT WILL TILT!');
    }
    onUiUpdate();
  }

  function update(dt) {
    if (!table) return;
    const g = table.geometry;

    if (isPullingPlunger && ball.active && ball.inLane) {
      // Smooth ~1.5s sweep from 0% to 100% so you can easily stop on any skill-shot mark
      plungerPull = Math.min(1, plungerPull + dt * 0.65);
      const btnLaunch = document.getElementById('btnLaunch');
      if (btnLaunch) btnLaunch.textContent = `PULL: ${Math.round(plungerPull * 100)}%`;
    }

    gateOpen = Math.max(0, gateOpen - dt * 3.5);
    gateSpringAnim = Math.max(0, gateSpringAnim - dt * 4.5);
    leftRubberFlash = Math.max(0, leftRubberFlash - dt * 4.0);
    nudgeShakeX *= 0.82;
    nudgeShakeY *= 0.82;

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

    if (!ball.active) return;

    const SUBSTEPS = 4;
    const rad = (state.inclinationDeg * Math.PI) / 180;
    const gravity = 0.048 + Math.sin(rad) * 1.65;
    const subGravity = gravity / SUBSTEPS;
    const subDamp = Math.pow(0.9965, 1 / SUBSTEPS);
    const rubberHold = Math.max(0, Math.min(1, state.leftArchRubber ?? 0.90));

    for (let step = 0; step < SUBSTEPS; step++) {
      if (!ball.active) return;

      ball.vy += subGravity;
      ball.vx *= subDamp;
      ball.vy *= subDamp;

      ball.x += ball.vx / SUBSTEPS;
      ball.y += ball.vy / SUBSTEPS;

      // 1. Curved Top Arch with Adjustable Upper-Left Rubber Pad (eliminates rightward bias)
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
            // Clean billiard reflection on top arch (no sticky damping)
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

      if (ball.inLane) {
        if (ball.y > g.GATE_PIVOT_Y && ball.x - g.BALL_R < g.LANE_X + 3) {
          ball.x = g.LANE_X + 3 + g.BALL_R;
          ball.vx = Math.abs(ball.vx) * 0.5;
        }
        if (ball.y > g.PF_H - 96 && ball.vy > 0) {
          ball.y = g.PF_H - 96;
          ball.vy = 0;
          ball.vx = 0;
        }
        if (ball.y < g.GATE_PIVOT_Y && ball.x < g.LANE_X - 2) {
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

      const gateLimitX = g.LANE_X - 4 - g.BALL_R;
      if (!ball.inLane && ball.y < g.GATE_PIVOT_Y + 8 && ball.x > gateLimitX) {
        ball.x = gateLimitX;
        if (ball.vx > -0.2) {
          ball.vx = -Math.max(3.4, Math.abs(ball.vx) * 0.95);
          ball.vy = Math.max(ball.vy * 0.82, 0.48);
          gateSpringAnim = 1.0;
          audio.playGateSpringBounce();
        }
      } else if (!ball.inLane && ball.x > gateLimitX) {
        ball.x = gateLimitX;
        if (ball.vx > 0) ball.vx = -Math.abs(ball.vx) * 0.68;
      }

      if (!ball.inLane) {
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
              ball.vx -= 1.65 * dot * nx;
              ball.vy -= 1.65 * dot * ny;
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
              // Upper-left cylindrical rubber stopper: true billiard rebound
              // 0% tight = lively 0.96 bounce, 90-100% loose = soft 0.42-0.48 bounce (never sticks)
              let bounce = p.color === 'red' ? 1.85 : 1.72;
              if (isUpperLeftCushion) {
                const restitution = 0.96 - rubberHold * 0.54;
                bounce = 1.0 + restitution;
                leftRubberFlash = 1.0;
              }
              ball.vx -= bounce * dot * nx;
              ball.vy -= bounce * dot * ny;
              if (isUpperLeftCushion) {
                // Guarantee clean separation off the rubber cylinder even on slow taps
                const kick = 0.22 + (1 - rubberHold) * 0.55;
                if (Math.abs(dot) < 1.6) {
                  ball.vx += nx * kick;
                  ball.vy += ny * kick;
                }
              } else if (p.color === 'red' && Math.abs(dot) < 1.8) {
                ball.vx += nx * 0.55;
                ball.vy += ny * 0.52;
              }
              if (Math.abs(dot) > 0.9) audio.playPostThud(Math.abs(dot) / 6);
            }
          }
        }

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

        for (const h of holes) {
          const dx = h.x - ball.x;
          const dy = h.y - ball.y;
          const dist = Math.hypot(dx, dy);
          if (!h.occupied) {
            if (dist < h.r + 3.2 && dist > 0.001) {
              const pull = h.isReturn ? 0.14 : 0.11;
              ball.vx += (dx / dist) * pull;
              ball.vy += (dy / dist) * pull;
            }
            const speed = Math.hypot(ball.vx, ball.vy);
            if (dist < h.r * 0.68 && (h.isReturn || speed < 5.6)) {
              ball.active = false;
              if (!h.isReturn) {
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

        if (ball.y > 688) {
          ball.active = false;
          onBallDrop(holes[holes.length - 1]);
          return;
        }
      }
    }

    if (!ball.inLane) {
      const speed = Math.hypot(ball.vx, ball.vy);
      if (speed < 0.22) {
        ball.stuckTimer += dt;
        if (ball.stuckTimer > 0.75) {
          ball.vx += (214 - ball.x) * 0.014;
          ball.vy += 0.45;
          ball.stuckTimer = 0;
        }
      } else {
        ball.stuckTimer = 0;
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
    loadTable,
    resetBalls,
    placeTestBallInHole,
    removeTestBallFromHole,
    spawnBallInLane,
    releasePlunger,
    applyNudge,
    update,
    getTable: () => table,
    setPullingPlunger: (val) => { isPullingPlunger = val; },
    isPullingPlunger: () => isPullingPlunger,
    setPlungerPull: (val) => { plungerPull = Math.max(0, Math.min(1, val)); },
    getRenderState: () => ({ plungerPull, gateOpen, gateSpringAnim, leftRubberFlash, nudgeShakeX, nudgeShakeY })
  };
}
