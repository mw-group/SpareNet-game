import os,sys,struct,json
sys.path.insert(0,os.path.abspath('refs'))
from control import *
r=bind()
G=np.eye(4);G[:3,:3]=np.stack([X,Z,-Y])
def read(file):
 raw=open(file,'rb').read();size=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+size]),raw[28+size:]
ref,buf=read('refs/sw-gatherer.glb')
joints=ref['skins'][0]['joints'];names=[ref['nodes'][k]['name'] for k in joints]
assert names==list(bones)
def view(i,g=ref,b=buf):
 u=g['bufferViews'][i];k=u.get('byteOffset',0);return b[k:k+u['byteLength']]
def value(i,g=ref,b=buf):
 a=g['accessors'][i];d={5121:'u1',5123:'<u2',5125:'<f4',5126:'<f4'}[a['componentType']]
 return np.frombuffer(view(a['bufferView'],g,b),d).reshape(a['count'],-1)
ib=value(6).reshape(-1,4,4).transpose(0,2,1).astype(float)
def quaternion(q):
 x,y,z,w=norm(q).T
 return np.stack([1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y,2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x,2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y],-1).reshape(-1,3,3)
def channels(a,g=ref,b=buf):
 out={}
 for ch in a['channels']:
  target=ch['target'];sam=a['samplers'][ch['sampler']]
  assert sam['interpolation']=='LINEAR'
  vals=value(sam['output'],g,b).astype(float)
  assert np.allclose(value(sam['input'],g,b)[:,0],np.arange(len(vals))/30)
  out[target['node'],target['path']]=vals
 assert set(i for i,p in out)==set(joints)
 return out
def decode(a,g=ref,b=buf):
 tracks=channels(a,g,b);L=len(next(iter(tracks.values())))
 world={}
 for k,name in zip(joints,names):
  node=g['nodes'][k]
  def get(p,d):return tracks.get((k,p),np.tile(node.get(p,d),(L,1)))
  loc=get('translation',[0]*3);s=get('scale',[1]*3);q=get('rotation',[0,0,0,1])
  assert ((q[1:]*q[:-1]).sum(1)>0).all()
  m=np.tile(np.eye(4),(L,1,1));m[:,:3,:3]=quaternion(q)*s[:,None,:];m[:,:3,3]=loc
  par=bones[name][0];world[name]=world[par]@m if par else m
 return (G.T@(np.stack(list(world.values()),axis=1)@ib)@G)[:,:,:3]
class Hull:
 def __init__(self,mesh):
  self.name=mesh['name'];prim=mesh['primitives'][0]
  a={k:value(i) for k,i in prim['attributes'].items()}
  self.p=a['POSITION']@G[:3,:3]
  self.f=value(prim['indices']).reshape(-1,3).astype(int)
  self.uv=a['TEXCOORD_0'][self.f];self.wt=np.zeros((len(self.p),len(names)))
  for k in range(4):np.add.at(self.wt,(np.arange(len(self.p)),a['JOINTS_0'][:,k]),a['WEIGHTS_0'][:,k])
  self.main=np.array(names)[self.wt.argmax(1)]
m,b=map(Hull,ref['meshes'])
def point(D,n,p=None):
 if p is None:p=r.t[n][0]
 return D[...,names.index(n),:,:]@np.r_[p,1]
starts={a['name']:decode(a)[0] for a in ref['animations'][:2]}
if __name__=='__main__':
 for name,D in starts.items():
  ds=transforms(solve(r,name,0),r)
  for i,n in enumerate(names):
   print(n,point(D,n).round(4),'delta',round(abs(D[i]-ds[i]).max(),5))
  print('tip',point(D,'bundle3',anchor),'min z',deform(m,D)[:,2].min())
  print('eye',D[5].round(3))
