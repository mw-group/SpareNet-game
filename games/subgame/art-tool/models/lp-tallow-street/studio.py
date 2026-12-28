import bpy,os,sys,struct,json
from pathlib import Path
from math import *
from mathutils import Vector as V, Matrix as M
import numpy as np
tiles=json.load(open('tmp/tiles.json'))
limits={'barrel':1280,'crate':1660,'cart':3620,'bench':660,'table':1910,'bed':1240,'well':3010,'tree':540,'lamppost':640}
def tex(region,u,v):
 if type(region)!=str:
  k,x,y,w,h=region
  return tex(k,x+w*u,y+h*v)
 x,y,w,h=tiles[region]
 return ((x+w*u)/1024,1-(y+h*v)/1024)
def bounds(path):
 b=Path(path).read_bytes()
 d=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
 a=[d['accessors'][p['attributes']['POSITION']] for m in d['meshes'] for p in m['primitives']]
 return d,np.array([np.min([ac['min'] for ac in a],0),np.max([ac['max'] for ac in a],0)])
def rect(x,y,z,c=.03,dx=0,dy=0):
 return [(i+dx,j+dy,z) for i,j in [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]]
def oval(x,y,z,rx,ry,n,ph=-pi):
 return [(x+rx*cos(i*tau/n+ph),y+ry*sin(i*tau/n+ph),z) for i in range(n)]
def capuv(vs,i=0,j=1):
 xy=np.array(vs)[:,[i,j]]
 return (xy-xy.min(0))/np.maximum(np.ptp(xy,axis=0),.0001)*[1,-1]+[0,1]
def span(a,b,c=0,d=1):return [(a,c),(b,c),(b,d),(a,d)]
def bridge(p,q,i):
 j=(i+1)%len(p)
 return [p[i],p[j],q[j],q[i]]
