import numpy as np,json,sys,math,os,time
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from collections import Counter,defaultdict
def data(name):
 d=json.load(open('tmp/'+name+'.json'))
 p,n,u=[np.array(v) for v in zip(*d['v'])]
 return p,n,u,np.array(d['f']),np.array(d['m'])
def raster(mesh,atlas,angle=25,pitch=12,size=(660,620),bg=(252,246,233),box=None,zoom=.93,exclude=None,aa=1,ground=False):
 p,n,u,f,mat=mesh
 a,b=np.deg2rad([angle,pitch]);c,s=np.cos(a),np.sin(a)
 eye=np.array([s*np.cos(b),-c*np.cos(b),np.sin(b)])
 R=np.array([[c,s,0],np.cross(eye,[c,s,0]),eye])
 P=p@R.T
 w,h=size[0]*aa,size[1]*aa
 if box is not None:
  l,m,r,t=box;scale=np.array([w/(r-l),h/(t-m)])
  P[:,:2]=(P[:,:2]-[l,m])*scale
 else:
  fit=P-np.minimum(0,p[:,2:3])*R[:,2] if ground else P
  scale=min(w/max(.001,np.ptp(fit[:,0])),h/max(.001,np.ptp(fit[:,1])))*zoom
  P[:,:2]=(P[:,:2]-(fit[:,:2].min(0)+fit[:,:2].max(0))/2)*scale+[w/2,h/2]
 P[:,1]=h-P[:,1]
 U=u*[1024,-1024]+[-.5,1023.5]
 color=np.full((h,w,3),bg,dtype=np.uint8)
 depth=np.full((h,w),-1e5)
 K=(n[f[:,0]]@eye)>0
 if exclude is not None:K &= exclude
 for tri in f[K]:
  t=P[tri]
  x1,y1,z=t[0]
  x2,y2,z2=t[1]-t[0];x3,y3,z3=t[2]-t[0]
  den=x2*y3-y2*x3
  if abs(den)<1e-6:continue
  l,m=np.maximum(0,np.floor(t[:,:2].min(0)).astype(int));r,j=np.minimum([w,h],np.ceil(t[:,:2].max(0)).astype(int))
  if l>=r or m>=j:continue
  x=np.arange(l,r)[None,:]+.5-x1;y=np.arange(m,j)[:,None]+.5-y1
  i=(x*y3-x3*y)/den;k=(x2*y-x*y2)/den
  Z=z+i*z2+k*z3;dep=depth[m:j,l:r]
  mask=(i>=-1.e-6)&(k>=-1.e-6)&(i+k<=1.000001)&(Z>dep)
  if ground:
   za,zb,zc=p[tri,2]
   mask &= za+(zb-za)*i+(zc-za)*k>=0
  if not mask.any():continue
  dep[mask]=Z[mask]
  a,b,c=U[tri]
  tex=(a+i[mask,None]*(b-a)+k[mask,None]*(c-a)).clip(0,1022.99)
  x,y=tex.astype(np.int32).T
  fu,fv=(tex%1).T
  fu=fu[:,None];fv=fv[:,None]
  color[m:j,l:r][mask]=(atlas[y,x]*(1-fu)+atlas[y,x+1]*fu)*(1-fv)+(atlas[y+1,x]*(1-fu)+atlas[y+1,x+1]*fu)*fv
 out=Image.fromarray(color)
 return out if aa==1 else out.resize(size,Image.Resampling.LANCZOS)
def stats(name,mesh):
 p,n,u,f,m=mesh
 vs,inv=np.unique(p.round(4),axis=0,return_inverse=True)
 ff=inv.reshape(-1)[f];edges=Counter();H=list(range(len(vs)))
 def root(i):
  while H[i]!=i:i=H[i]
  return i
 for a,b,c in ff:
  for i,j in [(a,b),(b,c),(c,a)]:
   H[root(i)]=root(j);edges[(i,j)]+=1
 bds=[(a,b) for a,b in edges if (b,a) not in edges]
 s=len(set(root(v) for v in ff.flatten()))
 print(name,len(f),'shells',s,'bounds',p.min(0).round(2),p.max(0).round(2),'boundary',len(bds),'pairs',sum(x>1 for x in edges.values()))
 if 'debug' in sys.argv:print(Counter(m.tolist()),'\n',np.round(vs[bds[:12]],2))
 return len(f),s
if __name__=='__main__':
 atlas=np.asarray(Image.open('tmp/atlas.jpg' if 'house-b-far' in sys.argv else 'tmp/paint.png'))
 for name in sys.argv[1:]:
  if name in ['debug','all','stat']:continue
  mesh=data(name);stats(name,mesh)
  if 'stat' in sys.argv:continue
  ang=[(30,13),(-145,16),(0,1),(90,2),(-90,1),(180,0)] if 'all' in sys.argv else [(30,13),(-145,16)]
  out=Image.new('RGB',(1280,580*(len(ang)//2)))
  for j,(a,b) in enumerate(ang):out.paste(raster(mesh,atlas,a,b,(640,580),aa=2),(640*(j%2),580*(j//2)))
  out.save('tmp/'+name+'.png')
