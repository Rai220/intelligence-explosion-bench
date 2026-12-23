import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
import kit
# Зал 18. EV 12. «5%»: шафрановый куб из двадцати арок на пустой площади. Девятнадцать светятся, одна — чёрная пустота.
start('h18', f=1300, eye=(0, -26, 1.7), vp=(560, 690), groups=('amb', 'sun', 'door'))     # точка схода сдвинута влево: видна боковая грань куба
rng = np.random.default_rng(18); BY = 1.7 * 1300 / 62 - 26; K = 1300 / (BY + 26)         # плоскость фасада и её масштаб, пикс/м
X0, Y0, DX, DY, OW, OH = 846, 142, 130, 152, 92, 122; VOID = (1, 3); DOOR = (3, 4); T = 1.15; LOG = 2.5
bx = lambda X: at_px(X, 0, BY)[0]; bz = lambda Y: at_px(0, Y, BY)[2]
SAFF = plaster('#F3AE14', vary=.06, bump=1.4); INNER = plaster('#FFF0C4', vary=.04); GROUND = plaster('#BE6A58', .8, .10, 1.2); LINE = plaster('#D99A7C', .8); TITLE = plaster('#F6E9D2', vary=.04, bump=1.2)
BLACK = flat('#000000', 1, 0); SUN = (.66, 1, -.54)

# ---------- небо: глубокий бирюзовый верх держит текст, у горизонта бледная зеленоватая желтизна
sky([(0, '#F5E88E'), (.022, '#EADF8E'), (.045, '#C3D092'), (.072, '#79AE95'), (.103, '#2F7C85'), (.16, '#17646F'), (.28, '#0B4655'), (1, '#07323F')], .85, 'amb'); next(n for n in R.world.node_tree.nodes if n.type == 'VALTORGB').color_ramp.interpolation = 'B_SPLINE'

# ---------- куб
x0, x1, w = bx(808), bx(1496), OW / K; top = bz(104)
cell = {}
for r in range(4):
    for c in range(5):
        zb = 0 if r == 3 else bz(Y0 + DY * r + OH); cell[r, c] = (bx(X0 + DX * c + OW / 2), zb, bz(Y0 + DY * r) - zb)
wall(x0, x1, 0, top, BY, T, [archp(cx, w, h, zb, 64) for cx, zb, h in cell.values()], SAFF, .03)
e = .004; box(x0 - e, x0 + .5, BY + .04, BY + 14, 0, top - .02, SAFF, 0); box(x1 - .5, x1 + e, BY + .04, BY + 14, 0, top - .02, SAFF, 0); box(x0 + .02, x1 - .02, BY + .04, BY + 14, top - .45, top + e, SAFF, 0)
box(x0 + .4, x1 - .4, BY + T + LOG, BY + T + LOG + .4, 0, top - .1, INNER, 0)
for r in range(3): zb = cell[r, 0][1]; box(x0 + .3, x1 - .3, BY + T - .05, BY + T + LOG + .1, zb - .5, zb, INNER, .02)
cx, zb, h = cell[VOID]                                                                   # пустота: даже откосы не отражают свет
prism(archp(cx, w + .02, h + .01, zb - .005, 64), [archp(cx, w - .03, h - .025, zb + .012, 64)], T, 'y', (0, BY + T / 2 + .035, 0), .002, BLACK); box(cx - w / 2 - .04, cx + w / 2 + .04, BY + T + .03, BY + T + .08, zb - .1, zb + h + .1, BLACK, 0)
glow = kit._mat('glow')[0]; nt = glow.node_tree
bs = nt.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*hexc('#FFEFC0'), 1); bs.inputs['Roughness'].default_value = .9; bs.inputs['Emission Color'].default_value = (*hexc('#FFD024'), 1); bs.inputs['Emission Strength'].default_value = .85
box(x0 + .5, x1 - .5, BY + T + LOG - .02, BY + T + LOG + .1, 0, top - .5, glow, 0, group='sun')                                        # задняя стена лоджий сама немного светится
anchor('void', (cx, BY, zb + h / 2), r=round(OW / 2, 1))
dx, _, dh = cell[DOOR]; portal(dx, BY + .55, w, dh, 0, '#FFF3BC', 3.0, 300)

