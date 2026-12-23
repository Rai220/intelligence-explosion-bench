"""EXR -> веб: base.avif (проявленный кадр), light.webp (доли групп света, стопкой), depth.bin (обратная глубина + маска, deflate), meta. python export.py <id> <variant> <q> <outdir>"""
import sys, os, json, zlib, numpy as np, cv2
from PIL import Image
import pillow_avif  # noqa
from post import load, develop, view, DEF
HERE = os.path.dirname(os.path.abspath(__file__))
def tone_lut(look):
    x = np.exp2(np.linspace(-14, 8, 512)).astype('f4'); y = view(np.repeat(x[None, :, None], 3, 2), look)[0, :, 1]; return x, np.maximum.accumulate(y)
def export(hid, variant, q, out, qual=62, half=2, lw=None, gb=False):
    src = os.path.join(HERE, 'out', hid, f'{variant}_{q}'); J = json.load(open(src + '.json')); L = load(src + '.exr'); os.makedirs(out, exist_ok=True)
    y, lin, e = develop(L, J); h, w = y.shape[:2]; G = {**DEF, **J.get('grade', {})}
    rng = np.random.default_rng(3); img = np.clip(y * 255 + rng.uniform(-.5, .5, y.shape), 0, 255).round().astype('u1') if False else (np.clip(y, 0, 1) * 255 + .5).astype('u1')
    Image.fromarray(img).save(os.path.join(out, 'base.avif'), quality=qual, speed=4, subsampling='4:4:4', codec='aom', max_threads=6)
    # доли света: группа / сумма, без первой (она остаток)
    gs = J['groups'][1:]; lw = lw or w // half; lh = round(lw * h / w); tot = sum(np.nan_to_num(L[g]) * G['mix'].get(g, 1) for g in J['groups']); S = []
    for g in gs:
        r = np.nan_to_num(L[g]) * G['mix'].get(g, 1) / np.maximum(tot, 1e-7); S.append((np.clip(cv2.resize(np.clip(r, 0, 1), (lw, lh), interpolation=cv2.INTER_AREA), 0, 1) ** .5 * 255 + .5).astype('u1'))
    pk = [g for g in gs if len(g) < 4 and g[0] == 'e' and g[1:].isdigit()]
    if pk:                                    # слои: moon, door (RGB), затем 12 скалярных долей искры по три в слое; остаток — вся искра
        rs = lambda a: cv2.resize(np.clip(a, 0, 1), (lw, lh), interpolation=cv2.INTER_AREA); f = lambda g: np.nan_to_num(L[g]) * G['mix'].get(g, 1); sm = sum(f(g) for g in pk) @ np.array([.4, .45, .15]); S = [np.clip(rs(f(g) / np.maximum(tot, 1e-7)), 0, 1) ** .5 for g in (J['groups'][0], 'door')]; q_ = [rs(f(g) @ np.array([.4, .45, .15]) / np.maximum(sm, 1e-7)) ** .5 for g in pk]
        S += [np.stack(q_[i:i + 3], -1) for i in range(0, 12, 3)]; S = [(np.clip(a, 0, 1) * 255 + .5).astype('u1') for a in S]
    if S: Image.fromarray(np.concatenate(S, 0)).save(os.path.join(out, 'light.avif'), quality=int(os.environ.get('LQ', 72)), speed=5, subsampling='4:4:4', codec='aom', max_threads=4)
    # нормали и альбедо для фонарика
    if gb:
        n = np.nan_to_num(L['normal']); al = np.nan_to_num(L['albedo']); n = np.stack([n[..., 0], n[..., 2], n[..., 1]], -1) if J.get('rot') is None else n; gh = lambda a: cv2.resize(a, (lw, lh), interpolation=cv2.INTER_AREA); g8 = np.concatenate([np.clip(gh(n) * .5 + .5, 0, 1), np.sqrt(np.clip(gh(al), 0, 1))], 0); Image.fromarray((g8 * 255 + .5).astype('u1')).save(os.path.join(out, 'gbuf.webp'), quality=78, method=6)
    # обратная глубина: плоскости линейны, поэтому предсказание по трём соседям почти всё обнуляет
    d = np.asarray(L['depth']); d = d[..., 0] if d.ndim == 3 else d; ix = np.asarray(L['index']); ix = ix[..., 0] if ix.ndim == 3 else ix
    step = max(1, round(w / 1344)); d = d[step // 2::step, step // 2::step]; cov = lambda k: np.rint(np.clip(cv2.GaussianBlur(cv2.resize((np.rint(ix) == k).astype("f4"), d.shape[::-1], interpolation=cv2.INTER_AREA), (0, 0), .6), 0, 1) * 15).astype("u1"); mask = cov(1) << 4 | cov(2); W = np.where((d <= 0) | (d > 9e4), 0, 1 / np.maximum(d, 1e-3)); wm = float(np.percentile(W, 99.99)) * 1.02; Q = np.clip(W / wm * 65535, 0, 65535).round().astype('u2')
    P = Q.astype('i4'); a = np.pad(P, ((1, 0), (1, 0)))[1:, :-1]; b = np.pad(P, ((1, 0), (1, 0)))[:-1, 1:]; c = np.pad(P, ((1, 0), (1, 0)))[:-1, :-1]; E = ((P - (a + b - c) + 32768) % 65536).astype('u2')
    raw = (E >> 8).astype('u1').tobytes() + (E & 255).astype('u1').tobytes() + mask.tobytes(); co = zlib.compressobj(9, zlib.DEFLATED, -15); z = co.compress(raw) + co.flush(); open(os.path.join(out, 'depth.bin'), 'wb').write(z)
    x, t = tone_lut(G['look']); ly = np.exp2(np.interp(y[::8, ::8], t, np.log2(x))).reshape(-1, 3); avg = [round(float(v), 4) for v in np.minimum(ly, 4).mean(0)]; m = dict(f=J['f'], vp=J['vp'], eye=J['eye'], floor=J.get('floor', 0), groups=J['groups'], anchors=J['anchors'], text=J.get('text', []), portal=J.get('portal'), dw=int(Q.shape[1]), dh=int(Q.shape[0]), wmax=wm, layers=len(S), pack=len(pk), gbuf=int(bool(gb)), avg=avg, key=round(float(np.exp(np.mean(np.log(np.clip((lin * e) @ np.array([.2126, .7152, .0722]), 1e-4, None))))), 4), lw=lw, lh=lh, size=[w, h], look=G['look'], **{k: J[k] for k in ('windows', 'flames', 'ring') if k in J})
    json.dump(m, open(os.path.join(out, 'meta.json'), 'w'), ensure_ascii=False, separators=(',', ':')); sz = {f: os.path.getsize(os.path.join(out, f)) // 1024 for f in os.listdir(out)}; print(hid, variant, q, f'{w}x{h}', sz, 'KB'); return m
if __name__ == '__main__': export(*sys.argv[1:5], gb='gb' in sys.argv[5:])
