'use strict';

const slides = [...document.querySelectorAll('.slide')];
const dialog = document.querySelector('#atlas-menu');
const contents = document.querySelector('#contents');
const references = document.querySelector('#references');
const progress = document.querySelector('#progress');
const pad = n => String(n).padStart(2, '0');
const fmt = (n, digits = 1) => n.toLocaleString('ru-RU', { maximumFractionDigits: digits });
const svgNS = 'http://www.w3.org/2000/svg';
let current = -1;
let gain = 1.3;

function svgElement(name, attrs, text = '') {
  const element = document.createElementNS(svgNS, name);
  for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, value);
  if (text) element.textContent = text;
  return element;
}
function line(parent, x1, y1, x2, y2, attributes = {}) {
  parent.append(svgElement('line', { x1, y1, x2, y2, stroke: 'var(--rule)', ...attributes }));
}
function label(parent, x, y, value, attributes = {}) {
  parent.append(svgElement('text', { x, y, fill: 'var(--muted)', 'font-family': 'var(--mono)', 'font-size': 14, ...attributes }, value));
}
function path(parent, d, attributes = {}) {
  parent.append(svgElement('path', { d, fill: 'none', ...attributes }));
}

function drawDiagrams() {
  const symbols = document.querySelector('.loop-objects');
  for (const [x, y, radius] of [[100, 149, 25], [277, 70, 34], [451, 149, 25]]) {
    for (let ring = 0; ring < 12; ring++) {
      symbols.append(svgElement('ellipse', { cx: x, cy: y, rx: radius, ry: radius * .36, transform: `rotate(${15 * ring} ${x} ${y})`, stroke: x === 277 ? 'var(--accent)' : 'var(--ink)', 'stroke-width': 1 }));
    }
  }
  const field = document.querySelector('.kernel-field');
  for (let i = 0; i < 62; i++) {
    const points = [];
    for (let j = 0; j <= 140; j++) {
      const x = j * 540 / 140;
      const t = x / 540;
      const y = 70 + (i - 31) * 1.1 + (18 + 25 * Math.sin(t * Math.PI)) * Math.sin(3 * Math.PI * t + i * .042) * Math.exp(-1.4 * (t - .55) ** 2);
      points.push(`${j ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`);
    }
    path(field, points.join(''), { stroke: 'currentColor', opacity: .8, 'stroke-width': .75 });
  }
  for (const blocks of document.querySelectorAll('.time-blocks')) {
    const constant = blocks.classList.contains('steady');
    for (let index = 0; index < 6; index++) {
      const block = document.createElement('i');
      block.style.width = `${100 * (constant ? 1 : .5 ** index) / 6}%`;
      blocks.append(block);
    }
  }
  for (const plot of document.querySelectorAll('.mini-plot')) {
    const kind = plot.dataset.curve;
    for (const y of [22, 55, 88]) line(plot, 2, y, 297, y, { 'stroke-dasharray': '2 4' });
    line(plot, 2, 100, 297, 100);
    const points = [];
    for (let i = 0; i <= 200; i++) {
      const t = i / 200;
      let value = (1 - Math.exp(-4.4 * t)) / (1 - Math.exp(-4.4));
      if (kind === 'takeoff') value = (Math.exp(4 * t) - 1) / (Math.exp(4) - 1);
      if (kind === 'stairs') value = .06 * t + [.2, .49, .79].reduce((sum, step) => sum + .31 / (1 + Math.exp(-100 * (t - step))), 0);
      points.push(`${i ? 'L' : 'M'}${(3 + 290 * t).toFixed(1)} ${(95 - 80 * value).toFixed(1)}`);
    }
    const d = points.join('');
    path(plot, d + 'L293 100H3Z', { fill:'var(--accent)', opacity:.09 });
    path(plot, d, { stroke:'var(--accent)', 'stroke-width':2.4, pathLength:1, class:'trace' });
  }
}

