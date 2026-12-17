#!/usr/bin/env python3
"""
v3.6.6 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.6.4 or v3.6.5 (100% standalone, idempotent):
  1. Replaces the harsh square-wave buzz in audio.js playRelayClick() with a
     soft, warm mechanical relay tap (eliminating the "amplifier plug-in" noise).
  2. Makes selecting ANY chrome guide line in 🛠️ EDIT effortless (13px hitbox)
     so nearby posts don't steal the click when converting multiple walls to
     Bally SP-112A coiled extension springs (〰️ SPRING: ON / OFF).
  3. Lights up the 25 Bingo playfield hole number circles in bright glowing
     incandescent yellow/gold (with a warm #44 bulb halo) whenever that number
     is lit by a dropped ball or ★ SPOT — while unlit holes stay classic Bally
     crimson-red.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.6.6.

Usage:
  python3 patch_v366.py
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


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters to v3.6.6."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.6.6", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.6.6", html)
    write_text("index.html", html)


def patch_audio_js() -> None:
    """Replace harsh square-wave buzz in playRelayClick() with a soft mechanical relay tap."""
    rel = "js/engine/audio.js"
    code = read_text(rel)

    soft_relay = r"""  playRelayClick(pitch = 1.0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(310 * pitch, now);
    osc.frequency.exponentialRampToValueAtTime(115 * pitch, now + 0.024);
    gain.gain.setValueAtTime(0.032, now);
    gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.028);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.03);
  }"""

    relay_re = re.compile(r"  playRelayClick\(pitch = 1\.0\) \{[\s\S]*?\n  \}")
    if relay_re.search(code):
        code = relay_re.sub(soft_relay, code, count=1)
        print("  [OK] Softened playRelayClick() in audio.js (removed harsh square-wave buzz)")
    else:
        print("  [WARN] Could not locate playRelayClick() in audio.js", file=sys.stderr)

    write_text(rel, code)


LIT_BINGO_BADGES_RENDER_JS = r'''
    // Dynamic Incandescent Lit Bingo Hole Number Circles (classic Bally #44 yellow bulb glow!)
    if (!state.tilted && state.litNumbers && state.litNumbers.size > 0) {
      for (const h of physics.holes) {
        if (h.isReturn || h.isOuthole || !state.litNumbers.has(h.num)) continue;
        const by = h.y + h.r + 8.5;
        ctx.save();
        // Warm incandescent bulb halo around the lit number circle
        const glow = ctx.createRadialGradient(h.x, by, 2, h.x, by, 17);
        glow.addColorStop(0, 'rgba(255, 245, 160, 0.92)');
        glow.addColorStop(0.55, 'rgba(255, 198, 56, 0.45)');
        glow.addColorStop(1, 'rgba(255, 170, 20, 0)');
        ctx.fillStyle = glow;
        ctx.beginPath();
        ctx.arc(h.x, by, 17, 0, Math.PI * 2);
        ctx.fill();

        // Subtle warm rim glow around the hole bezel itself
        ctx.strokeStyle = 'rgba(255, 224, 110, 0.65)';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(h.x, h.y, h.r + 3.2, 0, Math.PI * 2);
        ctx.stroke();

        // Bright lit yellow-gold number circle
        const badgeGrad = ctx.createRadialGradient(h.x - 2, by - 2, 1.5, h.x, by, 9.2);
        badgeGrad.addColorStop(0, '#fffce0');
        badgeGrad.addColorStop(0.55, '#ffd84d');
        badgeGrad.addColorStop(1, '#e08e12');
        ctx.fillStyle = badgeGrad;
        ctx.beginPath();
        ctx.arc(h.x, by, 9.1, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 1.4;
        ctx.stroke();

        // Crisp dark-brown illuminated number
        ctx.fillStyle = '#2b1004';
        ctx.font = 'bold 9.8px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(h.num), h.x, by + 0.5);
        ctx.restore();
      }
    }
'''


def patch_renderer_js() -> None:
    """Make all 25 unlit Bingo badges classic crimson-red and dynamically light them yellow when scored."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. In buildStaticCache(), render all 25 unlit Bingo hole badges in classic Bally crimson-red
    old_badge_fill = "sctx.fillStyle = h.badgeColor === 'red' ? '#cf231e' : '#e6a022';"
    new_badge_fill = "sctx.fillStyle = '#b81d18'; // Unlit classic Bally crimson-red (lights yellow dynamically when hit!)"
    if old_badge_fill in code:
        code = code.replace(old_badge_fill, new_badge_fill, 1)
        code = code.replace(
            "sctx.fillStyle = h.badgeColor === 'red' ? '#ffffff' : '#241205';",
            "sctx.fillStyle = '#fff5dc';",
            1,
        )
        print("  [OK] Set unlit Bingo hole badges to classic Bally crimson-red in renderer.js")

    # 2. In draw(), render glowing incandescent yellow/gold badges for all lit Bingo numbers
    if "Dynamic Incandescent Lit Bingo Hole Number Circles" not in code:
        anchor = "    for (const sb of physics.settledBalls) {"
        if anchor in code:
            code = code.replace(anchor, LIT_BINGO_BADGES_RENDER_JS.lstrip("\n") + "\n" + anchor, 1)
            print("  [OK] Added glowing incandescent yellow lit Bingo hole circles in renderer.js")
        else:
            print("  [ERROR] Could not locate physics.settledBalls loop in renderer.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] Dynamic lit Bingo hole circles already active in renderer.js")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Make selecting any wall line effortless & keep 〰️ SPRING toggle silent and reliable."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Widen wallLine hit-test radius from 8px -> 13px so side walls & guide lines are super easy to select
    if "distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8" in code:
        code = code.replace(
            "distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8",
            "distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 13",
            1,
        )
        print("  [OK] Widened wallLine hit-test tolerance to 13px in tableEditor.js")

    # 2. Also check direct wallLine hits (within 6px of a guide rail) BEFORE posts so side-rail posts
    #    never steal clicks when you click directly on a perimeter wall line
    if "// 1.2. Direct Guide Line Body" not in code:
        direct_wall_hit = """    // 1.2. Direct Guide Line Body (tight 6px hit so nearby posts don't block selecting side walls)
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 6) {
        return { kind: 'wallLine', index: i };
      }
    }

    // 2. Pop Bumpers"""
        if "    // 2. Pop Bumpers" in code:
            code = code.replace("    // 2. Pop Bumpers", direct_wall_hit, 1)
            print("  [OK] Prioritized direct wall-line body clicks over nearby posts in tableEditor.js")

    # 3. Silence selection click in onPointerDown() (no sound when picking parts in Edit mode)
    code = code.replace(
        "    audio.playRelayClick(1.05);\n    return true;",
        "    return true;",
    )

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.6.6 — Lit Yellow Bingo Hole Circles, Soft Relay Sound & Easy Spring-Rail Selection...")
    patch_index_html()
    patch_audio_js()
    patch_renderer_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.6.6! Now run:")
    print('  ./Deploy.sh push "v3.6.6: Lit yellow Bingo hole badges, soft relay audio & easy spring-rail selection"')


if __name__ == "__main__":
    main()