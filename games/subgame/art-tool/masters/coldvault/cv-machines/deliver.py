"""Small deterministic glTF writer for the evaluated Blender meshes.
Keep exactly the original JPEG bitstream, tangent normals and a common UV layout.
"""
import hashlib
jpegs=[Path(fn).read_bytes() for fn in maps]
def write_glb(name,objs):
    doc=dict(asset={"version":"2.0","generator":"Blender 5.1 / Foundry"},scene=0,
           scenes=[dict(nodes=list(range(len(objs))))],nodes=[],meshes=[],accessors=[],bufferViews=[],
           materials=[dict(name='Foundry',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
                    metallicRoughnessTexture=dict(index=2)),normalTexture=dict(index=1),occlusionTexture=dict(index=2))],
           textures=[dict(sampler=0,source=i) for i in range(3)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
    blob=bytearray()
    def push(data,**kw):
        idx=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(blob),byteLength=len(data),**kw))
        blob.extend(data)
        blob.extend(bytes((-len(blob))%4))
        return idx
    def accessor(a,size):
        idx=len(doc['accessors'])
        a=np.asarray(a,dtype='<u2' if size==1 else '<f4')
        ac=dict(bufferView=push(a.tobytes(),target=34963 if size==1 else 34962),
                componentType=5123 if size==1 else 5126,count=len(a),
                type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[size])
        if size==3:ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        doc['accessors'].append(ac)
        return idx
    doc['images']=[dict(name=n,mimeType='image/jpeg',bufferView=push(jpeg))
                   for n,jpeg in zip(['Enamel','Tangent +Y','Occlusion Roughness Metallic'],jpegs)]
    def y_up(v):return v[0],v[2],-v[1]
    for ob in objs:
        mesh=ob.data
        xyz=[];normal=[];st=[];indices=[];seen={};tangents=[]
        # Preserve Mikk handedness for the +Y map, as in the Blender exporter.
        mesh.calc_tangents()
        uvs=mesh.uv_layers.active.data
        cn=mesh.corner_normals
        for tri in mesh.loop_triangles:
            for i in tri.loops:
                k=mesh.loops[i].vertex_index
                n=y_up(cn[i].vector)
                u,v=uvs[i].uv
                tg=(*y_up(mesh.loops[i].tangent),mesh.loops[i].bitangent_sign)
                key=(k,n,u,v,tg)
                if key not in seen:
                    seen[key]=len(xyz)
                    xyz.append(y_up(mesh.vertices[k].co));normal.append(n);tangents.append(tg);st.append((u,1-v))
                indices.append(seen[key])
        assert np.allclose(np.linalg.norm(normal,axis=1),1,atol=.0002)
        assert np.allclose(np.linalg.norm(np.array(tangents)[:,:3],axis=1),1,atol=.001),ob.name
        assert np.min(st)>=0 and np.max(st)<=1
        doc['nodes'].append(dict(name=ob.name,mesh=len(doc['meshes'])))
        att=dict(POSITION=accessor(xyz,3),NORMAL=accessor(normal,3),TANGENT=accessor(tangents,4),TEXCOORD_0=accessor(st,2))
        doc['meshes'].append(dict(name=ob.name,primitives=[dict(attributes=att,indices=accessor(indices,1),material=0,mode=4)]))
    doc['buffers']=[dict(byteLength=len(blob))]
    js=json.dumps(doc,separators=(',',':'),allow_nan=False).encode('utf8')
    js+=b' '*((-len(js))%4)
    header=struct.pack('<4sIIII',b'glTF',2,28+len(js)+len(blob),len(js),0x4E4F534A)
    Path('out/'+name+'.glb').write_bytes(header+js+struct.pack('<II',len(blob),0x004E4942)+blob)

