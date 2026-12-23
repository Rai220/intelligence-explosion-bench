import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _n, _noise, _mat
# Зал 12. EV 6. «В предгорьях»: лоджия на рассвете, три арки, а за ними гора, вершина которой растворяется в свете.
start('h12', f=1200, eye=(0, -9, 1.7), vp=(800, 585), groups=('amb', 'sun', 'door'), clamp=5)
YW, TH = 3.0, .85; K = 1200 / (YW + 9)                     # передняя грань стены, толщина, пикселей в метре на стене
wx = lambda X: (X - 800) / K; wz = lambda Y: 1.7 - (Y - 585) / K

# ---------- горы: поднятие + речная эрозия (уравнение stream power, неявная схема по уровням дерева стока) ----------
def vnoise(X, Y, seed):
    """градиентный шум Перлина на numpy"""
    r = np.random.default_rng(seed); a = r.uniform(0, TAU, (256, 256)); xi, yi = np.floor(X).astype(int), np.floor(Y).astype(int); u, v = X - xi, Y - yi
    def g(i, j): t = a[(xi + i) & 255, (yi + j) & 255]; return np.cos(t) * (u - i) + np.sin(t) * (v - j)
    s, t = u * u * u * (u * (u * 6 - 15) + 10), v * v * v * (v * (v * 6 - 15) + 10); return ((g(0, 0) * (1 - s) + g(1, 0) * s) * (1 - t) + (g(0, 1) * (1 - s) + g(1, 1) * s) * t) * 1.5
def fbm(X, Y, seed, o=5, k=.5): return sum(k ** i * vnoise(X * 2 ** i, Y * 2 ** i, seed + i) for i in range(o))
def ridged(X, Y, seed, o=6):
    s, w, a = 0, 1, .5
    for i in range(o): n = (1 - np.abs(vnoise(X * 2 ** i, Y * 2 ** i, seed + i))) ** 2 * w; w = np.clip(n * 1.8, 0, 1); s = s + n * a; a *= .5
    return s
NB = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
def relax(h, t, k):
    """осыпь: ни один склон не круче угла t"""
    for _ in range(k):
        P = np.pad(h, 1, mode='edge')
        for a, b in NB: h = np.minimum(h, P[1 + a:h.shape[0] + 1 + a, 1 + b:h.shape[0] + 1 + b] + 1.08 * math.hypot(a, b) * t)
    return h
def erode(h, U, dx, steps, dt, Ke, talus, Ac=0.):
    n = h.shape[0]; N = n * n; I = np.arange(N).reshape(n, n); edge = np.zeros((n, n), bool); edge[0] = edge[-1] = edge[:, 0] = edge[:, -1] = True; edge = edge.ravel(); T = talus.ravel()
    for _ in range(steps):
        H = np.where(edge.reshape(n, n), h, h + U * dt); P = np.pad(H, 1, mode='edge'); best = np.zeros((n, n)); rc = I.copy(); ln = np.ones((n, n))
        for a, b in NB:                       # приёмник стока: самый крутой из восьми соседей
            L = math.hypot(a, b); s = (H - P[1 + a:n + 1 + a, 1 + b:n + 1 + b]) / L; m = s > best; best[m] = s[m]; ii = np.clip(np.arange(n) + a, 0, n - 1)[:, None] * n + np.clip(np.arange(n) + b, 0, n - 1)[None]; rc[m] = ii[m]; ln[m] = L
        rc = rc.ravel(); rc[edge] = I.ravel()[edge]; ln = ln.ravel() * dx; pit = (rc == I.ravel()) & ~edge
        d = (rc != I.ravel()).astype('i4'); p = rc.copy()
        for _k in range(13): d += d[p]; p = p[p]
        o = np.argsort(d, kind='stable'); cut = np.searchsorted(d[o], np.arange(1, d.max() + 2)); lv = np.split(o, cut)[1:]; A = np.full(N, dx * dx)
        for q in lv[::-1]:
            if len(q): np.add.at(A, rc[q], A[q])
        z = H.ravel().copy()
        if pit.any():                         # ямы засыпаются до самого низкого соседа
            lo = np.min([P[1 + a:n + 1 + a, 1 + b:n + 1 + b] for a, b in NB], 0).ravel(); z[pit] = lo[pit] + 1e-4 * dx
        F = Ke * dt * np.sqrt(np.maximum(A - Ac, 0)) / ln      # до площади Ac ручья нет, склон держится углом осыпи
        for q in lv:
            if len(q): r = z[rc[q]]; z[q] = np.minimum((z[q] + F[q] * r) / (1 + F[q]), r + T[q] * ln[q])
        h = relax(z.reshape(n, n), talus * dx, 3)
    return relax(h, talus * dx, 70 if n > 300 else 20)
