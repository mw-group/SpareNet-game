"""Iterative pose-space fitting of the rest cage and local bone blends.

Keep one weight vector per vertex across every clip. For contacts between
separate regions, project a world-space depenetration onto local offsets and
joint influences, then diffuse the corrections along mesh edges.
"""
from rig import *
from sculpt import V,F,W,tags
from measure import measure,caps
def refine(step=1,nrounds=10):
 clipnames=[];poses=[]
 for a in ref['animations']:
  mat=skin(a['name'])[::step]
  clipnames.extend([a['name']]*len(mat));poses.extend(mat)
 M=np.array(poses)
 count=len(V)
 # Keep original joint support. Permit a nearby additional joint on rigid loops.
 vis=[set() for _ in V]
 for t,name in zip(F,tags):
  for i in t:vis[i].add(name.split('.')[0])
 j=np.zeros((count,4),int)
 ws=np.zeros_like(j,float)
 for i,(a,w) in enumerate(zip(vis,W)):
  side='.L' if V[i,0]>0 else '.R'
  choices={'leg':['leg2'+side,'leg1'+side,'foot'+side,'hips'],'arm':['arm2'+side,'arm1'+side,'hand'+side,'shoulder'+side],'thumb':['hand'+side,'arm2'+side],'brush':['tail2','tail1','hips'],'ear':['ear1'+side,'head'],'coat':['spine','hips','chest']}
  extra=[k for h in sorted(a) for k in choices.get(h,[]) if k not in w]
  ids=list(w)+list(dict.fromkeys(extra))
  for t,key in enumerate(ids[:4]):
   j[i,t]=names.index(key);ws[i,t]=w.get(key,0)
  if len(ids)<4:j[i,len(ids):]=j[i,0]
 # approximate relative motion of each bone from the reference skinned position
 P0=V.copy();D0=ws.copy()
 bones=M[::6,j,:3,:]
 vectors=np.einsum('fvjab,vb->fvja',bones,np.c_[V,np.full(count,1000.)])
 delta=vectors-np.einsum('fvja,vj->fva',vectors,ws)[:,:,None]
 scale=np.sqrt(np.mean(np.sum(delta**2,axis=3),axis=0)+75**2)
 for k in range(1,4):scale[j[:,k]==j[:,0],k]=1e8
 scale[:,0]=1e8
 limit=np.ones(count)*22
 for i,a in enumerate(vis):
  if 'brush' in a:limit[i]=24
  if a&{'mask','nape','mouth','ear','scarf','keeper','puff','neckline'}:limit[i]=2 if abs(V[i,0])<218 else 6
  if 'leg' in a:limit[i]=16
  if 'thumb' in a:limit[i]=18
 a=F[:,[0,1,2,1,2,0]].ravel();b=F[:,[1,2,0,0,1,2]].ravel()
 deg=np.bincount(a,minlength=count)
 def smooth(q,iters=3):
  for _ in range(iters):
   tmp=np.zeros_like(q);np.add.at(tmp,a,q[b]);q=.44*q+.56*tmp/deg[:,None]
  return q
 def update():
  for i in range(count):
   W[i]={names[k]:x for k,x in zip(j[i],ws[i]) if x>0}
 for rnd in range(nrounds):
  records=[]
  for frame,m in enumerate(M):
   if rnd>1 and clipnames[frame] not in ('sad','walk','run','knead','dizzy','glad','glad-2','sad-2','idle','carry-run','up','dodge'):continue
   p=np.einsum('vjab,vj,vb->va',m[j,:3,:],ws,np.c_[V,np.full(count,1000.)],optimize=True)
   hits=measure(p)
   for d,key,i,fi,src,dst in hits:
    if d<9:continue
    t,cp,n=caps[dst]
    if fi>=n:continue
    tri=t[fi]
    # Closest-point barycentrics on the opposing facet
    r,s,g=p[tri];e=s-r;h=g-r;f=p[i]-r
    A=e@e;B=e@h;C=h@h;D=e@f;E=h@f
    det=max(.001,A*C-B*B)
    u,v=(C*D-B*E)/det,(A*E-B*D)/det
    weights=np.maximum(0,[1-u-v,u,v]);weights/=sum(weights)
    normal=weights@p[tri]-p[i];normal/=np.linalg.norm(normal)
    records.append((frame,[i]+tri,[1,*(-weights)],normal,d-5))
  print('Fit pass',rnd,len(records),'contacts',flush=True)
  if not records:break
  frame,ids,bary,dirs,depth=(np.asarray(item) for item in zip(*records))
  local=M[frame[:,None,None],j[ids],:3,:]
  pos=np.c_[V,np.full(count,1000.)][ids]
  dd=np.einsum('etjab,etb,ea->etj',local,pos,dirs)
  # The first weight tracks the remaining mass, not a free parameter.
  wgrad=(dd-dd[:,:,:1])/scale[ids]
  vgrad=np.einsum('etjab,etj,ea->etb',local[...,:3],ws[ids],dirs)
  init=np.c_[V,ws*scale]
  update0=np.c_[P0,D0*scale]-init
  G=np.concatenate([vgrad,wgrad],2)*bary[:,:,None]
  G[:,:,2]*=smoothstep((V[ids,2]+10)/36)
  for trial in range(16 if rnd<4 else 10):
   x=np.c_[V,ws*scale]-init
   gap=depth-(G*x[ids]).sum((1,2))
   err=np.maximum(gap,0)
   dep=err/np.maximum((G*G).sum((1,2)),.65)
   amount=dep*(1+err/13)**2
   num=np.zeros_like(x);den=np.zeros((len(x),1))
   np.add.at(num,ids,(amount[:,None,None]*G))
   np.add.at(den[:,0],ids,(abs(bary)*((1+err/13)**2)[:,None]*(err>0)[:,None]))
   direction=smooth(num,4 if rnd<2 else 2)/(smooth(den,4 if rnd<2 else 2)+.42)
   raw=x-update0+direction*.55
   total=(.53*raw+.47*smooth(raw,1))*.987
   if rnd>=4:
    vec=x+direction*.57
    # local touch-up, diffuse a small fraction so previous corrections remain in place
    raw=x-update0+direction*.44
    total=raw+.48*(smooth(raw,1)-raw)
    total[:,3:]=.993*total[:,3:]
   dv=total[:,:3]
   dv*=np.minimum(1,(limit+min(3,max(0,rnd-3))*.8)/np.maximum(np.linalg.norm(dv,axis=1),.0001))[:,None]
   dv[:,2]*=smoothstep(P0[:,2]/18)
   V[:]=P0+dv
   dw=np.clip(total[:,3:]/scale,-.172,.172)
   ws[:,1:]=np.maximum(0,D0[:,1:]+dw[:,1:])
   ws[scale>1.e6]=0; ws[ws<.00025]=0
   ws[:,1:]/=np.maximum(1,ws[:,1:].sum(1)/.952)[:,None]
   ws[:,0]=1-ws[:,1:].sum(1)
  update()
 # Filter out isolated spikes to keep the rounded control cage.
 offset=smooth(V-P0,2)
 offset[:,2]*=smoothstep(P0[:,2]/18)
 V[:]=P0+offset
 np.savez('tmp/fit.npz',V=V,J=j,Q=ws,F=F)
