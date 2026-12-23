"""Sample all actions in Blender, then put the exact original rest and motion
streams back into the GLB. Only geometry and colour belong to the new asset."""
import bpy,os,struct,json
import numpy as np
from inspectglb import read
from preserve import region,stream,curves,clips
from rig import action

source='refs/m2-lantern.glb'
dest='out/m2-lantern.glb'
def export(o,arm):
    action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for thing in [o,arm]:thing.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    tmp='tmp/sampled.glb'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(tmp),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',
        export_animations=True,export_frame_step=1,export_frame_range=False,export_morph=False,
        export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,
        export_influence_nb=4,export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    action(arm,None,1)
    ref,raw=read(source);g,data=read(tmp)
    assert clips(g)==clips(ref),(clips(g),clips(ref))
    assert set(curves(g))==set(curves(ref))
    def joints(model):return [model['nodes'][i]['name'] for i in model['skins'][0]['joints']]
    assert joints(g)==joints(ref)
    assert len(g['meshes'])==1 and len(g['meshes'][0]['primitives'])==2
    assert all(t==g['textures'][0] for t in g['textures'])
    g['textures']=g['textures'][:1]
    for m in g['materials']:m['pbrMetallicRoughness']['baseColorTexture']['index']=0
    # Both have two primitives with five streams and an index array each.
    # Keep node order, IDs and all original animation storage, including
    # the two-sample static channels. Repack only the prefix and the atlas.
    for key in ('materials','meshes','images','textures','samplers'):
        if key in g:ref[key]=g[key]
    ref['meshes'][0]['name']='cage'
    out=bytearray()
    def push(blob):
        out.extend(blob)
        out.extend(bytes(-len(out)%4))
    for k,view in enumerate(ref['bufferViews']):
        if k<12:
            idx=g['accessors'][k]['bufferView']
            ref['accessors'][k]=dict(g['accessors'][k],bufferView=k)
            blob=data[region(g,idx)]
            view=g['bufferViews'][idx]
        else:blob=raw[region(ref,k)]
        ref['bufferViews'][k]=dict(view,byteOffset=len(out))
        push(blob)
    jpg=open('tmp/gouache.jpg','rb').read()
    assert len(ref['images'])==1 and jpg[:2]==b'\xff\xd8'
    ref['images'][0]=dict(name='Bog lantern',bufferView=len(ref['bufferViews']),mimeType='image/jpeg')
    ref['bufferViews'].append(dict(buffer=0,byteOffset=len(out),byteLength=len(jpg)))
    push(jpg)
    ref['buffers'][0]['byteLength']=len(out)
    js=json.dumps(ref,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(out),b'BIN\0'));f.write(out)
    return check()
def check():
    g,b=read(dest);ref,r=read(source)
    assert clips(g)==clips(ref) and ref['nodes']==g['nodes'] and ref['skins']==g['skins']
    assert g['animations']==ref['animations']
    # compare all input and output samples byte for byte, including inverse binds
    for i in range(12,len(ref['accessors'])):
        assert np.array_equal(stream(g,b,i),stream(ref,r,i))
    a=clips(ref);d=clips(g)
    for name,(st,en) in a.items():
        print('%-13s reference %.6fs   export %.6fs'%(name,en-st,d[name][1]-d[name][0]))
    assert [m['name'] for m in g['materials']]==['body','eyes_shine']
    assert all(m['pbrMetallicRoughness']['baseColorTexture']['index']==0 for m in g['materials'])
    assert 'cameras' not in g and 'extensionsRequired' not in g
    assert len(g['meshes'])==len(g['images'])==len(g['textures'])==1
    tex=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    def extent(model,data):
        q=np.vstack([stream(model,data,p['attributes']['POSITION']) for p in model['meshes'][0]['primitives']])
        return np.ptp(q,axis=0)
    delta=extent(g,b)/extent(ref,r)-1
    print('envelope delta',delta)
    assert np.max(abs(delta))<=.05
    tris=0
    for p in g['meshes'][0]['primitives']:
        attrs=p['attributes']
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
        assert np.allclose(stream(g,b,attrs['WEIGHTS_0']).sum(1),1)
        assert np.allclose(np.linalg.norm(stream(g,b,attrs['NORMAL']),axis=1),1,atol=.001)
        tris+=g['accessors'][p['indices']]['count']//3
    size=os.path.getsize(dest)
    print(tris,'triangles, JPEG',tex,'GLB',size,'bytes')
    assert tris<=2500 and tex<=260000 and size<=550000
    return tris,tex,size
def notes(tris,tex,size):
    with open('out/notes.md','w') as f:
        f.write(f"""# Bog lantern

{tris:,} triangles · one 512 × 512 base colour JPEG ({tex:,} bytes) · {size:,} bytes in the GLB.

Five closed shells before UV splits. The cage, roots, arms, leaf roof and hook form one continuous surface. The seed with its face, hinged door, rose and letter are separate.

All eight clips match the reference names, time ranges and sample values. The bind matrices and bone transforms also match.

The very ends of the roots look angular close up. The mouth opens wider than it grows tall because of the original bone's scale axes.

Rebuild with `node blender.mjs make.py`.
""")
