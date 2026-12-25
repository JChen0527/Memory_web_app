// 載入失敗時的提示。放成獨立檔案，網頁就不需要任何 inline script
addEventListener('error', () => { const m = document.getElementById('loadmsg'); if (m && !window.__ok && !window.__gate) m.textContent = '載入失敗，請確認網路後重新整理。'; }, true);
// 手機開放 Google Chrome，iPhone 另外開放 Safari（和 iPhone 的 Chrome 同一套核心）。其他瀏覽器（三星、LINE 內建等）會改掉顏色、畫錯球或不能登入。電腦不限制
(() => {
  const ua = navigator.userAgent, phone = /Android|iPhone|iPad|iPod/.test(ua); if (!phone) return;
  const brands = navigator.userAgentData?.brands, ios = !/Android/.test(ua);
  if (ios ? /CriOS\//.test(ua) || /Version\/[\d.]+.* Safari\/[\d.]+$/.test(ua) && !/FxiOS|EdgiOS|OPiOS|OPT\/|DuckDuckGo|Line\/|FBA[NV]|Instagram|GSA\//.test(ua) || matchMedia('(display-mode:standalone)').matches : brands?.length ? brands.some(b => b.brand === 'Google Chrome') : /Gecko\) Chrome\/[\d.]+ (Mobile )?Safari\/[\d.]+$/.test(ua)) return;
  window.__gate = true; document.body.classList.add('gate');
  const box = document.getElementById('load'), make = (tag, text, cls) => { const e = document.createElement(tag); e.textContent = text; if (cls) e.className = cls; box.append(e); return e; };
  document.getElementById('loadmsg').textContent = ios ? '請用 Safari 或 Chrome 打開' : '請用 Google Chrome 打開';
  make('p', (ios ? '這個 App 內建的瀏覽器' : '手機目前只支援 Chrome，其他瀏覽器') + '的畫面會不正確。登入同一個帳號，回憶都還在。', 'why');
  const rest = location.host + location.pathname + location.search + location.hash; // 分享連結的內容在 # 後面，要一起帶過去
  const go = make('a', '用 Chrome 打開', 'gold'); go.id = 'gateGo'; go.href = ios ? 'googlechromes://' + rest : 'intent://' + rest + '#Intent;scheme=https;package=com.android.chrome;end';
  const copy = make('button', '複製網址', 'line'); copy.id = 'gateCopy'; copy.type = 'button';
  const said = make('span', '沒有反應的話，複製網址，再到' + (ios ? ' Safari ' : ' Chrome ') + '貼上。', 'said'); said.setAttribute('role', 'status');
  copy.onclick = async () => { try { await navigator.clipboard.writeText(location.href); said.textContent = '複製好了，到' + (ios ? ' Safari ' : ' Chrome ') + '的網址列貼上。'; } catch { said.textContent = '這裡不能複製，請到' + (ios ? ' Safari ' : ' Chrome ') + '輸入 ' + location.host; } };
})();
// 登入回來：先退回登入前的那一頁，登入頁面就不會留在返回鍵的路上。退不回去就照常在這裡繼續
(() => {
  try {
    const q = new URLSearchParams(location.search).get('login'), base = sessionStorage.getItem('ml_base'); if (!q || base === null) return; sessionStorage.removeItem('ml_base');
    const by = +base - (history.length - 1); if (!(by < 0) || history.length >= 50) return; sessionStorage.setItem('ml_login', q); document.documentElement.classList.add('back'); history.go(by);
  } catch { }
})();
addEventListener('pageshow', e => { try { if (e.persisted && sessionStorage.getItem('ml_login')) location.reload(); } catch { } });
