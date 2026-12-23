import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
# Зал 8. EV 2. «Три тени»: один стоит, три тени работают. Опыт со сложением цветов на белой циклораме.
start('h08', f=1250, eye=(0, -9.5, 1.6), vp=(800, 560), groups=('amb', 'r', 'g', 'b', 'door'), clamp=5)
WY = 2.6; RC = 1.35                                    # стена и радиус перехода пола в стену
CX, CY = 1.60, -.9                                     # манекен
LY, LZ, DX = -2.72, .36, .82                          # лампы: глубина, высота, шаг
white = plaster('#E9E6E0', .62, .025, .5)
nt = white.node_tree; g_ = nt.nodes.new('ShaderNodeNewGeometry'); s_ = nt.nodes.new('ShaderNodeSeparateXYZ'); m_ = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(g_.outputs['Position'], s_.inputs[0]); nt.links.new(s_.outputs[2], m_.inputs[0])
for i, v in enumerate((.0, .5, .22, .62)): m_.inputs[i + 1].default_value = v                                     # пол глаже стены
b_ = nt.nodes['Principled BSDF']; nt.links.new(m_.outputs[0], b_.inputs['Roughness']); b_.inputs['Specular IOR Level'].default_value = .45

# ================= манекен: яйца, веретёна, шары =================
def news(fn, *a, **k):
    old = set(R.sc.collection.objects); fn(*a, **k); return [o for o in R.sc.collection.objects if o not in old]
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
    mat = mat or wood('#BE8B55', .40); joint = joint or wood('#74451F', .35); V3 = Vector; F = V3((0, -1, 0))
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

# ================= позы =================
STAND = dict(hip=(.012, 0, .957), pelvis=(.05, 0, 1), torso=(-.03, .01, 1), head=(.03, -.05, 1), face=(.25, -1, 0), shoulders=(1, 0, -.03),
             legL=((-.05, -.03, -1), (-.02, .02, -1), (-.35, -1, 0)), legR=((.02, -.02, -1), (.01, .03, -1), (.25, -1, 0)))
# профили: фигура смотрит вдоль -Y и поворачивается целиком (turn)
TYPE = dict(hip=(0, 0, .86), pelvis=(0, -.10, 1), torso=(0, -.20, 1), head=(0, -.34, 1), armL=((-.1, -.52, -.8), (.05, -1, .10), (0, -1, -.12)), armR=((.1, -.30, -.9), (-.05, -1, .22), (0, -1, -.2)),
            palmL=(0, 0, -1), palmR=(0, 0, -1), legL=((-.05, -.93, -.32), (0, .16, -1), (0, -1, -.1)), legR=((.05, -.80, -.55), (0, .42, -1), (0, -1, -.12)))
LOOK = dict(hip=(0, 0, .957), pelvis=(-.03, 0, 1), torso=(.05, .04, 1), shoulders=(1, 0, .16), head=(.26, .10, 1), face=(.8, -1, .4), armR=((.52, -.10, .72), (-.06, -.10, 1), (.0, -.1, 1)), armL=((-.52, 0, -.86), (.62, -.2, -.60), (.75, -.2, -.3)),
            legL=((-.20, 0, -1), (-.10, .03, -1), (-.8, -1, 0)), legR=((.10, -.02, -1), (.05, .05, -1), (.8, -1, 0)))
CARRY = dict(hip=(0, 0, .925), pelvis=(0, -.10, 1), torso=(0, .06, 1), head=(0, -.05, 1), armL=((-.05, -.42, -.90), (0, -1, .05), (0, -1, .10)), armR=((.05, -.95, -.10), (0, -.62, .80), (0, -.9, .45)),
             legL=((0, -.46, -1), (0, -.02, -1), (0, -1, .12)), legR=((0, .26, -1), (0, .62, -1), (0, -.9, -.62)))
grey = flat('#777777')
def flask(c, k=1):                                      # колба: контур и налитая жидкость
    o = [(-.035, .20), (-.035, .105), (-.105, -.055), (-.095, -.08), (.095, -.08), (.105, -.055), (.035, .105), (.035, .20), (.048, .205), (.048, .222), (-.048, .222), (-.048, .205)]
    i = [(-.024, .195), (-.024, .10), (-.066, .005), (.066, .005), (.024, .10), (.024, .195)]
    prism([(a * k, b * k) for a, b in o], [[(a * k, b * k) for a, b in i]], .02, 'y', c, .001, grey)
def gearp(r, n, h, m=6):
    p = []
    for i in range(n):
        for a, q in ((-.29, r), (-.19, r + h), (.19, r + h), (.29, r)): t = TAU * (i + a) / n; p.append((q * math.cos(t), q * math.sin(t)))
        for j in range(1, m): t = TAU * (i + .29 + .42 * j / m) / n; p.append((r * math.cos(t), r * math.sin(t)))
    return p