def up2(a, n):
    m = a.shape[0]; t = np.linspace(0, m - 1, n); i = np.minimum(t.astype(int), m - 2); f = t - i; f = f * f * (3 - 2 * f) * .35 + f * .65; b = a[i] * (1 - f)[:, None] + a[i + 1] * f[:, None]; return b[:, i] * (1 - f) + b[:, i + 1] * f
def terrain(name, uplift, seed, top=1024, slope=1.0, ver=1, Ac=4e-5, Ke=6.):
    """Рельеф в единицах стороны квадрата. uplift(x, y) на [0, 1]^2. Считается один раз и кэшируется."""
    fp = os.path.join(HERE, 'out', 'h12', f'terr_{name}_{seed}_{top}_{ver}.npy'); os.makedirs(os.path.dirname(fp), exist_ok=True)
    if os.path.exists(fp): return np.load(fp)
    h = None
    for n, st in ((128, 110), (256, 40), (512, 22), (1024, 12), (2048, 5)):
        if n > top: break
        x, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); u = np.clip(uplift(x, y), 0, None); r = fbm(x * 9 + 3, y * 9 + 7, seed + 50, 7, .6)
        h = r * .004 + .004 if h is None else np.maximum(up2(h, n) + r * .0012 * 256 / n, 0); T = (slope(x, y) if callable(slope) else slope) * (1 + .5 * fbm(x * 6, y * 6, seed + 90, 5))
        h = erode(h, u, 1 / n, st, .02, Ke, np.clip(T, .3, 4), Ac)
    np.save(fp, h.astype('f4')); return h
def rough(h, seed, amp, f=22):
    """мелкие скальные рёбра поверх эрозии, сильнее на высоте"""
    n = h.shape[0]; x, y = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, n)); w = fbm(x * 8, y * 8, seed + 3, 3) * .05; return h + amp * (ridged((x + w) * f, (y - w) * f, seed, 5) - .55) * np.clip(h / h.max() * 1.6, 0, 1)
def land(h, cx, cy, wx_, wy_, hz, z0, mat, **kw):
    n = h.shape[0]; X, Y = np.meshgrid(cx + wx_ * np.linspace(-.5, .5, n), cy + wy_ * np.linspace(-.5, .5, n)); V = np.stack([X.ravel(), Y.ravel(), (z0 + h / h.max() * hz).ravel()], 1); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); return mesh_np(V, np.stack([i, i + 1, i + n + 1, i + n], 1), mat, **kw), V

