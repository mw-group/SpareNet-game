"""Run with node blender.mjs make.py. Optional stages: build, sheet, audit."""
from pathlib import Path
import sys, os, time
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
import bpy, numpy as np
start=time.monotonic()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[s for s in args if s!='--']
def run():
    for folder in ('out','tmp'):Path(folder).mkdir(exist_ok=True)
    if not args or 'build' in args or 'paint' in args:
        import atlas
        atlas.bake()
        if 'paint' in args:return
        from forge import export
        import forms
        for name,fn in forms.assets.items():
            for far in [False,True]:
                export('sw-'+name+('-far' if far else ''),fn(far))
    if not args or 'audit' in args:
        import audit
        audit.run()
    if not args or 'sheet' in args or 'review' in args:
        import views
        views.run('review' in args)
    print('elapsed',time.monotonic()-start)
run()
