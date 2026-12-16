#!/usr/bin/env python3
"""
v3.4.1 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.4.0 (or v3.3.9):
  1. Adds full Flipper editing to the Visual Table Editor:
     - Move any flipper by dragging its pivot or bat
     - Resize flipper length with ➖ / ➕ (36px - 100px)
     - Duplicate (📋 DUP), Delete (🗑️ DEL), or place new flippers (⚡ +FLIP)
     - Multi-select ⊞ ALIGN & 📏 =SIZE support for flippers
     - Live-syncs edited flippers inside physics.js reloadGeometry()
  2. Auto-recovers missing, null/NaN, offscreen, or stacked Help Cards
     (apronCards) in BOTH physics.js and tableEditor.js so previously saved
     SQLite tables immediately get their 2 Help Cards back on load.
  3. Bumps version badge and cache-busting query params to v3.4.1.

Usage:
  python3 patch_v341.py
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
    """Bump version to v3.4.1 and add ⚡ +FLIP button to Row 1 of #tableEditorBar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.4.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.4.1", html)

    if 'data-edtool="addFlipper"' not in html:
        flip_btn = (
            '            <button type="button" data-edtool="addFlipper" '
            'title="Click playfield to place a Left or Right Flipper" '
            'class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold '
            'bg-stone-800 text-red-200 border border-red-400/70">⚡ +FLIP</button>\n'
        )
        anchor = '<button type="button" data-edtool="addSling"'
        if anchor in html:
            html = html.replace(anchor, flip_btn + "            " + anchor, 1)
            print("  [OK] Added ⚡ +FLIP button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate addSling button anchor in index.html", file=sys.stderr)

    write_text("index.html", html)


