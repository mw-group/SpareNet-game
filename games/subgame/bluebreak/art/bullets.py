# Draws the sheet of bullets: python3 art/bullets.py  (needs Pillow). One picture for all, so that they can be drawn together.
# Drawn on cells of 96 and saved at 64: on a phone a pixel of the file is then about a pixel of the screen.
# Rows: bead, ring, seed, drop (each in rose, amber, violet, white-hot), then the hero's own shots. Everything points to the right.
# A bullet must be seen at once on any ground: white heart, strong colour, dark rim. Own shots are cool, thin and quiet.
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

CELL, UP, FULL = 64, 6, 96
S = FULL * UP
COLORS = [(255, 54, 112), (255, 150, 20), (176, 84, 255), (255, 92, 48)]
DARK = [(74, 6, 34), (84, 34, 0), (40, 10, 84), (86, 14, 4)]

def ellipse(d, w, h, fill, dx=0):
    c = S / 2
    d.ellipse([c + (dx - w / 2) * UP, c - h / 2 * UP, c + (dx + w / 2) * UP, c + h / 2 * UP], fill=fill)

def drop(d, length, width, fill):
    c, pts = S / 2, []
    r = width / 2
    for i in range(41):
        t = -math.pi / 2 + math.pi * i / 40
        pts.append((c + (length / 2 - r + r * math.cos(t)) * UP, c + r * math.sin(t) * UP))
    pts.append((c - length / 2 * UP, c))
    d.polygon(pts, fill=fill)

def cell(paint):
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    paint(ImageDraw.Draw(im))
    return im.resize((CELL, CELL), Image.LANCZOS)

def light(c, k): return tuple(round(v + (255 - v) * k) for v in c)

def bead(c, k):
    def p(d):
        ellipse(d, 78, 78, k + (235,)); ellipse(d, 68, 68, c + (255,)); ellipse(d, 50, 50, light(c, 0.45) + (255,)); ellipse(d, 38, 38, (255, 255, 255, 255))
    return p
def ring(c, k):
    def p(d):
        ellipse(d, 86, 86, k + (235,)); ellipse(d, 76, 76, (255, 255, 255, 255)); ellipse(d, 60, 60, c + (255,)); ellipse(d, 30, 30, (255, 255, 255, 255))
    return p
def seed(c, k):
    def p(d):
        ellipse(d, 90, 42, k + (235,)); ellipse(d, 80, 32, c + (255,)); ellipse(d, 58, 17, (255, 255, 255, 255))
    return p
def dropped(c, k):
    def p(d):
        drop(d, 90, 54, k + (235,)); drop(d, 76, 44, c + (255,)); drop(d, 46, 26, (255, 255, 255, 255))
    return p
def own(shape):
    def p(d):
        blue, white = (86, 196, 255), (232, 250, 255)
        if shape == 0: ellipse(d, 88, 22, blue + (150,)); ellipse(d, 70, 11, white + (235,), 6)
        if shape == 1: ellipse(d, 60, 34, (96, 236, 190, 150)); ellipse(d, 44, 18, (236, 255, 246, 235), 4)
        if shape == 2: drop(d, 84, 30, (255, 226, 120, 170)); drop(d, 56, 14, (255, 252, 230, 240))
        if shape == 3: ellipse(d, 90, 60, blue + (110,)); ellipse(d, 74, 34, white + (225,), 6)
    return p

sheet = Image.new('RGBA', (CELL * 4, CELL * 5), (0, 0, 0, 0))
for row, make in enumerate([bead, ring, seed, dropped]):
    for col in range(4): sheet.paste(cell(make(COLORS[col], DARK[col])), (col * CELL, row * CELL))
for col in range(4): sheet.paste(cell(own(col)), (col * CELL, 4 * CELL))
sheet.save(Path(__file__).parent.parent / 'assets' / 'bullets.png')
