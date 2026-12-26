"""Recreate the unlit contact sheet and notes with the local tools."""
import os,subprocess,shutil
from pathlib import Path
def sheet():
 env=os.environ.copy()
 env["TMPDIR"]=os.path.abspath('tmp')
 subprocess.run(['clang','-dynamiclib','-O3','-o','tmp/raster.dylib','raster.c'],env=env,check=True)
 host=shutil.which('python3')
 subprocess.run([host,'sheet.py'],env=env,check=True)
def notes(a,b):
 Path('out/notes.md').write_text(f"""# One Step Ahead

- {len(a.F)+len(b.F):,} triangles. The body uses {len(a.F):,} and the sword uses {len(b.F)}.
- One embedded 1024 × 1024 JPEG supplies the unlit base colour. UV coverage is 88%.
- Six connected shells before UV splits. The body has one continuous figure plus the hooded mantle, skirt, shoulder plate and knotted cord. The sword is one shell.
- The original 32-joint `sw-human` rig and all four actions are unchanged. The eight square repairs and the small sleeve patch are painted.

The pinch suggests a thread. Cloth still clips at the seated hip and beneath the shoulder. The shared roll takes the back hem about 11 cm below the floor, and two-handed grips compress the wrists.
""")
