# node blender.mjs make.py [build | render | review]
import os,sys
sys.path.insert(0,os.getcwd())
import bpy, bmesh, json, math, time, struct, pickle, subprocess
from mathutils import Vector as V, Matrix, Quaternion, geometry
from math import sin,cos,pi,sqrt,radians
import numpy as np
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=argv[0] if argv else 'all'
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
def clean():
 bpy.ops.wm.read_factory_settings(use_empty=True)
def unit(x):
 return V(x).normalized()
def ar(a,b,n):return [a+(b-a)*i/n for i in range(n+1)]
def prev(a):return a[1:]+a[:1]
def mix(a,b,t):return a*(1-t)+b*t
def count(w,l,h=None):return (w,l,h or l*4)[level]
def circ(r,n):
 return [(r*cos(i*2*pi/n),r*sin(i*2*pi/n)) for i in range(n)]
def rect(w,h,r=0,n=None,x=0,y=0):
 if not r:return [(x+a*w/2,y+b*h/2) for a,b in [(1,1),(-1,1),(-1,-1),(1,-1)]]
 return [(x+(w/2-r)*a+r*cos(t),y+(h/2-r)*b+r*sin(t)) for i,(a,b) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in ar(i*pi/2,(i+1)*pi/2,n or count(1,3))]
def rounded(poly,r,n=None):
 pts=list(map(V,poly));ans=[]
 for i,b in enumerate(pts):
  a=pts[i-1];c=pts[(i+1)%len(pts)]
  l=unit(a-b);h=unit(c-b)
  d=min(r,(a-b).length*.43,(c-b).length*.43)
  for t in ar(0,1,n or count(1,3)):ans.append(tuple(b+d*((1-t)**2*l+t*t*h)))
 return ans
def at(ax,s,xy):
 a,b=xy
 return V([(s,a,b),(a,s,b),(a,b,s)][ax])
def inset(p,d):
 p=list(map(V,p));res=[]
 for i,v in enumerate(p):
  a=unit(v-p[i-1]);b=unit(p[(i+1)%len(p)]-v)
  res.append(v+V((-a.y-b.y,a.x+b.x))*(d/max(1+a.dot(b),.3)))
 return res
def ringlength(p):
 dist=[0.]
 for a,b in zip(p,prev(p)):dist.append(dist[-1]+(V(a)-V(b)).length)
 return np.array(dist)
