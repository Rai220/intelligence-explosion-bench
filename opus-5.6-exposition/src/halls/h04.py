import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
# Зал 4. EV -2. «Бесконечность за два года»: аркада Зенона, 1 + 1/2 + 1/4 + ... = 2.
start('h04', f=1250, eye=(0, -12, 1.7), vp=(800, 610), groups=('amb', 'key', 'niche', 'door'), clamp=1)
K = 12 / 1250; X = lambda q: (q - 800) * K                  # экран -> метры на стене y=0
SL = '#3E4A66'; W = plaster(SL, bump=1.3); AP = plaster('#F7CFA0', bump=.35, vary=.04); BR = flat('#E3A94C', .35, .6); GOLD = flat('#FFC765', .42, .5)
YEAR = 620 * K; x0 = X(180); XL = X(1420); N = 9; bv = .004; HW = 8.6
# ---- пол: одно тёмное зеркало без швов
box(-16, 16, -13, 9, -.3, 0, polished('#1C2233', .085, wave=.0003), 0)
ops, S = [], []
for n in range(N):
    s = YEAR / 2 ** n; a = x0 + sum(YEAR / 2 ** i for i in range(n)); S.append((a, s, a + s / 2, .92 * s))
dx, dw, dh = X(1490), 84 * K, 250 * K
wall(-16, 16, 0, HW, 0, .03, [archp(c, w, .95 * w, 0, 96) for _, _, c, w in S] + [archp(dx, dw, dh, 0, 96)], W, bv)
# ---- ниши-апсиды: откос, полукупол, скрытый свет (каждая следующая вдвое ярче)
def apse(c, w, y, r):
    zc = .45 * w; P = [(r, -.002), (r, zc)] + [(max(1e-4, r * math.cos(t)), zc + r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 72)[1:]]
    return lathe(P, (c, y, 0), AP, 144, 3.2, a0=0, a1=math.pi)
def glyph(s, c, y, z, hmax, wmax, depth, mat):
    o = text(s, hmax, (0, y, z), depth, mat, bevel=min(.012, depth * .12)); xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]; q = min(1, wmax / (max(xs) - min(xs))); m = (max(xs) + min(xs)) / 2
    return place(o, (c - m * q, y * (1 - q), z * (1 - q)), (0, 0, 0), q)
GL = plaster('#2E3854', bump=.6); L0 = .62; R.sc.cycles.caustics_reflective = False      # без каустики от пола: иначе пятна в нишах
for n, (a, s, c, w) in enumerate(S):
    t = .10 * w; prism(archp(c, w * 1.075, .9875 * w, 0, 96), [[(p, q if q > 0 else .0003) for p, q in archp(c, w, .95 * w, 0, 96)]], t, 'y', (0, .028 + t / 2, 0), .0005, W)
    y = .028 + t; apse(c, w, y - .002, .53 * w)
    area((c, y + .03 * w, .945 * w), (c, y + .30 * w, 0), .34 * w, .55 * L0 * 2 ** n * w * w, '#FF9C52', 'niche', .03 * w)      # лампа за губой арки
    area((c, y + .335 * w, .11 * w), (c, y + .56 * w, .27 * w), .30 * w, 1.5 * L0 * 2 ** n * w * w, '#FFAA5E', 'niche', .04 * w, spread=155)      # лампа за цифрой
    if n < 4: glyph(['1', '½', '1/4', '1/8'][n], c, y + .20 * w, 0, .46 * w, .54 * w, .11 * w, GL)
    if n < 4: anchor(f'a{n + 1}', (c, -.02, 0))
# ---- шкала времени в полу и предел «два года»
box(x0 - .012, XL + .012, -.46, -.43, -.01, .004, BR, .001)
for a, s, _, _ in S[:7]: q = min(.012, s * .05); box(a - q, a + q, -.43, -.002, -.01, .004, BR, .001)
zt = 1.7 + (610 - 470) * K; box(XL - .02, XL + .02, -.03, .0, 0, zt, BR, .004); box(XL - .007, XL + .007, -.034, -.028, 0, zt, emit('#FFC67E', 3), 0, group='niche'); box(XL - .012, XL + .012, -.46, 0, -.01, .005, BR, .001); sphere((XL, -.02, zt + .03), .045, BR, 48); anchor('limit', (XL, -.02, zt + .075))
# ---- заголовок
def title(s, Y):
    o = text(s, 48 * K, (0, -.075, 1.7 + (610 - Y) * K), .075, GOLD, align='LEFT', track=1.05, bevel=.008); xs = [(o.matrix_world @ v.co).x for v in o.data.vertices]; print('RENDER title', s, 'px %.0f' % ((max(xs) - min(xs)) / K)); return o, min(xs), max(xs)
o1, a1, b1 = title('БЕСКОНЕЧНОСТЬ', 176); q = 548 * K / (b1 - a1)
place(o1, (X(851) - a1 * q, 0, 0), (0, 0, 0), (q, 1, 1)); o2, a2, b2 = title('ЗА ДВА ГОДА', 250); place(o2, (X(851) - a2 * q, 0, 0), (0, 0, 0), (q, 1, 1))
# ---- портал
prism(archp(dx, dw * 1.5, dh * 1.2), [[(p, q if q > 0 else .0003) for p, q in archp(dx, dw, dh, 0, 96)]], .5, 'y', (0, .028 + .25, 0), .001, W); portal(dx, .5, dw, dh, 0, '#FFB468', 1.0, 14)
# ---- свет
ambient('#2B3F70', .16, 'amb'); area((-17, -5.5, 12), (1, 0, 3), 2.0, 2400, '#B4C4F4', 'key'); spot((-3, -7, 9.5), (X(1100), 0, 5.6), 800, '#ECEEFA', 48, 1, .15, 'key'); sun((.9, .34, -.62), .46, '#BFCBF0', .8, 'key')
cat('sit_left', (S[0][2] + .27 * S[0][3], .75, 0), 8, .50, eyes='#D9F5A0', group='niche')
R.meta['text'] = [[850, 280, 1400, 470]]
render(grade=dict(auto=.065, scot=.2, sat=1.12, bloom=.12, contrast=1.08))
