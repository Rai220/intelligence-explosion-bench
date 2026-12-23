import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
from kit import _n, _noise, _mat, _curve2mesh
# Зал 15. EV 9. «100 000 лет»: белый солончак и лестница-логарифм, верх которой уходит в облако.
start('h15', f=1200, eye=(0, -16, 1.7), vp=(800, 650), groups=('amb', 'sun', 'door'), fog=True, clamp=8)
R.sc.cycles.volume_bounces = 10
z_ = lambda Y, y: 1.7 - (Y - 650) * (y + 16) / 1200; x_ = lambda X, y: (X - 800) * (y + 16) / 1200; y_ = lambda Y: 1.7 * 1200 / (Y - 650) - 16
def mth(nt, op, a, b=None, c=None):
    m = _n(nt, 'Math', operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): m.inputs[i].default_value = v
        else: nt.links.new(v, m.inputs[i])
    return m.outputs[0]
def ramp(nt, val, a, b, lo=0., hi=1.):
    r = _n(nt, 'MapRange', interpolation_type='SMOOTHSTEP'); nt.links.new(val, r.inputs[0]); r.inputs[1].default_value = a; r.inputs[2].default_value = b; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; return r.outputs[0]

# ---------- солончак: многоугольные валики соли, тонкая вода в низинах ----------
def vnoise(X, Y, seed):
    r = np.random.default_rng(seed); a = r.uniform(0, TAU, (256, 256)); xi, yi = np.floor(X).astype(int), np.floor(Y).astype(int); u, v = X - xi, Y - yi
    def g(i, j): t = a[(xi + i) & 255, (yi + j) & 255]; return np.cos(t) * (u - i) + np.sin(t) * (v - j)
    s, t = u * u * (3 - 2 * u), v * v * (3 - 2 * v); return ((g(0, 0) * (1 - s) + g(1, 0) * s) * (1 - t) + (g(0, 1) * (1 - s) + g(1, 1) * s) * t) * 1.5
def fbm(X, Y, seed, o=4, k=.5): return sum(k ** i * vnoise(X * 2 ** i, Y * 2 ** i, seed + i) for i in range(o))
def cells(X, Y, seed, j=.78):
    """расстояние до границы ячейки Вороного"""
    r = np.random.default_rng(seed); Px, Py = r.uniform(.5 - j / 2, .5 + j / 2, (2, 256, 256)); xi, yi = np.floor(X).astype(int), np.floor(Y).astype(int); P = []
    for i in (-2, -1, 0, 1, 2):
        for k in (-2, -1, 0, 1, 2): a, b = xi + i, yi + k; P.append((a + Px[a & 255, b & 255] - X, b + Py[a & 255, b & 255] - Y))
    D = np.array([p[0] ** 2 + p[1] ** 2 for p in P]); m = D.argmin(0); A = np.array(P); nx = np.take_along_axis(A[:, 0], m[None], 0)[0]; ny = np.take_along_axis(A[:, 1], m[None], 0)[0]; e = np.full(X.shape, 9.)
    for px_, py_ in P:
        dx, dy = px_ - nx, py_ - ny; L = np.hypot(dx, dy); q = np.where(L > 1e-6, ((px_ + nx) * dx + (py_ + ny) * dy) / 2 / np.maximum(L, 1e-6), 9); e = np.minimum(e, q)
    return e
PUD = [(4.2, -4.9, 4.2, 2.9, .030), (9.6, -2.2, 2.6, 2.2, .022), (-6.5, 9.5, 8, 2.4, .026), (8, 17, 12, 4, .030), (-16, 30, 16, 7, .03), (-3.6, -8.6, 1.6, 1.2, .012)]
def salt(X, Y):
    w = .07; a = X * .92 + w * fbm(X * 1.1, Y * 1.1, 3, 3) * 2; b = Y * .80 + w * fbm(X * 1.1 + 9, Y * 1.1, 4, 3) * 2; e = cells(a, b, 5); D = Y + 16; far = np.clip(1.2 - D / 90, .12, 1)
    k = .75 + .35 * np.clip(.5 + fbm(X * .35, Y * .35, 8, 3), 0, 1); r = np.exp(-(e / .034) ** 1.4) * (.8 + .5 * fbm(X * 7, Y * 7, 12, 3)) + .35 * np.exp(-(e / .16) ** 2); z = .026 * r * k * far
    z += .007 * fbm(X * .22, Y * .22, 20, 3) + .0035 * fbm(X * 3, Y * 3, 21, 4) * far - .002 + .012
    for cx, cy, sx, sy, d in PUD: z -= d * np.exp(-(((X - cx) / sx) ** 2 + ((Y - cy) / sy) ** 2) ** 1.5) * (1 + .5 * fbm(X * .5, Y * .5, 31, 3))
    return z
