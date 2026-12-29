"""Rebuild with node blender.mjs make.py [-- verify audit].
  -- trial   clay turnarounds and mesh inspection
  -- bake    high-surface transfer only
  -- show    repaint from the existing transfer, export and render
  -- quick   export and render with the existing maps
  -- reopen  load both deliverables in Blender
The default run makes all derived data from the master, the original material
studies and reference files. No cached scenes or previously exported GLBs required.
"""
import os,sys,subprocess,shutil,pickle
from pathlib import Path
import bpy
sys.path.insert(0,os.getcwd())
import shape,studio,examine,numpy as np,layout
from motion import pose,frames
full=not any(x in sys.argv for x in ('trial','bake','show','quick','reopen'))
for name in ['tmp','tmp/cc','tmp/audit','out']:Path(name).mkdir(exist_ok=True)
scene=studio.start()
master,vm,w=[shape.build(i) for i in range(3)]
layout.pack([master,vm,w])
pickle.dump(shape.charts,open('tmp/atlas.pkl','wb'))
if 'trial' in sys.argv:
 mat=bpy.data.materials.new('clay')
 vm=studio.weapon(vm,mat);w=studio.weapon(w,mat)
 for obs in [vm,w]:
  examine.examine(obs);examine.gaps(obs)
  for ob in obs:ob.hide_render=True
 sh=scene.display.shading;sh.color_type='SINGLE';sh.light='STUDIO';sh.show_cavity=True;sh.cavity_type='BOTH'
 studio.shots(vm,'clay',True)
 studio.shots(w,'far')
if 'bake' in sys.argv or full:
 import bake
 mat=bpy.data.materials.new('Master')
 high=studio.weapon(master,mat);game=studio.weapon(vm,mat)
 bake.run(high,game)
py=shutil.which('python3') or '/opt/homebrew/bin/python3'
if 'show' in sys.argv or 'quick' in sys.argv or full:
 import export,notes
 if 'quick' not in sys.argv:subprocess.run([py,'paint.py'],check=True)
 scene=studio.start()
 material=studio.material('tmp/oxide.jpg','Burnish')
 high=studio.weapon(vm,material)
 low=studio.weapon(w,material)
 export.save(high,low)
 if 'verify' in sys.argv:
  for group in (high,low):examine.examine(group)
  for name in ('check.py','inspect_asset.py','margins.py','shoulder_check.py'):subprocess.run([py,name],check=True)

 for ob in low:ob.hide_render=True
 studio.shots(high,'vm',True);studio.shots(low,'w')
 arms=studio.sleeves()
 views=[('idle',32),('run',8),('fire',2),('aim-idle',30),('reload',21),('reload',47),('reload-empty',77),('look',25)]
 for ac,t in views+[('look',62),('bolt',9),('bolt',16),('bolt',21),('draw',0),('away',12),('reload',31),('reload',14)]:
  studio.preview(high,arms,pose(ac,t),ac+str(t))
 if 'audit' in sys.argv:
  scene.display.render_aa='OFF'
  for ac,f in frames.items():
   for t in range(f+1):studio.preview(high,arms,pose(ac,t),'audit/'+ac+str(t),352)
  subprocess.run([py,'review.py'],check=True)
 if 'unlit' not in sys.argv:
  from mathutils import Matrix
  studio.shaders(material,'tmp/normal.jpg','tmp/orm.jpg');studio.uniform(arms)
  studio.lighting()
  for ob in arms:ob.hide_render=True
  for ob in high:ob.matrix_world=Matrix.Identity(4)
  for obs,pre in [(high,'vm'),(low,'w')]:
   studio.shots(obs,pre+'lit')
   if pre=='vm':
    for ob in obs:ob.hide_render=False
    studio.render('detail',1600,800,(-.43,-.42,.341),(0,.013,.111),.585)
    studio.render('action',1600,800,(.6,-.21,.26),(0,.074,.077),.644)
    for ob in obs:ob.hide_render=True
  for ob in arms:ob.hide_render=False
  for ac,t in views:studio.preview(high,arms,pose(ac,t),'lit-'+ac+str(t),1120)
  subprocess.run([py,'sheet.py'],check=True)
 notes.write()
if 'verify' in sys.argv or 'reopen' in sys.argv:import roundtrip
