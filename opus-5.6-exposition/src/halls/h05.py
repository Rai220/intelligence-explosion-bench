import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _mat, _n, _noise
from datetime import date
# Зал 5. EV -1. «17 часов»: свеча как часы. Высота свечи — длина задачи, которую ИИ решает в половине случаев.
LOG = sys.argv[-1] == 'log'
DATA = [('2022-03-15', .599), ('2023-03-14', 3.987), ('2023-11-06', 4.045), ('2024-05-13', 6.991), ('2024-06-20', 11.395), ('2024-09-12', 20.327),
        ('2024-10-22', 20.523), ('2024-12-05', 38.832), ('2025-02-24', 60.389), ('2025-04-16', 119.733), ('2025-08-07', 203.013), ('2025-11-18', 224.326),
        ('2025-11-24', 292.995), ('2025-12-11', 352.249), ('2026-02-05', 718.807), ('2026-04-07', 1044.78)]
VMAX = DATA[-1][1]; NL = 11                    # первые 11 огней — левая группа, последние 5 — правая
def year(s): d = date.fromisoformat(s); a = date(d.year, 1, 1); return d.year + (d - a).days / (date(d.year + 1, 1, 1) - a).days
def height_px(v): return 560 * (math.log10(v) - math.log10(.3)) / (math.log10(VMAX) - math.log10(.3)) if LOG else 560 * v / VMAX
F = 1350; start('h05', f=F, eye=(0, -13, 1.7), vp=(800, 600), groups=('amb', 'fireL', 'fireR', 'door'), clamp=4)
YW = 3.4; K = (YW + 13) / F; rng = np.random.default_rng(5)      # K — метров в пикселе на задней стене
WALL = plaster('#4B3A27', .92, .10, 1.3); FLOOR = polished('#08070A', .07, wave=.0004, spec=.7)

def leaf(cx, cy, R0):
    """Сусальное золото апсиды: квадраты листов, каждый с чуть своим блеском, лёгкая рябь."""
    m, nt, b = _mat('leaf'); L = nt.links; sx = _n(nt, 'SeparateXYZ'); L.new(_n(nt, 'TexCoord').outputs['Object'], sx.inputs[0]); M = lambda op, a, v: (lambda n: (L.new(a, n.inputs[0]), L.new(v, n.inputs[1]) if not isinstance(v, (int, float)) else setattr(n.inputs[1], 'default_value', v), n.outputs[0])[-1])(_n(nt, 'Math', operation=op))
    an = M('ARCTAN2', M('SUBTRACT', sx.outputs[1], cy), M('SUBTRACT', sx.outputs[0], cx)); cv = _n(nt, 'CombineXYZ'); L.new(M('MULTIPLY', an, R0), cv.inputs[0]); L.new(sx.outputs[2], cv.inputs[1])
    br = _n(nt, 'TexBrick'); br.offset = 0; br.inputs['Scale'].default_value = 1 / .30; br.inputs['Brick Width'].default_value = 1; br.inputs['Row Height'].default_value = 1; br.inputs['Mortar Size'].default_value = .012; br.inputs['Mortar Smooth'].default_value = .6; br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); br.inputs['Mortar'].default_value = (.5, .5, .5, 1); L.new(cv.outputs[0], br.inputs['Vector'])
    rr = _n(nt, 'MapRange'); L.new(br.outputs['Color'], rr.inputs[0]); rr.inputs[3].default_value = .42; rr.inputs[4].default_value = .455; L.new(rr.outputs[0], b.inputs['Roughness']); mx = _n(nt, 'Mix', data_type='RGBA'); L.new(br.outputs['Color'], mx.inputs[0]); mx.inputs[6].default_value = (*hexc('#A2742E'), 1); mx.inputs[7].default_value = (*hexc('#A47630'), 1); L.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Metallic'].default_value = 1
    b1 = _n(nt, 'Bump', invert=True); b1.inputs['Distance'].default_value = .0015; b1.inputs['Strength'].default_value = 1; L.new(br.outputs['Fac'], b1.inputs['Height']); b2 = _n(nt, 'Bump'); b2.inputs['Distance'].default_value = .010; b2.inputs['Strength'].default_value = 1; L.new(_noise(nt, 3.2, 4), b2.inputs['Height']); L.new(b1.outputs[0], b2.inputs['Normal']); L.new(b2.outputs[0], b.inputs['Normal']); return m

