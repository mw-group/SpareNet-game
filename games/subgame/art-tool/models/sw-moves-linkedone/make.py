"""Rebuild in the task directory with node blender.mjs make.py"""
import os,sys,struct,json,subprocess,shutil
from copy import deepcopy
HERE=os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)
sys.path.insert(0,HERE)
import bpy
from mathutils import Vector,Matrix,Quaternion
from motions import bones,unit,motion,lengths,Y,Z,np
from asset import Asset,source,target
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
def reset():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=84
 sc.view_settings.view_transform='Standard'
 return sc
def puppet(A):
 # Align rolls exactly as the accepted control rig does, in Blender axes.
 sc=reset()
 arm=bpy.data.objects.new('sw-linkedone',bpy.data.armatures.new('sw-linkedone'))
 sc.collection.objects.link(arm)
 bpy.context.view_layer.objects.active=arm;arm.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 for n,(parent,a,b) in bones.items():
  bone=arm.data.edit_bones.new(n)
  bone.head=a*.001;bone.tail=b*.001
  bone.align_roll(Vector(Z if abs(unit(b-a)[2])<.92 else Y))
  if parent:bone.parent=arm.data.edit_bones[parent]
 bpy.ops.object.mode_set(mode='OBJECT')
 mesh=bpy.data.meshes.new('body')
 mesh.from_pydata((A.pts[:,[0,2,1]]*[1,-1,1]).tolist(),[],A.F.tolist());mesh.update()
 for f in mesh.polygons:f.use_smooth=True
 uv=mesh.uv_layers.new(name='Plate');P=A.uv.copy();P[:,:,1]=1-P[:,:,1]
 uv.data.foreach_set('uv',P.astype('f').ravel())
 skin=bpy.data.objects.new('body',mesh);sc.collection.objects.link(skin);skin.parent=arm
 for i,n in enumerate(A.ns):
  g=skin.vertex_groups.new(name=n)
  for j in np.where(A.W[:,i]>0)[0]:g.add([int(j)],float(A.W[j,i]),'REPLACE')
 skin.modifiers.new('Skin','ARMATURE').object=arm
 skin.data.materials.append(linen())
 bpy.context.view_layer.update()
 return arm
def linen():
 mat=bpy.data.materials.new('Washed linen');mat.use_nodes=True
 tree=mat.node_tree;tree.nodes.clear()
 output=tree.nodes.new('ShaderNodeOutputMaterial')
 em=tree.nodes.new('ShaderNodeEmission')
 tx=tree.nodes.new('ShaderNodeTexImage')
 tx.image=bpy.data.images.load(os.path.abspath('tmp/source.jpg'))
 tree.links.new(tx.outputs[0],em.inputs[0]);tree.links.new(em.outputs[0],output.inputs['Surface'])
 tree.nodes.active=tx;mat.use_backface_culling=True
 return mat
def times_for(n,last):
 # End handles match zero velocity at both sides of the join.
 t=set(np.arange(0,last,1.))|{0.,.1,last-.1,last}
 if n=='clutch':
  t.update(np.arange(1,10.51,.5));t.add(16.5)
  t.update(np.arange(21,26,.125));t.update([23.72,24.0625,24.09375,24.15625,24.258])
 if n in ('open','rise','fallen','hurt'):
  t.update(np.arange(21 if n=='fallen' else 0,15 if n=='open' else last,.5))
 if n=='killed':t.update(np.arange(17,45,.5))
 if n=='die':t.update(np.arange(18,30,.5))
 return sorted(t)
