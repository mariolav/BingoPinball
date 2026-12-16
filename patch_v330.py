#!/usr/bin/env python3
"""
v3.3.0 Standalone Patcher for BingoPinball (Modular www/ version).

Upgrades the Visual Table Editor & Pinball Workbench on top of v3.2.0:
  1. Enforces a maximum of 8 Drop Targets (matching Backglass lamps 1-8) and
     auto-renumbers targets cleanly on add/delete.
  2. Adds a Multi-Select Align Tool (⊞ ALIGN) with a top-of-table popup bar
     (TOP, BOT, LEFT, RIGHT, CTR-X, CTR-Y + OK / CANCEL).
  3. Moves the selected-item Info Banner up into the top crown rail (y = -30)
     so it never covers the working playfield.
  4. Adds Procedural Background + Matching Backglass Themes (🎨 THEME presets &
     🎲 GEN BG random generator), persisted in SQLite with each table.
  5. Adds Playfield Text Items (🔤 +TEXT) — display-only by default (0 pts),
     with optional rollover HIT/LIT score values and resizable font size.
  6. Adds Bingo-style Rollover Star Items (⭐ +STAR) with separate unlit (HIT)
     and lit (LIT) point values and glowing rollover physics.

Usage:
  python3 patch_v330.py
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
# 1. UPDATED WORKBENCH TOOLBAR & TOP-OF-TABLE ALIGN BAR HTML (v3.3.0)
# =============================================================================
ALIGN_POPUP_HTML = r'''
        <!-- Top-of-Table Multi-Select Align Popup Bar (v3.3.0) -->
        <div id="edAlignBar" class="hidden absolute top-1.5 left-1.5 right-1.5 z-30 flex-wrap items-center justify-between gap-1 rounded-lg bg-stone-950/95 border-2 border-lime-400 px-2 py-1.5 shadow-2xl">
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
'''

EDITOR_BAR_HTML = r'''
      <!-- Visual Table Editor Workbench Toolbar (v3.3.0) -->
      <div id="tableEditorBar" class="hidden flex-col gap-1.5 rounded-xl bg-stone-950/95 border-2 border-cyan-400/80 p-2 shadow-xl shrink-0">
        <!-- Row 1: Placement, Align & Persistence Tools -->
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
            <button type="button" id="edAlignBtn" title="Select 2+ items and align Top/Bottom/Left/Right/Center" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-lime-300 border border-lime-400/60 hover:brightness-110">⊞ ALIGN</button>
            <button type="button" data-edtool="delete" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-rose-300 border border-rose-500/60">🗑️ DEL</button>
            <button type="button" data-edtool="dropBall" title="Hold to touch/test targets & score, release to drop ball!" class="ed-tool-btn px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-emerald-300 border border-emerald-400/60">🎱 DROP</button>
          </div>
          <div class="flex items-center gap-1">
            <button type="button" id="edSaveBtn" class="px-2.5 py-1 rounded text-[11px] font-oswald font-bold bg-emerald-500 text-stone-950 border border-emerald-200 hover:brightness-110">💾 SAVE</button>
            <button type="button" id="edSaveAsBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-amber-400 text-stone-950 border border-amber-100 hover:brightness-110">SAVE AS</button>
            <button type="button" id="edResetBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-500 hover:brightness-110">↺ RESET</button>
            <button type="button" id="edCloseBtn" class="px-2 py-1 rounded text-[11px] font-oswald font-bold bg-red-700 text-white border border-red-400 hover:brightness-110">✕</button>
          </div>
        </div>

        <!-- Row 2: Selected Part Inspector (Dup, Resize, Hit/Lit Values, Text, Theme & Matching Glass) -->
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
                class="w-28 px-1.5 py-0.5 rounded bg-black/75 border border-cyan-500/50 text-amber-100 font-oswald tracking-wide text-[11px] disabled:opacity-35" />
            </label>
          </div>
          <div class="flex items-center gap-1">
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
      </div>
'''


def patch_index_html() -> None:
    """Update www/index.html to v3.3.0 with Align popup, Star/Text tools & Theme Generator."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.3.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.3.0", html)

    # 1. Inject top-of-table Align Popup inside #playfieldWrapper
    html = remove_div_by_id(html, "edAlignBar")
    if '<canvas id="playfieldCanvas"></canvas>' in html:
        html = html.replace(
            '<canvas id="playfieldCanvas"></canvas>',
            ALIGN_POPUP_HTML.strip() + '\n        <canvas id="playfieldCanvas"></canvas>',
            1,
        )

    # 2. Replace #tableEditorBar with v3.3.0 toolbar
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
TABLE_EDITOR_JS = r'''
const MAX_DROP_TARGETS = 8;

function distToSegment(px, py, x1, y1, x2, y2) {
  const vx = x2 - x1;
  const vy = y2 - y1;
  const lenSq = vx * vx + vy * vy;
  if (lenSq < 0.0001) return Math.hypot(px - x1, py - y1);
  let t = ((px - x1) * vx + (py - y1) * vy) / lenSq;
  t = Math.max(0, Math.min(1, t));
  return Math.hypot(px - (x1 + t * vx), py - (y1 + t * vy));
}

function pointInTriangle(px, py, ax, ay, bx, by, cx, cy) {
  const d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by);
  const d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy);
  const d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay);
  const hasNeg = (d1 < 0) || (d2 < 0) || (d3 < 0);
  const hasPos = (d1 > 0) || (d2 > 0) || (d3 > 0);
  return !(hasNeg && hasPos);
}

const ITEM_DESCRIPTIONS = {
  post: 'Deflection rubber post/pin. Bounces the ball and can award custom points.',
  popBumper: 'Active solenoid bumper — kicks ball hard in all directions & scores on hit.',
  dropTarget: 'Numbered drop target (max 8 to fit Backglass). Clear bank for 5,000 + Extra Ball!',
  saucer: 'Kickout saucer hole — catches ball, awards points + bonus, then kicks back out.',
  rolloverStar: 'Rollover Star (like Bingo 25/10) — scores HIT pts when off, LIT pts when glowing!',
  textItem: 'Playfield Text Decal — display-only at 0 pts, or set HIT/LIT > 0 to score on rollover!',
  spinner: 'Whirring orbit spinner — spins fast when ripped and scores on every half-turn.',
  rollover: 'Top A-B-C lane rollover — light all 3 to boost your End-of-Ball Bonus Multiplier!',
  outlane: 'Side outlane rollover — Left outlane has a 1x-per-ball Kickback Ejector save!',
  star: 'Bingo Star Spot — rolling over when lit spots #25 or #10 free on the Bingo Card.',
  wallLine: 'Chrome guide rail — directs the ball cleanly along lanes and funnels.',
  wallEnd: 'Chrome guide rail endpoint — drag to change angle or length.',
  slingBody: 'Triangular slingshot kicker — snaps ball diagonally across the lower playfield.',
  slingCorner: 'Slingshot corner — drag to reshape the kicker and its attached back walls.'
};

const PRESET_THEMES = [
  { id: 'default', name: 'DEFAULT', hideBgArt: false, customTheme: null },
  { id: 'clean', name: 'CLEAN DARK', hideBgArt: true, customTheme: null },
  {
    id: 'cosmic-neon',
    name: 'COSMIC NEON',
    hideBgArt: false,
    customTheme: {
      name: 'COSMIC NEON',
      pattern: 'sunburst',
      skyTop: '#0b0624', skyMid: '#24105e', skyBot: '#7c1fa2',
      bodyTop: '#160936', bodyMid: '#2e1163', bodyBot: '#e85d75',
      accent: '#5ce1e6', ribbon: '#ff2e93',
      glassBg: 'linear-gradient(180deg, #120836 0%, #2a1266 44%, #1a0b42 100%)',
      marqueeBg: 'linear-gradient(180deg, #b81d78 0%, #6e0f4c 55%, #3d062a 100%)'
    }
  },
  {
    id: 'emerald-casino',
    name: 'EMERALD GOLD',
    hideBgArt: false,
    customTheme: {
      name: 'EMERALD GOLD',
      pattern: 'diamonds',
      skyTop: '#05261d', skyMid: '#0c523e', skyBot: '#c7922c',
      bodyTop: '#09382a', bodyMid: '#125c45', bodyBot: '#e0b048',
      accent: '#ffe285', ribbon: '#9e1924',
      glassBg: 'linear-gradient(180deg, #062b20 0%, #0f5741 44%, #072e22 100%)',
      marqueeBg: 'linear-gradient(180deg, #b87a14 0%, #7d4f0a 55%, #4a2d04 100%)'
    }
  },
  {
    id: 'sunset-mirage',
    name: 'SUNSET MIRAGE',
    hideBgArt: false,
    customTheme: {
      name: 'SUNSET MIRAGE',
      pattern: 'rings',
      skyTop: '#240b2e', skyMid: '#8a2346', skyBot: '#f07c3e',
      bodyTop: '#3d102a', bodyMid: '#942834', bodyBot: '#f5be58',
      accent: '#ffd978', ribbon: '#2b124c',
      glassBg: 'linear-gradient(180deg, #330c29 0%, #7a1d3d 44%, #3d1220 100%)',
      marqueeBg: 'linear-gradient(180deg, #d64924 0%, #942612 55%, #571207 100%)'
    }
  },
  {
    id: 'arctic-chrome',
    name: 'ARCTIC CHROME',
    hideBgArt: false,
    customTheme: {
      name: 'ARCTIC CHROME',
      pattern: 'chevrons',
      skyTop: '#071c33', skyMid: '#134678', skyBot: '#56b4d3',
      bodyTop: '#0a2542', bodyMid: '#185082', bodyBot: '#b6d8eb',
      accent: '#a6f0ff', ribbon: '#0f2c59',
      glassBg: 'linear-gradient(180deg, #071e38 0%, #144d7d 44%, #092442 100%)',
      marqueeBg: 'linear-gradient(180deg, #1b6ca8 0%, #0f446e 55%, #07233b 100%)'
    }
  }
];

function hslToHex(h, s, l) {
  h = ((h % 360) + 360) % 360;
  s /= 100;
  l /= 100;
  const k = n => (n + h / 30) % 12;
  const a = s * Math.min(l, 1 - l);
  const f = n => l - a * Math.max(-1, Math.min(k(n) - 3, Math.min(9 - k(n), 1)));
  return '#' + [f(0), f(8), f(4)].map(x => Math.round(255 * x).toString(16).padStart(2, '0')).join('');
}

function generateProceduralTheme() {
  const baseHue = Math.floor(Math.random() * 360);
  const compHue = (baseHue + 145 + Math.floor(Math.random() * 70)) % 360;
  const warmHue = (baseHue + 32 + Math.floor(Math.random() * 28)) % 360;
  const patterns = ['sunburst', 'diamonds', 'rings', 'chevrons', 'starfield'];
  const pattern = patterns[Math.floor(Math.random() * patterns.length)];

  const skyTop = hslToHex(baseHue, 68, 12);
  const skyMid = hslToHex(baseHue, 64, 28);
  const skyBot = hslToHex(warmHue, 74, 48);
  const bodyTop = hslToHex(baseHue, 62, 16);
  const bodyMid = hslToHex(baseHue, 58, 26);
  const bodyBot = hslToHex(warmHue, 76, 62);
  const accent = hslToHex(warmHue, 92, 74);
  const ribbon = hslToHex(compHue, 72, 34);

  const g1 = hslToHex(baseHue, 64, 15);
  const g2 = hslToHex(baseHue, 60, 29);
  const g3 = hslToHex(baseHue, 66, 12);
  const m1 = hslToHex(compHue, 72, 38);
  const m2 = hslToHex(compHue, 75, 25);
  const m3 = hslToHex(compHue, 78, 15);

  return {
    name: `GEN ${pattern.toUpperCase()}`,
    pattern,
    skyTop, skyMid, skyBot,
    bodyTop, bodyMid, bodyBot,
    accent, ribbon,
    glassBg: `linear-gradient(180deg, ${g1} 0%, ${g2} 44%, ${g3} 100%)`,
    marqueeBg: `linear-gradient(180deg, ${m1} 0%, ${m2} 55%, ${m3} 100%)`
  };
}

export function createTableEditor({
  state,
  tables = [],
  getActiveTable,
  getTable,
  physics,
  renderer,
  audio,
  backglass,
  onReloadTable,
  onSelectTable,
  onTablesChanged
}) {
  let active = false;
  let activeTool = 'move';
  let selected = null;
  let dragging = null;
  let holdingTestBall = false;
  let wallStart = null;
  let pointerPt = { x: -999, y: -999 };
  let themePresetIdx = 0;

  // Multi-select Alignment state
  let alignMode = false;
  let alignDir = 'top';
  let alignSelection = []; // Array of { kind, index }

  const barEl = document.getElementById('tableEditorBar');
  const alignBarEl = document.getElementById('edAlignBar');
  const alignBtn = document.getElementById('edAlignBtn');
  const alignCountEl = document.getElementById('edAlignCount');
  const toggleBtn = document.getElementById('btnEditMode');
  const saveModal = document.getElementById('saveTableModal');
  const saveNameInput = document.getElementById('saveTableNameInput');

  const selLabelEl = document.getElementById('edSelLabel');
  const dupBtn = document.getElementById('edDupBtn');
  const shrinkBtn = document.getElementById('edShrinkBtn');
  const growBtn = document.getElementById('edGrowBtn');
  const hitPtsInput = document.getElementById('edHitPts');
  const litPtsInput = document.getElementById('edLitPts');
  const toggleLitBtn = document.getElementById('edToggleLitBtn');
  const labelTextInput = document.getElementById('edLabelText');
  const genThemeBtn = document.getElementById('edGenThemeBtn');
  const cycleThemeBtn = document.getElementById('edCycleThemeBtn');

  function resolveTable() {
    if (typeof getActiveTable === 'function') return getActiveTable();
    if (typeof getTable === 'function') return getTable();
    if (physics && typeof physics.getTable === 'function') return physics.getTable();
    return null;
  }

  function getGeom() {
    const t = resolveTable();
    return t ? t.geometry : null;
  }

  function clampPlayfield(x, y) {
    return {
      x: Math.round(Math.max(24, Math.min(404, x))),
      y: Math.round(Math.max(26, Math.min(710, y)))
    };
  }

  function getItemByRef(ref) {
    const g = getGeom();
    if (!g || !ref) return null;
    if (ref.kind === 'post') return (g.posts || [])[ref.index] || null;
    if (ref.kind === 'popBumper') return (g.popBumpers || [])[ref.index] || null;
    if (ref.kind === 'dropTarget') return (g.dropTargets || [])[ref.index] || null;
    if (ref.kind === 'rolloverStar') return (g.rolloverStars || [])[ref.index] || null;
    if (ref.kind === 'textItem') return (g.textItems || [])[ref.index] || null;
    if (ref.kind === 'rollover') return (g.rolloverLanes || [])[ref.index] || null;
    if (ref.kind === 'outlane') return (g.outlanes || [])[ref.index] || null;
    if (ref.kind === 'star') return (g.starTargets || [])[ref.index] || null;
    if (ref.kind === 'saucer') return g.saucer || null;
    if (ref.kind === 'spinner') return g.spinner || null;
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') return (g.wallSegments || [])[ref.index] || null;
    if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') return (g.slingshots || [])[ref.index] || null;
    return null;
  }

  function getSelectedItem() {
    return getItemByRef(selected);
  }

  function getItemCenter(ref) {
    const item = getItemByRef(ref);
    if (!item) return null;
    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      return { x: (item.x1 + item.x2) / 2, y: (item.y1 + item.y2) / 2, r: 10 };
    }
    if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      return { x: (item.ax + item.bx + item.cx) / 3, y: (item.ay + item.by + item.cy) / 3, r: 18 };
    }
    return { x: item.x, y: item.y, r: item.r || (item.size ? item.size * 0.9 : 12) };
  }

  function moveItemByDelta(ref, dx, dy) {
    const g = getGeom();
    const item = getItemByRef(ref);
    if (!g || !item) return;
    const rdx = Math.round(dx);
    const rdy = Math.round(dy);
    if (rdx === 0 && rdy === 0) return;

    if (ref.kind === 'wallLine' || ref.kind === 'wallEnd') {
      item.x1 += rdx; item.y1 += rdy;
      item.x2 += rdx; item.y2 += rdy;
    } else if (ref.kind === 'slingBody' || ref.kind === 'slingCorner') {
      const oldA = [item.ax, item.ay];
      const oldB = [item.bx, item.by];
      const oldC = [item.cx, item.cy];
      item.ax += rdx; item.ay += rdy;
      item.bx += rdx; item.by += rdy;
      item.cx += rdx; item.cy += rdy;
      moveAttachedWalls(g, oldA[0], oldA[1], item.ax, item.ay);
      moveAttachedWalls(g, oldB[0], oldB[1], item.bx, item.by);
      moveAttachedWalls(g, oldC[0], oldC[1], item.cx, item.cy);
    } else {
      item.x = Math.round(Math.max(24, Math.min(404, item.x + rdx)));
      item.y = Math.round(Math.max(26, Math.min(710, item.y + rdy)));
    }
  }

  function getMatchingToolForSelection(sel, item) {
    if (!sel || !item) return null;
    if (sel.kind === 'post') return item.color === 'red' ? 'addRedPin' : 'addYellowPin';
    if (sel.kind === 'popBumper') return 'addPop';
    if (sel.kind === 'dropTarget') return 'addDropTarget';
    if (sel.kind === 'saucer') return 'addSaucer';
    if (sel.kind === 'rolloverStar') return 'addStar';
    if (sel.kind === 'textItem') return 'addText';
    if (sel.kind === 'slingBody' || sel.kind === 'slingCorner') return 'addSling';
    if (sel.kind === 'wallLine' || sel.kind === 'wallEnd') return 'addWall';
    return null;
  }

  function updateToolButtonHighlights() {
    const item = getSelectedItem();
    const matchedTool = alignMode ? null : getMatchingToolForSelection(selected, item);
    (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
      const isActiveTool = !alignMode && btn.dataset.edtool === activeTool;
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
  }

  function applyThemeToTable(t, customTheme, hideBgArt) {
    if (!t) return;
    if (!t._origTheme) {
      t._origTheme = JSON.parse(JSON.stringify(t.theme || {}));
    }
    t.hideBgArt = Boolean(hideBgArt);
    t.customTheme = customTheme ? JSON.parse(JSON.stringify(customTheme)) : null;

    if (t.customTheme) {
      t.theme = {
        ...t._origTheme,
        glassBg: t.customTheme.glassBg,
        marqueeBg: t.customTheme.marqueeBg
      };
    } else {
      t.theme = JSON.parse(JSON.stringify(t._origTheme));
    }
    if (backglass && backglass.applyTableTheme) {
      backglass.applyTableTheme(t);
    }
  }

  function updateThemeButtonLabel() {
    const t = resolveTable();
    if (!cycleThemeBtn || !t) return;
    if (t.hideBgArt) {
      cycleThemeBtn.textContent = '🎨 BG: CLEAN DARK';
    } else if (t.customTheme && t.customTheme.name) {
      cycleThemeBtn.textContent = `🎨 BG: ${t.customTheme.name}`;
    } else {
      cycleThemeBtn.textContent = '🎨 BG: DEFAULT';
    }
  }

  function updateAlignBarUI() {
    if (alignBarEl) {
      alignBarEl.classList.toggle('hidden', !alignMode);
      alignBarEl.classList.toggle('flex', alignMode);
    }
    if (alignCountEl) {
      alignCountEl.textContent = `${alignSelection.length} SEL`;
    }
    (alignBarEl || document).querySelectorAll('.ed-align-dir').forEach(btn => {
      const isSel = btn.dataset.aligndir === alignDir;
      btn.classList.toggle('bg-lime-400', isSel);
      btn.classList.toggle('text-stone-950', isSel);
      btn.classList.toggle('border-lime-200', isSel);
      btn.classList.toggle('bg-stone-800', !isSel);
      btn.classList.toggle('text-stone-200', !isSel);
      btn.classList.toggle('border-stone-600', !isSel);
    });
    updateToolButtonHighlights();
  }

  function exitAlignMode(msg = null) {
    alignMode = false;
    alignSelection = [];
    updateAlignBarUI();
    if (msg) backglass.setStatus(msg);
  }

  function applyAlignment() {
    if (alignSelection.length < 2) {
      backglass.setStatus('ALIGN: CLICK AT LEAST 2 ITEMS ON THE PLAYFIELD FIRST!');
      return;
    }
    const pts = alignSelection.map(ref => ({ ref, c: getItemCenter(ref) })).filter(x => x.c);
    if (pts.length < 2) return;

    const minX = Math.min(...pts.map(p => p.c.x));
    const maxX = Math.max(...pts.map(p => p.c.x));
    const minY = Math.min(...pts.map(p => p.c.y));
    const maxY = Math.max(...pts.map(p => p.c.y));
    const avgX = pts.reduce((acc, p) => acc + p.c.x, 0) / pts.length;
    const avgY = pts.reduce((acc, p) => acc + p.c.y, 0) / pts.length;

    for (const { ref, c } of pts) {
      if (alignDir === 'top') moveItemByDelta(ref, 0, minY - c.y);
      else if (alignDir === 'bottom') moveItemByDelta(ref, 0, maxY - c.y);
      else if (alignDir === 'left') moveItemByDelta(ref, minX - c.x, 0);
      else if (alignDir === 'right') moveItemByDelta(ref, maxX - c.x, 0);
      else if (alignDir === 'centerX') moveItemByDelta(ref, avgX - c.x, 0);
      else if (alignDir === 'centerY') moveItemByDelta(ref, 0, avgY - c.y);
    }

    audio.playWinChime();
    syncLiveTable();
    exitAlignMode(`ALIGNED ${pts.length} ITEMS (${alignDir.toUpperCase()})!`);
  }

  function updateInspectorUI() {
    updateThemeButtonLabel();
    updateToolButtonHighlights();
    const item = getSelectedItem();
    const hasSel = Boolean(item && selected);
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
      slingCorner: 'SLINGSHOT'
    };

    if (selLabelEl) {
      selLabelEl.textContent = hasSel ? (kindNames[selected.kind] || 'SELECTED') : 'NONE SELECTED';
    }

    const canDup = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);
    const canResize = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'saucer', 'rollover', 'outlane', 'wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind);
    const canScore = hasSel && ['post', 'popBumper', 'dropTarget', 'rolloverStar', 'textItem', 'rollover', 'outlane', 'saucer', 'spinner', 'slingBody', 'slingCorner'].includes(selected.kind);

    if (dupBtn) dupBtn.disabled = !canDup;
    if (shrinkBtn) shrinkBtn.disabled = !canResize;
    if (growBtn) growBtn.disabled = !canResize;

    if (hitPtsInput) {
      hitPtsInput.disabled = !canScore;
      hitPtsInput.value = canScore ? String(item.points ?? 0) : '';
    }
    if (litPtsInput) {
      litPtsInput.disabled = !canScore;
      litPtsInput.value = canScore ? String(item.litPoints ?? (item.points ? item.points * 2 : 0)) : '';
    }
    if (toggleLitBtn) {
      toggleLitBtn.disabled = !canScore;
      const isLit = canScore && Boolean(item.lit);
      toggleLitBtn.textContent = isLit ? '💡 LIT: ON' : '💡 LIT: OFF';
      toggleLitBtn.className = isLit
        ? 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-amber-300 text-stone-950 border border-white hover:brightness-110'
        : 'px-2 py-0.5 rounded text-[11px] font-oswald font-bold bg-stone-800 text-stone-300 border border-stone-500 disabled:opacity-35 hover:brightness-110';
    }
    if (labelTextInput) {
      labelTextInput.disabled = !hasSel;
      if (selected?.kind === 'textItem') {
        labelTextInput.value = item?.text ?? '';
      } else {
        const defaultLbl = selected?.kind === 'saucer' ? (item.label ?? 'SAUCER 1000') : (item?.label ?? '');
        labelTextInput.value = hasSel ? defaultLbl : '';
      }
    }
  }

  function syncLiveTable() {
    const t = resolveTable();
    if (!t) return;
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    renderer.loadTable(t);
    updateInspectorUI();
  }

  function setTool(tool) {
    if (!tool) return;
    if (alignMode) exitAlignMode();
    activeTool = tool;
    wallStart = null;
    updateToolButtonHighlights();
    const labels = {
      move: 'MOVE: CLICK ITEM TO INSPECT/DRAG — USE ALIGN FOR MULTI-ITEM SNAP!',
      addRedPin: 'CLICK PLAYFIELD TO PLACE A RED REBOUND PIN.',
      addYellowPin: 'CLICK PLAYFIELD TO PLACE A YELLOW GUIDE PIN.',
      addPop: 'CLICK PLAYFIELD TO PLACE AN ACTIVE POP BUMPER (100 PTS).',
      addDropTarget: `CLICK PLAYFIELD TO PLACE A DROP TARGET (MAX ${MAX_DROP_TARGETS} TO FIT BACKGLASS).`,
      addSaucer: 'CLICK PLAYFIELD TO PLACE A KICKOUT SAUCER HOLE (SAUCER 1000).',
      addStar: 'CLICK PLAYFIELD TO PLACE A ROLLOVER STAR (OFF: 100 PTS / LIT: 1,000 PTS).',
      addText: 'CLICK PLAYFIELD TO PLACE A TEXT DECAL (DISPLAY ONLY, OR SET HIT > 0 TO SCORE).',
      addSling: 'CLICK PLAYFIELD TO PLACE A TRIANGULAR SLINGSHOT KICKER.',
      addWall: 'CLICK START POINT, THEN CLICK END POINT TO DRAW A CHROME GUIDE LINE.',
      delete: 'CLICK ANY PIN, BUMPER, DROP TARGET, STAR, TEXT, SAUCER, SLINGSHOT, OR LINE TO DELETE.',
      dropBall: 'HOLD BUTTON TO DRAG BALL & TEST TOUCHING TARGETS/SCORE — RELEASE TO DROP BALL!'
    };
    backglass.setStatus(`🛠️ EDIT — ${labels[tool] || ''}`);
  }

  function toggle(forceState = null) {
    active = forceState === null ? !active : Boolean(forceState);
    if (state) {
      state.editMode = active;
      if (active && state.testMode) {
        state.testMode = false;
        state.heldBall = false;
      }
    }
    dragging = null;
    holdingTestBall = false;
    window.__tableEditorDraggingItem = null;
    wallStart = null;
    exitAlignMode();
    if (!active) selected = null;
    if (barEl) {
      barEl.classList.toggle('hidden', !active);
      barEl.classList.toggle('flex', active);
    }
    if (toggleBtn) {
      toggleBtn.textContent = active ? '🛠️ EDITING' : '🛠️ EDIT';
      toggleBtn.className = active
        ? 'px-2 py-1 rounded-md bg-gradient-to-b from-cyan-300 to-cyan-500 text-stone-950 font-oswald font-bold text-[11px] border border-cyan-100 shadow ring-2 ring-cyan-300/80'
        : 'px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px';
    }
    if (active) {
      if (physics.setFlipper) {
        physics.setFlipper('left', false);
        physics.setFlipper('right', false);
      }
      setTool('move');
      updateInspectorUI();
    } else {
      backglass.setStatus('TABLE EDITOR CLOSED — NORMAL PLAY RESUMED.');
    }
    backglass.updateUI();
    renderer.resize();
  }

  function moveAttachedWalls(g, oldX, oldY, newX, newY) {
    for (const w of (g.wallSegments || [])) {
      if (Math.hypot(w.x1 - oldX, w.y1 - oldY) <= 3.5) {
        w.x1 = newX;
        w.y1 = newY;
      }
      if (Math.hypot(w.x2 - oldX, w.y2 - oldY) <= 3.5) {
        w.x2 = newX;
        w.y2 = newY;
      }
    }
  }

  function hitTest(pt) {
    const g = getGeom();
    if (!g) return null;

    // 0. Slingshot Triangle Corners
    const slings = g.slingshots || [];
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (Math.hypot(pt.x - sl.ax, pt.y - sl.ay) <= 12) return { kind: 'slingCorner', index: i, corner: 'a' };
      if (Math.hypot(pt.x - sl.bx, pt.y - sl.by) <= 12) return { kind: 'slingCorner', index: i, corner: 'b' };
      if (Math.hypot(pt.x - sl.cx, pt.y - sl.cy) <= 12) return { kind: 'slingCorner', index: i, corner: 'c' };
    }

    // 1. Wall line endpoints
    const walls = g.wallSegments || [];
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (Math.hypot(pt.x - w.x1, pt.y - w.y1) <= 11) return { kind: 'wallEnd', index: i, end: 1 };
      if (Math.hypot(pt.x - w.x2, pt.y - w.y2) <= 11) return { kind: 'wallEnd', index: i, end: 2 };
    }

    // 2. Pop Bumpers
    for (let i = (g.popBumpers || []).length - 1; i >= 0; i--) {
      const pb = g.popBumpers[i];
      if (Math.hypot(pt.x - pb.x, pt.y - pb.y) <= pb.r + 6) return { kind: 'popBumper', index: i };
    }

    // 3. Drop Targets
    for (let i = (g.dropTargets || []).length - 1; i >= 0; i--) {
      const dt = g.dropTargets[i];
      if (Math.hypot(pt.x - dt.x, pt.y - dt.y) <= (dt.r || 10) + 6) return { kind: 'dropTarget', index: i };
    }

    // 4. Custom Rollover Stars
    for (let i = (g.rolloverStars || []).length - 1; i >= 0; i--) {
      const rs = g.rolloverStars[i];
      if (Math.hypot(pt.x - rs.x, pt.y - rs.y) <= (rs.r || 16) + 5) return { kind: 'rolloverStar', index: i };
    }

    // 5. Saucer & Spinner
    if (g.saucer && Math.hypot(pt.x - g.saucer.x, pt.y - g.saucer.y) <= (g.saucer.r || 15) + 6) {
      return { kind: 'saucer', index: 0 };
    }
    if (g.spinner && Math.abs(pt.x - g.spinner.x) <= 20 && Math.abs(pt.y - g.spinner.y) <= 16) {
      return { kind: 'spinner', index: 0 };
    }

    // 6. Rollover Lanes & Outlanes
    for (let i = (g.rolloverLanes || []).length - 1; i >= 0; i--) {
      const rl = g.rolloverLanes[i];
      if (Math.hypot(pt.x - rl.x, pt.y - rl.y) <= (rl.r || 13) + 5) return { kind: 'rollover', index: i };
    }
    for (let i = (g.outlanes || []).length - 1; i >= 0; i--) {
      const ol = g.outlanes[i];
      if (Math.hypot(pt.x - ol.x, pt.y - ol.y) <= (ol.r || 12) + 5) return { kind: 'outlane', index: i };
    }

    // 7. Bingo Star Targets
    for (let i = (g.starTargets || []).length - 1; i >= 0; i--) {
      const st = g.starTargets[i];
      if (Math.hypot(pt.x - st.x, pt.y - st.y) <= (st.r || 18) + 5) return { kind: 'star', index: i };
    }

    // 8. Posts / Pins
    for (let i = (g.posts || []).length - 1; i >= 0; i--) {
      const p = g.posts[i];
      if (Math.hypot(pt.x - p.x, pt.y - p.y) <= p.r + 7) return { kind: 'post', index: i };
    }

    // 9. Custom Text Items
    for (let i = (g.textItems || []).length - 1; i >= 0; i--) {
      const ti = g.textItems[i];
      const halfW = Math.max(22, (ti.text || 'TEXT').length * (ti.size || 12) * 0.34);
      const halfH = Math.max(10, (ti.size || 12) * 0.75);
      if (Math.abs(pt.x - ti.x) <= halfW && Math.abs(pt.y - ti.y) <= halfH) {
        return { kind: 'textItem', index: i };
      }
    }

    // 10. Wall Segment Mid-Bodies
    for (let i = walls.length - 1; i >= 0; i--) {
      const w = walls[i];
      if (distToSegment(pt.x, pt.y, w.x1, w.y1, w.x2, w.y2) <= 8) {
        return { kind: 'wallLine', index: i };
      }
    }

    // 11. Slingshot Triangle Interior
    for (let i = slings.length - 1; i >= 0; i--) {
      const sl = slings[i];
      if (pointInTriangle(pt.x, pt.y, sl.ax, sl.ay, sl.bx, sl.by, sl.cx, sl.cy)) {
        return { kind: 'slingBody', index: i };
      }
    }

    return null;
  }

  function renumberDropTargets(g) {
    if (!g || !Array.isArray(g.dropTargets)) return;
    g.dropTargets.forEach((dt, idx) => { dt.id = idx; });
  }

  function duplicateSelected() {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return;

    if (selected.kind === 'dropTarget' && (g.dropTargets || []).length >= MAX_DROP_TARGETS) {
      audio.playRelayClick(0.7);
      backglass.setStatus(`MAX ${MAX_DROP_TARGETS} DROP TARGETS ALLOWED SO ALL FIT ON THE BACKGLASS (1–8)!`);
      return;
    }

    const copy = JSON.parse(JSON.stringify(item));
    const offset = 22;

    if (selected.kind === 'post') {
      copy.x = Math.min(396, copy.x + offset);
      copy.y = Math.min(690, copy.y + offset);
      g.posts.push(copy);
      selected = { kind: 'post', index: g.posts.length - 1 };
    } else if (selected.kind === 'popBumper') {
      copy.id = `pb_${Date.now()}`;
      copy.x = Math.min(380, copy.x + offset);
      copy.y = Math.min(620, copy.y + offset);
      g.popBumpers.push(copy);
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
    } else if (selected.kind === 'dropTarget') {
      copy.x = Math.min(385, copy.x + offset);
      copy.y = Math.min(640, copy.y + offset);
      g.dropTargets.push(copy);
      renumberDropTargets(g);
      selected = { kind: 'dropTarget', index: g.dropTargets.length - 1 };
    } else if (selected.kind === 'rolloverStar') {
      copy.id = `star_${Date.now()}`;
      copy.x = Math.min(385, copy.x + offset);
      copy.y = Math.min(640, copy.y + offset);
      g.rolloverStars.push(copy);
      selected = { kind: 'rolloverStar', index: g.rolloverStars.length - 1 };
    } else if (selected.kind === 'textItem') {
      copy.id = `txt_${Date.now()}`;
      copy.x = Math.min(380, copy.x + offset);
      copy.y = Math.min(650, copy.y + offset);
      g.textItems.push(copy);
      selected = { kind: 'textItem', index: g.textItems.length - 1 };
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      copy.x1 += offset; copy.y1 += offset;
      copy.x2 += offset; copy.y2 += offset;
      g.wallSegments.push(copy);
      selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
    } else if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
      copy.ax += offset; copy.ay += offset;
      copy.bx += offset; copy.by += offset;
      copy.cx += offset; copy.cy += offset;
      g.slingshots.push(copy);
      if (!g.wallSegments) g.wallSegments = [];
      g.wallSegments.push(
        { x1: copy.ax, y1: copy.ay, x2: copy.cx, y2: copy.cy },
        { x1: copy.cx, y1: copy.cy, x2: copy.bx, y2: copy.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
    }

    audio.playRelayClick(1.25);
    syncLiveTable();
    backglass.setStatus('DUPLICATED SELECTED PART!');
  }

  function resizeSelected(factor) {
    const g = getGeom();
    const item = getSelectedItem();
    if (!g || !item || !selected) return;

    if (selected.kind === 'post') {
      item.r = Math.round(Math.max(3.5, Math.min(18, (item.r || 6) * factor)) * 10) / 10;
    } else if (selected.kind === 'popBumper') {
      item.r = Math.round(Math.max(12, Math.min(34, (item.r || 20) * factor)) * 10) / 10;
    } else if (selected.kind === 'dropTarget') {
      item.r = Math.round(Math.max(6, Math.min(18, (item.r || 10) * factor)) * 10) / 10;
    } else if (selected.kind === 'rolloverStar') {
      item.r = Math.round(Math.max(10, Math.min(28, (item.r || 16) * factor)) * 10) / 10;
    } else if (selected.kind === 'textItem') {
      item.size = Math.round(Math.max(8, Math.min(28, (item.size || 13) * factor)));
    } else if (selected.kind === 'saucer' || selected.kind === 'rollover' || selected.kind === 'outlane') {
      item.r = Math.round(Math.max(8, Math.min(26, (item.r || 13) * factor)) * 10) / 10;
    } else if (selected.kind === 'wallLine' || selected.kind === 'wallEnd') {
      const mx = (item.x1 + item.x2) / 2;
      const my = (item.y1 + item.y2) / 2;
      item.x1 = Math.round(mx + (item.x1 - mx) * factor);
      item.y1 = Math.round(my + (item.y1 - my) * factor);
      item.x2 = Math.round(mx + (item.x2 - mx) * factor);
      item.y2 = Math.round(my + (item.y2 - my) * factor);
    } else if (selected.kind === 'slingBody' || selected.kind === 'slingCorner') {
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
    }

    audio.playRelayClick(factor > 1 ? 1.2 : 0.9);
    syncLiveTable();
  }

  function onPointerDown(pt) {
    if (!active) return false;
    pointerPt = pt;
    const g = getGeom();
    if (!g) return false;

    // Multi-Select Alignment Mode: click items to toggle them in alignSelection[]
    if (alignMode) {
      const hit = hitTest(pt);
      if (!hit) return true;
      // Normalize wallEnd -> wallLine and slingCorner -> slingBody for alignment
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

    // Hold-to-Test & Release-to-Drop Steel Ball
    if (activeTool === 'dropBall') {
      holdingTestBall = true;
      if (physics.holdTestBallAt) {
        physics.holdTestBallAt(pt.x, pt.y);
      } else if (physics.dropLiveTestBallAt) {
        physics.dropLiveTestBallAt(pt.x, pt.y);
      }
      return true;
    }

    if (activeTool === 'addRedPin' || activeTool === 'addYellowPin') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.posts) g.posts = [];
      g.posts.push({
        x: c.x,
        y: c.y,
        r: activeTool === 'addRedPin' ? 7.8 : 5.6,
        color: activeTool === 'addRedPin' ? 'red' : 'yellow',
        points: 10,
        litPoints: 100,
        lit: false,
        label: ''
      });
      selected = { kind: 'post', index: g.posts.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      backglass.setStatus(`ADDED ${activeTool === 'addRedPin' ? 'RED' : 'YELLOW'} PIN AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addPop') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.popBumpers) g.popBumpers = [];
      g.popBumpers.push({
        id: `pb_${Date.now()}`,
        x: c.x,
        y: c.y,
        r: 20,
        color: '#e62e24',
        cap: '#fff5c2',
        points: 100,
        litPoints: 1000,
        lit: false,
        label: ''
      });
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED POP BUMPER AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addDropTarget') {
      if (!g.dropTargets) g.dropTargets = [];
      if (g.dropTargets.length >= MAX_DROP_TARGETS) {
        audio.playRelayClick(0.7);
        backglass.setStatus(`MAX ${MAX_DROP_TARGETS} DROP TARGETS REACHED (FITS BACKGLASS LAMPS 1–8)!`);
        return true;
      }
      const c = clampPlayfield(pt.x, pt.y);
      g.dropTargets.push({
        id: g.dropTargets.length,
        bank: c.x < 214 ? 'left' : 'right',
        x: c.x,
        y: c.y,
        r: 9.8,
        points: 500,
        litPoints: 1000,
        lit: false,
        label: ''
      });
      renumberDropTargets(g);
      selected = { kind: 'dropTarget', index: g.dropTargets.length - 1 };
      audio.playRelayClick(1.25);
      syncLiveTable();
      backglass.setStatus(`ADDED DROP TARGET #${g.dropTargets.length} OF ${MAX_DROP_TARGETS}.`);
      return true;
    }

    if (activeTool === 'addSaucer') {
      const c = clampPlayfield(pt.x, pt.y);
      g.saucer = {
        x: c.x,
        y: c.y,
        r: 15.0,
        points: 1000,
        litPoints: 2000,
        lit: false,
        label: 'SAUCER 1000',
        ejectVx: c.x > 214 ? -5.4 : 5.4,
        ejectVy: 2.6
      };
      selected = { kind: 'saucer', index: 0 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`PLACED KICKOUT SAUCER AT (${c.x}, ${c.y}) — EDIT LABEL IN "TEXT" BOX!`);
      return true;
    }

    if (activeTool === 'addStar') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.rolloverStars) g.rolloverStars = [];
      g.rolloverStars.push({
        id: `star_${Date.now()}`,
        x: c.x,
        y: c.y,
        r: 16,
        points: 100,
        litPoints: 1000,
        lit: false,
        label: 'STAR 1K'
      });
      selected = { kind: 'rolloverStar', index: g.rolloverStars.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED ROLLOVER STAR (OFF: 100 PTS / LIT: 1,000 PTS) — TOGGLE 💡 LIT TO LIGHT IT!`);
      return true;
    }

    if (activeTool === 'addText') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.textItems) g.textItems = [];
      g.textItems.push({
        id: `txt_${Date.now()}`,
        x: c.x,
        y: c.y,
        text: 'SPECIAL',
        size: 13,
        color: '#ffe588',
        points: 0,
        litPoints: 0,
        lit: false
      });
      selected = { kind: 'textItem', index: g.textItems.length - 1 };
      audio.playRelayClick(1.2);
      syncLiveTable();
      backglass.setStatus('ADDED TEXT DECAL (0 PTS = DISPLAY ONLY, OR SET HIT > 0 FOR ROLLOVER SCORE)!');
      if (labelTextInput) {
        labelTextInput.focus();
        labelTextInput.select();
      }
      return true;
    }

    if (activeTool === 'addSling') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.slingshots) g.slingshots = [];
      if (!g.wallSegments) g.wallSegments = [];
      const isRight = c.x > 214;
      const sl = isRight
        ? { side: 'right', ax: c.x + 16, ay: c.y - 34, bx: c.x - 20, by: c.y + 34, cx: c.x + 16, cy: c.y + 24, kickX: -5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false, label: '' }
        : { side: 'left', ax: c.x - 16, ay: c.y - 34, bx: c.x + 20, by: c.y + 34, cx: c.x - 16, cy: c.y + 24, kickX: 5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false, label: '' };
      g.slingshots.push(sl);
      g.wallSegments.push(
        { x1: sl.ax, y1: sl.ay, x2: sl.cx, y2: sl.cy },
        { x1: sl.cx, y1: sl.cy, x2: sl.bx, y2: sl.by }
      );
      selected = { kind: 'slingBody', index: g.slingshots.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED SLINGSHOT AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addWall') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!wallStart) {
        wallStart = c;
        audio.playRelayClick(1.1);
        backglass.setStatus(`WALL START (${c.x}, ${c.y}) — CLICK END POINT.`);
      } else {
        if (!g.wallSegments) g.wallSegments = [];
        g.wallSegments.push({ x1: wallStart.x, y1: wallStart.y, x2: c.x, y2: c.y, label: '' });
        selected = { kind: 'wallLine', index: g.wallSegments.length - 1 };
        wallStart = null;
        audio.playRelayClick(1.35);
        syncLiveTable();
        backglass.setStatus('ADDED CHROME GUIDE LINE.');
      }
      return true;
    }

    const hit = hitTest(pt);

    if (activeTool === 'delete') {
      if (!hit) return true;
      if (hit.kind === 'post') g.posts.splice(hit.index, 1);
      else if (hit.kind === 'popBumper') g.popBumpers.splice(hit.index, 1);
      else if (hit.kind === 'dropTarget') {
        g.dropTargets.splice(hit.index, 1);
        renumberDropTargets(g);
      } else if (hit.kind === 'rolloverStar') g.rolloverStars.splice(hit.index, 1);
      else if (hit.kind === 'textItem') g.textItems.splice(hit.index, 1);
      else if (hit.kind === 'saucer') g.saucer = null;
      else if (hit.kind === 'wallLine' || hit.kind === 'wallEnd') g.wallSegments.splice(hit.index, 1);
      else if (hit.kind === 'slingBody' || hit.kind === 'slingCorner') g.slingshots.splice(hit.index, 1);
      else {
        backglass.setStatus('THAT CORE ELEMENT CAN BE MOVED, NOT DELETED.');
        return true;
      }
      selected = null;
      audio.playRelayClick(0.8);
      syncLiveTable();
      backglass.setStatus('REMOVED ELEMENT FROM PLAYFIELD.');
      return true;
    }

    // Default MOVE / SELECT
    selected = hit;
    updateInspectorUI();
    if (!hit) return true;

    window.__tableEditorDraggingItem = getSelectedItem();

    if (hit.kind === 'wallLine') {
      const w = g.wallSegments[hit.index];
      dragging = { ...hit, startX: pt.x, startY: pt.y, orig: { ...w } };
    } else if (hit.kind === 'slingBody') {
      const sl = g.slingshots[hit.index];
      dragging = { ...hit, lastX: pt.x, lastY: pt.y, orig: { ...sl } };
    } else {
      dragging = { ...hit };
    }
    audio.playRelayClick(1.05);
    return true;
  }

  function onPointerMove(pt) {
    pointerPt = pt;
    if (!active) return false;

    if (holdingTestBall && activeTool === 'dropBall') {
      if (physics.holdTestBallAt) physics.holdTestBallAt(pt.x, pt.y);
      return true;
    }

    if (!dragging) return false;
    const g = getGeom();
    if (!g) return false;
    const c = clampPlayfield(pt.x, pt.y);

    if (dragging.kind === 'slingCorner') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const xKey = `${dragging.corner}x`;
        const yKey = `${dragging.corner}y`;
        const oldX = sl[xKey];
        const oldY = sl[yKey];
        sl[xKey] = c.x;
        sl[yKey] = c.y;
        moveAttachedWalls(g, oldX, oldY, c.x, c.y);
      }
    } else if (dragging.kind === 'slingBody') {
      const sl = g.slingshots[dragging.index];
      if (sl) {
        const dx = Math.round(pt.x - dragging.lastX);
        const dy = Math.round(pt.y - dragging.lastY);
        if (dx !== 0 || dy !== 0) {
          dragging.lastX += dx;
          dragging.lastY += dy;
          const oldA = [sl.ax, sl.ay];
          const oldB = [sl.bx, sl.by];
          const oldC = [sl.cx, sl.cy];
          sl.ax += dx; sl.ay += dy;
          sl.bx += dx; sl.by += dy;
          sl.cx += dx; sl.cy += dy;
          moveAttachedWalls(g, oldA[0], oldA[1], sl.ax, sl.ay);
          moveAttachedWalls(g, oldB[0], oldB[1], sl.bx, sl.by);
          moveAttachedWalls(g, oldC[0], oldC[1], sl.cx, sl.cy);
        }
      }
    } else if (dragging.kind === 'post') {
      g.posts[dragging.index].x = c.x;
      g.posts[dragging.index].y = c.y;
    } else if (dragging.kind === 'popBumper') {
      g.popBumpers[dragging.index].x = c.x;
      g.popBumpers[dragging.index].y = c.y;
    } else if (dragging.kind === 'dropTarget') {
      g.dropTargets[dragging.index].x = c.x;
      g.dropTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'rolloverStar') {
      g.rolloverStars[dragging.index].x = c.x;
      g.rolloverStars[dragging.index].y = c.y;
    } else if (dragging.kind === 'textItem') {
      g.textItems[dragging.index].x = c.x;
      g.textItems[dragging.index].y = c.y;
    } else if (dragging.kind === 'rollover') {
      g.rolloverLanes[dragging.index].x = c.x;
      g.rolloverLanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'outlane') {
      g.outlanes[dragging.index].x = c.x;
      g.outlanes[dragging.index].y = c.y;
    } else if (dragging.kind === 'star') {
      g.starTargets[dragging.index].x = c.x;
      g.starTargets[dragging.index].y = c.y;
    } else if (dragging.kind === 'saucer' && g.saucer) {
      g.saucer.x = c.x;
      g.saucer.y = c.y;
    } else if (dragging.kind === 'spinner' && g.spinner) {
      g.spinner.x = c.x;
      g.spinner.y = c.y;
    } else if (dragging.kind === 'wallEnd') {
      const w = g.wallSegments[dragging.index];
      if (dragging.end === 1) { w.x1 = c.x; w.y1 = c.y; }
      else { w.x2 = c.x; w.y2 = c.y; }
    } else if (dragging.kind === 'wallLine') {
      const w = g.wallSegments[dragging.index];
      const dx = Math.round(pt.x - dragging.startX);
      const dy = Math.round(pt.y - dragging.startY);
      w.x1 = dragging.orig.x1 + dx;
      w.y1 = dragging.orig.y1 + dy;
      w.x2 = dragging.orig.x2 + dx;
      w.y2 = dragging.orig.y2 + dy;
    }

    syncLiveTable();
    return true;
  }

  function onPointerUp() {
    if (holdingTestBall) {
      holdingTestBall = false;
      if (physics.releaseHeldTestBall) {
        physics.releaseHeldTestBall(pointerPt.x, pointerPt.y);
      }
      return true;
    }
    if (!dragging) return false;
    dragging = null;
    window.__tableEditorDraggingItem = null;
    syncLiveTable();
    return true;
  }

  function drawOverlay(ctx) {
    if (!active) return;
    const g = getGeom();
    if (!g) return;

    ctx.save();
    ctx.fillStyle = 'rgba(255, 255, 255, 0.14)';
    for (let gx = 40; gx <= 400; gx += 20) {
      for (let gy = 40; gy <= 700; gy += 20) {
        ctx.fillRect(gx - 0.8, gy - 0.8, 1.6, 1.6);
      }
    }

    // Wall handles
    for (let i = 0; i < (g.wallSegments || []).length; i++) {
      const w = g.wallSegments[i];
      const isSel = !alignMode && selected && (selected.kind === 'wallLine' || selected.kind === 'wallEnd') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 5;
        ctx.beginPath();
        ctx.moveTo(w.x1, w.y1);
        ctx.lineTo(w.x2, w.y2);
        ctx.stroke();
      }
      for (const [ex, ey] of [[w.x1, w.y1], [w.x2, w.y2]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ffcf54';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.arc(ex, ey, 4.6, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    // Slingshot handles
    for (let i = 0; i < (g.slingshots || []).length; i++) {
      const sl = g.slingshots[i];
      const isSel = !alignMode && selected && (selected.kind === 'slingBody' || selected.kind === 'slingCorner') && selected.index === i;
      if (isSel) {
        ctx.strokeStyle = '#38e8ff';
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(sl.ax, sl.ay);
        ctx.lineTo(sl.bx, sl.by);
        ctx.lineTo(sl.cx, sl.cy);
        ctx.closePath();
        ctx.stroke();
      }
      for (const [sx, sy] of [[sl.ax, sl.ay], [sl.bx, sl.by], [sl.cx, sl.cy]]) {
        ctx.fillStyle = isSel ? '#38e8ff' : '#ff7b47';
        ctx.strokeStyle = '#140c06';
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.arc(sx, sy, 5.4, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }

    // Multi-Select Alignment rings (1, 2, 3...)
    if (alignMode) {
      alignSelection.forEach((ref, idx) => {
        const c = getItemCenter(ref);
        if (!c) return;
        ctx.strokeStyle = '#a3e635';
        ctx.lineWidth = 2.8;
        ctx.beginPath();
        ctx.arc(c.x, c.y, c.r + 7, 0, Math.PI * 2);
        ctx.stroke();

        ctx.fillStyle = '#a3e635';
        ctx.beginPath();
        ctx.arc(c.x + c.r + 4, c.y - c.r - 2, 7.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.fillStyle = '#142605';
        ctx.font = 'bold 9px Oswald, sans-serif';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(String(idx + 1), c.x + c.r + 4, c.y - c.r - 1.5);
      });
    } else {
      // Single-selection ring around selected part
      const selItem = getSelectedItem();
      if (selItem && selected && !['wallLine', 'wallEnd', 'slingBody', 'slingCorner'].includes(selected.kind)) {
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

    if (wallStart && activeTool === 'addWall') {
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 3;
      ctx.setLineDash([6, 4]);
      ctx.beginPath();
      ctx.moveTo(wallStart.x, wallStart.y);
      ctx.lineTo(pointerPt.x, pointerPt.y);
      ctx.stroke();
      ctx.setLineDash([]);
    }

    // High Crown Info Banner (y = -30..0, sits cleanly above the playfield arch without covering table)
    const selItem = getSelectedItem();
    if (!alignMode && holdingTestBall) {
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
    } else if (!alignMode && selItem && selected) {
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
        slingCorner: '📐 SLINGSHOT'
      };
      const title = titleMap[selected.kind] || 'SELECTED';
      const ptsInfo = (selItem.points !== undefined)
        ? ` • OFF: ${selItem.points} | LIT: ${selItem.litPoints ?? selItem.points * 2}${selItem.lit ? ' (LIT!)' : ''}`
        : '';
      const desc = ITEM_DESCRIPTIONS[selected.kind] || '';

      ctx.fillStyle = 'rgba(12, 18, 28, 0.94)';
      ctx.strokeStyle = '#38e8ff';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.roundRect(10, -31, 440, 30, 6);
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#7ef4ff';
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(`${title}${ptsInfo}`, 230, -21);

      ctx.fillStyle = '#f5ebd6';
      ctx.font = '600 8px Inter, sans-serif';
      ctx.fillText(desc, 230, -9);
    }

    ctx.restore();
  }

  async function loadSavedTables(tableList = tables) {
    try {
      const resp = await fetch('/api/tables');
      if (!resp.ok) return [];
      const data = await resp.json();
      const rows = Array.isArray(data.tables) ? data.tables : [];
      const targetList = Array.isArray(tableList) ? tableList : [];

      for (const row of rows) {
        if (!row || !row.id || !row.geometry) continue;
        const savedTheme = row.geometry._customTheme || null;
        const savedHideBg = Boolean(row.geometry._hideBgArt);
        const idx = targetList.findIndex(t => t.id === row.id);
        if (idx >= 0) {
          targetList[idx].geometry = row.geometry;
          targetList[idx].hideBgArt = savedHideBg;
          targetList[idx].customTheme = savedTheme;
          if (savedTheme) {
            targetList[idx]._origTheme = targetList[idx]._origTheme || JSON.parse(JSON.stringify(targetList[idx].theme || {}));
            targetList[idx].theme = {
              ...targetList[idx]._origTheme,
              glassBg: savedTheme.glassBg,
              marqueeBg: savedTheme.marqueeBg
            };
          }
          targetList[idx]._hasSavedMod = true;
        } else {
          const base = targetList.find(t => t.id === row.baseTableId) || targetList[0];
          if (!base) continue;
          const clone = JSON.parse(JSON.stringify(base));
          clone.id = row.id;
          clone.name = row.name || 'CUSTOM TABLE';
          clone.manufacturer = 'CUSTOM SQLITE';
          clone.description = row.description || `Custom mod based on ${base.name}.`;
          clone.geometry = row.geometry;
          clone.hideBgArt = savedHideBg;
          clone.customTheme = savedTheme;
          if (savedTheme) {
            clone._origTheme = JSON.parse(JSON.stringify(base.theme || {}));
            clone.theme = {
              ...clone._origTheme,
              glassBg: savedTheme.glassBg,
              marqueeBg: savedTheme.marqueeBg
            };
          }
          clone._isCustom = true;
          clone._baseTableId = row.baseTableId || base.id;
          targetList.push(clone);
        }
      }
      if (onTablesChanged) onTablesChanged();
      return rows;
    } catch (_) {
      return [];
    }
  }

  async function saveToServer(targetId, targetName, isCustom = false) {
    const t = resolveTable();
    if (!t) return;

    const geomPayload = JSON.parse(JSON.stringify(t.geometry));
    geomPayload._hideBgArt = Boolean(t.hideBgArt);
    geomPayload._customTheme = t.customTheme ? JSON.parse(JSON.stringify(t.customTheme)) : null;
    const baseTableId = t._baseTableId || t.id;

    try {
      const resp = await fetch('/api/tables', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: targetId,
          baseTableId,
          name: targetName,
          description: isCustom ? `Custom table based on ${t.name} (SQLite).` : (t.description || ''),
          geometry: geomPayload
        })
      });
      if (!resp.ok) {
        const errData = await resp.json().catch(() => ({}));
        throw new Error(errData.error || `HTTP ${resp.status}`);
      }

      if (isCustom && Array.isArray(tables)) {
        const existingIdx = tables.findIndex(x => x.id === targetId);
        const clone = JSON.parse(JSON.stringify(t));
        clone.id = targetId;
        clone.name = targetName;
        clone.manufacturer = 'CUSTOM SQLITE';
        clone.description = `Custom table based on ${t.name} (SQLite).`;
        clone.geometry = geomPayload;
        clone.hideBgArt = Boolean(t.hideBgArt);
        clone.customTheme = geomPayload._customTheme;
        clone._isCustom = true;
        clone._baseTableId = baseTableId;
        if (existingIdx >= 0) tables[existingIdx] = clone;
        else tables.push(clone);
        if (typeof onSelectTable === 'function') onSelectTable(targetId);
      } else if (typeof onReloadTable === 'function') {
        t._hasSavedMod = true;
      }

      audio.playWinChime();
      backglass.setStatus(`💾 SAVED "${targetName}" + THEME TO PERSISTENT SQLITE!`);
      if (onTablesChanged) await onTablesChanged(targetId);
    } catch (err) {
      backglass.setStatus(`SAVE ERROR: ${err.message}`);
    }
  }

  async function resetCurrentTable() {
    const t = resolveTable();
    if (!t) return;
    try {
      await fetch(`/api/tables/${encodeURIComponent(t.id)}`, { method: 'DELETE' });
      backglass.setStatus('RESET TO FACTORY DEFAULT — RELOADING...');
      setTimeout(() => window.location.reload(), 350);
    } catch (err) {
      backglass.setStatus(`RESET ERROR: ${err.message}`);
    }
  }

  // Register global input & overlay hooks expected by input.js and renderer.js
  window.__tableEditorInput = {
    onDown: (pt) => onPointerDown(pt),
    onMove: (pt) => onPointerMove(pt),
    onUp: () => onPointerUp()
  };
  window.__tableEditorOverlay = (ctx) => drawOverlay(ctx);

  // Bind toolbar & inspector buttons
  if (toggleBtn) toggleBtn.addEventListener('click', () => toggle());
  (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      audio.playRelayClick(1.1);
      setTool(btn.dataset.edtool);
    });
  });

  // Align button & top-of-table Align Popup handlers
  if (alignBtn) {
    alignBtn.addEventListener('click', () => {
      audio.playRelayClick(1.2);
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

  if (dupBtn) dupBtn.addEventListener('click', duplicateSelected);
  if (shrinkBtn) shrinkBtn.addEventListener('click', () => resizeSelected(0.85));
  if (growBtn) growBtn.addEventListener('click', () => resizeSelected(1.18));

  if (hitPtsInput) {
    hitPtsInput.addEventListener('change', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.points = Math.max(0, parseInt(hitPtsInput.value, 10) || 0);
      syncLiveTable();
      backglass.setStatus(`SET HIT (OFF) VALUE TO ${item.points} PTS.`);
    });
  }

  if (litPtsInput) {
    litPtsInput.addEventListener('change', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.litPoints = Math.max(0, parseInt(litPtsInput.value, 10) || 0);
      syncLiveTable();
      backglass.setStatus(`SET LIT VALUE TO ${item.litPoints} PTS.`);
    });
  }

  if (toggleLitBtn) {
    toggleLitBtn.addEventListener('click', () => {
      const item = getSelectedItem();
      if (!item) return;
      item.lit = !item.lit;
      audio.playRelayClick(item.lit ? 1.25 : 0.9);
      syncLiveTable();
      backglass.setStatus(item.lit ? 'ELEMENT LIT! WILL SCORE ITS LIT VALUE.' : 'ELEMENT UNLIT.');
    });
  }

  if (labelTextInput) {
    labelTextInput.addEventListener('input', () => {
      const item = getSelectedItem();
      if (!item) return;
      if (selected?.kind === 'textItem') {
        item.text = labelTextInput.value.toUpperCase();
      } else {
        item.label = labelTextInput.value.toUpperCase();
      }
      syncLiveTable();
    });
  }

  if (genThemeBtn) {
    genThemeBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (!t) return;
      const gen = generateProceduralTheme();
      applyThemeToTable(t, gen, false);
      audio.playStarSpot();
      syncLiveTable();
      backglass.setStatus(`🎲 GENERATED "${gen.name}" PLAYFIELD + MATCHING BACKGLASS — CLICK 💾 SAVE!`);
    });
  }

  if (cycleThemeBtn) {
    cycleThemeBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (!t) return;
      themePresetIdx = (themePresetIdx + 1) % PRESET_THEMES.length;
      const preset = PRESET_THEMES[themePresetIdx];
      applyThemeToTable(t, preset.customTheme, preset.hideBgArt);
      audio.playRelayClick(1.15);
      syncLiveTable();
      backglass.setStatus(`🎨 THEME SET TO "${preset.name}" — CLICK 💾 SAVE TO KEEP!`);
    });
  }

  const saveBtn = document.getElementById('edSaveBtn');
  if (saveBtn) {
    saveBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (t) saveToServer(t.id, t.name, Boolean(t._isCustom));
    });
  }

  const saveAsBtn = document.getElementById('edSaveAsBtn');
  if (saveAsBtn && saveModal) {
    saveAsBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (saveNameInput) saveNameInput.value = `${t ? t.name : 'CUSTOM'} MOD`;
      saveModal.classList.remove('hidden');
      saveModal.classList.add('flex');
      if (saveNameInput) saveNameInput.focus();
    });
  }

  const closeSaveModal = () => {
    if (!saveModal) return;
    saveModal.classList.add('hidden');
    saveModal.classList.remove('flex');
  };
  document.getElementById('closeSaveTableBtn')?.addEventListener('click', closeSaveModal);
  document.getElementById('cancelSaveTableBtn')?.addEventListener('click', closeSaveModal);
  document.getElementById('confirmSaveTableBtn')?.addEventListener('click', () => {
    const rawName = (saveNameInput?.value || '').trim();
    if (!rawName) return;
    const slug = 'custom-' + rawName.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') + '-' + String(Date.now()).slice(-4);
    closeSaveModal();
    saveToServer(slug, rawName.toUpperCase(), true);
  });

  document.getElementById('edResetBtn')?.addEventListener('click', resetCurrentTable);
  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));

  return {
    isActive: () => active,
    toggle,
    setTool,
    loadSavedTables,
    onPointerDown,
    onPointerMove,
    onPointerUp,
    drawOverlay
  };
}
'''


