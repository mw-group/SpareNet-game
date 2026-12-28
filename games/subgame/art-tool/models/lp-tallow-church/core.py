import bpy, math, os, json,struct
import numpy as np
from math import cos,sin,tau,pi,atan2,hypot
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from collections import defaultdict
from pathlib import Path
from layout import uvxy
def lerp(a,b,t):return a+(b-a)*t
def pt(x):return tuple(round(float(c),6) for c in x)
def cs(i,n,offset=0):return (sin(tau*i/n+offset),-cos(tau*i/n+offset))
def loop(n,r,z,x=0,y=0,offset=0,ys=1):
 return [(x+r*u,y+r*v*ys,z) for u,v in [cs(i,n,offset) for i in range(n)]]
def box(w,h,z,c,x=0,y=0):
 return [(x+u,y+v,z) for u,v in [(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]]
def flat(p,axes=(0,1),bounds=None):
 values=np.array(p)[:,list(axes)]
 a,b=(values.min(0),values.max(0)) if bounds is None else bounds
 return (values-a)/(np.array(b)-a)
def readbin(f):
 d=Path(f).read_bytes()
 n=struct.unpack_from('<I',d,12)[0]
 return json.loads(d[20:20+n]),d[28+n:]
def writebin(f,j,b):
 s=json.dumps(j,separators=(',',':')).encode()
 s+=b' '*(-len(s)%4)
 b+=b'\0'*(-len(b)%4)
 Path(f).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(s)+len(b),len(s),0x4e4f534a)+s+struct.pack('<I4s',len(b),b'BIN\0')+b)
def refbox(name):
 j,_=readbin('refs/p-'+name+'.glb')
 a=[j['accessors'][p['attributes']['POSITION']] for m in j['meshes'] for p in m['primitives']]
 l=np.min([r['min'] for r in a],0);h=np.max([r['max'] for r in a],0)
 return np.array([l[0],-h[2],l[1]]),np.array([h[0],-l[2],h[1]])
