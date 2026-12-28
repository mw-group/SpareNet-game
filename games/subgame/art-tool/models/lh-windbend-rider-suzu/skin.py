"""Balance the blend along the rings against triangle stretch in the source motion library."""
import numpy as np
from poses import pose,Glb
def balance(P,W,F):
 g=Glb('refs/rider-suzu.glb')
 frames=[]
 for a in g.j['animations']:
  sm=max(a['samplers'],key=lambda s:len(g.acc(s['input'])))
  times=g.acc(sm['input']).ravel()
  for tm in times:
   frames.append(pose(g,a['name'],tm))
 bones=list(frames[0])
 m=np.array([[p[bone] for bone in bones] for p in frames])[:,:,:3,:]
 # Only moving joints. Resolve each to a scalar on the segment between its two influences.
 pairs=[list(w) if len(w)==2 else list(w)*2 for w in W]
 choose=np.array([len(w)==2 for w in W])
 faces=np.array([f for n,f,u in F])
 faces=faces[choose[faces].any(1)]
 ids,ix=np.unique(faces,return_inverse=True);ix=ix.reshape(-1,3)
 pairs=[pairs[i] for i in ids]
 v=np.array(P)[ids];locked=~choose[ids]
 org=np.array([W[i][k] for i,(_,k) in zip(ids,pairs)])
 v4=np.column_stack([v,np.full(len(v),1000)])
 A,B=[np.einsum('abij,bj->abi',m[:,[bones.index(ab[i]) for ab in pairs]],v4) for i in [0,1]]
 D=B-A
 # remove equivalent poses and faces with rigid bindings
 sel=np.unique(np.round(D,1).reshape(len(D),-1),axis=0,return_index=True)[1]
 A=A[sel];D=D[sel]
 e=np.unique(np.sort(np.vstack((ix[:,[0,1]],ix[:,[1,2]],ix[:,[2,0]])),1),axis=0)
 p,q=e.T
 a,b,c=ix.T
 l0=np.linalg.norm(v[p]-v[q],axis=-1)
 ar=np.linalg.norm(np.cross(v[b]-v[a],v[c]-v[a]),axis=-1)
 neighbors=choose[ids[p]] & choose[ids[q]] & np.array([pairs[i]==pairs[j] for i,j in e])
 def dot(x,y):return np.sum(x*y,axis=-1)
 def grad(w,verbose):
  pt=A+w[None,:,None]*D
  ed=pt[:,q]-pt[:,p]
  mag=np.maximum(.0001,np.linalg.norm(ed,axis=-1))
  rel=mag/l0
  u=pt[:,b]-pt[:,a];v=pt[:,c]-pt[:,a]
  no=np.cross(u,v);area=np.maximum(.00001,np.linalg.norm(no,axis=-1))
  size=area/ar
  if verbose:print('strain',np.round([rel.min(),rel.max(),size.min(),size.max()],4),sum(size.min(0)<.19),'changes',np.max(np.abs(w-org)))
  # Envelope gradients for stretch and compression. Small preservation term on the initial artist weights.
  def envelope(x,minimum,maximum):
   mn=x.min(axis=0);mx=x.max(axis=0)
   small=np.exp((mn-x)*24)
   big=np.exp((x-mx)*14)
   return small/(.03+small.sum(0))*np.minimum(mn-minimum,0)+big/(.08+big.sum(0))*np.maximum(mx-maximum,0)*.114
  ge=ed*(envelope(rel,.53,1.64)/mag/l0)[:,:,None]
  gn=no*(envelope(size,.39,2.5)/area/ar)[:,:,None]
  gu=np.cross(v,gn);gv=np.cross(gn,u)
  res=.54*(w-org)
  for col,t in [(p,-ge),(q,ge),(a,-gu-gv),(b,gu),(c,gv)]:
   np.add.at(res,col,dot(t,D[:,col]).sum(0))
  dp=(w[q]-w[p])-(org[q]-org[p])
  we=neighbors*np.minimum(3.2,(60/l0)**2)
  np.add.at(res,p,-we*dp*.059)
  np.add.at(res,q,we*dp*.059)
  res[locked]=0
  return res
 w=org.copy();m=0;s=0
 for i in range(94):
  gr=grad(w,i in (0,93))
  m=.81*m+.19*gr;s=.95*s+.05*gr*gr
  w-=.014*(1-i/97)**.68*m/(np.sqrt(s)+.0001)
  w=np.clip(w,np.maximum(.008,org-.22),np.minimum(.992,org+.22))
 for i,(a,b),val in zip(ids,pairs,w):
  if a!=b:W[i]={a:1-val,b:val}
