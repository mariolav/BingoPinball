#!/usr/bin/env python3
"""
v3.8.2 Complete Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.8.0 or v3.8.1 (100% self-contained & idempotent):
  1. 4-Digit Mechanical Credit Counter (0000-9999) across index.html,
     backglass.js, input.js, and main.js.
  2. Live Synchronized Payout Countdown: during COLLECT WIN, the bottom WON
     display decrements in real time as credits increment (and preserves any
     remaining balance in WON if the 4-digit reel hits 9999).
  3. Authentic 1950s Mechanical "Toc" Sound: saves the previous counter tone
     as playCounterStepClassic() in js/engine/audio.js and upgrades
     playCounterStep() to a vintage electromechanical solenoid "toc".
  4. Top-Right 📜 HISTORY Button & Prohibition Story Modal: adds a vintage
     History button at the top-right corner of the playfield that opens a
     formatted modal telling "The Prohibition Story of Bingo Pinball".
  5. Ensures the 5-4-3 payout list order and centered 8X side medallion wings
     are intact, and bumps version badge & cache-busters to v3.8.2.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v382.py
  python3 patch_v382.py && ./Deploy.sh push "v3.8.2: 4-digit credits, live WON countdown, mechanical toc & History modal"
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
    p.write_text(content, encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


def replace_js_function(code: str, signature_prefix: str, replacement: str) -> tuple[str, bool]:
    """Replace a JS function/method block using comment- and string-safe balanced curly braces."""
    start = code.find(signature_prefix)
    if start == -1:
        return code, False
    brace_open = code.find("{", start)
    if brace_open == -1:
        return code, False

    depth = 0
    pos = brace_open
    in_single = False
    in_double = False
    in_template = False
    in_line_comment = False
    in_block_comment = False
    escaped = False

    while pos < len(code):
        ch = code[pos]
        nxt = code[pos + 1] if pos + 1 < len(code) else ""
        if in_line_comment:
            if ch == "\n":
                in_line_comment = False
            pos += 1
            continue
        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                pos += 2
                continue
            pos += 1
            continue
        if escaped:
            escaped = False
            pos += 1
            continue
        if ch == "\\" and (in_single or in_double or in_template):
            escaped = True
            pos += 1
            continue
        if in_single:
            if ch == "'":
                in_single = False
        elif in_double:
            if ch == '"':
                in_double = False
        elif in_template:
            if ch == "`":
                in_template = False
        else:
            if ch == "/" and nxt == "/":
                in_line_comment = True
                pos += 2
                continue
            if ch == "/" and nxt == "*":
                in_block_comment = True
                pos += 2
                continue
            if ch == "'":
                in_single = True
            elif ch == '"':
                in_double = True
            elif ch == "`":
                in_template = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    return code[:start] + replacement + code[pos + 1:], True
        pos += 1

    return code, False


def patch_index_html() -> None:
    """Bump to v3.8.2, add 4th credit wheel, ensure 5-4-3 payouts, and add 📜 HISTORY button & modal."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.8.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.8.2", html)

    # 1. Upgrade backglass credit wheels from 3 digits to 4 digits (0000-9999)
    if 'id="creditWheel3"' not in html:
        wheel2 = '<div class="credit-wheel"><div class="credit-strip" id="creditWheel2"></div></div>'
        if wheel2 in html:
            html = html.replace(
                wheel2,
                wheel2 + '\n                <div class="credit-wheel"><div class="credit-strip" id="creditWheel3"></div></div>',
                1,
            )
            print("  [OK] Upgraded backglass credit counter to 4 digits (0000-9999) in index.html")
        else:
            print("  [WARN] Could not locate #creditWheel2 in index.html", file=sys.stderr)
    else:
        print("  [OK] 4-digit credit counter already present in index.html")

    # 2. Ensure Feature Row payout list is ordered 5 IN LINE -> 4 IN LINE -> 3 IN LINE (highest on top)
    old_pay_list_re = re.compile(
        r'<div class="flex flex-col gap-0\.5 font-mono-retro text-\[11px\] sm:text-xs">\s*'
        r'<div class="flex justify-between items-center bg-black/35 rounded px-2 py-0\.5 border border-teal-800/60">\s*'
        r'<span class="text-teal-100">3 IN LINE</span>\s*'
        r'<span id="pay3" class="text-amber-300 font-bold">[^<]*</span>\s*</div>\s*'
        r'<div class="flex justify-between items-center bg-black/35 rounded px-2 py-0\.5 border border-teal-800/60">\s*'
        r'<span class="text-teal-100">4 IN LINE</span>\s*'
        r'<span id="pay4" class="text-amber-300 font-bold">[^<]*</span>\s*</div>\s*'
        r'<div class="flex justify-between items-center bg-black/35 rounded px-2 py-0\.5 border border-teal-800/60">\s*'
        r'<span class="text-teal-100">5 IN LINE</span>\s*'
        r'<span id="pay5" class="text-amber-300 font-bold">[^<]*</span>\s*</div>\s*</div>'
    )
    new_pay_list = (
        '<div class="flex flex-col gap-0.5 font-mono-retro text-[11px] sm:text-xs">\n'
        '              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">\n'
        '                <span class="text-teal-100">5 IN LINE</span>\n'
        '                <span id="pay5" class="text-amber-300 font-bold">75 CR</span>\n'
        '              </div>\n'
        '              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">\n'
        '                <span class="text-teal-100">4 IN LINE</span>\n'
        '                <span id="pay4" class="text-amber-300 font-bold">16 CR</span>\n'
        '              </div>\n'
        '              <div class="flex justify-between items-center bg-black/35 rounded px-2 py-0.5 border border-teal-800/60">\n'
        '                <span class="text-teal-100">3 IN LINE</span>\n'
        '                <span id="pay3" class="text-amber-300 font-bold">4 CR</span>\n'
        '              </div>\n'
        '            </div>'
    )
    html, reordered = old_pay_list_re.subn(new_pay_list, html, count=1)
    if reordered:
        print("  [OK] Ordered Feature Row payout list 5, 4, 3 (highest payout on top)")

    # 3. Add 📜 HISTORY button at the top-right corner of the playfield table
    if 'id="btnTableHistory"' not in html:
        history_btn = (
            '\n        <button type="button" id="btnTableHistory" title="Read the Prohibition Story of Bingo Pinball"\n'
            '          class="absolute top-2 right-2 z-20 px-2 py-1 rounded-md bg-gradient-to-b from-amber-100 to-amber-300 '
            'text-stone-900 font-oswald font-bold text-[10px] sm:text-[11px] tracking-wider border border-amber-50 '
            'shadow-md hover:brightness-105 active:translate-y-px">\n'
            '          📜 HISTORY\n'
            '        </button>'
        )
        canvas_anchor = '<canvas id="playfieldCanvas"></canvas>'
        if canvas_anchor in html:
            html = html.replace(canvas_anchor, canvas_anchor + history_btn, 1)
            print("  [OK] Added 📜 HISTORY button at top-right corner of playfield in index.html")
        else:
            print("  [WARN] Could not locate #playfieldCanvas in index.html", file=sys.stderr)
    else:
        print("  [OK] 📜 HISTORY button already present in index.html")

    # 4. Add formatted Prohibition Story of Bingo Pinball modal (#historyModal)
    if 'id="historyModal"' not in html:
        history_modal = r'''
  <!-- MODAL 4: THE PROHIBITION STORY OF BINGO PINBALL -->
  <div id="historyModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/80 p-4 backdrop-blur-xs">
    <div class="w-full max-w-lg max-h-[88vh] overflow-y-auto rounded-2xl bg-[#fbf3de] text-stone-900 border-4 border-[#8f241e] p-5 shadow-2xl">
      <div class="flex items-center justify-between border-b-2 border-[#8f241e]/30 pb-2.5 mb-3">
        <div>
          <div class="font-oswald text-xs tracking-widest text-[#8f241e] font-bold">VINTAGE ARCADE ARCHIVES • 1951–1981</div>
          <h2 class="font-serif-retro text-2xl font-black text-stone-900 leading-tight">The Prohibition Story of Bingo Pinball</h2>
        </div>
        <button type="button" id="closeHistoryBtn" class="px-3 py-1 rounded bg-[#8f241e] text-amber-50 font-bold text-sm hover:brightness-110 shrink-0 ml-2">✕</button>
      </div>

      <section class="help-history space-y-3 text-sm leading-relaxed">
        <p class="italic text-stone-800 bg-amber-100/70 border-l-4 border-[#8f241e] px-3 py-2 rounded-r-lg">
          Gambling prohibition didn't just end bingo pinball's mainstream run in the United States—it actually created the game in the first place.
        </p>

        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">1. BORN FROM A LOOPHOLE (1951)</h3>
          <p class="mt-1">
            In January 1951, the U.S. Congress passed the <strong>Johnson Act</strong>, banning the interstate shipment of slot machines and cash-paying one-ball pinball machines. To survive, engineers at <strong>United</strong> and <strong>Bally</strong> invented bingo pinball: five balls instead of one, no coin payout chute, and a <em>"For Amusement Only"</em> label. Winning lines only awarded "free games" on a replay counter.
          </p>
        </div>

        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">2. GAMBLING IN DISGUISE</h3>
          <p class="mt-1">
            In bars and taverns, everyone knew how the machines really worked. Players pumped in extra coins before shooting to boost odds, unlock features, or buy extra balls—all without flippers. When a player racked up free games, the bartender paid out cash under the counter and pressed a hidden <strong>knock-off switch</strong> to clear the replay counter while an internal meter tracked payouts.
          </p>
        </div>

        <div class="p-3 rounded-lg bg-red-50 border border-[#8f241e]/35">
          <h3 class="font-oswald font-bold text-base text-[#b81d18] tracking-wide">3. THE FEDERAL CRACKDOWN (1956–1962)</h3>
          <p class="mt-1">
            Courts soon ruled that replay meters and knock-off circuits made bingo pinballs illegal gambling devices. In 1962, the <strong>Gambling Devices Act</strong> closed the 1951 loophole permanently, outlawing interstate shipment of bingo machines and parts and requiring manufacturers and dealers to register with the U.S. Attorney General.
          </p>
        </div>

        <div class="p-3 rounded-lg bg-amber-100/80 border border-amber-700/25">
          <h3 class="font-oswald font-bold text-base text-[#8f241e] tracking-wide">4. FLIPPERS LEGALIZED, BINGOS EXPORTED</h3>
          <p class="mt-1">
            Flipper pinball eventually proved itself a game of skill and beat the bans in 1976. Bingo pinball never shed its gambling status in the U.S. and was pushed into back rooms and private clubs. Because the law allowed exports, Bally kept building bingo machines in Chicago until 1981, shipping most of them overseas where they stayed legal and popular.
          </p>
        </div>
      </section>

      <div class="mt-4 flex justify-end">
        <button type="button" id="doneHistoryBtn" class="retro-btn px-5 py-2 text-xs bg-gradient-to-b from-[#a82620] to-[#781410] text-amber-50 border border-amber-200">
          BACK TO TABLE
        </button>
      </div>
    </div>
  </div>
'''
        if '<script type="module"' in html:
            html = html.replace('<script type="module"', history_modal.strip() + '\n\n  <script type="module"', 1)
            print("  [OK] Added #historyModal (Prohibition Story of Bingo Pinball) to index.html")
        else:
            print("  [WARN] Could not locate <script type='module'> anchor for #historyModal", file=sys.stderr)
    else:
        print("  [OK] #historyModal already present in index.html")

    write_text("index.html", html)


