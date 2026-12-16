# ... existing code ...
def write_text(rel_path: str, content: str) -> None:
    p = WWW_DIR / rel_path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content.lstrip("\n"), encoding="utf-8", newline="\n")
    print(f"  [OK] {p}")


def remove_div_by_id(html: str, div_id: str) -> str:
    """Remove all <div id="...">...</div> blocks using balanced tag counting (prevents duplicate bars)."""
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
# 1. UPDATED TABLE EDITOR TOOLBAR HTML (injected into www/index.html)
# =============================================================================
# ... existing code ...
def patch_index_html() -> None:
    html = read_text("index.html")
    html = re.sub(r"\bv\d+\.\d+\.\d+\b", "v3.1.2", html)
    html = re.sub(r"\?v=\d+\.\d+\.\d+", "?v=3.1.2", html)

    # 1. Ensure 🛠️ EDIT toggle button exists next to 🔧 TEST
    if 'id="btnEditMode"' not in html and 'id="btnTestMode"' in html:
        edit_btn = (
            '          <button id="btnEditMode" title="Open Visual Table Editor (SQLite)"\n'
            '            class="px-2 py-1 rounded-md bg-gradient-to-b from-stone-200 to-stone-400 text-stone-900 font-oswald font-bold text-[11px] border border-white shadow hover:brightness-105 active:translate-y-px">\n'
            '            🛠️ EDIT\n'
            '          </button>\n'
        )
        html = html.replace('<button id="btnTestMode"', edit_btn + '          <button id="btnTestMode"', 1)

    # 2. Remove ALL previous/duplicate #tableEditorBar blocks and insert strictly ONE clean toolbar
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
    elif '<canvas id="playfieldCanvas"></canvas>' in html:
        html = html.replace(
            '<canvas id="playfieldCanvas"></canvas>\n      </div>',
            '<canvas id="playfieldCanvas"></canvas>\n      </div>\n\n' + EDITOR_BAR_HTML.strip(),
            1,
        )
    else:
        print("  [WARN] Could not locate insertion anchor for #tableEditorBar in index.html", file=sys.stderr)

    # 3. Ensure strictly ONE Save Custom Table modal exists
    html = remove_div_by_id(html, "saveTableModal")
    if '<script type="module"' in html:
        html = html.replace('<script type="module"', SAVE_TABLE_MODAL_HTML.strip() + '\n\n  <script type="module"', 1)

    write_text("index.html", html)


