(function () {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const { F, T, METR, metrX, metrY, AECI, aeciX, aeciY, FUEL, fuelX, fuelY, simulate, simX, simY, LOGX } = window.DECK;
  const secs = $$('main>section'), ids = secs.map(s => s.id), root = document.documentElement;
  const steps = { metr: 2, days: 4 }, step = {}, cache = new Map();
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let cur = -1, sw = null, sim = simulate(.75, .5, .3);
  const num = n => n.toLocaleString('ru-RU').replace(/\s/g, '\u202f');
  const sup = n => String(n).replace(/\d/g, d => '⁰¹²³⁴⁵⁶⁷⁸⁹'[d]);
  const MON = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь', 'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь'];
  const when = y => `${MON[Math.min(11, Math.floor(y % 1 * 12))]} ${Math.floor(y)}`;

  /* буквы по отдельности */
  $$('.k').forEach(el => {
    let i = 0; const label = el.textContent; el.dataset.lines = el.innerHTML.replace(/<br>/g, '\n').trim();
    [...el.childNodes].forEach(nd => {
      if (nd.nodeType !== 3) return;
      const f = document.createDocumentFragment();
      for (const c of nd.data) { const s = document.createElement('span'); s.className = c.trim() ? 'ch' : 'ch sp'; s.textContent = c.trim() ? c : '\u00a0'; s.style.setProperty('--i', i++); s.setAttribute('aria-hidden', 'true'); f.append(s); }
      nd.replaceWith(f);
    });
    if (/^(H\d|P|BLOCKQUOTE)$/.test(el.tagName)) { el.setAttribute('role', el.tagName[0] === 'H' ? 'heading' : 'text'); el.setAttribute('aria-label', label); }
  });

  /* ---------- оси и подписи ---------- */
  const tx = (x, y, s, a = 'start', c = '') => `<text x="${x}" y="${y}" text-anchor="${a}" class="${c}">${s}</text>`;
  const gl = (x1, y1, x2, y2, c = 'gr') => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" class="${c}"/>`;
  const dur = m => m < 1 ? `${Math.round(m * 60)} с` : m < 60 ? `${m.toFixed(m < 10 ? 1 : 0).replace('.', ',')} мин` : `${(m / 60).toFixed(1).replace('.', ',')} ч`;

  function metrAxes(log) {
    const tick = log ? [[.1, '6 с'], [1, '1 мин'], [10, '10 мин'], [60, '1 ч'], [480, '8 ч']] : [[0, '0'], [240, '4 ч'], [480, '8 ч'], [720, '12 ч'], [960, '16 ч']];
    let h = '<g>';
    for (const [v, s] of tick) { const y = metrY(v, log); h += gl((log ? v > 5 : v) ? 880 : 200, y, 1520, y) + tx(1532, y + 7, s); }
    for (let y = 2022; y <= 2026; y++) h += tx(metrX(y), 788, y, y === 2022 ? 'start' : 'middle');
    const L = METR[15]; h += tx(metrX(L.y) - 26, metrY(L.v, log) + 8, 'Claude Mythos Preview', 'end', 't2') + '</g>';
    METR.forEach(m => { h += `<circle class="hit" tabindex="-1" cx="${metrX(m.y)}" cy="${metrY(m.v, log)}" r="19" data-tip="${m.name}, ${m.d.split('-').reverse().join('.')}: ${dur(m.v)}"/>`; });
    $('#metrSvg').innerHTML = h; $('#metr').classList.toggle('log', !!log); $('#metrBtn').style.top = log ? '446px' : '600px'; $('#metrBtn').textContent = log ? 'Линейная шкала' : 'Логарифмическая шкала';
  }
  {
    let h = '<g>'; [0, 1, 2].forEach(k => { const x = 820 + k * 310; h += gl(x, 230, x, 766) + tx(x, 796, ['сегодня', 'через год', 'через два года'][k], 'middle'); });
    h += gl(1440, 190, 1440, 766, 'ac') + tx(1424, 222, '∞', 'end', 't3');
    for (let i = 0; i < 4; i++) h += tx(820 + (2 - 2 ** (1 - i)) / 2 * 620 - 26, 740 - i * 66 + 8, i + 1, 'end', 't2');
    $('#zenoSvg').innerHTML = h + '</g>';
  }
  {
    let h = '<g>'; for (const v of [150, 200, 250]) { const y = aeciY(v), x = v > 150 ? 860 : 200; h += gl(x, y, 1520, y) + tx(1532, y + 7, v); }
    for (let y = 2024; y <= 2029; y++) h += tx(aeciX(y), 788, y, y === 2024 ? 'start' : 'middle');
    h += tx(aeciX(2024.75), aeciY(123), '15,3 в год', 'start', 't3') + tx(aeciX(2026.98), aeciY(176), '32,3 в год', 'start', 't3') + '</g>';
    const k = [2025.75, 148.8]; h += `<path class="ln draw" pathLength="1" d="M${aeciX(2024.16)} ${aeciY(124.5)}L${aeciX(k[0])} ${aeciY(k[1])}L${aeciX(2026.86)} ${aeciY(184.6)}"/>`;
    AECI.forEach(m => { h += `<circle class="hit" cx="${aeciX(m.y)}" cy="${aeciY(m.v)}" r="15" data-tip="${m.name}: ${Math.round(m.v)}"/>`; });
    $('#aeciSvg').innerHTML = h;
  }
  {
    let h = '<g>' + gl(fuelX(1), 280, fuelX(1), 782, 'ln');
    FUEL.forEach((f, i) => { h += tx(536, fuelY(i) + 9, f[0], 'end', 't2') + tx(fuelX(f[1]) + 20, fuelY(i) + 16, f[2], 'start', 't3'); });
    $('#fuelSvg').innerHTML = h + '</g>';
  }
  {
    const WY = 7.2e6, P = [[2, 'GPT‑2', '2 с', 0], [239, 'GPT‑4', '4 мин', 1], [43128, 'Opus 4.6', '12 ч', 0], [144000, 'GPT‑6 Astra', '40 ч', 1], [1e5 * WY, '300 пунктов', '100 000 человеко-лет', 0]];
    let h = '<g>'; P.forEach(([s, a, b, up], i) => { const x = LOGX(s), last = i === 4, y = last ? 366 : up ? 480 : 740; h += gl(x, last ? 380 : 592, x, last ? 790 : up ? 484 : 690, 'ln') + tx(x + (last ? 40 : 0), last ? 330 : up ? 436 : 718, a, last ? 'end' : 'start', 't2') + tx(x + (last ? 40 : 0), last ? 360 : up ? 464 : 746, b, last ? 'end' : 'start'); });
    $('#hornSvg').innerHTML = h + '</g>';
  }
  {
    let h = '<g>'; for (const v of [200, 250, 300]) h += gl(700, simY(v), 1500, simY(v), v === 300 ? 'ln' : 'gr') + tx(1512, simY(v) + 7, v);
    for (let y = 2027; y <= 2031; y++) h += tx(simX(y), 784, y, 'middle');
    $('#simSvg').innerHTML = h + tx(1500, simY(300) - 14, 'дальше от нынешних моделей, чем они от GPT‑2', 'end') + '</g>';
  }
  function simText() {
    const [a, b, c] = ['#s1', '#s2', '#s3'].map(s => +$(s).value); sim = simulate(a, b, c);
    ['#o1', '#o2', '#o3'].forEach((o, i) => { $(o).textContent = i ? [a, b, c][i].toFixed(2).replace('.', ',') : Math.round(a * 100) + '%'; });
    const r = sim.ratio.toFixed(2).replace('.', ',');
    $('#simOut').innerHTML = (sim.ratio > 1 ? '<b>ВЗРЫВ</b>' : '<b>РАЗГОН БЕЗ ВЗРЫВА</b>') + `Сила петли ${r}, порог 1. ` + (sim.hit ? `300 пунктов: ${when(sim.hit)}. ` : '300 пунктов до 2031 не взяты. ') + (sim.inf ? `Кривая уходит в вертикаль: ${when(sim.inf)}.` : '');
  }
  simText();
  $$('#sim input').forEach(i => {
    i.addEventListener('input', () => { simText(); if (sw && ids[cur] === 'sim') sw.go(T.sim, F.sim(4096, 0, sim), .35, 'sim'); });
    i.addEventListener('pointerup', () => i.blur());
  });

  /* ---------- источники и обзор ---------- */
  { const seen = new Set(); $$('.src a').forEach(a => { if (seen.has(a.href)) return; seen.add(a.href); const li = document.createElement('li'); li.append(Object.assign(document.createElement('a'), { href: a.href, textContent: a.textContent, target: '_blank', rel: 'noopener' }), ' — ' + '«' + a.closest('section').dataset.t + '»'); $('#srcList').append(li); a.target = '_blank'; a.rel = 'noopener'; }); }
  secs.forEach((s, i) => {
    const b = document.createElement('button'), t = T[s.id]; b.style.cssText = `background:${t.bg};color:${t.ink}`; b.innerHTML = `<b>${num(2 ** i)}</b><span>${s.dataset.t}</span>`; b.onclick = () => { panel(); show(i); }; $('#grid').append(b);
    const c = document.createElement('button'); c.title = s.dataset.t; c.setAttribute('aria-label', `${i + 1}. ${s.dataset.t}`); c.onclick = () => show(i); $('#bar').append(c);
  });
  const panel = id => { $$('.panel').forEach(p => { p.hidden = p.id !== id || !p.hidden; }); };
  document.addEventListener('click', e => { const o = e.target.closest('[data-open]'); if (o) panel(o.dataset.open); if (e.target.closest('[data-close]')) panel(); });

  /* ---------- показ ---------- */
  function data(i, st) {
    const id = ids[i], k = id + st;
    if (id === 'sim') return F.sim(2 ** i, 0, sim);
    if (!cache.has(k)) { cache.set(k, F[id](2 ** i, st)); if (cache.size > 9) cache.delete(cache.keys().next().value); }
    return cache.get(k);
  }
  function setDay(st) { $$('#days .day').forEach((d, i) => d.classList.toggle('on', i === st)); $$('#days .tabs button').forEach((d, i) => d.classList.toggle('on', i === st)); }
  function go(d) { const id = ids[cur], st = step[id] || 0; if (sw) sw.go(T[id], data(cur, st), calm ? .01 : d, id === 'days' ? 'days' + st : id); }
  let roll = 0;
  function count(a, b) {
    const id = ++roll, t0 = performance.now(), el = $('#cnt b');
    const f = now => { if (id !== roll) return; const t = Math.min(1, (now - t0) / 1500), q = Math.round(2 ** (a + (b - a) * (1 - (1 - t) ** 3))); el.textContent = num(q); if (t < 1) requestAnimationFrame(f); }; f(t0);
    $('#cnt span').textContent = (b % 1 === 0 && 2 ** b === 1 ? 'точка на экране, 2' : 'точек на экране, 2') + sup(b);
  }
  function show(i, st = 0) {
    i = Math.max(0, Math.min(secs.length - 1, i)); if (i === cur) return;
    const old = cur, id = ids[i], t = T[id]; cur = i; step[id] = st;
    secs.forEach((s, j) => s.classList.toggle('on', j === i)); $$('#bar button').forEach((b, j) => b.classList.toggle('past', j <= i));
    for (const [k, v] of [['--bg', t.bg], ['--ink', t.ink], ['--acc', t.acc], ['--foot', t.foot || t.ink]]) root.style.setProperty(k, v), document.body.style.setProperty(k, v);
    if (id === 'metr') metrAxes(st); if (id === 'days') setDay(st);
    go(old < 0 ? 0 : 1.9); count(old < 0 ? i : old, i); tone(i, old); hideTip();
    history.replaceState(null, '', '#' + (i + 1)); document.title = `${secs[i].dataset.t} — Взрыв интеллекта, Claude Opus 5.6`;
    clearTimeout(show.pre); show.pre = setTimeout(() => { if (i + 1 < secs.length) data(i + 1, 0); }, 2300);
  }
  function setStep(st) { const id = ids[cur]; step[id] = st; if (id === 'metr') metrAxes(st); if (id === 'days') setDay(st); go(1.6); tone(cur, cur); }
  const next = () => { const id = ids[cur], s = step[id] || 0; s + 1 < (steps[id] || 1) ? setStep(s + 1) : show(cur + 1); };
  const prev = () => { const s = step[ids[cur]] || 0; s > 0 ? setStep(s - 1) : show(cur - 1, (steps[ids[cur - 1]] || 1) - 1); };
  $('#metrBtn').onclick = () => setStep(step.metr ? 0 : 1);
  $$('#days .tabs button').forEach(b => { b.onclick = () => setStep(+b.dataset.d); });

  /* ---------- звук: каждый слайд добавляет обертон ---------- */
  let ac = null, master, osc = [];
  function sound() {
    const on = !(ac && ac.state === 'running'); $('[data-k=sound]').setAttribute('aria-pressed', on);
    if (!ac) { ac = new AudioContext(); master = ac.createGain(); master.gain.value = .16; master.connect(ac.destination); for (let k = 1; k <= 21; k++) { const o = ac.createOscillator(), g = ac.createGain(); o.frequency.value = 55 * k * (1 + (Math.random() - .5) * .003); g.gain.value = 0; o.connect(g).connect(master); o.start(); osc.push(g); } tone(cur, cur); }
    else on ? ac.resume() : ac.suspend();
  }
  function tone(i, from) {
    if (!ac) return; const t = ac.currentTime;
    osc.forEach((g, k) => g.gain.setTargetAtTime(k <= i && !(ids[i] === 'eclipse' && k > 1) ? .5 / (k + 1) ** .8 : 0, t + k * .03, .5));
    if (from !== i) { const o = ac.createOscillator(), g = ac.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(110, t); o.frequency.exponentialRampToValueAtTime(110 * 2 ** (1 + i / 7), t + 1.2); g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(.25, t + .1); g.gain.exponentialRampToValueAtTime(.001, t + 1.5); o.connect(g).connect(master); o.start(); o.stop(t + 1.6); }
  }

  /* ---------- управление ---------- */
  const full = () => document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen().catch(() => {});
  const act = { prev, next, full, sound, over: () => panel('over'), sources: () => panel('sources') };
  $$('#keys button').forEach(b => { b.onclick = () => { act[b.dataset.k](); b.blur(); }; });
  addEventListener('keydown', e => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const open = $('.panel:not([hidden])'), k = e.code;
    if (k === 'Escape') return panel();
    if (k === 'KeyF') return full(); if (k === 'KeyO') return panel('over'); if (k === 'KeyS') return panel('sources'); if (k === 'KeyM') return sound();
    if (open || /INPUT/.test(e.target.tagName)) return;
    if (e.target.tagName === 'BUTTON' && (k === 'Space' || k === 'Enter')) return;
    if (k === 'KeyL' && ids[cur] === 'metr') return setStep(step.metr ? 0 : 1);
    const m = { ArrowRight: next, ArrowDown: next, PageDown: next, Space: e.shiftKey ? prev : next, Enter: next, ArrowLeft: prev, ArrowUp: prev, PageUp: prev, Backspace: prev, Home: () => show(0), End: () => show(20) }[k];
    if (m) { e.preventDefault(); m(); }
  });
  let tx0 = null, idle;
  addEventListener('touchstart', e => { tx0 = e.target.closest('input,.panel') ? null : e.touches[0].clientX; }, { passive: true });
  addEventListener('touchend', e => { if (tx0 == null) return; const d = e.changedTouches[0].clientX - tx0; if (Math.abs(d) > 45) d < 0 ? next() : prev(); });
  $('#gl').addEventListener('click', e => { e.clientX < innerWidth * .2 ? prev() : next(); });
  addEventListener('pointermove', e => {
    document.body.classList.add('act'); clearTimeout(idle); idle = setTimeout(() => document.body.classList.remove('act'), 2200);
    const s = Math.min(innerWidth / 1600, innerHeight / 900);
    if (sw) { sw.mouse[0] = (e.clientX - innerWidth / 2) / s + 800; sw.mouse[1] = (e.clientY - innerHeight / 2) / s + 450; sw.mTarget = e.pointerType === 'mouse' ? 1 : 0; }
    const h = e.target.closest && e.target.closest('[data-tip]'), t = $('#tip');
    if (h) { t.textContent = h.dataset.tip; t.style.left = Math.min(innerWidth - 310, e.clientX + 16) + 'px'; t.style.top = e.clientY + 18 + 'px'; t.classList.add('on'); } else hideTip();
  });
  function hideTip() { $('#tip').classList.remove('on'); }
  addEventListener('hashchange', () => { const n = parseInt(location.hash.slice(1), 10); if (n) show(n - 1); });
  const fit = () => root.style.setProperty('--s', Math.min(innerWidth / 1600, innerHeight / 900)); fit(); addEventListener('resize', fit);

  /* заголовки для объёмных букв: берём тексты и размеры прямо из разметки */
  const titles = key => {
    const m = /^days(\d)$/.exec(key), root = m ? $(`#days .day[data-d="${m[1]}"]`) : $('#' + key);
    return $$('.k', root).filter(e => m || !e.closest('.day')).map((e, i) => {
      const cs = getComputedStyle(e), v = (k, d) => parseFloat(cs.getPropertyValue(k)) || d, fs = parseFloat(cs.fontSize), cover = key === 'cover';
      return { font: `${v('--w1', 151)}/${v('--wg', 1000)}`, fs, lh: parseFloat(cs.lineHeight) / fs, x: cover ? 66 : e.offsetLeft, y: cover ? 64 + (i ? $('.c1').offsetHeight : 0) : e.offsetTop, w: e.offsetWidth, center: cs.textAlign === 'center', lines: e.dataset.lines.split('\n') };
    });
  };
  const boot = async () => { try {
    const glyphs = await (await fetch('assets/glyphs.json')).json();
    sw = new Swarm($('#gl'), { glyphs, titles, terrain: window.DECK.terrain, boat: [625, 839, .813, .222], skies: ['night', 'violet', 'magenta', 'crimson', 'orange', 'gold', 'pale', 'eclipse', 'fog', 'morning'].map(s => 'sky_' + s) });
    document.body.classList.add('gl'); } catch (e) { console.warn(e); $('#gl').remove(); } };
  const start = () => {
    show((parseInt(location.hash.slice(1), 10) || 1) - 1);
    let last = performance.now(); const loop = now => { sw.frame(Math.min(.1, (now - last) / 1000)); last = now; requestAnimationFrame(loop); };
    if (sw) requestAnimationFrame(loop);
    window.deck = { show, next, prev, sw, get cur() { return cur; } };
  };
  Promise.race([Promise.all([document.fonts.load("1000 100px 'Roboto Flex'", 'УТРО52'), document.fonts.load("italic 30px 'Old Standard TT'", 'Да')]), new Promise(r => setTimeout(r, 2500))]).catch(() => {}).then(boot).then(start);
})();
