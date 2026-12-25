"""Blender action export followed by bit-exact preservation of source animation."""
import bpy,os,sys,numpy as np,json,struct
from inspectglb import read
from preserve import clips,region,stream,curves
from rig import action
def export(obj,arm):
    action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (obj,arm):o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    path=os.path.abspath('tmp/sampled.glb')
    bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1,
        export_image_format='JPEG',export_jpeg_quality=96)
    action(arm,None,1)
    ref,r=read('refs/m2-goat.glb')
    g,b=read(path)
    print('Blender sampled',clips(g),g['meshes'],g['skins'])
    print('file',os.path.getsize(path),'image',g['bufferViews'][g['images'][0]['bufferView']]['byteLength'])
    assert clips(ref)==clips(g)
    assert len(g['meshes'])==1 and len(g['materials'])==1
    assert set(curves(g))==set(curves(ref))
    delta=0
    for key,s in curves(g).items():
        rs=curves(ref)[key]
        src=stream(ref,r,rs['output'])
        dst=stream(g,b,s['output'])
        if len(src)==2:dst=dst[[0,-1]]
        else:assert np.allclose(stream(ref,r,rs['input']),stream(g,b,s['input']))
        d=np.max(abs(src-dst),axis=-1)
        if key[-1]=='rotation':d=np.minimum(d,np.max(abs(src+dst),axis=-1))
        delta=max(delta,d.max())
    print('Maximum drift prior to restoring the original samples',delta)
    assert delta<.001
    names=lambda x:[x['nodes'][j]['name'] for j in x['skins'][0]['joints']]
    assert names(g)==names(ref)
    dest='out/m2-goat.glb'
    # Keep reference action samplers, joint transforms, inverse bind matrices and hierarchy,
    # with the first six accessor slots filled by Blender's new mesh streams.
    # Blender's JPEG export can still use its internal quality of 75.
    # Encode the original sRGB atlas at the highest quality within the budget.
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard';sc.render.dither_intensity=.12
    settings=sc.render.image_settings
    settings.file_format='JPEG';settings.color_mode='RGB'
    im=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    for quality in range(98,87,-1):
        settings.quality=quality
        im.save_render(os.path.abspath('tmp/pepper.jpg'),scene=sc)
        image=open('tmp/pepper.jpg','rb').read()
        if len(image)<258000:break
    print('JPEG quality',quality,'bytes',len(image))
    data=bytearray()
    def add(block,v):
        data.extend(b'\0'*(-len(data)%4))
        v.update(byteOffset=len(data),byteLength=len(block))
        data.extend(block)
    new=g['meshes'][0]['primitives'][0]; old=ref['meshes'][0]['primitives'][0]
    old['attributes']['TEXCOORD_0']=old['attributes'].pop('COLOR_0')
    assert set(new['attributes'])==set(old['attributes'])
    access=list(old['attributes'].items())+[('indices',5)]
    for k,i in access:
        j=new['indices'] if k=='indices' else new['attributes'][k]
        acc=g['accessors'][j]
        buf=acc['bufferView']
        ref['accessors'][i]=dict(acc,bufferView=i)
        ref['bufferViews'][i]=g['bufferViews'][buf].copy()
        add(b[region(g,buf)],ref['bufferViews'][i])
    for i,v in enumerate(ref['bufferViews'][6:],6):add(r[region(ref,i)],v)
    ref['materials']=[{'name':'body','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}]
    ref['images']=[dict(name='Pepper',bufferView=len(ref['bufferViews']),mimeType='image/jpeg')]
    ref['textures']=[{'source':0}]
    ref['asset']['generator']='Blender 5.1 | Pepper'
    v=dict(buffer=0)
    ref['bufferViews'].append(v)
    add(image,v)
    data.extend(b'\0'*(-len(data)%4))
    ref['buffers'][0]['byteLength']=len(data)
    js=json.dumps(ref,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(data),b'BIN\x00'));f.write(data)
    check(dest)
    open('tmp/pepper.jpg','wb').write(image)
def check(dest):
    ref,r=read('refs/m2-goat.glb')
    g,b=read(dest)
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins']
    assert g['animations']==ref['animations']
    for j in range(6,len(ref['accessors'])):assert np.array_equal(stream(ref,r,j),stream(g,b,j))
    assert clips(g)==clips(ref)
    print('Action duration comparison, in seconds')
    for name,(a,z) in clips(ref).items():
        u,v=clips(g)[name]; print(name,'ref',z-a,'export',v-u)
    for j in (0,1,2,4):assert np.isfinite(stream(g,b,j)).all()
    assert abs(stream(g,b,4).sum(axis=1)-1).max()<1e-5
    assert stream(g,b,4).shape[1]==4
    assert abs(np.ptp(stream(g,b,0),axis=0)/np.ptp(stream(ref,r,0),axis=0)-1).max()<=.05
    im=b[region(g,g['images'][0]['bufferView'])]
    size=os.path.getsize(dest)
    print('final',len(stream(g,b,5))//3,'triangles',len(im),'bytes JPEG',size,'bytes GLB')
    print('dimensions',np.ptp(stream(g,b,0),axis=0))
    assert im[:2]==b'\xff\xd8' and len(im)<=260000 and size<500000
    assert len(stream(g,b,5))//3<=2200
def reload():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/m2-goat.glb'))
    ob=bpy.data.objects['goat'];arm=ob.parent
    assert arm.type=='ARMATURE' and len(arm.data.bones)==15
    assert len(ob.data.uv_layers)==1 and not ob.data.color_attributes and not ob.data.shape_keys
    assert ob.data.materials[0].name=='body'
    tex=next(n for n in ob.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    ob.data.materials[0].node_tree.nodes.active=tex
    assert tuple(tex.image.size)==(1024,1024)
    ref,_=read('refs/m2-goat.glb')
    assert {a.name for a in bpy.data.actions}==set(clips(ref))
    for a in bpy.data.actions:assert np.allclose(np.array(a.frame_range)/24,clips(ref)[a.name])
    action(arm,None,1)
    return ob,arm
