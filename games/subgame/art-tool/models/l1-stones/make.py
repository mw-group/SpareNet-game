"""Run from this directory with node blender.mjs make.py. 'quick' skips Cycles."""
import bpy,bmesh,sys,os,json,struct,subprocess
import numpy as np
from pathlib import Path
sys.path.insert(0,os.getcwd())
from stone import wall,farwall,WALLS,column,plinth
from rocks import boulder,farrock,menhir
args=sys.argv[sys.argv.index('--')+1:]
def external(*args):
 subprocess.run(['python3',*args],check=True)
def shapes():
 for k in WALLS:
  yield wall(k)
  if k!='wall-low':yield farwall(k)
 yield plinth();yield column();yield column(True);yield menhir()
 for c in 'abc':yield boulder(c)
 yield farrock()
 import wood,gate
 yield from wood.family()
 yield gate.gate();yield gate.far()
def fit_density(bm):
 # Correct any stretched bevels left by triangulation within that trim's gutter.
 from trims import R
 uv=bm.loops.layers.uv.active
 for f in bm.faces:
  ls=list(f.loops)
  px=np.asarray([(l[uv].uv.x,1-l[uv].uv.y) for l in ls])*1024
  ar=abs(np.linalg.det(px[1:]-px[:1]))*.5
  if ar>=4901*f.calc_area():continue
  x,y=px.mean(0)
  a,b,c,d=next(r for r in R.values() if r[0]<=x<=r[2] and r[1]<=y<=r[3])
  low,high=np.array([a,b])+4.5,np.array([c,d])-4.5
  ratio=72**2*f.calc_area()/ar
  room=(high-low)/np.ptp(px,axis=0)
  factor=np.minimum(room,ratio**.5)
  factor=np.minimum(room,factor*ratio/np.prod(factor))
  p=(px-[x,y])*factor+[x,y]
  p+=np.maximum(0,low-p.min(0))-np.maximum(0,p.max(0)-high)
  for l,(u,t) in zip(ls,p):l[uv].uv=(u/1024,1-t/1024)
def build(s):
 mesh=bpy.data.meshes.new('hard')
 mesh.from_pydata(s.v,[],s.faces);mesh.update()
 layer=mesh.uv_layers.new(name='UVMap')
 for f,coord in zip(mesh.polygons,s.uv):
  for i,(u,v) in zip(f.loop_indices,coord):
   layer.data[i].uv=(u/1024,1-v/1024)
 ob=bpy.data.objects.new(s.name,mesh)
 bpy.context.scene.collection.objects.link(ob)
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 # Exposed ground loops are deliberately open. Choose their outside by height of the crown.
 used=set()
 for f in bm.faces:
  if f in used:continue
  stack=[f];part=[]
  while stack:
   p=stack.pop()
   if p in used:continue
   used.add(p);part.append(p)
   for e in p.edges:stack.extend(e.link_faces)
  if not any(e.is_boundary for p in part for e in p.edges):
   facing=sum(p.calc_area()*p.normal.dot(p.calc_center_median()) for p in part)
  elif s.name=='gate' and len(part)<100:
   if len(part)==4:
    tip=max(part[0].verts,key=lambda v:len(v.link_faces))
    rim=[e.other_vert(tip).co for e in tip.link_edges]
    facing=sum(p.calc_area()*p.normal.dot(tip.co-sum(rim[1:],rim[0].copy())/len(rim)) for p in part)
   else:
    # The transverse D-section of an exposed stem faces out from the thicket.
    facing=sum(p.normal.y*p.calc_center_median().y*p.calc_area() for p in part)
  elif s.name=='bridge' and len(part)<32:
   facing=sum(p.normal.z*(p.calc_center_median().z-2.74)*p.calc_area() for p in part)
  elif s.name=='pillar' and len(part)<36:
   facing=sum(p.normal.dot(p.calc_center_median())*p.calc_area() for p in part)
  else:facing=sum(p.calc_area()*p.normal.z for p in part)
  if facing<0:bmesh.ops.reverse_faces(bm,faces=part)
 bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
 bm.normal_update()
 if s.name in ("wall-long","wall-low","wall-end","menhir","rock-c","pillar","gate","bridge"):
  import buried
  bm.verts.ensure_lookup_table()
  buried.prune(bm,bm.verts[0])
 if s.name.endswith('-far') and bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
 if not s.name.endswith('-far'):fit_density(bm)
 bm.to_mesh(mesh);bm.free();mesh.update()
 assert not mesh.validate(),s.name
 print(s.name,len(mesh.polygons),'triangles')
 return ob
def export(ob,jpg):
 mesh=ob.data
 # Interleave attributes only at exact matching UV and normal corners.
 pos=[];normals=[];st=[];idx=[];data=bytearray();views=[];acc=[];keys={}
 def pack(b):
  views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
  data.extend(b);data.extend(b'\0'*(-len(data)%4));return len(views)-1
 def push(a,typ,component=5126):
  v=np.array(a,dtype='<f4' if component==5126 else '<u2')
  q=dict(bufferView=pack(v.tobytes()),componentType=component,count=len(a),type=typ)
  if not acc:q.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  acc.append(q);return len(acc)-1
 for f in mesh.polygons:
  normal=f.normal
  for i in f.loop_indices:
   j=mesh.loops[i].vertex_index;v=mesh.vertices[j].co
   u,t=mesh.uv_layers.active.data[i].uv
   k=(j,u,t,*normal)
   if k not in keys:
    keys[k]=len(pos);pos.append([v.x,v.z,-v.y]);normals.append([normal.x,normal.z,-normal.y]);st.append([u,1-t])
   idx.append(keys[k])
 prim=dict(attributes=dict(POSITION=push(pos,'VEC3'),NORMAL=push(normals,'VEC3'),TEXCOORD_0=push(st,'VEC2')),indices=push(idx,'SCALAR',5123),material=0)
 mat=dict(name='set',extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))
 gl=dict(asset=dict(version='2.0',generator='Blender 5.1 | Valley'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(mesh=0,name='hard')],meshes=[dict(name='hard',primitives=[prim])],extensionsUsed=['KHR_materials_unlit'],materials=[mat],textures=[dict(source=0)],images=[dict(bufferView=pack(jpg),mimeType='image/jpeg',name='set')],bufferViews=views,accessors=acc,buffers=[dict(byteLength=len(data))])
 blob=json.dumps(gl,separators=(',',':')).encode();blob+=b' '*(-len(blob)%4)
 payload=struct.pack('<I4s',len(blob),b'JSON')+blob+struct.pack('<I4s',len(data),b'BIN\0')+data
 Path('out',ob.name+'.glb').write_bytes(struct.pack('<4sII',b'glTF',2,len(payload)+12)+payload)
bpy.ops.wm.read_factory_settings(use_empty=True)
Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
obs={s.name:build(s) for s in shapes()}
if 'render' not in args:
 external('paint.py')
 jpg=Path('tmp/atlas.jpg').read_bytes()
 for ob in obs.values():export(ob,jpg)
 external('distance.py')
 jpg=Path('tmp/atlas.jpg').read_bytes()
 for ob in obs.values():export(ob,jpg)
 external('verify.py')
if 'quick' not in args:
 import studio
 studio.render(obs,args)
if 'check' in args:
 import meshcheck
 meshcheck.run(obs)
