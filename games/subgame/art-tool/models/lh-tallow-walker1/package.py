"""Serialize the Blender mesh streams into the reference rig, retaining original sampled actions."""
import json,struct,os
import numpy as np
import bpy
from pathlib import Path
OUT='out/lh-tallow-walker1.glb'
SRC='refs/walker1.glb'
def read(path):
 raw=Path(path).read_bytes()
 magic,ver,length,n,typ=struct.unpack_from('<4s4I',raw)
 assert magic==b'glTF' and ver==2 and len(raw)==length
 return json.loads(raw[20:20+n]),raw[28+n:]
def data(doc,raw,idx):
 acc=doc['accessors'][idx];view=doc['bufferViews'][acc['bufferView']]
 offset=view.get('byteOffset',0)+acc.get('byteOffset',0)
 typecode={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[acc['componentType']]
 components={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[acc['type']]
 return np.frombuffer(raw,typecode,count=acc['count']*components,offset=offset).reshape(-1,components)
def export():
 doc,old=read(SRC)
 raw=bytearray();acc=[];views=[]
 def append(blob,target=None):
  while len(raw)%4:raw.append(0)
  d={'buffer':0,'byteLength':len(blob),'byteOffset':len(raw)}
  if target:d['target']=target
  views.append(d);raw.extend(blob)
  return len(views)-1
 def add(array,typ=5126,limits=False,target=None):
  a=np.array(array,dtype={5126:'<f4',5123:'<u2',5121:'u1'}[typ])
  n=a.shape[1] if a.ndim>1 else 1
  item={'bufferView':append(a.tobytes(),target),'componentType':typ,'count':len(a),'type':{1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4',16:'MAT4'}[n]}
  if limits:item.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  acc.append(item)
  return len(acc)-1
 keys={}
 def keep(k):
  if k not in keys:
   oldacc=doc['accessors'][k]
   keys[k]=add(data(doc,old,k),oldacc['componentType'])
   for key in ['min','max']:
    if key in oldacc:acc[keys[k]][key]=oldacc[key]
  return keys[k]
 for skin in doc['skins']:
  skin['inverseBindMatrices']=keep(skin['inverseBindMatrices'])
 for a in doc['animations']:
  for samp in a['samplers']:
   samp['input']=keep(samp['input'])
   samp['output']=keep(samp['output'])
 bones={doc['nodes'][k]['name']:j for j,k in enumerate(doc['skins'][0]['joints'])}
 for mi,mesh in enumerate(doc['meshes']):
  ob=bpy.data.objects[mesh['name']];me=ob.data
  pos=[];norm=[];tex=[];joints=[];weights=[];indices=[];seen={}
  assert ob.parent.name=='walker1' and ob.type=='MESH'
  # Mesh and armature transforms are identity. Blender -Y becomes glTF +Z.
  for f in me.polygons:
   assert len(f.vertices)==3
   for li in f.loop_indices:
    idx=me.loops[li].vertex_index
    uv=me.uv_layers.active.data[li].uv
    key=(idx,uv.x,uv.y)
    if key not in seen:
     seen[key]=len(pos)
     v=me.vertices[idx]
     pos.append((v.co.x,v.co.z,-v.co.y))
     norm.append((v.normal.x,v.normal.z,-v.normal.y))
     tex.append((uv.x,1-uv.y))
     wg=sorted([(g.weight,bones[ob.vertex_groups[g.group].name]) for g in v.groups if g.weight>0],reverse=True)
     assert 1<=len(wg)<=4
     total=sum(w for w,j in wg)
     assert abs(total-1)<1e-5
     weights.append([w/total for w,j in wg]+[0]*(4-len(wg)))
     joints.append([j for w,j in wg]+[0]*(4-len(wg)))
    indices.append(seen[key])
  at={name:add(vals,typ,name=='POSITION',34962) for name,vals,typ in [('POSITION',pos,5126),('NORMAL',norm,5126),('TEXCOORD_0',tex,5126),('JOINTS_0',joints,5121),('WEIGHTS_0',weights,5126)]}
  mesh['primitives']=[dict(attributes=at,indices=add(indices,5123,False,34963),material=mi)]
  doc['materials'][mi]=dict(name=me.materials[0].name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))
 doc['images']=[dict(name='Beeswax',bufferView=append(Path('tmp/paint.jpg').read_bytes()),mimeType='image/jpeg')]
 doc['textures']=[dict(source=0)]
 doc['accessors']=acc;doc['bufferViews']=views;doc['buffers']=[dict(byteLength=len(raw))]
 while len(raw)%4:raw.append(0)
 meta=json.dumps(doc,separators=(',',':')).encode('utf-8')
 while len(meta)%4:meta+=b' '
 Path(OUT).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(meta)+len(raw),len(meta),0x4e4f534a)+meta+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
