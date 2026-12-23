"""Проявка: EXR из Blender -> экспозиция, свечение, цвет (AgX) -> картинка. python post.py out/<зал>/<вариант>_<q>.exr [--mix key=1,amb=.5] [--lines]"""
import sys, os, json, numpy as np, OpenEXR, cv2
import PyOpenColorIO as ocio
from PIL import Image, ImageDraw
CFG = os.environ['OCIO_CFG']  # config.ocio из поставки Blender
_c = ocio.Config.CreateFromFile(CFG); _p = {}
def view(lin, look='AgX - Medium High Contrast', v='AgX'):
    """линейный Rec.709 -> sRGB через AgX"""
    k = (look, v)
    if k not in _p:
        t = ocio.DisplayViewTransform(src='Linear Rec.709', display='sRGB', view=v); g = ocio.GroupTransform()
        if look and look != 'None':
            g = ocio.LegacyViewingPipeline(); g.setDisplayViewTransform(t); g.setLooksOverrideEnabled(True); g.setLooksOverride(look); _p[k] = g.getProcessor(_c).getDefaultCPUProcessor()
        else: _p[k] = _c.getProcessor(t).getDefaultCPUProcessor()
    a = np.ascontiguousarray(lin.astype('f4')).copy(); h, w, _ = a.shape; _p[k].applyRGB(a.reshape(h * w, 3)) if False else _p[k].apply(ocio.PackedImageDesc(a, w, h, 3)); return np.clip(a, 0, 1)
def load(path):
    L = _load(path); g = path[:-4] + '_geo.exr'
    if os.path.exists(g) and os.path.getmtime(g) >= os.path.getmtime(path) - 5: L.update(_load(g))
    d, n = os.path.split(path); v, q = n[:-4].rsplit('_', 1); m = os.path.join(d, f'{v}_em_{q}.exr')
    if os.path.exists(m) and os.path.getmtime(m) > os.path.getmtime(path): E = _load(m); L['sun'] = L['sun'] + E['sun']      # досчитанное свечение предметов
    return L
def _load(path):
    ch = OpenEXR.File(path, separate_channels=True).channels(); L = {}
    for n, c in ch.items():
        p = n.split('.'); L.setdefault(p[0], {})[p[-1]] = c.pixels
    def rgb(d): return np.stack([d[k] for k in 'RGB'], -1).astype('f4') if 'R' in d else np.stack([d[k] for k in 'XYZ'], -1).astype('f4') if 'X' in d else next(iter(d.values())).astype('f4')
    return {k: rgb(d) for k, d in L.items()}
lum = lambda a: a @ np.array([.2126, .7152, .0722], 'f4')
DEF = dict(expo=0.0, auto=.17, look='AgX - Medium High Contrast', sat=1.0, scot=0.0, bloom=.05, bloom_r=1.0, vig=0.0, gain=(1, 1, 1), lift=0.0, gamma=1.0, contrast=1.0, mix={})
def develop(L, J, over=None):
    """вернуть (sRGB 0..1, линейная сумма, множитель экспозиции)"""
    G = {**DEF, **J.get('grade', {}), **(over or {})}; lin = sum(np.nan_to_num(L[g]) * G['mix'].get(g, 1) for g in J['groups']); lin = np.clip(lin, 0, 1e4); h, w = lin.shape[:2]; s = w / 1680
    if G['auto']:
        y = lum(lin); m = np.exp(np.mean(np.log(np.clip(y, 1e-5, None)))); e = G['auto'] / max(m, 1e-6)
    else: e = 1.0
    e *= 2 ** G['expo']; x = lin * e
    if G['bloom']:
        t = np.minimum(x, 12); b = sum(k * cv2.GaussianBlur(t, (0, 0), r * s * G['bloom_r']) for r, k in ((5, .4), (18, .32), (60, .28))); x = x * (1 - G['bloom']) + b * G['bloom']
    x = x * np.array(G['gain'], 'f4')
    if G['scot']:                        # ночное зрение: палочки не различают цвета и сдвинуты к синему
        r = x @ np.array([.06, .48, .46], 'f4'); x = x * (1 - G['scot']) + r[..., None] * np.array([.70, .90, 1.32], 'f4') * G['scot']
    if G['vig']:
        yy, xx = np.mgrid[0:h, 0:w]; d = ((xx / w - .5) ** 2 + ((yy / h - .5) * .8) ** 2) * 2.2; x = x * (1 - G['vig'] * np.clip(d, 0, 1))[..., None]
    if G['contrast'] != 1: x = .18 * np.power(np.clip(x, 1e-6, None) / .18, G['contrast'])
    y = view(x, G['look'])
    if G['sat'] != 1: g = lum(y)[..., None]; y = np.clip(g + (y - g) * G['sat'], 0, 1)
    if G['gamma'] != 1: y = y ** (1 / G['gamma'])
    if G['lift']: y = G['lift'] + y * (1 - G['lift'])
    return y, lin, e
def main():
    a = sys.argv[1:]; path = a[0]; J = json.load(open(path[:-4] + '.json')); L = load(path); ov = {}
    for i, k in enumerate(a):
        if k == '--mix': ov['mix'] = {p.split('=')[0]: float(p.split('=')[1]) for p in a[i + 1].split(',')}
        if k == '--set':
            for p in a[i + 1].split(';'): n, v = p.split('='); ov[n] = json.loads(v) if v[0] in '[-.0123456789' else v
    y, lin, e = develop(L, J, ov); im = Image.fromarray((y * 255 + .5).astype('u1')); out = path[:-4] + ('_' + a[a.index('--tag') + 1] if '--tag' in a else '') + '.png'
    if '--lines' in a:
        d = ImageDraw.Draw(im, 'RGBA'); s = im.width / 1680; d.rectangle([40 * s, 90 * s, 1640 * s, 990 * s], outline=(255, 60, 60, 160))
        for x0, y0, x1, y1 in J.get('text', []): d.rectangle([(x0 + 40) * s, (y0 + 90) * s, (x1 + 40) * s, (y1 + 90) * s], outline=(60, 255, 120, 190))
        for n, q in J['anchors'].items(): X, Y = (q['x'] + 40) * s, (q['y'] + 90) * s; d.ellipse([X - 2, Y - 2, X + 2, Y + 2], fill=(255, 230, 0, 255)); d.text((X + 4, Y - 5), n, fill=(255, 230, 0, 255))
    im.save(out); q = np.percentile(lum(y), [1, 10, 50, 90, 99]); print('POST', out, 'expo x%.3g' % e, 'levels p1..p99', ' '.join('%.2f' % v for v in q))
if __name__ == '__main__': main()
