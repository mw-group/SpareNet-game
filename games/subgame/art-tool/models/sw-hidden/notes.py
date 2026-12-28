"""Write the delivery note from the checked source mesh."""
from pathlib import Path

def write(model):
    Path('out/notes.md').write_text(f'''# Tongue of the First Scale

`sw-hidden.glb` · one mesh named `great` · {len(model.tris)} triangles · one embedded 512 × 512 JPEG · unlit

{len(model.shells)} closed shells. The blade, collar, grip and brass eye share one surface ({model.shells[0][0]} triangles). The thread passes through the eye ({model.shells[1][0]} triangles).

The 1.88 m runs from the tip to the bottom of the inset brass eye. The longer thread end adds 14 cm. The sheet poses the reference hero with the left fist 24 cm below the right.

The torn ends still read a little like ribbon in close-up. I kept the 12 mm thickness so they hold their shape at game distance.
''',encoding='utf8')
