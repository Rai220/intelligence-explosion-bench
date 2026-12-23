import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _finish, _curve2mesh
from fractions import Fraction
# Зал 11. EV 5. «20 ноября»: дзета-функция на критической прямой, золотая проволока в синем Кляйне.
start('h11', f=1350, eye=(0, -11, 1.65), vp=(800, 560), groups=('amb', 'key', 'pearl', 'door'), bounces=8, clamp=4)

# ---- дзета(1/2 + it) по алгоритму Борвейна, точность двойная
def zeta_half(t, n=110):
    d, a = [], Fraction(0)
    for i in range(n + 1): a += Fraction(math.factorial(n + i - 1) * 4 ** i, math.factorial(n - i) * math.factorial(2 * i)); d.append(n * a)
    c = np.array([float((d[k] - d[n]) / d[n]) for k in range(n)]) * (-1.0) ** np.arange(n)
    s = .5 + 1j * np.asarray(t, float); return -(c * np.exp(-s[:, None] * np.log(np.arange(1, n + 1)))).sum(1) / (1 - 2 ** (1 - s))
ZEROS = [14.1347, 21.0220, 25.0109, 30.4249, 32.9351, 37.5862, 40.9187, 43.3271, 48.0052, 49.7738, 52.9703, 56.4462, 59.3470]
chk = np.abs(zeta_half(ZEROS)); assert chk.max() < 1e-3; print('ZETA max|z| at zeros', chk.max())

# ---- комната: пол, стена и потолок перетекают друг в друга
KB = plaster('#2A16E4', .95, .05, .6); YW, ZC, RC = 3.4, 9.4, .9; X0 = 14
arc = lambda cy, cz, a0, a1, r=RC: [(cy + r * math.cos(a), cz + r * math.sin(a)) for a in np.linspace(a0, a1, 40)]
prof = [(-16, -.5), (YW + .8, -.5), (YW + .8, ZC + .5), (-16, ZC + .5), (-16, ZC)] + arc(YW - RC, ZC - RC, math.pi / 2, 0) + arc(YW - .15, .15, 0, -math.pi / 2, .15) + [(-16, 0)]
room = prism(prof, (), 2 * X0, 'x', (0, 0, 0), .0005, KB, smooth=.3)
dx = at_px(1510, 0, YW)[0]; k = (YW + 11) / 1350; dw, dh = 88 * k, 230 * k
cut = prism(archp(dx, dw, dh, 0, 64), (), 4, 'y', (dx * 0, YW, 0), .0001); bm = room.modifiers.new('b', 'BOOLEAN'); bm.object = cut; bm.operation = 'DIFFERENCE'; bm.solver = 'EXACT'; cut.hide_render = True
bpy.context.view_layer.update(); room = _curve2mesh(room); _finish(room, KB, smooth=.3); room.modifiers.new('wn', 'WEIGHTED_NORMAL').keep_sharp = True      # большие плоскости остаются плоскими
for s in (-1, 1): box(min(s * X0, s * (X0 + .4)), max(s * X0, s * (X0 + .4)), -16, YW, 0, ZC, KB, 0)

# ---- проволока: t вдоль X, Re вверх, Im в глубину; единица = 62 px на экране
u = 62 * 11 / 1350; xa, _, za = at_px(640, 430, 0); xb = at_px(1450, 430, 0)[0]; P = lambda t, z: np.stack([xa + (xb - xa) * np.asarray(t) / 60, z.imag * u, za + z.real * u], 1)
t = np.linspace(0, 60, 3601); C = P(t, zeta_half(t)); GOLD = metal('#FFD04A', .26); rw = 3.4 * 11 / 1350
# хвост: провод спускается, касательно входит в рыхлый клубок и отпускает петлю к коту
bez = lambda a, b, c, d, n: (lambda h: (1 - h) ** 3 * a + 3 * h * (1 - h) ** 2 * b + 3 * h ** 2 * (1 - h) * c + h ** 3 * d)(np.linspace(0, 1, n)[1:, None])
bx, by, br = at_px(1378, 0, -.35)[0], -.35, .20; q = np.linspace(0, 1, 1000); w = q * TAU * 8.3; al, be = q * 2.6, q * 7.4; rr = br * (1 - .12 * np.sin(w * .43) ** 2)
kx, kz = rr * np.cos(w), -rr * np.sin(w); ky = -kz * np.sin(be); kz = kz * np.cos(be); K = np.stack([bx + kx * np.cos(al) - ky * np.sin(al), by + kx * np.sin(al) + ky * np.cos(al), br + rw + kz], 1)
nrm = lambda v: v / np.linalg.norm(v)
T1 = bez(C[-1], C[-1] + nrm(C[-1] - C[-3]) * .35, K[0] + np.array([0, 0, 1.3]), K[0], 160)
end = K[-1]; T2 = bez(end, end + nrm(K[-1] - K[-3]) * .4, np.array([bx + .1, by - .55, rw]), np.array([bx - .42, by - .30, rw]), 90); T2[:, 2] = np.maximum(T2[:, 2], rw)
tube(np.concatenate([C, T1, K[1:], T2]), rw, GOLD, res=6)
tube([(xa - .25, 0, za), (xb + .25, 0, za)], .008, metal('#DDE4F2', .12))
for i, z in enumerate(ZEROS):
    p = P([z], np.zeros(1, complex))[0]; sphere(p, .042, emit('#FFF3DC', 3), 40, group='pearl'); anchor(f'z{i}', p)
