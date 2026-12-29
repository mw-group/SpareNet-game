"""Small deterministic glTF writer for the evaluated Blender meshes.
Keep exactly the original JPEG bitstream, unlit colour and a common UV layout.
"""
import hashlib
jpeg=Path('enamel.jpg').read_bytes()
def write_glb(name,objs):
    doc=dict(asset={"version":"2.0","generator":"Blender 5.1 / Foundry"},scene=0,
           scenes=[dict(nodes=list(range(len(objs))))],nodes=[],meshes=[],accessors=[],bufferViews=[],
           extensionsUsed=['KHR_materials_unlit'],
           materials=[dict(name='Foundry',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),
                    metallicFactor=0.0,roughnessFactor=1.0),extensions={'KHR_materials_unlit':{}})],
           textures=[dict(sampler=0,source=0)],samplers=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)])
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
                type={1:'SCALAR',2:'VEC2',3:'VEC3'}[size])
        if size==3:ac.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
        doc['accessors'].append(ac)
        return idx
    doc['images']=[dict(name='Enamel',mimeType='image/jpeg',bufferView=push(jpeg))]
    def y_up(v):return v[0],v[2],-v[1]
    for ob in objs:
        mesh=ob.data
        xyz=[];normal=[];st=[];indices=[];seen={}
        uvs=mesh.uv_layers.active.data
        cn=mesh.corner_normals
        for tri in mesh.loop_triangles:
            for i in tri.loops:
                k=mesh.loops[i].vertex_index
                n=y_up(cn[i].vector)
                u,v=uvs[i].uv
                key=(k,n,u,v)
                if key not in seen:
                    seen[key]=len(xyz)
                    xyz.append(y_up(mesh.vertices[k].co));normal.append(n);st.append((u,1-v))
                indices.append(seen[key])
        assert np.allclose(np.linalg.norm(normal,axis=1),1,atol=.0002)
        assert np.min(st)>=0 and np.max(st)<=1
        doc['nodes'].append(dict(name=ob.name,mesh=len(doc['meshes'])))
        att=dict(POSITION=accessor(xyz,3),NORMAL=accessor(normal,3),TEXCOORD_0=accessor(st,2))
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
    assert len(doc['materials'])==len(doc['images'])==1
    assert buf(doc['images'][0]['bufferView'])==jpeg
    assert 'cameras' not in doc and 'animations' not in doc
    count=0;cloud=[];pieces=0
    for mesh in doc['meshes']:
        p=mesh['primitives'][0]
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        pos=acc(a['POSITION'])
        uv=acc(a['TEXCOORD_0'])
        tr=acc(p['indices']).reshape(-1,3)
        assert tr.max()<len(pos) and np.all(np.isfinite(uv))
        assert len(pos)==len(uv)==len(acc(a['NORMAL']))
        assert np.all(uv>=0) and np.all(uv<=1)
        cloud.extend(pos);count+=len(tr)
        # UV and shading splits are welded only for topology accounting.
        groups={}
        for face in pos[tr]:
            q=[tuple(v) for v in face]
            g=set(q)
            for pt in q:g.update(groups.get(pt,()))
            for pt in g:groups[pt]=g
        pieces+=len({id(g) for g in groups.values()})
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
       'All eleven GLBs embed the same 1024 × 1024 JPEG in one unlit base-colour material. The atlas has five pixels of bleed per edge. Repeated surfaces share UV space.',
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
              'The paint repeats on long runs and the cabinet gauges share needle positions. Some broad faces still fall below 5 pixels/cm, especially the turbine end plates, timber cheeks and crane. The dark pipe and duct mouths simulate depth.'])
Path('out/notes.md').write_text('\n'.join(notes)+'\n')
print('Shared JPEG SHA-256',hashlib.sha256(jpeg).hexdigest())
