# Draws the oval brass plates with the numbers of the seven rooms: python3 art/numbers.py (needs Pillow and assets/sign.ttf)
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
out = Path(__file__).resolve().parents[1] / 'assets'
S = 4
for n in range(1, 8):
    w, h = 96 * S, 120 * S
    im = Image.new('RGBA', (w, h))
    d = ImageDraw.Draw(im)
    for i, c in enumerate(['#6d5328', '#d2ab5c', '#8a6a33']): d.ellipse([S * (2 + i * 4), S * (2 + i * 4), w - S * (2 + i * 4), h - S * (2 + i * 4)], fill=c)
    face = Image.new('RGBA', (w, h))
    f = ImageDraw.Draw(face)
    for y in range(h): f.line([0, y, w, y], fill=tuple(int(a + (b - a) * y / h) for a, b in zip((248, 238, 212), (222, 204, 164))) + (255,))
    mask = Image.new('L', (w, h))
    ImageDraw.Draw(mask).ellipse([S * 13, S * 13, w - S * 13, h - S * 13], fill=255)
    im.paste(face, (0, 0), mask)
    font = ImageFont.truetype(str(out / 'sign.ttf'), 72 * S)
    box = d.textbbox((0, 0), str(n), font=font)
    d.text(((w - box[0] - box[2]) / 2, (h - box[1] - box[3]) / 2), str(n), font=font, fill='#33291f')
    im.resize((96, 120), Image.LANCZOS).save(out / f'n{n}.png')
