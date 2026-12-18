#!/usr/bin/env python3
"""
v3.9.15 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Per-Item Persistent LOCK / UNLOCK + Global LOCK ALL / UNLOCK ALL:
     - Stores `item.locked = true/false` directly inside table geometry so lock
       states persist cleanly in SQLite and Undo history.
     - Locked items can still be selected & inspected, but cannot be moved,
       nudged, resized, rotated, text-edited, or deleted until unlocked.
     - Draws a clean 🔒 padlock badge on locked items in Edit Mode.
  2. Smaller Text Sizes (5px floor, 1pt steps):
     - Lowers 🔤 +TEXT minimum font size from 8px down to 5px and steps by
       1px cleanly via ➖ / ➕ or Shift+Arrow keys.
  3. Bottom Item Searcher (◀ / ▶ + Clickable Unified Pills):
     - Lists every item on the table as a single unified clickable pill
       (each Standup Bank = 1 pill, each Slingshot = 1 pill, plus Text Decals,
       Flippers, Bumpers, Drop Targets, Walls, Pins, Stars, Help Cards, etc.).
     - Displays attached labels right on each pill (making stray/hidden text
       like "200 WHEN LIT" effortless to find, edit, or clear) and highlights
       the active item with a crisp pulsing target ring on the playfield.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.15.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3915.py
  python3 patch_v3915.py && ./Deploy.sh push "v3.9.15: Persistent item Lock/Unlock, smaller 5px text & bottom Item Searcher pills"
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
# 1. HTML: BUMP v3.9.15, ADD 🔒 LOCK BUTTONS & BOTTOM ITEM SEARCHER PILLS BAR
# =============================================================================
ITEM_SEARCHER_HTML = r'''
        <!-- v3.9.15 Bottom Item Searcher (◀ / ▶ + Unified Clickable Pills) -->
        <div id="edItemSearcherBar" class="flex flex-col gap-1.5 pt-1.5 border-t border-cyan-400/40">
          <div class="flex items-center justify-between gap-1">
            <span class="font-oswald text-[10px] font-bold tracking-wider text-cyan-300">🔎 ITEMS</span>
            <div class="flex items-center gap-1">
              <button type="button" id="edPrevItemBtn" title="Select Previous Item on Table"
                class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-cyan-200 border border-cyan-400/60 hover:brightness-110">◀</button>
              <span id="edItemSearchCounter" class="font-mono-retro text-[10px] px-1.5 py-0.5 rounded bg-black/70 border border-cyan-500/40 text-amber-200">0/0</span>
              <button type="button" id="edNextItemBtn" title="Select Next Item on Table"
                class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-cyan-200 border border-cyan-400/60 hover:brightness-110">▶</button>
            </div>
          </div>
          <div id="edItemPills" class="flex flex-wrap gap-1 max-h-28 overflow-y-auto p-1 rounded bg-black/55 border border-stone-700/70"></div>
        </div>
'''


def patch_index_html() -> None:
    """Bump to v3.9.15 and add per-item Lock, Lock All/Unlock All, and Item Searcher bar."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.15", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.15", html)

    # 1. Add per-item 🔒 LOCK / 🔓 UNLOCK button right after #edStandupCountBtn (or #edRotateBtn)
    if 'id="edLockBtn"' not in html:
        lock_btn = (
            '\n            <button type="button" id="edLockBtn" disabled '
            'title="Lock/Unlock Selected Item (locked items cannot be moved, resized, rotated, or deleted)" '
            'class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 '
            'text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110">'
            '🔓 UNLOCKED</button>'
        )
        anchor = 'id="edStandupCountBtn"'
        if anchor not in html:
            anchor = 'id="edRotateBtn"'
        idx = html.find(anchor)
        if idx != -1:
            end_btn = html.find("</button>", idx)
            if end_btn != -1:
                insert_at = end_btn + len("</button>")
                html = html[:insert_at] + lock_btn + html[insert_at:]
                print("  [OK] Added per-item 🔒 LOCK / 🔓 UNLOCK button to #tableEditorBar in index.html")
        else:
            print("  [WARN] Could not locate #edStandupCountBtn/#edRotateBtn in index.html", file=sys.stderr)
    else:
        print("  [OK] #edLockBtn already present in index.html")

    # 2. Add global 🔒 LOCK ALL and 🔓 UNLOCK ALL buttons next to 🎨 SLING in Row 2
    if 'id="edLockAllBtn"' not in html:
        lock_all_btns = (
            '            <button type="button" id="edLockAllBtn" title="Lock ALL items on this table (persists in SQLite)"\n'
            '              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-300 border border-amber-400/60 hover:brightness-110">\n'
            '              🔒 LOCK ALL\n'
            '            </button>\n'
            '            <button type="button" id="edUnlockAllBtn" title="Unlock ALL items on this table"\n'
            '              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-emerald-300 border border-emerald-400/60 hover:brightness-110">\n'
            '              🔓 UNLOCK ALL\n'
            '            </button>\n'
        )
        if 'id="edSlingStyleBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edSlingStyleBtn"',
                lock_all_btns + '            <button type="button" id="edSlingStyleBtn"',
                1,
            )
            print("  [OK] Added 🔒 LOCK ALL & 🔓 UNLOCK ALL buttons to #tableEditorBar in index.html")
        elif 'id="edApronStyleBtn"' in html:
            html = html.replace(
                '            <button type="button" id="edApronStyleBtn"',
                lock_all_btns + '            <button type="button" id="edApronStyleBtn"',
                1,
            )
            print("  [OK] Added 🔒 LOCK ALL & 🔓 UNLOCK ALL buttons to #tableEditorBar in index.html")
    else:
        print("  [OK] #edLockAllBtn already present in index.html")

    # 3. Add Bottom Item Searcher bar (#edItemSearcherBar) right after #edSizeBar inside #tableEditorBar
    if 'id="edItemSearcherBar"' not in html:
        size_idx = html.find('id="edSizeBar"')
        if size_idx != -1:
            # Find the closing </div> of #edSizeBar using balanced div counting
            div_open = html.rfind("<div", 0, size_idx)
            tag_re = re.compile(r"<div\b|</div>", re.IGNORECASE)
            pos = html.find(">", div_open) + 1
            depth = 1
            while depth > 0:
                m = tag_re.search(html, pos)
                if not m:
                    break
                depth += 1 if m.group(0).lower().startswith("<div") else -1
                pos = m.end()
            if depth == 0:
                html = html[:pos] + "\n" + ITEM_SEARCHER_HTML + html[pos:]
                print("  [OK] Added Bottom Item Searcher bar (#edItemSearcherBar) to #tableEditorBar")
            else:
                print("  [WARN] Could not balance #edSizeBar div in index.html", file=sys.stderr)
        else:
            print("  [WARN] Could not locate #edSizeBar in index.html", file=sys.stderr)
    else:
        print("  [OK] #edItemSearcherBar already present in index.html")

    write_text("index.html", html)


