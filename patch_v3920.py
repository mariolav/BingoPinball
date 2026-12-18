#!/usr/bin/env python3
"""
v3.9.20 Complete Standalone Patcher for BingoPinball (Modular www/ version).

100% self-contained & idempotent (never modifies your SQLite database):
  1. Adds a clean, isolated Table Ranking & Startup Order module
     (www/js/ui/tablePrefs.js):
       - Interactive 5-Star ratings (★ ★ ★ ★ ★) + Rotten-Tomatoes-style %
         freshness badge (🍅 100%, 80%, 60%...) on every card in #tablesList.
       - ▲ UP / ▼ DOWN buttons on every table card to arrange your exact list
         order, plus ⭐ SORT BY RATING and ↺ DEFAULT ORDER controls.
       - Automatically boots into the #1 table at the top of your chosen list
         (marked with a gold #1 STARTUP badge).
  2. Wires tablePrefs.js cleanly into www/js/main.js so startup loading and
     the TABLES modal always respect your saved order & ratings.
  3. Bundles your polished standard tables (including your latest GALACTIC RAMP)
     from http://localhost:8190/api/tables (excluding custom-* MODs) into
     www/tables/shared_tables.json so Dockhand shares them with your brother.
  4. Bumps version badge and asset cache-busters in www/index.html to v3.9.20.

Usage:
  cd /Volume1/MNPpc/BingoPinball
  sed -i 's/\r$//' patch_v3920.py
  python3 patch_v3920.py && ./Deploy.sh push "v3.9.20: Add 5-star table ranking, custom startup order & bundle Galactic Ramp"
"""

import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

