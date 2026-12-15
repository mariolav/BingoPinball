#!/usr/bin/env bash
set -euo pipefail

WWW_DIR="./www"

echo "Creating modular Bingo Pinball directories under ${WWW_DIR}..."
mkdir -p "${WWW_DIR}/css" \
         "${WWW_DIR}/js/engine" \
         "${WWW_DIR}/js/ui" \
         "${WWW_DIR}/tables/magic-lines-1955/assets"

# =============================================================================
# 1. SHARED CABINET & BACKGLASS STYLESHEET (www/css/cabinet.css)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/css/cabinet.css"
:root {
  --cabinet-wood-dark: #2c1608;
  --cabinet-wood-mid: #4a2410;
  --brass-bright: #f2cf78;
  --brass-deep: #9e7123;
  --lamp-amber: #ffcf54;
  --lamp-red: #ff3b2f;
  --lamp-green: #42e87a;
  --glass-bg: linear-gradient(180deg, #1b6d67 0%, #24847a 36%, #1f766d 68%, #154e48 100%);
  --marquee-bg: linear-gradient(180deg, #9c1614 0%, #730e0c 55%, #510908 100%);
}

* {
  box-sizing: border-box;
  -webkit-tap-highlight-color: transparent;
  user-select: none;
}

html, body {
  margin: 0;
  padding: 0;
  width: 100%;
  height: 100%;
  overflow-x: hidden;
  font-family: 'Inter', system-ui, sans-serif;
  background: radial-gradient(circle at 50% 25%, #2a180d 0%, #140b06 70%, #090503 100%);
  color: #f8eed8;
}

.font-oswald { font-family: 'Oswald', sans-serif; }
.font-serif-retro { font-family: 'Playfair Display', Georgia, serif; }
.font-mono-retro { font-family: 'Share Tech Mono', monospace; }

/* Cabinet Outer Frame */
.cabinet-shell {
  background: linear-gradient(145deg, #4b2511 0%, #2b1408 55%, #1c0c04 100%);
  border: 3px solid #b58435;
  box-shadow:
    0 20px 55px rgba(0, 0, 0, 0.78),
    inset 0 1px 0 rgba(255, 232, 168, 0.35),
    inset 0 0 18px rgba(0, 0, 0, 0.6);
}

/* Vibrant 1950s Score Glass (Backglass) */
.backglass-panel {
  position: relative;
  background:
    radial-gradient(circle at 50% 44%, rgba(255, 240, 178, 0.24) 0%, rgba(255, 200, 95, 0.06) 44%, rgba(8, 34, 34, 0.35) 100%),
    repeating-conic-gradient(from -90deg at 50% 44%, rgba(255, 235, 168, 0.11) 0deg 8deg, rgba(22, 92, 86, 0.04) 8deg 16deg),
    var(--glass-bg);
  background-size: cover;
  background-position: center;
  border: 2px solid #d4a64a;
  box-shadow:
    inset 0 0 24px rgba(0, 0, 0, 0.45),
    inset 0 0 60px rgba(255, 224, 130, 0.1);
  overflow: hidden;
}

/* Lightweight GPU-only Star Twinkle */
@keyframes starTwinkle {
  0%, 100% { opacity: 0.42; transform: scale(0.92) rotate(0deg); }
  50% { opacity: 1; transform: scale(1.12) rotate(8deg); }
}
.bg-star {
  position: absolute;
  pointer-events: none;
  will-change: opacity, transform;
  animation: starTwinkle var(--dur, 2.4s) ease-in-out infinite;
  animation-delay: var(--del, 0s);
}

/* Top Red Marquee Banner */
.marquee-banner {
  background: var(--marquee-bg);
  border: 2px solid #e5bd62;
  box-shadow:
    0 4px 14px rgba(0, 0, 0, 0.48),
    inset 0 1px 0 rgba(255, 210, 140, 0.35),
    inset 0 -3px 8px rgba(0, 0, 0, 0.45);
}

.marquee-title {
  color: #fff3c4;
  text-shadow:
    0 0 10px rgba(255, 198, 72, 0.85),
    0 2px 0 #5b0907,
    0 4px 8px rgba(0, 0, 0, 0.65);
  letter-spacing: 0.14em;
}

/* Marquee & Bottom Chaser Bulbs */
@keyframes bulbPulse {
  0%, 100% { opacity: 0.32; transform: scale(0.84); }
  50% { opacity: 1; transform: scale(1.18); }
}
.chaser-bulb {
  width: 6.5px;
  height: 6.5px;
  border-radius: 9999px;
  background: #fff6cc;
  box-shadow: 0 0 7px #ffcb47;
  animation: bulbPulse 1.1s ease-in-out infinite;
  will-change: opacity, transform;
}
.chaser-bulb.warm {
  background: #ffd166;
  box-shadow: 0 0 7px #ff922b;
}
.chaser-bulb.ruby {
  background: #ff9e8a;
  box-shadow: 0 0 7px #ff4733;
}

/* Stepper Relay Flash & Award Pulse */
.lamp-flash-step {
  background: linear-gradient(180deg, #fffbe0 0%, #ffd559 55%, #e68a19 100%) !important;
  border-color: #ffffff !important;
  color: #2b1103 !important;
  box-shadow: 0 0 16px rgba(255, 224, 110, 0.95), inset 0 1px 6px rgba(255, 255, 255, 0.9) !important;
  transform: scale(1.03);
}
@keyframes awardFlashBurst {
  0%, 100% { filter: brightness(1); transform: scale(1); }
  25%, 75% { filter: brightness(1.45); transform: scale(1.05); }
  50% { filter: brightness(0.88); transform: scale(1); }
}
.lamp-flash-award {
  animation: awardFlashBurst 0.42s ease-in-out 2;
}

/* 1950s Border-Only Mechanical Credit Wheel Counter */
.credit-bezel {
  background: linear-gradient(180deg, #cfd6dc 0%, #7d8790 48%, #475057 100%);
  border: 2px solid #23282c;
  border-radius: 6px;
  padding: 3px;
  box-shadow:
    0 3px 8px rgba(0, 0, 0, 0.55),
    inset 0 1px 0 rgba(255, 255, 255, 0.65);
}
.credit-window {
  display: flex;
  gap: 2px;
  background: #14171a;
  padding: 2px 3px;
  border-radius: 3px;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.85);
}
.credit-wheel {
  width: 22px;
  height: 28px;
  overflow: hidden;
  position: relative;
  border-radius: 2px;
  background: linear-gradient(180deg, #b8b8b0 0%, #ffffff 22%, #ffffff 78%, #aba9a0 100%);
  box-shadow: inset 0 2px 3px rgba(0, 0, 0, 0.35), inset 0 -2px 3px rgba(0, 0, 0, 0.35);
}
.credit-strip {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  transition: transform 0.14s cubic-bezier(0.22, 1, 0.36, 1);
  will-change: transform;
}
.credit-digit {
  height: 28px;
  line-height: 28px;
  text-align: center;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  font-size: 19px;
  color: #121212;
}

/* 5x5 Bingo Card Glass & Cells */
.bingo-frame {
  background: rgba(11, 41, 41, 0.78);
  border: 2px solid #d4a64a;
  box-shadow:
    inset 0 0 18px rgba(0, 0, 0, 0.65),
    0 6px 18px rgba(0, 0, 0, 0.4);
}
.bingo-card-sizer {
  width: 100%;
  max-width: 400px;
}
@media (min-width: 1024px) {
  .bingo-card-sizer {
    max-width: min(370px, 38vh);
  }
}
.bingo-cell {
  position: relative;
  display: flex;
  align-items: center;
  justify-content: center;
  aspect-ratio: 1 / 1;
  border-radius: 6px;
  background: linear-gradient(180deg, #274444 0%, #193031 100%);
  border: 1.5px solid #4d706e;
  color: #c3dbd8;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  transition: background 0.16s ease, border-color 0.16s ease, color 0.16s ease, transform 0.14s ease;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.55);
}
.bingo-cell.magic-col {
  border-color: #d9a843;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.55), 0 0 0 1px rgba(217, 168, 67, 0.25);
}
.bingo-cell.lit {
  background: radial-gradient(circle at 50% 42%, #fff8c8 0%, #ffd24c 52%, #e08d16 100%);
  border-color: #fff2b0;
  color: #2c1004;
  box-shadow:
    0 0 14px rgba(255, 206, 72, 0.85),
    inset 0 0 8px rgba(255, 255, 255, 0.75);
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.6);
}
.bingo-cell.win-line {
  background: radial-gradient(circle at 50% 42%, #ffffff 0%, #ffef6b 45%, #ff5722 100%);
  border-color: #ffffff;
  color: #210702;
  box-shadow:
    0 0 18px rgba(255, 118, 42, 0.95),
    inset 0 0 10px rgba(255, 255, 255, 0.9);
  transform: scale(1.03);
}
@keyframes lastDropBeacon {
  0%, 100% { box-shadow: 0 0 16px rgba(255, 255, 255, 0.95), 0 0 26px rgba(255, 45, 35, 0.9), inset 0 0 10px #ffffff; }
  50% { box-shadow: 0 0 24px rgba(255, 255, 255, 1), 0 0 34px rgba(255, 65, 45, 1), inset 0 0 14px #ffffff; }
}
.bingo-cell.last-drop {
  background: radial-gradient(circle at 50% 42%, #ffffff 0%, #fffbe0 48%, #ffd859 100%);
  border: 2.5px solid #ff2e22 !important;
  color: #8f0a06 !important;
  z-index: 5;
  transform: scale(1.06);
  animation: lastDropBeacon 1.1s ease-in-out infinite;
}
.bingo-cell.last-drop::after {
  content: '';
  position: absolute;
  top: 3px;
  right: 3px;
  width: 7px;
  height: 7px;
  border-radius: 9999px;
  background: #ff251a;
  border: 1.5px solid #ffffff;
  box-shadow: 0 0 6px #ff251a;
}

/* Backlit Lamps */
.lamp-box {
  background: linear-gradient(180deg, #1b3132 0%, #102021 100%);
  border: 1.5px solid #4a6b6b;
  color: #8eb0ae;
  box-shadow: inset 0 2px 5px rgba(0, 0, 0, 0.65);
  transition: all 0.16s ease;
}
.lamp-amber-lit {
  background: linear-gradient(180deg, #fff1a8 0%, #ffbe3b 52%, #d87c11 100%) !important;
  border-color: #fff5c4 !important;
  color: #2b1103 !important;
  box-shadow: 0 0 14px rgba(255, 192, 58, 0.85), inset 0 1px 4px rgba(255, 255, 255, 0.8) !important;
}
.lamp-red-lit {
  background: linear-gradient(180deg, #ff998a 0%, #eb3528 52%, #a6140c 100%) !important;
  border-color: #ffd0c7 !important;
  color: #ffffff !important;
  box-shadow: 0 0 14px rgba(255, 62, 48, 0.88), inset 0 1px 4px rgba(255, 255, 255, 0.55) !important;
}
.lamp-green-lit {
  background: linear-gradient(180deg, #b8ffcf 0%, #2dd96c 52%, #138a3f 100%) !important;
  border-color: #e0ffea !important;
  color: #062912 !important;
  box-shadow: 0 0 14px rgba(56, 232, 118, 0.88), inset 0 1px 4px rgba(255, 255, 255, 0.7) !important;
}

/* Vintage Drum Counters */
.drum-box {
  background: linear-gradient(180deg, #0c1213 0%, #1b2426 50%, #0b1011 100%);
  border: 1.5px solid #c99c45;
  box-shadow: inset 0 3px 6px rgba(0, 0, 0, 0.9);
}

/* Tactile Arcade Buttons */
.retro-btn {
  position: relative;
  border-radius: 8px;
  font-family: 'Oswald', sans-serif;
  font-weight: 700;
  letter-spacing: 0.04em;
  transition: transform 0.08s ease, filter 0.12s ease, opacity 0.15s ease;
  box-shadow:
    0 4px 0 rgba(0, 0, 0, 0.55),
    0 6px 12px rgba(0, 0, 0, 0.4),
    inset 0 1px 1px rgba(255, 255, 255, 0.45);
}
.retro-btn:active:not(:disabled) {
  transform: translateY(2px);
  box-shadow:
    0 2px 0 rgba(0, 0, 0, 0.55),
    0 3px 6px rgba(0, 0, 0, 0.35),
    inset 0 1px 1px rgba(255, 255, 255, 0.35);
}
.retro-btn:disabled {
  opacity: 0.42;
  cursor: not-allowed;
  filter: grayscale(0.35);
}

/* Silver Chrome Magic Lines Knobs */
.chrome-knob-btn {
  background: linear-gradient(180deg, #f3f6f8 0%, #c1cad1 48%, #8b96a0 100%);
  border: 1.5px solid #3c464f;
  color: #161c22;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.85);
}
.chrome-knob-btn:hover:not(:disabled) {
  filter: brightness(1.08);
}
.chrome-knob-btn:active:not(:disabled) {
  transform: translateY(1px);
}
.chrome-knob-btn:disabled {
  opacity: 0.38;
  cursor: not-allowed;
}

/* Playfield Container */
.playfield-wrapper {
  position: relative;
  width: 100%;
  height: 100%;
  border: 2px solid #d4a64a;
  border-radius: 10px;
  overflow: hidden;
  background: linear-gradient(180deg, #c98d4a 0%, #b57736 50%, #9b5f26 100%);
  box-shadow: inset 0 0 22px rgba(0, 0, 0, 0.45);
  touch-action: none;
}
#playfieldCanvas {
  display: block;
  width: 100%;
  height: 100%;
  cursor: default;
}
EOF

# =============================================================================
# 2. THIN CABINET HTML SHELL (www/index.html)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/index.html"
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Bally 1955 — MAGIC LINES Vintage Bingo Pinball</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=Oswald:wght@500;600;700&family=Playfair+Display:ital,wght@0,700;0,900;1,700&family=Share+Tech+Mono&display=swap" rel="stylesheet" />
  <link rel="stylesheet" href="./css/cabinet.css" />
</head>
<body class="min-h-[100dvh] flex items-start lg:items-center justify-center p-1.5 sm:p-2">

  <!-- Main Vintage Cabinet Container -->
  <div class="cabinet-shell w-full max-w-[1240px] rounded-2xl p-2 sm:p-2.5 grid grid-cols-1 lg:grid-cols-12 gap-2.5 sm:gap-3 lg:h-[98dvh] lg:max-h-[1120px]">

    <!-- LEFT PANEL: SCORE GLASS (BACKGLASS) -->
    <section id="backglassPanel" class="backglass-panel lg:col-span-6 rounded-xl p-2 sm:p-2.5 flex flex-col min-h-[680px] lg:min-h-0 lg:h-full">

      <!-- Decorative Twinkling Backglass Stars -->
      <svg class="bg-star w-7 h-7 left-2 top-20" style="--dur:2.2s;--del:0s" viewBox="0 0 24 24"><path fill="#ffd94a" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 right-3 top-24" style="--dur:2.7s;--del:0.5s" viewBox="0 0 24 24"><path fill="#ff5c52" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-4 h-4 left-[28%] top-20" style="--dur:1.9s;--del:0.8s" viewBox="0 0 24 24"><path fill="#6ef3ff" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 left-2 top-[44%]" style="--dur:2.5s;--del:0.3s" viewBox="0 0 24 24"><path fill="#ff73c8" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 right-2 top-[46%]" style="--dur:2.1s;--del:1.1s" viewBox="0 0 24 24"><path fill="#6dff89" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-4 h-4 left-3 bottom-36" style="--dur:2.6s;--del:0.4s" viewBox="0 0 24 24"><path fill="#fff3b0" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>
      <svg class="bg-star w-5 h-5 right-4 bottom-36" style="--dur:2.3s;--del:0.9s" viewBox="0 0 24 24"><path fill="#ffcb47" d="M12 2l2.9 6.6L22 9.4l-5.4 4.7 1.6 7-6.2-3.7L5.8 21l1.6-7L2 9.4l7.1-.8z"/></svg>

      <!-- 1. MARQUEE BANNER -->
      <header class="marquee-banner relative z-10 rounded-lg px-3 py-2.5 sm:py-3 flex items-center justify-between gap-2 shrink-0">
        <!-- Top Chaser Bulbs -->
        <div class="absolute inset-x-2.5 top-1 flex justify-between pointer-events-none opacity-95">
          <span class="chaser-bulb" style="animation-delay:0.00s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.12s"></span>
          <span class="chaser-bulb" style="animation-delay:0.24s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.36s"></span>
          <span class="chaser-bulb" style="animation-delay:0.48s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.60s"></span>
          <span class="chaser-bulb" style="animation-delay:0.72s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.84s"></span>
          <span class="chaser-bulb" style="animation-delay:0.96s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.18s"></span>
          <span class="chaser-bulb" style="animation-delay:0.30s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.42s"></span>
          <span class="chaser-bulb" style="animation-delay:0.54s"></span>
        </div>
        <!-- Bottom Chaser Bulbs -->
        <div class="absolute inset-x-2.5 bottom-1 flex justify-between pointer-events-none opacity-95">
          <span class="chaser-bulb warm" style="animation-delay:0.54s"></span>
          <span class="chaser-bulb" style="animation-delay:0.42s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.30s"></span>
          <span class="chaser-bulb" style="animation-delay:0.18s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.96s"></span>
          <span class="chaser-bulb" style="animation-delay:0.84s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.72s"></span>
          <span class="chaser-bulb" style="animation-delay:0.60s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.48s"></span>
          <span class="chaser-bulb" style="animation-delay:0.36s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.24s"></span>
          <span class="chaser-bulb" style="animation-delay:0.12s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.00s"></span>
        </div>
        <!-- Side Accent Bulbs -->
        <div class="absolute left-1 inset-y-2.5 flex flex-col justify-between pointer-events-none opacity-90">
          <span class="chaser-bulb ruby" style="animation-delay:0.22s"></span>
          <span class="chaser-bulb warm" style="animation-delay:0.77s"></span>
        </div>
        <div class="absolute right-1 inset-y-2.5 flex flex-col justify-between pointer-events-none opacity-90">
          <span class="chaser-bulb warm" style="animation-delay:0.44s"></span>
          <span class="chaser-bulb ruby" style="animation-delay:0.92s"></span>
        </div>

        <div class="flex items-center gap-1.5 shrink-0">
          <button id="openTablesBtn" title="Switch Bingo Pinball Table"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 text-stone-900 font-oswald font-bold text-[11px] border border-amber-50 shadow hover:brightness-105 active:translate-y-px">
            TABLES
          </button>
          <span id="marqueeMfg" class="hidden sm:inline font-oswald text-[11px] tracking-widest text-amber-200/90 uppercase">
            BALLY 1955
          </span>
        </div>

        <h1 id="marqueeTitle" class="marquee-title font-serif-retro font-black text-xl sm:text-3xl tracking-widest text-center leading-none">
          MAGIC LINES
        </h1>

        <div class="flex items-center gap-1.5 shrink-0">
          <button id="openSettingsBtn" title="Table Inclination & Machine Settings"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-amber-200 to-amber-400 text-stone-900 font-oswald font-bold text-xs border border-amber-100 shadow hover:brightness-105 active:translate-y-px flex items-center gap-1">
            <span>⚙</span><span id="inclinationBadge">0.7°</span>
          </button>
          <button id="muteBtn" title="Toggle Sound"
            class="px-2 py-1 rounded-md bg-gradient-to-b from-stone-100 to-stone-300 text-stone-900 font-bold text-xs border border-white shadow hover:brightness-105 active:translate-y-px">
            🔊
          </button>
        </div>
      </header>

      <!-- Top Flexible Spacer -->
      <div class="flex-1 min-h-[4px]"></div>

      <!-- 2. CENTERED MIDDLE GROUP -->
      <div class="relative z-10 w-full flex flex-col items-center shrink-0">
        <div class="bingo-card-sizer flex flex-col">
          <!-- Border-Only Mechanical Credits Counter -->
          <div class="flex justify-end mb-1 pr-0.5">
            <div class="credit-bezel" title="Credits">
              <div class="credit-window" id="creditWheels">
                <div class="credit-wheel"><div class="credit-strip" id="creditWheel0"></div></div>
                <div class="credit-wheel"><div class="credit-strip" id="creditWheel1"></div></div>
                <div class="credit-wheel"><div class="credit-strip" id="creditWheel2"></div></div>
              </div>
            </div>
          </div>

          <!-- 5x5 Bingo Square -->
          <div class="bingo-frame rounded-xl p-1.5 sm:p-2">
            <div class="grid grid-cols-5 gap-1.5 mb-1 text-center font-oswald text-[10px] sm:text-[11px] font-bold tracking-wider">
              <div class="flex flex-col items-center">
                <span id="colDir0" class="w-full py-0.5 rounded bg-slate-900/80 border border-slate-500/60 text-teal-200 text-[9px] leading-none">UP</span>
                <span class="text-amber-300 mt-0.5">1ST</span>
              </div>
              <div class="flex flex-col items-center">
                <span id="colDir1" class="w-full py-0.5 rounded bg-slate-900/80 border border-slate-500/60 text-teal-200 text-[9px] leading-none">UP</span>
                <span class="text-amber-300 mt-0.5">2ND</span>
              </div>
              <div class="flex flex-col items-center">
                <span id="colDir2" class="w-full py-0.5 rounded bg-slate-900/80 border border-slate-500/60 text-teal-200 text-[9px] leading-none">UP</span>
                <span class="text-amber-300 mt-0.5">3RD</span>
              </div>
              <div class="flex flex-col items-center justify-end">
                <span class="text-teal-200/80 mt-auto">4TH</span>
              </div>
              <div class="flex flex-col items-center justify-end">
                <span class="text-teal-200/80 mt-auto">5TH</span>
              </div>
            </div>

            <div id="bingoGrid" class="grid grid-cols-5 gap-1.5"></div>
          </div>
        </div>

        <!-- 3. FEATURE ROW -->
        <div class="w-full grid grid-cols-12 gap-1.5 sm:gap-2 mt-2 min-h-[104px] sm:min-h-[114px]">
          <div class="col-span-4 rounded-lg bg-teal-950/75 border border-amber-400/75 p-1.5 sm:p-2 flex flex-col justify-between gap-1 shadow-inner">
            <div id="lampMagicLines" class="lamp-box rounded px-1.5 py-1.5 text-center font-oswald font-bold text-xs sm:text-sm tracking-wider">
              MAGIC LINES
            </div>
            <div class="grid grid-cols-2 gap-1">
              <div id="lampBefore4th" class="lamp-box rounded px-1 py-1 text-center font-oswald font-bold text-[10px] sm:text-[11px] leading-tight">
                BEFORE 4TH
              </div>
              <div id="lampBefore5th" class="lamp-box rounded px-1 py-1 text-center font-oswald font-bold text-[10px] sm:text-[11px] leading-tight">
                BEFORE 5TH
              </div>
            </div>
            <div id="lampTurnKnobs" class="lamp-box rounded px-1.5 py-1.5 text-center font-oswald font-bold text-[11px] sm:text-xs tracking-wide">
              TURN KNOBS NOW
            </div>
          </div>

          <div class="col-span-5 rounded-lg bg-teal-950/75 border border-amber-400/75 p-1.5 sm:p-2 flex flex-col justify-between gap-1 shadow-inner">
            <div class="grid grid-cols-4 gap-1">
              <div id="odds1x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">1X</div>
              <div id="odds2x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">2X</div>
              <div id="odds3x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">3X</div>
              <div id="odds5x" class="lamp-box rounded py-1 text-center font-oswald font-bold text-xs">5X</div>
            </div>
            <div class="flex flex-col gap-0.5 font-mono-retro text-[11px] sm:text-xs">
              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">
                <span class="text-teal-100">3 IN LINE</span>
                <span id="pay3" class="text-amber-300 font-bold">4 CR</span>
              </div>
              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">
                <span class="text-teal-100">4 IN LINE</span>
                <span id="pay4" class="text-amber-300 font-bold">16 CR</span>
              </div>
              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">
                <span class="text-teal-100">5 IN LINE</span>
                <span id="pay5" class="text-amber-300 font-bold">75 CR</span>
              </div>
            </div>
          </div>

          <div class="col-span-3 rounded-lg bg-teal-950/75 border border-amber-400/75 p-1.5 sm:p-2 flex flex-col justify-between gap-1 shadow-inner">
            <div class="text-center font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider text-amber-200 leading-none">
              HIT WHEN LIT
            </div>
            <div id="lampSpot25" class="lamp-box rounded px-1 py-2 text-center font-oswald font-bold text-[11px] sm:text-xs">
              ★ SPOTS 25
            </div>
            <div id="lampSpot10" class="lamp-box rounded px-1 py-2 text-center font-oswald font-bold text-[11px] sm:text-xs">
              ★ SPOTS 10
            </div>
          </div>
        </div>

        <!-- 4. EXTRA BALLS STRIP -->
        <div class="w-full mt-1.5 rounded-lg bg-red-950/85 border border-amber-400/80 p-1 grid grid-cols-3 gap-1.5 shadow">
          <div id="lampExtra1" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">1ST EXTRA BALL</div>
          <div id="lampExtra2" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">2ND EXTRA BALL</div>
          <div id="lampExtra3" class="lamp-box rounded py-1 text-center font-oswald font-bold text-[10px] sm:text-xs tracking-wider">3RD EXTRA BALL</div>
        </div>
      </div>

      <!-- Bottom Flexible Spacer -->
      <div class="flex-1 min-h-[6px]"></div>

      <!-- 5. BOTTOM COUNTERS, STATUS TICKER & CONTROL TRAY -->
      <div class="relative z-10 w-full pt-1.5 border-t border-amber-400/40 flex flex-col gap-1.5 shrink-0">
        <div class="grid grid-cols-12 gap-1.5 items-stretch">
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 text-center">
            <div class="font-oswald text-[9px] text-amber-200/90 tracking-widest leading-none">GAMES</div>
            <div id="gamesPlayedDisplay" class="drum-box rounded font-mono-retro text-sm sm:text-base text-amber-100 py-0.5 mt-0.5 leading-tight">001</div>
          </div>
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 text-center">
            <div class="font-oswald text-[9px] text-amber-200/90 tracking-widest leading-none">BALLS</div>
            <div id="ballsLeftDisplay" class="drum-box rounded font-mono-retro text-sm sm:text-base text-amber-100 py-0.5 mt-0.5 leading-tight">05</div>
          </div>
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 text-center">
            <div class="font-oswald text-[9px] text-amber-200/90 tracking-widest leading-none">WON</div>
            <div id="winDisplay" class="drum-box rounded font-mono-retro text-sm sm:text-base text-amber-300 py-0.5 mt-0.5 leading-tight">000</div>
          </div>
          <div class="col-span-3 rounded-md bg-teal-950/85 border border-amber-400/65 p-1 flex flex-col justify-between">
            <div class="grid grid-cols-2 gap-1">
              <div id="lampDanger" class="lamp-box rounded text-center font-oswald text-[9px] py-0.5 leading-none">DANGER</div>
              <div id="lampTilt" class="lamp-box rounded text-center font-oswald text-[9px] py-0.5 leading-none">TILT</div>
            </div>
            <div class="w-full h-1.5 bg-black/75 rounded-full overflow-hidden mt-1 border border-teal-800">
              <div id="tiltBar" class="h-full bg-gradient-to-r from-emerald-400 via-amber-400 to-red-500 transition-all duration-150" style="width:0%"></div>
            </div>
          </div>
        </div>

        <div id="statusTicker" class="w-full rounded-md bg-stone-950/95 border border-amber-400/75 px-2.5 py-1.5 text-center font-oswald text-xs sm:text-[13px] tracking-wider text-amber-200 leading-snug">
          NEW GAME! PRESS BET / ADVANCE (1 CR) FOR MAGIC LINES &amp; ODDS, OR SHOOT!
        </div>

        <div class="grid grid-cols-4 gap-1.5">
          <button id="btnBet" class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-red-500 to-red-700 text-white border border-red-300">
            BET / ADVANCE (1 CR)
          </button>
          <button id="btnExtraBall" disabled class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-amber-600 to-amber-800 text-amber-50 border border-amber-300">
            EXTRA BALL (1 CR)
          </button>
          <button id="btnCollect" disabled class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-emerald-500 to-emerald-700 text-white border border-emerald-200">
            COLLECT WIN
          </button>
          <button id="btnInsertCoin" class="retro-btn py-2.5 sm:py-2 px-1 text-[11px] sm:text-xs leading-tight bg-gradient-to-b from-stone-100 to-stone-300 text-stone-900 border border-white">
            +10 CREDITS
          </button>
        </div>

        <div class="flex justify-around pt-0.5 pointer-events-none opacity-80">
          <span class="chaser-bulb" style="animation-delay:0.1s"></span>
          <span class="chaser-bulb" style="animation-delay:0.35s"></span>
          <span class="chaser-bulb" style="animation-delay:0.6s"></span>
          <span class="chaser-bulb" style="animation-delay:0.85s"></span>
          <span class="chaser-bulb" style="animation-delay:1.1s"></span>
          <span class="chaser-bulb" style="animation-delay:0.25s"></span>
          <span class="chaser-bulb" style="animation-delay:0.5s"></span>
        </div>
      </div>
    </section>

    <!-- RIGHT PANEL: PLAYFIELD & FRONT APRON -->
    <section class="lg:col-span-6 flex flex-col gap-2 min-h-[82dvh] lg:min-h-0 lg:h-full">
      <div id="playfieldWrapper" class="playfield-wrapper flex-1 min-h-[74dvh] lg:min-h-0">
        <canvas id="playfieldCanvas"></canvas>
      </div>

      <div class="rounded-xl bg-gradient-to-b from-stone-900 to-stone-950 border border-amber-500/60 p-2 flex flex-wrap sm:flex-nowrap items-center justify-between gap-2 shadow-lg shrink-0">
        <div class="flex items-center gap-1">
          <button id="btnNudgeLeft" title="Nudge Left (A / Left Arrow)"
            class="retro-btn px-2.5 py-2 text-xs bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 border border-white">← L</button>
          <button id="btnNudgeUp" title="Nudge Up (W / Up Arrow)"
            class="retro-btn px-2.5 py-2 text-xs bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 border border-white">↑ UP</button>
          <button id="btnNudgeRight" title="Nudge Right (D / Right Arrow)"
            class="retro-btn px-2.5 py-2 text-xs bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 border border-white">R →</button>
        </div>

        <div id="magicKnobsTray" class="flex items-center gap-2 bg-stone-800/90 border border-stone-500/70 rounded-lg px-2 py-1 shadow-inner">
          <div class="flex flex-col items-center">
            <span class="font-oswald text-[9px] text-amber-300 tracking-wider leading-none mb-1">1ST LINE</span>
            <div class="flex gap-1">
              <button id="knob0Up" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▲</button>
              <button id="knob0Down" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▼</button>
            </div>
          </div>
          <div class="flex flex-col items-center">
            <span class="font-oswald text-[9px] text-amber-300 tracking-wider leading-none mb-1">2ND LINE</span>
            <div class="flex gap-1">
              <button id="knob1Up" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▲</button>
              <button id="knob1Down" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▼</button>
            </div>
          </div>
          <div class="flex flex-col items-center">
            <span class="font-oswald text-[9px] text-amber-300 tracking-wider leading-none mb-1">3RD LINE</span>
            <div class="flex gap-1">
              <button id="knob2Up" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▲</button>
              <button id="knob2Down" disabled class="chrome-knob-btn rounded px-2 py-0.5 text-[11px] font-bold">▼</button>
            </div>
          </div>
        </div>

        <button id="btnLaunch"
          class="retro-btn flex-1 sm:flex-initial px-4 py-2 text-xs sm:text-sm bg-gradient-to-b from-amber-300 via-amber-400 to-amber-600 text-stone-950 border border-amber-100 whitespace-nowrap">
          PULL &amp; LAUNCH
        </button>
      </div>
    </section>
  </div>

  <!-- MODAL 1: TABLE INCLINATION & MACHINE SETTINGS -->
  <div id="settingsModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-md rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-amber-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-amber-500/40 pb-3 mb-4">
        <h2 class="font-oswald text-xl tracking-wider text-amber-300">⚙ TABLE INCLINATION &amp; SETTINGS</h2>
        <button id="closeSettingsBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-amber-200 font-bold text-sm">✕</button>
      </div>

      <div class="mb-4">
        <div class="flex justify-between items-center text-xs font-oswald tracking-wider mb-1.5">
          <span class="text-amber-200">CABINET PITCH (DOWNHILL SLOPE)</span>
          <span id="inclinationReadout" class="text-amber-300 text-base font-bold">0.7°</span>
        </div>
        <div class="relative h-6 rounded-full bg-gradient-to-b from-emerald-950 to-emerald-900 border border-amber-400/70 overflow-hidden shadow-inner mb-2">
          <div class="absolute inset-y-0 left-1/2 -translate-x-1/2 w-8 border-x border-amber-300/60"></div>
          <div id="spiritBubble" class="absolute top-1 h-4 w-8 rounded-full bg-gradient-to-b from-lime-200 via-lime-400 to-emerald-500 shadow transition-all duration-100" style="left: 20%;"></div>
        </div>
        <input id="inclinationSlider" type="range" min="0.2" max="6.0" step="0.1" value="0.7" class="w-full accent-amber-400 cursor-pointer" />
        <div class="grid grid-cols-4 gap-1.5 mt-2">
          <button data-pitch="0.7" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">0.7° Classic</button>
          <button data-pitch="1.7" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">1.7° Gentle</button>
          <button data-pitch="3.2" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">3.2° Arcade</button>
          <button data-pitch="4.8" class="pitch-preset px-2 py-1 rounded bg-stone-800 hover:bg-amber-600/40 border border-amber-500/40 text-xs font-oswald">4.8° Fast</button>
        </div>
      </div>

      <div class="space-y-2.5 border-t border-amber-500/30 pt-3 text-sm">
        <label class="flex items-center justify-between gap-3 cursor-pointer">
          <span>Stop Betting When All Features Maxed</span>
          <input id="chkStopWhenMaxed" type="checkbox" checked class="w-4 h-4 accent-amber-400" />
        </label>
        <label class="flex items-center justify-between gap-3 cursor-pointer">
          <span>Free Play Mode (Unlimited Credits)</span>
          <input id="chkFreePlay" type="checkbox" class="w-4 h-4 accent-amber-400" />
        </label>
      </div>

      <div class="mt-5 flex justify-end">
        <button id="doneSettingsBtn" class="retro-btn px-5 py-2 text-xs bg-gradient-to-b from-amber-300 to-amber-500 text-stone-950 border border-amber-100">
          SAVE &amp; CLOSE
        </button>
      </div>
    </div>
  </div>

  <!-- MODAL 2: INSTRUCTION CARD RULES -->
  <div id="helpModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-lg max-h-[88vh] overflow-y-auto rounded-2xl bg-[#fbf3de] text-stone-900 border-4 border-[#8f241e] p-5 shadow-2xl">
      <div class="flex items-center justify-between border-b-2 border-[#8f241e]/30 pb-2.5 mb-3">
        <div>
          <div class="font-oswald text-xs tracking-widest text-[#8f241e] font-bold">BALLY 1955 INSTRUCTION CARD</div>
          <h2 class="font-serif-retro text-2xl font-black text-stone-900">MAGIC LINES — How to Play</h2>
        </div>
        <button id="closeHelpBtn" class="px-3 py-1 rounded bg-[#8f241e] text-amber-50 font-bold text-sm hover:brightness-110">✕</button>
      </div>

      <div class="space-y-3 text-sm leading-relaxed">
        <div id="ruleSectionMagic" class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">1. BET &amp; ADVANCE (BEFORE BALL 1)</h3>
          <p class="mt-1">Press <strong>BET / ADVANCE (1 CR)</strong> before shooting your first ball to step the internal relay. Each credit can randomly raise your <strong>Odds (1X–5X)</strong>, light <strong>MAGIC LINES</strong> (Before 4th or Before 5th Ball), and light the <strong>★ SPOTS 25</strong> / <strong>★ SPOTS 10</strong> stars.</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">2. WHAT "TURN KNOBS NOW" (MAGIC LINES) DOES</h3>
          <p class="mt-1">When <strong>MAGIC LINES</strong> is lit, use the three silver <strong>1ST / 2ND / 3RD LINE ▲ / ▼</strong> knobs on the front apron to slide those columns of the 5×5 Bingo Card up or down and line up <strong>3, 4, or 5 lit numbers in a row</strong>! Knobs lock once you shoot the 4th ball (if <em>BEFORE 4TH</em>) or 5th ball (if <em>BEFORE 5TH</em>).</p>
        </div>
        <div id="ruleSectionStars" class="p-3 rounded-lg bg-red-50 border-2 border-[#b81d18]/40">
          <h3 class="font-oswald font-bold text-base text-[#b81d18] tracking-wide">3. WHAT "★ SPOTS 25" &amp; "★ SPOTS 10" DO</h3>
          <p class="mt-1">If <strong>★ SPOTS 25</strong> (left star) or <strong>★ SPOTS 10</strong> (right star) is <strong>lit</strong> from betting, rolling a ball over that glowing star immediately lights #25 or #10 on your Bingo Card for free—while the ball keeps rolling into another hole!</p>
        </div>
        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">4. LAUNCH, NUDGE, BALL RETURN &amp; EXTRA BALLS</h3>
          <p class="mt-1">Drag the plunger on the right lane or hold <strong>PULL &amp; LAUNCH / Spacebar</strong>. Gently nudge with <strong>Arrows / WASD</strong>. Dropping into <strong>BALL RETURN</strong> returns the ball to shoot again! After 5 balls, press <strong>COLLECT WIN</strong> or feed credits for up to <strong>3 Extra Balls</strong>.</p>
        </div>
      </div>

      <div class="mt-4 flex justify-end">
        <button id="doneHelpBtn" class="retro-btn px-5 py-2 text-xs bg-gradient-to-b from-[#a82620] to-[#781410] text-amber-50 border border-amber-200">
          GOT IT — BACK TO TABLE
        </button>
      </div>
    </div>
  </div>

  <!-- MODAL 3: MULTI-TABLE ARCADE SELECTOR -->
  <div id="tablesModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/75 p-4 backdrop-blur-xs">
    <div class="w-full max-w-md rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-amber-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-amber-500/40 pb-3 mb-4">
        <h2 class="font-oswald text-xl tracking-wider text-amber-300">🎰 CHOOSE BINGO MACHINE</h2>
        <button id="closeTablesBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-amber-200 font-bold text-sm">✕</button>
      </div>
      <div id="tablesList" class="space-y-2.5"></div>
      <p class="mt-4 text-xs text-amber-200/70">
        Drop new table folders into <code>www/tables/</code> and register them in <code>www/tables/registry.js</code> to expand your arcade!
      </p>
    </div>
  </div>

  <!-- Native ES Module Entrypoint (Zero Build Step) -->
  <script type="module" src="./js/main.js"></script>
</body>
</html>
EOF

# =============================================================================
# 3. TABLE PACK #1: BALLY 1955 MAGIC LINES (www/tables/magic-lines-1955/config.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/tables/magic-lines-1955/config.js"
export default {
  id: 'magic-lines-1955',
  name: 'MAGIC LINES',
  manufacturer: 'BALLY 1955',
  description: 'Classic 5-ball 1–25 Bingo Pinball with 3 Magic Lines sliding columns, Star Spots (#25 & #10), and 3 Extra Balls.',

  theme: {
    glassBg: 'linear-gradient(180deg, #1b6d67 0%, #24847a 36%, #1f766d 68%, #154e48 100%)',
    marqueeBg: 'linear-gradient(180deg, #9c1614 0%, #730e0c 55%, #510908 100%)'
  },

  // Drop custom images into ./tables/magic-lines-1955/assets/ and set paths here when ready
  assets: {
    backglassImage: null,
    playfieldImage: null
  },

  payouts: { 3: 4, 4: 16, 5: 75 },
  oddsSteps: [1, 2, 3, 5],

  features: {
    magicLines: true,
    starSpots: [25, 10],
    extraBallsMax: 3
  },

  geometry: {
    PF_W: 460,
    PF_H: 760,
    LANE_X: 412,
    LANE_CENTER: 434,
    GATE_PIVOT_Y: 158,
    BALL_R: 9.0,
    HOLE_R: 12.8,

    holeRows: [
      { y: 205, xs: [64, 114, 164, 214, 264, 314, 364], nums: [1, 2, 3, 4, 5, 6, 7], colors: ['red','red','amber','amber','amber','amber','red'] },
      { y: 296, xs: [82, 134, 187, 240, 293, 346], nums: [8, 9, 10, 11, 12, 13], colors: ['amber','red','amber','amber','red','amber'] },
      { y: 392, xs: [100, 157, 214, 271, 328], nums: [14, 15, 16, 17, 18], colors: ['red','red','red','red','red'] },
      { y: 494, xs: [122, 183, 245, 306], nums: [19, 20, 21, 22], colors: ['red','red','red','red'] },
      { y: 582, xs: [156, 214, 272], nums: [23, 24, 25], colors: ['red','red','red'] }
    ],

    returnHole: { x: 214, y: 672, r: 14.5 },

    starTargets: [
      { id: 'spot25', num: 25, x: 74, y: 496, r: 19, label: 'SPOTS 25' },
      { id: 'spot10', num: 10, x: 350, y: 496, r: 19, label: 'SPOTS 10' }
    ],

    posts: [
      // Upper arch yellow deflection posts
      { x: 152, y: 82, r: 6.0, color: 'yellow' },
      { x: 212, y: 72, r: 6.0, color: 'yellow' },
      { x: 272, y: 82, r: 6.0, color: 'yellow' },
      { x: 120, y: 126, r: 6.0, color: 'yellow' },
      { x: 182, y: 118, r: 6.0, color: 'yellow' },
      { x: 242, y: 118, r: 6.0, color: 'yellow' },
      { x: 304, y: 126, r: 6.0, color: 'yellow' },
      { x: 82, y: 154, r: 6.0, color: 'yellow' },
      { x: 342, y: 154, r: 6.0, color: 'yellow' },
      // Upper-left corner cushion
      { x: 35, y: 178, r: 10.5, color: 'red' },
      // Flush side-rail cushions
      { x: 29, y: 278, r: 7.8, color: 'red' },
      { x: 395, y: 278, r: 7.8, color: 'red' },
      { x: 29, y: 386, r: 7.8, color: 'yellow' },
      { x: 395, y: 386, r: 7.8, color: 'yellow' },
      // Mid-field pins & bumpers
      { x: 92, y: 246, r: 5.4, color: 'yellow' },
      { x: 142, y: 246, r: 5.4, color: 'yellow' },
      { x: 192, y: 246, r: 5.4, color: 'yellow' },
      { x: 242, y: 246, r: 5.4, color: 'yellow' },
      { x: 292, y: 246, r: 5.4, color: 'yellow' },
      { x: 340, y: 246, r: 5.4, color: 'yellow' },
      { x: 114, y: 270, r: 6.4, color: 'red' },
      { x: 314, y: 270, r: 6.4, color: 'red' },
      { x: 68, y: 342, r: 7.8, color: 'red' },
      { x: 136, y: 342, r: 5.4, color: 'yellow' },
      { x: 190, y: 342, r: 5.4, color: 'yellow' },
      { x: 242, y: 342, r: 5.4, color: 'yellow' },
      { x: 294, y: 342, r: 5.4, color: 'yellow' },
      { x: 360, y: 342, r: 7.8, color: 'red' },
      { x: 84, y: 444, r: 7.8, color: 'red' },
      { x: 160, y: 444, r: 6.4, color: 'red' },
      { x: 214, y: 444, r: 6.4, color: 'red' },
      { x: 268, y: 444, r: 6.4, color: 'red' },
      { x: 344, y: 444, r: 7.8, color: 'red' },
      // Lower funnel inner bumpers
      { x: 124, y: 548, r: 7.8, color: 'red' },
      { x: 180, y: 548, r: 5.6, color: 'yellow' },
      { x: 248, y: 548, r: 5.6, color: 'yellow' },
      { x: 304, y: 548, r: 7.8, color: 'red' }
    ],

    wallSegments: [
      { x1: 24, y1: 205, x2: 24, y2: 520 },
      { x1: 24, y1: 520, x2: 194, y2: 674 },
      { x1: 404, y1: 205, x2: 404, y2: 520 },
      { x1: 404, y1: 520, x2: 234, y2: 674 }
    ],

    apronCards: [
      {
        id: 'magic', x: 26, y: 650, w: 132, h: 92,
        title: '5 BALLS • MAGIC LINES',
        lines: ['BET BEFORE BALL 1', 'TO RAISE ODDS & LIGHT', 'MAGIC LINES KNOBS.', 'SLIDE COLS 1-3 TO', 'LINE UP 3, 4 OR 5.'],
        cta: 'CLICK CARD FOR RULES', accent: '#b81d18'
      },
      {
        id: 'stars', x: 270, y: 650, w: 132, h: 92,
        title: 'STAR SPOTS & RETURN',
        lines: ['ROLL OVER LIT ★ STAR', 'TO SPOT #25 OR #10', 'FREE ON BINGO CARD!', 'RETURN SHOOTS AGAIN.'],
        cta: 'CLICK CARD FOR RULES', accent: '#1d4c8f'
      }
    ]
  }
};
EOF

# =============================================================================
# 4. TABLE REGISTRY (www/tables/registry.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/tables/registry.js"
import magicLines1955 from './magic-lines-1955/config.js';

export const TABLES = [
  magicLines1955
  // Future tables plug in right here:
  // import table2 from './table-2/config.js';
];

export const DEFAULT_TABLE_ID = 'magic-lines-1955';

export function getTableById(id) {
  return TABLES.find(t => t.id === id) || TABLES[0];
}
EOF

# =============================================================================
# 5. SHARED AUDIO ENGINE (www/js/engine/audio.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/engine/audio.js"
export class VintageAudioEngine {
  constructor() {
    this.ctx = null;
    this.muted = false;
  }

  ensureContext() {
    if (this.muted) return null;
    if (!this.ctx) {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return null;
      this.ctx = new AudioCtx();
    }
    if (this.ctx.state === 'suspended') {
      this.ctx.resume().catch(() => {});
    }
    return this.ctx;
  }

  playRelayClick(pitch = 1.0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'square';
    osc.frequency.setValueAtTime(220 * pitch, now);
    osc.frequency.exponentialRampToValueAtTime(75 * pitch, now + 0.038);
    gain.gain.setValueAtTime(0.08, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.04);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.042);
  }

  playCounterStep() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(520, now);
    osc.frequency.exponentialRampToValueAtTime(160, now + 0.025);
    gain.gain.setValueAtTime(0.045, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.028);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.03);
  }

  playStepperTick(step = 0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(340 + (step % 4) * 45, now);
    osc.frequency.exponentialRampToValueAtTime(120, now + 0.022);
    gain.gain.setValueAtTime(0.032, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.025);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.028);
  }

  playStepperDing(pitch = 1.0) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;

    const osc1 = ctx.createOscillator();
    const gain1 = ctx.createGain();
    osc1.type = 'sine';
    osc1.frequency.setValueAtTime(1568 * pitch, now);
    gain1.gain.setValueAtTime(0.001, now);
    gain1.gain.linearRampToValueAtTime(0.052, now + 0.006);
    gain1.gain.exponentialRampToValueAtTime(0.0008, now + 0.34);
    osc1.connect(gain1).connect(ctx.destination);
    osc1.start(now);
    osc1.stop(now + 0.36);

    const osc2 = ctx.createOscillator();
    const gain2 = ctx.createGain();
    osc2.type = 'sine';
    osc2.frequency.setValueAtTime(3136 * pitch, now);
    gain2.gain.setValueAtTime(0.001, now);
    gain2.gain.linearRampToValueAtTime(0.02, now + 0.004);
    gain2.gain.exponentialRampToValueAtTime(0.0008, now + 0.16);
    osc2.connect(gain2).connect(ctx.destination);
    osc2.start(now);
    osc2.stop(now + 0.18);
  }

  playPostThud(intensity = 0.5) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const vol = Math.min(0.14, 0.03 + intensity * 0.09);
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(185 + intensity * 90, now);
    osc.frequency.exponentialRampToValueAtTime(62, now + 0.055);
    gain.gain.setValueAtTime(vol, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.06);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.065);
  }

  playGateSpringBounce() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(360, now);
    osc.frequency.exponentialRampToValueAtTime(680, now + 0.04);
    osc.frequency.exponentialRampToValueAtTime(240, now + 0.12);
    gain.gain.setValueAtTime(0.08, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.13);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.135);
  }

  playLaunch(power = 0.7) {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(95, now);
    osc.frequency.exponentialRampToValueAtTime(260 + power * 180, now + 0.09);
    gain.gain.setValueAtTime(0.09, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.13);
  }

  playHoleDrop() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    [523.25, 659.25].forEach((freq, idx) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + idx * 0.055);
      gain.gain.setValueAtTime(0.09, now + idx * 0.055);
      gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.055 + 0.18);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now + idx * 0.055);
      osc.stop(now + idx * 0.055 + 0.2);
    });
  }

  playStarSpot() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    [660, 880, 1175].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, now + i * 0.05);
      gain.gain.setValueAtTime(0.09, now + i * 0.05);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.05 + 0.22);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now + i * 0.05);
      osc.stop(now + i * 0.05 + 0.24);
    });
  }

  playKnobSlide() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'triangle';
    osc.frequency.setValueAtTime(320, now);
    osc.frequency.linearRampToValueAtTime(420, now + 0.045);
    gain.gain.setValueAtTime(0.07, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.06);
  }

  playWinChime() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    [523.25, 659.25, 783.99, 1046.5].forEach((freq, i) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, now + i * 0.08);
      gain.gain.setValueAtTime(0.11, now + i * 0.08);
      gain.gain.exponentialRampToValueAtTime(0.001, now + i * 0.08 + 0.35);
      osc.connect(gain).connect(ctx.destination);
      osc.start(now + i * 0.08);
      osc.stop(now + i * 0.08 + 0.36);
    });
  }

  playTiltBuzz() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = 'sawtooth';
    osc.frequency.setValueAtTime(92, now);
    gain.gain.setValueAtTime(0.14, now);
    gain.gain.exponentialRampToValueAtTime(0.001, now + 0.45);
    osc.connect(gain).connect(ctx.destination);
    osc.start(now);
    osc.stop(now + 0.46);
  }
}
EOF

