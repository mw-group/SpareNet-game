import os, sys
sys.path[:0]=[os.getcwd(),os.path.abspath("refs")]
import bpy
os.makedirs("tmp", exist_ok=True)
os.makedirs("out",exist_ok=True)
from pipeline import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print("Args",args)
if 'reference' in args:
    from film import strips
    strips(Source('refs/sw-body.glb'), 'accepted',210)
else:
    from choreography import *
    from bake import export
    from film import strips
    from inspect_moves import audit
    path='out/sw-moves-sword.glb'
    if 'read' not in args: export(path)
    result=Source(path)
    if 'film' in args or not args: strips(result,'take'+str(args[-1] if args else 'F'),280)
    if 'trails' in args or not args:
        from film import trails
        trails(result)
    if 'sheet' in args or not args:
        from film import sheet
        sheet(result)
    if 'check' in args or not args:audit(result)
