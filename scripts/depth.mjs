// 深度圖（assets/*_z.png，R、G 是一個 16 位元的數字）→ 更小的無損檔 .bin。原始 PNG 留在 repo，只有上線的版本會轉。讀的那一半在 tools/kit/calm.py
import { inflateSync, deflateSync } from 'node:zlib';
export function readPng(d) { // 只處理 8 位元 RGB、不交錯的 PNG
  if (d.readUInt32BE(0) !== 0x89504E47) throw Error('not png'); let i = 8, w = 0, h = 0; const z = [];
  while (i < d.length) { const n = d.readUInt32BE(i), t = d.toString('latin1', i + 4, i + 8); if (t === 'IHDR') { w = d.readUInt32BE(i + 8); h = d.readUInt32BE(i + 12); if (d[i + 16] !== 8 || d[i + 17] !== 2 || d[i + 20]) throw Error('png kind'); } else if (t === 'IDAT') z.push(d.subarray(i + 8, i + 8 + n)); i += 12 + n; }
  const b = inflateSync(Buffer.concat(z)), L = w * 3, o = Buffer.alloc(L * h); let up = Buffer.alloc(L);
  for (let y = 0, p = 0; y < h; y++) { const k = b[p++], r = o.subarray(y * L, y * L + L); for (let x = 0; x < L; x++) { const a = x > 2 ? r[x - 3] : 0, c = x > 2 ? up[x - 3] : 0, e = up[x]; let g = 0; if (k === 1) g = a; else if (k === 2) g = e; else if (k === 3) g = a + e >> 1; else if (k === 4) { const q = a + e - c, m = Math.abs(q - a), n = Math.abs(q - e), l = Math.abs(q - c); g = m <= n && m <= l ? a : n <= l ? e : c; } r[x] = b[p++] + g; } up = r; }
  return { w, h, o };
}
export function packDepth(png) {
  const { w, h, o } = readPng(png), n = w * h, p = new Uint16Array((w + 1) * (h + 1)), b = Buffer.alloc(n * 2);
  for (let y = 0, i = 0; y < h; y++) for (let x = 0, k = (y + 1) * (w + 1) + 1; x < w; x++, k++, i++) {
    if (o[i * 3 + 2]) throw Error('blue is used'); const v = p[k] = o[i * 3] << 8 | o[i * 3 + 1], L = p[k - 1], U = p[k - w - 1], C = p[k - w - 2], mx = Math.max(L, U), mn = Math.min(L, U), g = C >= mx ? mn : C <= mn ? mx : L + U - C;
    let s = v - g & 65535; if (s > 32767) s -= 65536; const z = s < 0 ? -2 * s - 1 : 2 * s; b[i] = z >> 8; b[n + i] = z & 255;
  }
  const H = Buffer.from('MLZ1\0\0\0\0', 'latin1'); H.writeUInt16BE(w, 4); H.writeUInt16BE(h, 6); return Buffer.concat([H, deflateSync(b, { level: 9 })]);
}
