import numpy as np, math,struct,json,os
from math import pi,cos,sin,sqrt
import bpy,bmesh
from layout import atlas
def V(*p):return np.array(p,dtype=float)
def unit(a):return a/np.linalg.norm(a)
def circ(n,phase=0):return [2*pi*(i/n+.5)+phase for i in range(n)]
def ring(n,z,rx,ry=None,cx=0,cy=0,phase=0):
 return [V(cx+rx*sin(a),cy-(ry or rx)*cos(a),z) for a in circ(n,phase)]
def boxring(x,y,z,a,b,f=.24):
 return [V(x+a*u,y+b*v,z) for u,v in [(-1+f,-1),(1-f,-1),(1,-1+f),(1,1-f),(1-f,1),(-1+f,1),(-1,1-f),(-1,-1+f)]]
def orient(r,angle,x=0,y=0):
 c=cos(angle);s=sin(angle)
 return [V(x+u*c-v*s,y+u*s+v*c,z) for u,v,z in r]
def pathring(p,d,n,r,ref=(0,1,0),phase=0):
 d=unit(np.array(d));a=unit(np.cross(d,ref));b=np.cross(d,a)
 return [p+r*(cos(q)*a+sin(q)*b) for q in circ(n,phase)]
def tube(path,n,tex,rad,ref=(0,1,0),end=False,start=False,uv=(0,0,1,1),phase=0):
 path=np.array(path);r=rad if type(rad) in (list,tuple) else [rad]*len(path)
 rows=[pathring(p,path[min(i+1,len(path)-1)]-path[max(0,i-1)],n,r[i],ref,phase) for i,p in enumerate(path)]
 dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))];dist=dist/dist[-1]
 both(rows,tex,dist,uv,True)
 if start:cap(rows[0],tex,(.15,.55,.27,.88),True)
 if end:cap(rows[-1],tex,(.33,.21,.44,.53))
 return rows
def start(name):
 global model,verts,faces,mapping,lookup
 model=name;verts=[];faces=[];mapping=[];lookup={}
def face(ps,t,uv,flip=False):
 ids=[]
 for p in ps:
  key=tuple(np.round(p,6))
  if key not in lookup:lookup[key]=len(verts);verts.append(tuple(p))
  ids.append(lookup[key])
 assert len(set(ids))==len(ids),(model,ps)
 faces.append(ids[::-1] if flip else ids)
 mapping.append([atlas(t,u,v) for u,v in (uv[::-1] if flip else uv)])
def square(ps,t,b=(0,0,1,1),flip=False):
 u,v,x,y=b
 face(ps,t,[(u,v),(x,v),(x,y),(u,y)],flip)
def cap(r,t,b=(0,0,1,1),flip=False,axes=None):
 a=np.array(r)
 if axes is None:axes=np.argsort(np.ptp(a,axis=0))[-2:];axes=sorted(axes)
 coords=a[:,axes];uv=(coords-coords.min(0))/np.ptp(coords,axis=0)
 u,v,x,y=b
 face(r,t,[(u+i*(x-u),y-j*(y-v)) for i,j in uv],flip)
def strip(a,b,t,v0=1,v1=0,u0=0,u1=1,turn=False,select=None):
 n=len(a)
 for i in range(n):
  j=(i+1)%n
  if select is not None and i not in select:continue
  k=u0+(u1-u0)*i/n;l=u0+(u1-u0)*(i+1)/n
  ps=[a[i],a[j],b[j],b[i]]
  if turn:face(ps,t,[(v0,k),(v0,l),(v1,l),(v1,k)])
  else:square(ps,t,(k,v0,l,v1))
def both(rows,t,vs=None,b=(0,0,1,1),turn=False):
 if vs is None:vs=np.linspace(1,0,len(rows))
 u,v,x,y=b
 if turn:u,v,x,y=v,u,y,x
 for a,c,m,n in zip(rows,rows[1:],vs,vs[1:]):
  strip(a,c,t,v+(y-v)*m,v+(y-v)*n,u,x,turn)
