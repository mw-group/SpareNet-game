"""Run node blender.mjs make.py to build and verify all three deliverables.
Inputs are refs/crew0.glb (rig and samples) and concept.png (face paint).
Optional single stages: ref, clay, test, moves, check, export, sheet.
The proof sheet and distance preview are rendered from the reimported GLB.
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
import numpy as np
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print(base,args)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
bpy.ops.import_scene.gltf(filepath=base+'/refs/crew0.glb')
rig=next(o for o in scene.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
old=bpy.data.objects['soft']
def reference():
    mesh=bpy.data.meshes.new_from_object(old.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mesh.transform(old.matrix_world)
    mesh.color_attributes.active_color=mesh.color_attributes[0]
    old.hide_render=True
    for theta,elev,x,y,z in [(0,0,0,0,1.28),(180,0,0,0,.3),(90,0,-.79,0,-.77),(-90,0,.79,0,-.77),(0,90,0,0,-1.78)]:
        ob=bpy.data.objects.new('ref',mesh)
        scene.collection.objects.link(ob)
        ob.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(-math.radians(elev),4,'X')@Matrix.Rotation(math.radians(theta),4,'Z')@Matrix.Translation((0,.45,-.38))
    cam=bpy.data.objects.new('lens',bpy.data.cameras.new('lens'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.location=(0,-8,-.15)
    cam.rotation_euler.x=math.pi/2
    cam.data.type='ORTHO'
    cam.data.ortho_scale=4.28
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='VERTEX'
    scene.display.shading.background_type='WORLD'
    scene.world=bpy.data.worlds.new('sky')
    scene.world.color=(.23,.27,.3)
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=1240,1640,100
    scene.render.filepath=base+'/ref.png'
    bpy.ops.render.render(write_still=True)
if 'ref' in args:reference()
def build():
    import form as f, bmesh
    from mathutils.bvhtree import BVHTree
    global soft
    mesh=bpy.data.meshes.new('Rower')
    mesh.from_pydata([(x*.001,-d*.001,z*.001) for x,d,z in f.V],[],f.F)
    mesh.update()
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    print('Nonmanifold',sum(not e.is_manifold for e in bm.edges),'loose',sum(not v.link_edges for v in bm.verts),'volume',bm.calc_volume(signed=True))
    bvh=BVHTree.FromBMesh(bm)
    overlap=[(a,b) for a,b in bvh.overlap(bvh) if a<b and not set(f.F[a]).intersection(f.F[b])]
    print('intersections',len(overlap))
    for a,b in overlap[:6]:print('cross',a,b,f.regions[a],f.regions[b],np.round([np.mean([f.V[i] for i in f.F[j]],0) for j in (a,b)]))
    assert not overlap and bm.calc_volume(signed=True)>0
    bm.free()
    uv=mesh.uv_layers.new(name='Paint')
    for poly,chart in zip(mesh.polygons,f.UV):
        poly.use_smooth=True
        for i in poly.loop_indices:
            uv.data[i].uv=np.array(chart[f.F[poly.index].index(mesh.loops[i].vertex_index)])/1024
    soft=old
    soft.data=mesh
    soft.vertex_groups.clear()
    for b in rig.data.bones:
        group=soft.vertex_groups.new(name=b.name)
        for i,w in enumerate(f.W):
            if b.name in w:group.add([i],w[b.name],'REPLACE')
    mat=bpy.data.materials['wax']
    mesh.materials.append(mat)
    bpy.context.view_layer.objects.active=soft
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.delete_loose()
    bpy.ops.object.mode_set(mode='OBJECT')
    print('Weights',max(len(v.groups) for v in mesh.vertices),'modifiers',list(soft.modifiers))
    if "clay" not in args and "check" not in args:
        import paint
        paint.apply(mat,base,scene)
def setup(textured=True):
    global cam
    cam=bpy.data.objects.new('lens',bpy.data.cameras.new('lens'))
    scene.collection.objects.link(cam)
    scene.camera=cam
    cam.data.type='ORTHO'
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT' if textured else 'STUDIO'
    scene.display.shading.color_type='TEXTURE' if textured else 'SINGLE'
    scene.display.shading.background_type='WORLD'
    scene.world=bpy.data.worlds.new('sky')
    scene.world.color=(.37,.45,.5)
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    scene.display.render_aa='16'
def preview(name,textured):
    setup(textured)
    cam.location=(0,-8,0)
    cam.rotation_euler.x=math.pi/2
    cam.data.ortho_scale=3.6
    soft.hide_render=True
    # Orthographic details plus a complete pair of sculls
    for i,(az,el,px,pz) in enumerate([(0,0,0,0),(90,0,1,0),(180,7,2,0),(38,15,0,1),(-90,0,1,1),(-145,49,2,1),(0,24,1,2)]):
        ob=soft.copy();ob.modifiers.clear();ob.hide_render=False
        scene.collection.objects.link(ob)
        ob.matrix_world=Matrix.Translation(((px-1)*.925,0,(1-pz)*.92))@Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')@Matrix.Translation((0,.43,-(.335 if i==6 else .455)))
        if i<6:
            import bmesh
            ob.data=soft.data.copy()
            bm=bmesh.new();bm.from_mesh(ob.data)
            bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)>.46],context='VERTS')
            bm.to_mesh(ob.data);bm.free()
    scene.render.resolution_x,scene.render.resolution_y=1740,1620
    scene.render.filepath=base+'/'+name+'.png'
    bpy.ops.render.render(write_still=True)
if 'ref' not in args:
    build()
    if 'clay' in args or 'test' in args:preview('study','clay' not in args)
    if 'moves' in args:
        import moves
        moves.test(rig,soft)
        setup();moves.gallery(rig,soft,scene,cam,base)
    if 'check' in args:
        import moves
        moves.test(rig,soft)
    if 'export' in args or not args:
        import package
        package.export(soft)
        package.report()
    if 'sheet' in args or not args:
        import moves,layout
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene=bpy.context.scene
        scene.render.fps=24
        bpy.ops.import_scene.gltf(filepath=base+'/out/lh-paperboats.glb')
        rig=next(o for o in scene.objects if o.type=='ARMATURE')
        soft=bpy.data.objects['soft']
        nt=soft.data.materials[0].node_tree
        nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
        assert not moves.test(rig,soft)
        setup()
        layout.proof(rig,soft,scene,cam,base)
        layout.sheet(rig,soft,scene,cam,base)
    if 'angles' in args:
        import layout
        setup();layout.angles(rig,soft,scene,cam,base)
