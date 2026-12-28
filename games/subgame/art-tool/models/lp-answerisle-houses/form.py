import math,struct,json,os,bpy,bmesh
import numpy as np
from math import sin,cos,pi,sqrt
from collections import defaultdict,Counter
from pathlib import Path
from mathutils import Vector
def pt(a):return tuple(round(float(k),6) for k in a)
def mix(a,b,t):return tuple((1-t)*i+t*j for i,j in zip(a,b))
def tile(mat,a=0,b=0,c=1,d=1):return (mat,a,b,c,d)
def vid(mat):return mat if type(mat)==str else mat[0]
def sliceuv(mat,a,b):
 n,x,y,z,w=tile(mat) if type(mat)==str else mat
 return tile(n,x+(z-x)*a,y,x+(z-x)*b,w)
def Q(p,q,r,s,mat):
 face([p,q,r,s],mat,[(0,0),(1,0),(1,1),(0,1)])
def face(points,mat,uv=None):
 if not mat:return
 n,x0,y0,x1,y1=tile(mat) if type(mat)==str else mat
 ps=[];us=[]
 for p,(a,b) in zip(points,uv or [(0,0),(1,0),(.5,1)]):
  p=pt(p)
  if p not in ps:
   ps.append(p);us.append((x0+a*(x1-x0),y0+b*(y1-y0)))
 if len(ps)>=3:faces.append((ps,n,us))
def flat(points,mat,axes=(0,1),bounds=None):
 uv=np.array(points)[:,axes]
 if bounds is None:
  a,b=uv.min(0);c,d=uv.max(0)
 else:a,b,c,d=bounds
 face(points,mat,[((u-a)/(c-a+1e-10),(v-b)/(d-b+1e-10)) for u,v in uv])
def ring(A,B,mat,close=True,vert=False):
 for i in range(len(A)-1+int(close)):
  j=(i+1)%len(A);m=mat if type(mat)!=list else mat[i]
  if vert:Q(A[i],B[i],B[j],A[j],m)
  else:Q(A[i],A[j],B[j],B[i],m)
def poly(x,y,z,w,d,c=0):
 # chamfered rectangle, front edge first
 return [(x+a,y+b,z) for a,b in outline(w,d,c)]
def outline(w,d,c):
 if not c:return [(-w,d),(w,d),(w,-d),(-w,-d)]
 return [(-w+c,d),(w-c,d),(w,d-c),(w,-d+c),(w-c,-d),(-w+c,-d),(-w,-d+c),(-w,d-c)]
def loft(loops,mats,top=None,bottom=None,vert=False):
 for A,B,m in zip(loops,loops[1:],mats):ring(B,A,m,True,vert)
 if top:flat(loops[-1],top)
 if bottom:flat(loops[0],bottom)
def slab(x,y,z,w,d,h,c=.03,b=.02,side='beam',top='table',lip='honey',bottom='trim'):
 loops=[poly(x,y,z-h,w-b,d-b,c*.74),poly(x,y,z-h+b,w,d,c),poly(x,y,z-b,w,d,c),poly(x,y,z,w-b,d-b,c*.74)]
 loft(loops,['dark',side,lip],top,bottom)
def circ(n,shift=0):
 return [(sin(2*pi*i/n+shift),cos(2*pi*i/n+shift)) for i in range(n)]
def lathe(x,y,levels,mats,n=10,top=None,bottom=None,wrap=False):
 loops=[[(x+a*r,y+b*r,z) for a,b in circ(n)] for z,r in levels]
 for h,(A,B,m) in enumerate(zip(loops,loops[1:],mats)):
  if wrap and type(m)==tuple and len(m)==3:
   t,a,b=m
   m=[tile(t,((i+1)%n)/n,b,((i+1)%n+1)/n,a) for i in range(n)]
  ring(B,A,m)
 if top:flat(loops[-1],top)
 if bottom:flat(loops[0],bottom)
def beam(P,T,w,d=None,side='beam',top='end',base='end',c=.19,bevel=.012,axis=None):
 # from P to T, half sections w,d. Choose the depth axis automatically
 d=d or w
 U=Vector(T)-Vector(P);l=U.length;U.normalize()
 K=Vector(axis or ((0,1,0) if abs(U.y)<.89 else (1,0,0)))
 I=K.cross(U).normalized();J=U.cross(I)
 def section(p,f):return [tuple(Vector(p)+I*(a*f)+J*(b*f)) for a,b in outline(w,d,min(w,d)*c)]
 loops=[section(P,1)]
 if bevel:
  loops=[section(P,.85),section(mix(P,T,bevel/l),1),section(mix(P,T,1-bevel/l),1),section(T,.85)]
 else:loops.append(section(T,1))
 if type(side)==list and len(side)==2:
  a,b=side;side=[a,b]*4 if c else [a,b,a,b]
 for i,(A,B) in enumerate(zip(loops,loops[1:])):
  ring(A,B,side if len(loops)==2 or i==1 else ('dark' if not i else 'honey'),True,True)
 for L,M in [(loops[0],base),(loops[-1],top)]:
  if M:face(L,M,[(.5+a/w*.5,.5+b/d*.5) for a,b in outline(w,d,min(w,d)*c)])
