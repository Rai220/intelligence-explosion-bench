import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
import kit as K
# Зал 13. EV 7. «Взорви сам»: коралловый зал на рассвете, окулюс с солнцем в дымке. Группа boom — взрыв света.
start('h13', f=1250, eye=(0, -11, 1.65), vp=(800, 600), groups=('amb', 'boom', 'door'), clamp=5)
YW, TH = 3.2, 1.15                                      # передняя грань стены и её толщина
W = plaster('#F0B896', vary=.045, bump=1.3); W2 = plaster('#F0BFA0', vary=.05); F = polished('#C08E78', .11, vary=.06, wave=.0002, tile=2.4, grout=.008)
ox, _, oz = at_px(1330, 250, YW); r = 118 * (YW + 11) / 1250; xe = at_px(1496, 0, YW)[0]; XL, XR = at_px(34, 0, YW)[0], 10.6

# --- архитектура ---
box(-16, 16, -16, 9, -.3, 0, F, 0)
back = wall(XL - 1, xe, 0, 12, YW, TH, [circp(ox, oz, r + .05, 256)], W, .05)
wall(XL - .5, xe - .05, 0, .16, YW - .05, .2, (), W2, .02)                                     # низкий цоколь
side = box(XL - 1, XL, -16, YW + .5, 0, 12, W, 0)
# откос окна: слегка сужается наружу, край скруглён валиком
A = [(r + .05 + .10 * math.cos(a), .10 * math.sin(a)) for a in np.linspace(math.pi * .5, math.pi, 12)]
rev = lathe([(r + .16, -.02)] + [(p, -.02 + .10 - q) for p, q in A[::1]] + [(r - .05, .12), (r - .10, TH), (r + .3, TH + .02)], (0, 0, 0), plaster('#F0BE9C', vary=.03), 256, 1.2)
rev.matrix_world = Matrix.Translation((ox, YW, oz)) @ Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_4x4()
# ниша справа с дверью
yd = 5.0; k = 1250 / (yd + 11); dx = at_px(1547, 0, yd)[0]; dw, dh = 80 / k, 190 / k
wall(xe - .1, XR + .5, 0, 12, yd, .5, [archp(dx, dw, dh)], W2, .03); box(XR, XR + .5, -16, yd + .3, 0, 12, W, 0); box(xe - .10, xe - .03, YW + .4, yd + .1, 0, 12, W2, .02)
portal(dx, yd + .35, dw, dh, 0, '#FFDDA6', 7.5, 60)

# --- небо и солнце за окном ---
def skycard(y, group, build):
    m, nt, b = K._mat('sky'); nt.nodes.remove(b); g = K._n(nt, 'NewGeometry'); e = K._n(nt, 'Emission'); build(nt, g.outputs['Position'], e, nt.nodes['Material Output'])
    return mesh([(ox - 3.2, y, oz - 3), (xe - .14, y, oz - 3), (xe - .14, y, oz + 3), (ox - 3.2, y, oz + 3)], [(0, 1, 2, 3)], m, mask='sky' if group == 'amb' else 'glow', group=group, hide_shadow=True)
ys = YW + TH + .32; sx, _, sz = at_px(1302, 284, ys); sr = 47 * (ys + 11) / 1250
def dist(nt, pos):
    v = K._n(nt, 'VectorMath', operation='DISTANCE'); nt.links.new(pos, v.inputs[0]); v.inputs[1].default_value = (sx, ys, sz); return v.outputs['Value']
def ramp(nt, sock, a, b, stops):
    mr = K._n(nt, 'MapRange'); nt.links.new(sock, mr.inputs[0]); mr.inputs[1].default_value = a; mr.inputs[2].default_value = b; c = K._n(nt, 'ValToRGB'); nt.links.new(mr.outputs[0], c.inputs[0]); e = c.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, col, s) in zip(e, stops): q.position = p; q.color = (*[x * s for x in hexc(col)], 1)
    return c.outputs[0]
def day(nt, pos, e, out):
    c = ramp(nt, dist(nt, pos), 0, 2.4, [(0, '#FFF3D2', 1), (sr / 2.4 - .008, '#FFE7B0', 1), (sr / 2.4 + .008, '#FFA23C', .34), (.24, '#FF8A3C', .27), (.6, '#F07A8C', .19)]); nt.links.new(c, e.inputs[0]); e.inputs[1].default_value = 6; nt.links.new(e.outputs[0], out.inputs[0])
