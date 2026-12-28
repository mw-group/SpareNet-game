import numpy as np,collections, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def detect(pv,f,fl,labels,side,nb,errors=None):
 pts=pv.tolist()
 full=BVHTree.FromPolygons(pts,fl,all_triangles=True)
 cuts=collections.defaultdict(set)
 for a,b in full.overlap(full):
  if a>=b:continue
  ta=labels[a];tb=labels[b]
  if ta==tb or not set(fl[a]).isdisjoint(fl[b]):continue
  cuts[ta,tb].update(fl[a]);cuts[tb,ta].update(fl[b])
 if not cuts:return {}
 trees={k:BVHTree.FromPolygons(pts,side[k],all_triangles=True) for k in set(k[1] for k in cuts)}
 res={}
 for (a,b),ids in cuts.items():
  tr=trees[b];p=[];test=ids;seen=set()
  for k in range(5):
   more=set()
   for i in test:
    point=Vector(pts[i]);q,n,j,d=tr.find_nearest(point)
    if d<.001 or n.dot(point-q)>-.93*d or d>.092:continue
    if d>.010:
     direction=(q-point).normalized()
     Q,NN,JJ,D=full.ray_cast(point+direction*.0001,direction,d+.001)
     if D==None or D<d-.0005 or NN.dot(direction)<.70:continue
     Q,NN,JJ,D=full.ray_cast(point-direction*.0001,-direction)
     if D==None or NN.dot(direction)>0:continue
    if d>.08:continue
    if errors is not None:errors.append((a,b,d,i,side[b][j],tuple(n)))
    p.append((d,i,side[b][j],tuple(n)))
    more.update(nb[a][i])
   seen.update(test)
   test=more-seen
   if not test:break
  if p:res[a,b]=max(p)
 return res
def report(v,f,tag,weights,step):
 data=np.load('tmp/matrices.npz');m=data['M'];bn=list(data['bones']);names=data['names']
 js=np.zeros((len(v),4),int);wt=np.zeros_like(js,float)
 for i,d in enumerate(weights):
  for j,(key,value) in enumerate(d.items()):js[i,j]=bn.index(key);wt[i,j]=value
 labels=[('head' if n in ['face','back','hat','pom','mouth','corner0','corner-1'] else 'scarf' if n in ['scarf','flap','keeper'] else n.replace('thumb','arm')) for n in tag]
 fl=f.tolist()
 side={k:[fl[i] for i,lab in enumerate(labels) if lab==k] for k in set(labels)}
 nb={k:collections.defaultdict(set) for k in side}
 for k,faces in side.items():
  for li in faces:
   for i in li:nb[k][i].update(li)
 stats={}
 for idx,(an,fr) in enumerate(names):
  if int(fr)%step!=0:continue
  pv=np.einsum('ijkl,ij,il->ik',m[idx,js],wt,np.c_[v,np.ones(len(v))])
  res=detect(pv,f,fl,labels,side,nb)
  for (a,b),(d,i,opp,n) in res.items():
   key=a+' > '+b
   if key not in stats:stats[key]={}
   if stats[key].get(an,[-1])[0]<d:stats[key][an]=[d,int(fr),i,opp]
 json.dump(stats,open('tmp/depth.json','w'))
 for k,d in sorted(stats.items()):
  sort=sorted(d.items(),key=lambda i:-i[1][0])
  if sort[0][1][0]>.016:print(k,' '.join('%s %d/%d@%d'%(a,i,round(s*1000),vi) for a,(s,i,vi,opp) in sort[:4]))

