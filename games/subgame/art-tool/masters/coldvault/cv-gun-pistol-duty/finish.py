"""UV transfer and high surface baking. UVs are in 4K image space, with V down."""
from shared import *
import bpy,studio
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from form import handspace
# 1 entry per group of continuous faces. Positions given in units of 4 texels.
layout={
'blue':(6,6,3.65),'tail':(688,6,7.35),'nose':(879,6,5.36),
'rear1':(688,193,7.5),'rear0':(688,257,5.85),'post1':(836,257,6.8),'post0':(875,257,5.7),
'frame-1':(6,312,3.19),'frame1':(6,621,3.19),
'light':(6,450,2.49,1),'bezel':(252,450,3.77),
'mag':(6,762,1.83),'under':(6,934,2.04),'deck':(6,992,.92),
'spine':(612,312,3.27),'strap':(612,404,3.19),'chin':(612,488,2.38),'guard':(612,552,2.95),
'barrel':(612,630,2.66),'rear':(941,493,3.35),'switch':(941,729,3.35),
'wellrim':(793,811,2.32),'heel':(612,811,2.72),'tunnel':(900,905,.88),'well':(612,905,1.33),'maglip':(769,905,2.02),'lining':(386,939,1.21,1),
}
small={'crown':4.92,'post':4.6,'round':3.25,'cut90':3.7,'cut123':3.7,'cut5':3.4,'cut9':3.4,'glass':6,'bow':2.16,'hook-1':3.1,'hook1':3.1,'wellend':1.31,'dark':1.6,'stop':1.52,'breech':2.02}
def norm(a):
 return a/np.maximum(1.e-15,np.linalg.norm(a,axis=-1,keepdims=True))
def dot(a,b):return np.einsum('...j,...j->...',a,b)
def basis(m,master):
 # Angle-weighted split normals. Bias to broad flats on machined pieces.
 p=m.verts[m.tris]
 A=np.roll(p,-1,1)-p;B=np.roll(p,1,1)-p
 raw=np.cross(A[:,0],B[:,0]);area=np.linalg.norm(raw,axis=-1);face=norm(raw)
 ang=np.arccos(dot(norm(A),norm(B)).clip(-1,1))
 fan=[[] for p in m.verts]
 for i,t in enumerate(m.tris):
  for j,k in enumerate(t):fan[k].append((i,j))
 smooth=np.zeros((len(p),3,3))
 for k,entries in enumerate(fan):
  i,j=np.array(entries).T
  f=face[i]
  w=ang[i,j]*np.minimum(1,area[i]*2)**.16
  smooth[i,j]=norm(((f@f.T>(.54 if master else .56))*w)@f)
 m.normal=smooth
 if master:return
 me=m.obj.data
 # Match the exported triangles, tangent basis and corner normals in Blender.
 me.clear_geometry();me.from_pydata(m.verts.tolist(),[],m.tris.tolist())
 if not me.uv_layers:me.uv_layers.new(name='Atlas')
 me.uv_layers[0].data.foreach_set('uv',(m.coords.reshape(-1,2)/4096*[1,-1]+[0,1]).astype('f').ravel())
 me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
 me.normals_split_custom_set(smooth.reshape(-1,3).tolist())
 me.update();me.calc_tangents()
 def attr(key,k):
  val=np.empty(len(me.loops)*k,dtype='f')
  me.loops.foreach_get(key,val)
  return val.reshape(-1,3,k)
 m.normal=attr('normal',3);m.tangent=attr('tangent',3);m.sign=attr('bitangent_sign',1)
 assert np.min(np.linalg.norm(m.tangent,axis=2))>.95