function drawMetr() {
  const chart = document.querySelector('#metr');
  const compact = window.innerWidth <= 760;
  const width = compact ? 425 : 620;
  const left = compact ? 133 : 155, right = width - 36;
  chart.setAttribute('viewBox', `0 0 ${width} 254`);
  chart.replaceChildren();
  const x = value => left + value / 215 * (right - left);
  for (const tick of [0, 50, 100, 150, 200]) {
    line(chart, x(tick), 9, x(tick), 220, { 'stroke-dasharray': tick ? '2 4' : 'none' });
    label(chart, x(tick), 241, String(tick), { 'text-anchor':'middle' });
  }
  const data = [
    ['GPT-4', '03.2023', 3.99], ['Claude 3.5 Sonnet', '06.2024', 11.40],
    ['Claude 3.7 Sonnet', '02.2025', 60.39], ['o3', '04.2025', 119.73], ['GPT-5', '08.2025', 203.01]
  ];
  for (const [index, [name, date, value]] of data.entries()) {
    const y = 26 + index * 43;
    label(chart, 0, y, name, { fill:'var(--ink)', 'font-family':'var(--font)', 'font-size':compact ? 14 : 16 });
    label(chart, 0, y + 15, date, { 'font-size':12 });
    chart.append(svgElement('rect', { x:left, y:y-6, width:x(value)-left, height:14, fill:index === 4 ? 'var(--accent)' : 'var(--ink)' }));
    label(chart, x(value)+7, y+6, fmt(value), { fill:index === 4 ? 'var(--accent)' : 'var(--ink)', 'font-size':14 });
  }
}

function drawGain() {
  const chart = document.querySelector('#gain-chart');
  const compact = window.innerWidth <= 760;
  const width = compact ? 425 : 620;
  const left = 30, right = width - 32, bottom = 181;
  chart.setAttribute('viewBox', `0 0 ${width} 242`);
  chart.setAttribute('aria-label', `Коэффициент ${fmt(gain)}. Прибавка после шести витков — ${fmt(gain ** 6, 2)} условной единицы.`);
  chart.replaceChildren();
  const x = i => left + (right - left) * i / 6;
  const y = v => bottom - v / 5 * 160;
  for (const tick of [0, 1, 2, 3, 4, 5]) {
    line(chart, left, y(tick), right, y(tick), { 'stroke-dasharray':tick ? '2 4' : 'none' });
    label(chart, left-9, y(tick)+4, String(tick), { 'text-anchor':'end' });
  }
  const points = Array.from({ length:7 }, (_, i) => [x(i), y(gain ** i)]);
  const d = points.map(([a,b], i) => `${i ? 'L' : 'M'}${a} ${b}`).join('');
  path(chart, d + `V${bottom}H${left}Z`, { fill:'var(--accent)', opacity:.09 });
  path(chart, d, { stroke:'var(--accent)', 'stroke-width':3, pathLength:1, class:'trace' });
  for (const [index, [cx,cy]] of points.entries()) {
    chart.append(svgElement('circle', { cx, cy, r:4.8, fill:'var(--paper)', stroke:'var(--accent)', 'stroke-width':2.6 }));
    label(chart, cx, bottom+23, String(index), { 'text-anchor':'middle' });
  }
  label(chart, right, 230, 'Номер витка', { 'text-anchor':'end', 'font-size':13 });
  const trend = gain > 1 ? 'Прибавки растут' : gain < 1 ? 'Прибавки затухают' : 'Прибавка постоянна';
  document.querySelector('#gain-note').textContent = `${trend}. После шести витков — ${fmt(gain ** 6, 2)} от исходной величины.`;
}

function drawEnergy() {
  const chart = document.querySelector('#energy');
  const compact = window.innerWidth <= 760;
  const width = compact ? 425 : 620, left = 54, right = width - 12, bottom = 198;
  const x = year => left + 20 + (year - 2023) * (right - left - 50) / 7;
  const y = value => bottom - value / 1000 * 164;
  chart.setAttribute('viewBox', `0 0 ${width} 255`);
  chart.replaceChildren();
  for (const tick of [0, 250, 500, 750, 1000]) {
    line(chart,left,y(tick),right,y(tick),{ 'stroke-dasharray':tick ? '2 4' : 'none' });
    label(chart,left-9,y(tick)+4,String(tick),{ 'text-anchor':'end' });
  }
  const past = [[2023,360],[2024,416],[2025,485]];
  const d = past.map(([year,value],i) => `${i ? 'L' : 'M'}${x(year)} ${y(value)}`).join('');
  path(chart,d + `V${bottom}H${x(2023)}Z`,{fill:'var(--ink)',opacity:.055});
  path(chart,d,{stroke:'var(--ink)','stroke-width':2.7,pathLength:1,class:'trace'});
  path(chart,`M${x(2025)} ${y(485)} L${x(2030)} ${y(945)}`,{stroke:'var(--accent)','stroke-width':2.7,'stroke-dasharray':'7 6'});
  for (const [year,value] of [...past,[2030,945]]) {
    const future = year === 2030, color = future ? 'var(--accent)' : 'var(--ink)';
    chart.append(svgElement('circle',{cx:x(year),cy:y(value),r:4.6,fill:future ? 'var(--paper)' : color,stroke:color,'stroke-width':2.4}));
    label(chart,x(year),y(value)-12,String(value),{'text-anchor':'middle',fill:color,'font-size':compact ? 15 : 17});
    label(chart,x(year),bottom+23,String(year),{'text-anchor':'middle','font-size':compact ? 13 : 14});
  }
  label(chart,right,246,'Пунктир — базовый сценарий МЭА',{'text-anchor':'end',fill:'var(--accent)','font-size':13});
}

