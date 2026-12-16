#!/usr/bin/env python3
"""
Quick v1.2.0 Patcher for BingoPinball.

Updates your existing /Volume1/MNPpc/BingoPinball/www/ files in place:
  1. Adds the visible 'v1.2.0' version badge above the 5x5 Bingo Card.
  2. Adds '?v=1.2.0' cache-busting to cabinet.css and main.js.
  3. Updates evaluateWins() to sum ALL 3-, 4-, and 5-in-a-line combinations
     across rows, columns, and diagonals (even when sharing numbers).
"""

import re
import sys
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")
INDEX_PATH = WWW_DIR / "index.html"
RULES_PATH = WWW_DIR / "js" / "engine" / "bingoRules.js"

# Cumulative scoring for modular www/js/engine/bingoRules.js
MODULAR_EVALUATE_WINS = """export function evaluateWins(state, table) {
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

  let totalWin = 0;
  const mult = table.oddsSteps[state.oddsIndex];

  for (const line of lines) {
    let run = [];
    for (let i = 0; i < line.length; i++) {
      const [r, c] = line[i];
      const num = getCellNumber(state, r, c);
      if (state.litNumbers.has(num)) {
        run.push(`${r},${c}`);
      } else {
        if (run.length >= 3) {
          totalWin += table.payouts[run.length] * mult;
          run.forEach(k => state.winCells.add(k));
        }
        run = [];
      }
    }
    if (run.length >= 3) {
      totalWin += table.payouts[run.length] * mult;
      run.forEach(k => state.winCells.add(k));
    }
  }

  state.currentWin = totalWin;
}"""

# Cumulative scoring fallback if www/index.html is the standalone single-file version
SINGLE_FILE_EVALUATE_WINS = """function evaluateWins() {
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

      let totalWin = 0;
      const mult = ODDS_STEPS[state.oddsIndex];

      for (const line of lines) {
        let run = [];
        for (let i = 0; i < line.length; i++) {
          const [r, c] = line[i];
          const num = getCellNumber(r, c);
          if (state.litNumbers.has(num)) {
            run.push(`${r},${c}`);
          } else {
            if (run.length >= 3) {
              totalWin += BASE_PAYOUTS[run.length] * mult;
              run.forEach(k => state.winCells.add(k));
            }
            run = [];
          }
        }
        if (run.length >= 3) {
          totalWin += BASE_PAYOUTS[run.length] * mult;
          run.forEach(k => state.winCells.add(k));
        }
      }

      state.currentWin = totalWin;
    }"""


def patch_index_html() -> None:
    if not INDEX_PATH.is_file():
        print(f"Error: {INDEX_PATH} not found!", file=sys.stderr)
        sys.exit(1)

    html = INDEX_PATH.read_text(encoding="utf-8")

    # 1. Insert the v1.2.0 version badge opposite the credit wheels
    if "appVersionBadge" not in html:
        old_bar = '<div class="flex justify-end mb-1 pr-0.5">'
        new_bar = (
            '<div class="flex items-end justify-between mb-1 px-0.5">\n'
            '            <span id="appVersionBadge" title="App Version"\n'
            '              class="font-mono-retro text-[11px] px-1.5 py-0.5 rounded bg-black/45 border border-amber-400/50 text-amber-200/90 tracking-wider">\n'
            '              v1.2.0\n'
            '            </span>'
        )
        if old_bar in html:
            html = html.replace(old_bar, new_bar, 1)
            print("  [OK] Added v1.2.0 badge to www/index.html")
        else:
            print("  [WARN] Credit bar wrapper not found; adding badge to marquee.")
            html = html.replace("MAGIC LINES", "MAGIC LINES (v1.2.0)", 1)
    else:
        html = re.sub(r"v\d+\.\d+\.\d+", "v1.2.0", html)
        print("  [OK] Updated existing version badge to v1.2.0")

    # 2. Add cache-busting query params to modular CSS/JS links
    html = re.sub(r'href="\./css/cabinet\.css(\?v=[^"]*)?"', 'href="./css/cabinet.css?v=1.2.0"', html)
    html = re.sub(r'src="\./js/main\.js(\?v=[^"]*)?"', 'src="./js/main.js?v=1.2.0"', html)

    # 3. If single-file index.html, also patch its inline evaluateWins()
    if "function evaluateWins()" in html:
        html, count = re.subn(
            r"function evaluateWins\(\) \{[\s\S]*?\n    \}",
            SINGLE_FILE_EVALUATE_WINS,
            html,
            count=1,
        )
        if count:
            print("  [OK] Updated inline evaluateWins() in www/index.html (cumulative scoring)")

    INDEX_PATH.write_text(html, encoding="utf-8", newline="\n")


def patch_bingo_rules() -> None:
    if not RULES_PATH.is_file():
        print("  [INFO] Modular bingoRules.js not present (single-file mode).")
        return

    code = RULES_PATH.read_text(encoding="utf-8")
    new_code, count = re.subn(
        r"export function evaluateWins\(state, table\) \{[\s\S]*?\n\}",
        MODULAR_EVALUATE_WINS,
        code,
        count=1,
    )
    if count == 0:
        print("  [WARN] Could not locate evaluateWins() in bingoRules.js!", file=sys.stderr)
        sys.exit(1)

    RULES_PATH.write_text(new_code, encoding="utf-8", newline="\n")
    print("  [OK] Updated evaluateWins() in www/js/engine/bingoRules.js (cumulative scoring)")


def main() -> None:
    print("Patching BingoPinball to v1.2.0...")
    patch_index_html()
    patch_bingo_rules()
    print("\nAll patched! Now run:")
    print("  ./Deploy.sh redeploy")
    print('  ./Deploy.sh push "v1.2.0: Add version badge and cumulative line scoring"')


if __name__ == "__main__":
    main()