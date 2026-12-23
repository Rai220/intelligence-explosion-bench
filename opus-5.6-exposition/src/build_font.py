"""Шрифт «Зал»: каждая буква — здание, каждый просвет — дверь или окно. Рисуется кодом."""
import math, sys
from pathops import Path, PathPen, op, PathOp, simplify
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
H = 1000; S = 290; D = 176; K = .5522847498
OUT = sys.argv[1]

def path(fn):
    p = Path(); pen = p.getPen(); fn(pen); return p
def poly(*pts):
    def f(p):
        p.moveTo(pts[0]); [p.lineTo(q) for q in pts[1:]]; p.closePath()
    return path(f)
def rect(x0, y0, x1, y1): return poly((x0, y0), (x1, y0), (x1, y1), (x0, y1))
def ell(cx, cy, rx, ry=None):
    ry = ry or rx
    def f(p):
        p.moveTo((cx + rx, cy))
        p.curveTo((cx + rx, cy + K * ry), (cx + K * rx, cy + ry), (cx, cy + ry))
        p.curveTo((cx - K * rx, cy + ry), (cx - rx, cy + K * ry), (cx - rx, cy))
        p.curveTo((cx - rx, cy - K * ry), (cx - K * rx, cy - ry), (cx, cy - ry))
        p.curveTo((cx + K * rx, cy - ry), (cx + rx, cy - K * ry), (cx + rx, cy)); p.closePath()
    return path(f)
def U(*a):
    r = a[0]
    for b in a[1:]: r = op(r, b, PathOp.UNION)
    return r
def M(a, *cuts):
    for b in cuts: a = op(a, b, PathOp.DIFFERENCE)
    return a
def I(a, b): return op(a, b, PathOp.INTERSECTION)
def arch(cx, y0, w, h): r = w / 2; return U(rect(cx - r, y0, cx + r, y0 + h - r), ell(cx, y0 + h - r, r))      # дверь / окно
def trench(cx, y0, w): r = w / 2; return U(rect(cx - r, y0 + r, cx + r, H + 20), ell(cx, y0 + r, r))             # проём сверху
def door(cx, w, h): r = w / 2; return U(rect(cx - r, -20, cx + r, h - r), ell(cx, h - r, r))
def slotR(x0, yc, h, x1): r = h / 2; return U(rect(x0 + r, yc - r, x1, yc + r), ell(x0 + r, yc, r))              # щель, открытая вправо
def slotL(x1, yc, h, x0=-20): r = h / 2; return U(rect(x0, yc - r, x1 - r, yc + r), ell(x1 - r, yc, r))
def half(x, y0, w, h, side=1, down=False):
    """полуарка: вертикальная грань в x, ширина w уходит в сторону side; down — перевёрнутая, от верхней кромки"""
    if down:
        q = I(ell(x, H, w, h), rect(min(x, x + side * w), H - h - 5, max(x, x + side * w), H)); return U(q, rect(min(x, x + side * w), H - 1, max(x, x + side * w), H + 20))
    q = I(ell(x, y0, w, h), rect(min(x, x + side * w), y0, max(x, x + side * w), y0 + h + 5)); return U(q, rect(min(x, x + side * w), y0 - 20, max(x, x + side * w), y0 + 1)) if y0 <= 0 else q
def rr(x0, y0, x1, y1, tl=0, tr=0, br=0, bl=0):
    def f(p):
        p.moveTo((x0 + bl, y0)); p.lineTo((x1 - br, y0))
        if br: p.curveTo((x1 - br + K * br, y0), (x1, y0 + br - K * br), (x1, y0 + br))
        p.lineTo((x1, y1 - tr))
        if tr: p.curveTo((x1, y1 - tr + K * tr), (x1 - tr + K * tr, y1), (x1 - tr, y1))
        p.lineTo((x0 + tl, y1))
        if tl: p.curveTo((x0 + tl - K * tl, y1), (x0, y1 - tl + K * tl), (x0, y1 - tl))
        p.lineTo((x0, y0 + bl))
        if bl: p.curveTo((x0, y0 + bl - K * bl), (x0 + bl - K * bl, y0), (x0 + bl, y0))
        p.closePath()
    return path(f)
