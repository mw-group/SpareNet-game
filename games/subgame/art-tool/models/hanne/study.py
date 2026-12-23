"""Local software proof for fitting the paint before the full Cycles render."""
import numpy as np, sys, types
from PIL import Image
from collections import Counter,defaultdict
sys.path[:0]=['refs','.']
from inspectglb import read
from preserve import stream
class Vector(np.ndarray):
 def __new__(cls,x=(0,0,0)):return np.asarray(x,float).view(cls)
 @property
 def length_squared(self):return self@self
 @property
 def length(self):return np.sqrt(self@self)
 def normalized(self):return self/self.length
 def cross(self,a):return Vector(np.cross(self,a))
for k in ['bpy','bmesh','bake','mathutils']:sys.modules[k]=types.ModuleType(k)
sys.modules['mathutils'].Vector=Vector
import sculpt as sc,paint
from sculpt import V,W,F,T,UV,boxes
sc.trunk();sc.legs();sc.arms();sc.skull();sc.hair();sc.hammer();sc.finish()
print('triangles',len(F),Counter(T))
p=np.array(V)
f=np.array(F);tags=np.array(T)
uv=np.array(UV)
for k,(x,y,w,h) in boxes.items():uv[tags==k]=uv[tags==k]*[w,h]+[x,y]
edge=defaultdict(list)
for j,tri in enumerate(f):
 for i in range(3):
  a,b=tri[i-1],tri[i]
  edge[min(a,b),max(a,b)].append((j,1 if a<b else -1))
print('boundary',len([e for e in edge.values() if len(e)!=2]),'highest',p.max(0))
nbr=defaultdict(list)
for e in edge.values():
 if len(e)!=2:continue
 (i,sa),(j,sb)=e
 nbr[i].append((j,-sa*sb));nbr[j].append((i,-sa*sb))
sign=np.zeros(len(f))
for i in range(len(f)):
 if sign[i]:continue
 sign[i]=1;comp=[i]
 for j in comp:
  for t,d in nbr[j]:
   if not sign[t]:sign[t]=sign[j]*d;comp.append(t)
 A,B,C=p[f[comp]].transpose(1,0,2)
 vol=(np.cross(B-A,C-A)*A*sign[comp,None]).sum()
 if vol<0:sign[comp]*=-1
 print('shell',len(comp))
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-12)
A,B,C=p[f].transpose(1,0,2);ns=unit(np.cross(B-A,C-A))*sign[:,None]
vn=np.zeros_like(p)
for i in range(3):np.add.at(vn,f[:,i],ns)
vn=unit(vn)
def check(P):
 a,b,c=P[f].transpose(1,0,2)
 lo=P[f].min(1);hi=P[f].max(1)
 i,j=np.nonzero(np.triu(np.logical_and.reduce([(lo[:,k,None]<=hi[None,:,k])&(hi[:,k,None]>=lo[None,:,k]) for k in range(3)]),1))
 ok=~(f[i,:,None]==f[j,None,:]).any(axis=(1,2))
 i=i[ok];j=j[ok]
 def inter(i,j):
  U=b[i]-a[i];V=c[i]-a[i];n=np.cross(U,V)
  val=np.zeros(len(i),bool)
  for l in range(3):
   p0=P[f[j,l]]-a[i];p1=P[f[j,l-1]]-a[i]
   den=((p0-p1)*n).sum(1)
   den[den==0]=1e-12
   t=(p0*n).sum(1)/den
   M=p0+(p1-p0)*t[:,None]
   E=np.cross(M,V);D=np.cross(U,M)
   u=(E*n).sum(1);v=(D*n).sum(1)
   val|=(t>0)&(t<1)&(u>0)&(v>0)&(u+v<(n*n).sum(1))
  return val
 mask=inter(i,j)|inter(j,i)
 q=defaultdict(list)
 for l,r in zip(i[mask],j[mask]):q[tags[l],tags[r]].append([l,r,*[list(map(int,p[f[s]].mean(0))) for s in [l,r]]])
 for k,ls in q.items():print(' '.join(k),len(ls),ls[:2])
