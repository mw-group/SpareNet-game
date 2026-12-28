"""Hand laid loops. Co-located seams between materials are sewn before splitting by node."""
import bpy, math
from math import pi, sin,cos,sqrt,atan2
from mathutils import Vector
from collections import defaultdict
from tiles import uv
T=2*pi
def circ(n,r,z,ox=0,oy=0,phase=0,ry=None):
 return [(ox-r*sin(i*T/n+phase),oy+(ry if ry is not None else r)*cos(i*T/n+phase),z) for i in range(n)]
def lerp(a,b,s):return tuple(x+(y-x)*s for x,y in zip(a,b))
def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def seq(n):return [i/n for i in range(n+1)]
def arcuv(n,r=.48):return [(.5-r*sin(i*T/n),.5+r*cos(i*T/n)) for i in range(n)]
class Shape:
 def __init__(self,node):
  self.node=node
  self.v=[]; self.idx={}; self.f=[]
 def point(self,v):
  k=tuple(round(float(x),6) for x in v)
  if k not in self.idx:self.idx[k]=len(self.v);self.v.append(k)
  return self.idx[k]
 def face(self,p,tile,coords=None,node=None):
  if coords is None:coords=rect(0,1,0,1) if len(p)==4 else arcuv(len(p))
  assert len(p)==len(coords)
  f=[];u=[]
  for a,b in zip(p,coords):
   i=self.point(a)
   if i in f:continue
   f.append(i);u.append(uv(tile,*b))
  if len(f)>2:self.f.append([f,tile,u,node or self.node])
 def band(self,p,q,tile,v=0,w=1,U=None,skip=(),repeat=1,node=None):
  n=len(p)
  assert n==len(q)
  for i in range(n):
   if i in skip:continue
   j=(i+1)%n
   if U is None:a,b=(i*repeat%n)/n,(i*repeat%n+repeat)/n
   else:a,b=U[i:i+2]
   self.face([p[i],p[j],q[j],q[i]],tile,rect(a,b,v,w),node)
 def loft(self,L,tile,V=None,**kw):
  if V is None:V=seq(len(L)-1)
  for i,(p,q) in enumerate(zip(L,L[1:])):
   self.band(p,q,tile[i] if isinstance(tile,list) else tile,V[i],V[i+1],**kw)
  return L[-1]
 def fan(self,p,c,tile,r=.48,coords=None,node=None):
  U=coords or arcuv(len(p),r)
  for i in range(len(p)):self.face([p[i-1],p[i],c],tile,[U[i-1],U[i],(.5,.5)],node)
 def sew(self,p,q,ix,tile,A,B):
  # indices in q paired with the points of p. bridge extra edges
  for i in range(len(p)):
   j=(i+1)%len(p)
   k=ix[i];l=ix[j]+(len(q) if j==0 else 0)
   while l>k+1:
    if k+1-(ix[i]+ix[j]+(len(q) if j==0 else 0))*.5<=0:
     self.face([p[i],q[k],q[(k+1)%len(q)]],tile,[A[i],B[k],B[(k+1)%len(q)]])
     k=(k+1)
    else:
     self.face([p[j],q[(l-1)%len(q)],q[l%len(q)]],tile,[A[j],B[(l-1)%len(q)],B[l%len(q)]])
     l-=1
   self.face([p[i],p[j],q[l%len(q)],q[k%len(q)]],tile,[A[i],A[j],B[l%len(q)],B[k%len(q)]])
 def finish(self,materials):
  edges=defaultdict(list)
  for k,(f,*_) in enumerate(self.f):
   for a,b in zip(f,f[1:]+f[:1]):edges[min(a,b),max(a,b)].append((k,a<b))
  adj=defaultdict(list)
  err=[(e,L) for e,L in edges.items() if len(L)!=2]
  print('boundary or nonmanifold edges',len(err),[(self.v[i],self.v[j],len(L)) for (i,j),L in err[:5]])
  assert not err
  for L in edges.values():
   if len(L)==2:
    (a,x),(b,y)=L
    adj[a].append((b,x==y));adj[b].append((a,x==y))
  flip={};groups=[]
  for k in range(len(self.f)):
   if k in flip:continue
   group=[k];flip[k]=False
   for i in group:
    for j,c in adj[i]:
     if j not in flip:group.append(j);flip[j]=flip[i]^c
     else:assert flip[j]==flip[i]^c, ('orientation',i,j)
   vol=0
   for i in group:
    p=[Vector(self.v[q]) for q in self.f[i][0]]
    vol+=sum(p[0].dot(a.cross(b)) for a,b in zip(p[1:],p[2:]))*(-1 if flip[i] else 1)
   groups.append((len(group),round(abs(vol)/6,4)))
   for i in group:
    if flip[i]^(vol<0):self.f[i][0].reverse();self.f[i][2].reverse()
  print('groups',groups)
  for name,mat in materials.items():
   ordered={};faces=[];coords=[]
   for f,t,U,node in self.f:
    if node!=name:continue
    faces.append([ordered.setdefault(i,len(ordered)) for i in f]);coords.extend(U)
   mesh=bpy.data.meshes.new(name if name!='hard-light' else 'hard.001')
   mesh.from_pydata([self.v[i] for i in ordered],[],faces)
   mesh.update()
   layer=mesh.uv_layers.new(name='Harbour')
   layer.data.foreach_set('uv',[x for uv in coords for x in uv])
   for p in mesh.polygons:p.use_smooth=True
   assert not mesh.validate(verbose=True)
   obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj)
   obj.data.materials.append(mat)
   print(name,len(mesh.loop_triangles),'triangles',flush=True)
