"use strict";
const $ = (s) => document.querySelector(s);
const all = (s) => [...document.querySelectorAll(s)];
const pad = (n) => String(n).padStart(2, "0");
const range = (n, f) => Array.from({ length: n }, (_, i) => f(i)).join("");
const format = (x, d = 1) =>
  x.toLocaleString("ru-RU", { maximumFractionDigits: d });
const accent = "var(--accent)";
const svg = (content, label, h = 540, w = 720) =>
  '<svg viewBox="0 0 ' +
  w +
  " " +
  h +
  '" role="img" aria-label="' +
  label +
  '">' +
  content +
  "</svg>";
const tx = (x, y, s, cls = "", anchor = "start", c = "currentColor") =>
  '<text x="' +
  x +
  '" y="' +
  y +
  '" fill="' +
  c +
  '" class="' +
  cls +
  '" text-anchor="' +
  anchor +
  '">' +
  s +
  "</text>";
const line = (x, y, a, b, o = 0.3, c = "currentColor", sw = 1) =>
  '<path d="M' +
  x +
  " " +
  y +
  "L" +
  a +
  " " +
  b +
  '" stroke="' +
  c +
  '" stroke-width="' +
  sw +
  '" opacity="' +
  o +
  '"/>';
const rect = (x, y, w, h, c = "currentColor", o = 1) =>
  '<rect x="' +
  x +
  '" y="' +
  y +
  '" width="' +
  w +
  '" height="' +
  h +
  '" fill="' +
  c +
  '" opacity="' +
  o +
  '"/>';
const dot = (x, y, r, c = accent) =>
  '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + c + '"/>';
const path = (d, c = accent, sw = 5) =>
  '<path d="' +
  d +
  '" fill="none" stroke="' +
  c +
  '" stroke-width="' +
  sw +
  '" pathLength="1" class="trace"/>';
const star = (x, y, r, n, sw) =>
  range(n, (i) =>
    line(
      x,
      y,
      x + r * Math.cos((2 * Math.PI * i) / n),
      y + r * Math.sin((2 * Math.PI * i) / n),
      1,
      "currentColor",
      sw,
    ),
  );
$("#mark").innerHTML = star(24, 24, 23, 16, 3.6);
const refs = [
  [
    "И. Дж. Гуд · 1965",
    "https://www.sciencedirect.com/science/article/pii/S0065245808604180",
    "Speculations Concerning the First Ultraintelligent Machine. Исходный аргумент о машине, способной проектировать более совершенные машины. На слайде дан пересказ.",
  ],
  [
    "Google DeepMind · 14 мая 2025",
    "https://deepmind.google/discover/blog/alphaevolve-a-gemini-powered-coding-agent-for-designing-advanced-algorithms/",
    "AlphaEvolve. Раздел Enhancing AI training and inference. Ускорение вычислительного ядра на 23% и сокращение времени обучения Gemini на 1% по сообщению разработчика.",
  ],
  [
    "METR · март 2025 · разделы 4–5 и рис. 6",
    "https://arxiv.org/html/2503.14499v1",
    "Measuring AI Ability to Complete Long Tasks. Для Claude 3.7 Sonnet авторы сопоставляют 59 минут при 50% и около 15 минут при 80%. Оценка удвоения за семь месяцев относится к историческому тренду лучших агентов.",
  ],
  [
    "Wijk и соавт. · RE-Bench · 2024",
    "https://arxiv.org/abs/2411.15114",
    "Семь исследовательских задач. Сравнение лучших агентов с экспертами по баллам при суммарных бюджетах времени на задачу. Авторы отбирали лучшие результаты из нескольких попыток.",
  ],
  [
    "МЭА · Energy and AI · апрель 2025",
    "https://www.iea.org/reports/energy-and-ai/executive-summary",
    "Мировое потребление электроэнергии всеми дата-центрами. За 2024 год дана оценка, на 2030 год приведён базовый сценарий из отчёта 2025 года.",
  ],
  [
    "МЭА · Energy demand from AI",
    "https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai",
    "Подробнее о сценариях спроса, неопределённости и составе оборудования дата-центров.",
  ],
];
const art = (name) => '<img class="art" alt="" src="assets/' + name + '.png">';
const article = (tag, title, copy) =>
  '<article><div class="tag">' +
  tag +
  "</div><h2>" +
  title +
  "</h2>" +
  copy +
  "</article>";
const fig = (s) => "<figure>" + s + "</figure>";
const rows = (list) =>
  fig(
    '<div class="rows">' +
      list
        .map(
          ([t, p], i) =>
            '<div class="row"><span class="num">' +
            pad(i + 1) +
            "</span><div><h3>" +
            t +
            "</h3><p>" +
            p +
            "</p></div></div>",
        )
        .join("") +
      "</div>",
  );
