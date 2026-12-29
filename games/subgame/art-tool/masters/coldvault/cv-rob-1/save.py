from pathlib import Path
def loadglb(name):
 b=Path(name).read_bytes()
 size=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+size]),memoryview(b)[28+size:]
def shells(mesh):
 comp=list(range(len(mesh.vertices)))
 def find(i):
  while comp[i]!=i:comp[i]=comp[comp[i]];i=comp[i]
  return i
 for e in mesh.edges:
  a,b=e.vertices;comp[find(a)]=find(b)
 return len(set(find(v.index) for v in mesh.vertices))
def write(mesh,path,far):
 # Write Blender loop triangles to glTF preserving the source animation floats
 src,orig=loadglb('refs/cv-moves.glb')
 buf=bytearray()
 g=dict(asset=dict(version='2.0',generator='Canyon Vault | Blender '+bpy.app.version_string),scene=0,scenes=src['scenes'],nodes=src['nodes'],skins=src['skins'],bufferViews=[],accessors=[],textures=[],materials=[],images=[],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
 def view(data):
  while len(buf)%4:buf.append(0)
  g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data)));buf.extend(data)
  return len(g['bufferViews'])-1
 def acc(arr,code,position=False):
  arr=np.asarray(arr,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[code])
  assert np.all(np.isfinite(arr))
  q=dict(bufferView=view(arr.tobytes()),componentType=code,count=len(arr),type='SCALAR' if arr.ndim==1 else 'VEC'+str(arr.shape[1]))
  if position:q.update(min=list(map(float,arr.min(0))),max=list(map(float,arr.max(0))))
  g['accessors'].append(q);return len(g['accessors'])-1
 index={}
 def preserve(i):
  if i not in index:
   a=src['accessors'][i].copy();vw=src['bufferViews'][a['bufferView']];start=vw.get('byteOffset',0)
   a['bufferView']=view(orig[start:start+vw['byteLength']]);index[i]=len(g['accessors']);g['accessors'].append(a)
  return index[i]
 g['skins'][0]['inverseBindMatrices']=preserve(src['skins'][0]['inverseBindMatrices'])
 if not far:
  g['animations']=src['animations']
  for act in g['animations']:
   for sampler in act['samplers']:
    for key in ['input','output']:sampler[key]=preserve(sampler[key])
 joint={g['nodes'][i]['name']:j for j,i in enumerate(g['skins'][0]['joints'])}
 bones=[joint[o.name] for o in ob.vertex_groups]
 mesh.calc_loop_triangles()
 ntri=len(mesh.loop_triangles)
 print(path,'triangles',ntri,'shells',shells(mesh),flush=True)
 assert ntri<=(9000 if far else 40000)
 prims=[];g['meshes']=[dict(name='body',primitives=prims)]
 for m in range(1 if far else 2):
  name=['body','head'][m];offset=m*3
  for tag in ['base','normal','orm']:
   prefix='far' if far else str(m)
   g['textures'].append(dict(sampler=0,source=len(g['images'])))
   g['images'].append(dict(name=name+'-'+tag,mimeType='image/jpeg',bufferView=view(Path('tmp/'+prefix+'-'+tag+'.jpg').read_bytes())))
  g['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorTexture=dict(index=offset),metallicRoughnessTexture=dict(index=offset+2)),occlusionTexture=dict(index=offset+2,strength=.67),normalTexture=dict(index=offset+1,scale=.85)))
  pos=[];normals=[];uvs=[];js=[];ws=[];ind=[];lookup={}
  def axis(v):return (v.x,v.z,-v.y)
  uvdata=mesh.uv_layers.active.data
  for tri in mesh.loop_triangles:
   if not far and tri.material_index!=m:continue
   for l in tri.loops:
    vid=mesh.loops[l].vertex_index
    u,v=uvdata[l].uv
    if far:v=.745*v if tri.material_index==0 else .745+.255*v
    key=vid,u,v
    if key not in lookup:
     lookup[key]=len(pos);p=mesh.vertices[vid]
     pos.append(axis(p.co));nn=p.normal
     if nn.length<.9:nn=tri.normal
     normals.append(axis(nn));uvs.append((u,1-v))
     weights=sorted([(e.weight,bones[e.group]) for e in p.groups if e.weight>0],reverse=True)[:4]
     assert weights
     weights+=[(0,0)]*(4-len(weights));total=sum(a for a,i in weights)
     js.append([i for a,i in weights]);ws.append([a/total for a,i in weights])
    ind.append(lookup[key])
  attr=dict(POSITION=acc(pos,5126,True),NORMAL=acc(normals,5126),TEXCOORD_0=acc(uvs,5126),JOINTS_0=acc(js,5121),WEIGHTS_0=acc(ws,5126))
  prims.append(dict(attributes=attr,indices=acc(ind,5123),material=m))
 while len(buf)%4:buf.append(0)
 g['buffers']=[dict(byteLength=len(buf))]
 data=json.dumps(g,separators=(',',':')).encode()
 data+=b' '*(-len(data)%4)
 with open(path,'wb') as fp:
  fp.write(struct.pack('<4s4I',b'glTF',2,len(data)+len(buf)+28,len(data),0x4e4f534a));fp.write(data)
  fp.write(struct.pack('<I4s',len(buf),b'BIN\0'));fp.write(buf)
 return [ntri,shells(mesh)]
def files():
 stats=[write(me,'out/cv-rob-1.glb',False)]
 sub=ob.copy();sub.data=me.copy();sc.collection.objects.link(sub)
 sub.modifiers.clear();dec=sub.modifiers.new('Distance','DECIMATE');dec.ratio=min(.38,8940/stats[0][0]);dec.use_collapse_triangulate=True
 bpy.context.view_layer.update()
 low=sub.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.copy()
 lo,hi=min(v.co.z for v in low.vertices),max(v.co.z for v in low.vertices)
 for v in low.vertices:v.co.z=(v.co.z-lo)*(1.78/(hi-lo))
 low.update()
 subprocess.run(['python3','lod.py'],check=True)
 stats.append(write(low,'out/cv-rob-1-far.glb',True))
 bpy.data.objects.remove(sub,do_unlink=True)
 Path('tmp/stats.json').write_text(json.dumps(stats))
if "light" in args:run("motion");sample_studio()
elif "poses" in args:run('motion');audit()
else:
 files()
 if 'files' not in args:run('motion');sheet()
