import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
# Зал 9. EV 3. «×52»: три блока в изумрудном атриуме, высоты 3 : 4 : 52. Башня выходит в окулюс, к свету.
start('h09', f=1850, eye=(0, -60.4, 3), vp=(800, 700), groups=('amb', 'key', 'shaft', 'door'), fog=True, clamp=4)
U = 13.4 * 60.4 / 1850                                 # одна единица = 13.4 px на глубине y=0 (0.4375 м, человек = 4)
HC = 22.0                                              # потолок
teal = plaster('#085A57', .8, .08, 3); deep = plaster('#063E3D', .85, .08, 3); marble = stone('#EFEAE0', .3, .06, .5, 2)
X = lambda sx, y=0: at_px(sx, 0, y)[0]

# ================= манекен =================
def frame(d, ref=(0, -1, 0)):
    """Матрица: локальная Z вдоль d, локальная -Y как можно ближе к ref."""
    z = Vector(d).normalized(); y = -Vector(ref); y = y - z * y.dot(z)
    if y.length < 1e-3: y = Vector((0, 0, 1)) - z * z.z
    y.normalize(); x = y.cross(z); return Matrix((x, y, z)).transposed().to_4x4()
def spindle(ctrl, L, seg=48, n=44):
    t = np.linspace(0, 1, n); c = np.array(ctrl, float); r = np.interp(t, c[:, 0], c[:, 1])
    for _ in range(3): r[1:-1] = (r[:-2] + 2 * r[1:-1] + r[2:]) / 4
    r[0] = r[-1] = 1e-5; return lathe([(max(1e-5, a), b * L) for a, b in zip(r, t)], (0, 0, 0), None, seg, 3.2)
def figure(P, at, turn=0, s=1, mat=None, joint=None):
    """P — поза: таз hip, наклоны частей, направления звеньев. Лицом к -Y. Рост 1.75 м."""
    mat = mat or wood('#E3BE8C', .38); joint = joint or wood('#A8713F', .35); V3 = Vector; F = V3((0, -1, 0))
    T = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, 'Z') @ Matrix.Diagonal((s, s, s, 1))
    def put(o, m, M, sc=(1, 1, 1)): o.data.materials.clear(); o.data.materials.append(m); o.matrix_world = T @ M @ Matrix.Diagonal((*sc, 1)); return o
    def ball(p, r): put(sphere((0, 0, 0), r, None, 40), joint, Matrix.Translation(p))
    def limb(a, b, r0, rm, r1, g0, g1):
        d = (b - a).normalized(); L = (b - a).length - g0 - g1
        put(spindle([(0, .5 * r0), (.05, .86 * r0), (.16, r0), (.36, rm), (.78, r1), (.95, r1 * .92), (1, .6 * r1)], L), mat, Matrix.Translation(a + d * g0) @ frame(d))
    hip = V3(P.get('hip', (0, 0, .955))); ts = V3(P.get('torso', (0, 0, 1))).normalized(); pv = V3(P.get('pelvis', (0, 0, 1))).normalized()
    sh = V3(P.get('shoulders', (1, 0, 0))).normalized(); hx = V3(P.get('hips', (1, 0, 0))).normalized()
    fw = sh.cross(ts) * -1; fw = fw if fw.dot(F) > 0 or 'free' in P else -fw
    # таз, шар талии, грудь, шея, голова
    put(spindle([(0, .05), (.12, .095), (.38, .128), (.62, .126), (.86, .098), (1, .07)], .215), mat, Matrix.Translation(hip - pv * .10) @ frame(pv, fw), (1.06, .80, 1))
    w = hip + pv * .135; ball(w, .062); c0 = w + ts * .035
    put(spindle([(0, .06), (.1, .095), (.35, .128), (.66, .160), (.82, .152), (.94, .098), (1, .06)], .355), mat, Matrix.Translation(c0) @ frame(ts, fw), (1, .70, 1))
    nk = c0 + ts * .365; hd = V3(P.get('head', (0, 0, 1))).normalized(); ball(nk, .040); limb(nk, nk + hd * .095, .036, .034, .034, .01, 0)
    face = V3(P.get('face', fw)); h0 = nk + hd * .062
    put(spindle([(0, .034), (.08, .056), (.3, .078), (.58, .092), (.8, .083), (.93, .056), (1, .03)], .262), mat, Matrix.Translation(h0) @ frame(hd, face), (.90, 1.10, 1))
    out = {'head': T @ (h0 + hd * .26), 'headc': T @ (h0 + hd * .14)}
    for k, sg in (('L', -1), ('R', 1)):                # руки: плечо, предплечье, кисть
        a = [V3(v).normalized() for v in P.get('arm' + k, ((sg * .10, 0, -1), (sg * .02, -.10, -1), (0, -.06, -1)))]
        s0 = c0 + ts * .285 + sh * sg * .192; e = s0 + a[0] * .285; q = e + a[1] * .245; ball(s0, .053); ball(e, .036); ball(q, .026)
        limb(s0, e, .040, .043, .031, .035, .022); limb(e, q, .032, .036, .023, .022, .014)
        put(spindle([(0, .018), (.18, .034), (.5, .043), (.8, .034), (1, .016)], .165), mat, Matrix.Translation(q + a[2] * .010) @ frame(a[2], P.get('palm' + k, sh * sg)), (1, .46, 1))
        th = (a[2] * .8 + V3(P.get('thumb' + k, fw)) * .6).normalized(); put(spindle([(0, .010), (.5, .014), (1, .008)], .075), mat, Matrix.Translation(q + a[2] * .035) @ frame(th)); out['hand' + k] = T @ (q + a[2] * .10)
    for k, sg in (('L', -1), ('R', 1)):                # ноги: бедро, голень, ступня
        a = [V3(v).normalized() for v in P.get('leg' + k, ((sg * .03, -.02, -1), (sg * .015, .03, -1), (sg * .22, -1, 0)))]
        s0 = hip - pv * .055 + hx * sg * .088; e = s0 + a[0] * .405; q = e + a[1] * .395; ball(s0, .062); ball(e, .046); ball(q, .032)
        limb(s0, e, .062, .064, .043, .035, .030); limb(e, q, .045, .051, .029, .030, .020)
        f = a[2]; n = 40; o = sphere((0, 0, 0), 1, None, n); v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3)
        v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * .12, v[:, 2] * (1 + .45 * v[:, 1])); o.data.vertices.foreach_set('co', v.ravel()); o.data.update()
        up = V3((0, 0, 1)) if abs(f.z) < .75 else F; put(o, mat, Matrix.Translation(q + f * .065 - frame(up, f).to_3x3() @ V3((0, 0, .062))) @ frame(up, f), (.047, .130, .062)); out['foot' + k] = T @ q
    return out

