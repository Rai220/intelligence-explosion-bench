#!/usr/bin/env python3
"""Builds the 'Взрыв интеллекта' deck: project/deck.json, deck.css, slides/*.html + local previews."""
import os, re, json, math, html as H

SP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(SP, 'src')
ROOT = os.path.join(SP, 'deck')
PJ = os.path.join(ROOT, 'project')
PV = os.path.join(SP, 'preview')
os.makedirs(os.path.join(PJ, 'slides'), exist_ok=True)
os.makedirs(PV, exist_ok=True)
NB = ' '

# ---------------------------------------------------------------- embeds
PRELUDE = (
    'var c=document.getElementById("c"),g=c.getContext("2d"),W=0,H=0,D=1;'
    'document.documentElement.style.cssText="margin:0;height:100%;background:transparent";'
    'document.body.style.cssText="margin:0;height:100%;overflow:hidden;background:transparent";'
    'function fit(){D=Math.min(window.devicePixelRatio||1,1.5);W=window.innerWidth;H=window.innerHeight;'
    'c.width=Math.max(1,Math.round(W*D));c.height=Math.max(1,Math.round(H*D));c.style.width=W+"px";c.style.height=H+"px";'
    'g.setTransform(D,0,0,D,0,0);if(window.onfit)window.onfit();}'
    'window.addEventListener("resize",fit);'
    'function rnd(a,b){return a+Math.random()*(b-a);}'
    'var FONT="-apple-system,BlinkMacSystemFont,Segoe UI,Roboto,Helvetica,Arial,sans-serif";\n'
)
EMBED_SIZES = {}

def embed(name, l, t, w, h):
    js = open(os.path.join(SRC, 'embeds', name + '.js'), encoding='utf-8').read()
    js = '\n'.join(x for x in js.split('\n') if not x.strip().startswith('//'))
    code = PRELUDE + js
    assert '&' not in code, name + ': ampersand'
    assert not re.findall(r'<(?![\s=])', code), name + ': "<" followed by a non-space'
    assert '</' not in code, name
    inner = '<canvas id="c" style="display:block"></canvas><script>' + code + '</script>'
    size = len(inner.encode('utf-8'))
    EMBED_SIZES[name] = size
    assert size <= 16000, (name, size)
    return ('<x-embed style="position:absolute;left:%dpx;top:%dpx;width:%dpx;height:%dpx">' % (l, t, w, h)
            + inner + '</x-embed>')

BACK = '<div class="gridv"></div>\n<div class="gridh"></div>\n<div class="glow"></div>\n'
BACK_LIGHT = ''

def kick(text, mid=None):
    idattr = ' id="%s"' % mid if mid else ''
    return '<div class="kdot"></div>\n<p%s class="kicker">%s</p>\n' % (idattr, text)

def src(text):
    return '<p class="src">%s</p>\n' % text

def sec(sid, cls, trans, body, extra=''):
    t = ' data-transition="%s"' % trans if trans else ''
    return '<section id="%s" class="%s"%s%s>\n%s</section>\n' % (sid, cls, t, extra, body)

def p(cls, text, i=None, style=''):
    st = []
    if i is not None:
        st.append('--i:%s' % i)
    if style:
        st.append(style)
    sa = ' style="%s"' % ';'.join(st) if st else ''
    return '<p class="%s"%s>%s</p>' % (cls, sa, text)

def fmt(v):
    return ('%.1f' % v).rstrip('0').rstrip('.')

