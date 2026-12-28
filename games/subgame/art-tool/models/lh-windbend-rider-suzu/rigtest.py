import form as f
from poses import *
from collections import Counter
f.person();f.bike()
from skin import balance
balance(f.P,f.W,f.F)
fa=f.F;v=np.array(f.P)
N=next(i for i,(n,r,u) in enumerate(fa) if n=='tank')
g=Glb('refs/rider-suzu.glb')
ix=np.array([r for n,r,u in fa]);t=v[ix]
edges=np.linalg.norm(t-np.roll(t,1,axis=1),axis=2)
areas=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)
for nm in f.C.keys():
 u=np.array([u for n,r,u in fa if n==nm])
 area=np.linalg.det((u[:,1:]-u[:,:1]))
 if abs(area.sum())<abs(area).sum()*.998 and not nm.startswith(('root','throat','radiat')): print('uv flipped',nm,len(u),area.min(),area.max(),np.where(area<0)[0][:15].tolist())
for a in g.j['animations']:
 sm=max(a['samplers'],key=lambda s:len(g.acc(s['input'])))
 poses=g.acc(sm['input']).ravel()
 amin=[];rat=[];vr=[]
 for time in poses:
  p=pose(g,a['name'],time)
  out=np.zeros_like(v)
  for bn,T in p.items():
   w=np.array([d.get(bn,0) for d in f.W])
   out+=w[:,None]*(v@T[:3,:3].T+1000*T[:3,3])
  t=out[ix][:N]
  r=np.linalg.norm(t-np.roll(t,1,axis=1),axis=2)/edges[:N]
  ratio=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/areas[:N]
  amin.append(ratio);rat.append(r);vr.append(out)
 am=np.min(amin,axis=0);vmin=np.min(rat,axis=(0,2));vmax=np.max(rat,axis=(0,2))
 q=np.argmin(am)
 print(a['name'],len(poses),'area',round(am[q],3),fa[q][0],'edge min',round(vmin.min(),3),'max',round(vmax.max(),3),fa[np.argmax(vmax)][0],Counter(fa[i][0] for i in np.where(am<.2)[0]))
 for i in np.where(am<.11)[0][:3]:print(fa[i][0],np.round(v[ix[i]]).astype(int).tolist())
