(function () {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], N = HALLS.length, root = document.documentElement, body = document.body, TAU = Math.PI * 2;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, sst = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); }, out3 = x => 1 - (1 - clamp(x)) ** 3;
  const h1 = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); }, wob = (t, s) => { const i = Math.floor(t), f = t - i, u = f * f * (3 - 2 * f); return mix(h1(i + s * 57), h1(i + 1 + s * 57), u); };
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, secs = HALLS.map(h => $('#' + h.id)), step = HALLS.map(() => 0), sa = HALLS.map(() => 0), found = new Set(), snd = new Sound();
  const num = n => Math.round(n).toLocaleString('ru-RU').replace(/\s/g, '\u202f'), lux = v => (v < 1 ? v.toFixed(2) : v < 10 ? v.toFixed(1) : num(v)).replace('.', ',');
  const nb = s => s.replace(/(\d) (?=\d{3}(?!\d))/g, '$1\u202f').replace(/(\d) (?=[а-яё])/gi, '$1\u00a0').replace(/ (?=[—–] )/g, '\u00a0').replace(/(^|[\s(«„])([а-яё]{1,2}) /gi, '$1$2\u00a0').replace(/(\s|\u00a0)([а-яё]{1,2}) /gi, '$1$2\u00a0');
  { const w = document.createTreeWalker(body, NodeFilter.SHOW_TEXT, n => /^(SCRIPT|STYLE)$/.test(n.parentNode.nodeName) ? 2 : 1); let n; while ((n = w.nextNode())) if (n.data.trim()) n.data = nb(n.data); }
  let st = null, cur = -1, fly = null, wait = null, want = null, tone = null, tl = 0, T = 0, mx = 0, my = 0, tx = 0, ty = 0, seen = 0, mouse = [800, 450, 0], adapt = 1, lastMove = -9;

  const key = (i, s = step[i]) => { const h = HALLS[i]; return h.variants ? `${h.id}-${h.variants[s]}` : h.id === 'h05' && s ? 'h05-log' : h.id; }, dir = k => `assets/${k}/`;
  const plate = (i, s) => st && st.get(key(i, s)), need = (i, s) => !st ? Promise.resolve() : i === N - 1 ? Promise.all(['h21', 'h21-z1', 'h21-z2'].map(k => st.load(k, dir(k)))) : st.load(key(i, s), dir(key(i, s)));
  function preload(i) { if (!st) return; const K = [key(i)], h = HALLS[i], q = []; if (h.id === 'h05') K.push('h05', 'h05-log'); if (h.variants) h.variants.forEach((v, s) => { if (Math.abs(s - step[i]) < 2) K.push(key(i, s)); }); if (i + 1 < N) { K.push(key(i + 1, 0)); q.push([i + 1, 0]); } if (i >= N - 2) K.push('h21-z1', 'h21-z2'); if (i) { const s = (HALLS[i - 1].steps || 1) - 1; K.push(key(i - 1, HALLS[i - 1].variants || i - 1 === 4 ? s : 0)); q.push([i - 1, s]); } const my_ = want = {}; st.keep(fly ? [...K, fly.a.key, fly.b.key] : K); (async () => {
    if (st.get(key(i))) while (fly && want === my_) await new Promise(r => setTimeout(r, 50));
    for (const k of [key(i), ...q.map(a => key(...a)), ...K]) { if (want !== my_ || !st) return; if (st.get(k)) continue; await st.load(k, dir(k)).catch(() => {}); if (want === my_ && st && k === key(cur) && st.get(k)) { body.classList.remove('nogl'); if (!fly) bind(cur); } }
    if (want === my_ && st && !fly) st.keep(K); })(); }

  /* ================= свет каждого зала ================= */
  const EM = { th: 0, v: .11, hold: 0, dim: 1, sp: [] };
  function weights(i, p, dt) {
    const h = HALLS[i], g = p.m.groups, w = g.map(() => 1), at = n => g.indexOf(n), set = (n, v) => { const k = at(n); if (k >= 0) w[k] = v; }, rise = .3 + .7 * out3(tl / 2.2); 
    g.forEach((n, k) => { if (k && n !== 'door') w[k] = rise * (1 + .05 * (wob(T * .22, k) - .5)); }); set('door', .85 + .15 * Math.sin(T * 1.1));
    if (h.id === 'h01') set('glow', .8 + .3 * wob(T * 1.3, 3));
    if (h.id === 'h02') { set('moon', rise * (1 - .3 * sa[i])); set('second', sa[i] * 1.15); }
    if (h.fire) { const f = s => .86 + .2 * wob(T * 6, s) + .12 * wob(T * 13, s + 5); set('fireL', rise * f(1)); set('fireR', rise * f(2)); }
    if (h.lamps) ['r', 'g', 'b'].forEach((n, k) => { const q = tl - .25 - k * .5; set(n, calm ? 1 : q < 0 ? .0 : q < .35 ? (h1(Math.floor(q * 24) + k) > .45 ? .9 : .15) : 1); });
    if (h.pulse) set(h.pulse, rise * (1 + .16 * Math.sin(T * .9)));
    if (h.id === 'h20') set('glare', rise * (calm ? 1 : .96 + .36 * Math.sin(T * .55)));
    if (h.windows) { const q = winState(tl); set('win', .15 + .85 * q); }
    if (h.sim) { set('boom', boom.w); }
    if (h.ember) ember(w, g, dt);
    return h.gain ? w.map(v => v * h.gain) : w;
  }
  function settled(i, p) { const t = tl; tl = 9; const w = weights(i, p, 0); tl = t; return w; }
  function ember(w, g, dt) {
    const E = EM; if (!E.hold) { E.th += E.v * dt; if (Math.floor(E.th) > (E.lap || 0)) { E.lap = Math.floor(E.th); E.v *= 1.42; if (E.v > 2.4) E.hold = 6; } } else { E.th += E.v * dt; E.hold -= dt; if (E.hold < 1.2) E.dim = clamp(E.hold / 1.2); if (E.hold <= 0) Object.assign(E, { hold: 0, th: 0, lap: 0, v: .11, dim: 0 }); }
    if (!E.hold && E.dim < 1) E.dim = Math.min(1, E.dim + dt);
    const W = new Array(12).fill(0); let s = 0; for (let j = 0; j < 40; j++) { const a = Math.exp(-j / 13), x = ((E.th - E.v * j * .012) * 12 % 12 + 12) % 12, k = Math.floor(x), f = x - k; W[k] += a * (1 - f); W[(k + 1) % 12] += a * f; s += a; }
    const P = E.dim * (1 + .7 * clamp(E.v / 2.4)) * (.92 + .16 * wob(T * 9, 4)); for (let k = 0; k < 12; k++) { const j = g.indexOf('e' + k); if (j >= 0) w[j] = W[k] / s * P * 6.5; }
  }
  /* волна света при входе: from -> to за dur секунд с постоянной скоростью; radial — от края к центру */
  function sweep(i, p, S) {
    const w = HALLS[i].sweep; if (!w || calm) return; const g = p.m.groups.indexOf(w.g), k = clamp((tl - (w.t0 || .4)) / w.dur); if (g < 0 || k >= 1) return; const r = !!w.c, x = mix(w.from, w.to, k); S.sweep = [r ? -x : x, w.soft || 60, g, w.min == null ? .05 : w.min]; S.sweepD = r ? [...w.c, 1] : [...(w.dir || [1, 0]), 0]; S.front = x;
  }
  const WO = [...Array(64).keys()].sort((a, b) => h1(a + 3) - h1(b + 3)); let winA = new Uint8Array(64);
  function winState(t) { // начало 2025: два окна; май 2026: больше 80%; сентябрь 2026: больше 90%
    const p = plate(6); if (!p || !p.m.windows) return 1; const D = new Set(p.m.windows.dark.map(([r, c]) => r * 8 + c)), L = WO.filter(k => !D.has(k)); const n = calm ? 58 : t < 1.6 ? 2 : t < 4.6 ? Math.round(mix(2, 52, sst(1.6, 4.4, t))) : t < 5.6 ? 52 : Math.min(58, 52 + Math.floor((t - 5.6) * 5)); let ch = false;
    for (let k = 0; k < 64; k++) { const on = D.has(k) || L.indexOf(k) < n, v = on ? 255 : 0; if (winA[k] !== v) { winA[k] = v; ch = true; } } if (ch) st.setWindows(winA); const s = n <= 2 ? 'начало 2025' : n < 52 ? '2025–2026' : n < 53 ? 'май 2026' : 'сентябрь 2026', e = $('#winWhen'); if (e.textContent !== s) e.textContent = s; return n / 58;
  }

  /* ================= частицы: пыль, искра, огоньки ================= */
  const dust = {};
  function points(i, p) {
    const h = HALLS[i], o = [], m = p.m, put = (x, y, z, s, c, a) => { if (a > .003) o.push(x, y, z, s, c[0], c[1], c[2], a); }, at = q => [(q.x - m.vp[0]) * q.z / m.f, (q.y - m.vp[1]) * q.z / m.f, q.z];
    if (h.dust) { const d = h.dust, b = d.box, D = dust[h.id] || (dust[h.id] = Array.from({ length: d.n }, (_, k) => [h1(k), h1(k + 500), h1(k + 900), h1(k + 1300)])); const B = d.beam, dl = B && Math.hypot(...B[1]); D.forEach((q, k) => { const x = mix(b[0], b[1], (q[0] + .02 * Math.sin(T * .13 + k)) % 1), y = mix(b[2], b[3], (q[1] + T * .0045 * (.5 + q[3])) % 1), z = mix(b[4], b[5], (q[2] + .015 * Math.sin(T * .09 + k * 2)) % 1); let a = d.a || .8; if (B) { const v = [x - B[0][0], y - B[0][1], z - B[0][2]], u = B[1].map(c => c / dl), t = v[0] * u[0] + v[1] * u[1] + v[2] * u[2], r = Math.hypot(v[0] - u[0] * t, v[1] - u[1] * t, v[2] - u[2] * t); a *= 1 - sst(B[2] * .55, B[2] * 1.1, r); } put(x, y, z, (.006 + .012 * q[3] * q[3] + z * .0006) * (d.s || 1), d.c, a * (.25 + .75 * Math.abs(Math.sin(T * .4 * (.4 + q[3]) + k)))); }); }
    if (h.ember && m.ring) { const R = m.ring, n = R.length, P0 = u => { u = ((u % 1) + 1) % 1 * n; const a = Math.floor(u), f = u - a, A = R[a % n], B = R[(a + 1) % n]; return at({ x: mix(A[0], B[0], f), y: mix(A[1], B[1], f), z: mix(A[2], B[2], f) }); }, P = u => { const q = P0(u); q[1] += .86; return q; }, L = Math.max(.02, Math.min(.98, EM.v * .42)), e = EM.dim, H = P(EM.th);
      for (let j = 60; j >= 0; j--) { const f = j / 60, q = P(EM.th - L * f); put(...q, mix(.8, .2, f), [1, mix(.72, .32, f), mix(.36, .08, f)], e * (1 - f) ** 1.3 * .85); } put(...H, 6, [1, .5, .18], .5 * e); put(...H, 1.9, [1, .72, .36], .9 * e); put(...H, .85, [1, .97, .86], e);
      if (EM.sp.length < 90 && e > .5) for (let j = 0; j < 2; j++) { const q = P(EM.th + .004), k = Math.random; EM.sp.push([...H, (q[0] - H[0]) * EM.v * 60 + (k() - .5) * .9, -k() * 1.3, (q[2] - H[2]) * EM.v * 60 + (k() - .5) * .9, .5 + k() * .7]); } EM.sp = EM.sp.filter(s => (s[6] -= .016) > 0); EM.sp.forEach(s => { s[4] += .055; for (let c = 0; c < 3; c++) s[c] += s[c + 3] * .016; put(s[0], s[1], s[2], .09, [1, .66, .3], Math.min(1, s[6] * 1.6) * e); }); }
    if (m.flames) m.flames.forEach((f, k) => { const q = at(f), v = .8 + .35 * wob(T * 7, k); put(q[0], q[1], q[2] - .1, .95, [1, .5, .16], .16 * v); put(q[0], q[1] - .02, q[2] - .1, .3, [1, .8, .45], .22 * v); });
    if (h.pearls) for (let k = 0; k < 13; k++) { const a = m.anchors['z' + k]; if (!a) continue; const q = at(a), v = Math.exp(-(((T * .55 - k / 13) % 1 + 1) % 1) * 5); put(q[0], q[1], q[2] - .12, .22 + .3 * v, [.9, .94, 1], .25 + .6 * v); }
    if (h.id === 'h13' && boom.w > .9) { const a = m.anchors.sun; if (a) put(...at(a), 3 + 9 * clamp(boom.w / 12), [1, .82, .5], clamp((boom.w - .9) * .16)); }
    if (h.id === 'h04' && !calm && m.anchors.a1) { const k = (tl - h.sweep.t0) / h.sweep.dur; if (k > 0 && k < 1.12) { const x = Math.min(1420, mix(h.sweep.from, h.sweep.to, k)), e = 1 - sst(1, 1.12, k), q = at({ x, y: 791, z: m.anchors.a1.z }); put(q[0], q[1], q[2] - .1, 1.5, [1, .6, .28], .5 * e); put(q[0], q[1], q[2] - .1, .4, [1, .95, .8], e); } }
    if (h.id === 'h21' && fin.pts) fin.pts(put, at, m);
    return o.length ? new Float32Array(o) : null;
  }
  /* финал: вылет из первой камеры раковины по спирали через все залы, пока не откроется музей целиком */
  const fin = { t: 99, dur: 13 };
  fin.enter = () => { fin.t = calm || !st || !st.get('h21-z1') ? 99 : 0; secs[N - 1].classList.toggle('done', fin.t > fin.dur); const c = $('#catN'); if (c) c.textContent = found.size; };
  fin.view = (p, dt) => {
    fin.t += dt; const k = clamp(fin.t / fin.dur); if (k >= .93) secs[N - 1].classList.add('done'); if (k >= 1) return null;
    const m = p.m, A = m.anchors, C = Array.from({ length: N }, (_, i) => A['n' + i]), E = clamp((k - .05) / .87), u = 20 * (Math.exp(1.5 * E) - 1) / (Math.exp(1.5) - 1), i = Math.min(19, Math.floor(u)), f = u - i, cr = q => { const a = C[Math.max(0, i - 1)][q], b = C[i][q], c = C[i + 1][q], d = C[Math.min(20, i + 2)][q]; return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3); };
    const w = sst(.70, 1, k), Z = Math.exp(mix(Math.log(185 / cr('r')), 0, w)), px = mix(cr('x'), 800, w), py = mix(cr('y'), 450, w), z1 = st.get('h21-z1'), z2 = st.get('h21-z2'), deep = Z > 6.5 && z1 && z2, a = deep ? z1 : p, b = deep ? z2 : z1;
    return { a, b, mode: b ? 3 : 0, cam: [m.f * Z, 800 - (px - m.vp[0]) * Z, 450 - (py - m.vp[1]) * Z], ao: [0, 0, 0], inset: b && [b.m.vp[0], b.m.vp[1], b.m.f / a.m.f], wa: null, wb: null, na: 1, wp: 0, off: [0, 0, 0] };
  };

  /* ================= кадр ================= */
  const grain = i => i < 9 ? .045 * .72 ** i + .004 : .004;
  function shift(p, i) {
    const m = p.m, h = HALLS[i], wp = m.portal ? 1 / m.portal.z : m.wmax * .3, near = Math.max(wp * 1.5, m.wmax * .55), amp = 13 * (h.amp || 1), k = amp / (m.f * Math.max(.004, near - wp)), dx = calm ? 0 : .32 * Math.sin(T * .19), dy = calm ? 0 : .26 * Math.sin(T * .149 + 1), o = [(mx + dx) * k, (my * .6 + dy * .6) * k, 0];
    return { cam: [m.f, ...m.vp.map((v, j) => v + m.f * o[j] * wp)], wp, off: o };
  }
  function rest(i, p, dt) { const s = shift(p, i); return { a: p, ...s, ao: s.off, wa: weights(i, p, dt), mode: 0 }; }
  function doorway(S, p, i, dt) { const D = p.m.portal, b = i + 1 < N && plate(i + 1, 0); if (!b || !D) return S; const g = b.m.eye[2] - (b.m.ground || 0), z = D.z, f = S.cam[0]; p.open = window.__shot ? 1 : Math.min(1, (p.open || 0) + dt * .7); Object.assign(S, { mode: 1, b, wb: null, nb: 18, doorS: [S.cam[1] + f * (D.x - S.ao[0]) / z, S.cam[2] + f * (-(D.y + g) - S.ao[1]) / z], bo: [0, 0, -z * 5], glow: flashC(i + 1), haze: mix(1, .03 * b.m.key * 7 / flashC(i + 1)[0], p.open), boost: 1.45 }); S.glow = S.glow.map(v => v * mix(b.m.key * 9 / S.glow[0], 1, p.open)); return S; }
  const flashC = i => { const k = mix(.9, 4.5, (i / 20) ** .7), p = plate(i, 0) || plate(i), a = p && p.m.avg || [1, .85, .65], m = Math.max(...a, 1e-4); return a.map(v => k * mix(1, v / m, .3)); };
  function frame(now) {
    const dt = Math.min(.05, (now - (frame.t || now)) / 1000); frame.t = now; T += dt; tl += dt; requestAnimationFrame(frame); if (!st || cur < 0 || document.hidden) return;
    mx += (tx - mx) * Math.min(1, dt * 3.2); my += (ty - my) * Math.min(1, dt * 3.2); sa[cur] += (Math.min(1, step[cur]) - sa[cur]) * Math.min(1, dt * 1.6); adapt += (1 - adapt) * Math.min(1, dt * 1.35); if (HALLS[cur].sim) simTick(dt);
    let S, S2; const p = plate(cur), i = cur;
    if (fly && fly.kind === 'door') { const F = fly, k0 = clamp((now - F.t0) / F.dur), k = F.d > 0 ? k0 : 1 - k0, f = Stage.flight(F.a, F.b, k, HALLS[F.d > 0 ? F.from : F.to].straight), ia = F.d > 0 ? F.from : F.to, ib = F.d > 0 ? F.to : F.from; S = { ...f, a: f.phase ? F.b : F.a, b: f.phase ? null : F.b, na: 48, nb: 40, mesh: !f.phase, wa: f.phase ? F.wb : F.wa, wb: F.wb, glow: flashC(ib), haze: .03 * F.b.m.key * 7 / flashC(ib)[0], boost: 1.45, expo: f.phase ? (F.d > 0 && !F.rev ? 1 + mix(3, 6, ib / 20) * (1 - f.t) ** 3.6 : 1) : ((F.d > 0) !== !!F.rev ? 1 : mix(1, .6, clamp(k * 2))) }; const A0 = f.phase ? F.b : F.a, w = f.phase ? sst(.75, 1, k) : 1 - sst(0, .25, k); if (w > 0) { const o = shift(A0, f.phase ? ib : ia), z = !f.phase && A0.m.portal.z - S.ao[2]; S.cam = S.cam.map((v, j) => j ? v + (o.cam[j] - A0.m.vp[j - 1]) * w : v); S.ao = S.ao.map((v, j) => v + o.off[j] * w); if (!f.phase) S.doorS = S.doorS.map((v, j) => v + (o.cam[j + 1] - A0.m.vp[j]) * w - F.a.m.f * o.off[j] * w / z); }
      if (F.mid && f.phase && F.d > 0) S.wa = weights(ib, F.b, dt); if (F.mid && F.d > 0 && ib === N - 1 && fin.t < fin.dur) { const V = fin.view(F.b, dt); if (V) S = { ...S, ...V }; }
      if (!F.mid && (F.d > 0 ? k0 >= .66 : k0 > .45)) { F.mid = 1; arrive(F.to, F.s, true); if (F.d < 0) tl = 9; } if (k0 >= 1) { fly = null; adapt = 1; } }
    else if (fly && fly.kind === 'blink') { const F = fly, k = clamp((now - F.t0) / F.dur), b = k > .5; if (b && !F.mid) { F.mid = 1; arrive(F.to, F.s, true); } const q = b ? F.b : F.a, ii = b ? F.to : F.from; S = { ...(b && ii === N - 1 && fin.t < fin.dur && fin.view(q, dt) || rest(ii, q, dt)), glow: flashC(Math.max(F.to, F.from)), flash: b ? 1 - sst(.5, .95, k) : sst(0, .5, k), expo: 1 }; if (k >= 1) fly = null; }
    else if (fly && fly.kind === 'fade') { const F = fly, k = clamp((now - F.t0) / F.dur); S = doorway(rest(i, F.a, dt), F.a, i, dt); F.b.open = F.a.open; S2 = doorway(rest(i, F.b, 0), F.b, i, 0); S2.alpha = k * k * (3 - 2 * k); if (k >= 1) fly = null; }
    else if (i === N - 1 && p && fin.t < fin.dur && (S = fin.view(p, dt))) S.expo = adapt;
    else { if (!p) return; if (i === N - 1) secs[i].classList.add('done'); S = doorway(rest(i, p, dt), p, i, dt); S.expo = adapt; }
    const h = HALLS[cur], ra = fly && fly.kind === 'door' && !S.phase ? fly.d > 0 ? fly.from : fly.to : cur, hh = HALLS[ra], same = S.a === plate(ra) || !!S2; if (S.a === plate(cur) && (!fly || fly.mid)) sweep(cur, S.a, S); for (const X of S2 ? [S, S2] : [S]) Object.assign(X, { t: T, grain: grain(ra), ripple: calm ? 0 : hh.ripple || 0, stars: calm ? 0 : hh.stars || 0, starY: hh.starY || 0, windows: hh.windows, flames: X.a.m.flames, wob: calm ? null : hh.wob, torch: hh.torch && !fly ? [mouse[0], mouse[1], seen * .5 * mix(1, .5, ra / 4), 170] : null });
    if (same) S.pts = points(ra, S.a); st.draw(S); if (S2) { if ((S2.pts = points(ra, S2.a))) for (let j = 7; j < S2.pts.length; j += 8) S2.pts[j] *= S2.alpha; st.draw(S2); }
    if (S.off && (!fly || fly.kind === 'fade')) place(S, S.a); needle(dt); perf(now);
  }
  let pf = [], pfT = 0, pfA = 0, pfStop = false;
  function perf(now) { if (fly || window.__shot) { pf = []; pfT = now; return; } pf.push(now - pfT); pfT = now; if (pf.length > 50) { const a = pf.slice(5).sort((a, b) => a - b)[22]; pf = []; if (pfA && a > pfA * .9) { st.scale = Math.min(1, st.scale / .82); pfStop = true; pfA = 0; fit(); } else if (!pfStop && a > 25 && st.scale > .5) { pfA = a; st.scale = Math.max(.5, st.scale * .82); fit(); } else pfA = 0; } }

  /* подписи висят на своих предметах и ходят с ними при параллаксе */
  let tags = [];
  function place(S, p) { const m = p.m; for (const q of tags) { const d = m.f * (q.z ? S.wp - 1 / q.z : 0), x = d * S.off[0], y = d * S.off[1]; if (Math.abs(x - q.px) + Math.abs(y - q.py) > .06) { q.px = x; q.py = y; q.e.style.transform = `translate(${x.toFixed(2)}px,${y.toFixed(2)}px)`; } } }
  const metas = {}; function bind(i) { const s = secs[i], k = key(i), p = plate(i) || (metas[k] ? { m: metas[k] } : null); tags = []; if (!p) { fetch(dir(k) + 'meta.json').then(r => r.json()).then(m => { metas[k] = m; if (cur === i && key(i) === k && !fly) bind(i); }).catch(() => {}); return; } const A = p.m.anchors; $$('[data-a]', s).forEach(e => { const a = A[e.dataset.a]; if (!a) { e.hidden = true; return; } e.hidden = false; e.style.left = a.x + (+e.dataset.dx || 0) + 'px'; e.style.top = a.y + (+e.dataset.dy || 0) + 'px'; tags.push({ e, z: a.z, px: 0, py: 0 }); });
    let b = $('.catb', s); const c = A.cat; if (c) { if (!b) { b = document.createElement('button'); b.className = 'catb'; b.setAttribute('aria-label', 'Музейный кот'); b.onclick = ev => { ev.stopPropagation(); cat(i, ev); }; s.append(b); } const r = Math.max(24, c.r * 1.25); b.style.cssText = `left:${c.x}px;top:${c.y}px;width:${r * 2}px;height:${r * 2}px`; tags.push({ e: b, z: c.z, px: 0, py: 0 }); } }
  const CATS = ['Кот охраняет вход', 'Кот ждёт, когда зажгут', 'Кот следит за искрой', 'Кот занял первый год', 'Кот греется', 'Кот заметил перелом', 'Кот тоже не спит', 'У кота тоже три тени', 'Кот выше Opus 4', 'Кот любуется собой в шаре', 'Кот прицелился к проволоке', 'Кот смотрит на вершину', 'Кот лежит в центре взрыва', 'Кот вложен в третий год', 'Кот ждёт, кто слезет', 'Кот не считает фигурки', 'В вымысле и кот бумажный', 'Кот смотрит в пустоту', 'Кот ничего не трогал', 'Кот уже выбрал', 'Кот спит на солнце'];
  function cat(i, ev) { found.add(i); snd.meow(); tip(`${CATS[i]}. Найдено ${found.size} из ${N}`, ev.clientX, ev.clientY, 3200); const f = $('#catN'); if (f) f.textContent = found.size; }
  let tipT; function tip(s, x, y, ms) { const t = $('#tip'); t.textContent = s; t.style.left = clamp(x + 16, 8, innerWidth - 330) + 'px'; t.style.top = clamp(y - 56, 8, innerHeight - 70) + 'px'; t.classList.add('on'); clearTimeout(tipT); tipT = setTimeout(() => t.classList.remove('on'), ms || 1600); }

  /* ================= переходы ================= */
  function ink(i) { body.classList.toggle('d', HALLS[i].ink === 'd'); }
  function arrive(i, s, soft) {
    const old = cur; cur = i; step[i] = s; tl = 0; if (!soft) adapt = 1; if (i === 2) Object.assign(EM, { th: 0, v: .11, hold: 0, dim: 0, lap: 0, sp: [] }); if (HALLS[i].sim) simPlay(); ink(i);
    secs.forEach((e, j) => { e.classList.toggle('on', j === i); }); secs[i].dataset.s = s; let n = 0; [...secs[i].children].forEach(e => { if (!e.matches('.sr,.ov,.catb')) e.style.setProperty('--i', n++ + (HALLS[i].lamps ? 11 : 0)); }); bind(i); setStepUi(i);
    $$('#bar button').forEach((b, j) => b.classList.toggle('past', j <= i)); meter(i); history.replaceState(null, '', '#' + (i + 1)); document.title = `${secs[i].dataset.t} — Экспозиция, Claude Opus 5.6`; body.classList.toggle('nogl', !plate(i)); if (!plate(i)) $('#fb').style.backgroundImage = `url(${dir(key(i))}base.avif)`; if (fin.enter && i === N - 1) fin.enter(); preload(i); if (old >= 0) snd.hall(i);
  }
  function setStepUi(i) { $$('.tabs button', secs[i]).forEach(b => b.classList.toggle('on', +b.dataset.step === step[i])); }
  const flying = () => !!fly && fly.to != null && !fly.mid;
  function turnBack() { const F = fly, now = performance.now(); if (F.kind !== 'door') { fly = null; arrive(cur, step[cur], true); return; } const k0 = clamp((now - F.t0) / F.dur), dur = F.d > 0 ? 1500 : 2300; Object.assign(F, { d: -F.d, from: F.to, to: F.from, s: step[F.from], rev: !F.rev, dur, t0: now - (1 - k0) * dur }); }
  async function go(i, s) {
    i = clamp(i, 0, N - 1); if (i === cur && (s == null || s === step[i])) { wait = null; body.classList.remove('busy'); if (flying()) turnBack(); return; } if (s == null) s = i < cur ? (HALLS[i].steps || 1) - 1 : 0;
    if (fly) { if (!fly.mid && fly.to != null) arrive(fly.to, fly.s, true); fly = null; adapt = 1; }
    if (i === cur) return setStep(s); const my_ = wait = {}; body.classList.add('busy'); await Promise.all([need(i, s), need(cur)]).catch(() => {}); body.classList.remove('busy'); if (wait !== my_) return; 
    const a = plate(cur), b = plate(i, s), from = cur; if (!st || !a || !b || calm) { arrive(i, s); return; }
    secs[cur].classList.remove('on'); const d = i - cur, A = d > 0 ? a : b, B = d > 0 ? b : a; tags = []; snd.door(i, d > 0);
    if (Math.abs(d) === 1 && A.m.portal) fly = { kind: 'door', d, a: A, b: B, from, to: i, s, t0: performance.now(), dur: d > 0 ? 2300 : 1500, wa: d > 0 ? weights(from, A, 0) : settled(i, A), wb: weights(d > 0 ? i : from, B, 0).map((v, k) => k ? Math.max(v, .3) : v) };
    else fly = { kind: 'blink', a, b, from, to: i, s, t0: performance.now(), dur: 900 };
  }
  async function setStep(s) { const i = cur, h = HALLS[i], a = plate(i); if (flying()) return; const my_ = wait = {}; body.classList.remove('busy'); if (s === step[i]) return; const same = key(i, s) === key(i); if (!same) { await need(i, s).catch(() => {}); if (wait !== my_ || cur !== i) return; } step[i] = s; secs[i].dataset.s = s; setStepUi(i); const b = plate(i); if (!same && a && b && !calm) fly = { kind: 'fade', a, b, t0: performance.now(), dur: 1100 }; bind(i); preload(i); if (!st) $('#fb').style.backgroundImage = `url(${dir(key(i))}base.avif)`; snd.on && snd.bell(330 * 2 ** (s / 4), .05); }
  const next = () => { if (cur === N - 1 && !fly && fin.t < fin.dur) { fin.t = Math.max(fin.t, fin.dur * .8); return; }  if (flying() && fly.to < cur) return turnBack(); const i = flying() ? fly.to : cur; if (i === cur && step[i] + 1 < (HALLS[i].steps || 1)) setStep(step[i] + 1); else if (i < N - 1) go(i + 1); };
  const prev = () => { if (flying() && fly.to > cur) return turnBack(); const i = flying() ? fly.to : cur, s = i === cur ? step[i] : fly.s; if (s > 0) i === cur ? setStep(s - 1) : go(i, s - 1); else if (i) go(i - 1); };

  /* ================= экскурсия ================= */
  let tour = 0; const wait4 = () => { const s = secs[cur], v = [...s.querySelectorAll('.lead,.body,.q,.day,.fork')].filter(e => getComputedStyle(e).visibility !== 'hidden').map(e => e.textContent).join(' ').length; return clamp(4200 + v * 46, 7000, 21000) + (cur === N - 1 ? fin.dur * 1000 : 0); };
  function tourStep() { clearTimeout(tour); tour = setTimeout(() => { if (cur === N - 1) return guide(false); next(); tourStep(); }, wait4()); }
  function guide(on) { clearTimeout(tour); tour = 0; $('[data-k=tour]').setAttribute('aria-pressed', !!on); if (on) tourStep(); tip(on ? 'Экскурсия началась: показ идёт сам' : 'Экскурсия окончена', innerWidth / 2 - 160, innerHeight - 70, 2200); }

  /* ================= экспонометр ================= */
  const M = { lin: false, a: -60, v: 0, to: -60 }, evA = ev => -60 + (ev + 5) * 6, lxA = l => -60 + l / 81920 * 120;
  { let s = ''; HALLS.forEach((h, i) => { s += `<line class="tk" x1="120" y1="${i % 5 ? 12 : 6}" x2="120" y2="20" style="transform-origin:120px 118px"/>`; }); $('#meter').innerHTML = s + '<g id="mN"></g><line class="nd" x1="120" y1="58" x2="120" y2="14" style="transform-origin:120px 118px"/><text class="lx" x="120" y="86" text-anchor="middle"></text><text class="rf" x="120" y="103" text-anchor="middle"></text>'; }
  function meterScale() { $$('#meter .tk').forEach((e, i) => { e.style.transform = `rotate(${M.lin ? lxA(HALLS[i].lux) : evA(HALLS[i].ev)}deg)`; }); const P = (a, r) => [120 + r * Math.sin(a * Math.PI / 180), 118 - r * Math.cos(a * Math.PI / 180)]; $('#mN').innerHTML = (M.lin ? [0, 20000, 40000, 60000, 80000].map(v => [lxA(v), v ? v / 1000 + ' тыс.' : '0']) : [-5, 0, 5, 10, 15].map(v => [evA(v), String(v).replace('-', '−')])).map(([a, t]) => { const p = P(a, 123); return `<text x="${p[0].toFixed(1)}" y="${p[1].toFixed(1)}" text-anchor="middle">${t}</text>`; }).join(''); if (cur >= 0) meter(cur); }
  function meter(i) { const h = HALLS[i], hp = h.hud || [1322, 26]; $('#hud').style.left = hp[0] + 'px'; $('#hud').style.top = hp[1] + 'px'; M.to = M.lin ? lxA(h.lux) : evA(h.ev); $$('#meter .tk').forEach((e, j) => e.classList.toggle('on', j <= i)); if (!st) $('#meter .nd').style.transform = `rotate(${M.to}deg)`; $('#meter .lx').textContent = lux(h.lux) + ' лк'; $('#meter .rf').textContent = h.lx; $('#hud').title = `EV ${String(h.ev).replace('-', '−')} · ${h.cam}. Щелчок: ${M.lin ? 'логарифмическая' : 'линейная'} шкала`; $('#hud').setAttribute('aria-label', `Экспонометр: ${lux(h.lux)} люкс, ${h.lx}`); }
  function needle(dt) { M.v += ((M.to - M.a) * 60 - M.v * 8.5) * dt; M.a += M.v * dt; $('#meter .nd').style.transform = `rotate(${(M.a + .25 * Math.sin(T * 2.1)).toFixed(2)}deg)`; }
  $('#hud').onclick = e => { e.stopPropagation(); M.lin = !M.lin; meterScale(); tip(M.lin ? 'Линейная шкала: почти весь путь стрелка стоит на нуле' : 'Шкала глаза: каждое удвоение — один шаг', e.clientX - 200, e.clientY - 40, 3200); };

  /* ================= симулятор: d ln g/dt = λ·gκ + (λ·s − β)·g ================= */
  const boom = { w: .4, k: 0, on: false }, SX = y => 690 + (y - 2027) / 4 * 780, SY = v => 742 - (v - 180) / 120 * 492; let sim;
  function simulate(s, l, b) { const P = [], C = 6, gk = 1.61 * s + .69 * (1 - s), dt = .002; let A = 186, g = 32.3 / C, t = 2026.93, hit = null, inf = null, n = 0; while (t < 2031) { if (n++ % 10 === 0) P.push([t, A]); g *= Math.exp(clamp((l * gk + (l * s - b) * g) * dt, -1, 1)); A += C * g * dt; t += dt; if (!hit && A >= 300) hit = t; if (A > 2500) { inf = t; P.push([t, A]); break; } } return { P, hit, inf, ratio: l * s / b, up: l * gk + (l * s - b) * 32.3 / C > 0 }; }
  const MON = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'], when = y => `${MON[clamp(Math.floor(y % 1 * 12), 0, 11)]} ${Math.floor(y)}`;
  { const l = (x1, y1, x2, y2, o) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="currentColor" stroke-width="1.6" opacity="${o}"/>`; let h = ''; for (const v of [200, 250, 300]) h += l(690, SY(v), 1470, SY(v), v === 300 ? .9 : .35) + `<text x="680" y="${SY(v) + 7}" text-anchor="end">${v}</text>`; for (let y = 2027; y <= 2031; y++) h += `<text x="${SX(y)}" y="772" text-anchor="middle">${y}</text>`; $('#simSvg').innerHTML = `<g style="color:var(--ink)">${h}<text x="700" y="${SY(300) - 12}">300: не ближе, чем от GPT‑2 до нынешних моделей</text></g><path id="simP" fill="none" stroke="#fff3c9" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 0 10px #ffb347)"/><circle id="simD" r="9" fill="#fffbe9" style="filter:drop-shadow(0 0 14px #ffc861)"/>`; }
  function simText() { const v = ['#s1', '#s2', '#s3'].map(q => +$(q).value); sim = simulate(...v); v.forEach((x, k) => { $('#o' + (k + 1)).textContent = k ? x.toFixed(2).replace('.', ',') : Math.round(x * 100) + '%'; }); $('#simOut').innerHTML = (sim.ratio > 1 ? '<b>ВЗРЫВ</b>' : sim.up ? '<b>РАЗГОН</b>' : '<b>ЗАМЕДЛЕНИЕ</b>') + nb(`Сила петли ${sim.ratio.toFixed(2).replace('.', ',')}, для взрыва нужно больше\u00a01. ` + (sim.hit ? `Отметка 300: ${when(sim.hit)}. ` : 'До отметки 300 к 2031 году не дошли. ') + (sim.inf ? `Уход в бесконечность: ${when(sim.inf)}.` : '')); }
  function simPlay() { simText(); boom.k = 0; boom.on = true; boom.fired = false; }
  function simTick(dt) { const P = sim.P; if (boom.on) boom.k = Math.min(1, boom.k + dt / 4.2); const n = Math.max(2, Math.floor(boom.k * P.length)), Q = P.slice(0, n).filter(q => q[1] < 345), e = Q[Q.length - 1], v = P[Math.min(P.length - 1, n - 1)][1]; $('#simP').setAttribute('d', 'M' + Q.map(q => SX(q[0]).toFixed(1) + ' ' + SY(q[1]).toFixed(1)).join('L')); const d = $('#simD'); d.setAttribute('cx', SX(e[0])); d.setAttribute('cy', SY(e[1])); if (v > 325 && sim.inf && !boom.fired) { boom.fired = true; boom.hold = 1.1; } boom.hold = Math.max(0, (boom.hold || 0) - dt); const want = boom.hold > 0 ? 16 : boom.fired ? 2.6 : .15 + clamp((v - 186) / 114) ** 2 * 1.3; boom.w += (want - boom.w) * Math.min(1, dt * (want > boom.w ? 6 : 1.3)); }
  $$('#h13 input').forEach(e => { e.addEventListener('input', () => { simPlay(); }); e.addEventListener('pointerup', () => e.blur()); });

  /* ================= план музея: раковина наутилуса ================= */
  { const E = 500, AE = -62 * Math.PI / 180, da = 33 * Math.PI / 180, g = Math.log(3.1) / TAU, R = a => E * Math.exp(g * (a - AE)), pt = (a, r) => `${(356 + r * Math.cos(a)).toFixed(1)} ${(270 - r * Math.sin(a)).toFixed(1)}`, seq = (n, f) => Array.from({ length: n + 1 }, (_, k) => f(k / n)); let h = '';
    for (let i = -11; i < N; i++) { const a = AE - (N - i) * da, b = a + da, sep = t => seq(12, u => pt(t + .2 * Math.sin(Math.PI * u), mix(R(t - TAU), R(t), u))), P = [...seq(12, u => pt(a + da * u, R(a + da * u))), ...sep(b).reverse(), ...seq(12, u => pt(b - da * u, R(b - da * u - TAU))), ...sep(a)], q = HALLS[i]; h += q ? `<path data-i="${i}" fill="${q.c}" d="M${P.join('L')}Z"/>` : `<path fill="${i % 2 ? '#0d1426' : '#151e38'}" d="M${P.join('L')}Z"/>`; if (i > 3) { const m = (a + b) / 2 + .1, r = (R(m) + R(m - TAU)) / 2, [x, y] = pt(m, r).split(' '); h += `<text x="${x}" y="${(+y + r * .035).toFixed(1)}" font-size="${(r * .1).toFixed(1)}" fill="${q.ink === 'd' ? '#1c1620' : '#fff8ea'}">${i + 1}</text>`; } }
    $('#planSvg').innerHTML = h; $('#planList').innerHTML = HALLS.map((q, i) => `<li><button data-i="${i}"><i style="background:${q.c}"></i>${i + 1}. ${secs[i].dataset.t}</button></li>`).join(''); $('#plan').addEventListener('click', e => { const t = e.target.closest('[data-i]'); if (t) { panel(); go(+t.dataset.i, 0); } }); $('#planSvg').addEventListener('pointermove', e => { const i = e.target.dataset.i; if (i != null) tip(`Зал ${+i + 1}. ${secs[i].dataset.t}`, e.clientX, e.clientY); }); }
  { const s = new Set(); $$('.src a').forEach(a => { a.target = '_blank'; a.rel = 'noopener'; if (s.has(a.href)) return; s.add(a.href); const li = document.createElement('li'); li.append(a.cloneNode(true), ` — «${a.closest('section').dataset.t}»`); $('#srcList').append(li); }); }
  secs.forEach((s, i) => { const t = $('.tag', s); if (t && i) t.textContent = `Зал ${i + 1}. ${t.textContent}`; });
  HALLS.forEach((h, i) => { const b = document.createElement('button'); b.setAttribute('aria-label', `Зал ${i + 1}. ${secs[i].dataset.t}`); b.title = `${i + 1}. ${secs[i].dataset.t}`; b.onclick = () => go(i, 0); $('#bar').append(b); });
  let back = null; const panel = id => { let o = null; $$('.panel').forEach(p => { p.hidden = p.id !== id || !p.hidden; if (!p.hidden) o = p; }); for (const q of ['#stage', '#keys', '#bar']) $(q).inert = !!o; if (o) { back = document.activeElement; $('[data-close]', o).focus({ preventScroll: true }); } else if (back) { back.focus({ preventScroll: true }); back = null; } };

  /* ================= управление ================= */
  const full = () => document.fullscreenElement ? document.exitFullscreen() : root.requestFullscreen && root.requestFullscreen().catch(() => {}), act = { prev, next, full, tour: () => guide(!tour), plan: () => panel('plan'), sources: () => panel('sources'), sound: () => { const on = snd.toggle(cur); $('[data-k=sound]').setAttribute('aria-pressed', on); } };
  $$('#keys button').forEach(b => { b.onclick = () => { act[b.dataset.k](); b.blur(); }; });
  document.addEventListener('click', e => { const b = e.detail && e.target.closest('button'); if (b) b.blur(); }, true); document.addEventListener('click', e => { if (e.target.closest('[data-close]')) return panel(); const op = e.target.closest('[data-open]'); if (op) return panel(op.dataset.open); const s = e.target.closest('[data-step]'); if (s) { s.blur(); return setStep(s.dataset.step === 'toggle' ? 1 - step[cur] : +s.dataset.step); } if (e.target.closest('a,button,input,.panel,#hud,#keys,#bar')) return; e.clientX < innerWidth * .18 ? prev() : next(); });
  addEventListener('keydown', e => { if (e.ctrlKey || e.metaKey || e.altKey) return; const k = e.code, open = $('.panel:not([hidden])'); if (k === 'Escape') return panel(); const s = { KeyF: full, KeyA: act.tour, KeyO: act.plan, KeyS: act.sources, KeyM: act.sound }[k]; if (s) return s(); if (open || e.target.tagName === 'INPUT') return; if (e.target.tagName === 'BUTTON' && (k === 'Space' || k === 'Enter') || e.target.tagName === 'A' && k === 'Enter') return; if (k === 'KeyL') return cur === 4 ? setStep(1 - step[4]) : $('#hud').click(); const m = { ArrowRight: next, ArrowDown: next, PageDown: next, Space: e.shiftKey ? prev : next, Enter: next, ArrowLeft: prev, ArrowUp: prev, PageUp: prev, Backspace: prev, Home: () => go(0, 0), End: () => go(N - 1, 0) }[k]; if (m) { e.preventDefault(); if (tour) guide(false); if (!e.repeat) m(); } });
  let t0 = null, idle; addEventListener('touchstart', e => { t0 = e.touches.length > 1 || e.target.closest('input,.panel') ? null : e.touches[0].clientX; }, { passive: true }); addEventListener('touchend', e => { if (t0 == null) return; const d = e.changedTouches[0].clientX - t0; if (Math.abs(d) > 45) d < 0 ? next() : prev(); });
  addEventListener('pointermove', e => { body.classList.add('act'); clearTimeout(idle); idle = setTimeout(() => { body.classList.remove('act'); fadeTorch(0); }, 2600); if (e.pointerType !== 'mouse') return; tx = -(e.clientX / innerWidth * 2 - 1); ty = -(e.clientY / innerHeight * 2 - 1); const s = Math.min(innerWidth / 1600, innerHeight / 900); mouse[0] = (e.clientX - innerWidth / 2) / s + 800; mouse[1] = (e.clientY - innerHeight / 2) / s + 450; fadeTorch(1); });
  let seenTo = 0; const fadeTorch = v => { seenTo = v; }; setInterval(() => { seen += (seenTo - seen) * .12; }, 33);
  addEventListener('pointerdown', () => { body.classList.add('act'); clearTimeout(idle); idle = setTimeout(() => body.classList.remove('act'), 2600); });
  $('#hud').addEventListener('keydown', e => { if (e.code === 'Enter' || e.code === 'Space') { e.preventDefault(); e.stopPropagation(); $('#hud').click(); } });
  addEventListener('hashchange', () => { const n = parseInt(location.hash.slice(1), 10); if (n) go(n - 1, 0); });
  function fit() { root.style.setProperty('--s', Math.min(innerWidth / 1600, innerHeight / 900)); if (st) st.size(innerWidth, innerHeight, window.devicePixelRatio || 1); } addEventListener('resize', fit);
  { let s = ''; for (let k = 0; k < 9; k++) s += `<path style="--a:${k * 40}deg" d="M18 0A60 60 0 0 1 48 -30A48 48 0 0 1 48 30Z"/>`; $('#iris').innerHTML = s; }

  /* ================= старт ================= */
  (async () => {
    fit(); meterScale(); const i = clamp((parseInt(location.hash.slice(1), 10) || 1) - 1, 0, N - 1); const fonts = Promise.race([Promise.all([document.fonts.load("20px Zal", 'А1'), document.fonts.load("500 20px Ysabeau", 'Аа')]), new Promise(r => setTimeout(r, 2500))]);
    try { tone = await (await fetch('assets/tone.json')).json(); st = new Stage($('#gl'), tone); fit(); await need(i, 0).catch(() => {}); } catch (e) { console.warn('без WebGL:', e.message); st = null; body.classList.add('nogl'); }
    $('#gl').addEventListener('webglcontextlost', e => { e.preventDefault(); const F = fly; st = null; fly = null; fin.t = 99; if (cur < 0) { body.classList.add('nogl'); return; } F && F.to != null && !F.mid ? arrive(F.to, F.s, true) : arrive(cur, step[cur], true); });
    $('#gl').addEventListener('webglcontextrestored', async () => { try { winA = new Uint8Array(64); st = new Stage($('#gl'), tone); fit(); if (cur >= 0) { const i = cur; await need(i).catch(() => {}); if (cur === i) { bind(i); body.classList.toggle('nogl', !plate(i)); } preload(cur); } } catch (e) { console.warn(e); st = null; } });
    await fonts.catch(() => {}); arrive(i, 0); adapt = window.__shot ? 1 : .35; $('#load').classList.add('off'); requestAnimationFrame(frame); window.deck = { go, next, prev, setStep, get st() { return st; }, get cur() { return cur; }, get fly() { return fly; }, boom, EM, fin, HALLS, set time(v) { tl = v; } };
  })();
  window.__fin = fin;
})();
