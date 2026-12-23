import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from kit import *
# Зал 2. EV -4. «Последнее изобретение»: незажжённая спичка под колпаком в лунном луче.
start('h02', f=1250, eye=(0, -11, 1.65), vp=(800, 560), groups=('moon', 'second', 'door'), fog=True, clamp=3)
W = plaster('#A9B0BD', bump=1.3); F = polished('#474C59', .10, tile=2.2); YW = 5.2; k = 16.2 / 1250
box(-16, 18, -14, 9, -.3, 0, F, 0); hx, hy = 1.62, -2.0
cx = (1418 - 800) * k; P = archp(cx, 1.35, 3.1); wall(-16, 18, 0, 8.6, YW, .7, [P], W, .03); box(-14.4, -10.4, -14, 6, 0, 8.6, W, 0); box(11.0, 18, -14, 6, 0, 8.6, W, 0)
prism(rectp(-16, -14, 18, 6), [circp(hx - 2.35, hy - 1.5, 1.0)], .5, 'z', (0, 0, 8.6), .02, W)      # потолок с окулюсом
# пьедестал, колпак, спичка
ST = stone('#C9CDD6', .3); lathe([(.001, 0), (.78, 0), (.78, .07), (.66, .12), (.63, .80), (.70, .85), (.76, .89), (.76, .96), (.001, .96)], (hx, hy, 0), ST, 192)
lathe([(.001, 0), (.66, 0), (.66, .05), (.62, .08), (.001, .08)], (hx, hy, .96), wood('#3A2A22', .3), 160); z = 1.04; r = .53
outer = [(r, 0), (r, .62)] + [(r * math.cos(a), .62 + r * math.sin(a)) for a in np.linspace(0, math.pi / 2 - .02, 48)][1:]; inner = [(max(.001, a - .010), b if i < 2 else b - .010) for i, (a, b) in enumerate(outer)]
lathe(outer + inner[::-1], (hx, hy, z), glass('#F2F8FF'), 192, smooth=2.5); sphere((hx, hy, z + .62 + r + .05), .06, glass(), 64); tube([(hx + (r + .008) * math.cos(a), hy + (r + .008) * math.sin(a), z + .012) for a in np.linspace(0, TAU, 97)[:-1]], .016, metal('#D9C08A', .25), True)
cyl((hx, hy, z), .15, .05, metal('#D9C08A', .25), 64); o = box(-.024, .024, -.024, .024, 0, .80, wood('#EBCB97', .6), .004); o.matrix_world = Matrix.Translation((hx, hy, z + .04)) @ Matrix.Rotation(.5, 4, 'Z')
b = flat('#B3221A', .75); sphere((hx, hy, z + .845), .052, b, 64, 1.55); anchor('match', (hx, hy, z + .85))
# рельефный заголовок на стене
hh = 58 * k; T = plaster('#C4CBD8', bump=.8)
for i, s in enumerate(('ПОСЛЕДНЕЕ', 'ИЗОБРЕТЕНИЕ')): text(s, hh, at_px(104, 146 + i * 72, YW)[0:1] + (YW - .22,) + (at_px(104, 146 + i * 72, YW)[2],), .24, T, 'LEFT', bevel=.014)
area((at_px(330, 0, YW)[0], YW - 1.5, 8.35), (at_px(330, 0, YW)[0], YW, 6.2), 9, 46, '#C9DAFF', 'moon', .3, spread=95)
sun((2.35, 1.5, -7.2), 11, '#C6D7FF', .7, 'moon'); fog(-10.3, 10.9, -9, 5.15, 0.02, 8.3, .032, '#CFE0FF', .35)
spot((-3.0, -6, 8.2), at_px(480, 545, YW), 950, '#BFD2FF', 33, .8, .2, 'second'); ambient('#2A3D66', .11, 'moon'); area((-2, -8, 8), (0, 2, 1), 9, 75, '#7F9CDA', 'moon'); area((hx + 1.6, hy - 2.2, 2.6), (hx, hy, 1.5), .5, 5, '#DCE8FF', 'moon', 1.6)
portal(cx, YW + .75, 1.35, 3.1, 0, '#FFB676', 1.0, 24); cat('sit_left', (hx + 1.75, hy + .5, 0), 28, .50, eyes='#D9F5A0', group='door')
R.meta['text'] = [[104, 250, 700, 440], [240, 440, 720, 640], [104, 690, 740, 760]]
render(grade=dict(auto=.056, scot=.42, bloom=.10, contrast=1.12))