STAND = dict(hip=(.012, 0, .957), pelvis=(.05, 0, 1), torso=(-.03, .01, 1), head=(.03, -.05, 1), face=(.25, -1, 0), shoulders=(1, 0, -.03),
             legL=((-.05, -.03, -1), (-.02, .02, -1), (-.35, -1, 0)), legR=((.02, -.02, -1), (.01, .03, -1), (.25, -1, 0)))

R.sc.cycles.adaptive_min_samples = 32; R.sc.cycles.caustics_reflective = False                 # иначе латунь сыпет искры на потолок
# ================= архитектура =================
floor_ = polished('#0C3A34', .09, .10, .0002); fl = box(-60, 60, -70, 40, -.5, 0, floor_, 0)
def calm(m):
    """Слева у зрителя пол матовый: отражение букв тает и не мешает строке источника."""
    nt = m.node_tree; N = lambda t: nt.nodes.new('ShaderNode' + t); b = nt.nodes['Principled BSDF']; g = N('NewGeometry'); q = N('SeparateXYZ'); nt.links.new(g.outputs['Position'], q.inputs[0]); f = []
    for i, lo, hi in ((1, -13.2, -22), (0, 9, -7)):
        k = N('MapRange'); k.interpolation_type = 'SMOOTHSTEP'; nt.links.new(q.outputs[i], k.inputs[0]); k.inputs[1].default_value = hi; k.inputs[2].default_value = lo; k.inputs[3].default_value = 1; k.inputs[4].default_value = 0; f.append(k.outputs[0])
    p = N('Math'); p.operation = 'MULTIPLY'; [nt.links.new(v, p.inputs[i]) for i, v in enumerate(f)]
    old = b.inputs['Roughness'].links[0].from_socket
    for name, src, end in (('Roughness', old, .262), ('Specular IOR Level', .5, .03)):
        x = N('Mix'); nt.links.new(p.outputs[0], x.inputs[0]); x.inputs[3].default_value = end
        if isinstance(src, float): x.inputs[2].default_value = src
        else: nt.links.new(src, x.inputs[2])
        nt.links.new(x.outputs[0], b.inputs[name])
calm(floor_)                                            # гладкость держим ниже .27: дальше шумодав меняет режим и рвёт отражение
YL, YB = -10.4, 19.6                                   # передняя грань левой стены, задняя стена
XL = X(650, YL); XR = 31.0
PX, PW_, PH_ = X(1430, YB), 84 * 80 / 1850, 190 * 80 / 1850
TI, PI = 4.25, 2.62; AW, AH = 1.35, 2.75               # шаг ярусов и арок
def tier_x(a, b): n = int((b - a) / PI); m = (a + b) / 2; return [m + (i - (n - 1) / 2) * PI for i in range(n)]
ops = [archp(x, AW, AH, z * TI + .55) for z in range(1, 5) for x in tier_x(XL + .4, XR - .4) if not (z == 1 and abs(x - PX) < 3.4)]
wall(XL - 1, XR + 1, 0, HC, YB, .9, ops + [archp(PX, PW_, PH_)], teal, .03)
sops = [archp(y, AW, AH, z * TI + .55) for z in range(1, 5) for y in tier_x(YL + .5, YB - .3)]
for x0, x1 in ((XL - .9, XL), (XR, XR + .9)): prism(rectp(YL + .4, 0, YB + .5, HC), sops, .9, 'x', ((x0 + x1) / 2, 0, 0), .03, teal)
box(XL - 4, XR + 4, YB + 3.4, YB + 3.8, 0, HC, deep, 0)                                # галереи за арками
for x in (XL - 3.2, XR + 2.9): box(x, x + .3, YL + .4, YB + 4, 0, HC, deep, 0)
for z in range(1, 6):
    box(XL - 4, XR + 4, YB + .5, YB + 3.6, z * TI - .2, z * TI, deep, 0)
    for a, b in ((XL - 3.2, XL - .5), (XR + .5, XR + 3.2)): box(a, b, YL + .5, YB + .6, z * TI - .2, z * TI, deep, 0)
