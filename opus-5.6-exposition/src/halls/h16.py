import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
import kit as _k
# Зал 16. EV 10. «Страна гениев»: ровно миллион фарфоровых фигурок, одна красная. Ряды расходятся от неё, как семена подсолнуха.
EY, EZ, F = -6., 1.35, 1200
start('h16', f=F, eye=(0, EY, EZ), vp=(800, 430), groups=('amb', 'sun', 'door'), clamp=5)
rng = np.random.default_rng(16); N = 1_000_000
def floor_px(X, Y): d = F * EZ / (Y - 430); return ((X - 800) * d / F, EY + d)     # экран -> точка на полу
sst = lambda a, b, t: (lambda u: u * u * (3 - 2 * u))(np.clip((t - a) / (b - a), 0, 1))

# --- рельеф: у зрителя ровный пол, дальше пологие белые дюны до горизонта
def Zf(x, y):
    d = y - EY; k = sst(15, 34, d); g = np.clip(d, 0, 200) / 100; w = lambda a, b, c: np.sin(x * a + y * b + c + .7 * np.sin(y * .05 + x * .02))
    near = .34 * w(.21, .13, .4) * sst(60, 34, d) + .62 * w(.085, .19, 2.2) * sst(120, 60, d) * sst(20, 50, d)
    return k * (near + (1.5 * w(.055, .021, .6) + 1.2 * w(-.028, .083, 1.1) + .8 * w(.11, .05, 2)) * g * sst(.2, 1.1, g) + 1.1 * g) * sst(215, 170, d)
FL = polished('#F6EEE4', .16, .03, .0003)
grid(Zf, -60, 60, EY - 3, 40, 240, 86, FL); grid(Zf, -230, 230, 40, 260, 460, 220, plaster('#F3E8DC', .85, .03, .3))

# --- сцена: красная фигурка, арка, буквы на ступени
rx, ry = floor_px(1010, 728)
Dp = 11.2; py = EY + Dp; pxx = (1420 - 800) * Dp / F; pw, ph = 100 * Dp / F, 240 * Dp / F
WH = plaster('#F6F1E9', .75, .03, .5); PE = plaster('#E79A74', .85, .05, .7)
prism(archp(pxx, pw + .34, ph + .17)[1:] + [(pxx - pw / 2 - .17, 0)] + archp(pxx, pw, ph)[:1] + archp(pxx, pw, ph)[:1:-1] + archp(pxx, pw, ph)[1:2], (),   .8, 'y', (0, py + .4, 0), .02, WH)
portal(pxx, py + .62, pw, ph, 0, '#FFCB88', 11, 160)
def line(s, X0, X1, y, z, hpx, depth, mat):
    d = y - EY; h = hpx * d / F; o = text(s, h, (0, y, z), depth, mat, track=1.075, bevel=.012); xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]; a, b = min(xs), max(xs)
    x0, x1 = (X0 - 800) * d / F, (X1 - 800) * d / F; k = (x1 - x0) / (b - a); print('LINE', s, 'stretch %.2f' % k); o.matrix_world = Matrix.Translation((x0, 0, 0)) @ Matrix.Diagonal((k, 1, 1, 1)) @ Matrix.Translation((-a, 0, 0)) @ o.matrix_world; return o
y1 = 3.8; zt = 1.02; sx0, sx1 = (72 - 800) * 10.2 / F, (764 - 800) * 10.2 / F
line('ГЕНИЕВ', 98, 738, y1, 0, 118, .34, WH); line('СТРАНА', 98, 738, y1 + .85, zt, 108, .34, WH)
box(sx0, sx1, y1 + .40, y1 + 1.75, -.05, zt, PE, .012)

# --- миллион: спираль Фогеля с центром в красной фигурке, только то, что видит зритель
def crowd():
    n = np.arange(1, 5_600_000, dtype='f8'); r = .155 / math.sqrt(math.pi) * 1.0 * np.sqrt(n) * 1.0; a = n * math.pi * (3 - math.sqrt(5)); x = rx + r * np.cos(a); y = ry + r * np.sin(a)
    x += rng.normal(0, .005, len(x)); y += rng.normal(0, .005, len(y)); d = y - EY
    ok = (np.abs(x) < .705 * d + .9) & (r > .46)
    X = 800 + F * x / np.maximum(d, .1); edge = F * EZ / (832 - 430) + .05 * np.sin(x * 2.3) + .03 * np.sin(x * 5.1 + 1); ok &= d > edge
    hw = 74 + 46 * sst(9, 5, d) + 700 * sst(5.2, 4.0, d) ** 2.2; ok &= ~((np.abs(X - 1420) < hw) & (d < Dp + .7))                              # дорожка к арке
    ok &= ~((x > sx0 - .07) & (x < sx1 + .07) & (y > y1 - .07) & (y < y1 + 1.82)); ok &= ~((np.abs(x - pxx) < pw / 2 + .3) & (np.abs(y - py - .4) < .55))
    i = np.flatnonzero(ok)[:N - 1]; assert len(i) == N - 1; print('FIELD radius %.1f m' % r[i[-1]]); return x[i], y[i]