class Part:
 def __init__(self):
  self.faces=[]
  self.v=[]
  self.idx={}
  self.uv=[]
 def face(self,vs,k,uv=None,inv=False):
  if uv is None:uv=capuv(vs)
  ids=[];ts=[]
  for v,(u,t) in zip(vs,uv):
   v=tuple(round(a,6) for a in v)
   if v not in self.idx:
    self.idx[v]=len(self.v)
    self.v.append(v)
   if self.idx[v] in ids:continue
   ids.append(self.idx[v]);ts.append(tex(k,u,t))
  if len(ids)<3:return
  self.faces.append(ids[::-1] if inv else ids)
  self.uv.extend(ts[::-1] if inv else ts)
 @property
 def count(self):return sum(len(f)-2 for f in self.faces)
 def connect(self,a,b,k,t1=1,t2=0,times=1,flip=False):
  n=len(a)
  for i in range(n):
   u=i*times/n%1
   uv=span(u,u+times/n,t1,t2)
   self.face(bridge(a,b,i),k,uv,flip)
 def lip(self,a,b,k,t1=1,t2=0,side=None,flip=False):
  for i in range(len(a)):
   key=(side or k) if i%2 else k
   self.face(bridge(a,b,i),key,span(0,.12 if i%2 else 1,t1,t2),flip)
 def slab(self,rings,top,side,base='smoke',bottom=True,topface=True):
  if bottom:self.face(rings[0],base,inv=True)
  for i,(a,b) in enumerate(zip(rings,rings[1:])):
   self.lip(a,b,side[i] if type(side)==list else side)
  if topface:self.face(rings[-1],top)
 def punch(self,index,holes):
  # Delete planar contact patches and triangulate the remaining surface.
  # The boundary positions are the actual receiving loops of the attachments.
  from mathutils.geometry import delaunay_2d_cdt
  if index<0:index+=len(self.faces)
  start=sum(map(len,self.faces[:index]))
  outer=self.faces.pop(index)
  uv=self.uv[start:start+len(outer)]
  del self.uv[start:start+len(outer)]
  v=[self.v[i] for i in outer]
  def xy(q):return (q[0],q[1],1.)
  affine=np.linalg.lstsq([xy(q) for q in v],np.array(uv),rcond=None)[0]
  loops=[list(range(len(outer)))]
  for loop in holes:
   loops.append(list(range(len(v),len(v)+len(loop))))
   v.extend([tuple(round(c,6) for c in q) for q in loop])
  edges=[(a,b) for loop in loops for a,b in zip(loop,loop[1:]+loop[:1])]
  xy2=[V(q[:2]) for q in v]
  verts,_,tris,indices,_,_=delaunay_2d_cdt(xy2,edges,loops,0,1e-7)
  def inside(x,y,loop):
   yes=False
   for a,b in zip(loop,loop[1:]+loop[:1]):
    i,j,_=v[a];k,l,_=v[b]
    if (j>y)!=(l>y) and x<i+(k-i)*(y-j)/(l-j):yes=not yes
   return yes
  inv=sum((v[b][0]-v[a][0])*(v[b][1]+v[a][1]) for a,b in edges[:len(outer)])>0
  for t in tris:
   pt=sum((verts[j] for j in t),V((0.,0.)))/3
   if not inside(*pt,loops[0]) or any(inside(*pt,loop) for loop in loops[1:]):continue
   f=[v[indices[j][0]] for j in t]
   if inv:f.reverse()
   for a in f:
    if a not in self.idx:self.idx[a]=len(self.v);self.v.append(a)
   self.faces.append([self.idx[a] for a in f])
   self.uv.extend(np.array([xy(a) for a in f])@affine)
 def lathe(self,x,y,n,profile,mat='cast',bot=True,top=True,ph=-pi,func=None):
  prev=None
  for i,(z,r,*info) in enumerate(profile):
   ring=oval(x,y,z,r,r,n,ph)
   if func:ring=[func(p,i,j) for j,p in enumerate(ring)]
   if i==0:
    if bot:self.face(ring,mat,capuv(ring),True)
   else:
    region=info[0] if info else mat
    if region in ['cast','turned']:
     self.connect(prev,ring,region,1-(i-1)/(len(profile)-1),1-i/(len(profile)-1))
    elif region in ('wax','wick'):
     vs=([1,.96,.86,.78,.48,.24,.12,.035,0,.02] if region=='wax' else [.975,.78,.50,.23,.165])
     self.connect(prev,ring,'wax' if region=='wax' else ('glass',.318,.245,.32,.59),vs[i-1],vs[i])
    elif region=='gold':
     for j in range(n):
      def gold(j,v):
       return (.48+.38*cos(j*tau/n),.72-.30*sin(j*tau/n+.45)+v)
      self.face(bridge(prev,ring,j),'gold',[gold(j,.08),gold(j+1,.08),gold(j+1,-.09),gold(j,-.09)])
    else:self.connect(prev,ring,region)
   prev=ring
  if top:self.face(ring,mat if mat!='wick' else ('glass',.48,.3,.05,.06))
  return ring
 def tube(self,points,rs,n,key,axis=(1,0,0),caps=(True,True),ph=pi/4,stretch=1,closed=False,fit=(False,False)):
  # Parallel-transport the up direction through strongly curved sweeps.
  ps=list(map(V,points)); e=V(axis)
  rings=[]
  s=[0]
  for i,p in enumerate(ps):
   if i:s.append(s[-1]+(p-ps[i-1]).length)
   d=(ps[(i+1)%len(ps)]-ps[i-1]) if closed else (ps[min(len(ps)-1,i+1)]-ps[max(0,i-1)])
   d.normalize();f=d.cross(e).normalized();e=f.cross(d).normalized()
   r=rs[i] if type(rs)==list else rs
   rings.append([tuple(p+e*(r*cos(j*tau/n+ph))+f*(r*stretch*sin(j*tau/n+ph))) for j in range(n)])
  if any(fit):
   from mathutils.bvhtree import BVHTree
   target=bpy.data.meshes.new('join')
   target.from_pydata(self.v,[],self.faces)
   target.calc_loop_triangles()
   surface=BVHTree.FromPolygons(self.v,[list(f.vertices) for f in target.loop_triangles],all_triangles=True)
   bpy.data.meshes.remove(target)
   for end,neighbor in [(0,1),(-1,-2)]:
    if not fit[end]:continue
    for j,pos in enumerate(rings[end]):
     direction=(V(pos)-V(rings[neighbor][j])).normalized()
     start=V(pos)-direction*.061
     hit,normal,ind,dist=surface.ray_cast(start,direction,.142)
     if hit is not None:rings[end][j]=tuple(hit-direction*.00065)
     else:print('socket miss',pos)
    # Compensate for curvature between samples across a polygonal tenon.
    for it in range(4):
     offsets=[0]*n
     for j in range(n):
      k=(j+1)%n
      d=((V(rings[end][j])-V(rings[neighbor][j]))+(V(rings[end][k])-V(rings[neighbor][k]))).normalized()
      for f in [.10,.2,.3,.4,.5,.6,.7,.8,.9]:
       q=V(rings[end][j]).lerp(V(rings[end][k]),f)
       hit,normal,ind,dist=surface.ray_cast(q-d*.027,d,.055)
       if hit is not None and dist<.0271:
        for i in (j,k):offsets[i]=max(offsets[i],.02768-dist)
     if not max(offsets):break
     for j,t in enumerate(offsets):
      q=V(rings[end][j])
      rings[end][j]=tuple(q-(q-V(rings[neighbor][j])).normalized()*t)
  if closed:
   rings.append(rings[0]);s.append(s[-1]+(ps[0]-ps[-1]).length)
  for i,(a,b) in enumerate(zip(rings,rings[1:])):
   k=key[i] if type(key)==list else key
   for j in range(n):
    uv=span(s[i]/s[-1],s[i+1]/s[-1],j/n,(j+1)/n)
    self.face(bridge(a,b,j),k,[uv[l] for l in [0,3,2,1]])
  if not closed:
   uv=[(.5+.41*cos(i*tau/n),.5+.41*sin(i*tau/n)) for i in range(n)]
   for i in [0,-1]:
    if caps[i] and not fit[i]:self.face(rings[i],key[i] if type(key)==list else key,uv,i==0)
  return rings
