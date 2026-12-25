// 閃卡由後端決定：同一位玩家的同一個檔案，結果永遠一樣，刪掉重放也刷不出來
import { hideSub, unb64u } from './crypto.js';
export const CHANCE = .01, KINDS = 5; // 機率 1%；亮膜種類。新增種類只往後加，已經抽到的不會變
const EDGE = 65536;
export async function draw(env, uid, type, data, chance = CHANCE) {
  if (!/^(image|video)\//.test(type)) return 0; const n = data.length, a = data.subarray(0, EDGE), b = data.subarray(Math.max(EDGE, n - EDGE)), part = new Uint8Array(a.length + b.length + 4); part.set(a); part.set(b, a.length); new DataView(part.buffer).setUint32(a.length + b.length, n); // 只看頭尾，大影片也不花時間
  const id = Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256', part)), x => x.toString(16).padStart(2, '0')).join(''), r = new DataView(unb64u(await hideSub(env, 'foil', `${uid}:${id}`)).buffer);
  return r.getUint32(0) / 2 ** 32 < chance ? 1 + r.getUint32(4) % KINDS : 0;
}
