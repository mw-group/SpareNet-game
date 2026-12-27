"""Develop the cut as native Blender meshes, preserving the game's exact bind transforms on export."""
from form import *
import bpy, bmesh
from mathutils import Vector

def native(m):
    # The Blender frame faces -Y
    ob=bpy.data.objects.new(m.name,bpy.data.meshes.new(m.name))
    bpy.context.collection.objects.link(ob)
    me=ob.data
    me.from_pydata((m.p[:,[0,2,1]]*[.001,-.001,.001]).tolist(),[],m.f.tolist())
    me.update()
    assert not me.validate(verbose=True)
    uv=me.uv_layers.new(name='Washi')
    st=m.tex.copy().reshape(-1,2);st[:,1]=1-st[:,1]
    uv.data.foreach_set('uv',st.astype('f').ravel())
    for j,key in enumerate(bones):
        group=ob.vertex_groups.new(name=key)
        for i in np.where(m.w[:,j]>0)[0]:group.add([int(i)],float(m.w[i,j]),'REPLACE')
    bm=bmesh.new()
    bm.from_mesh(me)
    # Work on the sewn surface before splitting the vertices at the UV borders.
    assert not [e for e in bm.edges if not (e.is_boundary or e.is_contiguous)]
    assert not [v for v in bm.verts if not v.is_manifold]
    bm.normal_update()
    for face in bm.faces:face.smooth=True
    free=set(bm.verts)
    count=0
    while free:
        queue=[free.pop()]
        count+=1
        while queue:
            p=queue.pop()
            for edge in p.link_edges:
                other=edge.other_vert(p)
                if other in free:
                    queue.append(other);free.remove(other)
    bm.to_mesh(me)
    bm.free()
    me.update()
    m.shells=count
    m.obj=ob
    p=np.empty(len(me.vertices)*3,'f');n=p.copy()
    me.vertices.foreach_get('co',p)
    me.vertices.foreach_get('normal',n)
    m.normals=n.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
    m.xyz=p.reshape(-1,3)[:,[0,2,1]]*[1,1,-1]
    assert np.max(abs(m.xyz*1000-m.p))<.001
    assert np.allclose(np.linalg.norm(m.normals,axis=1),1)
    print('Blender mesh',m.name,len(m.f),'triangles,',count,'connected')