# =============================================================================
# 3. PATCH PHYSICS.JS (Add rolloverStars & textItems rollover physics)
# =============================================================================
def patch_physics_js() -> None:
    """Add rolloverStars & textItems arrays, cooldowns, live rollover hits & hold-ball hits."""
    rel = "js/engine/physics.js"
    code = read_text(rel)

    if "const rolloverStars = [];" not in code:
        code = code.replace(
            "const outlanes = [];",
            "const outlanes = [];\n  const rolloverStars = [];\n  const textItems = [];",
            1,
        )

    # Clear & load inside loadTable()
    if "rolloverStars.length = 0;" not in code:
        code = code.replace(
            "outlanes.length = 0;",
            "outlanes.length = 0;\n    rolloverStars.length = 0;\n    textItems.length = 0;",
        )
        code = code.replace(
            "for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });",
            "for (const ol of (g.outlanes || [])) outlanes.push({ ...ol, flash: 0, cooldown: 0, kickReady: Boolean(ol.kickback) });\n    for (const rs of (g.rolloverStars || [])) rolloverStars.push({ ...rs, flash: 0, cooldown: 0 });\n    for (const ti of (g.textItems || [])) textItems.push({ ...ti, flash: 0, cooldown: 0 });",
        )

    # Decay flash & cooldown in update()
    if "for (const rs of rolloverStars)" not in code:
        decay_block = """    for (const rs of rolloverStars) {
      rs.flash = Math.max(0, rs.flash - dt * 3.0);
      rs.cooldown = Math.max(0, rs.cooldown - dt);
    }
    for (const ti of textItems) {
      ti.flash = Math.max(0, ti.flash - dt * 3.0);
      ti.cooldown = Math.max(0, ti.cooldown - dt);
    }"""
        code = code.replace(
            "for (const ol of outlanes) {\n      ol.flash = Math.max(0, ol.flash - dt * 3.0);\n      ol.cooldown = Math.max(0, ol.cooldown - dt);\n    }",
            "for (const ol of outlanes) {\n      ol.flash = Math.max(0, ol.flash - dt * 3.0);\n      ol.cooldown = Math.max(0, ol.cooldown - dt);\n    }\n" + decay_block,
            1,
        )

    # Hold-to-Test live touch checks for rolloverStars & textItems
    if "for (const rs of rolloverStars) {\n        if (rs.cooldown" not in code:
        hold_star_text = """      for (const rs of rolloverStars) {
        if (rs.cooldown <= 0 && Math.hypot(ball.x - rs.x, ball.y - rs.y) < (rs.r || 16) + gBallR * 0.45) {
          rs.cooldown = 0.55;
          rs.flash = 1.0;
          const pts = rs.lit ? (rs.litPoints ?? 1000) : (rs.points ?? 100);
          audio.playStarSpot();
          if (onPinballEvent && pts > 0) onPinballEvent({ type: 'rolloverStar', lit: Boolean(rs.lit), points: pts, x: rs.x, y: rs.y });
        }
      }
      for (const ti of textItems) {
        const pts = ti.lit ? (ti.litPoints ?? 0) : (ti.points ?? 0);
        if (pts > 0 && ti.cooldown <= 0) {
          const halfW = Math.max(20, (ti.text || 'TEXT').length * (ti.size || 12) * 0.34);
          const halfH = Math.max(10, (ti.size || 12) * 0.75);
          if (Math.abs(ball.x - ti.x) < halfW && Math.abs(ball.y - ti.y) < halfH) {
            ti.cooldown = 0.6;
            ti.flash = 1.0;
            audio.playStarSpot();
            if (onPinballEvent) onPinballEvent({ type: 'textHit', text: ti.text, points: pts, x: ti.x, y: ti.y });
          }
        }
      }"""
        code = code.replace(
            "      for (const p of posts) {",
            hold_star_text + "\n      for (const p of posts) {",
            1,
        )

    # Live substep rollover checks for rolloverStars & textItems
    if "// Custom Rollover Stars (off/lit score)" not in code:
        substep_star_text = """
        // Custom Rollover Stars (off/lit score)
        for (const rs of rolloverStars) {
          if (!state.tilted && rs.cooldown <= 0) {
            const dist = Math.hypot(ball.x - rs.x, ball.y - rs.y);
            if (dist < (rs.r || 16) + g.BALL_R * 0.4) {
              rs.flash = 1.0;
              rs.cooldown = 0.9;
              const pts = rs.lit ? (rs.litPoints ?? 1000) : (rs.points ?? 100);
              audio.playStarSpot();
              if (onPinballEvent && pts > 0) onPinballEvent({ type: 'rolloverStar', lit: Boolean(rs.lit), points: pts, x: rs.x, y: rs.y });
            }
          }
        }

        // Custom Text Rollover Decals (scores only if HIT/LIT > 0)
        for (const ti of textItems) {
          const pts = ti.lit ? (ti.litPoints ?? 0) : (ti.points ?? 0);
          if (!state.tilted && pts > 0 && ti.cooldown <= 0) {
            const halfW = Math.max(20, (ti.text || 'TEXT').length * (ti.size || 12) * 0.34);
            const halfH = Math.max(10, (ti.size || 12) * 0.75);
            if (Math.abs(ball.x - ti.x) < halfW && Math.abs(ball.y - ti.y) < halfH) {
              ti.flash = 1.0;
              ti.cooldown = 1.0;
              audio.playStarSpot();
              if (onPinballEvent) onPinballEvent({ type: 'textHit', text: ti.text, points: pts, x: ti.x, y: ti.y });
            }
          }
        }
"""
        code = code.replace(
            "        // Left Orbit Whirring Spinner trigger",
            substep_star_text + "\n        // Left Orbit Whirring Spinner trigger",
            1,
        )

    # Expose rolloverStars & textItems on returned physics engine object
    if "rolloverStars," not in code:
        code = code.replace(
            "outlanes,",
            "outlanes,\n    rolloverStars,\n    textItems,",
            1,
        )

    write_text(rel, code)


