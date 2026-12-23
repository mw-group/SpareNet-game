"""The faces of the crew for menus: assets/img/face0.png … face3.png, clear around, the colours as the game shows them.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P faces.py
"""

import math
import os
import sys

import bpy
from mathutils import Vector

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from crew import ALL  # noqa: E402
import sculpt  # noqa: E402
from sculpt import Clay, bake  # noqa: E402

sculpt.FRONT = 1
for i in range(4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpt.MATERIALS.clear()
    clay = Clay()
    ALL[f'crew{i}'][0](clay)
    body = bake(clay, 'soft', 0.007, 40000, noise=0.01, shade=0.7, crisp=True)
    points = [body.matrix_world @ v.co for v in body.data.vertices]
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    shading = scene.display.shading
    shading.light, shading.color_type, shading.show_shadows, shading.show_cavity = 'FLAT', 'VERTEX', False, False
    scene.display.render_aa = '16'
    scene.render.resolution_x = scene.render.resolution_y = 288
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.collection.objects.link(cam)
    # From the front, a little from the side and above, as large as the picture allows.
    look = Vector((-math.sin(math.radians(24)), math.cos(math.radians(24)), -0.16)).to_track_quat('-Z', 'Y')
    side, up = look @ Vector((1, 0, 0)), look @ Vector((0, 1, 0))
    xs, ys = [p.dot(side) for p in points], [p.dot(up) for p in points]
    cam.data.type, cam.data.ortho_scale = 'ORTHO', max(max(xs) - min(xs), max(ys) - min(ys)) * 1.04
    cam.rotation_euler = look.to_euler()
    cam.location = side * (max(xs) + min(xs)) / 2 + up * (max(ys) + min(ys)) / 2 + look @ Vector((0, 0, 9))
    scene.camera = cam
    scene.render.filepath = os.path.join(here, '..', 'assets', 'img', f'face{i}.png')
    scene.render.image_settings.file_format, scene.render.image_settings.color_mode = 'PNG', 'RGBA'
    bpy.ops.render.render(write_still=True)
    print('MADE face', i)