anchor('t0', C[0]); anchor('axis_end', (xb + .25, 0, za))
for i in [0, 640, 1075, 1650, 2060, 2735, 3170, 3600]: tube([C[i], (C[i][0], C[i][1], ZC)], .0012, flat('#3040C0'), res=2)

# ---- буквы
W0 = YW - .22; tx = text('20 НОЯБРЯ', 100 * k, (0, W0, 0), .22, metal('#F5BE38', .24), bevel=.02)
bb = [tx.matrix_world @ Vector(c) for c in tx.bound_box]; b0, b1 = min(b.x for b in bb), max(b.x for b in bb); xl, _, zl = at_px(90, 205, W0); xr = at_px(720, 205, W0)[0]; kx = (xr - xl) / (b1 - b0); print('letter stretch', kx)
tx.matrix_world = Matrix.Translation((xl - b0 * kx, 0, zl)) @ Matrix.Diagonal((kx, 1, 1, 1)) @ tx.matrix_world

# ---- свет
ambient('#2A3CFF', .06, 'amb'); area((-4, -8, 9), (0, 2, 2), 8, 90, '#4F62FF', 'amb')
sp = Vector((2.0, 0, za)); L = Vector((.05, 1, -.62)).normalized()
spot(sp - L * 26, sp + L * 2, 19000, '#FFF4E6', 24, 1, .05, 'key'); SP = R.sc.collection.objects[-1]
def card(at, to, size, sy, power, color, objs):
    """Софтбокс, который виден только в отражении выбранных металлических вещей."""
    a = area(at, to, size, power, color, 'key', size_y=sy); c = bpy.data.collections.new('c'); [c.objects.link(o) for o in objs]; a.light_linking.receiver_collection = c; a.visible_diffuse = False
card((-6, -5, 9.3), (-6, -5, 0), 16, 2.4, 140, '#FFDC8A', [tx])
WIRE = [o for o in R.sc.collection.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] == GOLD]
card((2, -6, 7.5), (2, 0, 3), 12, 5, 620, '#FFF0CC', WIRE); card((-6, -3, 3), (1, 0, 3), 5, 5, 340, '#FFE9BC', WIRE); card((9, -3, 4), (3, 0, 3), 5, 5, 300, '#FFE9C8', WIRE)
card((1.5, -9.5, 2.2), (1.5, 0, 3), 15, 7, 420, '#FFE7B8', WIRE)      # общий тёплый фон в отражениях, чтобы золото не чернело
portal(dx, YW + .5, dw, dh, 0, '#FFC890', .55, 26)
cat('sit_up', at_px(1284, 0, -1.0)[:1] + (-1.0, 0), 42, .5, eyes=None)
bc = bpy.data.collections.new('blk'); [bc.objects.link(o) for o in R.sc.collection.objects if o.type == 'MESH' and not (o.data.materials and o.data.materials[0] == KB)]; SP.light_linking.blocker_collection = bc      # прожектор стоит за потолком: комната ему не мешает
R.meta['text'] = [[96, 240, 600, 700]]
render(grade=dict(auto=.046, bloom=.08, contrast=1.12))
