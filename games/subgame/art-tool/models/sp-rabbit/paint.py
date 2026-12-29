import numpy as np
import sculpt as m
from numpy import sin,cos,pi,sqrt,exp,abs,maximum as mx,minimum as mn
def raster(key,S,surface,normal,charts):
 x,y,w,h=charts[key]; w*=S;h*=S
 pos=np.zeros((h,w,7),np.float32);vis=np.zeros((h,w),bool)
 for k,q,uv in m.F:
  if k!=key:continue
  a,b,c=uv*[w,h]
  M=np.array([b-a,c-a])
  if abs(np.linalg.det(M))<1e-8:continue
  top=np.floor(np.minimum(np.minimum(a,b),c)).astype(int);bot=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
  yy,xx=np.mgrid[top[1]:bot[1],top[0]:bot[0]]
  u,v=((np.stack([xx,yy],-1).reshape(-1,2)+.5-a)@np.linalg.inv(M)).T
  ok=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
  xx=xx.ravel()[ok];yy=yy.ravel()[ok];A,B,D=np.column_stack([surface[q],normal[q],AO[q]])
  pos[yy,xx]=A+(B-A)*u[ok,None]+(D-A)*v[ok,None];vis[yy,xx]=True
 iy,ix=np.where(vis)
 return pos[vis],(ix+.5)/w,(iy+.5)/h,ix+x*S,iy+y*S
from detail import shade
AO=np.zeros(len(m.P))
def ambient(rest):
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 tree=BVHTree.FromPolygons(rest.tolist(),m.tris.tolist(),all_triangles=True)
 ns=76
 j=np.arange(ns)+.5;z=1-j*2/ns;r=np.sqrt(1-z*z)
 rays=np.column_stack([r*np.sin(j*2.39996),r*np.cos(j*2.39996),z])
 for i,(p,n) in enumerate(zip(rest,m.normals(rest))):
  org=Vector(p+1.6*n)
  for d,wt in zip(rays,rays@n):
   if wt>.01:
    dis=tree.ray_cast(org,Vector(d),188)[3]
    if dis!=None:AO[i]+=(1-dis/188)**1.25*wt*4/ns
 e=np.array(list(m.edges))
 for z in range(2):
  val=np.zeros(len(AO))
  np.add.at(val,e[:,0],AO[e[:,1]]);np.add.at(val,e[:,1],AO[e[:,0]])
  AO[:]=.65*AO+.35*val/np.bincount(e.ravel())
def atlas(S=1):
 # The previous and current faces have the same UVs. Reuse all other
 # charts, downsample both face passes, then pad identically.
 original=m.normals(m.original_surface)

 A=np.zeros((1024*S,1024*S,3),np.float32);mask=np.zeros(A.shape[:2],bool)
 for k in m.charts:
  p,u,v,x,y=raster(k,S,m.original_surface,original,m.original_charts)
  A[y,x]=shade(k,p,u,v,True);mask[y,x]=True
 before=finish(A,mask.copy(),S)
 for key in ('lips','teeth','tongue'):
  x,y,w,h=m.original_charts[key]
  mask[y*S:(y+h)*S,x*S:(x+w)*S]=False
  A[y*S:(y+h)*S,x*S:(x+w)*S]=0
 for k in ('face','lips','teeth','tongue'):
  p,u,v,x,y=raster(k,S,m.P,m.N,m.charts)
  A[y,x]=shade(k,p,u,v);mask[y,x]=True
 after=finish(A,mask,S)
 # JPEG chroma is encoded in 16 px blocks. Freeze those containing
 # any of the unchanged islands, including a 1 px filter footprint.
 for key,(x,y,w,h) in m.charts.items():
  if key in ('face','lips','teeth','tongue'):continue
  region=np.s_[((y-1)//16)*16:((y+h+16)//16)*16,((x-1)//16)*16:((x+w+16)//16)*16]
  after[region]=before[region]
 return after,before

def finish(A,mask,S):
 if S==1:A=A.copy()
 if S>1:
  A=A.reshape(1024,S,1024,S,3).mean((1,3));ma=mask.reshape(1024,S,1024,S).mean((1,3));mask=ma>0;A/=mx(ma[...,None],.001)
 for j in range(6):
  for ax,shift in [(0,1),(1,-1),(0,-1),(1,1)]:
   take=~mask & np.roll(mask,shift,ax);A[take]=np.roll(A,shift,ax)[take];mask|=take
 return np.clip(A,0,255)
if __name__=='__main__':
 from PIL import Image
 Image.fromarray(atlas()[0].astype('uint8')).save('tmp/tex.png')
