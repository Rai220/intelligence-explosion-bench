import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _mat, _n, _coords, _noise
# Зал 20. EV 14. «Развилка»: слева успели проверить — сад с тенью, справа не успели — белый свет, в котором ничего не видно.
F, VX, VY = 1200, 800, 590
start('h20', f=F, eye=(0, -10, 1.65), vp=(VX, VY), groups=('amb', 'sun', 'glare', 'door'), bounces=7, clamp=8)
rng = np.random.default_rng(20)
gx = lambda X, y: (X - VX) * (y + 10) / F                       # экранный X -> мир на глубине y
W0 = plaster('#F3D3BF', vary=.04, bump=.8); W1 = plaster('#EDB9A6', vary=.05); PAV = stone('#E9D8C0', .6, .07, .8, 1)

# ---------- стена с двумя арками ----------
AX_, AW, AH, TH = 500 / 120, 330 / 120, 545 / 120, .95
A1, A2 = archp(-AX_, AW, AH, 0, 96), archp(AX_, AW, AH, 0, 96)
wall(-13, 13, 0, 7.7, 0, TH, [A1, A2], W0, .03)
box(-13, 13, -.10, TH + .1, 7.7, 7.95, W0, .02)
for a, b in ((-13, -AX_ - AW / 2), (-AX_ + AW / 2, AX_ - AW / 2), (AX_ + AW / 2, 13)): box(a, b, -.05, .02, 0, .16, W0, .01)      # тонкий цоколь

# ---------- буквы ----------
h = 74 / 120; o = text('РАЗВИЛКА', h, (0, -.13, 1.65 + (VY - 214) / 120 * .987), .13, plaster('#CE6346', vary=.03, bump=.4), bevel=.008); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; w = max(b.x for b in bb) - min(b.x for b in bb); c0 = (max(b.x for b in bb) + min(b.x for b in bb)) / 2
o.matrix_world = Matrix.Diagonal((min(1.12, 4.85 / w), 1, 1, 1)) @ Matrix.Translation((-c0, 0, 0)) @ o.matrix_world; print('буквы, ширина px', w * 120)

# ---------- двор: плиты и латунная развилка ----------
def slab_floor(x0, x1, y0, y1, sx, sy, m, z=0, gap=.012):
    """Плиты со швом вразбежку, каждая чуть своей высоты."""
    ny = int(round((y1 - y0) / sy))
    B = [[] for _ in m]
    for j in range(ny):
        n = int((x1 - x0) / sx) + 2; off = (j % 2) * sx / 2
        for i in range(n): a = x0 - off + i * sx; B[int(rng.integers(0, len(m)))].append((a + gap / 2, a + sx - gap / 2, y0 + j * sy + gap / 2, y0 + (j + 1) * sy - gap / 2, z + rng.uniform(-.0025, .0025)))
    for q, m_ in zip(B, m):
        Vv, Ff = [], []; b = .006
        for a0, a1, b0, b1, zz in q:
            n = len(Vv); Vv += [(a0, b0, zz - .05), (a1, b0, zz - .05), (a1, b1, zz - .05), (a0, b1, zz - .05), (a0, b0, zz - b), (a1, b0, zz - b), (a1, b1, zz - b), (a0, b1, zz - b), (a0 + b, b0 + b, zz), (a1 - b, b0 + b, zz), (a1 - b, b1 - b, zz), (a0 + b, b1 - b, zz)]
            Ff += [(n + 8, n + 9, n + 10, n + 11)] + [(n + 4 + i, n + 4 + (i + 1) % 4, n + 8 + (i + 1) % 4, n + 8 + i) for i in range(4)] + [(n + i, n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i) for i in range(4)]
        mesh(Vv, Ff, m_, smooth=.3)
