import numpy as np, pickle,math,os
def unit(x):
 return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def normal(d):
 f=d['f'];v=d['v'];t=v[f];ab=t[:,1]-t[:,0];ac=t[:,2]-t[:,0]
 q=np.cross(ab,ac);fn=unit(q);area=np.linalg.norm(q,axis=-1)*.5
 u=unit(np.roll(t,-1,axis=1)-t)
 angles=np.arccos(np.clip(-(u*np.roll(u,1,axis=1)).sum(2),-1,1))
 # split normal at machined sharp turns
 vv=fn[:,None,:]*angles[:,:,None]*np.clip(area[:,None,None],.01,100)**.31
 n=np.zeros((len(f),3,3));buckets=[[] for v0 in v]
 for i,tri in enumerate(f):
  for j,x in enumerate(tri):buckets[x].append((i,j))
 for group in buckets:
  if not group:continue
  a,b=zip(*group);a=np.array(a);b=np.array(b);xyz=fn[a];dots=xyz@xyz.T
  q=unit((dots>.45).astype(float)@vv[a,b])
  n[a,b]=q
 d['n']=n
 return fn,area
def charts(d):
 f=d['f'];v=d['v'];fn,area=normal(d)
 axis=np.abs(fn).argmax(1)
 dirs=axis+3*(fn[np.arange(len(f)),axis]<0)
 edges={};adj=[[] for i in f]
 for j,(a,b,c) in enumerate(f):
  for i,k in [(a,b),(b,c),(c,a)]:
   o=edges.get((k,i));edges[i,k]=j
   if o!=None:adj[o].append(j);adj[j].append(o)
 # Grow planar charts over the side of small radius recesses
 seen=set();d['uv']=np.zeros((len(f),3,2));cs=[]
 for first in np.argsort(-area):
  if first in seen:continue
  ax=axis[first];s=1 if dirs[first]<3 else -1
  faces=[first];seen.add(first)
  for i in faces:
   for j in adj[i]:
    if j not in seen and s*fn[j,ax]>.56:
     seen.add(j);faces.append(j)
  uv=v[f[faces]][:,:,[int(ax+1)%3,int(ax+2)%3]].copy()
  uv[:,:,1]*=-s
  uv-=uv.min((0,1))
  if uv[:,:,1].max()>uv[:,:,0].max():
   uv=uv[:,:,::-1].copy();uv[:,:,1]=uv[:,:,1].max()-uv[:,:,1]
  priority=0
  if d['name'] in ['aperture','bridge','drum-1','fork','post','receiver','slide','pull','selector','frame','shroud'] and ((ax==0 and s<0) or (ax==2 and s>0) or (ax==1 and s<0) or d['name'] in ['aperture','drum-1','fork','pull','post']):priority=1
  cs.append((d,faces,uv,uv.max((0,1)),priority))
 return cs
def pack(cs,dens,do=False):
 sizes=[tuple(np.ceil(box*(6.35 if priority else dens)).astype(int)+18) for d,fs,uv,box,priority in cs]
 if sum(x*y for x,y in sizes)>4096**2:return False
 # Height field bottom-left with waste preference for small parts
 sky=np.zeros(4096,np.int32)
 slots=[]
 for i in sorted(range(len(cs)),key=lambda i:-(sizes[i][0]+.85*sizes[i][1])):
  w,h=map(int,sizes[i]);d,fs,uv,box,priority=cs[i];best=(100000,None)
  xx=np.r_[0,np.where(np.diff(sky)!=0)[0]+1,4096]
  hh=np.r_[sky[xx[:-1]],0]
  for width,height in [(w,h),(h,w)]:
   if width>4096 or height>4096:continue
   for j,x in enumerate(xx[:-1]):
    if x+width>4096:break
    if hh[j]+height>=best[0]:continue
    y=int(hh[j]);k=j+1
    while xx[k]<x+width:
     y=max(y,int(hh[k]));k+=1
    if y+height<best[0]:best=(y+height,(x,y,width,height))
  if best[0]>4096:return False
  x,y,width,height=best[1];sky[x:x+width]=y+height
  if do:
   uv=uv.copy()*(6.35 if priority else dens)
   if w!=width:
    uv=uv[:,:,::-1].copy();uv[:,:,1]=uv[:,:,1].max()-uv[:,:,1]
   d['uv'][fs]=uv+[x+9,y+9]
 if do:print('Packed',len(cs),max(sky),dens,sum(x*y for x,y in sizes)/4096**2)
 return True
def atlas():
 lo=pickle.load(open('tmp/low.pkl','rb'))
 cs=[]
 for d in lo:
  c=charts(d);cs+=c
  print(d['name'],len(c),np.round(sum(x[3][0]*x[3][1] for x in c)))
 print('total',len(cs),'area',sum(x[3][0]*x[3][1] for x in cs),'high area',sum(x[3][0]*x[3][1] for x in cs if x[4]))
 for dens in np.arange(6.3,1.5,-.1):
  if pack(cs,dens):break
 else:raise ValueError('pack')
 pack(cs,dens,True)
 pickle.dump(lo,open('tmp/uv.pkl','wb'),protocol=4)
if __name__=='__main__':atlas()
