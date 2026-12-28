import bpy,bmesh,os,numpy as np, math
import form,atlas
from mathutils.bvhtree import BVHTree
def inspect(me,fs):
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('Mesh',len(bm.verts),'verts',sum(len(f.verts)-2 for f in bm.faces),'triangles',sum(not e.is_manifold for e in bm.edges),'open edges')
    print('Volume',bm.calc_volume(signed=True),'shortest',sorted((round(e.calc_length(),5),e.verts[0].index) for e in bm.edges)[:10])
    bm.to_mesh(me)
    bm.free()
    me.update()
    me.calc_loop_triangles()
    tri=me.loop_triangles
    bvh=BVHTree.FromPolygons([v.co for v in me.vertices],[t.vertices for t in tri],all_triangles=True)
    coll=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(tri[i].vertices).intersection(tri[j].vertices)]
    def detail(i):
        t=tri[i]
        return (fs[t.polygon_index][0],list(t.vertices),','.join('%0.3f'%v for v in t.center))
    print('intersections',len(coll))
    for i,j in coll[:60]:print(detail(i),detail(j))
    assert not coll
def toimage(name,data,path,jpeg=False):
    h,w,ch=data.shape
    im=bpy.data.images.new(name,width=w,height=h,alpha=False,float_buffer=False)
    rgba=np.ones((h,w,4),'f')
    rgba[:,:,:3]=np.clip(data,0,255)/255
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    sc=bpy.context.scene
    sc.render.image_settings.file_format='JPEG' if jpeg else 'PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    sc.render.dither_intensity=0
    im.save_render(os.path.abspath(path),scene=sc)
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    bpy.data.images.remove(im)
    return bpy.data.images.load(os.path.abspath(path))
def run(env):
    sc=env['sc'];args=env['args']
    rig,body=env['load']('refs/rui.glb')
    old=body.data
    p,w,fs,sizes=form.create()
    me=bpy.data.meshes.new('tailored')
    me.from_pydata(p.tolist(),[],[f for n,f,uv in fs])
    me.update()
    inspect(me,fs)
    body.data=me
    bpy.data.meshes.remove(old);me.name='body'
    for f in me.polygons:f.use_smooth=True
    if "near" in args:
        import audit
        audit.proximity(me,fs)
        return
    if 'check' in args:return
    body.vertex_groups.clear()
    for bone in rig.data.bones:
        group=body.vertex_groups.new(name=bone.name)
        for i,wt in enumerate(w):
            if wt.get(bone.name,0)>1.e-6:group.add([i],wt[bone.name],'REPLACE')
    if 'audit' in args:
        import audit
        audit.motion_check(me,body,fs,'strict' in args)
        return
    if 'fit' in args:
        import output
        env['camera']()
        output.poses(rig,body,env)
        return
    uv=me.uv_layers.new(name='Tailoring')
    uvs=atlas.mapping(fs,sizes)
    for f in me.polygons:
        n,orig,_=fs[f.index]
        for j,i in zip(f.loop_indices,f.vertices):
            uv.data[j].uv=uvs[f.index][orig.index(i)]
    sc.view_settings.view_transform='Standard'
    texture=toimage('Rui',atlas.paintmesh(me,fs,uvs),'tmp/paint.jpg',True)
    mat=bpy.data.materials.get('wax') or bpy.data.materials.new('wax')
    mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    tex=nt.nodes.new('ShaderNodeTexImage');tex.image=texture
    nt.nodes.active=tex
    shader=nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
    nt.links.new(shader.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    me.materials.append(mat)
    bpy.context.view_layer.update()
    env['camera']()
    sc.display.shading.color_type='TEXTURE'
    for i,a in enumerate((0,90,180,-90,39,136)):
        env['render']('tmp/look%d'%i,a,5 if i==4 else 25 if i==5 else 0,600,904,1.91)
    if 'quick' in args:return
    import output
    output.export(body)
    import verify,audit
    assert audit.proximity(me,fs)==0
    results=audit.motion_check(me,body,fs,True)
    verify.check(output.source,output.dest,results)
    output.poses(rig,body,env)
    import sheet
    sheet.make(env)