def plate(P,coords,holes,mat):
 # Rectangular sheet tessellated around the actual joinery and openings
 a,b,c,d=coords
 xx=sorted(set([a,c]+[q[i] for q in holes for i in (0,2)]))
 zz=sorted(set([b,d]+[q[i] for q in holes for i in (1,3)]))
 for L,R in zip(xx,xx[1:]):
  for B,T in zip(zz,zz[1:]):
   if R-L<1e-5 or T-B<1e-5 or any(x0<(L+R)/2<x1 and y0<(B+T)/2<y1 for x0,y0,x1,y1 in holes):continue
   pts=[(L,T),(R,T),(R,B),(L,B)]
   face([P(x,z) for x,z in pts],mat,[((x-a)/(c-a),(d-z)/(d-b)) for x,z in pts])
def bounds(file):
 b=Path(file).read_bytes()
 g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
 ac=[g['accessors'][m['primitives'][0]['attributes']['POSITION']] for m in g['meshes']]
 mn=np.min([a['min'] for a in ac],0);mx=np.max([a['max'] for a in ac],0)
 return np.array([mn,mx])[:,[0,2,1]]
faces=[]
def begin():
 faces.clear()
def emit(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 img=bpy.data.images.load(str(Path('tmp/palette.jpg').resolve()))
 blocks=json.load(open('tmp/uv.json'))
 box=bounds('refs/'+name+'.glb')
 coords=np.array(sorted(set(p for ps,m,us in faces for p in ps)))
 lo=coords.min(0);hi=coords.max(0)
 print('model',name,lo,hi,flush=True)
 pos=(coords-lo)*(box[1]-box[0])/(hi-lo)+box[0]
 pos[:,1]*=-1
 key={tuple(k):i for i,k in enumerate(coords)}
 # Insert all shared edge stations before triangulation
 edges=Counter(tuple(sorted((key[p],key[q]))) for ps,m,us in faces for p,q in zip(ps,ps[1:]+ps[:1]))
 lookup={}
 for (i,j),num in edges.items():
  if num>1:continue
  a=coords[i];D=coords[j]-a;L=D@D
  mask=np.flatnonzero(((coords>=np.minimum(a,coords[j])-2e-6)&(coords<=np.maximum(a,coords[j])+2e-6)).all(axis=1))
  items=[]
  for t in mask:
   if t in [i,j]:continue
   d=coords[t]-a;f=d@D/L
   if 0<f<1 and np.linalg.norm(d-f*D)<1.6e-6:items.append((f,t))
  if items:
   lookup[i,j]=sorted(items);lookup[j,i]=sorted((1-f,k) for f,k in items)
 # Orient on the complete surface, including all window and water insets,
 # before extracting the two draw calls. Keep the open bases facing down.
 full=[];edges=defaultdict(list)
 for k,(ps,mat,us) in enumerate(faces):
  loop=[]
  for l,p in enumerate(ps):
   i=key[p];j=key[ps[(l+1)%len(ps)]]
   loop.extend([i]+[t for h,t in lookup.get((i,j),[])])
  full.append(loop)
  for i,j in zip(loop,loop[1:]+loop[:1]):edges[min(i,j),max(i,j)].append((k,1 if j>i else -1))
 adj=defaultdict(list)
 for e in edges.values():
  if len(e)!=2:continue
  (i,u),(j,v)=e;adj[i].append((j,-u*v));adj[j].append((i,-u*v))
 sign={}
 for i in range(len(full)):
  if i in sign:continue
  sign[i]=1;part=[i]
  for k in part:
   for j,h in adj[k]:
    if j not in sign:sign[j]=h*sign[k];part.append(j)
    else:assert sign[j]==h*sign[k]
  polys=[(full[k][0],full[k][q],full[k][q+1],sign[k]) for k in part for q in range(1,len(full[k])-1)]
  P=np.array(polys)
  tri=pos[P[:,:3]];base=tri.min((0,1))
  a,b,c=(tri-base).transpose(1,0,2)
  volume=(((np.cross(b-a,c-a)*a).sum(1))*P[:,3]).sum()
  if volume<0:
   for k in part:sign[k]*=-1
 total=0
 for shine in [False,True]:
  ids={};fs=[];uvs=[]
  for index,(ps,mat,us) in enumerate(faces):
   if (mat in ['glass','lantern','water'])!=shine:continue
   X,Y,W,H=blocks[mat]; f=[];uv=[]
   for k,p in enumerate(ps):
    i=key[p];j=key[ps[(k+1)%len(ps)]]
    for h,t in [(0,i)]+lookup.get((i,j),[]):
     u,v=mix(us[k],us[(k+1)%len(ps)],h)
     if t not in ids:ids[t]=len(ids)
     f.append(ids[t]);uv.append(((X+.5+u*(W-1))/1024,1-(Y+.5+v*(H-1))/1024))
   fs.append(f[::sign[index]]);uvs.extend(uv[::sign[index]])
  if not fs:continue
  model='hard-light' if shine else 'hard'
  mesh=bpy.data.meshes.new(model)
  mesh.from_pydata([pos[i] for i in ids],[],fs)
  uvmap=mesh.uv_layers.new()
  uvmap.uv.foreach_set('vector',np.array(uvs,dtype='f').ravel())

  mesh.update()
  ob=bpy.data.objects.new(model,mesh);bpy.context.collection.objects.link(ob)
  mat=bpy.data.materials.new('lit_shine' if shine else 'solid')
  mat.use_nodes=True;N=mat.node_tree.nodes;T=N.new('ShaderNodeTexImage');T.image=img
  mat.node_tree.links.new(T.outputs[0],N.get('Principled BSDF').inputs['Base Color']);N.active=T
  mesh.materials.append(mat);mesh.calc_loop_triangles()
  total+=len(mesh.loop_triangles)
 print('TRI',name,total,flush=True)
 bpy.ops.export_scene.gltf(filepath=str(Path('out/'+name+'.glb').resolve()),export_format='GLB',export_yup=True,export_image_format='AUTO',export_normals=True,export_texcoords=True,export_animations=False,export_morph=False,export_cameras=False,export_lights=False)

 # Blender gives each material its own sampler reference. Collapse identical
 # texture records without touching any binary accessor or JPEG data.
 file=Path('out/'+name+'.glb')
 blob=file.read_bytes()
 jlen=struct.unpack_from('<I',blob,12)[0]
 data=json.loads(blob[20:20+jlen])
 if len(data['textures'])>1:
  assert all(q==data['textures'][0] for q in data['textures'])
  data['textures']=data['textures'][:1]
  for m in data['materials']:m['pbrMetallicRoughness']['baseColorTexture']['index']=0
  content=json.dumps(data,separators=(',',':')).encode()
  content+=b' '*(-len(content)%4)
  rem=blob[20+jlen:]
  file.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(content)+len(rem),len(content),b'JSON')+content+rem)

