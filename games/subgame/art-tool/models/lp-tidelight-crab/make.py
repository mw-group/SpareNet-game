"""Run with node blender.mjs make.py to rebuild the GLB, sheet and notes.
Optional switches after -- are ref, clay, paint, motion, side, export, sheet and verify.
"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from pathlib import Path
from collections import Counter
base=Path(__file__).resolve().parent
os.chdir(base)
for folder in ['tmp','out']:Path(folder).mkdir(exist_ok=True)
sys.path.insert(0,str(base))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []


def load(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=str(base/file),bone_heuristic='BLENDER')
    arm=bpy.data.objects['crab']
    obj=bpy.data.objects['soft']
    return sc,arm,obj


def camera(sc):
    cd=bpy.data.cameras.new('camera')
    cam=bpy.data.objects.new('camera',cd)
    sc.collection.objects.link(cam)
    sc.camera=cam
    cd.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX'
    sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    return cam


def draw(sc,cam,az,el,scale,w,h,path,focus=(0,0,.56)):
    a,b=map(math.radians,(az,el))
    v=Vector((math.sin(a)*math.cos(b),-math.cos(a)*math.cos(b),math.sin(b)))
    cam.location=Vector(focus)+v*6
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=str(base/path)
    bpy.ops.render.render(write_still=True)


def inspect():
    sc,arm,obj=load('refs/crab.glb')
    print(arm.matrix_world,obj.matrix_world,arm.animation_data.action)
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    for b in arm.data.bones: print(b.name,tuple(b.head_local),tuple(b.tail_local))
    m=obj.data
    print(m.attributes[:],len(m.polygons))
    for g in obj.vertex_groups:
        vs=np.array([v.co[:] for v in m.vertices if any(i.group==g.index and i.weight>.1 for i in v.groups)])
        print(g.name,len(vs),vs.min(0),vs.max(0))
    arm.data.pose_position='REST'
    cam=camera(sc)
    draw(sc,cam,180,4,2.7,900,520,'tmp/ref.png')
    draw(sc,cam,85,4,2.9,720,470,'tmp/ref-side.png')
    draw(sc,cam,0,10,2.9,900,476,'tmp/ref-back.png')


def build():
    import sculpt as g, bmesh
    sc,arm,obj=load('refs/crab.glb')
    arm.data.pose_position='REST'
    mesh=bpy.data.meshes.new('newsoft')
    mesh.from_pydata(g.xyz,[],g.faces)
    mat=obj.data.materials[0]
    old=obj.data
    obj.data=mesh
    bpy.data.meshes.remove(old)
    mesh.name='soft'
    obj.vertex_groups.clear()
    groups={b.name:obj.vertex_groups.new(name=b.name) for b in arm.data.bones}
    for i,d in enumerate(g.weights):
        for key,w in d.items():groups[key].add([i],w,'REPLACE')
    mesh.materials.append(mat)
    layer=mesh.uv_layers.new(name='Paint')
    for p,us in zip(mesh.polygons,g.uv):
        for i,(u,v) in zip(p.loop_indices,us):layer.data[i].uv=(u/1024,1-v/1024)
        p.use_smooth=True
    bm=bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges)
    assert all(v.link_edges for v in bm.verts)
    assert min(e.calc_length() for e in bm.edges)>.008 and bm.calc_volume(signed=True)>0
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
    bpy.context.view_layer.update()
    return sc,arm,obj,mat


def check(sc,arm,obj,anim=False):
    import sculpt as g
    from mathutils.bvhtree import BVHTree
    for a in ([None]+list(bpy.data.actions) if anim else [None]):
        arm.data.pose_position='POSE' if a else 'REST'
        if a:
            arm.animation_data.action=a
            arm.animation_data.action_slot=a.slots[0]
        result=Counter()
        for fr in range(1,16 if a else 2):
            sc.frame_set(fr)
            m=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            co=[v.co[:] for v in m.vertices]
            tr=BVHTree.FromPolygons(co,g.faces,all_triangles=True)
            pairs=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(g.faces[i]).intersection(g.faces[j])]

            if pairs:print('sample',[(i,j,g.tags[i],g.tags[j]) for i,j in pairs[:10]])
            result.update((g.tags[i],g.tags[j]) for i,j in pairs)
        print(a,'intersections',result)
        assert not result
    arm.data.pose_position='REST'


def preview(cam,sc,angles):
    for n,(az,el) in enumerate(angles):
        draw(sc,cam,az,el,2.71,880,536,'tmp/p%d.png'%n)


def model():
    sc,arm,obj,mat=build()
    check(sc,arm,obj,True)
    cam=camera(sc)
    sc.display.shading.light='STUDIO'
    sc.display.shading.color_type='SINGLE'
    sc.display.shading.single_color=(.85,.37,.25)
    sc.display.shading.show_cavity=True
    preview(cam,sc,[(180,6),(145,24),(0,17),(90,5),(180,76)])


def paint_model():
    import paint
    sc,arm,obj,mat=build()
    img=paint.bake(obj)
    nt=mat.node_tree
    nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    shader=nt.nodes.new('ShaderNodeBsdfPrincipled')
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=img
    nt.nodes.active=tex
    nt.links.new(tex.outputs[0],shader.inputs['Base Color'])
    nt.links.new(shader.outputs[0],out.inputs['Surface'])
    mat.use_backface_culling=True
    return sc,arm,obj,mat


def test():
    sc,arm,obj,mat=paint_model()
    cam=camera(sc)
    sc.display.shading.color_type='TEXTURE'
    preview(cam,sc,[(180,5),(145,23),(0,17),(90,5),(180,53),(270,10),(215,27)])
    draw(sc,cam,175,18,3.76,252,140,'tmp/game.png')


def poses():
    sc,arm,obj,mat=paint_model()
    print('skin',obj.parent,obj.modifiers[:],obj.vertex_groups[:])
    check(sc,arm,obj,True)
    cam=camera(sc)
    sc.display.shading.color_type='TEXTURE'
    arm.data.pose_position='POSE'
    for act in bpy.data.actions:
        arm.animation_data.action=act
        arm.animation_data.action_slot=act.slots[0]
        for fr,az,el in [(1,180,10),(4,164,20),(7,220,18),(10,180,5),(13,187,7)]:
            sc.frame_set(fr)
            cs=np.array([v.co[:] for v in obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
            print(act.name,fr,cs.min(0),cs.max(0))
            draw(sc,cam,az,el,2.84,616,398,'tmp/%s%d.png'%(act.name,fr))


def export():
    sc,arm,obj,mat=paint_model()
    check(sc,arm,obj,True)
    arm.data.pose_position='POSE'
    sc.frame_start=1
    sc.frame_end=15
    sc.frame_set(1)
    bpy.ops.export_scene.gltf(filepath=str(base/'tmp/bind.glb'),export_format='GLB',
         export_image_format='JPEG',export_jpeg_quality=97,export_yup=True,
         export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,
         export_frame_step=1,export_optimize_animation_size=False,export_skins=True,
         export_normals=True,export_texcoords=True,export_materials='EXPORT',export_morph=False)

    import deliver
    deliver.finalize()
    deliver.verify()
    sc,arm,obj=load(deliver.model)
    assert obj.modifiers[0].object==arm and len(arm.data.bones)==8
    arm.data.pose_position='REST'
    cam=camera(sc)
    sc.display.shading.color_type='TEXTURE'
    draw(sc,cam,0,9,2.68,800,448,'tmp/loaded.png')
    arm.data.pose_position='POSE'
    sc.frame_set(4)
    draw(sc,cam,-16,20,2.84,616,398,'tmp/loaded4.png')
    # 60-degree horizontal FOV at 1080 pixels, from the gameplay elevation
    for dist in (4,12,30):
        draw(sc,cam,0,23,2*dist*math.tan(math.pi/6),1080,608,'tmp/distance%d.png'%dist)


def sides():
    sc,arm,obj,mat=paint_model()
    cam=camera(sc)
    sc.display.shading.color_type='TEXTURE'
    for i,(az,el) in enumerate([(90,0),(90,23),(82,12),(99,14),(110,15),(90,34)]):
        draw(sc,cam,az,el,1.93,490,460,'tmp/side%d.png'%i)


def sheet_render():
    import deliver,sheet
    sc,arm,obj=load(deliver.model)
    cam=camera(sc)
    sc.display.shading.color_type='TEXTURE'
    sheet.compose(sc,arm,obj,cam,draw)
if __name__=='__main__':
    if 'ref' in args:inspect()
    elif 'clay' in args:model()
    elif 'motion' in args:poses()
    elif 'export' in args:export()
    elif 'side' in args:sides()
    elif 'sheet' in args:sheet_render()
    elif 'paint' in args:test()
    elif 'verify' in args:
        import deliver
        deliver.notes()
    else:
        import deliver
        export()
        sheet_render()
        deliver.notes()
