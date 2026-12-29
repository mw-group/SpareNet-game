"""Rasterize each animation with its matching sleeves to inspect framing and contact.

Run with the same Python used by the build, after exporting the two models.
"""
import os, subprocess, ctypes as C
from rig import *
os.environ['TMPDIR']=os.path.abspath('tmp')
subprocess.run(['clang++','-std=c++17','-O3','-shared','-fPIC','framecheck.cpp','-o','tmp/framecheck.dylib'],check=True)
cov=C.CDLL('./tmp/framecheck.dylib').coverage
cov.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.POINTER(C.c_int)]
def skinmesh(mesh,gl,blob):
 attrs=mesh['primitives'][0]['attributes']
 A={t:get(k,gl,blob) for t,k in attrs.items()};js=A['JOINTS_0'].astype(int);w=A['WEIGHTS_0']
 pos=np.c_[A['POSITION']*1000,np.ones(len(js))]
 v=np.zeros((len(js),49,4),np.float32)
 for j in range(4):v[np.arange(len(js)),js[:,j]]+=pos*w[:,j,None]
 return v.reshape(len(js),-1)
def magmask(x,y,z):
 dep=np.arctan2(3-z,298-y)*444;ox=444-np.hypot(y-298,3-z)
 return np.minimum.reduce([dep,157-dep,36-abs(ox),12-abs(x)])
def projections(P):
 mat=(P@inv(rest)@D)[:,:3].transpose(1,0,2).reshape(3,-1)
 return np.ascontiguousarray(sk@mat.T,dtype='f')
def sample(channels,f):
 local=np.tile(np.eye(4),(49,1,1))
 for node,path,values in channels:
  if path=='translation':local[node,:3,3]=values[f]*1000
  if path=='rotation':local[node,:3,:3]=quat(values[f])
 return world(local)
obj,d=read('out/vm-rifle-scoped.glb')
pieces=[];nf=0;rows=[]
for gl,blob in [(obj,d),(a,c)]:
 for mesh in gl['meshes']:
  pieces.append(get(mesh['primitives'][0]['indices'],gl,blob).astype('i').reshape(-1,3)+nf)
  rows.append(skinmesh(mesh,gl,blob));nf+=len(rows[-1])
indices=np.vstack(pieces).astype('i')
sk=np.vstack(rows)
for clip in obj['animations']:
 act=clip['name']
 channels=[(ch['target']['node'],ch['target']['path'],get(clip['samplers'][ch['sampler']]['output'],obj,d).astype(float)) for ch in clip['channels']]
 covs=[];cent=[];contact=[]
 for f in range(frames[act]+1):
  ps=sample(channels,f);pts=projections(ps);mid=C.c_int()
  covs.append(cov(pts.ctypes.data,indices.ctypes.data,len(indices),C.byref(mid))/(320*180))
  if mid.value:cent.append(f)
  contact.append(magmask(*points(ref[40]@inv(ps[40]),pts[-len(rows[-1]):]).T).max())
  if act in ('aim-idle','aim-in') and f==frames[act]:
   lens=points(ps[38]@inv(ref[38]),np.array([[0,-99,160],[0,131,160]]))
   assert abs(lens[:,[0,2]]).max()<.02
 print(act,round(100*min(covs),2),round(100*max(covs),2),'max at',np.argmax(covs),'center',len(cent),'R-mag separation',round(-max(contact),1))
 assert max(covs)<1/3 and (not cent or act.startswith('aim'))
 assert max(contact)<0
 if act=='away':assert covs[-1]==0
 if act=='draw':assert covs[0]==0