def write(nm,parts):
 # Use Blender's mesh tessellation, split loop UVs & normals, with one exact JPEG payload.
 ref,bb=bounds('refs/p-'+nm+'.glb')
 bb=bb[:,[0,2,1]]
 bb[:,1]=-bb[::-1,1]
 vs=np.vstack([np.array(p.v) for p in parts.values()])
 lo,hi=vs.min(0),vs.max(0)
 data=bytearray()
 doc={'asset':{'version':'2.0','generator':'Tallow Street | Blender '+bpy.app.version_string},'scene':0,'scenes':[{'nodes':list(range(len(parts)))}],'nodes':ref['nodes'],'meshes':[],'materials':[],'extensionsUsed':['KHR_materials_unlit'],'textures':[{'source':0}],'images':[],'bufferViews':[],'accessors':[]}
 def block(b):
  while len(data)%4:data.append(0)
  doc['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(b)})
  data.extend(b)
  return len(doc['bufferViews'])-1
 def acc(arr,kind='VEC3'):
  ind=kind=='SCALAR'
  a=np.asarray(arr,dtype='<u2' if ind else '<f4')
  d={'bufferView':block(a.tobytes()),'componentType':5123 if ind else 5126,'type':kind,'count':len(a)}
  if kind=='VEC3':d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  doc['accessors'].append(d)
  return len(doc['accessors'])-1
 for m in ref['materials']:
  doc['materials'].append({'name':m['name'],'doubleSided':True,'extensions':{'KHR_materials_unlit':{}},'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0}})
 for nd in ref['nodes']:
  p=parts[nd['name']]
  me=ref['meshes'][nd['mesh']]
  mesh=bpy.data.meshes.new(me['name'])
  mesh.from_pydata(((np.array(p.v)-lo)/(hi-lo)*(bb[1]-bb[0])+bb[0]).tolist(),[],p.faces)
  layer=mesh.uv_layers.new(name='UVMap')
  layer.data.foreach_set('uv',np.array(p.uv,dtype=np.float32).flatten())
  mesh.update()
  assert not mesh.validate(),nm
  mesh.calc_loop_triangles()
  ob=bpy.data.objects.new(nd['name'],mesh);bpy.context.scene.collection.objects.link(ob)
  pts=[];norm=[];uv=[];ix=[];coll={}
  for f in mesh.loop_triangles:
   for j in f.loops:
    l=mesh.loops[j];x,y,z=mesh.vertices[l.vertex_index].co
    nx,ny,nz=mesh.corner_normals[j].vector
    a,b=layer.data[j].uv
    key=(l.vertex_index,nx,ny,nz,a,b)
    if key not in coll:
     coll[key]=len(pts)
     pts.append((x,z,-y));norm.append((nx,nz,-ny));uv.append((a,1-b))
    ix.append(coll[key])
  attrs={'POSITION':acc(pts),'NORMAL':acc(norm),'TEXCOORD_0':acc(uv,'VEC2')}
  doc['meshes'].append({'name':me['name'],'primitives':[{'attributes':attrs,'indices':acc(ix,'SCALAR'),'material':me['primitives'][0]['material']}]})
 doc['images'].append({'name':'Tallow','mimeType':'image/jpeg','bufferView':block(Path('tmp/tallow.jpg').read_bytes())})
 while len(data)%4:data.append(0)
 doc['buffers']=[{'byteLength':len(data)}]
 g=json.dumps(doc,separators=(',',':')).encode()
 g+=b' '*(-len(g)%4)
 Path('out/p-'+nm+'.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(g),len(g),b'JSON')+g+struct.pack('<I4s',len(data),b'BIN\0')+data)
 print(nm,sum(a.count for a in parts.values()),'/',limits[nm],lo.round(4),hi.round(4),flush=True)
