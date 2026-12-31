/* Polimetrics v2: Shared Theme Switcher, Responsive Table Helper & CSV Exporter */
(function () {
  const STORAGE_KEY = 'polimetrics-theme';
  const root = document.documentElement;
  const saved = localStorage.getItem(STORAGE_KEY);
  if (saved === 'light' || saved === 'dark') {
    root.setAttribute('data-theme', saved);
  }

  function updateThemeButtons() {
    const lang = root.lang === 'en' ? 'en' : 'tr';
    const current = root.getAttribute('data-theme') || 'system';
    const labels = {
      tr: { system: 'Tema: Sistem', light: 'Tema: Açık', dark: 'Tema: Koyu' },
      en: { system: 'Theme: System', light: 'Theme: Light', dark: 'Theme: Dark' },
    };
    document.querySelectorAll('[data-theme-toggle]').forEach((btn) => {
      btn.textContent = labels[lang][current] || labels[lang].system;
    });
  }

  document.addEventListener('DOMContentLoaded', () => {
    updateThemeButtons();
    // Gazete künyesindeki tarih
    const sb = document.querySelector('.sb');
    if (sb) {
      const t = document.createElement('time');
      t.className = 'kunye-tarih';
      t.textContent = new Date().toLocaleDateString(root.lang === 'en' ? 'en-GB' : 'tr-TR', { day: 'numeric', month: 'long', year: 'numeric', weekday: 'long', timeZone: 'Europe/Istanbul' });
      sb.prepend(t);
    }
    document.querySelectorAll('[data-theme-toggle]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const cur = root.getAttribute('data-theme') || 'system';
        const next = cur === 'system' ? 'light' : cur === 'light' ? 'dark' : 'system';
        if (next === 'system') {
          root.removeAttribute('data-theme');
          localStorage.removeItem(STORAGE_KEY);
        } else {
          root.setAttribute('data-theme', next);
          localStorage.setItem(STORAGE_KEY, next);
        }
        updateThemeButtons();
      });
    });

    new MutationObserver(() => {
      for (const cell of document.querySelectorAll('.stack td:not([data-l])')) {
        const tbl = cell.closest('table');
        if (!tbl || !tbl.rows[0]) continue;
        let idx = 0;
        let prev = cell;
        while ((prev = prev.previousElementSibling)) idx += prev.colSpan;
        cell.dataset.l = tbl.rows[0].cells[idx]?.textContent || '';
      }
    }).observe(document.body, { childList: true, subtree: true });
  });

  window.PolimetricsCSV = function (filename, headers, rows) {
    const esc = (v) => `"${String(v ?? '').replace(/"/g, '""').replace(/\r?\n/g, ' ')}"`;
    const lines = [headers.map(esc).join(',')];
    for (const r of rows) {
      lines.push(headers.map((h) => esc(r[h])).join(','));
    }
    const blob = new Blob(['\uFEFF' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  };
})();
