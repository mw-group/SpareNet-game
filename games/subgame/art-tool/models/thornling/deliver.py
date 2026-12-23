"""Export the sampled actions, then restore the exact source joint data.

Use Blender's geometry accessors. Preserve inverse binds and the original
sampled animation streams, including the constant channel optimisations.
"""
import os,copy,struct,json
import bpy
import numpy as np
from inspectglb import read
from preserve import clips,region,stream,curves
import rig
dest='out/thornling.glb'
original='refs/thornling.glb'

def export(obj,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [arm,obj]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    obj.data.attributes.remove(obj.data.attributes['param'])
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sampled.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1,export_image_format='AUTO')
    rig.action(arm,None,1)
    g,b=read('tmp/sampled.glb')
    ref,data=read(original)
    assert clips(g)==clips(ref)
    assert curves(ref).keys()==curves(g).keys()
    assert [g['nodes'][j]['name'] for j in g['skins'][0]['joints']]==[ref['nodes'][j]['name'] for j in ref['skins'][0]['joints']]
    assert g['skins']==ref['skins']
    assert [ma['name'] for ma in g['materials']]==['body','eyes_shine']
    assert len(g['images'])==1
    # Repack without any of the old mesh payload.
    final=copy.deepcopy(ref)
    final['materials']=g['materials']
    final['meshes']=g['meshes']
    final['textures']=g['textures'][:1]
    for ma in final['materials']:ma['pbrMetallicRoughness']['baseColorTexture']['index']=0
    if 'samplers' in g:final['samplers']=g['samplers']
    final['asset']=g['asset']
    result=bytearray()
    def put(view,payload):
        view['byteOffset']=len(result)
        view['byteLength']=len(payload)
        result.extend(payload)
        result.extend(b'\0'*(-len(result)%4))
    for i,v in enumerate(final['bufferViews']):
        if i<12:
            j=g['accessors'][i]['bufferView']
            assert ref['accessors'][i]['bufferView']==i
            final['accessors'][i]=dict(g['accessors'][i],bufferView=i)
            v=final['bufferViews'][i]=dict(g['bufferViews'][j])
            put(v,b[region(g,j)])
        else:put(v,data[region(ref,i)])
    view={'buffer':0}
    final['images']=[{'name':'Bramble','bufferView':len(final['bufferViews']),'mimeType':'image/jpeg'}]
    final['bufferViews'].append(view)
    put(view,open('tmp/atlas.jpg','rb').read())
    final['buffers'][0]['byteLength']=len(result)
    js=json.dumps(final,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(result),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(result),b'BIN\0'))
        f.write(result)
    verify()