# =============================================================================
# 6. SHARED BINGO RULES & STATE (www/js/engine/bingoRules.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/engine/bingoRules.js"
export function createGameState() {
  return {
    credits: 15,
    displayedCredits: 15,
    gamesPlayed: 1,
    ballsRemaining: 5,
    ballsShot: 0,
    extraBallsAwarded: 0,
    extraBallAttempts: 0,
    oddsIndex: 0,
    magicLinesLevel: 0,
    spot25Lit: false,
    spot10Lit: false,
    litNumbers: new Set(),
    lastLitNumber: null,
    winCells: new Set(),
    currentWin: 0,
    colOffsets: [0, 0, 0],
    cardCols: [[], [], [], [], []],
    phase: 'BETTING',
    currentBallShot: false,
    tilted: false,
    tiltMeter: 0,
    inclinationDeg: 0.7,
    stopWhenMaxed: true,
    freePlay: false
  };
}

export function generateBingoCard(state) {
  const nums = Array.from({ length: 25 }, (_, i) => i + 1);
  for (let i = nums.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [nums[i], nums[j]] = [nums[j], nums[i]];
  }
  state.cardCols = [[], [], [], [], []];
  for (let c = 0; c < 5; c++) {
    for (let r = 0; r < 5; r++) {
      state.cardCols[c].push(nums[c * 5 + r]);
    }
  }
  state.colOffsets = [0, 0, 0];
}