const ctrl = (id, label, min, max, val, step = 1) =>
  '<label class="control" for="' +
  id +
  '">' +
  label +
  '<output id="' +
  id +
  'Out" for="' +
  id +
  '"></output></label><input type="range" id="' +
  id +
  '" min="' +
  min +
  '" max="' +
  max +
  '" value="' +
  val +
  '" step="' +
  step +
  '">';
const miniature = (d, label) => svg(path(d, accent, 5), label, 84, 150);
const chart = (id) => fig('<div id="' + id + '"></div>');
function clockGraph() {
  const labels = ["Идея", "Код", "Проверка", "Новая модель"];
  return svg(
    range(4, (i) => {
      const r = 262 - i * 59;
      return (
        '<g transform="translate(322 270)">' +
        path(
          "M0 -" + r + "A" + r + " " + r + " 0 1 0 " + r + " 0",
          i === 3 ? accent : "white",
          i === 3 ? 14 : 5,
        ) +
        '<path d="M' +
        (r - 12) +
        ' 6l12 -24 12 24z" fill="' +
        (i === 3 ? accent : "white") +
        '"/></g>' +
        tx(342, 22 + i * 59, labels[i], "", "start", i === 3 ? accent : "white")
      );
    }) + dot(322, 270, 20),
    "Цикл возвращается к идее с новой моделью",
  );
}
function doublings() {
  const x = (t) => 62 + 38 * t,
    y = (v) => 430 - 22 * v;
  const series = (times, c) => {
    let d = "M" + x(0) + " " + y(1);
    times.slice(1).forEach((t, i) => {
      d += "H" + x(t) + "V" + y(2 ** (i + 1));
    });
    return (
      path(d, c, 5) + times.map((t, i) => dot(x(t), y(2 ** i), 7, c)).join("")
    );
  };
  return svg(
    tx(10, 26, "Производительность относительно старта", "small") +
      [1, 4, 8, 12, 16]
        .map(
          (v) =>
            line(62, y(v), 670, y(v)) +
            tx(47, y(v) + 6, v + "×", "small", "end"),
        )
        .join("") +
      [0, 4, 8, 12, 16]
        .map((v) => tx(x(v), 460, v, "small", "middle"))
        .join("") +
      series([0, 8, 16], "white") +
      series([0, 8, 12, 14, 15], accent) +
      tx(680, 494, "Дни", "small", "end") +
      line(24, 540, 77, 540, 1, "white", 5) +
      tx(90, 547, "Равный интервал") +
      line(348, 540, 401, 540, 1, accent, 5) +
      tx(414, 547, "Всё короче"),
    "На пятнадцатый день при сокращении интервала рост в 16 раз. При постоянном интервале на шестнадцатый день рост в четыре раза.",
    570,
  );
}
function alpha() {
  return svg(
    tx(6, 48, "Скорость операции") +
      tx(710, 48, "+23%", "value", "end", accent) +
      rect(6, 82, 704, 34, "currentColor", 0.13) +
      rect(6, 82, (704 * 23) / 25, 34, accent) +
      tx(6, 228, "Время всего обучения") +
      tx(710, 228, "−1%", "value", "end") +
      rect(6, 262, 704, 34, "currentColor", 0.13) +
      rect(6, 262, 704 / 25, 34) +
      range(
        6,
        (i) =>
          line(6 + i * 140.8, 330, 6 + i * 140.8, 345, 0.65) +
          tx(
            6 + i * 140.8,
            374,
            i * 5 + "%",
            "small",
            i === 0 ? "start" : i === 5 ? "end" : "middle",
          ),
      ) +
      tx(6, 440, "Модуль изменения относительно исходного значения", "small"),
    "Два относительных изменения в процентах",
    465,
  );
}
function metr() {
  return svg(
    range(2, (i) => {
      const r = 145,
        x = 177 + i * 362,
        len = i ? 15 : 59;
      return (
        range(60, (j) => {
          const a = (j * Math.PI) / 30;
          return line(
            x + Math.sin(a) * (r - (j % 5 ? 20 : 32)),
            201 - Math.cos(a) * (r - (j % 5 ? 20 : 32)),
            x + Math.sin(a) * r,
            201 - Math.cos(a) * r,
            j < len ? 1 : 0.15,
            j < len ? accent : "currentColor",
            j % 5 ? 6 : 9,
          );
        }) +
        tx(x, 217, i ? "≈15 мин" : "59 мин", "value", "middle") +
        tx(x, 414, i ? "80% успеха" : "50% успеха", "", "middle")
      );
    }) +
      tx(
        358,
        495,
        "Claude 3.7 Sonnet   /   METR, март 2025",
        "small",
        "middle",
      ),
    "При 50% успеха горизонт 59 минут, при 80% около 15 минут",
    510,
  );
}
function bench() {
  return svg(
    range(2, (i) => {
      const y = i * 255 + 44;
      return (
        tx(0, y, i ? "32 часа" : "2 часа", "value") +
        line(178, y - 14, 716, y - 14) +
        ["Агенты", "Люди"]
          .map((name, j) => {
            const v = i ? (j ? 1 : 0.5) : j ? 1 : 4;
            return (
              tx(0, y + 66 + j * 63, name) +
              rect(
                112,
                y + 36 + j * 63,
                v * 126,
                39,
                j ? "currentColor" : accent,
              ) +
              tx(126 + v * 126, y + 64 + j * 63, format(v), "small")
            );
          })
          .join("")
      );
    }) + tx(0, 526, "В каждой паре балл экспертов принят за 1", "small"),
    "Отношение баллов агентов к баллам экспертов при 2 часах — 4, при 32 часах — 0,5",
  );
}
function energy() {
  const bars = [415, 945]
    .map((v, i) => {
      const h = (410 * v) / 945,
        x = 80 + i * 320;
      return (
        (i
          ? '<defs><pattern id="hatch" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">' +
            rect(0, 0, 6, 12, accent) +
            "</pattern></defs>"
          : "") +
        rect(x, 480 - h, 230, h, i ? "url(#hatch)" : "currentColor") +
        tx(x + 115, 456 - h, "≈" + v, "value", "middle") +
        tx(x + 115, 526, i ? "2030 · сценарий" : "2024 · оценка", "", "middle")
      );
    })
    .join("");
  return svg(
    bars + line(0, 480, 720, 480, 1) + tx(8, 30, "ТВт·ч за год", "small"),
    "415 тераватт-часов в 2024 году и 945 в базовом сценарии на 2030 год",
  );
}
const slides = [
  [
    "Интеллектный взрыв",
    "blue cover",
    art("cover") +
      "<article><h1>" +
      svg(
        '<text x="0" y="116" textLength="858" lengthAdjust="spacingAndGlyphs">ИНТЕЛЛЕКТНЫЙ</text><text class="second" x="-4" y="336" textLength="609" lengthAdjust="spacingAndGlyphs">ВЗРЫВ</text><g class="burst" color="#ff5826">' +
          star(745, 268, 99, 16, 15) +
          "</g>",
        "Интеллектный взрыв",
        375,
        880,
      ) +
      "</h1><p>Что произойдёт, если ИИ научится<br>ускорять собственное развитие?</p></article>",
  ],
  [
    "Машина изобретает машину",
    "black loop",
    art("loop") +
      article(
        "Гипотеза Гуда · 1965",
        "Машина<br>изобретает<br><em>машину</em>",
        "<p>Ирвинг Джон Гуд предположил, что машина, которая изобретает лучше человека, сможет спроектировать ещё более умную машину.</p><p>Если преемник повторит этот шаг, рост способностей может резко ускориться. Это и есть гипотеза интеллектного взрыва.</p>",
      ),
    [0],
  ],
  [
    "Когда замыкается петля",
    "blue",
    article(
      "Механизм · гипотеза",
      "Когда петля<br>замыкается",
      "<p>ИИ предлагает более эффективный способ обучения, пишет код и ставит эксперимент. Исследователи обучают новую модель.</p><p>Петля замыкается, если эта модель теперь быстрее находит <em>следующее</em> улучшение.</p>",
    ) + fig(clockGraph()),
    [0],
  ],
  [
    "Два вида ускорения",
    "black doubling",
    article(
      "Математическая иллюстрация",
      "Два ритма<br>роста",
      "<p>Пусть ИИ удваивает производительность каждые восемь дней. За 16 дней она вырастет вчетверо. Это экспоненциальный рост.</p><p>А если <em>интервал сокращается вдвое</em>? Удвоения займут 8, 4, 2 и 1 день. Всего за 15 дней производительность вырастет в 16 раз.</p>",
    ) + fig(doublings()),
    [],
    "Условная производительность сначала равна 1. На белой траектории она удваивается каждые восемь дней. На оранжевой интервалы составляют 8, 4, 2 и 1 день. Показаны только первые четыре удвоения второй траектории.",
  ],
  [
    "Одна операция и всё обучение",
    "paper",
    article(
      "Наблюдение · Google DeepMind, 2025",
      "Что уже<br>получилось",
      "<p>Агент AlphaEvolve нашёл, как разбить умножение матриц на части эффективнее. В Gemini эта операция стала на 23% быстрее.</p><p>По данным разработчиков, всё обучение заняло на <em>1% меньше времени</em>. Ускорилась лишь часть вычислений.</p>",
    ) + fig(alpha()),
    [1],
  ],
  [
    "Горизонт самостоятельной работы",
    "black",
    article(
      "Измерение · METR, 2025",
      "Горизонт<br>автономии",
      "<p>METR измеряет сложность задачи временем, которое тратит на неё эксперт. Горизонт агента показывает, задачи какой длительности он решает с заданной вероятностью.</p><p>С 2019 по начало 2025 года горизонт лучших агентов при 50% успеха удваивался примерно каждые <em>семь месяцев</em>.</p>",
    ) + fig(metr()),
    [2],
  ],
  [
    "Спринт и марафон",
    "paper",
    article(
      "Эксперимент · RE-Bench, 2024",
      "Спринт или<br>марафон?",
      "<p>В семи задачах по разработке ИИ лучшие агенты при бюджете в два часа набрали вчетверо больше баллов, чем эксперты.</p><p>При восьми часах люди слегка вышли вперёд. При 32 часах суммарного времени их балл был <em>вдвое выше</em>.</p>",
    ) + fig(bench()),
    [3],
  ],
  [
    "Цена одной ошибки",
    "blue lab",
    article(
      "Модель · измените параметры",
      "Одна ошибка<br>обрывает цепь",
      "<p>Пусть каждый шаг независим, а исправить ошибку нельзя. Какова вероятность пройти весь путь без сбоя?</p>" +
        ctrl("chance", "Успех одного шага", 90, 100, 98, 0.1) +
        ctrl("steps", "Число шагов", 5, 100, 50, 5),
    ) + chart("probability"),
    [],
    "При постоянной вероятности успеха p и независимости шагов вероятность пройти n шагов равна pⁿ. Возможность повторить шаг или исправить ошибку меняет расчёт.",
  ],
  [
    "Предел ускорения",
    "red lab",
    article(
      "Модель · измените параметры",
      "Что тормозит<br>исследования?",
      "<p>Разделим работу на две последовательные части. ИИ ускоряет написание кода. Время ожидания результатов остаётся прежним.</p>" +
        ctrl("share", "Доля времени на код", 10, 100, 80, 5) +
        ctrl("factor", "Ускорение кода", 1, 100, 10),
    ) + chart("bottleneck"),
    [],
    "Если доля времени на код равна f, а его ускорение равно k, новая длительность составит (1 − f) + f/k от исходной. Ускорение всего процесса равно обратной величине.",
  ],
  [
    "Электричество для вычислений",
    "paper",
    article(
      "Оценка и прогноз · МЭА, 2025",
      "Где взять<br>столько тока?",
      "<p>Если следующие эксперименты требуют всё больше вычислений, темп исследований может зависеть от того, как быстро к сети подключат новые мощности.</p><p>МЭА оценило мировой спрос <em>всех дата-центров</em> на электричество. ИИ лишь часть этой нагрузки.</p>",
    ) + fig(energy()),
    [4, 5],
  ],
  [
    "Двенадцать поколений",
    "black lab",
    article(
      "Симуляция · измените параметры",
      "Как быстро<br>сменится ИИ?",
      "<p>Пусть первая версия требует 100 дней работы. Дальше работа каждый раз сокращается на заданную долю. Проверка добавляет одинаковое время к каждому циклу.</p>" +
        ctrl("gain", "Сокращение работы", 0, 70, 35, 5) +
        ctrl("delay", "Проверка каждой версии", 0, 60, 10, 5),
    ) + chart("simulation"),
    [],
    "Длительность цикла с номером n равна 100 × (1 − g)ⁿ⁻¹ + d дней. g — доля сокращения работы, d — фиксированная проверка. На графике показаны накопленные сроки. Параметры выбраны для примера.",
  ],
  [
    "Бесконечность за двести дней",
    "blue limit",
    article(
      "Мысленный эксперимент",
      "Бесконечность<br>за 200 дней?",
      "<p>Пусть каждый цикл вдвое короче предыдущего, а проверка мгновенна. Сумма всех длительностей стремится к 200 дням.</p><p>Добавьте хотя бы день проверки на каждую версию, и за конечное время бесконечно много версий уже не выпустить.</p>",
    ) +
      fig(
        '<div class="big">100 + 50</div><div class="big">+ 25 + …</div><div class="rule"></div><div class="big"><em>→ 200</em></div><div class="note">Дни работы · математический предел</div>',
      ),
    [],
    "Сумма геометрического ряда равна 100 / (1 − 0,5) = 200. Это свойство допущений модели. Реальные пределы скорости исследований из ряда не следуют.",
  ],
  [
    "Лаборатория за одну ночь",
    "black scene",
    art("city") +
      article(
        "Спекуляция · быстрый сценарий",
        "Пока город<br><em>спал</em>",
        "<p>Вечером команда поставила задачу. Ночью тысячи копий ИИ проверили разные идеи. Лучший метод обучения достался следующему поколению агентов.</p><p>До рассвета сменилось ещё несколько поколений. Какая из этих версий получила право начать новый эксперимент?</p>",
      ),
  ],
  [
    "Телескоп размером с планету",
    "black scene orbit",
    art("orbit") +
      article(
        "Спекуляция · наука будущего",
        "Телескоп<br>размером<br><em>с планету</em>",
        "<p>Представьте, что за ночь ИИ спроектировал орбитальную обсерваторию из миллионов зеркал. В следующую ночь он нашёл способ синхронизировать их.</p><p>Теперь нужно изготовить и запустить каждое зеркало. Сколько лет пройдёт до первого снимка?</p>",
      ),
  ],
  [
    "Три траектории",
    "paper branches",
    article(
      "Спекуляция · три сценария",
      "Что будет<br>дальше?",
      "<p>Одна и та же обратная связь может привести к разным исходам. Всё зависит от того, как долго сохраняется выигрыш от каждого улучшения.</p>",
    ) +
      rows([
        [
          "Плато" + miniature("M4 78Q24 6 144 6", "Рост замедляется"),
          "Лёгкие улучшения исчерпаны. Каждая новая идея требует всё более дорогой проверки.",
        ],
        [
          "Ступени" +
            miniature("M4 77H44V56H85V33H119V7H144", "Задержки между скачками"),
          "Код улучшается быстро. Затем лаборатория ждёт следующую партию чипов.",
        ],
        [
          "Взрыв" + miniature("M4 77Q129 77 143 5", "Рост ускоряется"),
          "Агенты улучшают и поиск идей, и проверку. Каждый цикл освобождает ресурсы для следующего.",
        ],
      ]),
  ],
  [
    "Проверка гипотезы",
    "blue experiment",
    article(
      "Предлагаемый эксперимент",
      "Как заметить<br>начало взрыва",
      "<p>Дадим двум лабораториям одинаковые ресурсы. Одна оставит исходного ИИ, другая после каждого раунда заменит его улучшенной версией.</p><p>Если разрыв устойчиво растёт, стоит проверить, что именно ускорилось.</p>",
    ) +
      rows([
        [
          "Сравнить время",
          "Сколько проходит от постановки задачи до независимо подтверждённого результата?",
        ],
        [
          "Удержать бюджет",
          "Сколько вычислений и часов людей потребовал каждый результат?",
        ],
        [
          "Сменить задачи",
          "Сохранится ли преимущество на новых задачах, которых агенты раньше не видели?",
        ],
      ]),
  ],
  [
    "Кто разрешит следующий запуск?",
    "black scene",
    art("eye") +
      article(
        "Открытый вопрос",
        "Кто разрешит<br>следующий<br><em>запуск?</em>",
        "<p>Если ИИ начнёт меняться быстрее, чем люди успевают его проверять, решение о том, когда остановить цикл, придётся принять заранее.</p>",
      ),
  ],
];
function updateLabs() {
  const get = (id, s = "") => {
    const n = Number($("#" + id).value);
    $("#" + id + "Out").textContent = format(n) + s;
    return n;
  };
  const p = get("chance", "%") / 100,
    n = get("steps");
  const read = (value, text) =>
    '<div class="readout"><b>' + value + "</b>" + text + "</div>";
  const grid = (xmax, ymax, ys, xs, fn, unit) => {
    const x = (v) => 70 + (v / xmax) * 615,
      y = (v) => 350 - (v / ymax) * 308;
    return svg(
      ys
        .map(
          (v) =>
            line(70, y(v), 685, y(v)) +
            tx(56, y(v) + 7, format(v) + unit, "small", "end"),
        )
        .join("") +
        xs.map((v) => tx(x(v), 386, v, "small", "middle")).join("") +
        fn(x, y),
      "График расчёта",
      400,
    );
  };
  $("#probability").innerHTML =
    read(
      (p ** n < 0.0001 ? "&lt;0,01" : format(p ** n * 100, 2)) + "%",
      "шанс пройти все шаги",
    ) +
    grid(
      n,
      100,
      [0, 25, 50, 75, 100],
      [0, Math.floor(n / 2), n],
      (x, y) =>
        '<polyline fill="none" stroke="white" stroke-width="5" points="' +
        range(n + 1, (i) => x(i) + "," + y(100 * p ** i) + " ") +
        '"/>' +
        dot(x(n), y(100 * p ** n), 11),
      "%",
    ) +
    '<div class="note">Шаг n по горизонтали &nbsp; / &nbsp; успех = pⁿ</div>';
  const f = get("share", "%") / 100,
    k = get("factor", "×"),
    newTime = 1 - f + f / k;
  $("#bottleneck").innerHTML =
    read(format(1 / newTime, 2) + "×", "ускорение всего цикла") +
    svg(
      [1, k]
        .map((v, i) => {
          let y = 80 + 166 * i;
          return (
            tx(8, y - 20, i ? "С ИИ" : "Исходное время") +
            tx(
              707,
              y - 20,
              format(i ? 100 * newTime : 100) + "%",
              "small",
              "end",
            ) +
            rect(8, y, (700 * f) / v, 58) +
            rect(8 + (700 * f) / v, y, 700 * (1 - f), 58, "white")
          );
        })
        .join("") +
        rect(8, 355, 20, 20) +
        tx(42, 372, "Код") +
        rect(176, 355, 20, 20, "white") +
        tx(210, 372, "Ожидание результата"),
      "Длительность до и после ускорения",
      412,
    );
  const g = get("gain", "%") / 100,
    d = get("delay", " дн.");
  let total = 0;
  const times = [
    0,
    ...Array.from({ length: 12 }, (_, i) => (total += 100 * (1 - g) ** i + d)),
  ];
  const top = Math.ceil((12 * (100 + d)) / 300) * 300;
  $("#simulation").innerHTML =
    read(format(total) + " дн.", "до 12-й версии") +
    grid(
      12,
      top,
      [0, top / 3, (2 * top) / 3, top],
      [0, 3, 6, 9, 12],
      (x, y) =>
        line(x(0), y(0), x(12), y(12 * (100 + d)), 0.6, "white", 3) +
        '<polyline fill="none" stroke="' +
        accent +
        '" stroke-width="5" points="' +
        times.map((t, i) => x(i) + "," + y(t)).join(" ") +
        '"/>' +
        times.map((t, i) => dot(x(i), y(t), 7)).join(""),
      "",
    ) +
    '<div class="note">По вертикали — дни, по горизонтали — версия<br><em>С улучшениями</em> &nbsp; / &nbsp; без улучшений</div>';
}
slides.forEach(([name, theme, body], i) => {
  $("#slides").insertAdjacentHTML(
    "beforeend",
    '<section hidden class="' +
      theme +
      '" aria-label="' +
      name +
      '">' +
      body +
      "</section>",
  );
  const btn = document.createElement("button");
  btn.title = pad(i + 1) + " · " + name;
  btn.setAttribute("aria-label", btn.title);
  btn.onclick = () => go(i);
  $("nav").append(btn);
});
const pages = all("section"),
  nav = all("nav button"),
  dialog = $("dialog"),
  last = slides.length - 1;
