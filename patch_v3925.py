#!/usr/bin/env python3
"""
v3.9.25 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never touches SQLite or shared_tables.json):
  1. Upgrades the 📐 3D VIEW toggle into 3 crisp, GPU-accelerated modes:
       - 📐 3D: OFF     (classic side-by-side 2D)
       - 📐 3D: TILT    (gentle 11° side-by-side 3D tilt)
       - 🖥️ 3D: CABINET (full-screen vertical arcade cabinet: upright glowing
                         Backglass attached behind the top arch, with the
                         playfield hinged seamlessly underneath at a comfortable
                         17° 3D slope!)
  2. Adds a compact ⛶ Fullscreen toggle button right next to 📐 3D so you can
     go true edge-to-edge browser fullscreen on desktop/Mac in one click.
  3. Automatically triggers canvas & backglass resize on mode switch and
     flattens cleanly back to 2D whenever 🛠️ EDIT Mode is open.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.25.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3925.py
  python3 patch_v3925.py && ./Deploy.sh push "v3.9.25: Add Full-Screen 3D Cabinet view with attached Backglass & Fullscreen button"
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
# 1. CSS: GENTLE 11° TILT + FULL-SCREEN 3D CABINET VIEW (BACKGLASS + SLOPED TABLE)
# =============================================================================
CABINET_3D_CSS = r'''
/* === v3.9.25 GPU Fake-3D View & Full-Screen 3D Cabinet Mode (Attached Backglass) === */
section:has(#playfieldWrapper),
div:has(> #playfieldWrapper) {
  perspective: 1150px;
  perspective-origin: 50% 42%;
}

#playfieldWrapper {
  position: relative;
  transform-origin: 50% 56%;
  transition: transform 0.34s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.34s ease;
  will-change: transform;
}

/* Mode 1: Gentle Lower-Degree Side-by-Side 3D Tilt (11° — super natural & easy to aim) */
body.view-3d-tilt:not(.edit-workbench-open) #playfieldWrapper {
  transform: rotateX(11deg) scale(0.965);
  border-radius: 14px;
  box-shadow:
    0 8px 0 #3f210f,
    0 12px 0 #241107,
    0 22px 34px rgba(0, 0, 0, 0.75);
}

/* Mode 2: FULL-SCREEN 3D ARCADE CABINET (Upright Backglass attached behind sloped playfield!) */
body.view-3d-cabinet:not(.edit-workbench-open) {
  --cab-top-w: min(440px, 41dvh, 92vw);
  --cab-pf-w: min(340px, 28.8dvh, 88vw);
  --cab-bot-w: min(720px, 98vw);
  background: radial-gradient(ellipse at 50% 24%, #1f162b 0%, #0a070f 68%, #030205 100%) !important;
  overflow: hidden !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) main,
body.view-3d-cabinet:not(.edit-workbench-open) .cabinet-grid-host,
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #backglassPanel) {
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  justify-content: flex-start !important;
  width: 100vw !important;
  max-width: 100vw !important;
  height: 100dvh !important;
  max-height: 100dvh !important;
  padding: 4px 8px 6px !important;
  gap: 0 !important;
  overflow: hidden !important;
}

/* Upright Backglass Headbox standing directly behind the top arch — exact 1:1 width with wood cabinet! */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel {
  width: var(--cab-top-w) !important;
  max-width: var(--cab-top-w) !important;
  height: auto !important;
  min-height: 0 !important;
  max-height: 34dvh !important;
  flex: 0 0 auto !important;
  padding: 5px 8px 6px !important;
  gap: 2px !important;
  z-index: 25 !important;
  border-radius: 12px 12px 3px 3px !important;
  border-bottom: 4px solid #3a1f0e !important;
  box-shadow:
    0 10px 26px rgba(0, 0, 0, 0.85),
    0 0 32px rgba(255, 198, 72, 0.16) !important;
  overflow-y: auto !important;
  overflow-x: hidden !important;
  scrollbar-width: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel::-webkit-scrollbar {
  display: none !important;
}

/* Compact headbox internals so Marquee + Bingo/Score Reels + Games/Balls/Won fit 100% cleanly */
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .marquee-header {
  padding: 3px 8px !important;
  margin-bottom: 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #tableTitle {
  font-size: 1.05rem !important;
  line-height: 1.05 !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-card-sizer {
  max-width: clamp(128px, 19dvh, 180px) !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .bingo-cell {
  font-size: 0.78rem !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion {
  min-height: 24px !important;
  padding: 1px 3px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-mult {
  font-size: 8px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p5 {
  font-size: 9px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p4,
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel .odds-medallion .odds-p3 {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoShowtimePanel {
  display: none !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoFeatureRow {
  margin-top: 2px !important;
  gap: 3px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bingoExtraStrip {
  margin-top: 2px !important;
  padding: 1px 3px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bottomActionRow {
  margin-top: 2px !important;
  padding-top: 2px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #backglassPanel #bottomActionRow button {
  padding-top: 3px !important;
  padding-bottom: 3px !important;
  font-size: 10px !important;
}

/* Sloped 3D Playfield Section hinged directly beneath the Backglass Headbox */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper),
body.view-3d-cabinet:not(.edit-workbench-open) div:has(> #playfieldWrapper) {
  width: var(--cab-bot-w) !important;
  max-width: var(--cab-bot-w) !important;
  flex: 1 1 auto !important;
  min-height: 0 !important;
  position: relative !important;
  display: flex !important;
  flex-direction: column !important;
  align-items: center !important;
  padding: 0 !important;
  margin-top: -2px !important;
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  perspective: 66dvh !important;
  perspective-origin: 50% 0% !important;
}

/* Hinged at Backglass seam, tilted 42° so playfield expands close to sleek ~1.5" wood rails & flares 1.76x! */
body.view-3d-cabinet:not(.edit-workbench-open) #playfieldWrapper {
  flex: 0 0 42.5dvh !important;
  height: 42.5dvh !important;
  min-height: 0 !important;
  width: var(--cab-pf-w) !important;
  max-width: var(--cab-pf-w) !important;
  overflow: visible !important;
  background: linear-gradient(90deg, #572d13 0%, #874c23 4%, #3d1e0c 10%, #2a1408 50%, #3d1e0c 90%, #874c23 96%, #572d13 100%) !important;
  border-left: 3px solid #2b1307 !important;
  border-right: 3px solid #2b1307 !important;
  transform-origin: 50% 0% !important;
  transform: rotateX(42deg) !important;
  border-radius: 3px 3px 16px 16px;
  box-shadow:
    0 14px 0 #472511,
    0 19px 0 #261207,
    0 34px 52px rgba(0, 0, 0, 0.92);
}

/* Hide the floating red LEFT FLIP / RIGHT FLIP bar on top of the playfield in 3D Cabinet mode */
body.view-3d-cabinet:not(.edit-workbench-open) #flipperBar {
  display: none !important;
}

/* v3.9.26 Authentic Wooden-Side Mounted Arcade Flipper Buttons (shown ONLY on tables with flippers!) */
.cab-side-flip-btn {
  display: none;
  position: absolute;
  bottom: 14%;
  width: 24px;
  height: 54px;
  z-index: 35;
  padding: 0;
  cursor: pointer;
  touch-action: none;
  user-select: none;
  -webkit-user-select: none;
  -webkit-touch-callout: none;
  background: linear-gradient(180deg, #6e3b1b 0%, #4a240e 52%, #2e1507 100%);
  border: 2px solid #261106;
  box-shadow: 0 6px 14px rgba(0, 0, 0, 0.78), inset 0 1px 0 rgba(255, 214, 150, 0.35);
  transition: transform 0.06s ease, box-shadow 0.06s ease, filter 0.06s ease;
}

body.view-3d-cabinet.has-table-flippers:not(.edit-workbench-open) .cab-side-flip-btn {
  display: flex;
  align-items: center;
  justify-content: center;
}

#cabSideFlipLeft {
  left: -24px;
  border-radius: 10px 2px 2px 10px;
  border-right: none;
}

#cabSideFlipRight {
  right: -24px;
  border-radius: 2px 10px 10px 2px;
  border-left: none;
}

/* Chrome bezel + glossy red Bally dome plunger button protruding from the wood rail */
.cab-side-flip-btn::before {
  content: "";
  width: 14px;
  height: 36px;
  border-radius: 9999px;
  background: radial-gradient(circle at 38% 32%, #ff9b8a 0%, #e0241b 48%, #7a0a07 100%);
  border: 2px solid #cbd5e1;
  box-shadow: inset 0 2px 4px rgba(255, 255, 255, 0.5), 0 0 8px rgba(224, 36, 27, 0.55);
  transition: transform 0.06s ease, filter 0.06s ease;
}
#cabSideFlipLeft.pressed {
  transform: translateX(4px);
  filter: brightness(1.22);
}
#cabSideFlipRight.pressed {
  transform: translateX(-4px);
  filter: brightness(1.22);
}

/* v3.9.28 Translucent Apron Front Pad for Coin, Bet, Extra Ball & Collect Win in 3D Cabinet Mode */
#cabFrontApronPad {
  display: none;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabFrontApronPad {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  width: min(560px, 94vw);
  max-width: 96vw;
  position: fixed;
  left: 50%;
  transform: translateX(-50%);
  bottom: 44px;
  z-index: 45;
  padding: 4px 8px;
  border-radius: 10px;
  background: linear-gradient(180deg, rgba(16, 12, 22, 0.56) 0%, rgba(10, 8, 16, 0.78) 100%);
  backdrop-filter: blur(8px);
  -webkit-backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 214, 112, 0.42);
  box-shadow: 0 6px 20px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 240, 190, 0.22);
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabFrontApronPad #bottomActionRow {
  position: static !important;
  margin-top: 0 !important;
  padding: 0 !important;
  background: transparent !important;
  gap: 6px !important;
}
body.view-3d-cabinet:not(.edit-workbench-open) #cabFrontApronPad #bottomActionRow button {
  padding-top: 5px !important;
  padding-bottom: 5px !important;
  font-size: 11px !important;
}

/* Translucent front lockbar control deck below the flared bottom: room for A-B-C-D, Line 1-2-3 & Pull */
body.view-3d-cabinet:not(.edit-workbench-open) section:has(#playfieldWrapper) > div:not(#playfieldWrapper):not(#cabFrontApronPad) {
  width: var(--cab-bot-w) !important;
  max-width: var(--cab-bot-w) !important;
  flex-shrink: 0 !important;
  position: relative;
  z-index: 35;
  margin-top: auto !important;
  padding: 4px 10px !important;
  border-radius: 10px !important;
  background: linear-gradient(180deg, rgba(36, 20, 10, 0.76) 0%, rgba(16, 9, 5, 0.88) 100%) !important;
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
  border: 1px solid rgba(227, 184, 89, 0.45) !important;
  box-shadow: 0 8px 20px rgba(0, 0, 0, 0.75), inset 0 1px 0 rgba(255, 224, 140, 0.25) !important;
  overflow: visible !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) #magicLinesControls,
body.view-3d-cabinet:not(.edit-workbench-open) #magicSquaresControls {
  gap: 6px !important;
}

body.view-3d-cabinet:not(.edit-workbench-open) #magicLinesControls button,
body.view-3d-cabinet:not(.edit-workbench-open) #magicSquaresControls button {
  padding-left: 8px !important;
  padding-right: 8px !important;
  font-size: 11px !important;
}

/* Tempered-glass diagonal reflection sheen across playfield in both 3D modes (pure CSS, zero CPU) */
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

/* Always flatten cleanly back to 2D & hide 3D/Fullscreen buttons while inside 🛠️ EDIT Mode */
body.edit-workbench-open #playfieldWrapper {
  transform: none !important;
  box-shadow: none !important;
}
body.edit-workbench-open #btnToggle3DView,
body.edit-workbench-open #btnToggleFullscreen {
  display: none !important;
}
'''


def patch_cabinet_css() -> None:
    """Replace v3.9.24 3D CSS with v3.9.25 Gentle Tilt + Full-Screen 3D Cabinet View CSS."""
    rel = "css/cabinet.css"
    css = read_text(rel)

    for marker in [
        "/* === v3.9.25 GPU Fake-3D View & Full-Screen 3D Cabinet Mode (Attached Backglass) === */",
        "/* === v3.9.24 GPU Fake-3D Tilted Pinball Cabinet View === */",
    ]:
        if marker in css:
            css = css[:css.index(marker)].rstrip()

    css = css.rstrip() + "\n\n" + CABINET_3D_CSS.lstrip("\n")
    write_text(rel, css)
    print("  [OK] Installed Gentle 11° Tilt & Full-Screen 3D Cabinet View CSS in cabinet.css")


# =============================================================================
# 2. HTML: UPGRADE 📐 3D TOGGLE (OFF / TILT / CABINET) + ⛶ FULLSCREEN BUTTON
# =============================================================================
VIEW_3D_CABINET_SCRIPT_HTML = r'''
  <!-- v3.9.25 Persistent 3D Tilt, Full-Screen 3D Cabinet View & Fullscreen Toggle -->
  <script id="view3dToggleScript">
    (function () {
      const STORAGE_KEY = 'bingoPinball_view3d_v1';
      const MODES = [
        { id: 'off',     label: '📐 3D: OFF',     cls: null },
        { id: 'tilt',    label: '📐 3D: TILT',    cls: 'view-3d-tilt' },
        { id: 'cabinet', label: '🖥️ 3D: CABINET', cls: 'view-3d-cabinet' }
      ];

      function triggerLayoutResize() {
        window.dispatchEvent(new Event('resize'));
        setTimeout(() => window.dispatchEvent(new Event('resize')), 60);
        setTimeout(() => window.dispatchEvent(new Event('resize')), 380);
      }

      // v3.9.28 Dock #bottomActionRow (Coin / Bet / Extra / Collect) into translucent front apron pad in 3D Cabinet Mode
      let origActionParent = null;
      let origActionNext = null;
      function syncApronCoinPad(isCabinetMode) {
        const actionRow = document.getElementById('bottomActionRow');
        const pfWrap = document.getElementById('playfieldWrapper');
        if (!actionRow || !pfWrap || !pfWrap.parentElement) return;
        const pfSection = pfWrap.parentElement;

        let pad = document.getElementById('cabFrontApronPad');
        if (!pad) {
          pad = document.createElement('div');
          pad.id = 'cabFrontApronPad';
          pfSection.insertBefore(pad, pfWrap.nextSibling);
        }

        const shouldDock = Boolean(isCabinetMode) && !document.body.classList.contains('edit-workbench-open');
        if (shouldDock) {
          if (!origActionParent && actionRow.parentElement !== pad) {
            origActionParent = actionRow.parentElement;
            origActionNext = actionRow.nextSibling;
          }
          if (actionRow.parentElement !== pad) {
            pad.appendChild(actionRow);
          }
        } else if (origActionParent && actionRow.parentElement === pad) {
          if (origActionNext && origActionNext.parentElement === origActionParent) {
            origActionParent.insertBefore(actionRow, origActionNext);
          } else {
            origActionParent.appendChild(actionRow);
          }
        }
      }

      function applyMode(modeId, shouldResize = false) {
        const mappedId = modeId === 'deep' ? 'cabinet' : modeId;
        const idx = MODES.findIndex(m => m.id === mappedId);
        const active = MODES[idx >= 0 ? idx : 0];
        document.body.classList.remove('view-3d-tilt', 'view-3d-deep', 'view-3d-cabinet');
        if (active.cls) document.body.classList.add(active.cls);
        syncApronCoinPad(active.id === 'cabinet');

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.textContent = active.label;
          btn.classList.toggle('from-cyan-200', active.id === 'tilt');
          btn.classList.toggle('to-cyan-400', active.id === 'tilt');
          btn.classList.toggle('from-fuchsia-200', active.id === 'cabinet');
          btn.classList.toggle('to-fuchsia-400', active.id === 'cabinet');
          btn.classList.toggle('from-amber-100', active.id === 'off');
          btn.classList.toggle('to-amber-300', active.id === 'off');
        }
        try { localStorage.setItem(STORAGE_KEY, active.id); } catch (_) {}
        if (shouldResize) triggerLayoutResize();
        return active.id;
      }

      function updateFullscreenBtn() {
        const fsBtn = document.getElementById('btnToggleFullscreen');
        if (!fsBtn) return;
        const isFs = Boolean(document.fullscreenElement || document.webkitFullscreenElement);
        fsBtn.textContent = isFs ? '✕ FS' : '⛶';
        fsBtn.title = isFs ? 'Exit Fullscreen (Esc)' : 'Enter Fullscreen Mode';
      }

      function initView3D() {
        let current = 'off';
        try { current = localStorage.getItem(STORAGE_KEY) || 'off'; } catch (_) {}
        current = applyMode(current, true);

        // v3.9.26 Wire 3D wooden-side flipper buttons to main flippers & sync with keyboard presses
        const sidePairs = [
          { sideId: 'cabSideFlipLeft',  targetId: 'btnFlipLeft',  codes: new Set(['ShiftLeft', 'KeyZ']) },
          { sideId: 'cabSideFlipRight', targetId: 'btnFlipRight', codes: new Set(['ShiftRight', 'Slash']) }
        ];
        sidePairs.forEach(({ sideId, targetId, codes }) => {
          const sBtn = document.getElementById(sideId);
          if (!sBtn) return;
          const forward = (evType, pressed) => {
            sBtn.classList.toggle('pressed', pressed);
            const target = document.getElementById(targetId);
            if (target) {
              target.dispatchEvent(new PointerEvent(evType, { bubbles: true, cancelable: true, pointerType: 'touch' }));
            }
          };
          sBtn.addEventListener('dragstart', (e) => e.preventDefault());
          sBtn.addEventListener('contextmenu', (e) => e.preventDefault());
          sBtn.addEventListener('pointerdown', (e) => { e.preventDefault(); e.stopPropagation(); forward('pointerdown', true); });
          const release = (e) => {
            if (!sBtn.classList.contains('pressed')) return;
            if (e) { e.preventDefault(); e.stopPropagation(); }
            forward('pointerup', false);
          };
          sBtn.addEventListener('pointerup', release);
          sBtn.addEventListener('pointerleave', release);
          sBtn.addEventListener('pointercancel', release);
          window.addEventListener('pointerup', release);
          window.addEventListener('blur', () => sBtn.classList.remove('pressed'));

          window.addEventListener('keydown', (e) => {
            if (codes.has(e.code)) sBtn.classList.add('pressed');
          }, true);
          window.addEventListener('keyup', (e) => {
            if (codes.has(e.code) || (!e.shiftKey && (e.key === 'Shift'))) sBtn.classList.remove('pressed');
          }, true);
        });

        const btn = document.getElementById('btnToggle3DView');
        if (btn) {
          btn.addEventListener('click', (e) => {
            e.preventDefault();
            e.stopPropagation();
            const curIdx = MODES.findIndex(m => m.id === current);
            const next = MODES[(curIdx + 1) % MODES.length];
            current = applyMode(next.id, true);
          });
        }

        // Automatically restore Coin/Bet bar to Backglass if 🛠️ EDIT workbench opens, and re-dock when it closes
        const bodyObs = new MutationObserver(() => {
          syncApronCoinPad(document.body.classList.contains('view-3d-cabinet'));
        });
        bodyObs.observe(document.body, { attributes: true, attributeFilter: ['class'] });

        // Track whether the active table has flippers so wooden-side red buttons hide on flipperless Bingo tables
        const flipperBarEl = document.getElementById('flipperBar');
        const syncFlipperPresence = () => {
          const hasFlips = Boolean(flipperBarEl && !flipperBarEl.classList.contains('hidden'));
          document.body.classList.toggle('has-table-flippers', hasFlips);
        };
        syncFlipperPresence();
        if (flipperBarEl) {
          const flipObs = new MutationObserver(syncFlipperPresence);
          flipObs.observe(flipperBarEl, { attributes: true, attributeFilter: ['class'] });
        }

        const fsBtn = document.getElementById('btnToggleFullscreen');
        if (fsBtn) {
          fsBtn.addEventListener('click', async (e) => {
            e.preventDefault();
            e.stopPropagation();
            try {
              if (document.fullscreenElement || document.webkitFullscreenElement) {
                if (document.exitFullscreen) await document.exitFullscreen();
                else if (document.webkitExitFullscreen) document.webkitExitFullscreen();
              } else {
                const root = document.documentElement;
                if (root.requestFullscreen) await root.requestFullscreen();
                else if (root.webkitRequestFullscreen) root.webkitRequestFullscreen();
              }
            } catch (_) {}
            updateFullscreenBtn();
            triggerLayoutResize();
          });
          document.addEventListener('fullscreenchange', () => {
            updateFullscreenBtn();
            triggerLayoutResize();
          });
          updateFullscreenBtn();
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
    """Bump to v3.9.30, add ⛶ Fullscreen & 3D wooden-side flipper buttons, and refresh script."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.30", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.30", html)

    # 1. Ensure #btnToggle3DView exists and add compact ⛶ Fullscreen button right beside it
    if 'id="btnToggle3DView"' not in html:
        btn_3d = (
            '\n        <div class="absolute top-2 left-2 z-20 flex items-center gap-1">\n'
            '          <button type="button" id="btnToggle3DView" title="Toggle 3D View (OFF / 11° TILT / Full-Screen 3D CABINET)"\n'
            '            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 '
            'text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 '
            'shadow-md hover:brightness-105 active:translate-y-px">\n'
            '            📐 3D: OFF\n'
            '          </button>\n'
            '          <button type="button" id="btnToggleFullscreen" title="Enter Fullscreen Mode"\n'
            '            class="px-1.5 py-1 rounded-md bg-stone-900/85 text-amber-200 font-oswald font-bold text-[10px] sm:text-[11px] '
            'border border-amber-300/60 shadow-md hover:brightness-125 active:translate-y-px">\n'
            '            ⛶\n'
            '          </button>\n'
            '        </div>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + btn_3d, 1)
            print("  [OK] Added 📐 3D VIEW & ⛶ Fullscreen buttons at top-left of playfield in index.html")
        else:
            print("  [ERROR] Could not locate #playfieldCanvas in index.html", file=sys.stderr)
            sys.exit(1)
    elif 'id="btnToggleFullscreen"' not in html:
        # Upgrade existing standalone #btnToggle3DView into a neat flex pair with ⛶ Fullscreen
        btn_re = re.compile(r'<button type="button" id="btnToggle3DView"[\s\S]*?</button>')
        m = btn_re.search(html)
        if m:
            paired = (
                '<div class="absolute top-2 left-2 z-20 flex items-center gap-1">\n'
                '          <button type="button" id="btnToggle3DView" title="Toggle 3D View (OFF / 11° TILT / Full-Screen 3D CABINET)"\n'
                '            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 '
                'text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 '
                'shadow-md hover:brightness-105 active:translate-y-px">\n'
                '            📐 3D: OFF\n'
                '          </button>\n'
                '          <button type="button" id="btnToggleFullscreen" title="Enter Fullscreen Mode"\n'
                '            class="px-1.5 py-1 rounded-md bg-stone-900/85 text-amber-200 font-oswald font-bold text-[10px] sm:text-[11px] '
                'border border-amber-300/60 shadow-md hover:brightness-125 active:translate-y-px">\n'
                '            ⛶\n'
                '          </button>\n'
                '        </div>'
            )
            html = html[:m.start()] + paired + html[m.end():]
            print("  [OK] Paired 📐 3D VIEW with compact ⛶ Fullscreen button in index.html")

    # 1b. Add left & right 3D wooden-side cabinet flipper buttons inside #playfieldWrapper
    if 'id="cabSideFlipLeft"' not in html:
        side_btns_html = (
            '\n        <button type="button" id="cabSideFlipLeft" class="cab-side-flip-btn" '
            'title="Left Cabinet Flipper Button (Z / Left Shift)" aria-label="Left Flipper"></button>\n'
            '        <button type="button" id="cabSideFlipRight" class="cab-side-flip-btn" '
            'title="Right Cabinet Flipper Button (/ / Right Shift)" aria-label="Right Flipper"></button>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + side_btns_html, 1)
            print("  [OK] Added 3D wooden-side cabinet flipper buttons (#cabSideFlipLeft / #cabSideFlipRight)")

    # 2. Refresh #view3dToggleScript right before </body>
    html = re.sub(
        r'\s*<!-- v3\.9\.\d+ Persistent [^>]*-->\s*<script id="view3dToggleScript">[\s\S]*?</script>\s*',
        "\n",
        html,
    )
    if "</body>" in html:
        html = html.replace("</body>", VIEW_3D_CABINET_SCRIPT_HTML.rstrip() + "\n</body>", 1)
        print("  [OK] Upgraded #view3dToggleScript with Full-Screen 3D Cabinet & Fullscreen controls")
    else:
        print("  [ERROR] Could not locate </body> in index.html", file=sys.stderr)
        sys.exit(1)

    write_text("index.html", html)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.30 — Slim 1.5-Inch Wood Rails, Steeper 42° Tilt & Hide Top Red Flipper Bar...")
    patch_cabinet_css()
    patch_index_html()

    print("\n✅ Updated to v3.9.30! Now run:")
    print('  ./Deploy.sh push "v3.9.30: Expand playfield to sleek 1.5-in wood rails, 42-deg tilt & hide top red flipper bar"')


if __name__ == "__main__":
    main()