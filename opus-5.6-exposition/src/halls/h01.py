import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _mat, _noise, _n
# Зал 1. EV -5. Фасад музея при полной луне. Буквы и есть здание, вход в последней «А».
start('h01', f=1500, eye=(0, -68, 1.75), vp=(800, 676), groups=('moon', 'glow'), clamp=4)
W1 = plaster('#D6D3CC', bump=1.8); D = 4.2; k = 68 / 1500; base = .32; X0 = 700 * k
box(-700, 700, -90, 2600, -.02, 0, water('#01040A', 1.0, .5), 0, mask='water')
box(-X0 - 1.4, X0 + 1.4, -1.7, 9, .0, base, stone('#B9B6AE'), .04); box(-X0 - 3.2, X0 + 3.2, -3.4, 9, .0, base * .5, stone('#B9B6AE'), .04)
def line(s, h, z, y, width):
    o = text(s, h, (0, y, z), D, W1, track=1.0, bevel=.06); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; w = max(b.x for b in bb) - min(b.x for b in bb); c = (max(b.x for b in bb) + min(b.x for b in bb)) / 2
    o.matrix_world = Matrix.Diagonal((width / w, 1, 1, 1)) @ Matrix.Translation((-c, 0, 0)) @ o.matrix_world; return o, width / w
h1 = 7.35; h2 = 13.9; slab = .5
o1, s1 = line('ИНТЕЛЛЕКТА', h1, base, 0, 2 * X0); box(-X0 - .6, X0 + .6, -.8, D + .8, base + h1, base + h1 + slab, W1, .06); o2, s2 = line('ВЗРЫВ', h2, base + h1 + slab, 0, 2 * X0)
xr = max((o1.matrix_world @ Vector(c)).x for c in o1.bound_box); aw = .93 * h1 * s1; ax = xr - aw / 2 - .02 * h1      # ось двери в «А»
# небо, луна и облака
sky([(0, '#8FB2DE'), (.035, '#6A92CB'), (.11, '#345A98'), (.26, '#172F5E'), (.6, '#0A1430'), (1, '#060B1C')], .60, 'moon', stars=1)
ym = 2400; mx, _, mz = at_px(1046, 232, ym); mr = 214 * (ym + 68) / 1500
m, nt, b = _mat('moon'); nt.nodes.remove(b); e = _n(nt, 'Emission'); co = _n(nt, 'TexCoord').outputs['Object']; mp = _n(nt, 'Mapping'); mp.inputs['Location'].default_value = (3.1, 1.7, 4.4); mp.inputs['Scale'].default_value = (1 / mr,) * 3; nt.links.new(co, mp.inputs[0])
sea = _noise(nt, 1.15, 6, .56, mp.outputs[0], .5); cr = _noise(nt, 7, 5, .6, mp.outputs[0], .2); r = _n(nt, 'MapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(sea, r.inputs[0]); r.inputs[1].default_value = .40; r.inputs[2].default_value = .60; r.inputs[3].default_value = .50; r.inputs[4].default_value = 1.25
ad = _n(nt, 'Math', operation='MULTIPLY_ADD'); nt.links.new(cr, ad.inputs[0]); ad.inputs[1].default_value = .55; nt.links.new(r.outputs[0], ad.inputs[2]); nt.links.new(ad.outputs[0], e.inputs[1]); e.inputs[0].default_value = (*hexc('#E6EDFF'), 1); nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
moon = sphere((0, 0, 0), mr, m, 160, group='moon', hide_shadow=True); moon.location = (mx, ym, mz)
sun((-mx * .55 / ym, -1, -.30), 6.5, '#C9DAFF', .8, 'moon')
def cloud(X, Y, w, h, y, seed, dens, bright):
    """Тонкое облако: плоскость с прозрачностью из шума, подсвечена луной"""
    m, nt, b = _mat('cl'); nt.nodes.remove(b); co = _n(nt, 'TexCoord').outputs['Generated']; mp = _n(nt, 'Mapping'); mp.inputs['Location'].default_value = (seed, seed * 1.7, 0); mp.inputs['Scale'].default_value = (w / h * .8, 1, 1.0); nt.links.new(co, mp.inputs[0]); n = _noise(nt, 2.1, 8, .6, mp.outputs[0], .6)
    s = _n(nt, 'SeparateXYZ'); nt.links.new(co, s.inputs[0]); ex = []
    for i in (0, 2):
        q = _n(nt, 'Math', operation='PINGPONG'); q.inputs[1].default_value = .5; nt.links.new(s.outputs[i], q.inputs[0]); t = _n(nt, 'MapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(q.outputs[0], t.inputs[0]); t.inputs[2].default_value = .42; ex.append(t.outputs[0])
    m1 = _n(nt, 'Math', operation='MULTIPLY'); nt.links.new(ex[0], m1.inputs[0]); nt.links.new(ex[1], m1.inputs[1]); r = _n(nt, 'MapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(n, r.inputs[0]); r.inputs[1].default_value = .42; r.inputs[2].default_value = .72; m2 = _n(nt, 'Math', operation='MULTIPLY'); nt.links.new(m1.outputs[0], m2.inputs[0]); nt.links.new(r.outputs[0], m2.inputs[1]); m3 = _n(nt, 'Math', operation='MULTIPLY'); nt.links.new(m2.outputs[0], m3.inputs[0]); m3.inputs[1].default_value = dens
    e = _n(nt, 'Emission'); e.inputs[0].default_value = (*hexc('#9DBBE8'), 1); e.inputs[1].default_value = bright; tr = _n(nt, 'BsdfTransparent'); mx = _n(nt, 'MixShader'); nt.links.new(m3.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    a, _, z1 = at_px(X, Y, y); q = (y + 68) / 1500; o = box(a, a + w * q, y, y + .5, z1 - h * q, z1, m, 0, group='moon', hide_shadow=True); return o
cloud(560, 250, 980, 150, 1500, 3.3, .95, .42); cloud(900, 120, 760, 90, 1400, 8.1, .8, .5); cloud(-60, 330, 800, 130, 1600, 5.2, .7, .26); cloud(1180, 380, 560, 110, 1650, 1.4, .8, .36); cloud(-80, 520, 1800, 120, 1800, 6.6, .55, .5)
area((-34, -62, 34), (0, 0, 10), 36, 1500, '#7FA2E6', 'moon')           # отсвет открытого неба на гранях
portal(ax, D + .3, .178 * h1 * s1, .335 * h1, base, '#FFB45E', 9, 460); R.meta['floor'] = base
for i in range(3): box(ax - 1.1 - .35 * i, ax + 1.1 + .35 * i, -1.7 - .5 * (i + 1), -1.7 - .5 * i, 0, base - .075 * (i + 1), stone('#B9B6AE'), .015)
cat('sit', (ax - 2.5, -1.0, base), 14, 1.55, eyes='#EDFFB8', group='glow')
R.meta['text'] = [[100, 40, 700, 130], [1010, 40, 1500, 120]]
render('main', grade=dict(expo=.15, auto=.066, scot=.42, bloom=.13, bloom_r=1.5, contrast=1.16))
