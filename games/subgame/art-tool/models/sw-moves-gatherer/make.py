"""Run with node blender.mjs make.py r3, then python3 review.py r3.
Only the Blender wrapper opens Blender. Each pass solves and bakes the rig,
packs the actions on top of the accepted binary and renders a Workbench proof.
"""
import sys,os
sys.path.insert(0,os.path.abspath('.'))
import bpy
from mathutils import Matrix, Quaternion, Vector
from motion import *
from pin import pin
tag=sys.argv[-1] if sys.argv[-1].isalnum() and sys.argv[-1]!='--' else 'finished'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0;scene.frame_end=120
scene.unit_settings.system='METRIC'
def new(name,data):
 ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);return ob
arm=new('sw-gatherer',bpy.data.armatures.new('sw-gatherer'))
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(parent,a,t) in bones.items():
 e=arm.data.edit_bones.new(n);e.head=rest.t[n][0];e.tail=rest.point(n,t)
 if parent:e.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
B={n:arm.data.bones[n].matrix_local.copy() for n in names}
print('Solving IK',tag,flush=True)
data=detailed()
np.savez('tmp/keys.npz',**{n:M[np.mod(times(n),1)==0] for n,M in data.items()})
np.savez('tmp/dense.npz',**data)
g=json.loads(json.dumps(original.g))
g['animations']=[]
g['accessors']=g['accessors'][:13];g['bufferViews']=g['bufferViews'][:14]
buf=bytearray(original.bin[:original.g['bufferViews'][14]['byteOffset']])
def store(data,kind):
 a=np.array(data,dtype='<f4')
 buf.extend(b'\0'*(-len(buf)%4))
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
 buf.extend(a.tobytes())
 spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
 if kind=='SCALAR':spec.update(min=[0],max=[float(a.max())])
 g['accessors'].append(spec)
 return len(g['accessors'])-1
originals={'sits':original.tracks('sits',121),'sits2':original.tracks('sits2',79)}
local={n:Matrix(mat(*original.local[n])[0]) for n in names}
arm.animation_data_create()
def make_action(label,V):
 action=bpy.data.actions.new(label);action.use_fake_user=True;arm.animation_data.action=action
 L=len(V);temp={};keytimes=times(label)
 for n,(parent,_,_) in bones.items():
  pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
  prev=None
  for t,D in enumerate(V):
   delta=Matrix(D[N(n)]).to_4x4()
   if parent:delta=Matrix(D[N(parent)]).to_4x4().inverted()@delta
   delta=B[n].inverted()@delta@B[n] if parent else Matrix.Identity(4)
   l,q,s=delta.decompose()
   if prev and prev.dot(q)<0:q.negate()
   prev=q
   pb.location=l;pb.rotation_quaternion=q;pb.scale=s
   for prop in ['location','rotation_quaternion','scale']:pb.keyframe_insert(prop,frame=keytimes[t],group=n)
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for kp in fc.keyframe_points:kp.interpolation='LINEAR'
     temp[fc.data_path,fc.array_index]=[kp.co[1] for kp in fc.keyframe_points]
 # Read the linear Blender channels back, composing each with the exact
 # local transform from the GLB (including its coordinate conversion).
 source=store(np.asarray(times(label))/30.,'SCALAR')
 anim=dict(name=label,channels=[],samplers=[])
 g['animations'].append(anim)
 saved={}
 for n,j in zip(names,original.j):
  pb=arm.pose.bones[n]
  def channel(prop,dim):
   return np.array([temp[pb.path_from_id(prop),i] for i in range(dim)]).T
  ts=channel('location',3);qs=channel('rotation_quaternion',4);ss=channel('scale',3)
  track=[[],[],[]]
  for t,(tr,q,s) in enumerate(zip(ts,qs,ss)):
   LQ=local[n]@Matrix.LocRotScale(Vector(tr),Quaternion(q),Vector(s))
   a,r,c=LQ.decompose()
   vals=[a[:],[r.x,r.y,r.z,r.w],c[:]]
   if t==L-1 or (t==0 and label!='snapped'):
    vals=[ch[0] for ch in originals['sits2' if label=='tether' else 'sits'][n]]
   if n in ('root','drum'):vals=[ch[0] for ch in original.local[n]]
   if t and np.dot(track[1][-1],vals[1])<0:vals[1]=-np.asarray(vals[1])
   for dest,elem in zip(track,vals):dest.append(elem)
  saved[n]=tuple(np.asarray(z) for z in track)
  for h,(prop,values,kind) in enumerate(zip(('translation','rotation','scale'),track,('VEC3','VEC4','VEC3'))):
   values=np.asarray(values)
   if prop!='rotation' and abs(values-original.local[n][h]).max()<.000004:continue
   clock=source
   if n=='bundle3' and prop=='translation':
    extra_t,values=pin(saved,times(label));clock=store(extra_t/30,'SCALAR')
    # Match the subframe fix on the editable action as well.
    for layer in action.layers:
     for strip in layer.strips:
      for bag in strip.channelbags:
       for curve in bag.fcurves:
        if curve.data_path==pb.path_from_id('location'):
         k=curve.array_index
         for ft,pos in zip(extra_t,values):
          l=local[n].inverted()@Vector(pos)
          key=curve.keyframe_points.insert(float(ft),l[k],options={'FAST'})
          key.interpolation='LINEAR'
         curve.update()
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=j,path=prop)))
   anim['samplers'].append(dict(input=clock,output=store(values,kind),interpolation='LINEAR'))
 arm.animation_data.action=None
 print('Baked',action.name,action.frame_range[:],flush=True)
