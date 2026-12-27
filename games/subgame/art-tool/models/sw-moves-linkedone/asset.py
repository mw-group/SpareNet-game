"""Read the approved file and isolate its immutable geometry/texture/skin prefix.
Check and render by sampling the actual output, including GLTF spherical interpolation."""
import numpy as np,json,struct
source='refs/sw-linkedone.glb'
target='out/sw-moves-linkedone.glb'
def matrix(q):
 x,y,z,w=np.moveaxis(q,-1,0)
 return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
  [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
  [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]]).transpose(2,0,1)
class Asset:
 def __init__(self,path):
  raw=open(path,'rb').read();size=struct.unpack_from('<I',raw,12)[0]
  self.g=g=json.loads(raw[20:20+size]);self.bin=raw[28+size:]
  self.nodes=g['nodes'];skin=g['skins'][0];self.js=skin['joints']
  self.ns=[self.nodes[j]['name'] for j in self.js]
  p={c:j for j,n in enumerate(self.nodes) for c in n.get('children',[])}
  self.parent=[self.js.index(p[j]) if p[j] in self.js else -1 for j in self.js]
  self.inv=self.read(skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
  self.sc=np.array([self.nodes[j].get('scale',[1,1,1]) for j in self.js])[:,None,:]
  mesh=g['meshes'][0]['primitives'][0];atts={k:self.read(i) for k,i in mesh['attributes'].items()}
  pts=atts['POSITION']
  self.pts,self.idx,remap=np.unique(pts,axis=0,return_inverse=True,return_index=True)
  faces=self.read(mesh['indices']).reshape(-1,3)
  self.F=remap.reshape(-1)[faces]
  self.uv=atts['TEXCOORD_0'][faces].astype(float)
  self.P=np.c_[self.pts,np.ones(len(self.idx))]
  self.W=np.zeros((len(self.P),len(self.js)))
  np.add.at(self.W,(np.arange(len(self.P))[:,None],atts['JOINTS_0'][self.idx]),atts['WEIGHTS_0'][self.idx])
  self.jpeg=self.buf(g['images'][0]['bufferView'])
  self.anim={}
  for an in g['animations']:
   times=np.round(self.read(an['samplers'][0]['input']).ravel().astype(float)*30,4)
   rot=np.zeros((len(times),len(self.js),4));loc=np.zeros((len(times),len(self.js),3))
   for i,j in enumerate(self.js):loc[:,i]=self.nodes[j].get('translation',[0,0,0])
   todo=set(self.js)
   for ch in an['channels']:
    sm=an['samplers'][ch['sampler']]
    assert sm['interpolation']=='LINEAR'
    assert np.allclose(self.read(sm['input']).ravel()*30,times,atol=.0001)
    j=ch['target']['node'];ix=self.js.index(j)
    if ch['target']['path']=='rotation':
     rot[:,ix]=self.read(sm['output']);todo.remove(j)
    else:
     assert ch['target']['path']=='translation' and self.ns[ix]=='hips'
     loc[:,ix]=self.read(sm['output'])
   assert not todo and np.allclose(rot[:,0],rot[0,0]) and np.allclose(loc[:,0],0)
   assert np.all(np.diff(times)>0) and np.max(abs(np.linalg.norm(rot,axis=2)-1))<1e-5
   self.anim[an['name']]=times,rot,loc
 def buf(self,i):
  view=self.g['bufferViews'][i];a=view.get('byteOffset',0);return self.bin[a:a+view['byteLength']]
 def read(self,i):
  a=self.g['accessors'][i]
  return np.frombuffer(self.buf(a['bufferView']),{5123:'<u2',5121:'u1',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
 def sample(self,name,t,detail=False):
  times,rot,loc=self.anim[name]
  i=min(len(times)-2,max(0,times.searchsorted(t,side="right")-1))
  u=np.clip((t-times[i])/(times[i+1]-times[i]),0,1)
  a,b=rot[i],rot[i+1]
  ab=(a*b).sum(1,keepdims=True)
  b=np.where(ab<0,-b,b)
  ang=np.maximum(np.arccos(np.clip(abs(ab),0,1)),1e-8)
  q=(a*np.sin((1-u)*ang)+b*np.sin(u*ang))/np.sin(ang)
  q/=np.linalg.norm(q,axis=1,keepdims=True)
  w=np.tile(np.eye(4),(len(q),1,1))
  w[:,:3,:3]=matrix(q)*self.sc
  w[:,:3,3]=(1-u)*loc[i]+u*loc[i+1]
  for k,p in enumerate(self.parent):
   if p>=0:w[k]=w[p]@w[k]
  pal=w@self.inv
  # linear skinning at the original (welded) positions
  V=np.einsum('ijk,ik->ij',(self.W@pal[:,:3,:].reshape(len(q),12)).reshape(-1,3,4),self.P)
  V=V[:,[0,2,1]]*[1000,-1000,1000]
  if not detail:return V
  return V,dict(zip(self.ns,w[:,[0,2,1],3]*[1000,-1000,1000])),q
