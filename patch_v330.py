# ... existing code ...
# =============================================================================
# 1. UPDATED WORKBENCH TOOLBAR WITH BOTTOM ALIGN & SAME-SIZE BARS (v3.3.1)
# =============================================================================
EDITOR_BAR_HTML = r'''
      <!-- Visual Table Editor Workbench Toolbar (v3.3.1) -->
      <div id="tableEditorBar" class="hidden flex-col gap-1.5 rounded-xl bg-stone-950/95 border-2 border-cyan-400/80 p-2 shadow-xl shrink-0">
        <!-- Row 1: Placement & Persistence Tools -->
        <div class="flex flex-wrap items-center justify-between gap-1">
          <div class="flex flex-wrap items-center gap-1">
            <button type="button" data-edtool="move" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-cyan-400 text-stone-950 border border-cyan-200">✋ MOVE</button>
            <button type="button" data-edtool="addRedPin" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-red-300 border border-red-400/60">🔴 +PIN</button>
            <button type="button" data-edtool="addYellowPin" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-300 border border-amber-400/60">🟡 +PIN</button>
            <button type="button" data-edtool="addPop" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-orange-300 border border-orange-400/60">💥 +POP</button>
            <button type="button" data-edtool="addDropTarget" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-yellow-200 border border-yellow-400/60">🎯 +DROP</button>
            <button type="button" data-edtool="addSaucer" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-200 border border-amber-300/60">🕳️ +SAUCER</button>
            <button type="button" data-edtool="addStar" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-yellow-300 border border-yellow-300/60">⭐ +STAR</button>
            <button type="button" data-edtool="addText" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-teal-200 border border-teal-400/60">🔤 +TEXT</button>
            <button type="button" data-edtool="addSling" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-rose-300 border border-rose-400/60">📐 +SLING</button>
            <button type="button" data-edtool="addWall" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-sky-200 border border-sky-400/60">📏 +LINE</button>
            <button type="button" data-edtool="delete" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-rose-300 border border-rose-500/60">🗑️ DEL</button>
            <button type="button" data-edtool="dropBall" title="Hold to touch/test targets & score, release to drop ball!" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-emerald-300 border border-emerald-400/60">🎱 BALL</button>
          </div>
          <div class="flex items-center gap-1">
            <button type="button" id="edSaveBtn" class="px-2.5 py-1 rounded text-[11px] font-oswald font-bold bg-emerald-500 text-stone-950 border border-emerald-200 hover:brightness-110">💾 SAVE</button>
            <button type="button" id="edSaveAsBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-amber-400 text-stone-950 border border-amber-100 hover:brightness-110">SAVE AS</button>
            <button type="button" id="edResetBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-500 hover:brightness-110">↺ RESET</button>
            <button type="button" id="edCloseBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-red-700 text-white border border-red-400 hover:brightness-110">✕</button>
          </div>
        </div>

        <!-- Row 2: Selected Part Inspector + Bottom Align, Same-Size & Theme Controls -->
        <div class="flex flex-wrap items-center justify-between gap-1.5 pt-1.5 border-t border-cyan-500/30">
          <div class="flex flex-wrap items-center gap-1">
            <span id="edSelLabel" class="font-mono-retro text-[10px] px-1.5 py-0.5 rounded bg-black/60 border border-cyan-500/40 text-cyan-200">NONE SELECTED</span>
            <button type="button" id="edDupBtn" disabled title="Duplicate Selected Part" class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-cyan-200 border border-cyan-400/50 disabled:opacity-35 hover:brightness-110">📋 DUP</button>
            <button type="button" id="edShrinkBtn" disabled title="Shrink Selected Part" class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-200 border border-amber-400/50 disabled:opacity-35 hover:brightness-110">➖</button>
            <button type="button" id="edGrowBtn" disabled title="Grow Selected Part" class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-200 border border-amber-400/50 disabled:opacity-35 hover:brightness-110">➕</button>
            <label class="flex items-center gap-1 text-[10px] font-oswald text-stone-300 ml-0.5">
              HIT
              <input id="edHitPts" type="number" step="10" min="0" max="50000" disabled
                class="w-14 px-1 py-0.5 rounded bg-black/75 border border-stone-600 text-amber-300 font-mono-retro text-[11px] disabled:opacity-35" />
            </label>
            <label class="flex items-center gap-1 text-[10px] font-oswald text-stone-300">
              LIT
              <input id="edLitPts" type="number" step="10" min="0" max="50000" disabled
                class="w-14 px-1 py-0.5 rounded bg-black/75 border border-stone-600 text-emerald-300 font-mono-retro text-[11px] disabled:opacity-35" />
            </label>
            <button type="button" id="edToggleLitBtn" disabled title="Toggle Lit State" class="px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110">💡 LIT: OFF</button>
            <label class="flex items-center gap-1 text-[10px] font-oswald text-stone-300 ml-0.5">
              TEXT
              <input id="edLabelText" type="text" maxlength="24" placeholder="e.g. SAUCER 1000" disabled
                class="w-24 px-1.5 py-0.5 rounded bg-black/75 border border-cyan-500/50 text-amber-100 font-oswald tracking-wide text-[11px] disabled:opacity-35" />
            </label>
          </div>
          <div class="flex flex-wrap items-center gap-1">
            <button type="button" id="edAlignBtn" title="Select 2+ items and align Top/Bottom/Left/Right/Center" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-lime-300 border border-lime-400/60 hover:brightness-110">⊞ ALIGN</button>
            <button type="button" id="edSizeBtn" title="Select 2+ lines or parts to make them the exact same size" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-amber-300 border border-amber-400/60 hover:brightness-110">📏 =SIZE</button>
            <button type="button" id="edGenThemeBtn" title="Generate a fresh matching Playfield & Backglass theme (saved to SQLite)"
              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-gradient-to-b from-fuchsia-400 to-purple-600 text-white border border-fuchsia-200 hover:brightness-110">
              🎲 GEN BG
            </button>
            <button type="button" id="edCycleThemeBtn" title="Cycle Playfield + Matching Backglass Presets"
              class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-purple-200 border border-purple-400/60 hover:brightness-110">
              🎨 BG: DEFAULT
            </button>
          </div>
        </div>

        <!-- Bottom Multi-Select Align Bar (opens here when ⊞ ALIGN is clicked) -->
        <div id="edAlignBar" class="hidden flex-wrap items-center justify-between gap-1 pt-1.5 border-t border-lime-400/40">
          <div class="flex flex-wrap items-center gap-1">
            <span class="font-oswald text-[10px] font-bold tracking-wider text-lime-300 mr-0.5">ALIGN:</span>
            <button type="button" data-aligndir="top" class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-lime-400 text-stone-950 border border-lime-200">⬆ TOP</button>
            <button type="button" data-aligndir="bottom" class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">⬇ BOT</button>
            <button type="button" data-aligndir="left" class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">⬅ LEFT</button>
            <button type="button" data-aligndir="right" class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">➡ RIGHT</button>
            <button type="button" data-aligndir="centerX" class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">↔ CTR-X</button>
            <button type="button" data-aligndir="centerY" class="ed-align-dir px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">↕ CTR-Y</button>
          </div>
          <div class="flex items-center gap-1">
            <span id="edAlignCount" class="font-mono-retro text-[10px] px-1.5 py-0.5 rounded bg-black/70 border border-lime-400/50 text-lime-200">0 SEL</span>
            <button type="button" id="edAlignOkBtn" class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-emerald-400 text-stone-950 border border-emerald-100 hover:brightness-110">✓ OK</button>
            <button type="button" id="edAlignCancelBtn" class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-red-700 text-white border border-red-400 hover:brightness-110">✕ CANCEL</button>
          </div>
        </div>

        <!-- Bottom Multi-Select Same-Size Bar (opens here when 📏 =SIZE is clicked) -->
        <div id="edSizeBar" class="hidden flex-wrap items-center justify-between gap-1 pt-1.5 border-t border-amber-400/40">
          <div class="flex flex-wrap items-center gap-1">
            <span class="font-oswald text-[10px] font-bold tracking-wider text-amber-300 mr-0.5">SAME SIZE:</span>
            <button type="button" data-sizerule="first" class="ed-size-rule px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-amber-400 text-stone-950 border border-amber-200">1ST ITEM</button>
            <button type="button" data-sizerule="avg" class="ed-size-rule px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">AVERAGE</button>
            <button type="button" data-sizerule="min" class="ed-size-rule px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">SHORTEST</button>
            <button type="button" data-sizerule="max" class="ed-size-rule px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600">LONGEST</button>
          </div>
          <div class="flex items-center gap-1">
            <span id="edSizeCount" class="font-mono-retro text-[10px] px-1.5 py-0.5 rounded bg-black/70 border border-amber-400/50 text-amber-200">0 SEL</span>
            <button type="button" id="edSizeOkBtn" class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-emerald-400 text-stone-950 border border-emerald-100 hover:brightness-110">✓ OK</button>
            <button type="button" id="edSizeCancelBtn" class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-red-700 text-white border border-red-400 hover:brightness-110">✕ CANCEL</button>
          </div>
        </div>
      </div>
'''


