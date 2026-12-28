// 碰撞聲：每種地面由幾層疊起來，要改哪個場景就改那一行。新增場景時照場景的 id 加一行
// 倉庫和單顆用同一種聲音（場景的 id）；hollow、shop、cabin、grotto、alcove、glass 是倉庫專用的版本，目前沒用到，先留著
//   body [頻率, 長度, 大小] 重量感　　　　　　　　tap  [中心頻率, 長度, 大小, 起音] 撞擊的那一下、沙和草的摩擦
//   bits [幾粒, 散開幾秒, 最低頻, 最高頻, 大小, 每粒長度] 碎屑：落葉、雪粒、貝殼　　ring [[頻率, 長度, 大小]…] 木頭、鐵、玻璃的餘音　　echo [幾秒, 大小] 洞裡的回音
export const HITS = {
  forest: { body: [82, .15, 1], tap: [[420, .07, .5]], bits: [22, .26, 1800, 5200, .34, .010] }, // 泥土和落葉
  city: { body: [150, .07, .9], tap: [[2300, .012, .8], [700, .04, .5]], ring: [[412, .10, .22], [1130, .16, .10], [1870, .12, .06]] }, // 紅磚地和鏽鐵
  snow: { body: [64, .13, .8], tap: [[520, .11, .9]], bits: [40, .20, 900, 2600, .30, .007] }, // 悶悶的，壓緊的雪
  reef: { body: [70, .11, .9], tap: [[760, .09, .7], [2100, .30, .10, .06]], bits: [9, .24, 2800, 5600, .26, .022] }, // 濕沙和小貝殼
  dune: { body: [60, .10, .8], tap: [[620, .07, .5], [3300, .42, .20, .03]] }, // 乾沙往下滑
  alp: { body: [78, .14, 1], tap: [[360, .06, .5], [2700, .20, .16, .025]], bits: [7, .16, 2200, 4200, .12, .012] }, // 草皮
  hollow: { body: [92, .17, 1], ring: [[188, .15, .5], [296, .10, .28]], bits: [12, .24, 1600, 4200, .20, .010], echo: [.045, .22] }, // 樹洞
  shop: { body: [165, .06, .8], tap: [[2700, .010, .9]], ring: [[620, .06, .22], [2480, .34, .07], [3710, .26, .05]] }, // 磨石子地，玻璃罐跟著響
  cabin: { body: [112, .09, .8], tap: [[1100, .014, .6]], ring: [[182, .16, .7], [337, .11, .45], [571, .07, .28], [842, .05, .16]] }, // 木地板
  grotto: { body: [104, .09, .8], tap: [[900, .03, .6]], ring: [[930, .10, .10], [1410, .16, .07]], echo: [.115, .42] }, // 濕石頭，有回音
  alcove: { body: [128, .07, .9], tap: [[1500, .02, .8]], bits: [10, .22, 1800, 3600, .12, .012], echo: [.07, .28] }, // 石室
  glass: { body: [140, .06, .8], tap: [[1700, .014, .6]], ring: [[740, .10, .20], [1960, .50, .10], [3130, .42, .08], [4720, .30, .04]] }, // 陶磚，玻璃跟著響
  room: { body: [150, .07, .9], tap: [[2300, .010, .7]], ring: [[540, .06, .2]], echo: [.03, .15] }, gray: { body: [120, .08, .9], tap: [[1500, .015, .7]], echo: [.06, .3] },
  ball: { body: [240, .04, .5], tap: [[2600, .006, .6]], ring: [[1320, .16, .45], [2190, .13, .28], [3480, .09, .16]] }, // 我的最愛和寄放的空間裡，球碰球
  plate: { body: [210, .05, .5], tap: [[3000, .006, .7]], ring: [[1240, .30, .40], [2010, .26, .28], [3390, .18, .18], [5120, .10, .08]] }, // 小鐵牌
  card: { body: [130, .03, .35], tap: [[1900, .03, .8], [4200, .05, .22, .01]] } };
// 把一種地面的各層算成一段聲音。rnd 不同，每次的碎屑就不同
export function hitWave(kind, sr, rnd = Math.random) {
  const h = HITS[kind] || HITS.room, len = sr * 1.1 | 0, o = new Float32Array(len), TAU = Math.PI * 2;
  const burst = (at, f, T, g, up = .0015, q = .9) => { // 帶通雜訊
    const w = TAU * f / sr, a = Math.sin(w) / (2 * q), c = Math.cos(w), n0 = at * sr | 0, n = Math.min(len - n0, (T * 6 + up) * sr | 0); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; const k = g * Math.sqrt(sr / 2 / f) * .8;
    for (let i = 0; i < n; i++) { const x = rnd() * 2 - 1, y = (a * (x - x2) + 2 * c * y1 - (1 - a) * y2) / (1 + a), t = i / sr; x2 = x1; x1 = x; y2 = y1; y1 = y; o[n0 + i] += y * k * Math.min(1, t / up) * Math.exp(-Math.max(0, t - up) / T); } };
  const tone = (f, T, g, drop = 0) => { let ph = 0; for (let i = 0, n = Math.min(len, T * 8 * sr | 0); i < n; i++) { const t = i / sr; ph += TAU * f * (1 + drop * Math.exp(-t / .018)) / sr; o[i] += Math.sin(ph) * g * Math.min(1, t / .0012) * Math.exp(-t / T); } };
  if (h.body) tone(h.body[0], h.body[1], h.body[2] * .55, .8); for (const [f, T, g, up] of h.tap || []) burst(0, f, T, g, up); for (const [f, T, g] of h.ring || []) tone(f * (.985 + rnd() * .03), T, g);
  if (h.bits) { const [n, spread, lo, hi, g, T] = h.bits; for (let i = 0; i < n; i++) burst(.004 + spread * rnd() ** 1.6, lo + (hi - lo) * rnd(), T * (.6 + rnd() * .8), g * (.35 + rnd() * .65), .0008, 2.2); }
  if (h.echo) { const d = h.echo[0] * sr | 0; let lp = 0; for (let i = d; i < len; i++) { lp += (o[i - d] - lp) * .35; o[i] += lp * h.echo[1]; } }
  let top = 0, sum = 0; const m = sr * .09 | 0; for (let i = 0; i < len; i++) { if (i > len - 800) o[i] *= (len - i) / 800; top = Math.max(top, Math.abs(o[i])); if (i < m) sum += o[i] * o[i]; } const k = Math.min(.95 / top, .30 / Math.sqrt(sum / m)); for (let i = 0; i < len; i++) o[i] *= k; return o; // 各場景聽起來差不多大聲
}
