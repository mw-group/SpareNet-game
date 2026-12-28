import bpy,math,sys,os
from mathutils import Matrix,Vector
from pathlib import Path
D=Path(__file__).resolve().parent
os.chdir(D)
sys.path.insert(0,str(D))
from views import poses,names,limits
import subprocess
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('RUN',D,args)
def render(path,stem,views,size=350,cols=4,ref=False):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading
 sh.light='FLAT'
 sh.color_type='VERTEX' if ref else 'TEXTURE'
 sh.show_specular_highlight=False
 sh.show_object_outline=sh.show_cavity=sh.show_shadows=False
 sc.view_settings.view_transform='Standard'
 sc.render.film_transparent=True
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGBA'
 sc.render.resolution_percentage=100
 sc.display.render_aa='16'
 rows=math.ceil(len(names)*len(views)/cols)
 sc.render.resolution_x=size*cols
 sc.render.resolution_y=size*rows
 ca=bpy.data.cameras.new('lens')
 cam=bpy.data.objects.new('photo',ca)
 sc.collection.objects.link(cam)
 ca.type='ORTHO'
 ca.ortho_scale=max(cols,rows)
 cam.location=(0,0,10)
 sc.camera=cam
 for i,n in enumerate(names):
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.gltf(filepath=str(D/path/(n+'.glb')),merge_vertices=False)
  objs=[o for o in bpy.context.selected_objects if o.type=='MESH']
  for ob in objs:
   if ref:print(n,ob.name,[a.name for a in ob.data.color_attributes],ob.dimensions[:])
  vv=[ob.matrix_world @ v.co for ob in objs for v in ob.data.vertices]
  vv0=[ob.matrix_world.copy() for ob in objs]
  for k,view in enumerate(views):
   a,b=view(n) if callable(view) else view
   mat=Matrix.Rotation(math.radians(b-90),4,'X')@Matrix.Rotation(math.radians(-a),4,'Z')
   v2=[mat@v for v in vv]
   mx=Vector(map(max,zip(*v2)))
   mn=Vector(map(min,zip(*v2)))
   j=i*len(views)+k
   off=Vector(((j%cols+.5)-cols/2,rows/2-(j//cols+.5),0))
   mt=Matrix.Translation(off)@Matrix.Scale(.88/max((mx-mn).xy),4)@Matrix.Translation(-(mn+mx)*.5)@mat
   for ob,m in zip(objs,vv0):
    if k!=0:
     ob=ob.copy()
     sc.collection.objects.link(ob)
    ob.matrix_world=mt@m
 sc.render.filepath=str(D/(stem+'.png'))
 bpy.ops.render.render(write_still=True)
def build():
 import sculpt as s
 if 'quick' not in args:subprocess.run(['python3','paint.py'],check=True)
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for n,lim in zip(names,limits):
  print(n)
  models=s.dice(n=='die2') if n.startswith('die') else s.marble(n=='marble2') if n.startswith('marble') else getattr(s,n)()
  s.saveglb(n,models,lim)
def distance():
 sc=bpy.context.scene
 # Workbench flat image in a phone-sized 60 degree vertical field of view.
 ca=sc.camera
 ca.data.type='PERSP'
 ca.data.sensor_fit='VERTICAL';ca.data.sensor_height=32;ca.data.lens=16/math.tan(math.radians(30))
 ca.data.clip_end=220
 ca.location=(0,-72,13.5);ca.rotation_euler[0]=math.radians(87)
 sc.render.resolution_x=1600;sc.render.resolution_y=900
 x=-61
 for n in ['plant','mug','die','pin','button','clip','marble2','cookie','coins','marble','die2','clock','lamp']:
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.gltf(filepath=str(D/'out'/(n+'.glb')))
  group=[o for o in bpy.context.selected_objects if o.type=='MESH']
  m=Matrix.Rotation(math.radians(-29 if n!='lamp' else -46),4,'Z')
  v=[(m@ob.matrix_world@p.co).x for ob in group for p in ob.data.vertices]
  for ob in group: ob.matrix_world=Matrix.Translation((x-min(v),0,0))@m@ob.matrix_world
  x+=max(v)-min(v)+1.32
 print('distance right',x)
 sc.render.filepath=str(D/'distance.png')
 bpy.ops.render.render(write_still=True)
if 'refs' in args or not args:
 render('refs','refs-render',[(26,28),(-146,36)],246,6,True)
if 'refs' not in args:
 if 'view' not in args:build()
 from inspect_mesh import examine
 for n in names:examine(n)
 render('out','tmp/proof',[(28,31),(-145,28)],294,4)
 render('out','tmp/orthos',[(0,0),(90,0),(180,0),(270,0),(10,65),(-27,-38)],242,6)
 render('out','tmp/pair',[lambda n:poses[n][0],lambda n:poses[n][1]],640,6)
 for ob in list(bpy.context.scene.objects):
  if ob.type=='MESH':bpy.data.objects.remove(ob,do_unlink=True)
 distance()
 for script in ['sheet.py','report.py']:subprocess.run(['python3',script],check=True)
