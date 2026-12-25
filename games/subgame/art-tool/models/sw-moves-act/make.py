import sys,os,bpy
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
from act import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if 'cross' in args:
    import checkmesh
    checkmesh.run()
elif 'audit' not in args:
    import studio
    studio.build()
if 'cross' not in args:
    import audit
    audit.audit()
    import verify_scene
    if 'audit' not in args:verify_scene.proof()
    verify_scene.reimport()
    import report
    report.notes()
    if 'audit' not in args:
        import subprocess
        subprocess.run(['python3','sheet.py'],check=True)