box(-40, XL, YL, YL + .8, 0, HC, teal, .04); box(XR, 60, YL, YL + .8, 0, HC, teal, .04)
TX, OR = X(1190), 4.7
prism(rectp(-60, -90, 70, 40), [circp(TX, 1.7, OR, 200)], 1.6, 'z', (0, 0, HC + .8), .05, flat('#063E3D', .9, .1))
lathe([(OR, HC + 1.5), (OR, HC + 9)], (TX, 1.7, 0), plaster('#D8D2C0'), 160)
portal(PX, YB + .5, PW_, PH_, 0, '#FFCE7C', 1.3, 240)

# ================= блоки =================
BW = 104 * 60.4 / 1850
def stack(sx, n, mats, G=.042, rng=np.random.default_rng(4)):
    """n плит одна на другой: каждая плита — одна единица скорости."""
    x = X(sx)
    for i in range(n): box(x - BW / 2, x + BW / 2, 0, BW, i * U + (G / 2 if i else 0), (i + 1) * U - (G / 2 if i < n - 1 else 0), mats[int(rng.integers(len(mats)))], .016)
    box(x - BW / 2 + .06, x + BW / 2 - .06, .06, BW - .06, .02, n * U - .05, mats[0], 0); return (x, 0, n * U)
brass = [metal(c, r) for c, r in (('#DDA835', .32), ('#D4A02F', .32), ('#E4B040', .32))]
anchor('b3', stack(810, 3, [marble], .075)); anchor('b4', stack(960, 4, [marble], .075)); anchor('b52', stack(1190, 52, brass))
A = figure(STAND, (X(1040), .5, 0), 0, 1.0); anchor('man', A['head'])
cat('sit_tail', (X(803), 1.2, 3 * U), -15, 1.12)

# ================= титул =================
YT = -13; tw = X(600, YT) - X(98, YT); th = 220 * (YT + 60.4) / 1850; gold = metal('#D9A332', .34, .1)
t = text('×52', th, (0, 0, 0), 1.5, gold, 'LEFT', 1.0, .05); bb = [v[0] for v in t.bound_box]; print('TEXT', max(bb) - min(bb), tw)
t.matrix_world = Matrix.Translation((X(98, YT), YT, 0)) @ Matrix.Diagonal((tw / (max(bb) - min(bb)), 1, 1, 1)) @ Matrix.Translation((-min(bb), 0, 0)) @ t.matrix_world

# ================= свет =================
fog(XL - .5, XR + .5, YL + 1, YB - .02, .01, HC + 8, .005, '#BDF5DC', .3)
S = sun((-.10, .13, -1), 52, '#FFEFC8', .5, 'shaft'); D_ = area((TX, 1.7, HC + 8.8), (TX, 1.7, 0), 8, 5000, '#FFEFC8', 'shaft', disk=True)
def link(l, state):
    c = bpy.data.collections.new('fl'); c.objects.link(fl); l.light_linking.receiver_collection = c; c.collection_objects[0].light_linking.link_state = state
link(S, 'EXCLUDE'); link(D_, 'EXCLUDE')                 # зеркальный пол не бросает луч обратно в потолок
P_ = spot((TX + 1.2, -.6, HC + 9), (TX - 1.6, 4.6, 0), 220000, '#FFEFC8', 19, .25, .1, 'shaft'); P_.visible_glossy = False; link(P_, 'INCLUDE')   # пятно света у подножия
area((8, -52, 17), (11, 0, 9), 11, 800, '#FFEBC4', 'key', spread=46)                       # лицо башни
spot((-9, -34, 17), (3.2, .5, .8), 9000, '#FFE6C4', 15, .9, .5, 'key')                        # малые блоки и человек
area((-24, -46, 19), (-13, YL, 7), 5, 760, '#FFEBC4', 'key', spread=55)                    # буквы и левая стена, наискось
ambient('#1F6E66', .10, 'amb')
for z in range(1, 5): area((12, YB + 2.0, z * TI + 3.9), (12, YB + 2.0, 0), 36, 1300, '#FF7A22', 'amb', size_y=.3)
R.meta['text'] = [[96, 110, 600, 470]]
render(grade=dict(auto=.078, contrast=1.08, bloom=.08))
