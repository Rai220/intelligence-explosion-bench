import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
import kit
# Зал 7. EV 1. «58 из 64»: ультрамариновый фасад над каналом, 58 окон горят, в шести тёмных работают люди.
start('h07', f=1400, eye=(0, -30, 1.7), vp=(800, 684), groups=('amb', 'win', 'door'), clamp=4)
rng = np.random.default_rng(58); K = 1400 / 30                                  # пикселей в метре на плоскости фасада
X0, Y0, DX, DY, OW, OH = 706, 62, 98, 70, 54, 52
DARK = [[1, 2], [2, 6], [4, 1], [4, 4], [5, 6], [7, 3]]; CAT = (5, 1); T = .62    # T — толщина стены (глубина откосов)
w, h = OW / K, OH / K; wx = lambda c: at_px(X0 + DX * c + OW / 2, 0, 0)[0]; wz = lambda r: at_px(0, Y0 + DY * r + OH, 0)[2]
FX0, FX1 = at_px(660, 0, 0)[0], at_px(1492, 0, 0)[0]; TOP = at_px(0, 16, 0)[2]; gx = at_px(1240, 0, 0)[0]; gw, gh = 74 / K, 142 / K
ULTRA = plaster('#384DAC', vary=.13, bump=1.8); TRIM = plaster('#5668C2', bump=.8); GATE = stone('#A9A6C4', .5); LINER = plaster('#EAD9B4', bump=.5); QUAY = stone('#6A7196', .5); WATER = water('#030818', 1.5, .8)

# ---------- небо: градиент по высоте, закатное зарево слева у горизонта, редкие звёзды
def dusk(stops, glow, gdir, strength, stars):
    sky(stops, strength, 'amb', stars=stars); nt = R.world.node_tree; bg = nt.nodes['Background']; src = bg.inputs[0].links[0].from_socket
    tc = kit._n(nt, 'TexCoord'); sp = kit._n(nt, 'SeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0])
    dt = kit._n(nt, 'VectorMath', operation='DOT_PRODUCT'); nt.links.new(tc.outputs['Generated'], dt.inputs[0]); dt.inputs[1].default_value = Vector(gdir).normalized()
    a = kit._n(nt, 'MapRange', interpolation_type='SMOOTHERSTEP'); nt.links.new(dt.outputs['Value'], a.inputs[0]); a.inputs[1].default_value = .72; a.inputs[2].default_value = 1
    e = kit._n(nt, 'MapRange', interpolation_type='SMOOTHERSTEP'); nt.links.new(sp.outputs[2], e.inputs[0]); e.inputs[1].default_value = .115; e.inputs[2].default_value = -.03
    m = kit._n(nt, 'Math', operation='MULTIPLY'); nt.links.new(a.outputs[0], m.inputs[0]); nt.links.new(e.outputs[0], m.inputs[1])
    mx = kit._n(nt, 'Mix', data_type='RGBA'); nt.links.new(m.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*hexc(glow), 1); nt.links.new(mx.outputs[2], bg.inputs[0])
dusk([(0, '#8C6FA8'), (.035, '#6A62B0'), (.10, '#3A4BA6'), (.2, '#22358C'), (.34, '#15246B'), (1, '#0B143F')], '#F08E68', (-.42, 1, 0), .42, .5)
v = next(n for n in R.world.node_tree.nodes if n.type == 'TEX_VORONOI'); v.inputs['Scale'].default_value = 120; m = v.outputs['Distance'].links[0].to_node; m.inputs[2].default_value = .026   # звёзды мельче и реже
pw = next(n for n in R.world.node_tree.nodes if n.type == 'MATH' and n.operation == 'POWER'); pw.inputs[1].default_value = 22

# ---------- фасад
ops = [archp(wx(c), w, h, wz(r), 32) for r in range(8) for c in range(8)] + [archp(gx, gw, gh, 0)]
wall(FX0, FX1, 0, TOP, 0, T, ops, ULTRA, .018); box(FX0, FX1, T + 1.5, 9, 0, TOP, ULTRA, .02)
box(FX0 - .16, FX1 + .16, -.16, T + 1.6, TOP, TOP + .22, TRIM, .03); box(FX0 - .28, FX1 + .28, -.28, T + 1.7, TOP + .22, TOP + .36, TRIM, .03)
box(FX0, FX0 + .2, T, T + 1.6, 0, TOP, ULTRA, 0); box(FX1 - .2, FX1, T, T + 1.6, 0, TOP, ULTRA, 0)
for r in range(8):
    for c in range(8):
        P = archp(wx(c), w + .15, h + .075, wz(r), 32); prism(P, [[(a, b if b > wz(r) + 1e-4 else wz(r) + .0005) for a, b in archp(wx(c), w + .01, h + .005, wz(r), 32)]], .09, 'y', (0, -.025, 0), .012, TRIM)
        prism(archp(wx(c), w + .02, h + .01, wz(r) - .004, 32), [archp(wx(c), w - .03, h - .02, wz(r) + .005, 32)], T - .05, 'y', (0, T / 2 + .02, 0), .003, LINER)
        box(wx(c) - w / 2 - .09, wx(c) + w / 2 + .09, -.12, .1, wz(r) - .085, wz(r) - .001, TRIM, .015)

# ---------- комнаты: свет считается от точки лампы, предметы стоят тёмными силуэтами
def room_mat(lamp, near, far, a, b, rad):
    m, nt, bs = kit._mat('room'); nt.nodes.remove(bs); g = kit._n(nt, 'NewGeometry'); d = kit._n(nt, 'VectorMath', operation='DISTANCE'); nt.links.new(g.outputs['Position'], d.inputs[0]); d.inputs[1].default_value = lamp
    s = kit._n(nt, 'MapRange', interpolation_type='SMOOTHERSTEP'); nt.links.new(d.outputs['Value'], s.inputs[0]); s.inputs[1].default_value = 0; s.inputs[2].default_value = rad; s.inputs[3].default_value = 1; s.inputs[4].default_value = 0
    mx = kit._n(nt, 'Mix', data_type='RGBA'); nt.links.new(s.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (*hexc(far), 1); mx.inputs[7].default_value = (*hexc(near), 1)
    st = kit._n(nt, 'MapRange'); nt.links.new(s.outputs[0], st.inputs[0]); st.inputs[3].default_value = b; st.inputs[4].default_value = a
    e = kit._n(nt, 'Emission'); nt.links.new(mx.outputs[2], e.inputs[0]); nt.links.new(st.outputs[0], e.inputs[1]); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0]); return m
