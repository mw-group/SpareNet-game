import numpy as np, json,struct,math
import sys
if "bpy" in sys.modules:
 from mathutils import Matrix,Quaternion,Vector
else:
 from inspectrig import Matrix,mt
def read(fn):
 f=open(fn,'rb'); f.seek(12);n=struct.unpack('I',f.read(4))[0];f.read(4);a=json.loads(f.read(n));f.read(8); b=f.read()
 def get(i):
  v=a['accessors'][i];w=a['bufferViews'][v['bufferView']]
  return np.frombuffer(b, {5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[v['componentType']],offset=w.get('byteOffset',0)+v.get('byteOffset',0),count=v['count']*dict(SCALAR=1,VEC3=3,VEC2=2,VEC4=4,MAT4=16)[v['type']]).reshape(v['count'],-1)
 return a,get
G,A=read('refs/vm-rifle-carbine.glb')
B,C=read('refs/arms-police.glb')
def mat(p,q):
 m=Quaternion([q[3],*q[:3]]).to_matrix().to_4x4(); m.translation=Vector(p);return m
if 'bpy' not in sys.modules:mat=mt
nodes=B['nodes'][:49]
parents={i:j for j,n in enumerate(nodes) for i in n.get('children',[])}
names=[n['name'] for n in nodes]
def world(local):
 w=[]
 for i,m in enumerate(local):w.append(w[parents[i]]@m if i else m)
 return w
rest=[mat(o['translation'],o['rotation']) for o in nodes]
rw=world(rest)
D=Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
def ref(a,f):
 v=G['animations'][a]
 p=[dict(o) for o in nodes]
 for k in v['channels']:
  t=k['target'];p[t['node']][t['path']]=A(v['samplers'][k['sampler']]['output'])[f]
 return [mat(o['translation'],o['rotation']) for o in p]
