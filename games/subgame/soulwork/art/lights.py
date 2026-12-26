"""Houses and lit windows on the low pan of the horizon:  python3 soulwork/art/lights.py <assets/far/lead.png>

far.py makes the picture, this comes after it, once. From where one can see the pan the town has to be told by its lamps: a few dozen
windows, small, uneven, and none of them ever flickers. The haze lies before them too, so they are painted larger and stronger than they look."""
import random, sys
import numpy as np
from PIL import Image, ImageDraw

F = 4  # drawn so many times larger
path = sys.argv[1]; im = Image.open(path).convert('RGBA'); w, h = im.size; a = np.asarray(im).astype(float)
if ((a[..., 0] > 200) & (a[..., 2] < 60) & (a[..., 3] > 200)).any(): sys.exit('lights.py: the lamps are lit already')
rnd = random.Random(7); solid = a[..., 3] > 200
def top(x):  # the upper edge of the town at this place, chains left out: the first row under which it is closed all the way down for a while
    for y in range(round(h * .74), round(h * .9)):
        if solid[y:y + 16, x].all(): return y if not solid[y - 22:y, max(0, x - 3):x + 4].any() else None
    return None
roof = lambda x: next((q for q in (top(min(w - 1, max(0, round(x) + o))) for o in (0, 5, -5, 10, -10, 15, -15)) if q), None)
houses = Image.new('L', (w * F, h * F)); d = ImageDraw.Draw(houses); lamps = Image.new('L', (w * F, h * F)); e = ImageDraw.Draw(lamps)
def window(x, y, s): e.rectangle([(x - s / 2) * F, (y - s * .7) * F, (x + s / 2) * F, (y + s * .7) * F], fill=255)
# Narrow houses behind the great roofs: gables of all heights that lean a little, some with a lamp under the roof.
x = w * .13
while x < w * .87:
    y = roof(x); wide = rnd.uniform(5, 14); tall = rnd.uniform(3, 17) * (1 - .55 * abs(x / w - .5) * 2); lean = rnd.uniform(-1, 1)
    if y:
        p = [(x - wide / 2, y + 8), (x - wide / 2 + lean, y - tall), (x - wide / 2 - 1.5 + lean, y - tall), (x + lean * 1.5, y - tall - wide * .62), (x + wide / 2 + 1.5 + lean, y - tall), (x + wide / 2 + lean, y - tall), (x + wide / 2, y + 8)]
        d.polygon([(u * F, v * F) for u, v in p], fill=255)
        if rnd.random() < .7 and tall > 6: window(x + lean + rnd.uniform(-1, 1), y - tall * .45, rnd.uniform(2.6, 3.4))
    x += wide * rnd.uniform(.9, 2.1)
# Windows in the town itself, in loose rows, fewer towards the rim.
for _ in range(400):
    x, y = rnd.uniform(w * .14, w * .86), rnd.uniform(h * .79, h * .868); t = roof(x)
    if t and y > t + 6 and abs(x - w / 2) < w * .36 and not np.asarray(lamps.crop([round((x - 5) * F), round((y - 6) * F), round((x + 5) * F), round((y + 6) * F)])).any(): window(x, y, rnd.uniform(2.6, 4.2))
    if (np.asarray(lamps)[::F, ::F] > 0).sum() > 760: break
# The windows that were cut out of the painting are lit as well.
hole = np.zeros((h, w), np.uint8)
for y in range(round(h * .77), round(h * .88)):
    for x in range(round(w * .2), round(w * .8)):
        if solid[y, x] or hole[y, x]: continue
        spot, new = {(y, x)}, [(y, x)]
        while new and len(spot) < 40:
            b, c = new.pop()
            for q in ((b + 1, c), (b - 1, c), (b, c + 1), (b, c - 1)):
                if q not in spot and not solid[q]: spot.add(q); new.append(q)
        if len(spot) < 40:
            for q in spot: hole[q] = 255
hole = Image.fromarray(hole)
small = lambda q: np.asarray(q.resize((w, h), Image.BOX)).astype(float)[..., None] / 255
k, l = small(houses), np.maximum(small(lamps), small(hole)); rgb, al = a[..., :3], a[..., 3:] / 255
over = k * (1 - al); al2 = al + over; rgb = np.where(al2 > .01, (rgb * al + np.array([6, 6, 6.]) * over) / np.maximum(al2, .01), rgb)
rgb = rgb * (1 - l) + np.array([255, 164, 0.]) * l; al2 = np.maximum(al2, l)
Image.fromarray(np.dstack([rgb, al2 * 255]).round().clip(0, 255).astype(np.uint8)).save(path, optimize=True); print('lead', w, h)
