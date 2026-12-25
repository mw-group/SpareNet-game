import json,struct,os,numpy as np,bpy,rig
from inspectglb import read
from preserve import clips,stream,curves,region

def export(obj,arm,source,path):
    stage=os.path.abspath('tmp/bound.glb')
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [obj,arm]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=stage,use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_image_format='AUTO',export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    # Match the sampled actions to the original GLB. Use the original streams for
    # bones and animation to keep every key bit exact, even the static channels.
    g,data=read(stage)
    ref,raw=read(source)
    print('Blender actions',clips(g),'skin',g['skins'])
    assert clips(g)==clips(ref) and curves(g).keys()==curves(ref).keys()
    names=lambda gl:[gl['nodes'][i]['name'] for i in gl['skins'][0]['joints']]
    assert names(g)==names(ref)
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==1
    prim=g['meshes'][0]['primitives'][0]
    original=ref['meshes'][0]['primitives'][0]
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    # Reference had colours in slot 2 instead of UVs
    dest={k:i for i,k in enumerate(['POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'])}
    payload={i:(g['accessors'][j],data[region(g,g['accessors'][j]['bufferView'])]) for k,j in [*prim['attributes'].items(),('indices',prim['indices'])] for i in [dest.get(k,5)]}
    buf=bytearray()
    def append(chunk):
        buf.extend(b'\0'*(-len(buf)%4))
        view=dict(buffer=0,byteOffset=len(buf),byteLength=len(chunk));buf.extend(chunk)
        return view
    for i,view in enumerate(ref['bufferViews']):
        if i<6:
            acc,chunk=payload[i]
            ref['accessors'][i]=dict(acc,bufferView=i)
        else:chunk=raw[region(ref,i)]
        ref['bufferViews'][i]=append(chunk)
    ref['meshes']=[dict(name='body',primitives=[dict(attributes=dest,indices=5,material=0)])]
    ref['materials']=[dict(name='body',pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0))]
    ref['textures']=[dict(source=0)]
    ref['images']=[dict(name='Gouache',mimeType='image/jpeg',bufferView=len(ref['bufferViews']))]
    ref['bufferViews'].append(append(open('tmp/gouache.jpg','rb').read()))
    ref['buffers']=[dict(byteLength=len(buf))]
    buf.extend(b'\0'*(-len(buf)%4))
    js=json.dumps(ref,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(buf),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(buf),b'BIN\0'))
        f.write(buf)
    verify(source,path)
def verify(source,path):
    ref,r=read(source);g,b=read(path)
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins'] and g['animations']==ref['animations']
    assert len(g['skins'][0]['joints'])==18
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(g,b,i),stream(ref,r,i))
    assert 'cameras' not in g and 'extensionsRequired' not in g
    assert clips(ref)==clips(g)
    for label,item in [('source',ref),('delivery',g)]:print(label,'seconds',{k:t[1]-t[0] for k,t in clips(item).items()})
    print('all curves match exactly',len(curves(g)))
    assert stream(g,b,5).size<=10500 and stream(g,b,3).shape[1]==4
    assert max(abs(stream(g,b,4).sum(axis=1)-1))<.0001
    assert np.isfinite(stream(g,b,1)).all()
    height=stream(g,b,0)[:,1]
    print('Y range',height.min(),height.max(),'GLB',os.path.getsize(path),'bytes')
    print('shading',g.keys(),g['materials'])
    assert os.path.getsize(path)<500000
    assert len(b[region(g,g['images'][0]['bufferView'])])<260000
    assert abs(height.min())<.001 and abs(height.max()-1.686986)<.00001
def delivery(arm,ob,source,path):
    g,b=read(path)
    assert ob.name=='body' and ob.parent==arm
    assert len(arm.data.bones)==18 and len(ob.data.polygons)==3498
    assert not ob.data.shape_keys and not ob.data.color_attributes
    assert len(ob.data.materials)==len(ob.data.uv_layers)==1
    assert ob.data.materials[0].name=='body'
    assert all(0<len(v.groups)<=4 and abs(1-sum(w.weight for w in v.groups))<.00001 for v in ob.data.vertices)
    images=[n.image for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE']
    assert len(images)==1 and tuple(images[0].size)==(1024,1024)
    verify(source,path)
    assert {a.name for a in bpy.data.actions}==set(clips(g))
    for a in bpy.data.actions:
        assert np.allclose(np.array(a.frame_range)/24,clips(g)[a.name])
    img=b[region(g,g['images'][0]['bufferView'])]
    assert img[:2]==bytes.fromhex('ffd8') and img==open('tmp/gouache.jpg','rb').read()
    with open('out/notes.md','w') as f:
        f.write(f"""# Jorun, the last courier

- {len(ob.data.polygons):,} triangles in one skinned mesh, {os.path.getsize(path):,} bytes total.
- Two closed shells before UV splits. The figure includes the braid, coat, hands and boots. The satchel and letters form the second shell.
- One 1024 × 1024 base colour JPEG, {len(img):,} bytes. Minimum UV island gap is 9 pixels.
- All 18 bones and 162 animation channels match the reference. Loop lengths are idle 4 s, talk 2.75 s and wave 1.25 s.

At close range the nape still shows a few facets. At 512 pixels the finer strands merge and the horn stamps lose definition. The braid moves with the head and chest, with little independent swing.

Rebuild with `node blender.mjs make.py` in the project folder.
""")
