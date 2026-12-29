import pickle
pickle.dump((hi,lo),open('tmp/body.pkl','wb'))
def charts(lo):
 islands=[];uv=[]; chartids=[]
 for idx,(number,label,group,wt,v,f,n,mi) in enumerate(lo):
  tri=v[f];normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
  ln=np.linalg.norm(normal,axis=1)
  normal/=np.maximum(ln[:,None],1e-10)
  axis=np.argmax(np.abs(normal),axis=1)
  side=axis*2+(normal[np.arange(len(f)),axis]<0).astype(int)
  # bleed major patches around the first bevel, keep projections injective
  adj=[[] for _ in f]; edges={}
  for i,(a,b,c) in enumerate(f):
   for q,r in [(a,b),(b,c),(c,a)]:
    j=edges.get((r,q))
    if j is not None:adj[i].append(j);adj[j].append(i)
    edges[q,r]=i
  basis=np.repeat(np.eye(3),2,axis=0)*np.tile([[1],[-1]],(3,1));score=normal@basis.T
  seen=np.zeros(len(f),bool)
  uv.append(np.zeros((len(f),3,2),'f'));chartids.append(np.zeros(len(f),'i'))
  for i in np.argsort(-ln):
   if seen[i]:continue
   ax=side[i];seen[i]=1;queue=[i]
   for j in queue:
    for k in adj[j]:
     if not seen[k] and (side[k]==ax or score[k,ax]>.60):
      seen[k]=1;queue.append(k)
   p=tri[queue];cn=p.mean(axis=(0,1))
   A=ax//2;pr=p[:,:,[ (A+1)%3,(A+2)%3 ]].copy()
   if ax%2:pr[:,:,0]*=-1
   # give screen-facing metal, exposed belt, and optics first claim on the atlas
   density=2.85
   if label in ['rear','lid','charger','receiver','pivot','links-1','links-2','tray']:
    density=7.6 if ax in [1,3,4] else 3.45
    if label in ('lid','rear'):density=7.7 if ax!=5 else 3.9
   elif label=='fore-end':density=7.65 if ax==4 else 5.25 if ax==1 else 2.9
   elif label=='carry':density=5.6
   elif label in ('stock','grip','bin'):density=2.95 if ax in [1,3,4] else 2.25
   elif label=='front':density=4.5
   if number==50 and ax==4:density=7.65
   if np.ptp(p,axis=(0,1)).max()<5:density*=.92
   pr-=pr.min(axis=(0,1));pr*=density
   size=pr.max(axis=(0,1))
   if size[1]>size[0]:
    pr=pr[:,:,[1,0]];pr[:,:,1]=size[0]-pr[:,:,1];size=size[::-1]
   chartids[idx][queue]=len(islands)
   islands.append((size,idx,queue,pr))
 return islands,uv,chartids
def pack(islands,uv):
 sizes=np.array([i[0] for i in islands])
 # sorted strip packing with first-fit return to short unfilled shelves
 def place(fac):
  wh=np.ceil(sizes*fac).astype(int)+18
  order=np.lexsort((-wh[:,0],-wh[:,1]))
  loc=np.zeros_like(wh);shelves=[];height=0
  for i in order:
   w,h=wh[i]
   if w>4096:return 1e5,loc
   for row in shelves:
    if row[0]+w<=4096:break
   else:
    row=[0,height];shelves.append(row);height+=h
   loc[i]=row;row[0]+=w
  return height,loc
 a=.1;b=2
 for _ in range(16):
  m=(a+b)*.5
  if place(m)[0]<=4096:a=m
  else:b=m
 h,loc=place(a)
 print('uv',len(islands),a,h,'hero density',a*7.6)
 for xy,(_,idx,q,pr) in zip(loc,islands):uv[idx][q]=(pr*a+xy+9)/4096
 return uv
