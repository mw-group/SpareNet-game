# Retain original sampled channels exactly, even single-key STEP tracks and start time offsets.
# Write Blender loop UVs, normals, weights and indices in the source skeleton's joint order.
outpath='out/lh-windbend-rider-nagi.glb'
doc,refbin=read('refs/rider-nagi.glb')
doc['asset']={'version':'2.0','generator':'Blender 5.1 / Nagi'}
buf=bytearray()
vi=doc['bufferViews'];ai=doc['accessors']
doc['bufferViews']=[];doc['accessors']=[]
def buffer(data):
 buf.extend(b'\x00'*(-len(buf)%4))
 doc['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(data)})
 buf.extend(data)
 return len(doc['bufferViews'])-1
def accessor(ar,typ,ct,minmax=False):
 obj={'bufferView':buffer(ar.tobytes()),'componentType':ct,'count':len(ar),'type':typ}
 if minmax:obj.update(min=ar.min(0).reshape(-1).tolist(),max=ar.max(0).reshape(-1).tolist())
 doc['accessors'].append(obj)
 return len(doc['accessors'])-1
def copyacc(i):
 a=ai[i]
 view=vi[a['bufferView']]
 b=view.get('byteOffset',0)
 obj={**a,'bufferView':buffer(refbin[b:b+view['byteLength']])}
 if obj['type']=='SCALAR':
  t=acc(({'accessors':ai,'bufferViews':vi},refbin),i)
  obj.update(min=[float(t.min())],max=[float(t.max())])
 doc['accessors'].append(obj)
 return len(doc['accessors'])-1
skin=doc['skins'][0]
skin['inverseBindMatrices']=copyacc(skin['inverseBindMatrices'])
bn={doc['nodes'][k]['name']:i for i,k in enumerate(skin['joints'])}
for act in doc['animations']:
 for sampler in act['samplers']:
  for k in ['input','output']:sampler[k]=copyacc(sampler[k])
doc['images']=[{'bufferView':buffer(open('tmp/Nagi.jpg','rb').read()),'mimeType':'image/jpeg','name':'Nagi'}]
doc['textures']=[{'source':0}]
doc['materials']=[];doc['meshes']=[]
def yup(v):return v.x,v.z,-v.y
for mid,o in enumerate(new):
 mesh=o.data
 mat=o.data.materials[0]
 doc['materials'].append({'name':mat.name,'doubleSided':True,'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.78}})
 ids=[];pos=[];nor=[];uvs=[];joints=[];weights=[];lut={}
 for loop,uv in zip(mesh.loops,mesh.uv_layers.active.data):
  ind=loop.vertex_index
  vt=mesh.vertices[ind]
  val=(uv.uv.x,1-uv.uv.y)
  key=(ind,*val)
  if key not in lut:
   lut[key]=len(lut)
   pos.append(yup(vt.co))
   nor.append(yup(vt.normal))
   uvs.append(val)
   influences=sorted([(g.weight,bn[o.vertex_groups[g.group].name]) for g in vt.groups],reverse=True)
   assert 1<=len(influences)<=4 and abs(sum(v for v,k in influences)-1)<1e-5
   influences+=[(0,0)]*(4-len(influences))
   joints.append([k for v,k in influences]);weights.append([v for v,k in influences])
  ids.append(lut[key])
 attrs={'POSITION':accessor(np.array(pos,'<f4'),'VEC3',5126,True),'NORMAL':accessor(np.array(nor,'<f4'),'VEC3',5126),'TEXCOORD_0':accessor(np.array(uvs,'<f4'),'VEC2',5126),'JOINTS_0':accessor(np.array(joints,'u1'),'VEC4',5121),'WEIGHTS_0':accessor(np.array(weights,'<f4'),'VEC4',5126)}
 doc['meshes'].append({'name':o.name,'primitives':[{'attributes':attrs,'material':mid,'indices':accessor(np.array(ids,'<u2'),'SCALAR',5123)}]})
buf.extend(b'\x00'*(-len(buf)%4))
doc['buffers']=[{'byteLength':len(buf)}]
raw=json.dumps(doc,separators=(',',':')).encode()
raw+=b' '*(-len(raw)%4)
open(outpath,'wb').write(struct.pack('<4sIIII',b'glTF',2,28+len(raw)+len(buf),len(raw),0x4e4f534a)+raw+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
