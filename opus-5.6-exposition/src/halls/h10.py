import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _mat, _n
# Зал 10. EV 4. «Топливо»: пять аптечных шаров. Объёмы в масштабе, латунный шар внутри — прошлый год.
start('h10', f=1350, eye=(0, -12, 1.7), vp=(800, 560), groups=('amb', 'key', 'liq', 'door'), bounces=10, clamp=4)
YW, TOP = 6.0, .45                                    # задняя стена, верх скамьи
YS = -12 + (1.7 - TOP) * 1350 / (742 - 560)           # глубина ряда: шары касаются скамьи на линии экрана 742
U = 57 * (YS + 12) / 1350                             # радиус объёма «1»
WALL = plaster('#742F9C', vary=.04, bump=.7)

# ---- комната
dx = at_px(1500, 0, YW)[0]; dw, dh = 88 * 18 / 1350, 230 * 18 / 1350
FLOOR = box(-15, 15, -14, 7.5, -.3, 0, polished('#2E183C', .2, tile=0), 0)
wall(-15, 15, 0, 11.5, YW, .6, [archp(dx, dw, dh)], WALL, .03)
box(-15.4, -14.6, -14, 7, 0, 11.5, WALL, 0); box(14.6, 15.4, -14, 7, 0, 11.5, WALL, 0); box(-15, 15, -14, 7, 11.4, 11.8, WALL, 0)
# скамья во всю ширину: верх полированный, фасад спокойный
BENCH = box(-15, 15, YS - .57, YS + 1.75, 0, TOP, polished('#4A2C5C', .24, .10), .02)

# ---- материалы шаров
def liquid(color, dens, glow, haze=.7, inner=None):
    """Светящаяся жидкость: поглощение и слабое свечение в толще, без преломления, чтобы не исказить масштаб шара внутри."""
    m, nt, b = _mat('liq'); nt.nodes.remove(b); o = nt.nodes['Material Output']; t = _n(nt, 'BsdfTransparent'); nt.links.new(t.outputs[0], o.inputs['Surface'])
    a = _n(nt, 'VolumeAbsorption'); a.inputs[0].default_value = (*hexc(color), 1); a.inputs[1].default_value = dens
    e = _n(nt, 'Emission'); e.inputs[0].default_value = (*hexc(inner or color), 1); e.inputs[1].default_value = glow
    s = _n(nt, 'AddShader'); nt.links.new(a.outputs[0], s.inputs[0]); nt.links.new(e.outputs[0], s.inputs[1]); v = _n(nt, 'VolumeScatter'); v.inputs[0].default_value = (*hexc(color), 1); v.inputs[1].default_value = haze; s2 = _n(nt, 'AddShader'); nt.links.new(s.outputs[0], s2.inputs[0]); nt.links.new(v.outputs[0], s2.inputs[1])
    nt.links.new(s2.outputs[0], o.inputs['Volume']); return m
GL = glass('#FBF6FF'); BR = metal('#FFC765', .24); BR2 = metal('#D9A04A', .28)
def shell(x, r, t=.007, neck=.34):
    """Стеклянный шар с горлышком, латунным кольцом и пробкой; стоит на кольце."""
    z = TOP + r; a0 = math.asin(neck * .62); n = 120; A = np.linspace(0, math.pi - a0, n)
    out = [(max(1e-5, r * math.sin(a)), -r * math.cos(a)) for a in A]; ri = r - t; inn = [(max(1e-5, ri * math.sin(a)), -ri * math.cos(a)) for a in A]
    lathe(out + inn[::-1], (x, YS, z), GL, 220, smooth=2.5)
    rn = r * math.sin(a0); zn = z + r * math.cos(a0); q = min(1, .4 / r) ** .35; s = rn * q
    lathe([(rn * .98, -.012), (rn * 1.12, 0), (rn * 1.12, .02), (rn * .92, .035), (rn * .80, .06), (rn * .80, .11), (rn * .98, .125), (rn * .98, .15), (rn * .72, .165), (rn * .3, .175), (.001, .177)], (x, YS, zn - .01), BR2, 96)
    m = .016 + .022 * r; R0 = 2 * math.sqrt(r * m); tube([(x + R0 * math.cos(a), YS + R0 * math.sin(a), TOP + m) for a in np.linspace(0, TAU, 96, False)], m, BR2, cyclic=True)      # кольцо-подставка касается и шара, и скамьи
    return z, ri

# ---- пять шаров: рост 1.49, 2.5, 3.5, 5 и цена, упавшая в 50 раз
DATA = [(210, 1.49, '#10E8D0', '#00FFC8', .10), (390, 2.5, '#4BE800', '#30FF00', .035), (590, 3.5, '#DDB200', '#FFBC00', .11), (810, 5, '#FF3A1C', '#FF4A1C', .032)]
for i, (X, v, c, ci, g) in enumerate(DATA):
    x = at_px(X, 742, YS)[0]; r = U * v ** (1 / 3); z, ri = shell(x, r)
    sphere((x, YS, z), ri - .001, liquid(c, 4.2, g, .5, ci), 160, group='liq')
    sphere((x, YS, TOP + .009 + U), U, BR, 160)
    p = point((x, YS - .02, z + r * .86), 2.2 * v ** .5, c, .05, 'liq'); p.visible_glossy = p.visible_transmission = False
    anchor(f'g{i}', (x, YS, z)); anchor(f'l{i}', at_px(X, 790, YS))
