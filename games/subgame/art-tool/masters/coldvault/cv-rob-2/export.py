import struct,json,copy
from pathlib import Path
def readgl(path):
 b=Path(path).read_bytes();n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),b[28+n:]
def shells(mesh):
 visited=set();counts=[]
 adj=[[] for v in mesh.vertices]
 for e in mesh.edges:
  a,b=e.vertices
  adj[a].append(b);adj[b].append(a)
 for i in range(len(adj)):
  if i in visited:continue
  stack=[i];visited.add(i);cnt=0
  while stack:
   j=stack.pop();cnt+=1
   for k in adj[j]:
    if k not in visited:visited.add(k);stack.append(k)
  counts.append(cnt)
 return sorted(counts,reverse=True)
def deliver(obj,far=False):
 mesh=obj.data
 orig,old=readgl('refs/cv-moves.glb')
 g={k:copy.deepcopy(orig[k]) for k in ['asset','scenes','scene','nodes','skins','samplers']}
 g.update(accessors=[],bufferViews=[],images=[],textures=[],materials=[],meshes=[dict(name='body',primitives=[])])
 g['asset']['generator']='Safe expert / Blender 5.1'
 blob=bytearray()
 def view(data,target=None):
  info=dict(buffer=0,byteOffset=len(blob),byteLength=len(data))
  if target:info['target']=target
  g['bufferViews'].append(info)
  blob.extend(data);blob.extend(b'\0'*(-len(blob)%4))
  return len(g['bufferViews'])-1
 remap={}
 def keep(idx):
  if idx not in remap:
   a=copy.deepcopy(orig['accessors'][idx])
   v=orig['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)
   a['bufferView']=view(old[o:o+v['byteLength']])
   g['accessors'].append(a);remap[idx]=len(g['accessors'])-1
  return remap[idx]
 for skin in g['skins']:skin['inverseBindMatrices']=keep(skin['inverseBindMatrices'])
 if not far:
  g['animations']=orig['animations']
  for act in g['animations']:
   for s in act['samplers']:
    for key in ['input','output']:s[key]=keep(s[key])
 def accessor(arr,key):
  dt= 'B' if key=='JOINTS_0' else '<H' if key=='index' else '<f'
  a=np.array(arr,dtype=dt)
  d=dict(bufferView=view(a.tobytes(),34963 if key=='index' else 34962),count=len(a),componentType={'B':5121,'<H':5123,'<f':5126}[dt],type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]))
  if key=='POSITION':d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  g['accessors'].append(d);return len(g['accessors'])-1
 def tex(tag,k):
  path='tmp/'+tag+str(k)+'.jpg'
  g['images'].append(dict(name=tag+str(k),bufferView=view(Path(path).read_bytes()),mimeType='image/jpeg'))
  idx=len(g['images'])-1
  g['textures'].append(dict(source=idx,sampler=0))
  return dict(index=idx)
 g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]
 rigidx={orig['nodes'][idx]['name']:i for i,idx in enumerate(orig['skins'][0]['joints'])}
 joints=[];weights=[]
 for vert in mesh.vertices:
  wt=sorted([(el.weight,rigidx[obj.vertex_groups[el.group].name]) for el in vert.groups if el.weight>1.e-6],reverse=True)
  assert wt
  wt=(wt+[(0,0)]*4)[:4];total=sum(t[0] for t in wt)
  weights.append([t[0]/total for t in wt]);joints.append([t[1] for t in wt])
 xyz=getarr(mesh.vertices,'co',3)[:,[0,2,1]]*[1,1,-1]
 nrm=getarr(mesh.vertices,'normal',3)[:,[0,2,1]]*[1,1,-1]
 uv=getarr(mesh.uv_layers.active.data,'uv',2);uv[:,1]=1-uv[:,1]
 ids=getarr(mesh.loops,'vertex_index',1,np.int32)
 mesh.calc_loop_triangles()
 tris=getarr(mesh.loop_triangles,'loops',3,np.int32)
 matidx=getarr(mesh.polygons,'material_index',1,np.int32)[getarr(mesh.loop_triangles,'polygon_index',1,np.int32)]
 assert np.isfinite(uv).all() and np.isfinite(xyz).all()
 count=0
 for k in ([2] if far else [0,1]):
  base=tex('color',k);normal=tex('normal',k);orm=tex('orm',k)
  g['materials'].append(dict(name='head' if k==1 else 'body',pbrMetallicRoughness=dict(baseColorTexture=base,metallicRoughnessTexture=orm),normalTexture=normal,occlusionTexture=orm))
  ls=(tris if far else tris[matidx==k]).ravel()
  keys=np.column_stack([ids[ls],uv[ls]])
  _,select,inv=np.unique(keys,axis=0,return_index=True,return_inverse=True)
  corners=ls[select];q=ids[corners]
  data=dict(POSITION=xyz[q],NORMAL=nrm[q],TEXCOORD_0=uv[corners],WEIGHTS_0=A(weights)[q],JOINTS_0=A(joints)[q])
  if len(q)>=65535:raise ValueError('index overflow')
  g['meshes'][0]['primitives'].append(dict(attributes={a:accessor(v,a) for a,v in data.items()},indices=accessor(inv.ravel(),'index'),material=len(g['materials'])-1))
  count+=len(ls)//3
 print("triangles",count,len(tris))
 assert count==len(tris) and count<=(9000 if far else 40000)
 g['buffers']=[dict(byteLength=len(blob))]
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 path='out/cv-rob-2'+('-far' if far else '')+'.glb'
 Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(j)+len(blob),len(j),b'JSON')+j+struct.pack('<I4s',len(blob),b'BIN\0')+blob)
 sh=shells(mesh);stamp(path,count,len(sh),sh[:6])
 return count,len(sh),sh[0],len(mesh.vertices)
