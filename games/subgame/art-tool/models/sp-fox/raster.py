"""Barycentric raster & high resolution flat sampler used to inspect skin deformation."""
import numpy as np
def fragments(t,w,h):
 # yield face, weights, x y
 a=t.min(1).clip([0,0],[w-1,h-1]).astype(int)
 size=t.max(1).clip([0,0],[w-1,h-1]).astype(int)-a+1
 count=size.prod(1)
 for i in range(0,len(t),450):
  l=count[i:i+450]
  ix=np.repeat(np.arange(i,i+len(l)),l)
  r=np.arange(len(ix))-np.repeat(l.cumsum()-l,l)
  x,y=a[ix].T
  x+=r%size[ix,0];y+=r//size[ix,0]
  p,q,b=t.transpose(1,0,2)
  e,f=(q-p).T;g,k=(b-p).T
  det=e*k-f*g
  inv=1/np.where(abs(det)<1e-10,1,det)
  x0=x+.5-p[ix,0]; y0=y+.5-p[ix,1]
  u=(x0*k[ix]-y0*g[ix])*inv[ix]
  v=(y0*e[ix]-x0*f[ix])*inv[ix]
  z=1-u-v
  ok=(z>=-1e-7)&(u>=-1e-7)&(v>=-1e-7)&(abs(det[ix])>1e-10)
  yield ix[ok],np.stack([z[ok],u[ok],v[ok]],1),x[ok],y[ok]
def interp(arr,i,wt):
 return np.einsum('ij,ij...->i...',wt,arr[i])
def normals(v,f):
 a,b,c=v[f].transpose(1,0,2)
 n=np.cross(b-a,c-a)
 n/=np.maximum(1e-15,np.linalg.norm(n,axis=1,keepdims=True))
 no=np.zeros_like(v)
 for s in range(3):
  p=v[f[:,s]]
  u=v[f[:,s-1]]-p
  wr=np.cross(n,u)
  r=v[f[:,(s+1)%3]]-p
  w=np.abs(np.arctan2((wr*r).sum(1),(u*r).sum(1)))
  np.add.at(no,f[:,s],n*w[:,None])
 return no/np.maximum(1e-12,np.linalg.norm(no,axis=1,keepdims=True))
def draw(p,f,uv,texture,w,h,angle=0,el=0,scale=None,center=None,tint=None):
 from PIL import Image
 ang=np.deg2rad(angle); el=np.deg2rad(el)
 c,s=np.cos(ang),np.sin(ang)
 right=np.array([c,s,0]);fb=np.array([s,-c,0]);up=np.array([0,0,1])
 eye=fb*np.cos(el)+up*np.sin(el)
 basis=np.array([right,np.cross(right,eye),eye])
 pos=p@basis.T
 if scale is None:scale=.934*min(w/np.ptp(pos[:,0]),h/np.ptp(pos[:,1]))
 pos[:,:2]=[w/2,h/2]+scale*(pos[:,:2]-((pos.max(0)+pos.min(0))[:2]*.5 if center is None else center))
 tri=pos[f]
 ok=np.einsum('ij,j->i',np.cross((p[f[:,1]]-p[f[:,0]]),(p[f[:,2]]-p[f[:,0]])),eye)>0
 if texture is None:shade=normals(p,f)[f]@np.array([-.35,-.52,.78])
 z=np.full((h,w),-1e8)
 rgb=np.zeros((h,w,4),np.uint8)
 for i,b,x,y in fragments(tri[ok,:,:2],w,h):
  i=np.where(ok)[0][i]
  dep=interp(tri[:,:,2],i,b)
  np.maximum.at(z,(y,x),dep)
  keep=dep==z[y,x];x=x[keep];y=y[keep];b=b[keep];i=i[keep]
  if texture is None:
   col=(interp(shade,i,b)[:,None]*.37+.66)*np.array([245,160,92])
  else:
   s,t=(interp(uv,i,b)-.5).T
   k=s.astype(int);l=t.astype(int)
   u=(s-k)[:,None];v=(t-l)[:,None]
   col=(texture[l,k]*(1-u)+texture[l,k+1]*u)*(1-v)+(texture[l+1,k]*(1-u)+texture[l+1,k+1]*u)*v
   if tint is not None: col*=tint[i]
  rgb[y,x,:3]=np.clip(col,0,255);rgb[y,x,3]=255
 return Image.fromarray(rgb)
