# Export the bound surface with Blender. Keep the original sampled transform
# channels, including local translations on the control bones, losslessly.
def glb(path):
    d=open(path,'rb').read()
    n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+n]),d[28+n:]
def writeglb(g,b,path):
    g['buffers']=[{'byteLength':len(b)}]
    js=json.dumps(g,separators=(',',':'),ensure_ascii=False).encode()
    js+=b' '*(-len(js)%4);b+=bytes(-len(b)%4)
    open(path,'wb').write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(b)+28,len(js),b'JSON')+js+struct.pack('<I4s',len(b),b'BIN\x00')+b)
def readacc(g,b,i):
    a=g['accessors'][i]
    v=g['bufferViews'][a['bufferView']]
    fmt={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]
    return np.frombuffer(b,fmt,count=a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
def split(index,name):
    fs=[i for i,p in enumerate(mesh.polygons) if p.material_index==index]
    lookup=sorted(set(v for i in fs for v in F[i]))
    vmap={v:i for i,v in enumerate(lookup)}
    m=bpy.data.meshes.new(name)
    m.from_pydata(P[lookup]*.001,[],[[vmap[v] for v in F[i]] for i in fs])
    m.update();m.materials.append(materials[index])
    uv=m.uv_layers.new()
    for p,i in zip(m.polygons,fs):
        p.use_smooth=True
        for l,st in zip(p.loop_indices,UV[i]):uv.data[l].uv=coords(tags[i],st)
    m.normals_split_custom_set_from_vertices(N[lookup].tolist())
    obj=bpy.data.objects.new(name,m);scene.collection.objects.link(obj)
    groups={b.name:obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
    for i,v in enumerate(lookup):
        for bn,wgt in W[v].items():groups[bn].add([i],wgt,'REPLACE')
    obj.parent=rig
    obj.modifiers.new('Snowball','ARMATURE').object=rig
    return obj
pose()
objects=[split(i,name) for i,name in enumerate(('body','team'))]
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',export_animations=False,export_texcoords=True,export_normals=True,export_image_format='JPEG',export_jpeg_quality=99,export_influence_nb=4,export_vertex_color='NONE',export_yup=True,export_rest_position_armature=True,export_morph=False,export_lights=False,export_cameras=False)
for obj in objects:bpy.data.objects.remove(obj,do_unlink=True)
g,b=glb('tmp/bind.glb'); ref,rbin=glb('refs/sp-moves.glb')
def joints(m):return [m['nodes'][k]['name'] for k in m['skins'][0]['joints']]
print('Converting the Blender joint palette to original skeleton order')
assert set(joints(g))==set(joints(ref))
from copy import deepcopy
out=deepcopy(ref)
out['asset']={'generator':'Blender 5.1 / Apricot','version':'2.0'}
out['meshes']=deepcopy(g['meshes'])
for i,m in enumerate(out['meshes']):
    m['name']=m['name'].split('.')[0]
    print(i,m['name'])
    next(node for node in out['nodes'] if node['name']==m['name'])['mesh']=i
out['bufferViews']=[];out['accessors']=[]
data=bytearray()
def addview(buf):
    data.extend(bytes(-len(data)%4))
    out['bufferViews'].append({'buffer':0,'byteOffset':len(data),'byteLength':len(buf)})
    data.extend(buf)
    return len(out['bufferViews'])-1
lut=np.array([joints(ref).index(v) for v in joints(g)])
def transfer(src,bin,idx,kind=''):
    a=deepcopy(src['accessors'][idx]);ar=readacc(src,bin,idx)
    if kind=='JOINTS_0':
        ar=lut[ar].astype(ar.dtype)
    a.pop('byteOffset',None)
    a['bufferView']=addview(ar.tobytes())
    out['accessors'].append(a)
    return len(out['accessors'])-1
for m in out['meshes']:
    for pr in m['primitives']:
        pr['indices']=transfer(g,b,pr['indices'])
        for k,i in pr['attributes'].items():pr['attributes'][k]=transfer(g,b,i,k)
for skin_ in out['skins']:
    skin_['inverseBindMatrices']=transfer(ref,rbin,skin_['inverseBindMatrices'])
cache={}
for a in out['animations']:
    for sp in a['samplers']:
        for k in ['input','output']:
            i=sp[k]
            if i not in cache:cache[i]=transfer(ref,rbin,i)
            sp[k]=cache[i]
out['extensionsUsed']=['KHR_materials_unlit']
out.pop('extensionsRequired',None)
out['materials']=[{'name':m['name'],'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.0},'extensions':{'KHR_materials_unlit':{}}} for m in g['materials']]
out['textures']=[{'source':0}]
out['images']=[{'name':'Apricot','mimeType':'image/jpeg','bufferView':addview(open('tmp/plush.jpg','rb').read())}]
out.pop('samplers',None)
writeglb(out,data,'out/sp-pig.glb')
run('verify.py')
run('compare.py')
run('confirm.py')
run('notes.py')
