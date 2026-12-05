/* ==========================================================================
   ВЗРЫВ ИНТЕЛЛЕКТА — Presentation Engine & Live Generative Singularity Canvas
   Navigation (Keyboard/Touch/Hash/Fullscreen/Overview), Sound Synth, 60fps BG
   ========================================================================== */

(function () {
  'use strict';

  const slides = Array.from(document.querySelectorAll('.slide'));
  const total = slides.length;
  let current = 0;
  let vortexSpeed = 2.0;

  // DOM refs
  const curNumEl = document.getElementById('cur-num');
  const totNumEl = document.getElementById('tot-num');
  const actLabelEl = document.getElementById('hud-act-label');
  const progressRail = document.getElementById('progress-rail');
  const btnPrev = document.getElementById('btn-prev');
  const btnNext = document.getElementById('btn-next');
  const btnFullscreen = document.getElementById('btn-fullscreen');
  const btnOverview = document.getElementById('btn-overview');
  const btnSources = document.getElementById('btn-sources');
  const btnSound = document.getElementById('btn-sound');
  const soundLabel = document.getElementById('sound-label');
  const modalOverview = document.getElementById('modal-overview');
  const modalSources = document.getElementById('modal-sources');
  const overviewGrid = document.getElementById('overview-grid');

  /* ========================================================================
     1. Subtle Procedural Web Audio Synthesizer (Muted by default)
     ======================================================================== */
  let audioCtx = null;
  let soundEnabled = false;

  function ensureAudio() {
    if (!audioCtx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (AC) audioCtx = new AC();
    }
    if (audioCtx && audioCtx.state === 'suspended') {
      audioCtx.resume().catch(() => {});
    }
  }

  function playTransitionChime(dir, act) {
    if (!soundEnabled) return;
    ensureAudio();
    if (!audioCtx) return;

    const now = audioCtx.currentTime;
    const osc = audioCtx.createOscillator();
    const osc2 = audioCtx.createOscillator();
    const gain = audioCtx.createGain();
    const filter = audioCtx.createBiquadFilter();

    const baseFreqs = [196, 220, 261.6, 293.7, 174.6];
    const base = baseFreqs[(act - 1) % baseFreqs.length] || 220;

    osc.type = 'sine';
    osc2.type = 'triangle';
    osc.frequency.setValueAtTime(dir >= 0 ? base : base * 1.25, now);
    osc.frequency.exponentialRampToValueAtTime(dir >= 0 ? base * 1.5 : base * 0.9, now + 0.24);
    osc2.frequency.setValueAtTime(base * 2, now);
    osc2.frequency.exponentialRampToValueAtTime(base * 2.5, now + 0.22);

    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(1400, now);
    filter.frequency.exponentialRampToValueAtTime(320, now + 0.35);

    gain.gain.setValueAtTime(0.0001, now);
    gain.gain.linearRampToValueAtTime(0.06, now + 0.03);
    gain.gain.exponentialRampToValueAtTime(0.0001, now + 0.36);

    osc.connect(filter);
    osc2.connect(filter);
    filter.connect(gain);
    gain.connect(audioCtx.destination);

    osc.start(now);
    osc2.start(now);
    osc.stop(now + 0.38);
    osc2.stop(now + 0.38);
  }

  function toggleSound() {
    soundEnabled = !soundEnabled;
    if (soundEnabled) {
      ensureAudio();
      playTransitionChime(1, parseInt(document.body.dataset.act || '1', 10));
    }
    btnSound.classList.toggle('active', soundEnabled);
    soundLabel.textContent = soundEnabled ? 'ЗВУК ON' : 'ЗВУК OFF';
  }

  /* ========================================================================
     2. Build Progress Segments & Overview Grid
     ======================================================================== */
  function buildNavUI() {
    totNumEl.textContent = String(total).padStart(2, '0');
    progressRail.innerHTML = '';
    overviewGrid.innerHTML = '';

    slides.forEach((slide, idx) => {
      const seg = document.createElement('div');
      seg.className = 'progress-seg';
      seg.title = `${String(idx + 1).padStart(2, '0')} · ${slide.dataset.title || ''}`;
      seg.addEventListener('click', () => goTo(idx));
      progressRail.appendChild(seg);

      const tile = document.createElement('div');
      tile.className = 'overview-tile';
      tile.innerHTML = `
        <div class="overview-num">${String(idx + 1).padStart(2, '0')}</div>
        <div class="overview-title">${slide.dataset.title || 'Слайд'}</div>
        <div class="overview-act">${slide.dataset.actName || ''}</div>
      `;
      tile.addEventListener('click', () => {
        closeModals();
        goTo(idx);
      });
      overviewGrid.appendChild(tile);
    });
  }

  /* ========================================================================
     3. Slide Transition State Machine
     ======================================================================== */
  let bgMode = 'horizon';
  let transitionPulse = 0;

  function goTo(targetIdx, opts = {}) {
    const idx = Math.max(0, Math.min(total - 1, targetIdx));
    const dir = idx >= current ? 1 : -1;

    if (idx !== current || opts.force) {
      const prevSlide = slides[current];
      const nextSlide = slides[idx];

      slides.forEach((s) => s.classList.remove('active', 'exit-left', 'exit-right'));
      if (prevSlide && prevSlide !== nextSlide) {
        prevSlide.classList.add(dir > 0 ? 'exit-left' : 'exit-right');
      }
      nextSlide.classList.add('active');

      current = idx;
      const act = nextSlide.dataset.act || '1';
      document.body.dataset.act = act;
      actLabelEl.textContent = nextSlide.dataset.actName || '';
      bgMode = nextSlide.dataset.bg || 'grid';
      transitionPulse = 1.0;

      if (!opts.silent) {
        playTransitionChime(dir, parseInt(act, 10));
      }

      if (window.SingularityVisuals) {
        window.SingularityVisuals.onSlideEnter(current);
      }
    }

    // Update HUD counters & rail
    curNumEl.textContent = String(current + 1).padStart(2, '0');
    btnPrev.disabled = current === 0;
    btnNext.disabled = current === total - 1;

    Array.from(progressRail.children).forEach((seg, i) => {
      seg.classList.toggle('current', i === current);
      seg.classList.toggle('passed', i < current);
    });
    Array.from(overviewGrid.children).forEach((tile, i) => {
      tile.classList.toggle('current', i === current);
    });

    if (!opts.skipHash) {
      const hash = `#${current + 1}`;
      if (window.location.hash !== hash) {
        history.replaceState(null, '', hash);
      }
    }
  }

  function next() { if (current < total - 1) goTo(current + 1); }
  function prev() { if (current > 0) goTo(current - 1); }

  /* ========================================================================
     4. Modals & Fullscreen
     ======================================================================== */
  function openModal(el) {
    closeModals();
    el.classList.add('open');
    el.setAttribute('aria-hidden', 'false');
  }

  function closeModals() {
    [modalOverview, modalSources].forEach((m) => {
      m.classList.remove('open');
      m.setAttribute('aria-hidden', 'true');
    });
  }

  function isModalOpen() {
    return modalOverview.classList.contains('open') || modalSources.classList.contains('open');
  }

  function toggleFullscreen() {
    if (!document.fullscreenElement) {
      document.documentElement.requestFullscreen?.().catch(() => {});
    } else {
      document.exitFullscreen?.().catch(() => {});
    }
  }

  document.addEventListener('fullscreenchange', () => {
    btnFullscreen.classList.toggle('active', Boolean(document.fullscreenElement));
  });

  /* ========================================================================
     5. Keyboard, Click, Touch, and Wheel Controls
     ======================================================================== */
  document.addEventListener('keydown', (e) => {
    if (e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA')) return;

    if (e.key === 'Escape') {
      if (isModalOpen()) { closeModals(); e.preventDefault(); }
      return;
    }

    if (isModalOpen()) return;

    switch (e.key) {
      case 'ArrowRight':
      case 'PageDown':
      case ' ':
      case 'Enter':
        e.preventDefault();
        next();
        break;
      case 'ArrowLeft':
      case 'PageUp':
      case 'Backspace':
        e.preventDefault();
        prev();
        break;
      case 'Home':
        e.preventDefault();
        goTo(0);
        break;
      case 'End':
        e.preventDefault();
        goTo(total - 1);
        break;
      case 'f':
      case 'F':
      case 'а':
      case 'А':
        e.preventDefault();
        toggleFullscreen();
        break;
      case 'g':
      case 'G':
      case 'o':
      case 'O':
      case 'п':
      case 'П':
        e.preventDefault();
        openModal(modalOverview);
        break;
      case 'i':
      case 'I':
      case 'ш':
      case 'Ш':
        e.preventDefault();
        openModal(modalSources);
        break;
      case 's':
      case 'S':
      case 'ы':
      case 'Ы':
        e.preventDefault();
        toggleSound();
        break;
      case 'h':
      case 'H':
      case 'р':
      case 'Р':
        e.preventDefault();
        document.body.classList.toggle('hud-hidden');
        break;
      default:
        if (/^[1-9]$/.test(e.key)) {
          goTo(parseInt(e.key, 10) - 1);
        }
        break;
    }
  });

  btnPrev.addEventListener('click', prev);
  btnNext.addEventListener('click', next);
  btnFullscreen.addEventListener('click', toggleFullscreen);
  btnOverview.addEventListener('click', () => openModal(modalOverview));
  btnSources.addEventListener('click', () => openModal(modalSources));
  btnSound.addEventListener('click', toggleSound);

  document.getElementById('close-overview')?.addEventListener('click', closeModals);
  document.getElementById('close-sources')?.addEventListener('click', closeModals);
  document.getElementById('btn-start-deck')?.addEventListener('click', next);
  document.getElementById('btn-finale-sources')?.addEventListener('click', () => openModal(modalSources));
  document.getElementById('btn-restart')?.addEventListener('click', () => goTo(0));

  [modalOverview, modalSources].forEach((m) => {
    m.addEventListener('click', (e) => {
      if (e.target === m) closeModals();
    });
  });

  // Touch swipe navigation
  let touchStartX = 0;
  let touchStartY = 0;
  document.addEventListener('touchstart', (e) => {
    touchStartX = e.touches[0].clientX;
    touchStartY = e.touches[0].clientY;
  }, { passive: true });
  document.addEventListener('touchend', (e) => {
    if (isModalOpen()) return;
    const dx = e.changedTouches[0].clientX - touchStartX;
    const dy = e.changedTouches[0].clientY - touchStartY;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.4) {
      if (dx < 0) next();
      else prev();
    }
  }, { passive: true });

  // Hash navigation
  window.addEventListener('hashchange', () => {
    const n = parseInt(window.location.hash.replace('#', ''), 10);
    if (!Number.isNaN(n) && n >= 1 && n <= total) {
      goTo(n - 1, { skipHash: true });
    }
  });

  /* ========================================================================
     6. Persistent 60fps Generative Background Simulation (bg-canvas)
     ======================================================================== */
  const bgCanvas = document.getElementById('bg-canvas');
  const bgCtx = bgCanvas.getContext('2d');
  let bw = window.innerWidth;
  let bh = window.innerHeight;
  let mouseX = 0.5;
  let mouseY = 0.5;
  let smoothMX = 0.5;
  let smoothMY = 0.5;

  function resizeBg() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    bw = window.innerWidth;
    bh = window.innerHeight;
    bgCanvas.width = Math.round(bw * dpr);
    bgCanvas.height = Math.round(bh * dpr);
    bgCtx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  window.addEventListener('resize', resizeBg);
  window.addEventListener('mousemove', (e) => {
    mouseX = e.clientX / Math.max(1, bw);
    mouseY = e.clientY / Math.max(1, bh);
  }, { passive: true });

  // Ambient star & particle pool
  const P_COUNT = 160;
  const particles = Array.from({ length: P_COUNT }, (_, i) => ({
    angle: Math.random() * Math.PI * 2,
    radius: 0.08 + Math.random() * 0.58,
    speed: 0.12 + Math.random() * 0.45,
    size: 0.8 + Math.random() * 2.1,
    x: Math.random(),
    y: Math.random(),
    z: 0.2 + Math.random() * 0.8,
    hueShift: (i % 3)
  }));

  function getActPalette() {
    const act = document.body.dataset.act || '1';
    switch (act) {
      case '2': return { c1: [255, 184, 0], c2: [255, 42, 109] };
      case '3': return { c1: [168, 85, 247], c2: [0, 255, 163] };
      case '4': return { c1: [255, 209, 102], c2: [56, 189, 248] };
      case '5': return { c1: [255, 59, 92], c2: [0, 229, 176] };
      default:  return { c1: [0, 240, 255], c2: [59, 130, 246] };
    }
  }

  let simTime = 0;

  function renderBackground(dt) {
    simTime += dt;
    transitionPulse = Math.max(0, transitionPulse - dt * 1.6);
    smoothMX += (mouseX - smoothMX) * Math.min(1, dt * 4);
    smoothMY += (mouseY - smoothMY) * Math.min(1, dt * 4);

    const { c1, c2 } = getActPalette();
    const px = (smoothMX - 0.5) * 46;
    const py = (smoothMY - 0.5) * 34;

    // Deep space clear with subtle trail persistence
    bgCtx.fillStyle = '#04060b';
    bgCtx.fillRect(0, 0, bw, bh);

    // Atmospheric nebula glow
    const cx = bw * 0.5 + px * 0.6;
    const cy = bh * 0.48 + py * 0.6;
    const glowR = Math.max(bw, bh) * (0.48 + transitionPulse * 0.08);
    const g1 = bgCtx.createRadialGradient(cx, cy, 10, cx, cy, glowR);
    g1.addColorStop(0, `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, ${0.14 + transitionPulse * 0.08})`);
    g1.addColorStop(0.45, `rgba(${c2[0]}, ${c2[1]}, ${c2[2]}, 0.05)`);
    g1.addColorStop(1, 'rgba(4, 6, 11, 0)');
    bgCtx.fillStyle = g1;
    bgCtx.fillRect(0, 0, bw, bh);

    // Subtle precision coordinate grid on empirical / bifurcation modes
    if (bgMode === 'grid' || bgMode === 'bifurcation') {
      const step = 64;
      bgCtx.strokeStyle = `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, 0.045)`;
      bgCtx.lineWidth = 1;
      const ox = ((px * 0.4) % step + step) % step;
      const oy = ((py * 0.4) % step + step) % step;
      bgCtx.beginPath();
      for (let x = ox; x < bw; x += step) {
        bgCtx.moveTo(x, 0);
        bgCtx.lineTo(x, bh);
      }
      for (let y = oy; y < bh; y += step) {
        bgCtx.moveTo(0, y);
        bgCtx.lineTo(bw, y);
      }
      bgCtx.stroke();
    }

    // Mode-specific centerpiece geometry
    if (bgMode === 'horizon' || bgMode === 'finale') {
      const minDim = Math.min(bw, bh);
      const coreR = minDim * (bgMode === 'horizon' ? 0.19 : 0.22);

      // Relativistic accretion disk rings
      for (let r = 0; r < 5; r++) {
        const rr = coreR * (1.15 + r * 0.32);
        bgCtx.save();
        bgCtx.translate(cx, cy);
        bgCtx.rotate(simTime * (0.08 + r * 0.03) * (r % 2 === 0 ? 1 : -1) + r * 0.4);
        bgCtx.beginPath();
        bgCtx.ellipse(0, 0, rr * 1.42, rr * 0.44, 0, 0, Math.PI * 2);
        const col = r % 2 === 0 ? c1 : c2;
        bgCtx.strokeStyle = `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${0.22 - r * 0.032})`;
        bgCtx.lineWidth = r === 0 ? 2 : 1.1;
        bgCtx.stroke();
        bgCtx.restore();
      }

      // Event horizon dark core with glowing photon ring
      const photonGrad = bgCtx.createRadialGradient(cx, cy, coreR * 0.65, cx, cy, coreR * 1.25);
      photonGrad.addColorStop(0, 'rgba(2, 4, 8, 0.92)');
      photonGrad.addColorStop(0.68, 'rgba(2, 4, 8, 0.85)');
      photonGrad.addColorStop(0.84, `rgba(${c1[0]}, ${c1[1]}, ${c1[2]}, 0.34)`);
      photonGrad.addColorStop(1, 'rgba(4, 6, 11, 0)');
      bgCtx.fillStyle = photonGrad;
      bgCtx.beginPath();
      bgCtx.arc(cx, cy, coreR * 1.25, 0, Math.PI * 2);
      bgCtx.fill();

      // Orbiting luminous accretion particles
      particles.forEach((p) => {
        p.angle += dt * (p.speed * 0.75 + 0.12 / Math.max(0.12, p.radius));
        const rx = cx + Math.cos(p.angle) * minDim * p.radius * 1.15;
        const ry = cy + Math.sin(p.angle) * minDim * p.radius * 0.42;
        const col = p.hueShift === 0 ? c1 : (p.hueShift === 1 ? c2 : [255, 255, 255]);
        bgCtx.beginPath();
        bgCtx.arc(rx, ry, p.size, 0, Math.PI * 2);
        bgCtx.fillStyle = `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${0.28 + p.z * 0.48})`;
        bgCtx.fill();
      });
    } else if (bgMode === 'vortex') {
      const minDim = Math.min(bw, bh);
      particles.forEach((p) => {
        p.angle += dt * p.speed * vortexSpeed;
        p.radius -= dt * 0.045 * vortexSpeed;
        if (p.radius < 0.04) p.radius = 0.62;
        const rx = cx + Math.cos(p.angle) * minDim * p.radius * 1.1;
        const ry = cy + Math.sin(p.angle) * minDim * p.radius * 0.85;
        const col = p.hueShift === 0 ? c1 : c2;
        bgCtx.beginPath();
        bgCtx.arc(rx, ry, p.size * 1.15, 0, Math.PI * 2);
        bgCtx.fillStyle = `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${0.25 + (1 - p.radius) * 0.5})`;
        bgCtx.fill();
      });
    } else if (bgMode === 'streams') {
      particles.forEach((p) => {
        p.x += dt * (0.14 + p.speed * 0.45);
        if (p.x > 1.05) { p.x = -0.05; p.y = Math.random(); }
        const sx = p.x * bw;
        const sy = p.y * bh + py * p.z * 0.4;
        const len = 24 + p.speed * 64;
        const col = p.hueShift === 0 ? c1 : c2;
        const lg = bgCtx.createLinearGradient(sx - len, sy, sx, sy);
        lg.addColorStop(0, `rgba(${col[0]}, ${col[1]}, ${col[2]}, 0)`);
        lg.addColorStop(1, `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${0.35 * p.z})`);
        bgCtx.strokeStyle = lg;
        bgCtx.lineWidth = p.size * 0.9;
        bgCtx.beginPath();
        bgCtx.moveTo(sx - len, sy);
        bgCtx.lineTo(sx, sy);
        bgCtx.stroke();
      });
    } else if (bgMode === 'dyson') {
      const minDim = Math.min(bw, bh);
      for (let i = 0; i < 6; i++) {
        const rr = minDim * (0.18 + i * 0.085);
        bgCtx.save();
        bgCtx.translate(cx, cy);
        bgCtx.rotate(simTime * 0.06 * (i % 2 === 0 ? 1 : -1) + i * 0.7);
        bgCtx.beginPath();
        bgCtx.ellipse(0, 0, rr, rr * 0.36, 0, 0, Math.PI * 2);
        bgCtx.strokeStyle = `rgba(255, 209, 102, ${0.14 - i * 0.015})`;
        bgCtx.lineWidth = 1;
        bgCtx.stroke();
        bgCtx.restore();
      }
      particles.forEach((p) => {
        p.angle += dt * p.speed * 0.25;
        const rx = cx + Math.cos(p.angle) * minDim * p.radius * 1.2;
        const ry = cy + Math.sin(p.angle) * minDim * p.radius * 0.7;
        bgCtx.beginPath();
        bgCtx.arc(rx, ry, p.size * 0.9, 0, Math.PI * 2);
        bgCtx.fillStyle = `rgba(255, 224, 140, ${0.22 + p.z * 0.35})`;
        bgCtx.fill();
      });
    } else {
      // Gentle starfield / nebula drift
      particles.forEach((p) => {
        p.y -= dt * 0.012 * p.z;
        if (p.y < -0.02) p.y = 1.02;
        const sx = p.x * bw + px * p.z * 0.5;
        const sy = p.y * bh + py * p.z * 0.5;
        const col = p.hueShift === 0 ? c1 : (p.hueShift === 1 ? c2 : [220, 232, 255]);
        bgCtx.beginPath();
        bgCtx.arc(sx, sy, p.size * 0.9, 0, Math.PI * 2);
        bgCtx.fillStyle = `rgba(${col[0]}, ${col[1]}, ${col[2]}, ${0.16 + p.z * 0.34})`;
        bgCtx.fill();
      });
    }
  }

  /* ========================================================================
     7. Unified Animation Loop & Boot
     ======================================================================== */
  let lastTime = performance.now();

  function frame(now) {
    const dt = Math.min(0.05, Math.max(0.001, (now - lastTime) / 1000));
    lastTime = now;

    renderBackground(dt);
    if (window.SingularityVisuals) {
      window.SingularityVisuals.tick(current, dt);
    }

    requestAnimationFrame(frame);
  }

  window.SingularityEngine = {
    goTo,
    next,
    prev,
    setVortexSpeed(v) { vortexSpeed = v; }
  };

  resizeBg();
  buildNavUI();
  if (window.SingularityVisuals) {
    window.SingularityVisuals.init();
  }

  // Initial slide from URL hash
  const initHash = parseInt(window.location.hash.replace('#', ''), 10);
  const startIdx = (!Number.isNaN(initHash) && initHash >= 1 && initHash <= total) ? initHash - 1 : 0;
  goTo(startIdx, { force: true, silent: true, skipHash: true });

  requestAnimationFrame(frame);
})();
