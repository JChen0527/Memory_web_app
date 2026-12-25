// 看檔案內容判斷格式，不信任副檔名；影片裡的拍攝地點由後端抹掉
const at = (b, o, s) => { for (let i = 0; i < s.length; i++) if (b[o + i] !== s.charCodeAt(i)) return false; return true; };
export function sniff(b) {
  if (b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) return ['image/jpeg']; if (at(b, 0, '\x89PNG\r\n\x1a\n')) return ['image/png']; if (at(b, 0, 'GIF87a') || at(b, 0, 'GIF89a')) return ['image/gif'];
  if (at(b, 0, 'RIFF')) return at(b, 8, 'WEBP') ? ['image/webp'] : at(b, 8, 'WAVE') ? ['audio/wav', 'audio/x-wav'] : []; if (at(b, 4, 'ftyp')) return ['video/mp4', 'video/quicktime', 'audio/mp4', 'audio/x-m4a'];
  if (at(b, 0, '\x1aE\xdf\xa3')) return ['video/webm', 'audio/webm']; if (at(b, 0, 'OggS')) return ['audio/ogg']; if (at(b, 0, 'fLaC')) return ['audio/flac']; if (at(b, 0, '#!AMR')) return ['audio/amr'];
  if (b[0] === 0xff && (b[1] & 0xf6) === 0xf0) return ['audio/aac']; if (at(b, 0, 'ID3') || (b[0] === 0xff && (b[1] & 0xe0) === 0xe0)) return ['audio/mpeg']; return [];
}
const u32 = (b, o) => (b[o] << 24 | b[o + 1] << 16 | b[o + 2] << 8 | b[o + 3]) >>> 0;
export function strip(b, type) { // 直接改傳進來的內容；回傳 false 表示結構不對
  if (type === 'image/jpeg') { let o = 2; while (o + 4 <= b.length) { if (b[o] !== 0xff) return false; const m = b[o + 1]; if (m === 0xff) { o++; continue; } if (m === 0xda || m === 0xd9) return true; if (m >= 0xd0 && m <= 0xd7 || m === 1) { o += 2; continue; } const n = b[o + 2] << 8 | b[o + 3]; if (n < 2 || o + 2 + n > b.length) return false; if (m === 0xe1 || m === 0xed) b.fill(0, o + 4, o + 2 + n); o += 2 + n; } return false; }
  if (type === 'image/png') { let o = 8; while (o + 12 <= b.length) { const n = u32(b, o); if (o + 12 + n > b.length) return false; if (at(b, o + 4, 'eXIf') || at(b, o + 4, 'iTXt') || at(b, o + 4, 'tEXt') || at(b, o + 4, 'zTXt')) return false; if (at(b, o + 4, 'IEND')) return true; o += 12 + n; } return false; }
  if (type === 'image/webp') { let o = 12; while (o + 8 <= b.length) { const n = b[o + 4] | b[o + 5] << 8 | b[o + 6] << 16 | b[o + 7] << 24 >>> 0; if (at(b, o, 'EXIF') || at(b, o, 'XMP ')) b.fill(0, o + 8, Math.min(b.length, o + 8 + n)); if (n < 0) return false; o += 8 + n + (n & 1); } return true; }
  if (/mp4|quicktime|m4a/.test(type)) { let o = 0, ok = false; while (o + 8 <= b.length) { let n = u32(b, o), h = 8; if (n === 1) { if (o + 16 > b.length) return false; n = u32(b, o + 8) * 4294967296 + u32(b, o + 12); h = 16; } else if (n === 0) n = b.length - o; if (n < h || o + n > b.length) return false; if (at(b, o + 4, 'moov') || at(b, o + 4, 'meta') || at(b, o + 4, 'udta') || at(b, o + 4, 'uuid')) { ok ||= at(b, o + 4, 'moov'); wipe(b, o + h, o + n); } o += n; } return ok; }
  return true;
}
function wipe(b, s, e) { // ISO 6709 座標文字（iPhone、Android 都用這種）與 3GPP 的 loci
  const digit = x => x >= 48 && x <= 57;
  for (let i = s; i < e; i++) {
    if (b[i] === 0x6c && at(b, i, 'loci') && i - 4 >= s) { const n = u32(b, i - 4); if (n >= 8 && n < 4096 && i - 4 + n <= e) { b.fill(0, i + 4, i - 4 + n); b.set([102, 114, 101, 101], i); } continue; }
    if ((b[i] === 43 || b[i] === 45) && digit(b[i + 1]) && digit(b[i + 2])) { const m = /^[+-]\d{2,6}(\.\d+)?[+-]\d{3,7}(\.\d+)?([+-]\d+(\.\d+)?)?(CRS[\w]*)?\/?/.exec(String.fromCharCode(...b.subarray(i, Math.min(e, i + 64)))); if (m) { b.fill(48, i, i + m[0].length); i += m[0].length - 1; } }
  }
}
