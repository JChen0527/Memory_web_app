// 圖片、聲音的網址。上線時 scripts/build.mjs 會產生 js/files.js（每個檔案的內容代碼），內容一變網址就變，手機可以放心存很久
export const asset = p => p + (globalThis.MoliangFiles?.[p] ? '?v=' + globalThis.MoliangFiles[p] : '');