isls,uv,chartids=charts(lo);pack(isls,uv)
import pickle
pickle.dump((lo,uv),open('tmp/low.pkl','wb'))
def world(lo,uv,factor):
 clean();selected=[]
 for row,tex in zip(lo,uv):
  num,c,group,w,v,f,n,m=row
  if c.startswith('links') and len(f)<130:continue
  if c=='carry' and len(f)==124:continue
  if len(f)<100 and num not in [2,15,28,30,35,38,76,78,83,84,85,87,88,141,145,198] and c not in ('bipod','trigger','front','rear','grip','charger'):continue
  me=bpy.data.meshes.new('lod');me.from_pydata(v.tolist(),[],f.tolist())
  for p in me.polygons:p.use_smooth=True
  me.uv_layers.new().data.foreach_set('uv',tex.reshape(-1))
  ob=link(me,c);mod=ob.modifiers.new('collapse','DECIMATE')
  ratio={'links-1':.145,'links-2':.145,'fore-end':.32,'stock':.20,'receiver':.24,'carry':.105,'brake':.23,'rear':.18,'lid':.23,'bin':.28,'front':.28,'grip':.18,'trigger':.23}.get(c,.19)
  mod.ratio=min(1,max(14/len(f),ratio*factor))
  mod.use_collapse_triangulate=True
  selected.append((ob,c))
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 out=[];counts=collections.Counter()
 for ob,c in selected:
  me=ob.evaluated_get(dg).data
  f=np.array([p.vertices[:] for p in me.polygons],dtype='i')
  v=np.array([p.co[:] for p in me.vertices],dtype='f');n=np.array([a.vector[:] for a in me.corner_normals],dtype='f').reshape(-1,3,3)
  u=np.array([a.uv[:] for a in me.uv_layers.active.data],dtype='f').reshape(-1,3,2)
  # sharpen remaining edge breaks and shade the radii
  tri=v[f];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);sz=np.linalg.norm(fn,axis=1)
  fn/=np.maximum(1.e-9,sz[:,None])
  near=[[] for a in v]
  for k,vs in enumerate(f):
   for a in vs:near[a].append(k)
  for k,vs in enumerate(f):
   for j,a in enumerate(vs):
    nbr=near[a];nn=fn[nbr];wt=(nn@fn[k]>.56)*np.sqrt(sz[nbr]);nn=wt@nn
    n[k,j]=nn/max(1.e-9,np.linalg.norm(nn))
  out.append((c,v,f,n,u));counts[c]+=len(f)
 print(len(out),sum(counts.values()),counts)
 return sum(counts.values()),out
fac=1.
for _ in range(6):
 size,wr=world(lo,uv,fac)
 if 6780<=size<=7000:break
 fac*=6890/size
pickle.dump(wr,open('tmp/world.pkl','wb'))
# high-res cage input and low, in matching design space
def bakefiles(hi,lo,uv):
 have={a[0] for a in lo}
 with open('tmp/high.bin','wb') as h:
  for num,c,b,w,v,f,n,m in hi:
   tri=v[f];fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);fn/=np.maximum(1e-9,np.linalg.norm(fn,axis=1,keepdims=True))
   # high curvature based on dihedral angles around each point
   near=np.zeros_like(v);cv=np.zeros(len(v))
   for x in range(3):np.add.at(near,f[:,x],fn)
   near/=np.maximum(1e-8,np.linalg.norm(near,axis=1,keepdims=True))
   for x in range(3):
    y=(x+1)%3;d=tri[:,x]-tri[:,y]
    cur=((near[f[:,x]]-near[f[:,y]])*d).sum(1)/np.maximum(.12,(d*d).sum(1))
    np.maximum.at(cv,f[:,x],cur);np.maximum.at(cv,f[:,y],cur)
   np.column_stack((tri.reshape(-1,9),n.reshape(-1,9),cv[f],m,np.full(len(f),num if num in have else -1))).astype('f').tofile(h)
 with open('tmp/low.bin','wb') as h:
  for (num,c,b,w,v,f,n,m),u in zip(lo,uv):
   np.column_stack((v[f].reshape(-1,9),n.reshape(-1,9),u.reshape(-1,6),m,np.full(len(f),num))).astype('f').tofile(h)
bakefiles(hi,lo,uv)