class Model:
 def __init__(self,name):
  self.name=name;self.faces=[];self.part='hard'
 def face(self,ps,key,uv):
  if len(ps)>3:
   for i in range(1,len(ps)-1):
    self.face([ps[0],ps[i],ps[i+1]],key,[uv[0],uv[i],uv[i+1]])
   return
  p=[pt(v) for v in ps]
  if len(set(p))==3:self.faces.append([self.part,p,[uvxy(key,*u) for u in uv]])
 def band(self,a,b,key,t=0,bm=1,rep=1,u0=0,u1=1,flip=False,closed=True,shift=0):
  # a and b are the upper and lower rims
  n=len(a)-int(not closed)
  assert len(a)==len(b)
  for i in range(n):
   f=(i+shift)%n;j=(f+1)%len(a)
   if not closed:f=i;j=i+1
   u=lerp(u0,u1,(i%(n//rep))/(n//rep));v=lerp(u0,u1,(i%(n//rep)+1)/(n//rep))
   uv=[(u,t),(v,t),(v,bm),(u,bm)]
   if flip:uv=[(y,x) for x,y in uv]
   self.face([a[f],a[j],b[j],b[f]],key,uv)
 def cap(self,outer,key='under',holes=(),axes=(0,1),rect=(0,0,1,1),fn=None):
  # CDT of the visible surface with the footprints of all adjoining parts removed
  arr=[];polys=[]
  for ring in [outer,*holes]:
   polys.append(list(range(len(arr),len(arr)+len(ring))))
   arr+=list(ring)
  V=[Vector((p[axes[0]],p[axes[1]])) for p in arr]
  for poly in polys:
   if sum(V[i].x*V[j].y-V[j].x*V[i].y for i,j in zip(poly,poly[1:]+poly[:1]))<0:poly.reverse()
  vert,_,tri,vi,_,fi=delaunay_2d_cdt(V,[],polys,1,1e-7,True)
  U=flat(arr,axes)
  uv=[fn(p) if fn else (lerp(rect[0],rect[2],x),lerp(rect[3],rect[1],y)) for (x,y),p in zip(U,arr)]
  for f,face in zip(tri,fi):
   if len(face)!=1 or face[0]!=0:continue
   assert all(vi[k] for k in f),('overlap in',key,arr)
   ids=[vi[k][0] for k in f]
   self.face([arr[k] for k in ids],key,[uv[k] for k in ids])
 def turn(self,n,x,y,profile,rep=1,offset=0,ys=1):
  a=None
  for row in profile:
   r,z,*tex=row
   p=loop(n,r,z,x,y,offset,ys)
   if a is None:first=p
   else:
    key,t,b,*rest=tex
    self.band(p,a,key,t,b,*(rest or [rep]),shift=(n//(2*(rest[0] if rest else rep))))
   a=p
  return first,a
 def orient(self):
  edges=defaultdict(list)
  for i,(_,p,u) in enumerate(self.faces):
   for a,b in zip(p,p[1:]+p[:1]): edges[tuple(sorted((a,b)))].append((i,int(a<b)))
  gaps=[e for e,v in edges.items() if len(v)!=2]
  print(self.name,len(self.faces),'tri, open or multiple edges',len(gaps),gaps[:2])
  graph=defaultdict(list)
  for v in edges.values():
   if len(v)==2:
    (i,a),(j,b)=v
    graph[i].append((j,a==b));graph[j].append((i,a==b))
  done={}
  for i in range(len(self.faces)):
   if i in done:continue
   done[i]=False; stack=[i];ids=[]
   while stack:
    a=stack.pop();ids.append(a)
    for j,s in graph[a]:
     f=done[a]^s
     if j in done:assert done[j]==f,('normal conflict',a,j)
     else:done[j]=f;stack.append(j)
   coords=np.array([self.faces[j][1] for j in ids])
   vol=(np.cross(coords[:,0],coords[:,1])*coords[:,2]).sum(axis=1)
   rev=np.sum(vol*[(-1 if done[j] else 1) for j in ids])<0
   for j in ids:
    if done[j]^rev:self.faces[j][1].reverse();self.faces[j][2].reverse()
 def build(self):
  bpy.ops.wm.read_factory_settings(use_empty=True)
  self.orient()
  name=self.name
  coords=np.array([v for _,p,u in self.faces for v in p])
  l,h=refbox(name);s=(h-l)/np.ptp(coords,0);o=l-coords.min(0)*s
  print('Scale and offset',s.round(4),o.round(4))
  tex=bpy.data.images.load(os.path.abspath('tmp/chapel.jpg'))
  for part,material in [('soft','wax'),('hard','solid'),('hard-light','lit_shine')]:
   verts={};tri=[];uv=[]
   for obj,ps,t in self.faces:
    if obj!=part:continue
    tri.append([verts.setdefault(p,len(verts)) for p in ps])
    uv.extend(t)
   if not tri:continue
   me=bpy.data.meshes.new(('hard' if name=='candles' else 'hard.001') if part=='hard-light' else part)
   me.from_pydata((np.array(list(verts))*s+o).tolist(),[],tri)
   me.update()
   layer=me.uv_layers.new()
   layer.data.foreach_set('uv',np.asarray(uv,dtype='f').ravel())
   me.polygons.foreach_set('use_smooth',np.ones(len(tri),bool))
   me.set_sharp_from_angle(angle=math.radians(48))
   ob=bpy.data.objects.new(part,me)
   bpy.context.collection.objects.link(ob)
   ma=bpy.data.materials.new(material);ma.use_nodes=True
   nt=ma.node_tree;nt.nodes.clear()
   img=nt.nodes.new('ShaderNodeTexImage');img.image=tex
   out=nt.nodes.new('ShaderNodeOutputMaterial')
   nt.links.new(img.outputs['Color'],out.inputs['Surface'])
   me.materials.append(ma)
  path='out/p-'+name+'.glb'
  bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),export_format='GLB',export_image_format='AUTO',export_yup=True,export_animations=False,export_vertex_color='NONE',export_cameras=False,export_lights=False)
  # Preserve original JPEG bytes, force one base colour map and unlit shading.
  j,b=readbin(path)
  v=j['bufferViews'][j['images'][0]['bufferView']]
  pic=Path('tmp/chapel.jpg').read_bytes()
  if b[v.get('byteOffset',0):][:v['byteLength']]!=pic:
   entries=[];offset=0
   for w in j['bufferViews']:
    e=pic if w is v else b[w.get('byteOffset',0):][:w['byteLength']]
    w.update(byteOffset=offset,byteLength=len(e));e+=b'\0'*(-len(e)%4)
    entries.append(e);offset+=len(e)
   b=b''.join(entries)
   j['buffers'][0]['byteLength']=len(b)
  j['images'][0].update(mimeType='image/jpeg',name='Tallow')
  for m in j['materials']:
   k=m['name'];m.clear()
   m.update(name=k,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness={'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1})
  j['textures']=j['textures'][:1]
  j['extensionsUsed']=['KHR_materials_unlit']
  writebin(path,j,b)
