"""Run in the supplied Blender worker with node blender.mjs make.py
'proof' as the argument skips only the large filmstrips and notes."""
import os,sys,shutil,subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
import bpy
from mathutils import Matrix,Quaternion,Vector
from motion import *
from asset import Asset,path
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=108
sc.unit_settings.system='METRIC'
B=np.diag([1.,-1.,1.])
asset=Asset()
def link(n,d):
 o=bpy.data.objects.new(n,d);sc.collection.objects.link(o);return o
# Set up the original control rig on the accepted game mesh.
arm=link('sw-listener',bpy.data.armatures.new('sw-listener'))
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(parent,a,b) in roles.items():
 bone=arm.data.edit_bones.new(n);bone.head=B@a*.001;bone.tail=B@b*.001
 if parent:bone.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
basis={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
me=bpy.data.meshes.new('body')
me.from_pydata((asset.P@B*.001).tolist(),[],asset.F.tolist());me.update()
uv=me.uv_layers.new(name='Paper')
for poly in me.polygons:
 poly.use_smooth=True
 for j in poly.loop_indices:
  u,vv=asset.uv[me.loops[j].vertex_index];uv.data[j].uv=(u,1-vv)
mat=bpy.data.materials.new(asset.g['materials'][0]['name'])
if mat.node_tree is None:mat.use_nodes=True
tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
with open('tmp/paper.jpg','wb') as f:f.write(asset.jpeg)
tex.image=bpy.data.images.load(os.path.abspath('tmp/paper.jpg'));tex.image.pack()
tex.location=(-440,280);mat.node_tree.nodes.active=tex
mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
me.materials.append(mat);ob=link('body',me);ob.parent=arm
mod=ob.modifiers.new('Listener','ARMATURE');mod.object=arm
vg={n:ob.vertex_groups.new(name=n) for n in roles}
for i,row in enumerate(asset.W):
 for n,w in row.items():vg[n].add([i],float(w),'REPLACE')
bpy.context.view_layer.update()
asset.clear()
arm.animation_data_create()
def local(n,tr):
 par,a,_=roles[n]
 if par is None:return Quaternion(),Vector((0,0,0))
 r,t=tr[n];rp,tp=tr[par]
 q=Matrix(basis[n].T@B@rp.T@r@B@basis[n]).to_quaternion()
 delta=Vector(basis[n].T@B@(rp.T@(r@a+t-tp)-a)*.001)
 return q,delta
def home(name,t):
 return (name in ('knock','hurt','open','die') and t<=1) or (name in ('rise','knock','hurt') and t>=int(clips[name]-.5))
def bake(name):
 act=bpy.data.actions.new(name);act.use_fake_user=True;arm.animation_data.action=act
 times=samples(name)
 poses=[listening if home(name,t) else actions[name](t) for t in times]
 tracks={}
 for n in roles:
  i=asset.idx[n];node=asset.nodes[i]
  pbone=arm.pose.bones[n];pbone.rotation_mode='QUATERNION'
  x,y,z,w=node.get('rotation',[0,0,0,1])
  base=Quaternion((w,x,y,z));origin=Vector(node.get('translation',[0,0,0]))
  qr=[];qt=[];last=None
  for t,tr in zip(times,poses):
   q,delta=local(n,tr)
   if last and q.dot(last)<0:q.negate()
   last=q
   pbone.rotation_quaternion=q;pbone.location=delta
   pbone.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
   pbone.keyframe_insert('location',frame=float(t),group=n)
   Q=base@q;Q.normalize()
   r=np.array((Q.x,Q.y,Q.z,Q.w))
   p=np.array(origin+base@delta)
   if tr is listening or n=='root':
    r=asset.data['listens'][i,'rotation'][0];p=asset.data['listens'][i,'translation'][0]
   if qr and r@qr[-1]<0:r=-r
   qr.append(r);qt.append(p)
  tracks[i,'rotation']=qr;tracks[i,'translation']=qt
 for layer in act.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
 arm.animation_data.action=None
 for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 asset.animation(name,times,tracks)
 print('Baked',name,len(times),'poses',flush=True)
for clip in clips:bake(clip)
asset.save()
pub=Asset(path)
# Check the evaluated Blender armature against independent glTF playback.
def native(n,t):
 arm.animation_data.action=bpy.data.actions[n]
 sc.frame_set(int(t),subframe=t-int(t))
 deps=bpy.context.evaluated_depsgraph_get()
 obj=ob.evaluated_get(deps)
 p=np.empty(3*len(asset.P),np.float32)
 obj.data.vertices.foreach_get('co',p)
 return p.reshape(-1,3).astype(float)@B*1000.
for n in clips:
 err=max(np.max(np.abs(native(n,t)-pub.frame(n,t))) for t in samples(n))
 print(n,'Blender vs GLB max error (mm)',round(err,6),flush=True)
 assert err<.02
arm.animation_data.action=bpy.data.actions['knock'];sc.frame_set(0)
# Keep an editable project in the workspace without registering it in Blender's recent files.
bpy.data.libraries.write(os.path.abspath('tmp/Listener.blend'),{sc,*bpy.data.actions},fake_user=True,compress=True)
def proof():
 arm.hide_render=True;ob.hide_render=True
 cam=link('review',bpy.data.cameras.new('review'));sc.camera=cam
 cam.location=(0,-9,0);cam.rotation_euler.x=pi/2;cam.data.type='ORTHO';cam.data.ortho_scale=12.5
 for row,poses in enumerate([[('knock',0,0),('knock',18,0),('knock',41,-45),('knock',42,-82),('knock',87,8)],
      [('hurt',6,0),('open',15,-17),('killed',22,15),('killed',48,-23),('rise',15,23)],
      [('die',34,0),('die',84,0),('die',84,-63),('knock',0,90),('knock',0,180)]]):
  for i,(n,t,a) in enumerate(poses):
   m=me.copy();p=native(n,t)
   m.vertices.foreach_set('co',(p@B*.001).astype('f').ravel());m.update()
   ins=link('proof',m);a=radians(a);ins.rotation_euler.z=-a
   ins.location=((i-2)*2.5+.65*sin(a)+.153,.65*cos(a),(1-row)*2.5-1.14)
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False
 sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
 sc.view_settings.view_transform='Standard'
 sc.render.resolution_x=2100;sc.render.resolution_y=1260;sc.render.resolution_percentage=100
 sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG'
 sc.render.filepath=os.path.abspath('tmp/workbench.png')
 bpy.ops.render.render(write_still=True)
proof()
if 'proof' not in sys.argv:
 python=shutil.which('python3') or '/opt/homebrew/bin/python3'
 subprocess.run([python,'publish.py'],check=True,timeout=220)