# Openings have a shared outline with the wall, projected voussoirs and a recessed insert.
def opening(m,kind,outer,A,project,chart,back,ratio,depth,ix=None):
 arch=kind!='window'
 def outline(d):
  r=.5-d
  if not arch:return [(-r,d),(r,d),(r,ratio-d),(-r,ratio-d)]
  return [(-r,d),(-r*.5,d),(0,d),(r*.5,d),(r,d)]+[(r*cos(a*pi/6),ratio-.5+r*sin(a*pi/6)) for a in range(7)]
 def ring(d,z):return [project(a,b,z) for a,b in outline(d)]
 def chartuv(d):return [(.5+a,b/ratio) for a,b in outline(d)]
 q=ring(0,0)
 if ix is None:ix=range(len(q))
 m.sew(outer,q,ix,back,A,[chart(a,b) for a,b in outline(0)])
 a=.164 if kind=='arch' else (.124 if kind=='door' else .14)
 for d,e,h,j in [(0,.043,0,.85),(.043,a-.024,.85,1),(a-.024,a,1,.39)]:
  p,q=ring(d,h*depth),ring(e,j*depth)
  U,V=chartuv(d),chartuv(e)
  for i in range(len(p)):
   m.face([p[i-1],p[i],q[i],q[i-1]],kind,[U[i-1],U[i],V[i],V[i-1]])
 node='hard-light' if kind!='door' else 'hard'
 if arch:m.fan(q,project(0,ratio*.5,depth*.39),kind,coords=V,node=node)
 else:m.face(q,kind,V,node)
def fill(m,loops,tile,fn,project=lambda v:v[:2]):
 """Constrained planar triangulation of a panel with cut-outs."""
 import mathutils.geometry as geo
 verts=[];E=[];P=[]
 def contains(poly,x,y):
  result=False
  for i,(a,b) in enumerate(poly):
   c,d=poly[i-1]
   if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):result=not result
  return result
 for loop in loops:
  o=len(verts)
  verts.extend(loop)
  E.extend([(o+i,o+(i+1)%len(loop)) for i in range(len(loop))])
  P.append([project(p) for p in loop])
 a,e,f,idx,*_=geo.delaunay_2d_cdt([Vector(project(v)) for v in verts],E,[],0,.000001)
 assert len(a)==len(verts),(len(a),len(verts))
 for face in f:
  x,y=sum((a[i] for i in face),Vector((0,0)))/3
  if contains(P[0],x,y) and not any(contains(seq,x,y) for seq in P[1:]):
   p=[verts[idx[i][0]] for i in face]
   m.face(p,tile,[fn(*v) for v in p])