def patch_index_html() -> None:
    """Update www/index.html to v3.3.2 with Bottom Align, Same-Size & Theme Generator."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.2", html)

    # Remove any old top-of-table #edAlignBar from #playfieldWrapper
    html = remove_div_by_id(html, "edAlignBar")

    # Replace #tableEditorBar with v3.3.1 bottom-anchored toolbar
    html = remove_div_by_id(html, "tableEditorBar")
    if '<!-- Dedicated Flipper Bar' in html:
        html = html.replace(
            '<!-- Dedicated Flipper Bar',
            EDITOR_BAR_HTML.strip() + '\n\n      <!-- Dedicated Flipper Bar',
            1,
        )
    elif '<div id="flipperBar"' in html:
        html = html.replace(
            '<div id="flipperBar"',
            EDITOR_BAR_HTML.strip() + '\n\n      <div id="flipperBar"',
            1,
        )
    else:
        print("  [WARN] Could not locate #flipperBar anchor in index.html", file=sys.stderr)

    write_text("index.html", html)


# =============================================================================
# 2. UPDATED TABLE EDITOR (www/js/ui/tableEditor.js)
# =============================================================================
# ... existing code ...
  wallLine: 'Chrome guide rail — directs the ball cleanly along lanes and funnels.',
  wallEnd: 'Chrome guide rail endpoint — drag to change angle or length.',
  slingBody: 'Triangular slingshot kicker — snaps ball diagonally across the lower playfield.',
  slingCorner: 'Slingshot corner — drag to reshape the kicker and its attached back walls.',
  bgBottom: 'Background Bottom Boundary — drag UP or DOWN to control where painted art ends!'
};
# ... existing code ...
  // Multi-select Alignment & Same-Size state
  let alignMode = false;
  let alignDir = 'top';
  let alignSelection = []; // Array of { kind, index }

  let sizeMode = false;
  let sizeRule = 'first'; // 'first' | 'avg' | 'min' | 'max'
  let sizeSelection = []; // Array of { kind, index }

  const barEl = document.getElementById('tableEditorBar');
  const alignBarEl = document.getElementById('edAlignBar');
  const alignBtn = document.getElementById('edAlignBtn');
  const alignCountEl = document.getElementById('edAlignCount');
  const sizeBarEl = document.getElementById('edSizeBar');
  const sizeBtn = document.getElementById('edSizeBtn');
  const sizeCountEl = document.getElementById('edSizeCount');
  const toggleBtn = document.getElementById('btnEditMode');
# ... existing code ...
  function getBgBottomY() {
    const t = resolveTable();
    const g = t ? t.geometry : null;
    if (!g) return 708;
    if (typeof g.bgBottomY === 'number') return g.bgBottomY;
    return t.features?.flippers ? 708 : 674;
  }

  function getItemByRef(ref) {
    const g = getGeom();
    if (!g || !ref) return null;
    if (ref.kind === 'bgBottom') return { y: getBgBottomY(), isBgBottom: true };
    if (ref.kind === 'post') return (g.posts || [])[ref.index] || null;
# ... existing code ...
  function updateToolButtonHighlights() {
    const item = getSelectedItem();
    const matchedTool = (alignMode || sizeMode) ? null : getMatchingToolForSelection(selected, item);
    (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
      const isActiveTool = !alignMode && !sizeMode && btn.dataset.edtool === activeTool;
      const isMatchedPart = !isActiveTool && matchedTool && btn.dataset.edtool === matchedTool;

      btn.classList.toggle('bg-cyan-400', isActiveTool);
      btn.classList.toggle('text-stone-950', isActiveTool);
      btn.classList.toggle('ring-2', isActiveTool || isMatchedPart);
      btn.classList.toggle('ring-cyan-200', isActiveTool);
      btn.classList.toggle('ring-amber-300', isMatchedPart);
      btn.classList.toggle('bg-amber-500/30', isMatchedPart);
      btn.classList.toggle('bg-stone-800', !isActiveTool && !isMatchedPart);
    });

    if (alignBtn) {
      alignBtn.classList.toggle('bg-lime-400', alignMode);
      alignBtn.classList.toggle('text-stone-950', alignMode);
      alignBtn.classList.toggle('ring-2', alignMode);
      alignBtn.classList.toggle('ring-lime-200', alignMode);
      alignBtn.classList.toggle('bg-stone-800', !alignMode);
    }
    if (sizeBtn) {
      sizeBtn.classList.toggle('bg-amber-400', sizeMode);
      sizeBtn.classList.toggle('text-stone-950', sizeMode);
      sizeBtn.classList.toggle('ring-2', sizeMode);
      sizeBtn.classList.toggle('ring-amber-200', sizeMode);
      sizeBtn.classList.toggle('bg-stone-800', !sizeMode);
    }
  }
# ... existing code ...
  function exitAlignMode(msg = null) {
    alignMode = false;
    alignSelection = [];
    updateAlignBarUI();
    if (msg) backglass.setStatus(msg);
  }

  function updateSizeBarUI() {
    if (sizeBarEl) {
      sizeBarEl.classList.toggle('hidden', !sizeMode);
      sizeBarEl.classList.toggle('flex', sizeMode);
    }
    if (sizeCountEl) {
      sizeCountEl.textContent = `${sizeSelection.length} SEL`;
    }
    (sizeBarEl || document).querySelectorAll('.ed-size-rule').forEach(btn => {
      const isSel = btn.dataset.sizerule === sizeRule;
      btn.classList.toggle('bg-amber-400', isSel);
      btn.classList.toggle('text-stone-950', isSel);
      btn.classList.toggle('border-amber-200', isSel);
      btn.classList.toggle('bg-stone-800', !isSel);
      btn.classList.toggle('text-stone-200', !isSel);
      btn.classList.toggle('border-stone-600', !isSel);
    });
    updateToolButtonHighlights();
  }

  function exitSizeMode(msg = null) {
    sizeMode = false;
    sizeSelection = [];
    updateSizeBarUI();
    if (msg) backglass.setStatus(msg);
  }

  function getItemSizeMetric(ref) {
    const item = getItemByRef(ref);
    if (!item) return null;
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      return Math.hypot(item.x2 - item.x1, item.y2 - item.y1);
    }
    if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      const d1 = Math.hypot(item.bx - item.ax, item.by - item.ay);
      const d2 = Math.hypot(item.cx - item.bx, item.cy - item.by);
      const d3 = Math.hypot(item.ax - item.cx, item.ay - item.cy);
      return d1 + d2 + d3;
    }
    if (ref.kind === 'textItem') return item.size || 13;
    return item.r || 12;
  }

  function setItemSizeMetric(ref, targetVal) {
    const g = getGeom();
    const item = getItemByRef(ref);
    if (!g || !item || !targetVal || targetVal <= 0) return;

    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      const curLen = Math.hypot(item.x2 - item.x1, item.y2 - item.y1);
      if (curLen < 0.001) return;
      const mx = (item.x1 + item.x2) / 2;
      const my = (item.y1 + item.y2) / 2;
      const ux = (item.x2 - item.x1) / curLen;
      const uy = (item.y2 - item.y1) / curLen;
      const half = targetVal / 2;
      item.x1 = Math.round(mx - ux * half);
      item.y1 = Math.round(my - uy * half);
      item.x2 = Math.round(mx + ux * half);
      item.y2 = Math.round(my + uy * half);
    } else if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      const curPerim = getItemSizeMetric(ref);
      if (!curPerim || curPerim < 1) return;
      const factor = targetVal / curPerim;
      const mx = (item.ax + item.bx + item.cx) / 3;
      const my = (item.ay + item.by + item.cy) / 3;
      const oldA = [item.ax, item.ay];
      const oldB = [item.bx, item.by];
      const oldC = [item.cx, item.cy];
      item.ax = Math.round(mx + (item.ax - mx) * factor);
      item.ay = Math.round(my + (item.ay - my) * factor);
      item.bx = Math.round(mx + (item.bx - mx) * factor);
      item.by = Math.round(my + (item.by - my) * factor);
      item.cx = Math.round(mx + (item.cx - mx) * factor);
      item.cy = Math.round(my + (item.cy - my) * factor);
      moveAttachedWalls(g, oldA[0], oldA[1], item.ax, item.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], item.bx, item.by);
      moveAttachedWalls(g, oldC[0], oldC[1], item.cx, item.cy);
    } else if (ref.kind === 'textItem') {
      item.size = Math.round(Math.max(8, Math.min(28, targetVal)));
    } else if (typeof item.r === 'number' || ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'saucer', 'rollover', 'outlane'].includes(ref.kind)) {
      item.r = Math.round(Math.max(3.5, Math.min(34, targetVal)) * 10) / 10;
    }
  }

  function applySameSize() {
    if (sizeSelection.length < 2) {
      backglass.setStatus('SAME SIZE: CLICK AT LEAST 2 LINES OR PARTS ON THE PLAYFIELD FIRST!');
      return;
    }
    const entries = sizeSelection
      .map(ref => ({ ref, val: getItemSizeMetric(ref) }))
      .filter(e => e.val !== null && e.val > 0);
    if (entries.length < 2) return;

    let target = entries[0].val;
    if (sizeRule === 'avg') target = entries.reduce((a, b) => a + b.val, 0) / entries.length;
    else if (sizeRule === 'min') target = Math.min(...entries.map(e => e.val));
    else if (sizeRule === 'max') target = Math.max(...entries.map(e => e.val));

    for (const { ref } of entries) {
      setItemSizeMetric(ref, target);
    }

    audio.playWinChime();
    syncLiveTable();
    exitSizeMode(`MATCHED ${entries.length} ITEMS TO SAME SIZE (${Math.round(target)}px)!`);
  }
# ... existing code ...
    const kindNames = {
      post: 'PIN',
      popBumper: 'POP BUMPER',
      dropTarget: 'DROP TARGET',
      rolloverStar: 'STAR TARGET',
      textItem: 'TEXT DECAL',
      rollover: 'ROLLOVER',
      outlane: 'OUTLANE',
      star: 'BINGO STAR',
      saucer: 'SAUCER',
      spinner: 'SPINNER',
      wallLine: 'GUIDE LINE',
      wallEnd: 'GUIDE LINE',
      slingBody: 'SLINGSHOT',
      slingCorner: 'SLINGSHOT',
      bgBottom: 'BG BOTTOM'
    };
# ... existing code ...
  function setTool(tool) {
    if (!tool) return;
    if (alignMode) exitAlignMode();
    if (sizeMode) exitSizeMode();
    activeTool = tool;
# ... existing code ...
    wallStart = null;
    exitAlignMode();
    exitSizeMode();
    if (!active) selected = null;
# ... existing code ...
    // 11. Slingshot Triangle Interior
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (pointInTriangle(pt.x, pt.y, sl.ax, sl.ay, sl.bx, sl.by, sl.cx, sl.cy)) {
        return { kind: 'slingBody', index: i };
      }
    }

    // 12. Background Bottom Boundary Line (drag UP/DOWN to control background paint extent)
    const bgBotY = getBgBottomY();
    if (Math.abs(pt.y - bgBotY) <= 10 && pt.x >= 24 && pt.x <= 404) {
      return { kind: 'bgBottom', index: 0 };
    }

    return null;
  }
# ... existing code ...
    // Multi-Select Alignment Mode: click items to toggle them in alignSelection[]
    if (alignMode) {
      const hit = hitTest(pt);
      if (!hit || hit.kind === 'bgBottom') return true;
      const norm = {
        kind: hit.kind === 'wallEnd' ? 'wallLine' : (hit.kind === 'slingCorner' ? 'slingBody' : hit.kind),
        index: hit.index
      };
      const existingIdx = alignSelection.findIndex(s => s.kind === norm.kind && s.index === norm.index);
      if (existingIdx >= 0) {
        alignSelection.splice(existingIdx, 1);
        audio.playRelayClick(0.9);
      } else {
        alignSelection.push(norm);
        audio.playRelayClick(1.25);
      }
      updateAlignBarUI();
      return true;
    }

    // Multi-Select Same-Size Mode: click lines or parts to match their length/radius
    if (sizeMode) {
      const hit = hitTest(pt);
      if (!hit || hit.kind === 'bgBottom') return true;
      const norm = {
        kind: hit.kind === 'wallEnd' ? 'wallLine' : (hit.kind === 'slingCorner' ? 'slingBody' : hit.kind),
        index: hit.index
      };
      const existingIdx = sizeSelection.findIndex(s => s.kind === norm.kind && s.index === norm.index);
      if (existingIdx >= 0) {
        sizeSelection.splice(existingIdx, 1);
        audio.playRelayClick(0.9);
      } else {
        sizeSelection.push(norm);
        audio.playRelayClick(1.25);
      }
      updateSizeBarUI();
      return true;
    }

    // Hold-to-Test & Release-to-Drop Steel Ball
# ... existing code ...
    if (dragging.kind === 'bgBottom') {
      g.bgBottomY = Math.round(Math.max(400, Math.min(756, pt.y)));
    } else if (dragging.kind === 'slingCorner') {
# ... existing code ...
    // Draggable Background Bottom Boundary Line (purple dashed guide + pill handle)
    const bgBotY = getBgBottomY();
    const isBgSel = selected && selected.kind === 'bgBottom';
    ctx.save();
    ctx.strokeStyle = isBgSel ? '#38e8ff' : '#c084fc';
    ctx.lineWidth = isBgSel ? 2.6 : 1.8;
    ctx.setLineDash([6, 4]);
    ctx.beginPath();
    ctx.moveTo(24, bgBotY);
    ctx.lineTo(404, bgBotY);
    ctx.stroke();
    ctx.setLineDash([]);

    ctx.fillStyle = isBgSel ? '#38e8ff' : '#9333ea';
    ctx.strokeStyle = '#faf5ff';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.roundRect(172, bgBotY - 8, 84, 16, 4);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = isBgSel ? '#0c0a09' : '#ffffff';
    ctx.font = 'bold 8.5px Oswald, sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(`↕ BG BOT (${Math.round(bgBotY)})`, 214, bgBotY + 0.5);
    ctx.restore();

    // Multi-Select Alignment or Same-Size rings (1, 2, 3...)
    if (alignMode || sizeMode) {
      const list = alignMode ? alignSelection : sizeSelection;
      const ringColor = alignMode ? '#a3e635' : '#fbbf24';
      const txtColor = alignMode ? '#142605' : '#291502';
      list.forEach((ref, idx) => {
        const c = getItemCenter(ref);
        if (!c) return;
        if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
          const w = getItemByRef(ref);
          if (w) {
            ctx.strokeStyle = ringColor;
            ctx.lineWidth = 5;
            ctx.beginPath();
            ctx.moveTo(w.x1, w.y1);
            ctx.lineTo(w.x2, w.y2);
            ctx.stroke();
          }
        }
        ctx.strokeStyle = ringColor;
        ctx.lineWidth = 2.8;
        ctx.beginPath();
        ctx.arc(c.x, c.y, c.r + 7, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = ringColor;
        ctx.beginPath();
        ctx.arc(c.x + c.r + 4, c.y - c.r - 2, 7.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = txtColor;
        ctx.font = 'bold 9px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);
      });
    } else {
      // Single-selection ring around selected part
      const selItem = getSelectedItem();
      if (selItem && selected && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)) {
        const sr = selected.kind === 'textItem'
          ? Math.max(20, (selItem.text || 'TEXT').length * (selItem.size || 12) * 0.36)
          : (selItem.r || 14) + 6;
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 2.6;
        ctx.setLineDash([5, 3]);
        ctx.beginPath();
        ctx.arc(selItem.x, selItem.y, sr, 0, Math.PI * 2);
        ctx.stroke();
        ctx.setLineDash([]);
      }
    }
# ... existing code ...
    // High Crown Info Banner (y = -30..0, sits cleanly above the playfield arch without covering table)
    const selItem = getSelectedItem();
    if (!alignMode && !sizeMode && holdingTestBall) {
      ctx.fillStyle = 'rgba(10, 26, 20, 0.94)';
      ctx.strokeStyle = '#42e87a';
      ctx.lineWidth = 1.8;
      ctx.beginPath();
      ctx.roundRect(14, -30, 432, 29, 6);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#8affb0';
      ctx.font = 'bold 10px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText('🎱 HOLDING BALL — TOUCH PARTS TO TEST SCORE & LIGHTS | RELEASE TO DROP', 230, -15.5);
    } else if (!alignMode && !sizeMode && selItem && selected) {
      const titleMap = {
        post: selItem.color === 'red' ? '🔴 RED PIN' : '🟡 YELLOW PIN',
        popBumper: '💥 POP BUMPER',
        dropTarget: `🎯 DROP TARGET #${(selItem.id ?? selected.index) + 1}`,
        rolloverStar: '⭐ ROLLOVER STAR',
        textItem: '🔤 TEXT DECAL',
        saucer: '🕳️ SAUCER HOLE',
        spinner: '🌀 SPINNER',
        rollover: `🅰️ LANE ${selItem.label || ''}`,
        outlane: '⚡ OUTLANE',
        star: `★ BINGO STAR`,
        wallLine: '📏 GUIDE LINE',
        wallEnd: '📏 LINE END',
        slingBody: '📐 SLINGSHOT',
        slingCorner: '📐 SLINGSHOT',
        bgBottom: '↕ BACKGROUND BOTTOM BOUNDARY'
      };
# ... existing code ...
  // Align button & Bottom Align Bar handlers
  if (alignBtn) {
    alignBtn.addEventListener('click', () => {
      audio.playRelayClick(1.2);
      if (sizeMode) exitSizeMode();
      if (alignMode) {
        exitAlignMode('ALIGN MODE CANCELLED.');
      } else {
        alignMode = true;
        alignSelection = [];
        updateAlignBarUI();
        backglass.setStatus('⊞ ALIGN: PICK TOP/BOT/LEFT/RIGHT/CTR, CLICK 2+ ITEMS ON TABLE, THEN CLICK ✓ OK!');
      }
    });
  }
  (alignBarEl || document).querySelectorAll('.ed-align-dir').forEach(btn => {
    btn.addEventListener('click', () => {
      alignDir = btn.dataset.aligndir || 'top';
      audio.playRelayClick(1.15);
      updateAlignBarUI();
    });
  });
  document.getElementById('edAlignOkBtn')?.addEventListener('click', applyAlignment);
  document.getElementById('edAlignCancelBtn')?.addEventListener('click', () => exitAlignMode('ALIGN CANCELLED.'));

  // Same-Size button & Bottom Same-Size Bar handlers
  if (sizeBtn) {
    sizeBtn.addEventListener('click', () => {
      audio.playRelayClick(1.2);
      if (alignMode) exitAlignMode();
      if (sizeMode) {
        exitSizeMode('SAME-SIZE MODE CANCELLED.');
      } else {
        sizeMode = true;
        sizeSelection = [];
        updateSizeBarUI();
        backglass.setStatus('📏 =SIZE: CLICK 2+ LINES OR PARTS ON TABLE, PICK 1ST/AVG/MIN/MAX, THEN CLICK ✓ OK!');
      }
    });
  }
  (sizeBarEl || document).querySelectorAll('.ed-size-rule').forEach(btn => {
    btn.addEventListener('click', () => {
      sizeRule = btn.dataset.sizerule || 'first';
      audio.playRelayClick(1.15);
      updateSizeBarUI();
    });
  });
  document.getElementById('edSizeOkBtn')?.addEventListener('click', applySameSize);
  document.getElementById('edSizeCancelBtn')?.addEventListener('click', () => exitSizeMode('SAME-SIZE CANCELLED.'));

  if (dupBtn) dupBtn.addEventListener('click', duplicateSelected);
# ... existing code ...
    const bodyGrad = sctx.createLinearGradient(0, 200, 0, g.PF_H);
    bodyGrad.addColorStop(0, th.bodyTop || '#160936');
    bodyGrad.addColorStop(0.45, th.bodyMid || '#2e1163');
    bodyGrad.addColorStop(1, th.bodyBot || '#e85d75');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 200, g.PF_W, g.PF_H - 200);
# ... existing code ...
def patch_renderer_js() -> None:
    """Add procedural theme drawing, full-bottom bgBottomY clip, rolloverStars & textItems to renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "function drawCustomThemeArtwork" not in code:
        code = code.replace(
            "function buildStaticCache()",
            CUSTOM_THEME_DRAW_FN.lstrip("\n") + "\n  function buildStaticCache()",
            1,
        )

    # Extend static playfield artwork clip to full width down to g.bgBottomY (covers outlanes & bottom cleanly!)
    new_clip_block = """    sctx.beginPath();
    const bgBot = typeof g.bgBottomY === 'number' ? g.bgBottomY : (table.features?.flippers ? 708 : 674);
    sctx.moveTo(24, bgBot);
    sctx.lineTo(24, 212);
    sctx.arc(234, 212, 212, Math.PI, 0, false);
    sctx.lineTo(404, 212);
    sctx.lineTo(404, bgBot);
    sctx.closePath();
    sctx.clip();"""
    code, clip_replaced = re.subn(
        r"    sctx\.beginPath\(\);\n    if \(table\.features\?\.flippers\) \{[\s\S]*?sctx\.closePath\(\);\n    sctx\.clip\(\);",
        new_clip_block,
        code,
        count=1,
    )
    if clip_replaced == 0 and "const bgBot = typeof g.bgBottomY" not in code:
        print("  [WARN] Could not update playfield clip path in renderer.js", file=sys.stderr)

    # Ensure painted decks extend all the way to PF_H (760) so dragging BG BOTTOM down always shows color
    code = code.replace("sctx.fillRect(0, 200, g.PF_W, 510);", "sctx.fillRect(0, 200, g.PF_W, g.PF_H - 200);")
    code = code.replace("sctx.fillRect(0, 185, g.PF_W, 520);", "sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);")
    code = code.replace("sctx.fillRect(0, 185, g.PF_W, 500);", "sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);")
    code = code.replace("sctx.fillRect(0, 188, g.PF_W, 500);", "sctx.fillRect(0, 188, g.PF_W, g.PF_H - 188);")

    # Compact apron help-card line spacing when h <= 66 so lower help cards look crisp
    code = code.replace(
        "ctx.fillText(line, card.x + card.w / 2, card.y + 28 + idx * 10.2);",
        "const stepY = card.h <= 66 ? 8.8 : 10.2;\n        const startY = card.h <= 66 ? 24 : 28;\n        ctx.fillText(line, card.x + card.w / 2, card.y + startY + idx * stepY);",
    )

    if "table.customTheme" not in code:
        code = code.replace(
            "} else if (customPlayfieldImg",
            "} else if (table.customTheme) {\n      drawCustomThemeArtwork(g, table.customTheme);\n    } else if (customPlayfieldImg",
            1,
        )

    # Remove any older post-ball injection of rolloverStars/textItems so we draw them BEFORE the active ball
    code = re.sub(
        r"\s*(?://[^\n]*Rollover Stars[^\n]*\n)?\s*for \(const rs of \(physics\.rolloverStars \|\| \[\]\)\) \{[\s\S]*?(?=\n\s*(?:// Dynamic Custom Labels|if \(window\.__tableEditorOverlay\)|if \(physics\.ball\.active\)))",
        "",
        code,
        count=1,
    )

    # Inject rolloverStars & textItems BEFORE the active steel ball so the ball always rolls ON TOP
    ball_anchor = "if (physics.ball.active) {"
    if ball_anchor in code:
        code = code.replace(ball_anchor, RENDER_STARS_AND_TEXT.lstrip("\n") + "\n    " + ball_anchor, 1)
    else:
        code = code.replace(
            "if (window.__tableEditorOverlay) {",
            RENDER_STARS_AND_TEXT.lstrip("\n") + "\n    if (window.__tableEditorOverlay) {",
            1,
        )

    if "for (const rs of (gLive.rolloverStars || []))" not in code:
        star_lbl = (
            "    for (const rs of (gLive.rolloverStars || [])) {\n"
            "      if (rs.label) drawElementLabel(rs.label, rs.x, rs.y + (rs.r || 16) + 5, dragItem === rs);\n"
            "    }\n"
        )
        code = code.replace(
            "    for (const p of (gLive.posts || [])) {",
            star_lbl + "    for (const p of (gLive.posts || [])) {",
            1,
        )

    write_text(rel, code)