# =============================================================================
# 2. TABLEEDITOR.JS: LOCK SYSTEM, 5PX TEXT FLOOR & UNIFIED ITEM SEARCHER PILLS
# =============================================================================
LOCK_AND_SEARCHER_HELPERS_JS = r'''
  // === v3.9.15 Persistent Item Lock & Unified Item Searcher (Pills + ◀/▶) ===
  function isRefLocked(ref) {
    if (!ref) return false;
    const g = getGeom();
    if (!g) return false;
    if (ref.kind === 'coverPt' || ref.kind === 'bgBottom' || ref.kind === 'coverCurve') {
      return Boolean(g.bottomCover && g.bottomCover.locked);
    }
    const obj = getItemByRef(ref);
    return Boolean(obj && obj.locked);
  }

  function setRefLocked(ref, lockedVal) {
    if (!ref) return false;
    const g = getGeom();
    if (!g) return false;
    if (ref.kind === 'coverPt' || ref.kind === 'bgBottom' || ref.kind === 'coverCurve') {
      const bc = ensureBottomCover();
      if (bc) bc.locked = Boolean(lockedVal);
      return true;
    }
    const obj = getItemByRef(ref);
    if (!obj) return false;
    obj.locked = Boolean(lockedVal);
    return true;
  }

  function setAllItemsLocked(lockedVal) {
    const g = getGeom();
    if (!g) return 0;
    pushUndo();
    let count = 0;
    const arrays = [
      g.standupTargets, g.slingshots, g.textItems, g.flippers,
      g.popBumpers, g.dropTargets, g.rolloverStars, g.rolloverLanes,
      g.outlanes, g.starTargets, g.apronCards, g.wallSegments, g.posts, g.holes
    ];
    for (const arr of arrays) {
      if (!Array.isArray(arr)) continue;
      for (const it of arr) {
        if (it && typeof it === 'object') {
          it.locked = Boolean(lockedVal);
          count++;
        }
      }
    }
    if (g.saucer) { g.saucer.locked = Boolean(lockedVal); count++; }
    if (g.spinner) { g.spinner.locked = Boolean(lockedVal); count++; }
    if (g.returnHole) { g.returnHole.locked = Boolean(lockedVal); count++; }
    if (g.bottomCover) { g.bottomCover.locked = Boolean(lockedVal); count++; }
    syncLiveTable(false);
    backglass.setStatus(
      lockedVal
        ? `🔒 Locked all ${count} items on table — click Save to keep!`
        : `🔓 Unlocked all ${count} items on table!`
    );
    return count;
  }

  // Build unified list of all table objects (Slingshot = 1 item, Standup Bank = 1 item)
  function getUnifiedTableItems() {
    const g = getGeom();
    if (!g) return [];
    const list = [];
    const shortTxt = (s) => {
      const clean = String(s || '').replace(/\/n|\\n/gi, ' ').trim();
      return clean.length > 12 ? clean.slice(0, 11) + '…' : clean;
    };

    (g.standupTargets || []).forEach((su, i) => {
      const lbl = shortTxt(su.label);
      list.push({
        kind: 'standupTarget', index: i, locked: Boolean(su.locked),
        pill: `🧱 SU${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'standup'
      });
    });
    (g.textItems || []).forEach((ti, i) => {
      const lbl = shortTxt(ti.text);
      list.push({
        kind: 'textItem', index: i, locked: Boolean(ti.locked),
        pill: `🔤 T${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'text'
      });
    });
    (g.slingshots || []).forEach((sl, i) => {
      const lbl = shortTxt(sl.label);
      list.push({
        kind: 'slingBody', index: i, locked: Boolean(sl.locked),
        pill: `📐 SL${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'sling'
      });
    });
    (g.flippers || []).forEach((fl, i) => {
      list.push({
        kind: 'flipper', index: i, locked: Boolean(fl.locked),
        pill: `⚡ FL${i + 1}`,
        cat: 'flipper'
      });
    });
    (g.popBumpers || []).forEach((pb, i) => {
      const lbl = shortTxt(pb.label);
      list.push({
        kind: 'popBumper', index: i, locked: Boolean(pb.locked),
        pill: `💥 P${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'pop'
      });
    });
    (g.dropTargets || []).forEach((dt, i) => {
      const lbl = shortTxt(dt.label);
      list.push({
        kind: 'dropTarget', index: i, locked: Boolean(dt.locked),
        pill: `🎯 D${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'drop'
      });
    });
    if (g.saucer) {
      const lbl = shortTxt(g.saucer.label);
      list.push({
        kind: 'saucer', index: 0, locked: Boolean(g.saucer.locked),
        pill: `🕳️ SAUCER${lbl ? ` "${lbl}"` : ''}`,
        cat: 'saucer'
      });
    }
    if (g.spinner) {
      list.push({ kind: 'spinner', index: 0, locked: Boolean(g.spinner.locked), pill: '🌀 SPIN', cat: 'spinner' });
    }
    (g.rolloverStars || []).forEach((rs, i) => {
      list.push({ kind: 'rolloverStar', index: i, locked: Boolean(rs.locked), pill: `⭐ ST${i + 1}`, cat: 'star' });
    });
    (g.rolloverLanes || []).forEach((rl, i) => {
      list.push({ kind: 'rollover', index: i, locked: Boolean(rl.locked), pill: `🅰️ ${rl.label || (i + 1)}`, cat: 'lane' });
    });
    (g.outlanes || []).forEach((ol, i) => {
      list.push({ kind: 'outlane', index: i, locked: Boolean(ol.locked), pill: `⚡ OUT${i + 1}`, cat: 'lane' });
    });
    (g.apronCards || []).forEach((card, i) => {
      list.push({ kind: 'helpCard', index: i, locked: Boolean(card.locked), pill: `📋 HELP${i + 1}`, cat: 'card' });
    });
    (g.wallSegments || []).forEach((w, i) => {
      const lbl = shortTxt(w.label);
      list.push({
        kind: 'wallLine', index: i, locked: Boolean(w.locked),
        pill: `${w.isSpring ? '〰️' : '📏'} W${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'wall'
      });
    });
    (g.posts || []).forEach((p, i) => {
      const lbl = shortTxt(p.label);
      list.push({
        kind: 'post', index: i, locked: Boolean(p.locked),
        pill: `${p.color === 'red' ? '🔴' : '🟡'} PIN${i + 1}${lbl ? ` "${lbl}"` : ''}`,
        cat: 'post'
      });
    });
    return list;
  }

  function normSelectedForSearch(sel) {
    if (!sel) return null;
    if (sel.kind === 'standupCorner') return { kind: 'standupTarget', index: sel.index };
    if (sel.kind === 'slingCorner') return { kind: 'slingBody', index: sel.index };
    if (sel.kind === 'wallEnd' || sel.kind === 'wallCurve') return { kind: 'wallLine', index: sel.index };
    return sel;
  }

  function renderItemSearcherUI() {
    const host = document.getElementById('edItemPills');
    const counterEl = document.getElementById('edItemSearchCounter');
    if (!host) return;
    const list = getUnifiedTableItems();
    const normSel = normSelectedForSearch(selected);
    const curIdx = normSel ? list.findIndex(x => x.kind === normSel.kind && x.index === normSel.index) : -1;

    if (counterEl) {
      counterEl.textContent = curIdx >= 0 ? `${curIdx + 1}/${list.length}` : `0/${list.length}`;
    }

    host.innerHTML = '';
    list.forEach((entry, i) => {
      const isActive = i === curIdx;
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = `${entry.locked ? '🔒 ' : ''}${entry.pill}`;
      btn.className = isActive
        ? 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-cyan-400 text-stone-950 border border-white shadow'
        : (entry.locked
          ? 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-amber-950/80 text-amber-200 border border-amber-500/60 hover:brightness-110'
          : 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600 hover:border-cyan-400');
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        selected = { kind: entry.kind, index: entry.index };
        if (activeTool !== 'move') setTool('move');
        updateInspectorUI();
        backglass.setStatus(`Selected ${entry.pill}${entry.locked ? ' (🔒 LOCKED)' : ''}`);
      });
      host.appendChild(btn);
      if (isActive && typeof btn.scrollIntoView === 'function') {
        btn.scrollIntoView({ block: 'nearest', inline: 'nearest' });
      }
    });
  }

  function stepItemSearch(delta) {
    const list = getUnifiedTableItems();
    if (list.length === 0) return;
    const normSel = normSelectedForSearch(selected);
    let idx = normSel ? list.findIndex(x => x.kind === normSel.kind && x.index === normSel.index) : -1;
    idx = idx < 0 ? (delta > 0 ? 0 : list.length - 1) : (idx + delta + list.length) % list.length;
    const pick = list[idx];
    selected = { kind: pick.kind, index: pick.index };
    if (activeTool !== 'move') setTool('move');
    updateInspectorUI();
    backglass.setStatus(`Item ${idx + 1}/${list.length}: ${pick.pill}${pick.locked ? ' (🔒 LOCKED)' : ''}`);
  }
'''


