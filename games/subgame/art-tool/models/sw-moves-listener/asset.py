"""Thin GLB reader for the accepted skin. Also used for independent playback.
No exporter pass over the meshes, weights, inverse binds, or embedded JPEG."""
import json,struct,io
import numpy as np
from motion import clips
path='out/sw-moves-listener.glb'
ref='refs/sw-listener.glb'
def trs(q,t,s):
 x,y,z,w=q/np.linalg.norm(q)
 m=np.eye(4)
 m[:3,:3]=np.array([[1-2*y*y-2*z*z,2*x*y-2*z*w,2*x*z+2*y*w],
  [2*x*y+2*z*w,1-2*x*x-2*z*z,2*y*z-2*x*w],
  [2*x*z-2*y*w,2*y*z+2*x*w,1-2*x*x-2*y*y]])*s
 m[:3,3]=t
 return m
class Asset:
 def __init__(self,filename=ref):
  with open(filename,'rb') as f:
   magic,num,length,n,chunk=struct.unpack('<4sIII4s',f.read(20))
   assert magic==b'glTF' and num==2 and chunk==b'JSON'
   self.g=g=json.loads(f.read(n))
   size,chunk=struct.unpack('<I4s',f.read(8))
   self.buf=bytearray(f.read(size))
   assert length==f.tell() and chunk==b'BIN\0'
  self.nodes=g['nodes'];self.idx={j['name']:i for i,j in enumerate(self.nodes)}
  sk=g['skins'][0]
  self.j=sk['joints'];self.bones=[self.nodes[b]['name'] for b in self.j]
  self.ibm=self.array(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)
  prim=g['meshes'][0]['primitives'][0];attrs=prim['attributes']
  self.xyz=self.array(attrs['POSITION']).astype(float)
  self.P=self.xyz[:,[0,2,1]]*1000.
  self.F=self.array(prim['indices']).reshape(-1,3).astype(int)
  self.uv=self.array(attrs['TEXCOORD_0']).astype(float);self.UV=self.uv[self.F]*1024.
  self.jpeg=bytes(self.view(g['images'][0]['bufferView']))
  self.joints=self.array(attrs['JOINTS_0']);self.weights=self.array(attrs['WEIGHTS_0']).astype(float)
  self.W=[{self.bones[i]:w for i,w in zip(j,v) if w>0} for j,v in zip(self.joints,self.weights)]
  self.mix=np.array([[a.get(n,0) for n in self.bones] for a in self.W])
  self.pos=np.c_[self.xyz,np.ones(len(self.xyz))]
  self.data={};self.times={}
  for a in g['animations']:
   name=a['name'];self.data[name]=d={}
   for c in a['channels']:
    sm=a['samplers'][c['sampler']]
    assert sm['interpolation']=='LINEAR'
    tm=self.array(sm['input']).ravel().astype(float)*30
    assert np.all(np.diff(tm)>0) and np.array_equal(self.times.setdefault(name,tm),tm)
    targ=c['target'];key=targ['node'],targ['path']
    d[key]=self.array(sm['output']).astype(float)
    assert len(d[key])==len(tm)
   assert len(d)==2*len(self.bones)
 def view(self,i):
  a=self.g['bufferViews'][i];k=a.get('byteOffset',0)
  return self.buf[k:k+a['byteLength']]
 def array(self,i):
  a=self.g['accessors'][i]
  return np.frombuffer(self.view(a['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 def texture(self):
  from PIL import Image
  self.ink=np.asarray(Image.open(io.BytesIO(self.jpeg)))
  return self
 def palette(self,name,t):
  tm=self.times[name];d=self.data[name]
  k=np.clip(np.searchsorted(tm,t)-1,0,len(tm)-2)
  r=np.clip((t-tm[k])/(tm[k+1]-tm[k]),0,1)
  if abs(tm[k]-t)<.00002:r=0
  if abs(tm[k+1]-t)<.00002:r=1
  tree={}
  def descend(i,m):
   a=self.nodes[i];u,v=d[i,'translation'][k:k+2];q,p=d[i,'rotation'][k:k+2]
   if q@p<0:p=-p
   theta=np.arccos(np.clip(q@p,-1,1))
   z=(1-r)*q+r*p if theta<.001 else (np.sin((1-r)*theta)*q+np.sin(r*theta)*p)/np.sin(theta)
   tree[i]=m@trs(z,(1-r)*u+r*v,a.get('scale',[1,1,1]))
   for j in a.get('children',[]):descend(j,tree[i])
  descend(self.idx['root'],np.eye(4))
  return np.stack([tree[i] for i in self.j])@self.ibm
 def deform(self,mats):
  skin=(self.mix@mats.reshape(-1,16)).reshape(-1,4,4)
  return np.einsum('ijk,ik->ij',skin,self.pos)[:,[0,2,1]]*1000.
 def frame(self,n,t):return self.deform(self.palette(n,t))
 def clear(self):
  g=self.g
  assert [s['name'] for s in g['animations']]==['listens','uneasy']
  assert g['skins'][0]['inverseBindMatrices']==6 and g['images'][0]['bufferView']==6
  self.buf=self.buf[:g['bufferViews'][8]['byteOffset']]
  g['bufferViews']=g['bufferViews'][:8];g['accessors']=g['accessors'][:7]
  g['animations']=[]
 def append(self,values,kind):
  a=np.asarray(values,dtype='<f4')
  spec=dict(bufferView=len(self.g['bufferViews']),type=kind,count=len(a),componentType=5126)
  if kind=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
  self.g['bufferViews'].append(dict(buffer=0,byteOffset=len(self.buf),byteLength=a.nbytes))
  self.buf.extend(a.tobytes())
  self.g['accessors'].append(spec)
  return len(self.g['accessors'])-1
 def animation(self,name,times,tracks):
  a=dict(name=name,channels=[],samplers=[])
  src=self.append(times/30.,'SCALAR')
  for (i,key),vals in tracks.items():
   a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=i,path=key)))
   a['samplers'].append(dict(input=src,output=self.append(vals,'VEC4' if key=='rotation' else 'VEC3'),interpolation='LINEAR'))
  self.g['animations'].append(a)
 def save(self):
  self.g['buffers'][0]['byteLength']=len(self.buf)
  raw=json.dumps(self.g,separators=(',',':')).encode()
  raw+=b' '*(-len(raw)%4)
  with open(path,'wb') as f:
   f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(self.buf),len(raw),b'JSON')+raw+struct.pack('<I4s',len(self.buf),b'BIN\0')+self.buf)
