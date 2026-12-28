"""Build and validate the whole set with 'node blender.mjs make.py'."""
from pathlib import Path
import os
import sys
import bpy

root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0, str(root))
import game
import paint
import preview
import verify
from shapes import fir, far, birch, berries, stump, rock

out = root / 'out'
tmp = root / 'tmp'
for folder in (tmp, out):
    folder.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
scene.render.dither_intensity = 0

# Bake the common atlas once, using the actual bush surface for the fruit.
shrub = berries()
tex = paint.atlas(str(tmp / 'taffy.jpg'), shrub)
assert tuple(tex.size) == (1024, 1024)
jpg = (tmp / 'taffy.jpg').read_bytes()
assert jpg.startswith(b'\xff\xd8') and jpg.endswith(b'\xff\xd9')
mats = [preview.emit('Honeydrift', tex), preview.emit('Pollen_shine', tex)]
skins = [fir('tall'), fir('round'), fir('lights'), far(), birch(), shrub, stump(), rock()]
assert [sk.name for sk in skins] == list(game.budgets)
counts = []
for sk, size in zip(skins, game.bounds):
    shells, crosses = verify.scan(sk)
    assert not crosses and not verify.folds(sk) and not verify.proximity(sk)
    obj = sk.object(mats)
    game.save(obj, jpg, out)
    triangles = game.check(out / (sk.name + '.glb'), jpg, size)
    counts.append((sk.name, triangles, shells))

# Test the real delivery files through Blender's glTF importer. No studio
# objects exist until after all eight meshes have been serialized.
reopened = game.reopen(out)
preview.turn(scene, reopened[:4], tmp / 'import1.png')
preview.turn(scene, reopened[4:], tmp / 'import2.png')
preview.setup(scene, 1600, 1050, samples=9)
preview.proof(scene, reopened[2], 335, 982, 201, 3, 8)
preview.proof(scene, reopened[4], 1130, 957, 179, 15, 8)
preview.render(scene, tmp / 'close.png')
preview.meadow(scene, reopened, tmp / 'distance.png')
preview.sheet(scene, reopened, out / 'sheet.png')
notes = """# Honeydrift

All eight GLBs embed the same 1024 × 1024 JPEG. The unlit materials use Base Color only. The atlas has 12 px between distinct painted regions.

| Model | Triangles | Limit | Shells including body | Separate pieces |
|---|---:|---:|---:|---|
"""
for name, tris, shells in counts:
    extra = {'fir-lights': '18 lamps', 'birch': '15 folded leaves'}.get(name, '0')
    notes += f'| {name} | {tris} | {game.budgets[name]} | {shells} | {extra} |\n'
notes += """
Each body is continuous with one open ground boundary at −0.10 m. Heights are measured from ground level. I chose widths of 2.51 m for fir-lights and 4.13 m for birch. Only the lamps use Pollen_shine. Each pair on the sheet is scaled to fit.

**Close-up limits**  The distance fir has a sharp crown. The lamps look faceted up close, and the painted berry clusters have no parallax.
"""
(out / 'notes.md').write_text(notes, encoding='utf8')
print('Complete. All GLBs reimported and rendered.')
