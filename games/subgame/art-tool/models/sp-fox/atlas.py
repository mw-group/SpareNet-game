from sculpt import V,F,T,tags,chart
from raster import *
def pack():
 import random
 rng=random.Random(41)
 def trial(order,fac,mode):
  free=[(0,0,1024,1024)]
  place={}
  for name in order:
   opts=[]
   w,h=[round(i*fac)+10 for i in chart[name]]
   for x,y,X,Y in free:
    for d,e,r in ((w,h,0),(h,w,1)):
     if x+d>X or y+e>Y:continue
     q=X-x-d; t=Y-y-e
     opts.append(([(min(q,t),max(q,t)),((X-x)*(Y-y),min(q,t)),(y+e,x),(max(q,t),min(q,t))][mode],x,y,d,e,r))
   if not opts:return
   _,a,b,d,e,r=min(opts)
   c=a+d; f=b+e
   place[name]=(a+5,b+5,d-10,e-10,r)
   nxt=[]
   for x,y,X,Y in free:
    if X<=a or Y<=b or x>=c or y>=f:nxt.append((x,y,X,Y));continue
    if x<a:nxt.append((x,y,a,Y))
    if y<b:nxt.append((x,y,X,b))
    if c<X:nxt.append((c,y,X,Y))
    if f<Y:nxt.append((x,f,X,Y))
   free=[p for p in set(nxt) if not any(k!=p and k[0]<=p[0] and k[1]<=p[1] and k[2]>=p[2] and k[3]>=p[3] for k in nxt)]
  return place
 for factor in [1,.99,.98,.97,.96,.95,.94,.93,.92,.91,.9]:
  for it in range(600):
   power=rng.random()
   def priority(k):
    a,b=sorted(chart[k])
    return b*a**power*rng.uniform(.65,1.23)
   order=sorted(chart,key=priority,reverse=True)
   layout=trial(order,factor,it%4)
   if layout:return layout
def coords():
 layout=pack()
 uv=T.copy()
 for key,(x,y,w,h,r) in layout.items():
  m=tags==key
  s=T[m].copy();s[:,:,1]=1-s[:,:,1]
  if r:s=np.stack([1-s[:,:,1],s[:,:,0]],2)
  uv[m]=[x,y]+s*[w,h]
 return uv
def fill(rgb,mask):
 for j in range(8):
  for a in (0,1):
   for b in (1,-1):
    m=~mask&np.roll(mask,b,a)
    rgb[m]=np.roll(rgb,b,a)[m];mask|=m
 return rgb
def bake(uv,n,ao,paint,aa=1):
 size=1024*aa
 tex=np.full((size,size,3),[162,78,43],np.uint8)
 mask=np.zeros((size,size),bool)
 for key in chart:
  which=tags==key
  p=V[F[which]];no=n[F[which]];occ=ao[F[which]];l=T[which]
  for i,b,x,y in fragments(uv[which]*aa,size,size):
   normals=interp(no,i,b);normals/=np.maximum(1e-9,np.linalg.norm(normals,axis=1,keepdims=True))
   rgb=paint(key,interp(p,i,b).T,normals.T,interp(l,i,b).T,interp(occ,i,b))
   tex[y,x]=np.clip(np.rint(rgb),0,255).astype(np.uint8)
   mask[y,x]=True
 print('occupied fraction',mask.mean())
 tex=fill(tex,mask)
 return tex.reshape(1024,aa,1024,aa,3).mean(axis=(1,3)).astype(np.uint8)
if __name__=='__main__':
 print(pack())