x = at_px(1190, 742, YS)[0]; r = U * 50 ** (1 / 3); z, ri = shell(x, r, .010, .22)
hs = np.linspace(.01, 2 * ri, 200000); hc = float(np.interp(.02 * 4 / 3 * math.pi * r ** 3, math.pi * hs ** 2 * (3 * ri - hs) / 3, hs)); print('cap/R', hc / r)
ac = math.acos(1 - hc / ri); rc = ri - .001
lathe([(max(1e-5, rc * math.sin(a)), -rc * math.cos(a)) for a in np.linspace(0, ac, 60)] + [(rc * math.sin(ac) * k, -rc * math.cos(ac) - .006 * (1 - k ** 12)) for k in (.99, .97, .93, .85, .6, .3, .001)], (x, YS, z), liquid('#FF0018', 7, .17), 200, smooth=.9, group='liq')
p = point((x, YS, TOP + hc + .25), 8, '#FF1840', .12, 'liq'); p.visible_glossy = p.visible_transmission = False
anchor('g4', (x, YS, z)); anchor('l4', at_px(1190, 790, YS))

# ---- каустика: цветной узор света на скамье и полу перед каждым шаром (освещает только их)
fl = bpy.data.collections.new('floor'); [fl.objects.link(o) for o in (BENCH, FLOOR)]
def caustic(x, r, c, power):
    o = spot((x + .15, YS + 1.1, TOP + 2.4), (x, YS - r * .75, TOP), power, c, math.degrees(2 * math.atan(r * .95 / 2.9)), 1, .01, 'liq'); d = o.data; d.use_nodes = True; nt = d.node_tree; e = nt.nodes['Emission']
    tc = _n(nt, 'TexCoord'); w = _n(nt, 'TexNoise'); w.inputs['Scale'].default_value = 7 / r; nt.links.new(tc.outputs['Normal'], w.inputs['Vector']); a = _n(nt, 'VectorMath', operation='MULTIPLY_ADD'); nt.links.new(w.outputs['Color'], a.inputs[0]); a.inputs[1].default_value = (.12 * r,) * 3; nt.links.new(tc.outputs['Normal'], a.inputs[2])
    v = _n(nt, 'TexVoronoi', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 11 / r; v.inputs['Smoothness'].default_value = .3; nt.links.new(a.outputs[0], v.inputs['Vector']); p = _n(nt, 'Math', operation='POWER'); nt.links.new(v.outputs['Distance'], p.inputs[0]); p.inputs[1].default_value = 3
    q = _n(nt, 'Math', operation='MULTIPLY_ADD'); nt.links.new(p.outputs[0], q.inputs[0]); q.inputs[1].default_value = 9; q.inputs[2].default_value = .25; nt.links.new(q.outputs[0], e.inputs[1])
    o.light_linking.receiver_collection = fl; o.light_linking.blocker_collection = fl
for (X, v, c, ci, g) in DATA: caustic(at_px(X, 742, YS)[0], U * v ** (1 / 3), ci, 700)
caustic(x, r * .44, '#FF1030', 800)

# ---- буквы на стене
t = text('ТОПЛИВО', 110 * 18 / 1350, (0, YW - .32, 0), .3, metal('#F2B636', .24), track=1.02, bevel=.03)
bb = [t.matrix_world @ Vector(c) for c in t.bound_box]; bx0, bx1 = min(b.x for b in bb), max(b.x for b in bb); xl, _, zl = at_px(90, 215, YW - .3); xr = at_px(770, 215, YW - .3)[0]; k = (xr - xl) / (bx1 - bx0)
t.matrix_world = Matrix.Translation((xl - bx0 * k, 0, zl)) @ Matrix.Diagonal((k, 1, 1, 1)) @ t.matrix_world; print('letter stretch', k)

# ---- свет
ambient('#8A2C90', .10, 'amb')
area((-1.5, YW - .45, .12), (-1.5, YW, 1.6), 22, 150, '#FF3F86', 'amb', size_y=.3)         # розовый рассвет из жёлоба у стены
area((0, 1.5, 11), (0, YW, 7), 20, 85, '#C22BD0', 'amb', size_y=1.5)                      # фиолетовый верх
# буквы — металл: их рисует отражение софтбокса под потолком, стену он не засвечивает
sb = area((-6, -4.9, 11.2), (-6, -4.9, 0), 17, 115, '#FFDA84', 'key', size_y=2.2); sb.visible_diffuse = False
lc = bpy.data.collections.new('letters'); lc.objects.link(t); sb.light_linking.receiver_collection = lc
area((-6.5, -7, 3.6), (0, YS, 1.2), .3, 30, '#FFEBDD', 'key', size_y=5)                    # длинные блики на стекле
area((8.5, -6, 3.6), (2, YS, 1.4), .4, 34, '#FFD9F0', 'key', size_y=5)
portal(dx, YW + .45, dw, dh, 0, '#FFB870', 0.32, 26)
cat('sit_left', (x + 1.22, YS + .55, TOP), 10, .5, eyes='#D9F5A0', group='liq')
R.meta['text'] = [[96, 250, 900, 470], [120, 762, 1300, 822]]
render(grade=dict(auto=.09, bloom=.09, contrast=1.15, expo=-.4))
