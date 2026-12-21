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

  /* ---------- формы ---------- */
  const F = {
    cover: () => make(1, () => [1262, 700, 0, 0, 1]),
    good: n => make(n, i => i ? [1400, 210, 0, 1, 2.2] : [1180, 690, 0, 0, 1]),
    loop: n => make(n, i => { const a = i / n * TAU - TAU / 4; return [1150 + 270 * Math.cos(a), 450 + 270 * Math.sin(a), 0, 0, 1]; }),
    zeno: n => make(n, i => [820 + (2 - 2 ** (1 - i)) / 2 * 620, 740 - i * 66, 0, i ? 1 : 0, 1]),
    metr: (n, st) => make(n, i => [metrX(METR[i].y), metrY(METR[i].v, st), 0, 0, i > 14 ? 1.5 : 1]),
    aeci: n => make(n, i => { if (i < 18) return [aeciX(AECI[i].y), aeciY(AECI[i].v), 0, 0, 1]; const y = 2026.86 + (i - 17) / 14 * 2.13; return [aeciX(y), aeciY(184.6 + (y - 2026.86) * 32.3), 0, 1, .62]; }),
    code: n => make(n, i => [112 + (i % 8) * 82, 112 + (i >> 3) * 82, 0, i < 58 ? 1 : 2, i < 58 ? 1 : .8]),
    agents: n => make(n, i => { const h = i < 31, k = h ? i : i - 31, r = Math.sqrt(k + .5) * 23, a = k * 2.39996; return [(h ? 250 : 860) + r * Math.cos(a), 262 + r * Math.sin(a), 0, h ? 0 : 1, 1]; }),
    speed: n => make(n, i => { const a = i < 13, b = !a && i < 30, k = a ? i : b ? i - 13 : i - 30, y = a ? 426 : b ? 566 : 706; return [92 + Math.floor(k / 4) * 25.6, y + (k % 4) * 17, 0, a || b ? 0 : 1, 1]; }),
    fuel: n => {
      const L = FUEL.map(f => Math.log(f[1])), T = L.reduce((a, b) => a + b, 0), c = []; let left = n;
      L.forEach((l, i) => { const k = i === L.length - 1 ? left : Math.round(n * l / T); c.push(k); left -= k; });
      const map = []; c.forEach((k, r) => { for (let j = 0; j < k; j++) map.push([r, j, k]); });
      return make(n, i => { const [r, j, k] = map[i], w = fuelX(FUEL[r][1]) - fuelX(1), col = Math.ceil(k / 4); return [fuelX(1) + 6 + Math.floor(j / 4) / Math.max(1, col - 1) * (w - 12), fuelY(r) - 21 + (j % 4) * 14, 0, FUEL[r][3], 1]; });
    },
    riemann: n => make(n, (i, R, u) => { const z = zeta(u * 60); return [1010 + z[0] * 122, 440 - z[1] * 122, 0, 0, .7 + u * .7]; }),
    foothills: n => {
      const ridge = (x, k) => { let h = 0; for (let o = 1; o < 6; o++) h += Math.abs(Math.sin(x * .0021 * o * 1.7 + k * 3.1 + o * o)) / o; return h; };
      return make(n, (i, R) => { const k = Math.floor(R() * 5), x = -250 + R() * 2100, up = Math.exp((x - 1540) / 190) * 330; const top = 640 + k * 34 - ridge(x, k) * (52 - k * 6) - (k < 2 ? Math.min(430, up) : 0); return [x, R() < .55 ? top : top + R() ** 1.6 * (800 - top), 0, k > 2 ? 0 : k > 0 ? 2 : 1, .7 + R() * .9]; });
    },
    sim: (n, st, sim) => {
      const P = sim.pts.filter(p => p[1] <= 325), at = x => { const j = Math.min(P.length - 1, Math.max(0, Math.round((x - P[0][0]) / .02))); return P[j][1]; };
      const x0 = P[0][0], x1 = P[P.length - 1][0], cum = [0];
      for (let j = 1; j < P.length; j++) cum.push(cum[j - 1] + Math.hypot(simX(P[j][0]) - simX(P[j - 1][0]), simY(P[j][1]) - simY(P[j - 1][1])));
      const line = n * .3;
      return make(n, (i, R) => {
        if (i < line) { const L = i / line * cum[cum.length - 1]; let a = 0, b = cum.length - 1; while (b - a > 1) { const m = (a + b) >> 1; cum[m] < L ? a = m : b = m; } const f = (L - cum[a]) / ((cum[b] - cum[a]) || 1); return [simX(P[a][0] + (P[b][0] - P[a][0]) * f), simY(P[a][1] + (P[b][1] - P[a][1]) * f), 0, 1, 1.9]; }
        const x = x0 + (x1 - x0) * Math.sqrt(R()), v = at(x); return [simX(x), simY(180 + (v - 180) * R()), 0, 0, .8];
      });
    },
    squeeze: n => make(n, i => { const d = i, y = Math.floor(d / 365.25), k = d - Math.floor(y * 365.25), col = Math.floor(k / 27), row = k % 27; const q = .86, W = 1450 * (1 - q) / (1 - q ** 22.43), x0 = 76 + W * (1 - q ** y) / (1 - q), w = W * q ** y; return [x0 + col / 14 * w * .9, 470 + row * 12.2, 0, y > 18 ? 1 : 0, y > 18 ? .9 : 1]; }),
    horn: n => make(n, (i, R) => { const u = Math.pow(R(), .62), a = R() * TAU, r = 5 + 185 * Math.pow(u, 5) + gauss(R) * (1 + 8 * u * u); return [LOGX(1) + u * 1390, 592 + r * Math.cos(a), r * Math.sin(a), u > .955 ? 1 : 0, .7 + R() * .7]; }),
    cube: n => make(n, i => [1130 + ((i & 31) - 15.5) * 15.5, 440 + ((i >> 5 & 31) - 15.5) * 15.5, ((i >> 10) - 15.5) * 15.5, ((i * 2654435761 >>> 0) % 29) ? 0 : 1, ((i * 2654435761 >>> 0) % 29) ? 1 : 2]),
    days: (n, st) => [
      () => make(n, (i, R, u) => { const t = u * TAU, r = 215 + 82 * Math.cos(3 * t), b = R() * TAU, w = 30 * Math.sqrt(R()); return [1160 + r * Math.cos(2 * t) + w * Math.cos(b), 440 + r * Math.sin(2 * t) + w * Math.sin(b), 110 * Math.sin(3 * t) + gauss(R) * 14, R() < .12 ? 1 : 0, .7 + R() * .7]; }),
      () => { const s = .0235, g = (x, y, z) => Math.sin(x * s) * Math.cos(y * s) + Math.sin(y * s) * Math.cos(z * s) + Math.sin(z * s) * Math.cos(x * s); return make(n, (i, R) => { let x, y, z, k = 0; do { x = (R() - .5) * 600; y = (R() - .5) * 600; z = (R() - .5) * 600; k++; } while (k < 400 && (x * x + y * y + z * z > 90000 || Math.abs(g(x, y, z)) > .06)); return [1160 + x, 440 + y, z, g(x + 9, y, z) > 0 ? 0 : 1, .8 + R() * .5]; }); },
      () => make(n, (i, R) => { const y = (R() - .5) * 860, a = y * .0135, rung = R() < .3; const j = 9 * gauss(R); if (rung) { const q = Math.round(y / 26) * 26, b = q * .0135, w = (R() * 2 - 1) * 150; return [1160 + w * Math.cos(b), 440 + q + gauss(R) * 2.5, w * Math.sin(b), w > 0 ? 1 : 0, 1]; } const s = R() < .5 ? 0 : Math.PI; return [1160 + 155 * Math.cos(a + s) + j, 440 + y + gauss(R) * 7, 155 * Math.sin(a + s) + gauss(R) * 9, s ? 0 : 1, .8 + R() * .7]; }),
      () => make(n, (i, R) => { if (i < n * .14) { const z = R() * 2 - 1, a = R() * TAU, q = Math.sqrt(1 - z * z); return [1160 + 74 * q * Math.cos(a), 440 + 74 * z, 74 * q * Math.sin(a), 1, 1.2]; } const k = Math.floor(R() * 9), a = R() * TAU, r = 150 + k * 21 + gauss(R) * 3, i1 = k * .72, x = r * Math.cos(a), z = r * Math.sin(a); return [1160 + x, 440 + z * Math.sin(i1), z * Math.cos(i1), 0, .7 + R() * .6]; })
    ][st](),
    eclipse: n => { const near = (a, c, w) => { const d = Math.atan2(Math.sin(a - c), Math.cos(a - c)) / w; return Math.exp(-d * d); }; const red = Math.round(n * .05); return make(n, (i, R) => { const isR = i < red, a = (isR ? R() * .05 : .05 + R() * .95) * TAU - .62, st = .45 + .9 * Math.pow(Math.abs(Math.sin(a * 3.5 + 1) * Math.cos(a * 1.5)), 1.6) + .25 * Math.sin(a * 23); let r = 252 - Math.log(R() + 1e-6) * 70 * Math.max(.25, st) * (.42 + .9 * Math.abs(Math.sin(a))) * (1 - .82 * near(a, -2.82, .5)) * (1 - .8 * near(a, .36, .42)) * (1 - .6 * near(a, 2.2, .45)); { const x = 800 + r * Math.cos(a), y = 450 + r * Math.sin(a); if ((x < 440 && (y < 440 || y > 840)) || (x > 1165 && y > 500) || (x < 630 && y > 850)) r = 252 + R() * R() * 90; } return [800 + r * Math.cos(a), 450 + r * Math.sin(a), 0, isR ? 1 : 0, .7 + R() * .6]; }); },
    brake: n => { const top = x => x < 600 ? 822 : 800 - 240 * Math.pow(Math.min(1, (x - 600) / 900), .55) - 22 * Math.sin(x * .02); return make(n, (i, R) => { if (i < n * .05) return [600 + R() * 9, 500 + R() * 510, 0, 1, 1]; const x = R() < .12 ? -250 + R() * 850 : 612 + R() * 1240, t = top(x); return [x, t + (1010 - t) * R(), 0, R() < .1 ? 2 : 0, .6 + R() * .8]; }); },
    fork: n => make(n, (i, R) => { const x = -250 + R() * 2100, b = i & 1 ? 1 : -1, d = Math.max(0, x - 640), m = 560 * (1 - Math.exp(-d / 900)) * .62, w = 26 + d * (b > 0 ? .045 : .05), g = gauss(R); return [x, 458 + b * m * .58 + g * w * .55 + (b > 0 ? Math.sin(d * .03 + g * 4) * d * .018 : Math.sin(d * .008) * 10), g * 40, d < 1 ? 2 : b > 0 ? 0 : 1, .7 + R() * .6]; }),
    end: n => {
      const c = document.createElement('canvas'); c.width = 1600; c.height = 640; const x = c.getContext('2d', { willReadFrequently: true });
      x.textAlign = 'center'; x.textBaseline = 'alphabetic'; x.fillStyle = '#000';
      const line = (s, y, w, h) => { x.save(); x.font = "1000 ultra-expanded 300px 'Roboto Flex'"; const m = x.measureText(s); x.translate(800, y); x.scale(w / m.width, h / (m.actualBoundingBoxAscent || 214)); x.fillText(s, 0, 0); x.restore(); };
      line('ДОБРОЕ', 284, 1380, 204); line('УТРО', 586, 1380, 204);
      const D = x.getImageData(0, 0, 1600, 640).data, on = [];
      for (let i = 0; i < 1600 * 640; i++) if (D[i * 4 + 3] > 128) on.push(i);
      if (!on.length) on.push(800 + 1600 * 300);
      return make(n, (i, R) => {
        if (R() < .2) { const a = R() * TAU, r = 330 + (-Math.log(R() + 1e-6)) * 330 * (.55 + .45 * Math.pow(Math.abs(Math.sin(a * 12)), 6)); const y = 340 + r * Math.sin(a); return [800 + r * 1.35 * Math.cos(a), R() < Math.min(.85, (y - 430) / 260) ? 340 - r * Math.sin(a) : y, 0, 1, .8]; }
        const k = on[R() * on.length | 0]; return [k % 1600 + R(), (k / 1600 | 0) + R(), 0, 0, 1];
      });
    }
  };

  /* ---------- небо и чернила: от ночи к утру ---------- */
  const N = '#FFF1D8', D = '#1B0B2E';
  const T = {
    cover: { bg: '#0B0D2A', halo: '#2B2F86', disc: '#2B2F86', ink: N, sun: [1262, 700, 0, 74], dot: '#FFE3B0', acc: '#FFC46B', size: 54, play: 1 },
    good: { bg: '#10123C', halo: '#333A9C', disc: '#333A9C', ink: N, sun: [1400, 210, 0, 82], dot: '#8FA0FF', acc: '#FFD08A', size: 44, drift: 5, play: 1 },
    loop: { bg: '#181650', halo: '#4238A6', disc: '#4238A6', ink: N, sun: [1150, 450, 0, 90], dot: '#FFD08A', acc: '#FFD08A', size: 44, piv: [1150, 450, 0], spin: [0, 0, 1.1] },
    zeno: { bg: '#2A1A66', halo: '#6238B2', disc: '#6238B2', ink: N, sun: [1440, 1010, 60, 96], dot: '#FFF1D8', acc: '#FFC978', size: 30 },
    metr: { bg: '#43186B', halo: '#7E3099', disc: '#94389F', ink: N, sun: [1530, 1010, 110, 100], dot: '#FFD27A', acc: '#FFD27A', size: 21 },
    aeci: { bg: '#641A6C', halo: '#9A2F83', disc: '#B4408A', ink: N, sun: [1500, 1030, 150, 104], dot: '#FFD98A', acc: '#FFB3C4', size: 18 },
    code: { bg: '#8A1C62', halo: '#A92E68', disc: '#C24470', ink: N, sun: [400, 1010, 190, 110], dot: N, acc: '#FFD35C', dim: '#5A0E45', size: 56 },
    agents: { bg: '#AE2250', halo: '#C43A50', disc: '#D95452', ink: N, sun: [1560, 1060, 250, 112], dot: N, acc: '#FFD35C', size: 34 },
    speed: { bg: '#C42C3C', halo: '#CE4238', disc: '#DB5A3A', ink: '#FFFAEE', sun: [860, 1120, 330, 116], dot: '#FFFAEE', acc: '#FFE07A', size: 14 },
    fuel: { bg: '#F0642F', halo: '#FF9440', disc: '#FFA94C', ink: D, sun: [1500, 980, 260, 120], dot: D, acc: '#FFF6D6', size: 10 },
    riemann: { bg: '#FF8424', halo: '#FFB347', disc: '#FFC65C', ink: D, sun: [1010, 440, 122, 122], dot: '#3A0B3C', acc: '#FFF6D6', size: 6.4 },
    foothills: { bg: '#FFA52B', halo: '#FFD061', disc: '#FFE48E', ink: D, sun: [1330, 520, 120, 126], dot: '#4A0E3A', acc: '#E8562A', dim: '#A5243F', size: 6.5, drift: .8, play: 1 },
    sim: { bg: '#FFBF3A', halo: '#FFD873', disc: '#FFE79C', ink: D, sun: [1420, 210, 90, 130], dot: '#C2410F', acc: '#5B0F4A', size: 3.4 },
    squeeze: { bg: '#FFD24F', halo: '#FFE58F', disc: '#FFEFB4', ink: D, sun: [1530, 650, 120, 134], dot: '#6B1548', acc: '#D8322A', size: 6.6 },
    horn: { bg: '#FFE07A', halo: '#FFEFB4', disc: '#FFF8DC', ink: D, sun: [1500, 592, 205, 138], dot: '#7A1B52', acc: '#E8432A', size: 2.7, piv: [800, 592, 0], spin: [.5, 0, 0] },
    cube: { bg: '#FFEAA0', halo: '#FFF6D4', disc: '#FFFBEA', ink: D, sun: [1130, 440, 330, 142], dot: '#5B1452', acc: '#F0532B', size: 3.6, piv: [1130, 440, 0], rot: [.5, .4, 0], spin: [0, .22, 0] },
    days: { bg: '#FFF0BC', halo: '#FFF9E0', disc: '#FFFDF2', ink: D, sun: [1160, 440, 340, 146], dot: '#4B1160', acc: '#E8432A', size: 2.5, alpha: .85, piv: [1160, 440, 0], rot: [.35, 0, 0], spin: [0, .4, 0], play: 1 },
    eclipse: { bg: '#0A070F', halo: '#431426', disc: '#000000', ink: '#FFF1D8', acc: '#FF3B30', sun: [800, 450, 250, 74], dot: '#FFE9C4', size: 2, alpha: .75, piv: [800, 450, 0], play: 1 },
    brake: { bg: '#CFDADD', halo: '#EDF2F1', disc: '#FBFCFA', ink: '#12222E', foot: '#F6FBFA', acc: '#C4261D', sun: [300, 740, 90, 120], dot: '#1D4C60', dim: '#2F6B80', size: 2.3, alpha: .85, rot: [0, 0, 0, 9] },
    fork: { bg: '#FFD3AE', halo: '#FFEAD6', disc: '#FFF6EC', ink: D, acc: '#D94A10', sun: [640, 458, 60, 150], dot: '#3B1658', dim: '#7A2B4A', size: 1.7, alpha: .6, drift: 2, play: 1 },
    end: { bg: '#FFF9EA', halo: '#FFE08A', disc: '#FFCB3D', ink: D, sun: [800, 340, 330, 120], dot: '#D92F1C', acc: '#F58A1F', size: 1.35, alpha: .62, drift: 1.2, play: 1 }
  };
  window.DECK = { F, T, METR, metrX, metrY, AECI, aeciX, aeciY, FUEL, fuelX, fuelY, simulate, simX, simY, LOGX, zeta };
})();
