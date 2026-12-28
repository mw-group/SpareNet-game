"""From this directory run node blender.mjs make.py to rebuild the complete set."""
import os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
for path in ('out','tmp'):Path(path).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
from studio import references,preview,turn
from package import build, audit
if 'refs' in args:
    references()
elif 'verify' in args:
    from testmesh import inspect_glb
    inspect_glb()
elif 'check' in args:
    from airframes import generate
    from testmesh import check
    from studio import scene,make_emission
    scene(640,640)
    for b in generate():check(b.finish(make_emission()))
elif 'preview' in args:
    preview()
elif 'turn' in args:
    turn(int(args[-1]))
else:
    if 'sheet' not in args and 'audit' not in args:build()
    audit()
    if 'build' not in args and 'audit' not in args:
        from catalogue import sheet
        sheet()
