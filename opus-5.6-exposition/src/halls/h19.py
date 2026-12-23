import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
import kit as _k
# Зал 19. EV 13. «Стоп-кран»: красный рычаг в белой нише, мимо которого все проходят.
F, EY, EZ = 1300, -10., 1.65
start('h19', f=F, eye=(0, EY, EZ), vp=(800, 610), groups=('amb', 'sun', 'door'), clamp=6)
P = lambda X, Y: (at_px(X, Y, 0)[0], at_px(X, Y, 0)[2])                             # экран -> плоскость стены
TQ = plaster('#16AFD0', .88, .05, 1.5); WH = plaster('#F4F0E8', .7, .03, .5); EN = ceramic('#F6F3EC', .16); RED = ceramic('#BE0D0B', .08); ST = metal('#C9CDD3', .26, .4)
FL = flat('#FFDFC6', .36, .5)
def seams(m, tile, w):
    """Швы плит на ровном полу."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; br = _k._n(nt, 'TexBrick'); br.offset = 0; br.inputs['Scale'].default_value = 1 / tile; br.inputs['Mortar Size'].default_value = w / tile / 2; br.inputs['Mortar Smooth'].default_value = .2; br.inputs['Brick Width'].default_value = 1; br.inputs['Row Height'].default_value = 1
    nt.links.new(_k._coords(nt), br.inputs['Vector']); c = [*b.inputs['Base Color'].default_value]; br.inputs['Color1'].default_value = c; br.inputs['Color2'].default_value = [v * .95 for v in c[:3]] + [1]; br.inputs['Mortar'].default_value = [v * .5 for v in c[:3]] + [1]; nt.links.new(br.outputs['Color'], b.inputs['Base Color'])
seams(FL, 1.9, .016)
SD = Vector((.90, 1, -.95))                                                         # солнце слева сверху, классические 45°

def rrect(cx, cz, w, h, r, n=20):
    """Прямоугольник со скруглёнными углами."""
    p = []
    for sx, sz, a in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        p += [(cx + sx * (w / 2 - r) + r * math.cos(math.radians(a + 90 * i / n)), cz + sz * (h / 2 - r) + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return p
def tub(cx, cz, w, h, r, y0, y1, c, mat):
    """Чаша ниши: стенки от y0 до y1 и плавная галтель радиуса c к задней плоскости."""
    L = [(0, y0), (0, y1 - c)] + [(c * (1 - math.cos(t)), y1 - c + c * math.sin(t)) for t in np.linspace(0, math.pi / 2, 14)[1:]]; V = []; Fc = []
    for ins, y in L: V += [(a, y, b) for a, b in rrect(cx, cz, w - 2 * ins, h - 2 * ins, max(.02, r - ins))]
    n = len(V) // len(L)
    for i in range(len(L) - 1): Fc += [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for j in range(n)]
    Fc.append(tuple(range((len(L) - 1) * n, len(L) * n))[::-1]); return mesh(V, Fc, mat, .7)

# --- стена, ниша, арка, круглое окно
nx0, nz1 = P(903, 292); nx1, nz0 = P(1327, 716); ncx, ncz, nw, nh = (nx0 + nx1) / 2, (nz0 + nz1) / 2, nx1 - nx0, nz1 - nz0
dw, dh = 92 / 130, 250 / 130; dx = P(1480, 0)[0]; wx, wz = P(1486, 300)
HO = rrect(ncx, ncz, nw + .1, nh + .1, .22)
wall(-11, 11, 0, 9.5, 0, .6, [archp(dx, dw, dh), HO, circp(wx, wz, .43)], TQ, .015)
SH = .30; prism(rrect(ncx, ncz, nw + .22, nh + .22, .27), [rrect(ncx, ncz, nw, nh, .17)], SH + .02, 'y', (0, -SH / 2 + .01, 0), .025, WH)      # рама-полка
BK = .30; tub(ncx, ncz, nw - .004, nh - .004, .17, -SH + .04, BK, .07, plaster('#F7F4EE', .55, .02, .25))
portal(dx, .46, dw, dh, 0, '#FFC987', 9, 90)
box(-13, 13, -14, 9, -.3, 0, FL, 0); box(dx - dw / 2 + .001, dx + dw / 2 - .001, -.03, .62, -.02, .014, WH, .004)
box(4, 11.2, 12, 13, 0, 11, plaster('#F2A65A'), .02)                                # охристая башня за круглым окном

# --- рычаг: опорная плита, болты, ступица, кованая рука, рукоять
hx, hz = P(1112, 0)[0], P(0, 388)[1]; yb = BK
def yl(prof, at, mat, seg=128, **kw):
    """Тело вращения с осью на зрителя: profile = [(r, выступ), ...]."""
    o = lathe(prof, (0, 0, 0), mat, seg, **kw); o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.pi / 2, 4, 'X'); return o
def rnd(r, h, b, r0=1e-4): return [(r, 0)] + [(r - b + b * math.cos(t), h - b + b * math.sin(t)) for t in np.linspace(0, math.pi / 2, 9)] + [(r0, h)]
plate = prism(rrect(hx, hz, 1.02, 1.02, .30), (), .09, 'y', (0, yb - .035, 0), .022, ST)
for sx in (-1, 1):
    for sz in (-1, 1):
        bx, bz = hx + sx * .375, hz + sz * .375; yl(rnd(.078, .016, .006), (bx, yb - .078, bz), ST, 48); h = yl(rnd(.056, .062, .012), (bx, yb - .092, bz), ST, 6, smooth=.3); h.matrix_world = h.matrix_world @ Matrix.Rotation(.3 + sx * .4 + sz, 4, 'Z')
yl(rnd(.40, .05, .02), (hx, yb - .078, hz), ST); yl(rnd(.33, .24, .03), (hx, yb - .12, hz), RED)
parts = []; A = -.02                                                                  # A — плоскость руки
zg = -1.80
def smoothp(p, k=10):
    """Сплайн Катмулла-Рома по точкам."""
    q = [p[0]] + list(p) + [p[-1]]; o = []
    for i in range(1, len(q) - 2):
        a, b, c, d = (np.array(q[j], float) for j in (i - 1, i, i + 1, i + 2))
        for t in np.linspace(0, 1, k, endpoint=False): o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o + [tuple(float(v) for v in p[-1])]
def arm(sec, mat, n=160):
    """Кованая рука: сечения (z, полуширина, полутолщина, глубина дола), дол выбран по лицевой стороне."""
    S = np.array(smoothp(sec, 14)); a = np.linspace(0, TAU, n, endpoint=False); c, s = np.cos(a), np.sin(a); e = .42; V = []
    for z, w, th, gr in S:
        x = np.sign(c) * np.abs(c) ** e; y = np.sign(s) * np.abs(s) ** e; u = np.clip((.60 - np.abs(x)) / .20, 0, 1); V.append(np.c_[x * w, y * th + (y < 0) * max(gr, 0) * u * u * (3 - 2 * u), np.full(n, z)])
    m = len(V); V = np.concatenate(V); k = np.arange(n); K = (k + 1) % n; o = mesh_np(V, np.concatenate([np.stack([i * n + k, (i + 1) * n + k, (i + 1) * n + K, i * n + K], 1) for i in range(m - 1)]), mat, .9); return place(o, (0, A, 0))
parts.append(yl(rnd(.285, .21, .035), (0, A + .105, 0), RED))
parts.append(arm([(-.06, .235, .085, 0), (-.20, .225, .095, 0), (-.30, .190, .105, 0), (-.40, .163, .108, .02), (-.52, .145, .108, .055), (-.80, .128, .105, .055), (-1.0, .130, .104, .05), (-1.10, .142, .104, .015), (-1.18, .160, .102, 0), (-1.26, .150, .09, 0), (-1.31, .10, .06, 0), (-1.325, .01, .01, 0)], RED))
for s in (-1, 1):                                                                    # развилка-стремя к рукояти
    q = smoothp([(.03 * s, A, -1.13), (.125 * s, A, -1.235), (.255 * s, A, -1.335), (.375 * s, A, -1.46), (.435 * s, A, -1.62), (.445 * s, A, zg)], 14); parts.append(tube(q, .078, RED, res=14, radii=np.linspace(1.12, .95, len(q))))
    b = lathe([(.144, -.055), (.166, -.045), (.170, -.03), (.170, .03), (.166, .045), (.144, .055)], (0, 0, 0), RED, 96, 1.2); b.matrix_world = Matrix.Translation((.445 * s, A, zg)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); parts.append(b)
g = [(1e-4, -.70)] + [(.115 * math.sin(t), -.585 - .115 * math.cos(t)) for t in np.linspace(.15, math.pi / 2, 14)] + [(.128, -.45), (.142, -.22), (.146, 0), (.142, .22), (.128, .45)] + [(.115 * math.cos(t), .585 + .115 * math.sin(t)) for t in np.linspace(0, math.pi / 2 - .15, 14)] + [(1e-4, .70)]
grip = lathe(g, (0, 0, 0), RED, 96, 1.2); grip.matrix_world = Matrix.Translation((0, A, zg)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'); parts.append(grip)
parts.append(yl(rnd(.20, .05, .018), (0, A - .10, 0), RED)); parts.append(yl(rnd(.115, .075, .014), (0, A - .145, 0), ST, 6, smooth=.3)); parts.append(yl(rnd(.05, .06, .02), (0, A - .215, 0), ST, 48))
M = Matrix.Translation((hx, -.10, hz)) @ Matrix.Rotation(math.radians(-5), 4, 'X')       # рукоять чуть отведена к зрителю
for o in parts: o.matrix_world = M @ o.matrix_world; o.pass_index = _k.MASK['exhibit']
anchor('handle', (hx, -.2, hz - 1.0)); anchor('grip', M @ Vector((0, A, zg)))

# --- пломба: витая проволока от руки к ушку на стенке ниши
e = Vector((ncx - 1.10, yb - .10, hz - .72)); a0 = M @ Vector((-.10, -.02, -.80)); a1 = M @ Vector((.13, -.02, -.80)); LD = metal('#B9BDC4', .5, 1.0)
yl(rnd(.075, .03, .01), (e.x, yb, e.z), ST, 48); tube([(e.x + .045 * math.cos(t), yb - .075, e.z + .045 * math.sin(t)) for t in np.linspace(0, TAU, 40)][:-1], .014, ST, True)
seal = Vector((e.x + .34, -.02, hz - 1.22))
def twist(a, b, sag, r=.013, amp=.0135, n=260, turns=26):
    a, b = Vector(a), Vector(b)
    for ph in (0, math.pi):
        q = []
        for i in range(n + 1): t = i / n; p = a.lerp(b, t) + Vector((0, 0, -sag * 4 * t * (1 - t))); w = turns * TAU * t + ph; q.append(p + Vector((amp * math.cos(w) * .7, amp * math.sin(w), amp * math.cos(w) * .7)))
        tube(q, r, metal('#D9B56A', .3), res=3)
twist(e + Vector((0, -.08, -.04)), seal + Vector((-.05, 0, .13)), .06, turns=16); twist(seal + Vector((.05, 0, .13)), a0 + Vector((-.02, -.05, 0)), .10, turns=22)
tube([a0 + Vector((.23 * (1 - math.cos(t)) / 2 - .02, -.13 * math.sin(t) - .02, -.012 * math.sin(3 * t))) for t in np.linspace(0, math.pi, 40)], .02, metal('#D9B56A', .3))
yl([(a * 1.35, b * 1.35) for a, b in [(1e-4, 0), (.10, 0), (.128, .012), (.135, .03), (.128, .048), (.112, .056), (.098, .050), (.092, .044), (1e-4, .044)]], seal + Vector((0, .03, 0)), LD, 96)
text('×', .14, (seal.x, seal.y - .042, seal.z - .07), .026, LD, bevel=.005); anchor('seal', seal)

# --- эмалевая табличка
tx0, tz1 = P(880, 92); tx1, tz0 = P(1350, 194); tcx, tcz, tw, th = (tx0 + tx1) / 2, (tz0 + tz1) / 2, tx1 - tx0, tz1 - tz0
prism(rrect(tcx, tcz, tw, th, .14), (), .07, 'y', (0, -.045, 0), .02, RED); prism(rrect(tcx, tcz, tw - .13, th - .13, .09), (), .05, 'y', (0, -.070, 0), .012, EN)
T = text('СТОП-КРАН', 60 / 130, (tcx, -.135, tcz - 30 / 130), .05, RED, track=1.02, bevel=.008); xs = [(T.matrix_world @ v.co).x for v in T.data.vertices]; k = (tw - .36) / (max(xs) - min(xs)); print('TITLE stretch %.2f' % k)
T.matrix_world = Matrix.Translation((tcx, 0, 0)) @ Matrix.Diagonal((k, 1, 1, 1)) @ Matrix.Translation((-(max(xs) + min(xs)) / 2, 0, 0)) @ T.matrix_world

# --- кот на раме ниши, хвост свисает к рычагу
cat('sit_hang', (hx + .80, -.135, nz1 + .11), 172, .47)
# --- свет: тень рисует наклонный край невидимого здания за спиной зрителя
sun(SD, 9.5, '#FFE9C8', .28, 'sun'); ty = 13.0
sh = [P(1290, 824), P(1700, 62), (30, 9), (30, -30), (3.8, -30), (4.0, -2.2)]; hid = prism([(a - SD.x * ty, b - SD.z * ty) for a, b in sh], (), .1, 'y', (0, -ty, 0), .001, WH); hid.visible_camera = False
area((-1.2, -5.5, 6.5), (hx, 0, hz - .8), 2.6, 170, '#FFFFFF', 'amb')                      # мягкий блик на красном лаке
sky([(0, '#CFE8F5'), (.12, '#5BB0F2'), (.4, '#2F88DC'), (1, '#1E63B8')], 1.35, 'amb')
R.meta['text'] = [[90, 100, 760, 330], [90, 350, 760, 580], [90, 600, 760, 820]]
render(grade=dict(auto=.27, expo=.42, contrast=1.14, sat=1.1, bloom=.04))
