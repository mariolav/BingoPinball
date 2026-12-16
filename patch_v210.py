# ... existing code ...
    // Left & Right Outlane Rollover Triggers (Left outlane has 1x-per-ball Kickback Ejector)
    outlanes: [
      { id: 'L_OUT', x: 40, y: 546, r: 12, points: 1000, kickback: true },
      { id: 'R_OUT', x: 388, y: 546, r: 12, points: 1000, kickback: false }
    ],

    // 3 Ornate Starburst Pop Bumpers in tight upper triangle
# ... existing code ...
    // Outer walls, A-B-C dividers, inlane/outlane dividers, slingshot backs, and wide outhole funnel
    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 572 },
      { x1: 24, y1: 572, x2: 122, y2: 654 },
      { x1: 122, y1: 654, x2: 200, y2: 690 },
      { x1: 404, y1: 205, x2: 404, y2: 572 },
      { x1: 404, y1: 572, x2: 306, y2: 654 },
      { x1: 306, y1: 654, x2: 228, y2: 690 },
      { x1: 56, y1: 468, x2: 56, y2: 552 },
      { x1: 56, y1: 552, x2: 122, y2: 614 },
      { x1: 372, y1: 468, x2: 372, y2: 552 },
      { x1: 372, y1: 552, x2: 306, y2: 614 },
      { x1: 136, y1: 94, x2: 136, y2: 146 },
# ... existing code ...
def patch_index_html() -> None:
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v2.1.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=2.1.1", html)

    new_html, count = re.subn(
# ... existing code ...
        code = code.replace(
            "for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });",
            "for (const dt of (g.dropTargets || [])) dropTargets.push({ ...dt, down: false, flash: 0 });\n    for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });\n    if (g.spinner) spinner = { ...g.spinner, angle: 0, spinVel: 0, accum: 0, cooldown: 0, flash: 0 };",
            1,
        )

    # Re-arm left outlane kickback ejector on each new ball spawn
    if "ol.kickReady = Boolean(ol.kickback);" not in code:
        code = code.replace(
            "state.currentBallShot = false;",
            "state.currentBallShot = false;\n    for (const ol of outlanes) ol.kickReady = Boolean(ol.kickback);",
            1,
        )

    # Support resetting a single bank ('left' or 'right') or all targets
# ... existing code ...
    # Add outlanes & spinner collision checks inside substeps
    if "for (const ol of outlanes)" not in code:
        outlane_spinner_hits = """
        // Left & Right Outlane Rollovers (+ Left Outlane Kickback Ejector)
        for (const ol of outlanes) {
          if (!state.tilted && ol.cooldown <= 0) {
            const dist = Math.hypot(ball.x - ol.x, ball.y - ol.y);
            if (dist < ol.r + g.BALL_R * 0.35) {
              ol.flash = 1.0;
              ol.cooldown = 1.2;
              if (ol.kickReady) {
                ol.kickReady = false;
                ball.vy = -14.5;
                ball.vx = 0.7;
                if (audio.playSlingshot) audio.playSlingshot();
                if (onPinballEvent) onPinballEvent({ type: 'kickback', id: ol.id, points: ol.points, x: ol.x, y: ol.y });
              } else {
                audio.playStarSpot();
                if (onPinballEvent) onPinballEvent({ type: 'outlane', id: ol.id, points: ol.points, x: ol.x, y: ol.y });
              }
            }
          }
        }

        // Left Orbit Whirring Spinner trigger
# ... existing code ...
    else:
        # Upgrade existing outlane block to support Left Outlane Kickback Ejector
        code = re.sub(
            r"for \(const ol of outlanes\) \{[\s\S]*?onPinballEvent\(\{ type: 'outlane'[^\n]*\n\s*\}\n\s*\}\n\s*\}",
            """for (const ol of outlanes) {
          if (!state.tilted && ol.cooldown <= 0) {
            const dist = Math.hypot(ball.x - ol.x, ball.y - ol.y);
            if (dist < ol.r + g.BALL_R * 0.35) {
              ol.flash = 1.0;
              ol.cooldown = 1.2;
              if (ol.kickReady) {
                ol.kickReady = false;
                ball.vy = -14.5;
                ball.vx = 0.7;
                if (audio.playSlingshot) audio.playSlingshot();
                if (onPinballEvent) onPinballEvent({ type: 'kickback', id: ol.id, points: ol.points, x: ol.x, y: ol.y });
              } else {
                audio.playStarSpot();
                if (onPinballEvent) onPinballEvent({ type: 'outlane', id: ol.id, points: ol.points, x: ol.x, y: ol.y });
              }
            }
          }
        }""",
            code,
            count=1,
        )

    if "getSpinner: () => spinner," not in code:
# ... existing code ...
      for (const ol of (physics.outlanes || [])) {
        ctx.save();
        const kbLit = !state.tilted && ol.kickReady;
        ctx.fillStyle = ol.flash > 0.05 ? '#ffffff' : (kbLit ? '#42e87a' : 'rgba(180, 32, 32, 0.72)');
        ctx.strokeStyle = kbLit ? '#ffffff' : '#f5d27a';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(ol.x, ol.y, 8.0, 0, Math.PI * 2);
        ctx.fill(); ctx.stroke();
        if (kbLit) {
          ctx.fillStyle = '#062912';
          ctx.font = 'bold 8px Oswald, sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('▲', ol.x, ol.y + 0.5);
        }
        ctx.restore();
      }
    }
# ... existing code ...
    if "if (table.artStyle === 'royalTiger')" not in code:
        code, dyn_count = re.subn(
            r"(for \(const pb of physics\.popBumpers\))",
            ROYAL_TIGER_DYNAMIC_LIGHTS + "\n    \\1",
            code,
            count=1,
        )
        if dyn_count == 0:
            print("  [WARN] Could not inject Royal Tiger dynamic lights in renderer.js!", file=sys.stderr)

    # Support angled drop targets when dtItem.bank is 'left' or 'right'
# ... existing code ...
  } else if (ev.type === 'spinner') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, '+100', '#7df9ff', 4);
  } else if (ev.type === 'kickback') {
    addPinballScore(ev.points);
    advancePinballBonus(1);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, 'KICKBACK! +1,000', '#42e87a', 14);
    backglass.setStatus(`LEFT KICKBACK SAVE! +1,000 PTS & BALL FIRED BACK IN PLAY!`);
  } else if (ev.type === 'outlane') {
    addPinballScore(ev.points);
# ... existing code ...
    print("\n✅ Updated to v2.1.1! Now run:")
    print('  ./Deploy.sh push "v2.1.1: Widen outlanes, add left kickback ejector & enable Royal Tiger lights"')


if __name__ == "__main__":
    main()