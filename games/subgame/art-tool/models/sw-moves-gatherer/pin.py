"""Subdivide only the end guide's translation. Local linear movement relative
to a rapidly rotating chain would otherwise drag the fixed point in an arc.
"""
from asset import *
def at(a,T,t):
 j=np.searchsorted(T,t,side='right').clip(1,len(T)-1)
 b=((t-T[j-1])/(T[j]-T[j-1]))[:,None]
 l,r=a[j-1],a[j]
 if a.shape[1]==4:
  theta=np.arccos((norm(l)*norm(r)).sum(1).clip(-1,1))[:,None]
  w=lambda x:x*np.sinc(x*theta/np.pi)/np.sinc(theta/np.pi)
  return l*w(1-b)+r*w(b)
 return mix(l,r,b)
def pin(track,times):
 T=np.array(times);x=G@np.r_[anchor,1];tip=original.iv[N('bundle3')]@x
 chain=[];n='bundle3'
 while n:
  chain.append(n);n=bones[n][0]
 def solve(t):
  w=np.broadcast_to(np.eye(4),(len(t),4,4))
  for n in reversed(chain):
   l,q,s=[at(a,T,t) for a in track[n]]
   local=mat(l,q,s)
   if n=='bundle3':
    actual=w@local@tip
    return l+(w[:,:3,:3].transpose(0,2,1)@(x-actual)[:,:3,None]).squeeze(2)
   w=w@local
 ts=T
 for iteration in range(8):
  locs=solve(ts);mid=(ts[:-1]+ts[1:])*.5
  err=np.linalg.norm(solve(mid)-.5*(locs[:-1]+locs[1:]),axis=1)
  add=mid[err>.0013]
  if not len(add):break
  ts=np.sort(np.r_[ts,add])
 return ts,solve(ts)