# Sampled linear-skin fitting. Only change rest points and local influence blends,
# with a Laplacian penalty on displacements to maintain the sculpted outline.
def relax(v,f,tag,weights):
 data=np.load('tmp/matrices.npz');m=data['M'];bn=list(data['bones']);names=data['names']
 labels=[('head' if n in ['face','back','hat','pom','mouth','corner0','corner-1'] else 'scarf' if n in ['scarf','flap','keeper'] else n.replace('thumb','arm')) for n in tag]
 fl=f.tolist()
 side={k:[fl[i] for i,lab in enumerate(labels) if lab==k] for k in set(labels)}
 nb={k:collections.defaultdict(set) for k in side}
 near=collections.defaultdict(set);zones=collections.defaultdict(set)
 for k,faces in side.items():
  for li in faces:
   for i in li:nb[k][i].update(li);near[i].update(li);zones[i].add(k)
 n=len(v);src=[];dst=[]
 for i in range(n):
  for j in near[i]:src.append(i);dst.append(j)
 src=np.array(src);dst=np.array(dst);den=np.bincount(src)
 def blur(vals,count):
  for _ in range(count):
   out=np.array([np.bincount(src,weights=c[dst],minlength=n) for c in vals.T]).T
   vals=.30*vals+.70*out/den[:,None]
  return vals
 w0=np.zeros((n,len(bn)))
 allow=np.zeros_like(w0);free=np.ones((n,1))
 for i,d in enumerate(weights):
  for key,value in d.items():w0[i,bn.index(key)]=value;allow[i,bn.index(key)]=1
  x,y,z=v[i];region=sorted(zones[i])[0];suf='.L' if x>0 else '.R'
  if 'tongue' in zones[i] or 'head' in zones[i] or region.startswith('ear'):free[i]=0
  if region.startswith('leg'):extra=['leg1'+suf,'leg2'+suf,'foot'+suf,'hips']
  elif region.startswith('arm'):
   extra=['hand'+suf,'arm2'+suf,'arm1'+suf,'shoulder'+suf] if abs(x)>.315 else ['arm1'+suf,'shoulder'+suf,'arm2'+suf,'chest']
  elif region=='tail':extra=['tail1','tail2','tail3','hips']
  elif region=='scarf':extra=['chest','spine','neck','head']
  else:extra=['hips','spine','chest','neck']
  for b in extra:
   if np.count_nonzero(allow[i])>=4:break
   allow[i,bn.index(b)]=1
  if z<.022:free[i]=.26
  if len(zones[i])>1:free[i]*=.34
  if region=='scarf':free[i]*=.55
 js=np.argsort(-allow,axis=1)[:,:4];r=np.arange(n)[:,None]
 v0=v.copy();w=w0.copy()
 for iteration in range(20):
  wt=w[r,js]
  shifts=[];score=[]
  for idx,(an,fr) in enumerate(names):
   if (int(fr)-iteration)%5:continue
   pv=np.einsum('ijkl,ij,il->ik',m[idx,js],wt,np.c_[v,np.ones(n)])
   errors=[]
   detect(pv,f,fl,labels,side,nb,errors)
   for a,b,d,i,opp,normal in errors:
    if d<.012:continue
    if a==b or d>.075 or i in opp:continue
    if a.startswith('leg') and b in ('trunk','leg.L','leg.R') and d>.05:continue
    score.append(d)
    delta=(d-.009)*np.array(normal)
    for j in [i,*opp]:shifts.append((idx,j,*((1 if i==j else -.64)*delta)))
  if not shifts:break
  print('fit',iteration,len(score),round(sum(score),2))
  logs=np.array(shifts)
  t,i=logs[:,:2].astype(int).T;dv=logs[:,2:]
  mat=m[t[:,None],js[i]]
  J=np.einsum('nabc,na->nbc',mat[:,:,:,:3],wt[i])
  G=np.einsum('nabc,nc->nab',mat,np.c_[v[i],np.ones(len(i))])
  G-=G.mean(axis=1,keepdims=True)
  d=np.linalg.norm(dv,axis=1,keepdims=True)
  jac=np.einsum('nkl,nl->nk',G,dv/d)
  scale=1/(1+((jac/.205)**2).sum(1,keepdims=True))
  weights_move=jac*d*scale/.205**2
  pos_move=np.einsum('nkl,nk->nl',J,dv)*scale
  dd=np.zeros_like(v);dw=np.zeros_like(w)
  np.add.at(dd,i,pos_move*d)
  np.add.at(dw,(i[:,None],js[i]),weights_move*d)
  cnt=np.bincount(i,weights=d[:,0],minlength=n)[:,None]
  def smooth_update(du):
   v1=blur(du/(cnt+.022),4)
   return v1*.62+blur(du,6)/(.1+blur(cnt,6))*.38
  rest=blur((v-v0)*.987+smooth_update(dd)*.96,2)
  rest[v0[:,2]<.025,2]=0
  v=v0+np.clip(rest,-.022,.022)*free
  dw=blur((w-w0)*.987+1.16*smooth_update(dw),1)
  dw=dw*allow
  dw-=allow*(dw.sum(1,keepdims=True)/allow.sum(1,keepdims=True))
  dw=np.clip(dw,-.172,.172)*free
  w=np.maximum(0,w0+dw)
  w/=w.sum(1,keepdims=True)
 json.dump({i:[v[i].round(7).tolist(),{str(bn[j]):round(w[i,j],7) for j in js[i] if w[i,j]>.0001}] for i in range(n) if np.max(abs(v[i]-v0[i]))>.00005 or np.max(abs(w[i]-w0[i]))>.0005},open('tmp/relax.json','w'))
