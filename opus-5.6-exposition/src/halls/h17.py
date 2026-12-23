import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _mat, _n, _coords
V = sys.argv[-1] if sys.argv[-1] in ('d1', 'd10', 'd100', 'd1000') else 'd1'
# Зал 17. EV 11. «Тысяча дней»: бумажный театр. Всё, что вымысел, вырезано из бумаги.
F, EY, EZ, VX, VY = 1300, -8, 1.6, 1040, 560
start('h17', f=F, eye=(0, EY, EZ), vp=(VX, VY), groups=('amb', 'stage', 'door'), bounces=6, clamp=5)
rng = np.random.default_rng(17)
FL = EZ - (742 - VY) * (-.42 - EY) / F                      # высота пола сцены

# ---------- инструменты: рисуем в экранных пикселях, режем на нужной глубине ----------
def k(y): return (y - EY) / F
def sc(P, y): return [((X - VX) * k(y), EZ - (Y - VY) * k(y)) for X, Y in P]
def fy(y): return VY + (EZ - FL) / k(y)                     # экранный Y пола сцены на глубине y
def ccw(P):
    a = np.array(P); s = np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]); return P if s > 0 else P[::-1]
def card(P, y, mat, holes=(), t=.012, bevel=.0022, **kw):
    """Лист картона: P — контур или список контуров в пикселях экрана."""
    many = isinstance(P[0][0], (list, tuple, np.ndarray)); P = P if many else [P]
    if mat.name.startswith('lit'): kw.setdefault('group', 'stage')               # без группы свечение листа потерялось бы
    return prism([ccw(sc(q, y)) for q in P], [ccw(sc(h, y)) for h in holes], t, 'y', (0, y, 0), bevel, mat, **kw)
def spl(P, n=8):
    """Гладкий контур через точки; точка с третьим элементом — острый угол."""
    m = len(P); out = []; g = lambda i: np.array(P[i % m][:2], float); c = lambda i: len(P[i % m]) > 2
    for i in range(m):
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        t1 = (p2 - p0) / 2 if not c(i) else (p2 - p1) * .6; t2 = (p3 - p1) / 2 if not c(i + 1) else (p2 - p1) * .6
        for u in np.arange(n) / n: out.append(tuple((2*u**3 - 3*u*u + 1) * p1 + (u**3 - 2*u*u + u) * t1 + (3*u*u - 2*u**3) * p2 + (u**3 - u*u) * t2))
    return out
def ribbon(P, w, n=10, cap=True):
    """Полоска вдоль линии; w — ширина или функция от 0..1."""
    P = np.array(P, float)
    if n > 1:
        Q = [2 * P[0] - P[1], *P, 2 * P[-1] - P[-2]]; o = []
        for i in range(1, len(Q) - 2):
            for u in np.arange(n) / n: a, b, c, d = Q[i - 1:i + 3]; o.append(.5 * (2*b + (c - a)*u + (2*a - 5*b + 4*c - d)*u*u + (3*b - a - 3*c + d)*u**3))
        P = np.array(o + [P[-1]])
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); u = np.linspace(0, 1, len(P)); W_ = np.array([w(a) if callable(w) else w for a in u]) / 2
    L = P + N * W_[:, None]; R_ = P - N * W_[:, None]
    def capf(c, t, nn, r): return [tuple(c + r * (math.cos(a) * nn + math.sin(a) * t)) for a in np.linspace(0, math.pi, 8)[1:-1]] if cap else []
    return [tuple(q) for q in L] + capf(P[-1], T[-1], N[-1], W_[-1]) + [tuple(q) for q in R_[::-1]] + capf(P[0], -T[0], -N[0], W_[0])
def at(P, X, Y, s, flip=1, rot=0):
    """Фигура в своих единицах (y вверх) -> экран."""
    c, d = math.cos(rot), math.sin(rot); return [(X + s * (flip * a * c - b * d), Y - s * (flip * a * d + b * c)) for a, b in P]
def circ(X, Y, r, n=40): return circp(X, Y, r, n)
def rect(X0, Y0, X1, Y1): return rectp(X0, Y0, X1, Y1)
def arch(cx, w, h, Yb, n=24): return [(a, Yb - b) for a, b in archp(cx, w, h, 0, n)]
def thread(X, Y0, Y1, y, mat): a = sc([(X, Y0), (X, Y1)], y); tube([(a[0][0], y, a[0][1]), (a[1][0], y, a[1][1])], .0022, mat, res=2)
@cache
def lit(color, e=.15, through=.35):
    """Бумага с лёгким внутренним свечением: подсветка листа без шума."""
    e *= PAL.get('k', 1); m = paper(color, through).copy(); m.name = 'lit'; nt = m.node_tree; o = nt.nodes['Material Output']; s = o.inputs['Surface'].links[0].from_socket; em = _n(nt, 'Emission'); em.inputs[0].default_value = (*hexc(color), 1); 
    mr = _n(nt, 'MapRange'); sp = _n(nt, 'SeparateXYZ'); nt.links.new(_coords(nt), sp.inputs[0]); nt.links.new(sp.outputs[1], mr.inputs[0]); mr.inputs[1].default_value = FL; mr.inputs[2].default_value = FL + 2.7; mr.inputs[3].default_value = e * 1.9; mr.inputs[4].default_value = e * .5; nt.links.new(mr.outputs[0], em.inputs[1]); ad = _n(nt, 'AddShader'); nt.links.new(s, ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], o.inputs['Surface']); return m
def glow(P, y, stops, C, r, stretch=1.0, holes=(), t=.01, **kw):
    """Задник: светящийся градиент от точки C (экран) с радиусом r пикселей. stops = [(доля, цвет, яркость)]."""
    m, nt, b = _mat('glow'); nt.nodes.remove(b); o = nt.nodes['Material Output']; mp = _n(nt, 'Mapping'); c = sc([C], y)[0]; q = 1 / (r * k(y)); mp.inputs['Scale'].default_value = (q, q * stretch, 0); mp.inputs['Location'].default_value = (-c[0] * q, -c[1] * q * stretch, 0); nt.links.new(_coords(nt), mp.inputs[0])
    ln = _n(nt, 'VectorMath', operation='LENGTH'); nt.links.new(mp.outputs[0], ln.inputs[0]); rp = _n(nt, 'ValToRGB'); nt.links.new(ln.outputs['Value'], rp.inputs[0]); e = rp.color_ramp.elements; e.remove(e[1]); rp.color_ramp.interpolation = 'EASE'
    for i, (p, col, s) in enumerate(stops): x = e[0] if i == 0 else e.new(p); x.position = p; x.color = (*[v * s for v in hexc(col)], 1)
    em = _n(nt, 'Emission'); nt.links.new(rp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0]); return card(P, y, m, holes, t, .0005, group='stage', **kw)

# ---------- палитра дней ----------
PAL = dict(
    d1=dict(deep='#B4560F', mid='#EC9C22', light='#FACB55', pale='#FFE3A0', white='#FFF3D6', led='#FFB23E', bg=[(0, '#FFE9A0', 3.4), (.42, '#FFC23E', 2.7), (1, '#F58418', 1.7)], C=(960, 330), r=470),
    d10=dict(deep='#0F6E5B', mid='#2FA98B', light='#74D3B2', pale='#BCF0D8', white='#F0FFF7', led='#5FEBBB', bg=[(0, '#DDFFE8', 3.2), (.45, '#74E6B8', 2.4), (1, '#16A57F', 1.4)], C=(960, 380)),
    d100=dict(deep='#A82A5C', mid='#DE5C8B', light='#F493B2', pale='#FFC9D8', white='#FFF1F3', led='#FF7FA6', bg=[(0, '#FFE6DC', 3.2), (.45, '#FF9AAE', 2.5), (1, '#E63E70', 1.5)], C=(1010, 430), k=.32),
    d1000=dict(deep='#1B5EA8', mid='#3F93D6', light='#83C3F0', pale='#C4E6FC', white='#F3FAFF', led='#7CC8FF', bg=[(0, '#FFF0C0', 3.2), (.42, '#9ED8FF', 2.5), (1, '#2384DB', 1.5)], C=(1000, 370)))[V]
