import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _mat, _n
# Зал 6. EV 0. «Перелом»: лестница, которая с октября 2025 года становится вдвое круче. Перила — сама линия тренда.
F = 1300; D0 = 13; start('h06', f=F, eye=(0, -D0, 1.7), vp=(800, 600), groups=('amb', 'key', 'step', 'door'), clamp=4)
T0, TK, T1 = 2024.16, 2025.755, 2026.86; PTS = [(2024.16, 124), (2024.46, 130), (2024.78, 133), (2025.14, 140.5), (2025.38, 143.5), (2025.73, 148), (2025.88, 152), (2026.06, 158), (2026.15, 164),
       (2026.25, 168), (2026.41, 170), (2026.52, 172), (2026.60, 175.5), (2026.69, 177.5), (2026.73, 179.5), (2026.74, 182), (2026.85, 183.5), (2026.86, 186)]
SX = lambda t: 150 + (t - T0) * 407
SY = lambda v: 738 - (v - 124) * 7.9
trend = lambda t: 124 + 15.3 * (min(t, TK) - T0) + 32.3 * max(0, t - TK)
FL = -.45; YW = 2.9; YT = .9                      # пол (ниже нуля, чтобы бок лестницы был выше), стена, передняя грань башни с дверью
RED = plaster('#7C1A1A', .9, .08, 1.3); STAIR = plaster('#6C1517', .88, .07, 1.1); BRASS = metal('#E0A545', .2)
X3 = lambda X, y=0: at_px(X, 0, y)[0]
Z3 = lambda Y, y=0: at_px(0, Y, y)[2]
tread = lambda t: Z3(SY(trend(t)) + 42)           # высота ступени под точкой тренда

# ---------- зал ----------
box(-15, 15, -16, 8, FL - .3, FL, polished('#2A0706', .13, wave=.0003, spec=.6), 0); wall(-15, 15, FL, 12, YW, .5, (), RED, .02)
box(-15.4, -12.5, -16, 6, FL, 12, RED, 0); box(12.5, 15.4, -16, 6, FL, 12, RED, 0); box(-15, 15, -16, 6, 12, 12.3, RED, 0); box(-15, 15, -16.4, -16, FL, 12, RED, 0)
# лестница одним объёмом: ступень каждые 0,1 года, затем площадка до правого края
prof = [(X3(SX(T0 - .4)), FL - .02)]; n0, n1 = -4, 27
for i in range(n0, n1): z = tread(T0 + .1 * i + .05); prof += [(X3(SX(T0 + .1 * i)), z), (X3(SX(T0 + .1 * (i + 1))), z)]
LZ = tread(T1 + .05); prof += [(X3(SX(T1)), LZ), (12.6, LZ), (12.6, FL - .02)]
prism(prof, (), YW, 'y', (0, YW / 2, 0), .014, STAIR)
# башня с дверью на площадке
kt = (YT + D0) / F; dx = (1440 - 800) * kt; dw = 92 * kt; dh = Z3(118, YT) - LZ; tx = (1322 - 800) * kt
prism(rectp(tx, LZ - .01, 12.6, 12), [[(a, max(b, LZ - .0095)) for a, b in archp(dx, dw, dh, LZ)]], YW - YT, 'y', (0, (YW + YT) / 2, 0), .02, RED)
portal(dx, YT + .45, dw, dh, LZ, '#FFB868', .55, 20)

# ---------- перила: латунная труба ровно по тренду ----------
YR = .42; rp = lambda t: at_px(SX(t), SY(trend(t)), YR); zs = lambda X: tread(T0 + .1 * math.floor((X - 150) / 40.7) + .05)
a, k, b = Vector(rp(T0)), Vector(rp(TK)), Vector(rp(T1)); zt = lambda p: zs(px(p[0], 0, 0)[0])
tube([(a.x, YR, zt(a)), a, k, b, (b.x, YR, LZ - .3)], .036, BRASS); [sphere(p, .038, BRASS, 48) for p in (a, k, b)]
for i in range(1, 27):
    p = rp(T0 + .1 * i + .05); x = p[0]; tube([(x, YR, tread(T0 + .1 * i + .05) - .01), (x, YR, p[2])], .0085, BRASS)
glowline = emit('#FFA24A', 1.1); off = Vector((0, 0, -.045)); tube([a + off, k + off, b + off], .009, glowline, group='step')

