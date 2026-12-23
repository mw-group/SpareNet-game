"""The ball: cloth patches sewn over rubber, so that one sees it roll.    Blender -b --factory-startup -P ball.py"""
import os
import sys

import bpy
import numpy as np

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(here, '..', '..', 'art-tool', 'blender'))
import sculpt as S  # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=0.16)
ob = bpy.context.object
ob.name = 'ball'
p = np.array([v.co[:] for v in ob.data.vertices])
q = S.from_blender(p) / 0.16
g = (1 + 5 ** 0.5) / 2
tips = np.array([(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(b * g, 0, a) for a in (-1, 1) for b in (-1, 1)]) / np.hypot(1, g)
near = np.sort(q @ tips.T, axis=1)
which = np.argmax(q @ tips.T, axis=1)
color = np.where((near[:, -1] > 0.938)[:, None], S.rgb('#e8321e'), S.rgb('#ffffff'))
seam = (np.abs(near[:, -1] - 0.938) < 0.007) | ((near[:, -1] - near[:, -2] < 0.014) & (near[:, -1] < 0.938))
color = np.where(seam[:, None], S.rgb('#a8483a'), color)
color = color * (0.95 + 0.05 * q[:, 1:2])
S.finish(ob, color, {}, 'ball_shine')
S.save(os.path.join(here, '..', 'assets', 'ball.glb'))