deep, mid, light, pale, white = (PAL[c] for c in ('deep', 'mid', 'light', 'pale', 'white'))

# ---------- комната: бумажный фон с выкружкой, буквы ----------
CR = plaster('#F0DDBF', vary=.02, bump=.45)
opening = lambda ins, n=120: [(668 + ins, 742), (1422 - ins, 742)] + [(1045 + (377 - ins) * math.cos(a), 400 - (252 - ins) * math.sin(a)) for a in np.linspace(0, math.pi, n)]
wall(-12, 9, -.3, 9, 0, .05, [ccw(sc(rect(640, 120, 1450, 765), 0))], CR, .001)
rr = .5; prism([(-12, -.02)] + [(-rr + rr * math.sin(a), rr - rr * math.cos(a)) for a in np.linspace(0, math.pi / 2, 24)] + [(.0, -.02)], (), 21, 'x', (-1.5, 0, 0), .0001, CR)
lt = paper('#D63F26', .04)
for s, Yb in (('ТЫСЯЧА', 164), ('ДНЕЙ', 262)):
    y = -.16; o = text(s, 70 * k(y), (0, y, 0), .09, lt, 'LEFT', bevel=.006); x0 = min(v.co.x for v in o.data.vertices); a = sc([(90, Yb)], y)[0]; place(o, (a[0] - x0, 0, a[1])); print(s, 'ширина', px(*(o.matrix_world @ Vector(o.bound_box[4])))[0])

# ---------- портал сцены: короб и вложенные листы с подсветкой ----------
def ticket(x0, y0, x1, y1, r):
    A = np.linspace(0, math.pi / 2, 12); o = []
    for cx, cy, a0 in ((x0, y0, 0), (x1, y0, math.pi / 2), (x1, y1, math.pi), (x0, y1, 1.5 * math.pi)): o += [(cx + r * math.cos(a0 + math.pi / 2 - a), cy + r * math.sin(a0 + math.pi / 2 - a)) for a in A]
    return o
def scallop(ins, n, d):
    """Арка с фестонами: d — глубина зубца внутрь."""
    P = np.array([(668 + ins, y) for y in np.linspace(742, 400, 90, endpoint=False)][::1] + [(1045 - (377 - ins) * math.cos(a), 400 - (252 - ins) * math.sin(a)) for a in np.linspace(0, math.pi, 260)] + [(1422 - ins, y) for y in np.linspace(400, 742, 91)[1:]])
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, s[-1], n * 14 + 1); Q = np.stack([np.interp(u, s, P[:, i]) for i in (0, 1)], 1); M = np.stack([np.interp(u, s, N[:, i]) for i in (0, 1)], 1)
    return [tuple(q) for q in Q + M * (d * np.abs(np.sin(np.pi * np.arange(len(u)) / 14)))[:, None]]
out = ticket(600, 90, 1490, 790, 26); WH = paper('#FFFDF7', .04)
card(out, -.21, WH, [ticket(612, 102, 1478, 778, 20)], .40, .003)            # стенки короба
card(out, -.42, WH, [opening(0)], .02, .004)
card(ticket(616, 106, 1474, 774, 24), -.438, WH, [ticket(621, 111, 1469, 769, 22)], .008, .002)
card(opening(-15), -.438, WH, [opening(-9)], .010, .002)                       # тонкий кант вокруг арки
def fan(X, Y, r, a0, a1, n, y, m):
    """Веер из складок: каждый лепесток переломлен вдоль."""
    o = sc([(X, Y)], y)[0]; Vv, Ff = [], []; R_ = r * k(y); st = (a1 - a0) / n
    for i in range(n):
        a = a0 + i * st; p = lambda t, q, d: (o[0] + q * R_ * math.cos(t), y - d, o[1] + q * R_ * math.sin(t)); b = len(Vv); Vv += [p(a, .16, 0), p(a, .94, 0), p(a + st / 2, 1, .035), p(a + st / 2, .16, .012), p(a + st, .94, 0), p(a + st, .16, 0)]; Ff += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4, b + 5)]
    mesh(Vv, Ff, m, smooth=0)
for X, q in ((640, 1), (1450, -1)):                                               # веера в углах портала
    a0, a1 = (-math.pi / 2, 0) if q > 0 else (math.pi, 1.5 * math.pi); fan(X, 126, 118, a0, a1, 11, -.434, WH); fan(X, 126, 66, a0, a1, 7, -.462, WH)
    card([(X, 126)] + [(X + 15 * math.cos(a), 126 - 15 * math.sin(a)) for a in np.linspace(a0, a1, 12)], -.485, WH, (), .02, .003)
card(ticket(955, 98, 1135, 142, 9), -.462, WH, (), .03, .004); card(ticket(959, 102, 1131, 138, 8), -.480, WH, [ticket(961.5, 104.5, 1128.5, 135.5, 7)], .006, .001)
p = sc([(1045, 131)], -.492)[0]; text('ДЕНЬ ' + V[1:], 21 * k(-.49), (p[0], -.492, p[1]), .018, paper('#D63F26', .04), bevel=.0015)
LED = emit(PAL['led'], 11)
plates = [(-.32, scallop(6, 46, 13), paper(white, .3)), (-.21, opening(24), lit(pale, .04)), (-.10, scallop(26, 58, 11), lit(light, .05)), (.02, opening(44), lit(mid, .04))]
for y, P, m in plates: card(rect(622, 112, 1468, 768), y, m, [P], .012, .002)
for y, ins in ((-.29, -16), (-.18, -2), (-.07, 0)):                                 # спрятанные светодиодные ленты
    a = sc(opening(ins)[2:], y); tube([(p[0], y, p[1]) for p in a], .010, LED, res=2, group='stage')
fx = [sc([(X, 0)], -.4)[0][0] for X in (626, 1464)]; box(*fx, -.36, .03, FL - .03, FL, lit(pale, .02), .003); box(-3.4, 3.0, .03, 3.2, FL - .03, FL, lit(pale, .02), 0)                       # пол сцены
for x0, x1 in ((-3.45, -3.4), (3.0, 3.05)): box(x0, x1, .06, 3.2, FL - .5, 5.2, paper(light), 0)
box(-3.45, 3.05, .06, 3.2, 5.2, 5.25, paper(light), 0)
glow(rect(300, -100, 1800, 760), 2.9, PAL['bg'], PAL['C'], PAL.get('r', 560))

# кулиса с дверью (одна и та же во всех днях)
DX, dy = 1335, .34; dk = k(dy); b0 = fy(dy); wing = [(1285, b0), (1500, b0), (1500, 430), (1391, 430)] + [(1391, 548), (1377, 548), (1377, 536), (1363, 536), (1363, 548), (1349, 548), (1349, 536), (1335, 536), (1335, 548), (1321, 548), (1321, 536), (1307, 536), (1307, 548), (1285, 548)]
door = arch(DX, 74, 150, b0 + 2)
card(wing, dy, lit('#FFF6E6', .16), [door], .02, .003); card(arch(DX, 90, 158, b0), dy - .02, lit('#FFF6E6', .28), [arch(DX, 78, 152, b0 + 2)], .014, .003)
dw = sc([(DX, b0)], dy)[0][0]; portal(dw, dy + .34, 74 * dk, 150 * dk, FL, '#FFBC62', 5.0, 9); R.meta['floor'] = round(FL, 3)