nx, ny = 1500, 1300; d = 3.2 * (520 / 3.2) ** (np.linspace(0, 1, ny)[:, None]); u = np.linspace(-.80, .80, nx)[None]; X, Y = u * d, np.repeat(d - 16, nx, 1); Z = salt(X, Y); i = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)[None]).ravel()
def salt_mat():
    m, nt, b = _mat('salt'); g = _n(nt, 'NewGeometry'); s = _n(nt, 'SeparateXYZ'); nt.links.new(g.outputs['Position'], s.inputs[0]); n = _noise(nt, .5, 6, .6); wet = ramp(nt, s.outputs[2], .001, .013); mx = _n(nt, 'Mix', data_type='RGBA'); nt.links.new(wet, mx.inputs[0]); mx.inputs[6].default_value = (*hexc('#C9CFD4'), 1); mx.inputs[7].default_value = (*hexc('#F4EEE8'), 1)
    v = _n(nt, 'VectorMath', operation='SCALE'); nt.links.new(mx.outputs[2], v.inputs[0]); nt.links.new(ramp(nt, n, .3, .7, .93, 1.02), v.inputs['Scale']); nt.links.new(v.outputs[0], b.inputs['Base Color']); nt.links.new(ramp(nt, s.outputs[2], .001, .010, .25, .8), b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .35
    bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = .7; bp.inputs['Distance'].default_value = .004; nt.links.new(_noise(nt, 38, 6, .65), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    # воздух: к горизонту соль растворяется в небе
    cd = _n(nt, 'CameraData'); f = mth(nt, 'SUBTRACT', 1, mth(nt, 'EXPONENT', mth(nt, 'MULTIPLY', cd.outputs['View Distance'], -1 / 210))); e = _n(nt, 'Emission'); e.inputs[0].default_value = (*hexc('#FBE9DC'), 1); e.inputs[1].default_value = 1.3; ms = _n(nt, 'MixShader'); nt.links.new(f, ms.inputs[0]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(e.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], nt.nodes['Material Output'].inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
mesh_np(np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), np.stack([i, i + 1, i + nx + 1, i + nx], 1), salt_mat(), group='amb')
def brine():
    m, nt, b = _mat('brine'); b.inputs['Base Color'].default_value = (*hexc('#B9CDD8'), 1); b.inputs['Roughness'].default_value = .015; b.inputs['IOR'].default_value = 1.33; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .01; mp = _n(nt, 'Mapping'); mp.inputs['Scale'].default_value = (.6, 1.6, 1); nt.links.new(_coord(nt), mp.inputs[0]); bp = _n(nt, 'Bump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = .0011; nt.links.new(_noise(nt, 1.6, 3, .5, mp.outputs[0], .3), bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal']); return m
_coord = lambda nt: _n(nt, 'TexCoord').outputs['Object']
mesh([(-90, -14, .003), (90, -14, .003), (90, 90, .003), (-90, 90, .003)], [(0, 1, 2, 3)], brine(), mask='water')

# далёкие горы за солончаком, почти растворённые в воздухе
def far_hills(D, h, seed, c):
    x = np.linspace(-.85, .85, 700) * D; z = h * D / 1200 * np.clip(.35 + 1.1 * fbm(x / D * 5, x * 0 + 3, seed, 6, .5), .02, 2); m = emit(c, 1.15); m.cycles.emission_sampling = 'NONE'; mesh_np(np.concatenate([np.stack([x, x * 0 + D, z * 0 - 1], 1), np.stack([x, x * 0 + D, z + 1], 1)]), np.array([(i, i + 1, i + 701, i + 700) for i in range(699)]), m, group='amb')
far_hills(700, 15, 5, '#D6D3EA'); far_hills(560, 8, 11, '#C6C4E2')
# ---------- лестница: шаг 48 точек = умножение на десять ----------
YL = -1.0; ST = 48; Y0 = 766; kx = lambda k: z_(Y0 - ST * k, YL); xl, xr = x_(1120 - 31, YL), x_(1120 + 31, YL); WD = wood('#BE8648', .5); rr = .046
zt = kx(13.4)
for x in (xl, xr): lathe([(1e-4, -.02), (rr * 1.05, -.02), (rr, .02), (rr, zt), (1e-4, zt + .02)], (x, YL, 0), WD, 40)
def rod(a, b, r, mat, **kw): return place(cyl((0, 0, 0), r, b[0] - a[0], mat, 32, .004, **kw), a, (0, math.pi / 2, 0))
BR = metal('#D9A653', .28)
for k in range(13):
    z = kx(k); rod((xl - .03, YL, z), (xr + .03, YL, z), .024, WD); anchor(f'r{k}', (xr + .05, YL, z))
    for x in (xl, xr): rod((x - rr - .012, YL, z), (x - rr + .004, YL, z), .030, BR); rod((x + rr - .004, YL, z), (x + rr + .012, YL, z), .030, BR)
# эмалевые флажки на правой стойке: истинное место k = log10(секунды)
MK = [(3.2, '#2A66A8'), (239, '#178075'), (43128, '#D98A0C'), (144000, '#CF4A16'), (7.2e11, '#C20C18')]
for i, (s, c) in enumerate(MK):
    k = math.log10(s); z = kx(k); L, h = (.62, .20) if i == 4 else (.50, .16); x0 = xr + rr
    prism([(x0, z - h / 2), (x0 + L, z - h / 2), (x0 + L - h * .45, z), (x0 + L, z + h / 2), (x0, z + h / 2)], (), .035, 'y', (0, YL - .02, 0), .008, ceramic(c, .2)); cyl((xr, YL, z - h * .62), rr + .013, h * 1.24, BR, 40, .004); anchor(f'm{i}', (x0 + L, YL - .03, z), k=round(k, 3))

# ---------- облако: шары, обросшие шарами поменьше, запечённые в воксели ----------
def cloud(ctr, rad, seed=4, n=230, vox=.022):
    fp = os.path.join(HERE, 'out', 'h15', f'cloud_{seed}_{n}_{vox}_v4.vdb'); os.makedirs(os.path.dirname(fp), exist_ok=True)
    if not os.path.exists(fp):
        import openvdb as vdb
        r = np.random.default_rng(seed); B = [(-1.02, 0, -.12, .56), (-.52, .1, .16, .66), (.10, 0, .26, .74), (.66, .05, .10, .64), (1.10, .05, -.16, .52), (.0, -.3, -.20, .62), (-1.50, .05, -.34, .36), (1.52, 0, -.36, .34), (.60, -.28, -.22, .54), (-.62, -.28, -.24, .52)]; S = list(B)
        for lev, (cnt, q) in enumerate(((60, .46), (n, .36))):
            par = S[:]; 
            for _ in range(cnt):
                a = par[r.integers(len(B) if lev == 0 else len(par))]; v = r.normal(size=3); v /= np.linalg.norm(v); v[2] = abs(v[2]) * .8 - .25; v[1] = -abs(v[1]) if r.random() < .65 else v[1]; c = np.array(a[:3]) + v * a[3] * .86; S.append((*c, a[3] * q * r.uniform(.7, 1.15)))
        lo, hi = np.array([-2.1, -1.15, -.95]), np.array([2.1, 1.15, 1.35]); N = np.ceil((hi - lo) / vox).astype(int); ax = [lo[k] + vox * np.arange(N[k]) for k in range(3)]; F = np.full(N, 9., 'f4')
        for x, y, z, q in S:
            sl = [slice(max(0, int((c - q * 1.5 - lo[k]) / vox)), min(N[k], int((c + q * 1.5 - lo[k]) / vox) + 1)) for k, c in enumerate((x, y, z))]; g = np.sqrt((ax[0][sl[0]][:, None, None] - x) ** 2 + (ax[1][sl[1]][None, :, None] - y) ** 2 + (ax[2][sl[2]][None, None] - z) ** 2) - q; a = F[tuple(sl)]; h = np.clip(.5 + .5 * (a - g) / .022, 0, 1); F[tuple(sl)] = a * (1 - h) + g * h - .022 * h * (1 - h)
        def n3(f, sd):                    # трёхмерный шум: сглаженная решётка случайных чисел
            m = [int((hi[k] - lo[k]) * f) + 3 for k in range(3)]; A = np.random.default_rng(sd).uniform(-1, 1, m).astype('f4')
            for k in range(3): t = (ax[k] - lo[k]) * f; j = t.astype(int); w = t - j; w = (w * w * (3 - 2 * w)).astype('f4').reshape([-1 if q == k else 1 for q in range(3)]); A = np.take(A, j, k) * (1 - w) + np.take(A, j + 1, k) * w
            return A
        F += .03 * n3(5, 1) + .024 * n3(11, 2) + .018 * n3(23, 3); bot = np.clip((ax[2] + .62) / .30, 0, 1)[None, None]; D = np.clip(-F / .06, 0, 1) ** 1.2 * (bot ** 1.5) * (1 + .25 * n3(4, 7)); D[D < .004] = 0
        g = vdb.FloatGrid(); g.copyFromArray(D.astype('f4')); g.name = 'density'; g.transform = vdb.createLinearTransform(vox); g.gridClass = vdb.GridClass.FOG_VOLUME; vdb.write(fp, grids=[g])
    v = bpy.data.volumes.new('cloud'); v.filepath = fp; o = bpy.data.objects.new('cloud', v); R.sc.collection.objects.link(o); s = rad / 1.8; o.scale = (s, s, s * .9); o.location = (ctr[0] - 2.1 * s, ctr[1] - 1.15 * s, ctr[2] - .95 * s * .9)
    m = bpy.data.materials.new('cloud'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); at = _n(nt, 'Attribute'); at.attribute_name = 'density'; sc_ = _n(nt, 'VolumeScatter'); sc_.inputs['Color'].default_value = (1, 1, 1, 1); sc_.inputs['Anisotropy'].default_value = .0; nt.links.new(mth(nt, 'MULTIPLY', at.outputs['Fac'], 20), sc_.inputs['Density']); em = _n(nt, 'Emission'); em.inputs[0].default_value = (*hexc('#B9CDF2'), 1); nt.links.new(mth(nt, 'MULTIPLY', at.outputs['Fac'], 1.9), em.inputs[1]); ad = _n(nt, 'AddShader'); nt.links.new(sc_.outputs[0], ad.inputs[0]); nt.links.new(em.outputs[0], ad.inputs[1]); nt.links.new(ad.outputs[0], nt.nodes['Material Output'].inputs['Volume']); v.materials.append(m); o.lightgroup = 'amb'; return o
CX, CY = 1126, 120; cloud((x_(CX, YL), YL, z_(CY, YL)), 218 / 80); anchor('cloud', (x_(CX, YL), YL, z_(CY, YL)))

# ---------- буквы ----------
def title(s, X0, X1, Yb, dep, mat, tall=1.):
    y = y_(Yb); o = text(s, 1, (0, y, 0), dep, mat, bevel=.035, track=1.09); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]; a, b = min(v.x for v in bb), max(v.x for v in bb); k = (X1 - X0) * (y + 16) / 1200 / (b - a)
    o.matrix_world = Matrix.Translation((x_(X0, y), y, -.01)) @ Matrix.Diagonal((k, 1, k * tall, 1)) @ Matrix.Translation((-a, -y, 0)) @ o.matrix_world; print('TITLE', s, 'h px', k * tall * 1200 / (y + 16)); return o
