def verify():
    import copy
    ref,B=readgl('refs/sw-body.glb')
    data,D=readgl('out/sw-hero.glb')
    names=['part-head','part-body','part-hands','part-legs','sword']
    assert len({n['name'] for n in data['nodes']})==len(data['nodes'])
    assert sorted(n['name'] for n in data['nodes'] if 'mesh' in n)==sorted(names)
    assert all('skin' in n for n in data['nodes'] if 'mesh' in n)
    assert not any('shield' in n['name'] for n in data['nodes'])
    assert 'cameras' not in data and len(data['animations'])==6
    assert [m['name'] for m in data['meshes']]==names
    assert len(data['images'])==len(data['materials'])==len(data['textures'])==1
    assert data['images'][0]['mimeType']=='image/jpeg'
    img=data['bufferViews'][data['images'][0]['bufferView']]
    assert D[img['byteOffset']:][:img['byteLength']]==open('tmp/washi.jpg','rb').read()
    assert len(data['skins'][0]['joints'])==32
    for i in ref['skins'][0]['joints']:
        old=ref['nodes'][i];new=copy.deepcopy(data['nodes'][i])
        if 'children' in new:new['children']=[x for x in new['children'] if x<len(ref['nodes'])]
        assert old==new
    assert np.array_equal(fetch(data,D,data['skins'][0]['inverseBindMatrices'])[:28],fetch(ref,B,ref['skins'][0]['inverseBindMatrices']))
    for a,b in zip(ref['animations'],data['animations']):
        assert a['name']==b['name']
        assert a['channels']==b['channels'][:len(a['channels'])]
        for s,r in zip(a['samplers'],b['samplers']):
            for field in ['input','output']:assert np.array_equal(fetch(ref,B,s[field]),fetch(data,D,r[field]))
        assert len(b['channels'])==25
        print('verified',b['name'],len(fetch(data,D,b['samplers'][0]['input'])),'key times')
    # Chart bounds include the extra points along the torn hems.
    rects={}
    total=0
    for spec,limit in zip(data['meshes'],[1300,2999,900,1200,250]):
        prim=spec['primitives'][0]
        atr={k:fetch(data,D,v) for k,v in prim['attributes'].items()}
        assert set(atr)==set('POSITION NORMAL TEXCOORD_0 WEIGHTS_0 JOINTS_0'.split())
        assert np.isfinite(atr['POSITION']).all()
        assert np.allclose(np.linalg.norm(atr['NORMAL'],axis=1),1,atol=1e-5)
        assert np.allclose(atr['WEIGHTS_0'].sum(1),1,atol=1e-6)
        assert atr['WEIGHTS_0'].min()>=0 and atr['JOINTS_0'].max()<32
        idx=fetch(data,D,prim['indices']).reshape(-1,3)
        assert len(idx)<=limit
        assert np.min(idx)>=0 and np.max(idx)<len(atr['POSITION'])
        total+=len(idx)
        uv=atr['TEXCOORD_0'][idx]
        assert uv.min()>=0 and uv.max()<=1
        a,b,c=uv.transpose(1,0,2)
        det=np.linalg.det(np.stack([b-a,c-a],axis=1))
        assert (abs(det)>1e-12).all()
        # corners of each named chart lie within its own rectangle, then check the chart for folds
        m=models[spec['name'].removeprefix('part-')]
        for key in set(m.group):
            tag=np.array(m.group)==key
            assert np.all(np.sign(det[tag])==np.sign(det[tag][0])),key
            px=uv[tag].reshape(-1,2)*1024
            lo=px.min(0);hi=px.max(0)
            for other,(low,high) in rects.items():
                assert max((lo-high).max(),(low-hi).max())>=7.999,(key,other)
            rects[key]=(lo,hi)
        print('checked',spec['name'],len(idx),'tris',len(atr['POSITION']),'glTF vertices',np.max(np.sum(atr['WEIGHTS_0']>0,1)),'weights')
    print('total',total,'triangles;',len(rects),'UV charts checked for margin')
    assert total<=7000
    for path,meshname,dim,limit in [('sw-lid','shield',512,400),('sw-sword','sword',256,250)]:
        asset,raw=readgl('out/'+path+'.glb')
        assert len(asset['meshes'])==1 and asset['nodes']==[dict(mesh=0,name=meshname)]
        assert 'skins' not in asset and 'animations' not in asset
        assert len(asset['images'])==len(asset['textures'])==len(asset['materials'])==1
        assert asset['images'][0]['mimeType']=='image/jpeg'
        view=asset['bufferViews'][asset['images'][0]['bufferView']]
        jpg=raw[view['byteOffset']:][:view['byteLength']]
        assert jpg==open('tmp/'+path+'.jpg','rb').read()
        assert list(bpy.data.images.load(os.path.abspath('tmp/'+path+'.jpg')).size)==[dim,dim]
        prim=asset['meshes'][0]['primitives'][0]
        attrs={k:fetch(asset,raw,index) for k,index in prim['attributes'].items()}
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert np.allclose(np.linalg.norm(attrs['NORMAL'],axis=1),1,atol=1e-5)
        assert np.all((attrs['TEXCOORD_0']>=0)&(attrs['TEXCOORD_0']<=1))
        assert len(fetch(asset,raw,prim['indices']))<=3*limit
        xyz=attrs['POSITION']
        if meshname=='sword':
            assert np.allclose(xyz.max(0),[.104,.963,.019],atol=1e-5)
            grip=xyz[np.isclose(np.linalg.norm(xyz[:,[0,2]],axis=1),.014) & (abs(xyz[:,1])<.09)]
            assert np.allclose((grip.min(0)+grip.max(0))*.5,0,atol=1e-6)
        else:
            assert np.allclose(np.ptp(xyz,axis=0)[:2],.56)
            assert np.isclose(xyz[:,2].max(),.15)
            handle=xyz[(abs(xyz[:,0])<.016)&(abs(xyz[:,2])<.017)&np.isclose(abs(xyz[:,1]),.064,atol=.004)]
            assert np.allclose((handle.max(0)+handle.min(0))*.5,0,atol=1e-6)
        print('verified standalone',path,dim,xyz.min(0),xyz.max(0))
    # Inspect the six file motions after a completely fresh import
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(disable_bone_shape=True,filepath=os.path.abspath('out/sw-hero.glb'))
    ar=bpy.data.objects['sw-human']
    print('arm',ar.name,len(ar.data.bones),'images',[(a.name,a.size[:]) for a in bpy.data.images])
    print('objects',[(x.name,x.type) for x in bpy.data.objects])
    print('actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    for name in cloth:
        assert ar.data.bones[name].parent.name==cloth[name][0]
        assert np.allclose(np.array(ar.data.bones[name].head_local),cloth[name][1],atol=1e-6)
        print(name,ar.data.bones[name].parent.name,ar.data.bones[name].head_local[:])
    assert len(bpy.data.actions)==6 and len(ar.data.bones)==32
    assert sorted(x.name for x in bpy.context.scene.objects if x.type=='MESH')==sorted(names)
verify()
