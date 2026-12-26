"""Makes the height pictures of the sample from its colour pictures:  python3 games/reliefcheck/make-height.py

A height picture has two things in it. Red is the height: white the top, black the deepest. Green says where the
rim of a stone is: white is stone face, black is the slope down into a joint and the joint itself; there the engine
takes the colour from a smoother copy of the picture, so that a rim is one stroke and not stretched dots.

The painted stone is light on the slabs and dark in the joints, cracks and brush marks, so lightness stands in for
height on the face of a stone: that is what makes a slab look worn and not like a board. Only the rim is made by
rule: a slope a few centimetres wide (a picture covers 4 m, so one dot is 8 mm), because a steep rim breaks up at
flat angles. Each slab also lies a little higher or lower than its neighbours, a few of them tilted.
Each picture is worked with its own copies around it, so that the height repeats as the colour does."""
import os
import random
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

here = os.path.dirname(os.path.abspath(__file__))


def blur(a, r):
    return np.asarray(Image.fromarray(np.clip(a * 255, 0, 255).round().astype(np.uint8), 'L').filter(ImageFilter.GaussianBlur(r))).astype(float) / 255


def slabs(open_, lo, hi, seed):
    """How much lower each slab lies, as a picture: `open_` is true where stone is. Slabs are found over the edge of
    the picture, since it repeats. One slab in four is tilted as well."""
    h, w = open_.shape
    rng = random.Random(seed)
    lower = np.zeros((h, w))
    seen = ~open_
    for y0 in range(h):
        for x0 in range(w):
            if seen[y0, x0]:
                continue
            # Places are kept without wrapping, so that a tilt runs on across the edge of the picture.
            todo, cells = deque([(x0, y0)]), []
            seen[y0, x0] = True
            while todo:
                x, y = todo.popleft()
                cells.append((x, y))
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if not seen[ny % h, nx % w]:
                        seen[ny % h, nx % w] = True
                        todo.append((nx, ny))
            xs, ys = np.array([c[0] for c in cells]), np.array([c[1] for c in cells])
            off = rng.uniform(lo, hi)
            tilt = np.zeros(len(cells))
            if len(cells) > 400 and rng.random() < 0.25:
                a, wide = rng.uniform(0, 2 * np.pi), max(np.ptp(xs), np.ptp(ys), 1)
                tilt = ((xs - xs.mean()) * np.cos(a) + (ys - ys.mean()) * np.sin(a)) / wide * hi
            lower[ys % h, xs % w] = np.clip(off + tilt, 0, hi * 1.5)
    return lower