# ---------- 18 моделей: светящиеся шары на булавках ----------
def opal():
    """Опаловое стекло с огнём внутри: ядро светлее, край янтарный."""
    m, nt, b = _mat('opal'); nt.nodes.remove(b); lw = _n(nt, 'LayerWeight'); lw.inputs[0].default_value = .45; r = _n(nt, 'ValToRGB'); nt.links.new(lw.outputs['Facing'], r.inputs[0]); e = r.color_ramp.elements; e[0].color = (*hexc('#FFE9BE'), 1); e[0].position = .1; e[1].color = (*hexc('#F08A2C'), 1); e[1].position = .95
    em = _n(nt, 'Emission'); nt.links.new(r.outputs[0], em.inputs[0]); em.inputs[1].default_value = .62; gl = _n(nt, 'BsdfGlossy'); gl.inputs['Roughness'].default_value = .08; ad = _n(nt, 'MixShader'); ad.inputs[0].default_value = .06; nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(gl.outputs[0], ad.inputs[2]); nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs[0]); return m
OPAL = opal()
for i, (t, v) in enumerate(PTS):
    y = [.10, .24][i % 2]; p = at_px(SX(t), SY(v), y); r = 11.5 * (y + D0) / F; sphere(p, r, OPAL, 64, mask='exhibit', group='step')
    zb = zs(SX(t)) if t < T1 else LZ; tube([(p[0], y, zb - .01), (p[0], y, p[2] - r * .9)], .0075, BRASS); lathe([(1e-4, 0), (.045, 0), (.045, .012), (.012, .02), (1e-4, .02)], (p[0], y, zb), BRASS, 32); lathe([(1e-4, 0), (.012, 0), (.045, .03), (.040, .034), (1e-4, .034)], (p[0], y, p[2] - r - .008), BRASS, 32)
    anchor(f's{i}', p)

# ---------- название ----------
def title(s, X0, Y0, X1, Y1, y, depth, mat, **kw):
    k = (y + D0) / F; o = text(s, (Y1 - Y0) * k, (0, y, 0), depth, mat, **kw); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; a, b = min(v.x for v in bb), max(v.x for v in bb)
    o.matrix_world = Matrix.Translation(((X0 - 800) * k, 0, 1.7 + (600 - Y1) * k)) @ Matrix.Diagonal(((X1 - X0) * k / (b - a), 1, 1, 1)) @ Matrix.Translation((-a, 0, 0)) @ o.matrix_world; return o
title('ПЕРЕЛОМ', 92, 106, 758, 229, YW - .42, .42, plaster('#E4694F', .85), bevel=.03)

# ---------- свет ----------
ambient('#6A3550', .22, 'amb'); area((3, -12, 7), (2, 0, 0), 9, 640, '#9A6A86', 'amb')
area((-9.8, -4.4, 9.6), (-3.2, YW, 6.0), 1.2, 125, '#FFE6C6', 'key', spread=88)
area((8.6, -4.5, 8.2), (4.6, 0, 2.2), 1.6, 34, '#FFB078', 'door', spread=120)      # отсвет двери сползает по боку лестницы
for i in range(-3, 27):                            # скрытый свет за ступенями моет стену вдоль линии
    t = T0 + .1 * i + .05; k2 = 2.1 if t > TK else .85; x = X3(SX(t)); z = tread(t) + .06; area((x, YW - .45, z), (x, YW, z + .55), .34, 7 * k2, '#FFAC5C', 'step', .12)
xc = X3(716); was = set(R.sc.collection.objects); c = cat('walk', (0, 0, 0), 90, .46); up = Matrix.Translation((xc, .17, tread(2025.55) + .035)) @ Matrix.Rotation(math.radians(-15), 4, 'Y')
for o in set(R.sc.collection.objects) - was: o.matrix_world = up @ o.matrix_world
q = c.matrix_world @ (sum((Vector(v) for v in c.bound_box), Vector()) / 8); anchor('cat', q, r=26)
# латунные гвоздики на боку: куда пришла бы лестница при прежнем наклоне
for i in range(40, 55): t = T0 + i * .05; p = at_px(SX(t), SY(124 + 15.3 * (t - T0)), 0); sphere(p, .022, emit('#E8A24C', .16), 32, group='step')
anchor('ghost', p); anchor('slope1', at_px(480, 738, 0)); anchor('slope2', at_px(1010, 640, 0)); anchor('kink', k)
R.meta['floor'] = LZ; R.meta['text'] = [[90, 262, 690, 470], [330, 738, 760, 808], [860, 560, 1180, 740]]
render(grade=dict(auto=.10, expo=-.85, bloom=.08, bloom_r=1.2, contrast=1.06))