def validate(name,limit):
    # Decode file at the same boundary the engine sees.
    data=Path('out/'+name+'.glb').read_bytes()
    magic,version,length,size,jtype=struct.unpack_from('<4sIIII',data)
    assert (magic,version,length,jtype)==(b'glTF',2,len(data),0x4e4f534a)
    doc=json.loads(data[20:20+size])
    blob=memoryview(data)[28+size:]
    def buf(i):
        b=doc['bufferViews'][i];p=b['byteOffset']
        return blob[p:p+b['byteLength']]
    def acc(i):
        a=doc['accessors'][i]
        return np.frombuffer(buf(a['bufferView']),{5126:'<f4',5123:'<u2'}[a['componentType']]).reshape(a['count'],-1)
    assert len(doc['materials'])==1 and len(doc['images'])==3
    for d,jpeg in zip(doc['images'],jpegs):assert buf(d['bufferView'])==jpeg
    assert 'cameras' not in doc and 'animations' not in doc
    count=0;cloud=[];pieces=0
    for mesh in doc['meshes']:
        p=mesh['primitives'][0]
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TANGENT','TEXCOORD_0'}
        pos=acc(a['POSITION'])
        uv=acc(a['TEXCOORD_0'])
        tr=acc(p['indices']).reshape(-1,3)
        assert tr.max()<len(pos) and np.all(np.isfinite(uv))
        assert len(pos)==len(uv)==len(acc(a['NORMAL']))
        assert np.all(uv>=0) and np.all(uv<=1)
        cloud.extend(pos);count+=len(tr)
        # UV and shading splits are welded only for topology accounting.
        groups={}
        def rep(v):
            while v!=groups.setdefault(v,v):
                groups[v]=groups[groups[v]]
                v=groups[v]
            return v
        for f in pos[tr]:
            a,b,c=map(tuple,f)
            groups[rep(a)]=rep(b);groups[rep(b)]=rep(c)
        pieces+=len({rep(g) for g in groups})
    assert count<=limit and pieces==len(assets[name])
    assert abs(np.min(cloud,axis=0)[1])<1e-5
    dims=np.ptp(cloud,axis=0)[[0,2,1]]
    sizes={'turbine':[5.,2.6,2.4],'pump':[1.8,.90,1.10],'tank':[1.6,1.6,3.0],
           'switchgear':[2.4,.6,2],'desk-control':[2.6,.90,1.10],'cable-drum':[1.20,.8,1.20],'ducts':[3.,.6,.6]}
    if name in sizes:assert np.max(abs(dims/np.array(sizes[name])-1))<=.05
    if name=='crane':
        assert doc['nodes'][1]['name']=='hook'
        assert abs(max(v[0] for v in cloud)-7.)<.001 and abs(dims[2]-7.5)<.001
    print(name, 'verified', count, pieces, dims)
    return count,pieces,dims

notes=['# Station machinery','',
       'All eleven files embed byte-identical 4096 × 4096 JPEGs at quality 95 for base colour, tangent-space normal (+Y), and occlusion / roughness / metallic (RGB). One shared Foundry material. Separate trim regions have 24 pixels of padding between them. Repeated parts share UV space.',
       '', '| Model | Triangles | Limit | Shells | Size in metres (X × depth × height) |',
       '| --- | ---: | ---: | ---: | --- |']
counts={}
for name,limit in limits.items():
    write_glb(name,assets[name])
    count,pieces,dims=validate(name,limit)
    counts[name]=count
    notes.append(f'| {name} | {count} | {limit} | {pieces} | '+ ' × '.join(f'{d:.3f}'.rstrip('0').rstrip('.') for d in dims)+' |')
notes.extend(['','Shell counts are by connected surface per object after welding UV and normal splits. The crane has a separate `hook` node. Its jib extends 7 m from the mast pivot, plus a 1.19 m counterarm.',
              '', 'The 0.50 m pipes have 0.60 m flanges. Their centres are 0.30 m above the floor. The bend has a 0.75 m centreline radius. The valve origin follows the pipe, under its spindle. Ground-contact faces are open.',
              '', '## Limitations','',
              'Paint wear repeats along the castings and several gauges share needle positions. Normal and curvature detail comes from shared reliefs. The drum and control panels also have contact shade projected from the high meshes. Other surfaces rely on the shared shading, so some seams are visible up close.'])
Path('out/notes.md').write_text('\n'.join(notes)+'\n')
for jpg in jpegs:print('Shared JPEG SHA-256',hashlib.sha256(jpg).hexdigest())