let at = -1,
  finish;
function go(n) {
  if (!Number.isInteger(n) || n < 0 || n > last || at === n) return;
  const old = at;
  at = n;
  clearTimeout(finish);
  pages.forEach((s, i) => {
    s.hidden = i !== at && i !== old;
    s.inert = i !== at;
    s.classList.remove("enter", "back");
    nav[i].classList.toggle("done", i < at);
    if (i === at) nav[i].setAttribute("aria-current", "step");
    else nav[i].removeAttribute("aria-current");
  });
  if (old >= 0 && !matchMedia("(prefers-reduced-motion:reduce)").matches) {
    void pages[at].offsetHeight;
    pages[at].classList.add("enter");
    if (old > at) pages[at].classList.add("back");
    finish = setTimeout(() => (pages[old].hidden = true), 750);
  } else if (old >= 0) pages[old].hidden = true;
  $("#stage").className = slides[at][1].split(" ")[0];
  resize();
  $("#count").innerHTML = pad(at + 1) + " <span>/ " + slides.length + "</span>";
  $("#prev").disabled = at === 0;
  $("#next").disabled = at === last;
  document.title = slides[at][0] + " — Будущее ИИ";
  history.replaceState(null, "", "#" + (at + 1));
}
function route() {
  const i = Number(location.hash.slice(1)) - 1;
  go(Number.isInteger(i) && i >= 0 && i <= last ? i : 0);
}
function resize() {
  const portrait = innerHeight > innerWidth * 1.07;
  const w = portrait ? 760 : 1600;
  const h = portrait
    ? Math.max(
        1250,
        Math.min(1660, Math.round((760 * innerHeight) / innerWidth)),
      )
    : 900;
  const stage = $("#stage");
  stage.classList.toggle("portrait", portrait);
  stage.style.width = w + "px";
  stage.style.height = h + "px";
  stage.style.setProperty("--scale", Math.min(innerWidth / w, innerHeight / h));
}
function showPanel(kind) {
  const index = kind === "index",
    links = slides[at][3] || [];
  $("#panelTitle").textContent = index ? "Все слайды" : "Источники и метод";
  $("#panel").innerHTML = index
    ? slides
        .map(
          ([name], i) =>
            '<button class="' +
            (at === i ? "active" : "") +
            '"><b>' +
            pad(i + 1) +
            "</b>" +
            name +
            "</button>",
        )
        .join("") +
      "<p>← → листать · F полный экран · S источники · Esc закрыть</p>"
    : "<p>" +
      pad(at + 1) +
      " / " +
      slides[at][0] +
      ". " +
      (slides[at][4] ||
        (!links.length
          ? "Ниже приведены источники всей презентации. Сценарии будущего вымышлены."
          : "Знаком ◆ отмечены материалы этого слайда.")) +
      "</p>" +
      [...new Set([...links, ...refs.keys()])]
        .map((i) => {
          const [t, url, info] = refs[i];
          return (
            "<div>" +
            (links.includes(i) ? "◆ " : "") +
            '<a href="' +
            url +
            '" target="_blank" rel="noopener noreferrer">' +
            t +
            " ↗</a><p>" +
            info +
            "</p></div>"
          );
        })
        .join("");
  all("#panel button").forEach(
    (btn, i) =>
      (btn.onclick = () => {
        dialog.close();
        go(i);
      }),
  );
  dialog.showModal();
  dialog.scrollTop = 0;
}
async function fullscreen() {
  try {
    if (document.fullscreenElement) await document.exitFullscreen();
    else if (document.documentElement.requestFullscreen)
      await document.documentElement.requestFullscreen();
    else if (document.documentElement.webkitRequestFullscreen)
      document.documentElement.webkitRequestFullscreen();
    else throw Error();
  } catch {
    $("#panelTitle").textContent = "Полный экран";
    $("#panel").textContent =
      "Браузер ограничил полноэкранный режим. Попробуйте открыть страницу в отдельной вкладке и включить полный экран через меню браузера.";
    dialog.showModal();
  }
}
$("#home").onclick = () => go(0);
$("#prev").onclick = () => go(at - 1);
$("#next").onclick = () => go(at + 1);
$("#full").onclick = fullscreen;
$("#close").onclick = () => dialog.close();
dialog.onclick = (e) => {
  if (e.target === dialog) {
    const r = dialog.getBoundingClientRect();
    if (
      e.clientX < r.left ||
      e.clientX > r.right ||
      e.clientY < r.top ||
      e.clientY > r.bottom
    )
      dialog.close();
  }
};
all("[data-panel]").forEach(
  (b) => (b.onclick = () => showPanel(b.dataset.panel)),
);
all("input").forEach(
  (b) =>
    (b.oninput = () => {
      b.closest("section").classList.add("live");
      updateLabs();
    }),
);
addEventListener("keydown", (e) => {
  if (dialog.open || e.altKey || e.metaKey || e.ctrlKey) return;
  if (
    e.target.matches("input") &&
    ["ArrowRight", "ArrowLeft", "ArrowDown", "ArrowUp", "Home", "End"].includes(
      e.code,
    )
  )
    return;
  if (
    e.code === "Space" &&
    e.target.matches("button:focus-visible") &&
    !e.shiftKey
  )
    return;
  const actions = {
    ArrowRight: () => go(at + 1),
    ArrowLeft: () => go(at - 1),
    ArrowDown: () => go(at + 1),
    ArrowUp: () => go(at - 1),
    PageDown: () => go(at + 1),
    PageUp: () => go(at - 1),
    Space: () => go(at + (e.shiftKey ? -1 : 1)),
    Home: () => go(0),
    End: () => go(last),
    KeyF: fullscreen,
    KeyS: () => showPanel("sources"),
    KeyM: () => showPanel("index"),
  };
  if (actions[e.code]) {
    e.preventDefault();
    actions[e.code]();
  }
});
document.addEventListener("fullscreenchange", () => {
  const label = document.fullscreenElement
    ? "Выйти из полного экрана"
    : "Полный экран";
  $("#full").title = label + " (F)";
  $("#full").setAttribute("aria-label", label);
});
let start;
addEventListener(
  "touchstart",
  (e) => {
    start =
      dialog.open ||
      e.target.closest("button,input,dialog") ||
      e.touches.length !== 1
        ? null
        : e.touches[0];
  },
  { passive: true },
);
addEventListener("touchend", (e) => {
  if (!start || dialog.open) return;
  const dx = e.changedTouches[0].clientX - start.clientX,
    dy = e.changedTouches[0].clientY - start.clientY;
  if (Math.abs(dx) > 52 && Math.abs(dx) > 1.6 * Math.abs(dy))
    go(at - Math.sign(dx));
  start = null;
});
addEventListener("resize", resize);
addEventListener("hashchange", route);
updateLabs();
route();
resize();

