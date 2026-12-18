#!/usr/bin/env python3
"""
v3.9.32 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Eliminates the thick tan wood side slabs in 🖥️ 3D: CABINET mode by
     matching #playfieldWrapper to the exact 468x780 (0.60) canvas aspect ratio
     so renderer.js draws ZERO extra side wood — leaving ONLY the sleek ~1-inch
     built-in wooden rails — then expands the actual playfield horizontally
     with scaleX(1.38) at a 42° 3D cabinet tilt.
  2. Matches the upright glowing Backglass Headbox width 1:1 flush to the top
     of the wooden cabinet rails.
  3. Guarantees the translucent floating glass pad (#cabApronCoinPad) right in
     front of the apron docks your Coin / Bet / Extra / Collect buttons cleanly.
  4. Keeps 3D Wooden-Side Red Arcade Flipper Buttons (#cabSideFlipLeft &
     #cabSideFlipRight) bolted flush to the outer 1-inch walnut rails (shown
     only on flipper tables), hides #flipperBar in Cabinet mode, and keeps the
     ⛶ Fullscreen toggle right beside 📐 3D.
  5. Bumps version badge and asset cache-busters in www/index.html to v3.9.32.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3925.py
  python3 patch_v3925.py && ./Deploy.sh push "v3.9.32: True full-width 3D cabinet playfield (1-in wood rails) & visible apron Coin pad"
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
# 1. CSS: GENTLE 11° TILT + FULL-WIDTH 3D CABINET (ZERO EXTRA WOOD SLABS)
# =============================================================================
CABINET_3D_CSS = r'''
/* === v3.9.32 Full-Screen 3D Arcade Cabinet Mode (True Full-Width Playfield & ~1" Wood Rails) === */
section:has(#playfieldWrapper),
div:has(> #playfieldWrapper) {
  perspective: 1150px;
  perspective-origin: 50% 42%;
}

#playfieldWrapper {
  position: relative;
  transform-origin: 50% 56%;
  transition: transform 0.36s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.36s ease;
  will-change: transform;
}

/* Mode 1: Gentle Lower-Degree 3D Tilt (11° side-by-side play) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper {
  transform: rotateX(11deg) scale(0.965);
  border-radius: 14px;
  box-shadow:
    0 8px 0 #3f210f,
    0 12px 0 #241107,
    0 22px 34px rgba(0, 0, 0, 0.74);
}

/* Mode 2: FULL-SCREEN 3D ARCADE CABINET (Upright Backglass attached flush behind wide 3D playfield!) */
body.view-3d-cabinet:not(.edit-workbench-open) {
  --cab-pf-h: 43.5dvh;
  /* Exact 468/780 (0.60) native aspect ratio so renderer.js adds ZERO extra tan wood on left/right! */
  --cab-pf-w: calc(var(--cab-pf-h) * 0.60);
  /* Match Backglass width 1:1 to the horizontally-expanded playfield top seam (26.1dvh * 1.38 = 36dvh) */
  --cab-top-w: min(470px, 37.2dvh, 94vw);
  --cab-bot-w: min(740px, 96vw);
  background: radial-gradient(ellipse at 50% 24%, #1f162b 0%, #0a070f 68%, #030205 100%) !important;
  overflow: hidden !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) main,
body.view-3d-cabinet:not(.edit-workbench-open) .cabinet-grid-host,
body.view-3d-cabinet:not(.edit-workbench-open) body > div.lg\:h-screen {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  gap: 0 !important;
  padding: 4px 6px 4px !important;
  height: 100dvh !important;
  max-height: 100dvh !important;
  overflow: hidden !important;
}

/* Upright Glowing Backglass Headbox standing behind the top arch (flush 1:1 width match) */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel {
  flex: 0 0 auto !important;
  width: var(--cab-top-w) !important;
  max-width: var(--cab-top-w) !important;
  height: auto !important;
  max-height: 41dvh !important;
  min-height: 0 !important;
  padding: 4px 6px !important;
  gap: 2px !important;
  overflow: hidden !important;
  border-radius: 10px 10px 2px 2px !important;
  box-shadow: 0 10px 28px rgba(0, 0, 0, 0.85), inset 0 0 18px rgba(255, 210, 95, 0.16) !important;
  z-index: 25 !important;
}

/* Keep the full bottom of the Backglass (GAMES / BALLS / WON) cleanly visible with zero scrollbar */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .marquee-header {
  padding: 2px 6px !important;
  margin-bottom: 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #tableTitle {
  font-size: 1.0rem !important;
  line-height: 1.0 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-card-sizer {
  max-width: clamp(132px, 19dvh, 180px) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-cell {
  font-size: 0.76rem !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion {
  min-height: 23px !important;
  padding: 1px 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-mult {
  font-size: 8px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p5 {
  font-size: 9px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p4,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p3 {
  font-size: 7.5px !important;
  line-height: 1.0 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoShowtimePanel {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoFeatureRow,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoExtraStrip {
  margin-top: 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusBar,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusText,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusDisplay,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #statusLine {
  height: 16px !important;
  min-height: 16px !important;
  max-height: 16px !important;
  line-height: 15px !important;
  font-size: 9.5px !important;
}

/* Playfield Cabinet Host: deep 3D perspective so bottom flares wide toward the player */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas),
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #playfieldWrapper) {
  flex: 1 1 auto !important;
  width: 100% !important;
  min-height: 0 !important;
  padding: 0 !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  perspective: 66dvh !important;
  perspective-origin: 50% 0% !important;
  overflow: visible !important;
  position: relative !important;
}

/* Exact native 0.60 canvas ratio + scaleX(1.38) = wide playfield with ONLY sleek ~1-inch wood rails! */
body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper {
  flex: 0 0 var(--cab-pf-h) !important;
  height: var(--cab-pf-h) !important;
  min-height: 0 !important;
  width: var(--cab-pf-w) !important;
  max-width: var(--cab-pf-w) !important;
  overflow: visible !important;
  background: #2b1307 !important;
  border-left: 2px solid #2b1307 !important;
  border-right: 2px solid #2b1307 !important;
  transform-origin: 50% 0% !important;
  transform: rotateX(42deg) scaleX(1.38) !important;
  border-radius: 3px 3px 14px 14px;
  box-shadow:
    0 14px 0 #472511,
    0 19px 0 #261207,
    0 34px 52px rgba(0, 0, 0, 0.92);
}

/* Hide the top red flipper bar over the apron in 3D Cabinet mode (use wooden-side buttons or Z / /) */
body.view-3d-cabinet:not(.edit-workbench-open) #flipperBar {
  display: none !important;
}

/* Translucent Floating Glass Pad in front of the apron for Coin / Bet / Extra / Collect */
#cabApronCoinPad {
  display: none;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad {
  display: flex !important;
  align-items: center !important;
  justify-content: center !important;
  position: fixed !important;
  left: 50% !important;
  bottom: 44px !important;
  transform: translateX(-50%) !important;
  width: min(560px, 94vw) !important;
  min-height: 32px !important;
  z-index: 55 !important;
  padding: 4px 8px !important;
  border-radius: 10px !important;
  background: rgba(14, 10, 22, 0.62) !important;
  border: 1px solid rgba(255, 224, 132, 0.42) !important;
  backdrop-filter: blur(6px) !important;
  -webkit-backdrop-filter: blur(6px) !important;
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.62) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad > div {
  position: static !important;
  width: 100% !important;
  margin: 0 !important;
  padding: 0 !important;
  background: transparent !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabApronCoinPad button {
  padding-top: 4px !important;
  padding-bottom: 4px !important;
  font-size: 10.5px !important;
}

/* Pinned Wide Front Lockbar Control Deck at bottom edge (L/R Nudge, A-B-C-D / Line 1-2-3, Pull & Launch) */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldCanvas) > div:not(#playfieldWrapper):not(#tableEditorBar):not(#flipperBar) {
  position: fixed !important;
  left: 50% !important;
  bottom: 4px !important;
  transform: translateX(-50%) !important;
  width: var(--cab-bot-w) !important;
  max-width: 96vw !important;
  z-index: 50 !important;
  margin: 0 !important;
  padding: 4px 8px !important;
  border-radius: 10px !important;
  background: rgba(18, 12, 10, 0.92) !important;
  border: 1px solid rgba(245, 196, 82, 0.45) !important;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.78) !important;
}

/* 3D Wooden-Side Red Arcade Flipper Buttons (shown ONLY in Cabinet mode on flipper tables) */
.cab-side-flip-btn {
  display: none;
  position: absolute;
  bottom: 13%;
  width: 13px;
  height: 44px;
  z-index: 30;
  padding: 0;
  cursor: pointer;
  border: 2px solid #2b1307;
  background: linear-gradient(180deg, #ff6b57 0%, #d92323 52%, #7d0c0c 100%);
  box-shadow:
    inset 0 2px 3px rgba(255, 235, 210, 0.65),
    0 5px 10px rgba(0, 0, 0, 0.78);
  transition: transform 0.06s ease, filter 0.06s ease;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
}
#cabSideFlipLeft {
  left: -13px;
  border-radius: 7px 2px 2px 7px;
}
#cabSideFlipRight {
  right: -13px;
  border-radius: 2px 7px 7px 2px;
}
body.view-3d-cabinet.has-flippers-cab:not(.edit-workbench-open) .cab-side-flip-btn {
  display: block;
}
#cabSideFlipLeft.pressed {
  transform: translateX(3px) scaleX(0.76);
  filter: brightness(1.22);
}
#cabSideFlipRight.pressed {
  transform: translateX(-3px) scaleX(0.76);
  filter: brightness(1.22);
}

/* Tempered-glass reflection sheen while in 3D view (pure GPU CSS) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper::after,
body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper::after {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: inherit;
  pointer-events: none;
  z-index: 15;
  background: linear-gradient(
    122deg,
    rgba(255, 255, 255, 0.11) 0%,
    rgba(255, 255, 255, 0.03) 22%,
    rgba(255, 255, 255, 0) 40%,
    rgba(255, 255, 255, 0.04) 62%,
    rgba(255, 255, 255, 0) 76%
  );
  box-shadow: inset 0 1px 0 rgba(255, 245, 215, 0.28);
}

/* Always flatten to exact 2D & hide 3D/Fullscreen controls inside 🛠️ EDIT Mode */
body.edit-workbench-open #playfieldWrapper {
  transform: none !important;
  box-shadow: none !important;
}
body.edit-workbench-open #btnToggle3DView,
body.edit-workbench-open #btnToggleFullscreen,
body.edit-workbench-open .cab-side-flip-btn,
body.edit-workbench-open #cabApronCoinPad {
  display: none !important;
}
'''


def patch_cabinet_css() -> None:
    """Install/refresh v3.9.32 3D Cabinet CSS in www/css/cabinet.css."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    # Cleanly strip any prior v3.9.24..v3.9.32 3D view CSS block before appending
    for marker in [
        "/* === v3.9.32 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.31 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.30 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.29 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.28 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.27 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.26 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.25 Full-Screen 3D Arcade Cabinet Mode",
        "/* === v3.9.24 GPU Fake-3D Tilted Pinball Cabinet View === */",
    ]:
        if marker in css:
            css = css[:css.index(marker)].rstrip()

    css = css.rstrip() + "\n\n" + CABINET_3D_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Updated v3.9.32 Full-Screen 3D Cabinet CSS in cabinet.css")


