"""Unlit triangle scan converter for atlas bakes and the review camera."""
import numpy as np
def raster(xy,F,w,h,depth=None,backface=True):
 # sample at pixel centres
 face=np.full((h,w),-1,np.int32)
 bary=np.zeros((h,w,3),np.float32)
 zb=np.full((h,w),-1e7,np.float32)
 tri=xy if F is None else xy[F]
 lo=np.maximum(0,np.floor(tri.min(axis=1)).astype(int))
 hi=np.minimum([w,h],np.ceil(tri.max(axis=1)).astype(int))
 p=tri[:,0];u=tri[:,1]-p;v=tri[:,2]-p
 den=u[:,0]*v[:,1]-v[:,0]*u[:,1]
 ok=(hi>lo).all(1)&(abs(den)>1e-8)
 if not backface:ok&=den<0
 ux,uy=(np.stack((v[:,1],-v[:,0]))/np.where(ok,den,1))
 vx,vy=(np.stack((-u[:,1],u[:,0]))/np.where(ok,den,1))
 if depth is not None:
  # Batch fragments by triangle coverage, then reduce against the Z buffer.
  wh=hi-lo
  counts=np.where(ok,wh[:,0]*wh[:,1],0);end=np.cumsum(counts)
  offset=end-counts;zb=zb.astype(float)
  for start in range(0,int(end[-1]),320000):
   num=np.arange(start,min(int(end[-1]),start+320000))
   tri_id=np.searchsorted(end,num,side='right')
   q=num-offset[tri_id];row,col=np.divmod(q,wh[tri_id,0])
   x=lo[tri_id,0]+col;y=lo[tri_id,1]+row
   dx=x+.5-p[tri_id,0];dy=y+.5-p[tri_id,1]
   l=dx*ux[tri_id]+dy*uy[tri_id];m=dx*vx[tri_id]+dy*vy[tri_id]
   a=1-l-m
   inside=(a>=-1e-6)&(l>=-1e-6)&(m>=-1e-6)
   j=tri_id[inside];x=x[inside];y=y[inside]
   weights=np.stack([a[inside],l[inside],m[inside]],1)
   d=np.einsum('ij,ij->i',weights,depth[F[j]])
   np.maximum.at(zb,(y,x),d)
   near=d==zb[y,x];x=x[near];y=y[near]
   face[y,x]=j[near];bary[y,x]=weights[near]
  return face,bary,zb
 I=np.arange(max(w,h))+.5
 for j in np.where(ok)[0]:
  x,y=lo[j];r,b=hi[j];dx=I[x:r]-p[j,0];dy=I[y:b,None]-p[j,1]
  l=dx*ux[j]+dy*uy[j];m=dx*vx[j]+dy*vy[j];a=1-l-m
  inside=(l>=-1e-6)&(m>=-1e-6)&(a>=-1e-6)
  if inside.any():
   face[y:b,x:r][inside]=j
   t=bary[y:b,x:r]
   t[:,:,0][inside]=a[inside];t[:,:,1][inside]=l[inside];t[:,:,2][inside]=m[inside]
 return face,bary,zb
def sample(im,u,v):
 m,n=im.shape[:2]
 u=np.clip(u,0,n-1.001);v=np.clip(v,0,m-1.001)
 x=u.astype(int);y=v.astype(int)
 a=u-x;b=v-y
 if im.ndim==3:a=a[:,None];b=b[:,None]
 return ((1-a)*im[y,x]+a*im[y,x+1])*(1-b)+((1-a)*im[y+1,x]+a*im[y+1,x+1])*b
def capture(P,F,UV,atlas,w,h,scale,angle=0,pitch=0,center=(0,480,1050),sil=False,distance=None,matte=None):
 p=P-center
 t=np.deg2rad(angle);e=np.deg2rad(pitch)
 a=np.array([np.sin(t),np.cos(t),0]);b=np.array([np.cos(t),-np.sin(t),0])
 z=np.array([0,0,1]);c=a*np.cos(e)+z*np.sin(e)
 coords=p@np.stack([b,a*np.sin(e)-z*np.cos(e)],1)
 depth=p@c
 if distance is not None:
  inv=distance/(distance-depth)
  coords*=inv[:,None]
 xy=coords*scale+[w/2,h/2]
 f,bar,zb=raster(xy,F,w,h,depth)
 img=np.zeros((h,w,4),np.uint8);ok=f>=0
 if not sil:
  weights=bar[ok]
  if distance is not None:
   weights*=inv[F[f[ok]]];weights/=weights.sum(1)[:,None]
  u,v=np.einsum('ij,ijk->ik',weights,UV[f[ok]]).T
  img[ok,:3]=np.clip(sample(atlas,u-.5,v-.5),0,255).astype(np.uint8)
 img[ok,3]=255
 if matte is not None:
  fade=np.einsum('ij,ij->i',bar[ok],matte[F[f[ok]]])
  k=(fade>.44) if sil else np.clip((fade-.16)/.56,0.,1.)
  img[ok,3]=np.rint(k*255.).astype('uint8')
 return img