function selectControl(container, value) {
  for (const button of container.querySelectorAll('button')) button.setAttribute('aria-pressed', String(Number(button.dataset.value) === value));
}
function updateAmdahl(k) {
  const fraction = .2 + .8/k;
  document.querySelector('#new-work').style.width = `${80/k}%`;
  document.querySelector('#work-total').textContent = `${fmt(100*fraction)}%`;
  const note = k === Infinity ? 'Даже при мгновенном выполнении этапа весь процесс ускорится максимум в 5 раз.' : `Весь процесс ускорится в ${fmt(1/fraction,2)} раза. Останется ${fmt(100*fraction)}% исходного времени.`;
  document.querySelector('#work-note').textContent = note;
}
function bindSwitch(id, initial, onChange) {
  const container = document.querySelector(id);
  function select(value) { selectControl(container,value); onChange(value); }
  container.addEventListener('click', event => {
    const button = event.target.closest('button');
    if (button) select(Number(button.dataset.value));
  });
  select(initial);
}

function startIndex() {
  const match = /^#(\d+)$/.exec(location.hash);
  return match ? Math.min(slides.length-1,Math.max(0,Number(match[1])-1)) : 0;
}
function render(index) {
  if (current === index) return;
  const previous = current;
  current = index;
  slides.forEach((slide,i) => {
    const active = i === current;
    slide.hidden = !active;
    slide.classList.toggle('is-active',active);
    slide.classList.toggle('entering',active && previous !== -1);
    progress.children[i].classList.toggle('past',i < current);
    for (const item of [progress.children[i],contents.children[i]]) {
      if (active) item.setAttribute('aria-current','step');
      else item.removeAttribute('aria-current');
    }
  });
  const slide = slides[current];
  slide.style.setProperty('--direction',index < previous ? -1 : 1);
  slide.scrollTop = 0;
  document.body.dataset.theme = slide.dataset.theme;
  document.querySelector('meta[name="theme-color"]').content = getComputedStyle(document.body).getPropertyValue('--paper').trim();
  document.querySelector('#current').textContent = pad(current+1);
  document.querySelector('#back').disabled = current === 0;
  document.querySelector('#forward').disabled = current === slides.length-1;
  document.querySelector('#announce').textContent = `Слайд ${index+1} из ${slides.length}. ${slide.dataset.name}.`;
}
function navigate(index) {
  if (index < 0 || index >= slides.length || index === current) return;
  history.pushState(null,'',`#${index+1}`);
  render(index);
}
for (const [index,slide] of slides.entries()) {
  const title = `${pad(index+1)}. ${slide.dataset.name}`;
  const tick = document.createElement('button');
  tick.type = 'button';
  tick.setAttribute('aria-label',title);
  tick.title = title;
  tick.addEventListener('click',() => navigate(index));
  progress.append(tick);
  const item = document.createElement('button');
  item.type = 'button';
  const number = document.createElement('span');
  number.textContent = pad(index+1);
  item.append(number,document.createTextNode(slide.dataset.name));
  item.addEventListener('click',() => { dialog.close(); navigate(index); });
  contents.append(item);
}
document.querySelector('#total').textContent = pad(slides.length);
document.querySelector('#back').addEventListener('click',() => navigate(current-1));
document.querySelector('#forward').addEventListener('click',() => navigate(current+1));
window.addEventListener('hashchange',() => render(startIndex()));
window.addEventListener('popstate',() => render(startIndex()));