# =============================================================================
# 2. HTML + SELF-CONTAINED 3D CABINET, SIDE FLIPPERS, COIN PAD & FULLSCREEN JS
# =============================================================================
VIEW_3D_SCRIPT_HTML = r'''
  <!-- v3.9.32 Persistent 3D Tilt / Full-Screen 3D Cabinet / Side Flippers / Apron Coin Pad Script -->
  <script id="view3dToggleScript">
    (function () {
      const STORAGE_KEY = 'bingoPinball_view3d_v2';
      const MODES = [
        { id: 'off',     label: '📐 3D: OFF',     cls: null },
        { id: 'tilt',    label: '📐 3D: TILT',    cls: 'view-3d-tilt' },
        { id: 'cabinet', label: '🖥️ 3D: CABINET', cls: 'view-3d-cabinet' }
      ];

      let coinOrigParent = null;
      let coinOrigNext = null;

      function getCoinActionRow() {
        return document.getElementById('bottomActionRow')
          || document.getElementById('btnStartGame')?.parentElement
          || document.getElementById('btnInsertCoin')?.parentElement
          || null;
      }

      function syncCoinPadDock() {
        const coinRow = getCoinActionRow();
        const pad = document.getElementById('cabApronCoinPad');
        if (!coinRow || !pad) return;
        const inCabinet = document.body.classList.contains('view-3d-cabinet')
          && !document.body.classList.contains('edit-workbench-open');

        if (inCabinet) {
          if (!coinOrigParent && coinRow.parentElement !== pad) {
            coinOrigParent = coinRow.parentElement;
            coinOrigNext = coinRow.nextSibling;
          }
          if (coinRow.parentElement !== pad) {
            pad.appendChild(coinRow);
          }
        } else if (coinOrigParent && coinRow.parentElement !== coinOrigParent) {
          if (coinOrigNext && coinOrigNext.parentElement === coinOrigParent) {
            coinOrigParent.insertBefore(coinRow, coinOrigNext);
          } else {
            coinOrigParent.appendChild(coinRow);
          }
        }
      }

      function syncFlipperPresence() {
        const flipBar = document.getElementById('flipperBar');
        const hasFlippers = Boolean(flipBar && !flipBar.classList.contains('hidden'));
        document.body.classList.toggle('has-flippers-cab', hasFlippers);
      }

      function triggerLayoutResize() {
        requestAnimationFrame(() => window.dispatchEvent(new Event('resize')));
        setTimeout(() => window.dispatchEvent(new Event('resize')), 120);
      }

      function applyMode(modeId) {
        const idx = MODES.findIndex(m => m.id === modeId);
        const active = MODES[idx >= 0 ? idx : 0];
        document.body.classList.remove('view-3d-tilt', 'view-3d-deep', 'view-3d-cabinet');
        if (active.cls) document.body.classList.add(active.cls);

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.textContent = active.label;
          btn.classList.toggle('from-fuchsia-200', active.id === 'cabinet');
          btn.classList.toggle('to-purple-400', active.id === 'cabinet');
          btn.classList.toggle('from-cyan-200', active.id === 'tilt');
          btn.classList.toggle('to-cyan-400', active.id === 'tilt');
          btn.classList.toggle('from-amber-100', active.id === 'off');
          btn.classList.toggle('to-amber-300', active.id === 'off');
        }

        syncFlipperPresence();
        syncCoinPadDock();
        triggerLayoutResize();
        try { localStorage.setItem(STORAGE_KEY, active.id); } catch (_) {}
        return active.id;
      }

      function bindSideFlipperButton(sideBtnId, realBtnId, keyCodes) {
        const sideBtn = document.getElementById(sideBtnId);
        const realBtn = document.getElementById(realBtnId);
        if (!sideBtn || !realBtn) return;

        const forwardEvent = (type) => {
          realBtn.dispatchEvent(new PointerEvent(type, {
            bubbles: true,
            cancelable: true,
            pointerId: 1,
            pointerType: 'mouse',
            buttons: type === 'pointerdown' ? 1 : 0
          }));
        };

        const press = (e) => {
          e.preventDefault();
          e.stopPropagation();
          sideBtn.classList.add('pressed');
          forwardEvent('pointerdown');
        };
        const release = (e) => {
          if (e) e.stopPropagation();
          if (!sideBtn.classList.contains('pressed')) return;
          sideBtn.classList.remove('pressed');
          forwardEvent('pointerup');
        };

        sideBtn.addEventListener('pointerdown', press);
        sideBtn.addEventListener('pointerup', release);
        sideBtn.addEventListener('pointerleave', release);
        sideBtn.addEventListener('pointercancel', release);
        sideBtn.addEventListener('contextmenu', (e) => e.preventDefault());
        window.addEventListener('pointerup', release);
        window.addEventListener('blur', release);

        // Mirror physical keyboard flipper holds onto the 3D wooden-side buttons
        window.addEventListener('keydown', (e) => {
          if (keyCodes.includes(e.code)) sideBtn.classList.add('pressed');
        }, true);
        window.addEventListener('keyup', (e) => {
          if (keyCodes.includes(e.code) || e.key === 'Shift') sideBtn.classList.remove('pressed');
        }, true);
      }

      function initView3D() {
        let current = 'off';
        try { current = localStorage.getItem(STORAGE_KEY) || 'off'; } catch (_) {}
        current = applyMode(current);

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            const curIdx = MODES.findIndex(m => m.id === current);
            const next = MODES[(curIdx + 1) % MODES.length];
            current = applyMode(next.id);
          });
        }

        const fsBtn = document.getElementById('btnToggleFullscreen');
        if (fsBtn) {
          fsBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();
            try {
              if (!document.fullscreenElement) {
                await document.documentElement.requestFullscreen();
              } else {
                await document.exitFullscreen();
              }
            } catch (_) {}
          });
          document.addEventListener('fullscreenchange', () => {
            fsBtn.textContent = document.fullscreenElement ? '🗗' : '⛶';
            triggerLayoutResize();
          });
        }

        bindSideFlipperButton('cabSideFlipLeft', 'btnFlipLeft', ['KeyZ', 'ShiftLeft']);
        bindSideFlipperButton('cabSideFlipRight', 'btnFlipRight', ['Slash', 'ShiftRight']);

        // Watch body class (Edit Mode toggle) & #flipperBar class (Bingo vs Pinball switch)
        const bodyObs = new MutationObserver(() => {
          syncCoinPadDock();
          syncFlipperPresence();
        });
        bodyObs.observe(document.body, { attributes: true, attributeFilter: ['class'] });

        const flipBar = document.getElementById('flipperBar');
        if (flipBar) {
          const flipObs = new MutationObserver(syncFlipperPresence);
          flipObs.observe(flipBar, { attributes: true, attributeFilter: ['class'] });
        }
      }

      if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initView3D);
      } else {
        initView3D();
      }
    })();
  </script>
'''


