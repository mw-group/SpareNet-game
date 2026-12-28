# Balance the joint blends against a set of sampled poses. Each degree of freedom
# transfers weight from a parent to its child, keeping the local weight sum fixed.
def balance():
 rig.data.pose_position='POSE'
 ad=rig.animation_data
 for tr in ad.nla_tracks:tr.mute=True
 mats=[]
 bn=[b.name for b in rig.pose.bones]
 for act in list(bpy.data.actions):
  ad.action=None
  for b in rig.pose.bones:b.matrix_basis=mathutils.Matrix.Identity(4)
  ad.action=act
  ad.action_slot=act.slots[0]
  for f in range(int(act.frame_range[0]),round(act.frame_range[1])+1,1):
   s.frame_set(f)
   mats.append([np.array(b.matrix@b.bone.matrix_local.inverted())[:3] for b in rig.pose.bones])
 rig.data.pose_position='REST'
 mats=np.array(mats,dtype='f')
 ad.action=None
 fixed=len(V)
 fields=collections.defaultdict(list)
 for i,d in enumerate(W):
  if len(d)==2:fields[tuple(d)].append(i)
 for i,d in enumerate(W):
  if len(d)>1:continue
  # extend elbow gradients one loop further on each side
  name=next(iter(d))
  for side in ['L','R']:
   a,b='arm'+side,'fore'+side
   if name not in (a,b):continue
   radius=(Vector(V[i])-rig.data.bones[b].head_local).length
   if radius<.125:fields[a,b].append(i)
 # work one joint at a time
 for (parent,child),flex in fields.items():
  st=set(flex)
  fcs=[i for k,i,*_ in F if st.intersection(i)]
  nbr=sorted(set(i for t in fcs for i in t)-st)
  ids=flex+nbr
  lookup={k:i for i,k in enumerate(ids)}
  faces=np.array([[lookup[k] for k in t] for t in fcs])
  edges=np.unique(np.sort(np.vstack((faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]])),axis=1),axis=0)
  p=np.array([V[k] for k in ids],'f')
  n=len(flex)
  a,b,c=faces.T
  d,e=edges.T
  def length(q):return np.sqrt(np.sum(q*q,axis=-1)+1e-17)
  area0=length(np.cross(p[b]-p[a],p[c]-p[a]))
  dist0=length(p[d]-p[e])
  points=np.column_stack((p,np.ones(len(ids),'f')))
  start=np.zeros((len(mats),len(ids),3),'f')
  delta=np.zeros_like(start)
  prior=np.array([W[i].get(child,0) for i in ids],'f')
  for t,i in enumerate(ids):
   for k,w in W[i].items():start[:,t]+=w*(mats[:,bn.index(k)]@points[t])
   if t<n: delta[:,t]=(mats[:,bn.index(child)]-mats[:,bn.index(parent)])@points[t]
  # limit the rapidly growing strain of extremely small triangles
  w=prior.copy();vel=0;decay=0
  for it in range(116):
   posed=start+delta*(w-prior)[None,:,None]
   ab=posed[:,b]-posed[:,a];ac=posed[:,c]-posed[:,a]
   cross=np.cross(ab,ac)
   cur=length(cross)
   rel=cur/area0
   t=np.maximum(rel-1.63,0)+np.minimum(rel-.64,0)*4
   pen=.025*(rel-1)+.45*t+np.minimum(rel-.33,0)*165+np.minimum(rel-.21,0)*2800
   g=cross*(pen/(cur*area0))[...,None]
   gb=np.cross(ac,g)
   gc=np.cross(g,ab)
   dv=posed[:,d]-posed[:,e]
   cur=length(dv);rel=cur/dist0
   pen=.15*(rel-1)+np.maximum(rel-1.45,0)*.88+np.minimum(rel-.94,0)*3
   gd=dv*(pen/(cur*dist0))[...,None]
   grad=np.zeros(len(ids))
   for jj,h in [(a,-gb-gc),(b,gb),(c,gc),(d,gd),(e,-gd)]:
    dr=(h*delta[:,jj]).sum((0,2))/len(mats)
    grad+=np.bincount(jj,weights=dr,minlength=len(ids))
   grad+=2.75*(w-prior)
   vel=.83*vel+.17*grad;decay=.95*decay+.05*grad**2
   w-=.018*(1-.94*it/116)*vel/np.sqrt(1e-7+decay)
   w=np.clip(w,np.maximum(0,prior-.265),np.minimum(1,prior+.265))
  for i,v in zip(flex,w): W[i]={parent:1-float(v),child:float(v)} if 0<v<1 else {parent if v<=0 else child:1}
balance()