function showPanel(id) {
  contents.hidden = id !== 'contents';
  references.hidden = id !== 'references';
  document.querySelector('#menu-title').textContent = id === 'contents' ? 'Оглавление' : 'Источники';
  for (const button of dialog.querySelectorAll('[data-panel]')) button.setAttribute('aria-pressed',String(button.dataset.panel === id));
}
function openMenu(panel) {
  showPanel(panel);
  if (!dialog.open) dialog.showModal();
  document.querySelector('#close-menu').focus();
}
document.querySelector('#menu-toggle').addEventListener('click',() => openMenu('contents'));
document.querySelector('#show-sources').addEventListener('click',() => openMenu('references'));
document.querySelector('#close-menu').addEventListener('click',() => dialog.close());
dialog.querySelector('.menu-tabs').addEventListener('click',event => {
  const button = event.target.closest('[data-panel]');
  if (button) showPanel(button.dataset.panel);
});
dialog.addEventListener('click',event => {
  if (event.target !== dialog) return;
  const bounds = dialog.getBoundingClientRect();
  if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
});

const fullButton = document.querySelector('#fullscreen');
function fullscreenStatus() {
  const active = Boolean(document.fullscreenElement || document.webkitFullscreenElement);
  fullButton.setAttribute('aria-label',active ? 'Выйти из полноэкранного режима' : 'На весь экран');
  fullButton.setAttribute('aria-pressed',String(active));
  fullButton.title = active ? 'Выйти из полноэкранного режима (F)' : 'На весь экран (F)';
}
async function toggleFullscreen() {
  const root = document.documentElement;
  try {
    if (document.fullscreenElement || document.webkitFullscreenElement) await (document.exitFullscreen || document.webkitExitFullscreen).call(document);
    else await (root.requestFullscreen || root.webkitRequestFullscreen).call(root);
  } catch {
    const message = 'Полноэкранный режим недоступен в этом браузере.';
    fullButton.title = message;
    document.querySelector('#announce').textContent = message;
  }
}
fullButton.addEventListener('click',toggleFullscreen);
document.addEventListener('fullscreenchange',fullscreenStatus);
document.addEventListener('webkitfullscreenchange',fullscreenStatus);
document.addEventListener('keydown',event => {
  if (event.altKey || event.ctrlKey || event.metaKey || dialog.open) return;
  const key = event.key;
  if (['ArrowRight','PageDown','ArrowLeft','PageUp','Home','End'].includes(key)) {
    event.preventDefault();
    if (key === 'Home') navigate(0);
    else if (key === 'End') navigate(slides.length-1);
    else navigate(current + (key === 'ArrowRight' || key === 'PageDown' ? 1 : -1));
  } else if (key === ' ' && !event.target.closest('button,a')) {
    event.preventDefault(); navigate(current + (event.shiftKey ? -1 : 1));
  } else if (event.code === 'KeyF') { event.preventDefault(); toggleFullscreen(); }
  else if (event.code === 'KeyO') { event.preventDefault(); openMenu('contents'); }
});
let touchStart = null;
const stage = document.querySelector('#slides');
stage.addEventListener('touchstart',event => {
  const touch = event.touches[0];
  touchStart = event.touches.length === 1 && !event.target.closest('button,a') ? [touch.clientX,touch.clientY] : null;
},{passive:true});
stage.addEventListener('touchend',event => {
  if (!touchStart) return;
  const touch = event.changedTouches[0];
  const dx = touch.clientX-touchStart[0], dy = touch.clientY-touchStart[1];
  if (Math.abs(dx) > 54 && Math.abs(dx) > Math.abs(dy)*1.7) navigate(current + (dx < 0 ? 1 : -1));
  touchStart = null;
},{passive:true});
stage.addEventListener('touchcancel',() => { touchStart = null; },{passive:true});

drawDiagrams();
drawMetr();
drawEnergy();
bindSwitch('#gain-switch',1.3,value => { gain = value; drawGain(); });
bindSwitch('#work-switch',10,updateAmdahl);
window.matchMedia('(max-width:760px)').addEventListener('change',() => { drawMetr(); drawGain(); drawEnergy(); });
render(startIndex());