class Part:
 def __init__(self,name,mat,bone='gun',q=1):
  global o
  self.name=name;self.mat=mat;self.bone=bone;self.q=q;self.v=[];self.f=[];self.uv=[];self.keys={};self.charts=[]
  o=self;parts.append(self)
 def verts(self,p):
  res=[]
  for v in p:
   k=tuple(round(x,4) for x in v)
   if k not in self.keys:self.keys[k]=len(self.v);self.v.append(V(v))
   res.append(self.keys[k])
  return res
 def chart(self,w,h,q):
  self.charts.append((w,h,q*self.q));return len(self.charts)-1
 def face(self,p,uv,idx):
  if len(set(p))<3:return
  self.f.append(p);self.uv.append((uv,idx))
 def skin(self,rings,q=1,loop=False):
  # develop the rolled surface as one island
  lengths=np.array([ringlength(r) for r in rings])
  major=lengths[:,-1].argmax()
  s=lengths[major]
  if loop:rings=rings+[rings[0]]
  indices=[self.verts(r) for r in rings]
  skips=[sum((a-b).length for a,b in zip(l,r))/len(l) for l,r in zip(rings,rings[1:])]
  cid=self.chart(s[-1],sum(skips),q)
  t=0
  for i,(l,r) in enumerate(zip(indices,indices[1:])):
   u=t+skips[i]
   for j,a in enumerate(l):
    k=(j+1)%len(l)
    self.face([a,l[k],r[k],r[j]],[(s[j],t),(s[j+1],t),(s[j+1],u),(s[j],u)],cid)
   t=u
 def cap(self,ax,s,p,holes=(),q=1):
  contours=[[V(v) for v in p]]+[list(reversed([V(v) for v in h])) for h in holes]
  pts=sum(contours,[]);vs=self.verts([at(ax,s,v) for v in pts])
  xy=np.array(pts);x,y=xy.min(0);w,h=xy.max(0)-[x,y];cid=self.chart(w,h,q)
  tris=geometry.tessellate_polygon(contours)
  # Delaunay flips within a cap when a row of vents is exactly collinear
  if holes and isinstance(tris[0][0],int):
   tris=[list(t) for t in tris]
   for repeat in range(40):
    repaired=False
    for i,(a,b,c) in enumerate(tris):
     if abs((pts[b]-pts[a]).cross(pts[c]-pts[a]))>.00012:continue
     a,b,c=max([(a,b,c),(b,c,a),(c,a,b)],key=lambda t:(pts[t[0]]-pts[t[1]]).length)
     for j,other in enumerate(tris):
      if i==j or a not in other or b not in other:continue
      d=next(k for k in other if k not in [a,b])
      tris[i]=[a,c,d];tris[j]=[c,b,d];repaired=True;break
    if not repaired:break
  for tri in tris:
   if not isinstance(tri[0],int):tri=[pts.index(k) for k in tri]
   self.face([vs[i] for i in tri],[(pts[i].x-x,pts[i].y-y) for i in tri],cid)
 def done(self):
  mesh=bpy.data.meshes.new(self.name)
  mesh.from_pydata(self.v,[],self.f)
  bm=bmesh.new();bm.from_mesh(mesh)
  bm.faces.ensure_lookup_table()
  layer=bm.loops.layers.uv.new()
  ci=bm.faces.layers.int.new('chart')
  for f,(uv,cid) in zip(bm.faces,self.uv):
   f[ci]=cid
   for loop,t in zip(f.loops,uv):loop[layer].uv=t
  bad=sum(not e.is_manifold for e in bm.edges)
  if bad:print('NONMANIFOLD',self.name,bad, len(self.f))
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  bm.normal_update()
  # angle-weighted normals, split across crisp creases
  for e in bm.edges:e.smooth=e.calc_face_angle(0)<radians(64)
  for f in bm.faces:f.smooth=True
  bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>3],quad_method='BEAUTY')
  bm.to_mesh(mesh);bm.free();mesh.update()
  # Preserve the custom island index even on inset walls
  obj=bpy.data.objects.new(self.name,mesh);bpy.context.collection.objects.link(obj)
  # weighted plane normals on broad stampings
  if self.name in ('shell','foreguard','bridge','magazine','cover','heel','hood','notch','butt','buckle','swivel','slide','trigger','switch','hinge','crown','shoe'):
   mod=obj.modifiers.new('Plane weights','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=75
   deps=bpy.context.evaluated_depsgraph_get()
   mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(deps));obj.modifiers.clear();obj.data=mesh
  self.obj=obj
  self.pos=np.array([v.co for v in mesh.vertices],dtype='f')
  self.tri=np.array([l.vertex_index for l in mesh.loops]).reshape(-1,3)
  self.norm=np.array([n.vector for n in mesh.corner_normals],dtype='f').reshape(-1,3,3)
  self.ids=np.array([v.value for v in mesh.attributes['chart'].data])
  self.coords=np.array([i.uv for i in mesh.uv_layers[0].data],dtype='f').reshape(-1,3,2)
  self.area=sum(f.area for f in mesh.polygons)
def loops(ax,s,p):return [at(ax,s,v) for v in p]
def edgeprof(a,b,d):
 if not d:return [(a,0),(b,0)]
 def end(s,sgn):return [(s+sgn*d*(1-cos(t)),d*(1-sin(t))) for t in ar(0,pi*.5,count(1,2,6))]
 return end(a,1)+end(b,-1)[::-1]