# ---------- материалы дали ----------
def ramp(nt, val, a, b, lo=0., hi=1.):
    r = _n(nt, 'MapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(val, r.inputs[0]); r.inputs[1].default_value = a; r.inputs[2].default_value = b; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; return r.outputs[0]
def mth(nt, op, a, b=None, c=None):
    m = _n(nt, 'Math', operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def mixc(nt, f, a, b):
    m = _n(nt, 'Mix', data_type='RGBA'); nt.links.new(f, m.inputs[0]) if not isinstance(f, (int, float)) else setattr(m.inputs[0], 'default_value', f)
    for i, c in ((6, a), (7, b)):
        if isinstance(c, str): m.inputs[i].default_value = (*hexc(c), 1)
        else: nt.links.new(c, m.inputs[i])
    return m.outputs[2]
def pos(nt): g = _n(nt, 'NewGeometry'); s = _n(nt, 'SeparateXYZ'); nt.links.new(g.outputs['Position'], s.inputs[0]); return g, s
def rock(col, haze, air, zlo, zhi, low, snow=None, E=.5, bump=0, scale=.01, glow=None):
    """Склон: породa и снег под светом, поверх воздух. air — сколько воздуха наверху, zlo..zhi — туман у подошвы цвета low."""
    m, nt, b = _mat('rock'); g, s = pos(nt); nt.nodes.remove(b); d = _n(nt, 'BsdfDiffuse'); n = _noise(nt, scale, 8, .62, g.outputs['Position']); c = mixc(nt, ramp(nt, n, .3, .7), col, tuple_hex(col, .55))
    if snow:
        sn = _n(nt, 'SeparateXYZ'); nt.links.new(g.outputs['Normal'], sn.inputs[0]); k = mth(nt, 'ADD', sn.outputs[2], mth(nt, 'MULTIPLY_ADD', n, .5, -.25)); c = mixc(nt, ramp(nt, k, snow[0], snow[1]), c, '#F3EEF2')
    nt.links.new(c, d.inputs[0])
    if bump: bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = bump; nt.links.new(_noise(nt, scale * 3, 9, .68, g.outputs['Position'], .3), bp.inputs['Height']); nt.links.new(bp.outputs[0], d.inputs['Normal'])
    nn = _noise(nt, scale * .35, 5, .55, g.outputs['Position']); z = mth(nt, 'MULTIPLY_ADD', mth(nt, 'SUBTRACT', nn, .5), (zhi - zlo) * .9, s.outputs[2]); f = ramp(nt, z, zlo, zhi, 1, air); hc = mixc(nt, ramp(nt, z, zlo, zhi), low, haze)
    if glow: q = ramp(nt, s.outputs[2], glow[0], glow[1]); hc = mixc(nt, q, hc, glow[2]); f = mth(nt, 'MAXIMUM', f, mth(nt, 'MULTIPLY', q, glow[3]))
    e = _n(nt, 'Emission'); nt.links.new(hc, e.inputs[0]); e.inputs[1].default_value = E; mx = _n(nt, 'MixShader'); nt.links.new(f, mx.inputs[0]); nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
def tuple_hex(c, k): return '#' + ''.join('%02X' % int(int(c[i:i + 2], 16) * k) for i in (1, 3, 5))
def veil(x0, x1, y, zlo, zhi, color, op, sx, sz, E=.5, top=None, sharp=(.35, .7), seed=0, floor=0.):
    """Полоса тумана или облака: вертикальный лист, прозрачность из растянутого шума. top — верхний край (облако), без него туман лежит снизу."""
    m, nt, b = _mat('veil'); nt.nodes.remove(b); g, s = pos(nt); mp = _n(nt, 'Mapping'); mp.inputs['Scale'].default_value = (1 / sx, 0, 1 / sz); mp.inputs['Location'].default_value = (seed * 7.3, seed * 3.1, seed); nt.links.new(g.outputs['Position'], mp.inputs['Vector']); n = _noise(nt, 1, 7, .56, mp.outputs[0], .35)
    dens = ramp(nt, n, *sharp, floor, 1)
    if top: a = mth(nt, 'MULTIPLY', ramp(nt, s.outputs[2], zlo, zhi), ramp(nt, s.outputs[2], zhi, top, 1, 0)); a = mth(nt, 'MULTIPLY', a, dens)
    else: a = ramp(nt, mth(nt, 'MULTIPLY_ADD', mth(nt, 'SUBTRACT', n, .5), (zhi - zlo) * 1.3, s.outputs[2]), zlo, zhi, 1, 0)
    a = mth(nt, 'MULTIPLY', a, op); e = _n(nt, 'Emission'); e.inputs[0].default_value = (*hexc(color), 1); e.inputs[1].default_value = E; t = _n(nt, 'BsdfTransparent'); mx = _n(nt, 'MixShader'); nt.links.new(a, mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0]); m.cycles.emission_sampling = 'NONE'
    z1 = top or zhi + (zhi - zlo); z0 = zlo if top else zlo - 4 * (zhi - zlo) - 200
    return mesh([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], m, group='amb', hide_shadow=True)

# ---------- небо ----------
sky([(0, '#FFC888'), (.045, '#FFAE80'), (.10, '#F0868A'), (.17, '#B066A4'), (.27, '#5E58AC'), (.45, '#33428F'), (1, '#1E2C66')], .5, 'amb')
at = lambda X, Y, D: ((X - 800) * D / 1200, D - 9, 1.7 - (Y - 585) * D / 1200)      # точка на расстоянии D
# вершина: одинокий пик, уклон растёт к макушке
def u_peak(x, y): r = np.hypot(x - .5, y - .5); return .25 + .5 * np.exp(-(r / .3) ** 2) + 2 * np.exp(-(r / .08) ** 2)
def t_peak(x, y): r = np.hypot(x - .5, y - .5); return .5 + 1.5 * np.exp(-(r / .16) ** 1.5)
D5 = 6000; Hp = 425 * D5 / 1200; px5, py5, _ = at(1046, 585, D5)
pk, V5 = land(rough(terrain('peak', u_peak, 22, 1024, t_peak, 2, 4e-4, 5), 4, .004, 30), px5, py5, 5600, 5600, Hp * 1.12, -Hp * .12, rock('#80604F', '#8A66A4', .12, 60, 980, '#F0A08A', (.40, .60), .5, 20, .007, (Hp * .84, Hp * 1.02, '#FFC070', .6)), group='amb')
top = V5[V5[:, 2].argmax()]
# хребты от дальнего к ближнему: D, вершины по экрану, цвет воздуха
def u_range(seed, w=.2): return lambda x, y: np.exp(-((y - .5 - .12 * fbm(x * 2.2, x * 0 + seed, seed, 3)) / w) ** 2) * (.25 + 1.6 * np.clip(.5 + .9 * fbm(x * 2.7, y * 1.5 + 5, seed + 9, 3), 0, 2)) + .08
RG = [('r4', 31, 3900, 445, '#8A6C8C', '#D97F96', .66, '#FFAE8C', 90), ('r3', 42, 2700, 498, '#6A527A', '#B56F8E', .62, '#F09A88', 70), ('r2', 53, 1750, 540, '#4A3A66', '#7C5088', .50, '#E2929A', 60)]
for i, (nm, sd, D, Yt, col, hz, air, low, _) in enumerate(RG):
    cx, cy, zt = at(1030, Yt, D); zb = -.13 * D; span = D * 1.05; h = rough(terrain(nm, u_range(sd), sd, 1024, .7, 2, (3e-5, 6e-5, 1.2e-4)[i], 6), sd, .002, 30)
    land(h, cx, cy, span, span * .8, zt - zb, zb, rock(col, hz, air, zb + (zt - zb) * .22, zb + (zt - zb) * .80, low, None, .5, 6, .012), group='amb')
# ближние предгорья: два плеча, между ними долина с туманом
def u_near(x, y): v = .35 + 1.3 * np.clip(np.abs(x - .47) / .36, 0, 1) ** 1.3; return (np.exp(-((y - .55) / .2) ** 2) + .1) * v * (1 + .7 * fbm(x * 4, y * 4, 77, 4))
D1 = 900; cx, cy, zt = at(1030, 548, D1); zb = -.16 * D1; nr, V1 = land(rough(terrain('near', u_near, 64, 1024, .7, 2, 1e-4, 6), 66, .002, 30), cx, cy, D1 * 1.05, D1 * .8, zt - zb, zb, rock('#2A2144', '#43305F', .30, zb + 40, zb + 118, '#C98098', None, .5, 3, .03), group='amb')
# лес на ближних склонах: тёмные ели, внизу тонут в тумане
def firs(n, h0, h1, seed):
    r = np.random.default_rng(seed); q = r.integers(0, len(V1), n * 6); x, y, z = V1[q].T; X = 800 + x * 1200 / (y + 9); ok = (X > 560) & (X < 1500) & (z > zb + 20) & (fbm(x / 60, y / 60, 5, 4) + r.uniform(-.25, .25, len(q)) > -.05); P = V1[q][ok][:n]; P[:, :2] += r.normal(0, .6, (len(P), 2))
    t = lathe([(.001, 0), (.17, .02), (.11, .30), (.145, .31), (.08, .58), (.105, .59), (.001, 1)], (0, 0, 0), rock('#1B1636', '#3A2A58', .26, zb + 40, zb + 118, '#C98098', None, .5, 0, .03), 7); instances(P, t, r.uniform(h0, h1, len(P)), r.uniform(0, 6, len(P))).lightgroup = 'amb'
firs(26000, 3.2, 7.5, 1)
veil(-3000, 6000, 5000, 60, 700, '#FFB07E', .8, 1500, 500, seed=1)
veil(-2000, 4000, 3150, -40, 210, '#F8A182', .8, 700, 200, seed=2)
veil(-1500, 3000, 2080, -110, 60, '#E88F88', .8, 500, 130, seed=3)
veil(-900, 2000, 1230, -110, 10, '#CC7C90', .8, 330, 80, seed=4)
z_ = lambda Y, D: 1.7 - (Y - 585) * D / 1200
veil(px5 - 2600, px5 + 2600, py5 - 2700, z_(398, 3300), z_(385, 3300), "#FFB98A", .92, 620, 46, .60, z_(318, 3300), (.34, .68), 6)
def glow_card(y, c, L, kind, color, op, E):
    """kind 'halo' — мягкий свет вокруг макушки, 'plume' — снежный флаг, который ветер уносит с вершины вправо"""
    m, nt, b = _mat('glow'); nt.nodes.remove(b); g, s = pos(nt); u = mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', s.outputs[0], c[0]), 1 / L); w = mth(nt, 'MULTIPLY', mth(nt, 'SUBTRACT', s.outputs[2], c[2]), 1 / L)
    if kind == 'halo': a = mth(nt, 'EXPONENT', mth(nt, 'MULTIPLY', mth(nt, 'ADD', mth(nt, 'MULTIPLY', u, u), mth(nt, 'MULTIPLY', w, w)), -5))
    else:
        mp = _n(nt, 'Mapping'); mp.inputs['Scale'].default_value = (2.4 / L, 0, 9 / L); mp.inputs['Rotation'].default_value = (0, .16, 0); nt.links.new(g.outputs['Position'], mp.inputs['Vector']); n = _noise(nt, 1, 7, .6, mp.outputs[0], .8)
        v = mth(nt, 'DIVIDE', mth(nt, 'SUBTRACT', w, mth(nt, 'MULTIPLY_ADD', u, .20, .0)), mth(nt, 'MULTIPLY_ADD', u, .24, .035)); a = mth(nt, 'MULTIPLY', mth(nt, 'EXPONENT', mth(nt, 'MULTIPLY', mth(nt, 'MULTIPLY', v, v), -1.6)), mth(nt, 'MULTIPLY', ramp(nt, u, -.03, .05), ramp(nt, u, .1, .95, 1, 0))); a = mth(nt, 'MULTIPLY', a, ramp(nt, n, .30, .66, .15, 1))
    e = _n(nt, 'Emission'); e.inputs[0].default_value = (*hexc(color), 1); e.inputs[1].default_value = E; t = _n(nt, 'BsdfTransparent'); mx = _n(nt, 'MixShader'); nt.links.new(mth(nt, 'MULTIPLY', a, op), mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0]); m.cycles.emission_sampling = 'NONE'
    return mesh([(c[0] - L * 1.1, y, c[2] - L * 1.1), (c[0] + L * 1.1, y, c[2] - L * 1.1), (c[0] + L * 1.1, y, c[2] + L * 1.1), (c[0] - L * 1.1, y, c[2] + L * 1.1)], [(0, 1, 2, 3)], m, group='sun', hide_shadow=True)
