"""Build with node blender.mjs make.py."""
import os,sys,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
from asset import *
import bpy
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from boards import Board
start=time.time()
def log(*args):print('%6.2f'%(time.time()-start),*args,flush=True)
def rig():
 a=bpy.data.objects.new('sw-straightener',bpy.data.armatures.new('sw-straightener'))
 bpy.context.collection.objects.link(a);bpy.context.view_layer.objects.active=a
 a.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for n,(p,h,t) in Bones.items():
  b=a.data.edit_bones.new(n);b.head=h;b.tail=t;b.align_roll(Vector(Y if abs(unit(t-h)@Y)<.95 else Z))
  if p:b.parent=a.data.edit_bones[p]
 bpy.ops.object.mode_set(mode='OBJECT')
 a.animation_data_create()
 return a
def bake(src):
 arm=rig()
 rest={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
 g=src.g
 offset=g['bufferViews'][14]['byteOffset']
 src.buf=src.buf[:offset];g['bufferViews']=g['bufferViews'][:14];g['accessors']=g['accessors'][:13]
 g['animations']=[]
 def data(a,typ):
  a=np.asarray(a,dtype='<f4')
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(src.buf),byteLength=a.nbytes))
  src.buf.extend(a.tobytes())
  spec=dict(bufferView=len(g['bufferViews'])-1,type=typ,count=len(a),componentType=5126)
  if typ=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
  g['accessors'].append(spec)
  return len(g['accessors'])-1
 controls={}
 for name,N in lengths.items():
  ts=times(name)
  poses=[pose(name,f) for f in ts];controls[name]=poses
  for t,f in zip(ts,poses):fit_staff(src,name,t,f)
  anim={'name':name,'samplers':[],'channels':[]};g['animations'].append(anim)
  inp=data(ts/30,'SCALAR')
  action=bpy.data.actions.new(name);action.use_fake_user=True;arm.animation_data.action=action
  def channel(n,path,keys):
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=src.ids[n],path=path)))
   anim['samplers'].append(dict(input=inp,output=data(keys,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
  for n,(parent,origin,end) in Bones.items():
   pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
   obj=src.ns[src.ids[n]];x,y,z,w=obj.get('rotation',[0,0,0,1])
   base=Quaternion((w,x,y,z));loc0=Vector(obj.get('translation',[0,0,0]))
   rots=[];locs=[];last=None
   for t,f in zip(ts,poses):
    r=f.r.get(parent,I);p=f.p.get(parent,O);pr=B(parent) if parent else O
    q=Matrix(rest[n].T@r.T@f.r[n]@rest[n]).to_quaternion()
    if last is not None and q.dot(last)<0:q.negate()
    last=q.copy()
    loc=Vector(rest[n].T@(r.T@(f.p[n]-p)-(origin-pr)))
    pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
    nodeq=base@q
    rots.append([nodeq.x,nodeq.y,nodeq.z,nodeq.w])
    if n in ('hips','ruler','staff','root','bob1') or n.startswith('coat'):
     pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
     locs.append(tuple(loc0+base@loc))
   # The accepted motion is the canonical splice, even at float precision.
   ref='idle2' if name.startswith('up-') else 'idle'
   for values,path in [(rots,'rotation'),(locs,'translation')]:
    if not values:continue
    if (n,path) in src.anim[ref]:
     exact=src.anim[ref][n,path][0]
     for idx in ([-1,-2] if name.endswith('parried') else [0,1,-1,-2]):
      values[idx]=(-exact if path=='rotation' and np.dot(exact,values[idx])<0 else exact)
    channel(n,path,values)
  for layer in action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
  arm.animation_data.action=None
  log('baked',name)
 src.save(output)
 return controls
def photo(src):
 with open('tmp/atlas.jpg','wb') as fp:fp.write(src.atlas)
 im=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'),check_existing=False)
 im.colorspace_settings.name='Non-Color'
 w,h=im.size;pix=np.empty(w*h*4,np.float32);im.pixels.foreach_get(pix)
 return pix.reshape(h,w,4)[::-1,:,:3].copy()*255.
def main():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=129
 controls=bake(GLB());src=GLB(output)
 log('read back')
 board=Board(src,photo(src));board.sheet();log('sheet')
 board.strips();log('studies')
 from checks import audit
 audit(src,controls);log('checked')
main()
