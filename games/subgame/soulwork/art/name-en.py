"""The English name of the game in the face the owner chose (Cormorant Bold, SIL OFL 1.1, .data/fonts/ofl/cormorant): python3 art/name-en.py, then python3 art/cover.py
Only the picture of the name is used, the font itself goes into no pack. Writes assets/ui/words/en-title.png (title screen, the page after the last picture) and art/cover/title-en.png (the cover)."""
from pathlib import Path
import random
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
HERE = Path(__file__).resolve().parent; FONT = HERE.parents[3] / '.data/fonts/ofl/cormorant/Cormorant[wght].ttf'
INK = (22, 20, 19); SIZE = 300; EDGE = 20

def name(text='Lighter Than the Dead', fat=2):
    """Black where the ink is, as a mask: the edge is a little uneven and the black not quite even, as on paper."""
    f = ImageFont.truetype(str(FONT), SIZE); f.set_variation_by_axes([700]); b = f.getbbox(text, stroke_width=fat); W, H = b[2] - b[0] + 2 * EDGE, b[3] - b[1] + 2 * EDGE
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).text((EDGE - b[0], EDGE - b[1]), text, font=f, fill=255, stroke_width=fat)
    rnd = random.Random(4); noise = lambda w, h, s: Image.frombytes('L', (w, h), bytes(max(0, min(255, round(rnd.gauss(128, s)))) for _ in range(w * h))).resize((W, H), Image.BICUBIC)
    soft = m.filter(ImageFilter.GaussianBlur(2.2)); e = ImageChops.add(soft, noise(W // 4 + 1, H // 4 + 1, 26), 1, -128).point(lambda v: max(0, min(255, (v - 104) * 6)))
    e = ImageChops.multiply(e, soft.point(lambda v: 255 if v > 12 else 0)).filter(ImageFilter.GaussianBlur(.8)); a = ImageChops.multiply(e, noise(W // 40 + 2, H // 8 + 2, 50).point(lambda v: 238 + min(17, max(0, (v - 100) // 4))))
    return a.crop(a.getbbox())

m = name()
# The screen: sixteen steps from nothing to ink are enough.
w = 1400; s = m.resize((w, round(m.height * w / m.width)), Image.LANCZOS).point(lambda v: (v + 8) // 17); p = Image.frombytes('P', s.size, s.tobytes()); p.putpalette(list(INK) * 16)
p.save(HERE.parent / 'assets/ui/words/en-title.png', optimize=True, bits=4, transparency=bytes(17 * i for i in range(16)))
c = Image.new('L', (m.width + 120, m.height + 120), 255); c.paste(20, (60, 60), m); c.convert('RGB').save(HERE / 'cover/title-en.png', optimize=True)
