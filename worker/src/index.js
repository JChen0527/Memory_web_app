// 後端入口。網頁檔案由平台直接送出（安全標頭在 scripts/build.mjs），只有 /api/* 會進到這裡
import { makeApp } from './app.js';
export default makeApp();
