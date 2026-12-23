"""Round-trip check, and bit-exact preservation of the sampled authored curves."""
import bpy,numpy as np,os,struct,json
from preserve import clips,curves,read,region,stream
import rig
src='refs/m2-nils.glb'
file='out/m2-nils.glb'
def sample_export(ob,ar):
    rig.action(ar,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (ob,ar):o.select_set(True)
    bpy.context.view_layer.objects.active=ar
    ar.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sampled.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(ar,None,1)
    g,data=read('tmp/sampled.glb')
    orig,bin0=read(src)
    print('export nodes',[(a['name'],b['name']) for a,b in zip(orig['nodes'],g['nodes'])])
    print('Imported',clips(orig),'Exported',clips(g))
    assert clips(orig)==clips(g) and set(curves(orig))==set(curves(g))
    assert all(n['name']==m['name'] for n,m in zip(orig['nodes'],g['nodes']))
    assert g['skins'][0]['joints']==orig['skins'][0]['joints']
    assert np.max(abs(stream(g,data,g['skins'][0]['inverseBindMatrices'])-stream(orig,bin0,orig['skins'][0]['inverseBindMatrices'])))<.0002
    # Avoid numerical drift of the rest pose, inverse bind and constant channels.
    # Keep the complete animation trees from the donor, with all accessor indices.
    g['nodes']=orig['nodes'];g['skins']=orig['skins'];g['animations']=orig['animations']
    g['meshes'][0]['name']='body';g['materials'][0]['name']='body'
    prim=g['meshes'][0]['primitives'][0]
    assert sorted([*prim['attributes'].values(),prim['indices']])==list(range(6))
    out=bytearray()
    def append(v,b):
        v=dict(v,byteOffset=len(out),byteLength=len(b))
        out.extend(b);out.extend(b'\0'*(-len(out)%4))
        return v
    # Mesh accessors precede the original skin and motion accessors.
    assert g['skins'][0]['inverseBindMatrices']==6
    views=[append(g['bufferViews'][i],data[region(g,i)]) for i in range(6)]
    for j in range(6,len(orig['bufferViews'])):
        if not any(a['bufferView']==j for a in orig['accessors']):
            assert j==len(orig['bufferViews'])-1
            break
        views.append(append(orig['bufferViews'][j],bin0[region(orig,j)]))
    g['accessors']=g['accessors'][:6]+orig['accessors'][6:]
    g['bufferViews']=views
    g['images']=[dict(name='Nils',mimeType='image/jpeg',bufferView=len(views))]
    for q in range(96,76,-1):
        im=bpy.data.images.load(os.path.abspath('tmp/atlas.png'),check_existing=False)
        sc=bpy.context.scene
        sc.view_settings.view_transform='Standard'
        sc.render.image_settings.file_format='JPEG';sc.render.image_settings.color_mode='RGB'
        sc.render.image_settings.quality=q;sc.render.dither_intensity=0
        im.save_render(os.path.abspath('tmp/nils.jpg'));bpy.data.images.remove(im)
        jpeg=open('tmp/nils.jpg','rb').read()
        if len(jpeg)>259800:continue
        b0=len(out)
        views.append(append({'buffer':0},jpeg))
        g['buffers'][0]['byteLength']=len(out)
        js=json.dumps(g,separators=(',',':')).encode()
        js+=b' '*(-len(js)%4)
        length=28+len(js)+len(out)
        if length<499900:break
        out=out[:b0];views.pop()
    else:raise ValueError('texture budget')
    print('JPEG quality',q,len(jpeg),'GLB',length)
    with open(file,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,length,len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(out),b'BIN\x00'));f.write(out)
    verify()