export function getCellNumber(state, r, c) {
  const off = c < 3 ? state.colOffsets[c] : 0;
  const idx = ((r - off) % 5 + 5) % 5;
  return state.cardCols[c][idx];
}

export function evaluateWins(state, table) {
  state.winCells.clear();
  if (state.tilted) {
    state.currentWin = 0;
    return;
  }

  const lines = [];
  for (let r = 0; r < 5; r++) lines.push([[r,0],[r,1],[r,2],[r,3],[r,4]]);
  for (let c = 0; c < 5; c++) lines.push([[0,c],[1,c],[2,c],[3,c],[4,c]]);
  lines.push([[0,0],[1,1],[2,2],[3,3],[4,4]]);
  lines.push([[0,4],[1,3],[2,2],[3,1],[4,0]]);

  let bestRun = 0;
  const mult = table.oddsSteps[state.oddsIndex];

  for (const line of lines) {
    let run = [];
    for (let i = 0; i < 5; i++) {
      const [r, c] = line[i];
      const num = getCellNumber(state, r, c);
      if (state.litNumbers.has(num)) {
        run.push(`${r},${c}`);
      } else {
        if (run.length >= 3) {
          bestRun = Math.max(bestRun, run.length);
          run.forEach(k => state.winCells.add(k));
        }
        run = [];
      }
    }
    if (run.length >= 3) {
      bestRun = Math.max(bestRun, run.length);
      run.forEach(k => state.winCells.add(k));
    }
  }

  state.currentWin = bestRun >= 3 ? table.payouts[bestRun] * mult : 0;
}

