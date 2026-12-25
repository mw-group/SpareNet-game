"""A lossless round trip for the rig. Use Blender for skinning and export.
Substitute the original samples before writing to avoid any drift or change of interpolation."""
import bpy,os,json,struct,numpy as np
from inspectglb import read
from preserve import region,stream,curves,clips
import rig
source='refs/m4-boar.glb'
final='out/m4-boar.glb'
def export(obs,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o,tags,ids in obs:o.select_set(True)
    arm.select_set(True);bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sampled.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    ref,raw=read(source);g,data=read('tmp/sampled.glb')
    print('sampled',clips(g))
    assert clips(g)==clips(ref)
    def joints(g):
        return [g['nodes'][n]['name'] for n in g['skins'][0]['joints']]
    print(joints(g))
    assert joints(g)==joints(ref)
    assert set(curves(g))==set(curves(ref))
    doc={k:ref[k] for k in ('asset','scene','scenes','nodes','skins','animations')}
    doc.update({k:g[k] for k in ('meshes','materials','images','textures','samplers') if k in g})
    assert [m['name'] for m in doc['meshes']]==['boar','shield']
    doc['bufferViews']=[];doc['accessors']=[];out=bytearray()
    def add(chunk,info):
        out.extend(b'\0'*(-len(out)%4))
        idx=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(info,buffer=0,byteOffset=len(out),byteLength=len(chunk)))
        out.extend(chunk)
        return idx
    memo={}
    def copy(src,buf,i):
        key=id(src),i
        if key in memo:return memo[key]
        a=src['accessors'][i];j=a['bufferView']
        view=add(buf[region(src,j)],src['bufferViews'][j])
        memo[key]=len(doc['accessors'])
        doc['accessors'].append(dict(a,bufferView=view))
        return memo[key]
    doc['textures']=doc['textures'][:1]
    for mat in doc['materials']:mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
    for mesh in doc['meshes']:
        if mesh['name']=='shield':
            skin=doc['skins'][0]
            skin['inverseBindMatrices']=copy(ref,raw,skin['inverseBindMatrices'])
        for p in mesh['primitives']:
            for key,i in list(p['attributes'].items()):p['attributes'][key]=copy(g,data,i)
            p['indices']=copy(g,data,p['indices'])
    for act in doc['animations']:
        for s in act['samplers']:
            for key in ('input','output'):s[key]=copy(ref,raw,s[key])
    assert len(doc['images'])==1
    tex=open('tmp/blackthorn.jpg','rb').read()
    doc['images']=[dict(name='Blackthorn',mimeType='image/jpeg',bufferView=add(tex,{}))]
    out.extend(b'\0'*(-len(out)%4))
    doc['buffers']=[dict(byteLength=len(out))]
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(final,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(out),b'BIN\x00'));f.write(out)
    verify()
def bounds(g,b):
    return np.ptp(np.concatenate([stream(g,b,p['attributes']['POSITION']) for m in g['meshes'] for p in m['primitives']]),axis=0)
def verify():
    ref,raw=read(source);g,b=read(final)
    assert ref['nodes']==g['nodes']
    assert ref['skins']==g['skins']
    i=g['skins'][0]['inverseBindMatrices']
    assert np.array_equal(stream(g,b,i),stream(ref,raw,i))
    assert clips(g)==clips(ref)
    for name,(a,c) in clips(ref).items():
        p,q=clips(g)[name]
        print('seconds',name,'original %.6f export %.6f'%(c-a,q-p))
    c0,c1=curves(ref),curves(g)
    assert c0.keys()==c1.keys()
    for key,s in c0.items():
        t=c1[key];assert t.get('interpolation')==s.get('interpolation')
        for k in ('input','output'):assert np.array_equal(stream(ref,raw,s[k]),stream(g,b,t[k]))
    print('intact sampled tracks',len(c1),'size XZY',bounds(g,b),'ref',bounds(ref,raw))
    assert np.max(np.abs(bounds(g,b)/bounds(ref,raw)-1))<.05
    tris=0;points=0
    for m in g['meshes']:
        print(m['name'])
        for p in m['primitives']:
            a=p['attributes']
            assert set(a)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
            w=stream(g,b,a['WEIGHTS_0'])
            assert np.max(abs(w.sum(1)-1))<.00001
            if m['name']=='shield':assert np.all(stream(g,b,a['JOINTS_0'])[w>.001]==1)
            uv=stream(g,b,a['TEXCOORD_0']);assert uv.min()>=0 and uv.max()<=1
            t=g['accessors'][p['indices']]['count']//3;tris+=t;points+=len(w)
            print(g['materials'][p['material']]['name'],t,'triangles',len(w),'vertices')
    tex=b[region(g,g['images'][0]['bufferView'])]
    print('export',tris,'triangles,',points,'vertices incl. splits,',len(tex),'JPEG bytes,',os.stat(final).st_size,'bytes')
    assert tris<=3000 and len(tex)<260000 and os.stat(final).st_size<550000
    assert len(g['images'])==1 and tex[:2]==b'\xff\xd8'
    assert len(g['materials'])==3 and len(g['meshes'])==2
    assert 'cameras' not in g and 'extensionsRequired' not in g
    import validate
    assert validate.audit(g,b)>=8
    print('GLB checks passed')
def reopen():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(final))
    arm=bpy.data.objects['m4-boar'];body=bpy.data.objects['boar'];crest=bpy.data.objects['shield']
    assert len(arm.data.bones)==13
    assert [m.name for m in body.data.materials]==['body','eyes_shine','lit_shine']
    assert [m.name for m in crest.data.materials]==['body']
    for o in (body,crest):
        assert o.parent==arm
        assert len(o.data.color_attributes)==0 and len(o.data.uv_layers)==1 and not o.data.shape_keys
        assert max(len(v.groups) for v in o.data.vertices)<=4
    im=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    ref,_=read(source)
    assert {a.name for a in bpy.data.actions}==set(clips(ref))
    for a in bpy.data.actions:assert np.allclose(clips(ref)[a.name],np.array(a.frame_range)/24)
    rig.action(arm,None,1)
    return body,crest,arm

def notes():
    g,b=read(final)
    jpeg=region(g,g['images'][0]['bufferView'])
    body,crest=[sum(g['accessors'][p['indices']]['count']//3 for p in mesh['primitives']) for mesh in g['meshes']]
    w,h,d=bounds(g,b)
    with open('out/notes.md','w',encoding='utf-8') as f:
        f.write(f"""# Ice boar

{body+crest:,} triangles across two connected shells before UV and material splits. The closed boar has {body:,} triangles. The removable crystal shield has {crest} and shares a rim with the snowy back. Hide `shield` to reveal the sealed letter.

One embedded 1024 × 1024 base colour JPEG ({jpeg.stop-jpeg.start:,} bytes). The GLB is {os.stat(final).st_size:,} bytes. At rest the boar measures {d:.3f} m long, {w:.3f} m wide and {h:.3f} m tall with the shield.

All 13 bones, inverse binds and nine sampled motions match the original. The sheet shows the last frame of wind-charge and the middle frames of charge and hit.

**Limitations**  
The heavy brow hides some of the eyes from steep overhead angles during the wind-up. The original crouch takes the feet below ground. The new hooves reach about 23 cm below the origin in wind-charge.

Rebuild from this folder with `node blender.mjs make.py`.
""")
