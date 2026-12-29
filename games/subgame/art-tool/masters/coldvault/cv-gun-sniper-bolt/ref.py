import numpy as np, struct,json
from pathlib import Path
class GL:
 def __init__(self,file):
  d=Path(file).read_bytes();n=struct.unpack_from('<I',d,12)[0]
  self.j=json.loads(d[20:20+n]);self.b=d[28+n:];self.ns=self.j['nodes'];self.ids={o.get('name'):i for i,o in enumerate(self.ns)}
 def arr(self,i):
  a=self.j['accessors'][i];b=self.j['bufferViews'][a['bufferView']];return np.frombuffer(self.b,dtype={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']],count=a['count']*{'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1,'MAT4':16}[a['type']],offset=b.get('byteOffset',0)+a.get('byteOffset',0)).reshape(a['count'],-1)
arms=GL('refs/arms-police.glb');car=GL('refs/vm-rifle-carbine.glb')
if __name__=='__main__':
 for r in [arms,car]:
  print(r.j.keys());print(r.j['materials'])
  print([(i,o.get('name'),o.get('mesh')) for i,o in enumerate(r.ns)])
  print(r.j['skins'])
  for a in r.j.get('animations',[]):
   print(a['name'],len(a['channels']),r.arr(a['samplers'][0]['input'])[[0,-1]].ravel())
  for o in r.ns:
   if o.get('name') in ['hand.R','gun','view','muzzle','port','mag','trigger','slide','chest','hand.L','upper.R','fore.R','part1','Armature']:print(o)
def rot(q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def mat(r=np.eye(3),t=(0,0,0)):
 m=np.eye(4);m[:3,:3]=r;m[:3,3]=t;return m
def xyz(m,p):return np.array(p)@m[:3,:3].T+m[:3,3]
def mats(g,n='',i=0):
 d={}
 if n:
  a=next(a for a in g.j['animations'] if a['name']==n)
  for c in a['channels']:
   t=c['target'];d[t['node'],t['path']]=g.arr(a['samplers'][c['sampler']]['output'])[i].astype(float)
 par={c:j for j,o in enumerate(g.ns) for c in o.get('children',[])}
 out=[]
 for j,o in enumerate(g.ns[:49]):
  get=lambda key:d.get((j,key),o[key])
  m=mat(rot(get('rotation')),np.array(get('translation'))*1000)
  out.append((out[par[j]] if j in par else mat(C))@m)
 return np.array(out)
bind=mats(arms);inv=np.linalg.inv(bind)
def geos(g,m):
 tr=m@inv
 for o in g.ns[49:]:
  p=g.j['meshes'][o['mesh']]['primitives'][0];attr=lambda name:g.arr(p['attributes'][name])
  ps=attr('POSITION')@C.T*1000
  a=np.einsum('ijkm,ij->ikm',tr[attr('JOINTS_0')],attr('WEIGHTS_0'))
  vs=np.einsum('ijk,ik->ij',a[:,:3,:3],ps)+a[:,:3,3]
  yield o['name'],vs,g.arr(p['indices']).reshape(-1,3),attr('TEXCOORD_0')