k = (D5 - 760) / D5; tp = (top[0] * k, 0, 1.7 + (top[2] - 1.7) * k); glow_card(top[1] - 740, tp, 600, 'halo', '#FFAE7C', .42, 1.15); glow_card(top[1] - 760, tp, 420, 'plume', '#FFC898', .9, .95)
# солнце для гор: свет достаёт только верхнюю половину вершины
col = bpy.data.collections.new('peak'); col.objects.link(pk); s1 = sun((1, .42, -.20), 4.2, '#FF8A24', 1.6, 'sun'); s1.light_linking.receiver_collection = col
rng = np.random.default_rng(3); yy = np.linspace(-9000, 9000, 60); zz = Hp * .50 + 4500 * .185 + 60 * np.cumsum(rng.normal(size=60)) * .35
oc = prism([(-9000, -4000)] + list(zip(yy, zz)) + [(9000, -4000)], (), 50, 'x', (px5 - 4500, py5, 0), .01, flat('#000000'), hide_camera=True); [setattr(oc, k, False) for k in ('visible_diffuse', 'visible_glossy', 'visible_transmission')]

# ---------- лоджия ----------
FL = polished('#6E5668', .2, .03, tile=1.5, grout=.008)
for n in FL.node_tree.nodes:                             # переходы шума без «островков»
    if n.type == 'MAP_RANGE': n.inputs[1].default_value, n.inputs[2].default_value = .05, .95
