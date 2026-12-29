"""Spend silhouette samples on projected edges of overhead structures."""
import numpy as np
import math
sun=(.83,.82,-.57)
def visible(xz,solids):
 x,y,z=sun;vx,vz=x/y,z/y
 sx,sz=np.asarray(xz).T
 out=np.ones(len(sx),bool)
 for i,(room,(a,b,c),(d,e,f)) in solids.items():
  if e<=0 or d<-15 or a>25:continue
  lo=np.maximum(np.maximum((a-sx)/vx,(f-sz)/vz),max(.015,b))
  hi=np.minimum(np.minimum((d-sx)/vx,(c-sz)/vz),e)
  out&=(lo>=hi)
 return out
def split(data,solids):
 edges=set()
 for p,u,m,t,n,ma in data['yard']:
  if n!=137:continue
  for a,b in zip(p,p[1:]+p[:1]):
   if math.dist(a,b)>.19:edges.add(tuple(sorted((a,b))))
 edges=sorted(edges)
 start,end=np.array(edges)[:,:,[0,2]].transpose(1,0,2)
 lit=visible(start,solids)
 mask=np.where(lit!=visible(end,solids))[0]
 start,end,lit=start[mask],end[mask],lit[mask]
 lo=start.copy();hi=end.copy()
 for _ in range(10):
  mid=.5*(lo+hi)
  side=(visible(mid,solids)==lit)[:,None]
  lo,hi=np.where(side,mid,lo),np.where(side,hi,mid)
 marked={}
 for j,i in enumerate(mask):
  a,b=edges[i]
  x,z=mid[j];p=(round(float(x),5),0.,round(float(z),5))
  if min(math.dist(a,p),math.dist(p,b))>=.058:
   def side(q):
    r=min(.063,math.dist(p,q)-.033)/math.dist(p,q)
    return tuple(round(u+r*(v-u),5) for u,v in zip(p,q))
   marked[a,b]=[side(a),side(b)];marked[b,a]=marked[a,b][::-1]
 print('sun intersections:',len(marked)//2)
 for room,fs in data.items():
  new=[]
  for p,u,*rest in fs:
   pts=[];uv=[]
   for j,a in enumerate(p):
    b=p[(j+1)%len(p)]
    pts.append(a);uv.append(u[j])
    if (a,b) in marked:
     for c in marked[a,b]:
      t=math.dist(c,a)/math.dist(b,a)
      pts.append(c);uv.append(tuple(h+(k-h)*t for h,k in zip(u[j],u[(j+1)%len(p)])))
   on=[j for j in range(len(pts)) if pts[j] not in p]
   if rest[2]==137 and len(on)==4:
    a,b,c,d=on
    for ii in [list(range(b,c+1)),[a,b,c,d],list(range(d,len(pts)))+list(range(a+1))]:
     new.append(([pts[k] for k in ii],[uv[k] for k in ii],*rest))
   else:new.append((pts,uv,*rest))
  data[room]=new