# =============================================================================
# 4. PATCH RENDERER.JS (Procedural Theme Renderer + Rollover Stars + Text Decals)
# =============================================================================
CUSTOM_THEME_DRAW_FN = r'''
  function drawCustomThemeArtwork(g, th) {
    const skyGrad = sctx.createLinearGradient(0, 0, 0, 210);
    skyGrad.addColorStop(0, th.skyTop || '#12082e');
    skyGrad.addColorStop(0.55, th.skyMid || '#2b1366');
    skyGrad.addColorStop(1, th.skyBot || '#8c225c');
    sctx.fillStyle = skyGrad;
    sctx.fillRect(0, 0, g.PF_W, 215);

    const bodyGrad = sctx.createLinearGradient(0, 200, 0, 704);
    bodyGrad.addColorStop(0, th.bodyTop || '#160936');
    bodyGrad.addColorStop(0.45, th.bodyMid || '#2e1163');
    bodyGrad.addColorStop(1, th.bodyBot || '#e85d75');
    sctx.fillStyle = bodyGrad;
    sctx.fillRect(0, 200, g.PF_W, 510);

    sctx.save();
    if (th.pattern === 'sunburst') {
      sctx.translate(214, 240);
      for (let i = 0; i < 22; i++) {
        sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 255, 255, 0.09)' : 'rgba(0, 0, 0, 0.14)';
        sctx.beginPath();
        sctx.moveTo(0, 0);
        sctx.arc(0, 0, 420, (i * Math.PI) / 11, ((i + 1) * Math.PI) / 11);
        sctx.closePath();
        sctx.fill();
      }
    } else if (th.pattern === 'rings') {
      for (let r = 45; r <= 340; r += 36) {
        sctx.strokeStyle = 'rgba(255, 255, 255, 0.11)';
        sctx.lineWidth = 4;
        sctx.beginPath();
        sctx.arc(214, 340, r, 0, Math.PI * 2);
        sctx.stroke();
      }
    } else if (th.pattern === 'diamonds') {
      sctx.strokeStyle = 'rgba(255, 255, 255, 0.12)';
      sctx.lineWidth = 1.6;
      for (let x = 36; x <= 400; x += 42) {
        for (let y = 80; y <= 660; y += 42) {
          sctx.beginPath();
          sctx.moveTo(x, y - 15);
          sctx.lineTo(x + 15, y);
          sctx.lineTo(x, y + 15);
          sctx.lineTo(x - 15, y);
          sctx.closePath();
          sctx.stroke();
        }
      }
    } else if (th.pattern === 'chevrons') {
      sctx.strokeStyle = 'rgba(255, 255, 255, 0.13)';
      sctx.lineWidth = 4;
      for (let y = 70; y <= 650; y += 46) {
        sctx.beginPath();
        sctx.moveTo(30, y + 26);
        sctx.lineTo(214, y);
        sctx.lineTo(398, y + 26);
        sctx.stroke();
      }
    } else {
      // Starfield
      for (let i = 0; i < 42; i++) {
        const sx = 34 + ((i * 89) % 360);
        const sy = 34 + ((i * 137) % 620);
        const sr = (i % 3 === 0) ? 5.5 : 3.2;
        sctx.fillStyle = i % 2 === 0 ? (th.accent || '#ffe588') : 'rgba(255,255,255,0.45)';
        drawStarOn(sctx, sx, sy, 5, sr, sr * 0.45);
        sctx.fill();
      }
    }
    sctx.restore();

    // Accent Ribbon Arch across mid-playfield
    sctx.save();
    sctx.fillStyle = th.ribbon || '#8f1636';
    sctx.globalAlpha = 0.72;
    sctx.beginPath();
    sctx.moveTo(20, 408);
    sctx.quadraticCurveTo(214, 442, 408, 408);
    sctx.lineTo(408, 428);
    sctx.quadraticCurveTo(214, 462, 20, 428);
    sctx.closePath();
    sctx.fill();
    sctx.globalAlpha = 1;
    sctx.strokeStyle = th.accent || '#ffe588';
    sctx.lineWidth = 1.8;
    sctx.stroke();
    sctx.restore();
  }
'''

