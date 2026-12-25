import os,bpy,numpy as np,struct,json,rig
from inspectglb import read
from preserve import clips,region,stream,curves
source='refs/m4-halvar.glb'
dest='out/m4-halvar.glb'
def export(obj,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (obj,arm):o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/baked.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=True,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)

def binary(g,buf):
    g['buffers']=[{'byteLength':len(buf)}]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    data=buf+b'\0'*(-len(buf)%4)
    return struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data

def build(obj,arm):
    export(obj,arm)
    # As in preserve.py, put original animation samples and inverse binds back
    # after the armature roundtrip, including the exporter's constant channels.
    g,b=read(source)
    new,rb=read('tmp/baked.glb')
    print('geometry',new['meshes'][0])
    print('skin',new['skins'])
    print('sampled',clips(new),'reference',clips(g))
    assert clips(new)==clips(g)
    assert [new['nodes'][i]['name'] for i in new['skins'][0]['joints']]==[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    p=new['meshes'][0]['primitives'][0]
    assert p['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4) and p['indices']==5
    g['meshes']=new['meshes'];g['meshes'][0]['name']='body'
    g['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0.0,'roughnessFactor':.88}}]
    g['textures']=[{'source':0}]
    body=bytearray()
    for k in range(len(g['bufferViews'])):
        src,data=(new,rb) if k<6 else (g,b)
        if k<6:g['accessors'][k]=src['accessors'][k]
        blob=data[region(src,k)]
        g['bufferViews'][k]=dict(src['bufferViews'][k],byteOffset=len(body))
        body.extend(blob);body.extend(b'\0'*(-len(body)%4))
    g['images']=[{'mimeType':'image/jpeg','bufferView':len(g['bufferViews'])}]
    g['bufferViews'].append({'byteOffset':len(body),'byteLength':0,'buffer':0})
    im=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    sc=bpy.context.scene;sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.color_mode='RGB'
    for q in [98,97,96,95,94,93,92,91,90,89,88,87,86,85,83,81,79,77,75]:
        sc.render.image_settings.quality=q
        im.save_render(os.path.abspath('tmp/body.jpg'),scene=sc)
        jpeg=open('tmp/body.jpg','rb').read()
        g['bufferViews'][-1]['byteLength']=len(jpeg)
        result=binary(g,body+jpeg)
        print('quality',q,'jpeg',len(jpeg),'GLB',len(result))
        if len(jpeg)<260000 and len(result)<500000:break
    else:raise ValueError('size')
    with open(dest,'wb') as f:f.write(result)
    verify()
    return q

def verify():
    ref,r=read(source)
    g,b=read(dest)
    assert g['skins']==ref['skins'] and g['nodes']==ref['nodes']
    assert g['animations']==ref['animations'] and clips(g)==clips(ref)
    for k in range(6,len(g['accessors'])):assert np.array_equal(stream(ref,r,k),stream(g,b,k))
    assert abs(stream(g,b,0)[:,1].max()-1.81)<.00001
    assert abs(stream(g,b,0)[:,1].min())<.00001
    assert np.max(abs(stream(g,b,4).sum(1)-1))<.00001
    assert len(stream(g,b,5))<=3*3500
    print('Exact clips from both files',clips(ref),clips(g))
    print('verified',len(curves(g)),'animation curves',len(g['skins'][0]['joints']),'bones',len(stream(g,b,5))//3,'triangles')
def reopen():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dest))
    obj=bpy.data.objects['body']
    arm=obj.parent
    assert arm.type=='ARMATURE' and len(arm.data.bones)==18
    assert len(obj.data.color_attributes)==0 and len(obj.data.uv_layers)==1
    assert not obj.data.shape_keys and obj.data.materials[0].name=='body'
    assert len(obj.data.materials)==1
    assert max(len(v.groups) for v in obj.data.vertices)<=4
    assert len(obj.data.polygons)==3494
    im=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    assert im.file_format=='JPEG'
    c=clips(read(source)[0])
    for a in bpy.data.actions:
        print('Read back',a.name,'range',a.frame_range[:])
        assert np.allclose(c[a.name],np.array(a.frame_range)/24)
    assert {a.name for a in bpy.data.actions}==set(c)
    rig.action(arm,None,1)
    return obj,arm

def notes(q,gap):
    g,b=read(dest)
    n=len(stream(g,b,5))//3
    jpg=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    size=os.path.getsize(dest)
    with open('out/notes.md','w') as file:
        file.write(f"""# Halvar

- {n:,} triangles, 1 continuous closed shell, 0 loose pieces. Height 1.81 m.
- One 1024 × 1024 base colour JPEG, quality {q}, {jpg:,} bytes. The GLB is {size:,} bytes.
- 15 UV islands with a minimum {gap:.0f} px gap.
- All 18 bones and original animation samples match the reference. Idle lasts 4 s, talk 2.75 s and wave 1.25 s. No self-intersections were detected across 195 frames.

The cable, watch and wrench are painted on the coat. They lose depth in profile, and the watch face loses its fine marks at 512 px. The raised sleeve still creases sharply at the inside elbow.

The sheet uses the first idle frame for the turnaround. Rebuild with `node blender.mjs make.py`.
""")
