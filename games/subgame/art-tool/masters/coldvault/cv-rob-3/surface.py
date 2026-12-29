import numpy as np
from sculpt import unit
def layout(G):
 for g in G:
  P=g['p']
  # local cylindrical charts, split at the least exposed meridian
  def distance(ax):
   m=np.linalg.norm(np.diff(P,axis=ax),axis=-1)
   d=np.mean(m,axis=1-ax)
   d=np.maximum(d,np.mean(d)*.28)
   L=np.r_[0,d.cumsum()];return L/L[-1],L[-1]*g['density']
  u,w=distance(1);v,h=distance(0)
  if g['name'] in ['vest','portrait','wool','gusset','lid','flap','skin','digit','pants','boots','palm','thumb','ear','scarf']:
   u=np.linspace(0,1,len(u))
  if g['name']=='tread':w,h=116,270
  if g['name']=='portrait':w,h=660,340
  if g['name']=='wool':w,h=660,214
  if g['name']=='ear':w,h=142,66
  g.update(u=u,v=v,w=w,h=h)
 for mat in [0,1]:
  batch=[g for g in G if g['mat']==mat]
  def pack(scale):
   rects=[(0,0,4096,4096)];ans=[]
   for g in sorted(batch,key=lambda g:-max(g['w'],g['h'])):
    W,H=[max(24,round(g[k]*scale))+24 for k in ['w','h']]
    fits=[(min(w-W,h-H),max(w-W,h-H),y,x) for x,y,w,h in rects if w>=W and h>=H]
    if not fits:return
    _,_,Y,X=min(fits);ans.append((g,X+12,Y+12,W-24,H-24))
    keep=[]
    for x,y,w,h in rects:
     if x>=X+W or y>=Y+H or x+w<=X or y+h<=Y:keep.append((x,y,w,h));continue
     if x<X:keep.append((x,y,X-x,h))
     if y<Y:keep.append((x,y,w,Y-y))
     if x+w>X+W:keep.append((X+W,y,x+w-X-W,h))
     if y+h>Y+H:keep.append((x,Y+H,w,y+h-Y-H))
    rects=[(x,y,w,h) for x,y,w,h in set(keep) if w>=45 and h>=45 and not any((a,b,c,d)!=(x,y,w,h) and a<=x and b<=y and a+c>=x+w and b+d>=y+h for a,b,c,d in keep)]
   return ans
  scale=4096/sum(g['w']*g['h'] for g in batch)**.5
  while not (answer:=pack(scale)):scale*=.987
  print('DENSITY',mat,scale,sum(w*h for g,x,y,w,h in answer)/4096**2)
  for g,x,y,w,h in answer:
   g['rect']=(x,y,w,h)
   g['uv']=np.stack(np.meshgrid((x+.5+g['u']*(w-1))/4096,(y+.5+g['v']*(h-1))/4096),axis=-1)
def cubic(P,ax,wrap,n=4):
 A=np.moveaxis(P,ax,0)
 a,b=A[:-1],A[1:]
 p=A[-2:-1] if wrap else (2*a[:1]-b[:1])
 q=A[1:2] if wrap else (2*b[-1:]-a[-1:])
 c=np.concatenate([p,a[:-1]]);d=np.concatenate([b[1:],q])
 R=[a]
 for i in range(1,n):
  t=i/n
  R.append(a+t*.5*(b-c+t*(2*c-5*a+4*b-d+t*(3*(a-b)+d-c))))
 r=np.stack(R,axis=1).reshape((-1,)+a.shape[1:])
 return np.moveaxis(np.concatenate([r,A[-1:]]),0,ax)
def differential(P,wrap,flip):
 v,u=np.gradient(P,axis=(0,1))
 if wrap:u[:,0]=u[:,-1]=(P[:,1]-P[:,-2])*.5
 n=unit(np.cross(u,v))*(-1 if flip else 1)
 return n,unit(u),unit(v)
def sculpt(G,n=4):
 for g in G:
  P=g['p']
  Q=cubic(cubic(P,0,False,n),1,g['wrap'],n)
  N,_,_=differential(Q,g['wrap'],g['flip'])
  v,u=np.mgrid[0:1:complex(len(Q)),0:1:complex(Q.shape[1])]
  x,y,z=Q.transpose(2,0,1);cos=np.cos;sin=np.sin
  name=g['name'];d=0
  if name=='pants':
   d=(1+.5*sin(13*u+22*v))*(1.6*sin(47*u+53*v+sin(v*33)*4)+.84*cos(72*u-74*v+cos(u*13)*4))+.5*sin(118*u+v*62)
  if name=='vest':d=1.3*cos(2*np.pi*u*15+.7*sin(v*55))+1.27*sin(v*48+1.2*cos(60*u))
  if name=='scarf':d=2.6*sin(u*27+v*25)+1.3*cos(u*41-v*47)
  if name=='wool':d=.86*cos(u*np.pi*2*59)+.38*cos(u*np.pi*2*118)
  if name=='portrait':d=(.47*sin(223*u+sin(v*26)*2)+.44*cos(u*306-v*11))*np.clip((1600-z)/44,0,1)
  if name=='skin':d=.45*cos(u*47+v*15)*sin(v*37-u*15)
  if name in ('boots','gusset','lid'):d=1.1*sin(u*43+v*14)*cos(u*8-v*26)
  Q+=N*(d*np.clip(23*np.minimum(v,1-v),0,1)*np.clip(18*np.minimum(u,1-u),0,1))[...,None]
  N,U,V=differential(Q,g['wrap'],g['flip'])
  mask=np.repeat(np.repeat(g['cut'],n,axis=0),n,axis=1)
  g.update(high=Q,normal=N,mask=mask)
