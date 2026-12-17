#!/usr/bin/env python3
"""
v3.5.0 Standalone Patcher for BingoPinball (Modular www/ version).

Applies cleanly on top of v3.4.7:
  1. Adds automatic shared-table loading (www/tables/shared_tables.json) on boot
     so any tables you export into www/tables/shared_tables.json and push to
     GitHub are automatically included for your brother on Docker/Dockhand update
     (while still letting local SQLite edits override them).
  2. Adds 📤 EXPORT ALL and 📥 IMPORT (.JSON) buttons inside the TABLES modal
     so you can export your entire SQLite table library to a single .json file
     and import it on any other machine in one click.
  3. Creates an empty www/tables/shared_tables.json placeholder if missing so
     there is never a 404 in the browser console.
  4. Bumps version badge and cache-busting query params to v3.5.0.

Usage:
  python3 patch_v350.py
"""

import json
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


def ensure_shared_tables_json() -> None:
    """Create an empty www/tables/shared_tables.json placeholder if missing."""
    p = WWW_DIR / "tables" / "shared_tables.json"
    if not p.is_file():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"ok": True, "tables": []}, indent=2) + "\n", encoding="utf-8", newline="\n")
        print(f"  [OK] Created placeholder {p}")
    else:
        print(f"  [OK] Preserved existing {p}")


