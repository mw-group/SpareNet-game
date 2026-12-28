import copy
output='out/lh-supper-cook3.glb'
os.makedirs('out',exist_ok=True)
pose('',0)
mesh.name='soft_new'
# Keep Blender's skin, normals, UV splits and triangulation, and reconcile to
# the exact sampled glTF animation data to avoid frame/time round trips.
def export_scene():
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True); arm.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    for tr in arm.animation_data.nla_tracks:tr.mute=False
    arm.animation_data.action=None
    for bone in arm.pose.bones:bone.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/model.glb'),use_selection=True,
        export_format='GLB',export_yup=True,export_materials='EXPORT',export_texcoords=True,
        export_normals=True,export_cameras=False,export_lights=False,
        export_morph=False,export_skins=True,export_animations=True,export_animation_mode='ACTIONS',
        export_force_sampling=True,export_frame_step=1,export_image_format='AUTO',
        export_draco_mesh_compression_enable=False)
def read_glb(path):
    with open(path,'rb') as f:data=f.read()
    _,version,total,n,t=struct.unpack('<5I',data[:20])
    assert total==len(data) and version==2
    return json.loads(data[20:20+n]),data[28+n:]
def write_glb(path,d,bin):
    d['buffers']=[dict(byteLength=len(bin))]
    t=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode('utf8')
    t+=b' '*(-len(t)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(t)+len(bin),len(t),0x4e4f534a))
        f.write(t+struct.pack('<II',len(bin),0x004e4942)+bin)
