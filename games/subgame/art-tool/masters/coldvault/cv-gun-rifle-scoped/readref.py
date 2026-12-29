import json,struct,numpy as np
def read(p):
 b=open(p,'rb').read()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[28+n:]
r,b=read('refs/vm-rifle-carbine.glb')
a,c=read('refs/arms-police.glb')
def get(i,r=r,b=b):
 k=r['accessors'][i];v=r['bufferViews'][k['bufferView']]
 return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[k['componentType']],count=k['count']*{'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[k['type']],offset=k.get('byteOffset',0)+v.get('byteOffset',0)).reshape(k['count'],-1)
if __name__=='__main__':
 print(r.keys(),r['asset'])
 for i,n in enumerate(r['nodes']): print(i,n)
 print(r['skins'],a['skins'])
 print(r['materials'])
 for m in r['meshes']:
  p=m['primitives'][0];x=get(p['attributes']['POSITION']); print(m['name'],x.min(0),x.max(0),p['attributes'])
 for an in r['animations']:
  print(an['name'],len(an['channels']),get(an['samplers'][0]['input'])[-1])
 print([n['name'] for n in a['nodes']])
D=np.array([[-1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],float)
def quat(q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def mat(t=(0,0,0),Q=np.eye(3)):
 m=np.eye(4);m[:3,:3]=Q;m[:3,3]=t;return m
parent={ch:i for i,n in enumerate(r['nodes']) for ch in n.get('children',[])}
def pose(act=None,f=0):
 local=[dict(n) for n in r['nodes'][:49]]
 if act:
  an=next(t for t in r['animations'] if t['name']==act)
  for j in an['channels']:
   x=j['target'];local[x['node']][x['path']]=get(an['samplers'][j['sampler']]['output'])[f].astype(float)
 return world([mat(np.array(n['translation'])*1000,quat(n['rotation'])) for n in local])
def world(loc):
 ms=[]
 for i,m in enumerate(loc):ms.append((ms[parent[i]] if i else D)@m)
 return np.array(ms)
rest=pose()
inv=np.linalg.inv
hold=inv(pose('aim-idle') [38])@mat([0,220,-136.11])
def points(M,X):return np.asarray(X)@M[:3,:3].T+M[:3,3]
hold[:3,3]=rest[38,:3,3]
def localhand(name,f):
 p=pose(name,f)
 return inv(p[38]@inv(rest[38])@hold)@p
