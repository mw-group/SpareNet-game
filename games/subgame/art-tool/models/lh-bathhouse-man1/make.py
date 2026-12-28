"""Build and check the complete delivery with node blender.mjs make.py.
Use -- ref to render the source, -- clay to preview topology, -- check
to inspect deformation, and -- testpose to include motion thumbnails.
"""
import sys, os
import bpy
from mathutils import Vector
from math import radians, sin,cos,pi
import numpy as np
D=os.path.dirname(os.path.realpath(__file__))
os.chdir(D)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
def read(path):
    bpy.ops.import_scene.gltf(filepath=os.path.join(D,path))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    return arm,bpy.data.objects['soft']
def setup(work=True):
    global cam
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    sc.render.engine='BLENDER_WORKBENCH' if work else 'CYCLES'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sc.display.render_aa='8'
def render(name,angle=0,size=1.62,w=400,h=640,center=(0,0,.75),pitch=0,dist=5,persp=False):
    a=radians(angle);p=radians(pitch)
    cam.location=Vector(center)+Vector((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))*dist
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if persp else 'ORTHO'
    cam.data.ortho_scale=size
    cam.data.lens=cam.data.sensor_width*dist/size
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=D+'/tmp/'+name+'.png'
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    arm,obj=read('refs/man1.glb')
    print(arm,arm.matrix_world,obj.matrix_world, obj.data.color_attributes.keys(),obj.data.uv_layers.keys())
    for b in arm.data.bones:print(b.name,tuple(round(i,5) for i in b.head_local),tuple(round(i,5) for i in b.tail_local))
    for a in bpy.data.actions:print(a.name,a.frame_range)
    for n in obj.data.materials[0].node_tree.nodes:print(n)
    setup()
    if len(obj.data.color_attributes):sc.display.shading.color_type='VERTEX'
    for i,ang in enumerate([0,90,180,270,40,-135]):render('old'+str(i),ang)
if 'ref' not in args:
    import shape as geo, bmesh
    arm,obj=read('refs/man1.glb')
    geo.build()
    me=bpy.data.meshes.new('carving')
    me.from_pydata((np.array(geo.P)*.001).tolist(),[],geo.F)
    mesh0=obj.data
    obj.data=me
    bpy.data.meshes.remove(mesh0)
    me.name='soft'
    import atlas
    atlas.layout(me)
    bm=bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    oldids=bm.verts.layers.int.new("cage")
    for i,p in enumerate(bm.verts):p[oldids]=i
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print('boundary',sum(e.is_boundary for e in bm.edges),'non manifold',sum(not e.is_manifold for e in bm.edges))
    bm.to_mesh(me);bm.free()
    me.update()
    for group in list(obj.vertex_groups):obj.vertex_groups.remove(group)
    for bone in arm.data.bones:obj.vertex_groups.new(name=bone.name)
    for idx,item in enumerate(me.attributes['cage'].data):
        for bone,w in geo.W[item.value].items():
            if w>0:obj.vertex_groups[bone].add([idx],w,'REPLACE')
    me.attributes.remove(me.attributes['cage'])
    for p in me.polygons:p.use_smooth=True
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
    import qa
    qa.test(me)
    if 'clay' in args:
        setup()
        sh=sc.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True;sh.cavity_type='BOTH';sh.curvature_ridge_factor=1.25
        for i,ang in enumerate([0,90,180,35,-140]):render('clay'+str(i),ang,size=1.59,h=840,w=480,pitch=4)
    if 'clay' not in args:
        import paint
        pic=atlas.bake(me,tree,paint.shade)
        mat=bpy.data.materials['wax']
        nt=mat.node_tree;nt.nodes.clear()
        bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
        out=nt.nodes.new('ShaderNodeOutputMaterial')
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=pic
        nt.links.new(tex.outputs[0],bs.inputs[0]);nt.links.new(bs.outputs[0],out.inputs[0])
        nt.nodes.active=tex
        me.materials.append(mat)
        setup()
        for i,ang in enumerate([0,90,180,-34,139,270]):render('paint'+str(i),ang,size=1.59,h=900,w=480,pitch=3)
        render('portrait',0,.59,700,710,(0,0,1.22))
        import motion
        if 'testpose' in args or 'check' in args:
            motion.assess(arm,obj,render,'check' in args)
        if not args or 'deliver' in args:
            import export_model
            export_model.export(obj)
            export_model.verify()
            # Round trip the actual file used in-game before making the sheet.
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc=bpy.context.scene;sc.render.fps=24
            arm,obj=read(export_model.NEW)
            print('Reimport',len(arm.data.bones),'bones,',len(bpy.data.actions),'actions')
            setup()
            sc.display.render_aa='16'
            import sheet
            sheet.sc=sc;motion.sc=sc
            motion.prepare(arm)
            motion.pose(arm,'ready',.25)
            for j,(dist,angle) in enumerate([(4,0),(2.5,180)]):
                render('distance'+str(j),angle,dist*1.04,800,560,(0,0,.77),6,dist,True)
            sheet.make(arm,obj,render)