def patch_physics_js() -> None:
    """Live-sync flippers in reloadGeometry() and auto-heal missing/corrupted apronCards on load."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    # 1. Add a self-healing normalizeApronCards() helper inside createPhysicsEngine()
    if "function normalizeApronCards" not in code:
        norm_helper = r"""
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
"""
        code = code.replace("  function loadTable(nextTable) {", norm_helper + "\n  function loadTable(nextTable) {", 1)
        code = code.replace(
            "for (const card of g.apronCards) {\n      apronCards.push({ ...card, hover: false });\n    }",
            "for (const card of normalizeApronCards(g, nextTable)) {\n      apronCards.push({ ...card, hover: false });\n    }",
            1,
        )
        code = code.replace(
            "for (const card of (g.apronCards || [])) apronCards.push({ ...card, hover: false });",
            "for (const card of normalizeApronCards(g, nextTable)) apronCards.push({ ...card, hover: false });",
            1,
        )
        print("  [OK] Added normalizeApronCards() auto-recovery in physics.js")

    # 2. Live-sync flippers inside reloadGeometry() so moving/resizing/adding flippers updates immediately
    if "for (const fl of (g.flippers || []))" not in code:
        flipper_sync = (
            "    flippers.length = 0;\n"
            "    for (const fl of (g.flippers || [])) {\n"
            "      flippers.push({ ...fl, angle: fl.restAngle, pressed: false, omega: 0 });\n"
            "    }\n"
        )
        anchor = "    for (const p of (g.posts || [])) posts.push({ ...p });"
        if anchor in code:
            code = code.replace(anchor, flipper_sync + anchor, 1)
            print("  [OK] Added live flipper sync to reloadGeometry() in physics.js")
        else:
            print("  [WARN] Could not locate reloadGeometry() posts loop in physics.js", file=sys.stderr)

    # 3. Allow flippers to fire whenever flippers.length > 0 (even if added to a non-flipper table)
    code = code.replace(
        "if (!table?.features?.flippers || state.tilted) return;",
        "if ((!table?.features?.flippers && flippers.length === 0) || state.tilted) return;",
    )

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Add full Flipper editing + stronger Help Card recovery to tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Strengthen sanitizeApronCards() to also restore missing/empty apronCards arrays
    old_sanitize_re = re.compile(
        r"  function sanitizeApronCards\(g\) \{[\s\S]*?\n  \}"
    )
    strong_sanitize = r"""  function sanitizeApronCards(g, tbl = null) {
    if (!g) return;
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
  }"""
    if old_sanitize_re.search(code):
        code = old_sanitize_re.sub(strong_sanitize, code, count=1)
        print("  [OK] Upgraded sanitizeApronCards() to restore missing/empty cards in tableEditor.js")
    elif "function sanitizeApronCards" not in code:
        code = code.replace(
            "  function syncLiveTable() {",
            strong_sanitize + "\n\n  function syncLiveTable() {",
            1,
        )
        code = code.replace(
            "  function syncLiveTable() {\n    const t = resolveTable();\n    if (!t) return;",
            "  function syncLiveTable() {\n    const t = resolveTable();\n    if (!t) return;\n    sanitizeApronCards(t.geometry, t);",
            1,
        )

    # 2. Add flipper descriptions, names & tool labels
    if "flipper:" not in code:
        code = code.replace(
            "slingCorner: 'Slingshot corner",
            "flipper: 'Mechanical Flipper — drag anywhere to move, use ➖ / ➕ to resize length, or Align & =Size!',\n  slingCorner: 'Slingshot corner",
            1,
        )
        code = code.replace(
            "slingCorner: 'SLINGSHOT',",
            "flipper: 'FLIPPER',\n      slingCorner: 'SLINGSHOT',",
            1,
        )
        code = code.replace(
            "addSling: 'ADD SLINGSHOT',",
            "addFlipper: 'ADD FLIPPER',\n      addSling: 'ADD SLINGSHOT',",
            1,
        )
        code = code.replace(
            "addSling: 'CLICK PLAYFIELD TO PLACE A TRIANGULAR SLINGSHOT KICKER.',",
            "addFlipper: 'CLICK PLAYFIELD TO PLACE A LEFT OR RIGHT MECHANICAL FLIPPER.',\n      addSling: 'CLICK PLAYFIELD TO PLACE A TRIANGULAR SLINGSHOT KICKER.',",
            1,
        )
        code = code.replace(
            "slingCorner: '📐 SLINGSHOT',",
            "flipper: `⚡ ${(selItem.side || 'left').toUpperCase()} FLIPPER (LEN:${Math.round(selItem.length || 66)})`,\n        slingCorner: '📐 SLINGSHOT',",
            1,
        )

    # 3. Resolve flipper in getItemByRef(), getItemCenter(), getMatchingToolForSelection()
    if "ref.kind === 'flipper'" not in code:
        code = code.replace(
            "if (ref.kind === 'helpCard') return (g.apronCards || [])[ref.index] || null;",
            "if (ref.kind === 'helpCard') return (g.apronCards || [])[ref.index] || null;\n    if (ref.kind === 'flipper') return (g.flippers || [])[ref.index] || null;",
            1,
        )
        code = code.replace(
            "if (ref.kind === 'helpCard') return { x: item.x + item.w / 2",
            "if (ref.kind === 'flipper') {\n      const len = item.length || 66;\n      const ang = item.restAngle ?? (item.side === 'right' ? Math.PI - 0.44 : 0.44);\n      return { x: item.x + Math.cos(ang) * len * 0.5, y: item.y + Math.sin(ang) * len * 0.5, r: 16 };\n    }\n    if (ref.kind === 'helpCard') return { x: item.x + item.w / 2",
            1,
        )
        code = code.replace(
            "if (sel.kind === 'slingBody' || sel.kind === 'slingCorner') return 'addSling';",
            "if (sel.kind === 'flipper') return 'addFlipper';\n    if (sel.kind === 'slingBody' || sel.kind === 'slingCorner') return 'addSling';",
            1,
        )

    # 4. Draw miniature flipper in the 36x36 visual preview box
    if "mode === 'flipper'" not in code:
        flip_preview = """    } else if (mode === 'flipper' || mode === 'addFlipper') {
      pctx.save();
      pctx.translate(8, cy - 3);
      pctx.rotate(0.32);
      pctx.fillStyle = '#cf241d';
      pctx.beginPath();
      pctx.arc(0, 0, 5.5, Math.PI * 0.5, Math.PI * 1.5);
      pctx.lineTo(22, -3.2);
      pctx.arc(22, 0, 3.2, -Math.PI * 0.5, Math.PI * 0.5);
      pctx.closePath();
      pctx.fill();
      pctx.fillStyle = '#faf0d2';
      pctx.beginPath();
      pctx.arc(0, 0, 3.5, Math.PI * 0.5, Math.PI * 1.5);
      pctx.lineTo(21, -1.8);
      pctx.arc(21, 0, 1.8, -Math.PI * 0.5, Math.PI * 0.5);
      pctx.closePath();
      pctx.fill();
      pctx.fillStyle = '#cfd8e0';
      pctx.beginPath();
      pctx.arc(0, 0, 2.4, 0, Math.PI * 2);
      pctx.fill();
      pctx.restore();
    } else if (mode === 'slingBody'"""
        code = code.replace("    } else if (mode === 'slingBody'", flip_preview, 1)

    # 5. Enable Dup, Resize, and =SIZE for flippers
    code = code.replace(
        "const canDup = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);",
        "const canDup = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'flipper'].includes(selected.kind);",
    )
    code = code.replace(
        "const canResize = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'helpCard', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);",
        "const canResize = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'helpCard', 'flipper', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);",
    )

    if "if (ref.kind === 'flipper') return item.length" not in code:
        code = code.replace(
            "if (ref.kind === 'textItem') return item.size || 13;",
            "if (ref.kind === 'flipper') return item.length || 66;\n    if (ref.kind === 'textItem') return item.size || 13;",
            1,
        )
        code = code.replace(
            "} else if (ref.kind === 'textItem') {\n      item.size = Math.round(Math.max(8, Math.min(28, targetVal)));",
            "} else if (ref.kind === 'flipper') {\n      item.length = Math.round(Math.max(36, Math.min(100, targetVal)));\n    } else if (ref.kind === 'textItem') {\n      item.size = Math.round(Math.max(8, Math.min(28, targetVal)));",
            1,
        )

    if "selected.kind === 'flipper'" not in code:
        dup_flip = """    } else if (selected.kind === 'flipper') {
      copy.x = Math.min(392, copy.x + offset);
      copy.y = Math.max(120, copy.y - offset);
      g.flippers.push(copy);
      selected = { kind: 'flipper', index: g.flippers.length - 1 };
    } else if (selected.kind === 'slingBody'"""
        code = code.replace("    } else if (selected.kind === 'slingBody'", dup_flip, 1)

        resize_flip = """    } else if (selected.kind === 'flipper') {
      item.length = Math.round(Math.max(36, Math.min(100, (item.length || 66) * factor)));
    } else if (selected.kind === 'slingBody'"""
        code = code.replace("    } else if (selected.kind === 'slingBody'", resize_flip, 1)

    # 6. Hit-test Flippers (pivot + entire bat segment)
    if "kind: 'flipper'" not in code:
        flip_hit = """    // 0.2. Mechanical Flippers (click pivot or anywhere along the bat)
    for (let i = (g.flippers || []).length - 1; i >= 0; i--) {
      const fl = g.flippers[i];
      const len = fl.length || 66;
      const ang = fl.restAngle ?? (fl.side === 'right' ? Math.PI - 0.44 : 0.44);
      const tx = fl.x + Math.cos(ang) * len;
      const ty = fl.y + Math.sin(ang) * len;
      if (distToSegment(pt.x, pt.y, fl.x, fl.y, tx, ty) <= 13) {
        return { kind: 'flipper', index: i };
      }
    }

    // 0. Slingshot Triangle Corners"""
        code = code.replace("    // 0. Slingshot Triangle Corners", flip_hit, 1)

    # 7. Place new Flipper in onPointerDown() when activeTool === 'addFlipper'
    if "activeTool === 'addFlipper'" not in code:
        add_flip_block = """    if (activeTool === 'addFlipper') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.flippers) g.flippers = [];
      const isRight = c.x >= 214;
      g.flippers.push({
        side: isRight ? 'right' : 'left',
        x: c.x,
        y: c.y,
        length: 66,
        restAngle: isRight ? Math.PI - 0.44 : 0.44,
        activeAngle: isRight ? Math.PI + 0.52 : -0.52
      });
      const t = resolveTable();
      if (t) {
        if (!t.features) t.features = {};
        t.features.flippers = true;
      }
      selected = { kind: 'flipper', index: g.flippers.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED ${isRight ? 'RIGHT' : 'LEFT'} FLIPPER AT (${c.x}, ${c.y}) — USE ➖/➕ TO RESIZE!`);
      return true;
    }

    if (activeTool === 'addSling') {"""
        code = code.replace("    if (activeTool === 'addSling') {", add_flip_block, 1)

    # 8. Allow deleting flippers in Delete tool
    if "hit.kind === 'flipper'" not in code:
        code = code.replace(
            "else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);",
            "else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);\n      else if (hit.kind === 'flipper') g.flippers.splice(hit.index, 1);",
            1,
        )

    # 9. Smooth drag init & move for flippers (no cursor jump when grabbing bat tip)
    if "} else if (hit.kind === 'flipper') {" not in code:
        code = code.replace(
            "    } else if (hit.kind === 'wallLine') {",
            "    } else if (hit.kind === 'flipper') {\n      const fl = g.flippers[hit.index];\n      if (fl) dragging = { ...hit, startX: pt.x, startY: pt.y, origX: fl.x, origY: fl.y };\n    } else if (hit.kind === 'wallLine') {",
            1,
        )
    if "} else if (dragging.kind === 'flipper') {" not in code:
        code = code.replace(
            "    } else if (dragging.kind === 'post') {",
            "    } else if (dragging.kind === 'flipper') {\n      const fl = (g.flippers || [])[dragging.index];\n      if (fl && Number.isFinite(dragging.origX) && Number.isFinite(dragging.origY)) {\n        fl.x = Math.round(Math.max(36, Math.min(392, dragging.origX + (pt.x - dragging.startX))));\n        fl.y = Math.round(Math.max(120, Math.min(710, dragging.origY + (pt.y - dragging.startY))));\n      }\n    } else if (dragging.kind === 'post') {",
            1,
        )

    # 10. Draw Flipper edit pivot handles & cyan selection outline in drawOverlay()
    code = code.replace(
        "['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt', 'helpCard']",
        "['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom', 'coverPt', 'helpCard', 'flipper']",
    )
    if "Flipper edit pivot handles" not in code:
        flip_draw = """    // Flipper edit pivot handles & selection outline
    for (let i = 0; i < (g.flippers || []).length; i++) {
      const fl = g.flippers[i];
      const len = fl.length || 66;
      const ang = fl.restAngle ?? (fl.side === 'right' ? Math.PI - 0.44 : 0.44);
      const tx = fl.x + Math.cos(ang) * len;
      const ty = fl.y + Math.sin(ang) * len;
      const isFlSel = !alignMode && !sizeMode && selected && selected.kind === 'flipper' && selected.index === i;
      ctx.save();
      if (isFlSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 4;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(fl.x, fl.y);
        ctx.lineTo(tx, ty);
        ctx.stroke();
      }
      ctx.fillStyle = isFlSel ? '#38e8ff' : '#ffcf54';
      ctx.strokeStyle = '#140c06';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.arc(fl.x, fl.y, isFlSel ? 6.2 : 5.0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }

    // Moveable Help Cards edit outline"""
        code = code.replace("    // Moveable Help Cards edit outline", flip_draw, 1)

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.4.1 — Editable Flippers & Automatic Saved Help Card Recovery...")
    patch_index_html()
    patch_physics_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.4.1! Now run:")
    print('  ./Deploy.sh push "v3.4.1: Add Flipper editing & auto-recover missing Help Cards in saved tables"')


if __name__ == "__main__":
    main()