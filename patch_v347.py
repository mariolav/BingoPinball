#!/usr/bin/env python3
"""
v3.4.7 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.4.6:
  1. Per-Table Saved Credits:
     - Automatically remembers each table's credit count in localStorage and
       persists it inside SQLite (geometry._savedCredits) on 💾 SAVE / SAVE AS.
     - Restores that table's credits onto the mechanical wheels when switching
       tables or reloading the page.
  2. Rearrangeable Bingo Holes (1-25 & BALL RETURN / OUTHOLE):
     - Drag any of the 25 Bingo holes or Return/Outhole in 🛠️ EDIT mode,
       nudge 1px with Arrow keys, or line up with ⊞ ALIGN / ⬌ EVEN-H / ⬍ EVEN-V.
     - Cannot be created or deleted (always preserves the exact 25 Bingo holes).
  3. #16 Always Fixed at Center of the 5x5 Cross:
     - Places #16 dead center at (2, 2) on ALL Bingo tables (Magic Lines,
       Magic Squares, and Flipper Bingo).
     - Sliding the 3rd column in Magic Lines cycles the other 4 numbers in that
       column smoothly around the fixed #16.
  4. Bumps version badge and cache-busting query params to v3.4.7.

Usage:
  python3 patch_v347.py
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
    """Bump version badge and asset cache-busters to v3.4.7."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.4.7", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.4.7", html)
    write_text("index.html", html)


def patch_bingo_rules_js() -> None:
    """Always lock #16 at the center of the 5x5 cross (row 2, col 2) for ALL Bingo tables."""
    rel = "js/engine/bingoRules.js"
    code = read_text(rel)

    new_gen = r"""export function generateBingoCard(state, table = null) {
  // Always keep #16 fixed dead-center at (row 2, col 2) on every Bingo table
  const fixedCenter = table?.features?.fixedCenterNum || 16;
  const nums = Array.from({ length: 25 }, (_, i) => i + 1).filter(n => n !== fixedCenter);
  for (let i = nums.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [nums[i], nums[j]] = [nums[j], nums[i]];
  }

  state.cardCols = [[], [], [], [], []];
  let idx = 0;
  for (let c = 0; c < 5; c++) {
    for (let r = 0; r < 5; r++) {
      if (c === 2 && r === 2) {
        state.cardCols[c].push(fixedCenter);
      } else {
        state.cardCols[c].push(nums[idx++]);
      }
    }
  }
  state.colOffsets = [0, 0, 0];
  state.squareRotations = [0, 0, 0, 0];
}"""

    new_get_cell = r"""export function getCellNumber(state, r, c, table = null) {
  // #16 is ALWAYS fixed at the center of the cross regardless of Magic Squares or Magic Lines
  if (r === 2 && c === 2) {
    return table?.features?.fixedCenterNum || 16;
  }

  if (table?.features?.magicSquares) {
    const info = getMagicSquareInfo(r, c);
    if (!info) {
      return state.cardCols[c][r];
    }
    const rot = state.squareRotations[info.sq] || 0;
    const origPos = ((info.pos - rot) % 4 + 4) % 4;
    const [origR, origC] = MAGIC_SQUARE_CELLS[info.sq][origPos];
    return state.cardCols[origC][origR];
  }

  // Magic Lines: column 2 (3rd line) slides its 4 non-center numbers around fixed center #16
  if (c === 2) {
    const ringRows = [0, 1, 3, 4];
    const pos = ringRows.indexOf(r);
    const off = state.colOffsets[2] || 0;
    const srcPos = ((pos - off) % 4 + 4) % 4;
    return state.cardCols[2][ringRows[srcPos]];
  }

  // Columns 0 & 1 slide all 5 rows; columns 3 & 4 are fixed
  const off = c < 2 ? (state.colOffsets[c] || 0) : 0;
  const idx = ((r - off) % 5 + 5) % 5;
  return state.cardCols[c][idx];
}"""

    gen_re = re.compile(r"export function generateBingoCard\(state[^\)]*\) \{[\s\S]*?\n\}")
    cell_re = re.compile(r"export function getCellNumber\(state[^\)]*\) \{[\s\S]*?\n\}")

    if gen_re.search(code):
        code = gen_re.sub(new_gen, code, count=1)
        print("  [OK] Locked #16 to center (2,2) in generateBingoCard() in bingoRules.js")
    else:
        print("  [ERROR] Could not locate generateBingoCard() in bingoRules.js", file=sys.stderr)
        sys.exit(1)

    if cell_re.search(code):
        code = cell_re.sub(new_get_cell, code, count=1)
        print("  [OK] Updated getCellNumber() so #16 stays fixed at (2,2) even when sliding 3rd column")
    else:
        print("  [ERROR] Could not locate getCellNumber() in bingoRules.js", file=sys.stderr)
        sys.exit(1)

    write_text(rel, code)


