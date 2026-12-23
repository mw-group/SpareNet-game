"""Sample all actions, check the round trip, keep authored tracks byte-exact."""
import bpy,os,rig,numpy as np,struct,json
from inspectglb import read
from preserve import clips,curves,region,stream
def export(body,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [body,arm]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sampled.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    g,b=read('tmp/sampled.glb')
    ref,r=read('refs/odila.glb')
    print('Blender export',clips(g),g['meshes'],g['skins'],g['materials'])
    assert clips(g)==clips(ref)
    assert [n['name'] for n in ref['nodes']]==[n['name'] for n in g['nodes']]
    assert g['skins'][0]['joints']==ref['skins'][0]['joints']
    re=curves(ref);new=curves(g);assert set(re)==set(new)
    peak=0
    for key,chan in re.items():
        orig=stream(ref,r,chan['output'])
        val=stream(g,b,new[key]['output'])
        times=stream(g,b,new[key]['input'])
        src=stream(ref,r,chan['input'])
        if len(src)==2:
            orig=orig[0]+(orig[1]-orig[0])*(times-src[0])/(src[1]-src[0])
        else:assert np.allclose(times,src)
        diff=abs(val-orig).max(1)
        if key[-1]=='rotation':diff=np.minimum(diff,abs(val+orig).max(1))
        peak=max(peak,diff.max())
    print('Maximum resampling delta',peak)
    assert peak<.001
    # Match the reference layout for bones and animations. Reuse the exact
    # samples (including original endpoint-only channels) to remove float drift.
    assert g['meshes'][0]['primitives'][0]['indices']==5
    assert g['meshes'][0]['primitives'][0]['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4)
    ref['meshes']=g['meshes'];ref['meshes'][0]['name']='body'
    ref['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}]
    ref['textures']=[{'source':0}]
    data=bytearray()
    for i in range(len(ref['accessors'])):
        a=g if i<6 else ref
        v=a['accessors'][i]['bufferView']
        assert v==i
        chunk=(b if i<6 else r)[region(a,v)]
        ref['accessors'][i]=a['accessors'][i]
        ref['bufferViews'][v]=dict(a['bufferViews'][v],byteOffset=len(data))
        data+=chunk;data+=bytes(-len(data)%4)
    jpg=open('tmp/colour.jpg','rb').read()
    ref['images']=[{'name':'Odila','mimeType':'image/jpeg','bufferView':len(ref['bufferViews'])}]
    ref['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(jpg)))
    data+=jpg;data+=bytes(-len(data)%4)
    ref['buffers']=[{'byteLength':len(data)}]
    js=json.dumps(ref,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    with open('out/odila.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
    check()
def check():
    a,b=read('refs/odila.glb')
    g,d=read('out/odila.glb')
    assert a['nodes']==g['nodes'] and a['skins']==g['skins'] and g['animations']==a['animations']
    assert a['accessors'][6:]==g['accessors'][6:]
    for i in range(6,len(a['accessors'])):
        assert np.array_equal(stream(a,b,i),stream(g,d,i))
    assert clips(a)==clips(g)
    for file in ['refs/odila.glb','out/odila.glb']:
        print(file,'lengths (seconds)',{name:round(e-s,6) for name,(s,e) in clips(read(file)[0]).items()})
    assert len(g['skins'][0]['joints'])==18
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==1
    assert g['meshes'][0]['name']==g['materials'][0]['name']=='body'
    assert 'extensionsRequired' not in g and 'cameras' not in g
    assert np.allclose(stream(g,d,4).sum(1),1)
    assert np.allclose(np.linalg.norm(stream(g,d,1),axis=1),1,atol=2e-5)
    assert np.allclose([stream(g,d,0)[:,1].min(),stream(g,d,0)[:,1].max()],[0,1.64],atol=1e-5)
    jpg=d[region(g,g['images'][0]['bufferView'])]
    assert jpg==open('tmp/colour.jpg','rb').read()
    tri=len(stream(g,d,5))//3
    size=os.path.getsize('out/odila.glb')
    print('GLB',size,'JPEG',len(jpg),'triangles',tri,'vertices incl UV splits',len(stream(g,d,0)))
    assert size<500000 and len(jpg)<=260000 and tri<=3500
    return tri,len(jpg),size
def reimport():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/odila.glb'))
    arm=bpy.data.objects['odila'];o=bpy.data.objects['body']
    assert o.parent==arm and len(arm.data.bones)==18 and len(o.data.color_attributes)==0
    assert len(o.data.uv_layers)==1 and not o.data.shape_keys
    assert len(o.data.polygons)<=3500 and all(len(v.groups)<=4 for v in o.data.vertices)
    assert tuple(next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE').size)==(1024,1024)
    for a in bpy.data.actions:assert np.allclose(np.array(a.frame_range)/24,clips(read('refs/odila.glb')[0])[a.name])
    rig.action(arm,None,1)
    return o,arm
