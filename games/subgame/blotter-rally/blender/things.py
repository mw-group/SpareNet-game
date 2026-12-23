"""Where the big things stand on the desk, and the soft shadow under each."""

import math
import os

import numpy as np

from desk import OUT, SHEET, rgb

# Radius each thing needs, metres.
ROOM = dict(mug=7, jar=6.5, bookpile=17, bookrow=20, tapeup=6, tape=6.5, scissors=18, stapler=10, globe=15, lamp=14, plant=9, die=2.4, die2=2.4, eraser=4.5, coins=3, clip=3.5, stamp=3, envelope=14, inkwell=6, sharpener=3,
            pan=4.2, pan2=4.2, pan3=4.2, tube=9, brushes=7, marble=1.8, marble2=1.8, notes=7, notes2=7, button=2.4, cookie=6, pin=1.2, clock=9, calc=13, crane=4, pencil=16, pencil2=16, lens=15)
SKY = dict(mat="bookrow jar plant lamp clock bookpile mug", books="bookrow bookpile bookrow globe lamp jar", ink="bookpile inkwell jar lamp bookrow mug", paint="brushes jar bookrow plant brushes mug",
           atlas="globe bookrow lens bookpile plant globe", lamp="lamp bookrow jar clock bookpile mug")
MIDDLE = dict(mat="scissors tapeup pencil notes eraser calc tape stapler pencil2", books="notes mug clock lens stapler pencil crane cookie", ink="inkwell pencil eraser envelope crane notes2 inkwell sharpener",
              paint="pan pan2 pan3 tube pan pan2 brushes tube", atlas="envelope lens coins crane pencil2 stapler envelope", lamp="notes tapeup calc cookie pencil mug clock stapler")
SMALL = dict(mat="clip eraser die pin sharpener button", books="die clip stamp marble die2 coins", ink="clip stamp pin marble2 eraser", paint="marble button marble2 die2 sharpener", atlas="stamp coins pin stamp die marble2", lamp="marble coins die button clip die2")
POOL = (110, 0)  # the middle of the light of the lamp


def scatter(t):
    """Name, x, y, z, turn in degrees, size."""
    rng = np.random.default_rng(sum(map(ord, t.name)) + 1)
    out, taken = [], []

    def stand(name, x, z, turn, size=1.0, y=SHEET, r=None):
        out.append([name, round(float(x), 2), round(float(y), 2), round(float(z), 2), round(float(turn) % 360, 1), round(float(size), 2)])
        taken.append((x, z, ROOM.get(name, 1) * size if r is None else r))

    def free(x, z, r):
        return all((a - x) ** 2 + (b - z) ** 2 > (q + r) ** 2 for a, b, q in taken)

    def some(names, count, near, far, facing=False):
        done = tries = 0
        while done < count and tries < count * 60:
            tries += 1
            name = names[done % len(names)]
            size = rng.uniform(0.9, 1.15)
            r = ROOM[name] * size
            i, s = rng.integers(t.n), rng.choice([-1, 1])
            d = s * (t.wide[i] + 1.8 + r + near + (far - near) * rng.random() ** 1.6)
            x, z = t.x[i] + t.right[i, 0] * d, t.z[i] + t.right[i, 1] * d
            if t.far(x, z) < r + 1.8 + near * 0.9 or not free(x, z, r):
                continue
            stand(name, x, z, math.degrees(t.turn[i]) + (270 if s > 0 else 90) if facing else rng.uniform(0, 360), size)
            done += 1
    stand("gate", t.x[0], t.z[0], math.degrees(t.turn[0]), (t.half[0] + 1.2) / 8, t.y[0], 0)
    i = 0
    while i < t.n:  # arrows on the outside of sharp bends
        if abs(t.bend[i]) > 1 / 40 and abs(t.bend[(i - 3) % t.n]) <= 1 / 40:
            s = -1 if t.bend[i] > 0 else 1
            for q in range(0, 18, 4):
                j = (i + q) % t.n
                d = s * (t.wide[j] + 1.9)
                x, z = t.x[j] + t.right[j, 0] * d, t.z[j] + t.right[j, 1] * d
                if abs(t.bend[j]) > 1 / 50 and t.low[j] < 0.4 and t.far(x, z) > 1:
                    stand("arrow-r" if t.bend[i] > 0 else "arrow-l", x, z, math.degrees(t.turn[j]) + (18 if s < 0 else -18), 1.25, SHEET, 2)
            i += 18
        i += 1
    if t.name == "lamp" and t.far(*POOL) > 18:
        stand("lamp", *POOL, 200, 1.5, SHEET, 20)
    some(MIDDLE[t.name].split(), 26, 0.5, 34, True)
    # Tall things all around: they are the horizon.
    x0, x1, z0, z1 = t.box
    cx, cz, tall = (x0 + x1) / 2, (z0 + z1) / 2, SKY[t.name].split()
    for k in range(26):
        a = k / 26 * 6.2832
        for far in range(30, 420, 4):
            x, z = cx + math.sin(a) * far, cz + math.cos(a) * far
            size = 1.5 + 0.5 * rng.random()
            name = tall[k % len(tall)]
            if (x < x0 or x > x1 or z < z0 or z > z1) and t.far(x, z) > ROOM[name] * size + 22 and free(x, z, ROOM[name] * size):
                stand(name, x, z, math.degrees(a) + 180 + rng.uniform(-25, 25), size)
                break
    some(SMALL[t.name].split(), 85, 0.2, 30)
    return out


def shadows(f, things):
    soft = f.material("shade_clear", open(os.path.join(OUT, "soft.png"), "rb").read(), True, (1, 1, 1, 0.55))
    for name, x, y, z, turn, size in things:
        r = ROOM.get(name, 0) * size
        if r < 1.6:
            continue
        flat = name in ("envelope", "scissors", "lens", "stamp", "calc", "pencil", "pencil2", "clip", "stapler")
        w, l = (r * 0.9, r * 2.5) if name in ("pencil", "pencil2", "tube", "stapler") else (r * 2.7, r * 2.7)
        a = math.radians(turn)
        c, s, o = math.cos(a), math.sin(a), r * (0.06 if flat else 0.3)
        q = np.array([[-w / 2, -l / 2], [w / 2, -l / 2], [w / 2, l / 2], [-w / 2, l / 2]])
        p = np.stack([x + o + c * q[:, 0] + s * q[:, 1], np.full(4, SHEET + 0.17), z - o - s * q[:, 0] + c * q[:, 1]], 1)
        f.add(p, np.repeat(rgb("#2a1c14")[None], 4, 0), [[0, 0], [1, 0], [1, 1], [0, 1]], [[0, 1, 2], [0, 2, 3]], soft)
