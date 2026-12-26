import json, struct, sys, os, math
import numpy as np
sys.path.insert(0,os.path.abspath("refs"))
from rig import *
from math import pi
conv=np.array([[-1,0,0],[0,0,1],[0,1,0]],float)
def unglb(path):
 d=open(path,'rb').read()
 n=struct.unpack_from('<I',d,12)[0]
 return json.loads(d[20:20+n]),d[28+n:]
def acc(g,b,i):
 a=g['accessors'][i]; vw=g['bufferViews'][a['bufferView']]
 return np.frombuffer(b,{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']],offset=vw.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def mat(q):
 x,y,z,w=q/np.linalg.norm(q)
 return np.array([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def quat(M):
 m=np.array(M); t=m.trace()
 if t>0:
  q=[m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],1+t]
 else:
  i=np.argmax(np.diag(m));j=(i+1)%3;k=(j+1)%3
  q=np.zeros(4);q[i]=1+2*m[i,i]-t;q[j]=m[i,j]+m[j,i];q[k]=m[i,k]+m[k,i];q[3]=m[k,j]-m[j,k]
 return unit(np.array(q))
hero,hbin=unglb('refs/sw-hero.glb')
joints=hero['skins'][0]['joints']
ids={hero['nodes'][i]['name']:i for i in joints}
names=list(ids)
parents={hero['nodes'][c]['name']:n for n,i in ids.items() for c in hero['nodes'][i].get('children',[])}
def local(g):
 return {n:(np.array(a.get('translation',[0,0,0])),mat(a.get('rotation',[0,0,0,1]))) for n,i in ids.items() for a in [g['nodes'][i]]}
def world(L):
 d={}
 for n in names:
  p,r=L[n];a,b=d.get(parents.get(n),(O,I))
  d[n]=(a+b@p,b@r)
 return d
base=local(hero);bind=world(base)
for n in names[-4:]:
 p,M=bind[n];a=conv@p; R=conv@M
 bones[n]=(parents[n],a,a+R[:,1]*.23)
 rest[n]=(a,R)
def motionfile(g,b):
 clips={}
 for a in g.get('animations',[]):
  ch=[];end=0
  for c in a['channels']:
   s=a['samplers'][c['sampler']];t=c['target'];n=g['nodes'][t['node']]['name']
   ts=acc(g,b,s['input']).ravel(); vs=acc(g,b,s['output'])
   end=max(end,ts[-1]);ch.append((n,t['path'],ts,vs))
  clips[a['name']]=(float(end),ch)
 return clips
moves=motionfile(*unglb('refs/sw-moves.glb'))
def sample(clips,name,t):
 if not name:return base
 L=base.copy()
 for n,path,ts,vs in clips[name][1]:
  i=np.clip(ts.searchsorted(t),1,len(ts)-1)
  a,b=vs[i-1].astype(float),vs[i].astype(float)
  if path=='rotation' and a@b<0:b=-b
  q=mix(a,b,sat((t-ts[i-1])/(ts[i]-ts[i-1]+1e-10)))
  if path=='rotation':L[n]=(L[n][0],mat(q))
  if path=='translation':L[n]=(q,L[n][1])
 return L
def palette(L):
 return np.array([np.column_stack((r,p-r@bind[n][0])) for n,(p,m) in world(L).items() for r in [m@bind[n][1].T]])
def deform(L,V,J,W):
 P=palette(L)
 return np.einsum('ni,nijk,nk->nj',W,P[J],np.column_stack((V,np.ones(len(V)))))
def frame_local(f):
 d={n:(conv@p,conv@r@conv@bind[n][1]) for n,(p,r) in f.d.items()}
 out={}
 for n in names:
  a,b=d.get(parents.get(n),(O,I))
  out[n]=(b.T@(d[n][0]-a) if n=='hips' else base[n][0],b.T@d[n][1])
 return out
