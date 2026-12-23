"""The ground of the island in its four seasons, from world.json (make-world.mjs).

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P land.py -- [0 1 2 3] [--look folder]

Writes assets/land0.glb (spring) to land3.glb (winter). Everything is in the corner colours; the picture seen from above is
that of the game: the stage changes the sign of x of a model that is placed without a turn, so it is written that way round.
"""

import json
import math
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import sculpt as S  # noqa: E402

W = json.load(open(os.path.join(here, 'world.json')))
NX, NZ = W['nx'], W['nz']
X, Z = np.meshgrid(W['x0'] + np.arange(NX) * W['step'], W['z0'] + np.arange(NZ) * W['step'])
Y, D = np.array(W['h']).reshape(NZ, NX), np.array(W['d']).reshape(NZ, NX)

# Grass, grass in the light, meadow spots, sand, path, rock on the slopes.
SEASONS = [
    dict(grass='#7dbb4c', high='#a3d160', spot='#8fc957', sand='#f3dda6', path='#e0bd84', rock='#a98f6c', edge='#c6cf72'),
    dict(grass='#55a545', high='#7cc04f', spot='#48963f', sand='#f7e0a4', path='#e3bd7e', rock='#a78a66', edge='#a9c25c'),
    dict(grass='#c09a43', high='#dcb54e', spot='#cf7f3a', sand='#efd6a4', path='#cfa56f', rock='#94795c', edge='#d0ab5c'),
    dict(grass='#e9f0f7', high='#fbfdff', spot='#d6e3f0', sand='#e4d6b8', path='#cdbfa9', rock='#8f8a8c', edge='#dfe3e2'),
]


def smooth(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def noise(size, seed):
    net = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    u, v = X / size + 100, Z / size + 100
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = smooth(0, 1, u - i), smooth(0, 1, v - j)
    g = lambda p, q: net[p % 64, q % 64]  # noqa: E731
    return (g(i, j) * (1 - a) + g(i + 1, j) * a) * (1 - b) + (g(i, j + 1) * (1 - a) + g(i + 1, j + 1) * a) * b


def to_paths():
    far = np.full(X.shape, 9.0)
    for line in W['paths']:
        for (ax, az), (bx, bz) in zip(line, line[1:]):
            l2 = (bx - ax) ** 2 + (bz - az) ** 2
            t = np.clip(((X - ax) * (bx - ax) + (Z - az) * (bz - az)) / l2, 0, 1)
            far = np.minimum(far, np.hypot(X - ax - (bx - ax) * t, Z - az - (bz - az) * t))
    return far


def paint(k):
    c = {n: S.rgb(v) for n, v in SEASONS[k].items()}
    mix = lambda a, b, t: a * (1 - t[..., None]) + b * t[..., None]  # noqa: E731
    gz, gx = np.gradient(Y, W['step'])
    slope = np.hypot(gx, gz)
    wide, fine = noise(6, 3), noise(1.7, 9)
    col = mix(c['grass'], c['high'], smooth(0.8, 5.5, Y) * 0.8 + 0.25 * smooth(0, 0.8, wide))
    col = mix(col, c['spot'], smooth(0.25, 0.7, noise(3.2, 21)) * 0.6)
    # Sand up to the edge of the grass; the edge is uneven.
    e = 0.86 + 0.1 * fine
    col = mix(np.broadcast_to(c['sand'], col.shape), col, smooth(e - 0.08, e + 0.07, Y))
    col = mix(col, c['edge'], np.exp(-((Y - e) / 0.07) ** 2) * 0.6)
    col = mix(col, c['rock'], smooth(0.75, 1.15, slope) * (Y > 1.0) * 0.85)
    path = to_paths()
    col = mix(col, c['path'], (1 - smooth(0.62 + 0.18 * fine, 1.0 + 0.18 * fine, path)) * (Y > 0.6))
    # Wet sand, mud with ripples, then the sea floor: it turns into the colour of deep water.
    wet = 1 - smooth(-0.1, 0.32, Y)
    col = mix(col, S.rgb('#cdb384'), wet)
    mud = smooth(-0.5, -0.28, Y) * wet * (X < -12)
    col = mix(col, S.rgb('#a89878') * (1 + 0.05 * np.sin(X * 2.4 + 2 * np.sin(Z * 0.7)))[..., None], mud * 0.85)
    col = mix(col, S.rgb('#58c2c0'), (1 - smooth(-1.2, -0.45, Y)) * 0.85)
    col = mix(col, S.rgb('#2b8fb8'), 1 - smooth(-2.8, -1.1, Y))
    # Light from the upper left, a little shade in the hollows.
    n = np.stack([-gx, np.ones_like(gx), -gz], -1)
    n /= np.linalg.norm(n, axis=-1)[..., None]
    sun = np.array([-0.5, 0.78, -0.38])
    lit = 0.80 + 0.27 * np.clip(n @ (sun / np.linalg.norm(sun)), 0, 1)
    lit = np.where(Y < -0.5, 1, lit)
    return np.clip(col * lit[..., None] * (1 + 0.025 * fine)[..., None], 0, 1)


args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
look = args[args.index('--look') + 1] if '--look' in args else None
for k in [int(a) for a in args if a in '0123'] or range(4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S.MATERIALS.clear()
    keep = Y > -2.9
    faces = []
    for j in range(NZ - 1):
        for i in range(NX - 1):
            q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]
            if any(keep[a] for a in q):
                a, b, c, d = (p * NX + r for p, r in q)
                # The shorter diagonal by height, so that edges of terraces stay smooth.
                faces += [[a, b, c], [a, c, d]] if abs(Y[q[0]] - Y[q[2]]) < abs(Y[q[1]] - Y[q[3]]) else [[a, b, d], [b, c, d]]
    used, f = np.unique(np.array(faces), return_inverse=True)
    f = f.reshape(-1, 3)
    p = np.stack([-X.ravel(), Y.ravel(), Z.ravel()], 1)[used]
    mesh = bpy.data.meshes.new('land')
    # The changed sign of x has turned every face over once already.
    mesh.from_pydata(S.to_blender(p).tolist(), [], f.tolist())
    ob = bpy.data.objects.new('land', mesh)
    bpy.context.collection.objects.link(ob)
    S.finish(ob, paint(k).reshape(-1, 3)[used], {}, 'ground')
    path = os.path.join(here, '..', 'assets', f'land{k}.glb')
    S.save(path)
    print('MADE land', k, os.path.getsize(path) // 1024, 'KB', len(f), 'faces', 'up' if mesh.polygons[len(f) // 2].normal.z > 0 else 'DOWN')
    if look:
        S.picture(os.path.join(look, f'land{k}.png'), None, (), (180,), 72, 0, 1000, 0, 14, 1)
