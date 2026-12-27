"""Evaluate exported skin matrices independently of Blender, including the bind transform."""
import json,struct,io
from PIL import Image
from control import *
raw=open('out/sw-gatherer.glb','rb').read()
size=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+size]);buf=raw[28+size:]
def view(i):
 u=g['bufferViews'][i];k=u.get('byteOffset',0)
 return buf[k:k+u['byteLength']]
def value(i):
 a=g['accessors'][i];d={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
 return np.frombuffer(view(a['bufferView']),d).reshape(a['count'],-1)
img=Image.open(io.BytesIO(view(g['images'][0]['bufferView'])))
assert img.format=='JPEG' and img.size==(1024,1024)
atlas=np.asarray(img.convert('L'))
skin=g['skins'][0];joints=skin['joints']
ib=value(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
G=np.eye(4);G[:3,:3]=np.stack([X,Z,-Y])
names=[g['nodes'][k]['name'] for k in joints]
assert names==list(bones)
trans={};keys=np.load('tmp/keys.npz')
def quaternion(q):
 x,y,z,w=norm(q).T
 return np.stack([1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y,2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x,2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y],-1).reshape(-1,3,3)
def decode(a):
 n=a['name'];L=duration[n]+1;tracks={}
 for ch in a['channels']:
  target=ch['target'];sam=a['samplers'][ch['sampler']]
  assert sam['interpolation']=='LINEAR'
  assert np.allclose(value(sam['input'])[:,0],np.arange(L)/30)
  tracks[target['node'],target['path']]=value(sam['output']).astype(float)
 assert set(i for i,path in tracks)==set(joints)
 world={}
 for k,name in zip(joints,names):
  node=g['nodes'][k]
  def read(p,default):return tracks.get((k,p),np.tile(node.get(p,default),(L,1)))
  loc=read('translation',[0]*3);s=read('scale',[1]*3);q=read('rotation',[0,0,0,1])
  assert ((q[1:]*q[:-1]).sum(1)>0).all()
  m=np.tile(np.eye(4),(L,1,1));m[:,:3,:3]=quaternion(q)*s[:,None,:];m[:,:3,3]=loc
  parent=bones[name][0]
  world[name]=world[parent]@m if parent else m
 s=G.T@(np.stack(list(world.values()),axis=1)@ib)@G
 assert np.max(abs(s[:,0]-np.eye(4)))<1e-5
 d=np.abs(s[:,:,:3]-keys[n])
 error=d.max()
 tip=s[:,names.index('bundle3')]@np.r_[anchor,1]
 seam=np.max(abs(np.delete(s[0]-s[-1],names.index('drum'),axis=0)))
 print(n,round((L-1)/30,3),'sec','max matrix error',error,'at',names[np.unravel_index(d.argmax(),d.shape)[1]],'anchor',np.linalg.norm(tip[:,:3]-anchor,axis=1).max(),'loop',seam,flush=True)
 assert error<.00004 and seam<.00001
 return s[:,:,:3]
for a in g['animations']:trans[a['name']]=decode(a)
class Hull:
 def __init__(self,mesh):
  self.name=mesh['name']
  prim=mesh['primitives'][0]
  a={k:value(i) for k,i in prim['attributes'].items()}
  assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
  self.p=a['POSITION']@G[:3,:3]
  self.f=value(prim['indices']).reshape(-1,3).astype(int)
  self.uv=a['TEXCOORD_0'][self.f];self.wt=np.zeros((len(self.p),len(names)))
  for k in range(4):np.add.at(self.wt,(np.arange(len(self.p)),a['JOINTS_0'][:,k]),a['WEIGHTS_0'][:,k])
  assert np.allclose(self.wt.sum(1),1)
  print(mesh['name'],len(self.f),'triangles',self.p.min(0),self.p.max(0),'max joints',(self.wt>0).sum(1).max())
m,b=map(Hull,g['meshes'])
def frame(name='sits',t=0,show=True,world=False):
 D=trans[name][t] if name in trans else keys[name]
 P=deform(m,D);F=m.f;uv=m.uv
 if show:
  P=np.vstack([P,deform(b,D)]);F=np.vstack([F,b.f+len(m.p)]);uv=np.vstack([uv,b.uv])
 if world:P=P@rot(Z,90*t/duration[name]).T
 return P,F,uv
if __name__=='__main__':
 for n in duration:
  P=np.array([frame(n,i)[0] for i in range(duration[n]+1)])
  print('min z',P[:,:,2].min(),'max delta per frame',np.linalg.norm(np.diff(P,axis=0),axis=2).max(),'max acceleration',np.linalg.norm(np.diff(P,2,axis=0),axis=2).max())
