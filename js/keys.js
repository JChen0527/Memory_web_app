// 金鑰只在這台裝置上產生，這個檔案沒有任何連線
const $ = i => document.getElementById(i), key = () => btoa(String.fromCharCode(...crypto.getRandomValues(new Uint8Array(32)))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
$('make').onclick = () => { $('k1').value = JSON.stringify({ 1: key() }); $('k2').value = key(); $('out').hidden = false; $('make').hidden = true; };
document.querySelectorAll('[data-copy]').forEach(b => b.onclick = async () => { const t = $(b.dataset.copy); try { await navigator.clipboard.writeText(t.value); b.textContent = '已複製'; } catch { t.select(); b.textContent = '請長按上面的文字複製'; } });