def verify():
    g,b=read(dest)
    ref,data=read(original)
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins']
    assert clips(g)==clips(ref)
    for name,t in clips(g).items():
        d=clips(ref)[name]
        print('duration (source, final)',name,d[1]-d[0],t[1]-t[0])
    assert g['animations']==ref['animations']
    for a in range(12,len(ref['accessors'])):
        assert g['accessors'][a]==ref['accessors'][a]
        assert np.array_equal(stream(g,b,a),stream(ref,data,a))
    assert len(g['images'])==len(g['textures'])==len(g['meshes'])==1
    assert [ma['name'] for ma in g['materials']]==['body','eyes_shine']
    assert 'cameras' not in g and 'extensionsRequired' not in g
    assert g['meshes'][0]['name']=='seed'
    assert [p['material'] for p in g['meshes'][0]['primitives']]==[0,1]
    welded={}
    directed=set()
    tris=0
    for p in g['meshes'][0]['primitives']:
        ix=p['attributes']
        assert set(ix)=={'POSITION','TEXCOORD_0','NORMAL','JOINTS_0','WEIGHTS_0'}
        assert 'targets' not in p
        assert g['materials'][p['material']]['pbrMetallicRoughness']['baseColorTexture']['index']==0
        w=stream(g,b,ix['WEIGHTS_0'])
        assert w.shape[1]==4 and np.max(abs(w.sum(1)-1))<1.e-5
        assert np.allclose(np.linalg.norm(stream(g,b,ix['NORMAL']),axis=1),1,atol=.0001)
        # A UV or material boundary may duplicate a vertex, never its skin.
        pos=stream(g,b,ix['POSITION'])
        if p['material']==0:assert abs(pos[:,1].min())<1.e-6
        else:assert np.all(pos[:,2]>.16) and np.all(pos[:,1]>.37)
        joints=stream(g,b,ix['JOINTS_0'])
        assert np.max(joints)<len(g['skins'][0]['joints'])
        lookup=[]
        for point,ids,values in zip(pos,joints,w):
            influence=tuple(sorted((int(k),float(v)) for k,v in zip(ids,values) if v>0))
            key=tuple(point)
            index,prev=welded.setdefault(key,(len(welded),influence))
            assert prev==influence
            lookup.append(index)
        for u,v,t in np.array(lookup)[stream(g,b,p['indices']).reshape(-1,3)]:
            for edge in ((u,v),(v,t),(t,u)):
                assert edge not in directed
                directed.add(edge)
        tris+=g['accessors'][p['indices']]['count']//3
    assert all((j,i) in directed for i,j in directed)
    graph=[set() for _ in welded]
    for i,j in directed:graph[i].add(j)
    visited={0};queue=[0]
    for i in queue:
        for j in graph[i]-visited:visited.add(j);queue.append(j)
    assert len(visited)==len(welded) and len(welded)-len(directed)//2+tris==2
    print('One closed shell,',len(visited),'welded positions with consistent weights.')
    def bounds(g,b):
        return np.ptp(np.concatenate([stream(g,b,p['attributes']['POSITION']) for p in g['meshes'][0]['primitives']]),axis=0)
    dims=bounds(g,b);delta=dims/bounds(ref,data)-1
    print('width height depth',dims,'size change',delta)
    assert max(abs(delta))<.05
    image=b[region(g,g['images'][0]['bufferView'])]
    assert image[:2]==b'\xff\xd8'
    i=image.find(b'\xff\xc0')
    assert i>0 and struct.unpack_from('>HH',image,i+5)==(512,512)
    print('verified',tris,'tris',len(image),'JPEG bytes',os.path.getsize(dest),'file bytes')
    assert tris<=2500 and len(image)<=260000 and os.path.getsize(dest)<550000

def reopen():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(dest))
    body=bpy.data.objects['seed'];arm=bpy.data.objects['thornling']
    rig.action(arm,None,1)
    assert len(arm.data.bones)==10 and body.parent==arm
    assert len(body.data.uv_layers)==1 and not body.data.color_attributes and not body.data.shape_keys
    for material in body.data.materials:
        im=next(n.image for n in material.node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(im.size)==(512,512)
    final,_=read(dest)
    assert len(body.data.polygons)==sum(final['accessors'][p['indices']]['count']//3
        for p in final['meshes'][0]['primitives'])
    assert max(len(v.groups) for v in body.data.vertices)<=4
    g,_=read(original)
    assert set(clips(g))=={a.name for a in bpy.data.actions}
    for a in bpy.data.actions:
        assert np.allclose(clips(g)[a.name],np.array(a.frame_range)/24)
    print('Imported final file, 9 actions preserved, 10 bones, one UV map.')
    return body,arm

def notes(islands,gap,coverage):
    g,b=read(dest)
    count=sum(g['accessors'][p['indices']]['count']//3 for p in g['meshes'][0]['primitives'])
    image=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    with open('out/notes.md','w',encoding='utf-8') as file:
        file.write(f"""# Thornling

{count:,} triangles · 1 continuous closed shell · 0 loose pieces · {os.path.getsize(dest):,} bytes

One embedded 512 × 512 base colour JPEG uses {image:,} bytes. The {islands} UV islands cover {coverage:.0%} of the atlas with a {gap:.0f} px minimum gap.

The ten bones, inverse binds and all nine clips match the reference, including key values and durations. The sheet shows wind at frame 19, leap at 8 and hit at 7.

I'd like a little more spring in the leaves. They move with the body on the original rig. The lower coil still flattens quite hard on landing.

Rebuild with `node blender.mjs make.py`.
""")