def extr(ax,a,b,p,d=0,holes=[],capq=1,wallq=1,through=(),cut=None):
 # extruded profile; closed pierced sockets / milled recesses
 rings=[loops(ax,s,inset(p,i)) for s,i in edgeprof(a,b,d)]
 o.skin(rings,wallq)
 cs=[[],[]]
 for h,bev in through:
  o.skin([loops(ax,s,inset(h,-i)) for s,i in edgeprof(a,b,bev)],.63)
  for c in cs:c.append(inset(h,-bev))
 for side,h,bev,depth in holes:
  s=(a,b)[side];sgn=[1,-1][side]
  rim=inset(h,-bev);cs[side].append(rim)
  o.skin([loops(ax,s,rim),loops(ax,s+sgn*bev,h),loops(ax,s+sgn*depth,h)],.72)
  o.cap(ax,s+sgn*depth,h,(),.7)
 for j,s in enumerate((a,b)):
  if cut:cut(j,s,cs[j])
  o.cap(ax,s,inset(p,d),cs[j],capq if type(capq)!=tuple else capq[j])
def lathe(ax,a,b,profile,n,bore=False,flutes=0,q=1):
 rings=[]
 for t,r,*amp in profile:
  p=[]
  for j in range(n):
   ang=j*2*pi/n
   rd=r+((amp[0] if amp else 0)*cos(ang*flutes))
   p.append((a+rd*cos(ang),b+rd*sin(ang)))
  rings.append(loops(ax,t,p))
 o.skin(rings,q,loop=bore)
 if not bore:
  for r in [rings[0],rings[-1]]:o.cap(ax,r[0][ax],[tuple(v[i] for i in range(3) if i!=ax) for v in r])
def tube(path,profiles,ref=(1,0,0),end=True,tw=None):
 rings=[]
 for i,p in enumerate(path):
  t=unit(V(path[min(i+1,len(path)-1)])-V(path[max(0,i-1)]))
  y=unit(t.cross(V(ref)));x=y.cross(t)
  if tw:
   a=tw(i);x,y=x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
  prof=profiles[i] if callable(profiles)==False else profiles(i)
  rings.append([V(p)+x*u+y*v for u,v in prof])
 o.skin(rings,loop=not end)
 if end:
  for r in [rings[0],rings[-1]]:
   ids=o.verts(r);s=ringlength(r)[-1]/pi;idx=o.chart(s,s,.8)
   uv=circ(s/2,len(ids));uv=[(x+s/2,y+s/2) for x,y in uv]
   for j in range(1,len(ids)-1):o.face([ids[0],ids[j],ids[j+1]],[uv[0],uv[j],uv[j+1]],idx)
def bezier(path,r,n):
 pts=list(map(V,path));ans=[pts[0]]
 for i,b in enumerate(pts[1:-1],1):
  a,c=pts[i-1],pts[i+1];l=unit(a-b);h=unit(c-b);d=min(r,(a-b).length*.48,(c-b).length*.48)
  for t in ar(0,1,n):ans.append(b+d*((1-t)**2*l+t*t*h))
 return ans+[pts[-1]]
def slot(f,z,w,h,r,slant=0):
 return [(f+a+b*slant,z+b) for a,b in rect(w,h,r,count(1,3))]
def build(L):
 global parts,level
 parts=[];level=L
 import design
 design.sculpt()
 for p in parts:p.done()
 print(['WORLD','VIEW','MASTER'][L],len(parts),'shells',sum(len(p.tri) for p in parts),'triangles',int(sum(p.area for p in parts)),'sq mm',sum(len(p.charts) for p in parts),'charts')
 return parts
sys.modules['kiln']=sys.modules[__name__]
if mode in ['all','build','check']:
 clean()
 high=build(2)
 low=build(1)
 world=build(0)
 print([(p.name,len(p.tri),len(w.tri)) for p,w in zip(low,world)])
if mode=='draft':
 clean()
 import render
 render.draft(build(1))
