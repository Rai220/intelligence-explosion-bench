import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
# Зал 14. EV 8. «Три года за один»: десять арок одна в другой, радуга из штукатурки со скрытым светом.
start('h14', f=1200, eye=(0, -12, 1.65), vp=(1060, 600), groups=('amb', 'key', 'ribs', 'door'), clamp=5)
N, D1, D10, T, UP = 10, 9.9, 21.4, .74, .05             # арок, расстояния до первой и десятой, толщина плиты, высота порога
COL = ['#CF5A3C', '#EC7355', '#EC8090', '#F5A083', '#F8B25E', '#F6D95F', '#BFE083', '#86DBB2', '#86D3E6', '#93C1F5']
CREAM = plaster('#FAE9D2', vary=.035, bump=1.2)
# размеры задаём на экране: ширина и верх арок сжимаются чуть быстрее линейного, чтобы кольца к центру становились тоньше
A = []
for i in range(N):
    t = i / (N - 1); w = .5 * (840 + (100 - 840) * t) + .5 * 840 * (100 / 840) ** t; u = (840 - w) / 740; d = D1 + (D10 - D1) * t; k = 1200 / d; z0 = UP * (i + 1); top = 1.65 + (600 - (54 + 382 * u)) / k
    A.append(dict(y=d - 12, k=k, w=w / k, r=w / k / 2, z0=z0, h=top - z0, zs=top - w / k / 2))
def arc(a, r, y, n=72): return [(-r, y, a['z0'])] + [(r * math.cos(q), y, a['zs'] + r * math.sin(q)) for q in np.linspace(math.pi, 0, n)] + [(r, y, a['z0'])]

# --- зал ---
Y1 = A[0]['y']; yw = Y1 + .26; ro = A[0]['r'] + 46 / A[0]['k']
box(-18, 9, -14, yw + .1, -.3, 0, polished('#EBC9AE', .13, vary=.05, wave=.0002, tile=2.4, grout=.008), 0)
wall(-18, 9, 0, 11, yw, .45, [archp(0, 2 * ro - .06, A[0]['zs'] + ro - .03)], CREAM, .02)
box(8, 9, -14, yw, 0, 11, CREAM, 0)
# кожух вокруг анфилады, чтобы свет не протекал в щели
for b in ((-5.6, -5.2, Y1 + .5, 11, 0, 9), (5.2, 5.6, Y1 + .5, 11, 0, 9), (-5.6, 5.6, Y1 + .5, 11, 8.6, 9)): box(*b, plaster('#E9C7A8'), 0)

# --- десять арок, пороги, скрытый свет ---
gold = metal('#F0B040', .3)
for i, a in enumerate(A):
    m = plaster(COL[i], .85, .035, .8); y = a['y']; op = archp(0, a['w'], a['h'], a['z0'], 128)
    if i == 0: prism(archp(0, 2 * ro, A[0]['zs'] + ro, 0, 128), [[(p, q if q > a['z0'] + 1e-4 else .0005) for p, q in op]], T, 'y', (0, y + T / 2, 0), .03, m)
    else: wall(-5.3, 5.3, 0, 8.8, y, T, [op], m, .025)
    box(-5.25 if i else -ro, 5.25 if i else ro, y - .03, (A[i + 1]['y'] if i < N - 1 else 12) + .3, -.2, a['z0'], flat(COL[i], .27, .5), .015)
    if i < N - 1: tube(arc(a, a['r'] + .10, y + T + .06), .03, emit(['#FFE3C0', '#FFE9D0', '#FFF2E0'][min(2, i // 3)], 22 * (1 + .15 * i)), res=3, group='ribs')
    if i in (2, 9): tube(arc(a, a['r'] + .012, y - .012, 160), .045 if i == 2 else .05, gold)
Z = A[9]; portal(0, Z['y'] + T + .12, Z['w'], Z['h'], Z['z0'], '#FFEBC4', 11, 150)

# --- заголовок ---
def fit(s, X0, X1, Y0, Y1, y, depth, mat, bevel=.02):
    """строка точно в экранный прямоугольник"""
    x0, _, z1 = at_px(X0, Y0, y); x1, _, z0 = at_px(X1, Y1, y); o = text(s, z1 - z0, (0, y, z0), depth, mat, track=1.0, bevel=bevel); bb = [(o.matrix_world @ Vector(c)).x for c in o.bound_box]
    q = (x1 - x0) / (max(bb) - min(bb)); print('FIT', s, round(q, 3)); o.matrix_world = Matrix.Translation((x0, 0, 0)) @ Matrix.Diagonal((q, 1, 1, 1)) @ Matrix.Translation((-min(bb), 0, 0)) @ o.matrix_world; return o
ML = plaster('#C24A2E', .6, .04); fit('ТРИ ГОДА', 92, 532, 112, 204, yw - .30, .28, ML); fit('ЗА ОДИН', 92, 532, 226, 330, yw - .30, .28, ML)

# --- кот переступает порог третьей арки ---
cat('walk', (-1.35, A[2]['y'] - .42, A[1]['z0']), 105, .50)

# --- свет ---
ambient('#C2C8F4', .34, 'amb'); area((-5, -9, 10), (-1, -1, 2), 7, 420, '#FFE6CC', 'amb')
area((-5.5, yw - 1.7, 10.4), (-5.5, yw, 5.5), 9, 420, '#FFE2BE', 'key', 1.0)                 # скользящий свет по стене сверху
sun((.52, .90, -.48), 8.5, '#FFE3B8', 2.2, 'key')
a3, a10 = A[2], A[9]; q = math.pi * .75
anchor('y3', (a3['r'] * math.cos(q), a3['y'], a3['zs'] + a3['r'] * math.sin(q))); anchor('y10', (a10['r'] * math.cos(q), a10['y'], a10['zs'] + a10['r'] * math.sin(q))); anchor('floor3', (-a3['r'], a3['y'], a3['z0']))
R.meta['floor'] = Z['z0']; R.meta['text'] = [[90, 370, 540, 800]]
# экранная геометрия всех арок: центр, радиус, линия пят, порог
R.meta['arches'] = [dict(x=1060, r=round(b['r'] * b['k'], 1), spring=round(px(0, b['y'], b['zs'])[1], 1), floor=round(px(0, b['y'], b['z0'])[1], 1), z=round(b['y'] + 12, 3)) for b in A]
render(grade=dict(auto=.24, expo=1.05, bloom=.06, contrast=1.15))