def smoothstep(x):
 t=x.clip(0,1);return t*t*(3-2*t)

def polish(rounds=5):
 # A final constrained correction near the closest hand, toe and muzzle passes
 frames=[]
 for anim in ref['animations']:
  name=anim['name']
  m=skin(name)
  if name in ('walk','run','knead','sad-2','glad-2','dizzy','sad','idle','glad'):
   frames.extend(m)
 M=np.stack(frames)
 P=V.copy()
 d=np.zeros((len(V),4));ids=np.zeros_like(d,int)
 for i,w in enumerate(W):
  for k,(n,v) in enumerate(sorted(w.items(),key=lambda e:-e[1])):
   d[i,k]=v;ids[i,k]=names.index(n)
 q=d.copy()
 ip=F[:,[0,1,2,1,2,0]].ravel();op=F[:,[1,2,0,0,1,2]].ravel()
 def blur(v,steps):
  for _ in range(steps):
   w=np.zeros_like(v);np.add.at(w,ip,v[op])
   v=.36*v+.64*w/np.bincount(ip,minlength=len(v))[:,None]
  return v
 for it in range(rounds):
  force=np.zeros_like(V);weight=np.zeros_like(d)
  den=np.zeros((len(V),1))
  pts=np.c_[V,np.full(len(V),1000.)]
  count=0
  for m in M:
   p=np.einsum('vjab,vj,vb->va',m[ids,:3,:],q,pts,optimize=True)
   for dist,pair,i,fi,src,dst in measure(p):
    if dist<13:continue
    t,cp,n=caps[dst]
    if fi>=n:continue
    tri=t[fi]
    r,s,g=p[tri];e=s-r;h=g-r;f=p[i]-r
    A=e@e;B=e@h;C=h@h;D=e@f;E=h@f
    det=max(.001,A*C-B*B)
    u,v=(C*D-B*E)/det,(A*E-B*D)/det
    wt=np.maximum(0,[1-u-v,u,v]);wt/=sum(wt)
    grad=wt@p[tri]-p[i];grad/=np.linalg.norm(grad)
    count+=1
    pressure=(dist-12)**1.65
    move=(dist-11)*.67
    for l,k in zip([i]+tri,[1,*(-wt)]):
     if abs(k)<.04:continue
     loc=m[ids[l],:3,:]
     w=abs(k)*pressure
     amt=np.sign(k)*w*move
     off=grad@(np.einsum('jab,j->ab',loc,q[l])[:,:3])
     force[l]+=amt*off
     den[l]+=w
     delta=(loc@pts[l])@grad
     delta-=delta[0];delta[d[l]==0]=0
     weight[l]+=amt*delta/(170**2+delta@delta)
  print('Polish',it,count,flush=True)
  if not count:break
  correction=blur(force,3)/(blur(den,3)+.25)
  change=blur(weight,2)/(blur(den,2)+1)
  offset=blur(V-P+correction*.84,1)
  limit=np.where(P[:,2]>700,4.8,9)
  offset*=np.minimum(1,limit/np.maximum(np.linalg.norm(offset,axis=1),1.e-7))[:,None]
  offset[:,2]=np.maximum(-P[:,2],offset[:,2])
  offset[:,2]*=smoothstep((P[:,2]+5)/21)
  V[:]=P+offset
  q[:,1:]=np.where(d[:,1:]>0,np.maximum(0,d[:,1:]+np.clip((q-d+change)[:,1:],-.048,.048)),0.)
  q[:,1:]/=np.maximum(1,q[:,1:].sum(1)/.87)[:,None]
  q[:,0]=1-q[:,1:].sum(1)
  for i in range(len(V)):W[i]={names[k]:v for k,v in zip(ids[i],q[i]) if v>0}
  np.savez('tmp/fine%d.npz'%it,V=V,J=ids,Q=q,F=F)