def packing(g):
 charts={(i,j):(w*q,h*q) for i,p in enumerate(g) for j,(w,h,q) in enumerate(p.charts)}
 def attempt(r):
  todo=sorted([(int(math.ceil(max(w,h)*r))+18,int(math.ceil(min(w,h)*r))+18,k,w<h) for k,(w,h) in charts.items()],reverse=True)
  free=[(0,0,4096,4096)]
  out={}
  for a,b,k,flip in todo:
   fits=[(min(u-w,v-h),max(u-w,v-h),y,x,w,h) for x,y,u,v in free for w,h in ((a,b),(b,a)) if w<=u and h<=v]
   if not fits:return
   _,__,y,x,w,h=min(fits)
   out[k]=(x+9,y+9,w-18,h-18,flip^(w!=a))
   newer=[]
   for i,j,c,d in free:
    if x>=i+c or y>=j+d or x+w<=i or y+h<=j:newer.append((i,j,c,d));continue
    if x>i:newer.append((i,j,x-i,d))
    if y>j:newer.append((i,j,c,y-j))
    if x+w<i+c:newer.append((x+w,j,i+c-x-w,d))
    if y+h<j+d:newer.append((i,y+h,c,j+d-y-h))
   free=[]
   for i,j,c,d in sorted(set(newer),key=lambda t:-t[2]*t[3]):
    if min(c,d)<19:continue
    if not any(i>=l and j>=m and i+c<=l+r and j+d<=m+s for l,m,r,s in free):free.append((i,j,c,d))
  return out
 lo,hi=1,10
 best={}
 for _ in range(9):
  r=(lo+hi)/2
  pack=attempt(r)
  if pack:lo=r;best=pack
  else:hi=r
 print('density',lo,'px/mm, packed area',sum(w*h for x,y,w,h,f in best.values())/4096**2)
 return best
def mapped(g,atlas,title):
 data=[]
 for i,p in enumerate(g):
  uv=p.coords.copy()
  for j,(cw,ch,q) in enumerate(p.charts):
   x,y,w,h,flip=atlas[i,j]
   mask=p.ids==j
   a=uv[mask]/np.array([cw,ch])
   if flip:a=a[:,:,::-1]
   uv[mask]=(a*np.array([w,h])+[x,y])/4096
  data.append(dict(name=p.name,mat=p.mat,bone=p.bone,tri=p.tri,pos=p.pos,norm=p.norm,uv=uv))
 with open('tmp/'+title+'.pkl','wb') as file:pickle.dump(data,file,protocol=4)
 return data
def writegeo(high,low):
 with open('tmp/bake.bin','wb') as f:
  for g in (high,low):
   f.write(struct.pack('i',sum(len(p.tri) for p in g)))
   for idx,p in enumerate(g):
    pos=p.pos[p.tri]
    if g==low:uv=dataset[idx]['uv']*4096
    else:uv=np.zeros(pos.shape[:2]+(2,))
    face=np.concatenate([pos,p.norm,uv],axis=2).reshape(-1,24)
    np.column_stack([face,np.full(len(face),idx),np.full(len(face),p.mat)]).astype('<f4').tofile(f)
if mode in ['all','build']:
 atlas=packing(low)
 dataset=mapped(low,atlas,'view')
 mapped(world,atlas,'world')
 writegeo(high,low)
 print('order',[(idx,p.name) for idx,p in enumerate(low)])
if mode in ['review','photos']:
 clean();import render;render.review(mode=='photos')
if mode in ['game','testgame']:
 clean();import player;player.game(mode=='game')
def localtool(*cmd):
 env=dict(os.environ,TMPDIR=os.path.abspath('tmp'),PYTHONDONTWRITEBYTECODE='1')
 for k in ['PYTHONHOME','PYTHONPATH']:env.pop(k,None)
 subprocess.run(cmd,check=True,env=env)
if mode in ['all','finish']:
 if mode=='all':
  clean()
  localtool('bash','bake.sh','-DTRACE')
  localtool('python3','paint.py')
 localtool('python3','export.py')
 clean();import render;render.review(True)
 clean();import player;player.game(True)
 localtool('python3','sheet.py')
if mode=='profiles':
 clean();import render
 sc=render.studio(False);mat,switch=render.maps()
 for g in ['view','world']:
  group=pickle.load(open('tmp/'+g+'.pkl','rb'))
  models=[render.model(a,mat) for a in group]
  render.shoot(sc,g+'1',(.89,-.52,.235),scale=.526,size=(1440,942))
  if g=='view':
   for i,d in enumerate([(0,1,0),(0,-1,0)]):render.shoot(sc,'end'+str(i),d,scale=.342,size=(470,820))
  for obj in models:bpy.data.objects.remove(obj,do_unlink=True)