title('100 000 ЛЕТ', 92, 792, 776, .6, plaster('#D3DAE8', .75, .03, .7), 1.34)
# ---------- арка в следующий зал ----------
YP = y_(768); pk = (YP + 16) / 1200; cx = x_(1420, YP); pw, ph = 96 * pk, 232 * pk; fr = .40; AM = plaster('#F4EEE6', .8, .03, .7)
prism(archp(cx, pw + 2 * fr, ph + fr, -.02, 64), [archp(cx, pw, ph, -.019, 64)], 1.3, 'y', (0, YP + .65, 0), .03, AM); portal(cx, YP + .75, pw, ph, 0, '#FF8A50', 1.9, 90)
prism(archp(cx, pw + .3, ph + .15, -.02, 64), (), .08, 'y', (0, YP + 1.24, 0), .02, AM)
# ---------- свет ----------
sky([(0, '#FFF0D4'), (.04, '#FFE2D2'), (.09, '#D9DAF6'), (.17, '#8DB6EE'), (.34, '#4F87D2'), (1, '#285AA8')], 1.75, 'amb')
sun((1, -.34, -.40), 10, '#FFDDB0', 6, 'sun'); area((2, -26, 14), (0, 0, 1), 16, 1200, '#5F8CFF', 'amb')
cat('sit_up_back', (x_(1120, YL - .75) - .02, YL - .75, .012), 180, .5)
R.meta['text'] = [[96, 110, 800, 480]]
render(grade=dict(auto=.30, expo=1.4, bloom=.07, contrast=1.2, sat=1.1))
