"""UV correspondence bake between the dense and playable patches. No ray cage inside
the sight, bore or recessed channel. The visibility pass samples the assembled high."""
import numpy as np,bpy,math,os,time,sys
from mathutils.bvhtree import BVHTree
def unit(x):return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def dot(x,y):return np.einsum('ij,ij->i',x,y)
D=4096
def raster(p):
 uv=p.uv*D-.5
 result=np.full((D,D),-1,'i')
 for j,t in enumerate(uv):
  x0,y0=np.ceil(t.min(0)).astype(int);x1,y1=np.floor(t.max(0)).astype(int)
  if x1<x0 or y1<y0:continue
  x=np.arange(x0,x1+1,dtype=float)[None,:];y=np.arange(y0,y1+1,dtype=float)[:,None]
  a,b=t[1:]-t[0]
  d=a[0]*b[1]-a[1]*b[0]
  f=((x-t[0,0])*b[1]-(y-t[0,1])*b[0])/d
  g=((y-t[0,1])*a[0]-(x-t[0,0])*a[1])/d
  result[y0:y1+1,x0:x1+1][(f>=-1e-8)&(g>=-1e-8)&(f+g<=1.00000001)]=j
 return result

def weights(p,idx,x,y):
 a,b,c=(p.uv[idx]*D-.5).transpose(1,2,0)
 u,v=b-a;w,t=c-a
 d=u*t-v*w
 f=((x-a[0])*t-(y-a[1])*w)/d
 g=((y-a[1])*u-(x-a[0])*v)/d
 return np.stack([1-f-g,f,g],axis=1)
def interp(a,b):return np.einsum('ij,ijk->ik',a,b)
def ambient(p,idx,tree,rng):
 # Cosine-weighted, short-range visibility, reconstructed on the chart.
 occ=np.zeros((D//4,D//4),'f')
 y,x=np.nonzero(idx[2::4,2::4]>=0)
 sel=idx[4*y+2,4*x+2]
 P=interp(weights(p,sel,4*x+2,4*y+2),p.pos[p.tri[sel]])
 N=p.nor[sel];orig=(P+N*.095).tolist()
 s=0
 samples=22
 for j in range(samples):
  ray=unit(N+unit(rng.standard_normal(N.shape)))
  L=np.fromiter((tree.ray_cast(pt,d,49.)[3] or 49. for pt,d in zip(orig,ray.tolist())),dtype='f',count=len(sel))
  s+=(1-L/49.)**2
 occ[y,x]=s/samples
 g=np.zeros_like(occ);g[y,x]=1
 for a in [0,1,0,1]:
  for q in [g,occ]:q[:]=q+.61*(np.roll(q,-1,a)+np.roll(q,1,a))
 return occ/np.maximum(g,1.e-5)
def interp4(src,x,y):
 l=(x-2)//4;r=(y-2)//4
 u=((x-2)%4)*.25;v=((y-2)%4)*.25
 return (src[r,l]*(1-u)+src[r,l+1]*u)*(1-v)+(src[r+1,l]*(1-u)+src[r+1,l+1]*u)*v
def curvature(p):
 # signed dihedral angle per edge, weighted for local edge spacing
 T=p.tri;P=p.pos[T]
 normals=unit(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]))
 edges={}
 for i,f in enumerate(T):
  for j in range(3):edges.setdefault(tuple(sorted((f[j-1],f[j-2]))),[]).append((i,j))
 e=np.array(list(edges.values()))
 (i,a),(j,b)=e.transpose(1,2,0)
 angles=np.arccos(np.clip(dot(normals[i],normals[j]),-1,1))
 angle=angles*np.sign(dot(P[i,a]-P[j,b],normals[j])*-1)
 # point opposite an outward corner lies behind the adjacent face
 h=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)[:,None]/np.maximum(1.e-8,np.linalg.norm(P-np.roll(P,1,axis=1),axis=2)[:,[2,0,1]])
 bend=np.zeros_like(h)
 a0=angle*(1+.72/np.maximum(.13,np.minimum(h[i,a],h[j,b])))
 bend[i,a]=bend[j,b]=np.clip(a0,-1,1)
 return h,bend