WWW_DIR = Path("/Volume1/MNPpc/BingoPinball/www")
API_URL = "http://localhost:8190/api/tables"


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
# 1. ISOLATED MODULE: www/js/ui/tablePrefs.js (5-Star Rating + Startup Order)
# =============================================================================
TABLE_PREFS_JS = r'''
// =============================================================================
// TABLE RANKING (5-STAR + FRESHNESS %) & CUSTOM STARTUP ORDER (v3.9.20)
// Persists per-browser in localStorage; #1 table in the list boots on startup.
// =============================================================================

const ORDER_KEY = 'bingoPinball_tableOrder_v1';
const RATINGS_KEY = 'bingoPinball_tableRatings_v1';

let defaultOrderIds = null;

function readJson(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    return parsed ?? fallback;
  } catch (_) {
    return fallback;
  }
}

function writeJson(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
  } catch (_) {}
}

export function getTableRatingsMap() {
  const map = readJson(RATINGS_KEY, {});
  return (map && typeof map === 'object' && !Array.isArray(map)) ? map : {};
}

export function getTableRating(tableId) {
  const map = getTableRatingsMap();
  const val = parseInt(map[tableId], 10);
  return Number.isFinite(val) ? Math.max(0, Math.min(5, val)) : 0;
}

export function setTableRating(tableId, stars) {
  const map = getTableRatingsMap();
  const clean = Math.max(0, Math.min(5, parseInt(stars, 10) || 0));
  if (clean === 0) delete map[tableId];
  else map[tableId] = clean;
  writeJson(RATINGS_KEY, map);
  return clean;
}

export function getSavedTableOrder() {
  const arr = readJson(ORDER_KEY, []);
  return Array.isArray(arr) ? arr : [];
}

export function saveTableOrder(tablesArray) {
  if (!Array.isArray(tablesArray)) return;
  writeJson(ORDER_KEY, tablesArray.map(t => t.id));
}

export function applyTableOrder(tablesArray) {
  if (!Array.isArray(tablesArray) || tablesArray.length === 0) return tablesArray;
  if (!defaultOrderIds) {
    defaultOrderIds = tablesArray.map(t => t.id);
  }
  const saved = getSavedTableOrder();
  if (saved.length === 0) return tablesArray;

  const rankMap = new Map();
  saved.forEach((id, idx) => rankMap.set(id, idx));

  const originalIdx = new Map();
  tablesArray.forEach((t, idx) => originalIdx.set(t.id, idx));

  tablesArray.sort((a, b) => {
    const ra = rankMap.has(a.id) ? rankMap.get(a.id) : 10000 + (originalIdx.get(a.id) || 0);
    const rb = rankMap.has(b.id) ? rankMap.get(b.id) : 10000 + (originalIdx.get(b.id) || 0);
    return ra - rb;
  });
  return tablesArray;
}

export function moveTableInOrder(tablesArray, tableId, delta) {
  if (!Array.isArray(tablesArray)) return false;
  const idx = tablesArray.findIndex(t => t.id === tableId);
  if (idx < 0) return false;
  const nextIdx = idx + delta;
  if (nextIdx < 0 || nextIdx >= tablesArray.length) return false;
  const [moved] = tablesArray.splice(idx, 1);
  tablesArray.splice(nextIdx, 0, moved);
  saveTableOrder(tablesArray);
  return true;
}

export function sortTablesByRating(tablesArray) {
  if (!Array.isArray(tablesArray) || tablesArray.length === 0) return false;
  const origIdx = new Map();
  tablesArray.forEach((t, i) => origIdx.set(t.id, i));
  tablesArray.sort((a, b) => {
    const diff = getTableRating(b.id) - getTableRating(a.id);
    if (diff !== 0) return diff;
    return (origIdx.get(a.id) || 0) - (origIdx.get(b.id) || 0);
  });
  saveTableOrder(tablesArray);
  return true;
}

export function resetTableOrder(tablesArray) {
  try { localStorage.removeItem(ORDER_KEY); } catch (_) {}
  if (!Array.isArray(tablesArray) || !defaultOrderIds) return;
  const defMap = new Map();
  defaultOrderIds.forEach((id, idx) => defMap.set(id, idx));
  tablesArray.sort((a, b) => {
    const ra = defMap.has(a.id) ? defMap.get(a.id) : 10000;
    const rb = defMap.has(b.id) ? defMap.get(b.id) : 10000;
    return ra - rb;
  });
}

export function getStartupTableId(tablesArray) {
  if (!Array.isArray(tablesArray) || tablesArray.length === 0) return null;
  applyTableOrder(tablesArray);
  return tablesArray[0].id;
}

function getFreshnessBadge(stars) {
  if (stars <= 0) return { text: 'UNRATED', cls: 'bg-stone-800 text-stone-400 border-stone-600' };
  const pct = stars * 20;
  if (stars >= 4) {
    return {
      text: `🍅 ${pct}%`,
      cls: 'bg-emerald-950/90 text-emerald-300 border-emerald-400/70'
    };
  }
  if (stars === 3) {
    return {
      text: `🍅 ${pct}%`,
      cls: 'bg-amber-950/90 text-amber-300 border-amber-400/70'
    };
  }
  return {
    text: `🍏 ${pct}%`,
    cls: 'bg-rose-950/90 text-rose-300 border-rose-400/70'
  };
}

let prefsObserver = null;
let isApplyingPrefs = false;

function getCardTitleText(cardEl) {
  const heading = cardEl.querySelector('h3, h4, .font-oswald, .font-bold');
  if (heading && heading.textContent) return heading.textContent.trim().toUpperCase();
  const firstLine = (cardEl.textContent || '').trim().split('\n')[0] || '';
  return firstLine.trim().toUpperCase();
}

function resolveCardTableId(cardEl, idx, tablesArray, claimedIds) {
  if (cardEl.dataset && cardEl.dataset.tableId && !claimedIds.has(cardEl.dataset.tableId)) {
    return cardEl.dataset.tableId;
  }
  const titleTxt = getCardTitleText(cardEl);
  const fullTxt = (cardEl.textContent || '').toUpperCase();
  const unclaimed = tablesArray.filter(t => !claimedIds.has(t.id));

  // 1. Exact title match first (prevents "MAGIC LINES" colliding with "MAGIC LINES MOD")
  for (const t of unclaimed) {
    if (t.name && titleTxt === t.name.trim().toUpperCase()) return t.id;
  }
  // 2. Longest unclaimed table name contained in the card title
  const byLen = [...unclaimed].sort((a, b) => (b.name || '').length - (a.name || '').length);
  for (const t of byLen) {
    if (t.name && titleTxt.includes(t.name.trim().toUpperCase())) return t.id;
  }
  // 3. Longest unclaimed table name contained anywhere in the card text
  for (const t of byLen) {
    if (t.name && fullTxt.includes(t.name.trim().toUpperCase())) return t.id;
  }
  // 4. Positional / first-unclaimed fallback so the last card NEVER loses its stars or ▲/▼ controls
  if (tablesArray[idx] && !claimedIds.has(tablesArray[idx].id)) return tablesArray[idx].id;
  return unclaimed[0]?.id || null;
}

// Enhance #tablesModal & #tablesList with 5-star favorites, freshness %, and ▲/▼ startup ordering
export function attachTableRankingUI(tablesArray) {
  const listEl = document.getElementById('tablesList');
  if (!listEl || !Array.isArray(tablesArray) || tablesArray.length === 0) return;
  if (isApplyingPrefs) return;
  isApplyingPrefs = true;
  if (prefsObserver) prefsObserver.disconnect();

  try {
    listEl.classList.add('pb-2');
    applyTableOrder(tablesArray);

    // 1. Ensure top Ranking/Order toolbar exists once right above #tablesList
    let bar = document.getElementById('tableRankToolbar');
    if (!bar && listEl.parentElement) {
      bar = document.createElement('div');
      bar.id = 'tableRankToolbar';
      bar.className = 'mb-2.5 flex flex-wrap items-center justify-between gap-1.5 px-2 py-1.5 rounded-lg bg-black/45 border border-amber-400/35';
      bar.innerHTML = `
        <span class="font-oswald text-[10px] tracking-wider text-amber-200/90">
          🏆 #1 TABLE LOADS ON STARTUP • USE ▲/▼ OR ★ FAVORITES
        </span>
        <div class="flex items-center gap-1.5">
          <button type="button" id="btnSortByStars"
            class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-amber-400 text-stone-950 border border-amber-100 hover:brightness-110">
            ⭐ SORT BY STARS
          </button>
          <button type="button" id="btnResetTableOrder"
            class="px-2 py-0.5 rounded text-[10px] font-oswald font-bold bg-stone-800 text-stone-200 border border-stone-600 hover:brightness-110">
            ↺ DEFAULT ORDER
          </button>
        </div>
      `;
      listEl.parentElement.insertBefore(bar, listEl);

      bar.querySelector('#btnSortByStars')?.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        sortTablesByRating(tablesArray);
        attachTableRankingUI(tablesArray);
      });
      bar.querySelector('#btnResetTableOrder')?.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        resetTableOrder(tablesArray);
        attachTableRankingUI(tablesArray);
      });
    }

    // 2. Map existing DOM cards to their table IDs and reorder the DOM to match tablesArray
    const rawCards = Array.from(listEl.children);
    const cardById = new Map();
    rawCards.forEach((cardEl, idx) => {
      const tid = resolveCardTableId(cardEl, idx, tablesArray, cardById);
      if (tid && !cardById.has(tid)) {
        cardEl.dataset.tableId = tid;
        cardById.set(tid, cardEl);
      }
    });

    const orderedCards = [];
    for (const tbl of tablesArray) {
      const cEl = cardById.get(tbl.id);
      if (cEl) orderedCards.push({ tbl, cardEl: cEl });
    }
    // Keep any unmatched cards at the end so nothing ever disappears
    for (const cEl of rawCards) {
      if (!orderedCards.some(x => x.cardEl === cEl)) {
        orderedCards.push({ tbl: null, cardEl: cEl });
      }
    }

    orderedCards.forEach(({ cardEl }) => listEl.appendChild(cardEl));

    // 3. Rebuild the favorite stars + ▲/▼ startup order strip cleanly on every card
    orderedCards.forEach(({ tbl, cardEl }, idx) => {
      cardEl.querySelectorAll('.tbl-rank-controls').forEach(el => el.remove());
      if (!tbl) return;

      const stars = getTableRating(tbl.id);
      const badge = getFreshnessBadge(stars);

      const ctrlRow = document.createElement('div');
      ctrlRow.className = 'tbl-rank-controls mt-2 pt-1.5 border-t border-amber-500/25 flex flex-wrap items-center justify-between gap-2';

      const orderGroup = document.createElement('div');
      orderGroup.className = 'flex items-center gap-1';

      const rankTag = document.createElement('span');
      rankTag.className = idx === 0
        ? 'px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold bg-amber-400 text-stone-950 border border-amber-100'
        : 'px-1.5 py-0.5 rounded text-[10px] font-mono-retro bg-stone-900 text-stone-300 border border-stone-700';
      rankTag.textContent = idx === 0 ? '★ #1 STARTUP' : `#${idx + 1}`;
      orderGroup.appendChild(rankTag);

      const upBtn = document.createElement('button');
      upBtn.type = 'button';
      upBtn.title = 'Move Table Up in Startup List';
      upBtn.disabled = idx === 0;
      upBtn.textContent = '▲';
      upBtn.className = 'px-1.5 py-0.5 rounded text-[10px] font-bold bg-stone-800 hover:bg-stone-700 text-amber-200 border border-amber-400/40 disabled:opacity-30';
      upBtn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (moveTableInOrder(tablesArray, tbl.id, -1)) {
          attachTableRankingUI(tablesArray);
        }
      });
      orderGroup.appendChild(upBtn);

      const downBtn = document.createElement('button');
      downBtn.type = 'button';
      downBtn.title = 'Move Table Down in Startup List';
      downBtn.disabled = idx === orderedCards.length - 1;
      downBtn.textContent = '▼';
      downBtn.className = 'px-1.5 py-0.5 rounded text-[10px] font-bold bg-stone-800 hover:bg-stone-700 text-amber-200 border border-amber-400/40 disabled:opacity-30';
      downBtn.addEventListener('click', (e) => {
        e.preventDefault();
        e.stopPropagation();
        if (moveTableInOrder(tablesArray, tbl.id, 1)) {
          attachTableRankingUI(tablesArray);
        }
      });
      orderGroup.appendChild(downBtn);

      const starGroup = document.createElement('div');
      starGroup.className = 'flex items-center gap-1';

      for (let s = 1; s <= 5; s++) {
        const sBtn = document.createElement('button');
        sBtn.type = 'button';
        sBtn.title = `Rate ${s} Star${s > 1 ? 's' : ''} (${s * 20}%)`;
        sBtn.textContent = '★';
        sBtn.className = s <= stars
          ? 'text-sm leading-none text-amber-300 hover:scale-125 transition-transform drop-shadow'
          : 'text-sm leading-none text-stone-600 hover:text-amber-200 hover:scale-125 transition-transform';
        sBtn.addEventListener('click', (e) => {
          e.preventDefault();
          e.stopPropagation();
          const nextVal = stars === s ? 0 : s;
          setTableRating(tbl.id, nextVal);
          attachTableRankingUI(tablesArray);
        });
        starGroup.appendChild(sBtn);
      }

      const pctBadge = document.createElement('span');
      pctBadge.className = `ml-1 px-1.5 py-0.5 rounded text-[10px] font-oswald font-bold border ${badge.cls}`;
      pctBadge.textContent = badge.text;
      starGroup.appendChild(pctBadge);

      ctrlRow.appendChild(orderGroup);
      ctrlRow.appendChild(starGroup);
      cardEl.appendChild(ctrlRow);
    });
  } finally {
    isApplyingPrefs = false;
    if (prefsObserver && listEl) {
      prefsObserver.takeRecords();
      prefsObserver.observe(listEl, { childList: true });
    }
  }
}

// Auto-watch #tablesList so favorites & ▲/▼ controls ALWAYS appear whenever TABLES modal opens!
export function initTablePrefsWatcher(tablesArray) {
  const listEl = document.getElementById('tablesList');
  if (!listEl) return;
  if (prefsObserver) prefsObserver.disconnect();
  prefsObserver = new MutationObserver(() => {
    if (isApplyingPrefs || listEl.children.length === 0) return;
    // Only run when main.js freshly populates cards that don't have our controls yet
    const needsEnhance = Array.from(listEl.children).some(el => !el.querySelector('.tbl-rank-controls'));
    if (needsEnhance) {
      attachTableRankingUI(tablesArray);
    }
  });
  prefsObserver.observe(listEl, { childList: true });
  if (listEl.children.length > 0) {
    attachTableRankingUI(tablesArray);
  }
}
'''