def flip(p, w):
    q = Path(); p.draw(TransformPen(q.getPen(), (-1, 0, 0, 1, w, 0))); return q
def turn(p, w, h=H):
    q = Path(); p.draw(TransformPen(q.getPen(), (-1, 0, 0, -1, w, h))); return q
def move(p, dx, dy=0, s=1):
    q = Path(); p.draw(TransformPen(q.getPen(), (s, 0, 0, s, dx, dy))); return q

G = {}
def g(ch, w, p, lsb=34, rsb=34): G[ch] = (w, p, lsb + 14, rsb + 14)

# ---------- кириллица ----------
g('А', 930, M(poly((0, 0), (930, 0), (720, H), (210, H)), door(465, D, 330), arch(465, 478, 128, 236)), 6, 6)
bowlB = lambda w, y0, y1: rr(0, y0, w, y1, 0, (y1 - y0) / 2, (y1 - y0) / 2, 0)
g('Б', 790, M(U(rect(0, 0, S, H), rect(0, H - 235, 740, H), rr(0, 0, 790, 620, 0, 310, 310, 0)), arch(442, 190, 150, 236)))
g('В', 800, M(U(bowlB(752, 478, H), bowlB(800, 0, 520)), arch(414, 642, 142, 204), arch(424, 170, 150, 212)))
g('Г', 690, M(rect(0, 0, 690, H), rect(S, -20, 720, 400), I(ell(690, 400, 400, 345), rect(S, 399, 720, 900))), 34, 4)
g('Д', 960, M(U(poly((70, 200), (880, 200), (880, H), (262, H)), rect(0, 0, 960, 262)), rect(262, -20, 698, 92), arch(880 - S - D / 2, 262, D, 438)), 14, 14)
g('Е', 700, M(rect(0, 0, 700, H), slotR(S, 678, 134, 800), slotR(S, 322, 134, 800)), 34, 20)
g('Ж', 1200, M(rect(0, 0, 1200, H), trench(385, 606, 150), trench(815, 606, 150), door(385, 150, 394), door(815, 150, 394), ell(-34, 500, 176, 200), ell(1234, 500, 176, 200)), 26, 26)
g('З', 760, M(U(rr(20, 478, 716, H, 0, 261, 261, 0), rr(0, 0, 760, 520, 0, 260, 260, 0)), slotL(440, 706, 132), slotL(452, 288, 136), rect(-20, 288, 196, 706)), 20, 34)
g('И', 880, M(rect(0, 0, 880, H), half(S, 0, 168, 640, 1, True), half(880 - S, 0, 168, 640, -1)))
g('К', 850, M(rect(0, 0, 850, H), half(S, 0, 190, 400, 1, True), half(S, 0, 190, 400, 1), U(ell(850, 500, 236, 176), rect(850, 320, 900, 680))), 34, 10)
g('Л', 850, M(poly((0, 0), (850, 0), (850, H), (196, H)), door(850 - S - D / 2, D, 700)), 8, 34)
g('М', 1120, M(rect(0, 0, 1120, H), half(S, 0, 150, 640, 1), half(1120 - S, 0, 150, 640, -1), trench(560, 500, 196)))
g('Н', 780, M(rect(0, 0, 780, H), trench(390, 604, 200), door(390, 200, 396)))
g('О', 960, M(ell(480, 500, 480, 500), arch(480, 300, D, 420)), 20, 20)
g('П', 800, M(rect(0, 0, 800, H), door(400, 220, 700)))
g('Р', 780, M(U(rect(0, 0, S, H), rr(0, 356, 780, H, 0, 322, 322, 0)), arch(436, 566, 156, 244)), 34, 14)
g('С', 860, M(ell(480, 500, 480, 500), rect(860, -20, 1000, 1020), slotR(300, 500, 196, 1000)), 20, 14)
g('Т', 860, M(rect(0, 0, 860, H), *[U(rect(a, -20, b, 430), I(ell(e, 430, S - 5, 330), rect(a, 429, b, 900))) for a, b, e in ((-20, 285, 0), (575, 880, 860))]), 4, 4)
g('У', 850, M(U(rr(0, 330, 850, H, 0, 0, 0, 300), rr(120, 0, 850, H, 0, 0, 300, 0)), trench(425, 560, 190), slotL(560, 286, 112)), 22, 34)
g('Ф', 1120, M(U(ell(560, 500, 560, 402), rect(415, 0, 705, H)), arch(300, 392, 130, 236), arch(820, 392, 130, 236)), 18, 18)
g('Х', 890, M(rect(0, 0, 890, H), trench(445, 640, 210), door(445, 210, 360), ell(-20, 500, 176, 214), ell(910, 500, 176, 214)), 10, 10)
g('Ц', 900, M(U(rect(0, 0, 800, H), rect(610, -170, 900, 240)), trench(400, 240, 220)), 34, 10)
g('Ч', 780, M(U(rect(780 - S, 0, 780, H), rr(0, 340, 780, H, 0, 0, 0, 320)), trench(390, 590, 200)))
g('Ш', 1180, M(rect(0, 0, 1180, H), trench(358, 236, 166), trench(822, 236, 166)))
g('Щ', 1280, M(U(rect(0, 0, 1180, H), rect(1000, -170, 1280, 236)), trench(358, 236, 166), trench(822, 236, 166)), 34, 10)
soft = lambda: M(U(rect(0, 0, S, H), rr(0, 0, 760, 620, 0, 310, 310, 0)), arch(430, 196, 150, 236))
g('Ь', 760, soft(), 34, 24)
g('Ъ', 960, M(U(rect(0, H - 235, 490, H), move(soft(), 200))), 4, 24)
g('Ы', 1170, U(soft(), rect(880, 0, 1170, H)))
g('Э', 860, M(ell(380, 500, 480, 500), rect(-140, -20, 0, 1020), slotL(500, 646, 128), slotL(500, 354, 128), rect(-20, 354, 170, 646)), 14, 20)
g('Ю', 1330, M(U(rect(0, 0, S, H), rect(S - 5, 390, 500, 610), ell(870, 500, 460, 500)), arch(870, 300, D, 420)), 34, 20)
g('Я', 800, M(U(rect(800 - S, 0, 800, H), rr(0, 356, 800, H, 322, 0, 0, 322), poly((0, 0), (292, 0), (560, 420), (210, 420))), arch(364, 566, 156, 244), half(800 - S, 0, 200, 356, -1)), 14, 34)
def breve(cx): return M(rr(cx - 200, 1050, cx + 200, 1230, 0, 0, 180, 180), ell(cx, 1236, 96, 76))
g('Й', 880, U(G['И'][1], breve(440)))
g('Ё', 700, U(G['Е'][1], ell(210, 1130, 92), ell(490, 1130, 92)), 34, 20)

