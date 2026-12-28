// 每個環境的說法、聲音，與「天數 → 舊度」「時刻 → 光」的換算
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
/* 場景清單：新增場景時在這裡加一筆，並放好 assets/<id>_*.webp 和 js/envs.js 的地形。
   store：這個場景的收納空間，圖檔同樣放 assets/<id>_*；沒做就省略，球會直接堆在場景裡。
   lock：還沒解鎖時顯示的條件文字，條件本身由後端 worker/src/unlock.js 判斷。沒有 lock 就是一開始就開放。unit：進度的單位，「還差 3 天」
   成就玻璃珠 assets/medal/<id>.webp（_off 是還沒達成）用 tools/medals/medals.py 做，解鎖卡片的球 assets/ball/<id>.webp 用 tools/medals/ball.py */
export const ENVS = [
  { id: 'forest', name: '樹林', store: { id: 'hollow', name: '神木樹洞' }, kind: 1, stages: ['蒙上水氣', '冒出青苔', '青苔覆蓋', '開出小花'], sound: { rub: [900, .7], amb: [1500, .009], file: 'assets/forest.m4a', vol: .85 } },
  { id: 'city', name: '老家', lock: '在 3 個不同的日子放進回憶', unit: '天', store: { id: 'shop', name: '柑仔店' }, kind: 0, stages: ['光澤霧了', '開始長鏽', '鏽斑蔓延', '整顆都是鏽'], sound: { rub: [2600, .8], amb: [520, .013], file: 'assets/city.m4a', vol: .8 } },
  { id: 'snow', name: '雪地', lock: '擦亮 5 顆放了 9 天以上的球', unit: '顆', store: { id: 'cabin', name: '小木屋' }, kind: 2, stages: ['起了薄霜', '結出冰花', '被冰包住', '埋進雪裡'], sound: { rub: [5200, 2.2], amb: [260, .02] } },
  { id: 'reef', name: '海邊', lock: '在 7 個不同的日子放進回憶', unit: '天', store: { id: 'grotto', name: '海蝕洞' }, kind: 3, stages: ['沾上鹽霧', '結出鹽霜', '裹上鹽和沙', '黏滿小貝殼'], sound: { rub: [3400, 1.1], amb: [420, .012], file: 'assets/reef.m4a', vol: .8 } },
  { id: 'dune', name: '沙漠', lock: '擦亮 12 顆放了 9 天以上的球', unit: '顆', store: { id: 'alcove', name: '岩洞石室' }, kind: 4, stages: ['蒙上沙塵', '積了薄沙', '沙紋蔓延', '埋進沙裡'], sound: { rub: [3000, .6], amb: [240, .014], file: 'assets/dune.m4a', vol: .75 } },
  { id: 'alp', name: '草原', lock: '在 15 個不同的日子放進回憶', unit: '天', store: { id: 'glass', name: '玻璃溫室' }, kind: 5, stages: ['沾上露水', '冒出嫩芽', '藤蔓爬滿', '開滿小花'], sound: { rub: [1100, .7], amb: [900, .010], file: 'assets/alp.m4a', vol: .8 } }];
export const isOpen = (id, opened = []) => { const e = ENVS.find(x => x.id === id); return !!e && (!e.lock || opened.includes(id)); };
export const envId = id => id === 'window' ? 'city' : ENVS.some(e => e.id === id) ? id : 'forest'; // window：舊版的「老窗邊」
export const envOf = id => ENVS.find(e => e.id === envId(id));
export const POLISH = 9; // 放了幾天以上，擦亮才算進解鎖（後端 worker/src/unlock.js 的 OLD，要一起改）
export const FULL = 30; // 幾天後完全變舊
export const ageCurve = d => clamp(d / FULL) ** .6; // 外觀：前幾天變化看得比較明顯
const L = [[0, [.12, .16, .28], [.20, .26, .44]], [5, [.12, .16, .28], [.22, .28, .46]], [6.3, [1, .58, .42], [.58, .54, .62]], [8, [1, .88, .76], [.92, .92, .96]], [11, [1.06, 1.03, 1], [1.04, 1.04, 1.04]], [15, [1.06, .98, .9], [1, .98, .96]], [17.4, [1.12, .66, .4], [.76, .68, .68]], [18.6, [.5, .28, .24], [.42, .40, .52]], [19.6, [.12, .16, .28], [.23, .28, .46]], [24, [.12, .16, .28], [.20, .26, .44]]];
export function lightAt(h) { let i = 0; while (i < L.length - 2 && h >= L[i + 1][0]) i++; const [a, b] = [L[i], L[i + 1]], t = clamp((h - a[0]) / (b[0] - a[0])), m = (x, y) => x.map((v, k) => v + (y[k] - v) * t), f = 1 - .85 * Math.max(0, 1 - Math.min(Math.abs(h - 19.2), Math.abs(h - 5.4)) / .45), s = m(a[1], b[1]).map(v => v * f), A = m(a[2], b[2]); return { h, s, a: A, p: A.map((v, k) => v * .6 + s[k] * .4) }; }