def patch_audio_js() -> None:
    """Save previous counter tone as playCounterStepClassic() and upgrade playCounterStep() to vintage mechanical 'toc'."""
    rel = "js/engine/audio.js"
    code = read_text(rel)

    if "playCounterStepClassic()" not in code:
        vintage_toc_methods = r"""  // Saved previous counter sound (soft electronic triangle chirp)
  playCounterStepClassic() {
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

  // Authentic 1950s Bally electromechanical replay-wheel mechanical "toc"
  playCounterStep() {
    const ctx = this.ensureContext();
    if (!ctx) return;
    const now = ctx.currentTime;

    // 1. Woody cabinet / solenoid pawl thump ("toc")
    const bodyOsc = ctx.createOscillator();
    const bodyGain = ctx.createGain();
    bodyOsc.type = 'triangle';
    bodyOsc.frequency.setValueAtTime(245, now);
    bodyOsc.frequency.exponentialRampToValueAtTime(76, now + 0.022);
    bodyGain.gain.setValueAtTime(0.095, now);
    bodyGain.gain.exponentialRampToValueAtTime(0.0008, now + 0.026);
    bodyOsc.connect(bodyGain).connect(ctx.destination);
    bodyOsc.start(now);
    bodyOsc.stop(now + 0.028);

    // 2. Crisp short metallic ratchet click
    const clickOsc = ctx.createOscillator();
    const clickGain = ctx.createGain();
    clickOsc.type = 'sine';
    clickOsc.frequency.setValueAtTime(1180, now);
    clickOsc.frequency.exponentialRampToValueAtTime(340, now + 0.009);
    clickGain.gain.setValueAtTime(0.032, now);
    clickGain.gain.exponentialRampToValueAtTime(0.0008, now + 0.011);
    clickOsc.connect(clickGain).connect(ctx.destination);
    clickOsc.start(now);
    clickOsc.stop(now + 0.013);
  }"""

        code, replaced = replace_js_function(code, "  playCounterStep()", vintage_toc_methods)
        if replaced:
            print("  [OK] Saved playCounterStepClassic() and upgraded playCounterStep() to vintage mechanical 'toc' in audio.js")
        else:
            print("  [WARN] Could not locate playCounterStep() in audio.js", file=sys.stderr)
    else:
        print("  [OK] audio.js already has playCounterStepClassic() and mechanical 'toc' playCounterStep()")

    write_text(rel, code)


