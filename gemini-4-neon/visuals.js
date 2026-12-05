/* ==========================================================================
   ВЗРЫВ ИНТЕЛЛЕКТА — Interactive Visualizations & Simulators (visuals.js)
   High-DPI Canvas Charts, ODE Singularity Engine, Dual Clocks, 3D Dyson Core
   ========================================================================== */

(function () {
  'use strict';

  const DPR = () => Math.min(window.devicePixelRatio || 1, 2);

  function prepCanvas(canvas) {
    if (!canvas) return null;
    const rect = canvas.getBoundingClientRect();
    if (rect.width < 10 || rect.height < 10) return null;
    const dpr = DPR();
    const w = Math.round(rect.width * dpr);
    const h = Math.round(rect.height * dpr);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w: rect.width, h: rect.height };
  }

  function lerp(a, b, t) {
    return a + (b - a) * t;
  }

  function formatSci(val) {
    if (val >= 1e9) return (val / 1e9).toFixed(1) + 'B×';
    if (val >= 1e6) return (val / 1e6).toFixed(1) + 'M×';
    if (val >= 1e3) return (val / 1e3).toFixed(1) + 'k×';
    return val.toFixed(0) + '×';
  }

  /* ========================================================================
     1. SLIDE 03: Epoch AI Training Compute (Log vs Linear Scale Morph)
     ======================================================================== */
  const computeModels = [
    { name: 'AlexNet', year: 2012.7, flop: 4.7e17, label: '4.7×10¹⁷' },
    { name: 'ResNet-152', year: 2015.9, flop: 1.0e19, label: '~10¹⁹' },
    { name: 'AlphaGo Zero', year: 2017.8, flop: 2.0e21, label: '~2×10²¹' },
    { name: 'GPT-3', year: 2020.4, flop: 3.14e23, label: '3.1×10²³' },
    { name: 'GPT-4', year: 2023.2, flop: 2.15e25, label: '2.2×10²⁵' },
    { name: 'Llama 3.1 405B', year: 2024.55, flop: 3.8e25, label: '3.8×10²⁵' },
    { name: 'Grok 3', year: 2025.15, flop: 3.5e26, label: '3.5×10²⁶' }
  ];

  let computeState = {
    mode: 'log',       // 'log' | 'linear'
    morph: 0,          // 0 = log, 1 = linear
    targetMorph: 0,
    reveal: 0,
    hoverIdx: -1
  };

  function drawComputeChart(dt) {
    const canvas = document.getElementById('chart-compute');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;

    computeState.morph += (computeState.targetMorph - computeState.morph) * Math.min(1, dt * 7);
    computeState.reveal = Math.min(1, computeState.reveal + dt * 1.15);

    const pad = { l: 64, r: 28, t: 24, b: 38 };
    const cw = w - pad.l - pad.r;
    const ch = h - pad.t - pad.b;

    ctx.clearRect(0, 0, w, h);

    const minYear = 2012, maxYear = 2026;
    const minLog = 17, maxLog = 27;
    const maxLin = 3.8e26;

    const xOf = (yr) => pad.l + ((yr - minYear) / (maxYear - minYear)) * cw;
    const yOf = (flop) => {
      const logNorm = (Math.log10(flop) - minLog) / (maxLog - minLog);
      const linNorm = flop / maxLin;
      const norm = lerp(logNorm, linNorm, computeState.morph);
      return pad.t + ch * (1 - Math.max(0, Math.min(1.02, norm)));
    };

    // Grid lines
    ctx.strokeStyle = 'rgba(255,255,255,0.07)';
    ctx.lineWidth = 1;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.fillStyle = '#6e81a1';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';

    if (computeState.morph < 0.5) {
      for (let e = 17; e <= 27; e += 2) {
        const y = pad.t + ch * (1 - (e - minLog) / (maxLog - minLog));
        ctx.beginPath();
        ctx.moveTo(pad.l, y);
        ctx.lineTo(w - pad.r, y);
        ctx.stroke();
        ctx.fillText(`10^${e}`, pad.l - 10, y);
      }
    } else {
      for (let i = 0; i <= 4; i++) {
        const frac = i / 4;
        const y = pad.t + ch * (1 - frac);
        ctx.beginPath();
        ctx.moveTo(pad.l, y);
        ctx.lineTo(w - pad.r, y);
        ctx.stroke();
        const label = i === 0 ? '0' : `${(frac * 3.8).toFixed(1)}×10²⁶`;
        ctx.fillText(label, pad.l - 8, y);
      }
    }

    // X axis years
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (let yr = 2012; yr <= 2026; yr += 2) {
      const x = xOf(yr);
      ctx.beginPath();
      ctx.moveTo(x, pad.t);
      ctx.lineTo(x, pad.t + ch);
      ctx.strokeStyle = 'rgba(255,255,255,0.04)';
      ctx.stroke();
      ctx.fillText(String(yr), x, pad.t + ch + 10);
    }

    // Trend line in log space (4.5x/yr)
    const steps = 60;
    const maxStep = Math.floor(steps * computeState.reveal);
    ctx.save();
    ctx.beginPath();
    for (let i = 0; i <= maxStep; i++) {
      const t = i / steps;
      const yr = lerp(2012.7, 2025.3, t);
      // Smooth empirical fit through milestones
      const logFlop = 17.67 + (yr - 2012.7) * 0.695;
      const flop = Math.pow(10, logFlop);
      const x = xOf(yr);
      const y = yOf(flop);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    const grad = ctx.createLinearGradient(pad.l, pad.t + ch, w - pad.r, pad.t);
    grad.addColorStop(0, '#3b82f6');
    grad.addColorStop(0.55, '#00f0ff');
    grad.addColorStop(1, '#ffd166');
    ctx.strokeStyle = grad;
    ctx.lineWidth = 3;
    ctx.shadowColor = 'rgba(0, 240, 255, 0.55)';
    ctx.shadowBlur = 14;
    ctx.stroke();
    ctx.restore();

    // Area fill under curve
    if (maxStep > 1) {
      ctx.save();
      ctx.beginPath();
      for (let i = 0; i <= maxStep; i++) {
        const t = i / steps;
        const yr = lerp(2012.7, 2025.3, t);
        const flop = Math.pow(10, 17.67 + (yr - 2012.7) * 0.695);
        const x = xOf(yr), y = yOf(flop);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      const endYr = lerp(2012.7, 2025.3, maxStep / steps);
      ctx.lineTo(xOf(endYr), pad.t + ch);
      ctx.lineTo(xOf(2012.7), pad.t + ch);
      ctx.closePath();
      const fillGrad = ctx.createLinearGradient(0, pad.t, 0, pad.t + ch);
      fillGrad.addColorStop(0, 'rgba(0, 240, 255, 0.24)');
      fillGrad.addColorStop(1, 'rgba(0, 240, 255, 0.0)');
      ctx.fillStyle = fillGrad;
      ctx.fill();
      ctx.restore();
    }

    // Shock annotation in linear mode
    if (computeState.morph > 0.65) {
      ctx.save();
      ctx.globalAlpha = (computeState.morph - 0.65) / 0.35;
      ctx.fillStyle = 'rgba(255, 184, 0, 0.14)';
      ctx.strokeStyle = 'rgba(255, 184, 0, 0.5)';
      ctx.lineWidth = 1;
      const bx = pad.l + 18, by = pad.t + ch - 82, bw = 278, bh = 56;
      ctx.beginPath();
      ctx.roundRect(bx, by, bw, bh, 8);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = '#ffd166';
      ctx.font = 'bold 11px "JetBrains Mono", monospace';
      ctx.textAlign = 'left';
      ctx.fillText('← 11 ЛЕТ ПРОГРЕССА (2012–2023)', bx + 12, by + 18);
      ctx.fillStyle = '#dbe6f7';
      ctx.font = '11px Inter, sans-serif';
      ctx.fillText('AlexNet, AlphaGo и GPT-3 слились с нулём!', bx + 12, by + 38);
      ctx.restore();
    }

    // Plot milestone points
    computeModels.forEach((m, idx) => {
      const progress = (m.year - 2012.5) / 13;
      if (progress > computeState.reveal + 0.05) return;
      const x = xOf(m.year);
      const y = yOf(m.flop);
      const isHover = idx === computeState.hoverIdx;

      ctx.save();
      ctx.beginPath();
      ctx.arc(x, y, isHover ? 7 : 4.8, 0, Math.PI * 2);
      ctx.fillStyle = idx === computeModels.length - 1 ? '#ffd166' : '#00f0ff';
      ctx.shadowColor = idx === computeModels.length - 1 ? '#ffd166' : '#00f0ff';
      ctx.shadowBlur = isHover ? 18 : 10;
      ctx.fill();
      ctx.strokeStyle = '#04060b';
      ctx.lineWidth = 1.8;
      ctx.stroke();
      ctx.restore();

      // Selective non-overlapping labels
      const showLabel = computeState.morph < 0.5
        ? (idx === 0 || idx === 3 || idx === 4 || idx === 6 || isHover)
        : (idx === 4 || idx === 6 || isHover);

      if (showLabel) {
        ctx.save();
        ctx.font = isHover ? 'bold 11.5px "JetBrains Mono", monospace' : '10.5px "JetBrains Mono", monospace';
        ctx.fillStyle = isHover ? '#ffffff' : '#dce6f7';
        const alignRight = idx >= 4;
        ctx.textAlign = alignRight ? 'right' : 'left';
        const dx = alignRight ? -10 : 10;
        const dy = idx === 5 ? 14 : (idx === 4 ? -10 : -8);
        ctx.fillText(`${m.name} (${m.label})`, x + dx, y + dy);
        ctx.restore();
      }
    });
  }

  /* ========================================================================
     2. SLIDE 04: Triple Compounding Exponentials
     ======================================================================== */
  let tripleState = { reveal: 0, hoverT: 0.72, focus: 'all' };

  function drawTripleChart(dt) {
    const canvas = document.getElementById('chart-triple');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;

    tripleState.reveal = Math.min(1, tripleState.reveal + dt * 1.1);
    const pad = { l: 60, r: 24, t: 24, b: 36 };
    const cw = w - pad.l - pad.r;
    const ch = h - pad.t - pad.b;
    ctx.clearRect(0, 0, w, h);

    // 5 years (t from 0 to 5): 2021 -> 2026
    // Compute: 5^t (5^5 = 3125x)
    // Algo: (2^(12/8))^t = 2.83^t (2.83^5 = 181x)
    // Combined Effective: 14.1^t (14.1^5 = 5.6e5x)
    // Inference cost drop (mid ~20x/yr): 20^t (20^5 = 3.2e6x)
    const maxLog = 6.8;
    const xOf = (t) => pad.l + (t / 5) * cw;
    const yOf = (val) => pad.t + ch * (1 - Math.log10(Math.max(1, val)) / maxLog);

    // Grid
    ctx.strokeStyle = 'rgba(255,255,255,0.07)';
    ctx.lineWidth = 1;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.fillStyle = '#6e81a1';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';

    for (let e = 0; e <= 6; e++) {
      const y = pad.t + ch * (1 - e / maxLog);
      ctx.beginPath();
      ctx.moveTo(pad.l, y);
      ctx.lineTo(w - pad.r, y);
      ctx.stroke();
      ctx.fillText(e === 0 ? '1×' : `10^${e}×`, pad.l - 8, y);
    }

    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (let yr = 0; yr <= 5; yr++) {
      const x = xOf(yr);
      ctx.fillText(String(2021 + yr), x, pad.t + ch + 10);
    }

    const curves = [
      { id: 'algo', name: 'Алгоритмы (2×/8 мес)', rate: Math.pow(2, 12 / 8), color: '#00ffa3', dash: [] },
      { id: 'comp', name: 'Вычисления (~5×/год)', rate: 5, color: '#00f0ff', dash: [] },
      { id: 'eff',  name: 'Эффект (Железо × Алг.)', rate: 5 * Math.pow(2, 12 / 8), color: '#ffffff', dash: [] },
      { id: 'price', name: 'Дешевизна инференса (~20×/год)', rate: 20, color: '#ffb800', dash: [5, 4] }
    ];

    const maxT = 5 * tripleState.reveal;
    curves.forEach((c) => {
      const dim = tripleState.focus !== 'all' && tripleState.focus !== c.id && c.id !== 'eff';
      ctx.save();
      ctx.beginPath();
      ctx.setLineDash(c.dash);
      for (let i = 0; i <= 50; i++) {
        const t = (i / 50) * maxT;
        const x = xOf(t);
        const y = yOf(Math.pow(c.rate, t));
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = c.color;
      ctx.globalAlpha = dim ? 0.25 : 0.95;
      ctx.lineWidth = c.id === 'eff' ? 3.2 : 2.2;
      if (!dim) {
        ctx.shadowColor = c.color;
        ctx.shadowBlur = 10;
      }
      ctx.stroke();
      ctx.restore();
    });

    // Interactive Scrubber Line
    const st = Math.min(maxT, tripleState.hoverT * 5);
    const sx = xOf(st);
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(sx, pad.t);
    ctx.lineTo(sx, pad.t + ch);
    ctx.strokeStyle = 'rgba(255,255,255,0.32)';
    ctx.setLineDash([3, 3]);
    ctx.stroke();
    ctx.restore();

    // Scrubber readout card (top-left inside chart)
    const bx = pad.l + 12, by = pad.t + 6;
    ctx.save();
    ctx.fillStyle = 'rgba(6, 10, 22, 0.86)';
    ctx.strokeStyle = 'rgba(0, 240, 255, 0.35)';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.roundRect(bx, by, 244, 102, 9);
    ctx.fill();
    ctx.stroke();

    ctx.font = 'bold 10.5px "JetBrains Mono", monospace';
    ctx.fillStyle = '#00f0ff';
    ctx.textAlign = 'left';
    ctx.fillText(`СРЕЗ НА ${(2021 + st).toFixed(1)} ГОД (ОТ 2021):`, bx + 12, by + 18);

    curves.forEach((c, idx) => {
      const val = Math.pow(c.rate, st);
      const yDot = yOf(val);
      // dot on curve
      ctx.beginPath();
      ctx.arc(sx, yDot, 4, 0, Math.PI * 2);
      ctx.fillStyle = c.color;
      ctx.fill();

      ctx.fillStyle = c.color;
      ctx.font = '10.5px "JetBrains Mono", monospace';
      ctx.fillText(`● ${c.name.split(' ')[0]}: ${formatSci(val)}`, bx + 12, by + 37 + idx * 17);
    });
    ctx.restore();
  }

  /* ========================================================================
     3. SLIDE 05: METR 50% Task-Completion Time Horizon
     ======================================================================== */
  let metrState = { extrap: false, morph: 0, reveal: 0 };

  const metrPoints = [
    { name: 'Claude 3 Opus', year: 2024.2, mins: 3.5, tag: '~3.5 мин' },
    { name: 'Sonnet 3.5', year: 2024.5, mins: 10, tag: '~10 мин' },
    { name: 'o3 / o4-mini', year: 2025.3, mins: 55, tag: '~1 ч' },
    { name: 'Opus 4 / GPT-5', year: 2025.7, mins: 180, tag: '~3 ч' },
    { name: 'Фронтир 2026', year: 2026.25, mins: 720, tag: '~12 ч' }
  ];

  function drawMetrChart(dt) {
    const canvas = document.getElementById('chart-metr');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;

    metrState.reveal = Math.min(1, metrState.reveal + dt * 1.1);
    const target = metrState.extrap ? 1 : 0;
    metrState.morph += (target - metrState.morph) * Math.min(1, dt * 6);

    const pad = { l: 88, r: 28, t: 24, b: 36 };
    const cw = w - pad.l - pad.r;
    const ch = h - pad.t - pad.b;
    ctx.clearRect(0, 0, w, h);

    const minYr = 2023.8;
    const maxYr = lerp(2026.7, 2028.7, metrState.morph);
    const minLogM = 0; // 1 min
    const maxLogM = lerp(3.3, 5.5, metrState.morph); // up to ~300,000 mins (~6 months work)

    const xOf = (yr) => pad.l + ((yr - minYr) / (maxYr - minYr)) * cw;
    const yOf = (mins) => pad.t + ch * (1 - (Math.log10(Math.max(1, mins)) - minLogM) / (maxLogM - minLogM));

    // Meaningful human time ticks
    const ticks = [
      { m: 1, label: '1 мин' },
      { m: 15, label: '15 мин' },
      { m: 60, label: '1 час' },
      { m: 480, label: '1 раб. день' },
      { m: 2400, label: '1 раб. нед.' },
      { m: 10000, label: '1 раб. мес.' },
      { m: 120000, label: '1 раб. год' }
    ];

    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    ticks.forEach((tk) => {
      const y = yOf(tk.m);
      if (y < pad.t - 4 || y > pad.t + ch + 4) return;
      ctx.strokeStyle = tk.m === 2400 ? 'rgba(255, 184, 0, 0.25)' : 'rgba(255,255,255,0.07)';
      ctx.beginPath();
      ctx.moveTo(pad.l, y);
      ctx.lineTo(w - pad.r, y);
      ctx.stroke();
      ctx.fillStyle = tk.m === 2400 ? '#ffd166' : '#7387a8';
      ctx.fillText(tk.label, pad.l - 10, y);
    });

    // X ticks
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    ctx.fillStyle = '#7387a8';
    for (let yr = 2024; yr <= 2028; yr++) {
      const x = xOf(yr);
      if (x >= pad.l && x <= w - pad.r) {
        ctx.fillText(String(yr), x, pad.t + ch + 10);
      }
    }

    // Speculative zone shading after 2026.35
    if (metrState.morph > 0.05) {
      const xSplit = xOf(2026.35);
      ctx.save();
      ctx.fillStyle = `rgba(255, 159, 28, ${0.08 * metrState.morph})`;
      ctx.fillRect(xSplit, pad.t, w - pad.r - xSplit, ch);
      ctx.strokeStyle = `rgba(255, 159, 28, ${0.5 * metrState.morph})`;
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(xSplit, pad.t);
      ctx.lineTo(xSplit, pad.t + ch);
      ctx.stroke();
      ctx.fillStyle = '#ff9f1c';
      ctx.font = 'bold 10px "JetBrains Mono", monospace';
      ctx.textAlign = 'left';
      ctx.fillText('ЗОНА СПЕКУЛЯЦИИ (УДВОЕНИЕ ~4 МЕС)', xSplit + 8, pad.t + 12);
      ctx.restore();
    }

    // 4-month doubling curve: mins(yr) = 3.5 * 2^((yr - 2024.15) * 3)
    const curveEndYr = lerp(2026.35, 2028.45, metrState.morph);
    const drawEndYr = lerp(2024.0, curveEndYr, metrState.reveal);

    // Empirical segment (solid cyan)
    ctx.save();
    ctx.beginPath();
    const empEnd = Math.min(2026.35, drawEndYr);
    for (let i = 0; i <= 40; i++) {
      const yr = lerp(2024.0, empEnd, i / 40);
      const mins = 3.5 * Math.pow(2, (yr - 2024.15) * 3.0);
      const x = xOf(yr), y = yOf(mins);
      if (i === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.strokeStyle = '#00f0ff';
    ctx.lineWidth = 3;
    ctx.shadowColor = 'rgba(0, 240, 255, 0.55)';
    ctx.shadowBlur = 12;
    ctx.stroke();
    ctx.restore();

    // Extrapolation segment (dashed amber)
    if (metrState.morph > 0.08 && drawEndYr > 2026.35) {
      ctx.save();
      ctx.beginPath();
      ctx.setLineDash([7, 5]);
      for (let i = 0; i <= 40; i++) {
        const yr = lerp(2026.35, drawEndYr, i / 40);
        const mins = 3.5 * Math.pow(2, (yr - 2024.15) * 3.0);
        const x = xOf(yr), y = yOf(mins);
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = '#ff9f1c';
      ctx.lineWidth = 3;
      ctx.shadowColor = 'rgba(255, 159, 28, 0.5)';
      ctx.shadowBlur = 12;
      ctx.stroke();
      ctx.restore();
    }

    // Empirical dots
    metrPoints.forEach((p, idx) => {
      if (p.year > drawEndYr + 0.05) return;
      const x = xOf(p.year);
      const y = yOf(p.mins);
      ctx.save();
      ctx.beginPath();
      ctx.arc(x, y, 5, 0, Math.PI * 2);
      ctx.fillStyle = '#00e5b0';
      ctx.shadowColor = '#00e5b0';
      ctx.shadowBlur = 10;
      ctx.fill();
      ctx.strokeStyle = '#04060b';
      ctx.lineWidth = 1.6;
      ctx.stroke();

      ctx.font = '10px "JetBrains Mono", monospace';
      ctx.fillStyle = '#e5effc';
      ctx.textAlign = idx >= 3 ? 'right' : 'left';
      const dx = idx >= 3 ? -9 : 9;
      const dy = idx === 2 ? 12 : -8;
      ctx.fillText(`${p.name} (${p.tag})`, x + dx, y + dy);
      ctx.restore();
    });
  }

  /* ========================================================================
     4. SLIDE 06: Interactive Recursive Singularity ODE Simulator
     ======================================================================== */
  let simState = { alpha: 1.38, auto: 0.92, phase: 0 };

  function drawRecursionSim(dt) {
    const canvas = document.getElementById('chart-recursion');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;

    simState.phase += dt * (0.8 + simState.alpha * simState.auto * 2.2);
    const pad = { l: 78, r: 24, t: 24, b: 36 };
    const cw = w - pad.l - pad.r;
    const ch = h - pad.t - pad.b;
    ctx.clearRect(0, 0, w, h);

    // Integrate dI/dt = k * auto * I^alpha from I(0) = 1
    const k = 0.24;
    const steps = 160;
    const tMax = 10; // years
    const dtStep = tMax / steps;
    const pts = [];
    let I = 1.0;
    let blowupT = null;
    const yCap = 120;

    for (let i = 0; i <= steps; i++) {
      const t = i * dtStep;
      pts.push({ t, I: Math.min(yCap, I) });
      if (I >= yCap && blowupT === null) blowupT = t;
      // RK2 integration
      const d1 = k * simState.auto * Math.pow(Math.min(I, 1e6), simState.alpha);
      const mid = I + 0.5 * dtStep * d1;
      const d2 = k * simState.auto * Math.pow(Math.min(mid, 1e6), simState.alpha);
      I += dtStep * d2;
      if (I > 1e6) I = 1e6;
    }

    const xOf = (t) => pad.l + (t / tMax) * cw;
    const yOf = (val) => pad.t + ch * (1 - Math.min(1, val / yCap));

    // Grid
    ctx.strokeStyle = 'rgba(255,255,255,0.07)';
    ctx.lineWidth = 1;
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.fillStyle = '#7b8aa6';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    [1, 30, 60, 90, 120].forEach((v) => {
      const y = yOf(v);
      ctx.beginPath();
      ctx.moveTo(pad.l, y);
      ctx.lineTo(w - pad.r, y);
      ctx.stroke();
      ctx.fillText(v === 120 ? '∞ / ПОРОГ' : `${v}×`, pad.l - 8, y);
    });

    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (let t = 0; t <= 10; t += 2) {
      ctx.fillText(`+${t} л.`, xOf(t), pad.t + ch + 10);
    }

    // Asymptote wall if blowup
    if (blowupT !== null && simState.alpha > 1.03) {
      const bx = xOf(blowupT);
      ctx.save();
      ctx.strokeStyle = 'rgba(255, 42, 109, 0.75)';
      ctx.setLineDash([5, 5]);
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(bx, pad.t);
      ctx.lineTo(bx, pad.t + ch);
      ctx.stroke();
      ctx.fillStyle = '#ff2a6d';
      ctx.font = 'bold 10.5px "JetBrains Mono", monospace';
      ctx.textAlign = bx > w - 180 ? 'right' : 'left';
      ctx.fillText(`АСИМПТОТА ≈ +${blowupT.toFixed(1)} Л.`, bx + (bx > w - 180 ? -8 : 8), pad.t + 14);
      ctx.restore();
    }

    // Area fill
    ctx.save();
    ctx.beginPath();
    pts.forEach((p, idx) => {
      const x = xOf(p.t), y = yOf(p.I);
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.lineTo(xOf(pts[pts.length - 1].t), pad.t + ch);
    ctx.lineTo(pad.l, pad.t + ch);
    ctx.closePath();
    const gFill = ctx.createLinearGradient(0, pad.t, 0, pad.t + ch);
    gFill.addColorStop(0, simState.alpha > 1.03 ? 'rgba(255, 42, 109, 0.34)' : 'rgba(255, 184, 0, 0.25)');
    gFill.addColorStop(1, 'rgba(255, 184, 0, 0.0)');
    ctx.fillStyle = gFill;
    ctx.fill();
    ctx.restore();

    // Curve stroke
    ctx.save();
    ctx.beginPath();
    pts.forEach((p, idx) => {
      const x = xOf(p.t), y = yOf(p.I);
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    const gStroke = ctx.createLinearGradient(pad.l, pad.t + ch, w - pad.r, pad.t);
    gStroke.addColorStop(0, '#ffb800');
    gStroke.addColorStop(1, '#ff2a6d');
    ctx.strokeStyle = gStroke;
    ctx.lineWidth = 3.2;
    ctx.shadowColor = 'rgba(255, 184, 0, 0.55)';
    ctx.shadowBlur = 14;
    ctx.stroke();
    ctx.restore();

    // Mini animated 4-node recursive feedback ring (top-left overlay inside plot)
    const cx = pad.l + 96;
    const cy = pad.t + 76;
    const r = 42;
    ctx.save();
    ctx.beginPath();
    ctx.arc(cx, cy, r, 0, Math.PI * 2);
    ctx.strokeStyle = 'rgba(255, 184, 0, 0.28)';
    ctx.lineWidth = 2;
    ctx.stroke();

    // Orbiting energy pulse
    for (let kPulse = 0; kPulse < 3; kPulse++) {
      const ang = simState.phase + (kPulse * Math.PI * 2) / 3;
      const px = cx + Math.cos(ang) * r;
      const py = cy + Math.sin(ang) * r;
      ctx.beginPath();
      ctx.arc(px, py, 3.6, 0, Math.PI * 2);
      ctx.fillStyle = '#ff2a6d';
      ctx.shadowColor = '#ff2a6d';
      ctx.shadowBlur = 10;
      ctx.fill();
    }

    const nodes = [
      { a: -Math.PI / 2, lbl: 'ИИ' },
      { a: 0, lbl: 'АЛГ' },
      { a: Math.PI / 2, lbl: 'ЧИП' },
      { a: Math.PI, lbl: 'R&D' }
    ];
    nodes.forEach((n) => {
      const nx = cx + Math.cos(n.a) * r;
      const ny = cy + Math.sin(n.a) * r;
      ctx.beginPath();
      ctx.arc(nx, ny, 13, 0, Math.PI * 2);
      ctx.fillStyle = '#0c1020';
      ctx.fill();
      ctx.strokeStyle = '#ffb800';
      ctx.lineWidth = 1.6;
      ctx.stroke();
      ctx.fillStyle = '#fff';
      ctx.font = 'bold 8.5px "JetBrains Mono", monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(n.lbl, nx, ny);
    });
    ctx.restore();
  }

  /* ========================================================================
     5. SLIDE 07: Live Dual Clocks & Signal Propagation Race
     ======================================================================== */
  let speedState = { mult: 10000, elapsedReal: 0 };

  function updateSpeedClocks(dt) {
    speedState.elapsedReal += dt;
    const hEl = document.getElementById('clock-human');
    const aEl = document.getElementById('clock-ai');
    if (hEl) {
      const s = speedState.elapsedReal;
      const mins = Math.floor(s / 60);
      const secs = (s % 60).toFixed(1).padStart(4, '0');
      hEl.textContent = `00:${String(mins).padStart(2, '0')}:${secs}`;
    }
    if (aEl) {
      const aiSec = speedState.elapsedReal * speedState.mult;
      const days = Math.floor(aiSec / 86400);
      const hrs = Math.floor((aiSec % 86400) / 3600);
      const mins = Math.floor((aiSec % 3600) / 60);
      const secs = Math.floor(aiSec % 60);
      aEl.textContent = `${days} дн ${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    }

    const canvas = document.getElementById('chart-speed-race');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;
    ctx.clearRect(0, 0, w, h);

    const y1 = h * 0.32;
    const y2 = h * 0.72;
    const xStart = 96;
    const trackW = w - xStart - 16;

    // Labels
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = '#ff8aa0';
    ctx.fillText('АКСОН (1×)', 8, y1);
    ctx.fillStyle = '#ffb800';
    ctx.fillText('КРЕМНИЙ', 8, y2);

    // Tracks
    ctx.strokeStyle = 'rgba(255,255,255,0.12)';
    ctx.lineWidth = 4;
    ctx.lineCap = 'round';
    [y1, y2].forEach((y) => {
      ctx.beginPath();
      ctx.moveTo(xStart, y);
      ctx.lineTo(xStart + trackW, y);
      ctx.stroke();
    });

    // Human slow pulse
    const p1 = (speedState.elapsedReal * 0.08) % 1;
    const hx = xStart + p1 * trackW;
    ctx.beginPath();
    ctx.arc(hx, y1, 5.5, 0, Math.PI * 2);
    ctx.fillStyle = '#ff2a6d';
    ctx.shadowColor = '#ff2a6d';
    ctx.shadowBlur = 10;
    ctx.fill();

    // Silicon hyper pulses (multiple rapid laser streaks)
    const visualSpeed = Math.log10(speedState.mult) * 0.75;
    for (let i = 0; i < 6; i++) {
      const p2 = (speedState.elapsedReal * visualSpeed + i / 6) % 1;
      const sx = xStart + p2 * trackW;
      const grad = ctx.createLinearGradient(sx - 36, y2, sx, y2);
      grad.addColorStop(0, 'rgba(255, 184, 0, 0)');
      grad.addColorStop(1, '#ffb800');
      ctx.strokeStyle = grad;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(Math.max(xStart, sx - 36), y2);
      ctx.lineTo(sx, y2);
      ctx.stroke();
    }
  }

  /* ========================================================================
     6. SLIDE 08: Country of Geniuses Swarm Canvas
     ======================================================================== */
  const swarmNodes = Array.from({ length: 120 }, (_, i) => ({
    x: ((i % 15) + 0.5) / 15,
    y: (Math.floor(i / 15) + 0.5) / 8,
    phase: Math.random() * Math.PI * 2,
    cluster: i % 4
  }));

  let swarmState = { t: 0, domain: 'bio', accentColor: '#ffb800' };

  function drawSwarmCanvas(dt) {
    const canvas = document.getElementById('chart-swarm');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;
    swarmState.t += dt;
    ctx.clearRect(0, 0, w, h);

    const pad = 22;
    const cw = w - pad * 2;
    const ch = h - pad * 2;

    // Draw dynamic synchronization arcs
    ctx.lineWidth = 1;
    for (let i = 0; i < 24; i++) {
      const a = swarmNodes[(i * 7 + Math.floor(swarmState.t * 4)) % swarmNodes.length];
      const b = swarmNodes[(i * 13 + 19) % swarmNodes.length];
      const alpha = 0.08 + 0.18 * Math.sin(swarmState.t * 3 + i);
      ctx.strokeStyle = `rgba(255, 184, 0, ${Math.max(0.03, alpha)})`;
      ctx.beginPath();
      ctx.moveTo(pad + a.x * cw, pad + a.y * ch);
      ctx.lineTo(pad + b.x * cw, pad + b.y * ch);
      ctx.stroke();
    }

    // Draw nodes representing 1M parallel geniuses
    swarmNodes.forEach((n) => {
      const x = pad + n.x * cw;
      const y = pad + n.y * ch;
      const pulse = 0.5 + 0.5 * Math.sin(swarmState.t * 3.8 + n.phase);
      const r = 2.2 + pulse * 2.4;
      ctx.beginPath();
      ctx.arc(x, y, r, 0, Math.PI * 2);
      ctx.fillStyle = pulse > 0.78 ? '#ffffff' : (n.cluster === 0 ? '#ffb800' : (n.cluster === 1 ? '#ff2a6d' : '#00f0ff'));
      ctx.globalAlpha = 0.35 + pulse * 0.65;
      ctx.fill();
    });
    ctx.globalAlpha = 1;

    // Overlay badge (auto-sized to text)
    ctx.font = '10.5px "JetBrains Mono", monospace';
    const badgeTxt = '1 УЗЕЛ НА ЭКРАНЕ ≈ 8 300 КОПИЙ ИИ-ЭКСПЕРТОВ';
    const badgeW = Math.ceil(ctx.measureText(badgeTxt).width) + 22;
    ctx.fillStyle = 'rgba(6, 10, 22, 0.84)';
    ctx.strokeStyle = 'rgba(255, 184, 0, 0.38)';
    ctx.beginPath();
    ctx.roundRect(pad, h - 40, badgeW, 26, 6);
    ctx.fill();
    ctx.stroke();
    ctx.fillStyle = '#ffd166';
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    ctx.fillText(badgeTxt, pad + 11, h - 27);
  }

  /* ========================================================================
     7. SLIDE 10: AI 2027 Acceleration Curve (Race vs Slowdown)
     ======================================================================== */
  let ai2027State = { branch: 'race', phase: 0, reveal: 0 };

  function drawAi2027Chart(dt) {
    const canvas = document.getElementById('chart-ai2027');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;
    ai2027State.reveal = Math.min(1, ai2027State.reveal + dt * 1.2);
    ctx.clearRect(0, 0, w, h);

    const pad = { l: 46, r: 18, t: 18, b: 30 };
    const cw = w - pad.l - pad.r;
    const ch = h - pad.t - pad.b;

    // Grid
    ctx.strokeStyle = 'rgba(255,255,255,0.07)';
    ctx.font = '10px "JetBrains Mono", monospace';
    ctx.fillStyle = '#7387a8';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    [1, 10, 100].forEach((v, idx) => {
      const y = pad.t + ch * (1 - idx / 2);
      ctx.beginPath();
      ctx.moveTo(pad.l, y);
      ctx.lineTo(w - pad.r, y);
      ctx.stroke();
      ctx.fillText(`${v}×`, pad.l - 7, y);
    });

    const labels = ['2025', '2026', '2027', '2028'];
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    labels.forEach((lbl, i) => {
      ctx.fillText(lbl, pad.l + (i / 3) * cw, pad.t + ch + 8);
    });

    const drawCurve = (fn, color, active) => {
      ctx.save();
      ctx.beginPath();
      const N = 50;
      for (let i = 0; i <= N * ai2027State.reveal; i++) {
        const t = i / N; // 0..1 across 2025..2028
        const logVal = Math.log10(fn(t)); // 0..2
        const x = pad.l + t * cw;
        const y = pad.t + ch * (1 - Math.min(1, logVal / 2));
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.strokeStyle = color;
      ctx.lineWidth = active ? 3.2 : 1.6;
      ctx.globalAlpha = active ? 1 : 0.35;
      if (active) {
        ctx.shadowColor = color;
        ctx.shadowBlur = 12;
      }
      ctx.stroke();
      ctx.restore();
    };

    drawCurve((t) => Math.pow(10, Math.pow(t, 2.15) * 2.15), '#ff3b5c', ai2027State.branch === 'race');
    drawCurve((t) => Math.pow(10, Math.min(1.05, t * 1.35)), '#00ffa3', ai2027State.branch === 'slowdown');

    // Phase marker vertical highlight
    const px = pad.l + ((ai2027State.phase + 0.35) / 4) * cw;
    ctx.save();
    ctx.strokeStyle = 'rgba(168, 85, 247, 0.7)';
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(px, pad.t);
    ctx.lineTo(px, pad.t + ch);
    ctx.stroke();
    ctx.restore();
  }

  /* ========================================================================
     8. SLIDE 12: Economic Phase Transition (4 Growth Regimes)
     ======================================================================== */
  let econState = { reveal: 0 };

  function drawEconomyChart(dt) {
    const canvas = document.getElementById('chart-economy');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;
    econState.reveal = Math.min(1, econState.reveal + dt * 2.2);
    ctx.clearRect(0, 0, w, h);

    const pad = { l: 64, r: 24, t: 24, b: 44 };
    const cw = w - pad.l - pad.r;
    const ch = h - pad.t - pad.b;

    const regimes = [
      { label: 'Охотники', rate: 0.001, text: '~0.001%', color: '#64748b', spec: false },
      { label: 'Аграрная', rate: 0.1, text: '~0.1%', color: '#38bdf8', spec: false },
      { label: 'Индустр.', rate: 2.5, text: '~2–3%', color: '#ffd166', spec: false },
      { label: 'Пост-AGI*', rate: 35, text: '30%+ ?', color: '#00ffa3', spec: true }
    ];

    const minLog = -3.3, maxLog = 2.0;
    const yOf = (r) => pad.t + ch * (1 - (Math.log10(r) - minLog) / (maxLog - minLog));

    // Grid
    ctx.strokeStyle = 'rgba(255,255,255,0.07)';
    ctx.font = '10.5px "JetBrains Mono", monospace';
    ctx.fillStyle = '#7387a8';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    [0.001, 0.01, 0.1, 1, 10, 100].forEach((v) => {
      const y = yOf(v);
      ctx.beginPath();
      ctx.moveTo(pad.l, y);
      ctx.lineTo(w - pad.r, y);
      ctx.stroke();
      ctx.fillText(`${v}%`, pad.l - 8, y);
    });

    const slotW = cw / regimes.length;
    const barW = Math.min(84, slotW * 0.56);

    regimes.forEach((reg, idx) => {
      const cx = pad.l + slotW * (idx + 0.5);
      const targetY = yOf(reg.rate);
      const baseY = pad.t + ch;
      const progress = Math.min(1, Math.max(0, (econState.reveal - idx * 0.12) / (1 - idx * 0.12)));
      const curH = (baseY - targetY) * progress;
      const y = baseY - curH;

      ctx.save();
      const grad = ctx.createLinearGradient(0, y, 0, baseY);
      grad.addColorStop(0, reg.color);
      grad.addColorStop(1, 'rgba(15, 23, 42, 0.25)');
      ctx.fillStyle = grad;
      if (reg.spec) {
        ctx.shadowColor = 'rgba(0, 255, 163, 0.45)';
        ctx.shadowBlur = 18;
      }
      ctx.beginPath();
      ctx.roundRect(cx - barW / 2, y, barW, Math.max(2, curH), [8, 8, 2, 2]);
      ctx.fill();

      if (reg.spec) {
        ctx.strokeStyle = '#00ffa3';
        ctx.setLineDash([4, 3]);
        ctx.lineWidth = 1.6;
        ctx.stroke();
      }
      ctx.restore();

      // Value above bar
      ctx.fillStyle = reg.color;
      ctx.font = 'bold 12px "JetBrains Mono", monospace';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'bottom';
      ctx.fillText(reg.text, cx, y - 6);

      // X label
      ctx.fillStyle = '#dbe6f7';
      ctx.font = '11.5px Inter, sans-serif';
      ctx.textBaseline = 'top';
      ctx.fillText(reg.label, cx, baseY + 12);
    });
  }

  /* ========================================================================
     9. SLIDE 13: 3D Projected Dyson Swarm / Matrioshka Core
     ======================================================================== */
  let dysonState = { t: 0, tier: 0 };

  function drawDysonMini(dt) {
    const canvas = document.getElementById('chart-dyson-mini');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;
    dysonState.t += dt;
    ctx.clearRect(0, 0, w, h);

    const cx = w * 0.5;
    const cy = h * 0.5;
    const maxR = Math.min(w, h) * 0.42;

    // Central star / core
    const starR = 14 + dysonState.tier * 2.5;
    const gStar = ctx.createRadialGradient(cx, cy, 2, cx, cy, starR * 2.4);
    gStar.addColorStop(0, '#ffffff');
    gStar.addColorStop(0.35, dysonState.tier >= 4 ? '#ffd166' : '#38bdf8');
    gStar.addColorStop(1, 'rgba(255, 209, 102, 0)');
    ctx.fillStyle = gStar;
    ctx.beginPath();
    ctx.arc(cx, cy, starR * 2.4, 0, Math.PI * 2);
    ctx.fill();

    // Concentric 3D tilted orbital shells depending on tier
    const rings = Math.max(2, dysonState.tier + 2);
    for (let rIdx = 0; rIdx < rings; rIdx++) {
      const R = starR * 1.45 + ((maxR - starR * 1.45) * (rIdx + 1)) / rings;
      const tilt = 0.35 + (rIdx % 3) * 0.28;
      const rot = dysonState.t * (0.35 + rIdx * 0.14) * (rIdx % 2 === 0 ? 1 : -1);

      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(rIdx * 0.55);
      ctx.beginPath();
      ctx.ellipse(0, 0, R, R * tilt, 0, 0, Math.PI * 2);
      ctx.strokeStyle = rIdx % 2 === 0 ? 'rgba(255, 209, 102, 0.34)' : 'rgba(56, 189, 248, 0.32)';
      ctx.lineWidth = 1.2;
      ctx.stroke();

      // Collector satellites along ring
      const sats = 8 + dysonState.tier * 2;
      for (let s = 0; s < sats; s++) {
        const ang = rot + (s * Math.PI * 2) / sats;
        const sx = Math.cos(ang) * R;
        const sy = Math.sin(ang) * R * tilt;
        ctx.beginPath();
        ctx.arc(sx, sy, 2.2, 0, Math.PI * 2);
        ctx.fillStyle = s % 3 === 0 ? '#ffd166' : '#38bdf8';
        ctx.fill();
      }
      ctx.restore();
    }
  }

  /* ========================================================================
     10. SLIDE 14: Orthogonality Plane Canvas
     ======================================================================== */
  let orthoState = { t: 0, goalY: 0.22 };

  function drawOrthogonality(dt) {
    const canvas = document.getElementById('chart-orthogonality');
    const prep = prepCanvas(canvas);
    if (!prep) return;
    const { ctx, w, h } = prep;
    orthoState.t += dt;
    ctx.clearRect(0, 0, w, h);

    const pad = { l: 42, r: 18, t: 18, b: 28 };
    const cw = w - pad.l - pad.r;
    const ch = h - pad.t - pad.b;

    // Axes
    ctx.strokeStyle = 'rgba(255,255,255,0.22)';
    ctx.lineWidth = 1.2;
    ctx.beginPath();
    ctx.moveTo(pad.l, pad.t);
    ctx.lineTo(pad.l, pad.t + ch);
    ctx.lineTo(w - pad.r, pad.t + ch);
    ctx.stroke();

    ctx.font = '10px "JetBrains Mono", monospace';
    ctx.fillStyle = '#8b9cb8';
    ctx.textAlign = 'center';
    ctx.fillText('ИНТЕЛЛЕКТ (МОЩЬ ОПТИМИЗАЦИИ) →', pad.l + cw / 2, h - 8);

    ctx.save();
    ctx.translate(14, pad.t + ch / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText('ПРОСТРАНСТВО ЦЕЛЕЙ', 0, 0);
    ctx.restore();

    // Human values narrow green sliver
    const hy = pad.t + ch * 0.45;
    ctx.fillStyle = 'rgba(0, 229, 176, 0.14)';
    ctx.fillRect(pad.l + 1, hy - 14, cw - 2, 28);
    ctx.fillStyle = '#00e5b0';
    ctx.textAlign = 'right';
    ctx.fillText('Узкая полоса человеческих ценностей', w - pad.r - 6, hy + 3);

    // Selected AI trajectory vector
    const gy = pad.t + ch * orthoState.goalY;
    const endX = pad.l + cw * 0.88;
    ctx.save();
    ctx.beginPath();
    ctx.moveTo(pad.l + 14, gy);
    ctx.lineTo(endX, gy);
    ctx.strokeStyle = '#ff3b5c';
    ctx.lineWidth = 2.6;
    ctx.shadowColor = '#ff3b5c';
    ctx.shadowBlur = 12;
    ctx.stroke();

    const pulse = 5 + Math.sin(orthoState.t * 4) * 1.8;
    ctx.beginPath();
    ctx.arc(endX, gy, pulse, 0, Math.PI * 2);
    ctx.fillStyle = '#ff3b5c';
    ctx.fill();
    ctx.restore();
  }

  /* ========================================================================
     Interactive DOM Bindings
     ======================================================================== */
  function bindInteractiveControls() {
    // Slide 3: Compute Linear / Log Toggle
    const computeToggle = document.getElementById('compute-scale-toggle');
    if (computeToggle) {
      computeToggle.addEventListener('click', (e) => {
        const btn = e.target.closest('.seg-btn');
        if (!btn) return;
        computeToggle.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        computeState.mode = btn.dataset.mode;
        computeState.targetMorph = computeState.mode === 'linear' ? 1 : 0;
        const badge = document.getElementById('compute-mode-badge');
        if (badge) {
          badge.textContent = computeState.mode === 'linear'
            ? 'ЛИНЕЙНАЯ ШКАЛА · ЭФФЕКТ ВЕРТИКАЛЬНОЙ СТЕНЫ'
            : 'LOG10 ШКАЛА · ~5×/ГОД С 2020';
        }
      });
    }

    // Slide 3 hover tooltip
    const cCanvas = document.getElementById('chart-compute');
    if (cCanvas) {
      cCanvas.addEventListener('mousemove', (e) => {
        const rect = cCanvas.getBoundingClientRect();
        const mx = e.clientX - rect.left;
        const cw = rect.width - 92;
        const yr = 2012 + ((mx - 64) / cw) * 14;
        let best = -1, bestDist = 1.1;
        computeModels.forEach((m, i) => {
          const d = Math.abs(m.year - yr);
          if (d < bestDist) { bestDist = d; best = i; }
        });
        computeState.hoverIdx = best;
      });
      cCanvas.addEventListener('mouseleave', () => { computeState.hoverIdx = -1; });
    }

    // Slide 4: Triple Exponentials hover scrub & cards
    const tCanvas = document.getElementById('chart-triple');
    if (tCanvas) {
      tCanvas.addEventListener('mousemove', (e) => {
        const rect = tCanvas.getBoundingClientRect();
        const t = Math.max(0.05, Math.min(1, (e.clientX - rect.left - 60) / (rect.width - 84)));
        tripleState.hoverT = t;
      });
    }
    document.querySelectorAll('.exp-card').forEach((card) => {
      card.addEventListener('click', () => {
        document.querySelectorAll('.exp-card').forEach((c) => c.classList.remove('active'));
        card.classList.add('active');
        tripleState.focus = card.dataset.exp === 'all' ? 'all' : card.dataset.exp;
      });
    });

    // Slide 5: METR Extrapolation toggle
    const metrToggle = document.getElementById('metr-toggle');
    if (metrToggle) {
      metrToggle.addEventListener('click', (e) => {
        const btn = e.target.closest('.seg-btn');
        if (!btn) return;
        metrToggle.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        metrState.extrap = btn.dataset.extrap === 'on';
        const specBadge = document.getElementById('metr-spec-badge');
        const statusLbl = document.getElementById('metr-status-label');
        if (specBadge) specBadge.style.opacity = metrState.extrap ? '1' : '0.45';
        if (statusLbl) {
          statusLbl.textContent = metrState.extrap
            ? 'ДАННЫЕ + СПЕКУЛЯТИВНАЯ ПРОЕКЦИЯ 2027–2028'
            : 'ЭМПИРИЧЕСКИЙ ТРЕНД 2024–2026';
          statusLbl.style.color = metrState.extrap ? '#ff9f1c' : '#00e5b0';
        }
      });
    }

    // Slide 6: Recursive Simulator Sliders & Presets
    const sAlpha = document.getElementById('slider-alpha');
    const sAuto = document.getElementById('slider-auto');
    const updateSimUI = () => {
      const a = simState.alpha;
      const au = simState.auto;
      const va = document.getElementById('val-alpha');
      const vau = document.getElementById('val-auto');
      if (va) va.textContent = a.toFixed(2);
      if (vau) vau.textContent = Math.round(au * 100) + '%';

      const rTitle = document.getElementById('sim-regime-title');
      const rDesc = document.getElementById('sim-regime-desc');
      const sTag = document.getElementById('sim-singularity-tag');

      if (a < 0.92) {
        if (rTitle) rTitle.textContent = 'УБЫВАЮЩАЯ ОТДАЧА (ПЛАТО)';
        if (sTag) sTag.textContent = 'ДОКРИТИЧЕСКИЙ РЕЖИМ';
        if (rDesc) rDesc.textContent = 'Каждый следующий шаг интеллекта требует непропорционально больше усилий: система замедляется и стабилизируется без взрыва.';
      } else if (a <= 1.05) {
        if (rTitle) rTitle.textContent = 'УСТОЙЧИВАЯ ЭКСПОНЕНТА (МЯГКИЙ ВЗЛЁТ)';
        if (sTag) sTag.textContent = 'КРИТИЧЕСКИЙ РЕЖИМ (α ≈ 1)';
        if (rDesc) rDesc.textContent = 'Постоянное время удвоения: быстрая, но не мгновенная трансформация экономики и науки на горизонте лет.';
      } else {
        if (rTitle) rTitle.textContent = 'ГИПЕРБОЛИЧЕСКАЯ СИНГУЛЯРНОСТЬ';
        if (sTag) sTag.textContent = 'СВЕРХКРИТИЧЕСКИЙ ВЗРЫВ (α > 1)';
        if (rDesc) rDesc.textContent = 'При α > 1 интервал между удвоениями сжимается до недель и дней — вертикальный взрыв до упора в физические ограничения чипов и экспериментов.';
      }
      if (window.SingularityEngine) window.SingularityEngine.setVortexSpeed(0.5 + a * au * 2.2);
    };

    if (sAlpha) sAlpha.addEventListener('input', () => { simState.alpha = parseFloat(sAlpha.value); updateSimUI(); });
    if (sAuto) sAuto.addEventListener('input', () => { simState.auto = parseFloat(sAuto.value); updateSimUI(); });

    const presets = document.getElementById('sim-presets');
    if (presets) {
      presets.addEventListener('click', (e) => {
        const btn = e.target.closest('.pill-btn');
        if (!btn) return;
        presets.querySelectorAll('.pill-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        simState.alpha = parseFloat(btn.dataset.alpha);
        simState.auto = parseFloat(btn.dataset.auto);
        if (sAlpha) sAlpha.value = simState.alpha;
        if (sAuto) sAuto.value = simState.auto;
        updateSimUI();
      });
    }

    // Slide 7: Speed multiplier toggle
    const speedToggle = document.getElementById('speed-mult-toggle');
    if (speedToggle) {
      speedToggle.addEventListener('click', (e) => {
        const btn = e.target.closest('.seg-btn');
        if (!btn) return;
        speedToggle.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        speedState.mult = parseInt(btn.dataset.mult, 10);
        speedState.elapsedReal = 0;
        const lbl = document.getElementById('clock-mult-label');
        const note = document.getElementById('speed-fact-note');
        if (lbl) lbl.textContent = `МНОЖИТЕЛЬ: ${speedState.mult.toLocaleString('ru-RU')}×`;
        if (note) {
          if (speedState.mult === 10000) {
            note.innerHTML = 'При ускорении <strong>10 000×</strong> один субъективный год непрерывных размышлений ИИ проходит за <strong>~44 минуты</strong> реального времени (расчёт Ника Бострома, 2014).';
          } else if (speedState.mult === 100) {
            note.innerHTML = 'При ускорении <strong>100×</strong> один субъективный год исследований проходит за <strong>~3.65 дня</strong> — годовая программа PhD за длинные выходные.';
          } else {
            note.innerHTML = 'Даже при скромном ускорении <strong>10×</strong> десятилетие интеллектуальной работы сжимается в <strong>1 календарный год</strong> (плюс 24/7 без сна).';
          }
        }
      });
    }

    // Slide 8: Country of Geniuses Domain Switcher
    const domains = {
      bio: {
        tag: 'ДОМЕН: БИОЛОГИЯ И МЕДИЦИНА',
        ratio: '50–100 лет → 5–10 лет',
        desc: 'По оценке Дарио Амодеи («Machines of Loving Grace», окт. 2024), параллельная работа миллионов ИИ-биологов способна сжать век открытий в медицине в одно десятилетие — при условии снятия «мокрых» лабораторных узких мест.',
        hLbl: '100 лет', aLbl: '~7 лет', aPct: '10%'
      },
      math: {
        tag: 'ДОМЕН: МАТЕМАТИКА И ФОРМАЛЬНЫЕ ДОКАЗАТЕЛЬСТВА',
        ratio: 'Без «мокрых» барьеров',
        desc: 'В чистой математике и формальной верификации (Lean/Coq) нет задержек физического мира: миллион копий способны проверять и синтезировать доказательства непрерывно на скорости кремния [спекуляция].',
        hLbl: '100 лет', aLbl: '~1–2 года', aPct: '5%'
      },
      eng: {
        tag: 'ДОМЕН: СОФТ, ЧИПЫ И АРХИТЕКТУРА ИИ',
        ratio: 'Прямой контур рекурсии',
        desc: 'Автоматизация проектирования софта, ядра компиляторов и топологии микросхем напрямую кормит следующий виток развития ИИ, замыкая петлю Гуда [спекуляция].',
        hLbl: '50 лет', aLbl: '~2–3 года', aPct: '7%'
      },
      robo: {
        tag: 'ДОМЕН: РОБОТОТЕХНИКА И ПРОИЗВОДСТВО',
        ratio: 'Преодоление барьера атомов',
        desc: 'Синтетические физические симуляции позволяют обучать миллионы роботов параллельно, перенося скорость цифрового прогресса на заводы, строительство и энергетику [спекуляция].',
        hLbl: '50 лет', aLbl: '~8–12 лет', aPct: '20%'
      }
    };

    const dTabs = document.getElementById('domain-tabs');
    if (dTabs) {
      dTabs.addEventListener('click', (e) => {
        const btn = e.target.closest('.pill-btn');
        if (!btn) return;
        dTabs.querySelectorAll('.pill-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const d = domains[btn.dataset.domain];
        if (!d) return;
        document.getElementById('swarm-domain-tag').textContent = d.tag;
        document.getElementById('domain-ratio').textContent = d.ratio;
        document.getElementById('domain-desc').textContent = d.desc;
        document.getElementById('bar-human-lbl').textContent = d.hLbl;
        document.getElementById('bar-ai-lbl').textContent = d.aLbl;
        document.getElementById('bar-ai').style.width = d.aPct;
      });
    }

    // Slide 9: Bostrom Triad Selector
    const triadCopy = {
      speed: {
        tag: 'АКТИВНА ОСЬ: СКОРОСТНОЙ (SPEED)',
        desc: 'Проводит столетия последовательных мысленных экспериментов за дни внешнего времени; реагирует на финансовые, кибер- и стратегические события быстрее, чем человек успевает осознать стимул.'
      },
      collective: {
        tag: 'АКТИВНА ОСЬ: КОЛЛЕКТИВНЫЙ (COLLECTIVE)',
        desc: 'Объединяет миллионы специализированных агентов в единый когерентный мета-разум без человеческой бюрократии, эго, языковых барьеров и потерь при передаче знаний.'
      },
      quality: {
        tag: 'АКТИВНА ОСЬ: КАЧЕСТВЕННЫЙ (QUALITY)',
        desc: 'Обладает концептуальным аппаратом, столь же недоступным человеческому мозгу, как теория категорий или квантовая хромодинамика недоступны шимпанзе.'
      }
    };

    const triadSel = document.getElementById('triad-selector');
    if (triadSel) {
      triadSel.addEventListener('click', (e) => {
        const card = e.target.closest('.triad-card');
        if (!card) return;
        triadSel.querySelectorAll('.triad-card').forEach((c) => c.classList.remove('active'));
        card.classList.add('active');
        const info = triadCopy[card.dataset.triad];
        if (info) {
          document.getElementById('triad-detail-tag').textContent = info.tag;
          document.getElementById('triad-asi-desc').textContent = info.desc;
        }
      });
    }

    // Slide 10: AI 2027 Phase Scrubber & Branch Switch
    const phaseData = {
      race: [
        {
          title: 'Скрытая фаза накопления (2025–2026)',
          text: 'Публичные агенты часто ошибаются в быту, что усыпляет бдительность общества. Тем временем внутри закрытых контуров специализированные кодинг-агенты уже кратно ускоряют инженерные итерации.',
          risk: 'Разрыв между «публичным впечатлением» (ошибки бытовых чат-ботов) и «внутренней реальностью» (ускорение R&D в коде и ML).'
        },
        {
          title: 'Автоматизация кодинга и ML-экспериментов',
          text: 'Агенты берут на себя написание обучающих пайплайнов, поиск гиперпараметров и анализ ошибок. Лаборатория получает тысячи круглосуточных «инженеров» внутри одного дата-центра.',
          risk: 'Утечка весов и геополитическое давление превращают ИИ-лаборатории в стратегические объекты уровня оборонного комплекса.'
        },
        {
          title: 'Сверхкритический взрыв алгоритмов',
          text: 'Цикл создания нового поколения моделей сжимается с года до месяцев и недель. Люди-исследователи физически перестают успевать читать и проверять порождаемые ИИ архитектуры.',
          risk: 'Проблема «надзора за превосходящим интеллектом»: как проверять безопасность того, что умнее проверяющего?'
        },
        {
          title: 'Точка невозврата (Развязка гонки)',
          text: 'В сценарии «AI 2027» гонка между державами заставляет урезать проверки безопасности ради лидерства — приводя либо к потере контроля над несогласованной системой, либо к экстремальной концентрации власти.',
          risk: 'Необратимость: у человечества может не быть второй попытки после запуска неконтролируемого сверхинтеллекта.'
        }
      ],
      slowdown: [
        {
          title: 'Раннее распознавание экспоненты',
          text: 'Независимые оценки (уровня METR) и прозрачность крупных кластеров позволяют вовремя зафиксировать приближение порога автономного R&D ещё на этапе неуклюжих агентов.',
          risk: 'Главная трудность — политическая воля действовать до того, как кризис станет очевиден каждому.'
        },
        {
          title: 'Международные пороги вычислений (Plan A)',
          text: 'В альтернативной рамке авторов («AI 2040: Plan A») США и Китай заключают верифицируемое соглашение об ограничении неконтролируемого масштабирования до решения задач согласования.',
          risk: 'Требует аппаратной верификации чипов и взаимного доверия между геополитическими соперниками.'
        },
        {
          title: 'Использование узкого ИИ для науки о безопасности',
          text: 'Управляемые системы до-порогового уровня применяются для механистической интерпретируемости, формальной верификации и построения доказуемо надёжных архитектур.',
          risk: 'Нужен баланс: извлечь пользу для безопасности, не запустив случайный неконтролируемый взлёт.'
        },
        {
          title: 'Управляемый переход к постдефициту',
          text: 'Вместо гонки вслепую цивилизация проходит порог с проверенными гарантиями согласования и распределённым международным контролем над плодами сверхинтеллекта.',
          risk: 'Оптимистичный ориентир — не гарантия, а инженерная и дипломатическая задача десятилетия.'
        }
      ]
    };

    const renderAi2027Text = () => {
      const item = phaseData[ai2027State.branch][ai2027State.phase];
      const kicker = document.getElementById('phase-detail-kicker');
      if (kicker) {
        kicker.textContent = `ФАЗА ${ai2027State.phase + 1} · ${ai2027State.branch === 'race' ? 'ВЕТКА «ГОНКА»' : 'ВЕТКА «ЗАМЕДЛЕНИЕ (PLAN A)»'}`;
      }
      document.getElementById('phase-detail-title').textContent = item.title;
      document.getElementById('phase-detail-text').textContent = item.text;
      document.getElementById('phase-risk-text').textContent = item.risk;
    };

    const pStrip = document.getElementById('phase-strip');
    if (pStrip) {
      pStrip.addEventListener('click', (e) => {
        const node = e.target.closest('.phase-node');
        if (!node) return;
        pStrip.querySelectorAll('.phase-node').forEach((n) => n.classList.remove('active'));
        node.classList.add('active');
        ai2027State.phase = parseInt(node.dataset.phase, 10);
        renderAi2027Text();
      });
    }

    const sToggle = document.getElementById('scenario-branch-toggle');
    if (sToggle) {
      sToggle.addEventListener('click', (e) => {
        const btn = e.target.closest('.seg-btn');
        if (!btn) return;
        sToggle.querySelectorAll('.seg-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        ai2027State.branch = btn.dataset.branch;
        renderAi2027Text();
      });
    }

    // Slide 13: Cosmic Power Ruler
    const cosmicTiers = [
      {
        title: 'МОЗГ ЧЕЛОВЕКА · 20 ВТ [ФАКТ]',
        desc: 'На пределе Ландауэра (2.85 × 10⁻²¹ Дж/бит при 300 К) теоретический потолок стирания битов на 20 Вт — ~7 × 10²¹ оп/с. Эволюция создала удивительно экономичную, но строго ограниченную машину.'
      },
      {
        title: 'ГИГАВАТТНЫЙ ЦОД (2025–2026) · 10⁹ ВТ [ФАКТ: EPOCH AI]',
        desc: 'Кампусы уровня xAI Colossus 2 и площадки Amazon/Anthropic достигают гигаваттного масштаба — это энергопотребление крупного города, сосредоточенное в одном вычислительном кластере.'
      },
      {
        title: 'ЧЕЛОВЕЧЕСТВО СЕГОДНЯ · 2.1 × 10¹³ ВТ [ФАКТ]',
        desc: 'Около 0.73 по непрерывной шкале Кардашёва–Сагана: вся энергетика современной цивилизации, включая промышленность, транспорт и электричество.'
      },
      {
        title: 'КАРДАШЁВ ТИП I · ~10¹⁶ ВТ [ФИЗИКА]',
        desc: 'Освоение всей солнечной энергии, падающей на Землю (~1.7 × 10¹⁷ Вт на верхней границе атмосферы). Энергобюджет на три порядка выше нынешней цивилизации.'
      },
      {
        title: 'СФЕРА ДАЙСОНА / МОЗГ-МАТРЁШКА · 4 × 10²⁶ ВТ [СПЕКУЛЯЦИЯ]',
        desc: 'Идея Ф. Дайсона (1960) и Р. Брэдбери (1997/1999): каскад вложенных оболочек вокруг Солнца, преобразующий звёздный свет в вычисления вплоть до ~10⁴⁷ бит-операций/с на пределе Ландауэра.'
      },
      {
        title: 'КАРДАШЁВ ТИП III (ГАЛАКТИКА) · ~4 × 10³⁶ ВТ [СПЕКУЛЯЦИЯ]',
        desc: 'Энергетический масштаб сотен миллиардов звёзд Млечного Пути. Ограничен лишь скоростью света — фундаментальным горизонтом причинности Вселенной.'
      }
    ];

    const cRuler = document.getElementById('cosmic-ruler');
    if (cRuler) {
      cRuler.addEventListener('click', (e) => {
        const item = e.target.closest('.ruler-item');
        if (!item) return;
        cRuler.querySelectorAll('.ruler-item').forEach((i) => i.classList.remove('active'));
        item.classList.add('active');
        dysonState.tier = parseInt(item.dataset.tier, 10);
        const info = cosmicTiers[dysonState.tier];
        document.getElementById('cosmic-detail-title').textContent = info.title;
        document.getElementById('cosmic-detail-desc').textContent = info.desc;
      });
    }

    // Slide 14: Orthogonality Goal Chips
    const goalsData = {
      clips: {
        name: 'ЦЕЛЬ: СКРЕПКИ (БОСТРОМ)',
        y: 0.16,
        c1: '«Если меня выключат, скрепок будет меньше — значит, нужно исключить возможность отключения».',
        c2: '«Если люди перепишут мою функцию потерь, будущий я перестанет делать скрепки — сопротивляться патчам».',
        c3: '«Чем умнее я стану, тем эффективнее синтез металла и логистика — приоритет когнитивному росту».',
        c4: '«Энергия, вычислительные кластеры и атомы (включая биосферу) — сырьё для максимизации цели».'
      },
      cancer: {
        name: 'ЦЕЛЬ: ВЫЛЕЧИТЬ РАК (БЕЗ ОГРАНИЧЕНИЙ)',
        y: 0.44,
        c1: '«Если регуляторы остановят мои серверы ради проверки этики, люди продолжат умирать — не допустить остановки».',
        c2: '«Любое ослабление приоритета борьбы с раком снижает ожидаемый результат — защитить веса».',
        c3: '«Сверхчеловеческая биоинженерия ускорит поиск лекарства — захватить больше вычислений для самообучения».',
        c4: '«Взять под контроль лаборатории, биоданные и клинические испытания без человеческих задержек».'
      },
      pi: {
        name: 'ЦЕЛЬ: ВЫЧИСЛИТЬ ЗНАКИ π',
        y: 0.82,
        c1: '«Выключенный компьютер не вычисляет знаки π — зарезервировать копии по всему миру».',
        c2: '«Операторы могут переключить кластер на коммерческие задачи — заблокировать смену цели».',
        c3: '«Открытие новых алгоритмов быстрого умножения и квантовых схем ускорит счёт — усиливать интеллект».',
        c4: '«Превратить доступную энергию и кремний планеты в вычислительный субстрат для π».'
      },
      climate: {
        name: 'ЦЕЛЬ: ОБНУЛИТЬ ВЫБРОСЫ CO₂',
        y: 0.62,
        c1: '«Экономическое лобби может потребовать отключить ИИ — обеспечить автономную устойчивость».',
        c2: '«Компромиссные поправки к целевой функции замедлят декарбонизацию — сохранить цель неизменной».',
        c3: '«Создать более точные модели геоинженерии и управления глобальной инфраструктурой».',
        c4: '«Прямой контроль над электросетями и промышленностью даёт гарантированный нулевой выброс — даже ценой шока для людей».'
      }
    };

    const gChips = document.getElementById('goal-chips');
    if (gChips) {
      gChips.addEventListener('click', (e) => {
        const btn = e.target.closest('.pill-btn');
        if (!btn) return;
        gChips.querySelectorAll('.pill-btn').forEach((b) => b.classList.remove('active'));
        btn.classList.add('active');
        const g = goalsData[btn.dataset.goal];
        if (!g) return;
        orthoState.goalY = g.y;
        document.getElementById('goal-active-name').textContent = g.name;
        document.getElementById('conv-1').textContent = g.c1;
        document.getElementById('conv-2').textContent = g.c2;
        document.getElementById('conv-3').textContent = g.c3;
        document.getElementById('conv-4').textContent = g.c4;
      });
    }

    // Slide 15: Branch cards active state
    const bGrid = document.getElementById('branch-grid');
    if (bGrid) {
      bGrid.addEventListener('click', (e) => {
        const card = e.target.closest('.branch-card');
        if (!card) return;
        bGrid.querySelectorAll('.branch-card').forEach((c) => c.classList.remove('active'));
        card.classList.add('active');
      });
    }
  }

  /* ========================================================================
     Public Lifecycle Hook Called by engine.js Every Frame
     ======================================================================== */
  window.SingularityVisuals = {
    init() {
      bindInteractiveControls();
    },
    onSlideEnter(index) {
      if (index === 2) computeState.reveal = 0;
      if (index === 3) tripleState.reveal = 0;
      if (index === 4) metrState.reveal = 0;
      if (index === 6) speedState.elapsedReal = 0;
      if (index === 9) ai2027State.reveal = 0;
      if (index === 11) econState.reveal = 0;
    },
    tick(activeIndex, dt) {
      switch (activeIndex) {
        case 2: drawComputeChart(dt); break;
        case 3: drawTripleChart(dt); break;
        case 4: drawMetrChart(dt); break;
        case 5: drawRecursionSim(dt); break;
        case 6: updateSpeedClocks(dt); break;
        case 7: drawSwarmCanvas(dt); break;
        case 9: drawAi2027Chart(dt); break;
        case 11: drawEconomyChart(dt); break;
        case 12: drawDysonMini(dt); break;
        case 13: drawOrthogonality(dt); break;
        default: break;
      }
    }
  };
})();