W1 = plaster('#826A78', vary=.05); AW = 2.32; Yt = 70; YP = 755; ac = [wx(756), wx(1030), wx(1304)]; hA = wz(Yt)
ops = [archp(c, AW, hA, 0, 64) for c in ac] + [archp(wx(1505), .88, 2.40, 0, 48)]
wall(-13, 13, 0, 9.6, YW, TH, ops, W1, .025)
PH_ = .62; box(wx(756) - 1.17, wx(1304) + 1.17, YW + .18, YW + TH - .12, 0, PH_ - .07, W1, .02); box(wx(756) - 1.158, wx(1304) + 1.158, YW + .10, YW + TH - .04, PH_ - .07, PH_, stone('#C9A2A0', .5), .015)
box(-13, 13, -16, YW + TH, -.3, 0, FL, 0)
box(-13, 13, -16, YW + TH, 9.6, 9.9, W1, 0); box(-13.3, -13, -16, YW + TH, 0, 9.9, W1, 0); box(13, 13.3, -16, YW + TH, 0, 9.9, W1, 0)
# заголовок стоит на полке
def title(s, X0, X1, Yb, y, dep, mat):
    o = text(s, 1, (0, y, 0), dep, mat, bevel=.02); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; a, b = min(v.x for v in bb), max(v.x for v in bb); d = y + 9; x0 = (X0 - 800) * d / 1200; k = (X1 - X0) * d / 1200 / (b - a) if X1 else title.k; title.k = k
    o.matrix_world = Matrix.Translation((x0, y, 1.7 - (Yb - 585) * d / 1200)) @ Matrix.Diagonal((k, 1, k * 1.09, 1)) @ Matrix.Translation((-a, -y, 0)) @ o.matrix_world; print('TITLE', s, 'h px', k * 1.09 * 1200 / d); return o
