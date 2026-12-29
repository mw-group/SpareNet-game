import numpy as np
import tailor
from math import *
from collections import Counter,defaultdict
def assemble():
 patches=tailor.make()
 verts=[];vmap={};weights=[];charts=[];faces=[];labels=[]
 def add(p):
  t=tuple(round(x,4) for x in p[:3])
  if t not in vmap:
   vmap[t]=len(verts);verts.append(t);weights.append(p[3])
  return vmap[t]
 for key,A,flip,mat,den,kw in patches:
  ids=np.array([[add(p) for p in row] for row in A])
  xyz=np.array([[p[:3] for p in row] for row in A],np.float32)
  def span(i):
   lengths=np.linalg.norm(np.diff(xyz,axis=i),axis=2)
   s=lengths.mean(axis=1-i)*.8+np.max(lengths,axis=1-i)*.2
   s=np.r_[0,np.cumsum(np.maximum(s,2))]
   return s/s[-1],s[-1]*den
  u,w=span(1);v,h=span(0)
  c=dict(key=key,ids=ids,xyz=xyz,flip=flip,material=mat,u=u,v=v,w=w,h=h,**kw)
  ci=len(charts);charts.append(c)
  for i in range(len(A)-1):
   for j in range(len(A[0])-1):
    q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)]
    if flip:q.reverse()
    for tri in [q[:3],[q[0]]+q[2:]]:
     vs=tuple(ids[a] for a in tri)
     if len(set(vs))<3:continue
     faces.append(vs);labels.append((ci,tri))
 V=np.array(verts,np.float32)
 adj=defaultdict(set)
 for tri in faces:
  for v in tri:adj[v].update(tri)
 mask={}
 for c in charts:
  k=c['key']
  if k in ('sleeve','jacket','hand','face','silk','rim','enamel'):
   for v in c['ids'].flat:
    x,y,z=V[v]
    if k in ('sleeve','jacket') and z>1237 and abs(x)>119:
     mask[v]=min(1,max(0,(abs(x)-119)/15))*max(0,min(1,(z-1240)/27))*(.52 if z>1370 else .3)
    if k=='hand':mask[v]=.20
    if k=='silk':mask[v]=.105
    if k=='face' and abs(x)>31:mask[v]=.18
    if k in ('rim','enamel') and z<1695:mask[v]=.16
 for _ in range(3):
  A=V.copy()
  for v,t in mask.items():V[v]+=t*(np.mean(A[list(adj[v])],axis=0)-A[v])
 for c in charts:c['xyz']=V[c['ids']]
 return V,weights,charts,faces,labels
def pack(charts):
 # non-rotating skyline packer. 20px total padding per chart at 4096.
 for m in [0,1]:
  group=[c for c in charts if c['material']==m]
  area=sum(c['w']*c['h'] for c in group)
  def run(scale):
   skyline=[(0,0),(4096,0)]
   for c in sorted(group,key=lambda c:-c['h']):
    w,h=[ceil(c[q]*scale)+20 for q in ('w','h')]
    best=8192;idx=None
    for i,(x,y) in enumerate(skyline):
     if x+w>4096:break
     if y>=best:continue
     k=i
     while skyline[k][0]<x+w:
      y=max(y,skyline[k][1]);k+=1
     if y<best:best=y;idx=(x,y,i,k)
    if idx is None or best+h>4096:return False
    x,y,i,k=idx
    sky=[(x,y+h)]
    if skyline[k][0]!=x+w:sky.append((x+w,skyline[k-1][1]))
    skyline[i:k]=sky
    c['rect']=(x+10,y+10,w-20,h-20)
   return True
  lo,hi=0,4096/sqrt(area)
  for _ in range(13):
   mid=(lo+hi)/2
   if run(mid):lo=mid
   else:hi=mid
  assert run(lo)
  print('atlas',m,round(lo,2),'px/mm',round(lo**2*area/4096**2,2),len(group),'charts')
def uv(c,i,j):
 x,y,w,h=c['rect']
 return ((x+w*c['u'][j])/4096,(y+h*c['v'][i])/4096)
if __name__=='__main__':
 V,W,C,F,L=assemble();print(len(V),len(F))
 pack(C)
 print([(c['key'],c['rect']) for c in C if c['w']*c['h']>30000])
 edges=Counter()
 for f in F:
  for a,b in zip(f,f[1:]+f[:1]):edges[a,b]+=1
 print('edges',Counter((k,edges[b,a]) for (a,b),k in edges.items()))
 print('holes',Counter(C[i]['key'] for f,(i,t) in zip(F,L) if any(not edges[b,a] for a,b in zip(f,f[1:]+f[:1]))))
def spline(p,coords,axis=0,smoothing=.13):
 # bicubic subdivision with crease retention
 q=np.moveaxis(p,axis,0)
 n=len(q);i=np.clip(np.floor(coords).astype(int),0,n-2)
 r=(coords-i).astype('f').reshape((-1,)+(1,)*(q.ndim-1))
 l=np.maximum(i-1,0);h=np.minimum(i+2,n-1)
 a,b,c,d=q[l],q[i],q[i+1],q[h]
 x=b+smoothing*(a+c-2*b);y=c+smoothing*(b+d-2*c)
 return np.moveaxis(x+(y-x)*r*r*(3-2*r)+.5*r*(1-r)*((1-r)*(c-a)-r*(d-b)),0,axis)
def sculpt(c,rows,cols):
 s=.10 if c['key'] not in ('face','pocket','frames','enamel') else .048
 return spline(spline(c['xyz'],cols,1,s),rows,0,s)
def distant(C):
 # Repack both materials in a single atlas, leaving room for a colour bleed.
 import copy
 group=copy.deepcopy(C)
 for i,c in enumerate(group):
  c['material']=0
  for k in ('w','h'):
   c[k]*=(1.12 if C[i]['material'] else 1.)
 # same skyline packing with a single material
 extra=dict(w=1,h=1,material=1)
 pack(group+[extra])
 return group
