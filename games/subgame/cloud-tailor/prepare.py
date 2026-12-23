"""Puts the pictures that are no garments and no people into assets/, in the size the game uses.

python3 games/subgame/cloud-tailor/prepare.py
Backgrounds, buttons and icons come from the ignored build folder of art-tool; pattern tiles are made small,
thumbnails are cut from the garment masks.
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
FIT = os.path.join(HERE, '..', 'art-tool', 'build', 'cloud-tailor', 'fit')
OUT = os.path.join(HERE, 'assets')
os.makedirs(os.path.join(OUT, 'thumb'), exist_ok=True)
for f in sorted(os.listdir(FIT)):
    n = f[:-4]
    if n[1] == '-' and n[0] in 'tbdoshnp' or n in ('dummy', 'postcard'): continue
    im = Image.open(os.path.join(FIT, f))
    if n.startswith('k-'): im = im.convert('RGB').resize((250, 250), Image.LANCZOS)
    elif n.startswith(('at-', 'bg-', 'title')): im = im.convert('RGB')
    im.save(os.path.join(OUT, f))
for f in sorted(os.listdir(os.path.join(OUT, 'wear'))):
    n = f[:-4]
    if n.endswith('-back'): continue
    a = np.asarray(Image.open(os.path.join(OUT, 'wear', f)).convert('RGBA')).astype(np.float32)
    ys, xs = np.where(a[..., 3] > 60)
    a = a[max(0, ys.min() - 4):ys.max() + 5, max(0, xs.min() - 4):xs.max() + 5]
    k = np.clip(a[..., 0] / 200, 0, 1.2)
    tone = np.dstack([np.clip(np.array([168, 190, 212])[c] * k ** 1.15 + 255 * np.clip(k - 1, 0, 1), 0, 255) for c in range(3)] + [a[..., 3]])
    im = Image.fromarray(tone.astype(np.uint8)); s = 240 / max(im.size)
    im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
    box = Image.new('RGBA', (256, 256)); box.paste(im, ((256 - im.width) // 2, (256 - im.height) // 2))
    box.save(os.path.join(OUT, 'thumb', f))
print(len(os.listdir(OUT)), 'files')
