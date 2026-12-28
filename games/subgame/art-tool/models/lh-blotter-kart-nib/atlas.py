import numpy as np, math,os
from mathutils import Vector
from mathutils.geometry import box_fit_2d
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def size(t):return cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
def norm(v):return np.linalg.norm(v,axis=-1)
def flatten(v,f):
 p,q,r=v[f].transpose(1,0,2)
 d=norm(q-p)
 x=((r-p)*(q-p)).sum(-1)/d
 y=norm(np.cross(q-p,r-p))/d
 # complex conformal residual per triangle
 m=np.zeros((len(f),len(v)),complex)
 j=np.arange(len(f))
 m[j,f[:,0]]=x-d+y*1j
 m[j,f[:,1]]=-x-y*1j
 m[j,f[:,2]]=d
 m/=np.sqrt(y*d)[:,None]
 a,b=np.unravel_index(np.argmax(norm(v[:,None,:]-v)),(len(v),len(v)))
 ii=np.setdiff1d(np.arange(len(v)),[a,b])
 u=np.zeros(len(v),complex)
 u[b]=1
 mat=m[:,ii]
 mm=mat.conj().T@mat
 u[ii]=np.linalg.solve(mm+np.eye(len(ii))*1e-10,-mat.conj().T@m[:,b])
 t=np.stack([u.real,u.imag],axis=1)
 for _ in range(45):
  for tri in f[size(t[f])<=0]:
   a,b,c=t[tri];e=np.array([c-b,a-c,b-a]);n=np.stack([-e[:,1],e[:,0]],-1)
   vtx=np.bincount(f.ravel())[tri];w=1/(vtx**3)
   t[tri]+=n*w[:,None]*(.012*norm(e).max()**2-cross(b-a,c-a))/((norm(e)**2*w).sum())
 uv=t[f]
 area=(y*norm(q-p)).sum()/2
 uv*=np.sqrt(area/(.5*np.abs(size(uv)).sum()))
 return uv,area
def weight(n):
 for key,w in [('face1',2.36),('face0',1.2),('bill',1.7),('chin',1.05),('bib',.88),('rump',.38),('foot',.39),('floor',.49),('underside',.265),('sill',.46),('fold',1.22),('flag',1.53),('tuft',1.22),('bung',1.36),('backwall',1.43),('coaming',.72),('well',.46),('rim',.9),('rail',.8),('pad',.96),('arm',1.13),('deck',1.17)]:
  if n.startswith(key):return w
 return 1
def island(P,F,idx,name):
 ids,f=np.unique(F[idx].flatten(),return_inverse=True)
 f=f.reshape(-1,3)
 u,area=flatten(P[ids],f)
 if name in armcharts:
  u=np.array([armcharts[name][i] for i in ids])[f]
  if size(u).sum()<0:u[...,0]*=-1
  assert (size(u)>0).all()
  u*=np.sqrt(area/(size(u).sum()*.5))
 ang=box_fit_2d([Vector(x) for x in u.reshape(-1,2)])
 c,s=math.cos(ang),math.sin(ang)
 u=u@np.array([[c,s],[-s,c]])
 if np.ptp(u[...,1])<np.ptp(u[...,0]):u=u[...,[1,0]]*[-1,1]
 u-=u.min((0,1))
 scale=weight(name)
 if np.min(size(u))<0:print('flipped',name,len(idx),np.where(size(u)<0)[0].tolist())
 return name,idx,u*scale,area*scale*scale
def unwrap(P,F,charts):
 if os.path.isfile('tmp/geom.npz') and os.path.isfile('tmp/uv.npy'):
  data=np.load('tmp/geom.npz')
  if all(np.array_equal(data[k],v) for k,v in zip(('P','F','charts'),(P,F,charts))):
   uv=np.load('tmp/uv.npy')
   if len(uv)==len(F):return uv
 islands=[]
 for name in sorted(set(charts)):
  idx=np.where(charts==name)[0]
  islands.append(island(P,F,idx,name))
 islands.sort(key=lambda x:-x[3])
 density=math.sqrt(1024**2*.68/sum(x[3] for x in islands))
 print('density',density)
 for name,idx,u,area in islands:print(name,*(u.max((0,1))*density).round().astype(int),round(area*density**2))
 uv=pack(islands,density,F)
 np.savez('tmp/geom.npz',P=P,F=F,charts=charts)
 return uv