for key,V in data.items():make_action(key,V)
g['buffers'][0]['byteLength']=len(buf)
s=json.dumps(g,separators=(',',':')).encode()
s+=b' '*(-len(s)%4);buf.extend(b'\0'*(-len(buf)%4))
with open(output,'wb') as fp:
 fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
print('wrote',output,flush=True)
# Inspect the poses actually evaluated by Blender, with the original skin.
open('tmp/atlas.jpg','wb').write(original.view(6))
tex=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'))
matl=bpy.data.materials.new('India ink');matl.use_nodes=True
nt=matl.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=tex
nt.links.new(node.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
def mesh(n,M):
 me=bpy.data.meshes.new(n);me.from_pydata(M.p.tolist(),[],M.f.tolist());me.update()
 ob=new(n,me);me.materials.append(matl)
 uv=me.uv_layers.new(name='Pigment')
 coords=M.uv.copy();coords[:,:,1]=1-coords[:,:,1]
 uv.data.foreach_set('uv',coords.astype('f').ravel())
 for j,name in enumerate(names):
  group=ob.vertex_groups.new(name=name)
  for i in np.where(M.wt[:,j]>1e-7)[0]:group.add([int(i)],float(M.wt[i,j]),'REPLACE')
 ob.parent=arm;ob.modifiers.new('sw-gatherer','ARMATURE').object=arm
 return ob
objects=[mesh('body',m),mesh('bundle',b)]
arm.animation_data.action=bpy.data.actions['notice'];scene.frame_set(0)
tex.pack();bpy.context.preferences.filepaths.save_version=0

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/gatherer.blend'))
scene.render.engine='BLENDER_WORKBENCH'
scene.view_settings.view_transform='Standard'
sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
scene.world=bpy.data.worlds.new('Paper');scene.world.color=(.47,.45,.42)
sh.background_type='WORLD'
for i,(name,t,a) in enumerate([('notice',0,0),('notice',0,180),('notice',0,90),('notice',0,-42),('noose',24,0),('noose',83,-65),('snapped',17,0),('press',23,4),('press',38,82),('spool',32,0),('spool2',29,0),('lash',33,0),('lash',39,-77),('unwind',31,0),('unwind',50,0),('tether',23,0)]):
 arm.animation_data.action=bpy.data.actions[name];scene.frame_set(t)
 deps=bpy.context.evaluated_depsgraph_get()
 for ob in objects:
  me=bpy.data.meshes.new_from_object(ob.evaluated_get(deps));o=new('flat',me)
  o.rotation_euler[2]=radians(-a)
  o.location=((i%4-1.5)*8.6,0,(1.5-i//4)*6.6-3)
for ob in objects:ob.hide_render=True
camera=new('proof camera',bpy.data.cameras.new('proof camera'))
camera.data.type='ORTHO';camera.data.ortho_scale=34.4
camera.location=(0,-35,0);camera.rotation_euler=(pi/2,0,0);scene.camera=camera
scene.render.resolution_x=2336;scene.render.resolution_y=1792;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('tmp/'+tag+'workbench.png')
bpy.ops.render.render(write_still=True)
