"""Музейный кот: фигура собирается из сглаженных эллипсоидов и капсул (SDF), затем превращается в сетку. Мордой к -Y, стоит на z=0, сидя высота около 1."""
import numpy as np, os, sys
from skimage.measure import marching_cubes
HERE = os.path.dirname(os.path.abspath(__file__))
def rotm(p, y, r):
    cp, sp, cy, sy, cr, sr = np.cos(p), np.sin(p), np.cos(y), np.sin(y), np.cos(r), np.sin(r)
    return np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]) @ np.array([[cr, 0, sr], [0, 1, 0], [-sr, 0, cr]])
class Fig:
    def __init__(s): s.parts = []; s.T = (np.eye(3), np.zeros(3), np.zeros(3))
    def frame(s, M=np.eye(3), pivot=(0, 0, 0), move=(0, 0, 0)): s.T = (M, np.array(pivot, float), np.array(move, float))
    def w(s, p): M, c, m = s.T; return M @ (np.array(p, float) - c) + c + m
    def ell(s, c, r, k=.05, M=np.eye(3)): s.parts.append(('e', s.w(c), np.array(r, float), k, s.T[0] @ M))
    def cap(s, a, b, ra, rb, k=.05, flat=None): s.parts.append(('c', s.w(a), s.w(b), ra, rb, k, None if flat is None else (s.T[0] @ np.array(flat[0], float), flat[1])))
    def chain(s, pts, rs, k=.03):
        P = np.array(pts, float); t = np.linspace(0, len(P) - 1, 26); f = lambda A: np.stack([catmull(A[:, j], t) for j in range(A.shape[1])], 1); Q = f(P); Rr = np.interp(t, range(len(rs)), rs)
        for i in range(len(Q) - 1): s.cap(Q[i], Q[i + 1], Rr[i], Rr[i + 1], k if i else .06)
    def sdf(s, X):
        d = None
        for q in s.parts:
            if q[0] == 'e':
                _, c, r, k, M = q; p = (X - c) @ M; k0 = np.linalg.norm(p / r, axis=-1); k1 = np.linalg.norm(p / r ** 2, axis=-1) + 1e-9; v = k0 * (k0 - 1) / k1
            else:
                _, a, b, ra, rb, k, fl = q; p = X - a
                if fl is not None: n, f = fl; p = p + (p @ n)[..., None] * n * (f - 1)
                ba = b - a; h = np.clip((p @ ba) / (ba @ ba + 1e-12), 0, 1); v = np.linalg.norm(p - h[..., None] * ba, axis=-1) - (ra + (rb - ra) * h)
                if fl is not None: v = v / max(1, fl[1] * .75)
            if d is None: d = v
            else: h = np.clip(.5 + .5 * (d - v) / k, 0, 1); d = d * (1 - h) + v * h - k * h * (1 - h)
        return d
def catmull(y, t):
    n = len(y); i = np.clip(np.floor(t).astype(int), 0, n - 2); f = t - i; g = lambda j: y[np.clip(j, 0, n - 1)]; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def head(F, c, pitch=0, yaw=0, roll=0, eyes=True, s=1.0):
    """Голова с ушами: c — центр, углы в градусах"""
    c = np.array(c, float); M = rotm(*np.radians([pitch, yaw, roll])); F.frame(M, (0, 0, 0), c); e = []
    F.ell((0, 0, 0), (.150, .132, .122), .06); F.ell((0, .03, .03), (.13, .12, .11), .06)
    for q in (-1, 1):
        F.ell((q * .068, -.075, -.045), (.070, .060, .052), .045); F.ell((q * .024, -.128, -.050), (.034, .030, .026), .022)
        F.cap((q * .092, .010, .070), (q * .128, .022, .205), .066, .006, .022, ((0, 1, 0), 2.1)); e.append(np.r_[F.w((q * .060, -.112, .018)), .0265])
    F.ell((0, -.118, -.022), (.026, .040, .030), .03); F.ell((0, -.150, -.030), (.013, .010, .009), .008); F.ell((0, -.112, -.082), (.036, .032, .022), .03)
    F.frame(); return e if eyes else []
