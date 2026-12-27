# Cuts Codex's sheets into single transparent pictures: python3 cut.py <folder with ui-strokes, ui-paper, ui-things, ui-words> <folder for the pictures>
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def read(name):
    return np.asarray(Image.open(os.path.join(SRC, name)).convert('RGB')).astype(np.float32)


def save(a, name, pad=2):
    a = np.clip(a, 0, 255).astype(np.uint8)
    ys, xs = np.where(a[..., 3] > 24)
    box = (max(0, xs.min() - pad), max(0, ys.min() - pad), xs.max() + 1 + pad, ys.max() + 1 + pad)
    Image.fromarray(a).crop(box).save(os.path.join(OUT, name + '.png'))


def ink(a):
    """Takes the white out: what is left is the colour of the ink and how much of it lies there."""
    al = 1 - a.min(2) / 255
    al = np.where(al < 0.02, 0, al)
    k = np.maximum(al, 1e-3)[..., None]
    return np.dstack([(a - 255 * (1 - k)) / k, al * 255])


def part(a, name, x0, y0, x1, y1):
    b = np.zeros_like(a)
    b[y0:y1, x0:x1] = a[y0:y1, x0:x1]
    save(b, name)


def paper(name):
    """Takes the blue out and brings the paper nearer to the grey of the game."""
    a = read(name)
    top = np.maximum(a[..., 0], a[..., 1])
    al = 1 - np.clip((a[..., 2] - top - 10) / 120, 0, 1)
    a[..., 2] = np.minimum(a[..., 2], top * 0.96)
    g = (a @ np.array([.3, .59, .11], np.float32))[..., None]
    return np.dstack([(g + (a - g) * 0.55) * np.array([0.985, 0.99, 0.985], np.float32), al * 255])


a = ink(read('ui-strokes/life.png'))
for (y0, y1), n in zip([(120, 300), (310, 470), (520, 620), (660, 760)], ['red', 'pale', 'grey', 'black']):
    part(a, n, 0, y0, a.shape[1], y1)
for n in ['dead', 'lit', 'place']:
    save(ink(read('ui-words/' + n + '.png')), 'w-' + n)
# The large words of the game: <language>-<word>. The pillar is written alike in Chinese and Japanese.
for l, names in [('zh', 'field pillar won title'), ('ja', 'place field dead lit won title'), ('en', 'place field pillar dead lit won')]:  # the English title: art/name-en.py
    for n in names.split():
        save(ink(read('ui-words-%s/%s.png' % (l, n))), 'w-%s-%s' % (l, n))
for n, f in [('zh-end', 'ui-words-end/zh'), ('ja-end', 'ui-words-end/ja'), ('en-end', 'ui-words-end/en'), ('zh-place', 'ui-words/place'), ('zh-dead', 'ui-words/dead'), ('zh-lit', 'ui-words/lit'), ('ja-pillar', 'ui-words-zh/pillar')]:
    save(ink(read(f + '.png')), 'w-' + n)
