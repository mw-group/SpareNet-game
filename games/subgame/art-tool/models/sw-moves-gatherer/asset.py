"""Skin reader and pose space conversions. Matrices here are in Blender Z up."""
import os,sys,types,json,struct
sys.path.insert(0,os.path.abspath('refs'))
# The periodic interpolator is only needed by the old loops.
sys.modules['rig']=types.SimpleNamespace(curve=None)
from control import *
sys.path.pop(0)
rest=bind()
names=list(bones)
N=names.index
source='refs/sw-gatherer.glb'
output='out/sw-moves-gatherer.glb'
G=np.eye(4);G[:3,:3]=[X,Z,-Y]
def rotation(q):
 x,y,z,w=norm(q).T
 return np.stack([1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y,2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x,2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y],-1).reshape(-1,3,3)
def mat(tr,q,s):
 m=np.tile(np.eye(4),(len(q),1,1));m[:,:3,:3]=rotation(q)*s[:,None,:];m[:,:3,3]=tr
 return m
class Surface:
 def __init__(self,file,mesh):
  p=mesh['primitives'][0]
  a={k:file.read(i) for k,i in p['attributes'].items()}
  self.p=a['POSITION']@G[:3,:3]
  self.f=file.read(p['indices']).reshape(-1,3).astype(int)
  self.uv=a['TEXCOORD_0'][self.f];self.wt=np.zeros((len(self.p),len(names)))
  for k in range(4):np.add.at(self.wt,(np.arange(len(self.p)),a['JOINTS_0'][:,k]),a['WEIGHTS_0'][:,k])
  self.key=np.argmax(self.wt,1)
  self.faces=self.key[self.f]
  # Weld seams only for the shell count.
  ix=np.unique(self.p,axis=0,return_inverse=True)[1].ravel()
  groups=defaultdict(set)
  for f in ix[self.f]:
   for i in f:groups[i].update(f)
  self.shells=[]
  while groups:
   stack=[next(iter(groups))];indices=set()
   while stack:
    i=stack.pop()
    if i in groups:indices.add(i);stack.extend(groups.pop(i))
   self.shells.append(np.where(np.isin(ix,list(indices)))[0])
  self.shells.sort(key=len,reverse=True)
class File:
 def __init__(self,path):
  raw=open(path,'rb').read()
  size=struct.unpack_from('<I',raw,12)[0]
  g=self.g=json.loads(raw[20:20+size]);self.bin=raw[28+size:]
  self.anim={a['name']:a for a in g['animations']}
  self.j=g['skins'][0]['joints']
  assert [g['nodes'][i]['name'] for i in self.j]==names
  self.iv=self.read(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  self.bind=G.T@np.linalg.inv(self.iv)
  self.local=self.tracks(None,1)
  self.body,self.tow=map(lambda m:Surface(self,m),g['meshes'])
 def view(self,i):
  d=self.g['bufferViews'][i];k=d.get('byteOffset',0)
  return self.bin[k:k+d['byteLength']]
 def read(self,i):
  a=self.g['accessors'][i];d={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
  return np.frombuffer(self.view(a['bufferView']),d).reshape(a['count'],-1)
 def tracks(self,n,L,timeline=None,pintrack=None):
  tracks={}
  if n:
   a=self.anim[n]
   for ch in a['channels']:
    target=ch['target'];s=a['samplers'][ch['sampler']]
    assert s['interpolation']=='LINEAR'
    if target['node']==self.j[-1] and target['path']=='translation' and pintrack is not None:
     from pin import at
     x=self.read(s['input'])[:,0].astype(float)*30
     assert np.all(np.diff(x)>0) and abs(x[0])<1e-5 and abs(x[-1]-timeline[-1])<1e-4
     x=x.round(5)
     values=self.read(s['output']).astype(float)
     pintrack.extend((values,x))
     tracks[target['node'],target['path']]=at(values,x,np.asarray(timeline))
     continue
    assert np.allclose(self.read(s['input'])[:,0],np.array(timeline if timeline is not None else np.arange(L))/30,atol=1e-6)
    tracks[target['node'],target['path']]=self.read(s['output']).astype(float)
   assert set(i for i,path in tracks)==set(self.j)
  return {name:tuple(tracks.get((k,p),np.tile(self.g['nodes'][k].get(p,default),(L,1)).astype(float)) for p,default in [('translation',[0]*3),('rotation',[0,0,0,1]),('scale',[1]*3)]) for name,k in zip(names,self.j)}
 def decode(self,n,L,timeline=None,samples=None):
  pinned=[]
  tracks=self.tracks(n,L,timeline,pinned if timeline is not None else None)
  if samples is not None:
   times=np.asarray(timeline)
   idx=np.clip(np.searchsorted(times,samples)-1,0,L-2)
   a=((samples-times[idx])/(times[idx+1]-times[idx]))[:,None]
   for name,(t,q,s) in tracks.items():
    q0=q[idx];q1=q[idx+1]
    theta=np.arccos((norm(q0)*norm(q1)).sum(1).clip(-1,1))[:,None]
    # Spherical interpolation for LINEAR quaternion channels.
    weights=lambda x:x*np.sinc(x*theta/np.pi)/np.sinc(theta/np.pi)
    tracks[name]=(mix(t[idx],t[idx+1],a),q0*weights(1-a)+q1*weights(a),mix(s[idx],s[idx+1],a))
   if pinned:
    from pin import at
    tracks['bundle3']=(at(*pinned,samples),*tracks['bundle3'][1:])
  world={}
  for name in names:
   tr,q,s=tracks[name]
   if samples is None:assert ((q[1:]*q[:-1]).sum(1)>-1e-6).all(),(n,name)
   m=mat(tr,q,s)
   parent=bones[name][0]
   world[name]=world[parent]@m if parent else m
  w=np.stack(list(world.values()),axis=1)
  D=G.T@(w@self.iv)@G
  assert np.max(abs(D[:,0]-np.eye(4)))<1e-5
  return D[:,:,:3]
original=File(source)
m,b=original.body,original.tow
def place(D,n,x=None):
 if x is None:x=rest.t[n][0]
 return D[...,N(n),:,:]@np.r_[x,1]
idle,guard=[original.decode(n,L)[0] for n,L in [('sits',121),('sits2',79)]]
if __name__=='__main__':
 print('shells',list(map(len,m.shells)),list(map(len,b.shells)))
 for n,d,e in zip(names,idle,guard):print(n,place(idle,n).round(3),np.max(abs(d-np.eye(3,4))).round(3),place(guard,n).round(3))
 print('body shell weights')
 for S in m.shells: print(len(S),m.p[S].mean(0).round(2),names[np.bincount(m.key[S]).argmax()])
