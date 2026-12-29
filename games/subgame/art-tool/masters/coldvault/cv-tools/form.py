"""Matched lofts in bench coordinates in millimetres. X across, Y along shaft, Z height."""
import numpy as np
from math import *
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from collections import Counter
A=np.array
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-9)
parts=[]
tool='drill'
joint='gun'
paints='ochre oxide steel rubber brass scarlet cream pit grip knurl wire lens ivory chrome face jewel stripe blade burnish bolt'.split()
def space(axis):
 return np.eye(3)[[(axis+1)%3,(axis+2)%3,axis]]
def rrect(a,b,r,k=3):
 r=min(a-.01,b-.01,r)
 return A([(x*(a-r)+r*cos(t),y*(b-r)+r*sin(t)) for j,(x,y) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(j*pi/2,(j+1)*pi/2,k+1)])
def circle(n):
 t=np.arange(n)*2*pi/n
 return np.stack([np.cos(t),np.sin(t)],1)
def xyz(axis,u,v,w):
 return np.column_stack((u,v,w))@space(axis)
def smoothpath(points,k):
 p=A(points,float)
 if not k:return p
 out=[]
 for j,(a,b) in enumerate(zip(p,np.roll(p,-1,axis=0))):
  v=(b-p[j-1])*.47;w=(p[(j+2)%len(p)]-a)*.47
  for t in np.arange(k)/k:
   out.append(a+t*(v+t*(3*(b-a)-2*v-w+t*(2*(a-b)+v+w))))
 return A(out)
def inset(p,r):
 t=unit(p-np.roll(p,1,axis=0)); n=np.stack([-t[:,1],t[:,0]],1)
 m=np.roll(n,-1,axis=0)+n
 return p+r*m/np.maximum((m*n).sum(axis=1,keepdims=True),.45)
def winding(p):return (p[:,0]*np.roll(p[:,1],-1)-p[:,1]*np.roll(p[:,0],-1)).sum()
def baseaxis(row):
 v=row-row.mean(axis=0)
 n=unit(np.cross(v,np.roll(v,-1,axis=0)).sum(axis=0))
 x=unit(row[0]-row[len(row)//2]);return A([x,np.cross(n,x),n])
class Part:
 def __init__(self,name,grid,mats,caps=('', ''),lod=1,trim=(),hard=False,wt=1):
  self.name=name;self.grid=A(grid,float);self.tool=tool;self.joint=joint
  nr,nc=self.grid.shape[:2]
  self.lod=lod;self.hard=hard;self.trim=trim;self.wt=wt
  if isinstance(mats,str):mats=[mats]*(nr-1)
  self.mats=mats
  assert len(mats)==nr-1,(name,nr,len(mats))
  self.caps=caps
  assert np.isfinite(self.grid).all(),name
  l=np.linalg.norm(np.roll(self.grid,-1,axis=1)-self.grid,axis=-1)
  u=np.mean(l,axis=0).cumsum()
  v=np.linalg.norm(np.diff(self.grid,axis=0),axis=-1).mean(axis=1).cumsum()
  self.uv=np.stack(np.meshgrid(np.r_[0.,u],np.r_[0.,v]),-1)
  self.charts=[self.uv]
  for i,ma in enumerate(caps):
   if ma:
    pts=self.grid[-i];uv=(pts-pts.mean(axis=0))@baseaxis(pts)[:2].T
    self.charts.append(uv-uv.min(axis=0))
  self.id=len(parts);parts.append(self)
 def indices(self,level):
  h,w=self.grid.shape[:2]
  if level!='world':return list(range(h)),list(range(w))
  cols=list(range(0,w,self.lod)) if type(self.lod)==int else self.lod
  return [r for r in range(h) if r not in self.trim],cols
 def cost(self,level):
  a,b=self.indices(level)
  return 2*(len(a)-1)*len(b)+sum(len(b)-2 for c in self.caps if c)
 def geo(self,level):
  rows,cols=self.indices(level);grid=self.grid[rows][:,cols];h,w=grid.shape[:2]
  uv=self.charts[0][rows][:,cols+[self.grid.shape[1]]]
  m=[self.mats[j] for j in rows[:-1]]
  hard=self.hard
  # Densely mill the high surface, keeping boundaries and the exact corresponding UV domain.
  if level=='high':
   grid=refine(grid,1,not hard);uv=refine(uv,0,False)
   grid=refine(grid.swapaxes(0,1),0,True).swapaxes(0,1)
   uv=refine(uv.swapaxes(0,1),0,False).swapaxes(0,1)
   h,w=grid.shape[:2];m=np.repeat(m,2)
  q=np.arange(h*w).reshape(h,w)
  q=np.column_stack([q,q[:,0]])
  quads=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],2).reshape(-1,4)
  uq=np.stack([uv[:-1,:-1],uv[:-1,1:],uv[1:,1:],uv[1:,:-1]],2).reshape(-1,4,2)
  faces=quads.tolist();tex=list(uq)
  mat=np.repeat([paints.index(j) for j in m],w).tolist()
  j=0
  for i,ma in enumerate(self.caps):
   if not ma:continue
   j+=1
   p=self.charts[j][cols]
   if level=='high':p=refine(p[None],1,False)[0]
   if i==0:p=p[::-1]
   poly=[Vector(x) for x in p]
   tris=tessellate_polygon([poly])
   for t in tris:
    idx=list(t)
    a,b,c=p[idx]
    if ((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))*(2*i-1)<0:idx.reverse()
    faces.append([(h-1)*w+k if i else w-1-k for k in idx]);tex.append(p[idx]);mat.append(paints.index(ma))
  return grid.reshape(-1,3),faces,tex,mat
