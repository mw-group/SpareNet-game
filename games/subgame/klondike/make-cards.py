#!/opt/homebrew/bin/python3
"""Puts the pictures of art/ together to the sheet with all cards.

    /opt/homebrew/bin/python3 games/subgame/klondike/make-cards.py [--out assets/img]

cards.png: 10 x 6 frames of 100 x 136 units (a card of 92 x 128 with its shadow), 2.5 pixels a unit.
Frames 0 to 51 the faces (suit * 13 + rank; spades, hearts, clubs, diamonds), 52 to 54 the backs, 55 an empty
place, 56 to 59 the places of the four suits. cards4.png is the same with a colour of its own for each suit.
Also glow.png (the frame around a chosen card), lift.png (the shadow of a card in the air) and round.png.
"""
import math, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE / (sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'assets/img')
FONT = HERE.parents[2] / '.data/fonts/ofl/kaiseitokumin/KaiseiTokumin-ExtraBold.ttf'
FINAL, SS = 2.5, 3
K = FINAL * SS                      # working pixels a unit
W, H, FW, FH, R = 92, 128, 100, 136, 8
RANKS = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
NAMES = 'shcd'
INK, RED = '#1c2540', '#c4252f'
px = lambda v: int(round(v * K))


def suit_mask(n, size):
    """One suit as a mask, `size` pixels high and wide."""
    big = size * 3
    m = Image.new('L', (big, big), 0)
    d = ImageDraw.Draw(m)
    at = lambda x, y: ((x * 0.5 + 0.5) * big, (0.5 - y * 0.5) * big)
    if n in (0, 1):
        pts = []
        for i in range(200):
            t = 2 * math.pi * i / 200
            x = 16 * math.sin(t) ** 3 / 17.5
            y = (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t) + 2.5) / 15.5
            pts.append(at(x, y * 0.98) if n == 1 else at(x, 0.2 - y * 0.82))
        d.polygon(pts, fill=255)
    if n == 2:
        for x, y in ((0, 0.5), (-0.5, -0.17), (0.5, -0.17)):
            a, b = at(x - 0.44, y + 0.44), at(x + 0.44, y - 0.44)
            d.ellipse([a, b], fill=255)
        d.polygon([at(-0.16, 0.4), at(0.16, 0.4), at(0.3, -0.2), at(-0.3, -0.2)], fill=255)
    if n == 3:
        pts = []
        for (x0, y0), (x1, y1) in (((0, 1), (0.76, 0)), ((0.76, 0), (0, -1)), ((0, -1), (-0.76, 0)), ((-0.76, 0), (0, 1))):
            for i in range(24):
                t = i / 24
                bend = 1 - 0.28 * t * (1 - t)
                pts.append(at((x0 + (x1 - x0) * t) * bend, (y0 + (y1 - y0) * t) * bend))
        d.polygon(pts, fill=255)
    if n in (0, 2):                 # the foot
        left = [(-0.05 - 0.33 * (i / 20) ** 2.4, -0.25 - 0.73 * i / 20) for i in range(21)]
        d.polygon([at(x, y) for x, y in left] + [at(-x, y) for x, y in reversed(left)], fill=255)
    return m.resize((size, size), Image.LANCZOS)


def rounded(w, h, r, inset=0.0):
    m = Image.new('L', (px(FW), px(FH)), 0)
    x, y = (FW - W) / 2 + inset, (FH - H) / 2 - 1 + inset
    ImageDraw.Draw(m).rounded_rectangle([px(x), px(y), px(x + w - 2 * inset) - 1, px(y + h - 2 * inset) - 1], px(max(1, r - inset)), fill=255)
    return m


BODY = rounded(W, H, R)
X0, Y0 = (FW - W) / 2, (FH - H) / 2 - 1


def base():
    """The empty card: shadow, paper, a fine edge."""
    im = Image.new('RGBA', (px(FW), px(FH)), (20, 16, 12, 0))
    shade = ImageChops.offset(BODY, 0, px(1.6)).filter(ImageFilter.GaussianBlur(K * 1.5)).point(lambda v: int(v * 0.42))
    im.putalpha(shade)
    edge = Image.new('RGBA', im.size, '#a79c86')
    im.paste(edge, (0, 0), BODY)
    paper = Image.new('RGBA', im.size)
    d = ImageDraw.Draw(paper)
    for y in range(im.height):
        t = y / im.height
        d.line([(0, y), (im.width, y)], fill=(int(255 - 4 * t), int(254 - 7 * t), int(250 - 13 * t), 255))
    im.paste(paper, (0, 0), rounded(W, H, R, 0.55))
    return im