def verify():
    orig,b=read(src);g,d=read(file)
    assert orig['nodes']==g['nodes'] and orig['skins']==g['skins']
    assert orig['animations']==g['animations']
    for k in range(6,len(orig['accessors'])):assert np.array_equal(stream(orig,b,k),stream(g,d,k))
    assert len(g['images'])==len(g['meshes'])==len(g['materials'])==1
    assert g['materials'][0]['name']==g['meshes'][0]['name']=='body'
    assert len(g['meshes'][0]['primitives'])==1
    p=g['meshes'][0]['primitives'][0]
    attr=p['attributes']
    assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    pos=stream(g,d,attr['POSITION'])
    assert np.isclose(pos[:,1].max(),1.390) and np.isclose(pos[:,1].min(),0)
    assert abs(stream(g,d,attr['WEIGHTS_0']).sum(axis=1)-1).max()<.00001
    assert np.allclose(np.linalg.norm(stream(g,d,attr['NORMAL']),axis=1),1,atol=.0001)
    assert 'cameras' not in g and 'extensionsRequired' not in g
    image=d[region(g,g['images'][0]['bufferView'])]
    assert image.startswith(b'\xff\xd8') and len(image)<=260000 and os.path.getsize(file)<500000
    print('Final byte counts',len(image),os.path.getsize(file),'triangles',len(stream(g,d,p['indices']))//3,'vertices',len(pos))
    assert clips(orig)==clips(g)
    print('Matched joints, inverse bind matrices, all',len(curves(g)),'sampled curves. Reference, final durations')
    for name in clips(g):
        def duration(c):return clips(c)[name][1]-clips(c)[name][0]
        print(name,duration(orig),duration(g))

def inspect_geometry():
    """Test the serialized file, joining only duplicate positions at UV cuts."""
    from collections import Counter
    g,b=read(file)
    prim=g['meshes'][0]['primitives'][0]
    attr=prim['attributes']
    def value(name):
        return stream(g,b,attr[name])
    pos=value('POSITION')
    vertices,indices=np.unique(pos,return_inverse=True,axis=0)
    triangles=stream(g,b,prim['indices']).ravel().reshape(-1,3)
    assert len(triangles)<=3500
    welded=indices.ravel()[triangles]
    def groups(faces,count):
        adj=[set() for k in range(count)]
        for a,b,c in faces.tolist():
            adj[a].add(b);adj[b].add(c);adj[c].add(a)
        seen=set();components=[]
        for i in range(count):
            if i in seen:continue
            cc=[i];seen.add(i)
            for j in cc:
                for k in adj[j]-seen:
                    cc.append(k);seen.add(k)
            components.append(cc)
        return components
    shell=sorted(groups(welded,len(vertices)),key=len)
    assert len(shell)==2
    # Every edge has precisely one oppositely directed mate.
    edges=Counter((a,b) for t in welded for a,b in zip(t,np.roll(t,-1)))
    assert all(edges[b,a]==n==1 for (a,b),n in edges.items())
    for cc in shell:
        f=welded[np.isin(welded[:,0],cc)]
        a,b1,c=vertices[f].transpose(1,0,2)
        assert np.sum(np.cross(a,b1)*c)>0
    root=g['skins'][0]['joints'].index(next(i for i,n in enumerate(g['nodes']) if n['name']=='root'))
    weights=value('WEIGHTS_0')
    staff=np.isin(indices.ravel(),shell[0])
    assert np.array_equal(((value('JOINTS_0')==root)*weights).sum(1),staff.astype('f'))
    print('Closed outward shells',list(map(len,shell)),'staff bounds',pos[staff].min(0),pos[staff].max(0))
    uv=value('TEXCOORD_0')*1024
    charts=groups(triangles,len(pos))
    bounds=[(uv[ids].min(0),uv[ids].max(0)) for ids in charts]
    margin=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(bounds) for c,d in bounds[:i])
    print('Final UV charts',len(charts),'minimum gap in texels',margin)
    assert margin>=8
    return len(triangles),len(shell),len(charts),margin

def notes():
    verify()
    n,s,c,gap=inspect_geometry()
    glb,d=read(file)
    size=glb['bufferViews'][glb['images'][0]['bufferView']]['byteLength']
    with open('out/notes.md','w') as f:
        f.write(f"""# Nils

- {n:,} triangles, 1.39 m, {os.path.getsize(file):,} bytes.
- One `body` mesh and material. Two closed shells before UV splits. Nils is continuous from soles to bobble. The hazel stick is weighted entirely to `root`.
- One embedded 1024 × 1024 base color JPEG, {size:,} bytes. The {c} UV islands have at least {gap:.0f} pixels between them.
- The 18 joints, inverse binds and all 162 animation channels match the reference. Idle runs 4 s, talk 2.75 s and wave 1.25 s.

The brim and fingertips still look a little angular up close. At 512 px the smallest fold marks on the letter soften.

Rebuild with `node blender.mjs make.py` from the model folder.
""")