def lod():
 # preserve primary silhouette and discard invisible hardware at distance
 far=ob.copy();far.name='distance';far.data=fullbase.copy() if "fullbase" in globals() else ob.data.copy();sc.collection.objects.link(far)
 bm=bmesh.new();bm.from_mesh(far.data);idx=bm.faces.layers.int.get('tailor')
 toss=[f for f in bm.faces if C[f[idx]][0] in ('snap','lace','brass') or (C[f[idx]][0]=='lock' and f[idx]%2==0)]
 bmesh.ops.delete(bm,geom=toss,context='FACES')
 bm.to_mesh(far.data);bm.free()
 dg=bpy.context.evaluated_depsgraph_get()
 importance=far.vertex_groups.new(name='cage')
 for vert in far.data.vertices:
  x,y,z=vert.co
  if 1.29<z<1.455 and abs(x)<.19:importance.add([vert.index],1.,'REPLACE')
 mod=far.modifiers.new('reduction','DECIMATE')
 mod.vertex_group=importance.name;mod.invert_vertex_group=True;mod.vertex_group_factor=.14
 mod.ratio=8840/len(far.data.loop_triangles);mod.use_collapse_triangulate=True
 bpy.context.view_layer.update()
 mesh=bpy.data.meshes.new_from_object(far.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
 far.modifiers.remove(mod);far.data=mesh;far.vertex_groups.remove(far.vertex_groups['cage'])
 uvl=mesh.uv_layers.active.data
 for p in mesh.polygons:
  for j in p.loop_indices:
   u=sat(uvl[j].uv[0]);uvl[j].uv[1]=sat(uvl[j].uv[1]);uvl[j].uv[0]=(736+288*u if p.material_index else 736*u)/1024
  p.material_index=0
 mesh.materials.clear();mesh.materials.append(material(2));mesh.update()
 return far
mainStats=deliver(ob)
far=lod();farStats=deliver(far,True)
Path('tmp/stats.json').write_text(json.dumps([mainStats,farStats]))
ob.hide_render=True
wb()
shot('far',0,398,788)
shot('far2',-43,398,788)
far.hide_render=True
ob.hide_render=False
