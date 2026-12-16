#!/usr/bin/env python3
"""
v3.3.2 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.3.0:
  1. Adds a crisp 36x36 zoomed visual preview canvas (#edPreviewCanvas) + bold
     name in Row 2 of the Table Editor so you can clearly see the selected part
     or active placement tool without squinting at tiny button icons.
  2. Renames the ball tool button from "DROP" to "BALL" to avoid confusion with
     "+DROP" (Drop Targets).
  3. Draws the active steel ball ON TOP of rollover stars and text decals.
  4. Moves Align to the bottom toolbar (next to GEN BG) and adds a matching
     "=SIZE" multi-select tool to make multiple lines/parts the exact same size.
  5. Extends painted background artwork full-width down to a draggable purple
     "BG BOT" boundary line (persisted in SQLite) and lowers the help cards.

Usage:
  python3 patch_v332.py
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


def remove_div_by_id(html: str, div_id: str) -> str:
    """Remove all <div id="...">...</div> blocks using balanced tag counting."""
    open_re = re.compile(
        rf'(?:<!--[^>]*-->\s*)?<div\b[^>]*\bid="{re.escape(div_id)}"[^>]*>',
        re.IGNORECASE,
    )
    tag_re = re.compile(r"<div\b|</div>", re.IGNORECASE)
    while True:
        m = open_re.search(html)
        if not m:
            break
        start = m.start()
        pos = m.end()
        depth = 1
        while depth > 0:
            tm = tag_re.search(html, pos)
            if not tm:
                break
            depth += 1 if tm.group(0).lower().startswith("<div") else -1
            pos = tm.end()
        html = html[:start] + html[pos:]
    return html


# =============================================================================
# 1. UPDATED WORKBENCH TOOLBAR HTML (v3.3.2)
# =============================================================================
EDITOR_BAR_HTML = r'''
      <!-- Visual Table Editor Workbench Toolbar (v3.3.2) -->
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

        <!-- Row 2: Zoomed Selected Item / Tool Preview + Inspector + Bottom Align / Same-Size / BG -->
        <div class="flex flex-wrap items-center justify-between gap-1.5 pt-1.5 border-t border-cyan-500/30">
          <div class="flex flex-wrap items-center gap-1.5">
            <!-- Large Visual Preview Box so you can clearly see the active item or tool -->
            <div class="flex items-center gap-1.5 px-1.5 py-0.5 rounded-lg bg-black/80 border border-cyan-400/70 shadow-inner">
              <canvas id="edPreviewCanvas" width="36" height="36" class="w-9 h-9 rounded bg-stone-900 border border-stone-700 shrink-0"></canvas>
              <div class="flex flex-col leading-tight pr-1">
                <span id="edPreviewKind" class="font-oswald text-[9px] tracking-widest text-amber-300 uppercase">ACTIVE TOOL</span>
                <span id="edSelLabel" class="font-oswald text-xs font-bold tracking-wider text-cyan-200">MOVE / SELECT</span>
              </div>
            </div>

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
    """Update www/index.html to v3.3.2 with Preview Box, BALL button, Bottom Align & Same-Size."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.2", html)

    # Remove any old top-of-table #edAlignBar from #playfieldWrapper
    html = remove_div_by_id(html, "edAlignBar")

    # Replace #tableEditorBar with v3.3.2 toolbar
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
# 2. PATCH TABLE_EDITOR.JS (Preview Canvas, Same-Size Tool & Draggable BG BOT)
# =============================================================================
PREVIEW_DRAW_FN = r'''
  function drawPartPreview() {
    if (!previewCanvas) return;
    const pctx = previewCanvas.getContext('2d');
    if (!pctx) return;
    const W = previewCanvas.width;
    const H = previewCanvas.height;
    const cx = W / 2;
    const cy = H / 2;

    pctx.clearRect(0, 0, W, H);
    pctx.fillStyle = '#181412';
    pctx.fillRect(0, 0, W, H);

    const item = getSelectedItem();
    const hasSel = Boolean(item && selected && activeTool === 'move' && !alignMode && !sizeMode);

    // Determine what visual icon to draw: selected item on playfield, or active tool
    let mode = activeTool;
    let label = 'MOVE / SELECT';
    let sub = 'ACTIVE TOOL';

    if (alignMode) {
      mode = 'align';
      label = `ALIGN (${alignDir.toUpperCase()})`;
      sub = 'MULTI-SELECT';
    } else if (sizeMode) {
      mode = 'sameSize';
      label = `=SIZE (${sizeRule.toUpperCase()})`;
      sub = 'MULTI-SELECT';
    } else if (hasSel) {
      sub = 'SELECTED ITEM';
      const k = selected.kind;
      if (k === 'post') { mode = item.color === 'red' ? 'addRedPin' : 'addYellowPin'; label = item.color === 'red' ? 'RED PIN' : 'YELLOW PIN'; }
      else if (k === 'popBumper') { mode = 'addPop'; label = 'POP BUMPER'; }
      else if (k === 'dropTarget') { mode = 'addDropTarget'; label = `DROP TARGET #${(item.id ?? selected.index) + 1}`; }
      else if (k === 'saucer') { mode = 'addSaucer'; label = 'SAUCER HOLE'; }
      else if (k === 'rolloverStar' || k === 'star') { mode = 'addStar'; label = 'ROLLOVER STAR'; }
      else if (k === 'textItem') { mode = 'addText'; label = 'TEXT DECAL'; }
      else if (k === 'slingBody' || k === 'slingCorner') { mode = 'addSling'; label = 'SLINGSHOT'; }
      else if (k === 'wallLine' || k === 'wallEnd') { mode = 'addWall'; label = 'GUIDE LINE'; }
      else if (k === 'bgBottom') { mode = 'bgBottom'; label = `BG BOTTOM (${Math.round(getBgBottomY())})`; }
      else if (k === 'spinner') { mode = 'spinner'; label = 'SPINNER'; }
      else if (k === 'rollover') { mode = 'rollover'; label = `LANE ${item.label || ''}`; }
      else if (k === 'outlane') { mode = 'outlane'; label = 'OUTLANE'; }
    } else {
      const toolNames = {
        move: 'MOVE / SELECT',
        addRedPin: 'ADD RED PIN',
        addYellowPin: 'ADD YELLOW PIN',
        addPop: 'ADD POP BUMPER',
        addDropTarget: 'ADD DROP TARGET',
        addSaucer: 'ADD SAUCER HOLE',
        addStar: 'ADD STAR TARGET',
        addText: 'ADD TEXT DECAL',
        addSling: 'ADD SLINGSHOT',
        addWall: 'ADD GUIDE LINE',
        delete: 'DELETE PART',
        dropBall: 'HOLD / DROP BALL'
      };
      label = toolNames[activeTool] || 'EDITOR';
    }

    if (previewKindEl) previewKindEl.textContent = sub;
    if (selLabelEl) selLabelEl.textContent = label;

    pctx.save();
    if (mode === 'addRedPin' || mode === 'addYellowPin') {
      pctx.fillStyle = '#f8f0d8';
      pctx.beginPath(); pctx.arc(cx, cy, 12, 0, Math.PI * 2); pctx.fill();
      pctx.strokeStyle = '#5c3114'; pctx.lineWidth = 1.5; pctx.stroke();
      pctx.fillStyle = mode === 'addRedPin' ? '#e02822' : '#f5c22e';
      pctx.beginPath(); pctx.arc(cx, cy, 7.8, 0, Math.PI * 2); pctx.fill();
      pctx.fillStyle = 'rgba(255,255,255,0.75)';
      pctx.beginPath(); pctx.arc(cx - 2.8, cy - 2.8, 2.4, 0, Math.PI * 2); pctx.fill();
    } else if (mode === 'addPop') {
      pctx.fillStyle = '#fff5d8';
      pctx.beginPath(); pctx.arc(cx, cy, 14.5, 0, Math.PI * 2); pctx.fill();
      pctx.fillStyle = '#e62e24';
      pctx.beginPath(); pctx.arc(cx, cy, 11.5, 0, Math.PI * 2); pctx.fill();
      pctx.fillStyle = '#fff5c2';
      pctx.beginPath();
      for (let i = 0; i < 16; i++) {
        const ang = (i * Math.PI) / 8;
        const rr = i % 2 === 0 ? 9 : 4.8;
        const px = cx + Math.cos(ang) * rr;
        const py = cy + Math.sin(ang) * rr;
        if (i === 0) pctx.moveTo(px, py); else pctx.lineTo(px, py);
      }
      pctx.closePath(); pctx.fill();
      pctx.fillStyle = '#4a0c06'; pctx.font = 'bold 7.5px Oswald, sans-serif';
      pctx.textAlign = 'center'; pctx.textBaseline = 'middle';
      pctx.fillText('100', cx, cy + 0.5);
    } else if (mode === 'addDropTarget') {
      pctx.fillStyle = '#ffe36e'; pctx.strokeStyle = '#8f1414'; pctx.lineWidth = 2;
      pctx.beginPath(); pctx.roundRect(cx - 8, cy - 12, 16, 24, 3); pctx.fill(); pctx.stroke();
      pctx.fillStyle = '#8f1414'; pctx.font = 'bold 12px Oswald, sans-serif';
      pctx.textAlign = 'center'; pctx.textBaseline = 'middle';
      pctx.fillText('1', cx, cy + 0.5);
    } else if (mode === 'addSaucer') {
      pctx.fillStyle = '#f3d47d';
      pctx.beginPath(); pctx.arc(cx, cy, 13.5, 0, Math.PI * 2); pctx.fill();
      pctx.fillStyle = '#090706';
      pctx.beginPath(); pctx.arc(cx, cy, 10, 0, Math.PI * 2); pctx.fill();
      pctx.strokeStyle = '#ffcf54'; pctx.lineWidth = 1.4; pctx.stroke();
    } else if (mode === 'addStar') {
      pctx.fillStyle = '#ffe875'; pctx.strokeStyle = '#9e1924'; pctx.lineWidth = 1.6;
      pctx.beginPath();
      let rot = -Math.PI / 2;
      for (let i = 0; i < 10; i++) {
        const rr = i % 2 === 0 ? 13 : 5.8;
        const px = cx + Math.cos(rot) * rr;
        const py = cy + Math.sin(rot) * rr;
        if (i === 0) pctx.moveTo(px, py); else pctx.lineTo(px, py);
        rot += Math.PI / 5;
      }
      pctx.closePath(); pctx.fill(); pctx.stroke();
    } else if (mode === 'addText') {
      pctx.fillStyle = '#5eead4'; pctx.font = 'bold 13px Oswald, sans-serif';
      pctx.textAlign = 'center'; pctx.textBaseline = 'middle';
      pctx.fillText('ABC', cx, cy + 1);
    } else if (mode === 'addSling') {
      pctx.fillStyle = '#c9221c'; pctx.strokeStyle = '#faf0d2'; pctx.lineWidth = 2.4;
      pctx.beginPath(); pctx.moveTo(10, 6); pctx.lineTo(28, 29); pctx.lineTo(10, 26); pctx.closePath();
      pctx.fill(); pctx.stroke();
    } else if (mode === 'addWall') {
      pctx.strokeStyle = '#eef2f6'; pctx.lineWidth = 3.5; pctx.lineCap = 'round';
      pctx.beginPath(); pctx.moveTo(7, 27); pctx.lineTo(29, 9); pctx.stroke();
      pctx.fillStyle = '#ffcf54';
      pctx.beginPath(); pctx.arc(7, 27, 3.2, 0, Math.PI * 2); pctx.arc(29, 9, 3.2, 0, Math.PI * 2); pctx.fill();
    } else if (mode === 'dropBall') {
      const grad = pctx.createRadialGradient(cx - 4, cy - 4, 1.5, cx, cy, 12);
      grad.addColorStop(0, '#ffffff'); grad.addColorStop(0.4, '#dce3ea'); grad.addColorStop(1, '#333d47');
      pctx.fillStyle = grad;
      pctx.beginPath(); pctx.arc(cx, cy, 11.5, 0, Math.PI * 2); pctx.fill();
    } else if (mode === 'bgBottom') {
      pctx.strokeStyle = '#c084fc'; pctx.lineWidth = 2.2; pctx.setLineDash([4, 2]);
      pctx.beginPath(); pctx.moveTo(4, cy); pctx.lineTo(32, cy); pctx.stroke();
      pctx.setLineDash([]);
      pctx.fillStyle = '#e9d5ff'; pctx.font = 'bold 9px Oswald, sans-serif';
      pctx.textAlign = 'center'; pctx.fillText('↕ BG', cx, cy - 5);
    } else if (mode === 'align') {
      pctx.strokeStyle = '#a3e635'; pctx.lineWidth = 2;
      pctx.beginPath(); pctx.moveTo(5, 8); pctx.lineTo(31, 8); pctx.stroke();
      pctx.fillStyle = '#a3e635';
      pctx.fillRect(7, 11, 7, 16); pctx.fillRect(16, 11, 7, 10); pctx.fillRect(25, 11, 6, 13);
    } else if (mode === 'sameSize') {
      pctx.strokeStyle = '#fbbf24'; pctx.lineWidth = 3; pctx.lineCap = 'round';
      pctx.beginPath();
      pctx.moveTo(7, 10); pctx.lineTo(29, 10);
      pctx.moveTo(7, 18); pctx.lineTo(29, 18);
      pctx.moveTo(7, 26); pctx.lineTo(29, 26);
      pctx.stroke();
    } else if (mode === 'delete') {
      pctx.strokeStyle = '#fb7185'; pctx.lineWidth = 3; pctx.lineCap = 'round';
      pctx.beginPath(); pctx.moveTo(10, 10); pctx.lineTo(26, 26); pctx.moveTo(26, 10); pctx.lineTo(10, 26); pctx.stroke();
    } else {
      // Move / Select crosshair
      pctx.strokeStyle = '#38e8ff'; pctx.lineWidth = 2;
      pctx.beginPath(); pctx.moveTo(cx, 7); pctx.lineTo(cx, 29); pctx.moveTo(7, cy); pctx.lineTo(29, cy); pctx.stroke();
      pctx.fillStyle = '#38e8ff';
      pctx.beginPath(); pctx.arc(cx, cy, 3, 0, Math.PI * 2); pctx.fill();
    }
    pctx.restore();
  }
'''