def patch_index_html() -> None:
    """Bump to v3.9.32, add ⛶ Fullscreen, 3D side flipper buttons, translucent Coin pad & script."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.32", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.32", html)

    # 1. Ensure #btnToggle3DView exists
    if 'id="btnToggle3DView"' not in html:
        btn_3d = (
            '\n        <button type="button" id="btnToggle3DView" title="Toggle 3D View (OFF / TILT 11° / FULL-SCREEN 3D CABINET)"\n'
            '          class="absolute top-2 left-2 z-20 px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 '
            'text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 '
            'shadow-md hover:brightness-105 active:translate-y-px">\n'
            '          📐 3D: OFF\n'
            '        </button>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + btn_3d, 1)
            print("  [OK] Added #btnToggle3DView button to index.html")
        else:
            print("  [ERROR] Could not locate #playfieldCanvas in index.html", file=sys.stderr)
            sys.exit(1)

    # 2. Ensure compact ⛶ Fullscreen button exists right beside #btnToggle3DView
    if 'id="btnToggleFullscreen"' not in html:
        fs_btn = (
            '\n        <button type="button" id="btnToggleFullscreen" title="Toggle Browser Fullscreen"\n'
            '          class="absolute top-2 left-[106px] z-20 px-1.5 py-1 rounded-md bg-stone-900/85 '
            'text-amber-200 font-bold text-[10px] sm:text-[11px] border border-amber-400/50 '
            'shadow-md hover:brightness-125 active:translate-y-px">\n'
            '          ⛶\n'
            '        </button>'
        )
        idx_3d = html.find('id="btnToggle3DView"')
        end_3d = html.find("</button>", idx_3d)
        if end_3d != -1:
            insert_at = end_3d + len("</button>")
            html = html[:insert_at] + fs_btn + html[insert_at:]
            print("  [OK] Added ⛶ Fullscreen button right beside 📐 3D in index.html")

    # 3. Ensure 3D wooden-side red arcade flipper buttons exist inside #playfieldWrapper
    if 'id="cabSideFlipLeft"' not in html:
        side_btns = (
            '\n        <button type="button" id="cabSideFlipLeft" class="cab-side-flip-btn" title="Left Flipper (Z / Left Shift)" aria-label="Left Flipper"></button>'
            '\n        <button type="button" id="cabSideFlipRight" class="cab-side-flip-btn" title="Right Flipper (/ / Right Shift)" aria-label="Right Flipper"></button>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + side_btns, 1)
            print("  [OK] Added 3D wooden-side flipper buttons (#cabSideFlipLeft / #cabSideFlipRight) in index.html")

    # 4. Ensure translucent floating apron Coin/Bet pad (#cabApronCoinPad) exists in <body>
    if 'id="cabApronCoinPad"' not in html:
        pad_html = '\n  <div id="cabApronCoinPad" aria-label="Cabinet Coin & Bet Pad"></div>\n'
        if "</body>" in html:
            html = html.replace("</body>", pad_html + "</body>", 1)
            print("  [OK] Added #cabApronCoinPad translucent front apron Coin/Bet pad to index.html")

    # 5. Inject/refresh #view3dToggleScript cleanly before </body>
    html = re.sub(
        r'\s*(?:<!--[^>]*view3dToggleScript[^>]*-->\s*)?(?:<!--[^>]*3D[^>]*Script[^>]*-->\s*)?(?:<!--[^>]*Tilted Table View Toggle[^>]*-->\s*)?<script id="view3dToggleScript">[\s\S]*?</script>\s*',
        "\n",
        html,
    )
    if "</body>" in html:
        html = html.replace("</body>", VIEW_3D_SCRIPT_HTML.rstrip() + "\n</body>", 1)
        print("  [OK] Refreshed #view3dToggleScript in index.html")
    else:
        print("  [ERROR] Could not locate </body> in index.html", file=sys.stderr)
        sys.exit(1)

    write_text("index.html", html)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.32 — True Full-Width 3D Cabinet Playfield (Zero Extra Wood) & Apron Coin Pad...")
    patch_cabinet_css()
    patch_index_html()

    print("\n✅ Updated to v3.9.32! Now run:")
    print('  ./Deploy.sh push "v3.9.32: True full-width 3D cabinet playfield (1-in wood rails) & visible apron Coin pad"')


if __name__ == "__main__":
    main()