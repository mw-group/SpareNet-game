#!/usr/bin/env python3
"""Draw the pictures that must be exact: dials, needle, horizon, chart, waves. The painted ones come from art-tool.

    python3 games/subgame/saltwind/make-pictures.py

Needs Pillow and numpy, the fonts in .data/fonts and blender/world.json (make-world.mjs).
"""

import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, 'assets')
root = os.path.join(here, '..', '..', '..')
FONT = os.path.join(root, '.data', 'fonts', 'ofl', 'kaiseitokumin', 'KaiseiTokumin-ExtraBold.ttf')
SIZE, BIG = 336, 4 * 336
CREAM, INK, RED, GREEN, AMBER = '#f7ecd0', '#1c2026', '#e5533a', '#58b26a', '#f0b13c'


def disc(face='#23272f', rim='#4b4f58'):
    im = Image.new('RGBA', (BIG, BIG), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([8, 8, BIG - 8, BIG - 8], fill='#14161b')
    d.ellipse([30, 30, BIG - 30, BIG - 30], fill=rim)
    d.ellipse([74, 74, BIG - 74, BIG - 74], fill='#b98f45')
    d.ellipse([92, 92, BIG - 92, BIG - 92], fill=face)
    return im, d


def at(deg, r):
    a = math.radians(deg)
    return BIG / 2 + math.sin(a) * r * BIG / 2, BIG / 2 - math.cos(a) * r * BIG / 2


def tick(d, deg, r0, r1, w, color=CREAM):
    d.line([at(deg, r0), at(deg, r1)], fill=color, width=w)


def word(d, xy, text, size, color=CREAM):
    d.text(xy, text, font=ImageFont.truetype(FONT, size), fill=color, anchor='mm')


def keep(im, name, size=SIZE):
    im.resize((size, size), Image.LANCZOS).save(os.path.join(out, name + '.png'))


def dials():
    im, d = disc()
    for v in range(0, 361, 10):
        a = -150 + v / 360 * 300
        tick(d, a, 0.83 if v % 60 else 0.76, 0.85, 8 if v % 60 else 16)
        if v % 60 == 0:
            word(d, at(a, 0.6), str(v), 118)
    word(d, (BIG / 2, BIG * 0.36), 'km/h', 82, '#b9b6a6')
    keep(im, 'dial_speed')

    im, d = disc()
    for v in range(0, 50):
        tick(d, v * 7.2, 0.83 if v % 5 else 0.76, 0.85, 8 if v % 5 else 16)
    for v in range(10):
        word(d, at(v * 36, 0.62), str(v), 130)
    word(d, (BIG / 2, BIG * 0.37), 'm × 100', 76, '#b9b6a6')
    keep(im, 'dial_height')

    im, d = disc()
    for v in range(-10, 11):
        a = -90 + v * 15
        tick(d, a, 0.83 if v % 5 else 0.76, 0.85, 8 if v % 5 else 16, GREEN if v > 0 else AMBER if v < 0 else CREAM)
        if v % 5 == 0:
            word(d, at(a, 0.6), str(abs(v)), 124)
    word(d, (BIG * 0.6, BIG * 0.5), 'm/s', 82, '#b9b6a6')
    keep(im, 'dial_climb')

    im, d = disc()
    keep(im, 'dial_back')
    card = Image.new('RGBA', (BIG, BIG), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    for v in range(0, 360, 10):
        tick(d, v, 0.76 if v % 30 else 0.72, 0.84, 8 if v % 30 else 14)
    for k, v in (('N', 0), ('E', 90), ('S', 180), ('W', 270)):
        x, y = at(v, 0.54)
        t = Image.new('RGBA', (240, 240), (0, 0, 0, 0))
        word(ImageDraw.Draw(t), (120, 120), k, 190, RED if k == 'N' else CREAM)
        t = t.rotate(-v, Image.BICUBIC)
        card.alpha_composite(t, (int(x - 120), int(y - 120)))
    keep(card, 'dial_card')
    im = Image.new('RGBA', (BIG, BIG), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = BIG / 2
    d.polygon([(c, c * 0.2), (c - 46, c * 0.36), (c + 46, c * 0.36)], fill=AMBER)
    d.rounded_rectangle([c - 20, c * 0.74, c + 20, c * 1.3], 20, fill=AMBER)
    d.rounded_rectangle([c - 190, c * 0.88, c + 190, c * 0.96], 20, fill=AMBER)
    d.rounded_rectangle([c - 80, c * 1.2, c + 80, c * 1.26], 14, fill=AMBER)
    keep(im, 'dial_plane')

    # The horizon: one frame for every degree of pitch from -24 to 24, clipped to the glass.
    n, cols, s = 49, 7, 240
    sheet = Image.new('RGBA', (cols * s, 7 * s), (0, 0, 0, 0))
    for i in range(n):
        p, k = i - 24, 2
        S = s * k
        f = Image.new('RGBA', (S, S), (0, 0, 0, 0))
        d = ImageDraw.Draw(f)
        y = S / 2 + p * S / 78
        d.rectangle([0, 0, S, y], fill='#4c9fd0')
        d.rectangle([0, y, S, S], fill='#8a5a34')
        d.line([(0, y), (S, y)], fill='#fff7e2', width=7)
        for m in (-20, -10, 10, 20):
            yy = y - m * S / 78
            w = S * (0.13 if m % 20 else 0.19)
            d.line([(S / 2 - w, yy), (S / 2 + w, yy)], fill='#fff7e2', width=5)
        mask = Image.new('L', (S, S), 0)
        ImageDraw.Draw(mask).ellipse([4, 4, S - 4, S - 4], fill=255)
        f.putalpha(mask)
        sheet.paste(f.resize((s, s), Image.LANCZOS), (i % cols * s, i // cols * s))
    sheet.save(os.path.join(out, 'horizon.png'))
    # Its frame with the little aeroplane; the middle is open.
    im, d = disc()
    hole = Image.new('L', (BIG, BIG), 255)
    ImageDraw.Draw(hole).ellipse([150, 150, BIG - 150, BIG - 150], fill=0)
    alpha = np.minimum(np.asarray(im.getchannel('A')), np.asarray(hole))
    im.putalpha(Image.fromarray(alpha))
    d = ImageDraw.Draw(im)
    for q in (-60, -45, -30, -15, 0, 15, 30, 45, 60):
        tick(d, q, 0.79, 0.86, 16 if q % 30 == 0 else 9)
    c = BIG / 2
    for q in (-1, 1):
        d.line([(c + q * 330, c), (c + q * 130, c), (c + q * 90, c + 50)], fill=AMBER, width=34, joint='curve')
    d.ellipse([c - 24, c - 24, c + 24, c + 24], fill=AMBER)
    keep(im, 'dial_horizon')

    im = Image.new('RGBA', (BIG, BIG), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(c - 20, c), (c - 9, c * 0.26), (c, c * 0.2), (c + 9, c * 0.26), (c + 20, c)], fill=CREAM)
    d.polygon([(c - 20, c), (c + 20, c), (c + 26, c * 1.2), (c - 26, c * 1.2)], fill='#5a5d66')
    d.ellipse([c - 62, c - 62, c + 62, c + 62], fill='#b98f45')
    d.ellipse([c - 44, c - 44, c + 44, c + 44], fill='#2b2e36')
    keep(im, 'needle')


def chart():
    """The islands in water colour, seen from above. 13600 by 9800 metres round x 0, z 250."""
    w = json.load(open(os.path.join(here, 'blender', 'world.json')))
    W, H, span = 1360, 980, 10.0
    yy, xx = np.mgrid[0:H, 0:W]
    X, Z = (xx + 0.5) * span - 6800, 5150 - (yy + 0.5) * span
    height = np.full((H, W), -60.0)
    for i in w['isles']:
        h = np.array(i['h']).reshape(i['m'], i['n'])
        u, v = (X - i['x0']) / w['cell'], (Z - i['z0']) / w['cell']
        ok = (u >= 0) & (v >= 0) & (u < i['n'] - 1.001) & (v < i['m'] - 1.001)
        a, b = np.clip(u.astype(int), 0, i['n'] - 2), np.clip(v.astype(int), 0, i['m'] - 2)
        fu, fv = u - a, v - b
        g = h[b, a] * (1 - fu) * (1 - fv) + h[b, a + 1] * fu * (1 - fv) + h[b + 1, a] * (1 - fu) * fv + h[b + 1, a + 1] * fu * fv
        height = np.where(ok, np.maximum(height, g), height)
    land = height > 0
    gz, gx = np.gradient(height)
    light = np.clip(1 + (gx * 0.5 + gz * 0.5) * 0.045, 0.72, 1.2)[..., None]
    steps = [(0, '#ecd9a0'), (6, '#c9d48c'), (60, '#a4c27c'), (200, '#8fae70'), (330, '#a59a80'), (620, '#8a7a72')]
    rgb = np.zeros((H, W, 3))
    for lo, c in steps:
        rgb[height >= lo] = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    rgb = np.clip(rgb * light, 0, 255)
    im = np.zeros((H, W, 4), np.uint8)
    im[..., :3] = rgb
    im[..., 3] = land * 255
    pic = Image.fromarray(im)
    # Shallow water round the coast, then the coast line in ink.
    near = Image.fromarray((land * 255).astype(np.uint8))
    halo = near.filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(150, v * 2))
    edge = np.asarray(near.filter(ImageFilter.MaxFilter(5))).astype(int) - np.asarray(near.filter(ImageFilter.MinFilter(3)))
    base = Image.new('RGBA', (W, H), (92, 170, 186, 0))
    base.putalpha(halo)
    base.alpha_composite(pic)
    ink = Image.new('RGBA', (W, H), (44, 62, 84, 0))
    ink.putalpha(Image.fromarray(np.clip(edge, 0, 255).astype(np.uint8)))
    base.alpha_composite(ink)
    d = ImageDraw.Draw(base)
    for f in w['fields']:
        a, l = math.radians(f['heading']), max(300, f['length']) / span * 0.62
        x, y = (f['x'] + 6800) / span, (5150 - f['z']) / span
        p = [(x - math.sin(a) * l, y + math.cos(a) * l), (x + math.sin(a) * l, y - math.cos(a) * l)]
        d.line(p, fill='#fff8e6', width=15)
        d.line(p, fill='#c8402c', width=7)
    base.save(os.path.join(out, 'chart.png'))


def waves():
    """Calm water that repeats without a seam: grey values the game multiplies with the colour of the sea."""
    n = 512
    rng = np.random.default_rng(7)
    y, x = np.mgrid[0:n, 0:n] / n * 2 * np.pi
    h = np.zeros((n, n))
    for _ in range(70):
        k = rng.uniform(3, 26)
        a = rng.normal(0.5, 0.55)
        kx, ky = round(k * math.cos(a)), round(k * math.sin(a))
        h += np.sin(kx * x + ky * y + rng.uniform(0, 7) + 0.4 * np.sin(2 * x + 3 * y)) / (abs(kx) + abs(ky) + 2) ** 0.8
    h /= h.std()
    v = 226 + 11 * np.clip(h, -2, 2) + 26 * np.clip(h - 1.45, 0, 1)
    Image.fromarray(np.clip(v, 0, 255).astype(np.uint8)).convert('RGB').save(os.path.join(out, 'waves.png'))


def shine():
    """The light of an explosion: bright in the middle, gone at the rim."""
    n = 256
    y, x = np.mgrid[0:n, 0:n]
    r = np.clip(np.hypot(x - n / 2 + 0.5, y - n / 2 + 0.5) / (n / 2), 0, 1)
    k = (1 - r) ** 2 * (1 + 2 * r)
    rgba = np.stack([np.full_like(k, 255), 190 + 60 * k, 90 + 140 * k ** 2, 255 * k], 2)
    Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(out, 'shine.png'))


dials()
chart()
waves()
shine()
print('pictures:', ', '.join(sorted(f for f in os.listdir(out) if f.endswith('.png'))))