# ---------- цифры ----------
g('0', 820, M(rr(0, 0, 820, H, 410, 410, 410, 410), arch(410, 262, D, 500)))
g('1', 500, U(rect(500 - S, 0, 500, H), M(rect(0, 640, 500 - S + 5, H), I(ell(0, H, 214, 214), rect(-5, 700, 220, H + 5)))), 14, 34)
g('2', 790, M(U(rr(0, 430, 790, H, 390, 300, 270, 0), rect(0, 0, 790, 250), rect(0, 0, 540, 620)), slotL(440, 604, 128), slotR(420, 340, 180, 900)), 22, 26)
g('3', 760, G['З'][1], 20, 34)
g('4', 860, M(U(poly((0, 210), (860, 210), (860, 450), (0, 450)), rect(440, 0, 440 + S, H), poly((0, 440), (0, 520), (330, H), (450, H), (450, 440))), arch(368, 450, 144, 250)), 14, 14)
g('5', 790, M(U(rect(0, 760, 740, H), rect(0, 380, 540, H), rr(0, 0, 790, 626, 0, 313, 313, 0)), slotR(400, 693, 134, 900), slotL(450, 304, 128)), 26, 26)
g('6', 810, M(U(rr(0, 0, 810, 626, 0, 313, 313, 313), rr(0, 300, 740, H, 400, 0, 0, 0)), slotR(340, 693, 134, 900), arch(405, 184, 156, 246)))
g('9', 810, M(U(rr(0, 374, 810, H, 313, 313, 0, 313), rr(70, 0, 810, 700, 0, 0, 400, 0)), slotL(470, 307, 134), arch(405, 566, 156, 246)))
g('7', 760, M(poly((0, H), (760, H), (760, 720), (450, 0), (120, 0), (430, 740), (0, 740))), 14, 10)
g('8', 800, M(U(rr(30, 470, 770, H, 265, 265, 265, 265), rr(0, 0, 800, 530, 265, 265, 265, 265)), arch(400, 642, 142, 204), arch(400, 168, 150, 212)))

