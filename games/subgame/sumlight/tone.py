# Last touches on the drawn pictures, always from the untouched copy in art-tool/build/sumlight/raw:
# floors and walls step back behind what moves on them, and the dark lamps are the burning ones with the light taken out.
#   /opt/homebrew/bin/python3 tone.py <assets/img> <raw>
import hashlib, json, os, shutil, sys
import numpy as np
from PIL import Image, ImageFilter
IMG, RAW = sys.argv[1:3]
os.makedirs(RAW, exist_ok=True)
memo = os.path.join(RAW, 'done.json'); done = json.load(open(memo)) if os.path.exists(memo) else {}
digest = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()

def raw(name):
    """The picture as it was drawn; a newly drawn one replaces the kept copy."""
    a, b = (os.path.join(d, name + '.png') for d in (IMG, RAW))
    if os.path.exists(a) and digest(a) != done.get(name): shutil.copyfile(a, b)
    return Image.open(b) if os.path.exists(b) else None

def save(name, im):
    p = os.path.join(IMG, name + '.png'); im.save(p); done[name] = digest(p)

def calm(name, keep, grey, light):
    im = raw(name)
    if not im: return
    a = np.asarray(im.convert('RGB')).astype(np.float32); mean = a.reshape(-1, 3).mean(0)
    a = mean + (a - mean) * keep; lum = a.mean(2, keepdims=True); a = a + (lum - a) * grey
    save(name, Image.fromarray(np.clip(a * light, 0, 255).astype(np.uint8)))

def unlit(source, name, box, wick):
    """`box`: the glass, `wick`: the flame, both as parts of width and height."""
    im = raw(source)
    if not im: return
    a = np.asarray(im.convert('RGBA')).astype(np.float32); h, w = a.shape[:2]; rgb = a[..., :3]
    def soft(b, r):
        m = Image.new('L', (w, h)); m.paste(255, [int(b[0] * w), int(b[1] * h), int(b[2] * w), int(b[3] * h)])
        return np.asarray(m.filter(ImageFilter.GaussianBlur(r))).astype(np.float32)[..., None] / 255
    lum = rgb.mean(2, keepdims=True)
    warm = np.clip((rgb[..., :1] - rgb[..., 2:3] - 20) / 90, 0, 1) * np.clip((lum - 90) / 60, 0, 1)
    glass = np.concatenate([lum * .30 + 28, lum * .33 + 34, lum * .38 + 46], 2)
    m = soft(box, 5) * np.maximum(warm, .35)
    out = rgb + (glass - rgb) * m
    f = soft(wick, 6); out = out + (np.array([44, 50, 68], np.float32) - out) * f * .92
    a[..., :3] = out * np.array([.80, .82, .95], np.float32)
    save(name, Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)))

for i, light in enumerate([.95, .95, 1, 1.3, 1.15]): calm(f'floor{i}', .45, .25, light)
calm('wall', .55, .35, .62)
unlit('brazier', 'brazierOff', (.12, .34, .88, .74), (.39, .36, .61, .645))
unlit('lampOn', 'lampOff', (.05, .05, .95, .38), (.5, .2, .5, .2))
json.dump(done, open(memo, 'w'))