LT = plaster('#F2D3C4', .7, .03); YT = YW - .34; zT = lambda Y: 1.7 - (Y - 585) * (YT + 9) / 1200
title('ПРЕДГОРЬЯХ', 90, 588, 226, YT, .30, LT); title('В', 90, None, 226 - 60 - 9, YT, .30, LT)
for Y in (226, 226 - 60): box(wx(72), wx(606), YT + .015, YW + .05, zT(Y) - (.07 if Y == 226 else -.012), zT(Y) + (0 if Y == 226 else .087), W1, .012)
# свет в лоджии
rm = bpy.data.collections.new('room'); [rm.objects.link(o) for o in R.sc.collection.objects if o.type == 'MESH' and o.location.y < 50 and o.dimensions.y < 40]
s2 = sun((.80, -1, -.46), 7.5, '#FF9468', 2.0, 'sun'); s2.light_linking.receiver_collection = rm
area((-3, -8, 7.5), (-4, 3, 3), 6, 260, '#9C92E0', 'amb')
area((3.5, -1.5, 8.6), (-4.5, 3, 4.2), 2.4, 45, '#FFAE94', 'sun')
portal(wx(1505), YW + .5, .88, 2.40, 0, '#FFA04E', .7, 26); box(wx(1505) - .7, wx(1505) + .7, YW + TH - .02, YW + TH + .1, 0, 2.8, W1, 0)
FUR = cat_black().copy(); FUR.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .05; FUR.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.004, .003, .006, 1)
cat('sit', (wx(1008), YW + .45, PH_), 172, .47, FUR)
anchor('peak', top); anchor('foot', V1[np.argmax(np.where(np.abs(V1[:, 0] - at(1300, 0, D1)[0]) < 60, V1[:, 2], -1e9))])
R.meta['text'] = [[90, 260, 560, 700]]
if os.environ.get('CROP'): r = R.sc.render; r.use_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = map(float, os.environ['CROP'].split(','))      # проба участка
render(grade=dict(auto=.17, expo=-.1, bloom=.10, contrast=1.08, sat=1.06))
