"""Rebuild with node blender.mjs make.py"""
import os,sys
import bpy
os.chdir(os.path.dirname(os.path.realpath(__file__)))
sys.path.insert(0,os.getcwd())
for dirname in ('tmp','out'):os.makedirs(dirname,exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.render.fps=30
from asset import *
if 'test' in args:
    from camera import gallery
    gallery('test',1500,640,[(motion('idle',0),0,0,205,606,225,None),(example('open'),-12,5,564,606,225,None),(example('strike'),60,5,1100,606,225,None)])
from actions import *
if 'round' in args:
    from camera import strips
    strips(args[args.index('round')+1],act)
if 'scan' in args:
    from inspect_pose import scan
    scan(act)
from deliver import bake,Movie,reopen
if 'export' in args or not args:bake()
if 'view' in args:
    from camera import strips
    strips(args[args.index('view')+1],Movie())
if 'proof' in args or not args:
    from camera import proof
    proof(Movie())

    import subprocess,shutil
    py='/opt/homebrew/bin/python3' if os.path.isfile('/opt/homebrew/bin/python3') else shutil.which('python3')
    subprocess.run([py,'sheet.py'],check=True)
if 'check' in args or not args:
    from checks import check
    check(Movie())
if 'import' in args or not args:reopen()
if 'sit' in args:
    from camera import gallery
    from inspect_pose import collisions
    shots=[]
    for j,n in enumerate(['open','rise']):
        for i,t in enumerate(range(5+4*j,19+4*j)):
            f=act(n,t)
            print(n,t,round(min(meshes[0].skin(f)[:,2]),3),[(k,v) for k,v in collisions(f).items() if 'case' in k or any(b.startswith('foot') for b in k)])
            for u in range(2):shots.append((f,[-18,85][u],3,i*160+80,(2*j+u+1)*420-12,146,None))
    gallery('legs',2240,1680,shots)
if 'study' in args:
    from camera import study
    from inspect_pose import collisions, trunk_rays, spans
    import collections
    fn_study=Movie() if 'packed' in args else act
    study(args[args.index('study')+1],fn_study)
    for n,L in [('gulp',78),('gulp-hold',33)]:
        found=collections.defaultdict(list)
        for t in np.arange(34.5 if n=='gulp' else 0,L+.01,.25):
            f=fn_study(n,t)
            for k in collisions(f):found[k].append(float(t))
            for k in trunk_rays(f):found[k].append(float(t))
        for k,ts in found.items():print(n,k,spans(ts))
if 'player' in args:
    from camera import grip_proof
    grip_proof(Movie() if 'packed' in args else act)
if 'grip' in args:
    from camera import gallery
    fn=Movie() if 'packed' in args else act
    gallery('close',1800,885,[(fn('gulp-hold',t),a,e,300+600*i,862,306,None) for i,(t,a,e) in enumerate([(0,0,2),(5,23,16),(9,-33,25)])])
if 'embrace' in args:
    from camera import embrace_print
    embrace_print(Movie())
