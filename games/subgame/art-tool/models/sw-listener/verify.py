"""Read the delivered skin and run forward kinematics without opening Blender."""
import io,json,struct
import numpy as np
from PIL import Image
from collections import defaultdict
from gesture import roles,pose,skin
def transform(r,t,s):
 x,y,z,w=r
 rot=np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],
  [2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],
  [2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])
 m=np.eye(4);m[:3,:3]=rot*s;m[:3,3]=t
 return m
class Reader:
 def __init__(self,path='out/sw-listener.glb'):
  with open(path,'rb') as fp:
   assert fp.read(4)==b'glTF'
   fp.seek(12);n,_=struct.unpack('<II',fp.read(8));g=json.loads(fp.read(n))
   size,_=struct.unpack('<II',fp.read(8));binary=fp.read(size)
  self.g=g
  def buf(i):
   v=g['bufferViews'][i];o=v.get('byteOffset',0);return binary[o:o+v['byteLength']]
  def array(i):
   a=g['accessors'][i];k=a['componentType']
   return np.frombuffer(buf(a['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[k],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
  assert len(g['meshes'])==1 and len(g['skins'])==1 and len(g['images'])==1 and len(g['textures'])==1
  assert not any(k in g for k in ['cameras','lights']) and 'extensionsRequired' not in g
  assert g['images'][0]['mimeType']=='image/jpeg'
  self.ink=np.asarray(Image.open(io.BytesIO(buf(g['images'][0]['bufferView']))))
  assert self.ink.shape==(1024,1024,3)
  s=g['skins'][0]
  self.j=s['joints'];self.nodes=g['nodes']
  self.bones=[self.nodes[i]['name'] for i in self.j]
  assert set(self.bones)==set(roles)
  self.ibm=array(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
  p=g['meshes'][0]['primitives'][0];at=p['attributes']
  assert set(at)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'} and 'targets' not in p
  self.xyz=array(at['POSITION']).astype(float)
  self.P=self.xyz[:,[0,2,1]]*1000
  self.F=array(p['indices']).reshape(-1,3).astype(int)
  self.UV=array(at['TEXCOORD_0'])[self.F].astype(float)*1024
  self.joints=array(at['JOINTS_0'])
  self.weights=array(at['WEIGHTS_0']).astype(float)
  assert np.allclose(self.weights.sum(1),1,atol=1e-6)
  self.W=[{self.bones[i]:t for i,t in zip(row,v) if t>0} for row,v in zip(self.joints,self.weights)]
  self.keys={}
  for a in g['animations']:
   name=a['name'];n={'listens':120,'uneasy':72}[name]
   table={}
   for c in a['channels']:
    target=c['target'];q=target['node'];s=a['samplers'][c['sampler']]
    assert s['interpolation']=='LINEAR' and np.allclose(array(s['input']).ravel(),np.arange(n+1)/30,atol=1e-6)
    m=array(s['output']).astype(float)
    assert np.allclose(m[0],m[-1],atol=2e-6)
    assert np.max(abs((m[1]-m[0])-(m[-1]-m[-2])))<1.e-5
    if self.nodes[q]['name']=='root':assert np.all(m==m[:1])
    table[q,target['path']]=m
   assert len(table)==len(roles)*2
   self.keys[name]=table
 def frame(self,name,i):
  table=self.keys[name];T={}
  def step(j,m):
   a=self.nodes[j]
   m=m@transform(table[j,'rotation'][i],table[j,'translation'][i],a.get('scale',[1,1,1]))
   T[j]=m
   for k in a.get('children',[]):step(k,m)
  step(self.j[self.bones.index('root')],np.eye(4))
  transforms=np.stack([T[j] for j in self.j])@self.ibm
  q=np.einsum('ilk,iljk,il->ij',np.broadcast_to(np.c_[self.xyz,np.ones(len(self.xyz))][:,None],(len(self.P),4,4)),transforms[self.joints],self.weights)
  return q[:,[0,2,1]]*1000
 def hard(self,n,t=0):return skin(self.P,self.W,pose(n,t))
 def verify(self):
  pos,ix=np.unique(self.P,axis=0,return_inverse=True);f=ix[self.F]
  edges=defaultdict(set);adj=defaultdict(set)
  for a,b,c in f:
   for u,v in [(a,b),(b,c),(c,a)]:
    edges[min(u,v),max(u,v)].add((u,v));adj[u].add(v)
  assert all(len(q)==2 for q in edges.values())
  seen={0};q=[0]
  for j in q:
   for k in adj[j]-seen:seen.add(k);q.append(k)
  assert len(seen)==len(pos)
  print(len(self.F),'triangles',len(self.P),'packed vertices',len(pos),'welded; 1 manifold component. Bounds',pos.min(0),pos.max(0))
  for n in self.keys:
   frames=len(next(iter(self.keys[n].values())))
   err=max(abs(self.frame(n,i)-self.hard(n,i)).max() for i in range(frames))
   print(n,frames,'max error',round(err,6),'mm')
   assert err<.02
if __name__=='__main__':Reader().verify()
