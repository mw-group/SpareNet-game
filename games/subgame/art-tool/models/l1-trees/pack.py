"""A small deterministic GLB writer. Preserve UV seams without splitting normals,
and include the original atlas bytes instead of re-encoding per object."""
import json,struct,os
from pathlib import Path
import numpy as np
from sculpt import build
limits={'oak':340,'oak-far':50,'pine':220,'pine-far':48,'birch':270,'birch-far':40,'old':2200,'old-far':220,'snag':420,'snag-far':48,'briar':1600,'briar-far':260,'bush':130}
def write(name,p,tri,uv,normals=None):
 assert len(tri)<=limits[name]
 p=np.array(p,float)
 tri=np.array(tri,int)
 uv=np.array(uv,float)
 if normals is None:
  a,b,c=p[tri].transpose(1,0,2)
  cross=np.cross(b-a,c-a)
  normals=np.zeros_like(p)
  for t in tri.T:np.add.at(normals,t,cross)
  normals/=np.linalg.norm(normals,axis=1,keepdims=True)
 normals=np.array(normals,float)
 pos=p[:,[0,2,1]]*[1,1,-1]
 normal=normals[:,[0,2,1]]*[1,1,-1]
 assert np.all(np.isfinite(normal))
 vert={}
 for idx,tex in zip(tri.ravel(),uv.reshape(-1,2)):vert.setdefault((idx,*tex),len(vert))
 indices=[vert[(idx,*tex)] for idx,tex in zip(tri.ravel(),uv.reshape(-1,2))]
 vi,u,v=np.float64(list(vert)).T
 vi=vi.astype(int)
 views=[];acc=[];data=bytearray()
 def blob(b,t=0):
  d=dict(buffer=0,byteOffset=len(data),byteLength=len(b))
  if t:d['target']=t
  views.append(d);data.extend(b);data.extend(b'\0'*(-len(data)%4))
  return len(views)-1
 for i,(a,t) in enumerate([(pos[vi],'VEC3'),(normal[vi],'VEC3'),(np.stack([u,1-v],1),'VEC2'),(indices,'SCALAR')]):
  a=np.array(a,'<u2' if i==3 else '<f4')
  ac=dict(bufferView=blob(a.tobytes(),34963 if i==3 else 34962),componentType=5123 if i==3 else 5126,count=len(a),type=t)
  if not i:ac.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  acc.append(ac)
 img=blob(Path('tmp/set.jpg').read_bytes())
 glb=dict(asset=dict(version='2.0',generator='Green Valley / pack.py'),scene=0,scenes=[dict(nodes=[0])],
  nodes=[dict(name='hard',mesh=0)],meshes=[dict(name='hard',primitives=[dict(attributes=dict(POSITION=0,NORMAL=1,TEXCOORD_0=2),material=0,indices=3)])],
  materials=[dict(name='set',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1),extensions=dict(KHR_materials_unlit={}))],extensionsUsed=['KHR_materials_unlit'],
  textures=[dict(sampler=0,source=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)],
  images=[dict(name='set',mimeType='image/jpeg',bufferView=img)],accessors=acc,bufferViews=views,buffers=[dict(byteLength=len(data))])
 meta=json.dumps(glb,separators=(',',':')).encode();meta+=b' '*(-len(meta)%4)
 full=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(data),len(meta),b'JSON')+meta+struct.pack('<I4s',len(data),b'BIN\0')+data
 Path('out/'+name+'.glb').write_bytes(full)
if __name__=='__main__':
 for n in limits:
  s=build(n);write(n,s.p,s.f,s.uv)
