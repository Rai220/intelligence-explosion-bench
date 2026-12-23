import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _mat, _noise, _n, _bump
# Зал 21. EV 15. Полдень. Музей сверху оказывается раковиной наутилуса: 21 камера, логарифмическая спираль.
V = sys.argv[-1] if sys.argv[-1] in ('main', 'z1', 'z2') else 'main'
F0, VP0 = 1560, (1126, 330); EL = math.radians(63); DIST = 158; eye = (0, -DIST * math.cos(EL), DIST * math.sin(EL))
GR = math.log(3.1) / TAU; DA = math.radians(33); N = 21; A_END = math.radians(-62); A0 = A_END - N * DA; REND = 55.0
R_ = lambda a: REND * math.exp(GR * (a - A_END)); XY = lambda a, r: (r * math.cos(a), r * math.sin(a)); HW = lambda a: .14 + .098 * R_(a)
K = {'main': 1, 'z1': 3.5, 'z2': 12.5}[V]
def raw(p):                                   # проекция основной камеры, нужна для вложенных увеличений
    q = Vector((0, 0, 0)) - Vector(eye); M_ = q.normalized().to_track_quat('-Z', 'Y').to_matrix().transposed() @ (Vector(p) - Vector(eye)); return VP0[0] + F0 * M_.x / -M_.z, VP0[1] - F0 * M_.y / -M_.z
