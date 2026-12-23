# Draws the little map of every track out of blender/world.json (written by make-world.mjs):
#   python3 make-maps.py
# The map lies in a square; one side is the longer extent of the track plus a margin, as hud.ts expects it.
import json, os
from PIL import Image, ImageDraw
here = os.path.dirname(os.path.abspath(__file__))
SIDE, BIG = 480, 4
for name, t in json.load(open(os.path.join(here, 'blender', 'world.json')))['tracks'].items():
    pts = [(m[0], m[2]) for m in t['marks']]
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    cx, cz, size = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2, max(max(xs) - min(xs), max(zs) - min(zs)) / 0.86
    n = SIDE * BIG
    put = lambda p: ((p[0] - cx) / size * n + n / 2, n / 2 - (p[1] - cz) / size * n)
    img = Image.new('RGBA', (n, n), (18, 51, 60, 0))
    d = ImageDraw.Draw(img)
    line = [put(p) for p in pts] + [put(pts[0]), put(pts[1])]
    for width, color in ((44, (18, 51, 60, 255)), (24, (255, 243, 220, 255))):
        d.line(line, fill=color, width=width * BIG // 2, joint='curve')
        for x, y in line[::2]:
            r = width * BIG / 4
            d.ellipse((x - r, y - r, x + r, y + r), fill=color)
    x, y = put(pts[0])
    d.rectangle((x - 16 * BIG, y - 3 * BIG, x + 16 * BIG, y + 3 * BIG), fill=(238, 108, 53, 255))
    img.resize((SIDE, SIDE), Image.LANCZOS).save(os.path.join(here, 'assets', f"map-{name}.png"))
    print(name, round(cx, 1), round(cz, 1), round(size, 1))