def prepare(master,vm,world):
 global labels
 parts=master+vm+world
 labels=list(layout)+list(small)
 occ=np.zeros((1024,1024),np.int16);occ[:4]=1;occ[-4:]=1;occ[:,:4]=1;occ[:,-4:]=1
 for m in parts:
  assert set(m.charts)<=set(labels)
  m.labels=np.array([labels.index(q) for q in m.charts])
 for i,tag in enumerate(labels):
  data=[(m,m.labels==i) for m in parts if i in m.labels]
  raw=np.concatenate([m.coords[sel] for m,sel in data]).reshape(-1,2)
  u,v,scale,*swap=layout.get(tag,(0,0,small.get(tag)))
  w,h=np.ceil(np.ptp(raw,axis=0)*scale).astype(int)
  if swap:w,h=h,w
  if tag in small:
   H,W=h+10,w+10
   sm=occ.cumsum(0).cumsum(1)
   y,x=np.where(sm[H:,W:]-sm[:-H,W:]-sm[H:,:-W]+sm[:-H,:-W]==0)
   if len(x)==0:raise RuntimeError(tag)
   u=x[0]+6;v=y[0]+6
   layout[tag]=(u,v,scale)
  if tag.startswith('frame'):
   occ[v:v+132,u:u+w]=1;occ[v:v+h,u+350:u+w]=1
  else:occ[v:v+h,u:u+w]=1
  for m,sel in data:
   a=m.coords[sel]-raw.min(0)
   if swap:a=a[:,:,::-1]
   m.coords[sel]=(a*scale+[u,v])*4.
   u0=m.coords[sel,1]-m.coords[sel,0];v0=m.coords[sel,2]-m.coords[sel,0]
   d=u0[:,0]*v0[:,1]-v0[:,0]*u0[:,1]
   if min(d)*max(d)<=0:print('flips!',m.name,tag,min(d),max(d),np.sum(d<0),np.sum(d>0))
 for m in parts:basis(m,m in master)
 print('UV layout',layout,flush=True)
def raster(m,i,org,size,high):
 # Evaluate corresponding points on the two meshes in their common parameterization.
 channels=6 if high else 7
 out=np.zeros((*size,channels),np.float32)
 valid=np.zeros(size,bool)
 attrs=np.concatenate((m.verts[m.tris],m.normal) if high else (m.normal,m.tangent,m.sign),axis=2).astype(np.float32)
 for k in np.flatnonzero(m.labels==i):
  uv=m.coords[k]-org-.5
  x,y=np.ceil(uv.min(0)).astype(int);X,Y=np.floor(uv.max(0)).astype(int)
  if x>X or y>Y:continue
  u,v=uv[1]-uv[0],uv[2]-uv[0];det=u[0]*v[1]-u[1]*v[0]
  a=np.arange(x,X+1)-uv[0,0];b=(np.arange(y,Y+1)-uv[0,1])[:,None]
  f=(a*v[1]-b*v[0])/det;g=(b*u[0]-a*u[1])/det
  h,w=np.where((f>=-1e-7)&(g>=-1e-7)&(f+g<=1.0000001))
  if not len(h):continue
  p,q,r=attrs[k]
  out[y+h,x+w]=p+f[h,w,None]*(q-p)+g[h,w,None]*(r-p)
  valid[y+h,x+w]=True
 return valid,out
def occlusion(P,N,mask,tree):
 # A stratified cosine-weighted hemisphere in the master mesh BVH.
 pitch=5
 a,b=np.where(mask[::pitch,::pitch])
 n=N[a*pitch,b*pitch];p=P[a*pitch,b*pitch]+n*.085
 u=norm(np.cross(n,np.roll(np.eye(3),1,0)[np.argmax(abs(n),axis=1)]))
 v=np.cross(n,u)
 ac=np.zeros(len(n),'f')
 samples=24
 hit=tree.ray_cast
 origin=[Vector(q) for q in p]
 for k in range(samples):
  rad=sqrt((k+.5)/samples);t=k*2.39996323
  d=n*sqrt(1-rad**2)+rad*(u*cos(t)+v*sin(t))
  ac+=np.fromiter((falloff(hit(o,Vector(j),16.)[3]) for o,j in zip(origin,d)),dtype='f',count=len(n))
 grid=np.zeros(mask[::pitch,::pitch].shape,np.float32)
 grid[a,b]=1-ac/samples
 for _ in range(2):
  empty=grid==0
  for ax in range(2):
   for step in [-1,1]:
    other=np.roll(grid,step,ax)
    m=empty&(other>0);grid[m]=other[m]
 grid[grid==0]=1
 for ax in range(2):
  f=np.arange(mask.shape[ax],dtype='f')/pitch
  j=f.astype(int);t=f-j
  if ax==0:t=t[:,None]
  grid=(np.take(grid,j,axis=ax)*(1-t)+np.take(grid,j+1,axis=ax,mode='clip')*t).astype('f')
 return grid
def falloff(d):return 0 if d is None else 1/(1+(d/6.5)**1.7)
def curvature(P,N,mask,scale):
 # Signed normal curvature at two radii, including across the milled recesses.
 C=np.zeros(mask.shape,'f')
 for step,w in ((max(1,round(.55*scale)),.74),(max(2,round(1.45*scale)),.38)):
  for ax in (0,1):
   p=np.roll(P,step,axis=ax)
   d=norm(P-p)
   f=np.clip(dot(N-np.roll(N,step,axis=ax),d),-1,1)*(mask&np.roll(mask,step,axis=ax))
   C+=(f+np.roll(f,-step,ax))*(w*.54)
 return C.clip(-1,1)