# ---------- знаки ----------
g(' ', 300, Path(), 0, 0)
g('.', 250, rect(0, 0, 250, 250), 30, 30); g(',', 250, M(rect(0, -150, 250, 250), I(ell(0, -150, 150, 150), rect(-5, -155, 160, 0))), 30, 30)
g(':', 250, U(rect(0, 0, 250, 250), rect(0, 480, 250, 730)), 34, 34)
g('!', S, U(rect(20, 0, S - 20, 230), M(rect(0, 310, S, H))), 34, 34)
g('?', 740, M(U(rr(0, 480, 740, H, 0, 260, 260, 0), rect(230, 310, 500, 520), rect(240, 0, 490, 230)), slotL(430, 730, 130), rect(-20, 480, 230, 730)), 20, 26)
g('-', 400, rect(0, 380, 400, 600), 30, 30); g('‑', 400, rect(0, 380, 400, 600), 30, 30); g('–', 560, rect(0, 380, 560, 600), 30, 30); g('—', 860, rect(0, 380, 860, 600), 30, 30)
rot = lambda p, cx, cy, a: (lambda q: (p.draw(TransformPen(q.getPen(), (math.cos(a), math.sin(a), -math.sin(a), math.cos(a), cx - cx * math.cos(a) + cy * math.sin(a), cy - cx * math.sin(a) - cy * math.cos(a)))), q)[1])(Path())
g('×', 720, U(rot(rect(-60, 270, 780, 490 + 0), 360, 380, math.pi / 4), rot(rect(-60, 270, 780, 490), 360, 380, -math.pi / 4)), 24, 24)
g('+', 720, U(rect(0, 390, 720, 610), rect(250, 140, 470, 860)), 24, 24)
g('÷', 720, U(rect(0, 390, 720, 610), ell(360, 800, 120), ell(360, 200, 120)), 24, 24)
ring = lambda cx, cy, r: M(ell(cx, cy, r, r * 1.04), arch(cx, cy - r * .42, r * .52, r * .88))
g('%', 1220, U(ring(270, 740, 270), ring(950, 260, 270), poly((330, 0), (560, 0), (890, H), (660, H))), 24, 24)
g('/', 620, poly((0, -60), (240, -60), (620, 1060), (380, 1060)), 0, 0)
ch = lambda x, d: poly((x, 500), (x + 230, 820), (x + 400, 820), (x + 190, 500), (x + 400, 180), (x + 230, 180)) if d < 0 else poly((x + 400, 500), (x + 170, 820), (x, 820), (x + 210, 500), (x, 180), (x + 170, 180))
g('«', 740, U(ch(0, -1), ch(340, -1)), 20, 20); g('»', 740, U(ch(0, 1), ch(340, 1)), 20, 20)
g('½', 1180, U(move(G['1'][1], 0, 430, .57), poly((330, 0), (520, 0), (850, H), (660, H)), move(G['2'][1], 730, 0, .56)), 14, 20)
g('−', 720, rect(0, 390, 720, 610), 24, 24); g('=', 720, U(rect(0, 560, 720, 770), rect(0, 230, 720, 440)), 24, 24)
LAT = {'A': 'А', 'B': 'В', 'E': 'Е', 'K': 'К', 'M': 'М', 'H': 'Н', 'O': 'О', 'P': 'Р', 'C': 'С', 'T': 'Т', 'X': 'Х'}
for a, b in LAT.items(): G[a] = G[b]
g('I', S, rect(0, 0, S, H)); g('V', 900, M(poly((0, H), (900, H), (640, 0), (260, 0)), trench(450, 420, 190)), 4, 4)