RENDER_STARS_AND_TEXT = r'''
    // Custom Rollover Stars (like Bingo 25/10, with separate OFF and LIT point values)
    for (const rs of (physics.rolloverStars || [])) {
      const isLit = !state.tilted && Boolean(rs.lit);
      ctx.save();
      if (isLit || rs.flash > 0.05) {
        ctx.fillStyle = isLit ? 'rgba(255, 224, 92, 0.46)' : 'rgba(255, 190, 80, 0.35)';
        ctx.beginPath();
        ctx.arc(rs.x, rs.y, (rs.r || 16) + 7 + (rs.flash || 0) * 5, 0, Math.PI * 2);
        ctx.fill();
      }
      drawStarOn(ctx, rs.x, rs.y, 5, rs.r || 16, (rs.r || 16) * 0.48);
      ctx.fillStyle = rs.flash > 0.15 ? '#ffffff' : (isLit ? '#fff08a' : '#c99c45');
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = isLit ? '#ff3b2f' : '#5e2112';
      ctx.stroke();
      ctx.restore();
    }

    // Custom Playfield Text Decals (display-only when 0 pts, glows if rollover-scored)
    for (const ti of (physics.textItems || [])) {
      ctx.save();
      const sz = ti.size || 13;
      ctx.font = `bold ${sz}px Oswald, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      if (ti.flash > 0.05 || ti.lit) {
        ctx.shadowColor = '#ffe56b';
        ctx.shadowBlur = ti.flash > 0.05 ? 14 : 7;
      }
      ctx.lineWidth = 3.2;
      ctx.strokeStyle = 'rgba(18, 8, 6, 0.9)';
      ctx.strokeText(ti.text || 'TEXT', ti.x, ti.y);
      ctx.fillStyle = ti.flash > 0.1 ? '#ffffff' : (ti.lit ? '#7df9ff' : (ti.color || '#ffe588'));
      ctx.fillText(ti.text || 'TEXT', ti.x, ti.y);
      ctx.restore();
    }
'''