# ---------- бумажный кот ----------
INK = paper('#15131A', .03)
def pcat(kind, X, Y, y, h, flip=1):
    """Чёрный кот из бумаги. X, Y — точка под лапами на экране, h — высота в пикселях."""
    if kind == 'sit':
        B = [(-.19, 1.02, 1), (-.08, .90), (.08, .90), (.19, 1.02, 1), (.215, .82), (.19, .70), (.125, .61), (.17, .48), (.25, .30), (.30, .14), (.27, .03), (.2, 0, 1), (-.2, 0, 1), (-.27, .03), (-.30, .14), (-.25, .30), (-.17, .48), (-.125, .61), (-.19, .70), (-.215, .82)]
        eye = lambda s: [(s * .085 + a, .775 + b) for a, b in spl([(-.05, 0, 1), (0, .03), (.05, 0, 1), (0, -.028)], 5)]; H = [eye(-1), eye(1)]; T = [(.16, .06), (.42, .05), (.56, .20), (.48, .37), (.55, .54), (.64, .56)]
    else:
        B = [(.64, .53), (.58, .63), (.56, .77, 1), (.49, .665), (.43, .76, 1), (.40, .62), (.30, .55), (.05, .50), (-.25, .52), (-.41, .46), (-.44, .30), (-.52, .15), (-.52, 0, 1), (-.40, 0, 1), (-.37, .14), (-.28, .23), (-.24, .12), (-.20, 0, 1), (-.08, 0, 1), (-.12, .13), (-.08, .255), (.06, .265), (.15, .25), (.13, .12), (.09, 0, 1), (.21, 0, 1), (.24, .14), (.29, .23), (.34, .12), (.38, 0, 1), (.50, 0, 1), (.45, .14), (.44, .32), (.47, .41), (.56, .43)]
        H = [[(.555 + a, .575 + b) for a, b in circp(0, 0, .018, 10)]]; T = [(-.36, .45), (-.54, .52), (-.64, .72), (-.56, .93), (-.42, .95)]
    s = h / (1.0 if kind == 'sit' else .95); card(at(spl(B), X, Y, s, flip), y, INK, [at(q, X, Y, s, flip) for q in H], .010, .0015, mask='cat')
    card(at(ribbon(T, lambda u: .085 - .03 * u), X, Y, s, flip), y + .006, INK, (), .008, .0015, mask='cat'); q = sc([(X, Y - h * .45)], y)[0]; anchor('cat', (q[0], y, q[1]), r=round(h * .8, 1))
def cloud(X, Y, w, h, seed=0, n=5):
    """Облако из фестонов с ровным низом."""
    r = np.random.default_rng(seed); xs = np.linspace(-.5, .5, n + 1); top = []
    for i in range(n):
        a, b = xs[i], xs[i + 1]; e = 1 - abs((a + b)) ** 1.5 * .8; hh = e * r.uniform(.75, 1.1)
        for t in np.linspace(0, math.pi, 14)[:-1]: top.append((X + w * ((a + b) / 2 - (b - a) / 2 * math.cos(t)), Y - h * (.35 * hh + .65 * hh * math.sin(t) * .9)))
    return [(X + w / 2, Y), (X - w / 2, Y)] + top

