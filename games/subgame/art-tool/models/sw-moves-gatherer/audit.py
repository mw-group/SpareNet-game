from proofs import *
# Compare visible fragments of the insignia with its isolated projection.
eyeMask=(m.faces==N('eye')).all(1)
eyeFaces=np.where(eyeMask)[0]
def visibility(D,distance=0):
 P=geometry(D)
 x,y,z=P.T
 s=distance/(distance+y) if distance else np.ones(len(x))
 ax,ay,az=place(D,'eye')
 f=distance/(distance+ay) if distance else 1
 scale=148/f
 pp=np.stack([80+scale*(x*s-ax*f),80-scale*((z-1.8)*s-(az-1.8)*f),-y,np.ones(len(x))],1)
 def raster(faces):
  z=np.full((160,160),-100,'f');idx=np.full_like(z,-1,dtype='i')
  draw(pp,faces,z,idx);return idx
 ids=raster(F);target=raster(F[eyeFaces])>=0
 bad=ids[target&~np.isin(ids,eyeFaces)]
 if len(bad)==0:return 1,''
 block=Counter(names[m.faces[i,0]] if 0<=i<len(m.f) else 'bundle' for i in bad)
 return 1-len(bad)/target.sum(),block.most_common(1)[0][0]
def checkeyes(data):
 for n,(a,b1) in warnings.items():
  for dist in (0,6):
   details=[(*visibility(data[n][j],dist),j) for j in range(a,int(contacts[n][0])+1)]
   x,y,z=min(details)
   print(n,dist,'min',round(x,2),y,z,'held min',round(min(details[:b1-a+1])[0],2))
if __name__=='__main__':
 checkeyes(np.load('tmp/keys.npz'))
from pixels import lib,ptr,i32
faces=i32(F)
U,V=(m.uv.mean(1)*1024).T
core=i32(np.where(((U<626)&(V<345))|((U<766)&(V>=693)&(V<924)))[0])
limbs=i32(np.where((((U<626)&(V>346)&(V<690))|((U>630)&(V<430)))&np.isin(m.faces,[N(j+k) for k in sides for j in ('fore','wind','hand','fingers','fingers2','thumb')]).any(1))[0])
def crossings(P,left=core,right=limbs):
 res=np.empty((5000,2),'i')
 Q=f32(P)
 count=lib.contact(ptr(Q),ptr(faces),ptr(left),len(left),ptr(right),len(right),ptr(res))
 return res[:count]
def debug(data):
 for n,V in data.items():
  pairs=defaultdict(list)
  for j,D in enumerate(V):
   hits=crossings(geometry(D))
   if len(hits):
    kinds=Counter((names[m.key[m.f[u,0]]],names[m.key[m.f[v,0]]]) for u,v in hits)
    for k,c in kinds.items():pairs[k].append((j,c))
  print(n,[(k,len(z),z[0][0],z[-1][0],max(z,key=lambda a:a[1])) for k,z in pairs.items()])
if __name__=='__main__':debug(np.load('tmp/keys.npz'))
