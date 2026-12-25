// 載入失敗時的提示。放成獨立檔案，網頁就不需要任何 inline script
addEventListener('error', () => { const m = document.getElementById('loadmsg'); if (m && !window.__ok) m.textContent = '載入失敗，請確認網路後重新整理。'; }, true);
