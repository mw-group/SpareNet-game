"""Run through node blender.mjs make.py. No external inputs or Python dependencies."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bpy
import shape
import atlas
import display
import deliver
import inspect_mesh

os.makedirs('out', exist_ok=True)
shape.build()
layout = atlas.prepare()
inspect_mesh.validate(shape.models, layout)
if 'check' in sys.argv:
    for model in shape.models.values():
        atlas.raster(model, layout)
else:
    quick = 'quick' in sys.argv
    tex = atlas.bake(layout, quick)
    assert tuple(tex.size) == (1024, 1024)
    if not quick:
        deliver.export(tex)
    display.show(tex)
    if not quick:
        deliver.notes()