def stamp(im, mask, x, y, color):
    """Paints a mask centred on x, y (units from the upper left corner of the card)."""
    im.paste(Image.new('RGBA', mask.size, color), (px(X0 + x) - mask.width // 2, px(Y0 + y) - mask.height // 2), mask)


def rank_mask(text, high):
    """Letters whose capitals are `high` units high, cut to their ink; a 10 is made narrow."""
    f = ImageFont.truetype(str(FONT), px(high * 1.6))
    m = Image.new('L', (px(80), px(60)), 0)
    ImageDraw.Draw(m).text((px(10), px(10)), text, font=f, fill=255)
    m = m.crop(m.getbbox())
    k = px(high) / m.height
    if text in 'QJ':                # their tails hang below
        ref = Image.new('L', (px(80), px(60)), 0)
        ImageDraw.Draw(ref).text((px(10), px(10)), 'K', font=f, fill=255)
        k = px(high) / (ref.getbbox()[3] - ref.getbbox()[1])
    wide = m.width * k * (0.74 if text == '10' else 1)
    return m.resize((max(1, int(wide)), max(1, int(m.height * k))), Image.LANCZOS)


L_, C_, R_ = 22, 46, 70
ROWS = {1: [], 2: [(C_, 0), (C_, 6)], 3: [(C_, 0), (C_, 3), (C_, 6)]}
SIDES = lambda *ys: [(x, y) for y in ys for x in (L_, R_)]
ROWS[4] = SIDES(0, 6)
ROWS[5] = SIDES(0, 6) + [(C_, 3)]
ROWS[6] = SIDES(0, 3, 6)
ROWS[7] = SIDES(0, 3, 6) + [(C_, 1.5)]
ROWS[8] = SIDES(0, 3, 6) + [(C_, 1.5), (C_, 4.5)]
ROWS[9] = SIDES(0, 2, 4, 6) + [(C_, 3)]
ROWS[10] = SIDES(0, 2, 4, 6) + [(C_, 1), (C_, 5)]


def face(suit, rank, colors):
    im, c = base(), colors[suit]
    m = rank_mask(RANKS[rank], 20)
    left = 7
    im.paste(Image.new('RGBA', m.size, c), (px(X0 + left), px(Y0 + 6)), m)
    stamp(im, suit_mask(suit, px(18)), left + m.width / K + 11, 15.8, c)
    if rank == 0:
        stamp(im, suit_mask(suit, px(58)), 46, 80, c)
        inner = suit_mask(suit, px(58))
        line = ImageChops.subtract(inner.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9)), inner.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MinFilter(9)))
        stamp(im, line, 46, 80, '#f0d9a0')
    elif rank < 10:
        pip = suit_mask(suit, px(18.5 if rank < 8 else 17))
        for x, row in ROWS[rank + 1]:
            stamp(im, pip, x, 44 + row * 11.2, c)
    else:
        plate = Image.new('L', im.size, 0)
        x0, y0, x1, y1 = X0 + 7, Y0 + 44, X0 + W - 7, Y0 + H - 6
        ImageDraw.Draw(plate).rounded_rectangle([px(x0), px(y0), px(x1), px(y1)], px(5), fill=255)
        im.paste(Image.new('RGBA', im.size, '#f3dfae' if suit % 2 else '#d5dfe6'), (0, 0), plate)
        ImageDraw.Draw(im).rounded_rectangle([px(x0), px(y0), px(x1), px(y1)], px(5), outline='#b98f3e', width=px(0.9))
        who = Image.open(HERE / 'art' / f"{'jqk'[rank - 10]}{NAMES[suit]}.png").convert('RGBA')
        who = who.crop(who.getbbox())
        k = min(px(x1 - x0 - 1) / who.width, px(92) / who.height)
        who = who.resize((int(who.width * k), int(who.height * k)), Image.LANCZOS)
        layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
        layer.paste(who, ((px(x0) + px(x1) - who.width) // 2, px(y1) - who.height + px(0.6)))
        keep = plate.copy()
        ImageDraw.Draw(keep).rectangle([0, 0, im.width, px(y0 + 6)], fill=255)
        layer.putalpha(ImageChops.multiply(layer.getchannel('A'), keep))
        im.alpha_composite(layer)
    return im


def back(n):
    im = base()
    art = Image.open(HERE / 'art' / f'back{n}.png').convert('RGBA').resize((px(W - 7), px(H - 7)), Image.LANCZOS)
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0))
    layer.paste(art, (px(X0 + 3.5), px(Y0 + 3.5)))
    im.paste(layer, (0, 0), rounded(W, H, R, 3.5))
    return im


