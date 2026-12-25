"""Bake with Blender's exporter, retaining the original exact sampler and bind bytes."""
import bpy,os,numpy as np,struct,json
from inspectglb import read
from preserve import region,stream,clips,curves
import rig,form,checks
from collections import Counter
original='refs/m3-femke.glb';result='out/m3-femke.glb'
def export(obj,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in (obj,arm):o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    path='tmp/blender.glb'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,
        export_anim_single_armature=True,export_texcoords=True,export_normals=True,export_vertex_color='NONE',
        export_skins=True,export_influence_nb=4,export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    g,r=read(original);b,d=read(path)
    print('source',clips(g),'sampled export',clips(b))
    assert clips(g)==clips(b) and set(curves(g))==set(curves(b))
    def bones(m):return [m['nodes'][i]['name'] for i in m['skins'][0]['joints']]
    assert bones(b)==bones(g)
    assert np.allclose(stream(g,r,6),stream(b,d,b['skins'][0]['inverseBindMatrices']),atol=.000002)
    prim=b['meshes'][0]['primitives'][0]
    src=[prim['attributes'][a] for a in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]+[prim['indices']]
    assert len(g['accessors'])==len(g['bufferViews'])
    out=bytearray()
    def put(v,content):
        v.update(byteOffset=len(out),byteLength=len(content))
        out.extend(content);out.extend(b'\0'*(-len(out)%4))
    for i,a in enumerate(g['accessors']):
        assert i==a['bufferView']
        if i<6:
            a=b['accessors'][src[i]];j=a['bufferView']
            g['accessors'][i]=dict(a,bufferView=i)
            v=g['bufferViews'][i]=dict(b['bufferViews'][j])
            put(v,d[region(b,j)])
        else:
            content=r[region(g,i)]
            put(g['bufferViews'][i],content)
    g['meshes'][0]['primitives'][0]['attributes']['TEXCOORD_0']=g['meshes'][0]['primitives'][0]['attributes'].pop('COLOR_0')
    g['materials']=[dict(name='body',pbrMetallicRoughness=dict(baseColorTexture={'index':0},metallicFactor=0,roughnessFactor=.87))]
    g['textures']=[dict(source=0)]
    g['images']=[dict(mimeType='image/jpeg',bufferView=len(g['bufferViews']))]
    g['bufferViews'].append(dict(buffer=0))
    jpeg=open('tmp/paint.jpg','rb').read()
    assert jpeg[:2]==b'\xff\xd8'
    put(g['bufferViews'][-1],jpeg)
    g['buffers']=[dict(byteLength=len(out))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(result,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js);f.write(struct.pack('<I4s',len(out),b'BIN\0'));f.write(out)
    verify()
def verify():
    g,r=read(original);b,d=read(result)
    def lengths(m):return {k:round(y-x,8) for k,(x,y) in clips(m).items()}
    print('reference durations',lengths(g))
    print('output durations',lengths(b))
    print('size',os.stat(result).st_size,'image',len(d[region(b,-1)]),'split verts',b['accessors'][0]['count'])
    assert b['nodes']==g['nodes'] and b['skins']==g['skins'] and b['animations']==g['animations']
    assert clips(b)==clips(g)
    for i in range(6,len(g['accessors'])):
        assert np.array_equal(stream(b,d,i),stream(g,r,i))
    print('exact sampled channels',len(curves(g)))
    assert len(b['meshes'])==1 and len(b['materials'])==1
    assert b['meshes'][0]['name']==b['materials'][0]['name']=='body'
    assert len(b['meshes'][0]['primitives'])==len(b['images'])==len(b['textures'])==1
    prim=b['meshes'][0]['primitives'][0]
    assert prim['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4)
    assert not any(k in b for k in ('extensionsRequired','cameras','lights')) and 'targets' not in prim
    p=stream(b,d,0)
    print('bounds',p.min(0),p.max(0))
    assert abs(p[:,1].min())<.0001 and abs(p[:,1].max()-1.67)<.0001
    assert np.allclose(np.linalg.norm(stream(b,d,1),axis=1),1,atol=.0001)
    assert np.allclose(stream(b,d,4).sum(1),1,atol=.00001)
    assert len(stream(b,d,5))<=3500*3
    assert len(d[region(b,-1)])<=260000 and os.stat(result).st_size<500000
def stress(o,arm):
    d=bpy.context.evaluated_depsgraph_get()
    for a in bpy.data.actions:
        c=Counter()
        for frame in range(1,round(a.frame_range[1])+1):
            rig.action(arm,a.name,frame)
            c.update(form.crosses(o.evaluated_get(d)))
        print('contact test',a.name,c)
    rig.action(arm,None,1)
def reopen():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(result))
    o=bpy.data.objects['body'];arm=o.parent
    assert len(arm.data.bones)==18
    assert len(o.data.uv_layers)==1 and not o.data.shape_keys and not o.data.color_attributes
    assert max(len(v.groups) for v in o.data.vertices)<=4
    assert all(abs(sum(g.weight for g in v.groups)-1)<.00002 for v in o.data.vertices)
    assert {a.name for a in bpy.data.actions}=={'idle','talk','wave'}
    for a in bpy.data.actions:print(a.name,a.frame_range[:])
    rig.action(arm,None,1)
    im=next(n for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.image.size)==(1024,1024)
    o.data.materials[0].node_tree.nodes.active=im
    return o,arm

def playback(o,arm):
    """Check the final imported skin at keys and in between. UV splits must
    stay coincident. Use welded indices solely to recognize triangle neighbors."""
    from mathutils.bvhtree import BVHTree
    dg=bpy.context.evaluated_depsgraph_get()
    def coords(mesh):
        p=np.empty(len(mesh.vertices)*3,'f')
        mesh.vertices.foreach_get('co',p)
        return p.reshape(-1,3)
    p=coords(o.data)
    _,index,weld=np.unique(p,axis=0,return_index=True,return_inverse=True)
    weld=weld.reshape(-1)
    polygons=weld[np.array([f.vertices[:] for f in o.data.polygons])].tolist()
    adj=[set(t) for t in polygons]
    assert min(map(len,adj))==3
    for a in bpy.data.actions:
        first,last=map(round,a.frame_range)
        rig.action(arm,a.name,first)
        n=0
        for half in range(first*2,last*2+1):
            bpy.context.scene.frame_set(half//2,subframe=(half%2)*.5)
            p=coords(o.evaluated_get(dg).data)
            assert np.isfinite(p).all()
            assert np.max(np.abs(p-p[index][weld]))<.000002
            tree=BVHTree.FromPolygons(p[index].tolist(),polygons,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and adj[i].isdisjoint(adj[j])]
            assert not hits,(a.name,half/2,hits[:5])
            n+=1
        print('Final GLB playback',a.name,n,'poses verified')
    rig.action(arm,None,1)

def notes():
    b,d=read(result)
    p=stream(b,d,0)
    _,idx=np.unique(p,axis=0,return_inverse=True)
    faces=idx.reshape(-1)[stream(b,d,5).reshape(-1,3)]
    # Join by position across split UV seams, and count connected surfaces.
    edges=Counter()
    adj=[set() for _ in range(int(idx.max())+1)]
    for tri in faces:
        for i,v in enumerate(tri):
            w=tri[i-1]
            edges[v,w]+=1
            adj[v].add(w)
    assert all(n==edges[w,v]==1 for (v,w),n in edges.items())
    seen=set()
    shells=0
    for v in range(len(adj)):
        if v in seen:continue
        shells+=1
        queue=[v];seen.add(v)
        for vertex in queue:
            for other in adj[vertex]-seen:
                queue.append(other)
                seen.add(other)
    assert shells==4
    print('Closed shells after UV welding',shells)
    with open('out/notes.md','w') as f:
        f.write(f"""# Femke · net mender

- {len(faces):,} triangles, 1.67 m tall, {os.stat(result).st_size:,} bytes in the GLB
- One 1024 × 1024 base color JPEG of {len(d[region(b,-1)]):,} bytes
- {shells} closed shells in one mesh. The figure includes the hat and bow. The folded net with floats, wooden shuttle and sash end are separate.
- All 18 bones and sampled motion channels match the source. Idle runs 4 s, talk 2.75 s and wave 1.25 s.

The fingertips still look a little angular up close. The net bends with the shoulder and hangs quite stiffly when she waves.
""")