# =============================================================================
# 2. COMPLETE v3.1.0 TABLE EDITOR (www/js/ui/tableEditor.js)
# =============================================================================
# ... existing code ...
export function createTableEditor({
  getActiveTable,
  getTable,
  tables = null,
  physics,
  renderer,
  audio,
  backglass,
  onTablesChanged
}) {
  let active = false;
  let activeTool = 'move';
  let selected = null;
  let dragging = null;
  let wallStart = null;
  let pointerPt = { x: -999, y: -999 };

  const barEl = document.getElementById('tableEditorBar');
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
  const toggleBgArtBtn = document.getElementById('edToggleBgArt');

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
# ... existing code ...
  function updateBgArtButton() {
    const t = resolveTable();
    if (!toggleBgArtBtn || !t) return;
    const hidden = Boolean(t.hideBgArt);
    toggleBgArtBtn.textContent = hidden ? '🎨 BG ART: OFF' : '🎨 BG ART: ON';
    toggleBgArtBtn.className = hidden
      ? 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-purple-400 text-stone-950 border border-purple-200 hover:brightness-110'
      : 'px-2 py-1 rounded text-[11px] font-oswald font-bold bg-stone-800 text-purple-200 border border-purple-400/60 hover:brightness-110';
  }

  function updateInspectorUI() {
# ... existing code ...
  function syncLiveTable() {
    const t = resolveTable();
    if (!t) return;
    if (physics.reloadGeometry) physics.reloadGeometry(t);
    renderer.loadTable(t);
    updateInspectorUI();
  }

  function setTool(tool) {
    if (!tool) return;
    activeTool = tool;
    wallStart = null;
    (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
      const isMatch = btn.dataset.edtool === tool;
      btn.classList.toggle('bg-cyan-400', isMatch);
      btn.classList.toggle('text-stone-950', isMatch);
      btn.classList.toggle('ring-2', isMatch);
      btn.classList.toggle('ring-cyan-200', isMatch);
      btn.classList.toggle('bg-stone-800', !isMatch);
    });
    const labels = {
      move: 'MOVE: DRAG ANY PART, SLINGSHOT, OR LINE ENDPOINT — USE DUP / SHRINK / GROW / HIT & LIT BELOW.',
      addRedPin: 'CLICK PLAYFIELD TO PLACE A RED REBOUND PIN.',
      addYellowPin: 'CLICK PLAYFIELD TO PLACE A YELLOW GUIDE PIN.',
      addPop: 'CLICK PLAYFIELD TO PLACE AN ACTIVE POP BUMPER (100 PTS).',
      addSling: 'CLICK PLAYFIELD TO PLACE A TRIANGULAR SLINGSHOT KICKER.',
      addWall: 'CLICK START POINT, THEN CLICK END POINT TO DRAW A CHROME GUIDE LINE.',
      delete: 'CLICK ANY PIN, BUMPER, SLINGSHOT, TARGET, OR LINE TO DELETE IT.',
      dropBall: 'CLICK PLAYFIELD TO DROP A LIVE STEEL BALL & TEST BOUNCES!'
    };
    backglass.setStatus(`🛠️ EDIT — ${labels[tool] || ''}`);
  }

  function toggle(forceState = null) {
# ... existing code ...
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
        lit: false
      });
      selected = { kind: 'popBumper', index: g.popBumpers.length - 1 };
      audio.playRelayClick(1.3);
      syncLiveTable();
      backglass.setStatus(`ADDED POP BUMPER AT (${c.x}, ${c.y}).`);
      return true;
    }

    if (activeTool === 'addSling') {
      const c = clampPlayfield(pt.x, pt.y);
      if (!g.slingshots) g.slingshots = [];
      if (!g.wallSegments) g.wallSegments = [];
      const isRight = c.x > 214;
      const sl = isRight
        ? { side: 'right', ax: c.x + 16, ay: c.y - 34, bx: c.x - 20, by: c.y + 34, cx: c.x + 16, cy: c.y + 24, kickX: -5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false }
        : { side: 'left', ax: c.x - 16, ay: c.y - 34, bx: c.x + 20, by: c.y + 34, cx: c.x - 16, cy: c.y + 24, kickX: 5.0, kickY: -3.4, points: 10, litPoints: 100, lit: false };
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
# ... existing code ...
  async function saveToServer(targetId, targetName, isCustom = false) {
    const t = resolveTable();
    if (!t) return;
    const payload = JSON.parse(JSON.stringify(t));
# ... existing code ...
  async function resetCurrentTable() {
    const t = resolveTable();
    if (!t) return;
    try {
# ... existing code ...
  // Bind toolbar & inspector buttons (scoped to #tableEditorBar so clicks always resolve)
  if (toggleBtn) toggleBtn.addEventListener('click', () => toggle());
  (barEl || document).querySelectorAll('.ed-tool-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      audio.playRelayClick(1.1);
      setTool(btn.dataset.edtool);
    });
  });

  if (dupBtn) dupBtn.addEventListener('click', duplicateSelected);
# ... existing code ...
  if (toggleBgArtBtn) {
    toggleBgArtBtn.addEventListener('click', () => {
      const t = resolveTable();
      if (!t) return;
      t.hideBgArt = !t.hideBgArt;
      audio.playRelayClick(1.1);
      syncLiveTable();
      backglass.setStatus(t.hideBgArt ? 'BACKGROUND DRAWINGS REMOVED — CLEAN DECK ACTIVE.' : 'BACKGROUND DRAWINGS RESTORED.');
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
# ... existing code ...
    print("Applying v3.1.2 — Deduplicate Table Editor bar & fix Add Item tools...")
    patch_index_html()
    write_text("js/ui/tableEditor.js", TABLE_EDITOR_JS)
    patch_physics_js()
    patch_renderer_js()

    print("\n✅ Updated to v3.1.2! Now run:")
    print('  ./Deploy.sh push "v3.1.2: Fix duplicate editor bar so Add Pin/Pop/Sling/Line tools work"')


if __name__ == "__main__":
    main()