# ---------- архитектура: стена, апсида за высокими свечами, дверь ----------
wx = lambda X: (X - 800) * K; wz = lambda Y: 1.7 + (600 - Y) * K
ac, ar, ah = wx(1236), 168 * K, wz(58); dx, dw, dh = wx(1475), 96 * K, 260 * K
box(-16, 16, -16, 12, -.3, 0, FLOOR, 0)
back = wall(-16, 16, 0, 13, YW, .55, [archp(ac, 2 * ar, ah), archp(dx, dw, dh)], WALL, .035)
zc = ah - ar; ap = [(ar, -.01), (ar, zc)] + [(max(1e-4, ar * math.cos(a)), zc + ar * math.sin(a)) for a in np.linspace(0, math.pi / 2, 48)][1:]
apse = lathe(ap, (ac, YW + .5, 0), leaf(ac, YW + .5, ar), 160, 3.2, 0, math.pi)
box(-16.4, -13.2, -16, 7, 0, 13, WALL, 0); box(13.2, 16.4, -16, 7, 0, 13, WALL, 0); box(-16, 16, -16, 12, 13, 13.3, WALL, 0); box(-16, 16, -16.4, -16, 0, 13, WALL, 0)
portal(dx, YW + .5, dw, dh, 0, '#FFAE5E', .17, 4)

# ---------- название: латунь на стене ----------
def title(s, X0, Y0, X1, Y1, y, depth, mat, **kw):
    k = (y + 13) / F; o = text(s, (Y1 - Y0) * k, (0, y, 0), depth, mat, **kw); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; a, b = min(v.x for v in bb), max(v.x for v in bb)
    o.matrix_world = Matrix.Translation(((X0 - 800) * k, 0, 1.7 + (600 - Y1) * k)) @ Matrix.Diagonal(((X1 - X0) * k / (b - a), 1, 1, 1)) @ Matrix.Translation((-a, 0, 0)) @ o.matrix_world; return o
T = title('17 ЧАСОВ', 92, 106, 828, 224, YW - .34, .30, metal('#DDA048', .25, .4), bevel=.03)

# ---------- свечи ----------
WAX = wax('#EFD8A4', .10); nt_ = WAX.node_tree; at_ = _n(nt_, 'Attribute'); at_.attribute_name = 'hot'; b_ = nt_.nodes['Principled BSDF']; b_.inputs['Subsurface Radius'].default_value = (1, .62, .30); b_.inputs['Emission Color'].default_value = (*hexc('#FFA850'), 1); nt_.links.new(at_.outputs['Fac'], b_.inputs['Emission Strength'])
def hot(o, z, h):
    """Воск под огнём просвечивает: свечение спадает вниз от верха свечи."""
    d = h - z; o.data.attributes.new('hot', 'FLOAT', 'POINT').data.foreach_set('value', (.030 * np.exp(-d / .09) + .013 * np.exp(-d / .5) + .0025).astype('f4')); return o
def candle(x, y, h, r, seed):
    """Свеча: радиус зависит от угла и высоты — потёки с каплями, оплывшее основание, вогнутый верх с неровным краем."""
    g = np.random.default_rng(seed); n = 176; A = np.linspace(0, TAU, n, endpoint=False); m = int(np.clip(h / .010, 14, 520)); s = np.linspace(0, 1, m); Z = s[:, None] * h
    rim = sum(g.uniform(.3, 1) * np.sin(k * A + g.uniform(0, 6)) for k in (1, 2, 3, 5)); rim = (rim - rim.max()) / np.ptp(rim) * min(.055, .22 * h)
    Rr = np.full((m, n), r) * (1 + .018 * np.sin(2 * A + 9 * s[:, None] + seed) + .012 * np.sin(3 * A - 5 * s[:, None]))
    for _ in range(int(6 + min(10, 3 * h))):                      # потёки
        a = g.uniform(0, TAU); L = min(h * 1.1, .10 + g.uniform(0, 1) ** 1.7 * (.15 + .30 * h)); w = g.uniform(.13, .24); t = g.uniform(.10, .20) * r; ze = h - L; da = np.angle(np.exp(1j * (A - a - .05 * np.sin(6 * Z + a))))
        body = np.clip((Z - ze) / .03, 0, 1) ** .5 * (.65 + .35 * np.clip((h - Z) / .1, 0, 1)); bulb = .8 * np.exp(-((Z - ze - .035) / .032) ** 2); Rr += t * np.exp(-(da / w) ** 2) * (body + bulb)
    fl = .10 * r + .55 * r * np.exp(-Z / (.10 * r + .025)) + .35 * r * np.exp(-Z / .06) * np.maximum(0, np.sin(3 * A + seed) + .5 * np.sin(5 * A + 2 * seed)); Rr += np.where(Z < .8, fl - .10 * r, 0)
    Z = Z + s[:, None] ** 6 * rim; ca, sa = np.cos(A), np.sin(A); V = [np.stack([x + Rr * ca, y + Rr * sa, Z], -1).reshape(-1, 3)]
    dep = min(.075, .30 * h); top = Rr[-1]; zt = Z[-1]; q = np.linspace(1, 0, 15)[1:]                  # чаша расплава
    for u in q: rr = top * (u if u > 0 else 1e-4); V.append(np.stack([x + rr * ca, y + rr * sa, h - dep + (zt - h + dep) * np.clip((u - .55) / .45, 0, 1) ** 1.6 + (.012 * (1 - ((1 - u) / .12 - 1) ** 2) if u > .76 else 0)], -1))
    V = np.concatenate(V); rows = len(V) // n; i = (np.arange(rows - 1)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(rows - 1)[:, None] * n + (np.arange(n) + 1) % n).ravel()
    return hot(mesh_np(V, np.stack([i, j, j + n, i + n], 1), WAX, 1.2, mask='exhibit'), V[:, 2], h), h - dep