def pixels(uv,width=1024,height=1024):
 # map texel centres to triangle index and barycentric coordinates
 index=np.full((height,width),-1,dtype=np.int32)
 coords=np.zeros((height,width,3),np.float32)
 overlaps=set()
 for i,t in enumerate(uv):
  x,y=np.maximum(t.min(0).astype(int),0);X,Y=np.minimum(t.max(0).astype(int)+1,[width,height])
  if x>=X or y>=Y:continue
  d=cross(t[1]-t[0],t[2]-t[0])
  b,c=t[1]-t[0],t[2]-t[0]
  xx=np.arange(x,X)+.5-t[0,0];yy=np.arange(y,Y)[:,None]+.5-t[0,1]
  v=(xx*c[1]-yy*c[0])/d;w=(yy*b[0]-xx*b[1])/d;u=1-v-w
  yy,xx=np.where((v>=0)&(w>=0)&(u>=0))
  hit=index[yy+y,xx+x]
  if (hit!=-1).any():overlaps.add((int(hit.max()),i))
  coords[yy+y,xx+x]=np.stack((u[yy,xx],v[yy,xx],w[yy,xx]),-1)
  index[yy+y,xx+x]=i
 return index,coords,overlaps
def pack(islands,density,F):
 # Raster nester. Dilate each island by a texel ring plus mip bleed.
 results=np.zeros((*F.shape,2))
 for attempt in range(7):
  board=np.zeros((512,512),np.float32)
  for ii,(name,idx,u,area) in enumerate(islands):
   p=(u*density+5.45)/2
   w,h=np.ceil(p.max((0,1))+2.725).astype(int)
   ids,_,_=pixels(p,w,h)
   mask=ids>=0
   # rasterize the perimeter, including small triangles
   edges=np.stack([p,np.roll(p,1,axis=1)],axis=2).reshape(-1,2,2)
   for e,f in edges:
    k=int(norm(e-f)*1.5)+2
    x,y=(e+(f-e)*np.linspace(0,1,k)[:,None]).astype(int).T
    mask[y,x]=True
   mask=mask|np.roll(mask,1,0)|np.roll(mask,-1,0)
   mask=mask|np.roll(mask,1,1)|np.roll(mask,-1,1)
   mask=mask|np.roll(mask,1,0)|np.roll(mask,-1,0)
   mask=mask|np.roll(mask,1,1)|np.roll(mask,-1,1)
   # minimum 8px even on straight borders
   sky=np.fft.rfft2(board)
   best=None
   if h>512 or w>512:break
   m=mask.astype(np.float32)
   t=p
   for turn in range(4):
    a,b=m.shape
    tests=np.fft.irfft2(sky*np.conj(np.fft.rfft2(m,s=board.shape,axes=(0,1))))[:513-a,:513-b]
    ok=tests<.2
    if ok.any():
     row=ok.any(1).argmax()
     col=ok[row].argmax()
     score=row+a+col*.045
     if best is None or best[0]>score:best=(score,row,col,m,t)
    t=np.stack([t[...,1],b-t[...,0]],axis=2)
    m=np.rot90(m)
   if best is None:break
   _,y,x,m,t=best
   a,b=m.shape;board[y:y+a,x:x+b]+=m
   results[idx]=2*(t+[x,y])
  else:
   print('fit',density,round(size(results).sum()/2/1024**2,3))
   index,coord,over=pixels(results)
   names={i:n for n,idx,u,ar in islands for i in idx}
   print('overlap',len(over),set((str(names[i]),str(names[j])) for i,j in over))
   np.save('tmp/uv.npy',results)
   return results
  print('retry',ii,name,density)
  density*=min(.977,math.sqrt(sum(row[3] for row in islands[:ii])/sum(row[3] for row in islands))*.99)
 raise ValueError('not packed')
def check(uv,charts):
 pt=[]
 for j,k in enumerate(sorted(set(charts))):
  p=uv[charts==k]
  edges=np.stack([p,np.roll(p,1,axis=1)],axis=2).reshape(-1,2,2)
  for e,f in edges:
   a=e+(f-e)*np.linspace(0,1,int(norm(e-f)*3)+2)[:,None]
   pt.extend((x,y,j) for x,y in a)
 groups={}
 best=1000
 for x,y,j in pt:
  k=int(x/12);l=int(y/12)
  groups.setdefault((k,l),{}).setdefault(j,[]).append((x,y))
 for (k,l),g in groups.items():
  for j,data in g.items():
   q=np.array([p for a in (k-1,k,k+1) for b in (l-1,l,l+1) for m,v in groups.get((a,b),{}).items() if m>j for p in v])
   if len(q):best=min(best,norm(np.array(data)[:,None]-q).min())
 print('minimum UV gap',best)
 return best
