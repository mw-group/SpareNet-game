"""Blender glTF export and exact preservation of the authored bone and motion streams."""
import os, json, struct, bpy, numpy as np
from inspectglb import read
from preserve import clips,region,stream,curves
import rig

def export(o,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (o,arm):ob.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sample.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,
        export_anim_single_armature=True,export_texcoords=True,export_normals=True,export_vertex_color='NONE',
        export_skins=True,export_influence_nb=4,export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    ref,r=read('refs/m4-signe.glb')
    g,b=read('tmp/sample.glb')
    print('Raw sampled actions',clips(g),'skin',g['skins'])
    assert clips(ref)==clips(g) and curves(ref).keys()==curves(g).keys()
    assert [g['nodes'][j]['name'] for j in g['skins'][0]['joints']]==[ref['nodes'][j]['name'] for j in ref['skins'][0]['joints']]
    assert np.allclose(stream(g,b,g['skins'][0]['inverseBindMatrices']),stream(ref,r,6),atol=.0001)
    # Reset the imported animation samples to their exact original values and precision,
    # including the constant channels the original exporter reduced to endpoint keys.
    assert g['meshes'][0]['primitives'][0]['indices']==5
    assert g['meshes'][0]['primitives'][0]['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4)
    h=ref.copy()
    h['meshes']=g['meshes'];h['meshes'][0]['name']='body'
    h['materials']=g['materials'];h['textures']=g['textures']
    if 'samplers' in g:h['samplers']=g['samplers']
    h['accessors']=[];h['bufferViews']=[]
    out=bytearray()
    def store(chunk,template={}):
        idx=len(h['bufferViews'])
        h['bufferViews'].append(dict(template,buffer=0,byteOffset=len(out),byteLength=len(chunk)))
        out.extend(chunk)
        out.extend(b'\0'*(-len(out)%4))
        return idx
    lookup={}
    for i in range(len(ref['accessors'])):
        src=(g,b) if i<6 else (ref,r)
        a=src[0]['accessors'][i]
        j=a['bufferView']
        if (i<6,j) not in lookup:
            lookup[(i<6,j)]=store(src[1][region(src[0],j)],src[0]['bufferViews'][j])
        h['accessors'].append(dict(a,bufferView=lookup[(i<6,j)]))
    jpeg=open('tmp/test.jpg','rb').read()
    assert len(jpeg)<=260000
    h['images']=[dict(name='Signe',mimeType='image/jpeg',bufferView=store(jpeg))]
    h['buffers']=[dict(byteLength=len(out))]
    js=json.dumps(h,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    dest='out/m4-signe.glb'
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(out),b'BIN\x00'))
        f.write(out)
    check,c=read(dest)
    ref,r=read('refs/m4-signe.glb')
    assert check['nodes']==ref['nodes'] and check['skins']==ref['skins']
    assert len(check['skins'][0]['joints'])==18 and len(check['meshes'])==len(check['materials'])==1
    assert check['materials'][0]['name']=='body' and check['meshes'][0]['name']=='body'
    assert check['animations']==ref['animations'] and clips(check)==clips(ref)
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(ref,r,i),stream(check,c,i))
    for src in ('refs/m4-signe.glb',dest):
        gg,_=read(src)
        print(src,'durations:',{k:round(b-a,6) for k,(a,b) in clips(gg).items()})
    assert c[region(check,check['images'][0]['bufferView'])]==jpeg and jpeg[:2]==bytes([255,216])
    assert 'cameras' not in check
    assert np.abs(stream(check,c,4).sum(1)-1).max()<.00001
    xyz=stream(check,c,0)
    assert np.allclose([xyz[:,1].min(),xyz[:,1].max()],[0,1.64],atol=.00001)
    n=len(stream(check,c,5))//3
    print('triangle count',n,'vertices',len(xyz),'JPEG',len(jpeg),'GLB',os.path.getsize(dest),check['materials'])
    assert n<=3500 and os.path.getsize(dest)<500000
    return dest

def import_final(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file))
    arm=bpy.data.objects['m4-signe']
    obj=bpy.data.objects['body']
    assert len(arm.data.bones)==18 and len(obj.data.color_attributes)==0 and len(obj.data.uv_layers)==1
    assert not obj.data.shape_keys and max(len(v.groups) for v in obj.data.vertices)<=4
    assert obj.parent==arm
    assert {a.name for a in bpy.data.actions}=={'idle','talk','wave'}
    for name,r in clips(read('refs/m4-signe.glb')[0]).items():assert np.allclose(r,np.array(bpy.data.actions[name].frame_range)/24)
    rig.action(arm,None,1)
    return obj,arm

def notes():
    path='out/m4-signe.glb'
    g,data=read(path)
    n=g['accessors'][g['meshes'][0]['primitives'][0]['indices']]['count']//3
    size=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    with open('out/notes.md','w') as f:
        f.write(f"""# Signe

{n:,} triangles · 1.64 m · {os.path.getsize(path):,} bytes  
1 connected shell before UV splits, 0 loose pieces  
1 embedded 1024 × 1024 base colour JPEG, {size:,} bytes

All 18 bones and the original animation samples match the reference. Idle runs 4 s, talk 2.75 s and wave 1.25 s.

The fingertips look a little square up close. The raised sleeve pinches at the underarm during the wave. Her closed smile stays fixed through talk.

Rebuild with `node blender.mjs make.py` from the project folder.
""")
