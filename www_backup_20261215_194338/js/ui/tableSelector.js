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
