import json, sys, numpy as np
from export import tone_lut
x, y = tone_lut('AgX - Medium High Contrast'); lx = np.log2(x); y = (y - 0) ; yy = np.linspace(0, 1, 1024); ymax = y.max(); inv = np.interp(yy, y, lx); inv = np.where(yy > ymax, lx[-1], inv); inv = np.minimum(inv, 5.5); i0 = np.argmax(y > y[0] + 1e-5); inv = np.maximum(inv, lx[i0])
json.dump(dict(fwd=[round(float(v), 5) for v in y], inv=[round(float(v), 4) for v in inv]), open(sys.argv[1], 'w'), separators=(',', ':')); print('ymin', y[0], 'ymax', ymax, 'mid', np.interp(np.log2(.18), lx, y))