def fan(r,p,t,b=(0,0,1,1),flip=False,axes=(0,1)):
 a=np.array(r)[:,axes]
 uv=(a-a.min(0))/np.ptp(a,axis=0)
 u,v,x,y=b
 coords=[(u+i*(x-u),y-j*(y-v)) for i,j in uv]
 for i in range(len(r)):
  j=(i+1)%len(r)
  face([r[i],r[j],p],t,[coords[i],coords[j],((u+x)*.5,(v+y)*.5)],flip)
def finish(mat):
 # Blender generates split normals and triangulates the sculpted contours.
 mesh=bpy.data.meshes.new('hard');mesh.from_pydata(verts,[],faces);mesh.update()
 uv=mesh.uv_layers.new(name='UVMap')
 for poly,coords in zip(mesh.polygons,mapping):
  for j,p in zip(poly.loop_indices,coords):uv.data[j].uv=p
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
 assert all(f.calc_area()>1e-8 for f in bm.faces),model
 assert all(len(e.link_faces)<3 for e in bm.edges),model
 # All exterior windings authored explicitly. Check each connected surface.
 pending=set(bm.faces);count=0
 while pending:
  f=pending.pop();stack=[f];part={f}
  while stack:
   src=stack.pop()
   for e in src.edges:
    for other in e.link_faces:
     if other in pending:part.add(other);stack.append(other);pending.remove(other)
  count+=1
  if not all(e.is_contiguous or e.is_boundary for f in part for e in f.edges):
   bmesh.ops.recalc_face_normals(bm,faces=list(part))
  vol=sum(f.verts[0].co.dot(f.verts[1].co.cross(f.verts[2].co)) for f in part)
  if vol<0 and all(not e.is_boundary for f in part for e in f.edges):bmesh.ops.reverse_faces(bm,faces=list(part))
 bm.normal_update()
 for e in bm.edges:e.smooth=e.calc_face_angle(0)<1.03
 for f in bm.faces:f.smooth=True
 bm.to_mesh(mesh);bm.free();mesh.update()
 mesh.materials.append(mat)
 ob=bpy.data.objects.new('hard',mesh)
 bpy.context.collection.objects.link(ob)
 mins=np.min(verts,axis=0);maxs=np.max(verts,axis=0)
 print(model,len(mesh.polygons),'triangles',count,'shells',mins.round(3),maxs.round(3),flush=True)
 export(mesh,'out/m4-'+model+'.glb')
 return ob,count
def export(mesh,path):
 # Minimal glTF 2.0 writer keeps all the original JPEG bytes, only mesh data.
 data=bytearray();views=[];acc=[]
 def push(b):
  while len(data)%4:data.append(0)
  views.append(dict(buffer=0,byteOffset=len(data),byteLength=len(b)))
  data.extend(b);return len(views)-1
 def attr(a,dtype,kind):
  v=np.array(a,dtype=dtype)
  acc.append(dict(bufferView=push(v.tobytes()),componentType=5123 if dtype=='<u2' else 5126,count=len(v),type=kind,min=v.min(0).tolist(),max=v.max(0).tolist()))
  return len(acc)-1
 pts=[];norms=[];uv=[];idx=[];lut={}
 for i,l in enumerate(mesh.loops):
  vi=l.vertex_index;p=mesh.vertices[vi].co;n=mesh.corner_normals[i].vector;s,t=mesh.uv_layers.active.data[i].uv
  k=(vi,*n,s,t)
  if k not in lut:
   lut[k]=len(pts);pts.append((p.x,p.z,-p.y));norms.append((n.x,n.z,-n.y));uv.append((s,1-t))
  idx.append([lut[k]])
 attributes=dict(POSITION=attr(pts,'<f4','VEC3'),NORMAL=attr(norms,'<f4','VEC3'),TEXCOORD_0=attr(uv,'<f4','VEC2'))
 prim=dict(attributes=attributes,indices=attr(idx,'<u2','SCALAR'),material=0)
 image=push(open('tmp/highpass.jpg','rb').read())
 doc=dict(asset=dict(version='2.0',generator='Blender 5.1 | High Pass'),scene=0,scenes=[dict(nodes=[0])],nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[prim])],materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))],images=[dict(bufferView=image,mimeType='image/jpeg')],textures=[dict(source=0)],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(data))])
 js=json.dumps(doc,separators=(',',':')).encode();js+=b' '*(-len(js)%4);data+=b'\0'*(-len(data)%4)
 with open(path,'wb') as f:
  f.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(data)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
