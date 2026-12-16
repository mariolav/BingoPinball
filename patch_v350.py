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
    """Bump version to v3.5.0 and add Export / Import buttons to #tablesModal."""
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.5.0", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.5.0", html)

    if 'id="btnExportTables"' not in html:
        share_bar = (
            '\n      <div class="mt-4 pt-3 border-t border-amber-500/40 flex items-center justify-between gap-2">\n'
            '        <button type="button" id="btnExportTables" title="Download all your saved/edited tables as shared_tables.json"\n'
            '          class="flex-1 px-3 py-2 rounded-lg bg-gradient-to-b from-cyan-300 to-cyan-500 text-stone-950 font-oswald font-bold text-xs tracking-wider border border-cyan-100 hover:brightness-110">\n'
            '          📤 EXPORT ALL (.JSON)\n'
            '        </button>\n'
            '        <button type="button" id="btnImportTables" title="Import a shared_tables.json file into your SQLite database"\n'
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
      const text = await file.text();
      const parsed = JSON.parse(text);
      const rows = Array.isArray(parsed)
        ? parsed
        : (Array.isArray(parsed.tables) ? parsed.tables : []);

      if (rows.length === 0) {
        backglass.setStatus('IMPORT FAILED: NO TABLES FOUND IN THAT JSON FILE.');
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
      backglass.closeModal('tablesModal');
      audio.playWinChime();
      backglass.setStatus(`📥 IMPORTED ${importedCount} TABLE${importedCount === 1 ? '' : 'S'} INTO SQLITE! OPEN "TABLES" TO PLAY.`);
    } catch (err) {
      backglass.setStatus(`IMPORT ERROR: ${err.message}`);
    }
  }'''


def patch_table_editor_js() -> None:
    """Add shared_tables.json boot loading plus Export / Import JSON handlers to tableEditor.js."""
    rel = "js/ui/tableEditor.js"
    code = read_text(rel)

    # 1. Replace loadSavedTables() with applyTableRows + loadSavedTables + export/import helpers
    if "function exportAllTablesToJson" not in code:
        load_re = re.compile(
            r"  async function loadSavedTables\(tableList = tables\) \{[\s\S]*?(?=\n  // Save current table geometry|\n  async function saveToServer)"
        )
        if load_re.search(code):
            code = load_re.sub(NEW_LOAD_AND_SHARE_JS, code, count=1)
            print("  [OK] Upgraded loadSavedTables() + added Export/Import helpers in tableEditor.js")
        else:
            print("  [ERROR] Could not locate loadSavedTables() in tableEditor.js", file=sys.stderr)
            sys.exit(1)
    else:
        print("  [OK] tableEditor.js already has Export/Import helpers")

    # 2. Wire up #btnExportTables, #btnImportTables, and #importTablesFile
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

  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));"""
        code = code.replace(
            "  document.getElementById('edCloseBtn')?.addEventListener('click', () => toggle(false));",
            bind_share,
            1,
        )
        print("  [OK] Wired up Export/Import buttons in tableEditor.js")

    write_text(rel, code)


def main() -> None:
    if not WWW_DIR.is_dir():
        print(f"Error: {WWW_DIR} not found!", file=sys.stderr)
        sys.exit(1)

    print("Applying v3.5.0 — Share, Export & Import Custom Tables...")
    ensure_shared_tables_json()
    patch_index_html()
    patch_table_editor_js()

    print("\n✅ Updated to v3.5.0!")
    print("To automatically share ALL your current SQLite table edits with your brother in GitHub/Dockhand, run:")
    print("  curl -s http://localhost:8190/api/tables > /Volume1/MNPpc/BingoPinball/www/tables/shared_tables.json")
    print('  ./Deploy.sh push "v3.5.0: Add Export/Import & share all custom tables with my brother"')


if __name__ == "__main__":
    main()