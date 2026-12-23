"""The small pictures of the three guns at the top right, taken from the very models the player holds.

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P icons.py

Reads assets/gun-<name>.glb and writes assets/icon-<name>.png, three times as large as it is shown.
"""

import os

import bpy
import numpy as np
from mathutils import Vector

here = os.path.dirname(os.path.abspath(__file__))
assets = os.path.join(here, '..', 'assets')
SIZE = {'pistol': (150, 80), 'coach': (190, 70), 'arc': (160, 90)}

for name, (w, h) in SIZE.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(assets, 'gun-' + name + '.glb'))
    bpy.context.view_layer.update()
    corners = [o.matrix_world @ Vector(c) for o in bpy.data.objects if o.type == 'MESH' for c in o.bound_box]
    low = Vector(min(c[i] for c in corners) for i in range(3))
    top = Vector(max(c[i] for c in corners) for i in range(3))
    middle, span = (low + top) / 2, top - low
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.render_aa = '16'
    look = scene.display.shading
    look.light, look.color_type = 'FLAT', 'VERTEX'
    look.show_object_outline = True
    look.object_outline_color = (0.03, 0.02, 0.05)
    scene.view_settings.view_transform = 'Standard'
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = w * 3, h * 3
    scene.render.image_settings.color_mode = 'RGBA'
    eye = bpy.data.objects.new('eye', bpy.data.cameras.new('eye'))
    scene.collection.objects.link(eye)
    scene.camera = eye
    eye.data.type = 'ORTHO'
    # The barrel lies along y and points to the left of the picture.
    eye.data.ortho_scale = max(span.y, span.z * w / h) * 1.06

    eye.location = middle + Vector((5, 0, 0))
    eye.rotation_euler = (middle - eye.location).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = os.path.join(assets, 'icon-' + name + '.png')
    bpy.ops.render.render(write_still=True)
    # Behind them is the dark bar of the display, so they are lifted a little.
    image = bpy.data.images.load(scene.render.filepath)
    px = np.empty(len(image.pixels), np.float32)
    image.pixels.foreach_get(px)
    px = px.reshape(-1, 4)
    px[:, :3] = np.minimum(1, px[:, :3] * 1.35 + 0.04 * px[:, 3:])
    image.pixels.foreach_set(px.ravel())
    image.save()
    print('MADE', name, tuple(round(v, 2) for v in span))