# ---------- ДЕНЬ 1: ночная контора миллиона исследователей ----------
def hexa(X, Y, r): return [(X + r * math.sin(a), Y - r * math.cos(a)) for a in np.arange(6) * TAU / 6]
def day1():
    r = 22; w = r * math.sqrt(3); rows = [11, 12, 11, 12, 11, 10, 11, 10, 9, 8, 7, 6]; HX = 985; y = .95; Yb = fy(y) - r - 1
    cells = [(HX + (i - (n - 1) / 2) * w, Yb - j * 1.5 * r) for j, n in enumerate(rows) for i in range(n)]
    E_ = {}                                                       # внешний контур сот: рёбра, которые встретились один раз
    for c in cells:
        h = hexa(*c, r)
        for a, b in zip(h, h[1:] + h[:1]): q = lambda p: (round(p[0], 1), round(p[1], 1)); key = frozenset((q(a), q(b))); E_[key] = None if key in E_ else (q(a), q(b))
    nx = {}; near = lambda p: (round(p[0] * 2) / 2, round(p[1] * 2) / 2)
    for e in E_.values():
        if e: nx[near(e[0])] = e[1]
    p = next(iter(nx)); cont = []
    while near(p) in nx: cont.append(p); p = nx.pop(near(p))
    card(cont, y, lit('#FFD27A', .10), [hexa(*c, r - 2.0) for c in cells], .13, .003)
    B = [[] for _ in range(4)]; D = [[], []]; heads = []; lamps = []; blinds = []
    man = spl([(-.42, -.62, 1), (-.42, -.22), (-.36, .10), (-.20, .20), (-.05, .10), (.20, -.10), (.22, -.17), (-.02, -.10), (-.10, -.22), (.10, -.30), (.12, -.62, 1), (.02, -.62, 1), (-.02, -.40), (-.22, -.42), (-.26, -.62, 1)], 4)
    desk = [(.02, -.20), (.62, -.20), (.62, -.62), (.55, -.62), (.55, -.27), (.02, -.27)]
    for i, (X, Y) in enumerate(cells):
        q = rng.random(); B[int(rng.integers(0, 4))].append(hexa(X, Y, r - .8)); f = 1 if rng.random() < .5 else -1
        if q < .07: blinds += [rect(X - 15, Y - 12 + 5 * j, X + 15, Y - 9 + 5 * j) for j in range(6)]; continue
        D[0].append(at(man, X, Y, r, f)); heads.append(at(circp(-.10, .34, .15, 16), X, Y, r, f)); D[1].append(at(desk, X, Y, r, f))
        lamps.append(at([(.42, -.2), (.46, -.2), (.46, .12), (.56, .02), (.30, .02), (.42, .14)] if q < .6 else [(.24, -.2), (.5, -.2), (.44, .14), (.18, .14)], X, Y, r, f))
    for q, (c, s) in zip(B, (('#FFD564', 2.3), ('#FFE79A', 2.9), ('#FFB638', 1.8), ('#FFC64E', 2.1))): card(q, y + .10, emit(c, s), (), .006, .0008, group='stage')
    dk_ = paper('#5A2408', .08); card(D[0], y + .02, dk_, (), .008, .001); card(heads, y + .012, dk_, (), .008, .001); card(D[1], y - .01, paper('#8A3E0C', .1), (), .008, .001); card(lamps, y - .02, paper('#8A3E0C', .1), (), .008, .001)
    if blinds: card(blinds, y + .01, lit('#F2A93B', .1), (), .008, .001)
    top = Yb - 11 * 1.5 * r - r; X = HX                             # шпиль с флагом
    card([(X - 3, top + 12), (X + 3, top + 12), (X + 1, top - 58), (X - 1, top - 58)], y, lit(white, .2)); card(spl([(X, top - 58, 1), (X + 17, top - 52), (X + 34, top - 56, 1), (X + 28, top - 46), (X + 34, top - 36, 1), (X + 16, top - 40), (X, top - 36, 1)]), y - .01, lit('#E8571C', .15))
    # город позади: башни с рядами окон
    def tower(X0, X1, Yt, y, m, wm, cw=7, ch=9, gap=5, roof=0):
        b = fy(y); H = []; nx_ = int((X1 - X0 - gap) // (cw + gap)); ox = (X1 - X0 - nx_ * (cw + gap) + gap) / 2
        for i in range(nx_):
            for j in range(int((b - Yt - 26) // (ch + gap))):
                if rng.random() < .8: a = X0 + ox + i * (cw + gap); c = Yt + 13 + j * (ch + gap); H.append(arch(a + cw / 2, cw, ch, c + ch, 6))
        xm = (X0 + X1) / 2; P = [(X0, b), (X1, b), (X1, Yt)] + {0: [], 1: [(xm, Yt - (X1 - X0) * .55)], 2: [(xm + (X1 - X0) * .5 * math.cos(a), Yt - (X1 - X0) * .42 * math.sin(a)) for a in np.linspace(.05, math.pi - .05, 20)], 3: [(X1 - 9, Yt), (X1 - 9, Yt - 15), (xm + 8, Yt - 15), (xm + 8, Yt - 34), (xm + 1.2, Yt - 34), (xm, Yt - 70), (xm - 1.2, Yt - 34), (xm - 8, Yt - 34), (xm - 8, Yt - 15), (X0 + 9, Yt - 15), (X0 + 9, Yt)]}[roof] + [(X0, Yt)]
        card(P, y, m, H, .02, .0015); card(rect(X0 + 3, Yt + 5, X1 - 3, b), y + .05, wm, (), .004, .0005, group='stage')
    w1, w2 = emit('#FFE79A', 2.6), emit('#FFD76A', 2.2)
    for a in ((700, 752, 420, 1), (756, 800, 350, 3), (1120, 1172, 330, 2), (1176, 1236, 390, 3), (1238, 1290, 455, 1), (846, 890, 300, 1), (1062, 1112, 285, 3)): tower(*a[:3], 2.1, lit('#F0A034', .22), w1, 5, 7, 5, a[3])
    for a in ((716, 776, 500, 2), (1206, 1262, 480, 0), (1266, 1330, 540, 2), (676, 712, 560, 3)): tower(*a[:3], 1.5, lit('#D9741A', .10), w2, 7, 10, 5, a[3])
    card([cloud(760, 505, 190, 62, 1), cloud(1255, 445, 170, 52, 2)], 2.35, lit('#FFE0A0', .55)); card([cloud(1090, 300, 150, 40, 3), cloud(800, 330, 140, 38, 6)], 2.6, lit('#FFE9BC', .7))
    # луна на нитке
    M = [(1222 + 58 * math.cos(a), 292 - 58 * math.sin(a)) for a in np.linspace(.62, TAU - .62, 60)]; cx = 1222 + 34; a1 = math.atan2(58 * math.sin(.62), 58 * math.cos(.62) - 34); M += [(cx + math.hypot(58 * math.sin(.62), 58 * math.cos(.62) - 34) * math.cos(a), 292 + math.hypot(58 * math.sin(.62), 58 * math.cos(.62) - 34) * math.sin(a)) for a in np.linspace(a1, TAU - a1, 40)[1:-1]]
    card(M, 1.9, lit('#FFFBEE', 3.4), (), .03, .004, group='stage'); thread(1214, 60, 236, 1.9, lit(white, .3))
    st = [(1150, 236), (905, 232), (860, 262), (1312, 380), (760, 330)]; card([[(X + q * (6 if i % 2 == 0 else 2.4) * math.sin(i * TAU / 10), Y - q * (6 if i % 2 == 0 else 2.4) * math.cos(i * TAU / 10)) for i in range(10)] for (X, Y), q in zip(st, (1.5, 1.2, .9, 1.1, 1.3))], 2.2, lit('#FFFBE8', 1.4), (), .01, .001, group='stage')
    # листы бумаги взлетают как птицы
    Vv, Ff = [], []
    N_ = 84; W_ = np.array([(1000, 322), (1075, 300), (1085, 258), (1010, 236), (930, 246), (868, 272), (822, 214), (786, 150), (720, 110), (690, 58), (610, 30), (560, -30)], float)
    for i in range(N_):
        u = ((i + rng.random()) / N_) ** 1.1; g = u * (len(W_) - 1); a = min(int(g), len(W_) - 2); q = W_[a] * (1 - g + a) + W_[a + 1] * (g - a); w = 7 + 17 * u; X, Y = q + rng.normal(0, w, 2) * (1, .7)
        y = float(np.interp(u, [0, .30, .47, 1], [.8, .45, -.60, -.85])) + rng.normal(0, .02); s = rng.uniform(.040, .066) * (1 + .25 * u)
        f = rng.uniform(.25, .95); q = Matrix.Rotation(rng.uniform(-.8, .8), 3, 'Y') @ Matrix.Rotation(rng.uniform(.55, 1.5), 3, 'X') @ Matrix.Rotation(rng.uniform(-.9, .9), 3, 'Z'); c0 = sc([(X, Y)], y)[0]; c = Vector((c0[0], y, c0[1])); n = len(Vv)
        Vv += [c + q @ Vector(p) * s for p in ((0, -.7, 0), (0, .7, 0), (math.cos(f), .7, math.sin(f)), (math.cos(f), -.7, math.sin(f)), (-math.cos(f), .7, math.sin(f)), (-math.cos(f), -.7, math.sin(f)))]; Ff += [(n, n + 3, n + 2, n + 1), (n + 1, n + 4, n + 5, n)]
    mesh(Vv, Ff, lit('#FFFBF0', .45, .3), smooth=0, group='stage')
    # крыши переднего плана и кот
    y = .42; b = fy(y); roofs = [(672, b), (672, 600), (700, 572), (728, 600), (728, 640), (742, 640), (742, 612), (756, 612), (756, 640), (800, 640), (800, 664), (842, 664), (866, 646), (890, 664), (960, 664), (960, 678), (1040, 678), (1040, 660), (1094, 660), (1094, 684), (1180, 684), (1180, b)]
    H = [arch(700, 14, 22, 632), arch(690, 10, 15, 664), arch(710, 10, 15, 664), arch(690, 10, 15, 692), arch(710, 10, 15, 692)] + [arch(X, 10, 15, 690) for X in range(752, 960, 20)] + [arch(X, 9, 12, 704) for X in range(980, 1172, 18)]
    card(roofs, y, lit('#A9480C', .03, .25), H, .02, .003)
    for q in (rect(680, 606, 720, b), rect(746, 670, 1176, b)): card(q, y + .04, emit('#FFC65A', 2.2), (), .004, .0005, group='stage')
    pcat('sit', 778, 640, y, 50)

# ---------- ДЕНЬ 10: решённые задачи, билетов нет ----------
def person(X, Y, h, y, m, kind=0, flip=1, bag=True, mb=None):
    L = [spl([(-.10, .80), (0, .83), (.09, .80), (.13, .62), (.12, .40, 1), (-.13, .40, 1), (-.14, .62)], 5) if kind != 1 else spl([(-.07, .80), (0, .83), (.07, .80), (.07, .64), (.19, .30, 1), (-.19, .30, 1), (-.08, .64)], 5)]
    lg = [(-.10, .42), (.10, .42), (.15, .03), (.21, .03), (.21, 0), (.09, 0), (.02, .30), (-.10, 0), (-.18, 0), (-.18, .03), (-.15, .04)] if kind != 1 else [(-.06, .32), (.06, .32), (.07, .03), (.12, .03), (.12, 0), (.03, 0), (.01, .28), (-.01, .28), (-.02, 0), (-.08, 0), (-.05, .03)]
    card([at(L[0], X, Y, h, flip)], y, m, (), .012, .0015); card([at(lg, X, Y, h, flip)], y + .012, m, (), .010, .0015)
    hd = [circp(.01, .905, .072, 20)]; card([at(hd[0], X, Y, h, flip)], y + .006, m, (), .010, .0015)
    if kind == 0: card([at([(-.12, .945), (.13, .945), (.13, .96), (.075, .965), (.065, 1.03), (-.05, 1.03), (-.06, .965), (-.12, .96)], X, Y, h, flip)], y - .008, m, (), .008, .001)
    if kind == 1: card([at(circp(-.075, .955, .04, 14), X, Y, h, flip)], y - .006, m, (), .008, .001)
    if bag: card([at(rectp(.09, .24, .29, .39), X, Y, h, flip)], y - .014, mb or m, (), .010, .0015); card([at(ribbon([(.02, .74), (.13, .58), (.19, .44)], .05, 4), X, Y, h, flip)], y - .008, m, (), .008, .0015); card([at(rectp(.15, .385, .23, .425), X, Y, h, flip)], y - .010, m, [at(rectp(.165, .388, .215, .41), X, Y, h, flip)], .006, .0008)
def solid(kind, X, Y, r, y, m, rot):
    bm = bmesh.new()
    if kind == 'ico': bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    elif kind == 'cube': bmesh.ops.create_cube(bm, size=1.3)
    elif kind == 'tet': bmesh.ops.create_cone(bm, segments=3, radius1=1, radius2=0, depth=1.4, cap_ends=True)
    elif kind == 'oct':
        v = [bm.verts.new(p) for p in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1.25), (0, 0, -1.25))]
        for a, b, c in ((0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)): bm.faces.new((v[a], v[b], v[c]))
    else:                                                          # звёздчатый многогранник
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=.62)
        for f in list(bm.faces):
            c = f.calc_center_median(); t = bm.verts.new(c.normalized() * 1.25); vs = list(f.verts); bm.faces.remove(f)
            for i in range(3): bm.faces.new((vs[i], vs[(i + 1) % 3], t))
    me = bpy.data.meshes.new('solid'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('solid', me); R.sc.collection.objects.link(o); me.materials.append(m); o.lightgroup = 'stage'; p = sc([(X, Y)], y)[0]; place(o, (p[0], y, p[1]), rot, r * k(y)); thread(X, 60, Y - r * .9, y, lit(white, .3)); return o
def day10():
    # касса
    y = 1.0; b = fy(y); X = 1172; W0 = lit(white, .16); G = lit('#1F8F74', .03)
    card(rect(X - 88, 408, X + 88, b), y, W0, [arch(X, 92, 118, 612)], .05, .004); card(arch(X, 108, 128, 614), y - .035, W0, [arch(X, 94, 119, 613)], .014, .003)
    for i in range(13): a = X - 48 + 8 * i; card(rect(a - 4.6, 492, a + 4.6, 616), y + .07 + .012 * (i % 2), lit('#E9604A', .10), (), .012, .004)      # закрытая штора в складку
    card([(X - 52, 490)] + [(X - 52 + 104 * u, 512 + 9 * abs(math.sin(u * math.pi * 6))) for u in np.linspace(0, 1, 73)] + [(X + 52, 490)], y + .045, lit('#F2836B', .12), (), .012, .002)
    card(rect(X - 62, 613, X + 62, 624), y - .10, W0, (), .16, .003); card([rect(X - 52 + 21 * i, 636, X - 36 + 21 * i, 700) for i in range(6)], y - .035, G, (), .012, .002)
    for i in range(11): a = X - 104 + 19 * i; card([(a, 424), (a + 19, 424), (a + 19, 456)] + [(a + 9.5 + 9.5 * math.cos(t), 456 + 8 * math.sin(t)) for t in np.linspace(0, math.pi, 10)] + [(a, 456)], y - .13, W0 if i % 2 else G, (), .012, .002)       # маркиза
    card(rect(X - 108, 408, X + 109, 426), y - .10, W0, (), .10, .003)
    card(spl([(X - 104, 402, 1), (X - 104, 344, 1), (X - 60, 338), (X - 34, 318), (X, 310), (X + 34, 318), (X + 60, 338), (X + 104, 344, 1), (X + 104, 402, 1)], 8), y - .09, lit('#1B7F69', .05), (), .03, .004)
    p = sc([(X, 393)], y - .15)[0]; o = text('МЕСТ НЕТ', 34 * k(y - .15), (p[0], y - .15, p[1]), .025, lit('#FFFDF0', 1.1), bevel=.002, group='stage'); w = o.dimensions.x / k(y - .15); o.matrix_world = Matrix.Translation((p[0], 0, 0)) @ Matrix.Diagonal((min(1, 186 / w), 1, 1, 1)) @ Matrix.Translation((-p[0], 0, 0)) @ o.matrix_world
    card([circ(X - 98 + 196 * i / 18, 397.5, 2.0, 12) for i in range(19)], y - .115, emit('#FFF2C0', 4), (), .010, .001, group='stage')
    # очередь: змейка в три ряда
    M1, M2, M3 = lit('#0C5A4B', .05, .15), lit('#177A64', .08), lit('#35A083', .15)
    hill = lambda Y0, A, ph: [(620, 760), (1480, 760)] + [(X_, Y0 + A * math.sin(X_ / 118 + ph)) for X_ in np.linspace(1480, 620, 60)]
    up = lambda X_, Y0, A, ph: Y0 + A * math.sin(X_ / 118 + ph) + 1.5
    card(hill(516, 7, 0), 2.42, lit('#B4F0D6', .62)); card(hill(566, 8, 1.4), 2.02, lit('#8EE0C0', .42)); card(hill(634, 7, 2.6), 1.52, lit('#62CBA6', .24))
    CB = lit('#EE5B3C', .15)
    for i in range(27): X_ = 690 + 25 * i + rng.normal(0, 2); person(X_, up(X_, 516, 7, 0), 38 * rng.uniform(.9, 1.08), 2.38, lit('#5CC2A2', .25), int(rng.integers(0, 3)), 1, i % 3 > 0, CB)
    for i in range(19): X_ = 700 + 33 * i + rng.normal(0, 2); person(X_, up(X_, 566, 8, 1.4), 60 * rng.uniform(.92, 1.06), 1.98, M3, int(rng.integers(0, 3)), -1, i % 3 > 0, CB)
    for i in range(10): X_ = 712 + 41 * i + rng.normal(0, 3); person(X_, up(X_, 634, 7, 2.6), 86 * rng.uniform(.92, 1.06), 1.48, M2, int(rng.integers(0, 3)), 1, i % 4 > 0, CB)
    for i in range(6): person((728, 790, 850, 966, 1022, 1070)[i] + rng.normal(0, 2), fy(.62), 118 * rng.uniform(.94, 1.05), .62, M1, (0, 1, 2, 0, 1, 0)[i], 1, i != 4, CB)
    pcat('sit', 902, fy(.6), .6, 50, -1)
    # подвески: тела, звёзды, формулы
    S1, S2 = lit('#F4FFF9', .06), lit('#7FDDB8', .06)
    for a in (('ico', 1000, 330, 46, 1.1, S1, (.3, .2, .5)), ('cube', 806, 300, 30, 1.3, S2, (.6, .5, .7)), ('star', 902, 262, 34, 1.5, S1, (.2, .4, .1)), ('oct', 742, 420, 28, .9, S1, (.1, .2, .5)), ('tet', 912, 428, 28, 1.2, S2, (.5, .3, .4)), ('star', 1262, 268, 22, 1.4, S2, (.6, .1, .9)), ('oct', 1080, 236, 18, 1.8, S2, (.2, .3, .2)), ('cube', 1306, 372, 18, 1.0, S1, (.4, .6, .3))): solid(a[0], a[1], a[2], a[3], a[4], a[5], a[6])
    D_ = lit('#0F6E5B', .03, .15); y = .8
    def gl(kind, X, Y, s, y=.8):
        G_ = dict(sum=[[(-.4, .5), (.4, .5), (.4, .32), (.3, .38), (-.14, .38), (.12, 0), (-.14, -.38), (.3, -.38), (.4, -.32), (.4, -.5), (-.4, -.5), (-.4, -.42), (-.04, 0), (-.4, .42)]],
                  pi=[ribbon([(-.46, .26), (-.36, .36), (0, .34), (.46, .38)], .12), ribbon([(-.18, .30), (-.2, -.1), (-.3, -.42)], .12), ribbon([(.18, .30), (.17, -.2), (.24, -.40), (.36, -.36)], .12)],
                  int=[ribbon([(.26, .52), (.16, .62), (.06, .5), (0, 0), (-.06, -.5), (-.16, -.62), (-.26, -.52)], lambda u: .07 + .07 * math.sin(math.pi * u))], eq=[rectp(-.3, .08, .3, .2), rectp(-.3, -.2, .3, -.08)],
                  root=[[(-.5, .02), (-.36, .1), (-.2, -.3), (.02, .5), (.62, .5), (.62, .41), (.09, .41), (-.17, -.52), (-.24, -.52), (-.4, -.06), (-.47, -.09)]],
                  inf=[ribbon([(.5 * math.cos(t) / (1 + math.sin(t) ** 2) * 1.3, .5 * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2) * 1.5) for t in np.linspace(.0, math.pi * .98, 24)], .1, 2), ribbon([(.5 * math.cos(t) / (1 + math.sin(t) ** 2) * 1.3, .5 * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2) * 1.5) for t in np.linspace(math.pi, TAU * .99, 24)], .1, 2)],
                  nabla=[[(-.45, .42), (.45, .42), (.05, -.5), (-.05, -.5)]])[kind]
        for i, q in enumerate(G_): card(at(q, X, Y, s), y + .004 * i, D_, [at([(-.24, .29), (.27, .29), (.03, -.27)], X, Y, s)] if kind == 'nabla' else (), .012, .002)
        thread(X, 60, Y - s * .4, y + .01, lit(white, .3))
    for a in (('sum', 772, 372, 50), ('int', 846, 400, 56), ('inf', 958, 412, 54), ('root', 1060, 302, 46), ('nabla', 716, 330, 34), ('eq', 868, 330, 30), ('sum', 968, 236, 26), ('pi', 1190, 254, 30), ('int', 1300, 300, 34)): gl(*a)
    card([[(X + q * (9 if i % 2 == 0 else 3.8) * math.sin(i * TAU / 10), Y - q * (9 if i % 2 == 0 else 3.8) * math.cos(i * TAU / 10)) for i in range(10)] for X, Y, q in ((832, 246, 1.2), (1026, 420, .9), (806, 440, 1), (1130, 292, .9), (1016, 380, .8), (1232, 330, 1), (1010, 246, .7), (724, 268, .8))], 1.0, lit('#FFFDE8', 1.2), (), .012, .0015, group='stage')

