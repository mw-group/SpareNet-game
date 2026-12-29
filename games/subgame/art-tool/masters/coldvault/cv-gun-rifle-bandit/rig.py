"""Read the supplied bone hierarchy and animation takes in glTF coordinates."""
import os, struct, json, math
import numpy as np
def glb(file):
 d=open(file,'rb').read()
 size=struct.unpack_from('<I',d,12)[0]
 return json.loads(d[20:20+size]),d[28+size:]
def acc(j,b,i):
 a=j['accessors'][i];v=j['bufferViews'][a['bufferView']]
 return np.frombuffer(b, {5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
def mat(q,t=(0,0,0)):
 x,y,z,w=np.array(q)/np.linalg.norm(q)
 return np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w,t[0]],[2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w,t[1]],[2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y,t[2]],[0,0,0,1.]])
def vec(p,v):
 return np.asarray(v)@p[:3,:3].T+p[:3,3]
def loadrig(f='refs/vm-rifle-carbine.glb'):
 global j,b,ib,rest,parent,frames,names,local,anim
 j,b=glb(f)
 ib=acc(j,b,j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
 rest=np.linalg.inv(ib)
 parent={s:i for i,n in enumerate(j['nodes']) for s in n.get('children',[])}
 names=[n['name'] for n in j['nodes'][:49]]
 local=np.array([mat(n['rotation'],n['translation']) for n in j['nodes'][:49]])
 frames={};anim={}
 for a in j['animations']:
  name=a['name']
  d={(c['target']['node'],c['target']['path']):acc(j,b,a['samplers'][c['sampler']]['output']) for c in a['channels']}
  m=np.array([[mat(d[i,'rotation'][k],d[i,'translation'][k]) for i in range(49)] for k in range(len(d[0,'rotation']))])
  anim[name]=m.copy()
  for i in range(1,49):m[:,i]=m[:,parent[i]]@m[:,i]
  frames[name]=m
loadrig()
C=np.array([[-1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1.]])
G=C@frames['aim-in'][-1,38]@ib[38]
G[:3,3]-=vec(G,rest[38,:3,3])