def pack(models):
    # Make large arrays directly from Blender's mesh buffers. Transcribe the source rig
    # nodes verbatim instead of allowing an FBX-style axis conversion to reroll them.
    nodes=hero.nodes
    ix={k:i for i,k in enumerate(j for j,n in enumerate(nodes) if 'mesh' not in n)}
    copied=[]
    for i in ix:
        n=deepcopy(nodes[i])
        if 'children' in n:
            n['children']=[ix[j] for j in n['children'] if j in ix]
            if not n['children']:del n['children']
        copied.append(n)
    root=next(i for i,n in enumerate(copied) if n['name']=='sw-human')
    sk=deepcopy(hero.skin)
    sk['joints']=[ix[i] for i in sk['joints']]
    if 'skeleton' in sk:sk['skeleton']=ix[sk['skeleton']]
    g=dict(asset=dict(version='2.0',generator='Blender 5.1 / Twenty-four pounds'),scene=0,scenes=[dict(nodes=[root])],nodes=copied,
           skins=[sk],accessors=[],bufferViews=[],images=[],meshes=[],materials=deepcopy(hero.g['materials']),
           textures=[dict(source=0)],extensionsUsed=['KHR_materials_unlit'])
    g['materials'][0]['name']='Roof lead'
    data=bytearray()
    def chunk(payload):
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(data),byteLength=len(payload)))
        data.extend(payload);data.extend(bytes(-len(data)%4))
        return len(g['bufferViews'])-1
    def acc(d,typ=None,extent=False):
        a=dict(bufferView=chunk(d.tobytes()),count=len(d),type=typ or 'VEC'+str(d.shape[1]),componentType={'<f4':5126,'<u2':5123,'|u1':5121}[d.dtype.str])
        if extent:a.update(min=d.min(0).tolist(),max=d.max(0).tolist())
        g['accessors'].append(a)
        return len(g['accessors'])-1
    sk['inverseBindMatrices']=acc(hero.fetch(hero.skin['inverseBindMatrices']),'MAT4')
    jpg=Path('tmp/ink.jpg').read_bytes()
    g['images']=[dict(name='Lead wash',mimeType='image/jpeg',bufferView=chunk(jpg))]
    for m,limit in zip(models,[1000,2900,900,1100]):
        assert len(m.f)<=limit
        g['nodes'][root]['children'].append(len(copied))
        copied.append(dict(name=m.name,mesh=len(g['meshes']),skin=0))
        uv=np.empty(len(m.f)*6,dtype='f')
        me=m.obj.data
        me.uv_layers[0].data.foreach_get('uv',uv)
        uv=uv.reshape(-1,2)
        uv[:,1]=1-uv[:,1]
        faces=np.array([p.vertices[:] for p in me.polygons])
        multi,ind=np.unique(np.column_stack([faces.ravel(),uv]),axis=0,return_inverse=True)
        vi=multi[:,0].astype(int)
        p=m.xyz[vi].astype('<f4')
        w=m.w[vi]
        joints=np.argsort(-w,axis=1,kind='stable')[:,:4].astype('u1')
        weights=np.take_along_axis(w,joints,axis=1).astype('<f4')
        assert np.allclose(weights.sum(1),1)
        joints[weights==0]=0
        attrs=dict(POSITION=acc(p,extent=True),NORMAL=acc(m.normals[vi].astype('<f4')),TEXCOORD_0=acc(multi[:,1:].astype('<f4')),JOINTS_0=acc(joints),WEIGHTS_0=acc(weights))
        g['meshes'].append(dict(name=m.name,primitives=[dict(attributes=attrs,indices=acc(ind.ravel().astype('<u2'),'SCALAR'),material=0)]))
    g['buffers']=[dict(byteLength=len(data))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    target=Path('out/sw-plate.glb')
    target.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\0')+data)
    a=File(target)
    assert a.joints==hero.joints and np.array_equal(a.ibm,hero.ibm)
    assert not a.g.get('animations') and len(a.g['meshes'])==4
    for i,m in enumerate(models):
        q=a.mesh(i)
        assert np.allclose(q['TEXCOORD_0'][q['f']],m.tex,atol=1.e-6)
        assert np.allclose(q['POSITION'][q['f']],m.p[m.f]*.001)
    print(target,target.stat().st_size,'bytes')
def render(M):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(Path('out/sw-plate.glb').resolve()))
    print('Imported armature',[(o.name,len(o.data.bones)) for o in bpy.context.scene.objects if o.type=='ARMATURE'])
    live=list(bpy.context.scene.objects)
    rig,=[o for o in live if o.type=='ARMATURE']
    assert rig.name=='sw-human' and set(rig.data.bones.keys())==set(bones)
    assert not bpy.data.actions and not bpy.data.cameras and not bpy.data.lights
    for m in M:
        o=bpy.data.objects[m.name]
        assert o.type=='MESH' and o.find_armature()==rig
        assert len(o.data.polygons)==len(m.f) and len(o.data.uv_layers)==1
        assert not o.data.color_attributes and not o.data.shape_keys
        assert all(1<=len(pt.groups)<=4 for pt in o.data.vertices)
        assert np.allclose(np.array(o.matrix_world),np.eye(4))
    tex,=[im for im in bpy.data.images if im.source=='FILE']
    assert tuple(tex.size)==(768,768)
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3;scene.cycles.use_denoising=False
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=1728;scene.render.resolution_y=780;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new('Studio')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.38,.36,.32,1)
    scene.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=1
    for o in list(scene.objects):o.hide_render=True
    mat=bpy.data.materials.new('Unlit test')
    mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    im=nt.nodes.new('ShaderNodeTexImage')
    im.image=bpy.data.images.load(str(Path('tmp/ink.jpg').resolve()))
    out=nt.nodes.new('ShaderNodeOutputMaterial');em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(im.outputs[0],em.inputs[0]);nt.links.new(em.outputs[0],out.inputs[0])
    for j,theta in enumerate([0,90,180,-34]):
        for m in M:
            ob=bpy.data.objects.new('study',bpy.data.meshes.new('study'))
            scene.collection.objects.link(ob)
            p=skin(m.p,m.w,stand(-2))[:,:,0]
            ob.data.from_pydata((p[:,[0,2,1]]*[.001,-.001,.001]).tolist(),[],m.f.tolist())
            uv=ob.data.uv_layers.new()
            st=m.tex.copy().reshape(-1,2);st[:,1]=1-st[:,1]
            uv.data.foreach_set('uv',st.astype('f').ravel())
            ob.data.materials.append(mat)
            ob.rotation_euler.z=radians(theta)
            ob.location.x=(j-1.5)*1.045
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
    scene.collection.objects.link(cam);scene.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=4.19
    cam.location=(0,-6,1.32);cam.rotation_euler=(Vector((0,0,.9))-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(Path('tmp/studio.png').resolve())
    bpy.ops.render.render(write_still=True)