def patch_main_js() -> None:
    """Raise saved credit cap in resolveTableCredits() from 999 to 9999."""
    rel = "js/main.js"
    code = read_text(rel)
    updated = code.replace("Math.min(999, parsed)", "Math.min(9999, parsed)")
    updated = updated.replace(
        "Math.min(999, Math.floor(tbl.geometry._savedCredits))",
        "Math.min(9999, Math.floor(tbl.geometry._savedCredits))",
    )
    if updated != code:
        print("  [OK] Raised saved credit cap to 9999 in main.js")
    else:
        print("  [OK] main.js credit cap already set to 9999")
    write_text(rel, updated)


def patch_backglass_js() -> None:
    """Upgrade backglass credit wheels to 4 digits (9999) and live-decrement bottom WON during collectWin()."""
    rel = "js/ui/backglass.js"
    code = read_text(rel)

    # 1. Upgrade 3-digit (999) credit reels to 4-digit (9999)
    code = code.replace("for (let w = 0; w < 3; w++)", "for (let w = 0; w < 4; w++)")
    code = code.replace("Math.min(999, Math.floor(val))", "Math.min(9999, Math.floor(val))")
    code = code.replace("String(clamped).padStart(3, '0')", "String(clamped).padStart(4, '0')")

    # 2. Upgrade collectWin() so bottom WON decrements live as backglass credits tick up (up to 9999)
    live_collect_fn = r"""  let payoutTimer = null;
  function collectWin(autoNewGame = false) {
    if (state.currentWin <= 0 || state.phase === 'PAYING') return;
    if (payoutTimer) {
      clearInterval(payoutTimer);
      payoutTimer = null;
    }
    if (creditAnimTimer) {
      clearInterval(creditAnimTimer);
      creditAnimTimer = null;
    }

    const totalPrize = state.currentWin;
    let paidSoFar = 0;
    state.phase = 'PAYING';
    state.displayedCredits = state.credits;
    audio.playWinChime();
    setStatus(`PAYING ${totalPrize} CREDITS...`);
    updateUI();

    // Brisk mechanical stepping for huge 8X wins so 600 CR pays out smoothly with authentic 'toc' cadence
    const stepMs = totalPrize > 200 ? 22 : (totalPrize > 60 ? 36 : 58);

    const finishPayout = () => {
      if (payoutTimer) {
        clearInterval(payoutTimer);
        payoutTimer = null;
      }
      saveTableCredits(state.credits);
      if (state.currentWin > 0 && state.credits >= 9999) {
        setStatus(`COUNTER FULL (9999)! PAID ${paidSoFar} CR — ${state.currentWin} CR REMAINING IN WON.`);
      } else {
        setStatus(`PAID ${paidSoFar} CREDITS! PRESS BET / ADVANCE FOR NEXT GAME.`);
      }
      state.phase = 'EXTRA_OR_COLLECT';
      updateUI();
      if (autoNewGame && state.currentWin === 0) {
        setTimeout(() => onStartNewGame(true), 260);
      }
    };

    payoutTimer = setInterval(() => {
      if (state.currentWin <= 0 || state.credits >= 9999) {
        finishPayout();
        return;
      }
      // Step 1 credit at a time (or 2 on mega 250+ wins while finishing 1-by-1 at the end)
      const chunk = (state.currentWin > 250 && state.credits + 2 <= 9999) ? 2 : 1;
      state.credits += chunk;
      state.displayedCredits = state.credits;
      state.currentWin -= chunk;
      paidSoFar += chunk;

      renderCreditWheels(state.displayedCredits);
      const winEl = document.getElementById('winDisplay');
      if (winEl) winEl.textContent = String(state.currentWin).padStart(3, '0');
      audio.playCounterStep();

      if (state.currentWin <= 0 || state.credits >= 9999) {
        finishPayout();
      }
    }, stepMs);
  }"""

    if "let payoutTimer = null;" not in code:
        code, replaced = replace_js_function(code, "  function collectWin(", live_collect_fn)
        if replaced:
            print("  [OK] Upgraded collectWin() to decrement bottom WON live as credits increment (up to 9999)")
        else:
            print("  [WARN] Could not locate collectWin() in backglass.js", file=sys.stderr)
    else:
        print("  [OK] collectWin() already has live WON countdown in backglass.js")

    write_text(rel, code)