def finish(base):
 # Restore thumb web thickness after the hand clearance solve.
 l=np.unique(F[tags=='thumb.L'])
 r=np.unique(F[tags=='thumb.R'])
 delta=V-base
 for idx in (l,r):
  center=delta[idx].mean(axis=0)
  V[idx]-=(delta[idx]-center)*(.60 if idx is l else .29)
 V[r]+=[-5,2,-5]
 # ease the bridge into the nose
 ii=np.unique(F[np.isin(tags,['mask','mouth'])])
 x,y,z=V[ii].T
 V[ii,1]+=7*np.exp(-((z-861)/72)**2-(x/100)**2)*smoothstep((-y-231)/84)
 V[l]+=np.array([4.,-1.,1.])

def settle():
 # Small constrained skinning corrections at the last contact samples.
 # Freeze the sculpted webbing and preserve existing joint support.
 poses=np.concatenate([skin(n) for n in ('walk','run','knead','sad-2','sad','glad-2','dizzy','glad')])
 d=np.zeros((len(V),4));j=np.zeros_like(d,int)
 for i,w in enumerate(W):
  for k,(n,v) in enumerate(sorted(w.items(),key=lambda pair:-pair[1])):
   d[i,k]=v;j[i,k]=names.index(n)
 q=d.copy()
 p0=V.copy()
 fixed=np.unique(F[np.isin(tags,['thumb.L','thumb.R'])])
 for rnd in range(6):
  pos=np.c_[V,np.full(len(V),1000.)]
  demands=[]
  for m in poses:
   p=np.einsum('vjab,vj,vb->va',m[j,:3,:],q,pos,optimize=True)
   for dist,pair,i,fi,src,dst in measure(p):
    if dist<15:continue
    t,cp,n=caps[dst]
    if fi>=n:continue
    tri=t[fi];r,s,g=p[tri];e=s-r;h=g-r;f=p[i]-r
    A=e@e;B=e@h;C=h@h;D=e@f;E=h@f
    det=max(.001,A*C-B*B)
    u,v=(C*D-B*E)/det,(A*E-B*D)/det
    wt=np.maximum(0,[1-u-v,u,v]);wt/=sum(wt)
    grad=wt@p[tri]-p[i];grad/=np.linalg.norm(grad)
    terms=[]
    for l,k in zip([i]+tri,[1,*(-wt)]):
     if abs(k)<.025:continue
     loc=m[j[l],:3,:]
     offset=(grad@(q[l]@loc.reshape(4,-1)).reshape(3,4)[:,:3])*k
     if p0[l,2]<16:offset[2]=0
     if l in fixed:offset[:]=0
     gradw=(loc@pos[l])@grad
     gradw-=gradw[0];gradw[d[l]==0]=0
     gradw*=k/90
     terms.append((l,offset,gradw))
    demands.append((dist-13,terms))
  print('Contact adjustment',rnd,len(demands),flush=True)
  if not demands:break
  v0=V.copy();q0=q.copy()
  for _ in range(5):
   for req,terms in demands:
    err=req-sum(a@(V[i]-v0[i])+90*b@(q[i]-q0[i]) for i,a,b in terms)
    if err<=0:continue
    step=.65*err/(.4+sum(a@a+b@b for i,a,b in terms))
    for i,a,b in terms:
     V[i]=p0[i]+np.clip(V[i]-p0[i]+step*a,-2.75,2.75)
     q[i,1:]=np.maximum(0,d[i,1:]+np.clip(q[i,1:]-d[i,1:]+step*b[1:]/90,-.031,.031))
     q[i,1:]/=max(1,q[i,1:].sum()/.93)
     q[i,0]=1-q[i,1:].sum()
 for i in range(len(V)):W[i]={names[k]:v for k,v in zip(j[i],q[i]) if v>0}
 np.savez('tmp/settled.npz',V=V,J=j,Q=q,F=F)

