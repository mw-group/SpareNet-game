"""The pictures on the horizon for the game:  python3 soulwork/art/far.py <the paintings, art/far> <assets/far>

They hang inside the haze, and the engine cannot leave the haze out for them. So what the haze will add is taken out of them beforehand: at
the distance far.ts gives them they look as they were painted. HAZE is the share of haze there; FOG in scene.ts must be the same colour."""
import sys
import numpy as np
from PIL import Image

PAPER, WAS, INK = np.array([255, 252, 244.]), np.array([226, 221, 211.]), np.array([24, 22, 20.])
# How much haze lies before each, how wide the picture is kept, how much stronger than painted its ink shall be, and which part is used.
ALL = {'white': (.48, 384, 1.25, None), 'lead': (.43, 384, 1.25, None), 'beam': (.45, 1024, 1.3, None), 'pillar': (.33, 384, 1.25, None), 'hills': (.45, 1024, .85, (0, 186, 2048, 442))}
src, dst = sys.argv[1:3]
for name, (haze, wide, ink, cut) in ALL.items():
    im = Image.open(f'{src}/{name}.png').convert('RGBA')
    if cut: im = im.crop(cut)
    im = im.resize((wide, round(im.height * wide / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(float).copy(); n = a.shape[1]
    # The rock of the pillar goes on past its picture: it fades out there, not to end in a straight cut.
    if name == 'pillar': a[..., 3] *= np.clip(np.minimum(np.arange(n), n - 1 - np.arange(n)) / (n * .14), 0, 1)
    k = a[..., 3] / 255
    # How much darker than paper it shall be in the end; the paintings are laid thinly, so they are made dense: the town must hide the hill behind it.
    # The haze is mixed in as light, not as numbers of the picture, hence the powers.
    dark = (WAS - a[..., :3]).clip(0) * ink * k[..., None]; full = PAPER - (haze * PAPER ** 2.2 + (1 - haze) * INK ** 2.2) ** (1 / 2.2)
    dense = np.maximum((k / np.percentile(k[k > .02], 90)).clip(0, 1), (dark / full).max(-1).clip(0, 1))
    seen = (PAPER - dark / np.maximum(dense, .004)[..., None]).clip(0); c = (((seen ** 2.2 - haze * PAPER ** 2.2) / (1 - haze)).clip(0)) ** (1 / 2.2)
    # Where nothing is painted the colour stays near paper, so that no dark rim comes in when the picture is made smaller.
    c = np.where(dense[..., None] > .02, c, PAPER).clip(0, 255)
    out = Image.fromarray(np.dstack([c, dense * 255]).round().astype(np.uint8)); out.save(f'{dst}/{name}.png'); print(name, out.size, dark.max().round(), k.max().round(2))
