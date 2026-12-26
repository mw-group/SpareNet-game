"""node blender.mjs make.py   |   optional stages: check, cloth, bake, verify, studio"""
import sys,os,subprocess
sys.path.insert(0,os.path.dirname(os.path.realpath(__file__)))
os.chdir(sys.path[0])
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
from audit import *
import bpy
args=[a for a in sys.argv[sys.argv.index('--')+1:] if a!='--'] if '--' in sys.argv else []
stage=args[0] if args else 'all'
if stage=='cloth':clothcheck()
elif stage=='check':diagnose(args[1:],True)
else:
    from bake import *
    if stage in ('bake','all'):
        gl=stock();arm=build(gl)
        publish(gl,arm)
    if stage in ('verify','all'):
        import verify
        verify.report(destination)
    if stage in ('studio','all'):
        import studio
        studio.studio(destination)
        # System Python has Pillow for sheet typography. All paths stay local.
        subprocess.run(['python3','sheet.py'],check=True)