def refine(g,loop,smooth):
 a=g if loop else g[:,:-1];b=np.roll(g,-1,1) if loop else g[:,1:]
 mid=(a+b)/2
 if smooth:
  l=unit(b-a);prev=np.roll(l,1,1);nxt=np.roll(l,-1,1)
  if not loop:prev[:,0]=l[:,0];nxt[:,-1]=l[:,-1]
  d=np.linalg.norm(b-a,axis=-1,keepdims=True)
  mid+=np.minimum(1.1,d*.12)*(unit(prev+l)-unit(nxt+l))
 r=np.empty((g.shape[0],2*g.shape[1]-(not loop),g.shape[2]))
 r[:,::2]=g;r[:,1::2]=mid
 return r

def turn(name,axis,center,profile,n=20,lod=2,caps=('',''),**kw):
 # profile (station,radius,paint of next band)
 pts=circle(n);grid=[]
 for v,r,*_ in profile:
  grid.append(xyz(axis,*(pts*r).T,np.full(n,v))+center)
 return Part(name,grid,[r[2] for r in profile[:-1]],caps,lod,hard=n<=8,**kw)
def panel(name,axis,center,profile,k=4,lod=None,caps=('',''),**kw):
 grid=[]
 for v,a,b,r,*_ in profile:
  xy=rrect(a,b,r,k);grid.append(xyz(axis,*xy.T,np.full(len(xy),v))+center)
 if lod is None:lod=[j*(k+1)+i for j in range(4) for i in sorted(set([0,k//2,k]))]
 return Part(name,grid,[r[4] for r in profile[:-1]],caps,lod,**kw)
def relief(name,axis,center,xy,d,bevel,mat,caps=None,k=0,edge=None,lod=1,**kw):
 xy=smoothpath(xy,k)
 if winding(xy)<0:xy=xy[::-1]
 p=inset(xy,bevel)
 grid=[xyz(axis,*s.T,np.full(len(xy),v))+center for s,v in [(p,-d),(xy,-d+bevel),(xy,d-bevel),(p,d)]]
 return Part(name,grid,[edge or mat,mat,edge or mat],(mat,mat) if caps is None else caps,lod,**kw)
def pad(name,c,d,r,ma='oxide',axis=2,bevel=1.5,k=2,caps=None,**kw):
 a,b,e=space(axis)@d*.5;t=bevel
 return panel(name,axis,c,[(-e,a-t,b-t,max(.25,r-t),ma),(-e+t,a,b,r,ma),(e-t,a,b,r,ma),(e,a-t,b-t,max(.25,r-t))],k,caps=(ma,ma) if caps is None else caps,**kw)
def tube(name,pts,rad,ma,n=12,lod=2,caps=('',''),up=None,**kw):
 p=A(pts,float)
 tv=unit(np.diff(p,axis=0));t=unit(np.vstack([tv[0],tv[:-1]+tv[1:],tv[-1]]))
 if up is None:up=np.eye(3)[np.argmin(abs(t[0]))]
 ring=circle(n);grid=[]
 for j,(pos,direction) in enumerate(zip(p,t)):
  v=unit(np.cross(direction,up));up=unit(np.cross(v,direction))
  grid.append(pos+(rad[j] if isinstance(rad,list) else rad)*ring@A([up,v]))
 return Part(name,grid,ma,caps,lod,**kw)
def screw(axis,c,sign=1,r=5,finish='steel',n=12):
 # flush counterbore, plated fillet and recessed socket
 k=sign
 p=[(-.17,1.18,'pit'),(.32,1.13,finish),(.65,.89,finish),(.65,.46,'pit'),(.36,.39,'pit')]
 if k==-1:p=[(-v,a,p[max(i-1,0)][2]) for i,(v,a,_) in reversed(list(enumerate(p)))]
 return turn('socket',axis,c,[(z*r,a*r,m) for z,a,m in p],n,2,('','pit') if k==1 else ('pit',''),trim=[1,3],wt=.88)
def stats():
 for k in ['drill','cutter']:
  for l in ['view','world']:
   s=Counter()
   for p in parts:
    if p.tool==k:s[p.name]+=p.cost(l)
   print(k,l,sum(s.values()),s)
def pack():
 # pack rectangles with a skyline, mip guard of 18 pixels
 items=[]
 for p in parts:
  for u in p.charts:
   w,h=u.reshape(-1,2).max(axis=0)
   items.append((w*p.wt,h*p.wt,u,p))
 def fit(scale,apply=False):
  skyline=np.zeros(4096,dtype=int)
  for w,h,u,p in sorted(items,key=lambda i:-max(i[:2])):
   W,H=[max(7,ceil(d*scale))+18 for d in [w,h]]
   best=None
   for a,b,rot in [(W,H,0),(H,W,1)]:
    if a>4096:continue
    # candidate at each skyline drop and left boundary
    x=np.r_[0,np.where(np.diff(skyline)<0)[0]+1]
    for i in x[x<=4096-a]:
     y=skyline[i:i+a].max()
     key=(y+b,y,i,a,b,rot)
     if best is None or key<best:best=key
   if best is None or best[0]>4096:return False
   top,y,x,a,b,rot=best
   skyline[x:x+a]=top
   if apply:
    if rot:u[:]=np.stack([h/p.wt-u[...,1],u[...,0]],-1)
    u[:]=(u/u.reshape(-1,2).max(axis=0)*(a-18,b-18)+(x+9,y+9))/4096
  return True
 lo,hi=0,10
 for i in range(11):
  s=(lo+hi)/2
  if fit(s):lo=s
  else:hi=s
 assert fit(lo,True)
 print('atlas',len(items),'charts',lo,'px/mm',sum(i[0]*i[1] for i in items)*lo**2/4096**2)
