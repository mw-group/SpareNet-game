# Small broad corrections using the gradients of signed gaps in difficult poses.
def solve():
 original=xyz.copy()
 parts={'trunk':['vest','tail'],'scarf':['scarf','tab','underside'],'face':['face','nape']}
 for s in ['.L','.R']:
  parts['hand'+s]=['paw'+s,'thumb'+s]+['digit%d'%i+s for i in range(3)]
  parts['leg'+s]=['foot'+s]
 surfaces={k:tr[np.isin(zone,v)] for k,v in parts.items()}
 pi0={k:np.unique(t) for k,t in surfaces.items()}
 def project(key,f,tests):
  P=posed(key,f)
  M=poses[key][f]
  out=[]
  for a,b in tests:
   t=surfaces[b]
   tree=BVHTree.FromPolygons(P,t,all_triangles=True)
   other=BVHTree.FromPolygons(P,surfaces[a],all_triangles=True)
   ins=[]
   for j in pi0[a]:
    p=P[j];q,n,idx,dd=tree.find_nearest(p,.094)
    if dd is None or dd<.009 or (np.array(q)-p)@n<dd*.966:continue
    if other.ray_cast(p+.0001*np.array(n),n,dd)[0] is not None:continue
    hit=tree.ray_cast(p,n,dd+.001)
    if hit[0] is None or hit[1].dot(n)<.52:continue
    if np.min(np.linalg.norm(original[t[idx]]-original[j],axis=1))<.045:continue
    ins.append((dd,j,t[idx],np.array(n)))
   if ins:
    out.extend(sorted(ins,reverse=True,key=lambda x:x[0])[:8])
  return out
 tests=[
 ('sad-2',[48,49,50,54,64],[('hand.R','face'),('hand.R','scarf'),('scarf','hand.R'),('face','hand.R')]),
 ('glad',[17,20,29,32],[('hand.R','face'),('hand.L','face'),('scarf','hand.R'),('hand.R','scarf')]),
 ('glad-2',[41,45],[('hand.R','face'),('hand.R','scarf')]),
 ('idle',[51,35],[('hand.R','face'),('hand.L','hand.R')]),
 ('sad',[22],[('hand.R','leg.R')]),
 ('dizzy',[14,17,20,22,43,50],[('leg.R','leg.L'),('leg.L','leg.R'),('leg.L','trunk'),('leg.R','trunk')]),
 ('knead',[6,7,9,10],[('hand.R','leg.R'),('hand.L','leg.L')]),
 ('dodge',[8,9,10],[('leg.R','hand.R'),('leg.L','hand.L'),('leg.R','trunk'),('leg.L','trunk')]),
 ('throw',[13,21],[('hand.R','trunk')])]
 # use smoothly tapered neighbourhoods so that the round forms are preserved
 scale=np.select([mark('paw'),mark('foot'),mark('skull')],[.082,.086,.082],.097)
 influence=np.select([mark('paw'),mark('foot'),mark('scarf'),mark('torso'),mark('skull')],[1,.64,.58,.26,.28],0.)
 influence*=np.where(mark('skull'),ease(.092,.22,np.abs(original[:,0])),1.)
 response=wt>1e-4
 origwt=wt.copy()
 from mathutils.kdtree import KDTree
 kd=KDTree(len(xyz))
 for j,p in enumerate(original):kd.insert(p,j)
 kd.balance()
 mirror=np.array([kd.find(p*[-1,1,1])[1] for p in original])
 flip=np.array([-1,1,1])
 for step in range(17):
  val=np.zeros((len(xyz),4));dwt=np.zeros_like(wt)
  worst=0
  for key,frames,checks in tests:
   for f in frames:
    M=poses[key][f]
    for dd,j,tri,nn in project(key,f,checks):
     worst=max(worst,dd)
     for i,n in [(j,nn),(tri[0],-nn)]:
      r=np.linalg.norm(original-original[i],axis=1)/scale[i]
      sel=np.where((r<2.1)&(influence>0))[0]
      k=np.exp(-r[sel]**2)*(.02+dd)*influence[i]
      need=min(.017,(dd-.007)*.53)
      dp=wt[i]@M[:,:3,:3].reshape(-1,9)
      grad=n@dp.reshape(3,3)
      val[sel,:3]+=k[:,None]*grad*need
      val[sel,3]+=k
      if tags[i].startswith('foot'):
       H=(M@np.r_[xyz[i],1])[:,:3]@n
       H=H-(wt[i]@H)
       dwt[sel]+=k[:,None]*np.clip(H,-.35,.35)*need*24
  sym=mark('paw foot torso')
  val[sym]+=val[mirror[sym]]*[-1,1,1,1]
  den=.019+val[:,3:]
  shift=val[:,:3]/den*influence[:,None]
  shift[:,2]*=ease(.018,.093,original[:,2])
  relax(shift,np.ones(len(xyz))*.6,3)
  for sg in [-1,1]:
   pawsel=mark('paw')&(sg*X>0)
   fac=ease(274,364,U[pawsel])
   shift[pawsel]=shift[pawsel]*(1-.59*fac[:,None])+.59*fac[:,None]*shift[pawsel&(U>354)].mean(0)
  shift[sym]=.5*(shift[sym]+shift[mirror[sym]]*flip)
  shift[mark('skull')]*=ease(.115,.193,abs(original[mark('skull'),0]))[:,None]
  shift[mouth]=0
  xyz[:]=original+.984*(xyz-original)+shift
  dw=dwt*.12/den*response*mark('foot')[:,None]
  relax(dw,mark('foot')*.5,2)
  wt[:]=np.maximum(0,origwt+(wt-origwt)*.95+dw*response)
  wt[:]/=wt.sum(1,keepdims=True)
  if step%2==0:print('solve',step,round(worst,4),'delta',np.linalg.norm(xyz-original,axis=1).max())
 limit()
unfitted=xyz.copy()
if 'reuse' not in args:
 solve()
 np.savez('tmp/corrected.npz',xyz=xyz,w=wt)
elif 'reuse' in args:
 with np.load('tmp/corrected.npz') as d:xyz[:]=d['xyz'];wt[:]=d['w']
def finish_fit():
 global xyz
 # Preserve the rounded mittens and heels by damping local offsets
 off=xyz-unfitted
 for s in [-1,1]:
  A=mark('paw')&(X*s>0)
  sideward=ease(232,355,U)*A
  off[:,0]+=s*sideward*.005
  off[:,1]+=sideward*(.058-off[:,1])*.18
  off[:,2]*=(1-sideward*.20)
  feet=mark('foot')&(X*s>0)
  off[feet]*=[.75,.94,.53]
  off[:,0]+=s*feet*(.004*ease(164,96,Z)-.005*ease(79,26,Z)*ease(138,57,U))
 xyz[:]=unfitted+off
 a=ease(0,-256,Y)*ease(146,32,U)*mark('skull')
 xyz[:,1]-=a*.019*np.exp(-((Z-770)/21)**2)
 xyz[:,2]-=a*.004*np.exp(-((Z-769)/21)**2)
 xyz[:,2]-=mark('torso')*.008*ease(230,160,Z)*ease(180,53,U)
 xyz[:,2]+=mark('torso')*.006*ease(245,172,Z)*ease(75,160,U)
 xyz[:,0]+=np.sign(X)*mark('paw')*.004*ease(215,270,U)
finish_fit()