def bleed(raw,valid,steps):
 for _ in range(steps):
  for ax in [1,0]:
   filt=~valid
   for step in [-1,1]:
    sel=np.where(filt&np.roll(valid,step,axis=ax))
    other=list(sel);other[ax]=(other[ax]-step)%valid.shape[ax]
    raw[sel]=raw[tuple(other)]
    valid[sel]=True
def bake(master,vm):
 import atlas,time
 begin=time.time()
 atlas.load_brushes()
 positions=[];triangles=[]
 for m in master:
  triangles.extend((m.tris+len(positions)).tolist());positions.extend(m.verts.tolist())
 tree=BVHTree.FromPolygons(positions,triangles,all_triangles=True)
 output=np.zeros((4096,4096,9),np.uint8)
 output[:]=[39,43,48,128,128,255,255,154,27]
 mask=np.zeros((4096,4096),bool)
 for i,label in enumerate(labels):
  k=next(j for j,m in enumerate(master) if i in m.labels)
  m=master[k];l=vm[k]
  raw=np.concatenate([q.coords[q.labels==i] for q in (m,l)]).reshape(-1,2)
  org=np.floor(raw.min(0)).astype(int)-2
  size=(np.ceil(raw.max(0)).astype(int)+2-org)[::-1]
  va,hi=raster(m,i,org,size,True)
  vb,lo=raster(l,i,org,size,False)
  # A few silhouette texels exist only on one tessellation.
  P=hi[:,:,:3];N=norm(hi[:,:,3:])
  step=layout[label][2]*4
  C=curvature(P,N,va,step)
  if m.bone=='mag':
   # A seated magazine is occluded by the grip, which would incorrectly shadow
   # the extracted body throughout a reload. Bake that body in isolation.
   isolated=BVHTree.FromPolygons(m.verts.tolist(),m.tris.tolist(),all_triangles=True)
   AO=occlusion(P,N,va,isolated)
   if label=='mag':
    x,s,v=P.transpose(2,0,1)
    seam=v+.08*(s-162+.28*(121.6-v))/1.0224-121.6
    AO*=1-.38*np.exp(-(seam/1.7)**2)
  else:AO=occlusion(P,N,va,tree)
  plain=np.zeros((*size,6),'f')
  y,x=np.where(va)
  for j in range(0,len(y),220000):
   sel=y[j:j+220000],x[j:j+220000]
   plain[sel]=atlas.paint(label,P[sel],N[sel],AO[sel],C[sel],x[j:j+220000]+org[0],y[j:j+220000]+org[1])
  # Micro relief is authored as a full-resolution displacement field in millimetres.
  H=plain[:,:,5]
  h=H.copy()
  bleed(h,va.copy(),1)
  dh,dw=np.gradient(h)
  hxyz=norm(np.stack((-dw*step,dh*step,np.ones_like(dh)),axis=2))
  nl=norm(lo[:,:,:3]);tl=norm(lo[:,:,3:6]);bl=np.cross(nl,tl)*np.sign(lo[:,:,6:])
  projected=np.stack((dot(tl,N),dot(bl,N),dot(nl,N)),axis=2)
  projected[~vb]=[0,0,1]
  projected[:,:,2]=np.maximum(.28,projected[:,:,2])
  projected=norm(projected)
  # Reoriented normal mapping combines master normals and engraving.
  projected[:,:,2]+=1
  hxyz[:,:,:2]*=-1
  normals=norm(projected*dot(projected,hxyz)[:,:,None]/projected[:,:,2:]-hxyz)
  pixel=np.concatenate([plain[:,:,:3],(normals+1)*127.5,255*AO[:,:,None],plain[:,:,3:5]],axis=2)
  yy=y+org[1];xx=x+org[0]
  assert not mask[yy,xx].any()
  mask[yy,xx]=True
  output[yy,xx]=np.clip(pixel[y,x]+.5,0,255).astype('B')
  print(label,len(y),round(time.time()-begin,2),flush=True)
 print('used texels',np.sum(mask))
 bleed(output,mask,14)
 for k,name in enumerate(('coating','normal','orm')):
  studio.savepix('tmp/'+name+'.jpg',output[:,:,3*k:3*k+3])
 print('bake seconds',round(time.time()-begin,2),flush=True)