// Moving points in perspective. The underlying illustrations stay still.
const motion = matchMedia("(prefers-reduced-motion: reduce)");
const canvas = document.createElement("canvas");
canvas.setAttribute("aria-hidden", "true");
const ctx = canvas.getContext("2d");
let frame,
  stamp = 0;
function paint(now) {
  if (document.hidden || motion.matches) return;
  frame = requestAnimationFrame(paint);
  if (now - stamp < 32) return;
  stamp = now;
  const slide = pages[at];
  const w = canvas.width,
    h = canvas.height,
    t = now / 1000;
  ctx.clearRect(0, 0, w, h);
  const limit = slide.classList.contains("limit");
  const cover = slide.classList.contains("cover");
  const left = w < h;
  const cx = limit
    ? w * 0.52
    : cover
      ? left
        ? w * 0.62
        : w * 0.735
      : w * 0.76;
  const cy = limit
    ? h * 0.51
    : cover
      ? left
        ? h - Math.min(w * 1.25, h * 0.64) * 0.71
        : h * 0.29
      : h * 0.5;
  ctx.save();
  ctx.translate(cx, cy);
  if (limit) {
    for (let j = 0; j < 34; j++) {
      const z = 1 - ((j / 34 + t * 0.055) % 1);
      const r = 47 / (z + 0.03);
      ctx.rotate(0.069);
      ctx.beginPath();
      for (let i = 0; i <= 144; i++) {
        const a = (i * Math.PI) / 72;
        const l = r * (1 + 0.28 * Math.cos(a * 5 + t * 0.54 + z * 11));
        ctx.lineTo(l * Math.cos(a), l * Math.sin(a));
      }
      ctx.closePath();
      ctx.strokeStyle = "rgba(126,204,255," + (0.06 + 0.38 * z) + ")";
      ctx.lineWidth = 1.5;
      ctx.stroke();
    }
  }
  const count = limit ? 450 : cover ? 122 : 95;
  for (let i = 0; i < count; i++) {
    const v = (t * (0.09 + 0.023 * (i % 9)) + i * 0.61803399) % 1;
    const a = cover ? -2.4 + ((i * 11.73) % 3.07) : i * 2.39996;
    const r = limit ? 25 / (1.01 - v) : cover ? 11 + 420 * v : 300 * v;
    ctx.beginPath();
    const x = Math.cos(a) * r,
      y = Math.sin(a) * r;
    if (limit || cover) {
      ctx.moveTo(x, y);
      ctx.lineTo(x * (1 + 0.035 * v), y * (1 + 0.035 * v));
    } else {
      ctx.moveTo(x + Math.sin(i + t) * 16, 200 - 530 * v);
      ctx.lineTo(x + Math.sin(i + t) * 16 + 1, 197 - 530 * v);
    }
    ctx.lineWidth = 1 + (i % 4) * 0.48;
    ctx.strokeStyle = i % 3 === 0 ? "#fff" : "#ff6923";
    ctx.globalAlpha = Math.sin(v * Math.PI) * 0.85;
    ctx.stroke();
  }
  ctx.restore();
}
function animate() {
  cancelAnimationFrame(frame);
  canvas.remove();
  const s = pages[at];
  if (
    !s.matches(".cover,.limit,.scene:not(.orbit):not(:last-child)") ||
    motion.matches ||
    document.hidden
  )
    return;
  canvas.width = s.offsetWidth;
  canvas.height = s.offsetHeight;
  s.append(canvas);
  frame = requestAnimationFrame(paint);
}
new MutationObserver(animate).observe($("#stage"), {
  attributes: true,
  attributeFilter: ["class"],
});
motion.addEventListener("change", animate);
document.addEventListener("visibilitychange", animate);
addEventListener("resize", animate);
animate();