def sleeve():
 from sculpt import armRings,midpoints
 # Keep the cuff rounded as it swings over the shoulder. Reduce twisting
 # from the chest and shorten the transition from upper to lower arm.
 for side,rings in armRings.items():
  gains=np.zeros(len(V));offset=np.zeros_like(V)
  existing=np.zeros((len(V),len(names)))
  target=existing.copy()
  for i,w in enumerate(W):
   for key,wt in w.items():existing[i,names.index(key)]=wt
  for j,row in enumerate(rings):
   idx=[i for i in row if i is not None]
   av=existing[idx].mean(0)
   g=[.36,.63,.84,.86,.81,.55,.38,.36,.32,.27,.16][j]
   arm1,arm2,sh,ch=[names.index(k+side) for k in ['arm1','arm2','shoulder']]+[names.index('chest')]
   if j<6:
    ret=[.72,.66,.53,.49,.5,.6][j]
    av[arm1 if j<3 else arm2]+=(1-ret)*(av[ch]+av[sh])
    av[sh]*=ret;av[ch]*=ret
   c=V[idx].mean(0)
   for i in idx:
    gains[i]=g
    target[i]=av
    r=V[i]-c
    offset[i]=r*[.04,.10,.155,.20,.18,.11,.08,.07,.06,.045,.01][j]
  for (i,j),k in midpoints.items():
   gains[k]=(gains[i]+gains[j])/2
   target[k]=.5*(target[i]+target[j])
   offset[k]=.5*(offset[i]+offset[j])
  for i in np.flatnonzero(gains):
   w=existing[i]*(1-gains[i])+target[i]*gains[i]
   ix=np.argsort(-w)[:4]
   W[i]={names[j]:w[j]/sum(w[ix]) for j in ix if w[j]>0}
   V[i]+=offset[i]