# ---------- сборка ----------
names = {c: ('space' if c == ' ' else 'uni%04X' % ord(c)) for c in G}
order = ['.notdef'] + [names[c] for c in G]
glyf, hmtx, cmap = {}, {}, {}
pen = TTGlyphPen(None); glyf['.notdef'] = pen.glyph(); hmtx['.notdef'] = (500, 0)
for c, (w, p, l, r) in G.items():
    p = Path(p); p.simplify(fix_winding=True, keep_starting_points=False, clockwise=True)
    t = TTGlyphPen(None); q = Cu2QuPen(TransformPen(t, (1, 0, 0, 1, l, 0)), max_err=.6, reverse_direction=False); p.draw(q)
    glyf[names[c]] = t.glyph(); hmtx[names[c]] = (int(w + l + r), l); cmap[ord(c)] = names[c]
    if c.lower() != c: cmap[ord(c.lower())] = names[c]
fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(order); fb.setupCharacterMap(cmap); fb.setupGlyf(glyf)
fb.setupHorizontalMetrics({k: (v[0], glyf[k].xMin if hasattr(glyf[k], 'xMin') and glyf[k].numberOfContours else 0) for k, v in hmtx.items()})
fb.setupHorizontalHeader(ascent=1000, descent=-200); fb.setupNameTable({'familyName': 'Zal', 'styleName': 'Regular', 'psName': 'Zal-Regular', 'fullName': 'Zal', 'version': 'Version 1.0', 'designer': 'Claude Opus 5.6'})
fb.setupOS2(sTypoAscender=1000, sTypoDescender=-200, sTypoLineGap=0, usWinAscent=1250, usWinDescent=200, sCapHeight=1000, sxHeight=1000)
fb.setupPost()
kern = {('Г', 'Л'): -120, ('Г', 'А'): -120, ('Т', 'А'): -110, ('А', 'Т'): -110, ('Т', 'Л'): -90, ('К', 'Т'): -40, ('Р', 'А'): -70, ('А', 'Ч'): -60, ('У', 'А'): -40, ('Л', 'Т'): 0, ('Т', 'О'): -36, ('О', 'Т'): -36, ('А', 'В'): -10, ('Г', 'О'): -60, ('О', 'Л'): -26, ('О', 'Д'): -26, ('Д', 'О'): 0, ('Т', 'Ь'): 0, ('Т', 'Е'): 0, ('Р', 'Л'): -40}
fea = 'feature kern {\n' + '\n'.join(f'  pos {names[a]} {names[b]} {v};' for (a, b), v in kern.items() if v) + '\n} kern;'
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
addOpenTypeFeaturesFromString(fb.font, fea)
fb.save(OUT)
print('glyphs', len(G))
