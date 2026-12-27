"""Rebuild the motion sheet and bake.

    node blender.mjs make.py
    python3 proof.py

The Blender stage takes the original bind, solves all 932 samples with the shared
controls, bakes the actions and composes the GLB. The independent proof stage
evaluates the delivered GLB, tests the skin and makes all the strips and notes.
"""
import sys,os,copy
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from motion import *
import bpy
from mathutils import Vector,Quaternion,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=max(clips.values())
scene.unit_settings.system='METRIC'
def obj(n,d):
 o=bpy.data.objects.new(n,d);scene.collection.objects.link(o);return o
arm=obj('sw-gatherer',bpy.data.armatures.new('sw-gatherer'))
bpy.context.view_layer.objects.active=arm;arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for n,(parent,_,tip) in bones.items():
 e=arm.data.edit_bones.new(n);e.head=r.t[n][0];e.tail=r.point(n,tip)
 if parent:e.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
B={n:arm.data.bones[n].matrix_local.copy() for n in bones}
# Verify the Blender bones against the original inverse bind matrices.
assert np.max(abs(np.stack([np.array(B[n]) for n in names])-G.T@np.linalg.inv(ib)))<3e-6
open('tmp/original.jpg','wb').write(view(6))
tex=bpy.data.images.load(os.path.abspath('tmp/original.jpg'))
mat=bpy.data.materials.new('India ink');mat.use_nodes=True
nt=mat.node_tree;node=nt.nodes.new('ShaderNodeTexImage');node.image=tex
nt.links.new(node.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
def load_mesh(hull):
 me=bpy.data.meshes.new(hull.name)
 me.from_pydata(hull.p.tolist(),[],hull.f.tolist());me.update()
 me.materials.append(mat)
 uv=me.uv_layers.new(name='Pigment');q=hull.uv.copy();q[:,:,1]=1-q[:,:,1]
 uv.data.foreach_set('uv',q.astype('f').ravel())
 ob=obj(hull.name,me)
 for i,n in enumerate(names):
  vg=ob.vertex_groups.new(name=n)
  for j in np.where(hull.wt[:,i]>0)[0]:vg.add([int(j)],float(hull.wt[j,i]),'REPLACE')
 ob.parent=arm;ob.modifiers.new('sw-gatherer','ARMATURE').object=arm
 return ob
obs=[load_mesh(h) for h in (m,b)]
bpy.context.view_layer.update()
# Retain the static part of the Blender file byte for byte. Discard every
# animation buffer view, accessor and channel from the previous sheet.
g=copy.deepcopy(ref);g['animations']=[]
g['accessors']=g['accessors'][:13];g['bufferViews']=g['bufferViews'][:14]
out=bytearray(buf[:ref['bufferViews'][14]['byteOffset']])
def access(A,kind):
 a=np.ascontiguousarray(A,dtype='<f4')
 g['bufferViews'].append(dict(buffer=0,byteOffset=len(out),byteLength=a.nbytes))
 out.extend(a.tobytes())
 spec=dict(bufferView=len(g['bufferViews'])-1,count=len(a),type=kind,componentType=5126)
 if kind=='SCALAR':spec.update(min=[0],max=[float(a.max())])
 g['accessors'].append(spec)
 return len(g['accessors'])-1
def restmat(k):
 node=g['nodes'][k]
 x,y,z,w=node.get('rotation',[0,0,0,1])
 return Matrix.LocRotScale(Vector(node.get('translation',[0,0,0])),Quaternion((w,x,y,z)),Vector(node.get('scale',[1,1,1])))
bind_local=[restmat(k) for k in joints]
defaults={'translation':(0,0,0),'rotation':(0,0,0,1),'scale':(1,1,1)}
refkeys={a['name']:channels(a) for a in ref['animations'][:2]}
def initial(pose,k,prop):
 return refkeys[pose][k,prop][0] if (k,prop) in refkeys[pose] else ref['nodes'][k].get(prop,defaults[prop])
def samples(n):
 if n in ('grasp','glance','hurt'):return {0:'sits',-1:'sits'}
 if n=='gather':return {0:'sits',**{i:'sits2' for i in range(68,91)}}
 if n=='hurt2':return {0:'sits2',-1:'sits2'}
 if n=='open':return {0:'sits'}
 if n=='rise':return {-1:'sits'}
 if n=='ties':return {0:'sits2'}
 return {}
def linear(action):
 for layer in action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for pt in fc.keyframe_points:pt.interpolation='LINEAR'
arm.animation_data_create()
poses={}
for name,L in clips.items():
 print('solving',name,L,flush=True)
 states=build(name);poses[name]=states
 anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
 times=access(np.arange(L+1)/30,'SCALAR')
 action=bpy.data.actions.new(name);action.use_fake_user=True
 arm.animation_data.action=action
 for j,n in enumerate(names):
  k=joints[j];parent=bones[n][0];pj=names.index(parent) if parent else None
  pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION';last=None
  inv=B[n].inverted();track={x:[] for x in defaults}
  for f,D in enumerate(states):
   delta=Matrix(D[j]).to_4x4()
   if parent:delta=inv@Matrix(D[pj]).to_4x4().inverted()@delta@B[n]
   else:delta=Matrix.Identity(4)
   loc,q,s=delta.decompose()
   if last is not None and last.dot(q)<0:q.negate()
   last=q;pb.location=loc;pb.rotation_quaternion=q;pb.scale=s
   for key in ['location','rotation_quaternion','scale']:pb.keyframe_insert(key,frame=f,group=n)
   T,U,V=(bind_local[j]@pb.matrix_basis).decompose()
   track['translation'].append(T[:]);track['rotation'].append((U.x,U.y,U.z,U.w));track['scale'].append(V[:])
  for prop,values in track.items():
   A=np.array(values)
   for i,pose in samples(name).items():A[i]=initial(pose,k,prop)
   if n in ('root','drum'):A[:]=initial('sits',k,prop)
   if name=='glance' and n!='eye':A[:]=initial('sits',k,prop)
   if prop=='rotation':
    for i in range(1,len(A)):
     if A[i-1]@A[i]<0:A[i]*=-1
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=k,path=prop)))
   anim['samplers'].append(dict(input=times,output=access(A,'VEC4' if prop=='rotation' else 'VEC3'),interpolation='LINEAR'))
 linear(action);arm.animation_data.action=None