g,binary=read('refs/hanne.glb')
joints=g['skins'][0]['joints']
inv=stream(g,binary,6).reshape(-1,4,4).transpose(0,2,1)
weights=np.array([[w.get(g['nodes'][j]['name'],0) for j in joints] for w in W])
def pose(name,t):
 a=next(a for a in g['animations'] if a['name']==name)
 nodes=[dict(n) for n in g['nodes']]
 for c in a['channels']:
  tg=c['target'];s=a['samplers'][c['sampler']]
  ti=stream(g,binary,s['input'])[:,0];ch=stream(g,binary,s['output'])
  nodes[tg['node']][tg['path']]=np.array([np.interp(t/24,ti,d) for d in ch.T])
 mat={}
 def walk(j,acc):
  n=nodes[j];x,y,z,w=unit(np.array(n.get('rotation',[0,0,0,1])))
  m=np.eye(4)
  m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*n.get('scale',[1,1,1])
  m[:3,3]=n.get('translation',[0,0,0])
  mat[j]=acc@m
  for k in n.get('children',[]):walk(k,mat[j])
 walk(17,np.eye(4))
 mats=np.array([mat[k] for k in joints])@inv
 pos=np.column_stack([p[:,0],p[:,2],-p[:,1],np.full(len(p),1000.)])
 q=np.einsum('ij,jkl,il->ik',weights,mats,pos)
 return q[:,[0,2,1]]*[1,-1,1]
def raster(coord,w,h):
 co=coord
 bounds=np.maximum(0,np.floor(co.min(1)).astype(int))
 wh=np.maximum(0,np.minimum([w,h],np.ceil(co.max(1)).astype(int))-bounds)
 size=wh[:,0]*wh[:,1]
 for start in range(0,len(f),500):
  sub=slice(start,start+500)
  ind=np.repeat(np.arange(len(f))[sub],size[sub])
  loc=np.arange(len(ind))-np.repeat(size[sub].cumsum()-size[sub],size[sub])
  x=loc%wh[ind,0]+bounds[ind,0];y=loc//wh[ind,0]+bounds[ind,1]
  d1=co[:,1]-co[:,0];d2=co[:,2]-co[:,0]
  dx=x+.5-co[ind,0,0];dy=y+.5-co[ind,0,1]
  det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[ind]+1e-18
  u=(dx*d2[ind,1]-dy*d2[ind,0])/det
  v=(dy*d1[ind,0]-dx*d1[ind,1])/det
  ok=(u>=0)&(v>=0)&(u+v<=1)
  ix=ind[ok];u=u[ok];v=v[ok]
  yield x[ok],y[ok],ix,np.array([1-u-v,u,v]).T
def texture():
 attr=np.zeros((1024,1024,8))
 vals=np.column_stack((p*.001,vn,np.zeros(len(vn)),np.ones(len(vn))))
 for x,y,ix,u in raster(uv,1024,1024):attr[y,x]=np.einsum('ij,ijk->ik',u,vals[f[ix]])
 out=np.zeros((1024,1024,3),'f')
 mask=attr[:,:,7]>.5
 portrait=np.asarray(Image.open('face.png'))[:,:,:3].astype(float)
 ref=np.asarray(Image.open('concept.png'))[:,:,:3].astype(float)
 for key,(x,y,w,h) in boxes.items():
  rg=np.s_[y:y+h,x:x+w];a=attr[rg]
  j,i=np.where(mask[rg])
  out[rg][j,i]=paint.dye(key,(i+.5)/w,(j+.5)/h,a[j,i],portrait,ref)
 for _ in range(4):
  for step,ax in [(1,0),(-1,1),(-1,0),(1,1)]:
   more=np.roll(mask,step,ax)&~mask
   out[more]=np.roll(out,step,ax)[more];mask|=more
 return out
def render(P,angle,w=550,h=880,scale=.49,center=850,tilt=.05):
 a=np.radians(angle);c=np.cos(a);s=np.sin(a)
 X,Y,Z=P.T
 d=X*s-Y*c
 xp=X*c+Y*s
 yp=Z-d*tilt
 depth=d+Z*tilt
 img=np.zeros((h,w,3),'f')+[241,231,212]
 zn=np.full((h,w),-1e6)
 lookup=np.column_stack([(xp-(xp.min()+xp.max())/2)*scale+w*.5,(center-yp)*scale+h*.5])
 for x,y,ix,u in raster(lookup[f],w,h):
  z=(depth[f[ix]]*u).sum(1)
  np.maximum.at(zn,(y,x),z)
  ok=z==zn[y,x]
  a,b=np.einsum('ij,ijk->ik',u[ok],uv[ix[ok]]).T
  img[y[ok],x[ok]]=paint.sample(tex,a,b)
 return img
if __name__=='__main__':
 print('rest');check(p)
 for act,t in [('wave',7),('idle',1),('talk',7),('talk',43)]:
  print(act,t);check(pose(act,t))
 if 'fast' not in sys.argv:
  tex=texture()
  def save(n,items):Image.fromarray(np.uint8(np.clip(np.concatenate(items,axis=1),0,255))).save('tmp/'+n+'.png')
  save('study',[render(p,a,540 if a!=90 else 365) for a in (0,90,180,-40)])
  save('motion',[render(pose(n,t),a,480) for n,t,a in [('idle',66,0),('wave',8,-11),('talk',5,28),('talk',22,-45)]])