def patch_index_html() -> None:
    """Bump version to v3.5.1 and add Export / Import buttons + Copy/Paste Share Modal."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.5.1", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.5.1", html)

    if 'id="btnExportTables"' not in html:
        share_bar = (
            '\n      <div class="mt-4 pt-3 border-t border-amber-500/40 flex items-center justify-between gap-2">\n'
            '        <button type="button" id="btnExportTables" title="Share, Copy, or Download all your saved/edited tables"\n'
            '          class="flex-1 px-3 py-2 rounded-lg bg-gradient-to-b from-cyan-300 to-cyan-500 text-stone-950 font-oswald font-bold text-xs tracking-wider border border-cyan-100 hover:brightness-110">\n'
            '          📤 EXPORT / SHARE\n'
            '        </button>\n'
            '        <button type="button" id="btnImportTables" title="Import a shared_tables.json file or paste JSON"\n'
            '          class="flex-1 px-3 py-2 rounded-lg bg-gradient-to-b from-emerald-300 to-emerald-500 text-stone-950 font-oswald font-bold text-xs tracking-wider border border-emerald-100 hover:brightness-110">\n'
            '          📥 IMPORT (.JSON)\n'
            '        </button>\n'
            '        <input id="importTablesFile" type="file" accept=".json,application/json" class="hidden" />\n'
            '      </div>'
        )
        anchor = '<div id="tablesList" class="space-y-2.5 max-h-[60vh] overflow-y-auto"></div>'
        if anchor in html:
            html = html.replace(anchor, anchor + share_bar, 1)
            print("  [OK] Added Export / Import buttons to #tablesModal in index.html")
        else:
            print("  [WARN] Could not locate #tablesList in index.html", file=sys.stderr)

    # Add Copy/Paste Share Modal (avoids Chrome's HTTP blob download warning on LAN IPs)
    if 'id="shareJsonModal"' not in html:
        share_modal = r'''
  <!-- MODAL: SHARE / COPY / PASTE TABLES JSON (HTTP-SAFE) -->
  <div id="shareJsonModal" class="fixed inset-0 z-50 hidden items-center justify-center bg-black/80 p-4 backdrop-blur-xs">
    <div class="w-full max-w-lg rounded-2xl bg-gradient-to-b from-stone-900 to-stone-950 border-2 border-cyan-400 p-5 shadow-2xl text-amber-50">
      <div class="flex items-center justify-between border-b border-cyan-500/40 pb-2.5 mb-3">
        <h2 id="shareJsonTitle" class="font-oswald text-lg tracking-wider text-cyan-300">📤 SHARE / EXPORT TABLES</h2>
        <button type="button" id="closeShareJsonBtn" class="px-2.5 py-1 rounded bg-stone-800 hover:bg-stone-700 text-cyan-200 font-bold text-sm">✕</button>
      </div>
      <p id="shareJsonHint" class="text-xs text-stone-300 mb-2">
        Copy this JSON to share directly (zero HTTPS warning), or download as shared_tables.json.
      </p>
      <textarea id="shareJsonBox" rows="8" spellcheck="false"
        class="w-full p-2.5 rounded-lg bg-black/80 border border-cyan-500/50 text-amber-100 font-mono-retro text-[11px] focus:outline-none focus:border-cyan-300 select-text"></textarea>
      <div class="mt-3 flex flex-wrap items-center justify-between gap-2">
        <div class="flex items-center gap-2">
          <button type="button" id="btnCopyShareJson" class="px-3 py-1.5 rounded-lg bg-gradient-to-b from-cyan-300 to-cyan-500 text-stone-950 font-oswald font-bold text-xs border border-cyan-100 hover:brightness-110">📋 COPY JSON</button>
          <button type="button" id="btnDownloadShareJson" class="px-3 py-1.5 rounded-lg bg-stone-800 hover:bg-stone-700 text-amber-200 font-oswald font-bold text-xs border border-amber-400/50">💾 DOWNLOAD FILE</button>
        </div>
        <button type="button" id="btnApplyPastedJson" class="px-3.5 py-1.5 rounded-lg bg-gradient-to-b from-emerald-300 to-emerald-500 text-stone-950 font-oswald font-bold text-xs border border-emerald-100 hover:brightness-110">📥 IMPORT PASTED</button>
      </div>
    </div>
  </div>
'''
        if '<script type="module"' in html:
            html = html.replace('<script type="module"', share_modal.strip() + '\n\n  <script type="module"', 1)
            print("  [OK] Added #shareJsonModal (HTTP-safe Copy/Paste Share) to index.html")

    write_text("index.html", html)


NEW_LOAD_AND_SHARE_JS = r'''  function applyTableRows(rows, targetList, isShared = false) {
    for (const row of rows) {
      if (!row || !row.id || !row.geometry) continue;
      sanitizeApronCards(row.geometry);
      const idx = targetList.findIndex(t => t.id === row.id);
      if (idx >= 0) {
        targetList[idx].geometry = row.geometry;
        targetList[idx].hideBgArt = Boolean(row.geometry._hideBgArt);
        if (row.geometry._customTheme) {
          targetList[idx].customTheme = row.geometry._customTheme;
          targetList[idx].theme = {
            ...(targetList[idx].theme || {}),
            glassBg: row.geometry._customTheme.glassBg,
            marqueeBg: row.geometry._customTheme.marqueeBg
          };
        }
        targetList[idx]._hasSavedMod = true;
      } else {
        const base = targetList.find(t => t.id === row.baseTableId) || targetList[0];
        if (!base) continue;
        const clone = JSON.parse(JSON.stringify(base));
        clone.id = row.id;
        clone.name = row.name || 'CUSTOM TABLE';
        clone.manufacturer = isShared ? 'SHARED TABLE' : 'CUSTOM SQLITE';
        clone.description = row.description || `Custom mod based on ${base.name}.`;
        clone.geometry = row.geometry;
        clone.hideBgArt = Boolean(row.geometry._hideBgArt);
        if (row.geometry._customTheme) {
          clone.customTheme = row.geometry._customTheme;
          clone.theme = {
            ...(clone.theme || {}),
            glassBg: row.geometry._customTheme.glassBg,
            marqueeBg: row.geometry._customTheme.marqueeBg
          };
        }
        clone._isCustom = true;
        clone._baseTableId = row.baseTableId || base.id;
        targetList.push(clone);
      }
    }
  }

  // Load shared GitHub tables (www/tables/shared_tables.json) first, then overlay local SQLite (/api/tables)
  async function loadSavedTables(tableList = tables) {
    const targetList = Array.isArray(tableList) ? tableList : [];
    let allRows = [];

    try {
      const sharedResp = await fetch(`./tables/shared_tables.json?v=3.5.0&_=${Date.now()}`);
      if (sharedResp.ok) {
        const sharedData = await sharedResp.json();
        const sharedRows = Array.isArray(sharedData.tables) ? sharedData.tables : [];
        applyTableRows(sharedRows, targetList, true);
        allRows = sharedRows;
      }
    } catch (_) {}

    try {
      const resp = await fetch('/api/tables');
      if (resp.ok) {
        const data = await resp.json();
        const rows = Array.isArray(data.tables) ? data.tables : [];
        applyTableRows(rows, targetList, false);
        allRows = rows;
      }
    } catch (_) {}

    if (onTablesChanged) onTablesChanged();
    return allRows;
  }

  // Export all saved SQLite tables to a downloadable shared_tables.json file
  async function exportAllTablesToJson() {
    try {
      const resp = await fetch('/api/tables');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      const rows = Array.isArray(data.tables) ? data.tables : [];
      if (rows.length === 0) {
        backglass.setStatus('NO SAVED EDITS IN SQLITE YET — CLICK 💾 SAVE ON A TABLE FIRST!');
        return;
      }
      const bundle = {
        ok: true,
        exportedAt: new Date().toISOString(),
        tables: rows
      };
      const blob = new Blob([JSON.stringify(bundle, null, 2)], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'shared_tables.json';
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      audio.playWinChime();
      backglass.setStatus(`📤 EXPORTED ${rows.length} TABLE${rows.length === 1 ? '' : 'S'} TO shared_tables.json!`);
    } catch (err) {
      backglass.setStatus(`EXPORT ERROR: ${err.message}`);
    }
  }

  // Import a shared_tables.json file directly into persistent SQLite (/api/tables)
  async function importTablesFromFile(file) {
    if (!file) return;
    try {
      const sharedResp = await fetch(`./tables/shared_tables.json?v=3.5.1&_=${Date.now()}`);
      if (sharedResp.ok) {
        const sharedData = await sharedResp.json();
        const sharedRows = Array.isArray(sharedData.tables) ? sharedData.tables : [];
        applyTableRows(sharedRows, targetList, true);
        allRows = sharedRows;
      }
    } catch (_) {}

    try {
      const resp = await fetch('/api/tables');
      if (resp.ok) {
        const data = await resp.json();
        const rows = Array.isArray(data.tables) ? data.tables : [];
        applyTableRows(rows, targetList, false);
        allRows = rows;
      }
    } catch (_) {}

    if (onTablesChanged) onTablesChanged();
    return allRows;
  }

  let lastExportJsonStr = '';

  function openShareModal(jsonText) {
    const modal = document.getElementById('shareJsonModal');
    const box = document.getElementById('shareJsonBox');
    if (box) box.value = jsonText || '';
    if (modal) {
      modal.classList.remove('hidden');
      modal.classList.add('flex');
      if (box) {
        box.focus();
        box.select();
      }
    }
  }

  function closeShareModal() {
    const modal = document.getElementById('shareJsonModal');
    if (!modal) return;
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }

  // Open HTTP-safe Share Modal (Copy JSON directly or Download shared_tables.json)
  async function exportAllTablesToJson() {
    try {
      const resp = await fetch('/api/tables');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      const rows = Array.isArray(data.tables) ? data.tables : [];
      if (rows.length === 0) {
        backglass.setStatus('NO SAVED EDITS IN SQLITE YET — CLICK 💾 SAVE ON A TABLE FIRST!');
        return;
      }
      const bundle = {
        ok: true,
        exportedAt: new Date().toISOString(),
        tables: rows
      };
      lastExportJsonStr = JSON.stringify(bundle, null, 2);
      backglass.closeModal('tablesModal');
      openShareModal(lastExportJsonStr);
      backglass.setStatus(`📤 READY TO SHARE ${rows.length} TABLE${rows.length === 1 ? '' : 'S'} — CLICK 📋 COPY JSON OR 💾 DOWNLOAD!`);
    } catch (err) {
      backglass.setStatus(`EXPORT ERROR: ${err.message}`);
    }
  }

  function downloadShareJsonFile() {
    const box = document.getElementById('shareJsonBox');
    const text = (box && box.value.trim()) || lastExportJsonStr;
    if (!text) return;
    const blob = new Blob([text], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'shared_tables.json';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    backglass.setStatus('💾 DOWNLOADING shared_tables.json (IF CHROME WARNS ON HTTP, CLICK "KEEP").');
  }

  async function copyShareJsonToClipboard() {
    const box = document.getElementById('shareJsonBox');
    const text = (box && box.value.trim()) || lastExportJsonStr;
    if (!text) return;
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(text);
      } else if (box) {
        box.select();
        document.execCommand('copy');
      }
      audio.playWinChime();
      backglass.setStatus('📋 COPIED ALL TABLES JSON TO CLIPBOARD! SEND IT TO YOUR BROTHER TO PASTE & IMPORT.');
    } catch (_) {
      if (box) {
        box.select();
        document.execCommand('copy');
      }
      backglass.setStatus('📋 SELECTED JSON — PRESS CTRL+C TO COPY!');
    }
  }

  async function importTablesFromJsonText(text) {
    try {
      const parsed = JSON.parse(text);
      const rows = Array.isArray(parsed)
        ? parsed
        : (Array.isArray(parsed.tables) ? parsed.tables : []);

      if (rows.length === 0) {
        backglass.setStatus('IMPORT FAILED: NO TABLES FOUND IN THAT JSON.');
        return;
      }

      let importedCount = 0;
      for (const row of rows) {
        if (!row || !row.id || !row.geometry) continue;
        const resp = await fetch('/api/tables', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            id: row.id,
            baseTableId: row.baseTableId || row.id,
            name: row.name || 'IMPORTED TABLE',
            description: row.description || 'Imported custom table.',
            geometry: row.geometry
          })
        });
        if (resp.ok) importedCount++;
      }

      await loadSavedTables(tables);
      if (typeof onReloadTable === 'function') onReloadTable();
      closeShareModal();
      backglass.closeModal('tablesModal');
      audio.playWinChime();
      backglass.setStatus(`📥 IMPORTED ${importedCount} TABLE${importedCount === 1 ? '' : 'S'} INTO SQLITE! OPEN "TABLES" TO PLAY.`);
    } catch (err) {
      backglass.setStatus(`IMPORT ERROR: ${err.message}`);
    }
  }

  // Import a shared_tables.json file directly into persistent SQLite (/api/tables)
  async function importTablesFromFile(file) {
    if (!file) return;
    const text = await file.text();
    await importTablesFromJsonText(text);
  }'''


def patch_table_editor_js() -> None:
    """Add shared_tables.json boot loading plus HTTP-safe Copy/Paste & File Export/Import."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Replace either the pre-v3.5.0 loadSavedTables() OR the v3.5.0 applyTableRows..importTablesFromFile block
    load_re = re.compile(
        r"  (?:function applyTableRows\(rows, targetList, isShared = false\) \{|async function loadSavedTables\(tableList = tables\) \{)[\s\S]*?(?=\n  // Save current table geometry|\n  async function saveToServer)"
    )
    if load_re.search(code):
        code = load_re.sub(NEW_LOAD_AND_SHARE_JS, code, count=1)
        print("  [OK] Upgraded loadSavedTables() + HTTP-safe Share/Copy/Paste/Import helpers in tableEditor.js")
    else:
        print("  [ERROR] Could not locate loadSavedTables() in tableEditor.js", file=sys.stderr)
        sys.exit(1)

    # 2. Wire up #btnExportTables, #btnImportTables, and #shareJsonModal buttons
    if "btnCopyShareJson" not in code:
        bind_modal = r"""  document.getElementById('closeShareJsonBtn')?.addEventListener('click', closeShareModal);
  document.getElementById('btnCopyShareJson')?.addEventListener('click', copyShareJsonToClipboard);
  document.getElementById('btnDownloadShareJson')?.addEventListener('click', downloadShareJsonFile);
  document.getElementById('btnApplyPastedJson')?.addEventListener('click', () => {
    const box = document.getElementById('shareJsonBox');
    if (box && box.value.trim()) importTablesFromJsonText(box.value.trim());
  });
"""
        if "btnExportTables" not in code:
            bind_share = r"""  document.getElementById('btnExportTables')?.addEventListener('click', exportAllTablesToJson);
  const importFileInput = document.getElementById('importTablesFile');
  document.getElementById('btnImportTables')?.addEventListener('click', () => {
    if (importFileInput) {
      importFileInput.value = '';
      importFileInput.click();
    }
  });
  importFileInput?.addEventListener('change', (e) => {
    const f = e.target.files && e.target.files[0];
    if (f) importTablesFromFile(f);
  });
""" + bind_modal + "\n  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));"
            code = code.replace(
                "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
                bind_share,
                1,
            )
        else:
            code = code.replace(
                "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
                bind_modal + "\n  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
                1,
            )
        print("  [OK] Wired up HTTP-safe Share Modal buttons in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.5.1 — HTTP-Safe Share/Copy/Paste + Export/Import Custom Tables...")
    ensure_shared_tables_json()
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.5.1!")
    print("To automatically share ALL your current SQLite table edits with your brother in GitHub/Dockhand, run:")
    print("  curl -s http://localhost:8190/api/tables > /Volume1/MNPpc/BingoPinball/www/tables/shared_tables.json")
    print('  ./Deploy.sh push "v3.5.1: Add HTTP-safe Copy/Paste Share modal & bundle custom tables"')


if __name__ == "__main__":
    main()