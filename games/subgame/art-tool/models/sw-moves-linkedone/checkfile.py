"""Proof against the GLB after encoding. Lengths in mm except where specified."""
from motions import np,m,motion,lengths,unit,v,bones
from mathutils.bvhtree import BVHTree
import json
def angle(a,b):
 return np.degrees(np.arccos(np.clip(np.sum(a*b,axis=1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)),-1,1)))
def step(t):
 return np.clip((np.asarray(t)-16.5)/9,0,1)[...,None]*v(0,-700,0)
def verify(orig,obj):
 from asset import matrix
 for key in orig.g:
  if key not in ['accessors','bufferViews','buffers','animations']:assert obj.g[key]==orig.g[key],key
 assert orig.g['accessors'][:7]==obj.g['accessors'][:7]
 assert orig.g['bufferViews'][:8]==obj.g['bufferViews'][:8]
 assert orig.bin[:220220]==obj.bin[:220220]
 assert set(obj.anim)==set(lengths) and len(obj.g['animations'])==7
 assert len(obj.F)==1200 and obj.jpeg==orig.jpeg and len(obj.ns)==20
 s0=orig.sample('lies',0)
 for n in ['clutch','hurt','open','die']:assert np.max(abs(s0-obj.sample(n,0)))<1e-6
 for n in ['clutch','hurt','fallen','rise']:assert np.max(abs(s0-obj.sample(n,lengths[n])))<1e-6
 for i,j in [('open','killed'),('killed','rise')]:assert np.max(abs(obj.sample(i,lengths[i])-obj.sample(j,0)))<1e-6
 edges=np.vstack([obj.F[:,[0,1]],obj.F[:,[1,2]],obj.F[:,[2,0]]])
 assert len(np.unique(edges,axis=0))==len(edges)
 assert len(np.unique(np.sort(edges,axis=1),axis=0))*2==len(edges)
 graph=[set() for _ in obj.idx]
 for i,j in edges:graph[i].add(j)
 seen={0};todo=[0]
 for i in todo:todo.extend(graph[i]-seen);seen.update(graph[i])
 assert len(seen)==len(obj.idx)==602
 order=np.linalg.norm(obj.pts[:,None,[0,2,1]]*[1000,-1000,1000]-m.V,axis=2).argmin(1)
 tags=m.tags[order];F=obj.F.tolist();sets=list(map(set,F))
 audit={};bad=[]
 for name,end in lengths.items():
  tt,rr,ll=obj.anim[name]
  assert tt[0]==0 and tt[-1]==end and set(range(int(end)+1))<=set(tt)
  assert np.allclose(rr[:2],rr[0]) and np.allclose(rr[-2:],rr[-1])
  assert np.array_equal(ll[1],ll[0]) and np.array_equal(ll[-2],ll[-1])
  assert np.array_equal(rr[1],rr[0]) and np.array_equal(rr[-2],rr[-1])
  times=np.unique(np.r_[np.arange(0,end+.01,.125),tt])
  vals=[obj.sample(name,t,True) for t in times]
  p,js,qs=zip(*vals);P=np.stack(p)
  j={k:np.array([w[k] for w in js]) for k in obj.ns}
  assert np.allclose(j['root'],0)
  locerr=max(np.max(np.abs(np.linalg.norm(j[k]-j[b],axis=1)-np.linalg.norm(head-bones[b][1]))) for k,(b,head,tail) in bones.items() if b not in (None,'root'))
  assert locerr<.005
  clashes=[]
  for t,pose in zip(times,P):
   tree=BVHTree.FromPolygons(pose.tolist(),F,all_triangles=True)
   hits=[(i,k) for i,k in tree.overlap(tree) if i<k and not sets[i]&sets[k]]
   if hits:
    pairs=set(tuple(sorted((str(tags[F[i][0]]),str(tags[F[k][0]])))) for i,k in hits)
    clashes.append((round(float(t),4),pairs,hits[0]))
  if clashes:print('COLLISIONS',name,len(clashes),clashes[:5]);bad.append(name)
  def bend(a,b,c):
   ang=np.concatenate([angle(j[b+k]-j[a+k],j[c+k]-j[b+k]) for k in 'LR'])
   return [float(ang.min()),float(ang.max())]
  eb=bend('arm','fore','hand')
  kn=bend('leg','shin','foot')
  # Signed flexion. Recover the skinning rotations in the original Blender
  # axes and put each knee and elbow in the frame of its upper link.
  Q=np.array(qs)
  rot=np.stack([matrix(Q[:,k]) for k in range(len(obj.ns))],1)
  for k,par in enumerate(obj.parent):
   if par>=0:rot[:,k]=rot[:,par]@rot[:,k]
  to_b=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
  rot=to_b@(rot@obj.inv[:,:3,:3])@to_b.T
  flex=[];pole=[]
  for side in 'LR':
   def local(n,p):return np.einsum('ti,tij->tj',p,rot[:,obj.ns.index(n+side)])
   k=local('leg',j['shin'+side]-j['leg'+side])
   s=local('leg',j['foot'+side]-j['shin'+side])
   flex.extend(np.degrees(np.arctan2(s[:,2],s[:,1])-np.arctan2(k[:,2],k[:,1])))
   e=local('arm',j['fore'+side]-j['arm'+side])
   f=local('arm',j['hand'+side]-j['fore'+side])
   normal=np.cross(bones['arm'+side][2]-bones['arm'+side][1],bones['fore'+side][2]-bones['fore'+side][1])
   pole.extend(np.cross(e,f)@unit(normal)/(453*465))
  if min(flex)<0 or min(pole)<=0:bad.append(name+' reversed joint')
  err=max(np.linalg.norm(P[times.searchsorted(t)]-m.deform(motion(name,t))[order],axis=1).max() for t in np.arange(0,end+.01))
  floor=P[:,:,2].min()
  # Local rotation increments between consecutive subframe samples
  q=np.array(qs);dq=np.abs((q[:-1]*q[1:]).sum(2))
  inc=2*np.degrees(np.arccos(np.clip(dq,0,1)))
  print(name,'sample count',len(times),'floor',round(floor,3),'eb',np.round(eb,1),'kn',np.round(kn,1),'delta',inc.max().round(2),'key error',round(err,4))
  audit[name]=dict(floor=float(floor),count=len(times),elbow=eb,knee=kn,clash=len(clashes),delta=float(inc.max()),error=float(err),gap=float(locerr),flex=float(min(flex)),pole=float(min(pole)))
  if floor< -15:bad.append(name)
  if name=='clutch':
   u=(times>=16.5)&(times<=25.5)
   legs=np.char.startswith(tags,'foot')
   arm=np.char.startswith(tags,'handR')
   warn=(times>=10.5)&(times<=21)
   V=P[warn]
   elbow=j['foreL'][warn]
   # check every sole vertex in world space during the driven interval
   feet=P[:,legs]+step(times)[:,None]
   pc=V[:,:,2][:,tags=='coat'].max(1)
   drifts=np.linalg.norm(V-V[:1],axis=2)
   a=audit[name]
   a.update(clearance=float(feet[u,:,2].min()),breast=[float(pc.min()),float(pc.max())],sway=float(drifts.max()),support=float(np.linalg.norm(elbow-elbow[:1],axis=1).max()))
   # Also inspect the approach and departure. A conservative contact band
   # includes an entire foot as soon as any vertex comes within 15 mm.
   a['slip']=[]
   for side in 'LR':
    path=feet[:,tags[legs]=='foot'+side]
    near=np.where(path[:,:,2].min(1)<=15)[0]
    spans=np.split(near,np.where(np.diff(near)>1)[0]+1)
    worst=max(np.linalg.norm(path[i]-path[i[0]],axis=2).max() for i in spans if len(i))
    a['slip'].append(float(worst))
   print('HOLD',a)
   fine=np.arange(0,57+.001,1/64)
   seq=[obj.sample('clutch',t,True) for t in fine]
   centre=np.stack([p[arm].mean(0) for p,j0,q in seq]);wrist=np.stack([j0['handR'] for p,j0,q in seq])
   a['hit']=centre[24*64].tolist()
   for k,path in [('palm',centre),('wrist',wrist),('local',centre-step(fine))]:
    track=path+step(fine);speed=np.linalg.norm(np.diff(track,axis=0),axis=1)*30*64/1000
    j0=np.argmax(speed);a[k]=[float((fine[j0]+1/128)/30),float(speed[j0])]
    print(k,a[k])
   assert max(a['slip'])<20 and a['clearance']>15
   assert .8<=a['palm'][0]<=.95 and .8<=a['wrist'][0]<=.95
   assert np.linalg.norm(centre[24*64]-[0,-1200,350])<.01
  if name=='killed':assert np.max(abs(P[times<=18]-P[0]))<1e-4
  if name=='hurt':
   a=audit[name];a['anchor']=float(np.linalg.norm(P[:,tags=='handR']-P[0,tags=='handR'],axis=2).max())
  if name=='fallen':assert np.max(abs(P[times<=21]-P[0]))<1e-4
  if name=='open':assert np.max(abs(P[times>=15]-P[-1]))<1e-4
  if name=='die':assert np.max(abs(P[times>=60]-P[-1]))<1e-4
 with open('tmp/metrics.json','w') as f:json.dump(audit,f,indent=1)
 print('FAILED TESTS',bad)
 assert not bad,bad
