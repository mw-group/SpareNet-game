"""Run with node blender.mjs make.py. Use 'refs' for the originals only
or 'review' to also render the five-view studies of the finished assets."""
import sys, os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
from studio import names, clear, reference, writeglb, proof, sheet, distance, detail
from garden import daisy, clover, mushrooms, grass
from audit import check
import atlas

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for directory in ['out','tmp']:
    Path(directory).mkdir(exist_ok=True)
if 'refs' in args:
    reference()
else:
    clear()
    atlas.bake()
    items=[daisy(i) for i in range(4)]+[clover(),mushrooms()]+[grass(k) for k in ('grass0','grass1','turf')]
    for geo in items:
        ob,ref=geo.finish()
        writeglb(ob,ref,geo.name)
    check()
    sheet()
    distance()
    if 'review' in args:
        proof(names[:4],'flowers')
        proof(names[4:],'foliage')
        detail()