export function areKnobsUnlocked(state, table) {
  if (!table.features.magicLines) return false;
  if (state.tilted || state.magicLinesLevel === 0) return false;
  if (state.phase === 'PAYING') return false;
  if (state.magicLinesLevel === 1) return state.ballsShot < 4;
  if (state.magicLinesLevel === 2) return state.ballsShot < 5;
  return false;
}

export function isAllMaxed(state, table) {
  const oddsMax = state.oddsIndex >= table.oddsSteps.length - 1;
  const magicMax = !table.features.magicLines || state.magicLinesLevel >= 2;
  const starsMax = state.spot25Lit && state.spot10Lit;
  return oddsMax && magicMax && starsMax;
}
EOF

# =============================================================================
# 7. SHARED 60HZ PHYSICS ENGINE (www/js/engine/physics.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/engine/physics.js"
export function createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch,
  onBallDrop,
  onStarHit,
  onUiUpdate,
  onStatus
}) {
  let table = null;
  const holes = [];
  const posts = [];
  const starTargets = [];
  const wallSegments = [];
  const settledBalls = [];
  const apronCards = [];

  const ball = {
    active: false,
    inLane: true,
    x: 434,
    y: 664,
    vx: 0,
    vy: 0,
    stuckTimer: 0
  };

  let plungerPull = 0;
  let isPullingPlunger = false;
  let gateOpen = 0;
  let gateSpringAnim = 0;
  let nudgeShakeX = 0;
  let nudgeShakeY = 0;

  function loadTable(nextTable) {
    table = nextTable;
    const g = table.geometry;

    holes.length = 0;
    posts.length = 0;
    starTargets.length = 0;
    wallSegments.length = 0;
    settledBalls.length = 0;
    apronCards.length = 0;

    for (const row of g.holeRows) {
      row.xs.forEach((x, idx) => {
        holes.push({
          x, y: row.y, r: g.HOLE_R,
          num: row.nums[idx],
          badgeColor: row.colors[idx],
          occupied: false,
          isReturn: false
        });
      });
    }

    holes.push({
      x: g.returnHole.x, y: g.returnHole.y, r: g.returnHole.r,
      num: 0, badgeColor: 'return', occupied: false, isReturn: true
    });

    for (const st of g.starTargets) {
      starTargets.push({ ...st, flash: 0, cooldown: 0 });
    }
    for (const p of g.posts) {
      posts.push({ ...p });
    }
    for (const seg of g.wallSegments) {
      wallSegments.push({ ...seg });
    }
    for (const card of g.apronCards) {
      apronCards.push({ ...card, hover: false });
    }
  }

  function resetBalls() {
    settledBalls.length = 0;
    holes.forEach(h => { h.occupied = false; });
  }

  function spawnBallInLane() {
    const g = table.geometry;
    ball.active = true;
    ball.inLane = true;
    ball.x = g.LANE_CENTER;
    ball.y = g.PF_H - 96;
    ball.vx = 0;
    ball.vy = 0;
    ball.stuckTimer = 0;
    plungerPull = 0;
    state.currentBallShot = false;
  }

  function releasePlunger() {
    if (!ball.active || !ball.inLane) return;
    if (onBeforeLaunch) onBeforeLaunch();
    const p = Math.max(0.28, plungerPull);
    ball.vy = -(13.8 + p * 8.4 + (Math.random() - 0.5) * 0.45);
    ball.vx = (Math.random() - 0.5) * 0.22;
    plungerPull = 0;
    isPullingPlunger = false;
    audio.playLaunch(p);
    onUiUpdate();
  }

  function applyNudge(dx, dy) {
    if (!ball.active || ball.inLane || state.tilted) return;
    audio.ensureContext();
    state.tiltMeter = Math.min(100, state.tiltMeter + 28);
    nudgeShakeX = dx * 5;
    nudgeShakeY = dy * 5;
    ball.vx += dx * 1.45;
    ball.vy += dy * 1.35;
    audio.playPostThud(0.8);

    if (state.tiltMeter >= 100) {
      state.tilted = true;
      state.currentWin = 0;
      audio.playTiltBuzz();
      onStatus('TILT! GAME VOIDED — WAIT FOR BALL TO SETTLE.');
    } else if (state.tiltMeter >= 55) {
      onStatus('DANGER! EASY ON THE CABINET OR IT WILL TILT!');
    }
    onUiUpdate();
  }

  function update(dt) {
    if (!table) return;
    const g = table.geometry;

    if (isPullingPlunger && ball.active && ball.inLane) {
      plungerPull = Math.min(1, plungerPull + dt * 1.45);
    }

    gateOpen = Math.max(0, gateOpen - dt * 3.5);
    gateSpringAnim = Math.max(0, gateSpringAnim - dt * 4.5);
    nudgeShakeX *= 0.82;
    nudgeShakeY *= 0.82;

    if (!state.tilted && state.tiltMeter > 0) {
      state.tiltMeter = Math.max(0, state.tiltMeter - dt * 6.5);
      const tiltBar = document.getElementById('tiltBar');
      const lampDanger = document.getElementById('lampDanger');
      if (tiltBar) tiltBar.style.width = `${state.tiltMeter}%`;
      if (lampDanger) lampDanger.classList.toggle('lamp-amber-lit', state.tiltMeter >= 55);
    }

    for (const st of starTargets) {
      st.flash = Math.max(0, st.flash - dt * 2.5);
      st.cooldown = Math.max(0, st.cooldown - dt);
    }

    if (!ball.active) return;

    const SUBSTEPS = 4;
    const rad = (state.inclinationDeg * Math.PI) / 180;
    const gravity = 0.048 + Math.sin(rad) * 1.65;
    const subGravity = gravity / SUBSTEPS;
    const subDamp = Math.pow(0.9965, 1 / SUBSTEPS);

    for (let step = 0; step < SUBSTEPS; step++) {
      if (!ball.active) return;

      ball.vy += subGravity;
      ball.vx *= subDamp;
      ball.vy *= subDamp;

      ball.x += ball.vx / SUBSTEPS;
      ball.y += ball.vy / SUBSTEPS;

      // 1. Curved Top Arch
      const archCx = 234;
      const archCy = 212;
      const archR = 212;
      if (ball.y < archCy) {
        const dx = ball.x - archCx;
        const dy = ball.y - archCy;
        const dist = Math.hypot(dx, dy);
        if (dist + g.BALL_R > archR && dist > 0.001) {
          const nx = dx / dist;
          const ny = dy / dist;
          ball.x = archCx + nx * (archR - g.BALL_R);
          ball.y = archCy + ny * (archR - g.BALL_R);
          const dot = ball.vx * nx + ball.vy * ny;
          if (dot > 0) {
            const archBounce = ball.inLane ? 1.06 : 1.76;
            ball.vx -= archBounce * dot * nx;
            ball.vy -= archBounce * dot * ny;
            if (!ball.inLane && dot > 1.4) audio.playPostThud(dot / 7);
          }
        }
      }

      // 2. Shooter Lane & One-Way Spring Gate
      if (ball.x + g.BALL_R > 446) {
        ball.x = 446 - g.BALL_R;
        ball.vx = -Math.abs(ball.vx) * 0.6;
      }

      if (ball.inLane) {
        if (ball.y > g.GATE_PIVOT_Y && ball.x - g.BALL_R < g.LANE_X + 3) {
          ball.x = g.LANE_X + 3 + g.BALL_R;
          ball.vx = Math.abs(ball.vx) * 0.5;
        }
        if (ball.y > g.PF_H - 96 && ball.vy > 0) {
          ball.y = g.PF_H - 96;
          ball.vy = 0;
          ball.vx = 0;
        }
        if (ball.y < g.GATE_PIVOT_Y && ball.x < g.LANE_X - 2) {
          ball.inLane = false;
          ball.vx = Math.min(ball.vx, -2.35);
          gateOpen = 1;
          if (!state.currentBallShot) {
            state.currentBallShot = true;
            state.ballsShot++;
            state.ballsRemaining = Math.max(0, state.ballsRemaining - 1);
            if (state.phase === 'BETTING') state.phase = 'PLAYING';
          }
          audio.playRelayClick(1.3);
          onUiUpdate();
        }
      }

      const gateLimitX = g.LANE_X - 4 - g.BALL_R;
      if (!ball.inLane && ball.y < g.GATE_PIVOT_Y + 8 && ball.x > gateLimitX) {
        ball.x = gateLimitX;
        if (ball.vx > -0.2) {
          ball.vx = -Math.max(3.8, Math.abs(ball.vx) * 1.05);
          ball.vy = Math.max(ball.vy * 0.82, 0.48);
          gateSpringAnim = 1.0;
          audio.playGateSpringBounce();
        }
      } else if (!ball.inLane && ball.x > gateLimitX) {
        ball.x = gateLimitX;
        if (ball.vx > 0) ball.vx = -Math.abs(ball.vx) * 0.68;
      }

      // 3. Chrome Wire Side Guides
      if (!ball.inLane) {
        for (const seg of wallSegments) {
          const vx = seg.x2 - seg.x1;
          const vy = seg.y2 - seg.y1;
          const lenSq = vx * vx + vy * vy;
          let t = ((ball.x - seg.x1) * vx + (ball.y - seg.y1) * vy) / lenSq;
          t = Math.max(0, Math.min(1, t));
          const px = seg.x1 + t * vx;
          const py = seg.y1 + t * vy;
          const dx = ball.x - px;
          const dy = ball.y - py;
          const dist = Math.hypot(dx, dy);
          const minDist = g.BALL_R + 2.1;
          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = px + nx * minDist;
            ball.y = py + ny * minDist;
            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              ball.vx -= 1.65 * dot * nx;
              ball.vy -= 1.65 * dot * ny;
            }
          }
        }

        // 4. Bumpers & Deflection Posts
        for (const p of posts) {
          const dx = ball.x - p.x;
          const dy = ball.y - p.y;
          const dist = Math.hypot(dx, dy);
          const minDist = g.BALL_R + p.r;
          if (dist < minDist && dist > 0.001) {
            const nx = dx / dist;
            const ny = dy / dist;
            ball.x = p.x + nx * minDist;
            ball.y = p.y + ny * minDist;
            const dot = ball.vx * nx + ball.vy * ny;
            if (dot < 0) {
              const bounce = p.color === 'red' ? 1.88 : 1.74;
              ball.vx -= bounce * dot * nx;
              ball.vy -= bounce * dot * ny;
              if (p.color === 'red' && Math.abs(dot) < 1.8) {
                ball.vx += nx * 0.65;
                ball.vy += ny * 0.55;
              }
              if (Math.abs(dot) > 0.9) audio.playPostThud(Math.abs(dot) / 6);
            }
          }
        }

        // 5. Star Rollover Targets
        for (const st of starTargets) {
          const isLit = !state.tilted && ((st.id === 'spot25' && state.spot25Lit) || (st.id === 'spot10' && state.spot10Lit));
          if (isLit && st.cooldown <= 0) {
            const dist = Math.hypot(ball.x - st.x, ball.y - st.y);
            if (dist < st.r + g.BALL_R * 0.45) {
              st.flash = 1.0;
              st.cooldown = 1.4;
              onStarHit(st);
            }
          }
        }

        // 6. Numbered Holes & BALL RETURN
        for (const h of holes) {
          const dx = h.x - ball.x;
          const dy = h.y - ball.y;
          const dist = Math.hypot(dx, dy);
          if (!h.occupied) {
            if (dist < h.r + 3.2 && dist > 0.001) {
              const pull = h.isReturn ? 0.14 : 0.11;
              ball.vx += (dx / dist) * pull;
              ball.vy += (dy / dist) * pull;
            }
            const speed = Math.hypot(ball.vx, ball.vy);
            if (dist < h.r * 0.68 && (h.isReturn || speed < 5.6)) {
              ball.active = false;
              if (!h.isReturn) {
                h.occupied = true;
                settledBalls.push({ x: h.x, y: h.y, num: h.num });
              }
              onBallDrop(h);
              return;
            }
          } else {
            const minDist = g.BALL_R * 1.85;
            if (dist < minDist && dist > 0.001) {
              const nx = -dx / dist;
              const ny = -dy / dist;
              ball.x = h.x + nx * minDist;
              ball.y = h.y + ny * minDist;
              const dot = ball.vx * nx + ball.vy * ny;
              if (dot < 0) {
                ball.vx -= 1.55 * dot * nx;
                ball.vy -= 1.55 * dot * ny;
              }
            }
          }
        }

        // 7. Bottom Safety Guard
        if (ball.y > 688) {
          ball.active = false;
          onBallDrop(holes[holes.length - 1]);
          return;
        }
      }
    }

    // Anti-stuck safeguard
    if (!ball.inLane) {
      const speed = Math.hypot(ball.vx, ball.vy);
      if (speed < 0.22) {
        ball.stuckTimer += dt;
        if (ball.stuckTimer > 0.75) {
          ball.vx += (214 - ball.x) * 0.014;
          ball.vy += 0.45;
          ball.stuckTimer = 0;
        }
      } else {
        ball.stuckTimer = 0;
      }
    }
  }

  return {
    ball,
    holes,
    posts,
    starTargets,
    wallSegments,
    settledBalls,
    apronCards,
    loadTable,
    resetBalls,
    spawnBallInLane,
    releasePlunger,
    applyNudge,
    update,
    getTable: () => table,
    setPullingPlunger: (val) => { isPullingPlunger = val; },
    isPullingPlunger: () => isPullingPlunger,
    setPlungerPull: (val) => { plungerPull = Math.max(0, Math.min(1, val)); },
    getRenderState: () => ({ plungerPull, gateOpen, gateSpringAnim, nudgeShakeX, nudgeShakeY })
  };
}
EOF

