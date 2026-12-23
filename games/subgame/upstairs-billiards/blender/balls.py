"""The skins of the balls, laid out like a map of the globe: python3 balls.py (needs Pillow). Writes tex/ball-<n>.png."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

here = os.path.dirname(os.path.abspath(__file__))
W, H, K = 1024, 512, 2
COLORS = {1: '#f2b51d', 2: '#1f4fb4', 3: '#d3322b', 4: '#5b2f91', 5: '#ee7420', 6: '#14784a', 7: '#8a2431', 8: '#17171c'}
IVORY = '#f6efdd'
FONT = os.path.join(here, '../../../../.data/fonts/ofl/notosanssc/NotoSansSC[wght].ttf')  # node tools/fonts.mjs --fetch notosanssc


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def disc(img, u, v, r, color):
    """A true circle on the globe, r in degrees, at longitude u and latitude v."""
    a = np.asarray(img).astype(float)
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    lon, lat = (x + 0.5) / a.shape[1] * 2 * math.pi, (0.5 - (y + 0.5) / a.shape[0]) * math.pi
    u, v = math.radians(u), math.radians(v)
    d = np.degrees(np.arccos(np.clip(np.sin(lat) * math.sin(v) + np.cos(lat) * math.cos(v) * np.cos(lon - u), -1, 1)))
    k = np.clip((r - d) / 0.35 + 0.5, 0, 1)[..., None]
    return Image.fromarray((a * (1 - k) + np.array(color, float) * k).round().astype('uint8'))


for n in range(16):
    im = Image.new('RGB', (W * K, H * K), rgb(IVORY))
    d = ImageDraw.Draw(im)
    if n == 0:
        # Six red points, so that one sees the cue ball turn.
        for u, v in ((0, 0), (90, 0), (180, 0), (270, 0), (0, 90), (0, -90)):
            im = disc(im, u, v, 8.5, rgb('#c8372f'))
    else:
        c = rgb(COLORS[n if n < 9 else n - 8])
        if n < 9:
            d.rectangle((0, 0, W * K, H * K), fill=c)
        else:
            d.rectangle((0, H * K * (0.5 - 34 / 180), W * K, H * K * (0.5 + 34 / 180)), fill=c)
        for u in (90, 270):
            im = disc(im, u, 0, 25, rgb(IVORY))
            d = ImageDraw.Draw(im)
            f = ImageFont.truetype(FONT, int(H * K * (0.165 if n < 10 else 0.14)))
            f.set_variation_by_axes([800])
            x, y = u / 360 * W * K, H * K / 2
            d.text((x, y), str(n), font=f, fill=rgb('#1a1820'), anchor='mm')
            if n in (6, 9):
                w = H * K * 0.032
                d.rectangle((x - w, y + H * K * 0.072, x + w, y + H * K * 0.082), fill=rgb('#1a1820'))
    im.resize((W, H), Image.LANCZOS).save(os.path.join(here, 'tex', f'ball-{n}.png'))