def fields(p,q,tree,rng):
 low=raster(q);hi=raster(p)
 # fill uncovered tips of the coarser silhouette with their actual normals
 print('samples',p.name,(low>=0).sum(),'missing',((low>=0)&(hi<0)).sum(),flush=True)
 h,k=curvature(p)
 ao=ambient(p,hi,tree,rng)
 y,x=np.nonzero(low>=0)
 for a in range(0,len(x),170000):
  X=x[a:a+170000];Y=y[a:a+170000];l=low[Y,X];i=hi[Y,X];miss=i<0
  w=weights(q,l,X,Y)
  N=unit(interp(w,q.cn[l]))
  tangent=interp(w,q.tan[l]);T=unit(tangent[:,:3]);B=unit(np.cross(N,T))*np.sign(tangent[:,3:])
  v=weights(p,i,X,Y)
  v[miss]=1/3
  Q=p.pos[p.tri[i]]
  P=interp(v,Q)
  H=unit(interp(v,p.cn[i]))
  P[miss]=interp(w[miss],q.pos[q.tri[l[miss]]])
  H[miss]=N[miss]
  fall=np.exp(-np.maximum(0,v*h[i])/.78)
  C=k[i]*fall
  C[miss]=0
  sharp=np.maximum(0,C.max(1));valley=np.maximum(0,-C.min(1))
  normal=np.c_[dot(T,H),dot(B,H),np.clip(dot(N,H),.42,1)]
  normal=unit(normal)
  # Limit projection error where sampling crosses a hard edge.
  normal[:,:2]*=(.84-.52*np.clip((.76-normal[:,2])*4,0,1))[:,None]
  occ=interp4(ao,X,Y)
  yield X,Y,P.astype('f'),sharp.astype('f'),valley.astype('f'),occ.astype('f'),q.labels[l],normal
def calculate(sculpt,game):
 verts=[];tris=[]
 for p in sculpt:
  tris.extend(p.tri+len(verts));verts.extend(p.verts)
 tree=BVHTree.FromPolygons(verts,tris,all_triangles=True)
 rng=np.random.default_rng(792)
 for p,q in zip(sculpt,game):
  start=time.time()
  with open('tmp/'+p.name+'.baked','wb') as f:
   for X,Y,P,E,C,A,labels,N in fields(p,q,tree,rng):
    values=np.column_stack([X,Y,P,E,C,A,N,[list(q.tiles).index(j) for j in labels]]).astype('f')
    np.save(f,values)
   np.save(f,np.empty((0,12),'f'))
  print('baked',p.name,round(time.time()-start,1),flush=True)

def paintmaps(game):
 from paint import surface,loadpaint
 from studio import image
 loadpaint()
 tex=np.zeros((D,D,3),'uint8');tex[:]=[31,34,40]
 orm=np.zeros_like(tex);orm[:]=[255,125,125]
 normal=np.zeros((D,D,3),'f');normal[:,:,2]=1.
 bump=np.zeros((D,D),'f')
 mask=np.zeros_like(bump,bool)
 for q in game:
  start=time.time();names=np.array(list(q.tiles))
  with open('tmp/'+q.name+'.baked','rb') as f:
   while True:
    a=np.load(f)
    if not len(a):break
    x,y=a[:,:2].astype(int).T
    col,properties,height=surface(q.name,a[:,2:5],*a[:,5:8].T,names[a[:,11].astype(int)])
    tex[y,x]=np.clip(col+.5,0,255)
    orm[y,x]=np.clip(properties*255+.5,0,255)
    normal[y,x]=a[:,8:11]
    bump[y,x]=height
    assert not np.any(mask[y,x])
    mask[y,x]=True
  print('painted',q.name,round(time.time()-start,2),flush=True)
 print('coverage',mask.sum()/D**2)
 for i in (0,1):
  f=np.roll(bump,1,i);b=np.roll(bump,-1,i)
  val=(f-b)*.5*np.roll(mask,1,i)*np.roll(mask,-1,i)
  normal[:,:,1-i]+=np.clip(val,-.68,.68)
 tan=np.clip(unit(normal)*127.5+128,0,255).astype('uint8')
 del normal,bump
 # 11 px bleed in the 22 px gutter
 for j in range(11):
  filled=mask.copy()
  for u,v in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(-1,-1),(1,-1)]:
   src=np.roll(mask,(v,u),(0,1))&~filled
   y,x=np.nonzero(src)
   for c in [tex,tan,orm]:c[y,x]=c[(y-v)%D,(x-u)%D]
   filled|=src
  mask=filled
 for name,c in zip(['Indigo','Relief','Response'],[tex,tan,orm]):
  img=image('tmp/'+name+'.jpg',c,'JPEG')
  bpy.data.images.remove(img)