def socket(holes,axes=(0,1),material=None):
 # Cut a set of closed seats from one planar face, interpolating its original UVs.
 from mathutils.geometry import delaunay_2d_cdt
 loops=[[pt(p) for p in L] for L in holes]
 proj=lambda p:tuple(p[k] for k in axes)
 def inside(p,L):
  x,y=p;b=0
  for a,c in zip(L,L[1:]+L[:1]):
   if (a[1]>y)!=(c[1]>y) and x<(c[0]-a[0])*(y-a[1])/(c[1]-a[1])+a[0]:b+=1
  return b%2
 for k in reversed(range(len(faces))):
  ps,m,uv=faces[k]
  if material and material!=m:continue
  plane=np.asarray(ps);N=np.cross(plane[1]-plane[0],plane[-1]-plane[0]);d=np.linalg.norm(N)
  if d==0 or np.max(abs((np.array(sum(loops,[]))-plane[0])@N))>d*3e-6:continue
  P=list(map(proj,ps));H=[list(map(proj,L)) for L in loops]
  if not all(inside(p,P) for L in H for p in L):continue
  pts=ps+sum(loops,[]);A=list(map(proj,pts))
  uvx=np.linalg.lstsq(np.column_stack([P,np.ones(len(P))]),np.array(uv),rcond=None)[0]
  e=[];n=0
  for L in [P]+H:
   e.extend((n+i,n+(i+1)%len(L)) for i in range(len(L)));n+=len(L)
  z,_,tri,*t=delaunay_2d_cdt([Vector(p) for p in A],e,[],0,1e-7)
  keys=[min(range(len(A)),key=lambda i:sum((u-v)**2 for u,v in zip(A[i],p))) for p in z]
  faces.pop(k)
  for ids in tri:
   o=[keys[i] for i in ids]
   p=np.mean([A[i] for i in o],axis=0)
   if inside(p,P) and not any(inside(p,q) for q in H):
    face([pts[i] for i in o],m,[np.clip(np.array((*A[i],1))@uvx,0,1) for i in o])
  return
 raise Exception('seat not located '+str(loops[0][:2])+' '+str(material))