def patch_table_editor_js() -> None:
    """Install persistent Lock/Unlock, 5px text floor, and bottom Item Searcher in tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Inject Lock & Item Searcher helpers right after ensureStandupPts / syncStandupCenter
    if "function getUnifiedTableItems()" not in code:
        anchor = "  function ensureBottomCover() {"
        if anchor in code:
            code = code.replace(anchor, LOCK_AND_SEARCHER_HELPERS_JS + "\n" + anchor, 1)
            print("  [OK] Added Lock & Unified Item Searcher helpers to tableEditor.js")
        else:
            print("  [ERROR] Could not locate ensureBottomCover() in tableEditor.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] Lock & Unified Item Searcher helpers already present in tableEditor.js")

    # 2. Lower 🔤 +TEXT minimum font size from 8px -> 5px and use clean 1px steps on ➖ / ➕
    code = code.replace(
        "item.size = Math.round(Math.max(8, Math.min(28, (item.size || 13) * factor)));",
        "item.size = Math.round(Math.max(5, Math.min(34, (item.size || 13) + (factor > 1 ? 1 : -1))));",
    )
    code = code.replace(
        "item.size = Math.round(Math.max(8, Math.min(28, targetVal)));",
        "item.size = Math.round(Math.max(5, Math.min(34, targetVal)));",
    )
    code = code.replace(
        "item.size = Math.round(Math.max(8, Math.min(28, (item.size || 13) + delta)));",
        "item.size = Math.round(Math.max(5, Math.min(34, (item.size || 13) + delta)));",
    )
    print("  [OK] Lowered 🔤 +TEXT minimum size to 5px (1pt steps via ➖/➕ and Shift+Arrows)")

    # 3. Update #edLockBtn state & refresh Item Searcher pills inside updateInspectorUI()
    if "edLockBtn" not in code.split("function updateInspectorUI")[1].split("function syncLiveTable")[0]:
        target = "    if (_rotBtn) _rotBtn.disabled = !canRot;"
        addon = (
            target + "\n"
            "    const _lockBtn = document.getElementById('edLockBtn');\n"
            "    const isLockedSel = hasSel && isRefLocked(selected);\n"
            "    if (_lockBtn) {\n"
            "      _lockBtn.disabled = !hasSel;\n"
            "      _lockBtn.textContent = isLockedSel ? '🔒 LOCKED' : '🔓 UNLOCKED';\n"
            "      _lockBtn.className = isLockedSel\n"
            "        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-amber-400 text-stone-950 border border-white hover:brightness-110'\n"
            "        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';\n"
            "    }\n"
            "    if (!dragging) renderItemSearcherUI();"
        )
        if target in code:
            code = code.replace(target, addon, 1)
            print("  [OK] Synced #edLockBtn & Item Searcher pills inside updateInspectorUI()")
        else:
            print("  [WARN] Could not locate _rotBtn line inside updateInspectorUI()", file=sys.stderr)

    # 4. Enforce Lock protection on Delete, Drag, Resize, Rotate, Keyboard Nudge/Resize, Inputs & Align
    # 4a. Delete tool guard
    del_anchor = "    if (activeTool === 'delete') {\n      if (!hit || hit.kind === 'bgBottom' || hit.kind === 'coverPt' || hit.kind === 'coverCurve') return true;"
    del_guard = (
        del_anchor + "\n"
        "      if (isRefLocked(hit)) {\n"
        "        backglass.setStatus('🔒 Item is LOCKED — unlock it first to delete.');\n"
        "        return true;\n"
        "      }"
    )
    if del_anchor in code and "Item is LOCKED — unlock it first to delete." not in code:
        code = code.replace(del_anchor, del_guard, 1)

    # 4b. Drag start guard (still selects the item so you can unlock it, just blocks dragging!)
    drag_anchor = "    window.__tableEditorDraggingItem = getSelectedItem();"
    drag_guard = (
        "    if (isRefLocked(hit)) {\n"
        "      dragging = null;\n"
        "      backglass.setStatus('🔒 Item is LOCKED — click 🔒 LOCKED to unlock before moving or editing.');\n"
        "      return true;\n"
        "    }\n"
        + drag_anchor
    )
    if drag_anchor in code and "click 🔒 LOCKED to unlock before moving" not in code:
        code = code.replace(drag_anchor, drag_guard, 1)

    # 4c. Resize, Rotate, Nudge, ResizeByKey, and Align guards
    for fn_sig, msg in [
        ("  function resizeSelected(factor) {\n    const g = getGeom();\n    const item = getSelectedItem();\n    if (!g || !item || !selected) return;",
         "if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to resize.'); return; }"),
        ("function rotateSelectedStandup(stepDeg = 15) {\n    const item = getSelectedItem();\n    if (!item || !selected) return false;",
         "if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to rotate.'); return false; }"),
        ("  function nudgeSelectedByKey(dx, dy) {\n    const g = getGeom();\n    const item = getSelectedItem();\n    if (!g || !item || !selected) return false;",
         "if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to move.'); return false; }"),
        ("  function resizeSelectedByKey(key) {\n    const g = getGeom();\n    const item = getSelectedItem();\n    if (!g || !item || !selected) return false;",
         "if (isRefLocked(selected)) { backglass.setStatus('🔒 Item is LOCKED — unlock to resize.'); return false; }"),
    ]:
        if fn_sig in code and msg not in code:
            code = code.replace(fn_sig, fn_sig + "\n    " + msg, 1)

    # Guard TEXT, HIT, LIT, and 🎯 1/2/3 edits when locked
    if "if (isRefLocked(selected)) { updateInspectorUI(); return; }" not in code:
        code = code.replace(
            "      const item = getSelectedItem();\n      if (!item || !selected) return;\n      const val = labelTextInput.value.toUpperCase();",
            "      const item = getSelectedItem();\n      if (!item || !selected) return;\n      if (isRefLocked(selected)) { updateInspectorUI(); backglass.setStatus('🔒 Item is LOCKED — unlock to edit text.'); return; }\n      const val = labelTextInput.value.toUpperCase();",
            1,
        )

    # Skip locked items in moveItemByDelta (protects Align & Equal Spacing!)
    if "if (isRefLocked(ref)) return;" not in code:
        code = code.replace(
            "  function moveItemByDelta(ref, dx, dy) {\n    const g = getGeom();\n    const item = getItemByRef(ref);\n    if (!g || !item) return;",
            "  function moveItemByDelta(ref, dx, dy) {\n    const g = getGeom();\n    const item = getItemByRef(ref);\n    if (!g || !item || isRefLocked(ref)) return;",
            1,
        )

    print("  [OK] Added Lock guards across drag, delete, resize, rotate, keyboard nudge, text edit & align")

    # 5. Draw pulsing crosshair target ring for selected item + 🔒 badge on locked items in drawOverlay()
    if "v3.9.15 Pulsing Target Highlight & Lock Badge" not in code:
        highlight_overlay = r"""    // v3.9.15 Pulsing Target Highlight & Lock Badge for Selected Item (great for finding hidden items!)
    const hlItem = getSelectedItem();
    if (!alignMode && !sizeMode && hlItem && selected) {
      const cPos = getItemCenter(selected);
      if (cPos && Number.isFinite(cPos.x) && Number.isFinite(cPos.y)) {
        const pulse = 0.5 + 0.5 * Math.sin(performance.now() * 0.008);
        const hr = Math.max(16, (cPos.r || 14) + 8 + pulse * 4);
        const lockedNow = isRefLocked(selected);
        ctx.save();
        ctx.strokeStyle = lockedNow ? '#facc15' : '#38e8ff';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(cPos.x, cPos.y, hr, 0, Math.PI * 2);
        ctx.stroke();

        // Short crosshair ticks at N/S/E/W so even tiny or hidden items jump right out!
        for (const [tx1, ty1, tx2, ty2] of [
          [cPos.x - hr - 5, cPos.y, cPos.x - hr + 2, cPos.y],
          [cPos.x + hr - 2, cPos.y, cPos.x + hr + 5, cPos.y],
          [cPos.x, cPos.y - hr - 5, cPos.x, cPos.y - hr + 2],
          [cPos.x, cPos.y + hr - 2, cPos.x, cPos.y + hr + 5]
        ]) {
          ctx.beginPath();
          ctx.moveTo(tx1, ty1);
          ctx.lineTo(tx2, ty2);
          ctx.stroke();
        }

        if (lockedNow) {
          ctx.fillStyle = '#facc15';
          ctx.strokeStyle = '#1c1917';
          ctx.lineWidth = 1.4;
          ctx.beginPath();
          ctx.roundRect(cPos.x - 10, cPos.y - hr - 15, 20, 14, 4);
          ctx.fill();
          ctx.stroke();
          ctx.fillStyle = '#1c1917';
          ctx.font = 'bold 9px sans-serif';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'middle';
          ctx.fillText('🔒', cPos.x, cPos.y - hr - 8);
        }
        ctx.restore();
      }
    }

    // High Crown Info Banner"""
        if "    // High Crown Info Banner" in code:
            code = code.replace("    // High Crown Info Banner", highlight_overlay, 1)
            print("  [OK] Added pulsing crosshair highlight & 🔒 padlock badge to drawOverlay()")
        else:
            print("  [WARN] Could not locate High Crown Info Banner in drawOverlay()", file=sys.stderr)

    # 6. Bind 🔒 LOCK, 🔒 LOCK ALL, 🔓 UNLOCK ALL, ◀ PREV, ▶ NEXT buttons
    if "edLockBtn?.addEventListener" not in code and "document.getElementById('edLockBtn')?.addEventListener" not in code:
        btn_bindings = r'''
  // v3.9.15 Bind Lock/Unlock & Item Searcher (◀ / ▶) Buttons
  document.getElementById('edLockBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    if (!selected) return;
    pushUndo();
    const nextLocked = !isRefLocked(selected);
    setRefLocked(selected, nextLocked);
    syncLiveTable(false);
    backglass.setStatus(nextLocked ? '🔒 Locked selected item (click Save to persist).' : '🔓 Unlocked selected item.');
  });
  document.getElementById('edLockAllBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    setAllItemsLocked(true);
  });
  document.getElementById('edUnlockAllBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    setAllItemsLocked(false);
  });
  document.getElementById('edPrevItemBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    stepItemSearch(-1);
  });
  document.getElementById('edNextItemBtn')?.addEventListener('click', (e) => {
    e.preventDefault();
    stepItemSearch(1);
  });
'''
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            btn_bindings + "\n  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            1,
        )
        print("  [OK] Bound Lock/Unlock & Item Searcher (◀ / ▶) buttons in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.15 — Persistent Item Lock, 5px Text Floor & Unified Item Searcher Pills...")
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.9.15! Now run:")
    print('  ./Deploy.sh push "v3.9.15: Persistent item Lock/Unlock, smaller 5px text & bottom Item Searcher pills"')


if __name__ == "__main__":
    main()