def patch_renderer_js() -> None:
    """Add procedural theme drawing, rolloverStars & textItems rendering to renderer.js."""
    rel = "js/engine/renderer.js"
    code = read_text(rel)

    if "function drawCustomThemeArtwork" not in code:
        code = code.replace(
            "function buildStaticCache()",
            CUSTOM_THEME_DRAW_FN.lstrip("\n") + "\n  function buildStaticCache()",
            1,
        )

    if "table.customTheme" not in code:
        code = code.replace(
            "if (table.hideBgArt) {",
            "if (table.hideBgArt) {",
            1,
        )
        # Insert customTheme branch right before customPlayfieldImg
        code = code.replace(
            "} else if (customPlayfieldImg",
            "} else if (table.customTheme) {\n      drawCustomThemeArtwork(g, table.customTheme);\n    } else if (customPlayfieldImg",
            1,
        )

    if "for (const rs of (physics.rolloverStars || []))" not in code:
        anchor = "// Dynamic Custom Labels under Elements"
        if anchor in code:
            code = code.replace(anchor, RENDER_STARS_AND_TEXT.lstrip("\n") + "\n    " + anchor, 1)
        else:
            code = code.replace(
                "if (window.__tableEditorOverlay) {",
                RENDER_STARS_AND_TEXT.lstrip("\n") + "\n    if (window.__tableEditorOverlay) {",
                1,
            )

    # Also draw moving labels under rolloverStars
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