def puddle(x, y, h, r, seed):
    """Лужица застывшего воска с неровным краем; высота в центре ровно h."""
    g = np.random.default_rng(seed); n = 200; A = np.linspace(0, TAU, n, endpoint=False); e = r * (1 + sum(g.uniform(.03, .16) / k ** .4 * np.sin(k * A + g.uniform(0, 6)) for k in (2, 3, 4, 5, 7)))
    U = np.linspace(1, 0, 40); lip = min(h, .020); prof = lip * np.sqrt(np.clip(1 - np.clip((U - .90) / .10, 0, 1) ** 2, 0, 1)) + (h - lip) * np.clip(1 - (U / .72) ** 2, 0, 1) ** (.45 if h > .05 else 1)
    V = np.concatenate([np.stack([x + e * max(u, 1e-4) * 1.15 * np.cos(A), y + e * max(u, 1e-4) * np.sin(A), np.full(n, z)], -1) for u, z in zip(U, prof)]); i = (np.arange(39)[:, None] * n + np.arange(n)).ravel(); j = (np.arange(39)[:, None] * n + (np.arange(n) + 1) % n).ravel()
    return hot(mesh_np(V, np.stack([i, j, j + n, i + n], 1), WAX, 1.2, mask='exhibit'), V[:, 2], h + .06), h
def flame_mat():
    """Пламя: бело-жёлтое ядро, оранжевый край, прозрачность к контуру и у фитиля."""
    m, nt, b = _mat('flame'); nt.nodes.remove(b); L = nt.links; g = _n(nt, 'TexCoord'); sx = _n(nt, 'SeparateXYZ'); L.new(g.outputs['Generated'], sx.inputs[0]); lw = _n(nt, 'LayerWeight'); lw.inputs[0].default_value = .5
    core = _n(nt, 'Math', operation='SUBTRACT'); core.inputs[0].default_value = 1; L.new(lw.outputs['Facing'], core.inputs[1])
    rc = _n(nt, 'ValToRGB'); L.new(core.outputs[0], rc.inputs[0]); el = rc.color_ramp.elements; el[0].color = (*hexc('#FF5A0C'), 1); el[0].position = .05; el[1].color = (*hexc('#FFF0B8'), 1); el[1].position = .72; q = el.new(.36); q.color = (*hexc('#FFA62E'), 1)
    rz = _n(nt, 'ValToRGB'); L.new(sx.outputs[2], rz.inputs[0]); ez = rz.color_ramp.elements; ez[0].color = (.10, .13, .30, 1); ez[0].position = 0; ez[1].color = (1, .80, .60, 1); ez[1].position = 1; q = ez.new(.22); q.color = (1, .95, .9, 1)
    mx = _n(nt, 'Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; L.new(rc.outputs[0], mx.inputs[6]); L.new(rz.outputs[0], mx.inputs[7]); st = _n(nt, 'MapRange'); L.new(core.outputs[0], st.inputs[0]); st.inputs[1].default_value = .1; st.inputs[2].default_value = .75; st.inputs[3].default_value = .12; st.inputs[4].default_value = .8
    e = _n(nt, 'Emission'); L.new(mx.outputs[2], e.inputs[0]); L.new(st.outputs[0], e.inputs[1]); tr = _n(nt, 'BsdfTransparent'); al = _n(nt, 'MapRange'); L.new(core.outputs[0], al.inputs[0]); al.inputs[1].default_value = .02; al.inputs[2].default_value = .38; ms = _n(nt, 'MixShader'); L.new(al.outputs[0], ms.inputs[0]); L.new(tr.outputs[0], ms.inputs[1]); L.new(e.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], nt.nodes['Material Output'].inputs[0]); return m
