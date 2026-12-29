"""Small glTF 2 writer preserving the reference gun skeleton byte for byte."""
from rig import *
import bake
class File:
 def __init__(self):
  self.d=dict(asset=dict(version='2.0',generator='Blender 5.1 / Canyon Station'),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],materials=[],textures=[],images=[],accessors=[],bufferViews=[])
  self.buf=bytearray()
 def view(self,blob):
  self.buf.extend(b'\x00'*(-len(self.buf)%4))
  a=self.d['bufferViews']
  a.append(dict(buffer=0,byteOffset=len(self.buf),byteLength=len(blob)))
  self.buf.extend(blob)
  return len(a)-1
 def data(self,v,kind=None,typ=5126,bounds=False):
  v=np.array(v,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[typ])
  if v.ndim==1:v=v[:,None]
  assert np.isfinite(v).all()
  a=dict(bufferView=self.view(v.tobytes()),count=len(v),type=kind or ('VEC'+str(v.shape[1]) if v.shape[1]>1 else 'SCALAR'),componentType=typ)
  if bounds:a.update(min=v.min(0).tolist(),max=v.max(0).tolist())
  self.d['accessors'].append(a)
  return len(self.d['accessors'])-1
 def material(self):
  for i,n in enumerate(['Color','Normal','ORM']):
   raw=open('tmp/'+n+'.jpg','rb').read()
   self.d['images'].append(dict(name='Cutlery '+n,mimeType='image/jpeg',bufferView=self.view(raw)))
   self.d['textures'].append(dict(source=i))
  self.d['materials'].append(dict(name='Cutlery',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2)))
 def write(self,path):
  self.d['buffers']=[dict(byteLength=len(self.buf))]
  self.buf.extend(b'\x00'*(-len(self.buf)%4))
  js=json.dumps(self.d,separators=(',',':')).encode()
  js+=b' '*(-len(js)%4)
  with open(path,'wb') as f:
   f.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(self.buf)+28,len(js),b'JSON'))
   f.write(js);f.write(struct.pack('<I4s',len(self.buf),b'BIN\0'));f.write(self.buf)
 def animation(self,folder):
  self.d['animations']=[]
  for act,dur in duration.items():
   animation=dict(name=act,channels=[],samplers=[])
   self.d['animations'].append(animation)
   count=round(dur*60)
   frames=[pose(act,i/count,folder) for i in range(count+1)]
   times=self.data(np.linspace(0,dur,count+1),bounds=True)
   maxangle=(0,0)
   for i in range(49):
    loc=[f[i].translation[:] for f in frames]
    quats=np.array([f[i].to_quaternion()[:] for f in frames])[:,[1,2,3,0]]
    flip=np.sign((quats[1:]*quats[:-1]).sum(1)).cumprod()
    quats[1:]*=flip[:,None]
    step=np.arccos(np.clip((quats[1:]*quats[:-1]).sum(1),-1,1))*360/pi
    maxangle=max(maxangle,(round(float(max(step)),3),i))
    for key,values in [('translation',loc),('rotation',quats)]:
     out=self.data(values)
     animation['channels'].append(dict(sampler=len(animation['samplers']),target=dict(node=i,path=key)))
     animation['samplers'].append(dict(input=times,output=out,interpolation='LINEAR'))
   print(act,'max degrees per frame',maxangle)

def write(b,vm):
 folder=b.who=='R'
 name=('vm-' if vm else 'w-')+'knife-'+('robber' if folder else 'police')
 g=File();d=g.d;g.material();src=bake.data(b)
 if vm:
  d['nodes'].extend(nodes)
  d['skins']=[dict(ref['skins'][0],inverseBindMatrices=g.data(ra(0),'MAT4'))]
  d['scenes'][0]['nodes'].append(0)
  g.animation(folder)
  M=np.array(bind_transform(folder))
 else:
  # Flat on the ground, centre at origin, tip facing Blender -Y (glTF +Z)
  bounds=np.array(b.v)
  c=(bounds.max(0)+bounds.min(0))*.0005
  M=np.array([[0,0,-1,c[2]],[0,1,0,-bounds[:,1].min()*.001],[1,0,0,-c[0]],[0,0,0,1]])
 v=src['pts']*.001@M[:3,:3].T+M[:3,3]
 n=src['n']@M[:3,:3].T
 t=src['t'].copy();t[:,:3]=t[:,:3]@M[:3,:3].T
 uv=src['uv']*[1,-1]+[0,1]
 # Split only UV, normal and tangent discontinuities
 _,ix,ids=np.unique(np.column_stack([v,n,t,uv,src['j']]).astype(np.float32),axis=0,return_index=True,return_inverse=True)
 ids=ids.ravel()
 attrs=dict(POSITION=g.data(v[ix],bounds=True),NORMAL=g.data(n[ix]),TANGENT=g.data(t[ix]),TEXCOORD_0=g.data(uv[ix]))
 ob=dict(name=name,mesh=0)
 if vm:
  joints=np.zeros((len(ix),4),np.uint8);joints[:,0]=src['j'][ix]
  weights=np.zeros((len(ix),4));weights[:,0]=1
  attrs.update(JOINTS_0=g.data(joints,typ=5121),WEIGHTS_0=g.data(weights))
  ob['skin']=0
 pr=dict(material=0,attributes=attrs,indices=g.data(ids[src['tri']].reshape(-1),typ=5123))
 d['meshes'].append(dict(name=name,primitives=[pr]))
 d['scenes'][0]['nodes'].append(len(d['nodes']));d['nodes'].append(ob)
 print(name,'verts',len(ix),'triangles',len(src['tri']),'extents',np.ptp(v,axis=0))
 g.write('out/'+name+'.glb')