SIL = flat('#2A1610', .8); BLUE = flat('#0A1130', .8); FRAME = flat('#1B1E3C', .5); RD = .95
def pot(x, y, z, s, kind):
    lathe([(.001, 0), (.07 * s, 0), (.10 * s, .16 * s), (.085 * s, .16 * s), (.001, .15 * s)], (x, y, z), SIL, 24)
    n = 9 if kind else 15
    for i in range(n):                                                     # листья: дуги из корня
        a = rng.uniform(-1, 1) * (1.15 if kind else .8); L = s * rng.uniform(.3, .5); b = rng.uniform(-.5, .5)
        p = [(x + math.sin(a * t) * L * t, y + b * .2 * t, z + .15 * s + math.cos(a * t) * L * t) for t in np.linspace(0, 1, 9)]
        tube(p, .034 * s if kind else .016 * s, SIL, res=2, radii=[.25 + 1.0 * math.sin(math.pi * min(1, t * .92 + .08)) for t in np.linspace(0, 1, 9)])
def life(r, c, x, z, kind, lamp):
    y = T + .5
    if kind in ('shelf', 'shelf2'):
        for zz in ((z + .30, z + .66) if kind == 'shelf' else (z + .45,)):
            box(x - .75, x + .75, y, y + .2, zz - .03, zz, SIL, 0); q = x - .55
            while q < x + .5:
                bw = rng.uniform(.03, .075); bh = rng.uniform(.13, .25)
                if rng.random() < .8: box(q, q + bw * .86, y + .02, y + .17, zz, zz + bh, SIL, 0)
                q += bw
    if kind == 'lamp': tube([(lamp[0], y, z + 1.5), (lamp[0], y, z + .82)], .009, SIL, res=2); lathe([(.19, 0), (.17, .05), (.09, .14), (.03, .17), (.001, .17)], (lamp[0], y, z + .68), SIL, 32); sphere((lamp[0], y, z + .67), .065, emit('#FFE9C0', 6), 24, group='win')
    if kind == 'globe': tube([(lamp[0], y, z + 1.5), (lamp[0], y, z + .75)], .008, SIL, res=2); sphere((lamp[0], y, z + .66), .13, emit('#FFE6B8', 4), 32, group='win')
    if kind == 'plant': pot(x + rng.choice([-1, 1]) * .24, T * .72, z, 1.25, 1)
    if kind == 'grass': pot(x + rng.choice([-1, 1]) * .27, T * .72, z, 1.35, 0)
    if kind == 'desk':                                                     # стол, настольная лампа, стопка книг
        box(x - .8, x + .8, y - .1, y + .3, z + .1, z + .14, SIL, 0); tube([(x + .25, y, z + .14), (x + .33, y, z + .40), (x + .12, y, z + .58)], .012, SIL, res=2); lathe([(.10, 0), (.03, .10), (.001, .10)], (x + .09, y, z + .5), SIL, 24)
        for i in range(4): box(x - .42 + rng.uniform(-.02, .02), x - .16, y, y + .2, z + .14 + i * .045, z + .18 + i * .045, SIL, 0)
    if kind == 'frame': box(x - .30, x + .02, y + .38, y + .4, z + .38, z + .78, SIL, 0); box(x - .26, x - .02, y + .37, y + .39, z + .42, z + .74, flat('#C97A3A'), 0)
    if kind == 'vase': lathe([(.001, 0), (.05, 0), (.11, .12), (.10, .22), (.035, .32), (.035, .38), (.05, .41), (.001, .4)], (x + .2, T * .7, z), SIL, 40); lathe([(.001, 0), (.09, 0), (.13, .09), (.13, .11), (.001, .1)], (x - .15, T * .7, z), SIL, 40)
