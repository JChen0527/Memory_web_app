// 只把這份清單裡的前端檔案放進 dist/，後端程式、測試和工具不會被公開
import { cp, rm, mkdir, writeFile, readdir, readFile } from 'node:fs/promises'; import { createHash } from 'node:crypto'; import { packDepth } from './depth.mjs';
const PUBLIC = ['index.html', 'keys.html', 'keys.css', 'app.css', 'js', 'assets'];
await rm('dist', { recursive: true, force: true }); await mkdir('dist'); for (const p of PUBLIC) await cp(p, 'dist/' + p, { recursive: true });
// 深度圖換成更小的無損檔
for (const f of await readdir('assets')) if (/_z\.png$/.test(f)) { await writeFile('dist/assets/' + f.replace('.png', '.bin'), packDepth(await readFile('assets/' + f))); await rm('dist/assets/' + f); }
// 每個檔案的網址帶上內容代碼：內容沒變就一直用手機裡存的，變了就重新下載
const files = {}, add = async p => { files[p] = createHash('sha256').update(await readFile('dist/' + p)).digest('hex').slice(0, 8); }, list = (await readdir('dist/assets', { recursive: true, withFileTypes: true })).filter(e => e.isFile()).map(e => (e.parentPath + '/' + e.name).replace(/^dist\//, '')).sort();
for (const p of list) if (!p.endsWith('.css')) await add(p);
const edit = async (p, f) => writeFile(p, f(await readFile(p, 'utf8'))), stamp = p => { if (!files[p]) throw Error('missing ' + p); return p + '?v=' + files[p]; };
for (const p of list) if (p.endsWith('.css')) { const d = p.slice(0, p.lastIndexOf('/') + 1); await edit('dist/' + p, s => s.replace(/url\((?!data:)([^)]+)\)/g, (_, u) => `url(${stamp(d + u).slice(d.length)})`)); await add(p); }
await writeFile('dist/js/files.js', 'window.MoliangFiles=' + JSON.stringify(files) + ';\n');
// 主程式會用到的模組先一起下載，不用一層一層等
const seen = new Set(), walk = async f => { if (seen.has(f)) return; seen.add(f); for (const m of (await readFile('js/' + f, 'utf8')).matchAll(/^import .*?from '\.\/([\w.-]+)'/gm)) await walk(m[1]); }; await walk('main.js');
await edit('dist/index.html', s => s.replace('</head>', [...seen].map(f => `<link rel="modulepreload" href="js/${f}">`).join('') + '\n</head>').replace('<script src="js/boot.js">', '<script src="js/files.js"></script>$&'));
for (const p of ['index.html', 'keys.html']) await edit('dist/' + p, s => s.replace(/(?<=(?:src|href)=")assets\/[^"?]+/g, stamp));
export const CSP = ["default-src 'none'", "script-src 'self'", "style-src 'self'", "img-src 'self' blob: data:", "media-src 'self' blob:", "font-src 'self'", "connect-src 'self' blob:", "form-action 'none'", "base-uri 'none'", "frame-ancestors 'none'", 'upgrade-insecure-requests'].join('; ');
await writeFile('dist/_headers', `/*
  Content-Security-Policy: ${CSP}
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: no-referrer
  Strict-Transport-Security: max-age=31536000
  Cross-Origin-Opener-Policy: same-origin
  Cross-Origin-Resource-Policy: same-origin
  Permissions-Policy: accelerometer=(self), gyroscope=(self), camera=(), microphone=(), geolocation=(), payment=(), usb=()
/assets/*
  Cache-Control: public, max-age=2592000
`);
console.log('dist:', (await readdir('dist')).join(' '));
