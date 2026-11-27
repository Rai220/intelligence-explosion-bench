import sys, os, json
from PIL import Image
pv, out = sys.argv[1], sys.argv[2]
order = json.load(open(sys.argv[3]))['order']
ids = sys.argv[4:] or order
for k in range(0, len(ids), 4):
    sheet = Image.new('RGB', (1920, 1080), (40, 40, 40))
    for j, sid in enumerate(ids[k:k+4]):
        f = os.path.join(pv, 'shots', sid + '.png')
        if not os.path.exists(f): continue
        im = Image.open(f).convert('RGB').resize((956, 538))
        sheet.paste(im, ((j % 2) * 964, (j // 2) * 542))
    sheet.save(os.path.join(out, 'sheet-%02d.png' % (k // 4 + 1)))
    print('sheet-%02d:' % (k // 4 + 1), ', '.join(ids[k:k+4]))
