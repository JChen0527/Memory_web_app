// 每位玩家一把金鑰(DEK)，由 Secrets 裡的主金鑰包住。AAD 綁定用途和編號，密文搬到別的欄位或別人名下就解不開
const te = new TextEncoder(), td = new TextDecoder();
export const b64u = b => btoa(Array.from(new Uint8Array(b), x => String.fromCharCode(x)).join('')).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
export const unb64u = s => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
export const random = n => b64u(crypto.getRandomValues(new Uint8Array(n)));
export const sha256 = async s => b64u(await crypto.subtle.digest('SHA-256', te.encode(s)));
const aes = raw => crypto.subtle.importKey('raw', raw, 'AES-GCM', false, ['encrypt', 'decrypt']);
async function seal(key, data, aad) { const iv = crypto.getRandomValues(new Uint8Array(12)), c = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv, additionalData: te.encode(aad) }, key, data)), o = new Uint8Array(12 + c.length); o.set(iv); o.set(c, 12); return b64u(o); }
async function unseal(key, s, aad) { const b = unb64u(s); return new Uint8Array(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b.slice(0, 12), additionalData: te.encode(aad) }, key, b.slice(12))); }

function masters(env) { // MASTER_KEYS = {"1":"base64url 的 32 bytes", "2":...}，數字最大的用來包新的
  const all = JSON.parse(env.MASTER_KEYS), top = Math.max(...Object.keys(all).map(Number)); if (!Number.isInteger(top)) throw new Error('master key missing');
  return { top, get: v => { const raw = unb64u(all[v]); if (raw.length !== 32) throw new Error('master key must be 32 bytes'); return aes(raw); } };
}
export async function newDek(env, uid) { const m = masters(env), raw = crypto.getRandomValues(new Uint8Array(32)); return { dek: await seal(await m.get(m.top), raw, `dek:${uid}`), kv: m.top }; }
export async function rewrap(env, u) { const m = masters(env); if (u.kv === m.top) return null; const raw = await unseal(await m.get(u.kv), u.dek, `dek:${u.id}`); return { dek: await seal(await m.get(m.top), raw, `dek:${u.id}`), kv: m.top }; }
export async function box(env, u) {
  const raw = await unseal(await masters(env).get(u.kv), u.dek, `dek:${u.id}`), base = await crypto.subtle.importKey('raw', raw, 'HKDF', false, ['deriveBits']);
  const derive = info => crypto.subtle.deriveBits({ name: 'HKDF', hash: 'SHA-256', salt: new Uint8Array(32), info: te.encode(info) }, base, 256), text = await aes(await derive('text'));
  return { seal: (o, use) => seal(text, te.encode(JSON.stringify(o)), `${u.id}:${use}`), open: async (s, use) => JSON.parse(td.decode(await unseal(text, s, `${u.id}:${use}`))), file: () => derive('file') };
}
// 第三方給的帳號代碼只存 HMAC，資料庫外流也對不回 Google 或 LINE 帳號
export async function hideSub(env, provider, sub) { const raw = unb64u(env.SUB_PEPPER); if (raw.length < 32) throw new Error('pepper too short'); const k = await crypto.subtle.importKey('raw', raw, { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']); return b64u(await crypto.subtle.sign('HMAC', k, te.encode(`${provider}:${sub}`))); }