P_ = [stone(c, .55, .05, .5, 1) for c in ('#EBDAC3', '#E6D2B8', '#EFE0CC')]
box(-16, 16, -12, .2, -.2, -.02, flat('#A48D74'), 0); slab_floor(-14.4, 14.4, -10.8, 1.2, 1.2, .8, P_)
def strip(P, w, z, m, t=.012):
    """Лента по полу вдоль линии."""
    P = np.array(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], 1); L = P + N * w / 2; Q = P - N * w / 2; prism([tuple(p) for p in L] + [tuple(p) for p in Q[::-1]], (), t, 'z', (0, 0, z), .002, m)
BR = metal('#D9973A', .30); FK = -3.1
GY = 14.0; GX = 340; GXc = gx(GX, GY)                             # дальняя стена и калитка
yy = np.linspace(1.0, GY + .2, 80); xx = gx(np.interp(yy, [1, GY], [303, GX]), yy); sl = (xx[1] - xx[0]) / (yy[1] - yy[0])      # ось садовой дорожки
strip([(0, -9.5), (0, -6), (0, FK)], .085, .004, BR); u = np.linspace(0, 1, 60)[:, None]
fork = (1 - u) ** 3 * np.array([0, FK]) + 3 * u * (1 - u) ** 2 * np.array([-1.15, FK + 1.25]) + 3 * u * u * (1 - u) * np.array([xx[0] - sl * 1.4, -.4]) + u ** 3 * np.array([xx[0], 1.0])
strip(np.r_[fork, np.stack([xx, yy], 1)[1:-1]], .085, .004, BR); strip(fork * [-1, 1], .085, .004, BR)      # латунь ведёт влево до самой калитки
cyl((0, FK, -.004), .17, .022, BR, 96, .003)


# ---------- САД ----------
leaf_m = {}
def leafmat(c1, c2, tr=.42):
    m, nt, b = _mat('leaf'); nt.nodes.remove(b); o = nt.nodes['Material Output']; oi = _n(nt, 'ObjectInfo'); rp = _n(nt, 'ValToRGB'); nt.links.new(oi.outputs['Random'], rp.inputs[0]); e = rp.color_ramp.elements; e[0].color = (*hexc(c1), 1); e[1].color = (*hexc(c2), 1)
    d = _n(nt, 'BsdfDiffuse'); t = _n(nt, 'BsdfTranslucent'); g = _n(nt, 'BsdfGlossy'); g.inputs['Roughness'].default_value = .38; g.inputs['Color'].default_value = (.9, .95, 1, 1); nt.links.new(rp.outputs[0], d.inputs[0]); hs = _n(nt, 'HueSaturation'); hs.inputs['Hue'].default_value = .475; hs.inputs['Saturation'].default_value = 1.15; hs.inputs['Value'].default_value = 1.7; nt.links.new(rp.outputs[0], hs.inputs['Color']); nt.links.new(hs.outputs[0], t.inputs[0])
    a = _n(nt, 'MixShader'); a.inputs[0].default_value = tr; nt.links.new(d.outputs[0], a.inputs[1]); nt.links.new(t.outputs[0], a.inputs[2]); q = _n(nt, 'MixShader'); q.inputs[0].default_value = .07; nt.links.new(a.outputs[0], q.inputs[1]); nt.links.new(g.outputs[0], q.inputs[2]); nt.links.new(q.outputs[0], o.inputs[0]); return m
def twig(n, L, spread, m, seed, wid=.42):
    """Веточка: n сложенных вдоль жилки листьев вокруг точки."""
    r = np.random.default_rng(seed); Vv, Ff = [], []
    for i in range(n):
        q = Matrix.Rotation(r.uniform(0, TAU), 3, 'Z') @ Matrix.Rotation(r.uniform(-1.3, .7), 3, 'Y') @ Matrix.Rotation(r.uniform(-.8, .8), 3, 'X'); c = Vector(r.normal(0, spread, 3).tolist()); l = L * r.uniform(.7, 1.2); w = l * wid; k_ = len(Vv)
        Vv += [c + q @ Vector(p) for p in ((0, 0, 0), (l * .3, w * .42, .10 * l), (l * .65, w * .40, .08 * l), (l, 0, -.10 * l), (l * .65, -w * .40, .08 * l), (l * .3, -w * .42, .10 * l), (l * .5, 0, 0))]; Ff += [(k_, k_ + 6, k_ + 2, k_ + 1), (k_ + 6, k_ + 3, k_ + 2), (k_, k_ + 5, k_ + 4, k_ + 6), (k_ + 6, k_ + 4, k_ + 3)]
    o = mesh(Vv, Ff, m, smooth=.5); return o
