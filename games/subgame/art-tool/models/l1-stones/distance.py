"""Orthographic texture reduction to the common small distance tiles."""
import numpy as np
from inspect_ref import read
from PIL import Image,ImageFilter
from trims import R
import paint
def render(name,tex,W,H,axes=(0,2,1),direction=-1,base=None):
 v,t,st,*_=read('out/'+name+'.glb');a=v[:,axes];a[:,2]*=direction
 if base!=None:a[:,1]=np.maximum(base,a[:,1])
 a[:,:2]=(a[:,:2]-a[:,:2].min(0))/np.ptp(a[:,:2],axis=0)*[W,H];a[:,1]=H-a[:,1]
 q=np.zeros((H,W,3),np.float32);z=np.full((H,W),-1e6)
 for f in t:
  p,r,s=a[f];r=r-p;s=s-p;d=r[0]*s[1]-r[1]*s[0]
  if abs(d)<1e-5:continue
  l,b=np.maximum(0,a[f,:2].min(0).astype(int));h,k=np.minimum((W,H),np.ceil(a[f,:2].max(0)).astype(int))
  if l>=h or b>=k:continue
  y,x=np.mgrid[b:k,l:h]+.5;y-=p[1];x-=p[0]
  i=(x*s[1]-y*s[0])/d;j=(y*r[0]-x*r[1])/d
  depth=p[2]+r[2]*i+s[2]*j
  mask=(i>=0)&(j>=0)&(i+j<=1)&(depth>z[b:k,l:h])
  if not mask.any():continue
  z[b:k,l:h][mask]=depth[mask]
  ij=np.array([1-i[mask]-j[mask],i[mask],j[mask]]).T
  uv=(ij@st[f]*len(tex)).astype(int)
  q[b:k,l:h][mask]=tex[uv[:,1],uv[:,0]]
 # extend boundary colours for mip levels
 for i in range(65):
  mask=q[:,:,0]==0
  if not mask.any():break
  for axis,shift in [(0,1),(0,-1),(1,1),(1,-1)]:
   r=np.roll(q,shift,axis=axis)
   idx=(r[:,:,0]>0)&(q[:,:,0]==0)
   q[idx]=r[idx]
  if i>40:
   im=paint.im(q).filter(ImageFilter.MaxFilter(3))
   q[mask]=np.array(im)[mask]
 q[q[:,:,0]==0]=np.mean(q[q[:,:,0]>0],0)
 return q
def main():
 paint.main()
 tex=np.array(paint.sheet)
 for name,k in [('wall-long','fwall'),('wall-end','fend'),('gate','fgate'),('rock-c','frock')]:
  l,t,r,b=R[k]
  patch=render(name,tex,(r-l)*2,(b-t)*2,base=0 if k=='fgate' else None)
  paint.put(k,patch)
 paint.put('frtop',render('rock-c',tex,176,136,(0,1,2),1))
 def copy(k,key,gain=1):
  l,t,r,b=R[key];paint.put(k,np.array(paint.sheet.crop((l+4,t+4,r-4,b-4)))*gain)
 copy('ftop','moss',1.05);copy('fstone','wall');copy('fwood','beam',.91)
 l,t,r,b=R['deck'];a=np.array(paint.sheet.crop((l+4,t+4,r-4,b-4)))
 paint.put('fdeck',np.tile(a.transpose(1,0,2),(1,9,1)))
 copy('fside','rail',.92)
 a=np.array(paint.sheet.crop((341,832,693,898))).transpose(1,0,2)
 a[48:81]=np.array(paint.sheet.crop((702,832,896,894)).resize((66,33)))
 paint.put('fpost',a)
 paint.save()
if __name__=='__main__':main()