am = A0 + DA * .5; P1 = raw((*XY(am, (R_(am) + R_(am - TAU)) / 2), 0)); P1 = (P1[0] + (0 if V == 'z2' else 14), P1[1] + 6)
vp = VP0 if K == 1 else (800 - (P1[0] - VP0[0]) * K, 450 - (P1[1] - VP0[1]) * K)
start('h21', f=F0 * K, eye=eye, vp=vp, groups=('amb', 'sun'), clamp=8); look((0, 0, 0))
COL = ['#16264a', '#59657c', '#1f3f74', '#6c7fa8', '#a8561f', '#a3161b', '#1c3fd0', '#f4efe6', '#0b7a70', '#7a2fb0', '#1a2be0', '#c8507c', '#f0562c', '#f2a072', '#cfe4ee', '#efe2cf', '#f6ead2', '#f2a01e', '#2fb6cf', '#3f9a4a', '#fff4dc']
WH = plaster('#F7F2EA', vary=.03, bump=.6)
# ---------- море ----------
m, nt, b = _mat('sea'); co = _n(nt, 'TexCoord').outputs['Object']; ln = _n(nt, 'VectorMath', operation='LENGTH'); wv = _noise(nt, .055, 5, .55, co, .6); nt.links.new(co, ln.inputs[0]); ad = _n(nt, 'Math', operation='MULTIPLY_ADD'); nt.links.new(wv, ad.inputs[0]); ad.inputs[1].default_value = 34; nt.links.new(ln.outputs['Value'], ad.inputs[2])
mr = _n(nt, 'MapRange'); nt.links.new(ad.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 66; mr.inputs[2].default_value = 165; cr = _n(nt, 'ValToRGB'); nt.links.new(mr.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position = 0; e[0].color = (*hexc('#C4F5E4'), 1); e[1].position = 1; e[1].color = (*hexc('#0C7C98'), 1)
for p_, c_ in ((.10, '#A6ECDD'), (.30, '#5AD6CF'), (.58, '#22AFBD')): q = e.new(p_); q.color = (*hexc(c_), 1)
wn = _n(nt, 'TexNoise'); wn.inputs['Scale'].default_value = .22; nt.links.new(co, wn.inputs['Vector']); vm = _n(nt, 'VectorMath', operation='MULTIPLY_ADD'); nt.links.new(wn.outputs['Color'], vm.inputs[0]); vm.inputs[1].default_value = (4, 4, 4); nt.links.new(co, vm.inputs[2]); vo = _n(nt, 'TexVoronoi', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = .36; vo.inputs['Smoothness'].default_value = .3; nt.links.new(vm.outputs[0], vo.inputs['Vector']); pw = _n(nt, 'Math', operation='POWER'); nt.links.new(vo.outputs['Distance'], pw.inputs[0]); pw.inputs[1].default_value = 3.4
ml = _n(nt, 'Math', operation='MULTIPLY_ADD'); nt.links.new(pw.outputs[0], ml.inputs[0]); ml.inputs[1].default_value = 1.1; ml.inputs[2].default_value = .84; sc_ = _n(nt, 'VectorMath', operation='SCALE'); nt.links.new(cr.outputs[0], sc_.inputs[0]); nt.links.new(ml.outputs[0], sc_.inputs['Scale']); nt.links.new(sc_.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .12; b.inputs['IOR'].default_value = 1.33; _bump(nt, b, [(.35, 3, .10), (1.6, 3, .03)])
box(-900, 900, -400, 1400, -.6, -.35, m, 0, mask='water')
# ---------- раковина ----------
def ribbon(a, r, th, z0, h, mat, bev=.07, close=True):
    """Стена вдоль кривой: a, r — углы и радиусы оси, th — толщина, h — высота"""
    a, r, th, h = np.broadcast_arrays(np.asarray(a, float), r, th, h); x, y = r * np.cos(a), r * np.sin(a); dx, dy = np.gradient(x), np.gradient(y); l = np.hypot(dx, dy) + 1e-9; nx, ny = -dy / l, dx / l; t = th / 2; bv = np.minimum(bev, t * .6)
    prof = [(-t, 0 * h + z0), (-t, h - bv), (-t + bv * .3, h - bv * .3), (-t + bv, h), (t - bv, h), (t - bv * .3, h - bv * .3), (t, h - bv), (t, 0 * h + z0)]; n = len(a); k = len(prof); VV = np.concatenate([np.stack([x + nx * o, y + ny * o, z], 1) for o, z in prof]); F = []
    for i in range(k - 1): j = np.arange(n - 1); F.append(np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], 1))
    F = np.concatenate(F); caps = [tuple(i * n for i in range(k)), tuple(i * n + n - 1 for i in range(k))][::1]; o = mesh_np(VV, F, mat, .6); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    for c in caps: bm.faces.new([bm.verts[i] for i in c])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.6); return o
TH = lambda a: .03 + .0185 * R_(a)
sp = np.linspace(A0 - TAU * 2.4, A_END, 1500); rr = np.array([R_(a) for a in sp]); ribbon(sp, rr, np.array([TH(a) for a in sp]), -.4, np.array([HW(a) for a in sp]), WH)
def slab(a, r0, r1, z0, z1, mat, bevel=.05):
    P = [XY(q, r) for q, r in zip(a, r1)] + [XY(q, r) for q, r in zip(a[::-1], r0[::-1])]; return prism(P, (), z1 - z0, 'z', (0, 0, (z0 + z1) / 2), bevel, mat)
ce, sz = [], []
for i in range(-15, N):                       # отрицательные номера: тёмные залы, что были до первого
    a = A0 + i * DA; b_ = a + DA; q = np.linspace(a, b_, 26); bulge = lambda u: .20 * math.sin(math.pi * u)
    s0 = [(a + bulge(u), R_(a - TAU) + (R_(a) - R_(a - TAU)) * u) for u in np.linspace(0, 1, 22)]; s1 = [(b_ + bulge(u), R_(b_ - TAU) + (R_(b_) - R_(b_ - TAU)) * u) for u in np.linspace(0, 1, 22)]
    P = [XY(t, R_(t)) for t in q] + [XY(*t) for t in s1[::-1]] + [XY(t, R_(t - TAU)) for t in q[::-1]] + [XY(*t) for t in s0]; FM = plaster(('#0b1224', '#101a33')[i % 2], vary=.05, bump=.3) if i < 0 else plaster(COL[i], vary=.05, bump=.5) if i else polished(COL[i], .08)
    prism(P, (), .5, 'z', (0, 0, -.2), .001, FM)
    mid = [t for t in s0]; r_ = np.array([t[1] for t in mid]); th_ = np.array([t[0] for t in mid]); u = np.linspace(0, 1, 60); rs = np.interp(u, np.linspace(0, 1, 22), r_); ts = np.interp(u, np.linspace(0, 1, 22), th_)
    if 1:                                     # перегородка с проёмом: двери всех залов стоят на одной линии маршрута
        for lo, hi in ((0, .40), (.60, 1)): k = (u >= lo - .01) & (u <= hi + .01); ribbon(ts[k], rs[k], TH(a) * .8, -.3, HW(a) * .86, WH, .05)
    if i < 0: continue
    am = (a + b_) / 2; rm = (R_(am) + R_(am - TAU)) / 2; ce.append((*XY(am + .10, rm), .05)); sz.append(.212 * R_(am))
q = np.linspace(A0 - TAU * 1.2, A_END - .10, 1100); rt = np.array([(R_(t) + R_(t - TAU)) / 2 for t in q]) * (1 + .0 * q); wd = .0095 * rt; BR = metal('#F0B848', .28)
VV = np.concatenate([np.stack([(rt + s * wd) * np.cos(q + .10), (rt + s * wd) * np.sin(q + .10), 0 * q + .075], 1) for s in (-1, 1)]); j = np.arange(len(q) - 1); mesh_np(VV, np.stack([j, j + 1, len(q) + j + 1, len(q) + j], 1), BR)
for k, (g0, g1, z) in enumerate(((0, .045, .02), (.0, .085, -.14), (.0, .13, -.27))):    # террасы уходят в воду
    t = np.linspace(A_END - TAU * .985, A_END + .02, 260); slab(t, np.array([R_(x) * .99 for x in t]), np.array([R_(x) * (1 + g1) for x in t]), -.6, z, stone('#F0E7D8', .7), .04)
# пирс от последнего зала
rp = (R_(A_END) + R_(A_END - TAU)) / 2; WDK = wood('#E3C08E', .6); T_ = Vector((-math.sin(A_END), math.cos(A_END), 0)); N_ = Vector((math.cos(A_END), math.sin(A_END), 0)); base_ = N_ * rp
for k in range(34): o = box(-1.9, 1.9, -.36, .36, -.12, .06, WDK, .03); o.matrix_world = Matrix.Translation(base_ + T_ * (1.2 + k * .82)) @ Matrix.Rotation(A_END, 4, 'Z')
for k in range(0, 34, 6):
    for sd in (-1.7, 1.7): cyl(base_ + T_ * (1.2 + k * .82) + N_ * sd + Vector((0, 0, -.6)), .17, 1.5, WDK, 16)
# ---------- миниатюры ----------
def at(i): return Vector(ce[i]), sz[i]
def pbox(c, s, x0, x1, y0, y1, z0, z1, mat, bv=.02): return box(c.x + x0 * s, c.x + x1 * s, c.y + y0 * s, c.y + y1 * s, c.z + z0 * s, c.z + z1 * s, mat, bv * s)
def pt(c, s, x, y, z): return (c.x + x * s, c.y + y * s, c.z + z * s)
def A_(c, s, x, y, w, h, d, mat, hole=.62, rise=None): return prism(rectp(x - w / 2, 0, x + w / 2, h) if hole is None else archp(x, w, h), [archp(x, w * hole, h - w * (1 - hole) / 2, .001)] if hole else [], d, 'y', (0, 0, 0), .012, mat)
def put(o, c, s): return place(o, (c.x, c.y, c.z), (0, 0, 0), s)
c, s = at(0); put(text('А', 1.0, (0, -.2, 0), .4, WH), c, s); sphere(pt(c, s, .62, .5, .22), .2 * s, ceramic('#FFFFFF'))
c, s = at(1); cyl(pt(c, s, 0, 0, 0), .34 * s, .5 * s, stone('#D9DCE2', .3)); lathe([(.3, .5), (.3, .85)] + [(.3 * math.cos(t), .85 + .3 * math.sin(t)) for t in np.linspace(.1, 1.5, 12)], (0, 0, 0), glass('#F4FAFF')).matrix_world = Matrix.Translation(c) @ Matrix.Diagonal((s, s, s, 1)); box(*[v for v in (c.x - .025 * s, c.x + .025 * s, c.y - .025 * s, c.y + .025 * s, c.z + .5 * s, c.z + .95 * s)], wood('#E8CFA6'), .002); sphere(pt(c, s, 0, 0, .98), .055 * s, flat('#C22A1E'))
c, s = at(2); [cyl(pt(c, s, .72 * math.cos(t), .72 * math.sin(t), 0), .07 * s, .62 * s, WH, 24) for t in np.linspace(-.35, math.pi + .35, 8)]; tube([pt(c, s, .72 * math.cos(t), .72 * math.sin(t), .66) for t in np.linspace(-.42, math.pi + .42, 40)], .075 * s, WH); tube([pt(c, s, .5 * math.cos(t), .5 * math.sin(t), .03) for t in np.linspace(0, TAU, 60)], .035 * s, emit('#FF8A3A', 2.2), True)
c, s = at(3); x = -.95
for w in (1.0, .5, .25, .125): put(A_(c, s, x + w * .5, 0, w * .94, w * .95, .3, WH, .74), c, s); x += w
c, s = at(4); [(cyl(pt(c, s, x, y, 0), .055 * s, h * s, wax(), 20), sphere(pt(c, s, x, y, h + .09), .05 * s, emit('#FFB648', 5), 16, 1.7)) for x, y, h in ((-.8, 0, .04), (-.55, .05, .06), (-.3, -.05, .1), (-.08, .04, .2), (.14, -.04, .34), (.36, .05, .55), (.58, 0, .95), (.82, .02, 1.35))]
c, s = at(5); P = [(-.95, 0)]; z = 0
for k in range(10): z += .045 if k < 5 else .13; P += [(-.95 + k * .19, z), (-.95 + (k + 1) * .19, z)]
P += [(.95, 0)]; put(prism(P, (), .6, 'y', (0, 0, 0), .008, plaster('#C4262A')), c, s); [sphere(pt(c, s, -.86 + k * .19, -.12, [.045, .09, .135, .18, .225, .355, .485, .615, .745, .875][k] + .07), .06 * s, BR, 24) for k in range(10)]
c, s = at(6); pbox(c, s, -.6, .6, -.1, .4, 0, 1.25, plaster('#2546D8')); dk = {(1, 2), (3, 0), (0, 4)}
for r in range(5):
    for k in range(5): put(prism(archp(-.44 + k * .22, .13, .16, .14 + r * .215), (), .02, 'y', (0, -.11, 0), .002, flat('#0b1840') if (r, k) in dk else emit('#FFC25A', 2.4)), c, s)
c, s = at(7); W0 = wood('#D9A567'); [sphere(pt(c, s, 0, .1, z), r * s, W0, 24, q) for z, r, q in ((.96, .10, 1.25), (.68, .15, 1.4), (.44, .12, 1.0))]; [tube([pt(c, s, x * .5, .1, .4), pt(c, s, x, .1, 0)], .05 * s, W0) for x in (-.12, .12)]; [tube([pt(c, s, x * .8, .1, .76), pt(c, s, x * 1.3, .06, .4)], .035 * s, W0) for x in (-.2, .2)]
for q, cl in ((-.75, '#17B8D8'), (0, '#E0359B'), (.75, '#F2C81E')): prism([pt(c, s, *p, 0)[:2] for p in [(-.09, .14), (.09, .14), (q + .2, .95), (q + .13, 1.12), (q - .13, 1.12), (q - .2, .95)]], (), .012, 'z', (0, 0, c.z + .03), .001, flat(cl))
c, s = at(8); pbox(c, s, -.8, -.45, -.2, .15, 0, .10, ceramic()); pbox(c, s, -.3, .05, -.2, .15, 0, .14, ceramic()); pbox(c, s, .3, .66, -.2, .15, 0, 1.9, BR)
c, s = at(9); [sphere(pt(c, s, x, -.1, r), r * s, ceramic(cl, .08) if r < .4 else glass('#FFFFFF'), 48) for x, r, cl in ((-.86, .12, '#2FD0C8'), (-.58, .14, '#6FD03A'), (-.26, .16, '#FFB52A'), (.1, .18, '#FF6A5A'), (.62, .42, ''))]; sphere(pt(c, s, .62, -.1, .07), .2 * s, ceramic('#FF2A66'), 32, .3)
c, s = at(10)
def zeta(t):
    d = [];  n = 40; sm = 0; term = 1 / n
    for k in range(n + 1):
        if k: term *= (n + k - 1) * (n - k + 1) * 4 / ((2 * k) * (2 * k - 1))
        sm += term; d.append(n * sm)
    k = np.arange(n); z = np.sum(((-1.) ** k) * (np.array(d[:n]) - d[n]) / np.sqrt(k + 1) * np.exp(-1j * t * np.log(k + 1))); return -z / d[n] / (1 - 2 ** (.5 - 1j * t))
Z = [zeta(t) for t in np.linspace(0, 42, 420)]; tube([pt(c, s, -.95 + 1.9 * k / 419, z.imag * .2, .55 + z.real * .2) for k, z in enumerate(Z)], .025 * s, BR); tube([pt(c, s, -1, 0, .55), pt(c, s, 1, 0, .55)], .012 * s, metal('#E6EAF0', .2)); [tube([pt(c, s, x, 0, 0), pt(c, s, x, 0, .55)], .012 * s, metal('#E6EAF0', .2)) for x in (-.98, .98)]
c, s = at(11); g = np.linspace(-1, 1, 70); X, Y = np.meshgrid(g, g); rng = np.random.default_rng(4); H_ = np.zeros_like(X)
for k in range(5): f = 1.7 * 2 ** k; ph = rng.uniform(0, 9, 4); H_ += (1 - np.abs(np.sin(X * f + ph[0] + .7 * np.sin(Y * f * .8 + ph[1])) * np.cos(Y * f + ph[2] + .6 * np.sin(X * f * .9 + ph[3])))) * .5 ** k
D_ = np.hypot(X - .2, Y - .1); H_ = np.clip((H_ - .9) * .28 + 1.15 * np.exp(-(D_ / .34) ** 1.5) - .1, 0, 9) * np.clip((1.02 - np.hypot(X, Y)) * 5, 0, 1); k_ = (np.arange(69)[:, None] * 70 + np.arange(69)[None]).ravel(); mt, nt2, b2 = _mat('mtn'); sx = _n(nt2, 'SeparateXYZ'); nt2.links.new(_n(nt2, 'NewGeometry').outputs['Position'], sx.inputs[0]); r2 = _n(nt2, 'ValToRGB'); mp2 = _n(nt2, 'MapRange'); nt2.links.new(sx.outputs[2], mp2.inputs[0]); mp2.inputs[1].default_value = c.z; mp2.inputs[2].default_value = c.z + 1.25 * s; nt2.links.new(mp2.outputs[0], r2.inputs[0]); nt2.links.new(r2.outputs[0], b2.inputs['Base Color']); b2.inputs['Roughness'].default_value = .9; e2 = r2.color_ramp.elements; e2[0].color = (*hexc('#6a2f6e'), 1); e2[1].color = (*hexc('#fffaf4'), 1); e2[1].position = .62; z_ = e2.new(.4); z_.color = (*hexc('#d98aa0'), 1)
mesh_np(np.stack([(c.x + X * s).ravel(), (c.y + Y * s).ravel(), (c.z + (H_ - .06) * s).ravel()], 1), np.stack([k_, k_ + 1, k_ + 71, k_ + 70], 1), mt)
c, s = at(12); prism(circp(0, 0, .62), (), .1, 'y', (0, 0, 0), .02, emit('#FFC04A', 1.8)).matrix_world = Matrix.Translation(pt(c, s, 0, .3, .66)) @ Matrix.Diagonal((s, s, s, 1)) @ AX['y'].to_4x4(); put(prism(circp(0, .66, .78), [circp(0, .66, .62)], .24, 'y', (0, .3, 0), .02, plaster('#FF7A48')), c, s)
c, s = at(13)
for k, cl in enumerate(('#C8442A', '#E8693E', '#F0908A', '#F6B07A', '#F8DC7A', '#A8DDB4', '#8CCBE8')): w = 1.8 - k * .235; put(prism(archp(0, w, w * .62 + .22), [archp(0, w - .2, w * .62 + .12, .001)], .16, 'y', (0, -.35 + k * .13, 0), .012, plaster(cl)), c, s)
c, s = at(14); WD = wood('#D9A15C'); [tube([pt(c, s, x, 0, 0), pt(c, s, x, .0, 1.9)], .03 * s, WD) for x in (-.13, .13)]; [tube([pt(c, s, -.13, 0, z), pt(c, s, .13, 0, z)], .022 * s, WD) for z in np.arange(.14, 1.8, .14)]; [sphere(pt(c, s, x, y, z), r * s, plaster('#FFFFFF', .95, .01), 40) for x, y, z, r in ((0, 0, 1.95, .3), (-.3, .05, 1.88, .22), (.32, 0, 1.87, .24), (.12, -.14, 1.84, .2), (-.12, .16, 2.05, .2))]
c, s = at(15); pw = lathe([(.001, 0), (.05, 0), (.05, .02), (.028, .05), (.016, .11), (.026, .125), (.032, .15), (.02, .178), (.001, .185)], (0, 0, -50), ceramic(), 16); G_ = [(x, y) for x in np.arange(-1.15, 1.16, .105) for y in np.arange(-1.15, 1.16, .105) if x * x + y * y < 1.15 and not (abs(x) < .12 and abs(y + .3) < .12)]; instances(np.array([pt(c, s, x + .02 * math.sin(y * 9), y + .02 * math.cos(x * 7), 0) for x, y in G_]) + np.array([0, 0, 50 * s * 1.5]), pw, np.full(len(G_), s * 1.5)); o = lathe([(.001, 0), (.05, 0), (.05, .02), (.028, .05), (.016, .11), (.026, .125), (.032, .15), (.02, .178), (.001, .185)], (0, 0, 0), ceramic('#E0281C'), 32); o.matrix_world = Matrix.Translation(pt(c, s, 0, -.3, 0)) @ Matrix.Diagonal((s * 2.6, s * 2.6, s * 2.6, 1))
c, s = at(16); PA = paper('#FFF8EA'); put(prism(rectp(-.85, 0, .85, 1.2), [archp(0, 1.3, .98, .1)], .08, 'y', (0, -.25, 0), .008, PA), c, s); [put(prism([(-.8, .02)] + [(-.8 + 1.6 * t, .2 + .16 * k + .16 * abs(math.sin(t * 9 + k * 1.3))) for t in np.linspace(0, 1, 60)] + [(.8, .02)], (), .02, 'y', (0, .22 - k * .15 + .3, 0), .002, paper(cl)), c, s) for k, cl in enumerate(('#F7C948', '#F2A65A', '#F6D9A8')[::-1])]; put(prism(circp(.2, .82, .16), (), .02, 'y', (0, .5, 0), .002, paper('#FFC733')), c, s); pbox(c, s, -.85, .85, .58, .62, 0, 1.2, PA)
c, s = at(17); OC = plaster('#F0A124'); ho = [archp(-.62 + k * .31, .2, .25, .06 + r * .31) for r in range(4) for k in range(5)]; put(prism(rectp(-.8, 0, .8, 1.3), ho, .4, 'y', (0, 0, 0), .008, OC), c, s); put(prism(rectp(-.79, .01, .79, 1.29), (), .02, 'y', (0, .2, 0), .002, plaster('#FFD98A')), c, s); put(prism(archp(.31, .2, .25, .06 + 2 * .31), (), .04, 'y', (0, -.1, 0), .002, flat('#000000', 1, 0)), c, s)
c, s = at(18); put(prism(rectp(-.6, 0, .6, 1.3), [rectp(-.42, .16, .42, 1.14)], .24, 'y', (0, 0, 0), .03, ceramic()), c, s); RD = ceramic('#E01E14', .12); tube([pt(c, s, 0, -.2, .95), pt(c, s, 0, -.26, .42)], .07 * s, RD); tube([pt(c, s, -.24, -.26, .36), pt(c, s, .24, -.26, .36)], .095 * s, RD); sphere(pt(c, s, 0, -.12, .97), .13 * s, RD, 32); pbox(c, s, -.5, .5, .06, .1, .1, 1.2, plaster('#EAF6F8'))
c, s = at(19); cyl(pt(c, s, -.4, 0, 0), .06 * s, .6 * s, wood('#8A5A34'), 20); lf = flat('#2F8A3A', .7); rng = np.random.default_rng(2); [sphere(pt(c, s, -.4 + .3 * x, .3 * y, .92 + .26 * z), .17 * s, lf, 20) for x, y, z in rng.normal(0, .62, (26, 3)).clip(-1.1, 1.1)]; [sphere(pt(c, s, -.4 + .46 * math.cos(t), .46 * math.sin(t) - .05, .9 + .24 * math.sin(3 * t)), .055 * s, ceramic('#FFC21E'), 16) for t in np.linspace(0, 6, 11)]; put(A_(c, s, .55, 0, .66, 1.05, .24, WH, .66), c, s); put(prism(archp(.55, .44, .94), (), .02, 'y', (0, .02, 0), .002, emit('#FFFFFF', 9)), c, s)
c, s = at(20); cat('flop', pt(c, s, -.1, -.15, .02), 20, 2.7); anchor('last', (c.x, c.y, 0))
for x, y, cl in ((.62, .62, '#F2552C'), (-.72, .52, '#2FB6CF')): cyl(pt(c, s, x, y, 0), .012 * s, .42 * s, WD, 12, .001); lathe([(.001, .52), (.30, .40), (.30, .385), (.001, .50)], (0, 0, 0), plaster(cl), 10, .3).matrix_world = Matrix.Translation(pt(c, s, x, y, 0)) @ Matrix.Diagonal((s, s, s, 1))
for i in range(N): anchor(f'n{i}', (ce[i][0], ce[i][1], 0), r=round(R.f * sz[i] / DIST, 1))
# ---------- буквы-острова, свет ----------
if V == 'main':
    def ground(X, Y):                         # точка экрана -> вода
        d = R.rot @ Vector(((X - vp[0]) / R.f, -(Y - vp[1]) / R.f, -1)); t = -R.eye.z / d.z; return R.eye + d * t
    p0, p1 = ground(92, 196), ground(640, 196); o = text('ПОЛДЕНЬ', 1, (0, 0, -.45), 1.5, WH, lying=True, bevel=.03); bb = [Vector(q) for q in o.bound_box]; w = max(q.x for q in bb) - min(q.x for q in bb); k = (p1.x - p0.x) / w; x0 = min(q.x for q in bb); o.matrix_world = Matrix.Translation((p0.x - x0 * k, p0.y, -.45)) @ Matrix.Diagonal((k, k * 1.15, 1, 1)) @ Matrix.Translation((0, 0, .75))
sun((.70, .42, -1.0), 6.2, '#FFF0D2', .5, 'sun'); sky([(0, '#DDEFF8'), (.3, '#8EC4EC'), (1, '#3F8FD8')], .85, 'amb')
R.meta['text'] = [[92, 250, 600, 800]]; R.meta['center'] = [round(v, 2) for v in raw((0, 0, 0))]; R.meta['rot'] = 1; R.meta['zoom'] = K
for o in R.sc.objects:                        # свечи, искра, окна и солнечный диск тоже должны попасть в группу света
    if o.type == 'MESH' and not o.lightgroup and any(m and m.use_nodes and any(n.type == 'EMISSION' for n in m.node_tree.nodes) for m in o.data.materials): o.lightgroup = 'sun'
if os.environ.get('EMIT'):                    # быстрый проход: только собственное свечение, без ламп, неба и отскоков
    for o in R.sc.objects:
        if o.type == 'LIGHT': o.data.energy = 0
    R.world.node_tree.nodes['Background'].inputs[1].default_value = 0; R.bounces = 0; V += '_em'
render(V, grade=dict(auto=.30, expo=1.02, contrast=1.25, bloom=.05, sat=1.2))
