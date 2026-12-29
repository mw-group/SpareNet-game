import numpy as np,time
def norm(a):
 return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def diff(a,i):return np.gradient(a,axis=i)
def dots(a,b):return np.sum(a*b,axis=-1)
def refine(p,k,axis):
 p=np.swapaxes(p,0,axis);n=len(p)
 idx=np.arange(k*(n-1)+1)/k
 i=np.minimum(idx.astype(int),n-2);t=(idx-i)[:,None,None]
 m=diff(p,0)
 if np.max(abs(p[0]-p[-1]))<.001:m[0]=m[-1]=(p[1]-p[-2])*.5
 a=p[i];b=p[i+1]
 out=a+(b-a)*t*t*(3-2*t)+t*(1-t)*((1-t)*m[i]-t*m[i+1])
 return np.swapaxes(out,0,axis)
def sculpture(c,k):
 p=refine(refine(c.p,k,0),k,1)
 P=norm(np.cross(diff(p,1),diff(p,0)))*(-1 if c.reverse else 1)
 x,y,z=p.transpose(2,0,1)
 def g(a):return np.exp(-a*a)
 def wrap(a):return a-np.floor(a+.5)
 sin,cos=np.sin,np.cos
 j,i=np.indices(z.shape)
 u=i/(c.n-1)/k;v=j/(c.m-1)/k
 # wrinkles, raised stitching channels and skin tendons
 height=np.zeros_like(x)
 if c.name in ('sleeve','trouser','tuck','turnup'):
  a=u*6.283;s=np.sign(x)
  power=(.6+g((z-552)/90)+g((z-321)/85)+g((z-1220)/80))
  f=z+24*sin(2*a+z*.02+s)+14*sin(a*3+s+z*.028)+7*sin(a*4-z*.018)
  h=wrap(f/75)*75
  height=power*((1.2*g((h-9)/10)-2.9*g(h/6))*(.6+.35*sin(a*2+s+z*.024))+.9*cos(a*7+s+z*.023))
  if c.name=='turnup':height*=.42
 elif c.name=='scarf':height=1.1*sin(u*31+v*16)+.95*cos(u*53-v*17)+1.6*sin(45*v+sin(11*u))
 elif c.name=='boot':height=(.9*sin(z*.28+3*sin(u*10))+.7*cos(z*.44+u*16))*g((z-128)/42)
 elif c.name=='forearm':height=(sin(6.28*5*u+z*.017)+.45*sin(6.28*9*u+z*.022))*.85
 elif c.name=='bellows':height=1.2*sin(y*.18+z*.035)+.5*cos(z*.15+y*.08)
 elif c.name=='vest':height=.65*sin(x*.077+z*.025)*sin(z*.041)
 elif c.name=='face':
  height=.52*g((x-6)/3)*g((z-1675)/12)+.42*g((x+6)/3)*g((z-1675)/12)-.6*g((abs(x)-28)/9)*g((z-1638)/1.2)
 elif c.name=='cap':height=-1.05*g(wrap(u*6)*33)+.5*sin(u*60+z*.084)
 elif c.name=='earcup':height=-.85*g((v-.21)*45)
 edge=np.clip(np.minimum.reduce([i,j,i.max()-i,j.max()-j])/k,0,1)
 p=p+P*(height*edge)[...,None]
 s,t=diff(p,1),diff(p,0)
 N=norm(np.cross(s,t))*(-1 if c.reverse else 1)
 K=sum(dots(diff(N,j),norm(a))/(.5+np.linalg.norm(a,axis=-1)) for j,a in [(1,s),(0,t)])
 # high tangent basis, coarse surface normal and curvature
 return p,N,np.clip(K,-.25,.25)
def high(cs,k=3,output='tmp/high.npz'):
 from mathutils.bvhtree import BVHTree
 from mathutils import Vector
 begin=time.time();polys=[];vs=[];data={};offset=0
 for i,c in enumerate(cs):
  p,n,K=sculpture(c,k);H,W=p.shape[:2]
  idx=np.arange(H*W).reshape(H,W)+offset
  q=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1)
  for a,b in c.skip:q[a*k:(a+1)*k,b*k:(b+1)*k]=0
  q=q.reshape(-1,4);q=q[q[:,0]!=q[:,1]]
  polys.extend(q[:,[0,1,2]].tolist());polys.extend(q[:,[0,2,3]].tolist())
  vs.extend(p.reshape(-1,3).tolist());offset+=W*H
  data[i]=(p,n,K)
 print(len(vs),'high vertices',len(polys),'faces',time.time()-begin,flush=True)
 bvh=BVHTree.FromPolygons(vs,polys,all_triangles=True)
 # cosine-weighted hemisphere rays with finite contact falloff
 total=32;phi=np.arange(total)*2.3999632;a=(np.arange(total)+.5)/total
 pat=np.array([np.sqrt(a)*np.cos(phi),np.sqrt(a)*np.sin(phi),np.sqrt(1-a)]).T
 dirs=[Vector(q) for q in pat]
 out={}
 for i,c in enumerate(cs):
  p,n,K=data[i]
  occ=[]
  for pt,nor in zip(p.reshape(-1,3),n.reshape(-1,3)):
   N=Vector(nor)
   if N.length<.5:occ.append(1.);continue
   O=Vector(pt)+N*.65
   Q=N.to_track_quat('Z','Y')
   val=0.
   for d in dirs:
    dist=bvh.ray_cast(O,Q@d,85.)[3]
    if dist is not None:val+=(1-dist/85)**2
   occ.append(1-val/total)
  ao=np.array(occ).reshape(K.shape)
  out['c%d'%i]=np.dstack([p,n,K,ao]).astype(np.float32)
 np.savez(output,**out)
 print('baked',time.time()-begin,flush=True)