def scatter(P, S, twigs):
    """Разложить точки по нескольким видам веточек."""
    k_ = rng.integers(0, len(twigs), len(P))
    for i, t in enumerate(twigs):
        if (k_ == i).any(): instances(P[k_ == i], t, S[k_ == i], rng.uniform(0, TAU, int((k_ == i).sum())))
CIT = [twig(9, .105, .055, leafmat('#2A6E22', '#68A82E'), i) for i in range(6)]; CYP = [twig(12, .075, .045, leafmat('#2F6B3A', '#5E9A50', .3), 20 + i, .24) for i in range(4)]; BOX_ = [twig(12, .042, .030, leafmat('#2C6B22', '#6FA637'), 40 + i, .6) for i in range(4)]
SM = [twig(9, .09, .05, leafmat('#3F7A2A', '#8DBB45', .5), 60 + i, .5) for i in range(4)]
core = flat('#0F2A12', .9, .1); bark = wood('#8A6A4C', .8, .5)
def crown(c, r, n, tw, sq=1.0, lumps=9, sz=1.0, dark=.80):
    """Круглая крона из долек: листья гуще к поверхности."""
    c = np.array(c, float); D = rng.normal(0, 1, (lumps, 3)); D /= np.linalg.norm(D, axis=1)[:, None]; C = [(c + D[i] * r * .34, r * rng.uniform(.66, .78)) for i in range(lumps)]
    P = []
    for q, rr in C: d = rng.normal(0, 1, (n // lumps, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P.append(q + d * rr * rng.uniform(.80, 1.03, (len(d), 1)))
    P = np.concatenate(P); P[:, 2] = c[2] + (P[:, 2] - c[2]) * sq; keep = np.ones(len(P), bool)
    for q, rr in C: e = P - np.array([q[0], q[1], c[2] + (q[2] - c[2]) * sq]); e[:, 2] /= sq; keep &= np.linalg.norm(e, axis=1) > rr * .74
    P = P[keep]; scatter(P, rng.uniform(.75, 1.25, len(P)) * sz, tw)
    if dark: sphere(tuple(c), r * dark * .72, core, 32, sq)
    return P
def tree(x, y, zc, r, n, fruit=True):
    """Апельсиновое дерево: ствол, развилка ветвей, круглая крона, плоды."""
    tube([(x + .05, y, -.05), (x + .02, y, .5), (x - .04, y + .03, 1.1), (x, y, zc - r * .72)], .075, bark, radii=[1.35, 1, .85, .75])
    for a in np.arange(5) * TAU / 5: tube([(x - .01, y, zc - r * .95), (x + .3 * r * math.cos(a), y + .3 * r * math.sin(a), zc - r * .5), (x + .55 * r * math.cos(a), y + .55 * r * math.sin(a), zc - r * .1)], .042, bark, radii=[1, .8, .5])
    P = crown((x, y, zc), r, n, CIT, .94, 11, 1, 0)
    if fruit:
        f = sphere((0, 0, 0), .078, ceramic('#FF8A12', .5, .3), 32); d = np.linalg.norm(P - np.array([x, y, zc]), axis=1); g = P[(d > r * .82)]; g = g[rng.permutation(len(g))[:95]]; g[:, 2] -= .06; instances(g, f, rng.uniform(.8, 1.12, len(g)))
# земля, дорожка, стены сада
box(-26, -1.2, TH, GY, -.2, -.012, plaster('#C9B08A', vary=.12, bump=2), 0)
pw = lambda y: 1.7
for j in range(27):                                                 # плиты дорожки
    a = TH + .15 + j * .485; b = a + .455; xa, xb = np.interp([a, b], yy, xx); q = pw(a) / 2; cut = rng.uniform(-.35, .35)
    for x0, x1 in ((-q, cut - .015), (cut + .015, q)): prism([(xa + x0, a), (xa + x1, a), (xb + x1, b), (xb + x0, b)], (), .05, 'z', (0, 0, -.019 + rng.uniform(-.002, .002)), .008, P_[int(rng.integers(0, 3))])
GW = plaster('#F0A892', vary=.06, bump=1.3); gh, gw = 160 * 24 / 1200, 74 * 24 / 1200
wall(-24, 0, 0, 4.15, GY, .5, [archp(GXc, gw, gh, 0, 64)], GW, .03); box(-24, 0, GY - .1, GY + .6, 4.15, 4.32, plaster('#F6DFCB'), .02)
prism(archp(GXc, gw + .34, gh + .17, 0, 64), [archp(GXc, gw, gh, .0005, 64)], .10, 'y', (0, GY - .03, 0), .015, plaster('#F6DFCB'))
portal(GXc, GY + .42, gw, gh, 0, '#FFC663', 6, 170)
box(-1.35, -1.0, TH, GY, 0, 4.15, GW, .02)
# самшитовые шары и бордюр вдоль дорожки
for y in np.arange(2.6, 13.2, 1.32):
    for s in (-1, 1):
        x = float(np.interp(y, yy, xx)) + s * 1.28; r = .34 + .05 * math.sin(y * 3 + s)
        if s < 0 and 6.2 < y < 8.2: continue
        crown((x, y, r * .85), r, 1300, BOX_, .95, 5, 1.0, 1.02)
# газон почвопокровный
n = 9000; P = np.c_[rng.uniform(-19, -1.5, n), rng.uniform(1.2, GY - .1, n), np.full(n, .015)]; keep = np.abs(P[:, 0] - np.interp(P[:, 1], yy, xx)) > .92; keep &= (P[:, 0] > gx(100, 0) * (P[:, 1] + 10) / 10 - 1.0) & (P[:, 0] < gx(500, 0) * (P[:, 1] + 10) / 10 + 1.5); P = P[keep]; scatter(P, rng.uniform(.6, 1.3, len(P)), SM)
# апельсин, скамья в его тени, второй апельсин подальше
TX, TY = gx(208, 7.0), 7.0; tree(TX, TY, 3.38, 1.50, 5000)
tree(gx(466, 10.6), 10.6, 3.2, 1.35, 3000)
ST = stone('#F2E6D4', .5, .06); bx = gx(244, 8.6); box(bx - 1.0, bx + .75, 8.35, 8.85, .40, .50, ST, .02)
for q in (-.75, .5): box(bx + q - .12, bx + q + .12, 8.4, 8.8, 0, .40, ST, .015)
# кипарисы за стеной и у стены
def cypress(x, y, h, r, n):
    t = rng.uniform(0, 1, n) ** .8; rr = r * np.sin(np.pi * np.clip(t * .93 + .07, 0, 1) ** .62) ** .8 * (1 - .15 * t); a = rng.uniform(0, TAU, n); q = rng.uniform(.84, 1.05, n) * (1 + .07 * np.sin(5 * a + 9 * t)); P = np.c_[x + rr * q * np.cos(a), y + rr * q * np.sin(a), .12 + t * h]; scatter(P, rng.uniform(.9, 1.6, n), CYP)
    T_ = np.linspace(0, 1, 30); lathe([(max(1e-3, .86 * r * math.sin(math.pi * min(1, t_ * .93 + .07) ** .62) ** .8 * (1 - .15 * t_)), .1 + t_ * h) for t_ in T_], (x, y, 0), core, 24)
for X, y, h_, r in ((158, 17, 9.4, .78), (226, 18.5, 10.6, .85), (288, 17.5, 8.8, .74), (372, 17.4, 9.6, .78), (436, 18.6, 10.8, .86), (500, 17, 9.0, .78), (96, 18, 9, .8)): cypress(gx(X, y), y, h_, r, 3600)
box(-60, -0.5, GY + .6, 60, -.2, 0, plaster('#B9C08A'), 0)
# дальний холм
m = plaster('#8FB08A', vary=.2, bump=6); grid(lambda X, Y: 5.5 * np.exp(-((X + 46) / 26) ** 2 - ((Y - 95) / 24) ** 2) + 4.0 * np.exp(-((X + 20) / 22) ** 2 - ((Y - 120) / 20) ** 2) - .3, -110, 0, 50, 150, 80, 60, m)

# небо за садом: яркий задник, чтобы в арке было настоящее полуденное голубое
m, nt, b = _mat('skycard'); nt.nodes.remove(b); em = _n(nt, 'Emission'); rp = _n(nt, 'ValToRGB'); sp = _n(nt, 'SeparateXYZ'); mr = _n(nt, 'MapRange'); nt.links.new(_coords(nt), sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); mr.inputs[2].default_value = 85; nt.links.new(mr.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 3.2; nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0]); e = rp.color_ramp.elements; e[0].color = (*hexc('#BFE4F5'), 1); e[1].color = (*hexc('#3E9BE6'), 1)
o = mesh([(-160, 170, -5), (-2, 170, -5), (-2, 170, 110), (-160, 170, 110)], [(0, 1, 2, 3)], m, mask='sky', group='amb'); o.visible_shadow = False

# ---------- СИЯНИЕ ----------
def white(e, name='w'):
    m, nt, b = _mat(name); nt.nodes.remove(b); em = _n(nt, 'Emission'); em.inputs[0].default_value = (1.0, .975, .93, 1); em.inputs[1].default_value = e; nt.links.new(em.outputs[0], nt.nodes['Material Output'].inputs[0]); return m
G = 'glare'; R0 = white(9)
box(.9, 24, 13.5, 13.6, -.1, 9, R0, 0, group=G); box(.9, 24, TH + .02, 13.6, -.06, -.012, white(7.5), 0, group=G); box(.9, 24, TH + .02, 13.6, 9, 9.1, R0, 0, group=G); box(1.0, 1.1, TH + .02, 13.6, -.1, 9, R0, 0, group=G); box(24, 24.1, TH + .02, 13.6, -.1, 9, R0, 0, group=G)
# призрак того же сада: те же дерево, скамья, калитка — но выжженные
def Gh(e, soft=True):
    """Призрак: к краям формы растворяется в белом."""
    m = white(e, 'gh'); nt = m.node_tree; em = next(n for n in nt.nodes if n.type == 'EMISSION'); lw = _n(nt, 'LayerWeight'); mr = _n(nt, 'MapRange'); nt.links.new(lw.outputs['Facing'], mr.inputs[0]); mr.inputs[2].default_value = .8; mr.inputs[3].default_value = e; mr.inputs[4].default_value = 9; nt.links.new(mr.outputs[0], em.inputs[1]); return m
mx = lambda X, y: gx(1600 - X, y)
prism(archp(mx(GX, 12.5), gw, gh, 0, 64), (), .05, 'y', (0, 12.6, 0), .01, Gh(4.6), group=G)
sphere((mx(214, 7), 7, 3.35), 1.5, Gh(3.4), 64, .94, group=G); cyl((mx(214, 7), 7, 0), .08, 2.6, Gh(5.6), 24, group=G); box(mx(300, 8.6), mx(190, 8.6), 8.35, 8.85, .4, .5, Gh(4.2), .02, group=G)
for q in (200, 288): box(mx(q, 8.6) - .12, mx(q, 8.6) + .12, 8.4, 8.8, 0, .4, Gh(4.2), .01, group=G)
area((AX_ + .5, 2.2, 2.6), (AX_ - .6, -6, .2), 2.5, 1500, '#FFF3DC', G, 4.2)                        # пересвет льётся наружу
def veil(cx, cy, R_, H_, A, B, y=-9.2):
    """Вуаль засветки: прозрачный лист у самой камеры, сияние спадает от контура арки. Координаты в пикселях экрана."""
    m, nt, b = _mat('veil'); nt.nodes.remove(b); L = nt.links; M = lambda op, a, c=0.: (lambda n: [L.new(v, n.inputs[i]) if not isinstance(v, (int, float)) else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, c))] and n.outputs[0])(_n(nt, 'Math', operation=op))
    sp = _n(nt, 'SeparateXYZ'); L.new(_coords(nt), sp.inputs[0]); X, Y = sp.outputs[0], sp.outputs[1]; dy = M('ADD', M('MAXIMUM', Y, 0.), M('MINIMUM', M('ADD', Y, float(H_)), 0.)); d = M('MAXIMUM', M('SUBTRACT', M('SQRT', M('ADD', M('MULTIPLY', X, X), M('MULTIPLY', dy, dy))), float(R_)), 0.)
    e = M('ADD', M('MULTIPLY', M('EXPONENT', M('DIVIDE', d, -A[1])), A[0]), M('MULTIPLY', M('EXPONENT', M('DIVIDE', d, -B[1])), B[0])); em = _n(nt, 'Emission'); em.inputs[0].default_value = (1, .95, .86, 1); L.new(e, em.inputs[1]); t = _n(nt, 'BsdfTransparent'); ad = _n(nt, 'AddShader'); L.new(em.outputs[0], ad.inputs[0]); L.new(t.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], nt.nodes['Material Output'].inputs[0])
    k_ = (y + 10) / F; c = at_px(cx, cy, y); o = mesh([(-1450, -640, 0), (460, -640, 0), (460, 480, 0), (-1450, 480, 0)], [(0, 1, 2, 3)], m, group=G); o.matrix_world = Matrix.Translation(c) @ AX['y'].to_4x4() @ Matrix.Diagonal((k_, k_, k_, 1))
    for a in ('visible_shadow', 'visible_diffuse', 'visible_glossy', 'visible_transmission'): setattr(o, a, False)
