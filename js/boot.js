// 載入失敗時的提示。放成獨立檔案，網頁就不需要任何 inline script
addEventListener('error', () => { const m = document.getElementById('loadmsg'); if (m && !window.__ok) m.textContent = '載入失敗，請確認網路後重新整理。'; }, true);
// 登入回來：先退回登入前的那一頁，登入頁面就不會留在返回鍵的路上。退不回去就照常在這裡繼續
(() => {
  try {
    const q = new URLSearchParams(location.search).get('login'), base = sessionStorage.getItem('ml_base'); if (!q || base === null) return; sessionStorage.removeItem('ml_base');
    const by = +base - (history.length - 1); if (!(by < 0) || history.length >= 50) return; sessionStorage.setItem('ml_login', q); document.documentElement.classList.add('back'); history.go(by);
  } catch { }
})();
addEventListener('pageshow', e => { try { if (e.persisted && sessionStorage.getItem('ml_login')) location.reload(); } catch { } });
