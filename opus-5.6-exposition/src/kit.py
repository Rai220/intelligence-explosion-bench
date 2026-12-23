"""
МАСТЕРСКАЯ МУЗЕЯ. Всё рисуется кодом: ни одной готовой модели, текстуры или картинки.

Координаты: метры, X вправо, Y вглубь (от зрителя), Z вверх. Камера всегда смотрит строго по +Y и не наклоняется
(вертикали остаются вертикалями, как у павильонной камеры со сдвигом), если явно не вызвать look().
Экран: сцена 1600x900 условных пикселей, начало в левом верхнем углу. Кадр рендерится с запасом: x от -40 до 1640, y от -90 до 990.
Проекция: X = vp.x + f*(x-eye.x)/(y-eye.y),  Y = vp.y - f*(z-eye.z)/(y-eye.y).
"""
import bpy, bmesh, math, json, os, sys, time
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); LIB = os.path.join(HERE, 'lib')
Q = os.environ.get('Q', 'preview')
SCALE, SPP, THR = {'tiny': (.2, 24, .08), 'preview': (.4, 40, .06), 'mid': (.8, 40, .05), 'final': (1.5, 64, .03)}[Q]
SPP = int(os.environ.get('SPP', SPP)); THREADS = int(os.environ.get('THREADS', 5))
W, H, OX, OY = 1600, 900, 40, 90
TAU = math.tau
def hexc(c):
    if not isinstance(c, str): return tuple(c)[:3]
    c = c.lstrip('#'); v = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v)