veil(1300, 408, 150, 330, (3.2, 26.), (.75, 105.))


# ---------- свет ----------
sky([(0, '#CFE6F2'), (.10, '#9CCBEA'), (.35, '#4F9BDC'), (1, '#2A6DBB')], 1.4, 'amb')
sun((.42, .45, -.79), 11.5, '#FFE8C6', .55, 'sun')
area((-3, -9, 7), (0, 0, 2), 7, 80, '#FFE3D2', 'amb')
cx = gx(480, -1.72); cat('walk', (cx, -1.72, .003), -128, .45)
# ветка за кадром: её тень лежит на стене над садом
sd = np.array([.42, .45, -.79]); Bp = []
for a, b in (((-9.5, 8.0), (-4.4, 6.6)), ((-9.5, 6.4), (-6.2, 5.6)), ((-7.5, 8.4), (-3.4, 7.6))):
    t = np.linspace(0, 1, 26); L_ = np.stack([a[0] + (b[0] - a[0]) * t, 0 * t, a[1] + (b[1] - a[1]) * t + .25 * np.sin(3 * t)], 1) - sd * 3.6; tube([tuple(q) for q in L_], .022, bark, radii=1.2 - t); Bp.append(np.repeat(L_[4:], 7, 0) + rng.normal(0, .17, (154, 3)))
Bp = np.concatenate(Bp); scatter(Bp, rng.uniform(1.0, 1.7, len(Bp)), CIT)
anchor('garden', (gx(300, 5), 5, 2.3)); anchor('glare', (AX_, 0, 2.3)); anchor('fork', (0, FK, 0))
R.meta['text'] = [[520, 250, 1080, 770]]
render(grade=dict(auto=.30, expo=.95, bloom=.12, contrast=1.2, sat=1.1))