# =============================================================================
# 8. SHARED HIDPI PLAYFIELD RENDERER (www/js/engine/renderer.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/engine/renderer.js"
export function createPlayfieldRenderer(canvas, wrapper, state, physics) {
  const ctx = canvas.getContext('2d');
  const staticCanvas = document.createElement('canvas');
  const sctx = staticCanvas.getContext('2d');
  const STATIC_SCALE = 2;
  const STATIC_TOP_PAD = 32;

  let table = null;
  let customPlayfieldImg = null;

  function drawStarOn(targetCtx, cx, cy, spikes, outerR, innerR) {
    let rot = (Math.PI / 2) * 3;
    const step = Math.PI / spikes;
    targetCtx.beginPath();
    targetCtx.moveTo(cx, cy - outerR);
    for (let i = 0; i < spikes; i++) {
      targetCtx.lineTo(cx + Math.cos(rot) * outerR, cy + Math.sin(rot) * outerR);
      rot += step;
      targetCtx.lineTo(cx + Math.cos(rot) * innerR, cy + Math.sin(rot) * innerR);
      rot += step;
    }
    targetCtx.closePath();
  }

  function buildStaticCache() {
    if (!table) return;
    const g = table.geometry;
    staticCanvas.width = g.PF_W * STATIC_SCALE;
    staticCanvas.height = (g.PF_H + STATIC_TOP_PAD) * STATIC_SCALE;
    sctx.setTransform(STATIC_SCALE, 0, 0, STATIC_SCALE, 0, STATIC_TOP_PAD * STATIC_SCALE);
    sctx.clearRect(0, -STATIC_TOP_PAD, g.PF_W, g.PF_H + STATIC_TOP_PAD);

    // 1. Clipped Playfield Interior Artwork (Custom Image OR Procedural 1950s Art)
    sctx.save();
    sctx.beginPath();
    sctx.moveTo(24, 520);
    sctx.lineTo(24, 212);
    sctx.arc(234, 212, 212, Math.PI, 0, false);
    sctx.lineTo(404, 212);
    sctx.lineTo(404, 520);
    sctx.lineTo(234, 674);
    sctx.lineTo(194, 674);
    sctx.closePath();
    sctx.clip();

    if (customPlayfieldImg && customPlayfieldImg.complete && customPlayfieldImg.naturalWidth > 0) {
      sctx.drawImage(customPlayfieldImg, 22, 0, 384, 676);
    } else {
      const skyGrad = sctx.createLinearGradient(0, 0, 0, 195);
      skyGrad.addColorStop(0, '#1e7794');
      skyGrad.addColorStop(0.55, '#68b7b8');
      skyGrad.addColorStop(1, '#f3df9e');
      sctx.fillStyle = skyGrad;
      sctx.fillRect(0, 0, g.PF_W, 200);

      sctx.save();
      sctx.translate(214, 152);
      for (let i = 0; i < 18; i++) {
        sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 245, 200, 0.16)' : 'rgba(15, 78, 98, 0.14)';
        sctx.beginPath();
        sctx.moveTo(0, 0);
        sctx.arc(0, 0, 260, (i * Math.PI) / 9, ((i + 1) * Math.PI) / 9);
        sctx.closePath();
        sctx.fill();
      }
      sctx.restore();

      sctx.fillStyle = 'rgba(255, 252, 240, 0.88)';
      const drawCloud = (cx, cy, sc) => {
        sctx.beginPath();
        sctx.arc(cx - 18 * sc, cy, 16 * sc, 0, Math.PI * 2);
        sctx.arc(cx, cy - 8 * sc, 20 * sc, 0, Math.PI * 2);
        sctx.arc(cx + 20 * sc, cy, 16 * sc, 0, Math.PI * 2);
        sctx.fill();
      };
      drawCloud(132, 46, 1.0);
      drawCloud(308, 42, 0.95);

      const pennantColors = ['#eb3428', '#ffcf33', '#38c8ff', '#57d66b', '#ff69b4', '#ffcf33', '#eb3428', '#38c8ff', '#57d66b', '#ff69b4', '#eb3428', '#ffcf33'];
      for (let i = 0; i < pennantColors.length; i++) {
        const px = 48 + i * 28;
        const py = 92 + Math.sin((i / (pennantColors.length - 1)) * Math.PI) * 20;
        sctx.fillStyle = pennantColors[i];
        sctx.beginPath();
        sctx.moveTo(px - 10, py);
        sctx.lineTo(px + 10, py);
        sctx.lineTo(px, py + 17);
        sctx.closePath();
        sctx.fill();
      }

      sctx.fillStyle = '#c42620';
      sctx.beginPath();
      sctx.moveTo(22, 190);
      sctx.lineTo(22, 164);
      sctx.lineTo(84, 144);
      sctx.lineTo(138, 156);
      sctx.lineTo(214, 124);
      sctx.lineTo(290, 156);
      sctx.lineTo(346, 142);
      sctx.lineTo(410, 164);
      sctx.lineTo(410, 190);
      sctx.closePath();
      sctx.fill();
      sctx.strokeStyle = '#fbe8b5';
      sctx.lineWidth = 2;
      sctx.stroke();

      const bodyGrad = sctx.createLinearGradient(0, 185, 0, 680);
      bodyGrad.addColorStop(0, '#e35b4c');
      bodyGrad.addColorStop(0.11, '#32a898');
      bodyGrad.addColorStop(0.50, '#2ea091');
      bodyGrad.addColorStop(0.56, '#f6d84d');
      bodyGrad.addColorStop(1, '#f0bf35');
      sctx.fillStyle = bodyGrad;
      sctx.fillRect(0, 185, g.PF_W, 500);

      sctx.save();
      sctx.translate(214, 650);
      for (let i = 0; i < 16; i++) {
        sctx.fillStyle = i % 2 === 0 ? 'rgba(255, 250, 210, 0.22)' : 'rgba(214, 145, 16, 0.08)';
        sctx.beginPath();
        sctx.moveTo(0, 0);
        sctx.arc(0, 0, 250, Math.PI + (i * Math.PI) / 16, Math.PI + ((i + 1) * Math.PI) / 16);
        sctx.closePath();
        sctx.fill();
      }
      sctx.restore();

      sctx.save();
      sctx.fillStyle = '#1b3f82';
      sctx.beginPath();
      sctx.moveTo(20, 424);
      sctx.quadraticCurveTo(214, 456, 408, 424);
      sctx.lineTo(408, 446);
      sctx.quadraticCurveTo(214, 478, 20, 446);
      sctx.closePath();
      sctx.fill();

      sctx.fillStyle = '#ffffff';
      for (let i = 0; i < 9; i++) {
        const t = (i + 0.5) / 9;
        const sx = 28 + t * 372;
        const sy = 435 + Math.sin(t * Math.PI) * 16;
        drawStarOn(sctx, sx, sy, 5, 5.2, 2.3);
        sctx.fill();
      }
      sctx.restore();

      sctx.fillStyle = 'rgba(20, 62, 58, 0.22)';
      sctx.font = 'bold 20px Georgia, serif';
      sctx.fillText('♫', 155, 260);
      sctx.fillText('♪', 268, 262);
      sctx.fillStyle = 'rgba(130, 82, 12, 0.22)';
      sctx.fillText('♪', 102, 548);
      sctx.fillText('♫', 322, 548);
    }
    sctx.restore();

    // 2. Curved Top Arch & Side Wood Rails with Brass Trim
    sctx.save();
    sctx.strokeStyle = '#5c3114';
    sctx.lineWidth = 22;
    sctx.beginPath();
    sctx.moveTo(11, g.PF_H);
    sctx.lineTo(11, 212);
    sctx.arc(234, 212, 223, Math.PI, 0, false);
    sctx.lineTo(457, g.PF_H);
    sctx.stroke();

    sctx.strokeStyle = '#e3b859';
    sctx.lineWidth = 3;
    sctx.beginPath();
    sctx.moveTo(22, g.PF_H);
    sctx.lineTo(22, 212);
    sctx.arc(234, 212, 212, Math.PI, 0, false);
    sctx.lineTo(446, g.PF_H);
    sctx.stroke();
    sctx.restore();

    // 3. Riveted Chrome Wire Side Guides
    sctx.save();
    sctx.strokeStyle = '#eef2f6';
    sctx.lineWidth = 4.2;
    sctx.lineCap = 'round';
    for (const seg of physics.wallSegments) {
      sctx.beginPath();
      sctx.moveTo(seg.x1, seg.y1);
      sctx.lineTo(seg.x2, seg.y2);
      sctx.stroke();
    }
    sctx.restore();

    // 4. Shooter Lane Divider & Brass Strip
    sctx.fillStyle = '#5c3114';
    sctx.fillRect(g.LANE_X - 3, g.GATE_PIVOT_Y, 6, g.PF_H - g.GATE_PIVOT_Y);
    sctx.fillStyle = '#e3b859';
    sctx.fillRect(g.LANE_X - 1, g.GATE_PIVOT_Y, 2, g.PF_H - g.GATE_PIVOT_Y);

    // 5. Vintage Red "Bally" Oval Medallion
    sctx.save();
    sctx.translate(374, 608);
    sctx.rotate(-0.16);
    const ballyGrad = sctx.createRadialGradient(-4, -4, 2, 0, 0, 22);
    ballyGrad.addColorStop(0, '#ff594d');
    ballyGrad.addColorStop(1, '#9c120c');
    sctx.fillStyle = ballyGrad;
    sctx.beginPath();
    sctx.ellipse(0, 0, 20, 13, 0, 0, Math.PI * 2);
    sctx.fill();
    sctx.strokeStyle = '#f2cf78';
    sctx.lineWidth = 1.2;
    sctx.stroke();
    sctx.fillStyle = '#fff5d6';
    sctx.font = 'italic bold 10px Playfair Display, Georgia, serif';
    sctx.textAlign = 'center';
    sctx.textBaseline = 'middle';
    sctx.fillText('Bally', 0, 0.5);
    sctx.restore();

    // 6. Numbered Holes & BALL RETURN
    for (const h of physics.holes) {
      sctx.save();
      sctx.fillStyle = '#f3d47d';
      sctx.beginPath();
      sctx.arc(h.x, h.y, h.r + 3.2, 0, Math.PI * 2);
      sctx.fill();
      sctx.strokeStyle = '#5e3410';
      sctx.lineWidth = 1.5;
      sctx.stroke();

      const pocketGrad = sctx.createRadialGradient(h.x, h.y - 2, 2, h.x, h.y, h.r);
      pocketGrad.addColorStop(0, '#070504');
      pocketGrad.addColorStop(0.75, '#17100a');
      pocketGrad.addColorStop(1, '#362312');
      sctx.fillStyle = pocketGrad;
      sctx.beginPath();
      sctx.arc(h.x, h.y, h.r, 0, Math.PI * 2);
      sctx.fill();

      if (h.isReturn) {
        sctx.fillStyle = '#a81814';
        sctx.font = 'bold 11.5px Oswald, sans-serif';
        sctx.textAlign = 'center';
        sctx.textBaseline = 'alphabetic';
        sctx.fillText('BALL RETURN', h.x, h.y - 20);
      } else {
        const by = h.y + h.r + 8.5;
        sctx.fillStyle = h.badgeColor === 'red' ? '#cf231e' : '#e6a022';
        sctx.beginPath();
        sctx.arc(h.x, by, 8.8, 0, Math.PI * 2);
        sctx.fill();
        sctx.strokeStyle = '#fff3d1';
        sctx.lineWidth = 1.2;
        sctx.stroke();

        sctx.fillStyle = h.badgeColor === 'red' ? '#ffffff' : '#241205';
        sctx.font = 'bold 9.5px Oswald, sans-serif';
        sctx.textAlign = 'center';
        sctx.textBaseline = 'middle';
        sctx.fillText(String(h.num), h.x, by + 0.5);
      }
      sctx.restore();
    }

    // 7. Rubber Bumpers & Deflection Posts
    for (const p of physics.posts) {
      sctx.save();
      sctx.fillStyle = 'rgba(0, 0, 0, 0.25)';
      sctx.beginPath();
      sctx.arc(p.x + 1.5, p.y + 2, p.r + 0.5, 0, Math.PI * 2);
      sctx.fill();

      sctx.fillStyle = '#f8f0d8';
      sctx.beginPath();
      sctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      sctx.fill();
      sctx.strokeStyle = '#472a12';
      sctx.lineWidth = 1.4;
      sctx.stroke();

      sctx.fillStyle = p.color === 'red' ? '#d92620' : '#f2bc2e';
      sctx.beginPath();
      sctx.arc(p.x, p.y, p.r * 0.64, 0, Math.PI * 2);
      sctx.fill();

      sctx.fillStyle = 'rgba(255, 255, 255, 0.72)';
      sctx.beginPath();
      sctx.arc(p.x - p.r * 0.22, p.y - p.r * 0.22, p.r * 0.22, 0, Math.PI * 2);
      sctx.fill();
      sctx.restore();
    }
  }

  function loadTable(nextTable) {
    table = nextTable;
    customPlayfieldImg = null;
    if (table.assets && table.assets.playfieldImage) {
      const img = new Image();
      img.onload = () => {
        customPlayfieldImg = img;
        buildStaticCache();
      };
      img.src = table.assets.playfieldImage;
    }
    buildStaticCache();
  }

  function resize() {
    const rect = wrapper.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.max(1, Math.floor(rect.width * dpr));
    canvas.height = Math.max(1, Math.floor(rect.height * dpr));
  }

  function getCanvasTransform() {
    const g = table ? table.geometry : { PF_W: 460, PF_H: 760 };
    const totalH = g.PF_H + STATIC_TOP_PAD;
    const scale = Math.min(canvas.width / g.PF_W, canvas.height / totalH);
    const offsetX = (canvas.width - g.PF_W * scale) / 2;
    const offsetY = (canvas.height - totalH * scale) / 2 + STATIC_TOP_PAD * scale;
    return { scale, offsetX, offsetY };
  }

  function drawSteelBall(x, y, r) {
    ctx.save();
    ctx.fillStyle = 'rgba(0, 0, 0, 0.32)';
    ctx.beginPath();
    ctx.arc(x + 2, y + 2.5, r, 0, Math.PI * 2);
    ctx.fill();

    const grad = ctx.createRadialGradient(x - r * 0.32, y - r * 0.35, r * 0.12, x, y, r);
    grad.addColorStop(0, '#ffffff');
    grad.addColorStop(0.32, '#dce3ea');
    grad.addColorStop(0.75, '#6e7b88');
    grad.addColorStop(1, '#262d34');
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }

  function draw(nowMs) {
    if (!table) return;
    const g = table.geometry;
    const { scale, offsetX, offsetY } = getCanvasTransform();
    const { plungerPull, gateOpen, gateSpringAnim, nudgeShakeX, nudgeShakeY } = physics.getRenderState();

    const topExtra = offsetY / scale;
    const bottomExtra = (canvas.height - (offsetY + g.PF_H * scale)) / scale;
    const leftExtra = offsetX / scale;
    const rightExtra = (canvas.width - (offsetX + g.PF_W * scale)) / scale;

    ctx.save();
    ctx.setTransform(scale, 0, 0, scale, offsetX + nudgeShakeX * scale, offsetY + nudgeShakeY * scale);

    // 0. Seamless Full-Bleed Honey-Maple Woodgrain & Extended Lower Rails
    const fullTop = -Math.ceil(topExtra) - 6;
    const fullBot = g.PF_H + Math.ceil(bottomExtra) + 6;
    const fullLeft = -Math.ceil(leftExtra) - 6;
    const fullRight = g.PF_W + Math.ceil(rightExtra) + 6;

    const bgWood = ctx.createLinearGradient(0, fullTop, g.PF_W, fullBot);
    bgWood.addColorStop(0, '#d69d5a');
    bgWood.addColorStop(0.5, '#c28340');
    bgWood.addColorStop(1, '#9e6329');
    ctx.fillStyle = bgWood;
    ctx.fillRect(fullLeft, fullTop, fullRight - fullLeft, fullBot - fullTop);

    ctx.strokeStyle = 'rgba(72, 36, 10, 0.1)';
    ctx.lineWidth = 1.5;
    for (let x = fullLeft; x < fullRight; x += 12) {
      ctx.beginPath();
      ctx.moveTo(x, fullTop);
      ctx.lineTo(x + Math.sin(x * 0.2) * 5, fullBot);
      ctx.stroke();
    }

    if (topExtra > STATIC_TOP_PAD) {
      const topShade = ctx.createLinearGradient(0, fullTop, 0, -STATIC_TOP_PAD);
      topShade.addColorStop(0, 'rgba(62, 30, 8, 0.26)');
      topShade.addColorStop(1, 'rgba(62, 30, 8, 0)');
      ctx.fillStyle = topShade;
      ctx.fillRect(fullLeft, fullTop, fullRight - fullLeft, -STATIC_TOP_PAD - fullTop);
    }

    if (bottomExtra > 1) {
      ctx.strokeStyle = '#5c3114';
      ctx.lineWidth = 22;
      ctx.beginPath();
      ctx.moveTo(11, g.PF_H - 2);
      ctx.lineTo(11, fullBot);
      ctx.moveTo(457, g.PF_H - 2);
      ctx.lineTo(457, fullBot);
      ctx.stroke();

      ctx.strokeStyle = '#e3b859';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(22, g.PF_H - 2);
      ctx.lineTo(22, fullBot);
      ctx.moveTo(446, g.PF_H - 2);
      ctx.lineTo(446, fullBot);
      ctx.stroke();

      ctx.fillStyle = '#5c3114';
      ctx.fillRect(g.LANE_X - 3, g.PF_H - 2, 6, fullBot - g.PF_H + 4);
      ctx.fillStyle = '#e3b859';
      ctx.fillRect(g.LANE_X - 1, g.PF_H - 2, 2, fullBot - g.PF_H + 4);
    }

    // 1. Blit pre-rendered HiDPI static playfield artwork
    ctx.drawImage(staticCanvas, 0, -STATIC_TOP_PAD, g.PF_W, g.PF_H + STATIC_TOP_PAD);

    // 2. Dynamic Apron Vintage Instruction Cards
    for (const card of physics.apronCards) {
      ctx.save();
      ctx.fillStyle = 'rgba(0, 0, 0, 0.25)';
      ctx.beginPath();
      ctx.roundRect(card.x + 2, card.y + 3, card.w, card.h, 6);
      ctx.fill();

      ctx.fillStyle = card.hover ? '#fff9e6' : '#f7eed2';
      ctx.beginPath();
      ctx.roundRect(card.x, card.y, card.w, card.h, 6);
      ctx.fill();

      ctx.lineWidth = card.hover ? 2.5 : 1.5;
      ctx.strokeStyle = card.hover ? '#f0b835' : card.accent;
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      ctx.fillStyle = card.accent;
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.fillText(card.title, card.x + card.w / 2, card.y + 15);

      ctx.fillStyle = '#332417';
      ctx.font = '600 7.6px Inter, sans-serif';
      card.lines.forEach((line, idx) => {
        ctx.fillText(line, card.x + card.w / 2, card.y + 28 + idx * 10.2);
      });

      ctx.fillStyle = card.accent;
      ctx.font = 'bold 7.5px Oswald, sans-serif';
      ctx.fillText(card.cta, card.x + card.w / 2, card.y + card.h - 6);
      ctx.restore();
    }

    // 3. One-way spring-loaded wire gate
    ctx.save();
    ctx.translate(g.LANE_X, g.GATE_PIVOT_Y);
    ctx.fillStyle = '#d4a64a';
    ctx.beginPath();
    ctx.arc(0, 0, 5.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#3b2410';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    const swingAngle = -0.26 - gateOpen * 0.65 - gateSpringAnim * 0.45;
    ctx.rotate(swingAngle);
    ctx.strokeStyle = '#f2f6fa';
    ctx.lineWidth = 3.2;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(0, 0);
    ctx.lineTo(0, -56);
    ctx.stroke();
    ctx.fillStyle = '#db2b25';
    ctx.beginPath();
    ctx.arc(0, -55, 3.5, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();

    // 4. Lower Side Star Rollover Targets
    for (const st of physics.starTargets) {
      const isLit = !state.tilted && ((st.id === 'spot25' && state.spot25Lit) || (st.id === 'spot10' && state.spot10Lit));
      ctx.save();
      if (isLit || st.flash > 0.1) {
        ctx.fillStyle = st.id === 'spot25' ? 'rgba(255, 190, 59, 0.38)' : 'rgba(255, 77, 59, 0.38)';
        ctx.beginPath();
        ctx.arc(st.x, st.y, st.r + 7 + st.flash * 5, 0, Math.PI * 2);
        ctx.fill();
      }
      drawStarOn(ctx, st.x, st.y, 5, st.r, st.r * 0.48);
      ctx.fillStyle = isLit ? (st.id === 'spot25' ? '#fff099' : '#ff9a8a') : '#e3c766';
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = '#8f241e';
      ctx.stroke();

      ctx.textAlign = 'center';
      ctx.textBaseline = 'alphabetic';
      ctx.lineJoin = 'round';
      ctx.lineWidth = 3;
      ctx.strokeStyle = 'rgba(255, 248, 210, 0.92)';
      ctx.font = 'bold 9.5px Oswald, sans-serif';
      ctx.strokeText('HIT WHEN LIT', st.x, st.y - 36);
      ctx.fillStyle = '#24140a';
      ctx.fillText('HIT WHEN LIT', st.x, st.y - 36);
      ctx.font = 'bold 11px Oswald, sans-serif';
      ctx.strokeText(st.label, st.x, st.y - 24);
      ctx.fillStyle = '#b81d18';
      ctx.fillText(st.label, st.x, st.y - 24);
      ctx.restore();
    }

    // 5. Settled Balls & Last-Drop Hole Highlight
    for (const sb of physics.settledBalls) {
      if (!state.tilted && state.lastLitNumber === sb.num) {
        const pulse = 0.5 + 0.5 * Math.sin(nowMs * 0.008);
        ctx.save();
        ctx.strokeStyle = '#ffffff';
        ctx.lineWidth = 4;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 3.5 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.strokeStyle = '#ff251a';
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.arc(sb.x, sb.y, g.HOLE_R + 6 + pulse * 1.5, 0, Math.PI * 2);
        ctx.stroke();
        ctx.restore();
      }
      drawSteelBall(sb.x, sb.y, g.BALL_R * 0.92);
    }

    // 6. Covered Shooter Rod & Rubber-Tipped Plunger
    const rodTopY = g.PF_H - 84 + plungerPull * 38;
    ctx.save();
    ctx.fillStyle = '#d4dce3';
    ctx.fillRect(g.LANE_CENTER - 3, rodTopY + 8, 6, g.PF_H - rodTopY);
    ctx.fillStyle = '#242220';
    ctx.beginPath();
    ctx.roundRect(g.LANE_CENTER - 7, rodTopY, 14, 10, 3);
    ctx.fill();
    ctx.fillStyle = '#4a240e';
    ctx.beginPath();
    ctx.roundRect(g.LANE_CENTER - 13, g.PF_H - 42, 26, 44, 4);
    ctx.fill();
    ctx.strokeStyle = '#e3b859';
    ctx.lineWidth = 1.8;
    ctx.stroke();
    ctx.restore();

    // 7. Active Steel Pinball
    if (physics.ball.active) {
      drawSteelBall(physics.ball.x, physics.ball.y, g.BALL_R);
    }

    ctx.restore();
  }

  return { loadTable, resize, getCanvasTransform, draw };
}
EOF

# =============================================================================
# 9. BACKGLASS UI CONTROLLER (www/js/ui/backglass.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/ui/backglass.js"
import {
  getCellNumber,
  evaluateWins,
  areKnobsUnlocked,
  isAllMaxed
} from '../engine/bingoRules.js';

const FLASH_LAMP_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds5x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10',
  'lampExtra1', 'lampExtra2', 'lampExtra3'
];
const BET_SCAN_IDS = [
  'odds1x', 'odds2x', 'odds3x', 'odds5x',
  'lampMagicLines', 'lampBefore4th', 'lampBefore5th',
  'lampSpot25', 'lampSpot10'
];
const EXTRA_SCAN_IDS = ['lampExtra1', 'lampExtra2', 'lampExtra3'];

