// 關掉長按和右鍵的複製、存圖、拖曳。打字的格子例外，要能貼上和改字（送球代碼 #sOut 也是，自動複製失敗時要靠它）
const typing = e => e.target instanceof Element && !!e.target.closest('input:not([type=range],[type=radio],[type=checkbox],[type=file]),textarea');
for (const k of ['contextmenu', 'selectstart', 'dragstart', 'copy', 'cut']) document.addEventListener(k, e => { if (!typing(e)) e.preventDefault(); }, true);
