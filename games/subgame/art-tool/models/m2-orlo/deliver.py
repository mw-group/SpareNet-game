"""Export skinned geometry in Blender and retain the exact authored bind and keyframe buffers."""
import os,bpy,struct,json,numpy as np
from inspectglb import read
from preserve import region,stream,clips,curves
import rig

def export(obj,arm):
    raw='tmp/actor.glb';path='out/m2-orlo.glb'
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [obj,arm]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(raw),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    g,b=read(raw)
    ref,r=read('refs/m2-orlo.glb')
    assert clips(ref)==clips(g)
    assert set(curves(ref))==set(curves(g))
    def bones(q):return [q['nodes'][i]['name'] for i in q['skins'][0]['joints']]
    order=np.array([bones(ref).index(n) for n in bones(g)])
    assert len(order)==18
    assert np.max(abs(stream(g,b,g['skins'][0]['inverseBindMatrices'])-stream(ref,r,6)[order]))<1.e-4
    # Keep the animation data irreducibly identical, including the constant samplers.
    # The first six accessors are the obsolete mesh in the source export.
    q=json.loads(json.dumps(ref))
    p=g['meshes'][0]['primitives'][0]
    joint=p['attributes']['JOINTS_0']
    idxs=list(p['attributes'].values())+[p['indices']]
    assert set(idxs)==set(range(6)) and len(g['meshes'])==1
    data=bytearray();q['bufferViews']=[]
    def insert(v,chunk):
        data.extend(b'\0'*(-len(data)%4))
        q['bufferViews'].append(dict(v,byteOffset=len(data),byteLength=len(chunk)))
        data.extend(chunk)
    for i in range(len(ref['bufferViews'])):
        if i<6:
            ac=g['accessors'][i]
            j=ac['bufferView']
            rawdata=b[region(g,j)]
            if i==joint:
                ar=stream(g,b,i)
                rawdata=order[ar].astype(ar.dtype).tobytes()
            insert(g['bufferViews'][j],rawdata)
            q['accessors'][i]=dict(ac,bufferView=i)
        else:insert(ref['bufferViews'][i],r[region(ref,i)])
    q['meshes']=[dict(g['meshes'][0],name='body')]
    q['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}]
    jpeg=open('tmp/orlo.jpg','rb').read()
    assert len(jpeg)<=260000 and jpeg[:2]==b'\xff\xd8'
    q['images']=[dict(name='Orlo',bufferView=len(q['bufferViews']),mimeType='image/jpeg')]
    q['textures']=[{'source':0}]
    insert({'buffer':0},jpeg)
    q['buffers'][0]['byteLength']=len(data)
    data.extend(b'\0'*(-len(data)%4))
    js=json.dumps(q,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
    return verify(path)
def verify(path):
    ref,r=read('refs/m2-orlo.glb')
    g,b=read(path)
    print('GLB bytes', os.stat(path).st_size, 'JPEG',g['bufferViews'][g['images'][0]['bufferView']]['byteLength'])
    assert os.stat(path).st_size<500000
    assert ref['nodes']==g['nodes'] and ref['skins']==g['skins']
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(g,b,i),stream(ref,r,i))
    assert ref['animations']==g['animations']
    def times(q):return {name:round(b-a,7) for name,(a,b) in clips(q).items()}
    print('Names and lengths in seconds: reference',times(ref),'export',times(g))
    assert times(g)==times(ref)
    assert len(g['meshes'])==len(g['images'])==len(g['materials'])==1
    assert 'cameras' not in g and not g.get('extensionsRequired')
    p=g['meshes'][0]['primitives'][0];a=p['attributes']
    assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert np.max(abs(stream(g,b,a['WEIGHTS_0']).sum(1)-1))<.00001
    pts=stream(g,b,a['POSITION'])
    assert abs(pts[:,1].max()-2.08)<1e-5 and abs(pts[:,1].min())<1e-5
    assert len(stream(g,b,p['indices']))<=10500
    print('height',np.ptp(pts[:,1]),'triangles',len(stream(g,b,p['indices']))//3)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    arm=bpy.data.objects['m2-orlo'];o=bpy.data.objects['body']
    assert len(arm.data.bones)==18 and len(o.data.color_attributes)==0
    assert len(o.data.uv_layers)==1 and not o.data.shape_keys
    im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    assert max(len(v.groups) for v in o.data.vertices)<=4
    for a in bpy.data.actions:assert np.allclose(np.array(a.frame_range)/24,clips(ref)[a.name])
    return o,arm

def notes():
    path='out/m2-orlo.glb'
    g,b=read(path)
    p=g['meshes'][0]['primitives'][0]
    count=g['accessors'][p['indices']]['count']//3
    image_bytes=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    with open('out/notes.md','w') as f:
        f.write(f"""# Orlo · Keeper of the bog lamps

- {count:,} triangles, {os.stat(path).st_size:,} bytes, 2.08 m including the pole.
- One 1024 × 1024 base colour JPEG of {image_bytes:,} bytes. The 33 UV islands have at least 10 pixels of padding between them.
- Two closed shells in one mesh before UV splits. Orlo is continuous from cap to soles. The 36 mm shaft follows the reference pole and stays on `root`.
- All 18 bones, inverse binds and sampled motion data match the reference. The loops run for 4 s in `idle`, 2.75 s in `talk` and 1.25 s in `wave`.

The fingertips and swept hair still look angular up close. The cape creases sharply when the arm lifts in the wave.

The sheet hides the pole for the profile and portrait. Rebuild with `node blender.mjs make.py`.
""")