a = ink(read('ui-strokes/marks.png'))
for i in range(6):
    part(a, 'm%d' % i, i % 3 * 512, i // 3 * 512, (i % 3 + 1) * 512, (i // 3 + 1) * 512)
a = ink(read('ui-paper/seal.png'))
h, w = a.shape[0] // 2, a.shape[1] // 2
for i in range(4):
    part(a, 'seal%d' % i, i % 2 * w, i // 2 * h, (i % 2 + 1) * w, (i // 2 + 1) * h)
a = read('ui-strokes/wash.png')
d = 255 - a.mean(2)
d = np.clip(d / np.percentile(d, 85), 0, 1)
save(np.dstack([np.full(d.shape, 232.), np.full(d.shape, 228.), np.full(d.shape, 218.), d * 255]), 'wash')
a = read('ui-strokes/steelyard.png')
a = np.dstack([a, np.clip((246 - a.min(2)) / 22, 0, 1) * 255])
part(a, 'rod', 0, 0, a.shape[1], 600)
part(a, 'stone', 720, 610, 1040, a.shape[0])
a = paper('ui-paper/ledger.png')
m = Image.fromarray(((a[..., 3] > 128) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(17)).filter(ImageFilter.MaxFilter(21))
a[..., 3] *= np.asarray(m) / 255
save(a, 'ledger')
a = paper('ui-paper/slips.png')
for i, b in enumerate([(0, 110, 1024, 310), (0, 385, 1024, 750), (0, 790, 245, 1275), (245, 790, 625, 1275), (625, 790, 1024, 1275), (0, 1340, 1024, 1450)]):
    part(a, 'p%d' % i, *b)
THINGS = {
    'ui-things': (4, """sword hook pole maul shears coat-stand lid door coat-body plate-body apron-body old-shoes empty-pan luggage-tag flask mason-bills house-keys
        rivet crumb pillow"""),
    'ui-things-2': (4, """rags-body coat-head coat-arms coat-legs apron-head apron-arms apron-legs plate-head plate-arms plate-legs gown-head gown-body gown-arms gown-legs
        mover-head mover-body mover-arms mover-legs robe-head robe-body"""),
    'ui-things-3': (4, """robe-arms robe-legs lead-tongue leek fish ankle-stone bare-weight pendulum umbrella casement beam-star doorbell thimble jam tomato notch-board rule
        plumb dial letter-up"""),
    'ui-things-4': (2, 'slip-baker slip-last bearer-terms weigher-rules zero-sheet list-monday slip-returned needle-reports prop-orders blank-slips'),
    'ui-things-5': (4, """flask flask-more flask-better hand-scale smoothing-iron lined-head lined-body lined-arms lined-legs clothes-peg ladle casting-spike half-mold caster-head
        caster-body caster-arms caster-legs prop-post paving-shield bearer-head"""),
    'ui-things-6': (3, """bearer-body bearer-arms bearer-legs carry-strap shoe-tag slip-street hem-notes neighbours gate-short square-order seventeen turns fifth-street put-it-here"""),
}
for f, (rows, names) in THINGS.items():
    a = ink(read(f + '/things.png'))
    h, w = a.shape[:2]
    for i, n in enumerate(names.split()):
        part(a, 't-' + n, round(i % 5 * w / 5), round(i // 5 * h / rows), round((i % 5 + 1) * w / 5), round((i // 5 + 1) * h / rows))
# Painted anew when the garment itself was made: each a picture of its own, in place of the one in the sheet.
for n in ['plate-head', 'plate-legs', 'coat-head']:
    save(ink(read('ui-' + n + '/things.png')), 't-' + n)
for n in ['coat-body', 'coat-legs', 'apron-body', 'apron-arms', 'apron-legs']:
    save(ink(read('ui-%s/%s.png' % (n.split('-')[0], n))), 't-' + n)
for n, o in {'caster-head': 'caster', 'caster-body': 'caster', 'caster-legs': 'caster', 'bearer-body': 'bearer', 'robe-head': 'hoods'}.items():
    save(ink(read('ui-%s/%s.png' % (o, n))), 't-' + n)
# The bare lead over the heart is as white as the ground and would be a hole: whatever white lies inside the outline becomes pale paint.
# The same for the pale leg wrappings and the pale felt hood.
for n, p in {'plate-body': 'ui-plate-body/things.png', 'bearer-legs': 'ui-bearer/bearer-legs.png', 'mover-head': 'ui-hoods/mover-head.png'}.items():
    a = ink(read(p))
    m = Image.fromarray(((a[..., 3] > 24) * 255).astype(np.uint8))
    ImageDraw.floodfill(m, (0, 0), 128)
    k = a[..., 3:] / 255
    save(np.where(np.asarray(m)[..., None] != 128, np.dstack([a[..., :3] * k + np.array([226, 222, 212]) * (1 - k), np.full(k.shape, 255.)]), a), 't-' + n)
