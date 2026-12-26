"""Build all 16 takes in a single Blender session. Run node blender.mjs make.py."""
import os,sys,json,struct,time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
import bpy
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from collections import Counter, defaultdict
from motions import *
import tailor
from book import Book
start=time.time()
def log(*a):print('%6.1fs'%(time.time()-start),*a,flush=True)
def armature():
 data=bpy.data.armatures.new('sw-straightener')
 arm=bpy.data.objects.new(data.name,data);bpy.context.collection.objects.link(arm)
 bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for n,(p,h,t) in Bones.items():
  b=data.edit_bones.new(n);b.head=h;b.tail=t
  b.align_roll(Vector(Y if abs(unit(t-h)@Y)<.95 else Z))
  if p:b.parent=data.edit_bones[p]
 bpy.ops.object.mode_set(mode='OBJECT');bpy.context.view_layer.update()
 arm.animation_data_create()
 return arm
class Bundle:
 def __init__(self):
  with open('refs/sw-straightener.glb','rb') as fp:
   fp.seek(12);size,_=struct.unpack('<II',fp.read(8));g=json.loads(fp.read(size));fp.read(8)
   src=fp.read()
  self.g=g
  self.ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
  assert set(self.ids)==set(Bones)
  self.seams={}
  for anim in g['animations'][:2]:
   table={}
   for ch in anim['channels']:
    a=g['accessors'][anim['samplers'][ch['sampler']]['output']]
    v=g['bufferViews'][a['bufferView']]
    table[ch['target']['node'],ch['target']['path']]=np.frombuffer(src,'<f4',count=4 if a['type']=='VEC4' else 3,offset=v['byteOffset']).copy()
   self.seams[anim['name']]=table
  g['animations']=[]
  # All mesh, image, and skin bytes precede the first take. No re-export, welding or JPEG compression.
  self.buf=bytearray(src[:g['bufferViews'][14]['byteOffset']])
  g['accessors']=g['accessors'][:13];g['bufferViews']=g['bufferViews'][:14]
  img=g['bufferViews'][g['images'][0]['bufferView']];i=img['byteOffset']
  path=os.path.abspath('tmp/atlas.jpg')
  with open(path,'wb') as fp:fp.write(src[i:i+img['byteLength']])
  pic=bpy.data.images.load(path);pic.colorspace_settings.name='Non-Color'
  pixels=np.empty(1024*1024*4,np.float32);pic.pixels.foreach_get(pixels)
  self.tex=pixels.reshape(1024,1024,4)[::-1,:,:3].copy()*255.
  self.img=pic
 def add(self,a,typ):
  g=self.g;b=self.buf;a=np.asarray(a,dtype='<f4')
  b.extend(b'\0'*(-len(b)%4));g['bufferViews'].append(dict(buffer=0,byteOffset=len(b),byteLength=a.nbytes))
  b.extend(a.tobytes())
  acc=dict(bufferView=len(g['bufferViews'])-1,type=typ,count=len(a),componentType=5126)
  if typ=='SCALAR':acc.update(min=[0],max=[float(a[-1])])
  g['accessors'].append(acc)
  return len(g['accessors'])-1
 def write(self):
  self.g['buffers'][0]['byteLength']=len(self.buf)
  data=json.dumps(self.g,separators=(',',':')).encode();data+=b' '*(-len(data)%4)
  with open('out/sw-moves-straightener2.glb','wb') as fp:
   fp.write(struct.pack('<4sIII4s',b'glTF',2,len(data)+len(self.buf)+28,len(data),b'JSON')+data+struct.pack('<I4s',len(self.buf),b'BIN\0')+self.buf)
 def bake(self,arm,n,frames):
  N=lengths[n];times=times_for(n)
  anim=dict(name=n,channels=[],samplers=[]);self.g['animations'].append(anim)
  inp=self.add(times/30,'SCALAR')
  act=bpy.data.actions.new(n);act.use_fake_user=True;arm.animation_data.action=act
  first='idle2' if n.startswith('up-') else 'idle'
  last='idle2' if n=='stand' else first
  if n.endswith('rise') or n=='killed':first=None
  if n in ['open','die','killed']:last=None
  def channel(j,path,values):
   a=np.array(values)
   for i,ref in [(0,first),(-1,last)]:
    if ref:
     v=self.seams[ref][j,path]
     if path=='rotation' and np.dot(v,a[i])<0:v=-v
     a[i]=v
   a[1]=a[0];a[-2]=a[-1]
   anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=j,path=path)))
   anim['samplers'].append(dict(input=inp,output=self.add(a,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
  for bone,(parent,origin,_) in Bones.items():
   pb=arm.pose.bones[bone];pb.rotation_mode='QUATERNION'
   R=np.asarray(pb.bone.matrix_local.to_3x3())
   j=self.ids[bone];obj=self.g['nodes'][j];x,y,z,w=obj.get('rotation',[0,0,0,1]);base=Quaternion((w,x,y,z));rest=Vector(obj.get('translation',[0,0,0]))
   rots=[];locs=[];prev=None
   for t,f in zip(times,frames):
    r=f.r.get(parent,I);p=f.p.get(parent,O)
    q=Matrix(R.T@r.T@f.r[bone]@R).to_quaternion()
    if prev is not None and prev.dot(q)<0:q.negate()
    prev=q
    pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=float(t),group=bone)
    rq=base@q;rq.normalize();rots.append((rq.x,rq.y,rq.z,rq.w))
    if bone in ('root','hips','staff','ruler'):
     v=Vector(R.T@(r.T@(f.p[bone]-p)-(origin-(B(parent) if parent else O))))
     pb.location=v;pb.keyframe_insert('location',frame=float(t),group=bone)
     locs.append(tuple(rest+base@v))
   channel(j,'rotation',rots)
   if locs:channel(j,'translation',locs)
  for layer in act.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for curve in bag.fcurves:
      for k in curve.keyframe_points:k.interpolation='LINEAR'
  arm.animation_data.action=None

def mesh_armature(models,arm,pic):
 mat=bpy.data.materials.new('Ferrogallic');mat.use_nodes=True
 tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=pic;mat.node_tree.nodes.active=tex
 mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
 for m,n in zip(models,['body','ruler']):
  me=bpy.data.meshes.new(n);me.from_pydata(m.P.tolist(),[],m.F.tolist());me.update()
  uv=me.uv_layers.new(name='Paint')
  uv.data.foreach_set('uv',(m.U/1024*[1,-1]+[0,1]).astype('f').ravel())
  me.materials.append(mat);o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o)
  for name in Bones:o.vertex_groups.new(name=name)
  for i,w in enumerate(m.W):
   for name,v in w.items():o.vertex_groups[name].add([i],v,'REPLACE')
  o.parent=arm;o.modifiers.new('Deformation','ARMATURE').object=arm
def audit(models,takes):
 m,r=models;F=m.F.tolist();FR=r.F.tolist()
 tags=[]
 for i,tag in enumerate(m.tags):
  side='L' if m.P[m.F[i],0].mean()>0 else 'R'
  tags.append(tag+side if tag in ('sleeve','hands','legs') else tag)
 def label(i):
  n=list(Bones)[m.weights[m.F[i]].sum(0).argmax()]
  return n
 allhits={}
 for n,frames in takes.items():
  counts=defaultdict(list);details=defaultdict(list)
  for t,f in zip(times_for(n),frames):
   t=float(t)
   pos=m.pose(f);p=pos.tolist()
   tree=BVHTree.FromPolygons(p,F,all_triangles=True);bar=BVHTree.FromPolygons(r.pose(f).tolist(),FR,all_triangles=True)
   a=set();b=set()
   for i,j in tree.overlap(tree):
    if i>=j or set(F[i]).intersection(F[j]):continue
    x,y=sorted([tags[i],tags[j]])
    a.add(x+'-'+y)
    if x!=y and 'tails' not in (x,y):b.add('-'.join(sorted([label(i),label(j)])))
   for i,j in tree.overlap(bar):
    a.add('ruler-'+tags[i]);b.add('ruler-'+label(i))
   for it in a:counts[it].append(t)
   for it in b:details[it].append(t)
  allhits[n]=dict(tags=counts,bones=details)
  log(n,{k:len(v) for k,v in counts.items()})
 with open('tmp/hits.json','w') as fp:json.dump(allhits,fp,indent=1)
def workbench(arm):
 # Contact print from actual Blender evaluated actions, separate from the CPU turnarounds.
 sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
 sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100;sc.render.resolution_x=1920;sc.render.resolution_y=768
 sc.render.image_settings.file_format='PNG'
 camera=bpy.data.cameras.new('Study');camera.type='ORTHO';camera.ortho_scale=18.5
 cam=bpy.data.objects.new('Study',camera);bpy.context.collection.objects.link(cam)
 cam.location=(0,-18,3.0);cam.rotation_euler=(pi/2,0,0);sc.camera=cam
 obs=[bpy.data.objects[n] for n in ('body','ruler')]
 for i,(name,t,a) in enumerate([('brace',19,0),('up-brace2',32,0),('stand',90,28),('look1',51,-20),('open',90,55),('die',112,83)]):
  arm.animation_data.action=bpy.data.actions[name];sc.frame_set(t)
  deps=bpy.context.evaluated_depsgraph_get()
  for ob in obs:
   tmp=bpy.data.meshes.new_from_object(ob.evaluated_get(deps),depsgraph=deps)
   du=bpy.data.objects.new('Plate',tmp);bpy.context.collection.objects.link(du)
   du.location=(3.06*(i-2.5)+[.48,1.2,0,0,.5,1.72][i],0,0);du.rotation_euler.z=radians(-a)
 for ob in obs:ob.hide_render=True
 sc.render.filepath=os.path.abspath('tmp/workbench.png');bpy.ops.render.render(write_still=True)
def main():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
 sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=180
 doc=Bundle();arm=armature();models=tailor.build()
 mesh_armature(models,arm,doc.img);takes={};sampled={}
 for n,N in lengths.items():
  frames=[pose(n,t) for t in range(N+1)]
  frames[1]=frames[0];frames[-2]=frames[-1]
  sampled[n]=[frames[int(t)] if t.is_integer() else pose(n,t) for t in times_for(n)]
  doc.bake(arm,n,sampled[n]);takes[n]=frames;log('bake',n)
 doc.write();log('bundled')
 audit(models,sampled);log('contact check')
 import check
 check.report(check.run());log('playback')
 b=Book(models,doc.tex,takes)
 b.sheet();log('sheet')
 b.proofs();log('strips')
 workbench(arm);log('done')
main()
