"""Run node blender.mjs make.py to build, package, verify and photograph.
Inputs: refs/walker1.glb and the original turnaround concept.png.
Optional proof targets: ref, check, distance, poses, hem, clashes, audit, sheet.
"""
import bpy, sys, os, math
import numpy as np
from mathutils import Matrix,Vector
from math import pi
P=os.path.dirname(os.path.abspath(__file__))
os.chdir(P)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,P)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('dir',P,args)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=P+'/refs/walker1.glb',bone_heuristic='BLENDER',merge_vertices=True)
rig=bpy.data.objects['walker1']
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def setup():
 s.render.engine='BLENDER_WORKBENCH'
 sh=s.display.shading
 sh.light='FLAT'
 sh.color_type='VERTEX'
 sh.show_specular_highlight=False
 sh.show_cavity=False
 sh.show_shadows=False
 sh.show_object_outline=False
 s.display.render_aa='16'
 s.view_settings.view_transform='Standard'
 s.render.film_transparent=False
 s.world=bpy.data.worlds.new('slate')
 s.world.color=(.068,.082,.12)
 s.render.resolution_percentage=100
def camera(width,height,scale):
 data=bpy.data.cameras.new('proof')
 cam=bpy.data.objects.new('proof',data)
 s.collection.objects.link(cam)
 cam.location=(0,-6,0)
 cam.rotation_euler[0]=pi/2
 data.type='ORTHO'
 data.ortho_scale=scale
 s.camera=cam
 s.render.resolution_x=width
 s.render.resolution_y=height
 return cam
def render(name):
 s.render.filepath=P+'/'+name+'.png'
 bpy.ops.render.render(write_still=True)
def proof():
 for b in rig.data.bones: print(b.name, list(round(k,5) for k in b.head_local), list(round(k,4) for k in b.tail_local))
 for a in bpy.data.actions:print(a.name,list(a.frame_range))
 print(rig.matrix_world)
 setup()
 camera(1800,620,6.04).location.z=.93
 for name in ['body','glow']:
  ob=bpy.data.objects[name]
  print(name,ob.matrix_world,ob.data.color_attributes.keys())
  for group in ob.vertex_groups:
   vs=np.array([v.co[:] for v in ob.data.vertices if any(g.group==group.index and g.weight>.49 for g in v.groups)])
   if len(vs):print(group.name,len(vs),vs.min(0).round(4),vs.max(0).round(4))
  for i,a in enumerate([-90,180,65,0]):
   co=ob.copy()
   s.collection.objects.link(co)
   co.matrix_world=Matrix.Translation(((i-1.5)*1.48,0,0))@Matrix.Rotation(math.radians(a),4,'Z')@ob.matrix_world
  ob.hide_render=True
 render('tmp/original')
if 'ref' in args:proof()
def pixels(image):
 a=np.empty((image.size[1],image.size[0],4),np.float32)
 image.pixels.foreach_get(a.ravel())
 return a[::-1,:,:3].copy()
def getpaint():
 im=bpy.data.images.load(P+'/concept.png')
 im.colorspace_settings.name='Non-Color'
 return pixels(im)*255
def main():
 import sculpt,atelier
 sculpt.build()
 tex=atelier.bake(getpaint())
 img=atelier.save(tex,'tmp/paint.jpg')
 atelier.build(rig,img)
 if 'check' in args:
  setup()
  s.display.shading.color_type='TEXTURE'
  cam=camera(2000,920,4.34);cam.location.z=.943
  for name in ['body','glow']:
   ob=bpy.data.objects[name]
   for x,a in [(-1.35,0),(-.175,-90),(.84,152)]:
    co=ob.copy();s.collection.objects.link(co)
    co.modifiers.clear();co.parent=None
    co.matrix_world=Matrix.Translation((x,0,0))@Matrix.Rotation(math.radians(a),4,'Z')
   ob.hide_render=True
  render('tmp/test')
  cam.data.ortho_scale=2.15;cam.location.z=1.54
  for name in ['body','glow']:
   for i,(x,a) in enumerate([(-.68,0),(0,-47),(.68,90)]):
    bpy.data.objects[f'{name}.{i+1:03d}'].matrix_world=Matrix.Translation((x,0,0))@Matrix.Rotation(math.radians(a),4,'Z')
  s.render.resolution_y=780
  render('tmp/detail')
if 'ref' not in args:main()
def pose(action=None,frame=1):
 rig.data.pose_position='REST' if not action else 'POSE'
 if action:
  ad=rig.animation_data
  ad.use_nla=False
  ad.action=bpy.data.actions[action]
  ad.action_slot=ad.action.slots[0]
  s.frame_set(int(frame),subframe=frame-int(frame))
 bpy.context.view_layer.update()