def patch_backglass_js() -> None:
    """Persist credits per table, highlight center #16 on all Bingo tables, and wrap col 2 mod 4."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Add saveTableCredits() helper & call it whenever credits animate/change
    if "function saveTableCredits" not in code:
        save_cred_fn = r"""  function saveTableCredits(val) {
    const t = getTable();
    if (!t || !t.id) return;
    const clean = Math.max(0, Math.min(999, Math.floor(val)));
    if (t.geometry) t.geometry._savedCredits = clean;
    try {
      localStorage.setItem(`bingoPinballCredits_${t.id}`, String(clean));
    } catch (_) {}
  }

  function setCreditsImmediate(val) {
    const clean = Math.max(0, Math.min(999, Math.floor(val)));
    if (creditAnimTimer) {
      clearInterval(creditAnimTimer);
      creditAnimTimer = null;
    }
    state.credits = clean;
    state.displayedCredits = clean;
    renderCreditWheels(clean);
  }

"""
        code = code.replace(
            "  function animateCreditsTo(target, withSound = false) {",
            save_cred_fn + "  function animateCreditsTo(target, withSound = false) {\n    saveTableCredits(target);",
            1,
        )
        code = code.replace(
            "animateCreditsTo,",
            "animateCreditsTo,\n    setCreditsImmediate,\n    saveTableCredits,",
            1,
        )
        print("  [OK] Added per-table credit persistence to backglass.js")

    # 2. Always give center cell (2, 2) the golden .center-16 border highlight on ALL Bingo tables
    if "if (r === 2 && c === 2) cell.classList.add('center-16');" in code:
        code = code.replace(
            "if (r === 2 && c === 2) cell.classList.add('center-16');",
            "// center-16 applied to all Bingo tables below",
        )
    if "if (r === 2 && c === 2) cell.classList.add('center-16');" not in code:
        code = code.replace(
            "if (!state.tilted && state.litNumbers.has(num)) cell.classList.add('lit');",
            "if (r === 2 && c === 2) cell.classList.add('center-16');\n        if (!state.tilted && state.litNumbers.has(num)) cell.classList.add('lit');",
            1,
        )

    # 3. Wrap 3rd column (colIndex === 2) mod 4 since 4 numbers slide around fixed #16
    old_slide = """  function slideMagicColumn(colIndex, dir) {
    const table = getTable();
    if (!areKnobsUnlocked(state, table)) return;
    state.colOffsets[colIndex] = (state.colOffsets[colIndex] + dir + 5) % 5;"""
    new_slide = """  function slideMagicColumn(colIndex, dir) {
    const table = getTable();
    if (!areKnobsUnlocked(state, table)) return;
    const mod = colIndex === 2 ? 4 : 5;
    state.colOffsets[colIndex] = (state.colOffsets[colIndex] + dir + mod) % mod;"""
    if old_slide in code:
        code = code.replace(old_slide, new_slide, 1)
        print("  [OK] Updated slideMagicColumn() to cycle 3rd column (4 slots) around fixed #16")

    old_dir_labels = """    const dirLabels = ['UP', '↓1', '↓2', '↑2', '↑1'];
    for (let c = 0; c < 3; c++) {
      const el = document.getElementById(`colDir${c}`);
      if (el) el.textContent = dirLabels[state.colOffsets[c]];
    }"""
    new_dir_labels = """    const dirLabels5 = ['UP', '↓1', '↓2', '↑2', '↑1'];
    const dirLabels4 = ['UP', '↓1', '↓2', '↑1'];
    for (let c = 0; c < 3; c++) {
      const el = document.getElementById(`colDir${c}`);
      if (el) el.textContent = (c === 2 ? dirLabels4 : dirLabels5)[state.colOffsets[c]] || 'UP';
    }"""
    if old_dir_labels in code:
        code = code.replace(old_dir_labels, new_dir_labels, 1)

    write_text(rel, code)


def patch_main_js() -> None:
    """Restore each table's saved credits when loading/switching tables."""
    rel = "js/main.js"
    code = read_text(rel)

    if "function resolveTableCredits" not in code:
        helper = r"""function resolveTableCredits(tbl) {
  if (!tbl || !tbl.id) return 15;
  try {
    const stored = localStorage.getItem(`bingoPinballCredits_${tbl.id}`);
    if (stored !== null && stored !== '') {
      const parsed = parseInt(stored, 10);
      if (Number.isFinite(parsed) && parsed >= 0) return Math.min(999, parsed);
    }
  } catch (_) {}
  if (tbl.geometry && typeof tbl.geometry._savedCredits === 'number' && Number.isFinite(tbl.geometry._savedCredits)) {
    return Math.max(0, Math.min(999, Math.floor(tbl.geometry._savedCredits)));
  }
  return 15;
}

"""
        code = code.replace("function loadActiveTable(tableId) {", helper + "function loadActiveTable(tableId) {", 1)
        code = code.replace(
            "  activeTable = getTableById(tableId);\n  backglass.applyTableTheme(activeTable);",
            "  activeTable = getTableById(tableId);\n  const savedCr = resolveTableCredits(activeTable);\n  if (backglass.setCreditsImmediate) backglass.setCreditsImmediate(savedCr);\n  backglass.applyTableTheme(activeTable);",
            1,
        )
        print("  [OK] Wired per-table credit restore into loadActiveTable() in main.js")
    else:
        print("  [OK] main.js already restores per-table credits")

    write_text(rel, code)


def patch_physics_js() -> None:
    """Support individually movable g.holes (25 Bingo holes) & g.returnHole in loadTable() and reloadGeometry()."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "function syncHolesFromGeom" not in code:
        holes_helper = r"""  // Build live holes array from custom per-hole coordinates (g.holes) or legacy g.holeRows
  function syncHolesFromGeom(g, preserveOccupied = false) {
    const prevOccupied = new Set();
    if (preserveOccupied) {
      for (const h of holes) {
        if (h.occupied && !h.isReturn && !h.isOuthole) prevOccupied.add(h.num);
      }
    }
    holes.length = 0;

    if (Array.isArray(g.holes) && g.holes.length > 0) {
      for (const ch of g.holes) {
        holes.push({
          x: ch.x,
          y: ch.y,
          r: ch.r || g.HOLE_R,
          num: ch.num,
          badgeColor: ch.badgeColor || 'red',
          occupied: prevOccupied.has(ch.num),
          isReturn: false,
          isOuthole: false
        });
      }
    } else if (Array.isArray(g.holeRows)) {
      for (const row of g.holeRows) {
        row.xs.forEach((x, idx) => {
          const num = row.nums[idx];
          holes.push({
            x,
            y: row.y,
            r: g.HOLE_R,
            num,
            badgeColor: row.colors[idx],
            occupied: prevOccupied.has(num),
            isReturn: false,
            isOuthole: false
          });
        });
      }
    }

    if (g.returnHole) {
      holes.push({
        x: g.returnHole.x,
        y: g.returnHole.y,
        r: g.returnHole.r,
        num: 0,
        badgeColor: 'return',
        occupied: false,
        isReturn: !g.returnHole.isOuthole,
        isOuthole: Boolean(g.returnHole.isOuthole)
      });
    }

    if (preserveOccupied) {
      settledBalls.length = 0;
      for (const h of holes) {
        if (h.occupied) settledBalls.push({ x: h.x, y: h.y, num: h.num });
      }
    }
  }

"""
        code = code.replace(
            "  function loadTable(nextTable) {",
            holes_helper + "  function loadTable(nextTable) {",
            1,
        )

        # Replace holeRows + returnHole push inside loadTable() with syncHolesFromGeom(g, false)
        old_load_holes_re = re.compile(
            r"    for \(const row of g\.holeRows\) \{[\s\S]*?isOuthole: Boolean\(g\.returnHole\.isOuthole\)\n    \}\);"
        )
        if old_load_holes_re.search(code):
            code = old_load_holes_re.sub("    syncHolesFromGeom(g, false);", code, count=1)
            print("  [OK] Updated loadTable() in physics.js to use syncHolesFromGeom()")
        else:
            print("  [WARN] Could not replace holeRows loop in loadTable() of physics.js", file=sys.stderr)

        # Also sync holes live inside reloadGeometry() so moving any Bingo hole updates physics immediately
        code = code.replace(
            "    posts.length = 0;\n    wallSegments.length = 0;",
            "    syncHolesFromGeom(g, true);\n    posts.length = 0;\n    wallSegments.length = 0;",
            1,
        )
        print("  [OK] Added live Bingo hole sync to reloadGeometry() in physics.js")
    else:
        print("  [OK] physics.js already has syncHolesFromGeom()")

    write_text(rel, code)


def patch_table_editor_js() -> None:
    """Allow selecting, dragging, 1px nudging, and aligning the 25 Bingo holes & Return/Outhole + saving credits."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add descriptions, kindNames & titleMap entries for bingoHole and returnHole
    if "bingoHole:" not in code:
        code = code.replace(
            "bgBottom: 'Bottom Apron Cover",
            "bingoHole: 'Bingo Number Hole (1-25) — drag to rearrange, Arrow keys 1px, or ⊞ ALIGN! (Cannot delete; always 25 holes)',\n  returnHole: 'Ball Return / Outhole Pocket — drag to reposition anywhere on the lower playfield!',\n  bgBottom: 'Bottom Apron Cover",
            1,
        )
        code = code.replace(
            "bgBottom: 'BOTTOM COVER'",
            "bingoHole: 'BINGO HOLE',\n      returnHole: 'RETURN / OUTHOLE',\n      bgBottom: 'BOTTOM COVER'",
            1,
        )
        code = code.replace(
            "bgBottom: '🛡️ BOTTOM APRON COVER'",
            "bingoHole: `🕳️ BINGO HOLE #${selItem.num || ''}`,\n        returnHole: selItem.isOuthole ? '🕳️ OUTHOLE DRAIN' : '🕳️ BALL RETURN HOLE',\n        bgBottom: '🛡️ BOTTOM APRON COVER'",
            1,
        )

    # 2. Add ensureEditableHoles(g) helper right after clampPlayfield()
    if "function ensureEditableHoles" not in code:
        hole_helper = r"""
  function ensureEditableHoles(g) {
    if (!g) return [];
    if (Array.isArray(g.holes) && g.holes.length > 0) return g.holes;
    if (!Array.isArray(g.holeRows) || g.holeRows.length === 0) return [];
    const list = [];
    for (const row of g.holeRows) {
      row.xs.forEach((x, idx) => {
        list.push({
          x,
          y: row.y,
          r: g.HOLE_R || 12.8,
          num: row.nums[idx],
          badgeColor: row.colors[idx] || 'red'
        });
      });
    }
    g.holes = list;
    return g.holes;
  }

  function getHolesList(g) {
    if (!g) return [];
    if (Array.isArray(g.holes) && g.holes.length > 0) return g.holes;
    if (!Array.isArray(g.holeRows) || g.holeRows.length === 0) return [];
    return ensureEditableHoles(g);
  }
"""
        code = code.replace(
            "  function getBgBottomY() {",
            hole_helper + "\n  function getBgBottomY() {",
            1,
        )
        print("  [OK] Added ensureEditableHoles() helper to tableEditor.js")

    # 3. Resolve bingoHole & returnHole in getItemByRef()
    if "ref.kind === 'bingoHole'" not in code:
        code = code.replace(
            "if (ref.kind === 'post') return (g.posts || [])[ref.index] || null;",
            "if (ref.kind === 'bingoHole') return getHolesList(g)[ref.index] || null;\n    if (ref.kind === 'returnHole') return g.returnHole || null;\n    if (ref.kind === 'post') return (g.posts || [])[ref.index] || null;",
            1,
        )

    # 4. Draw miniature Bingo Hole in the 36x36 visual preview box
    if "mode === 'bingoHole'" not in code:
        hole_preview = """    } else if (mode === 'bingoHole' || mode === 'returnHole') {
      pctx.fillStyle = '#f3d47d';
      pctx.beginPath();
      pctx.arc(cx, cy, 13, 0, Math.PI * 2);
      pctx.fill();
      pctx.fillStyle = '#0c0806';
      pctx.beginPath();
      pctx.arc(cx, cy, 9.5, 0, Math.PI * 2);
      pctx.fill();
      pctx.fillStyle = '#ffe588';
      pctx.font = 'bold 10px Oswald, sans-serif';
      pctx.textAlign = 'center';
      pctx.textBaseline = 'middle';
      pctx.fillText(mode === 'bingoHole' ? String((item && item.num) || '16') : 'RET', cx, cy + 0.5);
    } else if (mode === 'saucer'"""
        code = code.replace("    } else if (mode === 'saucer'", hole_preview, 1)

    # 5. Hit-test the 25 Bingo holes & Return/Outhole pocket right before Wall Segment Mid-Bodies
    if "kind: 'bingoHole'" not in code:
        hole_hit_block = """    // 8.5. Rearrangeable Bingo Holes (1-25) & Return / Outhole Pocket (movable, never deletable)
    const bHoles = getHolesList(g);
    for (let i = bHoles.length - 1; i >= 0; i--) {
      const bh = bHoles[i];
      if (Math.hypot(pt.x - bh.x, pt.y - bh.y) <= (bh.r || 12.8) + 5) {
        return { kind: 'bingoHole', index: i };
      }
    }
    if (g.returnHole && Math.hypot(pt.x - g.returnHole.x, pt.y - g.returnHole.y) <= (g.returnHole.r || 14.5) + 5) {
      return { kind: 'returnHole', index: 0 };
    }

    // 9. Wall Segment Mid-Bodies"""
        code = code.replace("    // 9. Wall Segment Mid-Bodies", hole_hit_block, 1)
        print("  [OK] Added Bingo Hole & Return/Outhole hit-testing to tableEditor.js")

    # 6. Clear message if user tries to delete a Bingo hole
    if "hit.kind === 'bingoHole'" not in code:
        code = code.replace(
            "else {\n        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');",
            "else if (hit.kind === 'bingoHole' || hit.kind === 'returnHole') {\n        backglass.setStatus('BINGO HOLES (1-25) & RETURN CAN BE MOVED OR ALIGNED, NOT DELETED!');\n        return true;\n      } else {\n        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');",
            1,
        )

    # 7. Handle dragging bingoHole & returnHole in onPointerMove()
    if "dragging.kind === 'bingoHole'" not in code:
        hole_drag_block = """    } else if (dragging.kind === 'bingoHole') {
      const bHoles = ensureEditableHoles(g);
      if (bHoles[dragging.index]) {
        bHoles[dragging.index].x = c.x;
        bHoles[dragging.index].y = c.y;
      }
    } else if (dragging.kind === 'returnHole' && g.returnHole) {
      g.returnHole.x = c.x;
      g.returnHole.y = Math.round(Math.max(520, Math.min(726, pt.y)));
    } else if (dragging.kind === 'post') {"""
        code = code.replace("    } else if (dragging.kind === 'post') {", hole_drag_block, 1)
        print("  [OK] Added Bingo Hole & Return/Outhole drag handlers to tableEditor.js")

    # 8. Save current table's credits inside geometry._savedCredits when persisting to SQLite
    if "geomPayload._savedCredits" not in code:
        code = code.replace(
            "geomPayload._customTheme = t.customTheme || null;",
            "geomPayload._customTheme = t.customTheme || null;\n    geomPayload._savedCredits = typeof state?.credits === 'number' ? state.credits : 15;",
            1,
        )
        print("  [OK] Added _savedCredits to SQLite saveToServer() payload")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.4.7 — Save Credits Per Table, Moveable Bingo Holes & Fixed Center #16...")
    patch_index_html()
    patch_bingo_rules_js()
    patch_backglass_js()
    patch_main_js()
    patch_physics_js()
    patch_table_editor_js()

    print("\n✅ Updated to v3.4.7! Now run:")
    print('  ./Deploy.sh push "v3.4.7: Save credits per table, rearrangeable Bingo holes & fixed center #16"')


if __name__ == "__main__":
    main()