export function createBackglassUI({ state, getTable, audio, physics, onStartNewGame }) {
  let creditAnimTimer = null;
  let betFlashTimer = null;
  let pendingBetCommit = null;

  function initCreditWheels() {
    for (let w = 0; w < 3; w++) {
      const strip = document.getElementById(`creditWheel${w}`);
      if (!strip) continue;
      strip.innerHTML = '';
      for (let d = 0; d <= 9; d++) {
        const div = document.createElement('div');
        div.className = 'credit-digit';
        div.textContent = d;
        strip.appendChild(div);
      }
    }
    renderCreditWheels(state.credits);
  }

  function renderCreditWheels(val) {
    const clamped = Math.max(0, Math.min(999, Math.floor(val)));
    const str = String(clamped).padStart(3, '0');
    for (let w = 0; w < 3; w++) {
      const digit = parseInt(str[w], 10);
      const strip = document.getElementById(`creditWheel${w}`);
      if (strip) strip.style.transform = `translateY(${-digit * 28}px)`;
    }
  }

  function animateCreditsTo(target, withSound = false) {
    if (creditAnimTimer) clearInterval(creditAnimTimer);
    creditAnimTimer = setInterval(() => {
      if (state.displayedCredits === target) {
        clearInterval(creditAnimTimer);
        creditAnimTimer = null;
        return;
      }
      state.displayedCredits += state.displayedCredits < target ? 1 : -1;
      renderCreditWheels(state.displayedCredits);
      if (withSound) audio.playCounterStep();
    }, 65);
  }

  function setStatus(msg) {
    const el = document.getElementById('statusTicker');
    if (el) el.textContent = msg;
  }

  function clearBetFlashClasses() {
    FLASH_LAMP_IDS.forEach(id => {
      const el = document.getElementById(id);
      if (el) el.classList.remove('lamp-flash-step');
    });
  }

  function flushPendingBetFlash() {
    if (betFlashTimer) {
      clearInterval(betFlashTimer);
      betFlashTimer = null;
    }
    clearBetFlashClasses();
    if (pendingBetCommit) {
      const commitFn = pendingBetCommit;
      pendingBetCommit = null;
      commitFn();
    }
  }

  function triggerAwardBurst(lampIds) {
    lampIds.forEach(id => {
      const el = document.getElementById(id);
      if (!el) return;
      el.classList.remove('lamp-flash-award');
      void el.offsetWidth;
      el.classList.add('lamp-flash-award');
    });
  }

  function applyTableTheme(table) {
    document.title = `${table.manufacturer} — ${table.name} Bingo Pinball`;
    const titleEl = document.getElementById('marqueeTitle');
    const mfgEl = document.getElementById('marqueeMfg');
    if (titleEl) titleEl.textContent = table.name;
    if (mfgEl) mfgEl.textContent = table.manufacturer;

    const root = document.documentElement.style;
    if (table.theme?.glassBg) root.setProperty('--glass-bg', table.theme.glassBg);
    if (table.theme?.marqueeBg) root.setProperty('--marquee-bg', table.theme.marqueeBg);

    const panel = document.getElementById('backglassPanel');
    if (panel) {
      if (table.assets?.backglassImage) {
        panel.style.backgroundImage = `url('${table.assets.backglassImage}')`;
      } else {
        panel.style.backgroundImage = '';
      }
    }
  }

  function openModal(id, focusSectionId = null) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    if (focusSectionId) {
      const sec = document.getElementById(focusSectionId);
      if (sec) sec.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
  }

  function closeModal(id) {
    const modal = document.getElementById(id);
    if (!modal) return;
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }

  function applyInclination(deg) {
    const clamped = Math.max(0.2, Math.min(6.0, parseFloat(deg) || 0.7));
    state.inclinationDeg = Math.round(clamped * 10) / 10;
    document.getElementById('inclinationSlider').value = state.inclinationDeg;
    document.getElementById('inclinationReadout').textContent = `${state.inclinationDeg.toFixed(1)}°`;
    document.getElementById('inclinationBadge').textContent = `${state.inclinationDeg.toFixed(1)}°`;
    const pct = ((state.inclinationDeg - 0.2) / (6.0 - 0.2)) * 84;
    document.getElementById('spiritBubble').style.left = `${Math.max(4, Math.min(84, pct))}%`;
  }

  function updateUI() {
    const table = getTable();
    const grid = document.getElementById('bingoGrid');
    grid.innerHTML = '';
    for (let r = 0; r < 5; r++) {
      for (let c = 0; c < 5; c++) {
        const num = getCellNumber(state, r, c);
        const cell = document.createElement('div');
        cell.className = 'bingo-cell text-lg sm:text-2xl';
        if (c < 3 && table.features.magicLines) cell.classList.add('magic-col');
        if (!state.tilted && state.litNumbers.has(num)) cell.classList.add('lit');
        if (!state.tilted && state.winCells.has(`${r},${c}`)) cell.classList.add('win-line');
        if (!state.tilted && state.lastLitNumber === num) cell.classList.add('last-drop');
        cell.textContent = num;
        grid.appendChild(cell);
      }
    }

    const dirLabels = ['UP', '↓1', '↓2', '↑2', '↑1'];
    for (let c = 0; c < 3; c++) {
      const el = document.getElementById(`colDir${c}`);
      if (el) el.textContent = dirLabels[state.colOffsets[c]];
    }

    const knobsOk = areKnobsUnlocked(state, table);
    document.getElementById('lampMagicLines').classList.toggle('lamp-amber-lit', !state.tilted && state.magicLinesLevel > 0);
    document.getElementById('lampBefore4th').classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 1);
    document.getElementById('lampBefore5th').classList.toggle('lamp-red-lit', !state.tilted && state.magicLinesLevel >= 2);
    document.getElementById('lampTurnKnobs').classList.toggle('lamp-green-lit', knobsOk);

    for (let c = 0; c < 3; c++) {
      document.getElementById(`knob${c}Up`).disabled = !knobsOk;
      document.getElementById(`knob${c}Down`).disabled = !knobsOk;
    }

    const mult = table.oddsSteps[state.oddsIndex];
    table.oddsSteps.forEach((m, idx) => {
      const el = document.getElementById(`odds${m}x`);
      if (el) el.classList.toggle('lamp-amber-lit', !state.tilted && idx <= state.oddsIndex);
    });
    document.getElementById('pay3').textContent = `${table.payouts[3] * mult} CR`;
    document.getElementById('pay4').textContent = `${table.payouts[4] * mult} CR`;
    document.getElementById('pay5').textContent = `${table.payouts[5] * mult} CR`;

    document.getElementById('lampSpot25').classList.toggle('lamp-amber-lit', !state.tilted && state.spot25Lit);
    document.getElementById('lampSpot10').classList.toggle('lamp-red-lit', !state.tilted && state.spot10Lit);

    for (let i = 1; i <= 3; i++) {
      document.getElementById(`lampExtra${i}`).classList.toggle('lamp-amber-lit', state.extraBallsAwarded >= i);
    }

    document.getElementById('gamesPlayedDisplay').textContent = String(state.gamesPlayed).padStart(3, '0');
    document.getElementById('ballsLeftDisplay').textContent = String(state.ballsRemaining).padStart(2, '0');
    document.getElementById('winDisplay').textContent = String(state.currentWin).padStart(3, '0');
    document.getElementById('lampDanger').classList.toggle('lamp-amber-lit', state.tiltMeter >= 55 && !state.tilted);
    document.getElementById('lampTilt').classList.toggle('lamp-red-lit', state.tilted);
    document.getElementById('tiltBar').style.width = `${state.tiltMeter}%`;

    const btnBet = document.getElementById('btnBet');
    btnBet.textContent = state.phase === 'EXTRA_OR_COLLECT' ? 'NEW GAME (1 CR)' : 'BET / ADVANCE (1 CR)';
    btnBet.disabled = state.phase === 'PLAYING' || state.phase === 'PAYING';

    const btnExtra = document.getElementById('btnExtraBall');
    btnExtra.disabled = !(state.phase === 'EXTRA_OR_COLLECT' && state.extraBallsAwarded < table.features.extraBallsMax && !state.tilted);

    const btnCollect = document.getElementById('btnCollect');
    btnCollect.disabled = !(state.currentWin > 0 && state.phase === 'EXTRA_OR_COLLECT');

    const btnLaunch = document.getElementById('btnLaunch');
    btnLaunch.disabled = !(physics.ball.active && physics.ball.inLane);
  }

  function handleBetAdvance() {
    const table = getTable();
    audio.ensureContext();
    flushPendingBetFlash();

    if (state.phase === 'EXTRA_OR_COLLECT') {
      if (state.currentWin > 0) {
        collectWin(true);
        return;
      }
      onStartNewGame(true);
      return;
    }

    if (state.phase !== 'BETTING' || state.ballsShot > 0) {
      setStatus('BETTING LOCKED AFTER BALL 1 IS SHOT!');
      return;
    }

    if (state.stopWhenMaxed && isAllMaxed(state, table)) {
      setStatus('ALL FEATURES & ODDS MAXED OUT! READY TO LAUNCH BALL 1!');
      return;
    }

    if (!state.freePlay && state.credits < 1) {
      setStatus('NO CREDITS LEFT! PRESS +10 CREDITS TO CONTINUE.');
      return;
    }

    if (!state.freePlay) {
      state.credits -= 1;
      animateCreditsTo(state.credits, true);
    }

    audio.playRelayClick(1.15);

    const upgrades = [];
    if (state.oddsIndex < table.oddsSteps.length - 1) upgrades.push('odds');
    if (table.features.magicLines && state.magicLinesLevel < 2) upgrades.push('magic');
    if (!state.spot25Lit) upgrades.push('spot25');
    if (!state.spot10Lit) upgrades.push('spot10');

    if (upgrades.length === 0) {
      setStatus('ALL FEATURES MAXED! SHOOT BALL 1!');
      updateUI();
      return;
    }

    const earnedCount =
      state.oddsIndex +
      state.magicLinesLevel +
      (state.spot25Lit ? 1 : 0) +
      (state.spot10Lit ? 1 : 0);
    const advanceChance = Math.max(0.32, 0.62 - earnedCount * 0.05);
    const didAdvance = Math.random() < advanceChance;
    const pick = didAdvance ? upgrades[Math.floor(Math.random() * upgrades.length)] : null;

    const commitAward = () => {
      if (!pick) {
        audio.playRelayClick(0.82);
        setStatus('NO ADVANCE THIS CREDIT — FEED ANOTHER (1 CR) OR SHOOT BALL 1!');
        updateUI();
        return;
      }

      let awardLampIds = [];
      let dingPitch = 1.0;

      if (pick === 'odds') {
        state.oddsIndex++;
        const m = table.oddsSteps[state.oddsIndex];
        awardLampIds = [`odds${m}x`];
        dingPitch = 0.96 + state.oddsIndex * 0.08;
        setStatus(`ODDS STEPPED UP TO ${m}X!`);
      } else if (pick === 'magic') {
        state.magicLinesLevel++;
        awardLampIds = state.magicLinesLevel === 1
          ? ['lampMagicLines', 'lampBefore4th', 'lampTurnKnobs']
          : ['lampMagicLines', 'lampBefore5th', 'lampTurnKnobs'];
        dingPitch = state.magicLinesLevel === 1 ? 1.08 : 1.18;
        setStatus(state.magicLinesLevel === 1
          ? 'MAGIC LINES LIT! TURN KNOBS BEFORE 4TH BALL!'
          : 'MAGIC LINES UPGRADED! TURN KNOBS BEFORE 5TH BALL!');
      } else if (pick === 'spot25') {
        state.spot25Lit = true;
        awardLampIds = ['lampSpot25'];
        dingPitch = 1.12;
        setStatus('★ SPOTS 25 LIT! ROLL OVER LEFT STAR TO SPOT #25 FREE!');
      } else if (pick === 'spot10') {
        state.spot10Lit = true;
        awardLampIds = ['lampSpot10'];
        dingPitch = 1.22;
        setStatus('★ SPOTS 10 LIT! ROLL OVER RIGHT STAR TO SPOT #10 FREE!');
      }

      updateUI();
      triggerAwardBurst(awardLampIds);
      audio.playStepperDing(dingPitch);
    };

    pendingBetCommit = commitAward;
    let step = 0;
    const totalSteps = 5;
    const scanPool = [...BET_SCAN_IDS];
    setStatus('STEPPING RELAY...');

    const flashOneStep = () => {
      clearBetFlashClasses();
      const id1 = scanPool[(step * 2 + Math.floor(Math.random() * 3)) % scanPool.length];
      const id2 = scanPool[(step * 2 + 4) % scanPool.length];
      const el1 = document.getElementById(id1);
      const el2 = document.getElementById(id2);
      if (el1) el1.classList.add('lamp-flash-step');
      if (el2) el2.classList.add('lamp-flash-step');
      audio.playStepperTick(step);
      step++;

      if (step >= totalSteps) {
        clearInterval(betFlashTimer);
        betFlashTimer = null;
        setTimeout(() => flushPendingBetFlash(), 45);
      }
    };

    flashOneStep();
    betFlashTimer = setInterval(flashOneStep, 55);
  }

  function handleExtraBall() {
    const table = getTable();
    audio.ensureContext();
    flushPendingBetFlash();

    if (state.phase !== 'EXTRA_OR_COLLECT' || state.extraBallsAwarded >= table.features.extraBallsMax || state.tilted) return;
    if (!state.freePlay && state.credits < 1) {
      setStatus('OUT OF CREDITS FOR EXTRA BALL! PRESS +10 CREDITS.');
      return;
    }

    if (!state.freePlay) {
      state.credits -= 1;
      animateCreditsTo(state.credits, true);
    }

    state.extraBallAttempts++;
    audio.playRelayClick(1.22);

    const awardChances = [0.55, 0.45, 0.35];
    const wonExtra = Math.random() < (awardChances[state.extraBallsAwarded] ?? 0.35);

    const commitExtraBall = () => {
      if (wonExtra) {
        state.extraBallsAwarded++;
        state.ballsRemaining = 1;
        state.phase = 'PLAYING';
        physics.spawnBallInLane();
        updateUI();
        triggerAwardBurst([`lampExtra${state.extraBallsAwarded}`]);
        audio.playStepperDing(1.12 + state.extraBallsAwarded * 0.08);
        setStatus(`EXTRA BALL #${state.extraBallsAwarded} LIT! LAUNCH NOW!`);
      } else {
        audio.playRelayClick(0.85);
        setStatus('NO EXTRA BALL THIS CREDIT — TRY AGAIN (1 CR), COLLECT WIN, OR NEW GAME.');
        updateUI();
      }
    };

    pendingBetCommit = commitExtraBall;
    let step = 0;
    const totalSteps = 6;
    setStatus('CHECKING EXTRA BALL RELAY...');

    const flashExtraStep = () => {
      clearBetFlashClasses();
      const activeIdx = (step + Math.floor(Math.random() * 2)) % EXTRA_SCAN_IDS.length;
      const el = document.getElementById(EXTRA_SCAN_IDS[activeIdx]);
      if (el) el.classList.add('lamp-flash-step');
      audio.playStepperTick(step);
      step++;

      if (step >= totalSteps) {
        clearInterval(betFlashTimer);
        betFlashTimer = null;
        setTimeout(() => flushPendingBetFlash(), 55);
      }
    };

    flashExtraStep();
    betFlashTimer = setInterval(flashExtraStep, 60);
  }

  function collectWin(autoNewGame = false) {
    if (state.currentWin <= 0 || state.phase === 'PAYING') return;
    const prize = state.currentWin;
    state.phase = 'PAYING';
    state.credits = Math.min(999, state.credits + prize);
    state.currentWin = 0;
    animateCreditsTo(state.credits, true);
    audio.playWinChime();
    setStatus(`PAID ${prize} CREDITS! PRESS BET / ADVANCE FOR NEXT GAME.`);
    updateUI();

    setTimeout(() => {
      state.phase = 'EXTRA_OR_COLLECT';
      if (autoNewGame) onStartNewGame(true);
      else updateUI();
    }, 650);
  }

  function slideMagicColumn(colIndex, dir) {
    const table = getTable();
    if (!areKnobsUnlocked(state, table)) return;
    state.colOffsets[colIndex] = (state.colOffsets[colIndex] + dir + 5) % 5;
    audio.playKnobSlide();
    evaluateWins(state, table);
    updateUI();
  }

  return {
    initCreditWheels,
    animateCreditsTo,
    setStatus,
    flushPendingBetFlash,
    applyTableTheme,
    openModal,
    closeModal,
    applyInclination,
    updateUI,
    handleBetAdvance,
    handleExtraBall,
    collectWin,
    slideMagicColumn
  };
}
EOF

