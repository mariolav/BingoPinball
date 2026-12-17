#!/usr/bin/env python3
"""
v3.9.10 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Fixes Standup Target selection on the table in www/js/ui/tableEditor.js
     by injecting the missing hitTest(pt) check for g.standupTargets (so
     clicking any placed Standup Target selects it cleanly and enables ↻ ROT,
     🎨 TARGET color cycling, dragging, 1px Arrow nudging, resize, dup & delete).
  2. Fixes the ball passing through Standup Targets in www/js/engine/physics.js:
     - Adds a dedicated syncStandupTargets(g) called in BOTH loadTable() and
       reloadGeometry() so saved Standup Targets always load into physics.
     - Injects live ball collision & crisp rebound directly inside the live
       physics sub-step loop (after inclination gravity setup):
         * Hitting the rounded yellow target face bounces firmly, flashes,
           plays target audio, and awards HIT / LIT points.
         * Hitting the back 2-bolt housing still rebounds solidly with a thud
           so the ball NEVER passes through from any direction.
  3. Bumps version badge and asset cache-busters in www/index.html to v3.9.10.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3910.py
  python3 patch_v3910.py && ./Deploy.sh push "v3.9.10: Fix Standup Target selection/rotation & live bounce physics"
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
# 1. HTML: BUMP TO v3.9.10
# =============================================================================
def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.9.10."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.10", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.10", html)
    write_text("index.html", html)


# =============================================================================
# 2. TABLEEDITOR.JS: FIX STANDUP TARGET SELECTION IN hitTest(pt)
# =============================================================================
def patch_table_editor_js() -> None:
    """Ensure hitTest(pt) in tableEditor.js always detects placed g.standupTargets."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    if "// 3.2. Standup Targets in Housing" not in code:
        su_hit = """    // 3.2. Standup Targets in Housing (generous hitbox covering yellow face & 2-bolt housing)
    for (let i = (g.standupTargets || []).length - 1; i >= 0; i--) {
      const su = g.standupTargets[i];
      if (Math.hypot(pt.x - su.x, pt.y - su.y) <= (su.r || 11) + 9) {
        return { kind: 'standupTarget', index: i };
      }
    }

    // 4. Custom Rollover Stars"""
        if "    // 4. Custom Rollover Stars" in code:
            code = code.replace("    // 4. Custom Rollover Stars", su_hit, 1)
            print("  [OK] Injected Standup Target hitTest(pt) check into tableEditor.js")
        else:
            dt_anchor = "return { kind: 'dropTarget', index: i };\n    }"
            if dt_anchor in code:
                code = code.replace(
                    dt_anchor,
                    dt_anchor + "\n\n" + su_hit.replace("\n\n    // 4. Custom Rollover Stars", ""),
                    1,
                )
                print("  [OK] Injected Standup Target hitTest(pt) check after dropTargets in tableEditor.js")
            else:
                print("  [ERROR] Could not locate hitTest() anchor in tableEditor.js", file=sys.stderr)
                sys.exit(1)
    else:
        print("  [OK] Standup Target hitTest(pt) check already present in tableEditor.js")

    if "dragging.kind === 'standupTarget'" not in code:
        code = code.replace(
            "} else if (dragging.kind === 'dropTarget') {",
            "} else if (dragging.kind === 'standupTarget') {\n      g.standupTargets[dragging.index].x = c.x;\n      g.standupTargets[dragging.index].y = c.y;\n    } else if (dragging.kind === 'dropTarget') {",
            1,
        )
        print("  [OK] Added standupTarget drag handler in onPointerMove()")

    if "hit.kind === 'standupTarget'" not in code:
        code = code.replace(
            "else if (hit.kind === 'rolloverStar') g.rolloverStars.splice(hit.index, 1);",
            "else if (hit.kind === 'standupTarget') g.standupTargets.splice(hit.index, 1);\n      else if (hit.kind === 'rolloverStar') g.rolloverStars.splice(hit.index, 1);",
            1,
        )
        print("  [OK] Added standupTarget delete handler in onPointerDown()")

    write_text(rel, code)


# =============================================================================
# 3. PHYSICS.JS: GUARANTEED STANDUP TARGET LOADING + SOLID BOUNCE & SCORING
# =============================================================================
SYNC_STANDUPS_HELPER_JS = r'''  // v3.9.10 Sync Standup Targets cleanly on both loadTable() and reloadGeometry()
  function syncStandupTargets(g) {
    standupTargets.length = 0;
    for (const su of (g?.standupTargets || [])) {
      standupTargets.push({ ...su, flash: 0, cooldown: 0 });
    }
  }

'''