def patch_input_js() -> None:
    """Raise +10 CREDITS cap to 9999 and bind 📜 HISTORY button & modal controls."""
    rel = "js/engine/input.js"
    code = read_text(rel)

    code = code.replace("Math.min(999, state.credits + 10)", "Math.min(9999, state.credits + 10)")

    if "btnTableHistory" not in code:
        history_bindings = (
            "  document.getElementById('btnTableHistory')?.addEventListener('click', () => {\n"
            "    audio.ensureContext();\n"
            "    audio.playRelayClick(1.15);\n"
            "    backglass.openModal('historyModal');\n"
            "  });\n"
            "  document.getElementById('closeHistoryBtn')?.addEventListener('click', () => backglass.closeModal('historyModal'));\n"
            "  document.getElementById('doneHistoryBtn')?.addEventListener('click', () => backglass.closeModal('historyModal'));\n"
            "  document.getElementById('historyModal')?.addEventListener('click', (e) => {\n"
            "    if (e.target && e.target.id === 'historyModal') backglass.closeModal('historyModal');\n"
            "  });\n"
        )
        anchor = "  document.getElementById('doneHelpBtn').addEventListener('click', () => backglass.closeModal('helpModal'));"
        if anchor in code:
            code = code.replace(anchor, anchor + "\n" + history_bindings, 1)
            print("  [OK] Wired 📜 HISTORY button & modal controls in input.js")
        else:
            print("  [WARN] Could not locate doneHelpBtn listener in input.js", file=sys.stderr)
    else:
        print("  [OK] input.js already binds #btnTableHistory")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.8.2 — 4-Digit Credits, Live WON Countdown, Mechanical Toc & History Modal...")
    patch_index_html()
    patch_audio_js()
    patch_main_js()
    patch_backglass_js()
    patch_input_js()

    print("\n✅ Updated to v3.8.2! Now run:")
    print('  ./Deploy.sh push "v3.8.2: 4-digit credits, live WON countdown, vintage mechanical toc & History modal"')


if __name__ == "__main__":
    main()