g['buffers'][0]['byteLength']=len(out)
data=json.dumps(g,separators=(',',':')).encode()
data+=b' '*(-len(data)%4)
with open('out/sw-moves-gatherer2.glb','wb') as fp:
 fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(out),len(data),b'JSON')+data+struct.pack('<I4s',len(out),b'BIN\0')+out)
print('baked',len(poses),len(out),flush=True)
# Workbench contact print, from evaluated action data.
scene.render.engine='BLENDER_WORKBENCH'
scene.view_settings.view_transform='Standard'
sh=scene.display.shading
sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
scene.world=bpy.data.worlds.new('Paper');scene.world.color=(.58,.55,.5);sh.background_type='WORLD'
for ob in obs:ob.hide_render=True
studies=[('grasp',0,0),('grasp',53,-17),('glance',14,75),('gather',29,0),
         ('hurt',5,84),('hurt2',4,-36),('open',70,66),('killed',44,10),
         ('rise',20,0),('ties',45,195),('tied',0,0),('die',163,-95)]
for i,(act,t,angle) in enumerate(studies):
 arm.animation_data.action=bpy.data.actions[act];scene.frame_set(t)
 dg=bpy.context.evaluated_depsgraph_get()
 for ob,hull in zip(obs,[m,b]):
  ob0=ob.evaluated_get(dg);me=ob0.data.copy()
  xyz=np.empty(len(hull.p)*3,'f');me.vertices.foreach_get('co',xyz)
  xyz=xyz.reshape(-1,3)
  err=abs(xyz-deform(hull,poses[act][t])).max()
  print('skin',act,ob.name,round(float(err),6),flush=True)
  P=xyz@rot(Z,-angle).T
  P[:,0]+=((i%4)-1.5)*7.3
  if abs(angle)>40 and abs(angle)<120:P[:,0]+=-1.23 if angle<0 else 1.23
  P[:,2]+=(2-i//4)*6.75
  me.vertices.foreach_set('co',P.astype('f').ravel());me.update()
  obj('proof',me)
camera=obj('proof camera',bpy.data.cameras.new('proof camera'));camera.data.type='ORTHO';camera.data.ortho_scale=29.2
camera.location=(0,-30,9.92);camera.rotation_euler=(pi/2,0,0);scene.camera=camera
scene.render.resolution_x=2048;scene.render.resolution_y=1440;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('tmp/workbench.png')
bpy.ops.render.render(write_still=True)