FLAME = flame_mat(); WICK = flat('#120C08'); room = bpy.data.collections.new('room')
for o in R.sc.collection.objects:
    if o.type == 'MESH' and o.pass_index == 0: room.objects.link(o)
def flame(x, y, z, h, grp, lean):
    """Капля огня с фитилём. Ближний свет слабый (чтобы воск не выгорал), дальний освещает только стены."""
    P = [(1e-4, 0)] + [(h * .185 * math.sin(math.pi * u ** .62) ** .95 * (1 - .35 * u), h * u) for u in np.linspace(.015, .985, 40)] + [(1e-4, h)]
    o = lathe(P, (0, 0, 0), FLAME, 48, 3.2, mask='glow', group=grp, hide_shadow=True); o.visible_diffuse = False; o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Shear('XY', 4, (lean, 0))
    point((x, y, z + h * .45), 1.4, '#FFBE78', .05, grp); far = point((x, y - .02, z + h * .5), 6 if i < NL else 20, '#FFC987', .10, grp); far.light_linking.receiver_collection = room
FL = []; H = 34 * 13 / F
for i, (s, v) in enumerate(DATA):
    t = year(s); X = 140 + (t - 2022.20) / 4.07 * 1150; hp = height_px(v); y = {11: -.24, 12: .02, 13: .26}.get(i, 0); d = y + 13; x = (X - 800) * d / F; h = hp * d / F
    r = np.interp(hp, [12, 60, 200, 560], [11.5, 12.5, 14, 17]) * 13 / F
    if hp < 14: o, zt = puddle(x, y, h, .20 if hp > 3 else .23, 40 + i)
    else: o, zt = candle(x, y, h, r * .92, 60 + i)
    lean = rng.uniform(-.05, .05); w0 = h + .045; tube([(x, y, zt - .01), (x + .004, y, zt + .02), (x + lean * .1, y, w0 + .025), (x + .012, y - .004, w0 + .05)], .0085, WICK)
    grp = 'fireL' if i < NL else 'fireR'; o.lightgroup = grp; flame(x, y, w0, H * d / 13, grp, lean); anchor(f'c{i}', (x, y, h)); a, b, c = px(x, y, w0 + H * .5); FL.append(dict(x=round(a, 2), y=round(b, 2), z=round(c, 3), h=34))
R.meta['flames'] = FL

# ---------- свет ----------
ambient('#2C3A66', .035, 'amb'); area((6, -9, 10), (0, 4, 3), 6, 12, '#5A6890', 'amb')
tc = bpy.data.collections.new('title'); tc.objects.link(T)      # отсвет огней только на буквы
for g, X, P in (('fireL', -9.5, 1.6), ('fireR', -3.6, 5)): l = area((X, -3.4, 8.3), (X * .7, YW, 6.9), 6.5, P, '#FFD08A', g, 1.1); l.light_linking.receiver_collection = tc
wc = bpy.data.collections.new('wax'); [wc.objects.link(o) for o in R.sc.collection.objects if o.pass_index == 4]      # тёплый бок свечей: свет всего ряда слева
l = area((-5, -4.5, 1.8), (4, 0, 2), 2.4, 16, '#FFC98E', 'fireL'); l.light_linking.receiver_collection = wc
cat('sit', CAT := (at_px(1358, 0, -1.2)[0], -1.2, 0), -58, .50, eyes='#4A5A22', group='amb')
cc = bpy.data.collections.new('cat'); [cc.objects.link(o) for o in R.sc.collection.objects if o.pass_index == 3]      # тёплый контур на кошачьей спине
l = area((CAT[0] - 1.5, .5, 2.4), (CAT[0], -1.2, .3), .5, 3, '#FFC98A', 'fireR'); l.light_linking.receiver_collection = cc
R.meta['text'] = [[90, 265, 600, 480]] if LOG else [[90, 265, 800, 560]]
render('log' if LOG else 'main', grade=dict(auto=.085, expo=-.9, scot=.1, bloom=.10, bloom_r=1.3, contrast=1.08))
