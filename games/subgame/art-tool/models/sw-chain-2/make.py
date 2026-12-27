"""Run node blender.mjs make.py to rebuild all deliverables.
Individual parts may also be rebuilt by passing stems without sw- as arguments.
Run node blender.mjs make.py verify for only the import and manifold checks.
"""
import sys,os,time,json,subprocess
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
started=time.time()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[k for k in args if k!='--']
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
import reimport
def build():
    import models as a
    stats={}
    models=[
        ('ropechair',a.chair),
        ('brokensteps-low',lambda far:a.stairs(False,far)),
        ('brokensteps-high',lambda far:a.stairs(True,far)),
        ('grips',a.grips),
        ('scrapings',a.curls),
    ]
    for name,make in models:
        for far in (False,True):
            k=name+('-far' if far else '')
            if args and k not in args:continue
            m,limit=make(far)
            stats[m.name]=m.mesh(limit)
    if not args:
        Path('tmp/stats.json').write_text(json.dumps(stats,indent=2))
        reimport.run()
        assert stats==json.loads(Path('tmp/verified.json').read_text())
        # Use local Python's built-in Pillow font for the sheet labels. Rendering
        # and measurements run in a separate process that can only see the files.
        subprocess.run(['python3','sheet.py'],check=True,timeout=90)
if args==['verify']:reimport.run()
else:build()
print('Build seconds',round(time.time()-started,2))