A1, A2, A3 = {}, {}, {}
def c_type(at, s):                                      # печатает: высокий табурет, стол, ноутбук
    A1.update(figure(TYPE, at, -90, s, grey, grey)); X, Y, Z = at; q = lambda x: X + x * s; Q_ = lambda z: Z + z * s; d = .2 * s
    cyl((q(.03), Y, Q_(.735)), .17 * s, .045 * s, grey); cyl((q(.03), Y, Z), .018 * s, .74 * s, grey); lathe([(.001, 0), (.17 * s, 0), (.17 * s, .012 * s), (.03 * s, .05 * s), (.001, .05 * s)], (q(.03), Y, Z), grey)
    box(q(-.88), q(-.36), Y - d, Y + d, Q_(1.055), Q_(1.085), grey, .004); box(q(-.86), q(-.83), Y - .02, Y + .02, Z, Q_(1.06), grey, 0); box(q(-.43), q(-.40), Y - .02, Y + .02, Z, Q_(1.06), grey, 0)
    box(q(-.76), q(-.46), Y - d * .7, Y + d * .7, Q_(1.085), Q_(1.103), grey, .003)
    prism([(q(-.76), Q_(1.09)), (q(-.742), Q_(1.09)), (q(-.842), Q_(1.37)), (q(-.86), Q_(1.37))], (), d, 'y', (0, Y, 0), .001, grey)
def c_look(at, s):
    o = figure(LOOK, at, 0, s, grey, grey); A2.update(o); h = o['handR']; flask((h.x - .012, h.y - .02, h.z + .085 * s), 1.25 * s)
    b = o['handL']
def c_carry(at, s):
    A3.update(figure(CARRY, at, 90, s, grey, grey)); X, Y, Z = at; gx, gz = X + .76 * s, Z + 1.44 * s
    prism([(gx + a * s, gz + b * s) for a, b in gearp(.255, 11, .072)], [circp(gx, gz, .070 * s)] + [circp(gx + .160 * s * math.cos(t), gz + .160 * s * math.sin(t), .050 * s, 48) for t in np.arange(5) * TAU / 5 + .3], .05 * s, 'y', (0, Y, 0), .002, grey)

# ================= циклорама и дверь =================
arc = [(WY - RC + RC * math.sin(a), RC - RC * math.cos(a)) for a in np.linspace(0, math.pi / 2, 90)]
cyc = prism([(-13, 0)] + arc + [(WY, 10), (WY + .7, 10), (WY + .7, -.5), (-13, -.5)], (), 32, 'x', (0, 0, 0), 0, white)
PY_ = WY - RC - .05; dx, _, _ = at_px(1500, 0, PY_); k = (PY_ + 9.5) / 1250; dw, dh = 88 * k, 240 * k; pxl = at_px(1441, 0, PY_)[0]
wall(pxl, 16, -.01, 10, PY_, 1.5, [archp(dx, dw, dh, -.01)], white, .02)          # пилон с дверью справа
door = news(portal, dx, PY_ + .30, dw, dh, 0, '#FFC98A', 2.4, 26)

# ================= буквы =================
TY = WY - .30
def title(x0, y0, x1, y1, y, depth, m):
    """Слово, вписанное в экранный прямоугольник на глубине y."""
    a, _, b = at_px(x0, y1, y); c, _, d = at_px(x1, y0, y); t = text('ТРИ ТЕНИ', d - b, (0, 0, 0), depth, m, 'LEFT', 1.03, min(.012, depth * .3)); bb = [v[0] for v in t.bound_box]; u, v = min(bb), max(bb)
    t.matrix_world = Matrix.Translation((a, y, b)) @ Matrix.Diagonal(((c - a) / (v - u), 1, 1, 1)) @ Matrix.Translation((-u, 0, 0)) @ t.matrix_world; return t
TB = (92, 118, 606, 224); letters = title(*TB, TY, .14, plaster('#F6F3EE', .7, .02))

# ================= человек на круглом подиуме, кот, лампы =================
PZ = .14; lathe([(.001, 0), (.50, 0), (.50, .02), (.52, .035), (.52, PZ - .015), (.505, PZ), (.001, PZ)], (CX, CY, 0), white, 160)
man = news(lambda: A1.update(m=figure(STAND, (CX, CY, PZ), 0, 1))); anchor('man', A1['m']['head'])
box(3.66, 4.10, -.02, .42, 0, .27, white, .012); cat('sit_tilt', (3.88, .20, .27), -20, .45)
def lamp(x, col, group):
    """Маленький латунный маяк: цветное стекло между двумя тарелками."""
    br = metal('#E0A545', .2); at = (x, LY, 0)
    lathe([(.001, 0), (.135, 0), (.14, .008), (.14, .022), (.125, .034), (.07, .05), (.035, .08), (.030, .15), (.05, .19), (.105, .215), (.105, .235), (.001, .235)], at, br, 96)
    lathe([(.001, .46), (.108, .46), (.108, .478), (.085, .50), (.045, .53), (.03, .555), (.022, .575), (.028, .592), (.018, .612), (.001, .618)], at, br, 96)
    rib = [(.080 + .008 * abs(math.sin(z * math.pi * 9)), .235 + .225 * z) for z in np.linspace(0, 1, 90)]; o = lathe(rib, at, emit(col, .8, .42), 96, 3.2, group=group)
