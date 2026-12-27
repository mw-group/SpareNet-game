"""Build The Chain. Run node blender.mjs make.py with no further arguments.
Optional passes: build, check, proof, stage, catalogue or sheet.
Requires the supplied refs and the four original paintings in paint/.
"""
import sys,os,subprocess,json,time,shutil
from pathlib import Path
start=time.monotonic()
os.chdir(Path(__file__).parent)
sys.path.insert(0,os.getcwd())
for folder in ('out','tmp'):Path(folder).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def run(*a):
    python=shutil.which('python3') or '/opt/homebrew/bin/python3'
    subprocess.run([python,*a],check=True)
if not args or 'build' in args:
    run('pack.py')

import bpy
from forge import Body
from iron import stair,gallery
from room import bed,felt,straw
from bundles import pack
from hatches import hatch,leaf
from flower import flower
parts={'ironsteps':stair,'irongallery':gallery,'bareboards':bed,'felt':felt,'strawmat':straw}
for i,c in enumerate("abc"):parts["pad-"+c]=lambda m,i=i:pack(m,i)
parts.update(hatch=hatch,hatchleaf=leaf,flower=flower)
if not args or 'build' in args:
    stats={}
    for name,f in parts.items():
        for far in [False,True]:
            model=Body(name,far)
            f(model)
            stats[model.name]=model.build()
    json.dump(stats,open('tmp/geometry.json','w'))
if not args or 'check' in args:
    run('check.py')
    run('verify.py')
if not args or set(args).intersection(['proof','sheet','stage','catalogue']):
    import show
    models=show.load(parts)
    if 'proof' in args:
        show.proof(models,parts)
        run('layout.py','proof')
    if not args or 'sheet' in args or 'stage' in args:
        import stage
        stage.scenes(models)
        run('layout.py','stage')
    if not args or 'sheet' in args or 'catalogue' in args:
        show.catalogue(models)
        run('layout.py','sheet')
print('Elapsed',round(time.monotonic()-start,2),'seconds')

