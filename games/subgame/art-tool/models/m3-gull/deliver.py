"""Export sampled Blender actions. Restore exact joint and animation streams
from the original after the coordinate conversions, following refs/preserve.py."""
import os, json, struct
import numpy as np
import bpy
from rig import action
from inspectglb import read
from preserve import curves,clips,region,stream
from pathlib import Path
SOURCE='refs/m3-gull.glb'
DEST='out/m3-gull.glb'
def export(obj,arm):
    action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [obj,arm]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sampled.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    action(arm,None,1)
    main,b=read('tmp/sampled.glb');ref,r=read(SOURCE)
    print('exported clips',clips(main))
    assert clips(ref)==clips(main)
    assert curves(main).keys()==curves(ref).keys()
    def names(g):
        return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    assert names(main)==names(ref)
    assert len(main['meshes'])==1
    mesh=main['meshes'][0];mesh['name']='gull'
    g={k:ref[k] for k in ('asset','scene','scenes','nodes','skins','animations')}
    for k in ('images','textures','materials','meshes','samplers'):
        if k in main:g[k]=main[k]
    assert all(t==g["textures"][0] for t in g["textures"])
    g["textures"]=g["textures"][:1]
    for m in g["materials"]:m["pbrMetallicRoughness"]["baseColorTexture"]["index"]=0
    g['accessors']=[];g['bufferViews']=[]
    data=bytearray()
    def add(payload,props):
        i=len(g['bufferViews'])
        data.extend(b'\0'*(-len(data)%4))
        g['bufferViews'].append(dict(props,buffer=0,byteOffset=len(data),byteLength=len(payload)))
        data.extend(payload)
        return i
    def transfer(d,buf):
        cache={}
        def copy(key):
            if key not in cache:
                acc=d['accessors'][key];vi=acc['bufferView']
                idx=add(buf[region(d,vi)],d['bufferViews'][vi])
                cache[key]=len(g['accessors'])
                g['accessors'].append(dict(acc,bufferView=idx))
            return cache[key]
        return copy
    fresh=transfer(main,b);stored=transfer(ref,r)
    for prim in mesh['primitives']:
        for field,a in prim['attributes'].items():prim['attributes'][field]=fresh(a)
        prim['indices']=fresh(prim['indices'])
    for skin in g['skins']:
        skin['inverseBindMatrices']=stored(skin['inverseBindMatrices'])
    for a in g['animations']:
        for c in a['samplers']:
            for name in ('input','output'):c[name]=stored(c[name])
    assert len(g['images'])==1
    jpg=Path('tmp/paint.jpg').read_bytes()
    g['images'][0]=dict(mimeType='image/jpeg',bufferView=add(jpg,{}),name='Blackberry Post')
    data.extend(b'\0'*(-len(data)%4))
    g['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(DEST,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(data),b'BIN\x00'))
        f.write(data)
    verify()
def verify():
    ref,r=read(SOURCE)
    g,b=read(DEST)
    print('verified durations in seconds')
    for name,(start,end) in clips(ref).items():
        t0,t1=clips(g)[name]
        print(f'  {name:12} {end-start:10.6f} {t1-t0:10.6f}')
    assert g['nodes']==ref['nodes'] and clips(g)==clips(ref)
    assert g['skins'][0]['joints']==ref['skins'][0]['joints']
    assert np.array_equal(stream(g,b,g['skins'][0]['inverseBindMatrices']),stream(ref,r,ref['skins'][0]['inverseBindMatrices']))
    expected=curves(ref);actual=curves(g)
    assert actual.keys()==expected.keys()
    for key,val in actual.items():
        for field in ('input','output'):
            assert np.array_equal(stream(ref,r,expected[key][field]),stream(g,b,val[field]))
    print('all',len(expected),'action channels and bind matrices identical')
    assert 'cameras' not in g and 'extensionsRequired' not in g
    assert len(g['meshes'])==1 and g['meshes'][0]['name']=='gull'
    print(g['materials'])
    assert {m['name'] for m in g['materials']}=={'body','eyes_shine'}
    assert all(m['pbrMetallicRoughness']['baseColorTexture']['index']==0 for m in g['materials'])
    assert len(g['textures'])==len(g['images'])==1
    jpg=b[region(g,g['images'][0]['bufferView'])]
    assert jpg[:2]==b'\xff\xd8' and len(jpg)<=260000
    assert os.path.getsize(DEST)<550000
    triangles=0;pts=[]
    for p in g['meshes'][0]['primitives']:
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        assert 'targets' not in p
        t=g['accessors'][p['indices']]['count']//3;triangles+=t
        a={k:stream(g,b,i) for k,i in p['attributes'].items()}
        assert all(np.all(np.isfinite(m)) for m in a.values())
        assert np.allclose(a['WEIGHTS_0'].sum(1),1,atol=.00002)
        assert a['WEIGHTS_0'].shape[1]==4
        assert a['TEXCOORD_0'].min()>=0 and a['TEXCOORD_0'].max()<=1
        assert np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=1e-4)
        pts.extend(a['POSITION'])
        print(g['materials'][p['material']]['name'],t,'triangles')
    assert triangles<=2500
    old=np.vstack([stream(ref,r,p['attributes']['POSITION']) for p in ref['meshes'][0]['primitives']])
    ratio=np.ptp(pts,0)/np.ptp(old,0)
    print('extent ratios',ratio)
    assert abs(ratio-1).max()<.05
    print('GLB bytes',os.stat(DEST).st_size,'JPEG bytes',len(jpg),'triangles',triangles)
    return triangles,len(jpg),os.stat(DEST).st_size
def reimport():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(DEST))
    arm=bpy.data.objects['m3-gull']
    obj=bpy.data.objects['gull']
    assert obj.parent==arm and len(arm.data.bones)==12
    assert len(obj.data.uv_layers)==1 and len(obj.data.color_attributes)==0 and not obj.data.shape_keys
    im=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    assert max(len(v.groups) for v in obj.data.vertices)<=4
    assert all(abs(sum(g.weight for g in v.groups)-1)<.00002 for v in obj.data.vertices)
    ranges=clips(read(SOURCE)[0])
    assert {a.name for a in bpy.data.actions}==set(ranges)
    for a in bpy.data.actions:
        assert np.allclose(ranges[a.name],np.array(a.frame_range)/24)
    action(arm,None,1)
    return obj,arm