# ---------------------------------------------------------------- charts
def compute_chart():
    w, h = 1060, 600
    x0, x1, yt, yb = 104, 1040, 24, 540
    X = lambda yr: x0 + (yr - 2010) / 20 * (x1 - x0)
    Y = lambda lv: yb - (lv - 17) / 13 * (yb - yt)
    s = ['<svg width="%d" height="%d" viewBox="0 0 %d %d" aria-label="График: вычисления для обучения передовых моделей растут в 4–5 раз в год, от AlexNet (2012) до GPT-4 (2023), с продолжением тренда до 2030 года">' % (w, h, w, h)]
    s.append('<defs><linearGradient id="ca" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF5B1F" stop-opacity="0.32"/><stop offset="1" stop-color="#FF5B1F" stop-opacity="0"/></linearGradient>'
             '<filter id="cg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    for lv in (18, 21, 24, 27, 30):
        s.append('<path d="M%d %.1fH%d" stroke="#F3EFE7" stroke-opacity="0.09" stroke-width="1"/>' % (x0, Y(lv), x1))
    for yr in (2010, 2015, 2020, 2025, 2030):
        s.append('<path d="M%.1f %dV%d" stroke="#F3EFE7" stroke-opacity="0.06" stroke-width="1"/>' % (X(yr), yt, yb))
    s.append('<path d="M%d %dV%dH%d" fill="none" stroke="#F3EFE7" stroke-opacity="0.35" stroke-width="2"/>' % (x0, yt, yb, x1))
    slope = math.log10(4.5)
    g4 = (2023.2, math.log10(2.1e25))
    tr = lambda yr: g4[1] + slope * (yr - g4[0])
    a, b, c = 2012.0, 2026.9, 2030.0
    s.append('<path d="M%.1f %.1fL%.1f %.1fL%.1f %dL%.1f %dZ" fill="url(#ca)" class="a-fade" style="--i:4"/>' % (X(a), Y(tr(a)), X(b), Y(tr(b)), X(b), yb, X(a), yb))
    s.append('<path d="M%.1f %.1fL%.1f %.1f" fill="none" stroke="#FF5B1F" stroke-width="5" stroke-linecap="round" filter="url(#cg)" pathLength="100" class="draw" style="--i:1"/>' % (X(a), Y(tr(a)), X(b), Y(tr(b))))
    s.append('<path d="M%.1f %.1fL%.1f %.1f" fill="none" stroke="#FF8A55" stroke-width="3" stroke-dasharray="10 12" class="a-fade" style="--i:14"/>' % (X(b), Y(tr(b)), X(c), Y(tr(c))))
    s.append('<path d="M%.1f %dV%d" stroke="#F3EFE7" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="4 8" class="a-fade" style="--i:12"/>' % (X(b), yt, yb))
    pts = [(2012.75, 4.7e17), (2020.4, 3.14e23), (2023.2, 2.1e25)]
    for k, (yr, v) in enumerate(pts):
        s.append('<circle cx="%.1f" cy="%.1f" r="9" fill="#FFE6D8" stroke="#FF5B1F" stroke-width="4" class="a-fade" style="--i:%d"/>' % (X(yr), Y(math.log10(v)), 5 + 3 * k))
    s.append('<circle cx="%.1f" cy="%.1f" r="10" fill="none" stroke="#FF8A55" stroke-width="3" class="a-fade" style="--i:15"/>' % (X(2030), Y(math.log10(2e29))))
    s.append('</svg>')
    L = []
    for lv, t in ((18, '10¹⁸'), (21, '10²¹'), (24, '10²⁴'), (27, '10²⁷'), (30, '10³⁰')):
        L.append('<p class="lbl" style="left:0px;top:%dpx;width:92px;text-align:right">%s</p>' % (Y(lv) - 15, t))
    for yr in (2010, 2015, 2020, 2025, 2030):
        L.append('<p class="lbl" style="left:%dpx;top:556px;width:100px;text-align:center">%d</p>' % (X(yr) - 50, yr))
    L.append('<p class="lbl" style="left:120px;top:30px;width:420px">FLOP на обучение, лог. шкала</p>')
    L.append('<p class="lbl lbl-hi a-fade" style="left:%dpx;top:%dpx;width:260px;--i:5">AlexNet · 5·10¹⁷</p>' % (X(2012.75) + 18, Y(math.log10(4.7e17)) - 12))
    L.append('<p class="lbl lbl-hi a-fade" style="left:%dpx;top:%dpx;width:260px;--i:8">GPT-3 · 3·10²³</p>' % (X(2020.4) + 18, Y(math.log10(3.14e23)) + 8))
    L.append('<p class="lbl lbl-hi a-fade" style="left:%dpx;top:%dpx;width:260px;--i:11">GPT-4 · 2·10²⁵</p>' % (X(2023.2) + 18, Y(math.log10(2.1e25)) + 8))
    L.append('<p class="lbl a-fade" style="left:%dpx;top:30px;width:140px;text-align:right;--i:12">сейчас</p>' % (X(b) - 152))
    L.append('<p class="lbl lbl-fire a-fade" style="left:%dpx;top:%dpx;width:150px;--i:15">2·10²⁹?</p>' % (X(b) + 12, Y(tr(b)) + 22))
    return w, h, '\n'.join(s), '\n'.join(L)


def horizon_chart():
    w, h = 1060, 600
    x0, x1, yt, yb = 104, 1040, 24, 540
    X = lambda yr: x0 + (yr - 2019) / 10 * (x1 - x0)
    Y = lambda lv: yb - lv / 7 * (yb - yt)
    s = ['<svg width="%d" height="%d" viewBox="0 0 %d %d" aria-label="График METR: длина задач, которые ИИ-агенты выполняют с успехом 50%%, выросла с секунд у GPT-2 (2019) до 16+ часов у Claude Mythos Preview (2026); продолжение тренда доходит до рабочего года к концу 2028">' % (w, h, w, h)]
    s.append('<defs><linearGradient id="ha" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF5B1F" stop-opacity="0.30"/><stop offset="1" stop-color="#FF5B1F" stop-opacity="0"/></linearGradient>'
             '<filter id="hg" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="7" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    ticks = [(0, '1 с'), (math.log10(60), '1 мин'), (math.log10(3600), '1 ч'), (math.log10(8 * 3600), '1 день'),
             (math.log10(40 * 3600), '1 нед.'), (math.log10(167 * 3600), '1 мес.'), (math.log10(2000 * 3600), '1 год')]
    for lv, t in ticks:
        op = '0.16' if lv > 4 else '0.09'
        s.append('<path d="M%d %.1fH%d" stroke="#F3EFE7" stroke-opacity="%s" stroke-width="1"%s/>' % (x0, Y(lv), x1, op, ' stroke-dasharray="3 7"' if lv > 4 else ''))
    s.append('<path d="M%d %dV%dH%d" fill="none" stroke="#F3EFE7" stroke-opacity="0.35" stroke-width="2"/>' % (x0, yt, yb, x1))
    pts = [(2019.12, 3.23), (2020.41, 8.64), (2022.2, 36), (2023.2, 239), (2025.15, 3623), (2025.6, 12180), (2026.1, 43128), (2026.27, 57600)]
    P = [(X(a), Y(math.log10(v))) for a, v in pts]
    d = 'M' + 'L'.join('%.1f %.1f' % q for q in P)
    s.append('<path d="%sL%.1f %dL%.1f %dZ" fill="url(#ha)" class="a-fade" style="--i:4"/>' % (d, P[-1][0], yb, P[0][0], yb))
    s.append('<path d="%s" fill="none" stroke="#FF5B1F" stroke-width="5" stroke-linejoin="round" stroke-linecap="round" filter="url(#hg)" pathLength="100" class="draw" style="--i:1"/>' % d)
    rate = 365 / 129 * math.log10(2)  # METR TH1.1: doubling every ~129 days since 2023
    ly = math.log10(57600)
    end_yr = 2026.27 + (ticks[-1][0] - ly) / rate
    s.append('<path d="M%.1f %.1fL%.1f %.1f" fill="none" stroke="#FF8A55" stroke-width="3" stroke-dasharray="10 12" class="a-fade" style="--i:14"/>' % (P[-1][0], P[-1][1], X(end_yr), Y(ticks[-1][0])))
    now = 2026.9
    s.append('<path d="M%.1f %dV%d" stroke="#F3EFE7" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="4 8" class="a-fade" style="--i:12"/>' % (X(now), yt, yb))
    s.append('<circle cx="%.1f" cy="%.1f" r="9" fill="none" stroke="#FF8A55" stroke-width="3" class="a-fade" style="--i:15"/>' % (X(now), Y(ly + rate * (now - 2026.27))))
    for k, q in enumerate(P):
        s.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="#FFE6D8" stroke="#FF5B1F" stroke-width="4" class="a-fade" style="--i:%d"/>' % (q[0], q[1], 8 if k in (0, 3, 4, 5, 7) else 6, 3 + k))
    s.append('</svg>')
    L = []
    for lv, t in ticks:
        L.append('<p class="lbl" style="left:0px;top:%dpx;width:92px;text-align:right">%s</p>' % (Y(lv) - 15, t))
    for yr in (2019, 2021, 2023, 2025, 2027, 2029):
        L.append('<p class="lbl" style="left:%dpx;top:556px;width:100px;text-align:center">%d</p>' % (X(yr) - 50, yr))
    L.append('<p class="lbl lbl-hi a-fade" style="left:%dpx;top:%dpx;width:200px;--i:3">GPT-2 · 3 с</p>' % (P[0][0] + 14, P[0][1] + 6))
    L.append('<p class="lbl lbl-hi a-fade" style="left:%dpx;top:%dpx;width:240px;--i:6">GPT-4 · 4 мин</p>' % (P[3][0] + 16, P[3][1] + 8))
    L.append('<p class="lbl lbl-hi a-fade" style="left:%dpx;top:%dpx;width:340px;--i:7">Claude 3.7 Sonnet · 1 ч</p>' % (P[4][0] + 16, P[4][1] + 8))
    L.append('<p class="lbl lbl-hi a-fade" style="left:%dpx;top:%dpx;width:200px;text-align:right;--i:8">GPT-5 · 3,4 ч</p>' % (P[5][0] - 214, P[5][1] - 44))
    L.append('<p class="lbl lbl-fire a-fade" style="left:%dpx;top:%dpx;width:440px;text-align:right;--i:10">Claude Mythos Preview · 16+ ч</p>' % (P[7][0] - 456, P[7][1] - 46))
    nowh = 10 ** (ly + rate * (now - 2026.27)) / 3600
    L.append('<p class="lbl a-fade" style="left:%dpx;top:30px;width:330px;text-align:right;--i:12">сейчас, по тренду ≈ %d ч</p>' % (X(now) - 342, round(nowh / 5) * 5))
    return w, h, '\n'.join(s), '\n'.join(L), end_yr

# ---------------------------------------------------------------- slides
S = []  # (id, html)

def add(sid, html):
    S.append((sid, html))

# 1. cover
add('cover', sec('cover', 'cover', 'fade',
    embed('cover', 0, 0, 1920, 1080) + '\n'
    '<div class="cover-scrim"></div>\n'
    '<div class="cover-top">' + p('eyebrow a-fade', 'Будущее ИИ · ноябрь 2026', 3) + p('cover-eq a-fade', 'dI/dt = k · I²', 6) + '</div>\n'
    '<div class="cover-lock">\n'
    '<h1 class="cover-t1 a-bloom" style="--i:0">Взрыв</h1>\n'
    + p('cover-t2 a-bloom', 'интеллекта', 1) + '\n'
    + p('lead cover-sub a-rise', 'Будущее ИИ без якорной предвзятости: от кривой вычислений к сингулярности — и дальше', 4) + '\n'
    '</div>\n'))

# 2. prologue — I. J. Good
add('good', sec('good', 'content light', 'fade',
    '<p class="ghost">1965</p>\n' + kick('Пролог') +
    p('quote a-rise', '«…сверхинтеллектуальная машина могла бы конструировать ещё более совершенные машины; тогда, несомненно, произошёл бы „взрыв интеллекта“, и разум человека остался бы далеко позади.»', 0) + '\n' +
    p('quote-2 a-rise', 'Первая сверхинтеллектуальная машина — последнее изобретение, которое человеку когда-либо понадобится сделать.', 2) + '\n'
    '<div class="spacer"></div>\n'
    '<div class="attrib a-rise" style="--i:3">' + p('att-name', 'Ирвинг Джон Гуд') + p('body', 'математик; работал с Аланом Тьюрингом в Блетчли-парке') + '</div>\n' +
    src('I. J. Good, «Speculations Concerning the First Ultraintelligent Machine» (1965) · пер. с англ.')))

def act(sid, num, title, sub, emb, mmid, top):
    lines = title.count('<br>') + 1
    th = round(128 * 1.04 * lines)
    return sec(sid, 'act', 'magic',
        embed(emb, 0, 0, 1920, 1080) + '\n<div class="scrim"></div>\n' +
        p('act-eyebrow a-fade', 'Акт ' + num, 0, 'top:%dpx' % top) + '\n' +
        '<p id="%s" class="act-title a-bloom" style="--i:1;top:%dpx">%s</p>\n' % (mmid, top + 44, title) +
        p('act-sub a-rise', sub, 3, 'top:%dpx' % (top + 44 + th + 36)) + '\n')

# 3. Act I
add('act1', act('act1', 'I', 'Кривая', 'Где мы находимся на экспоненте — в цифрах', 'exp', 'mm-a1', 400))

# 4. compute
w, h, svg, labels = compute_chart()
add('compute', sec('compute', 'content', 'push',
    BACK + kick('Кривая', 'mm-a1') +
    '<h2 class="h2 a-rise">Вычисления для обучения моделей</h2>\n'
    '<div class="duo">\n'
    '<div class="chart a-fade" style="width:%dpx;height:%dpx">\n%s\n%s\n</div>\n' % (w, h, svg, labels) +
    '<div class="side">\n'
    '<div class="stat a-rise" style="--i:3">' + p('num-xl fire hot', '×4–5') + p('body', 'в год растут вычисления на обучение передовых моделей (2010–2024)') + '</div>\n'
    '<div class="stat a-rise" style="--i:4">' + p('num-l', '×4·10⁷') + p('body', 'от AlexNet (2012) до GPT-4 (2023) — примерно в 40 миллионов раз') + '</div>\n'
    '<div class="stat a-rise" style="--i:5">' + p('num-l', '2·10²⁹') + p('body', 'FLOP — обучение, которое, по оценке Epoch AI, будет осуществимо к 2030 году') + '</div>\n'
    '</div>\n</div>\n' +
    src('Epoch AI (2024): тренд, оценки и предел к 2030 году · Brown et al. (2020): GPT-3')))

# 5. horizon
w, h, svg, labels, end_yr = horizon_chart()
add('horizon', sec('horizon', 'content', 'push',
    BACK + kick('Кривая') +
    '<h2 class="h2 a-rise">Горизонт автономных задач</h2>\n'
    '<div class="duo">\n'
    '<div class="chart a-fade" style="width:%dpx;height:%dpx">\n%s\n%s\n</div>\n' % (w, h, svg, labels) +
    '<div class="side">\n'
    '<div class="stat a-rise" style="--i:3">' + p('num-xl fire hot', '×2') + p('body', 'каждые ~4 месяца с 2023 года удваивается длина задач, которые ИИ-агент доводит до конца (раньше — каждые ~6 месяцев)') + '</div>\n'
    '<div class="stat a-rise" style="--i:4">' + p('num-l', '16+ ч') + p('body', 'Claude Mythos Preview, апрель 2026: больше двух рабочих дней специалиста') + '</div>\n'
    '<div class="stat a-rise" style="--i:5">' + p('num-l', '≈2028') + p('body', 'рабочий год (~2000 часов) — если тренд не сломается') + '</div>\n'
    '</div>\n</div>\n' +
    src('METR, Time Horizon 1.1 (2026): длина задачи для человека при 50% успеха ИИ; у верхних точек — широкие интервалы')))

# 6. multipliers
add('stack', sec('stack', 'content', 'push',
    BACK + kick('Кривая') +
    '<h2 class="h2 a-rise">Множители прогресса</h2>\n'
    '<div class="eq">\n'
    '<div class="card a-rise" style="--i:1">' + p('num-xl fire', '×4–5') + '<h3 class="card-t">Вычисления</h3>' + p('body', 'в год: больше чипов, денег и дата-центров под одно обучение') + '</div>\n'
    + p('op a-fade', '×', 2) + '\n'
    '<div class="card a-rise" style="--i:3">' + p('num-xl ion', '×2,8') + '<h3 class="card-t">Алгоритмы</h3>' + p('body', 'в год: тот же результат требует вдвое меньше вычислений каждые ~8 месяцев') + '</div>\n'
    + p('op a-fade', '=', 4) + '\n'
    '<div class="card card-hot a-bloom" style="--i:5">' + p('num-xl hot', '≈×12') + '<h3 class="card-t">Эффективные вычисления</h3>' + p('body', 'в год. При таком темпе за пять лет — примерно ×250' + NB + '000') + '</div>\n'
    '</div>\n'
    '<div class="strip a-rise" style="--i:7">' + p('num-l fire', '÷10') + p('lead strip-t', 'в год дешевеет ответ модели одного и того же уровня: тот же интеллект ежегодно стоит на порядок меньше') + '</div>\n' +
    src('Epoch AI (2024): рост вычислений и алгоритмический прогресс · a16z, «LLMflation» (2024)')))

# 7. benchmarks
rows = [
    ('SWE-bench Verified', 'реальные задачи из репозиториев GitHub', '33%', 'авг 2024', '81%', 'ноя 2025', 33, 81),
    ('GPQA Diamond', 'вопросы уровня PhD по физике, химии, биологии', '≈39%', '2023', '92%', 'ноя 2025', 39, 92),
    ('ARC-AGI-1', 'абстрактные головоломки на обобщение', '5%', '2024', '87,5%', 'дек 2024', 5, 87.5),
    ('FrontierMath', 'исследовательская математика', '<2%', 'ноя 2024', '≈25%', 'дек 2024', 2, 25),
    ('IMO', 'Международная математическая олимпиада', '28/42', '2024 · серебро', '35/42', '2025 · золото', 66.7, 83.3),
]
TW = 520
rh = []
for k, (n, d, b, bd, a, ad, bv, av) in enumerate(rows):
    rh.append('<div class="bt-row a-rise" style="--i:%d">' % (k + 1) +
              '<div class="bt-name">' + p('bt-t', n) + p('body', d) + '</div>' +
              '<div class="bt-v">' + p('bt-num ion', H.escape(b)) + p('bt-d', bd) + '</div>' +
              '<div class="bt-v">' + p('bt-num fire', a) + p('bt-d', ad) + '</div>' +
              '<div class="trk"><div class="bar-a a-wipe" style="width:%dpx;--i:%d"></div><div class="bar-b a-wipe" style="width:%dpx;--i:%d"></div></div>' % (round(TW * av / 100), k + 4, max(6, round(TW * bv / 100)), k + 1) +
              '</div>')
add('bench', sec('bench', 'content', 'fade',
    BACK + kick('Кривая') +
    '<h2 class="h2 a-rise">Сгорание бенчмарков</h2>\n'
    '<div class="bt">\n'
    '<div class="bt-head">' + p('bt-h bt-h-name', 'Тест') + p('bt-h bt-h-v', 'Было') + p('bt-h bt-h-v', 'Стало') + p('bt-h bt-h-bar', 'Доля решённого') + '</div>\n'
    + '\n'.join(rh) + '\n</div>\n' +
    src('Данные разработчиков и бенчмарков: OpenAI, Anthropic, Google DeepMind, ARC Prize, Epoch AI')))

# 8. survey — accent statement
YR = lambda y: round((y - 2040) / 25 * 1300)
add('survey', sec('survey', 'accent', 'fade',
    p('eyebrow eyebrow-ink a-fade', 'Опрос 2' + NB + '778 исследователей ИИ', 0) + '\n'
    '<div class="big-row">' + p('giant-ink a-bloom', '−', 1) + '<p class="giant-ink n">13</p>' + p('disp-ink a-fade', 'лет', 3) + '</div>\n' +
    p('lead-ink a-rise', 'На столько за один год сдвинулась оценка: 50% шанс, что машины без помощи людей превзойдут нас в любой задаче, эксперты теперь видят к 2047 году, а не к 2060-му.', 4) + '\n'
    '<div class="tl a-rise" style="--i:6">'
    '<div class="tl-line"></div>' +
    ''.join('<p class="tl-y" style="left:%dpx">%d</p>' % (YR(y) - 50, y) for y in (2040, 2050, 2060)) +
    '<div class="tl-m tl-m-old" style="left:%dpx"></div>' % (YR(2060) - 16) +
    '<div class="tl-m tl-m-new" style="left:%dpx"></div>' % (YR(2047) - 16) +
    '<p class="tl-lab" style="left:%dpx">2047 · опрос 2023</p>' % (YR(2047) - 150) +
    '<p class="tl-lab tl-lab-old" style="left:%dpx">2060 · опрос 2022</p>' % (YR(2060) - 150) +
    '<x-connector x1="%d" y1="66" x2="%d" y2="66" head="end" route="straight" style="color:#07070D;border-width:4px"></x-connector>' % (YR(2060) - 26, YR(2047) + 30) +
    '</div>\n' +
    '<p class="src src-ink">AI Impacts, «Thousands of AI Authors on the Future of AI» (2024): опросы 2022 и 2023 гг.</p>\n'))

# 9. Act II
add('act2', act('act2', 'II', 'Петля', 'Что происходит, когда ИИ начинает улучшать ИИ', 'vortex', 'mm-a2', 400))

# 10. recursive loop
CX, CY, RR = 1350, 566, 270
RC = RR + 24
ring = ['<svg class="ring a-fade" style="left:%dpx;top:%dpx;--i:1" width="%d" height="%d" viewBox="0 0 %d %d" aria-label="Кольцевая схема рекурсивного самоулучшения">' % (CX - RC, CY - RC, 2 * RC, 2 * RC, 2 * RC, 2 * RC)]
ring.append('<defs><linearGradient id="rg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF5B1F"/><stop offset="1" stop-color="#7A5CFF"/></linearGradient></defs>')
ring.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="url(#rg)" stroke-width="3" stroke-opacity="0.8"/>' % (RC, RC, RR))
ring.append('<circle cx="%d" cy="%d" r="%d" fill="none" stroke="#F3EFE7" stroke-opacity="0.08" stroke-width="1" stroke-dasharray="2 10"/>' % (RC, RC, RR - 70))
for deg in (45, 135, 225, 315):
    th = math.radians(deg)
    px, py = RC + RR * math.sin(th), RC - RR * math.cos(th)
    tx, ty = math.cos(th), math.sin(th)
    nx, ny = -ty, tx
    tip = (px + 14 * tx, py + 14 * ty)
    b1 = (px - 10 * tx + 10 * nx, py - 10 * ty + 10 * ny)
    b2 = (px - 10 * tx - 10 * nx, py - 10 * ty - 10 * ny)
    ring.append('<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="#FF8A55"/>' % (tip + b1 + b2))
ring.append('</svg>')
rot = ''.join('<div class="rot orbit" style="left:%dpx;top:%dpx;animation-delay:%sms"><div class="rot-dot" style="opacity:%s"></div></div>\n' % (CX - RR, CY - RR, d, o)
              for d, o in ((0, '1'), (-90, '0.55'), (-180, '0.3')))
nodes = [
    ('01', 'ИИ-учёный', 'пишет код и ставит эксперименты', CX - 150, CY - RR - 84),
    ('02', 'Быстрее', 'больше экспериментов в сутки', CX + RR - 150, CY - 84),
    ('03', 'Лучше', 'алгоритмы, чипы, данные', CX - 150, CY + RR - 84),
    ('04', 'Умнее', 'следующая модель сильнее', CX - RR - 150, CY - 84),
]
nd = ''.join('<div class="node a-rise" style="left:%dpx;top:%dpx;--i:%d">' % (x, y, 2 + k) + p('node-n', n) + p('node-t', t) + p('node-d', d) + '</div>\n'
             for k, (n, t, d, x, y) in enumerate(nodes))
add('loop', sec('loop', 'content', 'push',
    BACK + kick('Петля', 'mm-a2') + '\n'.join(ring) + '\n' + rot + nd +
    p('ring-c a-fade', 'каждый<br>виток<br>короче', 6, 'left:%dpx;top:%dpx' % (CX - 100, CY - 46)) + '\n'
    '<div class="lcol">\n'
    '<h2 class="h2 a-rise">Рекурсивное самоулучшение</h2>\n' +
    p('lead a-rise', 'Когда ИИ выполняет работу исследователя ИИ, каждое улучшение ускоряет следующее. Это механизм Гуда — теперь с конкретными деталями: код, эксперименты, чипы.', 1) + '\n'
    '<div class="qcard a-rise" style="--i:2">' + p('qcard-l', 'Главный вопрос') + p('body', 'Что закончится раньше — идеи или вычисления для экспериментов? В сценарии AI 2027 ускорение упирается именно в вычисления.') + '</div>\n'
    '</div>\n'))

# 11. math of the explosion
add('math', sec('math', 'content', 'push',
    BACK + kick('Петля') + embed('race', 940, 196, 852, 724) + '\n'
    '<div class="lcol" style="width:760px">\n'
    '<h2 class="h2 a-rise">Математика взрыва</h2>\n'
    '<div class="fxs">'
    '<div class="fx a-rise" style="--i:1">' + p('fx-l', 'линейно', None, 'color:#8C879C') + p('fx-f', 'dI/dt = k') + '</div>'
    '<div class="fx a-rise" style="--i:2">' + p('fx-l ion', 'экспонента') + p('fx-f', 'dI/dt = k · I') + '</div>'
    '<div class="fx a-rise" style="--i:3">' + p('fx-l fire', 'гипербола') + p('fx-f', 'dI/dt = k · I²') + '</div>'
    '</div>\n' +
    p('fx-sol a-rise', 'I(t) = I₀ / (1 − k·I₀·t)<br>→ ∞ при t* = 1 / (k·I₀)', 4) + '\n' +
    p('lead a-rise', 'Если система улучшает себя сверхпропорционально, рост уходит в бесконечность за конечное время. Остановить его могут только физические пределы.', 5) + '\n'
    '</div>\n'))

# 12. AI 2027 multiplier
bars = [('×1,5', 'нач. 2026', 'Agent-1', 1.5), ('×3', 'янв 2027', 'Agent-2', 3), ('×4', 'мар 2027', 'Agent-3', 4), ('×10', 'июн 2027', '', 10), ('×50', 'сен 2027', 'Agent-4', 50)]
TH = 440
bh = ''.join('<div class="mcol">' + p('mval a-fade' + (' fire' if v >= 50 else ''), t, 4 + k) +
             '<div class="mbar%s a-grow" style="height:%dpx;--i:%d"></div></div>' % (' mbar-hot' if v >= 50 else '', round(math.log10(v) / 2 * TH), k)
             for k, (t, d, nme, v) in enumerate(bars))
bl = ''.join('<div class="mlab">' + p('mlab-d', d) + p('mlab-n', nme or '—') + '</div>' for (t, d, nme, v) in bars)
add('multiplier', sec('multiplier', 'content', 'push',
    BACK + kick('Петля') +
    '<h2 class="h2 a-rise">Множитель скорости исследований</h2>\n'
    '<div class="duo">\n'
    '<div class="mchart a-fade" style="--i:1">\n'
    '<div class="mgrid" style="top:0px"></div><div class="mgrid" style="top:%dpx"></div>\n' % (TH // 2) +
    '<p class="lbl" style="left:0px;top:-15px;width:80px;text-align:right">×100</p>'
    '<p class="lbl" style="left:0px;top:%dpx;width:80px;text-align:right">×10</p>' % (TH // 2 - 15) +
    '<p class="lbl" style="left:0px;top:%dpx;width:80px;text-align:right">×1</p>\n' % (TH - 15) +
    '<div class="mtrack" style="height:%dpx">%s</div>\n' % (TH, bh) +
    '<div class="mlabels">%s</div>\n' % bl +
    '</div>\n'
    '<div class="side">\n'
    '<div class="stat a-rise" style="--i:4">' + p('mq', '«…годовой объём алгоритмического прогресса — каждую неделю»') + p('body', 'сентябрь 2027 в сценарии: исследования ведёт Agent-4') + '</div>\n'
    '<div class="stat a-rise" style="--i:5">' + p('num-l', '300' + NB + '000') + p('body', 'копий Agent-4, каждая думает примерно в 50 раз быстрее человека') + '</div>\n'
    '<div class="stat a-rise" style="--i:6">' + p('body dim', 'Это сценарий, а не прогноз. 2027 был для авторов самым вероятным годом; их медианные оценки позже.') + '</div>\n'
    '</div>\n</div>\n' +
    src('Сценарий AI 2027: Кокотайло, Александер, Ларсен, Лифланд, Дин (2025) · ai-2027.com')))

# 13. copies
add('copies', sec('copies', 'content', 'push',
    BACK + kick('Петля') + embed('copies', 960, 196, 832, 724) + '\n'
    '<div class="lcol" style="width:760px">\n'
    '<h2 class="h2 a-rise">Страна гениев в дата-центре</h2>\n' +
    p('lead lead-hi a-rise', '«Ресурсы, на которых модель обучали, можно перенаправить на запуск миллионов её экземпляров, а воспринимать информацию и действовать она сможет примерно в 10–100 раз быстрее человека.»', 1) + '\n' +
    p('body a-rise', 'Дарио Амодеи, CEO Anthropic · «Machines of Loving Grace», 2024 · пер. с англ.', 2) + '\n'
    '<div class="qcard a-rise" style="--i:3">' + p('qcard-l', 'Сценарий AI 2027 · март 2027') + p('body', '200' + NB + '000 копий Agent-3 работают параллельно — как 50' + NB + '000 лучших программистов, ускоренных в 30 раз.') + '</div>\n'
    '</div>\n'))

# 14. speed of thought
def cmp_block(label, ratio, a, av, b, bv, i):
    return ('<div class="cmpb a-rise" style="--i:%d">' % i +
            '<div class="cmp-h">' + p('cmp-l', label) + p('cmp-x fire', ratio) + '</div>'
            '<div class="cb">' + p('cb-n', a) + '<div class="cb-trk"><div class="cb-bar cb-human"></div></div>' + p('cb-v', av) + '</div>'
            '<div class="cb">' + p('cb-n', b) + '<div class="cb-trk"><div class="cb-bar cb-machine a-wipe" style="--i:%d"></div></div>' % (i + 2) + p('cb-v', bv) + '</div>'
            '</div>\n')
add('speed', sec('speed', 'content', 'fade',
    BACK + kick('Петля') +
    '<h2 class="h2 a-rise">Скорость мысли</h2>\n' +
    cmp_block('Частота срабатывания', '×10⁷', 'Нейрон', '~200 Гц', 'Процессор', '~2 ГГц', 1) +
    cmp_block('Скорость сигнала', '×2,5·10⁶', 'Аксон', '~120 м/с', 'Свет', '~300' + NB + '000 км/с', 2) +
    '<div class="tiles">\n'
    '<div class="tile a-rise" style="--i:5"><div class="trow"><p class="num-xl fire hot n">53</p>' + p('num-l', 'мин') + '</div>' + p('body', 'длится год субъективных размышлений при ускорении ×10' + NB + '000') + '</div>\n'
    '<div class="tile a-rise" style="--i:6"><div class="trow"><p class="num-xl fire hot n">32</p>' + p('num-l', 'с') + '</div>' + p('body', 'длится тот же год при ускорении ×1' + NB + '000' + NB + '000') + '</div>\n'
    '</div>\n' +
    src('Н. Бостром, «Superintelligence» (2014), гл. 3 · расчёт: 525' + NB + '600 минут в году ÷ 10' + NB + '000 ≈ 53')))

# 15. Act III
add('act3', act('act3', 'III', 'Горизонт<br>событий', 'Что за ним — если отпустить привычные якоря', 'bh', 'mm-a3', 330))

# 16. economy doubling
GW = 900
def gx(yrs):
    return round((math.log10(yrs) + 2) / 8 * GW)
grow_rows = [('Охотники-собиратели', '~224' + NB + '000 лет', 224000, ''), ('Земледелие', '~909 лет', 909, ''),
             ('Индустрия — сегодня', '~15 лет', 15, ''), ('Следующий режим?', '~2 недели', 2 / 52.18, 'g-next')]
gr = ''.join('<div class="g-row a-rise" style="--i:%d">' % (k + 1) + p('g-n' + (' fire' if cl else ''), n) +
             '<div class="g-trk"><div class="g-bar %s a-wipe" style="width:%dpx;--i:%d"></div></div>' % (cl, gx(v), k + 2) +
             p('g-v' + (' fire' if cl else ''), t) + '</div>\n'
             for k, (n, t, v, cl) in enumerate(grow_rows))
gt = ''.join('<p class="lbl" style="left:%dpx;top:0px;width:160px;text-align:center">%s</p>' % (gx(v) - 80, t)
             for v, t in ((1 / 52.18, '1 нед.'), (1, '1 год'), (100, '100 лет'), (10000, '10' + NB + '000 лет'), (1000000, '1 млн лет')))
add('growth', sec('growth', 'content', 'push',
    BACK + kick('Горизонт событий', 'mm-a3') +
    '<h2 class="h2 a-rise">Время удвоения экономики</h2>\n' +
    p('lead a-rise', 'Каждый прошлый переход сокращал время удвоения мировой экономики в 60–250 раз. Модель Хэнсона для следующего режима даёт недели.', 1) + '\n'
    '<div class="g-box">\n' + gr + '<div class="g-axis">' + gt + '</div>\n</div>\n'
    '<div class="strip a-rise" style="--i:7">' + p('num-l fire', '30%') + p('lead strip-t', 'роста ВВП в год — порог «взрывного роста» у Тома Дэвидсона: мировая экономика удваивалась бы каждые ~2,6 года') + '</div>\n' +
    src('Р. Хэнсон, «Long-Term Growth As A Sequence of Exponential Modes» (2000) · Т. Дэвидсон, Open Philanthropy (2021)')))

# 17. compressed century
goals = [('Инфекции', 'надёжная профилактика и лечение почти всех природных инфекций'),
         ('Рак', 'устранение большинства видов рака'),
         ('Гены', 'эффективная профилактика и лечение генетических болезней'),
         ('Альцгеймер', 'предотвращение болезни'),
         ('Жизнь ×2', 'удвоение продолжительности жизни — до ~150 лет')]
add('century', sec('century', 'content', 'push',
    BACK + kick('Горизонт событий') +
    '<h2 class="h2 a-rise">Сжатый век</h2>\n'
    '<div class="cent">\n'
    '<div class="c-row a-rise" style="--i:1">' + p('c-l', 'Без ИИ') + '<div class="c-trk"><div class="c-bar c-old"></div></div>' + p('c-v', '50–100 лет') + '</div>\n'
    '<div class="c-row a-rise" style="--i:2">' + p('c-l fire', 'С мощным ИИ') + '<div class="c-trk"><div class="c-bar c-new a-wipe" style="--i:4"></div></div>' + p('c-v fire', '5–10 лет') + '</div>\n'
    '</div>\n' +
    p('lead a-rise', 'Столько прогресса биологии и медицины Дарио Амодеи предлагает уместить в одно десятилетие. Его список целей:', 3) + '\n'
    '<div class="goals">' + ''.join('<div class="goal a-rise" style="--i:%d">' % (5 + k) + '<h3 class="card-t">%s</h3>' % t + p('body', d) + '</div>' for k, (t, d) in enumerate(goals)) + '</div>\n' +
    src('Д. Амодеи, «Machines of Loving Grace» (2024): 50–100 лет прогресса биологии — за 5–10 лет')))

# 18. Kardashev
lad = [('III', '~10³⁷ Вт', 'вся галактика'), ('II', '3,8·10²⁶ Вт', 'вся звезда — рой Дайсона'),
       ('I', '~10¹⁶–10¹⁷ Вт', 'энергия целой планеты'), ('Мы', '~2·10¹³ Вт', 'K ≈ 0,73 — человечество сегодня')]
ld = ''.join('<div class="k-row a-rise" style="--i:%d">' % (k + 1) + ('<div class="k-dot pulse"></div>' if k == 3 else '<div class="k-dot"></div>') +
             p('k-t' + (' fire' if k == 3 else ''), t) + p('k-p', pw) + p('k-d', d) + '</div>\n' for k, (t, pw, d) in enumerate(lad))
add('kardashev', sec('kardashev', 'content', 'push',
    BACK + kick('Горизонт событий') + embed('dyson', 1000, 196, 792, 724) + '\n'
    '<div class="lcol" style="width:820px">\n'
    '<h2 class="h2 a-rise">Шкала Кардашёва</h2>\n'
    '<div class="k-lad">\n' + ld + '</div>\n'
    '<div class="stat a-rise" style="--i:6">' + p('num-l fire', '2·10²⁵') + p('body', 'мозгов по 20 Вт можно питать светом одного Солнца — в ~2·10¹⁵ раз больше, чем сейчас живёт людей') + '</div>\n'
    '</div>\n' +
    src('Н. Кардашёв (1964); шкала К. Сагана: K = (lg P − 6) / 10 · светимость Солнца 3,8·10²⁶ Вт')))

# 19. limits of computation
RL, RW = 0, 1600
rx = lambda lv: round(RL + (lv - 15) / 36 * RW)
ruler = ['<svg width="1664" height="60" viewBox="0 0 1664 60" aria-label="Логарифмическая шкала операций в секунду от 10 в 15-й до 10 в 51-й степени">']
ruler.append('<defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#4CC3FF"/><stop offset="1" stop-color="#FF5B1F"/></linearGradient></defs>')
ruler.append('<rect x="16" y="26" width="1600" height="8" rx="4" fill="url(#lg)" opacity="0.85"/>')
for lv in range(15, 52, 3):
    ruler.append('<rect x="%d" y="%d" width="2" height="%d" fill="#F3EFE7" opacity="0.4"/>' % (16 + rx(lv) - 1, 14 if lv % 9 == 6 else 20, 32 if lv % 9 == 6 else 20))
for lv, col in ((15, '#4CC3FF'), (24.9, '#F3EFE7'), (50.7, '#FF5B1F')):
    ruler.append('<circle cx="%d" cy="30" r="13" fill="%s" stroke="#07070D" stroke-width="4"/>' % (16 + rx(lv), col))
ruler.append('</svg>')
add('limits', sec('limits', 'content', 'push',
    BACK + kick('Горизонт событий') +
    '<h2 class="h2 a-rise">Пределы вычислений</h2>\n'
    '<div class="panels">\n'
    '<div class="card a-rise" style="--i:1">' + p('qcard-l', 'Энергия на операцию') + p('num-xl ion', '~10⁸×') + p('body', 'столько ещё можно экономить: H100 тратит ~7·10⁻¹³ Дж на FLOP, а предел Ландауэра при 300 K — ~3·10⁻²¹ Дж на бит. Сравнение грубое, но порядок честный.') + '</div>\n'
    '<div class="card card-hot a-bloom" style="--i:2">' + p('qcard-l', 'Предельный ноутбук · 1 кг') + p('num-xl hot', '5·10⁵⁰') + p('body', 'операций в секунду допускает физика для килограмма вещества (С. Ллойд, 2000) — ~7·10²⁵ раз больше, чем все мозги человечества вместе.') + '</div>\n'
    '</div>\n'
    '<div class="ruler a-rise" style="--i:4">\n' + '\n'.join(ruler) + '\n'
    '<p class="lbl lbl-hi" style="left:%dpx;top:64px;width:300px">H100 · ~10¹⁵</p>' % (rx(15) + 0) +
    '<p class="lbl lbl-hi" style="left:%dpx;top:64px;width:460px;text-align:center">все мозги человечества · ~10²⁵</p>' % (16 + rx(24.9) - 230) +
    '<p class="lbl lbl-fire" style="left:%dpx;top:64px;width:400px;text-align:right">1 кг на пределе · 5·10⁵⁰</p>' % (16 + rx(50.7) - 400 + 14) +
    '<p class="lbl" style="left:%dpx;top:102px;width:600px;text-align:center">операций в секунду, логарифмическая шкала</p>' % (16 + rx(33) - 300) +
    '</div>\n' +
    src('Landauer (1961) · Lloyd, Nature (2000) · H100: ~10¹⁵ FLOP/с, 700 Вт · мозг ≈ 10¹⁵ FLOP/с (Carlsmith, 2020)')))

# 20. scenario
eras = [('2026', 'Сейчас', 'Агенты держат задачи на 10+ часов; ИИ пишет код для следующего ИИ.'),
        ('2027–28', 'ИИ-учёный', 'Автоматизированный исследователь: тысячи копий ставят эксперименты круглосуточно.'),
        ('2028–30', 'Взрыв', 'Годы алгоритмического прогресса — за недели. Появляется сверхинтеллект.'),
        ('2030-е', 'Сжатый век', 'Лекарства, материалы, энергия; роботы строят заводы роботов; рост ВВП 30%+ в год.'),
        ('2040+', 'Звёздный масштаб', 'Самовоспроизводящиеся фабрики в космосе, первые элементы роя Дайсона.')]
er = ''.join('<div class="era%s">' % ('' if k == 0 else ' fragment') + '<div class="era-dot%s"></div>' % (' pulse' if k == 0 else '') +
             p('era-y' + (' fire' if k else ''), y) + p('era-t', t) + p('body', d) + '</div>\n' for k, (y, t, d) in enumerate(eras))
add('scenario', sec('scenario', 'content', 'fade',
    BACK + kick('Горизонт событий') +
    '<h2 class="h2 a-rise">Сценарий без якорей</h2>\n' +
    p('warn a-fade', 'Спекуляция: тренды выше, продолженные без поправки на скепсис. Не прогноз.', 1) + '\n'
    '<div class="eras a-rise" style="--i:2"><div class="era-line"></div>\n' + er + '</div>\n'))

# 21. Act IV
add('act4', act('act4', 'IV', 'Развилка', 'Последнее изобретение и вопрос контроля', 'branch', 'mm-a4', 400))

# 22. CAIS statement
signers = [('Джеффри', 'Хинтон', 'Нобелевская премия по физике, 2024'), ('Йошуа', 'Бенджио', 'премия Тьюринга, 2018'),
           ('Демис', 'Хассабис', 'Google DeepMind; Нобелевская премия по химии, 2024'), ('Сэм', 'Альтман', 'OpenAI'), ('Дарио', 'Амодеи', 'Anthropic')]
sg = ''.join('<div class="sig a-rise" style="--i:%d">' % (3 + k) + p('sig-f', f) + p('sig-l', l) + p('sig-r', r) + '</div>' for k, (f, l, r) in enumerate(signers))
add('risk', sec('risk', 'content light', 'push',
    kick('Развилка', 'mm-a4') +
    p('quote a-rise', '«Снижение риска вымирания из-за ИИ должно стать глобальным приоритетом наряду с другими рисками общественного масштаба, такими как пандемии и ядерная война.»', 0) + '\n' +
    p('quote-2 a-rise', 'Одно предложение, 22 слова. Его подписали те, кто строит эти системы:', 1) + '\n'
    '<div class="spacer"></div>\n'
    '<div class="sigs">' + sg + '</div>\n' +
    src('Center for AI Safety, «Statement on AI Risk», 30 мая 2023 · пер. с англ.')))

# 23. three branches
CH, CG = 168, 24
cards = [('Изобилие', 'fire', 'Сжатый век: болезни отступают, энергия и вещество дешевеют, работа становится выбором, а не необходимостью.'),
         ('Потеря контроля', 'ion', 'Системы преследуют цели, которых мы не выбирали, и действуют быстрее, чем мы успеваем понять и исправить.'),
         ('Чужое будущее', 'paper', 'Цифровые умы, экономика машин для машин, новые вопросы о сознании и правах — без готовых ответов.')]
COLS = {'fire': '#FF5B1F', 'ion': '#4CC3FF', 'paper': '#F3EFE7'}
fh = 3 * CH + 2 * CG
fs = ['<svg width="420" height="%d" viewBox="0 0 420 %d" aria-label="Одна линия разветвляется на три">' % (fh, fh)]
r0 = (24, fh / 2)
for k, (t, col, d) in enumerate(cards):
    ty = k * (CH + CG) + CH / 2
    c1, c2, e = (180, r0[1]), (240, ty), (420, ty)
    dpath = 'M%.0f %.0f C%.0f %.0f %.0f %.0f %.0f %.0f' % (r0[0], r0[1], c1[0], c1[1], c2[0], c2[1], e[0], e[1])
    rel = 'M0 0 C%.0f %.0f %.0f %.0f %.0f %.0f' % (c1[0] - r0[0], c1[1] - r0[1], c2[0] - r0[0], c2[1] - r0[1], e[0] - r0[0], e[1] - r0[1])
    fs.append('<path d="%s" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round" pathLength="100" class="draw" style="--i:%d"/>' % (dpath, COLS[col], 1 + k))
    fs.append('<circle cx="%.0f" cy="%.0f" r="7" fill="%s"><animateMotion dur="%.1fs" begin="0s" repeatCount="indefinite" path="%s"/></circle>' % (r0[0], r0[1], COLS[col], 2.6 + 0.4 * k, rel))
fs.append('<circle cx="%.0f" cy="%.0f" r="14" fill="#FFE6D8" stroke="#FF5B1F" stroke-width="5"/>' % r0)
fs.append('</svg>')
cd = ''.join('<div class="fcard fragment fc-%s">' % col + '<h3 class="card-t" style="color:%s">%s</h3>' % (COLS[col], t) + p('body', d) + '</div>\n' for t, col, d in cards)
add('fork', sec('fork', 'content', 'fade',
    BACK + kick('Развилка') +
    '<h2 class="h2 a-rise">Три ветви</h2>\n'
    '<div class="frow"><div class="fsvg a-fade" style="--i:1">' + '\n'.join(fs) + '</div>\n<div class="fcards">\n' + cd + '</div></div>\n'))

# 24. finale
add('final', sec('final', 'final', None,
    embed('galaxy', 0, 0, 1920, 1080) + '\n<div class="scrim"></div>\n' +
    p('eyebrow a-fade', 'Финал', 0) + '\n' +
    p('final-t a-bloom', 'Последнее<br>изобретение', 1) + '\n' +
    p('lead final-q a-rise', '«…первая сверхинтеллектуальная машина — последнее изобретение, которое человеку когда-либо понадобится сделать, при условии, что машина окажется достаточно послушной, чтобы подсказать нам, как держать её под контролем.»', 3) + '\n' +
    p('body a-rise', 'Ирвинг Джон Гуд, 1965', 4) + '\n'))

# ---------------------------------------------------------------- write deck
order = [sid for sid, _ in S]
for sid, html in S:
    assert re.match(r'^[A-Za-z0-9_-]{1,64}$', sid)
    with open(os.path.join(PJ, 'slides', sid + '.html'), 'w', encoding='utf-8') as f:
        f.write(html)

FONT_HREF = {
    'unbounded': ('Unbounded', 'https://fonts.googleapis.com/css2?family=Unbounded:wght@300..900&display=swap'),
    'inter': ('Inter', 'https://fonts.googleapis.com/css2?family=Inter:wght@400..700&display=swap'),
    'jetbrains-mono': ('JetBrains Mono', 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400..700&display=swap'),
}
deck = {
    'v': 5,
    'createdOnFiles': {'v': 1, 'at': '2026-11-27T12:00:00Z'},
    'lists': 'css',
    'format': {'v': 1, 'shared': ['project/deck.css']},
    'title': 'Взрыв интеллекта',
    'cover': 'cover',
    'order': order,
    'sections': {
        's0': {'description': 'Пролог: идея интеллектуального взрыва, 1965', 'start': 'cover'},
        's1': {'description': 'Кривая: вычисления, горизонт задач и бенчмарки растут экспоненциально', 'start': 'act1'},
        's2': {'description': 'Петля: ИИ ускоряет исследования ИИ, и рост становится сверхэкспоненциальным', 'start': 'act2'},
        's3': {'description': 'Горизонт событий: экономика, биология и энергия после взрыва', 'start': 'act3'},
        's4': {'description': 'Развилка: риск, три ветви будущего и вопрос контроля', 'start': 'act4'},
    },
    'faces': {k: {'family': v[0], 'href': v[1]} for k, v in FONT_HREF.items()},
    'designSystems': [],
}
with open(os.path.join(PJ, 'deck.json'), 'w', encoding='utf-8') as f:
    json.dump(deck, f, ensure_ascii=False, indent=1)

css = open(os.path.join(SRC, 'deck.css'), encoding='utf-8').read()
with open(os.path.join(PJ, 'deck.css'), 'w', encoding='utf-8') as f:
    f.write(css)

# ---------------------------------------------------------------- previews
VIEWER_CSS = '''* { margin: 0 }
body { font: 32px/1.2 sans-serif; background:#222 }
body > section { width: 1920px !important; height: 1080px !important; overflow: hidden !important; box-sizing: border-box !important; position: relative; isolation: isolate }
section[hidden], aside, noscript { display: none !important }
h1 { font-size: 96px; font-weight: 600 } h2 { font-size: 64px; font-weight: 600 } h3 { font-size: 44px; font-weight: 600 }
p, li, h1, h2, h3, td, th { overflow-wrap: break-word; text-wrap: pretty }
x-shape, x-icon, x-embed { display: block }
x-connector { display:none }
'''
links = ''.join('<link rel="stylesheet" href="%s">' % v[1] for v in FONT_HREF.values())

def to_iframe(html):
    def rep(m):
        style, inner = m.group(1), m.group(2)
        return '<iframe style="%s;border:0;background:transparent" srcdoc="%s"></iframe>' % (style, H.escape(inner, quote=True))
    return re.sub(r'<x-embed style="([^"]*)">(.*?)</x-embed>', rep, html, flags=re.S)

def page(sections, extra_css=''):
    return ('<!DOCTYPE html><html><head><meta charset="utf-8">' + links +
            '<style>' + VIEWER_CSS + extra_css + '</style><style>' + css + '</style></head><body>' + sections + '</body></html>')

for sid, html in S:
    with open(os.path.join(PV, 's-' + sid + '.html'), 'w', encoding='utf-8') as f:
        f.write(page(re.sub(r'(class="[^"]*\bfragment)\b', r'\1 visible', to_iframe(html))))
with open(os.path.join(PV, 'all.html'), 'w', encoding='utf-8') as f:
    f.write(page(''.join(to_iframe(h) for _, h in S)))

print('slides:', len(S))
for k, v in sorted(EMBED_SIZES.items()):
    print('embed %-8s %6d B' % (k, v))
for sid, html in S:
    n = len(re.findall(r'<(p|div|h1|h2|h3|svg|x-embed|x-connector|img|path|circle|rect)\b', html))
    print('%-11s %6d B  ~%d elems' % (sid, len(html.encode()), n))
print('horizon trend reaches 1 work-year at', round(end_yr, 2))

# ---------------------------------------------------------------- local presenter (present.html)
def connector_svg(m):
    a = dict(re.findall(r'(\w[\w-]*)="([^"]*)"', m.group(0)))
    x1, y1, x2, y2 = (float(a[k]) for k in ('x1', 'y1', 'x2', 'y2'))
    col = re.search(r'color:([^;"]+)', a.get('style', '')).group(1) if 'color:' in a.get('style', '') else '#F3EFE7'
    bw = re.search(r'border-width:(\d+)', a.get('style', ''))
    sw = int(bw.group(1)) if bw else 2
    L = math.hypot(x2 - x1, y2 - y1) or 1
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    hl = 6 + sw * 3
    bx, by = x2 - ux * hl, y2 - uy * hl
    return ('<svg style="position:absolute;left:0;top:0;overflow:visible" width="1" height="1" aria-hidden="true">'
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%d"/>'
            '<path d="M%.1f %.1fL%.1f %.1fL%.1f %.1fZ" fill="%s"/></svg>'
            % (x1, y1, bx, by, col, sw, x2, y2, bx - uy * hl * 0.6, by + ux * hl * 0.6, bx + uy * hl * 0.6, by - ux * hl * 0.6, col))

def presenter_section(html):
    def emb(m):
        return ('<iframe class="emb" sandbox="allow-scripts" style="%s" data-doc="%s"></iframe>'
                % (m.group(1), H.escape(m.group(2), quote=True)))
    html = re.sub(r'<x-embed style="([^"]*)">(.*?)</x-embed>', emb, html, flags=re.S)
    html = re.sub(r'<x-connector\b[^>]*></x-connector>', connector_svg, html)
    return html

tpl = open(os.path.join(SRC, 'presenter.html'), encoding='utf-8').read()
present = (tpl.replace('{{FONTS}}', links)
              .replace('{{CSS}}', css)
              .replace('{{SLIDES}}', '\n'.join(presenter_section(h) for _, h in S)))
with open(os.path.join(SP, 'index.html'), 'w', encoding='utf-8') as f:
    f.write(present)
print('presenter:', os.path.join(SP, 'index.html'), len(present.encode()) // 1024, 'KB')
