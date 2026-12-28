def unpack(path):
    data=path.read_bytes()
    magic,v,n,count,typ=struct.unpack_from('<4s4I',data)
    assert magic==b'glTF' and v==2 and len(data)==n
    doc=json.loads(data[20:20+count])
    buf=data[28+count:]
    return doc,buf
def payload(doc,buf,view):
    v=doc['bufferViews'][view]
    start=v.get('byteOffset',0)
    return buf[start:start+v['byteLength']]
def export(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.gltf(filepath=str(OUT/(ob.name+'.glb')),
        export_format='GLB',export_image_format='AUTO',export_materials='EXPORT',
        export_apply=True,export_texcoords=True,export_normals=True,export_yup=True,
        export_animations=False,export_skins=False,export_morph=False,
        export_cameras=False,export_lights=False,export_extras=False,
        export_draco_mesh_compression_enable=False,use_selection=True)

def deliver(objects,nt,tex,out):
    unlit=nt.nodes.new('ShaderNodeBackground')
    nt.links.new(tex.outputs['Color'],unlit.inputs['Color'])
    nt.links.new(unlit.outputs[0],out.inputs['Surface'])
    for ob in objects:
        path=OUT/(ob.name+'.glb')
        export(ob)
        doc,buf=unpack(path)
        print(ob.name,doc.get('materials'),doc.get('nodes'))
        print(doc.get('meshes'))
        if 'images' in doc:
            jpg=payload(doc,buf,doc['images'][0]['bufferView'])
            print('embedded bytes',len(jpg),'same file',jpg==(TMP/'Hearthvale.jpg').read_bytes())
        assert jpg==(TMP/'Hearthvale.jpg').read_bytes() and jpg[:2]==b'\xff\xd8'
        assert len(doc['images'])==len(doc['materials'])==len(doc['textures'])==len(doc['nodes'])==len(doc['meshes'])==1
        mat=doc['materials'][0]
        assert 'KHR_materials_unlit' in mat['extensions']
        assert 'baseColorTexture' in mat['pbrMetallicRoughness'] and not mat.get('doubleSided')
        assert not set(doc['nodes'][0]).intersection(['rotation','scale','matrix','translation'])
        assert len(doc['meshes'][0]['primitives'])==1
        prim=doc['meshes'][0]['primitives'][0]
        assert 'targets' not in prim and prim.get('mode',4)==4
        attrs=prim['attributes']
        assert set(attrs)=={'POSITION','TEXCOORD_0','NORMAL'}
        def acc(i):
            a=doc['accessors'][i]
            ar=np.frombuffer(payload(doc,buf,a['bufferView']),dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']])
            return ar.reshape(a['count'],-1)
        pos,nor,uv=[acc(attrs[key]) for key in ('POSITION','NORMAL','TEXCOORD_0')]
        assert np.allclose(np.linalg.norm(nor,axis=1),1,atol=.0001)
        assert uv.min()>0 and uv.max()<1
        inds=acc(prim['indices']).reshape(-1,3)
        assert len(inds)==len(ob.data.polygons)
        orig=np.array([v.co[:] for v in ob.data.vertices])
        transformed=pos[:,[0,2,1]]*[1,-1,1]
        assert np.array_equal(np.unique(transformed,axis=0),np.unique(orig,axis=0))
        # Walk the mesh after welding only the UV splits.
        unique,mapping=np.unique(transformed,axis=0,return_inverse=True)
        links=[set() for p in unique]
        for a,b,c in mapping.ravel()[inds]:
            links[a].update([b,c]);links[b].update([a,c]);links[c].update([a,b])
        visited={0};pending=[0]
        while pending:
            i=pending.pop()
            for j in links[i]-visited:visited.add(j);pending.append(j)
        assert len(visited)==len(links)
        print('Verified GLB',ob.name,len(inds),'triangles. One physical shell.')

def notes(skins):
    rows=[
        '# Hearthvale',
        '',
        '| Model | Triangles | Connected shells | Extra loose shells |',
        '| --- | ---: | ---: | ---: |',
        *['| '+s.name+'.glb | '+str(len(s.f))+' | 1 | 0 |' for s in skins],
        '',
        'All three use the same embedded 1024 × 1024 JPEG and one unlit Base Color material. The window glow is painted and follows the time-of-day tint.',
        '',
        'The 160 m and 80 m radii follow the ridge crests. Rotate four copies in 90° steps around the origin. The ends are open to meet the next segment. All bases are open at −0.10 m.',
        '',
        'I can spot the repeated spruce groups when looking around the full ring. At 200 m the chalet flowers and tracks fade before the windows and roofs do.',
        '',
        'Rebuild from the project folder with `node blender.mjs make.py`. The six source paintings live in `paint/`.',
    ]
    (OUT/'notes.md').write_text('\n'.join(rows)+'\n')
