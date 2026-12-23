"""Export the sampled Blender actions, then put back the exact authored samples.
This protects the bone rest matrices and timestamps from float conversion drift.
"""
import os,struct,json
import bpy,rig
from inspectglb import read
from preserve import clips,curves,stream,region
import numpy as np

def write(path,g,b):
    g['buffers'][0]['byteLength']=len(b)
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    b+=b'\0'*(-len(b)%4)
    with open(path,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(b),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(b),b'BIN\x00'))
        f.write(b)
def jpeg():
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.dither_intensity=0
    cfg=sc.render.image_settings
    cfg.file_format='JPEG';cfg.color_mode='RGB'
    im=bpy.data.images.load(os.path.abspath('tmp/atlas.png'),check_existing=False)
    file=os.path.abspath('tmp/base.jpg')
    for q in range(96,65,-1):
        cfg.quality=q
        im.save_render(file,scene=sc)
        if os.stat(file).st_size<259999:break
    print('Jpeg',q,os.stat(file).st_size)
    cfg.file_format='PNG';cfg.color_mode='RGBA'
    bpy.data.images.remove(im)
    return open(file,'rb').read()
def export(o,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (o,arm):ob.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    path='tmp/export.glb'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    g,b=read(path);orig,data=read('refs/runa.glb')
    assert curves(g).keys()==curves(orig).keys()
    assert clips(g)==clips(orig)
    print('Samples',clips(g),g['skins'],g['meshes'])
    assert g['skins']==orig['skins']
    assert g['meshes'][0]['primitives'][0]['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4)
    # Serialize new surface streams followed by the original bind and action streams.
    out=bytearray()
    for i,v in enumerate(orig['bufferViews']):
        if i<6:
            assert g['accessors'][i]['bufferView']==i
            orig['accessors'][i]=g['accessors'][i]
            chunk=b[region(g,i)]
            v=dict(g['bufferViews'][i])
        else:chunk=data[region(orig,i)]
        orig['bufferViews'][i]=dict(v,byteOffset=len(out))
        out.extend(chunk);out.extend(b'\0'*(-len(out)%4))
    orig['meshes']=g['meshes'];orig['meshes'][0]['name']='body'
    orig['materials']=[dict(name='body',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0,roughnessFactor=1))]
    orig['textures']=[dict(source=0)]
    pix=jpeg()
    orig['images']=[dict(name='Runa',mimeType='image/jpeg',bufferView=len(orig['bufferViews']))]
    orig['bufferViews'].append(dict(buffer=0,byteOffset=len(out),byteLength=len(pix)))
    out.extend(pix)
    write('out/runa.glb',orig,out)
    validate()
def validate():
    ref,r=read('refs/runa.glb');g,b=read('out/runa.glb')
    assert ref['skins']==g['skins'] and ref['nodes']==g['nodes'] and ref['animations']==g['animations']
    for i in range(6,len(ref['accessors'])):assert np.array_equal(stream(ref,r,i),stream(g,b,i))
    for title,model in [('Reference',ref),('Final',g)]:
        print(title,'clips in seconds', {name:round(end-start,6) for name,(start,end) in clips(model).items()})
    assert clips(g)==clips(ref)
    print('Exact samples, names, lengths, rest and inverse binds matched')
    p=stream(g,b,0)
    assert np.isclose(np.max(p[:,1]),1.45) and np.min(p[:,1])==0
    assert abs(stream(g,b,4).sum(1)-1).max()<1e-5
    assert 'cameras' not in g and 'extensionsRequired' not in g
    size=os.stat('out/runa.glb').st_size
    pix=g['bufferViews'][-1]['byteLength']
    print('GLB',size,'bytes — JPEG',pix,'bytes',len(p),'exported vertices')
    assert size<500000 and pix<260000
    return size,pix
def reopen():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath("out/runa.glb"))
    arm=bpy.data.objects['runa'];o=bpy.data.objects['body']
    im=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert len(arm.data.bones)==18 and o.parent==arm and len(o.data.color_attributes)==0
    assert not o.data.shape_keys and len(o.data.uv_layers)==1 and len(o.data.polygons)<=3500
    assert tuple(im.size)==(1024,1024)
    assert max(len(v.groups) for v in o.data.vertices)<=4
    assert {a.name for a in bpy.data.actions}=={'idle','talk','wave'}
    rig.action(arm,None,1)
    return o,arm

def geometry(obj):
    import packing
    m=obj.data
    p=np.array([v.co[:] for v in m.vertices])
    a,b=np.array([e.vertices[:] for e in m.edges]).T
    shortest=np.linalg.norm(p[a]-p[b],axis=1).min()
    print('Shortest edge',round(shortest*1000,3),'mm')
    assert shortest>=.01
    uv,extra,groups=packing.sets(obj)
    bounds=[(uv[idx].min(0),uv[idx].max(0)) for v in groups.values() for idx in v]
    gap=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print('UVs',len(bounds),'islands. Minimum bounding box gap',round(gap,3),'pixels.')
    assert gap>=8
    f=np.array([p.vertices[:] for p in m.polygons])
    print('Surface triangles',len(f))
    assert len(f)<=3500
    import bmesh
    bm=bmesh.new();bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    bm.free()
    # Outward winding by signed volume, separately for each closed shell.
    walk=[[] for _ in p]
    for i,j in zip(a,b):walk[i].append(j);walk[j].append(i)
    seen=set();parts=[]
    for i in range(len(p)):
        if i in seen:continue
        seen.add(i);q=[i]
        for k in q:
            for j in walk[k]:
                if j not in seen:q.append(j);seen.add(j)
        tri=p[f[np.isin(f[:,0],q)]]
        assert np.sum(tri[:,0]*np.cross(tri[:,1],tri[:,2]))>0
        parts.append(len(q))
    assert len(parts)==2
    print('Closed shells before UV splits',parts)

def notes():
    size,pix=validate()
    g,b=read('out/runa.glb')
    tri=len(stream(g,b,5))//3
    with open('out/notes.md','w') as fp:
        fp.write(f"""# Runa

{tri:,} triangles · 1.45 m · {size:,} bytes  
One 1024 × 1024 base colour JPEG, {pix:,} bytes. Two closed shells before UV splits. The figure is continuous from hood to soles. The staff is weighted entirely to `root`.

All 18 bones, inverse binds and original animation samples match the reference. The loops are `idle` 4 s, `talk` 2.75 s and `wave` 1.25 s. The turnaround uses the first idle frame.

**What I’d refine**  
The staff keeps its original footing. Its shaft bows about 10 cm outward to clear the moving sleeve and the crook turns outward. Her grip is loose in idle and she lets go when gesturing. The braid still has an angular fold where it leaves the hood.

Rebuild with `node blender.mjs make.py`.
""")
