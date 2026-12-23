import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
import kit
# Зал 3. EV -3. «Петля»: ночная ротонда, искра бежит по латунному кольцу, стул в центре пуст.
E12 = tuple(f'e{i}' for i in range(12))
start('h03', f=1250, eye=(0, -17, 3.6), vp=(800, 330), groups=('moon', *E12, 'door'), clamp=4)
C = (3.1, 0.0); RR = 4.2; rad = math.radians
W = plaster('#C9CDD8', bump=1.2); PL = stone('#8F96A6', .42); FL = polished('#39415A', .42, spec=.30, wave=.0002); BR = metal('#F7C24E', .42)
_b = FL.node_tree.nodes['Principled BSDF'].inputs['Roughness']; FL.node_tree.links.remove(_b.links[0]); _b.default_value = .42   # ровный блеск без пятен
def pol(r, a, z=0): return (C[0] + r * math.cos(rad(a)), C[1] + r * math.sin(rad(a)), z)
def sector(r0, r1, a0, a1, n=160):                          # кольцевой сектор в плане
    A = np.linspace(a0, a1, n); return [pol(r1, a)[:2] for a in A] + [pol(r0, a)[:2] for a in A[::-1]]
def ring(r0, r1, z0, z1, mat, bevel=.012): return prism(circp(*C, r1, 240), [circp(*C, r0, 240)] if r0 else [], z1 - z0, 'z', (0, 0, (z0 + z1) / 2), bevel, mat)
def arc(r0, r1, a0, a1, z0, z1, mat, bevel=.02): return prism(sector(r0, r1, a0, a1), (), z1 - z0, 'z', (0, 0, (z0 + z1) / 2), bevel, mat)

# ---- терраса, помост, кольцо
box(-40, 44, -17, 12, -.4, -.012, plaster('#141824'), 0); Z = .16
prism(rectp(-40, -17, 44, 12), [circp(*C, 8.81, 240)], .1, 'z', (0, 0, -.05), .006, FL)      # пол расходится кругами, как следы звёзд
for r0, r1 in ((5.0, 6.19), (6.2, 7.39), (7.4, 8.8)): ring(r0, r1, -.1, 0, FL, .006)
ring(0, 5.15, 0, Z / 2, PL); ring(0, 1.15, 0, Z + .06, PL)
for r0, r1 in ((1.16, 2.35), (2.36, 3.4), (3.41, RR - .125), (RR + .125, 4.8)): ring(r0, r1, .04, Z, PL, .008)
ring(RR - .12, RR + .12, .04, Z + .03, BR, .03)
for a in (-90, 0, 90, 180): x, y, _ = pol(RR, a); cyl((x, y, Z), .36, .05, PL, 96); cyl((x, y, Z + .05), .27, .035, BR, 96, .014)
# ---- амфитеатр и колоннада
A0, A1 = 9, 199
for r0, z in ((4.72, .33), (4.96, .50), (5.2, .67)): arc(r0, 6.0, A0 - 4, A1 + 3, 0, z, PL)
rc = 5.6; base = .67; hc = 4.0
for i in range(9):
    x, y, _ = pol(rc, A0 + (A1 - A0) * i / 8)
    lathe([(.001, 0), (.27, 0), (.27, .07), (.235, .10), (.225, .15), (.185, .19), (.182, 1.4), (.150, hc - .18), (.165, hc - .15), (.20, hc - .07), (.235, hc - .05), (.235, hc), (.001, hc)], (x, y, base), W, 72)
arc(rc - .24, rc + .24, A0 - 3.5, A1 + 3.5, base + hc, base + hc + .34, W, .02); arc(rc - .31, rc + .31, A0 - 4.2, A1 + 4.2, base + hc + .34, base + hc + .46, W, .02)
# ---- низкий парапет: прямая, апсида, прямая
hp = 1.1; yp = 4.0; ra = 8.2; aa = math.degrees(math.asin(yp / ra)); xa = ra * math.cos(rad(aa))
arc(ra, ra + .45, aa, 180 - aa, 0, hp, W); box(-40, C[0] - xa, yp, yp + .45, 0, hp, W, .02); box(C[0] + xa, 44, yp, yp + .45, 0, hp, W, .02)
arc(7.05, 7.45, 27, 141, 0, 2.05, W, .025)                 # экран за колоннами ловит их тени
# ---- портал: отдельно стоящая арка
yd = 3.4; k = (yd + 17) / 1250; dx = at_px(1490, 0, yd)[0]; dw = 84 * k; dh = 210 * k
wall(dx - 1.25, dx + 1.25, 0, dh + 1.05, yd, .9, [archp(dx, dw, dh)], plaster('#76819C', bump=1.2), .025); portal(dx, yd + .5, dw, dh, 0, '#FFAE5C', 1.1, 20)
# ---- буквы, слегка развёрнутые к кольцу
o = text('ПЕТЛЯ', 1.36, (0, 0, 0), .42, plaster('#E4E0D8', bump=.8), track=1.04, bevel=.02); place(o, (-4.62, -3.2, 0), (0, 0, rad(9)))
bb = [px(*(o.matrix_world @ v.co)) for v in o.data.vertices]; print('RENDER letters x %.0f..%.0f y %.0f..%.0f' % (min(b[0] for b in bb), max(b[0] for b in bb), min(b[1] for b in bb), max(b[1] for b in bb)))
# ---- пустой стул
def chair(at, turn, mat):
    s = .23; P = []
    for sx in (-1, 1): P += [tube([(sx * s, -s, 0), (sx * s * .94, -s * .96, .47)], .017, mat), tube([(sx * s * 1.04, s * 1.12, 0), (sx * s * .96, s, .47), (sx * s * .92, s * 1.22, .98)], .017, mat)]
    P += [box(-s * 1.08, s * 1.08, -s * 1.1, s * 1.1, .455, .49, mat, .012), box(-s, s, s * 1.06, s * 1.2, .80, .98, mat, .008), box(-s, s, s * 1.0, s * 1.1, .62, .68, mat, .006)]
    for p in P: place(p, at, (0, 0, rad(turn)))
