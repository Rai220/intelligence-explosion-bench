"""Контуры букв Roboto Flex при заданных осях -> assets/glyphs.json (для объёмных заголовков).
Запуск: python build_glyphs.py (нужны fonttools, brotli и skia-pathops)."""
import json, os, re
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import decomposeQuadraticSegment
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(f'{R}/index.html', encoding='utf8').read()
want = {}
for m in re.finditer(r'<(\w+)([^>]*class="(?:num )?k(?: \w+)?"[^>]*)>(.*?)</\1>', html, re.S):
    a = m[2]; g = lambda k, d: float((re.search(k + r':([\d.]+)', a) or [0, d])[1])
    w1, wg = g('--w1', 151), g('--wg', 1000)
    if 'c2' in a: w1 = 66
    want.setdefault((w1, wg), set()).update(re.sub(r'<.*?>', '', m[3]).replace(' ', ''))
def cmds(value, u):
    r = []; n = lambda pts: [round(v / u, 4) for p in pts for v in p]
    for op, a in value:
        if op == 'moveTo': r.append(['m'] + n(a))
        elif op == 'lineTo': r.append(['l'] + n(a))
        elif op == 'qCurveTo': r += [['q'] + n(s) for s in decomposeQuadraticSegment(a)]
        else: r.append(['z'])
    return r
out = {}
for (w1, wg), chars in sorted(want.items()):
    G = {}
    for sub in ('latin', 'cyrillic'):
        f = instantiateVariableFont(TTFont(f'{R}/fonts/RobotoFlex-normal-100-1000-{sub}.woff2'), {'wght': wg, 'wdth': w1, 'opsz': 144}, overlap=OverlapMode.REMOVE)
        cm, gs, u = f.getBestCmap(), f.getGlyphSet(), f['head'].unitsPerEm
        for c in sorted(chars):
            if ord(c) not in cm or c in G: continue
            p = DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(p)
            G[c] = [round(gs[cm[ord(c)]].width / u, 4), cmds(p.value, u)]
        asc, desc = f['hhea'].ascent / u, f['hhea'].descent / u
    out[f'{w1:g}/{wg:g}'] = {'asc': asc, 'desc': desc, 'g': G}
    print(w1, wg, ''.join(sorted(chars)), 'missing', set(chars) - set(G))
json.dump(out, open(f'{R}/assets/glyphs.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
