import json,struct,numpy as np
from math import *
def glread(path):
 b=open(path,'rb').read()
 n=struct.unpack_from('I',b,12)[0]
 return json.loads(b[20:20+n]),b[n+28:]
ref,bin0=glread('refs/sp-moves.glb')
def data(i,g=ref,b=bin0):
 a=g['accessors'][i]
 v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(b, {5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']], count=a['count']*{'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
nodes=ref['nodes']
names=[n['name'] for n in nodes]
def transforms(action=None):
 chans={}
 count=1
 if action:
  a=next(i for i in ref['animations'] if i['name']==action)
  for c in a['channels']:
   t=c['target']
   s=a['samplers'][c['sampler']]
   f=data(s['output'])
   count=max(count,len(f))
   chans[(t['node'],t['path'])]=f
 m=np.zeros((count,len(nodes),4,4))
 def build(i,parent=None):
  n=nodes[i]
  def val(k,d): return np.asarray(chans.get((i,k),n.get(k,d))).T
  x,y,z,w=val('rotation',[0,0,0,1])
  a=m[:,i]
  a[:,:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]).transpose(*([-1,0,1] if np.ndim(x) else [0,1])) * val('scale',[1,1,1]).T.reshape((-1,1,3))
  a[:,:3,3]=val('translation',[0,0,0]).T
  a[:,3,3]=1
  if parent is not None: a[:]=parent@a
  for j in n.get('children',[]):
   build(j,a)
 build(41)
 C=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
 return C@m
rest=transforms()[0]
def skin(action):return transforms(action)@np.linalg.inv(rest)
if __name__=='__main__':
 np.set_printoptions(suppress=True,precision=3)
 for i,a in enumerate(rest):print(names[i],a[:3,3],a[:3,1])
 for k in ['idle','knead','throw','dizzy','fall-back','glad','sad']:
  print(k)
  m=transforms(k)
  d=np.linalg.inv(m[:,9,None])@m
  for i in [0,1,2,42,43,44]:
   print(names[i], 'pos',d[:,i,:3,3].min(0),d[:,i,:3,3].max(0),'dir',d[:,i,:3,1].min(0),d[:,i,:3,1].max(0),'scale',np.linalg.norm(d[:,i,:3,:3],axis=1).min(0))
 print(ref['meshes'][0].keys(),ref['materials'],ref['bufferViews'][:15])