def geom():
 dg=bpy.context.evaluated_depsgraph_get()
 return [bpy.data.objects[name].evaluated_get(dg) for name in ('body','glow')]
def copyview(x,z,angle,scale=1,pitch=0):
 objs=[]
 rot=Matrix.Rotation(math.radians(pitch),4,'X')@Matrix.Rotation(math.radians(angle),4,'Z')
 for source in geom():
  mesh=bpy.data.meshes.new_from_object(source)
  ob=bpy.data.objects.new('still',mesh);s.collection.objects.link(ob)
  ob.matrix_world=Matrix.Translation((x,0,z))@rot@Matrix.Scale(scale,4)
  objs.append(ob)
 return objs
def poses():
 setup();s.display.shading.color_type='TEXTURE'
 for name in ['body','glow']:bpy.data.objects[name].hide_render=True
 camera(2040,1680,10.2).location.z=3.87
 for k,nm in enumerate(['attack','hit','idle','melt','rise','walk']):
  an=bpy.data.actions[nm]
  print(nm,an.frame_range)
  for j in range(6):
   pose(nm,mix(*an.frame_range,j/6))
   copyview((j-2.5)*1.68,6.62-k*1.36,(-30 if j%2==0 else 10),.65)
 render('tmp/poses')
def mix(a,b,t):return a+(b-a)*t
if 'ref' not in args:
 import package
 package.export()
 bpy.ops.wm.read_factory_settings(use_empty=True)
 s=bpy.context.scene
 s.render.fps=24
 bpy.ops.import_scene.gltf(filepath=P+'/'+package.OUT,bone_heuristic='BLENDER',merge_vertices=True)
 rig=bpy.data.objects['walker1']
 if 'poses' in args:poses()
def clashes():
 from mathutils.bvhtree import BVHTree
 from collections import Counter
 import sculpt
 oo=bpy.data.objects['body']
 faces=[list(p.vertices) for p in oo.data.polygons]
 orig=[i for i,v in enumerate(sculpt.F) if v[-1]==0]
 def group(i):
  return next(n for n,t in [('head',828),('chest',1172),('armR',1396),('handR',1600),('armL',1824),('handL',2028),('apron',2562),('legR',2872),('legL',3182)] if orig[i]<t)
 for a in bpy.data.actions:
  bytype=Counter()
  frames=[]
  print(a.name)
  for j in np.arange(1,round(a.frame_range[1])+.1,.5):
   j=float(j)
   pose(a.name,j)
   src=geom()[0]
   ps=[v.co[:] for v in src.data.vertices]
   bvh=BVHTree.FromPolygons(ps,faces,all_triangles=True)
   pairs=[(i,k) for i,k in bvh.overlap(bvh) if i<k and not set(faces[i]).intersection(faces[k])]
   types=Counter((group(i),group(k)) for i,k in pairs)
   bytype.update(types)
   if pairs:frames.append(j)
  print(a.name,'contact frame range',(min(frames),max(frames)) if frames else 'none')
  if frames: print('regions',bytype)
if not args or 'clashes' in args:clashes()
if 'hem' in args:
 setup();s.display.shading.color_type='TEXTURE'
 for name in ['body','glow']:bpy.data.objects[name].hide_render=True
 camera(2300,1120,2.50).location.z=.824
 pose()
 copyview(-.73,0,-37,1,0)
 copyview(.47,0,130,1,0)
 render('tmp/hem')
if not args or 'audit' in args:
 import inspect_glb
 inspect_glb.compare()
