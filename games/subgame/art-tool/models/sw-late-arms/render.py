"""Read-only orthographic software renderer of final game data.
Sample the character's original animation channels and use linear blend skinning.
"""
from inspect_glb import Glb
import numpy as np
from PIL import Image
import math,functools
def rx(x):
 c,s=math.cos(math.radians(x)),math.sin(math.radians(x))
 return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(x):
 c,s=math.cos(math.radians(x)),math.sin(math.radians(x))
 return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(x):
 c,s=math.cos(math.radians(x)),math.sin(math.radians(x))
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def quat(q):
 x,y,z,w=q/np.linalg.norm(q)
 return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
@functools.lru_cache(None)
def glb(key):
 f='refs/' if key in ['hero','sword','lid','greatrule','hookaxe'] else 'out/'
 g=Glb(f+'sw-'+key+'.glb');g.tex=np.asarray(g.img().convert('RGB'),'f')
 return g
def pose(clip,t=0):
 from arms import still
 which=clip
 if clip in ['brace','lift','push','ward']:clip='ready'
 g=glb('hero')
 a=next(x for x in g.j['animations'] if x['name']==clip)
 nodes=[dict(n) for n in g.j['nodes']]
 for c in a['channels']:
  s=a['samplers'][c['sampler']]
  tm=g.ac(s['input'])[:,0];out=g.ac(s['output']);key=c['target']['path']
  i=np.clip(np.searchsorted(tm,t),1,len(tm)-1)
  val=out[0]
  if len(tm)>1:
   v,w=out[i-1],out[i]
   if key=='rotation' and np.dot(v,w)<0:w=-w
   val=v+(w-v)*np.clip((t-tm[i-1])/(tm[i]-tm[i-1]),0,1)
  nodes[c['target']['node']][key]=val
 mats={}
 def walk(index,parent):
  n=nodes[index];m=np.eye(4)
  m[:3,3]=n.get('translation',[0,0,0]);m[:3,:3]=quat(n.get('rotation',[0,0,0,1]))*n.get('scale',[1,1,1])
  mats[index]=mat=parent@m
  for child in n.get('children',[]):walk(child,mat)
 for i in g.j['scenes'][0]['nodes']:walk(i,np.eye(4))
 still(mats,which)
 skin=g.j['skins'][0]
 M=np.stack([mats[i] for i in skin['joints']])@g.ac(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 return mats,M
def scene(key,clip=None,t=0,extra=None,shift=0):
 obs=[]
 def mesh(name,move=None,bones=None):
  g=glb(name)
  for m in g.j['meshes']:
   if name=='hero' and m['name']=='sword':continue
   for p in m['primitives']:
    a=p['attributes'];v=g.ac(a['POSITION']).astype(float)
    if bones is not None:
     b=(bones[g.ac(a['JOINTS_0'])]*g.ac(a['WEIGHTS_0'])[:,:,None,None]).sum(axis=1)
     v=np.einsum('ijk,ik->ij',b[:,:3,:3],v)+b[:,:3,3]
    if move is not None:v=v@move[:3,:3].T+move[:3,3]
    obs.append((v,g.ac(a['TEXCOORD_0']),g.ac(p['indices']).reshape(-1,3),g.tex))
 if clip is None:mesh(key)
 else:
  mats,bones=pose(clip,t);mesh('hero',bones=bones)
  m=mats[9 if key in ('quilt','lid') else 3].copy()
  if clip=="ward":
   from arms import unit
   x=unit(mats[11][:3,3]-m[:3,3]); z=unit(np.cross(x,m[:3,1])); y=np.cross(z,x)
   m[:3,:3]=np.stack([x,y,z],axis=1)@ry(7)
  if extra is not None:m[:3,:3]=m[:3,:3]@extra
  m[:3,3]+=shift*m[:3,1];mesh(key,m)
 return obs
def project(obs,R):return [(v@R.T,u,f,s) for v,u,f,s in obs]
def bounds(obs):
 v=np.concatenate([v for v,*_ in obs])
 return v.min(0),v.max(0)
def render(obs,scale,ss=3,ink=False):
 lo,hi=bounds(obs);sz=np.ceil((hi-lo)[:2]*scale).astype(int)+4
 w,h=sz*ss
 buf=np.zeros((h,w,4),'B');zbuf=np.full((h,w),-1e9,'f')
 for verts,uv,idx,tex in obs:
  q=verts.copy();q[:,0]=(q[:,0]-lo[0])*scale*ss+2*ss;q[:,1]=(hi[1]-q[:,1])*scale*ss+2*ss
  pts=q[idx];st=(uv*tex.shape[0]-.5)[idx]
  imin=np.floor(pts.min(1)[:,:2]).astype(int);imax=np.ceil(pts.max(1)[:,:2]).astype(int)
  for ((x,y,z),(x2,y2,z2),(x3,y3,z3)),((s,t),(s2,t2),(s3,t3)),(x0,y0),(xm,ym) in zip(pts,st,imin,imax):
   b=x2-x;c=y2-y;d=x3-x;e=y3-y
   det=b*e-c*d
   if abs(det)<1e-6:continue
   u=np.arange(x0,xm)+.5-x;v=np.arange(y0,ym)[:,None]+.5-y
   a=(u*e-v*d)/det;l=(v*b-u*c)/det;dep=z+(z2-z)*a+(z3-z)*l
   rows,cols=np.nonzero((a>=-1e-7)&(l>=-1e-7)&(a+l<=1.0000001)&(dep>zbuf[y0:ym,x0:xm]))
   if not len(rows):continue
   yy=rows+y0;xx=cols+x0
   zbuf[yy,xx]=dep[rows,cols];buf[yy,xx,3]=255
   if ink:continue
   a=a[rows,cols];l=l[rows,cols]
   i=np.clip(s+(s2-s)*a+(s3-s)*l,0,tex.shape[0]-1.01)
   j=np.clip(t+(t2-t)*a+(t3-t)*l,0,tex.shape[0]-1.01)
   X=i.astype(int);Y=j.astype(int);i=(i-X)[:,None];j=(j-Y)[:,None]
   buf[yy,xx,:3]=(1-j)*((1-i)*tex[Y,X]+i*tex[Y,X+1])+j*((1-i)*tex[Y+1,X]+i*tex[Y+1,X+1])
 return Image.fromarray(buf).resize(tuple(sz),Image.Resampling.LANCZOS)
def paste(dest,im,x,y):
 dest.paste(im,(int(x-im.width/2),int(y-im.height/2)),im)
if __name__=='__main__':
 for clip in ['idle','ready','guard','maul-ready','rule-light1','pole-ready','pole-idle','maul-idle','light1','heavy']:
  mats,M=pose(clip)
  print(clip,'R',mats[3][:3,3].round(3),'L',mats[9][:3,3].round(3),'L wrt R',(np.linalg.inv(mats[3])@mats[9])[:3,3].round(3))
  if clip in ['guard','idle','ready']:print('left grip',mats[9].round(3),'R',mats[3].round(3))