def make(name, darker, around, soft, slope, low, high, face=1.0, lie=None, down=1.0, least=0.0, seed=1, dark=0.0, dome=0.0):
    """`darker`: how much darker than the stone within `around` dots a dot must be to count as joint. `slope`: the
    blur that turns the joints into slopes, tightened between `low` and `high`. `face`: how much of the depth the
    brush's darks take on the face of a stone. `lie`: (least, most) of the depth a whole slab lies lower. `down`: how
    far of the whole depth the joints go: cracks in a rock face are shallower than joints between slabs. `least`:
    single dark specks are no cracks, only what has this much joint around it stays. `dark`: where the joints are broad
    washes of ink and not drawn lines, everything whose lightness lies under this share of the way from the darkest
    to the stone's own tone is joint as well; that keeps the joints whole, so that every slab is found by itself. `dome`:
    how much of the depth a slab falls towards its rim over a broad, gentle shoulder (about 10 cm), before the short
    slope into the joint: worn slabs are rounded, and a gentle fall does not break up as a steep one does."""
    im = Image.open(f'{here}/assets/{name}.jpg').convert('L')
    w, h = im.size
    wide = Image.new('L', (w * 3, h * 3))
    for x in range(3):
        for y in range(3):
            wide.paste(im, (x * w, y * h))
    grey = np.asarray(wide).astype(float) / 255
    # What is clearly darker than the stone around it is joint; brush marks on the slabs are not.
    joint = (blur(grey, around) - blur(grey, soft)) > darker / 255
    if least:
        joint &= blur(joint.astype(float), 4) > least
    # The face: lightness, as in the first version of this sample.
    fine = blur(grey, 1.6)
    mid = fine[h:h * 2, w:w * 2]
    bottom, top = np.percentile(mid, 3), np.percentile(mid, 55)
    worn = np.clip((fine - bottom) / (top - bottom), 0, 1)
    if dark:
        joint |= worn < dark
    worn = worn * worn * (3 - 2 * worn)
    ramp = blur(joint.astype(float), slope)
    t = np.clip((ramp - low) / (high - low), 0, 1)
    rim = 1 - t * t * (3 - 2 * t)
    # Near a joint the lightness is the joint's own ink, which would make the rim steep again: there the face is
    # carried on from the stone beside it.
    near = np.asarray(Image.fromarray(joint.astype(np.uint8) * 255, 'L').filter(ImageFilter.MaxFilter(9))).astype(float) / 255
    stone = 1 - near
    carried = blur(worn * stone, 5) / np.maximum(blur(stone, 5), 0.02)
    mix = np.clip(blur(near, 3) * 1.6, 0, 1)
    height = 1 - face * (1 - (worn * (1 - mix) + carried * mix))
    cut = (slice(h, h * 2), slice(w, w * 2))
    height, rim, joint = height[cut], rim[cut], joint[cut]
    if lie:
        # Drawn joints have gaps. For telling the slabs apart they are made broader, which closes the gaps; what
        # lies in that broader band gets the lowering of the slabs beside it, so a gap is a ramp and not a step.
        broad = np.asarray(Image.fromarray(np.tile(joint, (3, 3)).astype(np.uint8) * 255, 'L').filter(ImageFilter.MaxFilter(15)))[cut] > 0
        inner = ~broad
        lower = slabs(inner, lie[0], lie[1], seed)
        tiled = np.tile(lower, (3, 3)); there = np.tile(inner.astype(float), (3, 3))
        spread = (blur(tiled * there, 6) / np.maximum(blur(there, 6), 0.02))[cut]
        height = np.clip(height - np.where(inner, lower, spread), 0, 1)
    if dome:
        # The joint made 8 dots broader on each side and then blurred: one at the joint, a half some 7 cm from it.
        broader = np.asarray(Image.fromarray(np.tile(joint, (3, 3)).astype(np.uint8) * 255, 'L').filter(ImageFilter.MaxFilter(17))).astype(float) / 255
        fall = np.clip(blur(broader, 6)[cut] * 1.3, 0, 1)
        height *= 1 - dome * fall * fall * (3 - 2 * fall)
    height *= 1 - down * (1 - rim)
    out = np.stack([height, rim, height], axis=2)
    Image.fromarray((out * 255).round().astype(np.uint8), 'RGB').save(f'{here}/assets/{name}-h.png')
    print(f'{name}-h.png', w, h, 'top', round(float((height > 0.95).mean()), 2), 'mean', round(float(height.mean()), 2), 'rim', round(float((rim < 0.5).mean()), 2))


# The floor: slabs 1 to 2 cm apart in height when the whole depth is 6 cm.
make('stone', 30, 14, 1.2, 2.2, 0.1, 0.65, face=1.0, lie=(0.0, 0.3), dark=0.42, dome=0.4)
# The wall of cut blocks: thin drawn joints, the faces worn half as deep, the blocks set a little unevenly.
make('ledge', 22, 10, 0.8, 1.8, 0.08, 0.6, face=0.5, lie=(0.0, 0.2), seed=2, dome=0.3)
# The quiet wall: its few cracks, shallow, and the brush's darks a little deeper.
make('rock', 20, 10, 1.6, 2.6, 0.12, 0.7, face=0.4, down=0.6, least=0.17)

# The first version of the floor, kept for comparing: lightness alone, no rim told.
im = Image.open(f'{here}/assets/stone.jpg').convert('L')
w, h = im.size
wide = Image.new('L', (w * 3, h * 3))
for x in range(3):
    for y in range(3):
        wide.paste(im, (x * w, y * h))
soft = np.asarray(wide.filter(ImageFilter.GaussianBlur(1.6))).astype(float)[h:h * 2, w:w * 2]
low, top = np.percentile(soft, 3), np.percentile(soft, 55)
first = np.clip((soft - low) / (top - low), 0, 1)
first = first * first * (3 - 2 * first)
Image.fromarray((np.stack([first, np.ones_like(first), first], axis=2) * 255).round().astype(np.uint8), 'RGB').save(f'{here}/assets/stone-h1.png')
