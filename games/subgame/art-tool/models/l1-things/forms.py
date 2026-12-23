"""Small lofting and trim-mapping helpers. All paths are in Blender metres."""
import bpy,numpy as np
from math import *
from mathutils import Vector, Matrix
from atlas import uv

class Form:
 def __init__(self):
  self.faces=[];self.tex=[];self.points=[];self.index={}
 def vertex(self,p):
  k=tuple(round(float(a),6) for a in p)
  if k not in self.index:
   self.index[k]=len(self.points);self.points.append(k)
  return self.index[k]
 def face(self,ps,name,coords,reverse=False):
  f=[self.vertex(p) for p in ps]
  if len(set(f))!=len(f):raise ValueError((ps,f,name))
  self.faces.append(f[::-1] if reverse else f)
  self.tex.append([uv(name,max(0,min(1,u)),max(0,min(1,v))) for u,v in (coords[::-1] if reverse else coords)])
 def quad(self,ps,name,v=1,w=0,u=0,t=1,swap=False,rev=False):
  st=[(u,v),(t,v),(t,w),(u,w)]
  self.face(ps,name,[(y,x) for x,y in st] if swap else st,rev)
 def bridge(self,a,b,style,rev=False,skip=()):
  n=len(a);assert n==len(b)
  for i in range(n):
   if i in skip:continue
   spec=style(i) if callable(style) else style
   if not spec: continue
   name,v,w,r,u,t,swap=opts(spec)
   l=n//r;assert n%r==0
   if (r==2 and i>=l or name=='bell' and i//l%2) and not swap:u,t=t,u
   self.quad(section(a,b,i),name,v,w,u+(t-u)*(i%l)/l,u+(t-u)*(i%l+1)/l,swap,rev)
 def disk(self,a,style,down=False,axes=(0,1),coords=None):
  name,v,w,r,u,t,swap=opts(style)
  if coords is None:
   p=np.array(a)[:,axes];m=p.min(0);coords=(p-m)/(p.max(0)-m)
  st=[(u+(t-u)*x,v+(w-v)*y) for x,y in coords]
  self.face(a,name,[(y,x) for x,y in st] if swap else st,down)
 def strips(self,rings,styles,first=None,last=None,axes=(0,1),rev=False):
  assert len(styles)==len(rings)-1,(len(styles),len(rings))
  for a,b,sty in zip(rings,rings[1:],styles):self.bridge(a,b,sty,rev)
  if first:self.disk(rings[0],first,not rev,axes)
  if last:self.disk(rings[-1],last,rev,axes)
  return rings
 def lathe(self,n,profile,styles,first=None,last=None,transform=None,offset=0):
  return self.strips([circle(n,*q,transform=transform,offset=offset) for q in profile],styles,first,last)
 def mesh(self,name):
  me=bpy.data.meshes.new(name)
  me.from_pydata(self.points,[],self.faces)
  me.update();lay=me.uv_layers.new(name='UVMap')
  lay.data.foreach_set('uv',np.array([u for t in self.tex for u in t],dtype='f').ravel())
  for p in me.polygons:p.use_smooth=True
  me.set_sharp_from_angle(angle=radians(47))
  me.calc_loop_triangles()
  return me
def opts(spec):
 if isinstance(spec,str):spec=(spec,)
 return (*spec,*(None,1,0,2,0,1,False)[len(spec):])
def section(a,b,i):
 j=(i+1)%len(a);return [a[i],a[j],b[j],b[i]]
def circle(n,z,r,ry=None,x=0,y=0,transform=None,offset=0):
 pts=[(x-r*cos(i*tau/n+offset),y-(ry or r)*sin(i*tau/n+offset),z) for i in range(n)]
 return [transform(*p) for p in pts] if transform else pts
def corners(x,y,c):
 return [(-x+c,-y),(x-c,-y),(x,-y+c),(x,y-c),(x-c,y),(-x+c,y),(-x,y-c),(-x,-y+c)]
def boxring(z,x,y,c=.04,transform=None):
 return [(transform or (lambda *p:p))(i,j,z) for i,j in corners(x,y,c)]
def panel(s,flip=False):
 name,v,w,r,u,t,swap=opts(s)
 return (name,v,w,8,t if flip else u,u if flip else t,swap)
def pathrings(pts,radii,n,axis=(0,-1,0),offset=0):
 pts=list(map(Vector,pts));rs=[]
 for i,(p,r) in enumerate(zip(pts,radii)):
  d=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  b=d.cross(Vector(axis)).normalized();a=b.cross(d)
  r,s=r if isinstance(r,tuple) else (r,r)
  rs.append([tuple(p+cos(j*tau/n+offset)*r*a+sin(j*tau/n+offset)*s*b) for j in range(n)])
 return rs
def sweep(m,pts,r,n,styles,first=None,last=None,axis=(0,-1,0),offset=0):
 if type(r)!=list:r=[r]*len(pts)
 rings=pathrings(pts,r,n,axis,offset)
 if type(styles)!=list:styles=[styles]*(len(pts)-1)
 m.strips(rings,styles)
 for ring,mat,down in [(rings[0],first,True),(rings[-1],last,False)]:
  if mat:m.disk(ring,mat,down,coords=[(.5+.5*cos(i*tau/n),.5+.5*sin(i*tau/n)) for i in range(n)])
 return rings
gold=('gold',.61,.17)
light=('gold',.28,.08)
dark=('bronze',.97,.74)
black=('shadow',.7,.2)
wood=('beam',.78,.09)
endwood=('beam',.8,.28)
brim=('gold',.88,.41)
def timber(a=0,b=1,v=.06,w=.95):return ('beam',a,b,2,v,w,True)