skycard(ys, 'amb', day)
def flare(nt, pos, e, out):                             # сияние взрыва поверх неба: прозрачно + свет
    c = ramp(nt, dist(nt, pos), 0, 2.2, [(0, '#FFF2C8', 1), (.13, '#FFCF70', .42), (.36, '#FF9E3A', .10), (1, '#FF8A3A', .03)]); nt.links.new(c, e.inputs[0]); e.inputs[1].default_value = 10
    t = K._n(nt, 'BsdfTransparent'); a = K._n(nt, 'AddShader'); nt.links.new(e.outputs[0], a.inputs[0]); nt.links.new(t.outputs[0], a.inputs[1]); nt.links.new(a.outputs[0], out.inputs[0])
skycard(ys - .1, 'boom', flare)

# --- заголовок ---
def fit(s, X0, X1, Y0, Y1, y, depth, mat, bevel=.02):
    """строка точно в экранный прямоугольник"""
    x0, _, z1 = at_px(X0, Y0, y); x1, _, z0 = at_px(X1, Y1, y); o = text(s, z1 - z0, (0, y, z0), depth, mat, track=1.0, bevel=bevel); bb = [(o.matrix_world @ Vector(c)).x for c in o.bound_box]
    q = (x1 - x0) / (max(bb) - min(bb)); print('FIT', s, round(q, 3)); o.matrix_world = Matrix.Translation((x0, 0, 0)) @ Matrix.Diagonal((q, 1, 1, 1)) @ Matrix.Translation((-min(bb), 0, 0)) @ o.matrix_world; return o
T = fit('ВЗОРВИ САМ', 92, 640, 106, 200, YW - .34, .30, plaster('#A5341F', .5, .04))

# --- три шара на рельсе: три ползунка ---
by = -2.2; kb = 1250 / (by + 11); bx = lambda X: (X - 800) / kb
slab = box(bx(100), bx(590), by - .30, by + .30, 0, .13, plaster('#F0CDB0', vary=.03), .025); rail = box(bx(118), bx(572), by - .012, by + .012, .125, .136, metal(), .002)
balls = [sphere((bx(X), by, .135 + R_), R_, m) for X, R_, m in ((196, .15, ceramic('#F6D9B4')), (352, .15, ceramic('#C6402A')), (508, .15, metal('#E9B04E', .16)))]

# --- солнечный луч: пятно-круг на полу, рассчитано от окна ---
D = Vector((-4.45, -4.45, -oz)); C = Vector((ox, YW, oz)) + D
plate = prism(rectp(-40, -5, 40, 30), [circp(ox, oz, r, 192)], .02, 'y', (0, YW, 0), .0001, W); plate.visible_camera = plate.visible_diffuse = plate.visible_glossy = False
c = cat('loaf', (C.x + .1, C.y + .1, 0), -28, .56, flat('#0A0A0D', .7, .12))
cats = [o for o in R.sc.objects if o.pass_index == K.MASK['cat']]
def cut(l, objs):
    """тень для этого света отбрасывают только перечисленные предметы"""
    q = bpy.data.collections.new('blk'); [q.objects.link(o) for o in objs]; l.light_linking.blocker_collection = q; return l
blk = [plate, slab, *balls, *cats]
cut(sun(D, 3.2, '#FFC98C', 1.2, 'amb'), blk); cut(sun(D, 26, '#FFD79A', 1.0, 'boom'), blk)

# --- свет зала ---
ambient('#C4AAD0', .5, 'amb')
area((-3, YW - 2.6, 11.5), (-1, YW + .5, 3), 13, 1300, '#FFD9BC', 'amb', 1.6)
q = area((ox, YW - 2.2, oz), (ox, YW, oz), 2.6, 130, '#FFC06A', 'boom', disk=True); q.visible_glossy = False      # ореол на стене вокруг окна
area((-5.9, YW - 1.5, 9.6), (-5.4, YW, 5.2), 5.5, 190, '#FFD2A0', 'amb', 1.2)              # скользящий свет на заголовок
area((-9, -9, 9), (3, 2, 1), 6, 500, '#FFB48A', 'amb')
area((ox, YW - .1, oz), (ox - 3.2, YW - 5, 0), 2 * r * .92, 900, '#FFC67E', 'boom', disk=True)
R.anchors['sun'] = dict(x=1330, y=250, z=YW + 11, r=118)
R.meta['text'] = [[90, 250, 580, 760], [660, 130, 1500, 740]]
render(grade=dict(auto=.19, expo=.12, bloom=.07, mix=dict(boom=.5)))