# =============================================================================
# 10. MULTI-TABLE SWITCHER MODAL (www/js/ui/tableSelector.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/ui/tableSelector.js"
export function initTableSelector({ tables, getActiveId, onSelectTable, openModal, closeModal }) {
  const listEl = document.getElementById('tablesList');
  const openBtn = document.getElementById('openTablesBtn');
  const closeBtn = document.getElementById('closeTablesBtn');

  function renderList() {
    if (!listEl) return;
    const activeId = getActiveId();
    listEl.innerHTML = '';

    tables.forEach(t => {
      const isCurrent = t.id === activeId;
      const btn = document.createElement('button');
      btn.className = `w-full text-left p-3 rounded-xl border transition ${
        isCurrent
          ? 'bg-amber-500/20 border-amber-300 text-amber-100'
          : 'bg-stone-800/80 border-stone-600 hover:border-amber-400 text-stone-200'
      }`;
      btn.innerHTML = `
        <div class="flex items-center justify-between">
          <span class="font-oswald text-base tracking-wider font-bold text-amber-300">${t.name}</span>
          <span class="text-[11px] font-oswald px-2 py-0.5 rounded bg-black/50 text-amber-200">${isCurrent ? 'ACTIVE' : t.manufacturer}</span>
        </div>
        <p class="text-xs text-stone-300 mt-1">${t.description}</p>
      `;
      btn.addEventListener('click', () => {
        if (!isCurrent) onSelectTable(t.id);
        closeModal('tablesModal');
      });
      listEl.appendChild(btn);
    });
  }

  if (openBtn) {
    openBtn.addEventListener('click', () => {
      renderList();
      openModal('tablesModal');
    });
  }
  if (closeBtn) {
    closeBtn.addEventListener('click', () => closeModal('tablesModal'));
  }
}
EOF