chair((*C, Z + .06), 28, wood('#D8B48A', .45))
# ---- небо: градиент и круговые следы звёзд с полюсом над ротондой
sky([(0, '#2C4E86'), (.05, '#264578'), (.12, '#1B3463'), (.22, '#122349'), (.5, '#0A1430'), (1, '#050A1A')], .10, 'moon')
def trails(cx, cy, n, seed=5):
    rng = np.random.default_rng(seed); V, F, K = [], [], []; q = 3000.; kk = (q + 17) / 1250
    for _ in range(n):
        r = 14 + 1150 * math.sqrt(rng.random()); a = rng.random() * TAU; L = rad(26); m = max(6, int(r * L / 7)); b = .05 + 1.0 * rng.random() ** 7; w = .42 + .75 * b; col = np.array([1, .86, .70]) if rng.random() < .22 else np.array([.72, .85, 1.])
        T = np.linspace(a, a + L, m); i0 = len(V)
        for j, t in enumerate(T):
            X, Y = cx + r * math.cos(t), cy - r * math.sin(t); s = np.clip((455 - Y) / 170, 0, 1); quiet = 1 - .93 * np.clip((760 - X) / 170, 0, 1) * np.clip((Y - 60) / 60, 0, 1); f = b * s * quiet * (j / (m - 1)) ** .8 * min(1, (m - 1 - j) / 1.5 + .25)
            for sg in (-1, 1): X1, Y1 = cx + (r + sg * w) * math.cos(t), cy - (r + sg * w) * math.sin(t); V.append(((X1 - 800) * kk, q, 3.6 - (Y1 - 330) * kk)); K.append((*(col * f), 1))
        F += [(i0 + 2 * j, i0 + 2 * j + 1, i0 + 2 * j + 3, i0 + 2 * j + 2) for j in range(m - 1)]
    m, nt, b = kit._mat('trail'); nt.nodes.remove(b); at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value = .21; t = nt.nodes.new('ShaderNodeBsdfTransparent'); ad = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(at.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], ad.inputs[0]); nt.links.new(t.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs[0]); m.cycles.emission_sampling = 'NONE'
    o = mesh_np(np.array(V), np.array(F), m, 0, group='moon', hide_shadow=True); c = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); c.data.foreach_set('color', np.array(K, 'f4').ravel()); o.visible_diffuse = False; o.visible_glossy = False
trails(1028, 176, 1500)
# ---- свет
sun((.55, .66, -.52), .15, '#B4C8FF', .8, 'moon'); spot((-11, -13, 7), (-4.9, -3, .7), 330, '#C2D2FF', 24, .7, .2, 'moon')   # луна и её подсветка букв
for i, g in enumerate(E12): x, y, _ = pol(RR, -90 + 30 * i); point((x, y, 1.15), 330, '#FFA646', .11, g)
cat('sit_right', (*pol(4.62, 221)[:2], Z), 12, .50, eyes='#D9F5A0', group='moon')
for n, a in (('idea', -90), ('code', 0), ('experiment', 90), ('model', 180)): anchor(n, pol(RR, a, Z + .085))
R.meta['ring'] = [[round(v, 3) for v in px(*pol(RR, -90 + 360 * i / 96, 1.15))] for i in range(96)]
R.meta['text'] = [[90, 110, 580, 470], [90, 745, 640, 835]]
render(grade=dict(auto=.032, scot=.4, sat=1.12, bloom=.12, contrast=1.08, mix={'moon': 1, 'door': 1, **{e: 0 for e in E12}, 'e1': 1, 'e2': .5}))
