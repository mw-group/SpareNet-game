"""Unlit Workbench views of the exported asset. Only the standing turn uses a display pose."""
from asset import *
import os,bpy,subprocess,shutil
from mathutils import Vector
from math import sin,cos,radians
from count import Controls
def display_pose():
 # Relaxed turntable pose, never added to the action library.
 rig=Controls();rig.L=base.copy();rig.W=world(base)
 for tag,sign in [('R',-1),('L',1)]:
  for name,a in [('arm',33),('fore',36),('leg',-3)]:
   k=name+tag
   rig.orient(k,rot(Z,-sign*a)@rot(X,-5 if name=='fore' else 0)@rest[k][1])
  rig.orient('foot'+tag,rot(Y,sign*7)@rest['foot'+tag][1])
 R=rig.W['handR'][1]
 # Slight drop of the point
 rig.orient('handR',rot(X,29)@R)
 return rig.L
def setup():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30
 bpy.ops.import_scene.gltf(filepath=os.path.abspath(outpath))
 arm=next(o for o in sc.objects if o.type=='ARMATURE')
 assert arm.name=='sw-human' and len(arm.data.bones)==32
 assert {a.name for a in bpy.data.actions}==set(old)|{'count'}
 print('Reimport',arm.name,[(a.name,list(a.frame_range)) for a in bpy.data.actions])
 for t in arm.animation_data.nla_tracks:t.mute=True
 c=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'))
 sc.collection.objects.link(c);sc.camera=c
 sc.render.resolution_percentage=100;sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
 sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA';sc.render.image_settings.file_format='PNG'
 sc.view_settings.view_transform='Standard'
 for m in bpy.data.materials:
  if m.node_tree:
   for node in m.node_tree.nodes:
    if node.type=='TEX_IMAGE':m.node_tree.nodes.active=node
 return sc,arm,c
def compose(short=False):
 s,ob,c=setup()
 g,b=read(outpath)
 MS=[mesh(g,b,i) for i in range(3)]
 actions=clips(g,b)
 objs=[s.objects[k] for k in ('body','sword','case')]
 def frame(name,t,maxparts=3):
  ob.animation_data.action=bpy.data.actions[name]
  s.frame_set(t)
  L=sample(actions[name],t)
  return np.vstack([skin(L,m) for m in MS[:maxparts]])
 def bounds(P,az,el):
  u,v=map(radians,(az,el))
  basis=np.array([[cos(u),-sin(u)*sin(v),sin(u)*cos(v)],[0,cos(v),sin(v)],[-sin(u),-cos(u)*sin(v),cos(u)*cos(v)]])
  a=P@basis
  return np.ptp(a,0),basis@((a.max(0)+a.min(0))*.5),basis[:,2]
 def render(name,w,h,aim,direction,width=None,eye=None,lens=None,aa=2):
  if eye is None:
   eye=aim+direction*4
   c.data.type='ORTHO';c.data.sensor_fit='AUTO';c.data.ortho_scale=width*max(1,h/w)
  else:
   c.data.type='PERSP';c.data.lens=lens;c.data.sensor_fit='HORIZONTAL';c.data.sensor_width=36
  c.location=(eye[0],-eye[2],eye[1])
  c.rotation_euler=(Vector((aim[0],-aim[2],aim[1]))-c.location).to_track_quat('-Z','Y').to_euler()
  s.render.resolution_x=w*aa;s.render.resolution_y=h*aa
  s.render.filepath=os.path.abspath('tmp/'+name+'.png');bpy.ops.render.render(write_still=True)
 # A neutral standing plate is prepared from the same skin, UVs and indices in a private scene.
 s.camera.data.sensor_fit='AUTO'
 posed=[]
 for obj,m in zip(objs[:2],MS):
  V=skin(display_pose(),m)
  me=bpy.data.meshes.new('study')
  me.from_pydata([(x,-z,y) for x,y,z in V],[],m[-1].tolist())
  me.uv_layers.new().data.foreach_set('uv',(m[2][m[-1]]*[1,-1]+[0,1]).astype('f').ravel())
  me.materials.append(obj.data.materials[0])
  new=bpy.data.objects.new('study',me);s.collection.objects.link(new)
  posed.append(new)
 for obj in objs:obj.hide_render=True
 P=np.concatenate([skin(display_pose(),m) for m in MS[:2]])
 for i,az in enumerate((0,90,180,26)):
  size,aim,d=bounds(P,az,0)
  print('standing extent',az,size)
  render('turn'+str(i),400,704,aim,d,max(1.944*400/704,size[0]*1.07))
 for obj in posed:obj.hide_render=True
 for obj in objs:obj.hide_render=False
 for i,az in enumerate((0,90,180,33)):
  size,aim,d=bounds(frame('talk',0),az,8)
  render('sit'+str(i),400,356,aim,d,max(size[0]*1.08,size[1]*400/333))
 frame('talk',22)
 render('game',532,462,[.14,.334,.25],None,eye=np.array([0,1.63,2.5]),lens=48.2,aa=3)
 for meters in (3,5):
  render('distance'+str(meters),530,455,[.14,.334,.25],None,eye=np.array([0,1.63,meters]),lens=48.2,aa=3)
 render('face',485,445,[.008,.827,.02],bounds(P,9,12)[2],.412)
 frame('talk',0)
 objs[0].hide_render=True;objs[1].hide_render=True
 render('chest',493,445,[.55,.17,0],bounds(P,18,14)[2],.627,aa=3)
 objs[0].hide_render=False;objs[1].hide_render=False
 frame('count',47)
 render('study',622,445,[.447,.32,.20],bounds(P,30,12)[2],1.025)
 if short:return
 spec=[('stay',[0,18,32,50,76,102,136,161],-21,13),
       ('talk',[0,22,35,46,61,78,91,108],7,13),
       ('stand',[0,10,16,23,30,37,46,60],-32,6),
       ('flinch',[0,5,8,14,19,24,29,36],18,8),
       ('count',[0,17,27,35,42,50,70,88],5,11)]
 for name,times,az,el in spec:
  h=294 if name=='stand' else 192
  cloud=[frame(name,t) for t in times]
  sizes,aim,d=bounds(np.concatenate(cloud),az,el)
  width=max(sizes[0]*1.061,sizes[1]*200/(h-13))
  for t,P in zip(times,cloud):
   frame(name,t)
   render(name+str(t),200,h,aim,d,width,aa=3)
 Path('tmp/frames.json').write_text(json.dumps(spec))
 env=os.environ.copy();env['TMPDIR']=os.path.abspath('tmp')
 subprocess.run([shutil.which('python3') or 'python3','-B','sheet.py'],env=env,check=True)
