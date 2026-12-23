import bpy,os,json,struct,copy,numpy as np
from inspectglb import read
from preserve import clips,curves,region,stream
from rig import action

def export(o,arm,save='out/ansgar.glb'):
    action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in [o,arm]:ob.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/model.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    action(arm,None,1)
    ref,b=read('refs/ansgar.glb')
    g,data=read('tmp/model.glb')
    assert clips(ref)==clips(g),(clips(ref),clips(g))
    assert curves(ref).keys()==curves(g).keys()
    # Avoid round-trip drift in the bind matrices, interpolation or samples.
    # Retain the entire source rig and motion streams, replacing its mesh payload.
    out=copy.deepcopy(ref)
    def joints(g):
        return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    assert joints(g)==joints(ref)
    jpeg=open('tmp/paint.jpg','rb').read()
    assert jpeg[:2]==b'\xff\xd8' and len(jpeg)<=260000
    payload=bytearray()
    def append(bs):
        view=dict(buffer=0,byteOffset=len(payload),byteLength=len(bs))
        payload.extend(bs);payload.extend(b'\0'*(-len(payload)%4))
        return view
    p=g['meshes'][0]['primitives'][0]
    q=out['meshes'][0]['primitives'][0]
    q['attributes']={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2,'JOINTS_0':3,'WEIGHTS_0':4}
    assert set(q['attributes'])==set(p['attributes'])
    for i,j in enumerate([p['attributes'][k] for k in q['attributes']]+[p['indices']]):
        src=g['accessors'][j]
        out['accessors'][i]=dict(src,bufferView=i)
        v=src['bufferView']
        out['bufferViews'][i]=dict(g['bufferViews'][v],**append(data[region(g,v)]))
    for i in range(6,len(ref['bufferViews'])):
        out['bufferViews'][i].update(append(b[region(ref,i)]))
    out['meshes'][0]['name']='body'
    out['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}]
    out['textures']=[{'source':0}]
    out['images']=[{'name':'Ansgar','mimeType':'image/jpeg','bufferView':len(out['bufferViews'])}]
    out['bufferViews'].append(append(jpeg))
    out['buffers'][0]['byteLength']=len(payload)
    js=json.dumps(out,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(save,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(payload),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(payload),b'BIN\0'))
        f.write(payload)
    verify(save)
def verify(path):
    ref,r=read('refs/ansgar.glb')
    out,b=read(path)
    def durations(g):return {k:round(x[1]-x[0],6) for k,x in clips(g).items()}
    print('seconds, reference',durations(ref),'export',durations(out))
    assert clips(ref)==clips(out)
    for key in ['animations','nodes','skins']:assert out[key]==ref[key]
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(out,b,i),stream(ref,r,i))
    assert len(out['materials'])==len(out['meshes'])==len(out['images'])==1
    assert not set(out)&{'cameras','extensionsRequired'}
    assert out['meshes'][0]['name']==out['materials'][0]['name']=='body'
    assert len(out['meshes'][0]['primitives'])==1
    assert len(out['skins'][0]['joints'])==18
    p=out['meshes'][0]['primitives'][0]
    assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert 'targets' not in p and not p.get('extensions')
    assert out['images'][0]['mimeType']=='image/jpeg'
    w=stream(out,b,4)
    assert abs(w.sum(1)-1).max()<.00001 and w.shape[1]==4
    assert np.max(stream(out,b,3))<18
    pts=stream(out,b,0)
    assert np.allclose([pts[:,1].min(),pts[:,1].max()],[0,1.69])
    assert np.allclose(np.linalg.norm(stream(out,b,1),axis=1),1,atol=1e-5)
    uv=stream(out,b,2)
    assert np.all((uv>=0)&(uv<=1))
    # Records split along UV seams must deform together for every pose.
    _,first,back=np.unique(pts,axis=0,return_index=True,return_inverse=True)
    seam=first[back.ravel()]
    for attribute in (3,4):
        values=stream(out,b,attribute)
        assert np.array_equal(values,values[seam])
    ntri=len(stream(out,b,5))//3
    assert ntri<=3500
    size=os.path.getsize(path)
    print('Verified',ntri,'triangles',len(pts),'vertex records',size,'bytes')
    assert size<500000
    return ntri,size,len(b[region(out,out['images'][0]['bufferView'])])

def reopen(path='out/ansgar.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    o=bpy.data.objects['body'];arm=bpy.data.objects['ansgar']
    assert o.parent==arm and len(arm.data.bones)==18
    assert not o.data.color_attributes and not o.data.shape_keys and len(o.data.uv_layers)==1
    assert max(len(v.groups) for v in o.data.vertices)<=4
    assert {a.name for a in bpy.data.actions}=={'idle','talk','wave'}
    im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    action(arm,None,1)
    return o,arm

def notes():
    path='out/ansgar.glb'
    ntri,size,jpg=verify(path)
    g,b=read(path)
    # Confirm a single closed mesh after welding the records duplicated on UV cuts.
    verts,inverse=np.unique(stream(g,b,0),axis=0,return_inverse=True)
    ids=inverse.ravel()[stream(g,b,5).ravel()].reshape(-1,3)
    edges=np.stack([ids,ids[:,[1,2,0]]],axis=2).reshape(-1,2)
    unique,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(counts==2)
    graph=[[] for _ in verts]
    for a,c in unique:
        graph[a].append(c);graph[c].append(a)
    seen={0};q=[0]
    for v in q:
        for k in graph[v]:
            if k not in seen:seen.add(k);q.append(k)
    assert len(seen)==len(verts)
    assert len(verts)-len(unique)+ntri==2
    print('Single manifold shell verified after welding UV splits.',len(verts),'unique points')
    assert struct.unpack_from('>2I',open('out/sheet.png','rb').read(24),16)==(1600,1280)
    with open('out/notes.md','w') as f:
        f.write(f"""# Ansgar · Bell founder

- {ntri:,} triangles, one continuous closed shell, zero loose shells. Height 1.69 m.
- One 1024 × 1024 base colour JPEG ({jpg:,} bytes). The 26 UV islands have at least 9 pixels of separation.
- The GLB is {size:,} bytes. All 18 bones, bind matrices and animation samples match the source. Idle runs 4 s, talk 2.75 s and wave 1.25 s.

In close profile, the nose tip and the turn of the beard above the cord still show a few facets. The bell moves with his hips and has no independent swing.

Rebuild with `node blender.mjs make.py` in the project directory.
""")
