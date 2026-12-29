import sys,os,math,time
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector,Matrix
wd=Path(__file__).resolve().parent
os.chdir(wd)
sys.path.insert(0,str(wd))
for name in ('tmp','out'):(wd/name).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(sys.argv,wd,flush=True)
import subprocess,shutil
full=not any(a!='--' for a in args)
if full:args=['high','paint','review','export','test','sheet','clearance','finish']
def helper(script):
 python='/opt/homebrew/bin/python3'
 if not Path(python).exists():python=shutil.which('python3')
 subprocess.run([python,'-B',script],check=True,cwd=wd)
def start():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.context.scene.render.fps=60
 bpy.ops.import_scene.gltf(filepath=str(wd/'refs/cv-moves.glb'),bone_heuristic='BLENDER')
 arm=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
 for ob in list(bpy.context.scene.objects):
  if ob!=arm:bpy.data.objects.remove(ob,do_unlink=True)
 return arm
if 'inspect' in args:
 arm=start()
 print(arm.name,arm.matrix_world)
 for b in arm.data.bones:print(b.name,*(tuple(round(x*1000,2) for x in v) for v in (b.head_local,b.tail_local)))
 print([(a.name,list(a.frame_range)) for a in bpy.data.actions])
 print([t.name for t in arm.animation_data.nla_tracks])
if 'clay' in args:
 from meshwork import design,assemble
 import studio
 cs=design();geo=assemble(cs,pack=False)
 print('triangles',len(geo[2]))
 ob=studio.bind(start(),cs,geo)
 sc=studio.setup()
 for i,d in enumerate([0,90,180,36]):
  studio.shot(sc,'clay%d'%i,490,1000,1.89,angle=d)
 for i,d in enumerate([0,75,33]):
  studio.shot(sc,'bust%d'%i,560,600,.43,(0,-.035,1.614),angle=d)
if 'high' in args:
 from form import design
 import relief
 relief.high(design())
if 'paint' in args:helper('paint.py')
if 'preview' in args:
 from meshwork import design,assemble
 import studio
 cs=design();geo=assemble(cs)
 studio.preview(studio.bind(start(),cs,geo,True))
if 'grip' in args:
 import studio
 a=start()
 print(a.data.bones['hold.R'].matrix_local)
 for n in ['rifle-hold','run-f','work','rifle-reload','idle','stand-1']:
  print(n);studio.pose(a,n,0);studio.relative(a)
if 'review' in args:
 from meshwork import design,assemble
 import studio,review
 cs=design();geo=assemble(cs)
 a=start();ob=studio.bind(a,cs,geo,True)
 review.check(ob,a)
if 'strain' in args:
 import review,studio
 from meshwork import design,assemble
 cs=design();geo=assemble(cs,pack=False)
 a=start();ob=studio.bind(a,cs,geo)
 review.audit(ob,a,cs,geo)
if 'export' in args:
 from meshwork import design,assemble
 import package_glb as package,studio
 cs=design();geo=assemble(cs)
 ob=studio.bind(start(),cs,geo,True)
 package.write(ob)
 far=package.simplify(ob,cs,geo)
 package.write(far,True)
if 'test' in args:
 import review
 review.testlod()
if 'sheet' in args:
 import review
 review.beauty();review.moments()
if 'clearance' in args:
 from meshwork import design,assemble
 import review,studio
 cs=design();geo=assemble(cs,pack=False);a=start()
 review.clearance(studio.bind(a,cs,geo),a,cs,geo)
if 'finish' in args:
 helper('verify.py')
 helper('sheet.py')
