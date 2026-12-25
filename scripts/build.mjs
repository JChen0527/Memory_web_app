// 只把這份清單裡的前端檔案放進 dist/，後端程式、測試和工具不會被公開
import { cp, rm, mkdir, writeFile, readdir } from 'node:fs/promises';
const PUBLIC = ['index.html', 'keys.html', 'keys.css', 'app.css', 'js', 'assets'];
await rm('dist', { recursive: true, force: true }); await mkdir('dist'); for (const p of PUBLIC) await cp(p, 'dist/' + p, { recursive: true });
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
  Cache-Control: public, max-age=86400
`);
console.log('dist:', (await readdir('dist')).join(' '));
