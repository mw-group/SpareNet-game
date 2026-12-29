"""Write evaluated Blender data, preserving the source animation streams without resampling."""
from pathlib import Path
import struct,json,copy
import numpy as np
def glb(file):
 raw=Path(file).read_bytes()
 assert raw[:4]==b'glTF' and struct.unpack_from('<I',raw,8)[0]==len(raw)
 n=struct.unpack_from('<I',raw,12)[0]
 return json.loads(raw[20:20+n]),raw[28+n:]
def viewbytes(g,buf,id):
 v=g['bufferViews'][id];p=v.get('byteOffset',0)
 return buf[p:p+v['byteLength']]
def extract(ob,lod):
 me=ob.data;me.calc_loop_triangles()
 xyz=np.array([tuple(v.co) for v in me.vertices],np.float32)
 normal=np.array([tuple(v.normal) for v in me.vertices],np.float32)
 uv=np.empty(len(me.loops)*2,np.float32);me.uv_layers[0].data.foreach_get('uv',uv)
 uv=uv.reshape(-1,2);uv[:,1]=1-uv[:,1]
 joints=np.zeros((len(xyz),4),np.uint8);weights=np.zeros((len(xyz),4),np.float32)
 for i,v in enumerate(me.vertices):
  for k,vg in enumerate(sorted(v.groups,key=lambda g:-g.weight)[:4]):
   joints[i,k]=vg.group;weights[i,k]=vg.weight
 weights=weights/weights.sum(1)[:,None]
 assert np.isfinite(weights).all()
 tris=np.array([tuple(t.vertices) for t in me.loop_triangles],np.int32)
 idx=np.array([t.material_index for t in me.loop_triangles])
 lis=np.array([tuple(t.loops) for t in me.loop_triangles],np.int32)
 if lod:
  for material,offset,w in [(0,0,752),(1,752,272)]:
   at=lis[idx==material].ravel()
   uv[at,0]=(uv[at,0]*w+offset)/1024.
  idx[:]=0
 def yup(a):return a[:,[0,2,1]]*np.array([1,1,-1],np.float32)
 normal=yup(normal);xyz=yup(xyz)
 assert np.isfinite(xyz).all()
 for i in range(idx.max()+1):
  vs=tris[idx==i].ravel();ls=lis[idx==i].ravel()
  _,ix,faceidx=np.unique(np.column_stack((vs,uv[ls])),axis=0,return_index=True,return_inverse=True)
  vi=vs[ix];assert len(vi)<65535
  yield dict(POSITION=xyz[vi],NORMAL=normal[vi],TEXCOORD_0=uv[ls[ix]],JOINTS_0=joints[vi],WEIGHTS_0=weights[vi]),faceidx.astype('<u2').ravel()
def write(ob,lod=False):
 ref,src=glb('refs/cv-moves.glb')
 g={k:copy.deepcopy(ref[k]) for k in ('nodes','scenes','scene','skins')}
 g['asset']={'version':'2.0','generator':'Marksman | Blender 5.1'}
 blob=bytearray();views=g['bufferViews']=[];acc=g['accessors']=[]
 def view(buf,target=None):
  blob.extend(b'\0'*(-len(blob)%4))
  v=dict(buffer=0,byteOffset=len(blob),byteLength=len(buf))
  if target:v['target']=target
  blob.extend(buf);views.append(v);return len(views)-1
 cache={}
 def move(i):
  if i in cache:return cache[i]
  a=ref['accessors'][i].copy()
  a['bufferView']=view(viewbytes(ref,src,a['bufferView']))
  acc.append(a);cache[i]=len(acc)-1
  return cache[i]
 skin=g['skins'][0];skin['inverseBindMatrices']=move(skin['inverseBindMatrices'])
 renumber=np.array([next(i for i,j in enumerate(skin['joints']) if ref['nodes'][j]['name']==vg.name) for vg in ob.vertex_groups],np.uint8)
 if not lod:
  g['animations']=copy.deepcopy(ref['animations'])
  for a in g['animations']:
   for s in a['samplers']:
    for k in ('input','output'):s[k]=move(s[k])
 def accessor(name,array):
  a=np.ascontiguousarray(array)
  d=dict(count=len(a),componentType={'float32':5126,'uint16':5123,'uint8':5121}[str(a.dtype)],type='SCALAR' if a.ndim==1 else 'VEC%d'%a.shape[1],bufferView=view(a.tobytes(),34963 if a.ndim==1 else 34962))
  if name=='POSITION':d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  acc.append(d);return len(acc)-1
 prim=[]
 g['meshes']=[dict(name='body',primitives=prim)]
 g['materials']=[];g['images']=[];g['textures']=[]
 for i,(attrib,indices) in enumerate(extract(ob,lod)):
  attrib['JOINTS_0']=renumber[attrib['JOINTS_0']]
  prim.append(dict(attributes={k:accessor(k,v) for k,v in attrib.items()},indices=accessor('indices',indices),material=i))
  name=['body','head'][i];t=i*3
  for channel in ['color','normal','orm']:
   key=('far' if lod else name)+'_'+channel
   g['images'].append(dict(name=key,mimeType='image/jpeg',bufferView=view(Path('tmp',key+'.jpg').read_bytes())))
   g['textures'].append(dict(source=len(g['textures'])))
  g['materials'].append(dict(name=name,pbrMetallicRoughness={'baseColorTexture':{'index':t},'metallicRoughnessTexture':{'index':t+2}},normalTexture={'index':t+1},occlusionTexture={'index':t+2}))
  print(name,len(indices)//3,'triangles',len(attrib['POSITION']),'verts',flush=True)
 blob.extend(b'\0'*(-len(blob)%4));g['buffers']=[dict(byteLength=len(blob))]
 js=json.dumps(g,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
 path='out/cv-cop-3'+('-far' if lod else '')+'.glb'
 with open(path,'wb') as f:
  f.write(struct.pack('<4s4I',b'glTF',2,28+len(js)+len(blob),len(js),0x4E4F534A));f.write(js);f.write(struct.pack('<II',len(blob),0x004E4942));f.write(blob)
 print('wrote',path,flush=True)
def simplify(ob,cs,geo):
 import bpy,bmesh
 # simplify the connected figure, remove small fittings that disappear in the far silhouette
 far=ob.copy();far.data=ob.data.copy();bpy.context.collection.objects.link(far)
 far.modifiers.clear();bpy.context.view_layer.objects.active=far
 bm=bmesh.new();bm.from_mesh(far.data)
 tiny={'slot','eyelet','popper','snap','lug','adjusterbar','claspbar','lace'}
 gone=[f for f in bm.faces if cs[geo[-1][f.index]].name in tiny]
 bmesh.ops.delete(bm,geom=gone,context='FACES')
 bm.to_mesh(far.data);bm.free()
 mod=far.modifiers.new('Distance','DECIMATE');mod.ratio=8920/len(far.data.polygons);mod.use_collapse_triangulate=True
 bpy.ops.object.modifier_apply(modifier=mod.name)
 # The low tread is part of the outsole. Restore ground contact at both heels.
 for sign in (-1,1):
  sole=[v for v in far.data.vertices if v.co.z<.045 and sign*v.co.x>0]
  base=min(v.co.z for v in sole)
  for v in sole:v.co.z=(v.co.z-base)*.045/(.045-base)
 far.data.update()
 return far