class R: pass                     # состояние сцены
def start(name, f=1100, eye=(0, -10, 1.6), vp=(800, 520), groups=('amb', 'key'), bounces=8, clamp=6, exposure=0, fog=False):
    """Новый зал. groups — группы света (до 4), их яркость потом меняется в реальном времени в браузере."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = R.sc = bpy.context.scene; R.name = name; R.f = f; R.eye = Vector(eye); R.vp = vp; R.groups = list(groups); R.anchors = {}; R.meta = {}; R.mats = {}; R.n = 0; R.fogs = []; R.t0 = time.time(); R.rot = None
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = THR; c.adaptive_min_samples = 12
    c.use_denoising = False; c.max_bounces = R.bounces = bounces; c.diffuse_bounces = min(6, bounces); c.glossy_bounces = 6; c.transmission_bounces = 10; c.transparent_max_bounces = 16; c.volume_bounces = 1 if fog else 0
    c.sample_clamp_indirect = clamp; c.sample_clamp_direct = 0; c.blur_glossy = .5; c.caustics_reflective = True; c.caustics_refractive = True; c.use_light_tree = True
    c.volume_step_rate = 1; c.volume_max_steps = 256; c.seed = 7
    sc.render.threads_mode = 'FIXED'; sc.render.threads = THREADS; sc.render.use_persistent_data = False
    sc.render.resolution_x = int((W + 2 * OX) * SCALE); sc.render.resolution_y = int((H + 2 * OY) * SCALE); sc.render.resolution_percentage = 100
    cam = bpy.data.cameras.new('cam'); ob = bpy.data.objects.new('cam', cam); sc.collection.objects.link(ob); sc.camera = ob; R.cam = ob
    PW, PH = W + 2 * OX, H + 2 * OY
    cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.lens = f * 36 / PW; cam.clip_start = .02; cam.clip_end = 1e6
    cam.shift_x = .5 - (vp[0] + OX) / PW; cam.shift_y = ((vp[1] + OY) - PH / 2) / PW
    ob.location = eye; ob.rotation_euler = (math.pi / 2, 0, 0)
    vl = R.vl = sc.view_layers[0]
    for g in R.groups: vl.lightgroups.add(name=g)
    w = R.world = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0; w.lightgroup = R.groups[0]
    return R
def look(target, roll=0):
    """Наклонить камеру (для видов сверху и трёхчетвертных). Проекция px() тоже учтёт поворот."""
    d = (Vector(target) - R.eye).normalized(); q = d.to_track_quat('-Z', 'Y'); R.cam.rotation_euler = q.to_euler(); R.rot = q.to_matrix()
def dof(focus_y, fstop=2.8):
    c = R.cam.data; c.dof.use_dof = True; c.dof.focus_distance = focus_y - R.eye.y if R.rot is None else focus_y; c.dof.aperture_fstop = fstop
def camspace(p):
    v = Vector(p) - R.eye
    if R.rot is None: return (v.x, v.z, v.y)
    q = R.rot.transposed() @ v; return (q.x, q.y, -q.z)
def px(x, y, z):
    """Точка мира -> экран (x, y в пикселях сцены 1600x900, глубина)."""
    a, b, d = camspace((x, y, z)); return (R.vp[0] + R.f * a / d, R.vp[1] - R.f * b / d, d)
def at_px(X, Y, y):
    """Экран -> точка мира на вертикальной плоскости глубины y (только для ненаклонённой камеры)."""
    d = y - R.eye.y; return (R.eye.x + (X - R.vp[0]) * d / R.f, y, R.eye.z - (Y - R.vp[1]) * d / R.f)
def anchor(name, p, **kw):
    """Запомнить экранную точку для подписей и эффектов в браузере."""
    X, Y, d = px(*p); R.anchors[name] = dict(x=round(X, 2), y=round(Y, 2), z=round(d, 4), **kw)

# ================= материалы =================
def _mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; return m, nt, nt.nodes['Principled BSDF']
def _n(nt, t, **kw):
    n = nt.nodes.new('ShaderNode' + t)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def _coords(nt, kind='Object'): return _n(nt, 'TexCoord').outputs[kind]
def _noise(nt, scale, detail=4, rough=.55, vec=None, dist=0, dim='3D'):
    n = _n(nt, 'TexNoise', noise_dimensions=dim); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; n.inputs['Distortion'].default_value = dist
    nt.links.new(vec or _coords(nt), n.inputs['Vector']); return n.outputs['Fac']
def _bump(nt, b, layers):
    """layers: [(scale, detail, strength_m)] — рельеф в метрах"""
    prev = None
    for sc_, det, dist in layers:
        n = _noise(nt, sc_, det); bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = dist; nt.links.new(n, bp.inputs['Height'])
        if prev: nt.links.new(prev, bp.inputs['Normal'])
        prev = bp.outputs['Normal']
    nt.links.new(prev, b.inputs['Normal'])
def _vary(nt, b, color, amt, scale=.7, detail=5):
    c = hexc(color); n = _noise(nt, scale, detail, .6); r = _n(nt, 'MapRange'); nt.links.new(n, r.inputs['Value']); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = 1 - amt; r.inputs['To Max'].default_value = 1 + amt
    v = _n(nt, 'VectorMath', operation='SCALE'); v.inputs[0].default_value = c; nt.links.new(r.outputs[0], v.inputs['Scale']); nt.links.new(v.outputs[0], b.inputs['Base Color'])
def cache(fn):
    def g(*a, **k):
        key = fn.__name__ + repr(a) + repr(sorted(k.items()))
        if key not in R.mats: R.mats[key] = fn(*a, **k)
        return R.mats[key]
    g.__doc__ = fn.__doc__; g.__name__ = fn.__name__; return g
@cache
def plaster(color, rough=.9, vary=.07, bump=1):
    """Матовая венецианская штукатурка: стены, своды, объёмы. Главный материал музея."""
    m, nt, b = _mat('plaster'); _vary(nt, b, color, vary); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .25
    _bump(nt, b, [(1.6, 3, .006 * bump), (26, 5, .0012 * bump), (170, 2, .0003 * bump)]); return m
@cache
def stone(color, rough=.45, vary=.12, bump=1, stretch=6):
    """Травертин: слоистый камень с горизонтальными прожилками."""
    m, nt, b = _mat('stone'); mp = _n(nt, 'Mapping'); mp.inputs['Scale'].default_value = (1, 1, stretch); nt.links.new(_coords(nt), mp.inputs['Vector'])
    c = hexc(color); n = _noise(nt, 1.5, 9, .62, mp.outputs[0], .35); r = _n(nt, 'MapRange'); nt.links.new(n, r.inputs['Value']); r.inputs['From Min'].default_value = .28; r.inputs['From Max'].default_value = .72; r.inputs['To Min'].default_value = 1 - vary * 1.5; r.inputs['To Max'].default_value = 1 + vary
    v = _n(nt, 'VectorMath', operation='SCALE'); v.inputs[0].default_value = c; nt.links.new(r.outputs[0], v.inputs['Scale']); nt.links.new(v.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; n2 = _noise(nt, 14, 6, .6, mp.outputs[0]); bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = .002 * bump; nt.links.new(n2, bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
@cache
def polished(color, rough=.12, vary=.05, wave=.0006, tile=0, grout=.012, spec=.5):
    """Полированный пол с мягким отражением. tile>0 — плиты такого размера в метрах с тонким швом."""
    m, nt, b = _mat('polished'); _vary(nt, b, color, vary, .5, 6); b.inputs['Specular IOR Level'].default_value = spec
    n = _noise(nt, 1.1, 5, .6); r = _n(nt, 'MapRange'); nt.links.new(n, r.inputs['Value']); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = rough * .65; r.inputs['To Max'].default_value = rough * 1.5; nt.links.new(r.outputs[0], b.inputs['Roughness'])
    h = _noise(nt, .9, 2); bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = wave * 6; nt.links.new(h, bp.inputs['Height']); last = bp.outputs[0]
    if tile:
        br = _n(nt, 'TexBrick'); br.offset = 0; br.squash = 1; br.inputs['Scale'].default_value = 1 / tile; br.inputs['Mortar Size'].default_value = grout / tile / 2; br.inputs['Mortar Smooth'].default_value = .3; br.inputs['Brick Width'].default_value = 1; br.inputs['Row Height'].default_value = 1
        nt.links.new(_coords(nt), br.inputs['Vector']); b2 = _n(nt, 'Bump', invert=True); b2.inputs['Strength'].default_value = 1; b2.inputs['Distance'].default_value = .004; nt.links.new(br.outputs['Fac'], b2.inputs['Height']); nt.links.new(last, b2.inputs['Normal']); last = b2.outputs[0]
        src = b.inputs['Base Color'].links[0].from_socket; mx = _n(nt, 'Mix', data_type='RGBA'); nt.links.new(br.outputs['Fac'], mx.inputs[0]); nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (*[v * .45 for v in hexc(color)], 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    nt.links.new(last, b.inputs['Normal']); return m
@cache
def metal(color='#E0A545', rough=.22, bump=0):
    """Латунь '#E0A545', золото '#F2BE5C', медь '#D98A62', сталь '#C8CCD2'."""
    m, nt, b = _mat('metal'); b.inputs['Base Color'].default_value = (*hexc(color), 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = rough
    if bump: _bump(nt, b, [(9, 4, .002 * bump)])
    return m
@cache
def ceramic(color='#F4F1EA', rough=.18, coat=1.0):
    """Глазурованный фарфор."""
    m, nt, b = _mat('ceramic'); b.inputs['Base Color'].default_value = (*hexc(color), 1); b.inputs['Roughness'].default_value = .5; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = rough * .4; return m
@cache
def glass(tint='#FFFFFF', rough=0, ior=1.46, thin=False, density=0):
    """Стекло. Тени сделаны прозрачными, чтобы свет проходил. density>0 — окраска в толще (на метр)."""
    m, nt, b = _mat('glass'); nt.nodes.remove(b); o = nt.nodes['Material Output']; g = _n(nt, 'BsdfGlass'); g.inputs['Color'].default_value = (*hexc(tint), 1) if not density else (1, 1, 1, 1); g.inputs['Roughness'].default_value = rough; g.inputs['IOR'].default_value = ior
    t = _n(nt, 'BsdfTransparent'); c = hexc(tint); t.inputs['Color'].default_value = (*[.25 + .75 * x for x in c], 1); lp = _n(nt, 'LightPath'); mx = _n(nt, 'MixShader'); mth = _n(nt, 'Math', operation='MAXIMUM'); nt.links.new(lp.outputs['Is Shadow Ray'], mth.inputs[0]); nt.links.new(lp.outputs['Is Diffuse Ray'], mth.inputs[1])
    nt.links.new(mth.outputs[0], mx.inputs[0]); nt.links.new(g.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    if density: a = _n(nt, 'VolumeAbsorption'); a.inputs['Color'].default_value = (*c, 1); a.inputs['Density'].default_value = density; nt.links.new(a.outputs[0], o.inputs['Volume'])
    return m
@cache
def water(color='#04090D', ripple=.5, scale=1.0, rough=.02):
    """Тёмная неподвижная вода-зеркало (бассейн, море ночью). ripple — сила ряби. Поверхность помечайте mask='water'."""
    m, nt, b = _mat('water'); b.inputs['Base Color'].default_value = (*hexc(color), 1); b.inputs['Roughness'].default_value = rough; b.inputs['IOR'].default_value = 1.33; b.inputs['Specular IOR Level'].default_value = .6
    mp = _n(nt, 'Mapping'); mp.inputs['Scale'].default_value = (.55, 1.5, 1); nt.links.new(_coords(nt), mp.inputs['Vector']); prev = None
    for s, d in ((1.1 * scale, .010), (4.2 * scale, .0022), (13 * scale, .0006)):
        n = _noise(nt, s, 2, .5, mp.outputs[0], .4); bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = d * ripple / scale; nt.links.new(n, bp.inputs['Height'])
        if prev: nt.links.new(prev, bp.inputs['Normal'])
        prev = bp.outputs[0]
    nt.links.new(prev, b.inputs['Normal']); return m
@cache
def pool(shallow='#8FE3DE', deep='#0E8F9E', ripple=.7, scale=1.0):
    """Дневная бирюзовая вода: непрозрачная имитация с каустикой на дне, блеском и цветом по Френелю."""
    m, nt, b = _mat('pool'); co = _coords(nt); w1 = _noise(nt, .35 * scale, 3, .5); mx = _n(nt, 'Mix', data_type='RGBA'); nt.links.new(w1, mx.inputs[0]); mx.inputs[6].default_value = (*hexc(shallow), 1); mx.inputs[7].default_value = (*hexc(deep), 1)
    wn = _n(nt, 'TexNoise'); wn.inputs['Scale'].default_value = 1.3 * scale; nt.links.new(co, wn.inputs['Vector']); add = _n(nt, 'Vector' + 'Math', operation='MULTIPLY_ADD'); nt.links.new(wn.outputs['Color'], add.inputs[0]); add.inputs[1].default_value = (.7, .7, .7); nt.links.new(co, add.inputs[2])
    vo = _n(nt, 'TexVoronoi', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = 2.1 * scale; vo.inputs['Smoothness'].default_value = .35; nt.links.new(add.outputs[0], vo.inputs['Vector']); pw = _n(nt, 'Math', operation='POWER'); nt.links.new(vo.outputs['Distance'], pw.inputs[0]); pw.inputs[1].default_value = 3.2
    ml = _n(nt, 'Math', operation='MULTIPLY_ADD'); nt.links.new(pw.outputs[0], ml.inputs[0]); ml.inputs[1].default_value = 2.6; ml.inputs[2].default_value = .78; sc_ = _n(nt, 'VectorMath', operation='SCALE'); nt.links.new(mx.outputs[2], sc_.inputs[0]); nt.links.new(ml.outputs[0], sc_.inputs['Scale']); nt.links.new(sc_.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .03; b.inputs['IOR'].default_value = 1.33; prev = None
    for s, d in ((1.2 * scale, .012), (4.5 * scale, .003)):
        n = _noise(nt, s, 2, .5, None, .5); bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = d * ripple / scale; nt.links.new(n, bp.inputs['Height'])
        if prev: nt.links.new(prev, bp.inputs['Normal'])
        prev = bp.outputs[0]
    nt.links.new(prev, b.inputs['Normal']); return m
@cache
def wax(color='#F3E3C3', sss=.05):
    """Воск: светится изнутри рядом с огнём."""
    m, nt, b = _mat('wax'); b.inputs['Base Color'].default_value = (*hexc(color), 1); b.inputs['Subsurface Weight'].default_value = .9; b.inputs['Subsurface Radius'].default_value = (1, .45, .2); b.inputs['Subsurface Scale'].default_value = sss; b.inputs['Roughness'].default_value = .42; b.inputs['Coat Weight'].default_value = .15; _bump(nt, b, [(5, 3, .004)]); return m
@cache
def paper(color='#F6EFE2', through=.45):
    """Бумага: матовая и просвечивает. Из бумаги сделано всё, что является вымыслом."""
    m, nt, b = _mat('paper'); nt.nodes.remove(b); o = nt.nodes['Material Output']; c = (*hexc(color), 1); d = _n(nt, 'BsdfDiffuse'); t = _n(nt, 'BsdfTranslucent'); d.inputs['Color'].default_value = c; t.inputs['Color'].default_value = c; mx = _n(nt, 'MixShader'); mx.inputs[0].default_value = through; nt.links.new(d.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs['Surface'])
    n = _noise(nt, 90, 5, .7); bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = .0006; nt.links.new(n, bp.inputs['Height']); nt.links.new(bp.outputs[0], d.inputs['Normal']); return m
@cache
def velvet(color, rough=.9):
    m, nt, b = _mat('velvet'); b.inputs['Base Color'].default_value = (*hexc(color), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = .8; b.inputs['Sheen Roughness'].default_value = .4; b.inputs['Specular IOR Level'].default_value = .1; return m
@cache
def wood(color='#C89A63', rough=.42, scale=1):
    m, nt, b = _mat('wood'); mp = _n(nt, 'Mapping'); mp.inputs['Scale'].default_value = (14 * scale, 14 * scale, 1.2 * scale); nt.links.new(_coords(nt), mp.inputs['Vector']); n = _noise(nt, 1.6, 6, .6, mp.outputs[0], 1.2); r = _n(nt, 'MapRange'); nt.links.new(n, r.inputs['Value']); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = .72; r.inputs['To Max'].default_value = 1.12
    v = _n(nt, 'VectorMath', operation='SCALE'); v.inputs[0].default_value = hexc(color); nt.links.new(r.outputs[0], v.inputs['Scale']); nt.links.new(v.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .2; return m
@cache
def emit(color, strength, camera=None):
    """Светящаяся поверхность. camera — яркость, видимая камере, если нужна другая, чем для освещения."""
    m, nt, b = _mat('emit'); nt.nodes.remove(b); o = nt.nodes['Material Output']; e = _n(nt, 'Emission'); e.inputs[0].default_value = (*hexc(color), 1); e.inputs[1].default_value = strength
    if camera is not None:
        lp = _n(nt, 'LightPath'); mx = _n(nt, 'Mix'); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); mx.inputs[2].default_value = strength; mx.inputs[3].default_value = camera; nt.links.new(mx.outputs[0], e.inputs[1])
    nt.links.new(e.outputs[0], o.inputs[0]); return m
@cache
def flat(color, rough=.8, spec=.3):
    m, nt, b = _mat('flat'); b.inputs['Base Color'].default_value = (*hexc(color), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec; return m
@cache
def sand(color='#E6C79C', scale=1, ripple=1):
    """Песок или соль с мелкой рябью барханов."""
    m, nt, b = _mat('sand'); _vary(nt, b, color, .06, .3); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15
    wv = _n(nt, 'TexWave', wave_type='BANDS', bands_direction='Y'); wv.inputs['Scale'].default_value = 1.4 * scale; wv.inputs['Distortion'].default_value = 5; wv.inputs['Detail'].default_value = 3; wv.inputs['Detail Scale'].default_value = .8; nt.links.new(_coords(nt), wv.inputs['Vector']); b1 = _n(nt, 'Bump'); b1.inputs['Strength'].default_value = 1; b1.inputs['Distance'].default_value = .02 * ripple / scale; nt.links.new(wv.outputs['Fac'], b1.inputs['Height'])
    n = _noise(nt, 240 * scale, 2); b2 = _n(nt, 'Bump'); b2.inputs['Strength'].default_value = 1; b2.inputs['Distance'].default_value = .0008; nt.links.new(n, b2.inputs['Height']); nt.links.new(b1.outputs[0], b2.inputs['Normal']); nt.links.new(b2.outputs[0], b.inputs['Normal']); return m

# ================= геометрия =================
MASK = {'water': 1, 'portal': 2, 'cat': 3, 'exhibit': 4, 'sky': 5, 'glow': 6}
def _finish(o, mat=None, mask=None, group=None, smooth=.6, hide_shadow=False, hide_camera=False):
    if o.name not in R.sc.collection.objects: R.sc.collection.objects.link(o)
    if mat: o.data.materials.clear(); o.data.materials.append(mat)
    if mask: o.pass_index = MASK[mask]
    if group: o.lightgroup = group
    if smooth and o.type == 'MESH': o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=smooth)
    if hide_shadow: o.visible_shadow = False
    if hide_camera: o.visible_camera = False
    return o
def _curve2mesh(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); n = bpy.data.objects.new(o.name, me); n.matrix_world = o.matrix_world.copy(); cu = o.data; bpy.data.objects.remove(o); (bpy.data.curves.remove(cu) if cu.name in bpy.data.curves else None); return n
AX = {'y': Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))), 'z': Matrix.Identity(3), 'x': Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))}
def prism(outer, holes=(), depth=.3, axis='y', at=(0, 0, 0), bevel=.012, mat=None, **kw):
    """Вытянутый плоский профиль: стены с арками, полы с отверстиями, лестницы, что угодно.
    outer, holes — списки точек (a, b). axis='y': профиль в плоскости XZ, толщина вдоль Y (центр в at.y).
    axis='z': профиль XY, толщина вдоль Z. axis='x': профиль YZ, толщина вдоль X. bevel — фаска, она ловит свет."""
    cu = bpy.data.curves.new('prism', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    outs = outer if outer and isinstance(outer[0][0], (list, tuple)) else [outer]
    for poly in list(outs) + list(holes):
        s = cu.splines.new('POLY'); s.points.add(len(poly) - 1); s.use_cyclic_u = True
        for q, p in zip(s.points, poly): q.co = (p[0], p[1], 0, 1)
    cu.extrude = max(.0001, depth / 2 - bevel); cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.offset = -bevel
    o = bpy.data.objects.new('prism', cu); R.sc.collection.objects.link(o); bpy.context.view_layer.update(); o = _curve2mesh(o)
    o.matrix_world = Matrix.Translation(at) @ AX[axis].to_4x4(); return _finish(o, mat, **kw)
def rectp(x0, z0, x1, z1): return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def archp(cx, w, h, z0=0, n=48, rise=None):
    """Контур арки: ширина w, полная высота h, верх — полуокружность (или эллипс высотой rise)."""
    r = w / 2; ry = r if rise is None else rise; zc = z0 + h - ry
    return [(cx - r, z0), (cx + r, z0)] + [(cx + r * math.cos(a), zc + ry * math.sin(a)) for a in np.linspace(0, math.pi, n)]
def circp(cx, cz, r, n=128, a0=0): return [(cx + r * math.cos(a0 + TAU * i / n), cz + r * math.sin(a0 + TAU * i / n)) for i in range(n)]
def wall(x0, x1, z0, z1, y, thick=.4, openings=(), mat=None, bevel=.012, **kw):
    """Фронтальная стена. openings — контуры отверстий (archp, circp, rectp). y — передняя грань, стена уходит вглубь."""
    ops = []; outer = rectp(x0, z0, x1, z1)
    for o in openings:                       # арка от пола вырезается так, чтобы низ был открыт
        ops.append([(a, b if b > z0 + 1e-4 else z0 + .0005) for a, b in o])
    return prism(outer, ops, thick, 'y', (0, y + thick / 2, 0), bevel, mat, **kw)
def box(x0, x1, y0, y1, z0, z1, mat=None, bevel=.01, **kw):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = bpy.data.meshes.new('box')
    for v in bm.verts: v.co = ((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0))
    if bevel: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=min(bevel, .3 * min(x1 - x0, y1 - y0, z1 - z0)), segments=3, profile=.5, affect='EDGES')
    bm.to_mesh(me); bm.free(); return _finish(bpy.data.objects.new('box', me), mat, **kw)
def mesh(verts, faces, mat=None, smooth=.6, **kw):
    me = bpy.data.meshes.new('mesh'); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(map(int, f)) for f in faces]); me.update(); return _finish(bpy.data.objects.new('mesh', me), mat, smooth=smooth, **kw)
def mesh_np(V, F, mat=None, smooth=3.2, **kw):
    """Быстрая сетка из numpy: V (n,3), F (m,3|4)."""
    me = bpy.data.meshes.new('meshnp'); k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, 'f4').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', np.asarray(F, 'i4').ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype='i4')); me.polygons.foreach_set('loop_total', np.full(len(F), k, 'i4')); me.update(calc_edges=True); me.validate(); return _finish(bpy.data.objects.new('meshnp', me), mat, smooth=smooth, **kw)
def grid(fn, x0, x1, y0, y1, nx, ny, mat=None, **kw):
    """Рельеф: fn(X, Y) -> Z (numpy)."""
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = fn(X, Y); V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel(); return mesh_np(V, np.stack([i, i + 1, i + nx + 1, i + nx], 1), mat, **kw)
def lathe(profile, at=(0, 0, 0), mat=None, seg=128, smooth=.6, a0=0, a1=TAU, **kw):
    """Тело вращения вокруг вертикали: profile = [(r, z), ...] снизу вверх."""
    P = np.array(profile, float); full = abs(a1 - a0 - TAU) < 1e-6; n = seg if full else seg + 1; A = np.linspace(a0, a1, seg + 1)[:n]
    V = np.stack([(P[:, 0][:, None] * np.cos(A)).ravel() + at[0], (P[:, 0][:, None] * np.sin(A)).ravel() + at[1], np.repeat(P[:, 1], n) + at[2]], 1); F = []
    for i in range(len(P) - 1):
        for j in range(seg): k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
    o = mesh_np(V, np.array(F), mat, smooth, **kw); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=smooth); return o
def sphere(at, r, mat=None, seg=96, squash=1, **kw):
    n = seg // 2; return lathe([(max(1e-5, r * math.sin(math.pi * i / n)), -r * squash * math.cos(math.pi * i / n)) for i in range(n + 1)], at, mat, seg, 3.2, **kw)
def cyl(at, r, h, mat=None, seg=96, bevel=.01, r2=None, **kw):
    r2 = r if r2 is None else r2; b = min(bevel, r * .4, h * .4); return lathe([(1e-5, 0), (r - b, 0), (r - b * .3, b * .3), (r, b), (r2, h - b), (r2 - b * .3, h - b * .3), (r2 - b, h), (1e-5, h)], at, mat, seg, **kw)
def tube(pts, r, mat=None, cyclic=False, res=8, radii=None, **kw):
    """Проволока, труба, перила: точки в мире и радиус."""
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyclic
    for i, (q, p) in enumerate(zip(s.points, pts)): q.co = (*p, 1); q.radius = radii[i] if radii is not None else 1
    cu.bevel_depth = r; cu.bevel_resolution = res; cu.use_fill_caps = True; o = bpy.data.objects.new('tube', cu); R.sc.collection.objects.link(o); bpy.context.view_layer.update(); return _finish(_curve2mesh(o), mat, smooth=3.2 if len(pts) > 2 else .8, **kw)
def text(s, h, at, depth=.3, mat=None, align='CENTER', track=1.0, bevel=.012, lying=False, line=1.12, **kw):
    """Объёмные буквы нашим шрифтом «Зал» (только прописные, цифры и × % ÷ ½ « » — / : . ,). h — высота буквы в метрах.
    at — точка на полу: низ букв, передняя грань. lying=True — буквы лежат на полу."""
    fp = os.path.join(LIB, 'zal.ttf'); font = next((x for x in bpy.data.fonts if x.filepath == fp), None) or bpy.data.fonts.load(fp)
    cu = bpy.data.curves.new('text', 'FONT'); cu.body = s; cu.font = font; cu.size = 1; cu.align_x = align; cu.space_character = track; cu.space_line = line; cu.extrude = max(1e-4, (depth / 2 - bevel) / 1); cu.bevel_depth = bevel; cu.bevel_resolution = 3; cu.offset = -bevel * .6; cu.resolution_u = 24
    o = bpy.data.objects.new('text', cu); R.sc.collection.objects.link(o); bpy.context.view_layer.update(); zs = [v.co.y for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices]; k0 = R.meta.setdefault('_cap', _cap(font)); cu.size = h / k0
    bpy.context.view_layer.update(); o = _curve2mesh(o)
    o.matrix_world = (Matrix.Translation((at[0], at[1] + depth / 2, at[2])) @ AX['y'].to_4x4()) if not lying else Matrix.Translation((at[0], at[1], at[2] + depth / 2)); return _finish(o, mat, **kw)
def _cap(font):
    cu = bpy.data.curves.new('cap', 'FONT'); cu.body = 'Н'; cu.font = font; cu.size = 1; o = bpy.data.objects.new('cap', cu); R.sc.collection.objects.link(o); bpy.context.view_layer.update(); h = max(v.co.y for v in o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh().vertices); bpy.data.objects.remove(o); return h
def place(o, at=(0, 0, 0), rot=(0, 0, 0), scale=1):
    """Сдвинуть, повернуть (радианы, XYZ), масштабировать готовый объект поверх его положения."""
    s = scale if isinstance(scale, (tuple, list)) else (scale,) * 3; o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y') @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((*s, 1)) @ o.matrix_world; return o
def instances(P, src, S=None, rotz=None, mask=None):
    """Много копий объекта src в точках P (n,3) через geometry nodes. S — масштабы (n,), rotz — повороты вокруг Z. До миллионов."""
    me = bpy.data.meshes.new('pts'); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, 'f4').ravel())
    if S is not None: a = me.attributes.new('s', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(S, 'f4'))
    if rotz is not None: a = me.attributes.new('rz', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(rotz, 'f4'))
    o = bpy.data.objects.new('inst', me); R.sc.collection.objects.link(o); src.location.z -= 0; ng = bpy.data.node_groups.new('gn', 'GeometryNodeTree'); ng.interface.new_socket('G', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('G', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = ng.nodes; L = ng.links
    i = N.new('NodeGroupInput'); u = N.new('NodeGroupOutput'); p = N.new('GeometryNodeInstanceOnPoints'); ob = N.new('GeometryNodeObjectInfo'); ob.inputs['Object'].default_value = src; ob.inputs['As Instance'].default_value = True; mp = N.new('GeometryNodeMeshToPoints'); L.new(i.outputs[0], mp.inputs[0]); L.new(mp.outputs[0], p.inputs['Points']); L.new(ob.outputs['Geometry'], p.inputs['Instance']); L.new(p.outputs[0], u.inputs[0])
    if S is not None: a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT'; a.inputs[0].default_value = 's'; L.new(a.outputs['Attribute'], p.inputs['Scale'])
    if rotz is not None: a = N.new('GeometryNodeInputNamedAttribute'); a.data_type = 'FLOAT'; a.inputs[0].default_value = 'rz'; c = N.new('ShaderNodeCombineXYZ'); L.new(a.outputs['Attribute'], c.inputs[2]); L.new(c.outputs[0], p.inputs['Rotation'])
    md = o.modifiers.new('gn', 'NODES'); md.node_group = ng; src.hide_render = True
    if mask: o.pass_index = MASK[mask]
    return o
def stairs(x0, x1, y0, n, tread, riser, z0=0, mat=None, bevel=.008, **kw):
    """Лестница вглубь: n ступеней, проступь tread, подступёнок riser."""
    p = [(y0, z0)]
    for i in range(n): p += [(y0 + i * tread, z0 + (i + 1) * riser), (y0 + (i + 1) * tread, z0 + (i + 1) * riser)]
    p.append((y0 + n * tread, z0)); return prism(p, (), x1 - x0, 'x', ((x0 + x1) / 2, 0, 0), bevel, mat, **kw)

# ================= свет =================
def _light(kind, at, group, color, power, name='l'):
    d = bpy.data.lights.new(name, kind); d.color = hexc(color); d.energy = power; o = bpy.data.objects.new(name, d); o.location = at; R.sc.collection.objects.link(o); o.lightgroup = group or R.groups[-1]; return o
def sun(direction, power=4, color='#FFE2B8', angle=.6, group=None):
    """Солнце или луна. direction — куда летит свет, например (1, .4, -1). angle — угловой размер в градусах (мягкость тени)."""
    o = _light('SUN', (0, 0, 0), group, color, power); o.data.angle = math.radians(angle); o.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler(); return o
def area(at, target, size, power, color='#FFFFFF', group=None, size_y=None, camera=False, spread=180, disk=False):
    o = _light('AREA', at, group, color, power); o.data.shape = ('ELLIPSE' if size_y else 'DISK') if disk else ('RECTANGLE' if size_y else 'SQUARE'); o.data.size = size
    if size_y: o.data.size_y = size_y
    o.data.spread = math.radians(spread); o.rotation_euler = (Vector(target) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = camera; return o
def point(at, power, color='#FFB366', r=.03, group=None, camera=False):
    o = _light('POINT', at, group, color, power); o.data.shadow_soft_size = r; o.visible_camera = camera; return o
def spot(at, target, power, color='#FFF0D8', angle=30, blend=.25, r=.05, group=None):
    o = _light('SPOT', at, group, color, power); o.data.spot_size = math.radians(angle); o.data.spot_blend = blend; o.data.shadow_soft_size = r; o.rotation_euler = (Vector(target) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); return o
def sky(stops, strength=1, group=None, stars=0):
    """Небо-градиент по высоте: stops = [(0, '#горизонт'), (.3, ...), (1, '#зенит')], 0 — горизонт, 1 — зенит. stars>0 — звёзды."""
    nt = R.world.node_tree; bg = nt.nodes['Background']; g = _n(nt, 'NewGeometry'); s = _n(nt, 'SeparateXYZ'); inc = _n(nt, 'TexCoord'); nt.links.new(inc.outputs['Generated'], s.inputs[0]); a = _n(nt, 'Math', operation='ARCSINE'); nt.links.new(s.outputs[2], a.inputs[0]); mr = _n(nt, 'MapRange'); nt.links.new(a.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = math.pi / 2
    r = _n(nt, 'ValToRGB'); nt.links.new(mr.outputs[0], r.inputs[0]); e = r.color_ramp.elements
    while len(e) > 1: e.remove(e[-1])
    e[0].position = stops[0][0]; e[0].color = (*hexc(stops[0][1]), 1)
    for p, c in stops[1:]: q = e.new(p); q.color = (*hexc(c), 1)
    r.color_ramp.interpolation = 'EASE'; out = r.outputs[0]
    if stars:
        v = _n(nt, 'TexVoronoi'); v.inputs['Scale'].default_value = 190; nt.links.new(inc.outputs['Generated'], v.inputs['Vector']); m = _n(nt, 'MapRange'); nt.links.new(v.outputs['Distance'], m.inputs[0]); m.inputs[1].default_value = .0; m.inputs[2].default_value = .075; m.inputs[3].default_value = 1; m.inputs[4].default_value = 0; p = _n(nt, 'Math', operation='POWER'); nt.links.new(v.outputs['Color'], p.inputs[0]) if 0 else None
        sx = _n(nt, 'SeparateColor'); nt.links.new(v.outputs['Color'], sx.inputs[0]); pw = _n(nt, 'Math', operation='POWER'); nt.links.new(sx.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 9; ml = _n(nt, 'Math', operation='MULTIPLY'); nt.links.new(m.outputs[0], ml.inputs[0]); nt.links.new(pw.outputs[0], ml.inputs[1]); m2 = _n(nt, 'Math', operation='MULTIPLY'); nt.links.new(ml.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = stars * 14
        ad = _n(nt, 'Mix', data_type='RGBA', blend_type='ADD'); ad.inputs[0].default_value = 1; nt.links.new(out, ad.inputs[6]); cb = _n(nt, 'CombineColor'); [nt.links.new(m2.outputs[0], cb.inputs[i]) for i in range(3)]; nt.links.new(cb.outputs[0], ad.inputs[7]); out = ad.outputs[2]
    nt.links.new(out, bg.inputs[0]); bg.inputs[1].default_value = strength
    if group: R.world.lightgroup = group
def ambient(color, strength=.3, group=None):
    bg = R.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (*hexc(color), 1); bg.inputs[1].default_value = strength
    if group: R.world.lightgroup = group
def fog(x0, x1, y0, y1, z0, z1, density=.02, color='#FFFFFF', aniso=.5):
    """Дымка в коробке: делает лучи видимыми. Зал нужно создать с fog=True. Рендер дольше в 2-3 раза."""
    m = bpy.data.materials.new('fog'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); v = _n(nt, 'VolumeScatter'); v.inputs['Color'].default_value = (*hexc(color), 1); v.inputs['Density'].default_value = density; v.inputs['Anisotropy'].default_value = aniso; nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume']); o = box(x0, x1, y0, y1, z0, z1, m, 0); R.fogs = getattr(R, 'fogs', []) + [o]; return o
def portal(cx, y, w, h, z0=0, color='#FFD9A0', glow=3, power=60, group=None, lamp=True, arch=True):
    """Светящийся проём в следующий зал: карта света в арке плюс лампа, которая бросает свет на пол навстречу зрителю.
    Проём в стене сделайте сами тем же контуром (archp(cx, w, h, z0)); карта ставится на глубину y (за стеной)."""
    P = archp(cx, w * 1.04, h * 1.02, z0 - .01) if arch else rectp(cx - w * .52, z0 - .01, cx + w * .52, z0 + h * 1.02); g = group or R.groups[-1]
    o = prism(P, (), .02, 'y', (0, y, 0), 0.0001, emit(color, glow), mask='portal', group=g)
    if lamp: area((cx, y - .05, z0 + h * .55), (cx, y - 3, z0), w * .9, power, color, g, h * .8)
    a, b, d = camspace((cx, y, z0)); R.meta['portal'] = dict(x=round(a, 4), y=round(b, 4), z=round(d, 4), w=w, h=h, arch=arch); return o

# ================= кот =================
def cat(pose, at, turn=0, size=.42, mat=None, eyes=None, group=None):
    """Музейный кот. pose: sit, loaf, walk, sleep, peek... (файлы lib/cat_*.npz). size — высота сидящего кота, м. turn — поворот в градусах (0 — мордой к зрителю).
    eyes — цвет светящихся глаз или None."""
    d = np.load(os.path.join(LIB, f'cat_{pose}.npz')); k = size; o = mesh_np(d['v'] * k, d['f'], mat or cat_black(), mask='cat'); T = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, 'Z'); o.matrix_world = T
    if 'eyes' in d and len(d['eyes']):
        for e in d['eyes']:
            s = sphere((0, 0, 0), float(e[3]) * k, emit(eyes, 2.2) if eyes else cat_eye(), 32, mask='cat'); s.matrix_world = T @ Matrix.Translation(Vector(e[:3].tolist()) * k)
            if group: s.lightgroup = group
    c = T @ Vector((d['center'] * k).tolist()); anchor('cat', c, r=round(R.f * size * .75 / max(.1, camspace(c)[2]), 1)); return o
@cache
def cat_black():
    m, nt, b = _mat('catb'); b.inputs['Base Color'].default_value = (.012, .012, .016, 1); b.inputs['Roughness'].default_value = .5; b.inputs['Sheen Weight'].default_value = .6; b.inputs['Sheen Roughness'].default_value = .35; b.inputs['Sheen Tint'].default_value = (.55, .6, .8, 1); return m
@cache
def cat_eye():
    m, nt, b = _mat('cate'); b.inputs['Base Color'].default_value = (.62, .78, .16, 1); b.inputs['Roughness'].default_value = .12; b.inputs['Coat Weight'].default_value = 1; return m

# ================= рендер =================
def _geo(out, variant):
    """Второй, быстрый проход без тумана: точные глубина, маски, нормали и альбедо для браузера."""
    sc = R.sc; vl = R.vl; c = sc.cycles; keep = (c.samples, c.use_adaptive_sampling, c.pixel_filter_type, c.filter_width)
    for o in R.fogs: o.hide_render = True
    c.samples = 4; c.use_adaptive_sampling = False; c.pixel_filter_type = 'BOX'; c.filter_width = .01; c.max_bounces = 0; c.transparent_max_bounces = 8; vl.use_pass_normal = True; vl.use_pass_diffuse_color = True; vl.cycles.denoising_store_passes = False
    nt = sc.node_tree; nt.nodes.clear(); rl = nt.nodes.new('CompositorNodeRLayers'); fo = nt.nodes.new('CompositorNodeOutputFile'); fo.format.file_format = 'OPEN_EXR_MULTILAYER'; fo.format.color_depth = '32'; fo.format.exr_codec = 'ZIP'; fo.base_path = os.path.join(out, f'{variant}_{Q}_geo_'); fo.layer_slots.clear()
    for n, k in (('depth', 'Depth'), ('index', 'IndexOB'), ('normal', 'Normal'), ('albedo', 'DiffCol')): fo.layer_slots.new(n); nt.links.new(rl.outputs[k], fo.inputs[-1])
    cp = nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'], cp.inputs[0]); bpy.ops.render.render(write_still=False); os.replace(os.path.join(out, f'{variant}_{Q}_geo_0001.exr'), os.path.join(out, f'{variant}_{Q}_geo.exr'))
    c.samples, c.use_adaptive_sampling, c.pixel_filter_type, c.filter_width = keep
    for o in R.fogs: o.hide_render = False
def render(variant='main', **meta):
    """Рендер в out/<зал>/<вариант>.exr + .json. Дальше работает post.py."""
    sc = R.sc; vl = R.vl; sc.cycles.max_bounces = R.bounces; vl.use_pass_z = True; vl.use_pass_object_index = True; vl.cycles.denoising_store_passes = True; out = os.path.join(HERE, 'out', R.name); os.makedirs(out, exist_ok=True)
    sc.use_nodes = True; nt = sc.node_tree; nt.nodes.clear(); rl = nt.nodes.new('CompositorNodeRLayers'); fo = nt.nodes.new('CompositorNodeOutputFile'); fo.format.file_format = 'OPEN_EXR_MULTILAYER'; fo.format.color_depth = '32'; fo.format.exr_codec = 'ZIP'; fo.base_path = os.path.join(out, f'{variant}_{Q}_'); fo.layer_slots.clear()
    def put(name, sock): fo.layer_slots.new(name); nt.links.new(sock, fo.inputs[-1])
    for g in R.groups:
        dn = nt.nodes.new('CompositorNodeDenoise'); dn.use_hdr = True; dn.prefilter = 'ACCURATE' if Q == 'final' else 'FAST'; nt.links.new(rl.outputs['Combined_' + g], dn.inputs['Image']); nt.links.new(rl.outputs['Denoising Normal'], dn.inputs['Normal']); nt.links.new(rl.outputs['Denoising Albedo'], dn.inputs['Albedo']); put(g, dn.outputs[0])
    put('depth', rl.outputs['Depth']); put('index', rl.outputs['IndexOB']); put('normal', rl.outputs['Denoising Normal']); put('albedo', rl.outputs['Denoising Albedo'])
    cp = nt.nodes.new('CompositorNodeComposite'); nt.links.new(rl.outputs['Image'], cp.inputs[0]); sc.render.filepath = '/tmp/none'; sc.frame_set(1)
    t = time.time(); bpy.ops.render.render(write_still=False); dt = time.time() - t
    src = os.path.join(out, f'{variant}_{Q}_0001.exr'); dst = os.path.join(out, f'{variant}_{Q}.exr'); os.replace(src, dst)
    if Q in ('mid', 'final'): _geo(out, variant)
    J = dict(hall=R.name, variant=variant, q=Q, f=R.f, vp=R.vp, eye=list(R.eye), groups=R.groups, anchors=R.anchors, scale=SCALE, render_s=round(dt, 1), **{k: v for k, v in R.meta.items() if k[0] != '_'}, **meta)
    json.dump(J, open(dst[:-4] + '.json', 'w'), ensure_ascii=False, indent=1); print(f'RENDER {R.name}/{variant} {Q} {sc.render.resolution_x}x{sc.render.resolution_y} spp={SPP}: build {t - R.t0:.1f}s render {dt:.1f}s', flush=True)