def data_at(doc,i):
    d,b=doc;ac=d['accessors'][i]
    view=d['bufferViews'][ac['bufferView']]
    typ=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[ac['componentType']])
    n={'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16,'SCALAR':1}[ac['type']]
    return np.ndarray((ac['count'],n),typ,buffer=b,offset=view.get('byteOffset',0)+ac.get('byteOffset',0),strides=(view.get('byteStride',n*typ.itemsize),typ.itemsize))
def bone_names(d):
    return [d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
def restore_samples():
    source=read_glb('refs/cook3.glb');model=read_glb('tmp/model.glb')
    old,mb=source[0],model[0]
    print('Actions', [a['name'] for a in mb['animations']])
    assert sorted(a.name for a in bpy.data.actions)==sorted(a['name'] for a in old['animations'])
    assert set(bone_names(old))==set(bone_names(mb))
    # Write a compact glb, copying only used accessors. Preserve imported
    # joint order and each original inverse bind matrix exactly.
    final=copy.deepcopy(old)
    final['asset']={'version':'2.0','generator':'Blender 5.1 / Galley'}
    final['accessors']=[];final['bufferViews']=[]
    payload=bytearray()
    def buffer(data,target=None):
        v={'buffer':0,'byteOffset':len(payload),'byteLength':len(data)}
        if target:v['target']=target
        final['bufferViews'].append(v);payload.extend(data);payload.extend(bytes(-len(payload)%4))
        return len(final['bufferViews'])-1
    def acc(doc,n,target=None,values=None):
        f=copy.deepcopy(doc[0]['accessors'][n])
        raw=data_at(doc,n) if values is None else values
        f['bufferView']=buffer(raw.tobytes(),target);f.pop('byteOffset',None)
        if f['type']=='SCALAR' and f['componentType']==5126:
            f.update(min=raw.min(0).tolist(),max=raw.max(0).tolist())
        final['accessors'].append(f)
        return len(final['accessors'])-1
    pm=mb['meshes'][0]['primitives'][0]
    joints=np.array([bone_names(old).index(n) for n in bone_names(mb)])
    attr={}
    for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'):
        idx=pm['attributes'][k]
        orig=data_at(model,idx)
        remapped=joints[orig].astype(orig.dtype) if k=='JOINTS_0' else orig
        attr[k]=acc(model,idx,34962,remapped)
    final['meshes'][0]['primitives']=[{'attributes':attr,'indices':acc(model,pm['indices'],34963),'material':0}]
    final['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    final['textures']=[{'source':0,'sampler':0}]
    final['samplers']=[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]
    with open('tmp/galley.jpg','rb') as f:tex=f.read()
    final['images']=[{'bufferView':buffer(tex),'mimeType':'image/jpeg','name':'Galley'}]
    skin=final['skins'][0]
    skin['inverseBindMatrices']=acc(source,skin['inverseBindMatrices'])
    lookup={}
    for clip in final['animations']:
        for s in clip['samplers']:
            for role in ('input','output'):
                n=s[role]
                if n not in lookup:lookup[n]=acc(source,n)
                s[role]=lookup[n]
    write_glb(output,final,payload)
def info(doc):
    d=doc[0]
    times={}
    for action in d['animations']:
        arrays=[data_at(doc,s['input']) for s in action['samplers']]
        times[action['name']]=(min(float(a.min()) for a in arrays),max(float(a.max()) for a in arrays))
    obj=[node['name'] for node in d['nodes'] if 'mesh' in node]
    p=d['meshes'][0]['primitives'][0]
    pos=data_at(doc,p['attributes']['POSITION'])
    return times,obj,float(np.ptp(pos[:,1])),bone_names(d)
def validate():
    ref=read_glb('refs/cook3.glb')
    exported=read_glb(output)
    m,n,h,b=info(ref);clips,names,height,bones=info(exported)
    assert m==clips and n==names and abs(h-height)<1e-6 and b==bones
    d=exported[0]
    assert d['nodes']==ref[0]['nodes']
    assert np.array_equal(*[data_at(g,g[0]['skins'][0]['inverseBindMatrices']) for g in (ref,exported)])
    for f,g in zip(ref[0]['animations'],d['animations']):
        assert f['channels']==g['channels']
        for s,t in zip(f['samplers'],g['samplers']):
            assert s.get('interpolation')==t.get('interpolation')
            for k in ['input','output']:assert np.array_equal(data_at(ref,s[k]),data_at(exported,t[k]))
    assert [i['name'] for i in d['materials']]==[i['name'] for i in ref[0]['materials']]
    p=d['meshes'][0]['primitives'][0]
    attrs=p['attributes']
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    weights=data_at(exported,attrs['WEIGHTS_0'])
    assert np.allclose(weights.sum(1),1,atol=.00001)
    t=data_at(exported,p['indices']).reshape(-1,3)
    pts,rev=np.unique(data_at(exported,attrs['POSITION']),axis=0,return_inverse=True)
    tris=rev.ravel()[t]
    con=defaultdict(set);edges=Counter()
    for f in tris:
        for i,k in enumerate(f):
            q=f[i-1];con[k].add(q);con[q].add(k);edges[tuple(sorted((k,q)))]+=1
    shells=0;remain=set(con)
    while remain:
        todo={remain.pop()}
        while todo:
            add=con[todo.pop()]&remain
            todo.update(add);remain.difference_update(add)
        shells+=1
    assert max(edges.values())==min(edges.values())==2
    assert shells==1 and len(t)<=5000
    assert len(pts)==len(V)
    assert len(d['images'])==1 and d['images'][0]['mimeType']=='image/jpeg'
    assert not d.get('extensionsUsed') and not d.get('cameras')
    tree=BVHTree.FromPolygons(pts.tolist(),tris.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tris[i]).isdisjoint(tris[j])]
    print('Final mesh',len(t),'triangles',shells,'shells. Rest intersections',hits[:10])
    assert not hits
    exec(open('clearance.py').read(),globals())
    clearance(pts,tris,data_at(exported,attrs['TEXCOORD_0'])[t]*1024)
    comp='\n'.join('| %s | %.6f | %.6f |'%(key,m[key][1]-m[key][0],clips[key][1]-clips[key][0]) for key in m)
    with open('out/notes.md','w') as f:f.write(f"""# Galley turtle

{len(t):,} triangles · {shells} connected shell · {height:.7f} m tall · one embedded 1024 × 1024 JPEG at quality 97. The UV charts cover {np.mean(idx>=0):.1%} of the atlas and have at least 10 pixels between them. All lighting is in the base colour.

## GLB comparison

I read both files after export. Mesh `{names[0]}`, material `wax` and rig `cook3` match. Each vertex has at most {int(np.max((weights>0).sum(axis=1)))} bone influences. The {len(bones)} bone names, rest transforms, inverse bind matrices, channels, sample times, interpolation and motion values match exactly.

Bones in joint order are {', '.join('‘'+key+'’' for key in bones)}.

| Motion | Reference seconds | Export seconds |
| --- | ---: | ---: |
{comp}

## Limit

In `glad` the raised arms clip the cheeks and scarf during the sway. I kept the original motion. The mesh stays connected.

## Rebuild

Run `node blender.mjs make.py` from the project folder with the provided references and `concept.png`. The built-in image tool produced the turnaround used to paint the face, shell and pocket. The prompt is in `concept-prompt.txt`.
""")
export_scene()
restore_samples()
validate()