def curtain(x, z, side, col, part):
    n = 60; W = w * part; s = np.linspace(0, 1, n); xs = x + side * (w / 2 + .12 - s * (W + .12)); V = []
    for zz, k in ((z - .02, .86), (z + .45, .80), (z + 1.3, 1.0)): V += [(x + side * (w / 2 + .12) + (q - (x + side * (w / 2 + .12))) * k, T + .1 + .035 * math.sin(i * 1.05), zz) for i, q in enumerate(xs)]
    V = np.array(V); F = np.array([(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(2) for i in range(n - 1)]); mesh_np(V, F, paper(col, .72))
def mullion(x, z, kind):
    y = T - .05; b = .016
    box(x - b, x + b, y, y + .04, z, z + h, FRAME, 0)
    if kind > 1: box(x - w / 2, x + w / 2, y, y + .04, z + h - w / 2 - b, z + h - w / 2 + b, FRAME, 0)
def human(x, z, s):                                                        # человек за столом: голова, плечи, экран
    y = T + .42; lathe([(.001, 0), (.24, 0), (.25, .16), (.21, .27), (.08, .34), (.055, .37), (.055, .42), (.001, .42)], (x, y, z + .02), BLUE, 40); sphere((x + s * .02, y - .02, z + .50), .105, BLUE, 40, 1.2)
    box(x + s * .26, x + s * .52, y - .02, y, z + .16, z + .38, emit('#86A8FF', .4), 0, group='amb'); box(x - .8, x + .8, y - .25, y - .05, z - .02, z + .08, BLUE, 0)
KINDS = ['shelf', 'lamp', 'plant', 'none', 'globe', 'desk', 'curt', 'grass', 'shelf2', 'curt2', 'frame', 'vase', 'lamp', 'none', 'curt', 'shelf']
TONE = [('#FFB414', '#F08000'), ('#FFC838', '#F49400'), ('#FFA60C', '#E66A00'), ('#FFD25C', '#F6A41C'), ('#FFAE20', '#EC7600')]
bag = []; last = None
for r in range(8):
    for c in range(8):
        x, z = wx(c), wz(r); rx0, rx1, rz0, rz1 = x - 1.04, x + 1.04, z - .06, z + 1.40; y0, y1 = T + .001, T + RD + .4
        V = [(rx0, y0, rz0), (rx1, y0, rz0), (rx1, y1, rz0), (rx0, y1, rz0), (rx0, y0, rz1), (rx1, y0, rz1), (rx1, y1, rz1), (rx0, y1, rz1)]; F = [(0, 1, 2, 3), (4, 5, 6, 7), (3, 2, 6, 7), (0, 3, 7, 4), (1, 2, 6, 5)]
        if [r, c] in DARK:
            mesh(V, F, room_mat((x + .3, y1, z + .5), '#4A66C8', '#141F58', .12, .03, 1.1), group='amb'); human(x - .08, z, 1 if (r + c) % 2 else -1); mullion(x, z, 1 if r % 2 else 2) if r != 4 else None; continue
        if not bag: bag = list(rng.permutation(KINDS))
        k = bag.pop(); k = 'none' if (r, c) == CAT else k
        t = TONE[rng.integers(len(TONE))]; g = float(np.clip(rng.lognormal(0, .30), .55, 1.7)); g = 1.25 if (r, c) == CAT else g
        lamp = (x + rng.uniform(-.28, .28), y1 - .25, z + rng.uniform(.55, .85))
        mesh(V, F, room_mat(lamp, t[0], t[1], 1.4 * g, .27 * g, 1.2), group='win'); life(r, c, x, z, k, lamp)
        if k == 'curt': cc = rng.choice(['#F0C890', '#E8A070', '#F2DDB8']); curtain(x, z, -1, cc, .30); curtain(x, z, 1, cc, .30)
        if k == 'curt2': curtain(x, z, rng.choice([-1, 1]), '#E89A60', .52)
        if rng.random() < .42 and (r, c) != CAT: mullion(x, z, rng.integers(1, 3))
cat('sit_hang', (wx(CAT[1]) + .04, .20, wz(CAT[0])), 158, .86, eyes='#E9FFB0', group='win')

# ---------- набережная, вода, ворота
nt = WATER.node_tree; g = kit._n(nt, 'NewGeometry'); sp = kit._n(nt, 'SeparateXYZ'); nt.links.new(g.outputs['Position'], sp.inputs[0]); mr = kit._n(nt, 'MapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(sp.outputs[1], mr.inputs[0])
for i, v in enumerate((-7, -14, 0, .45)): mr.inputs[i + 1].default_value = v                       # к зрителю вода темнеет: там строка источника
o = nt.nodes['Material Output']; src = o.inputs[0].links[0].from_socket; d = kit._n(nt, 'BsdfDiffuse'); d.inputs[0].default_value = (*hexc('#0A1236'), 1); mx = kit._n(nt, 'MixShader'); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(src, mx.inputs[1]); nt.links.new(d.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
box(-120, 120, -1.0, 70, -1.2, 0, QUAY, .035); box(-300, 300, -60, -1.0, -.9, -.27, WATER, 0, mask='water'); box(-4000, 4000, 70, 6000, -.9, -.27, water('#050B22', .12, .8, .16), 0, mask='water')
box(gx - gw / 2 - .20, gx - gw / 2, -.10, .05, 0, gh - gw / 2, GATE, .02); box(gx + gw / 2, gx + gw / 2 + .20, -.10, .05, 0, gh - gw / 2, GATE, .02)
portal(gx, T - .05, gw, gh, 0, '#FFB868', 1.5, 90)

# ---------- заглавие на набережной
L = plaster('#E6DDD0', bump=1.1)
def block(s, H, z, width, d):
    o = text(s, H, (0, -.55, z), d, L, bevel=.03); bb = [o.matrix_world @ Vector(q) for q in o.bound_box]; a, b = min(q.x for q in bb), max(q.x for q in bb); print('TXT', s, 'ширина px', (b - a) * K * 30 / 29.45)
    if width: o.matrix_world = Matrix.Translation((TX, 0, 0)) @ Matrix.Diagonal((width / (b - a), 1, 1, 1)) @ Matrix.Translation((-a, 0, 0)) @ o.matrix_world
    return o
k1 = 29.45 / 1400; TX = (100 - 800) * k1; block('ИЗ 64', 96 * k1, 0, 440 * k1, 1.5); box(TX - .12, TX + 440 * k1 + .12, -.67, 1.1, 96 * k1, 108 * k1, L, .03); block('58', 215 * k1, 108 * k1, 440 * k1, 1.5)

# ---------- дальний город за лагуной: корпуса, купола, колокольни, редкие огни
CITY = [emit('#27296B', .20), emit('#1D2160', .17), emit('#33327A', .22)]; LAMP = emit('#FFB058', 1.6); far = lambda X, Y, y: at_px(X, Y, y)
def house(X, Y, half, y, m):
    q = far(X, Y, y); k = (y + 30) / 1400; box(q[0] - half * k, q[0] + half * k, y, y + 4, -2, q[2], m, 0, group='amb'); return q, k
X = -70
while X < 1700:
    hw = rng.uniform(9, 26); y = rng.uniform(520, 800); m = CITY[rng.integers(3)]; Yt = 684 - rng.uniform(9, 27) * (1.0 if X < 640 else .75); (q, k) = house(X, Yt, hw, y, m); u = rng.random()
    if u < .13: lathe([(hw * .62 * k * math.cos(a), hw * .72 * k * math.sin(a)) for a in np.linspace(0, 1.55, 14)], (q[0], y + 1, q[2] - .2), m, 40, group='amb')
    elif u < .24: tw = house(X + 4, max(642, Yt - 16), 3.2, y + 1, m)[0]; lathe([(3.6 * k, 0), (.01, 8 * k)], (tw[0], y + 1, tw[2]), m, 4, group='amb')
    for _ in range(rng.integers(0, 4)): a = far(X + rng.uniform(-hw, hw) * .8, rng.uniform(Yt + 4, 684), y - 1); box(a[0] - .5 * k, a[0] + .5 * k, y - 1, y - .9, a[2] - .6 * k, a[2] + .6 * k, LAMP, 0, group='win')
    X += hw * rng.uniform(1.2, 1.9)

# ---------- фонари у ворот и лодка у причала
for X in (1168, 1312):
    q = at_px(X, 672, 0); tube([(q[0], .02, q[2] + .28), (q[0], -.30, q[2] + .30), (q[0], -.34, q[2] + .16)], .018, FRAME, res=4); sphere((q[0], -.34, q[2]), .135, emit('#FFC06A', 1.6), 40, group='win', hide_shadow=True); point((q[0], -.34, q[2]), 26, '#FF9C44', .13, 'win')
def boat(cx, cy, L, W, H, z):
    n, m = 40, 14; t = np.linspace(-1, 1, n); V = []
    for a in t:
        b = W / 2 * (1 - abs(a) ** 2.6) + .02; sh = H + .30 * a * a * H * 1.6
        V += [(cx + a * L / 2, cy + b * math.sin(f), z + sh - (H + .1) * math.cos(f) ** .8 * (1 - .35 * abs(a) ** 3)) for f in np.linspace(-math.pi / 2, math.pi / 2, m)]
    F = np.array([(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]); o = mesh_np(np.array(V), F, wood('#A8543C', .5)); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .05
    for a in (-.45, .05, .5): box(cx + a * L / 2 - .1, cx + a * L / 2 + .1, cy - W * .44, cy + W * .44, z + H * .82, z + H * .9, wood('#7A5648', .5), .01)
boat(at_px(735, 0, -2)[0], -1.95, 2.7, .92, .30, -.30)

# ---------- свет
sun((1, .42, -.75), .55, '#8FA4FF', 9, 'amb')                 # холодное небо сверху слева
area((-3.4, -3.2, 4.2), (-12, -.2, 3), 2.2, 300, '#FF9420', 'win', 5); area((1, -12, 5), (-10, 0, 3), 4, 78, '#FFB24C', 'win'); area((-24, -7, 7), (4, 0, 7), 6, 1500, '#A078E8', 'amb')              # тёплый отсвет окон на буквах
anchor('window', (wx(3), 0, wz(3) + h / 2)); anchor('cat_window', (wx(CAT[1]), 0, wz(CAT[0]) + h / 2)); anchor('dark', (wx(4), 0, wz(4) + h / 2)); anchor('title', (TX + 220 * k1, -.55, 212 * k1))
R.meta['windows'] = dict(x0=X0, y0=Y0, dx=DX, dy=DY, w=OW, h=OH, cols=8, rows=8, dark=DARK, water=round(px(0, -1.0, -.27)[1], 1)); R.meta['text'] = [[96, 110, 610, 390]]
render(grade=dict(auto=.11, expo=-1.0, bloom=.10, bloom_r=1.2, contrast=1.1))