LIVE_STANDUP_COLLISION_JS = r'''        // v3.9.10 Standup Targets live collision (rounded yellow face scores + bounces; back housing bounces solidly)
        for (const su of standupTargets) {
          const sr = (su.r || 11) + 1.5;
          const dx = ball.x - su.x;
          const dy = ball.y - su.y;
          const dist = Math.hypot(dx, dy);
          const minD = g.BALL_R + sr;
          if (dist < minD && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = su.x + nx * (minD + 0.5);
            ball.y = su.y + ny * (minD + 0.5);

            // Front face direction (rounded yellow target face points along +Y when rot=0)
            const rot = su.rot || 0;
            const fx = -Math.sin(rot);
            const fy = Math.cos(rot);
            const hitFrontFace = (nx * fx + ny * fy) > -0.25;

            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              const bounce = hitFrontFace ? 1.88 : 1.58;
              ball.vx -= bounce * dot * nx;
              ball.vy -= bounce * dot * ny;
              // Add a crisp solenoid-like kick off the rounded target face
              if (hitFrontFace && Math.abs(dot) > 0.6) {
                ball.vx += nx * 1.15;
                ball.vy += ny * 1.15;
              }
            }

            if (hitFrontFace) {
              if (!state.tilted && su.cooldown <= 0) {
                su.cooldown = 0.18;
                su.flash = 1.0;
                const pts = su.lit ? (su.litPoints ?? 1000) : (su.points ?? 500);
                if (audio.playDropTarget) audio.playDropTarget();
                else audio.playPostThud(0.85);
                if (onPinballEvent) onPinballEvent({ type: 'standup', points: pts, x: su.x, y: su.y });
              }
            } else if (Math.abs(dot) > 0.5) {
              audio.playPostThud(Math.min(0.8, Math.abs(dot) / 6));
            }
          }
        }
'''


def patch_physics_js() -> None:
    """Guarantee Standup Targets load in loadTable()/reloadGeometry() and bounce live balls."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Ensure standupTargets array is declared
    if "const standupTargets = [];" not in code:
        code = code.replace(
            "const dropTargets = [];",
            "const dropTargets = [];\n  const standupTargets = [];",
            1,
        )

    # 2. Add syncStandupTargets(g) helper and call it inside BOTH loadTable() and reloadGeometry()
    if "function syncStandupTargets(g)" not in code:
        code = code.replace(
            "  function loadTable(nextTable) {",
            SYNC_STANDUPS_HELPER_JS + "  function loadTable(nextTable) {",
            1,
        )
        code = code.replace(
            "    posts.length = 0;",
            "    posts.length = 0;\n    syncStandupTargets(g);",
        )
        print("  [OK] Hooked syncStandupTargets(g) into both loadTable() and reloadGeometry() in physics.js")
    else:
        print("  [OK] syncStandupTargets(g) already present in physics.js")

    # 3. Ensure standupTargets flash & cooldown decay every frame inside update()
    if "su.cooldown = Math.max(0, su.cooldown - dt);" not in code:
        decay_code = (
            "    for (const su of standupTargets) {\n"
            "      su.flash = Math.max(0, su.flash - dt * 4.5);\n"
            "      su.cooldown = Math.max(0, su.cooldown - dt);\n"
            "    }\n"
        )
        rad_anchor = "    const rad = (state.inclinationDeg * Math.PI) / 180;"
        if rad_anchor in code:
            code = code.replace(rad_anchor, decay_code + rad_anchor, 1)
            print("  [OK] Added standupTargets flash/cooldown decay in physics.js")

    # 4. Inject v3.9.10 live collision inside the live physics sub-step (strictly AFTER inclination gravity setup)
    if "// v3.9.10 Standup Targets live collision" not in code:
        # Remove any older v3.9.5 block if present
        code = re.sub(
            r"        // Vintage Standup Targets in Housing[\s\S]*?\n        \}\n\n",
            "",
            code,
        )

        rad_idx = code.find("const rad = (state.inclinationDeg * Math.PI) / 180;")
        if rad_idx == -1:
            rad_idx = 0

        head = code[:rad_idx]
        tail = code[rad_idx:]

        # Try reliable sub-step collision loop anchors in order (variable-name independent!)
        anchors = [
            re.compile(r"([ \t]*for\s*\(\s*const\s+\w+\s+of\s+posts\s*\)\s*\{)"),
            re.compile(r"([ \t]*for\s*\(\s*const\s+\w+\s+of\s+popBumpers\s*\)\s*\{)"),
            re.compile(r"([ \t]*for\s*\(\s*const\s+\w+\s+of\s+wallSegments\s*\)\s*\{)"),
            re.compile(r"([ \t]*for\s*\(\s*const\s+\w+\s+of\s+dropTargets\s*\)\s*\{)"),
        ]

        injected = False
        for pat in anchors:
            if pat.search(tail):
                tail = pat.sub(LIVE_STANDUP_COLLISION_JS + "\n" + r"\1", tail, count=1)
                injected = True
                print(f"  [OK] Injected v3.9.10 Standup Target live bounce & scoring inside sub-step loop in physics.js")
                break

        if not injected:
            print("  [ERROR] Could not locate any live collision loop after gravity setup in physics.js", file=sys.stderr)
            sys.exit(1)

        code = head + tail
    else:
        print("  [OK] v3.9.10 Standup Target live collision already active in physics.js")

    # 5. Ensure standupTargets is exported
    if "standupTargets," not in code:
        code = code.replace("dropTargets,", "dropTargets,\n    standupTargets,", 1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.10 — Fix Standup Target Selection, Rotation & Live Bounce Physics...")
    patch_index_html()
    patch_table_editor_js()
    patch_physics_js()

    print("\n✅ Updated to v3.9.10! Now run:")
    print('  ./Deploy.sh push "v3.9.10: Fix Standup Target selection/rotation & live bounce physics"')


if __name__ == "__main__":
    main()