def sit(pitch=0, yaw=0, roll=0, tail='wrap'):
    F = Fig(); F.ell((0, .12, .20), (.215, .235, .205), .08); F.cap((0, .12, .24), (0, -.02, .60), .195, .125, .09); F.ell((0, -.065, .47), (.118, .105, .17), .08); F.cap((0, -.02, .58), (0, -.075, .74), .115, .100, .07)
    for q in (-1, 1):
        F.ell((q * .165, .02, .145), (.088, .175, .140), .06); F.ell((q * .185, -.155, .036), (.050, .098, .038), .035)
        F.cap((q * .068, -.085, .44), (q * .066, -.155, .05), .064, .042, .05); F.ell((q * .066, -.195, .034), (.047, .070, .036), .03)
    if tail == 'wrap': F.chain([(.02, .30, .07), (.20, .33, .05), (.325, .16, .046), (.31, -.06, .044), (.20, -.23, .042), (.05, -.29, .040)], [.050, .048, .046, .044, .040, .030])
    elif tail == 'back': F.chain([(.02, .30, .07), (.06, .48, .05), (.20, .62, .046), (.38, .62, .046), (.47, .50, .06)], [.050, .047, .045, .041, .030])
    elif tail == 'hang': F.chain([(.02, .28, .07), (.05, .39, .02), (.06, .42, -.18), (.02, .41, -.36), (-.06, .40, -.46), (-.13, .40, -.43)], [.050, .047, .045, .043, .040, .030])
    return F, head(F, (0, -.105, .845), pitch, yaw, roll), (0, 0, .5)
def walk(pitch=0, yaw=0, tail='up'):
    F = Fig(); F.cap((0, .30, .50), (0, -.16, .52), .150, .140, .08); F.ell((0, .30, .50), (.140, .17, .165), .07); F.ell((0, -.18, .50), (.130, .15, .165), .07); F.cap((0, -.24, .56), (0, -.38, .70), .105, .092, .07)
    L = [(-.075, -.20, -.10, -.33), (.075, -.18, -.02, -.02), (-.085, .32, .10, .20), (.085, .34, -.04, .52)]
    for x, y, kn, ft in L:
        back = y > 0; ky = y + (.03 if back else -.01) + kn * .5; F.cap((x, y, .42), (x, ky + (-.05 if back else 0), .25), .085 if back else .066, .050, .05)
        if back: F.cap((x, ky - .05, .25), (x, (ky + ft) / 2 + .06, .13), .048, .034, .035); F.cap((x, (ky + ft) / 2 + .06, .13), (x, ft, .035), .034, .032, .03)
        else: F.cap((x, ky, .25), (x, ft + .01, .04), .048, .033, .035)
        F.ell((x, ft - .025, .030), (.038, .058, .030), .025)
    if tail == 'up': F.chain([(0, .43, .54), (0, .56, .60), (.01, .66, .76), (.02, .67, .96), (.05, .60, 1.10), (.09, .54, 1.12)], [.046, .043, .041, .039, .036, .026])
    else: F.chain([(0, .43, .54), (0, .60, .50), (0, .78, .42), (.02, .94, .42), (.05, 1.06, .50)], [.046, .043, .041, .038, .026])
    return F, head(F, (0, -.455, .765), pitch, yaw), (0, 0, .55)
def loaf(pitch=0, yaw=0):
    F = Fig(); F.ell((0, .12, .20), (.215, .345, .195), .08); F.ell((0, -.10, .20), (.185, .20, .175), .08); F.cap((0, -.16, .26), (0, -.25, .36), .120, .100, .07)
    for q in (-1, 1): F.ell((q * .10, -.25, .055), (.065, .105, .052), .05); F.ell((q * .165, .22, .12), (.09, .17, .12), .07)
    F.chain([(.08, .44, .07), (.24, .40, .05), (.31, .20, .046), (.29, .00, .044), (.22, -.14, .042)], [.050, .047, .045, .042, .032]); return F, head(F, (0, -.295, .43), pitch, yaw), (0, 0, .28)