# =============================================================================
# 11. SHARED INPUT CONTROLLER (www/js/engine/input.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/engine/input.js"
export function bindInputs({ canvas, audio, state, physics, renderer, backglass }) {
  let isDraggingPlunger = false;
  let dragStartY = 0;

  function getLogicalPointer(e) {
    const rect = canvas.getBoundingClientRect();
    const dpr = canvas.width / Math.max(1, rect.width);
    const cx = (e.clientX - rect.left) * dpr;
    const cy = (e.clientY - rect.top) * dpr;
    const { scale, offsetX, offsetY } = renderer.getCanvasTransform();
    return {
      x: (cx - offsetX) / scale,
      y: (cy - offsetY) / scale
    };
  }

  canvas.addEventListener('pointerdown', (e) => {
    audio.ensureContext();
    const pt = getLogicalPointer(e);

    for (const card of physics.apronCards) {
      if (pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h) {
        audio.playRelayClick(1.2);
        backglass.openModal('helpModal', card.id === 'stars' ? 'ruleSectionStars' : 'ruleSectionMagic');
        return;
      }
    }

    const g = physics.getTable().geometry;
    if (physics.ball.active && physics.ball.inLane && pt.x >= g.LANE_X - 8 && pt.y >= 460) {
      isDraggingPlunger = true;
      dragStartY = pt.y;
      canvas.setPointerCapture(e.pointerId);
    }
  });

  canvas.addEventListener('pointermove', (e) => {
    const pt = getLogicalPointer(e);
    let hoveringCard = false;
    for (const card of physics.apronCards) {
      card.hover = pt.x >= card.x && pt.x <= card.x + card.w && pt.y >= card.y && pt.y <= card.y + card.h;
      if (card.hover) hoveringCard = true;
    }

    const g = physics.getTable().geometry;
    const hoveringPlunger = physics.ball.active && physics.ball.inLane && pt.x >= g.LANE_X - 8 && pt.y >= 460;
    canvas.style.cursor = hoveringCard ? 'pointer' : (hoveringPlunger || isDraggingPlunger ? 'ns-resize' : 'default');

    if (isDraggingPlunger) {
      physics.setPlungerPull((pt.y - dragStartY) / 70);
    }
  });

  const endDrag = () => {
    if (isDraggingPlunger) {
      isDraggingPlunger = false;
      physics.releasePlunger();
    }
  };
  canvas.addEventListener('pointerup', endDrag);
  canvas.addEventListener('pointercancel', endDrag);

  // Backglass & Apron Controls
  document.getElementById('btnBet').addEventListener('click', () => backglass.handleBetAdvance());
  document.getElementById('btnExtraBall').addEventListener('click', () => backglass.handleExtraBall());
  document.getElementById('btnCollect').addEventListener('click', () => backglass.collectWin(false));
  document.getElementById('btnInsertCoin').addEventListener('click', () => {
    audio.ensureContext();
    state.credits = Math.min(999, state.credits + 10);
    backglass.animateCreditsTo(state.credits, true);
    backglass.setStatus('+10 CREDITS ADDED! PRESS BET / ADVANCE OR LAUNCH!');
  });

  const btnLaunch = document.getElementById('btnLaunch');
  btnLaunch.addEventListener('pointerdown', (e) => {
    e.preventDefault();
    audio.ensureContext();
    if (physics.ball.active && physics.ball.inLane) physics.setPullingPlunger(true);
  });
  const releaseBtnLaunch = (e) => {
    e.preventDefault();
    if (physics.isPullingPlunger()) physics.releasePlunger();
  };
  btnLaunch.addEventListener('pointerup', releaseBtnLaunch);
  btnLaunch.addEventListener('pointerleave', () => {
    if (physics.isPullingPlunger()) physics.releasePlunger();
  });

  document.getElementById('btnNudgeLeft').addEventListener('click', () => physics.applyNudge(-1, -0.25));
  document.getElementById('btnNudgeUp').addEventListener('click', () => physics.applyNudge(0, -1));
  document.getElementById('btnNudgeRight').addEventListener('click', () => physics.applyNudge(1, -0.25));

  // Magic Lines Knobs (▲ moves numbers UP, ▼ moves numbers DOWN)
  for (let c = 0; c < 3; c++) {
    document.getElementById(`knob${c}Up`).addEventListener('click', () => backglass.slideMagicColumn(c, -1));
    document.getElementById(`knob${c}Down`).addEventListener('click', () => backglass.slideMagicColumn(c, 1));
  }

  // Mute, Settings & Help Modals
  document.getElementById('muteBtn').addEventListener('click', (e) => {
    audio.muted = !audio.muted;
    e.currentTarget.textContent = audio.muted ? '🔇' : '🔊';
  });
  document.getElementById('openSettingsBtn').addEventListener('click', () => backglass.openModal('settingsModal'));
  document.getElementById('closeSettingsBtn').addEventListener('click', () => backglass.closeModal('settingsModal'));
  document.getElementById('doneSettingsBtn').addEventListener('click', () => backglass.closeModal('settingsModal'));
  document.getElementById('closeHelpBtn').addEventListener('click', () => backglass.closeModal('helpModal'));
  document.getElementById('doneHelpBtn').addEventListener('click', () => backglass.closeModal('helpModal'));

  document.getElementById('inclinationSlider').addEventListener('input', (e) => backglass.applyInclination(e.target.value));
  document.querySelectorAll('.pitch-preset').forEach(btn => {
    btn.addEventListener('click', () => backglass.applyInclination(btn.dataset.pitch));
  });
  document.getElementById('chkStopWhenMaxed').addEventListener('change', (e) => {
    state.stopWhenMaxed = e.target.checked;
  });
  document.getElementById('chkFreePlay').addEventListener('change', (e) => {
    state.freePlay = e.target.checked;
  });

  // Keyboard Controls
  window.addEventListener('keydown', (e) => {
    if (e.code === 'Space' && !e.repeat && physics.ball.active && physics.ball.inLane) {
      e.preventDefault();
      audio.ensureContext();
      physics.setPullingPlunger(true);
    } else if (e.code === 'ArrowLeft' || e.code === 'KeyA') {
      physics.applyNudge(-1, -0.25);
    } else if (e.code === 'ArrowRight' || e.code === 'KeyD') {
      physics.applyNudge(1, -0.25);
    } else if (e.code === 'ArrowUp' || e.code === 'KeyW') {
      physics.applyNudge(0, -1);
    }
  });
  window.addEventListener('keyup', (e) => {
    if (e.code === 'Space' && physics.isPullingPlunger()) {
      e.preventDefault();
      physics.releasePlunger();
    }
  });

  window.addEventListener('resize', () => renderer.resize());
}
EOF

# =============================================================================
# 12. MAIN APPLICATION ENTRYPOINT (www/js/main.js)
# =============================================================================
cat <<'EOF' > "${WWW_DIR}/js/main.js"
import { TABLES, DEFAULT_TABLE_ID, getTableById } from '../tables/registry.js';
import { VintageAudioEngine } from './engine/audio.js';
import { createGameState, generateBingoCard, evaluateWins } from './engine/bingoRules.js';
import { createPhysicsEngine } from './engine/physics.js';
import { createPlayfieldRenderer } from './engine/renderer.js';
import { bindInputs } from './engine/input.js';
import { createBackglassUI } from './ui/backglass.js';
import { initTableSelector } from './ui/tableSelector.js';

const audio = new VintageAudioEngine();
const state = createGameState();
let activeTable = getTableById(DEFAULT_TABLE_ID);

const canvas = document.getElementById('playfieldCanvas');
const wrapper = document.getElementById('playfieldWrapper');

let backglass = null;

const physics = createPhysicsEngine({
  state,
  audio,
  onBeforeLaunch: () => backglass.flushPendingBetFlash(),
  onUiUpdate: () => backglass.updateUI(),
  onStatus: (msg) => backglass.setStatus(msg),
  onStarHit: (st) => {
    if (!state.litNumbers.has(st.num)) {
      state.litNumbers.add(st.num);
      state.lastLitNumber = st.num;
      evaluateWins(state, activeTable);
      audio.playStarSpot();
      backglass.setStatus(`★ ${st.label} HIT! #${st.num} SPOTTED FREE ON BINGO CARD!`);
      backglass.updateUI();
    }
  },
  onBallDrop: (hole) => {
    if (hole.isReturn) {
      audio.playStarSpot();
      state.ballsRemaining += 1;
      state.ballsShot = Math.max(0, state.ballsShot - 1);
      backglass.setStatus('BALL RETURN! SHOOT AGAIN FOR FREE!');
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 420);
      return;
    }

    audio.playHoleDrop();
    if (!state.tilted) {
      state.litNumbers.add(hole.num);
      state.lastLitNumber = hole.num;
      evaluateWins(state, activeTable);
    }

    if (state.ballsRemaining > 0) {
      backglass.setStatus(`BALL IN #${hole.num}! ${state.ballsRemaining} BALL${state.ballsRemaining === 1 ? '' : 'S'} LEFT.`);
      backglass.updateUI();
      setTimeout(() => {
        physics.spawnBallInLane();
        backglass.updateUI();
      }, 420);
    } else {
      state.phase = 'EXTRA_OR_COLLECT';
      if (state.tilted) {
        backglass.setStatus('GAME OVER (TILT). PRESS NEW GAME (1 CR) TO PLAY AGAIN.');
      } else if (state.currentWin > 0) {
        audio.playWinChime();
        backglass.setStatus(`WINNER! ${state.currentWin} CREDITS! PRESS COLLECT WIN OR TRY EXTRA BALL!`);
      } else {
        backglass.setStatus('5 BALLS COMPLETE! TRY EXTRA BALL (1 CR) OR PRESS NEW GAME.');
      }
      backglass.updateUI();
    }
  }
});

const renderer = createPlayfieldRenderer(canvas, wrapper, state, physics);

function startNewGame(spendCredit = true) {
  backglass.flushPendingBetFlash();
  if (spendCredit && !state.freePlay) {
    if (state.credits < 1) {
      backglass.setStatus('NO CREDITS! PRESS +10 CREDITS TO PLAY.');
      backglass.updateUI();
      return;
    }
    state.credits -= 1;
    backglass.animateCreditsTo(state.credits, true);
  }

  state.gamesPlayed += 1;
  state.ballsRemaining = 5;
  state.ballsShot = 0;
  state.extraBallsAwarded = 0;
  state.extraBallAttempts = 0;
  state.oddsIndex = 0;
  state.magicLinesLevel = 0;
  state.spot25Lit = false;
  state.spot10Lit = false;
  state.litNumbers.clear();
  state.lastLitNumber = null;
  state.winCells.clear();
  state.currentWin = 0;
  state.phase = 'BETTING';
  state.tilted = false;
  state.tiltMeter = 0;

  physics.resetBalls();
  generateBingoCard(state);
  physics.spawnBallInLane();
  audio.playRelayClick(0.95);
  backglass.setStatus('NEW GAME! PRESS BET / ADVANCE (1 CR) FOR MAGIC LINES & ODDS, OR SHOOT!');
  backglass.updateUI();
}

backglass = createBackglassUI({
  state,
  getTable: () => activeTable,
  audio,
  physics,
  onStartNewGame: startNewGame
});

function loadActiveTable(tableId) {
  activeTable = getTableById(tableId);
  backglass.applyTableTheme(activeTable);
  physics.loadTable(activeTable);
  renderer.loadTable(activeTable);
  renderer.resize();
  startNewGame(false);
}

initTableSelector({
  tables: TABLES,
  getActiveId: () => activeTable.id,
  onSelectTable: (id) => loadActiveTable(id),
  openModal: (id) => backglass.openModal(id),
  closeModal: (id) => backglass.closeModal(id)
});

bindInputs({ canvas, audio, state, physics, renderer, backglass });

// Fixed-Timestep 60Hz Game Loop
let lastFrameTime = 0;
let accumulator = 0;
const FIXED_DT = 1 / 60;

function gameLoop(nowMs) {
  if (!lastFrameTime) lastFrameTime = nowMs;
  const elapsed = Math.min(0.05, (nowMs - lastFrameTime) / 1000);
  lastFrameTime = nowMs;
  accumulator += elapsed;

  while (accumulator >= FIXED_DT) {
    physics.update(FIXED_DT);
    accumulator -= FIXED_DT;
  }

  renderer.draw(nowMs);
  requestAnimationFrame(gameLoop);
}

// Boot immediately when DOM is ready (ES modules are deferred and can miss window 'load')
function boot() {
  backglass.initCreditWheels();
  backglass.applyInclination(state.inclinationDeg);
  loadActiveTable(activeTable.id);

  if (typeof ResizeObserver !== 'undefined') {
    const ro = new ResizeObserver(() => renderer.resize());
    ro.observe(wrapper);
  }
  requestAnimationFrame(() => renderer.resize());
  requestAnimationFrame(gameLoop);
}

if (document.readyState === 'loading') {
  window.addEventListener('DOMContentLoaded', boot, { once: true });
} else {
  boot();
}
EOF

echo "✅ Done! Modular multi-table Bingo Pinball project generated in ${WWW_DIR}/"
echo "   Serve via Docker (http://<NAS-IP>:8080) or build with Tauri Android."