def bulb(x, col, power, group):
    """Точечный источник за шторками: ровно светит на стену, вниз и назад почти не светит."""
    o = point((x, LY, LZ), power, col, .011, group); o.data.use_nodes = True; nt = o.data.node_tree; e = nt.nodes['Emission']; s = _nn(nt, 'SeparateXYZ'); g = _nn(nt, 'NewGeometry'); nt.links.new(g.outputs['Incoming'], s.inputs[0])
    def mr(src, a, b, c, d):
        r = _nn(nt, 'MapRange'); r.interpolation_type = 'SMOOTHSTEP'; nt.links.new(src, r.inputs[0])
        for i, v in enumerate((a, b, c, d)): r.inputs[i + 1].default_value = v
        return r.outputs[0]
    def op(kind, a, b):
        m = _nn(nt, 'Math'); m.operation = kind
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): m.inputs[i].default_value = v
            else: nt.links.new(v, m.inputs[i])
        return m.outputs[0]
    fwd = op('MULTIPLY', op('POWER', op('MAXIMUM', s.outputs[1], .30), -1.7), mr(s.outputs[1], .02, .55, 0, 1)); dn = mr(s.outputs[2], -.34, -.02, .10, 1)
    nt.links.new(op('MULTIPLY', fwd, dn), e.inputs[1]); return o
def _nn(nt, t): return nt.nodes.new('ShaderNode' + t)
LX = {'r': CX - DX, 'g': CX, 'b': CX + DX}; COL = {'r': '#FF2A2A', 'g': '#22E05A', 'b': '#2A50FF'}; PW = {'r': 200, 'g': 254, 'b': 188}
body = []
for g in 'rgb': body += news(lamp, LX[g], COL[g], g)
glow = {g: point((LX[g], LY, .42), 5, COL[g], .06, g) for g in 'rgb'}
L = {g: bulb(LX[g], COL[g], PW[g], g) for g in 'rgb'}

# ================= тени =================
C = {'b': news(c_type, (CX + .40, CY, 0), 1.06), 'g': news(c_look, (CX + .01, CY, PZ), .955), 'r': news(c_carry, (CX - .02, CY, 0), 1.04)}
def tcast(g, ox, oy):
    """Невидимые буквы: тень слова от лампы g ложится на стену со сдвигом (ox, oy) пикселей."""
    yc = TY + .1; a = Vector((LX[g], LY, LZ)); k = (yc - LY) / (WY - LY); q0 = Vector(at_px(TB[0] + ox, TB[3] + oy, WY)); q1 = Vector(at_px(TB[2] + ox, TB[1] + oy, WY)); A = a + (q0 - a) * k; B = a + (q1 - a) * k
    P0 = px(*A); P1 = px(*B); return title(P0[0], P1[1], P1[0], P0[1], yc, .004, grey)
for g, ox, oy in (('b', -24, -5), ('g', -4, -21), ('r', 16, -9)): C[g].append(tcast(g, ox, oy))
allc = [o for v in C.values() for o in v]
for o in allc:
    for a in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter'): setattr(o, 'visible_' + a, False)
def noblock(light, objs):
    """Эти предметы не отбрасывают тень от этого источника."""
    c = bpy.data.collections.new('x'); [c.objects.link(o) for o in objs]; light.light_linking.blocker_collection = c
    for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'
def only(light, objs, state='INCLUDE'):
    c = bpy.data.collections.new('y'); [c.objects.link(o) for o in objs]; light.light_linking.receiver_collection = c
    for q in c.collection_objects: q.light_linking.link_state = state
for g in 'rgb':                                        # манекен освещён отдельно: иначе на него легла бы тень его же невидимого двойника
    only(L[g], man, 'EXCLUDE'); m2 = bulb(LX[g] + (LX[g] - CX) * 2.0, COL[g], PW[g] * (.5 if g == 'g' else .62), g); m2.location.z = .9; only(m2, man); noblock(m2, allc + body)
for g in 'rgb': noblock(L[g], man + body + [letters] + [o for h in 'rgb' if h != g for o in C[h]])
top = area((-1, -5.5, 7.5), (0, 1.5, 1.5), 6, 45, '#C4D2F0', 'amb'); noblock(top, allc)
lt = area((-3.5, -4, 3), (letters.location.x - 5, TY, 5.5), 1.5, 90, '#FFF6EA', 'amb'); rc = bpy.data.collections.new('rc'); rc.objects.link(letters); lt.light_linking.receiver_collection = rc; noblock(lt, allc)
for o in door + list(glow.values()): noblock(o, allc + body)
for o in glow.values(): only(o, man, 'EXCLUDE')
def shadow_px(p, g):
    a = Vector((LX[g], LY, LZ)); q = a + (Vector(p) - a) * (WY - LY) / (p[1] - LY); return q
for n, g, A in (('sh1', 'b', A1), ('sh2', 'g', A2), ('sh3', 'r', A3)): anchor(n, shadow_px(A['head'], g)); print(n, R.anchors[n])
R.meta['text'] = [[96, 262, 580, 650]]
render(grade=dict(auto=.38, contrast=1.15, sat=1.4, bloom=.05))