def sleep():
    F = Fig(); A = np.radians(np.linspace(-200, 62, 12)); r = np.interp(np.linspace(0, 1, 12), [0, .25, .6, 1], [.105, .165, .185, .13])
    P = [(.235 * np.cos(a), .235 * np.sin(a), .8 * q) for a, q in zip(A, r)]
    for a, b, c, d in zip(P[:-1], P[1:], r[:-1], r[1:]): F.cap(a, b, c, d, .05)
    F.chain([(.12, .27, .06), (.31, .23, .05), (.43, .04, .046), (.37, -.20, .044), (.17, -.38, .044), (-.08, -.42, .044), (-.28, -.32, .044)], [.050, .048, .046, .045, .043, .041, .030]); F.ell((-.10, -.20, .06), (.05, .10, .045), .03)
    head(F, (-.215, .02, .155), 26, -52, 14, eyes=False, s=1); return F, [], (0, 0, .16)
def flop():
    F = Fig(); F.cap((.30, .02, .135), (-.22, .02, .130), .150, .135, .08); F.ell((.32, .02, .14), (.17, .16, .15), .07); F.ell((-.22, .0, .13), (.15, .145, .135), .07); F.cap((-.30, .0, .13), (-.42, -.02, .12), .105, .095, .06)
    for (x, dy, z, l, dx) in ((.38, -.10, .08, .40, .10), (.30, -.10, .17, .34, -.02), (-.26, -.09, .06, .34, -.10), (-.18, -.09, .15, .30, .04)): F.cap((x, dy, z), (x + dx, dy - l * .55, z * .7 + .01), .072, .045, .05); F.cap((x + dx, dy - l * .55, z * .7 + .01), (x + dx * 1.5, dy - l, .045), .043, .034, .035); F.ell((x + dx * 1.55, dy - l - .03, .040), (.036, .058, .034), .025)
    F.chain([(.46, .04, .10), (.62, .10, .06), (.80, .06, .046), (.93, -.08, .044), (1.00, -.22, .044)], [.048, .046, .043, .040, .028]); head(F, (-.52, -.03, .135), 6, 18, -78, eyes=False); return F, [], (0, 0, .15)
POSES = {'sit': lambda: sit(), 'sit_up': lambda: sit(-34), 'sit_left': lambda: sit(0, -62), 'sit_right': lambda: sit(0, 62), 'sit_tilt': lambda: sit(4, 10, 22), 'sit_tail': lambda: sit(0, 0, 0, 'back'), 'sit_hang': lambda: sit(-6, 0, 0, 'hang'), 'sit_up_back': lambda: sit(-26, 0, 0, 'back'), 'walk': lambda: walk(), 'walk_look': lambda: walk(0, 55), 'prowl': lambda: walk(8, 0, 'back'), 'loaf': lambda: loaf(), 'loaf_left': lambda: loaf(0, -45), 'sleep': sleep, 'flop': flop}
def build(name, res=.0095):
    F, eyes, c = POSES[name](); lo = np.array([-.75, -.75, -.52 if 'hang' in name else -.02]); hi = np.array([1.12 if name == 'flop' else .75, 1.15, 1.22]); n = ((hi - lo) / res).astype(int) + 1
    ax = [lo[i] + np.arange(n[i]) * res for i in range(3)]; D = np.empty(n, 'f4')
    for i in range(n[0]): X = np.stack(np.broadcast_arrays(ax[0][i], *np.meshgrid(ax[1], ax[2], indexing='ij')), -1); D[i] = F.sdf(X)
    D[:, :, 0] = np.maximum(D[:, :, 0], .002) if 'hang' not in name else D[:, :, 0]
    v, f, _, _ = marching_cubes(D, 0); v = v * res + lo; np.savez_compressed(os.path.join(HERE, f'cat_{name}.npz'), v=v.astype('f4'), f=f[:, ::-1].astype('i4'), eyes=np.array(eyes, 'f4').reshape(-1, 4), center=np.array(c, 'f4')); return name, len(v)
if __name__ == '__main__':
    from multiprocessing import Pool
    with Pool(8) as p:
        for r in p.imap_unordered(build, sys.argv[1:] or list(POSES)): print(*r)