# =============================================================================
# 5. PATCH MAIN.JS (Score handling for rolloverStar & textHit events)
# =============================================================================
def patch_main_js() -> None:
    """Handle rolloverStar and textHit scoring events in main.js."""
    rel = "js/main.js"
    code = read_text(rel)

    if "ev.type === 'rolloverStar'" not in code:
        extra_events = """  } else if (ev.type === 'rolloverStar') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, `+${ev.points.toLocaleString()}`, ev.lit ? '#7df9ff' : '#ffe875', ev.lit ? 12 : 7);
    backglass.setStatus(`${ev.lit ? 'LIT ' : ''}STAR ROLLOVER! +${ev.points.toLocaleString()} PTS`);
  } else if (ev.type === 'textHit') {
    addPinballScore(ev.points);
    if (renderer?.spawnFx && ev.x) renderer.spawnFx(ev.x, ev.y, `+${ev.points.toLocaleString()}`, '#ffe875', 6);
    backglass.setStatus(`${ev.text || 'TARGET'}! +${ev.points.toLocaleString()} PTS`);"""
        code = code.replace(
            "  } else if (ev.type === 'saucer') {",
            extra_events + "\n  } else if (ev.type === 'saucer') {",
            1,
        )

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.3.0 — Align Tool, Procedural Themes + Glass, Star & Text Items, Max 8 Drops...")
    patch_index_html()
    write_text("js/ui/tableEditor.js", TABLE_EDITOR_JS)
    patch_physics_js()
    patch_renderer_js()
    patch_main_js()

    print("\n✅ Updated to v3.3.0! Now run:")
    print('  ./Deploy.sh push "v3.3.0: Multi-select Align, Generated BG+Glass themes, Star & Text decals, max 8 drops"')


if __name__ == "__main__":
    main()