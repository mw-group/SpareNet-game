"""Write Blender's skinned triangles. Copy the original skin transforms and sampled animation accessors losslessly."""
from copy import deepcopy
src=Glb('refs/rider-suzu.glb')
j=deepcopy(src.j)
j['asset']={'version':'2.0','generator':'Blender 5.1 / Windbend'}
j['bufferViews']=[];j['accessors']=[]
buf=bytearray()
def pad():
 buf.extend(bytes((-len(buf))%4))
def block(raw,target=None):
 pad()
 v={'buffer':0,'byteOffset':len(buf),'byteLength':len(raw)}
 if target:v['target']=target
 j['bufferViews'].append(v)
 buf.extend(raw)
 return len(j['bufferViews'])-1
def data(a,ty,ct=5126,target=None,bounds=False):
 arr=np.array(a,dtype={5126:'<f4',5121:'u1',5123:'<u2'}[ct])
 assert np.isfinite(arr).all()
 acc={'bufferView':block(arr.tobytes(),target),'type':ty,'componentType':ct,'count':len(a)}
 if bounds:
  arr=arr.reshape(len(a),-1)
  acc.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
 j['accessors'].append(acc)
 return len(j['accessors'])-1
smap={}
def retain(i,include_range=False):
 if i not in smap:
  smap[i]=data(src.acc(i),src.j['accessors'][i]['type'],bounds=include_range)
 return smap[i]
for sk in j['skins']:sk['inverseBindMatrices']=retain(sk['inverseBindMatrices'])
for a in j['animations']:
 for sm in a['samplers']:
  sm['input']=retain(sm['input'],True)
  sm['output']=retain(sm['output'])
boneidx={j['nodes'][i]['name']:k for k,i in enumerate(j['skins'][0]['joints'])}
def yup(co):return (co[0],co[2],-co[1])
for item in j['meshes']:
 ob=obj[item['name']];me=ob.data
 ids={};tri=[];po=[];no=[];uv=[];joint=[];wg=[]
 for poly in me.polygons:
  assert len(poly.loop_indices)==3
  for i in poly.loop_indices:
   li=me.loops[i]
   v=me.vertices[li.vertex_index]
   norm=yup(me.corner_normals[i].vector)
   a,b=me.uv_layers.active.data[i].uv
   key=(li.vertex_index,norm,a,b)
   if key not in ids:
    ids[key]=len(ids)
    po.append(yup(v.co));no.append(norm);uv.append((a,1-b))
    wt=sorted([(g.weight,boneidx[ob.vertex_groups[g.group].name]) for g in v.groups if g.weight>0],reverse=True)
    assert 1<=len(wt)<=4 and abs(sum(w for w,q in wt)-1)<.0001
    wt+=[(0.,0)]*(4-len(wt));wg.append([w for w,q in wt]);joint.append([q for w,q in wt])
   tri.append(ids[key])
 prim=item['primitives'][0]
 prim['attributes']={'POSITION':data(po,'VEC3',5126,34962,True),'NORMAL':data(no,'VEC3',5126,34962),'TEXCOORD_0':data(uv,'VEC2',5126,34962),'JOINTS_0':data(joint,'VEC4',5121,34962),'WEIGHTS_0':data(wg,'VEC4',5126,34962)}
 prim['indices']=data(tri,'SCALAR',5123,34963)
print('Texture',tex.size[:])
j['images']=[{'bufferView':block(open('tmp/suzu.jpg','rb').read()),'mimeType':'image/jpeg','name':'Suzu'}]
j['textures']=[{'sampler':0,'source':0}]
j['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':33071,'wrapT':33071}]
j['extensionsUsed']=['KHR_materials_unlit']
for mat in j['materials']:
 mat.pop('emissiveFactor',None)
 mat['pbrMetallicRoughness']={'baseColorTexture':{'index':0},'metallicFactor':0}
 mat['extensions']={'KHR_materials_unlit':{}}
pad();j['buffers']=[{'byteLength':len(buf)}]
txt=json.dumps(j,separators=(',',':')).encode()
txt+=b' '*((-len(txt))%4)
dest='out/lh-windbend-rider-suzu.glb'
with open(dest,'wb') as f:
 f.write(struct.pack('<4sIII4s',b'glTF',2,len(txt)+len(buf)+28,len(txt),b'JSON'))
 f.write(txt);f.write(struct.pack('<I4s',len(buf),b'BIN\0'));f.write(buf)
exec(open('verify.py').read())
