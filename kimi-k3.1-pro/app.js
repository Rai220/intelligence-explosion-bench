(() => {
  'use strict';

  const slides = [...document.querySelectorAll('.slide')];
  const progress = document.querySelector('#progress-fill');
  const currentLabel = document.querySelector('#current-slide');
  const totalLabel = document.querySelector('#total-slides');
  const slideName = document.querySelector('#slide-name');
  const previousButton = document.querySelector('#prev');
  const nextButton = document.querySelector('#next');
  const overviewDialog = document.querySelector('#overview-dialog');
  const helpDialog = document.querySelector('#help-dialog');
  const overviewGrid = document.querySelector('#overview-grid');
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let current = -1;
  let touchStart = null;

  totalLabel.textContent = String(slides.length).padStart(2, '0');

  slides.forEach((slide, index) => {
    const button = document.createElement('button');
    button.className = 'overview-item';
    button.innerHTML = `<span>${String(index + 1).padStart(2, '0')}</span><b>${slide.dataset.title}</b>`;
    button.addEventListener('click', () => {
      overviewDialog.close();
      showSlide(index);
    });
    overviewGrid.append(button);
  });

  const overviewItems = [...overviewGrid.children];

  function showSlide(index, updateHash = true) {
    const next = Math.max(0, Math.min(index, slides.length - 1));
    if (next === current && slides[next].classList.contains('is-active')) return;

    slides.forEach((slide, i) => {
      slide.classList.toggle('is-active', i === next);
      slide.classList.toggle('was-before', i < next);
      slide.setAttribute('aria-hidden', String(i !== next));
      slide.inert = i !== next;
    });

    current = next;
    const number = String(current + 1).padStart(2, '0');
    currentLabel.textContent = number;
    slideName.textContent = slides[current].dataset.title;
    progress.style.width = `${((current + 1) / slides.length) * 100}%`;
    previousButton.disabled = current === 0;
    nextButton.disabled = current === slides.length - 1;
    overviewItems.forEach((item, i) => item.classList.toggle('current', i === current));
    document.title = `${number} · ${slides[current].dataset.title} — Взрыв интеллекта`;
    document.documentElement.style.setProperty('--accent', getComputedStyle(slides[current]).getPropertyValue('--accent').trim());

    if (updateHash) history.replaceState(null, '', `#${number}`);
  }

  function changeSlide(delta) {
    showSlide(current + delta);
  }

  function toggleFullscreen() {
    if (document.fullscreenElement) {
      document.exitFullscreen?.();
    } else {
      document.documentElement.requestFullscreen?.().catch(() => {});
    }
  }

  previousButton.addEventListener('click', () => changeSlide(-1));
  nextButton.addEventListener('click', () => changeSlide(1));
  document.querySelector('#home').addEventListener('click', () => showSlide(0));
  document.querySelector('#restart').addEventListener('click', () => showSlide(0));
  document.querySelector('#fullscreen').addEventListener('click', toggleFullscreen);
  document.querySelector('#overview-button').addEventListener('click', () => overviewDialog.showModal());
  document.querySelector('#help-button').addEventListener('click', () => helpDialog.showModal());

  document.querySelectorAll('.dialog-close').forEach(button => {
    button.addEventListener('click', () => button.closest('dialog').close());
  });

  document.querySelectorAll('dialog').forEach(dialog => {
    dialog.addEventListener('click', event => {
      const box = dialog.getBoundingClientRect();
      const outside = event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom;
      if (outside) dialog.close();
    });
  });

  document.addEventListener('keydown', event => {
    if (overviewDialog.open || helpDialog.open || event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.target.closest('input, textarea, select')) return;

    const key = event.key.toLowerCase();
    if (key === 'arrowright' || key === 'arrowdown' || key === 'pagedown' || (key === ' ' && !event.target.closest('button, a'))) {
      event.preventDefault();
      changeSlide(1);
    } else if (key === 'arrowleft' || key === 'arrowup' || key === 'pageup') {
      event.preventDefault();
      changeSlide(-1);
    } else if (key === 'home') {
      event.preventDefault();
      showSlide(0);
    } else if (key === 'end') {
      event.preventDefault();
      showSlide(slides.length - 1);
    } else if (key === 'f') {
      event.preventDefault();
      toggleFullscreen();
    } else if (key === 'o') {
      event.preventDefault();
      overviewDialog.showModal();
    } else if (key === '?') {
      event.preventDefault();
      helpDialog.showModal();
    }
  });

  document.addEventListener('touchstart', event => {
    if (event.touches.length !== 1 || event.target.closest('input, button, a, dialog')) return;
    touchStart = { x: event.touches[0].clientX, y: event.touches[0].clientY };
  }, { passive: true });

  document.addEventListener('touchend', event => {
    if (!touchStart || !event.changedTouches.length) return;
    const dx = event.changedTouches[0].clientX - touchStart.x;
    const dy = event.changedTouches[0].clientY - touchStart.y;
    touchStart = null;
    if (Math.abs(dx) > 55 && Math.abs(dx) > Math.abs(dy) * 1.4) changeSlide(dx < 0 ? 1 : -1);
  }, { passive: true });

  document.addEventListener('fullscreenchange', () => {
    document.querySelector('#fullscreen').classList.toggle('active', Boolean(document.fullscreenElement));
  });

  const priceBars = document.querySelector('.price-bars');
  for (let i = 0; i < 72; i += 1) {
    const bar = document.createElement('i');
    const height = 5 + 95 * Math.pow(1 - i / 71, 4);
    bar.style.height = `${height}%`;
    bar.style.animationDelay = `${i * 12}ms`;
    priceBars.append(bar);
  }

  const scenarios = {
    plateau: {
      code: 'СЦЕНАРИЙ 01',
      name: 'РАННЕЕ ПЛАТО',
      description: 'Тренды ломаются: данные, энергия или качество проверки ограничивают рост. ИИ остаётся мощным инструментом, но не запускает самоподдерживающийся разгон.',
      path: 'M35 215 C190 200 290 150 390 130 S530 125 630 122',
      assumptions: ['ТРЕНДЫ ЗАМЕДЛЯЮТСЯ', 'УЗКИЕ ПРИМЕНЕНИЯ', 'ЛЮДИ УСПЕВАЮТ АДАПТИРОВАТЬСЯ']
    },
    fast: {
      code: 'СЦЕНАРИЙ 02',
      name: 'БЫСТРЫЙ РАЗГОН',
      description: 'Возможности растут по экспоненте, но внедрение остаётся медленнее: месяцы автоматических исследований, годы социальных изменений.',
      path: 'M35 215 C220 208 350 175 450 120 S565 50 630 28',
      assumptions: ['АЛГОРИТМЫ УЛУЧШАЮТСЯ', 'ИНФРАСТРУКТУРА УСПЕВАЕТ', 'ЛЮДИ АДАПТИРУЮТСЯ МЕДЛЕННЕЕ']
    },
    uneven: {
      code: 'СЦЕНАРИЙ 03',
      name: 'НЕРАВНОМЕРНЫЕ РЫВКИ',
      description: 'Узкие области совершают скачки, а соседние стоят на месте. Проверяемый код ускоряется быстрее биологии; цифровой мир — быстрее физического.',
      path: 'M35 215 L170 205 L185 155 L305 150 L330 90 L455 85 L475 42 L630 35',
      assumptions: ['НЕРАВНАЯ ПРОВЕРЯЕМОСТЬ', 'РАЗНЫЕ ОГРАНИЧЕНИЯ', 'ЛОКАЛЬНЫЕ ВЗРЫВЫ']
    },
    explosion: {
      code: 'СЦЕНАРИЙ 04',
      name: 'РЕКУРСИВНЫЙ ВЗРЫВ',
      description: 'Исследовательская петля сокращает собственный цикл. Возможности ускоряются быстрее процедур проверки и общественного выбора. Это крайняя гипотеза, не базовый факт.',
      path: 'M35 215 C280 214 430 211 505 195 C570 180 585 100 601 55 S616 20 630 5',
      assumptions: ['ПЕТЛЯ ЗАМЫКАЕТСЯ', 'ЦИКЛ СОКРАЩАЕТСЯ', 'КОНТРОЛЬ НЕ УСПЕВАЕТ']
    }
  };

  const scenarioButtons = [...document.querySelectorAll('[data-scenario]')];
  scenarioButtons.forEach(button => {
    button.setAttribute('aria-pressed', String(button.classList.contains('selected')));
    button.addEventListener('click', () => {
      const scenario = scenarios[button.dataset.scenario];
      scenarioButtons.forEach(item => {
        const selected = item === button;
        item.classList.toggle('selected', selected);
        item.setAttribute('aria-pressed', String(selected));
      });
      document.querySelector('#scenario-code').textContent = scenario.code;
      document.querySelector('#scenario-name').textContent = scenario.name;
      document.querySelector('#scenario-description').textContent = scenario.description;
      document.querySelector('#scenario-path').setAttribute('d', scenario.path);
      document.querySelector('#scenario-assumptions').innerHTML = scenario.assumptions.map(item => `<span>${item}</span>`).join('');
    });
  });

  const reliabilityP = document.querySelector('#reliability-p');
  const reliabilityN = document.querySelector('#reliability-n');

  function updateReliability() {
    const p = Number(reliabilityP.value);
    const n = Number(reliabilityN.value);
    const result = Math.pow(p / 100, n) * 100;
    document.querySelector('#p-output').textContent = `${p.toFixed(1).replace('.0', '')}%`;
    document.querySelector('#n-output').textContent = n;
    document.querySelector('#reliability-result').textContent = `${result < 0.1 ? result.toFixed(2) : result.toFixed(1)}%`;
    document.querySelector('#reliability-bar').style.width = `${result}%`;
  }

  reliabilityP.addEventListener('input', updateReliability);
  reliabilityN.addEventListener('input', updateReliability);
  document.querySelectorAll('.calc-presets button').forEach(button => {
    button.addEventListener('click', () => {
      reliabilityP.value = button.dataset.p;
      reliabilityN.value = button.dataset.n;
      updateReliability();
    });
  });
  updateReliability();

  const canvas = document.querySelector('#field');
  const context = canvas.getContext('2d');
  const pointer = { x: -1000, y: -1000 };
  let particles = [];
  let animationFrame = 0;
  let width = 0;
  let height = 0;
  let pixelRatio = 1;

  function resizeField() {
    pixelRatio = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = width * pixelRatio;
    canvas.height = height * pixelRatio;
    canvas.style.width = `${width}px`;
    canvas.style.height = `${height}px`;
    context.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    const count = width < 700 ? 34 : Math.min(82, Math.floor(width / 17));
    particles = Array.from({ length: count }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - .5) * .12,
      vy: (Math.random() - .5) * .12,
      radius: Math.random() * 1.2 + .25
    }));
  }

  function drawField() {
    context.clearRect(0, 0, width, height);
    const accent = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() || '#d7ff3f';
    context.fillStyle = accent;
    context.strokeStyle = accent;

    particles.forEach((particle, index) => {
      particle.x += particle.vx;
      particle.y += particle.vy;
      if (particle.x < -10) particle.x = width + 10;
      if (particle.x > width + 10) particle.x = -10;
      if (particle.y < -10) particle.y = height + 10;
      if (particle.y > height + 10) particle.y = -10;

      context.globalAlpha = .24;
      context.beginPath();
      context.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
      context.fill();

      for (let j = index + 1; j < particles.length; j += 1) {
        const other = particles[j];
        const dx = particle.x - other.x;
        const dy = particle.y - other.y;
        const distance = Math.hypot(dx, dy);
        if (distance < 115) {
          context.globalAlpha = (1 - distance / 115) * .055;
          context.lineWidth = .6;
          context.beginPath();
          context.moveTo(particle.x, particle.y);
          context.lineTo(other.x, other.y);
          context.stroke();
        }
      }

      const pdx = particle.x - pointer.x;
      const pdy = particle.y - pointer.y;
      const pointerDistance = Math.hypot(pdx, pdy);
      if (pointerDistance < 170) {
        context.globalAlpha = (1 - pointerDistance / 170) * .18;
        context.beginPath();
        context.moveTo(particle.x, particle.y);
        context.lineTo(pointer.x, pointer.y);
        context.stroke();
      }
    });
    context.globalAlpha = 1;
    animationFrame = requestAnimationFrame(drawField);
  }

  window.addEventListener('pointermove', event => {
    pointer.x = event.clientX;
    pointer.y = event.clientY;
  }, { passive: true });
  window.addEventListener('pointerleave', () => {
    pointer.x = -1000;
    pointer.y = -1000;
  });
  window.addEventListener('resize', resizeField);
  window.addEventListener('hashchange', () => {
    const match = location.hash.match(/^#(\d{1,2})$/);
    if (match) showSlide(Number(match[1]) - 1, false);
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) cancelAnimationFrame(animationFrame);
    else if (!reduceMotion.matches) drawField();
  });

  const initialMatch = location.hash.match(/^#(\d{1,2})$/);
  const initial = initialMatch ? Number(initialMatch[1]) - 1 : 0;
  showSlide(Number.isFinite(initial) ? initial : 0, false);
  if (!reduceMotion.matches) {
    resizeField();
    drawField();
  }
})();