SAME_SIZE_FNS = r'''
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
    drawPartPreview();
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
'''


def patch_table_editor_js() -> None:
    """Upgrade v3.3.0 tableEditor.js with Preview Canvas, =SIZE tool, and draggable BG BOT."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Add bgBottom description
    if "bgBottom:" not in code:
        code = code.replace(
            "slingCorner: 'Slingshot corner — drag to reshape the kicker and its attached back walls.'",
            "slingCorner: 'Slingshot corner — drag to reshape the kicker and its attached back walls.',\n  bgBottom: 'Background Bottom Boundary — drag UP or DOWN to control where painted art ends!'",
            1,
        )

    # 2. Add sizeMode state & DOM references (including previewCanvas)
    if "let sizeMode = false;" not in code:
        code = code.replace(
            "let alignSelection = [];",
            "let alignSelection = [];\n  let sizeMode = false;\n  let sizeRule = 'first';\n  let sizeSelection = [];",
            1,
        )
    if "const previewCanvas =" not in code:
        code = code.replace(
            "const selLabelEl = document.getElementById('edSelLabel');",
            "const selLabelEl = document.getElementById('edSelLabel');\n  const previewCanvas = document.getElementById('edPreviewCanvas');\n  const previewKindEl = document.getElementById('edPreviewKind');\n  const sizeBarEl = document.getElementById('edSizeBar');\n  const sizeBtn = document.getElementById('edSizeBtn');\n  const sizeCountEl = document.getElementById('edSizeCount');",
            1,
        )

    # 3. Add getBgBottomY() and handle bgBottom in getItemByRef()
    if "function getBgBottomY()" not in code:
        bg_fn = """  function getBgBottomY() {
    const t = resolveTable();
    const g = t ? t.geometry : null;
    if (!g) return 708;
    if (typeof g.bgBottomY === 'number') return g.bgBottomY;
    return t.features?.flippers ? 708 : 674;
  }

  function getItemByRef(ref) {"""
        code = code.replace("  function getItemByRef(ref) {", bg_fn, 1)
        code = code.replace(
            "if (ref.kind === 'post') return (g.posts || [])[ref.index] || null;",
            "if (ref.kind === 'bgBottom') return { y: getBgBottomY(), isBgBottom: true };\n    if (ref.kind === 'post') return (g.posts || [])[ref.index] || null;",
            1,
        )

    # 4. Inject drawPartPreview() right before updateToolButtonHighlights()
    if "function drawPartPreview()" not in code:
        code = code.replace(
            "  function updateToolButtonHighlights() {",
            PREVIEW_DRAW_FN.lstrip("\n") + "\n  function updateToolButtonHighlights() {",
            1,
        )

    # 5. Highlight sizeBtn & refresh preview canvas in updateToolButtonHighlights()
    code = code.replace(
        "const matchedTool = alignMode ? null : getMatchingToolForSelection(selected, item);",
        "const matchedTool = (alignMode || sizeMode) ? null : getMatchingToolForSelection(selected, item);",
    )
    code = code.replace(
        "const isActiveTool = !alignMode && btn.dataset.edtool === activeTool;",
        "const isActiveTool = !alignMode && !sizeMode && btn.dataset.edtool === activeTool;",
    )
    if "if (sizeBtn) {" not in code:
        size_btn_hl = """    if (sizeBtn) {
      sizeBtn.classList.toggle('bg-amber-400', sizeMode);
      sizeBtn.classList.toggle('text-stone-950', sizeMode);
      sizeBtn.classList.toggle('ring-2', sizeMode);
      sizeBtn.classList.toggle('ring-amber-200', sizeMode);
      sizeBtn.classList.toggle('bg-stone-800', !sizeMode);
    }
    drawPartPreview();"""
        code = code.replace(
            "      alignBtn.classList.toggle('bg-stone-800', !alignMode);\n    }",
            "      alignBtn.classList.toggle('bg-stone-800', !alignMode);\n    }\n" + size_btn_hl,
            1,
        )

    # 6. Inject Same-Size helper functions right after exitAlignMode()
    if "function applySameSize()" not in code:
        code = code.replace(
            "  function exitAlignMode(msg = null) {\n    alignMode = false;\n    alignSelection = [];\n    updateAlignBarUI();\n    if (msg) backglass.setStatus(msg);\n  }",
            "  function exitAlignMode(msg = null) {\n    alignMode = false;\n    alignSelection = [];\n    updateAlignBarUI();\n    if (msg) backglass.setStatus(msg);\n  }\n\n" + SAME_SIZE_FNS.lstrip("\n"),
            1,
        )

    # 7. Call drawPartPreview() at end of updateInspectorUI() and exitSizeMode() in setTool/toggle
    if "if (sizeMode) exitSizeMode();" not in code:
        code = code.replace(
            "if (alignMode) exitAlignMode();",
            "if (alignMode) exitAlignMode();\n    if (sizeMode) exitSizeMode();",
        )
        code = code.replace(
            "exitAlignMode();",
            "exitAlignMode();\n    exitSizeMode();",
            1,
        )
    if "drawPartPreview();" not in code.split("function updateInspectorUI()")[1][:1500]:
        code = code.replace(
            "    if (labelTextInput) {",
            "    drawPartPreview();\n    if (labelTextInput) {",
            1,
        )

    # 8. Hit-test draggable Background Bottom Boundary Line
    if "kind: 'bgBottom'" not in code:
        bg_hit = """    // Background Bottom Boundary Line (drag UP/DOWN to control background paint extent)
    const bgBotY = getBgBottomY();
    if (Math.abs(pt.y - bgBotY) <= 10 && pt.x >= 24 && pt.x <= 404) {
      return { kind: 'bgBottom', index: 0 };
    }

    return null;"""
        code = code.replace(
            "    return null;\n  }\n\n  function duplicateSelected()",
            bg_hit + "\n  }\n\n  function duplicateSelected()",
            1,
        )

    # 9. Handle sizeMode clicks in onPointerDown() & ignore bgBottom in alignMode
    if "if (sizeMode) {" not in code:
        code = code.replace(
            "if (!hit) return true;\n      const norm = {",
            "if (!hit || hit.kind === 'bgBottom') return true;\n      const norm = {",
            1,
        )
        size_click_block = """
    // Multi-Select Same-Size Mode: click 2+ lines or parts to match their length/size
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
"""
        code = code.replace(
            "    // Hold-to-Test & Release-to-Drop Steel Ball",
            size_click_block + "\n    // Hold-to-Test & Release-to-Drop Steel Ball",
            1,
        )

    # 10. Dragging bgBottom updates g.bgBottomY live
    if "dragging.kind === 'bgBottom'" not in code:
        code = code.replace(
            "if (dragging.kind === 'slingCorner') {",
            "if (dragging.kind === 'bgBottom') {\n      g.bgBottomY = Math.round(Math.max(400, Math.min(756, pt.y)));\n    } else if (dragging.kind === 'slingCorner') {",
            1,
        )

    # 11. Draw purple BG BOT boundary line + Same-Size amber rings in drawOverlay()
    if "↕ BG BOT" not in code:
        bg_and_size_overlay = """    // Draggable Background Bottom Boundary Line (purple dashed guide + pill handle)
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

    // Multi-Select Same-Size Amber Rings (1, 2, 3...)
    if (sizeMode) {
      sizeSelection.forEach((ref, idx) => {
        const c = getItemCenter(ref);
        if (!c) return;
        if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
          const w = getItemByRef(ref);
          if (w) {
            ctx.strokeStyle = '#fbbf24';
            ctx.lineWidth = 5;
            ctx.beginPath();
            ctx.moveTo(w.x1, w.y1);
            ctx.lineTo(w.x2, w.y2);
            ctx.stroke();
          }
        }
        ctx.strokeStyle = '#fbbf24';
        ctx.lineWidth = 2.8;
        ctx.beginPath();
        ctx.arc(c.x, c.y, c.r + 7, 0, Math.PI * 2);
        ctx.stroke();
        ctx.fillStyle = '#fbbf24';
        ctx.beginPath();
        ctx.arc(c.x + c.r + 4, c.y - c.r - 2, 7.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#291502';
        ctx.font = 'bold 9px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);
      });
    }

"""
        code = code.replace("    // Multi-Select Alignment rings", bg_and_size_overlay + "    // Multi-Select Alignment rings", 1)

    code = code.replace(
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind)",
        "!['wallLine', 'wallEnd', 'slingBody', 'slingCorner', 'bgBottom'].includes(selected.kind)",
    )
    code = code.replace("if (!alignMode && holdingTestBall)", "if (!alignMode && !sizeMode && holdingTestBall)")
    code = code.replace("else if (!alignMode && selItem && selected)", "else if (!alignMode && !sizeMode && selItem && selected)")

    # 12. Bind Same-Size button & bar handlers
    if "edSizeOkBtn" not in code:
        size_bind = """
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
"""
        code = code.replace(
            "document.getElementById('edAlignCancelBtn')?.addEventListener('click', () => exitAlignMode('ALIGN CANCELLED.'));",
            "document.getElementById('edAlignCancelBtn')?.addEventListener('click', () => exitAlignMode('ALIGN CANCELLED.'));\n" + size_bind,
            1,
        )
        code = code.replace(
            "alignBtn.addEventListener('click', () => {\n      audio.playRelayClick(1.2);",
            "alignBtn.addEventListener('click', () => {\n      audio.playRelayClick(1.2);\n      if (sizeMode) exitSizeMode();",
            1,
        )

    write_text(rel, code)


# =============================================================================
# 3. PATCH RENDERER.JS (Full-Width BG Bottom Clip + Ball On Top of Stars/Text)
# =============================================================================
def patch_renderer_js() -> None:
    """Extend background clip to g.bgBottomY and draw active ball ON TOP of stars & text."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    # 1. Full-width playfield background clip down to g.bgBottomY (no outlane woodgrain cut!)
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

    # 2. Ensure painted decks extend all the way to PF_H (760)
    code = code.replace("sctx.fillRect(0, 200, g.PF_W, 510);", "sctx.fillRect(0, 200, g.PF_W, g.PF_H - 200);")
    code = code.replace("sctx.fillRect(0, 185, g.PF_W, 520);", "sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);")
    code = code.replace("sctx.fillRect(0, 185, g.PF_W, 500);", "sctx.fillRect(0, 185, g.PF_W, g.PF_H - 185);")
    code = code.replace("sctx.fillRect(0, 188, g.PF_W, 500);", "sctx.fillRect(0, 188, g.PF_W, g.PF_H - 188);")

    # 3. Compact apron help-card line spacing when h <= 66
    code = code.replace(
        "ctx.fillText(line, card.x + card.w / 2, card.y + 28 + idx * 10.2);",
        "const stepY = card.h <= 66 ? 8.8 : 10.2;\n        const startY = card.h <= 66 ? 24 : 28;\n        ctx.fillText(line, card.x + card.w / 2, card.y + startY + idx * stepY);",
    )

    # 4. Move rolloverStars & textItems block BEFORE "if (physics.ball.active) {" so ball rolls ON TOP
    stars_block_re = re.compile(
        r"(\n\s*//[^\n]*Rollover Stars[^\n]*\n\s*for \(const rs of \(physics\.rolloverStars \|\| \[\]\)\) \{[\s\S]*?ctx\.restore\(\);\n\s*\}\n)"
    )
    m = stars_block_re.search(code)
    ball_idx = code.find("if (physics.ball.active) {")
    if m and ball_idx != -1 and m.start() > ball_idx:
        stars_code = m.group(1)
        code = code[:m.start()] + code[m.end():]
        code = code.replace(
            "if (physics.ball.active) {",
            stars_code.lstrip("\n") + "\n    if (physics.ball.active) {",
            1,
        )
        print("  [OK] Moved Rollover Stars & Text Decals BEFORE active ball so ball rolls ON TOP")

    write_text(rel, code)


def patch_apron_cards() -> None:
    """Lower bottom help/instruction cards slightly (y=692, h=64) below the drain rails."""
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


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.2 — Visual Item Preview, Ball On Top, Bottom Align, Same-Size & BG Bottom...")
    patch_index_html()
    patch_table_editor_js()
    patch_renderer_js()
    patch_apron_cards()

    print("\n✅ Updated to v3.3.2! Now run:")
    print('  ./Deploy.sh push "v3.3.2: Visual Item Preview, Ball on top of stars, Bottom Align & Same-Size"')


if __name__ == "__main__":
    main()