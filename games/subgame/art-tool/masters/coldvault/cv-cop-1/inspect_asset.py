# Validate the actual GLBs, including UV winding after LOD reduction, weights and skeleton.
def readglb(file):
    buf=Path(file).read_bytes()
    length=struct.unpack_from('<I',buf,12)[0]
    doc=json.loads(buf[20:20+length])
    def array(i):
        a=doc['accessors'][i]
        v=doc['bufferViews'][a['bufferView']]
        dtype={5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]
        return np.frombuffer(buf,dtype,offset=28+length+v['byteOffset'],count=v['byteLength']//np.dtype(dtype).itemsize).reshape(a['count'],-1)
    groups=doc['meshes'][0]['primitives']
    farfile=file.endswith('far.glb')
    assert len(doc['images'])==len(doc['textures'])==(3 if farfile else 6) and len(doc['animations'])==1
    assert [m['name'] for m in doc['materials']]==['Watch','head','Shield']
    assert doc['animations'][0]['name']=='idle'
    assert doc['nodes'][-1]['name']=='body' and len(doc['skins'][0]['joints'])==40
    assert len(doc['nodes'])==41
    for im in doc['images']:
        view=doc['bufferViews'][im['bufferView']]
        s=28+length+view['byteOffset'];image=buf[s:s+view['byteLength']]
        path=Path('tmp/'+im['name']+('.png' if im['mimeType']=='image/png' else '.jpg'))
        assert image==path.read_bytes()
        texmap=bpy.data.images.load(str(DIR/path),check_existing=False)
        assert list(texmap.size)==([1024]*2 if farfile else [4096]*2)
        bpy.data.images.remove(texmap)
    # Optional regression comparison against the archived build
    backup=Path('out-low')/Path(file).name
    if backup.exists():
        buf0=backup.read_bytes()
        n0=struct.unpack_from('<I',buf0,12)[0]
        old=json.loads(buf0[20:20+n0])
        assert old['nodes']==doc['nodes']
        assert old['animations']==doc['animations']
        for i in range(2+len(old['animations'][0]['samplers'])):
            acc=old['accessors'][i]
            view=old['bufferViews'][acc['bufferView']]
            offset=28+n0+view['byteOffset']
            assert array(i).tobytes()==buf0[offset:offset+view['byteLength']]
        log('Identical rest transforms, inverse bind matrices and action data')
    bases=[]
    parents={k:i for i,n in enumerate(doc['nodes']) for k in n.get('children',[])}
    for i,n in enumerate(doc['nodes'][:-1]):
        q=n['rotation']
        from mathutils import Quaternion
        m=Matrix.Translation(n['translation']) @ Quaternion([q[3]]+q[:3]).to_matrix().to_4x4()
        bases.append(bases[parents[i]]@m if i in parents else m)
        if n['name'].startswith('hold'):
            assert (bases[-1].to_3x3()@Vector((0,1,0))).z>.999
    inv=array(doc['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    assert np.max(np.abs(np.array(bases)@inv-np.eye(4)))<2e-5
    for channel in doc['animations'][0]['samplers']:
        out=array(channel['output'])
        assert array(channel['input'])[-1,0]==2 and np.allclose(out[0],out[-1])
    total=0
    for prim in groups:
        data={n:array(v) for n,v in prim['attributes'].items()}
        assert set(data)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
        w=data['WEIGHTS_0'];nor=data['NORMAL'];vc=data['POSITION']
        ix=array(prim['indices']).reshape(-1,3)
        total+=len(ix)
        tg=vc[ix]
        assert np.isfinite(vc).all() and np.max(abs((nor**2).sum(axis=1)-1))<1e-4
        assert np.max(abs(w.sum(axis=1)-1))<1e-5
        cross=np.cross(tg[:,1]-tg[:,0],tg[:,2]-tg[:,0])
        volume=(tg[:,0]*cross).sum()/6
        st=data['TEXCOORD_0'][ix]*1024
        uv=np.linalg.det(st[:,1:]-st[:,0:1])
        print('  triangles',len(ix),'volume',volume,'negative/positive/zero UV areas',np.sum(uv<0),np.sum(uv>0),np.sum(abs(uv)<.0001),'normal issues',np.sum(np.sum(nor[ix].mean(1)*cross,1)<0),flush=True)
        print('  bounds',vc.min(0),vc.max(0))
        assert volume>0
    assert total<=(9000 if farfile else 40000)
    return total,doc['nodes']
def reopen():
    for ob in list(bpy.data.objects):
        if ob.type!='CAMERA':bpy.data.objects.remove(ob,do_unlink=True)
    items=[]
    for postfix in ('','-far'):
        f='out/cv-cop-1'+postfix+'.glb'
        count,nodes=readglb(f)
        if not items:near_nodes=nodes
        else:assert nodes==near_nodes
        bpy.ops.import_scene.gltf(filepath=str(DIR/f),merge_vertices=True)
        ob=next(b for b in bpy.context.selected_objects if b.type=='MESH')
        arm=ob.find_armature()
        print('import',ob.name,len(ob.data.vertices),len(arm.data.bones),arm.animation_data.action.name,arm.animation_data.action.frame_range)
        assert len(arm.data.bones)==40
        assert len(ob.data.polygons)==count
        items.append(ob)
        sc.frame_set(0)
        ob.hide_render=True
    return items
near,low=reopen()
def idle_test(ob):
    def mesh_at(frame):
        sc.frame_set(frame)
        ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        return np.array([v.co[:] for v in ev.data.vertices])
    start=mesh_at(0)
    middle=mesh_at(24)
    # Validate the silhouettes and contact clearances at full inhalation.
    check_mesh(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    end=mesh_at(48)
    travel=np.linalg.norm(start-middle,axis=1)
    error=np.max(abs(start-end))
    feet=start[:,2]<.15
    print('Idle travel mm, foot drift mm, loop error mm',travel.max()*1000,travel[feet].max()*1000,error*1000)
    assert .002<travel.max()<.03 and travel[feet].max()<1e-5 and error<1e-5
    sc.frame_set(0)
for model in (near,low):idle_test(model)
near.hide_render=False
stage('sheet')