def gallery():
 # All stills from the reimported production GLB, including skinning and compressed texture
 setup()
 s.display.shading.color_type='TEXTURE'
 s.display.render_aa='16'
 for name in ['body','glow']:bpy.data.objects[name].hide_render=True
 render_scale=2;pw,ph=1600,1210
 zoom=344
 cam=camera(pw*render_scale,ph*render_scale,pw/zoom)
 cam.location.z=0
 s.render.film_transparent=True
 s.render.image_settings.color_mode='RGBA'
 ground=[]
 def place(x,y,a,fr,ang,size,pitch=0):
  pose(a,fr)
  oo=copyview(0,0,ang,size,pitch)
  allpoints=[]
  for ob in oo:
   mat=ob.matrix_world
   allpoints.extend([tuple(mat@v.co) for v in ob.data.vertices])
  pts=np.array(allpoints)*zoom
  sx=.5*(pts[:,0].min()+pts[:,0].max())
  dz=pts[:,2].min()
  dx=x-pw*.5-sx
  for ob in oo:
   ob.location+=Vector((dx/zoom,0,(ph*.5-y-dz)/zoom))
  floor=pts[pts[:,2]<dz+36*size]
  cx=dx+pw*.5+floor[:,0].mean()
  ground.append((cx,y,size))
  print('pose',a,ang,'x',x-round(np.ptp(pts[:,0])/2),x+round(np.ptp(pts[:,0])/2),'top',y-round(np.ptp(pts[:,2])))
 def label(text,x,y,size,tracking,rgb=(255,199,112),align='CENTER'):
  curve=bpy.data.curves.new('Lettering','FONT')
  curve.body=text;curve.size=size/zoom
  curve.space_character=tracking
  curve.align_x=align;curve.align_y='CENTER'
  ob=bpy.data.objects.new(text,curve)
  s.collection.objects.link(ob)
  ob.rotation_euler[0]=pi/2
  ob.location=((x-pw*.5)/zoom,-1,(ph*.5-y)/zoom)
  mat=bpy.data.materials.new('ink')
  mat.diffuse_color=[(c/255)**2.2 for c in rgb]+[1]
  ob.data.materials.append(mat)
  bpy.context.view_layer.update()
  print(text,ob.dimensions.x*zoom)
 for x,a in [(264,0),(604,-90),(945,180),(1401,-48)]:
  place(x,733,None,1,a,1)
 for i,(a,f,ang,sc,pitch) in enumerate([('idle',24,8,.54,0),('walk',11,-47,.52,2),('attack',9.5,-10,.502,1),('hit',4,-9,.503,3),('melt',12.5,70,.565,3),('rise',30,-38,.549,-5)]):
  x=(i+.5)*pw/6
  place(x,1136,a,f,ang,sc,pitch)
  label(a.upper(),x,1173,18,1.32)
 label('TALLOW',39,33,29,1.39,align='LEFT')
 label('WALKER   01',226,34,16,1.26,(196,203,205),'LEFT')
 label('3,182 TRIANGLES     /     1024²     /     UNLIT',1560,34,15,1.11,(191,204,213),'RIGHT')
 render('tmp/studio')
 im=bpy.data.images.load(P+'/tmp/studio.png')
 im.colorspace_settings.name='Non-Color'
 data=np.empty((ph*render_scale,pw*render_scale,4),np.float32)
 im.pixels.foreach_get(data.ravel())
 data=data[::-1].copy()
 # layer the flat workbench render on a blue-grey photographic sweep
 z,x=np.mgrid[:ph,:pw].astype(np.float32)
 shade=.88*np.exp(-((z-424)/335)**2)+.36*np.exp(-((z-988)/150)**2)
 shade+=.25*np.exp(-((x-805)/680)**2)
 bg=np.array([34,44,59])+shade[:,:,None]*np.array([27,31,36])
 for cx,cy,sc in ground:
  base=np.exp(-((x-cx)/(132*sc))**2-((z-cy)/(13*sc))**2)*.29
  base+=np.exp(-((x-cx)/(80*sc))**2-((z-cy)/(5*sc))**2)*.41
  bg=bg*(1-base[:,:,None])
 bg[34,385:1196]=[114,102,85]
 bg[764,40:1560]=[115,107,97]
 # Workbench PNG stores straight foreground
 avg=lambda a:a.reshape(ph,render_scale,pw,render_scale,-1).mean(axis=(1,3))
 alpha=data[:,:,3:]
 rgb=avg(data[:,:,:3]*alpha)+(1-avg(alpha))*bg/255
 out=bpy.data.images.new('Unlit sheet',width=pw,height=ph,alpha=False)
 out.colorspace_settings.name='Non-Color'
 pp=np.ones((ph,pw,4),np.float32);pp[:,:,:3]=rgb[::-1]
 out.pixels.foreach_set(pp.ravel());out.update()
 out.file_format='PNG';out.filepath_raw=P+'/out/sheet.png';out.save()
def distance():
 setup()
 s.display.shading.color_type='TEXTURE'
 s.world.color=(.009,.012,.025)
 for name in ['body','glow']:bpy.data.objects[name].hide_render=True
 cam=camera(1600,680,5.05)
 cam.location.z=.94
 for i,(angle,d) in enumerate([(0,2),(31,3),(-12,5),(0,8),(-15,12),(0,15)]):
  pose('walk' if i%2 else 'idle',i+2)
  copyview([-1.91,-.87,0,.67,1.26,1.87][i],.91*(1-2/d),angle,2/d)
 render('tmp/distance')
 for ob in list(s.objects):
  if ob.name.startswith('still'):bpy.data.objects.remove(ob,do_unlink=True)
if 'distance' in args:distance()
if not args or 'sheet' in args:gallery()
