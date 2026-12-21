/* Формы роя и темы кадров. Каждая форма возвращает ровно n точек. */
(function () {
  'use strict';
  const TAU = Math.PI * 2;
  function rng(seed) { return () => { seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  const make = (n, f) => { const a = new Float32Array(n * 4), R = rng(n * 7 + 1); for (let i = 0; i < n; i++) { const p = f(i, R, i / n); a[i * 4] = p[0]; a[i * 4 + 1] = p[1]; a[i * 4 + 2] = p[2] || 0; a[i * 4 + 3] = (p[3] || 0) * 10 + (p[4] || 1); } return a; };
  const gauss = R => Math.sqrt(-2 * Math.log(R() + 1e-9)) * Math.cos(TAU * R());

  /* ---------- данные ---------- */
  // METR Time Horizon 1.1, p50 в минутах; модели с is_sota, начиная с GPT-3.5
  const METR = [['GPT‑3.5', '2022-03-15', .599], ['GPT‑4', '2023-03-14', 3.987], ['GPT‑4 (11.2023)', '2023-11-06', 4.045], ['GPT‑4o', '2024-05-13', 6.991], ['Claude 3.5 Sonnet', '2024-06-20', 11.395], ['o1‑preview', '2024-09-12', 20.327], ['Claude 3.5 Sonnet (new)', '2024-10-22', 20.523], ['o1', '2024-12-05', 38.832], ['Claude 3.7 Sonnet', '2025-02-24', 60.389], ['o3', '2025-04-16', 119.733], ['GPT‑5', '2025-08-07', 203.013], ['Gemini 3 Pro', '2025-11-18', 224.326], ['Claude Opus 4.5', '2025-11-24', 292.995], ['GPT‑5.2', '2025-12-11', 352.249], ['Claude Opus 4.6', '2026-02-05', 718.807], ['Claude Mythos Preview', '2026-04-07', 1044.78]]
    .map(([name, d, v]) => ({ name, d, v, y: 1970 + Date.parse(d) / 31556952000 }));
  const metrX = y => 200 + (y - 2022) / 4.5 * 1320;
  const metrY = (v, log) => log ? 755 - (Math.log10(v) + 1) / 4.3 * 660 : 755 - v / 1100 * 660;

  // AECI, считано с рис. 1 Jones et al. (2026): 18 моделей на фронтире
  const AECI = [['Claude 3 Opus', 2024.16, 124], ['Claude 3.5 Sonnet', 2024.46, 130], ['Claude 3.5 Sonnet (new)', 2024.78, 133], ['Claude 3.7 Sonnet', 2025.14, 140.5], ['Claude Opus 4', 2025.38, 143.5], ['Claude Sonnet 4.5', 2025.73, 148], ['Claude Opus 4.5', 2025.88, 152], ['Claude Opus 4.6', 2026.06, 158], ['Mythos Preview, ранний', 2026.15, 164], ['Claude Mythos Preview', 2026.25, 168], ['Claude Mythos 5', 2026.41, 170], ['Model 2, ранняя', 2026.52, 172], ['Model 2', 2026.60, 175.5], ['Claude Opus 5.5', 2026.69, 177.5], ['Claude Mythos 5.2', 2026.73, 179.5], ['Model 4', 2026.74, 182], ['Model 6', 2026.85, 183.5], ['Model 7', 2026.86, 186]]
    .map(([name, y, v]) => ({ name, y, v }));
  const aeciX = y => 200 + (y - 2024) / 5 * 1320, aeciY = v => 755 - (v - 115) / 150 * 665;

  const FUEL = [['Цена того же качества', 50, '÷50', 1], ['Вычисления на обучение', 5, '×5', 0], ['Стоимость обучения', 3.5, '×3,5', 0], ['Мощность новых чипов', 2.5, '×2,5', 0], ['Производительность на доллар', 1.49, '×1,49', 0]];
  const fuelX = m => 560 + Math.log10(m) / Math.log10(50) * 860, fuelY = i => 318 + i * 106;

  /* ---------- дзета на критической прямой (алгоритм Борвейна) ---------- */
  const zeta = (() => {
    const N = 44, d = []; let s = 0, term = 1 / N;                  // d_k = N * sum (N+i-1)! 4^i / ((N-i)! (2i)!)
    for (let i = 0; i <= N; i++) { if (i) term *= (N + i - 1) * (N - i + 1) * 4 / ((2 * i) * (2 * i - 1)); s += term; d.push(N * s); }
    return t => {
      let re = 0, im = 0;
      for (let k = 0; k < N; k++) { const c = (k % 2 ? -1 : 1) * (d[k] - d[N]) / Math.sqrt(k + 1), a = -t * Math.log(k + 1); re += c * Math.cos(a); im += c * Math.sin(a); }
      re = -re / d[N]; im = -im / d[N];
      const a = -t * Math.LN2, r = Math.SQRT2, x = 1 - r * Math.cos(a), y = -r * Math.sin(a), q = x * x + y * y; // 1 - 2^(1-s)
      return [(re * x + im * y) / q, (im * x - re * y) / q];
    };
  })();

  /* ---------- игрушечная модель: d ln g/dt = λ·gk + (λs − β)·g ---------- */
  function simulate(s, l, b) {
    const pts = [], C = 6, gk = .9, dt = .002; let A = 186, g = 32.3 / C, t = 2026.93, hit = null, inf = null;
    while (t < 2031) {
      if (Math.round((t - 2026.93) / dt) % 10 === 0) pts.push([t, A]);
      g *= Math.exp(Math.max(-1, Math.min(1, (l * gk + (l * s - b) * g) * dt))); A += C * g * dt; t += dt;
      if (!hit && A >= 300) hit = t;
      if (A > 4000) { inf = t; pts.push([t, A]); break; }
    }
    return { pts, hit, inf, ratio: l * s / b };
  }
  const simX = y => 700 + (y - 2027) / 4 * 800, simY = v => 750 - (v - 180) / 145 * 590;

  const LOGX = sec => 110 + Math.log10(sec) / 12 * 1390;           // ось «рога»

  /* ---------- рельеф предгорий: единицы мира, море на нуле ---------- */
  const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
  const vn = (x, y) => { const a = Math.floor(x), b = Math.floor(y); let u = x - a, v = y - b; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); return (hash(a, b) * (1 - u) + hash(a + 1, b) * u) * (1 - v) + (hash(a, b + 1) * (1 - u) + hash(a + 1, b + 1) * u) * v; };
  function terrain(x, z) {
    let h = 0, a = 1, f = .055; for (let o = 0; o < 5; o++) { const r = 1 - Math.abs(vn(x * f + 40, z * f + 90) * 2 - 1); h += r * r * a; a *= .48; f *= 2.05; }
    const near = Math.min(1, Math.max(0, (-z - 20) / 26)), pk = Math.exp(-((x - 36) ** 2 / 330 + (z + 72) ** 2 / 520)), base = 2.2 + 4.2 * Math.min(1, Math.max(0, (x + 70) / 110));
    return (h * base + pk * (17 + h * 7)) * near * near * (3 - 2 * near) - 1.6;
  }
  // плотная упаковка k шаров: притяжение к центру и отталкивание
  function pack(k, r, seed) { const R = rng(seed), P = Array.from({ length: k }, () => [gauss(R) * r * 2, gauss(R) * r * 2, gauss(R) * r * 2]); for (let it = 0; it < 260; it++) { for (const p of P) for (let c = 0; c < 3; c++) p[c] *= .985; for (let i = 0; i < k; i++) for (let j = 0; j < i; j++) { const d = [0, 1, 2].map(c => P[i][c] - P[j][c]), l = Math.hypot(...d) || 1; if (l < 2 * r) for (let c = 0; c < 3; c++) { const m = d[c] / l * (2 * r - l) * .5; P[i][c] += m; P[j][c] -= m; } } } return P; }
  const PA = pack(31, 24, 5), PB = pack(97, 24, 9);

  /* ---------- формы ---------- */
  const F = {
    cover: () => make(1, () => [1262, 700, 0, 0, 1]),
    good: n => make(n, i => i ? [1400, 210, 60, 1, 2.6] : [1180, 690, 0, 0, 1]),
    loop: n => make(n, i => { const a = i / n * TAU - TAU / 4; return [1150 + 270 * Math.cos(a), 450 + 270 * Math.sin(a), 0, 0, 1]; }),
    zeno: n => make(n, i => [820 + (2 - 2 ** (1 - i)) / 2 * 620, 740 - i * 66, 0, i ? 1 : 0, 1]),
    metr: (n, st) => make(n, i => [metrX(METR[i].y), metrY(METR[i].v, st), 0, 0, i > 14 ? 1.5 : 1]),
    aeci: n => make(n, i => { if (i < 18) return [aeciX(AECI[i].y), aeciY(AECI[i].v), 0, 0, 1]; const y = 2026.86 + (i - 17) / 14 * 2.13; return [aeciX(y), aeciY(184.6 + (y - 2026.86) * 32.3), 0, 1, .62]; }),
    code: n => make(n, i => { const x = i % 8, y = i >> 3; return [112 + x * 82, 112 + y * 82, 40 * Math.sin(x * .9 + y * .6), i < 58 ? 1 : 2, i < 58 ? 1 : .86]; }),
    agents: n => make(n, i => { const h = i < 31, q = h ? PA[i] : PB[i - 31]; return [(h ? 240 : 860) + q[0], (h ? 330 : 270) + q[1], q[2], h ? 0 : 1, 1]; }),
    speed: n => make(n, i => { const a = i < 13, b = !a && i < 30, k = a ? i : b ? i - 13 : i - 30, y = a ? 438 : b ? 578 : 718; return [96 + Math.floor(k / 4) * 25.4, y + (k % 2) * 25, (k >> 1 & 1) * 25, a || b ? 0 : 1, 1]; }),
    fuel: n => {
      const L = FUEL.map(f => Math.log(f[1])), T = L.reduce((a, b) => a + b, 0), c = []; let left = n;
      L.forEach((l, i) => { const k = i === L.length - 1 ? left : Math.round(n * l / T); c.push(k); left -= k; });
      const map = []; c.forEach((k, r) => { for (let j = 0; j < k; j++) map.push([r, j, k]); });
      return make(n, i => { const [r, j, k] = map[i], w = fuelX(FUEL[r][1]) - fuelX(1), col = Math.ceil(k / 4); return [fuelX(1) + 10 + Math.floor(j / 4) / Math.max(1, col - 1) * (w - 20), fuelY(r) - 9 + (j % 2) * 18, (j >> 1 & 1) * 18, FUEL[r][3], 1]; });
    },
    riemann: n => make(n, (i, R, u) => { const z = zeta(u * 60); return [985 + z[0] * 88, 420 - z[1] * 88, 460 - u * 840, 0, .75 + u * .5]; }),
    foothills: n => make(n, (i, R) => { let x, z, h, k = 0; if (i < n * .3) { const u = (i / n) / .3, a = u * 15; x = 36 + (1 - u) * (26 * Math.cos(a) - 34 * (1 - u)); z = -72 + (1 - u) * 24 * Math.sin(a) + 14 * (1 - u); h = terrain(x, z); return [800 + x * 100, 770 - Math.max(.2, h + .35) * 100, -z * 100, 1, 1.35]; } do { x = (R() - .5) * 170; z = -26 - R() * 92; h = terrain(x, z); k++; } while (h < .4 && k < 60); return [800 + x * 100, 770 - (Math.max(0, h) + .15) * 100, -z * 100, 0, .5 + R() * .5]; }),
    sim: (n, st, sim) => {
      const P = sim.pts.filter(p => p[1] <= 325), at = x => { const j = Math.min(P.length - 1, Math.max(0, Math.round((x - P[0][0]) / .02))); return P[j][1]; };
      const x0 = P[0][0], x1 = P[P.length - 1][0], cum = [0];
      for (let j = 1; j < P.length; j++) cum.push(cum[j - 1] + Math.hypot(simX(P[j][0]) - simX(P[j - 1][0]), simY(P[j][1]) - simY(P[j - 1][1])));
      const line = n * .3;
      return make(n, (i, R) => {
        if (i < line) { const L = i / line * cum[cum.length - 1]; let a = 0, b = cum.length - 1; while (b - a > 1) { const m = (a + b) >> 1; cum[m] < L ? a = m : b = m; } const f = (L - cum[a]) / ((cum[b] - cum[a]) || 1); return [simX(P[a][0] + (P[b][0] - P[a][0]) * f), simY(P[a][1] + (P[b][1] - P[a][1]) * f), (i % 5) * 26, 1, 1.7]; }
        const x = x0 + (x1 - x0) * Math.sqrt(R()), v = at(x); return [simX(x), simY(180 + (v - 180) * R()), R() * 104, 0, .9];
      });
    },
    squeeze: n => make(n, i => { const y = Math.floor(i / 365.25), k = i - Math.floor(y * 365.25), q = .86, W = 1440 * (1 - q) / (1 - q ** 22.43), x0 = 84 + W * (1 - q ** y) / (1 - q), w = W * q ** y; return [x0 + (k % 4) / 4 * w * .8, 790 - Math.floor(k / 16) * 14, (k >> 2 & 3) * 26, y > 18 ? 1 : 0, y > 18 ? .95 : 1]; }),
    horn: n => make(n, (i, R) => { const u = Math.pow(R(), .62), a = R() * TAU, r = 5 + 185 * Math.pow(u, 5) + gauss(R) * (1 + 7 * u * u); return [LOGX(1) + u * 1390, 592 + r * Math.cos(a), r * Math.sin(a), u > .955 ? 1 : 0, .7 + R() * .7]; }),
    cube: n => make(n, i => [1130 + ((i & 31) - 15.5) * 15.5, 440 + ((i >> 5 & 31) - 15.5) * 15.5, ((i >> 10) - 15.5) * 15.5, ((i * 2654435761 >>> 0) % 29) ? 0 : 1, ((i * 2654435761 >>> 0) % 29) ? 1 : 2]),
    days: (n, st) => [
      () => make(n, (i, R, u) => { const t = u * TAU, r = 215 + 82 * Math.cos(3 * t), b = R() * TAU, w = 30 * Math.sqrt(R()); return [1160 + r * Math.cos(2 * t) + w * Math.cos(b), 440 + r * Math.sin(2 * t) + w * Math.sin(b), 110 * Math.sin(3 * t) + gauss(R) * 14, R() < .12 ? 1 : 0, .7 + R() * .7]; }),
      () => { const s = .0235, g = (x, y, z) => Math.sin(x * s) * Math.cos(y * s) + Math.sin(y * s) * Math.cos(z * s) + Math.sin(z * s) * Math.cos(x * s); return make(n, (i, R) => { let x, y, z, k = 0; do { x = (R() - .5) * 600; y = (R() - .5) * 600; z = (R() - .5) * 600; k++; } while (k < 400 && (x * x + y * y + z * z > 90000 || Math.abs(g(x, y, z)) > .06)); return [1160 + x, 440 + y, z, g(x + 9, y, z) > 0 ? 0 : 1, .8 + R() * .5]; }); },
      () => make(n, (i, R) => { const y = (R() - .5) * 860, a = y * .0135, rung = R() < .3; const j = 9 * gauss(R); if (rung) { const q = Math.round(y / 26) * 26, b = q * .0135, w = (R() * 2 - 1) * 150; return [1160 + w * Math.cos(b), 440 + q + gauss(R) * 2.5, w * Math.sin(b), w > 0 ? 1 : 0, 1]; } const s = R() < .5 ? 0 : Math.PI; return [1160 + 155 * Math.cos(a + s) + j, 440 + y + gauss(R) * 7, 155 * Math.sin(a + s) + gauss(R) * 9, s ? 0 : 1, .8 + R() * .7]; }),
      () => make(n, (i, R) => { if (i < n * .14) { const z = R() * 2 - 1, a = R() * TAU, q = Math.sqrt(1 - z * z); return [1160 + 74 * q * Math.cos(a), 440 + 74 * z, 74 * q * Math.sin(a), 1, 1.2]; } const k = Math.floor(R() * 9), a = R() * TAU, r = 150 + k * 21 + gauss(R) * 3, i1 = k * .72, x = r * Math.cos(a), z = r * Math.sin(a); return [1160 + x, 440 + z * Math.sin(i1), z * Math.cos(i1), 0, .7 + R() * .6]; })
    ][st](),
    eclipse: n => { const near = (a, c, w) => { const d = Math.atan2(Math.sin(a - c), Math.cos(a - c)) / w; return Math.exp(-d * d); }; const red = Math.round(n * .05); return make(n, (i, R) => { const isR = i < red, a = (isR ? R() * .05 : .05 + R() * .95) * TAU - .62, st = .45 + .9 * Math.pow(Math.abs(Math.sin(a * 3.5 + 1) * Math.cos(a * 1.5)), 1.6) + .25 * Math.sin(a * 23); let r = 252 - Math.log(R() + 1e-6) * 70 * Math.max(.25, st) * (.42 + .9 * Math.abs(Math.sin(a))) * (1 - .82 * near(a, -2.82, .5)) * (1 - .8 * near(a, .36, .42)) * (1 - .6 * near(a, 2.2, .45)); { const x = 800 + r * Math.cos(a), y = 450 + r * Math.sin(a); if ((x < 440 && (y < 440 || y > 840)) || (x > 1165 && y > 500) || (x < 650 && y > 825)) r = 252 + R() * R() * 90; } return [800 + r * Math.cos(a), 450 + r * Math.sin(a), gauss(R) * (6 + (r - 250) * .35), isR ? 1 : 0, .7 + R() * .6]; }); },
    brake: n => make(n, (i, R) => { const x = 622 + R() ** .8 * 1500, z = i < n * .4 ? R() * 30 : R() ** 1.5 * 1500, u = Math.min(1, (x - 622) / 900), top = 40 + 330 * u ** .6 + 26 * Math.sin(x * .013 + z * .004) + z * .06 * u, y = i < n * .4 ? 822 - top * Math.sqrt(R()) : 822 - top; return [x, y + gauss(R) * 3, z, R() < .16 - .0001 * (822 - y) ? 2 : y < 832 - top ? 1 : 0, .7 + R() * .7]; }),
    fork: n => make(n, (i, R) => { const u = R(), z = -420 + u ** 2.1 * 14000, s = i & 1 ? 1 : -1, d = Math.max(0, z - 700), g = gauss(R), w = 58 + z * .05, side = s * (d * .5 + 260 * (1 - Math.exp(-d / 700))); const chaos = s < 0 ? Math.sin(z * .004 + g * 3) * d * .07 : Math.sin(z * .0016) * d * .02; return [800 + side + g * w + chaos, 884 - Math.abs(gauss(R)) * (6 + (s < 0 ? d * .035 : d * .008)), z, d < 1 ? 2 : s > 0 ? 1 : 0, .6 + R() * .8]; }),
    end: n => {
      const c = document.createElement('canvas'); c.width = 1600; c.height = 640; const x = c.getContext('2d', { willReadFrequently: true });
      x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#000';
      const line = (s, y, w, h) => { x.save(); x.font = "1000 ultra-expanded 300px 'Roboto Flex'"; const m = x.measureText(s); x.translate(800, y); x.scale(w / m.width, h / (m.actualBoundingBoxAscent || 214)); x.fillText(s, 0, 0); x.restore(); };
      line('ДОБРОЕ', 284, 1380, 204); line('УТРО', 586, 1380, 204);
      const D = x.getImageData(0, 0, 1600, 640).data, on = [];
      for (let i = 0; i < 1600 * 640; i++) if (D[i * 4 + 3] > 128) on.push(i);
      if (!on.length) on.push(800 + 1600 * 300);
      return make(n, (i, R) => {
        if (R() < .05) { const a = R() * TAU, r = 330 + (-Math.log(R() + 1e-6)) * 330 * (.55 + .45 * Math.pow(Math.abs(Math.sin(a * 12)), 6)); const y = 340 + r * Math.sin(a); return [800 + r * 1.35 * Math.cos(a), y > 600 ? 600 - R() * 500 : y, 160 + R() * 2600, 1, 1.3]; }
        const k = on[R() * on.length | 0]; return [k % 1600 + R(), (k / 1600 | 0) + R(), R() < .55 ? -30 : -30 + R() * 90, 0, 1];
      });
    }
  };

  /* ---------- кадры: небо, горизонт, море, лодка, материалы ----------
     hor / sea — экранная высота горизонта и уровня моря в плоскости сцены, px.
     boat: [x на экране, глубина, масштаб]; m: материалы бусин по классам
     (0 жемчуг, 1 золото, 2 коралл, 3 слива, -1 — просто цвет). */
  const N = '#FFF3DE', D = '#1B0B2E';
  const T = {
    cover: { sky: 'sky_night', bg: '#0A1330', halo: '#22395F', disc: '#6C8CC4', deep: '#050B1E', ink: N, side: '#5E78B4', stars: .8, tint: .12, hor: 500, sea: 930, stand: 15, base: 538, boat: [1270, 1.5, 1.35], lamp: 1.25, pin: 1, dot: '#FFE3B0', acc: '#FFC46B', size: 15 },
    good: { sky: 'sky_night', bg: '#0C1638', halo: '#2B4274', disc: '#7C95D8', deep: '#060D26', ink: N, stars: .8, tint: .12, hor: 700, sea: 960, boat: [1180, 7, 1.15], lamp: 1, pin: 1, dot: '#FFE3B0', acc: '#FFD08A', m: [-1, 1, -1], size: 44, drift: 5 },
    loop: { sky: 'sky_violet', bg: '#181650', halo: '#5A4F96', disc: '#8F80D0', deep: '#0C0A30', ink: N, side: '#6C5CCB', stars: .6, tint: .3, hor: 690, sea: 900, boat: [765, 16, 1.2], lamp: .9, dot: '#FFD08A', acc: '#FFD08A', m: [1, 1, 1], size: 58, piv: [1150, 450, 0], spin: [0, 0, 1.1] },
    zeno: { sky: 'sky_violet', bg: '#241A66', halo: '#6B589F', disc: '#A98FE0', deep: '#120D3C', ink: N, side: '#7A62D6', stars: .4, tint: .3, hor: 640, sea: 766, boat: [640, 10, 1.1], lamp: .9, prop: 'stems', dot: '#FFF1D8', acc: '#FFC978', m: [0, 1, 0], size: 40 },
    metr: { sky: 'sky_magenta', bg: '#3A1560', halo: '#8E4A92', disc: '#E08FC0', deep: '#230C44', ink: N, side: '#A050B8', tint: .5, hor: 640, sea: 755, boat: [700, 30, 1.6], lamp: .8, prop: 'stems', dot: '#FFD27A', acc: '#FFD27A', m: [1, 1, 1], size: 28 },
    aeci: { sky: 'sky_magenta', bg: '#561A68', halo: '#A8508F', disc: '#F2A0BC', deep: '#36104A', ink: N, side: '#C0509E', tint: .42, hor: 655, sea: 762, boat: [1330, 60, 2], lamp: .7, prop: 'stems', dot: '#FFD98A', acc: '#FFB3C4', m: [1, 0, 1], size: 23 },
    code: { sky: 'sky_magenta', bg: '#7A1C62', halo: '#C0507F', disc: '#FF9FA8', deep: '#4A0F42', ink: N, side: '#E0608A', tint: .42, hor: 790, sea: 880, boat: [728, 26, 1.4], lamp: .6, dot: N, acc: '#FFD35C', dim: '#3A0B34', m: [0, 1, 3], size: 72 },
    agents: { sky: 'sky_crimson', bg: '#8E1C48', halo: '#D8604A', disc: '#FFB070', deep: '#4E0D30', ink: N, side: '#F0724A', tint: .42, hor: 800, sea: 900, boat: [1330, 30, 1.8], lamp: .6, dot: N, acc: '#FFD35C', m: [0, 1, 0], size: 49 },
    speed: { sky: 'sky_crimson', bg: '#A3263A', halo: '#E8703C', disc: '#FFC070', deep: '#5C1026', ink: '#FFFAEE', side: '#FF8A4A', tint: .42, hor: 770, sea: 800, boat: [1250, 60, 2.2], lamp: .5, dot: '#FFFAEE', acc: '#FFE07A', m: [0, 1, 0], size: 25 },
    fuel: { sky: 'sky_orange', bg: '#F07A45', halo: '#FFC078', disc: '#FFE0A0', deep: '#B8482C', ink: D, side: '#8A2A3C', tint: .15, hor: 770, sea: 840, boat: [1420, 60, 2.2], day: .6, lamp: .25, dot: '#5A1850', acc: '#FFF6D6', m: [-1, 0, -1], size: 18 },
    riemann: { sky: 'sky_orange', bg: '#F08A48', halo: '#FFC887', disc: '#FFE6B0', deep: '#B4552E', ink: D, side: '#94304A', tint: .15, hor: 745, sea: 860, boat: [830, 26, 1.5], day: .7, lamp: .2, dot: '#6A1450', acc: '#FFF6D6', m: [-1, 0, -1], size: 12, piv: [1050, 420, 20], rot: [.10, .42, 0], sway: .22 },
    foothills: { sky: 'sky_gold', bg: '#F2B25A', halo: '#FFE0A0', disc: '#FFF0C8', deep: '#A8602E', ink: D, side: '#A83A36', tint: .25, hor: 690, sea: 770, boat: [330, 9, 1.25], day: 1, lamp: 0, prop: 'hills', dot: '#FFD9A0', acc: '#FFF3C4', size: 40, min: 1.8 },
    sim: { sky: 'sky_gold', bg: '#F6BE58', halo: '#FFE6B0', disc: '#FFF3D2', deep: '#B87432', ink: D, side: '#A8443A', tint: .3, hor: 690, sea: 750, boat: [1330, 14, 1], day: 1, lamp: 0, dot: '#E8562A', acc: '#7B1F5A', acc3: '#7B1F5A', m: [-1, -1, -1], size: 6.4 },
    squeeze: { sky: 'sky_gold', bg: '#F6C868', halo: '#FFEDC0', disc: '#FFF6DC', deep: '#B9823C', ink: D, side: '#A8443A', tint: .3, hor: 690, sea: 797, boat: [420, 40, 1.6], day: 1, lamp: 0, dot: '#7B1F5A', acc: '#D8322A', m: [-1, 2, -1], size: 13, foot: '#FFF3DE' },
    horn: { sky: 'sky_pale', bg: '#F6DC9A', halo: '#FFF1CC', disc: '#FFF8E4', deep: '#B99A62', ink: D, side: '#B8503C', tint: .15, hor: 700, sea: 850, boat: [300, 26, 1.5], day: 1, lamp: 0, dot: '#8A1F5E', acc: '#E8432A', size: 6, piv: [800, 592, 0], spin: [.5, 0, 0] },
    cube: { sky: 'sky_pale', bg: '#F8E4AE', halo: '#FFF6DC', disc: '#FFFBEE', deep: '#B8A070', ink: D, side: '#B8503C', tint: .1, hor: 760, sea: 860, boat: [740, 40, 1.8], day: 1, lamp: 0, dot: '#6A1F66', acc: '#F0532B', m: [-1, 2, -1], size: 7.6, piv: [1130, 420, 0], rot: [.5, .4, 0], spin: [0, .22, 0] },
    days: { sky: 'sky_pale', bg: '#FBEBC0', halo: '#FFF9E6', disc: '#FFFDF4', deep: '#BCA87C', ink: D, side: '#B8503C', tint: .1, hor: 770, sea: 860, boat: [760, 40, 1.8], day: 1, lamp: 0, dot: '#5B1470', acc: '#E8432A', size: 5.2, piv: [1160, 430, 0], rot: [.35, 0, 0], spin: [0, .4, 0], play: 1 },
    eclipse: { sky: 'sky_eclipse', bg: '#0A0610', halo: '#4A1626', disc: '#000000', deep: '#070309', ink: N, side: '#5A1A28', acc: '#FF4A3A', stars: .7, tint: .1, hor: 800, sea: 900, boat: [420, 9, .9], lamp: 1.3, prop: 'moon', tz: 2.9, glow: '#FF9060', dot: '#FFE4B8', size: 3.2, min: 1.1, piv: [800, 450, 0], play: 1 },
    brake: { sky: 'sky_fog', bg: '#B9C9D2', halo: '#DCE6E9', disc: '#F6FAFA', deep: '#4F7484', ink: '#12222E', side: '#3F6A7E', foot: '#F6FBFA', acc: '#C4261D', acc3: '#E4F1F3', tint: .15, hor: 700, sea: 822, boat: [548, 13, 1.05], day: .3, lamp: 1, prop: 'wall', dot: '#2A657D', dim: '#8FC0CC', size: 5, rot: [0, 0, 0, 8] },
    fork: { sky: 'sky_violet', bg: '#4A3A78', halo: '#C89AA8', disc: '#FFD9B0', deep: '#221646', ink: '#FFF3DE', side: '#C06A80', acc: '#FFB648', tint: .35, hor: 560, sea: 890, boat: [800, 2.5, 1.15], lamp: 1.2, dot: '#7A5CFF', dim: '#FFE3B0', size: 6, drift: 2, calm: .9 },
    end: { sky: 'sky_morning', bg: '#8FB4D2', halo: '#FFE9BC', disc: '#FFF6DC', deep: '#4E7288', ink: D, acc: '#FFC34A', side: '#E8562A', tint: 0, hor: 640, sea: 700, boat: [800, 2, .55], day: 1, lamp: 0, glint: .6, dot: '#E23A22', size: 3.9, min: 1.05, play: 1, refl: .02 }
  };
  window.DECK = { F, T, terrain, METR, metrX, metrY, AECI, aeciX, aeciY, FUEL, fuelX, fuelY, simulate, simX, simY, LOGX, zeta };
})();