x, y = crowd(); z = Zf(x, y); dp = y1 + .62 - EY
for i, X in enumerate((116, 214, 322, 330, 452, 556, 566, 700)): x[-1 - i], y[-1 - i], z[-1 - i] = (X - 800) * dp / F, y1 + .62 + .06 * (i % 2), zt     # самые дальние поднялись на ступень
z = z; s = rng.normal(1, .022, len(x))
prof = [(a * 1.17, b * 1.1) for a, b in [(.0004, 0), (.034, 0), (.0372, .0022), (.0380, .0058), (.0362, .0105), (.0318, .021), (.0268, .035), (.0218, .050), (.0176, .064), (.0146, .0745), (.0134, .0795), (.0168, .0815), (.0176, .0836), (.0160, .0856), (.0118, .0872)]]
prof += [(.0235 * math.sin(t), .1150 - .0235 * math.cos(t)) for t in np.linspace(.62, math.pi - .001, 11)]
src = lathe(prof, (0, 0, 0), ceramic('#F5F1EA', .22), 26, 1.0); print('SRC faces', len(src.data.polygons))

# --- кот прошёл сквозь толпу: за ним лежат опрокинутые
cx, cy = floor_px(1140, 634); wx, wy = floor_px(1312, 694); L_ = math.hypot(wx - cx, wy - cy); TURN = math.degrees(math.atan2(cx - wx, wy - cy)); f = np.array([math.sin(math.radians(TURN)), -math.cos(math.radians(TURN))])
rel = np.c_[x - cx, y - cy]; t = rel @ f; q = rel @ np.array([-f[1], f[0]]); body = (np.abs(t) < .30) & (np.abs(q) < .10); wake = (t < -.05) & (t > -L_ - .2) & (np.abs(q - .04 * np.sin(t * 4)) < .22) & ~body
fall = np.flatnonzero(wake | body); keep = np.ones(len(x), bool); keep[fall] = False
instances(np.c_[x, y, z][keep], src, s[keep], rng.uniform(0, TAU, keep.sum())); down = 0
for i in fall:                                   # те, кто оказался под котом, упали позади него: счёт не меняется
    X, Y = x[i], y[i]
    if body[i]: b = rng.uniform(.35, L_); w = rng.uniform(-.17, .17); X, Y = cx - f[0] * b - f[1] * w, cy - f[1] * b + f[0] * w
    o = bpy.data.objects.new('down', src.data); R.sc.collection.objects.link(o); h = rng.uniform(0, TAU); o.matrix_world = Matrix.Translation((X, Y, .021)) @ Matrix.Rotation(h, 4, 'Z') @ Matrix.Rotation(math.radians(97), 4, 'Y') @ Matrix.Rotation(rng.uniform(0, 6), 4, 'Z'); down += 1
cat('walk', (cx, cy, 0), TURN + 22, .44)
RS = 2.05; red = lathe([(a * RS, b * RS) for a, b in prof[:-11]] + [(.0235 * RS * math.sin(t), RS * (.1150 - .0235 * math.cos(t))) for t in np.linspace(.62, math.pi - .001, 40)], (rx, ry, 0), ceramic('#C81A10', .08), 96, 1.0, mask='exhibit')
total = int(keep.sum()) + down + 1; print('COUNT standing', int(keep.sum()), 'fallen', down, 'red 1 TOTAL', total); assert total == N
anchor('red', (rx, ry, .25)); ax, ay = floor_px(560, 700); anchor('crowd', (ax, ay, .12))

# --- свет: низкое солнце слева из-за горизонта, абрикосовый горизонт, голубой зенит
def glow_sky(stops, light, seen, sd):
    """Небо с заревом у солнца; seen — яркость для камеры и отражений, light — для рассеянного света."""
    sky(stops, 1, 'amb'); nt = R.world.node_tree; bg = nt.nodes['Background']; L = nt.links.new; base = bg.inputs[0].links[0].from_socket; co = _k._n(nt, 'TexCoord').outputs['Generated']
    dt = _k._n(nt, 'VectorMath', operation='DOT_PRODUCT'); L(co, dt.inputs[0]); dt.inputs[1].default_value = Vector(sd).normalized(); mr = _k._n(nt, 'MapRange'); mr.interpolation_type = 'SMOOTHERSTEP'; L(dt.outputs['Value'], mr.inputs[0]); mr.inputs[1].default_value = .35; mr.inputs[2].default_value = 1.05
    mx = _k._n(nt, 'Mix', data_type='RGBA', blend_type='ADD'); L(mr.outputs[0], mx.inputs[0]); L(base, mx.inputs[6]); mx.inputs[7].default_value = (*[v * .5 for v in hexc('#FFB36B')], 1); L(mx.outputs[2], bg.inputs[0])
    lp = _k._n(nt, 'LightPath'); m2 = _k._n(nt, 'Mix'); L(lp.outputs['Is Diffuse Ray'], m2.inputs[0]); m2.inputs[2].default_value = seen; m2.inputs[3].default_value = light; L(m2.outputs[0], bg.inputs[1])
SD = (1, -.22, -.33)
glow_sky([(0, '#FFB27C'), (.03, '#FFC79C'), (.08, '#FADBC6'), (.14, '#CFE0F0'), (.25, '#8FC0F0'), (1, '#4A8CDA')], 1.5, 5.2, [-v for v in SD])
sun(SD, 15, '#FFD2A0', .7, 'sun')
spot((-15, -5, 4.2), (-3.4, y1, 1.0), 26000, '#FFDDB4', 24, .5, .25, 'sun')      # отсвет солнца на буквах: иначе их лица в тени
spot((-4, -5.5, 2.6), (rx, ry, .16), 5200, '#FFE6C8', 4.2, .7, .05, 'sun')         # и на красной фигурке
R.meta['text'] = [[96, 90, 1000, 330]]; R.meta['count'] = total
render(grade=dict(auto=.27, expo=.72, contrast=1.2, sat=1.14, gain=(1.02, 1, .985), bloom=.07))
