"""Rebuild and verify the Ebbcourt player with node blender.mjs make.py.
Optional passes are inspect, clay, fast, motion, close, test, audit and out.
The full build uses only the reference GLB and these source files.
"""
import bpy,bmesh,numpy as np,os,sys
from mathutils import Vector,Matrix
from math import pi
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,ROOT)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(ROOT,args)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT,'refs/man4a.glb'))
rig=next(o for o in sc.objects if o.type=='ARMATURE')
ref=next(o for o in sc.objects if o.type=='MESH')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def camera(name,width,height,scale,center,ctype='TEXTURE',tilt=0,az=0):
    cam=bpy.data.cameras.new('sheet'); ob=bpy.data.objects.new('cam',cam);sc.collection.objects.link(ob);sc.camera=ob
    cam.type='ORTHO';cam.ortho_scale=scale
    ob.rotation_euler=(pi/2-tilt,0,az)
    ob.location=Vector(center)+ob.rotation_euler.to_matrix()@Vector((0,0,10))
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='STUDIO' if ctype=='SINGLE' else 'FLAT'
    sc.display.shading.color_type=ctype
    sc.display.shading.show_specular_highlight=False
    sc.display.render_aa='16'
    sc.render.resolution_x=width;sc.render.resolution_y=height;sc.render.resolution_percentage=100
    sc.world=bpy.data.worlds.new('BG')
    sc.world.color=(.74,.8,.8)
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.filepath=os.path.join(ROOT,name+'.png')
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(ob,do_unlink=True)
def inspection():
    print(rig,ref,ref.matrix_world,rig.matrix_world,ref.data.color_attributes[:])
    for b in rig.data.bones: print(b.name,list(b.head_local),list(b.tail_local))
    print('ACTIONS',[(a.name,list(a.frame_range)) for a in bpy.data.actions])
    print('TRACKS',[(t.name,t.mute) for t in rig.animation_data.nla_tracks])
    vs=np.array([list(ref.matrix_world@v.co) for v in ref.data.vertices])
    print(vs.min(0),vs.max(0))
    for g in ref.vertex_groups:
        p=vs[[v.index for v in ref.data.vertices if any(l.group==g.index and l.weight>.49 for l in v.groups)]]
        if len(p):print(g.name,len(p),p.min(0),p.max(0))
    ref.hide_render=True
    for i,a in enumerate([0,pi/2,pi,-pi/2,pi/4]):
        obj=bpy.data.objects.new('original',ref.data);sc.collection.objects.link(obj)
        obj.matrix_world=Matrix.Translation(((i-2)*.94,0,0))@Matrix.Rotation(a,4,'Z')@ref.matrix_world
    camera('tmp/original',1750,780,4.8,(0,0,.91),'VERTEX')
if 'inspect' in args: inspection()
if 'inspect' not in args:
    import shape as m
    m.build()
    mesh=ref.data
    mesh.clear_geometry()
    ref.vertex_groups.clear()
    mesh.from_pydata((np.array(m.P)/1000).tolist(),[],m.F);mesh.update()
    print('mesh validate',mesh.validate(verbose=True))
    bm=bmesh.new();bm.from_mesh(mesh)
    print('nonmanifold',[(e.index,[v.index for v in e.verts]) for e in bm.edges if not e.is_manifold][:20])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(mesh);bm.free();mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),bool))
    for b in rig.data.bones:
        g=ref.vertex_groups.new(name=b.name)
        for i,w in enumerate(m.W):
            if b.name in w:g.add([i],w[b.name],'REPLACE')
    # intersecting triangles in the rest cage, excluding common edges
    from mathutils.bvhtree import BVHTree
    bvh=BVHTree.FromPolygons(m.P,m.F)
    print('height',np.max(m.P,axis=0))
    clashes=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(m.F[i])&set(m.F[j])]
    print('crossings',len(clashes))
    for i,j in clashes[:40]:print(m.NAME[i],m.F[i],m.NAME[j],m.F[j])
    def views(name):
        ref.hide_render=True
        objs=[]
        for i,a in enumerate([0,pi/2,pi,-pi/4,pi/4]):
            obj=bpy.data.objects.new('copy',mesh);sc.collection.objects.link(obj)
            obj.matrix_world=Matrix.Translation(((i-2)*.86,0,0))@Matrix.Rotation(a,4,'Z')
            objs.append(obj)
        camera(name,2050,912,4.38,(0,0,.879),'SINGLE' if 'clay' in args else 'TEXTURE')
        for obj in objs:bpy.data.objects.remove(obj,do_unlink=True)
        ref.hide_render=False
    if 'clay' in args:views('tmp/clay')
    else:
        import paint
        uv=mesh.uv_layers
        while len(uv):uv.remove(uv[0])
        while len(mesh.color_attributes):mesh.color_attributes.remove(mesh.color_attributes[0])
        im=paint.bake(mesh,1 if 'fast' in args else 2)
        mat=ref.material_slots[0].material
        nodes=mat.node_tree.nodes
        nodes.clear()
        bs=nodes.new('ShaderNodeBsdfPrincipled')
        tex=nodes.new('ShaderNodeTexImage');tex.image=im
        out=nodes.new('ShaderNodeOutputMaterial')
        mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        mat.node_tree.links.new(bs.outputs[0],out.inputs['Surface'])
        nodes.active=tex
        views('tmp/turn')
        import preview
        if 'test' in args or not args:preview.proximity(ref)
        if 'audit' in args or not args:preview.audit(rig,ref,m)
        if 'motion' in args:ref.hide_render=True;preview.review(rig,ref,camera)
        if 'close' in args:preview.close(rig,ref,camera)
        if not args or 'out' in args:
            import deliver
            deliver.export(ref)
            deliver.verify()
            sc,rig,ref=deliver.reopen()
            preview.sc=sc
            deliver.distance(rig,ref,camera)
            deliver.sheet(rig,ref,camera)