# =============================================================================
# 2. PATCH main.js: BOOT INTO #1 TABLE & AUTO-WATCH #tablesList
# =============================================================================
def patch_main_js() -> None:
    """Wire tablePrefs.js into www/js/main.js for startup ordering & live #tablesList watcher."""
    rel = "js/main.js"
    code = read_text(rel)

    # 1. Import (or upgrade existing import of) tablePrefs helpers at top of main.js
    imp_line = "import { applyTableOrder, getStartupTableId, attachTableRankingUI, initTablePrefsWatcher } from './ui/tablePrefs.js';\n"
    if "from './ui/tablePrefs.js'" in code:
        code = re.sub(r"import\s*\{[^}]*\}\s*from\s*'\./ui/tablePrefs\.js';\n?", imp_line, code, count=1)
        print("  [OK] Updated tablePrefs.js import in main.js")
    else:
        code = imp_line + code
        print("  [OK] Imported tablePrefs.js into main.js")

    # 2. Boot into the user's #1 ranked table & start the live #tablesList MutationObserver inside boot()
    boot_idx = code.find("async function boot(")
    if boot_idx == -1:
        boot_idx = code.find("function boot(")
    if boot_idx != -1:
        boot_tail = code[boot_idx:]
        if "initTablePrefsWatcher(TABLES);" not in boot_tail:
            if "getStartupTableId(TABLES)" in boot_tail:
                boot_tail = boot_tail.replace(
                    "applyTableOrder(TABLES);",
                    "applyTableOrder(TABLES);\n  initTablePrefsWatcher(TABLES);",
                    1,
                )
                code = code[:boot_idx] + boot_tail
                print("  [OK] Added initTablePrefsWatcher(TABLES) inside boot() in main.js")
            else:
                boot_tail, replaced = re.subn(
                    r"loadActiveTable\((?:activeTable\.id|TABLES\[0\]\.id|['\"][^'\"]+['\"])\);",
                    "applyTableOrder(TABLES);\n  initTablePrefsWatcher(TABLES);\n  loadActiveTable(getStartupTableId(TABLES) || activeTable.id);",
                    boot_tail,
                    count=1,
                )
                if replaced:
                    code = code[:boot_idx] + boot_tail
                    print("  [OK] Wired boot() in main.js to launch #1 ranked table & watch #tablesList")
                else:
                    print("  [WARN] Could not locate initial loadActiveTable() inside boot() in main.js", file=sys.stderr)
        else:
            print("  [OK] boot() in main.js already initializes tablePrefs watcher & #1 startup table")

    write_text(rel, code)