# ---------- ДЕНЬ 100: лекарств больше, чем клиник ----------
def day100():
    for y, Y0, c, e, s in ((2.6, 470, '#FFD9DF', .6, 3), (2.35, 540, pale, .35, 5)): card(cloud(1040, fy(y), 860, fy(y) - Y0, s, 11), y, lit(c, e))
    GL = lambda e: lit('#FFE6EA', e, .55)
    def vessel(P, liq, y, c, e, bub=(), w=6, rim=None):
        """Сосуд: светлый лист сзади, цветная жидкость с пузырями, вырезанная рамка спереди."""
        P = np.array(P); q = np.array(ccw([tuple(p) for p in P])); T = np.roll(q, -1, 0) - np.roll(q, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; In = q + np.stack([-T[:, 1], T[:, 0]], 1) * w; In = [tuple(p) for p in In]; q = [tuple(p) for p in q]
        card(q, y + .05, GL(.22 + e), (), .006, .001); ys = [p for p in In if p[1] > liq]; X0, X1 = min(p[0] for p in ys), max(p[0] for p in ys)
        L = []; n = len(In); cr = []                              # жидкость: контур, обрезанный по уровню, с волной наверху
        for i in range(n):
            a, b = In[i], In[(i + 1) % n]
            if a[1] >= liq: L.append(a)
            if (a[1] - liq) * (b[1] - liq) < 0:
                t = (liq - a[1]) / (b[1] - a[1]); L.append((a[0] + t * (b[0] - a[0]), liq + .01)); cr.append((len(L) - 1, a[1] > liq))
        i0 = next(i for i, o in cr if o); a, b = L[i0], L[(i0 + 1) % len(L)]; L[i0 + 1:i0 + 1] = [(a[0] + (b[0] - a[0]) * u, liq + abs(b[0] - a[0]) * .028 * math.sin(u * TAU * 1.5) * min(1, 6 * u, 6 - 6 * u)) for u in np.linspace(0, 1, 40)[1:-1]]
        card(L, y + .025, lit(c, .10 + e, .5), [circ(*b_, 20) for b_ in bub], .010, .0015)
        card(q, y, lit(white, .22 + 1.2 * e), [In], .016, .003)
        if rim: card(rect(*rim), y - .02, lit(white, .12 + e), (), .03, .004)
    def erl(X, Yb, s, y, liq, c, e, lean=0, bub=()):
        P = spl([(-.42, .0), (.42, .0), (.50, .10), (.16, .62), (.13, .70), (.13, .98, 1), (-.13, .98, 1), (-.13, .70), (-.16, .62), (-.50, .10)], 7); vessel(at(P, X, Yb, s), Yb - liq * s, y, c, e, [(X + a * s, Yb - b * s, r * s) for a, b, r in bub], 6, None); card(at(rectp(-.18, .95, .18, 1.02), X, Yb, s), y - .02, lit(white, .24 + 1.2 * e), (), .04, .005)
    def rnd(X, Yb, s, y, liq, c, e, bub=()):
        A = np.linspace(-math.pi / 2, math.pi / 2 - .32, 26); half = [(.40 * math.cos(a), .40 + .40 * math.sin(a)) for a in A]; P = half + [(.125, .84), (.125, 1.18)] + [(-.125, 1.18), (-.125, .84)] + [(-a, b) for a, b in half[::-1]][:-1]
        vessel(at(P, X, Yb, s), Yb - liq * s, y, c, e, [(X + a * s, Yb - b * s, r * s) for a, b, r in bub]); card(at(rectp(-.17, 1.15, .17, 1.22), X, Yb, s), y - .02, lit(white, .24 + 1.2 * e), (), .04, .005)
    def tubeg(X, Yb, h, w, y, liq, c, e, bub=()):
        P = [(X + w / 2 * math.cos(a), Yb - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 20)] + [(X - w / 2, Yb - h), (X + w / 2, Yb - h)]; vessel(P, Yb - liq * h, y, c, e, bub, 5); card(rect(X - w / 2 - 6, Yb - h - 5, X + w / 2 + 6, Yb - h + 5), y - .02, lit(white, .24 + 1.2 * e), (), .04, .005)
    def pill(X, Y, L, w, a, y, c1, c2, e=.1):
        r = w / 2; h = L / 2 - r; f = [(h + r * math.cos(t), r * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, 16)] + [(0, r), (0, -r)]; card(at(f, X, Y, 1, 1, a), y, lit(c1, e), (), .03, .008); card(at([(-p, q) for p, q in f], X, Y, 1, 1, a), y, lit(c2, e), (), .03, .008); card(at(ribbon([(-h, r * .45), (h, r * .45)], w * .12, 1), X, Y, 1, 1, a), y - .018, lit(white, .4), (), .006, .001)
    # дальний ряд: главная колба за больницей и пробирки
    rnd(1000, fy(2.0), 436, 2.0, .47, '#FF7C98', .26, ((-.16, .30, .035), (.20, .34, .05), (.06, .40, .02), (-.24, .40, .02), (.27, .22, .025))); tubeg(760, fy(2.1), 420, 62, 2.1, .60, '#FFA48C', .3, ((752, 530, 6), (768, 500, 8), (757, 470, 4)))
    tubeg(1292, fy(2.1), 400, 60, 2.1, .52, '#FFA48C', .3, ((1286, 520, 6), (1300, 545, 4)))
    # средний ряд теснится к больнице
    erl(842, fy(1.35), 270, 1.35, .40, '#E33F72', .16, bub=((-.15, .15, .05), (.10, .24, .035), (-.02, .30, .02), (.24, .10, .03))); erl(1212, fy(1.3), 316, 1.3, .44, '#C9285C', .12, bub=((-.17, .15, .05), (-.02, .27, .035), (-.10, .34, .02), (-.27, .07, .03)))
    tubeg(724, fy(1.2), 250, 46, 1.2, .62, '#B81F50', .12, ((718, 600, 6), (730, 570, 4))); tubeg(1096, fy(1.2), 236, 42, 1.2, .56, '#FF8E78', .16, ((1090, 610, 6), (1101, 640, 4)))
    # крошечная больница
    y = .95; b = fy(y); X = 998; card([(X - 60, b), (X + 60, b), (X + 60, b - 62), (X + 24, b - 62), (X + 24, b - 88), (X, b - 104), (X - 24, b - 88), (X - 24, b - 62), (X - 60, b - 62)], y, lit('#FFFDFB', 1.5), [arch(X, 14, 26, b + 1, 10)] + [rect(X + s * 34 - 5 + 15 * i * s, b - 50 + 22 * j, X + s * 34 + 5 + 15 * i * s, b - 38 + 22 * j) for s in (-1, 1) for i in (0, 1) for j in (0, 1)], .05, .002)
    card(rect(X - 56, b - 58, X + 56, b), y + .05, emit('#FFD98A', 2.6), (), .004, .0005, group='stage'); card([(X - 3.4, b - 86), (X + 3.4, b - 86), (X + 3.4, b - 79), (X + 10, b - 79), (X + 10, b - 72), (X + 3.4, b - 72), (X + 3.4, b - 65), (X - 3.4, b - 65), (X - 3.4, b - 72), (X - 10, b - 72), (X - 10, b - 79), (X - 3.4, b - 79)], y - .035, lit('#E0264F', .35), (), .012, .001)
    card([rect(X - 64, b - 66, X - 20, b - 61), rect(X + 20, b - 66, X + 64, b - 61)], y - .03, lit(white, .4), (), .02, .002)
    # таблетки сыплются сверху и лежат горами
    C = ['#E8396B', '#FFF4F2', '#FFC2A8', '#F68FAE', '#B81F50']
    for i, (X_, Y, L, w_, a, yy) in enumerate(((930, 262, 62, 26, .6, 1.1), (1012, 312, 50, 21, -.5, .9), (1068, 238, 44, 19, 1.2, 1.5), (836, 300, 40, 17, -1.0, 1.0), (1172, 306, 54, 23, .3, 1.1), (956, 400, 44, 19, 1.0, .9), (1040, 432, 38, 16, .2, 1.1), (1240, 246, 36, 15, -.7, 1.5), (770, 340, 44, 19, .4, .8), (1000, 500, 34, 15, -.8, 1.0), (1300, 340, 40, 17, 1.1, .9), (884, 214, 34, 15, .2, 1.6), (1130, 380, 34, 15, -.3, .8))): pill(X_, Y, L, w_, a, yy, C[i % 5], C[(i + 1) % 5 if i % 2 else 1], .16)
    y = .5
    for i in range(34):
        u = i / 33; X_ = 690 + 590 * u + rng.normal(0, 5); hh = 58 * (abs(u - .52) * 2) ** 1.1; yy = y + rng.uniform(0, .3); Y = fy(yy) - 9 - rng.uniform(0, 1) * hh; L = rng.uniform(34, 52); pill(X_, Y, L, L * .42, rng.uniform(-.5, .5), yy, C[int(rng.integers(0, 5))], C[int(rng.integers(0, 3))], .05)
    # песочные часы
    y = .28; b = fy(y); X = 772; s = 176; G = [(.03 + .21 * abs(2 * u - 1) ** .62 * (1 - .12 * abs(2 * u - 1) ** 6), .09 + .82 * u) for u in np.linspace(0, 1, 61)]; P = G + [(-a, c) for a, c in G[::-1]]
    card(at(P, X, b, s), y + .05, lit('#FFEDEE', .5, .5), (), .006, .001); In = [(max(.006, a - .022), c) for a, c in G]
    card(at([(-.19, .10)] + [(-.0, .10)] + [p for p in In if .10 <= p[1] < .17] + [(.06, .27), (0, .32), (-.06, .27)] + [(-a, c) for a, c in In if .10 <= c < .17][::-1], X, b, s), y + .02, lit('#E0325F', .2), (), .012, .002)
    up = [p for p in In if .50 < p[1] < .72]; card(at(up + [(0, .69)] + [(-a, c) for a, c in up[::-1]], X, b, s), y + .02, lit('#E0325F', .2), (), .012, .002); card(at(rectp(-.006, .3, .006, .52), X, b, s), y + .015, lit('#E0325F', .2), (), .006, .001)
    card(at(P, X, b, s), y, lit(white, .12), [at(In + [(-a, c) for a, c in In[::-1]], X, b, s)], .014, .002)
    card([at(rectp(-.31, 0, .31, .09), X, b, s), at(rectp(-.31, .91, .31, 1.0), X, b, s)], y - .01, lit('#B81F50', .04), (), .06, .005); card([at(ribbon([(q * .28, .08), (q * .28, .92)], .035, 1), X, b, s) for q in (-1, 1)], y - .012, lit('#D4336A', .04), (), .02, .003)
    pcat('sit', 772, b - s, y, 50)

# ---------- ДЕНЬ 1000: заводы строят заводы ----------
def day1000():
    S = (1000, 372); GO = lambda e, c='#FFC02E': lit(c, e, .3)
    petal = spl([(-.5, 0, 1), (0, .19), (.5, 0, 1), (0, -.19)], 7)
    for j, (r, n, L, y, c, e) in enumerate(((112, 20, 32, 1.96, '#FFB812', .7), (146, 26, 32, 2.04, '#FFA200', .6), (182, 32, 33, 2.12, '#FFC22E', .6), (220, 38, 33, 2.20, '#FFA90A', .5), (260, 44, 34, 2.28, '#FFCB45', .5), (302, 50, 34, 2.36, '#FFB51E', .45))):
        Q = [at(petal, S[0] + r * math.cos(a), S[1] - r * math.sin(a), L, 1, a + math.pi / 2 - .42) for a in (np.arange(n) + .5 * (j % 2)) * TAU / n]; card(Q, y, GO(e, c), (), .014, .002, group='stage')
    ray = [(S[0] + (92 if i % 2 == 0 else 78) * math.cos(i * TAU / 64), S[1] - (92 if i % 2 == 0 else 78) * math.sin(i * TAU / 64)) for i in range(64)]; card(ray, 1.90, GO(.8, '#FF9E0A'), (), .02, .003, group='stage'); card(circ(*S, 70, 96), 1.84, GO(1.1, '#FFC22E'), (), .02, .004, group='stage'); card(circ(*S, 54, 96), 1.80, GO(1.5, '#FFD24A'), (), .02, .004, group='stage')
    for y, Y0, c, e, s in ((2.5, 585, '#E8F5FF', .7, 3),): card(cloud(1040, fy(y), 860, fy(y) - Y0, s, 13), y, lit(c, e))
    def truss(p0, p1, w, n, y, m, t=.012):
        """Ферма: полоса с треугольными окнами."""
        a, b = np.array(p0, float), np.array(p1, float); d = b - a; L = np.linalg.norm(d); d /= L; N = np.array([-d[1], d[0]]); g = lambda u, v: tuple(a + d * u * L + N * v * w / 2); H = []; q = .74; e = 1.6 / L * (w / 9 + .3)
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n; H.append([g(u0 + e, -q), g(u1 - e * 1.6, -q), g(u0 + e, q - .35)]) ; H.append([g(u1 - e, q), g(u0 + e * 1.6, q), g(u1 - e, -q + .35)])
        card([g(0, -1), g(1, -1), g(1, 1), g(0, 1)], y, m, H, t, min(.0012, w * k(y) * .03))
    def plant(X, Yb, s, y, m, m2, lvl, arm, drop):
        """Завод шириной 200s с краном; возвращает точку крюка. X — центр, arm — вылет стрелы."""
        z = lambda P: at(P, X, Yb, s); saw = [(-100, 0), (72, 0), (72, 66)] + sum([[(72 - 43 * i, 66), (72 - 43 * i, 96), (72 - 43 * (i + 1), 66)] for i in range(4)], [])[1:]
        H = [z(rectp(-90 + 27 * i, 12, -72 + 27 * i, 30)) for i in range(6)] + [z(rectp(-90 + 27 * i, 38, -72 + 27 * i, 56)) for i in range(6)]
        card(z(saw), y, m, H, .02, .0016 * max(.4, s)); card(z(rectp(-96, 6, 68, 60)), y + .03, emit('#FFD25A', 2.4), (), .004, .0004, group='stage')
        for cx, h in ((-84, 150), (-58, 128)): card(z([(cx - 9, 60), (cx + 9, 60), (cx + 6, h), (cx - 6, h)]), y + .045, m2, (), .016, .0015 * max(.4, s)); card(z(rectp(cx - 8, h - 4, cx + 8, h + 3)), y + .035, m, (), .016, .001 * max(.4, s)); 
        card([z([(q[0] - 58, 136 - q[1]) for q in cloud(8, 0, 62, 34, 4 + lvl, 4)]), z([(q[0] - 84, 160 - q[1]) for q in cloud(-14, 0, 52, 30, 7 + lvl, 4)])], y + .07, lit(white, .6), (), .010, .001 * max(.4, s))
        mx, top = 86, 290; g = lambda a, b: z([(a, b)])[0]
        truss(g(mx, 0), g(mx, top), 15 * s, 13, y - .02, m2); truss(g(mx - 62, top - 8), g(mx + arm, top - 8), 13 * s, max(7, int(arm / 15)), y - .035, m2)
        card(z([(mx - 9, top - 2), (mx + 9, top - 2), (mx + 2, top + 40), (mx - 2, top + 40)]), y - .02, m2, (), .012, .001 * max(.4, s)); card(z(rectp(mx - 62, top - 34, mx - 36, top - 10)), y - .045, m, (), .03, .002 * max(.4, s)); card(z(rectp(mx - 12, top - 32, mx + 8, top - 14)), y - .05, m, [z(rectp(mx - 4, top - 28, mx + 5, top - 19))], .02, .001 * max(.4, s))
        L = lambda p, q, r_: tube([(*[c for c in (sc([p], y)[0][0], y - .035, sc([p], y)[0][1])],), (sc([q], y)[0][0], y - .035, sc([q], y)[0][1])], r_, m2, res=2)
        L(g(mx, top + 38), g(mx + arm * .82, top - 3), .0032 * s ** .5); L(g(mx, top + 38), g(mx - 56, top - 3), .0032 * s ** .5); hx = g(mx + arm - 12, 0)[0]; hy = g(0, top - 14)[1]
        return hx, hy, L
    def load(hx, hy, L, s, drop, y, m):
        """Стропы и платформа; возвращает низ подвешенного завода."""
        L((hx, hy), (hx, hy + 14), .003); w = 112 * s; Yp = hy + drop; L((hx, hy + 14), (hx - w * .86, Yp), .0022); L((hx, hy + 14), (hx + w * .86, Yp), .0022); card(rect(hx - w, Yp, hx + w, Yp + max(3, 9 * s)), y, m, (), .05, .001); return Yp
    # заводы на горизонте
    for i in range(11):
        X = 700 + 60 * i; y = 1.7; b = fy(y); s = rng.uniform(.42, .56); sw = [(-70, 0), (60, 0), (60, 50)] + sum([[(60 - 43 * j, 50), (60 - 43 * j, 76), (60 - 43 * (j + 1), 50)] for j in range(3)], [])[1:]; card(at(sw, X, b, s), y + .02 * (i % 3), lit('#8CC8F2', .25), [at(rectp(-60 + 28 * j, 14, -44 + 28 * j, 34), X, b, s) for j in range(4)], .012, .001); card([at(rectp(-62, 0, -50, 110 + 20 * (i % 3)), X, b, s), at(rectp(-42, 0, -32, 92), X, b, s)], y + .06, lit('#8CC8F2', .3), (), .012, .001)
    A, B_ = lit('#1E66B4', .04, .2), lit('#15508F', .03, .2); C, D_ = lit('#2E7CCB', .08), lit('#1E66B4', .06); E1, E2 = lit('#4A98DD', .15), lit('#2E7CCB', .1); G1, G2 = lit('#6FB4EA', .2), lit('#3F8FD6', .15)
    y = .85; q = plant(806, fy(y), 1.0, y, A, B_, 0, 190, 0); Y1 = load(*q, .56, 170, y, B_)
    q1 = plant(q[0], Y1, .56, y + .12, C, D_, 1, 250, 0); Y2 = load(*q1, .30, 96, y + .12, D_); q2 = plant(q1[0], Y2, .30, y + .24, E1, E2, 2, 230, 0); Y3 = load(*q2, .15, 50, y + .24, E2); plant(q2[0], Y3, .15, y + .34, G1, G2, 3, 180, 0)
    anchor('chain', (sc([(q[0], Y1)], y)[0][0], y, sc([(q[0], Y1)], y)[0][1]))
    card([cloud(738, 330, 120, 36, 21, 4), cloud(1296, 480, 130, 36, 22, 4)], 1.3, lit('#F6FBFF', .8)); card([cloud(1190, 246, 130, 34, 23, 4), cloud(810, 250, 100, 28, 24, 4)], 1.7, lit('#F6FBFF', .9))
    y = .4; card(cloud(960, fy(y), 620, 58, 30, 12), y, lit('#EAF6FF', .38)); card(cloud(900, fy(.3), 470, 34, 31, 10), .3, lit('#FFFFFF', .34))
    pcat('walk', 826, q[1] - 12.2, .80, 42)

dict(d1=day1, d10=day10, d100=day100, d1000=day1000)[V]()

# ---------- свет ----------
ambient('#FFF1DC', .9, 'amb')
area((-6.5, -4.2, 6.2), (0, 0, 2.2), 1.1, 1000, '#FFEBCF', 'amb'); area((3, -9, 6), (0, 0, 2), 4, 330, '#F1F1FF', 'amb')
area((-1.7, .07, 4.35), (.25, 1.2, 1.4), .30, 75, pale, 'stage')                     # ключ за порталом: тени слоя на слой
for y, p in ((.3, 9), (.75, 13), (1.3, 17), (1.8, 20)): area((0, y, 4.75), (0, y + .75, 2.2), 4.6, p, PAL['led'] if y < 1 else pale, 'stage', .12, spread=130)
area((0, -.05, .62), (0, 1.0, 1.6), 4.0, 6, pale, 'stage', .06)
area((0, -.55, 1.9), (0, -4.5, 0), 4.2, 70, PAL['led'], 'stage', 2.2)                    # цветной отсвет сцены на пол
c = sc([(1045, 440)], .9)[0]; anchor('stage', (c[0], .9, c[1]))
R.meta['text'] = [[90, 300, 540, 790]]; R.meta['var'] = V
render(V, grade=dict(auto=.24, expo=1.2, bloom=.08, contrast=1.2, sat=1.1))
