import numpy as np, math
from random import Random
def pack(pieces):
 tiles={(p.name,k):v for p in pieces for k,v in p.tiles.items()}
 print('Panel areas',[(p.name,round(sum((w*d+22)*(h*d+22) for w,h,d in p.tiles.values())/4096)) for p in pieces])
 def fit(f,seed):
  rand=Random(seed)
  todo=[]
  for k,(w,h,d) in tiles.items():
   scale=f if d<7.5 else 1
   a,b=[math.ceil(x*d*scale)+22 for x in [w,h]]
   todo.append((a,b,k))
  rule=seed%4
  todo.sort(key=lambda t:[max(t[:2]),t[0]*t[1],sum(t[:2]),max(t[:2])**2*min(t[:2])][rule]*(1+rand.random()*.13),reverse=True)
  free=[(0,0,4096,4096)]
  pos={}
  for a,b,k in todo:
   best=None
   for x,y,w,h in free:
    for rot,u,v in [(False,a,b),(True,b,a)]:
     if u<=w and v<=h:
      cost=(min(w-u,h-v),max(w-u,h-v)) if seed%3 else (w*h-u*v,min(w-u,h-v))
      if best==None or cost<best[0]:best=(cost,x,y,u,v,rot)
   if not best:return None
   _,x,y,u,v,rot=best;pos[k]=(x,y,u,v,rot)
   nf=[]
   for X,Y,W,H in free:
    if x>=X+W or x+u<=X or y>=Y+H or y+v<=Y:nf.append((X,Y,W,H));continue
    if X<x:nf.append((X,Y,x-X,H))
    if X+W>x+u:nf.append((x+u,Y,X+W-x-u,H))
    if Y<y:nf.append((X,Y,W,y-Y))
    if Y+H>y+v:nf.append((X,y+v,W,Y+H-y-v))
   free=[(x,y,w,h) for x,y,w,h in nf if not any(X<=x and Y<=y and X+W>=x+w and Y+H>=y+h and (W>w or H>h) for X,Y,W,H in nf)]
  return pos
 for s in range(122,48,-2):
  f=s*.01
  if sum((w*d*(f if d<7.5 else 1)+22)*(h*d*(f if d<7.5 else 1)+22) for w,h,d in tiles.values())>4096**2:continue
  for i in range(20):
   pos=fit(f,i)
   if pos: break
  if pos:break
 assert pos
 print('scale',f,'occupancy',sum((u-22)*(v-22) for x,y,u,v,r in pos.values())/4096**2)
 def fn(k):
  x,y,w,h,rot=pos[k]
  a,b,_=tiles[k]
  def uv(u,v):
   l,t=u/a,v/b
   if rot:l,t=t,1-l
   return ((x+11+l*(w-22))/4096,(y+11+t*(h-22))/4096)
  return uv
 return {k:fn(k) for k in pos}