# ---------- площадь и заглавие
box(-900, 900, -40, 2500, -.4, 0, GROUND, 0)
for i in range(-14, 22): box(i * 5.5 + 2.70, i * 5.5 + 2.80, -40, 160, -.1, .004, LINE, 0)     # светлые швы сходятся к горизонту
for i in range(-6, 16): box(-160, 160, i * 5.5 - .06, i * 5.5 + .06, -.1, .0045, LINE, 0)
TY = 1.7 * 1300 / 70 - 26; k = (TY + 26) / 1300; o = text('5%', 250 * k, (0, TY, 0), 2.1, TITLE, bevel=.05); bb = [o.matrix_world @ Vector(q) for q in o.bound_box]; a, b = min(q.x for q in bb), max(q.x for q in bb); print('TXT ширина px', (b - a) / k)
o.matrix_world = Matrix.Translation(((110 - 560) * k, 0, 0)) @ Matrix.Diagonal((500 * k / (b - a), 1, 1, 1)) @ Matrix.Translation((-a, 0, 0)) @ o.matrix_world; anchor('five', ((360 - 560) * k, TY, 125 * k))

# ---------- тень человека, которого нет в кадре: контур задан на экране, спроецирован на землю и поднят навстречу солнцу
A, B = np.array([-75., 846.]), np.array([650., 797.])                                    # ступни и макушка тени
half = [(0, 15), (.30, 14), (.32, 19), (.55, 17), (.66, 19), (.755, 23), (.79, 22), (.815, 11), (.84, 6.5), (.862, 7), (.885, 11.5), (.915, 14), (.945, 14), (.97, 12), (.988, 8.5), (1, 3)]
u = np.linspace(0, 1, 160); hw = np.interp(u, *zip(*half)); hw = np.convolve(np.pad(hw, 2, 'edge'), np.ones(5) / 5, 'valid'); gap = np.where(u < .29, 1.5 + 5 * (1 - u / .29), 0)   # просвет между ног
def lift(uu, v):
    X, Y = A + (B - A) * uu; Y += v; d = 1.7 * 1300 / (Y - 690); g = np.array([(X - 560) * d / 1300, d - 26, 0.]); t = (g[0] + 9.5) / SUN[0]; return g - np.array(SUN) * t
for sg in (-1, 1):
    n = len(u); V = np.array([lift(a, sg * g) for a, g in zip(u, gap)] + [lift(a, sg * q) for a, q in zip(u, hw)]); mesh_np(V, np.array([(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]), flat('#201418'), hide_camera=True)

# ---------- даль: башня, поезд с дымком, двое прохожих
def far(X, Y, y): return at_px(X, Y, y)
BRICK = plaster('#C8472A'); q = far(1560, 690, 120); r0 = 23 * 146 / 1300; tz = far(0, 452, 120)[2]
cyl((q[0], 120, 0), r0, tz * .8, BRICK, 96, .1); cyl((q[0], 120, tz * .8), r0 * 1.18, tz * .03, TITLE, 96, .05); cyl((q[0], 120, tz * .83), r0 * .72, tz * .13, BRICK, 96, .1); lathe([(r0 * .85, 0), (.01, tz * .07)], (q[0], 120, tz * .96), TITLE, 96)
box(-900, 900, 330, 332, 0, 3.6, plaster('#B86A3C'), 0); TR = flat('#231A1C'); s = 326 / 1300
for i, X in enumerate((712, 694, 677, 660)): q = far(X, 690, 300); box(q[0] - 7 * s, q[0] + 7 * s, 299, 302, 3.4, 3.4 + (9 if i else 7) * s, TR, 0)
q = far(717, 690, 300); cyl((q[0], 300, 3.4 + 7 * s), 1.6 * s, 6 * s, TR, 24)
for i in range(9): sphere((q[0] - i * 3.4 * s, 300, 3.4 + (17 + i * 2.6 + rng.uniform(-1, 1)) * s), (2.2 + i * .75) * s, plaster('#FFF7E6'), 32)
def man(X, Y, H):
    d = 1.7 * 1300 / (Y - 690); lathe([(.001, 0), (.20, 0), (.17, .7), (.24, 1.25), (.20, 1.45), (.06, 1.52), (.11, 1.62), (.11, 1.74), (.001, 1.82)], ((X - 560) * d / 1300, d - 26, 0), flat('#2A1C22'), 32)
man(1586, 716, 1.8); man(1598, 717, 1.8)
cat('sit_up_back', ((1128 - 560) * 16.7 / 1300, 16.7 - 26, 0), 150, .58)

# ---------- свет
sun(SUN, 4.6, '#FFEBC8', .45, 'sun')
R.meta['text'] = [[96, 96, 720, 430]]; R.meta['grid'] = dict(x0=X0, y0=Y0, dx=DX, dy=DY, w=OW, h=OH, cols=5, rows=4, void=list(VOID), door=list(DOOR))
render(grade=dict(auto=.24, expo=.1, sat=1.1, bloom=.06, contrast=1.08))