def slot(suit=None):
    im = Image.new('RGBA', (px(FW), px(FH)), (0, 0, 0, 0))
    im.paste(Image.new('RGBA', im.size, (0, 0, 0, 46)), (0, 0), BODY)
    ring = ImageChops.subtract(BODY, rounded(W, H, R, 1.4))
    im.paste(Image.new('RGBA', im.size, (255, 244, 214, 105)), (0, 0), ring)
    if suit is not None:
        stamp(im, suit_mask(suit, px(46)), 46, 64, (255, 244, 214, 95))
    return im


def small(im):
    return im.resize((int(FW * FINAL), int(FH * FINAL)), Image.LANCZOS)


def sheet(name, colors):
    fw, fh = int(FW * FINAL), int(FH * FINAL)
    out = Image.new('RGBA', (fw * 10, fh * 6), (0, 0, 0, 0))
    frames = [face(s, r, colors) for s in range(4) for r in range(13)] + [back(i) for i in range(3)] + [slot()] + [slot(s) for s in range(4)]
    for i, f in enumerate(frames):
        out.paste(small(f), (i % 10 * fw, i // 10 * fh))
    out.save(OUT / name)


def extras():
    big = Image.new('L', (px(116), px(152)), 0)
    ImageDraw.Draw(big).rounded_rectangle([px(9), px(9), px(107), px(143)], px(11), fill=255)
    hole = Image.new('L', big.size, 0)
    ImageDraw.Draw(hole).rounded_rectangle([px(12), px(12), px(104), px(140)], px(8), fill=255)
    soft = big.filter(ImageFilter.GaussianBlur(K * 3)).point(lambda v: int(v * 0.6))
    a = ImageChops.subtract(ImageChops.lighter(soft, big), hole)
    g = Image.new('RGBA', big.size, (255, 206, 92, 0))
    g.putalpha(a)
    g.resize((290, 380), Image.LANCZOS).save(OUT / 'glow.png')
    s = Image.new('RGBA', (px(124), px(160)), (12, 10, 8, 0))
    m = Image.new('L', s.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([px(16), px(16), px(108), px(144)], px(8), fill=150)
    s.putalpha(m.filter(ImageFilter.GaussianBlur(K * 5)))
    s.resize((155, 200), Image.LANCZOS).save(OUT / 'lift.png')
    # A ring with an arrow head: the stock can be turned over again.
    r = Image.new('RGBA', (px(44), px(44)), (255, 244, 214, 0))
    d = ImageDraw.Draw(r)
    d.arc([px(6), px(6), px(38), px(38)], -50, 250, fill=(255, 244, 214, 200), width=px(4.6))
    d.polygon([(px(26.5), px(1.5)), (px(37), px(13.5)), (px(21.5), px(15.5))], fill=(255, 244, 214, 200))
    r.resize((110, 110), Image.LANCZOS).save(OUT / 'round.png')


def cover():
    """The picture for the list of games: our own table with five of our own cards."""
    im = Image.open(HERE / 'assets/img/title.png').convert('RGBA').resize((1672, 941), Image.LANCZOS)
    for i, (suit, rank) in enumerate([(0, 12), (1, 11), (2, 10), (3, 9), (1, 0)]):
        card, a = face(suit, rank, [INK, RED, INK, RED]).resize((424, 577), Image.LANCZOS), 30 - i * 15
        big = Image.new('RGBA', (2600, 2600), (0, 0, 0, 0))
        big.alpha_composite(card, (1300 - 212, 1300 - 1010))
        big = big.rotate(a, Image.BICUBIC)
        im.alpha_composite(big.crop((1300 - 790, 1300 - 1160, 1300 - 790 + 1672, 1300 - 1160 + 941)))
    im.convert('RGB').save(HERE / 'cover.png')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    sheet('cards.png', [INK, RED, INK, RED])
    sheet('cards4.png', [INK, RED, '#1d7a45', '#1b62b5'])
    extras()
    if '--out' not in sys.argv:
        cover()