# =============================================================================
# 3. BUNDLE STANDARD TABLES (INCLUDING LATEST GALACTIC RAMP) FOR BROTHER
# =============================================================================
def bundle_standard_tables() -> None:
    """Fetch live SQLite tables, exclude custom-* MODs, and save to www/tables/shared_tables.json."""
    try:
        with urllib.request.urlopen(API_URL, timeout=6) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"  [WARN] Could not reach {API_URL} ({exc}); leaving existing shared_tables.json untouched.", file=sys.stderr)
        return

    all_rows = data.get("tables", []) if isinstance(data, dict) else []
    kept = []
    skipped = []

    for row in all_rows:
        if not isinstance(row, dict) or not row.get("id"):
            continue
        tid = str(row["id"])
        tname = str(row.get("name", tid))
        if tid.startswith("custom-"):
            skipped.append(f"{tname} ({tid})")
        else:
            kept.append(row)

    if not kept:
        print("  [WARN] No standard tables returned from SQLite; leaving existing shared_tables.json untouched.")
        return

    bundle = {
        "ok": True,
        "exportedAt": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "tables": kept,
    }
    write_text("tables/shared_tables.json", json.dumps(bundle, indent=2) + "\n")

    print(f"  [OK] Bundled {len(kept)} polished standard table(s) into www/tables/shared_tables.json:")
    for r in kept:
        print(f"       + {r.get('name')} ({r.get('id')})")
    if skipped:
        print(f"  [OK] Excluded {len(skipped)} personal MOD table(s):")
        for s in skipped:
            print(f"       - {s}")


def patch_index_html() -> None:
    """Bump version badge and asset cache-busters in www/index.html to v3.9.23."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.9.23", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.9.23", html)
    write_text("index.html", html)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.9.23 — Fix Last Table Entry Stars & Move Controls...")
    write_text("js/ui/tablePrefs.js", TABLE_PREFS_JS)
    patch_main_js()
    bundle_standard_tables()
    patch_index_html()

    print("\n✅ Updated to v3.9.23! Now run:")
    print('  ./Deploy.sh push "v3.9.23: Fix last table entry stars & move controls in TABLES modal"')


if __name__ == "__main__":
    main()