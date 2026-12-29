from inspectglb import read
import numpy as np
def get(g,b,a):
 d=g['accessors'][a];v=g['bufferViews'][d['bufferView']]
 return np.frombuffer(b,{5126:'f',5123:'H',5121:'B',5125:'I'}[d['componentType']],count=d['count']*dict(VEC3=3,VEC2=2,VEC4=4,MAT4=16,SCALAR=1)[d['type']],offset=v.get('byteOffset',0)+d.get('byteOffset',0)).reshape(d['count'],-1)
g,b=read('refs/vm-rifle-carbine.glb')
ag,ab=read('refs/arms-police.glb')
def mat(tr,q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),tr[0]],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-x*w),tr[1]],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y),tr[2]],[0,0,0,1.]])
def trans(m,p):
 return np.array(p)@m[:3,:3].T+m[:3,3]
def rest():
 return np.array([mat(n['translation'],n['rotation']) for n in g['nodes'][:49]])
parents={j:i for i,n in enumerate(g['nodes'][:49]) for j in n.get('children',[])}
def fk(arr):
 ret=arr.copy()
 for i in range(1,49): ret[i]=ret[parents[i]]@arr[i]
 return ret
def poses(name):
 an=next(a for a in g['animations'] if a['name']==name)
 d={}
 for c in an['channels']:
  t=c['target']; d[t['node'],t['path']]=get(g,b,an['samplers'][c['sampler']]['output']).astype(float)
 return np.array([[mat(d[i,'translation'][j],d[i,'rotation'][j]) for i in range(49)] for j in range(len(d[0,'translation']))])
# gltf to right,forward,up
A=np.array([[1.,0,0,0],[0,0,-1.,0],[0,1.,0,0],[0,0,0,1.]])
def inv(m): return np.linalg.inv(m)
def mesh(g,b,i):
 p=g['meshes'][i]['primitives'][0]
 return {k:get(g,b,v) for k,v in p['attributes'].items()}|{'tri':get(g,b,p['indices']).reshape(-1,3)}
def skin(m,pose):
 mats=pose@inv(fk(rest()))
 a=(mats[m['JOINTS_0']]*m['WEIGHTS_0'][:,:,None,None]).sum(1)
 return (a[:,:3,:3]@m['POSITION'][:,:,None]).squeeze(-1)+a[:,:3,3]
A[1,2]=1
I=A@fk(poses('aim-idle')[0])[38]
D=np.eye(4);D[:3,:3]=I[:3,:3]
