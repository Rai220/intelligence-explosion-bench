"""Экспорт всех готовых залов в web/assets: берёт лучшее качество (или заданное), пропускает неизменившееся. python exp_all.py [q] [ids...]"""
import sys, os, json, glob, numpy as np
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); WEB = os.path.join(HERE, '..', 'assets')
VAR = {'h05': ['main', 'log'], 'h17': ['d1', 'd10', 'd100', 'd1000'], 'h21': ['main', 'z1', 'z2']}; NIGHT = {'h01', 'h02', 'h03', 'h04'}
def job(a):
    hid, v, q, dst = a; import export, post
    if hid == 'h03':                          # все 12 положений искры должны попасть в карты долей света
        dev = post.develop
        def develop(L, J, over=None):
            _, _, e = dev(L, J); return dev(L, {**J, 'grade': {**J.get('grade', {}), 'auto': 0, 'expo': float(np.log2(e)), 'mix': {g: .3 for g in J['groups'] if g[0] == 'e'}}})
        export.develop = develop; load = export.json.load
        def jl(f): J = load(f); J.setdefault('grade', {})['mix'] = {g: .3 for g in J['groups'] if g[0] == 'e'} if 'groups' in J else {}; return J
        J0 = load(open(os.path.join(HERE, 'out', hid, f'{v}_{q}.json'))); L0 = post.load(os.path.join(HERE, 'out', hid, f'{v}_{q}.exr')); _, _, e = dev(L0, J0); G = {**J0.get('grade', {}), 'auto': 0, 'expo': float(np.log2(e)), 'mix': {g: .3 for g in J0['groups'] if g[0] == 'e'}}; export.develop = lambda L, J, over=None: dev(L, {**J, 'grade': G}); export.json.load = lambda f: {**load(f), 'grade': G}
    if hid == 'h21' and v != 'main':          # увеличения финала проявляются с экспозицией общего плана
        f0 = os.path.join(HERE, 'out', hid, f'main_{q}'); dev = post.develop; J0 = json.load(open(f0 + '.json')); _, _, e = dev(post.load(f0 + '.exr'), J0); G = {**J0.get('grade', {}), 'auto': 0, 'expo': float(np.log2(e))}; load = export.json.load; export.json.load = lambda f: {**load(f), 'grade': G}
    try: export.export(hid, v, q, dst, gb=hid in NIGHT, qual=int(os.environ.get('QUAL', 66)), lw=960 if hid == 'h03' and q == 'final' else None)
    except Exception as ex: print('FAIL', hid, v, q, repr(ex)[:300])
if __name__ == '__main__':
    a = sys.argv[1:]; q0 = a[0] if a and a[0] in ('preview', 'mid', 'final') else None; ids = [x for x in a if x[0] == 'h']; J = []
    for i in range(1, 22):
        hid = f'h{i:02d}'
        if ids and hid not in ids: continue
        for k, v in enumerate(VAR.get(hid, ['main'])):
            dst = os.path.join(WEB, hid if (k == 0 and hid != 'h17') else f'{hid}-{v}')
            for q in ([q0] if q0 else ['final', 'mid', 'preview']):
                f = os.path.join(HERE, 'out', hid, f'{v}_{q}.exr')
                if os.path.exists(f) and os.path.exists(f[:-4] + '.json'):
                    m = os.path.join(dst, 'meta.json')
                    if not os.path.exists(m) or os.path.getmtime(m) < os.path.getmtime(f) or os.environ.get('FORCE'): J.append((hid, v, q, dst))
                    break
    with Pool(4, maxtasksperchild=1) as p: p.map(job, J, chunksize=1)  # каждое задание в чистом процессе: зал 3 и финал подменяют настройки проявки
    print('exported', len(J))