def bake(A,arm):
 # Keep the approved GLB chunks verbatim. Retire all samplers and buffers
 # belonging to lies and crawls. Only the baked action tracks are appended.
 g=deepcopy(A.g)
 access=min(s['input'] for a in g['animations'] for s in a['samplers'])
 cut=g['accessors'][access]['bufferView']
 buf=bytearray(A.bin[:g['bufferViews'][cut]['byteOffset']])
 del g['bufferViews'][cut:];del g['accessors'][access:];g['animations']=[]
 def write(a,kind):
  a=np.asarray(a,dtype='<f4')
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
  buf.extend(a.tobytes())
  spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
  if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
  g['accessors'].append(spec)
  return len(g['accessors'])-1
 ids={n['name']:i for i,n in enumerate(g['nodes'])}
 base={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
 arm.animation_data_create()
 ref={}
 lies=next(a for a in A.g['animations'] if a['name']=='lies')
 for ch in lies['channels']:
  sampler=lies['samplers'][ch['sampler']]
  key=ch['target']['path']+A.nodes[ch['target']['node']]['name']
  ref[key]=A.read(sampler['output'])[0].tolist()
 for name,last in lengths.items():
  times=times_for(name,last)
  controls=[motion(name,t if t>.11 and t<last-.11 else (0 if t<=.11 else last)) for t in times]
  an=dict(name=name,channels=[],samplers=[]);g['animations'].append(an)
  inp=write(np.array(times)/30,'SCALAR')
  def channel(n,path,data):
   for j in [0,1,-2,-1]:
    if (j>=0 and name in ('clutch','hurt','open','die')) or (j<0 and name in ('clutch','fallen','hurt','rise')):
     data[j]=ref[path+n].copy()
   for j in range(1,len(data)):
    if path=='rotation' and np.dot(data[j-1],data[j])<0:data[j]=[-x for x in data[j]]
   an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=ids[n],path=path)))
   an['samplers'].append(dict(input=inp,output=write(data,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
  act=bpy.data.actions.new(name);act.use_fake_user=True;arm.animation_data.action=act
  for n,(parent,head,tail) in bones.items():
   pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
   node=g['nodes'][ids[n]]
   x,y,z,w=node.get('rotation',[0,0,0,1])
   basis=Quaternion((w,x,y,z))
   prev=None;rots=[];locs=[]
   for t,r in zip(times,controls):
    q=Matrix(base[n].T@r.d[parent][1].T@r.d[n][1]@base[n]).to_quaternion() if parent else Quaternion()
    if prev and q.dot(prev)<0:q.negate()
    prev=q
    pb.rotation_quaternion=q
    pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
    qj=basis@q;qj.normalize()
    rots.append([qj.x,qj.y,qj.z,qj.w])
    if n=='hips':
     pb.location=base[n].T@(r.d[n][0]-head)*.001
     pb.keyframe_insert('location',frame=float(t),group=n)
     locs.append(list(Vector(node.get('translation',[0,0,0]))+basis@pb.location))
   channel(n,'rotation',rots)
   if n=='hips':channel(n,'translation',locs)
  for layer in act.layers:
   for st in layer.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for kp in fc.keyframe_points:kp.interpolation='LINEAR'
  arm.animation_data.action=None
  print(name,len(times),act.frame_range[:])
 arm.animation_data.action=bpy.data.actions['clutch'];bpy.context.scene.frame_set(12)
 g['buffers'][0]['byteLength']=len(buf)
 js=json.dumps(g,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 with open(target,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON'))
  f.write(js+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def run():
 a=Asset(source)
 with open('tmp/source.jpg','wb') as f:f.write(a.jpeg)
 bake(a,puppet(a))
 b=Asset(target)
 if 'quick' in sys.argv:return
 from checkfile import verify
 verify(a,b)
 if 'check' in sys.argv:return
 from proof import render
 render(b,reset,linen)
 env=os.environ.copy()
 for k in ['PYTHONHOME','PYTHONPATH']:env.pop(k,None)
 py=shutil.which('python3') or '/opt/homebrew/bin/python3'
 if os.path.isfile('/opt/homebrew/bin/python3'):py='/opt/homebrew/bin/python3'
 subprocess.run([py,'printsheet.py'],env=env,cwd=HERE,check=True)
if __name__=='__main__':run()