def patch_apron_cards() -> None:
    """Move bottom help/instruction cards slightly lower (y=692, h=64) so they sit cleanly below drain rails."""
    tables_dir = WWW_DIR / "tables"
    if not tables_dir.is_dir():
        return
    for cfg_path in tables_dir.glob("*/config.js"):
        cfg = cfg_path.read_text(encoding="utf-8")
        updated = cfg.replace("y: 676, w: 122, h: 74", "y: 692, w: 122, h: 64")
        updated = updated.replace("y: 654, w: 132, h: 88", "y: 692, w: 122, h: 64")
        if updated != cfg:
            cfg_path.write_text(updated, encoding="utf-8", newline="\n")
            print(f"  [OK] Lowered help/instruction cards in {cfg_path}")


# =============================================================================
# 5. PATCH MAIN.JS (Score handling for rolloverStar & textHit events)
# =============================================================================
# ... existing code ...
def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.2 — Ball Tool Rename, Ball On Top of Stars, Bottom Align & Same-Size...")
    patch_index_html()
    write_text("js/ui/tableEditor.js", TABLE_EDITOR_JS)
    patch_physics_js()
    patch_renderer_js()
    patch_apron_cards()
    patch_main_js()

    print("\n✅ Updated to v3.3.2! Now run:")
    print('  ./Deploy.sh push "v3.3.2: Rename Ball tool, draw ball on top of stars, Bottom Align & Same-Size"')


if __name__ == "__main__":
    main()