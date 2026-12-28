"""Run with node blender.mjs make.py to recreate and verify all three deliverables.
Optional -- ref, -- clay, -- paint, -- review, -- stress or -- sheet modes run individual steps."""
import bpy,sys,os
import numpy as np
from mathutils import Vector
from math import sin,cos,pi
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
print('ARGS',args)
args=[a for a in args if a!='--']
if not args or 'all' in args:args=['paint','verify','sheet']
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
ref='refs/greens3.glb'
target='out/lh-kickabout-greens3.glb'
def import_model(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.join(base,path),bone_heuristic='BLENDER')
    rig=bpy.data.objects['greens3']
    rig.data.pose_position='REST'
    body=bpy.data.objects['body']
    bpy.context.view_layer.update()
    return sc,rig,body
def render_setup(sc):
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sh.show_object_outline=False
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    cd=bpy.data.cameras.new('cam')
    cam=bpy.data.objects.new('cam',cd)
    sc.collection.objects.link(cam)
    sc.camera=cam
    cd.type='ORTHO'
    sc.render.resolution_percentage=100
    return cam
def shoot(name,angle,el,w,h,height,center):
    cam=sc.camera
    d=Vector((sin(angle)*cos(el),-cos(angle)*cos(el),sin(el)))
    cam.location=Vector(center)+d*5
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=height*max(1,w/h)
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=os.path.join(base,'tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
def inspect():
    print(rig.matrix_world,body.matrix_world,body.dimensions[:],body.bound_box[0][:],body.bound_box[6][:])
    for b in rig.data.bones:print(b.name,b.head_local[:],b.tail_local[:])
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print([(t.name,[s.action.name for s in t.strips]) for t in rig.animation_data.nla_tracks])
    print('col',[(a.name,a.domain) for a in body.data.color_attributes])
    render_setup(sc)
    sc.display.shading.color_type='VERTEX'
    for i,a in enumerate([0,pi/2,pi,-pi/2,.65]):
        shoot('ref'+str(i),a,.19 if i==4 else 0,455,630,body.dimensions.z*1.08,(0,0,body.dimensions.z*.5))
if 'ref' in args:
    sc,rig,body=import_model(ref)
    inspect()
def build():
    import form as f,bmesh
    f.P.clear();f.F.clear();f.W.clear();f.UV.clear();f.tags.clear()
    f.build()
    m=bpy.data.meshes.new('body.generated')
    m.from_pydata([v*.001 for v in f.P],[],f.F)
    m.update()
    body.data=m
    bm=bmesh.new()
    bm.from_mesh(m)
    bm.verts.ensure_lookup_table()
    assert all(v.is_manifold for v in bm.verts)
    print('nonmanifold',[(v.index,v.co[:]) for v in bm.verts if v.link_faces and not v.is_manifold][:10])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(m)
    bm.free()
    m.update()
    for p in m.polygons:p.use_smooth=True
    body.vertex_groups.clear()
    for b in rig.data.bones:body.vertex_groups.new(name=b.name)
    for i,ws in enumerate(f.W):
        for b,w in ws.items():body.vertex_groups[b].add([i],w,'REPLACE')
    bpy.context.view_layer.update()
    print('size',body.dimensions[:])
def views(prefix):
    for i,ang in enumerate([0,pi/2,pi,.71,-1.96,-.68]):
        shoot(prefix+str(i),ang,[0,0,0,.14,.3,.76][i],520,754,1.76,(0,0,.818))
if 'clay' in args:
    sc,rig,body=import_model(ref)
    build()
    render_setup(sc)
    sc.display.shading.light='STUDIO'
    sc.display.shading.show_cavity=True
    sc.display.shading.cavity_type='BOTH'
    sc.display.shading.color_type='SINGLE'
    views('clay')
def check():
    from mathutils.bvhtree import BVHTree
    m=body.data
    m.calc_loop_triangles()
    t=m.loop_triangles
    bvh=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in t],all_triangles=True)
    hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(t[i].vertices).intersection(t[j].vertices)]
    print('crossings',len(hits))
    from collections import Counter
    import form
    print(Counter((form.tags[t[i].polygon_index],form.tags[t[j].polygon_index]) for i,j in hits))
    for a,b in [e.vertices[:] for e in m.edges]:
        if (m.vertices[a].co-m.vertices[b].co).length<.0079:print('short',a,b,tuple(round(c*1000) for c in m.vertices[a].co))
    for i,j in hits[:12]:print(i,j,*[tuple(round(x*1000) for x in m.polygons[t[k].polygon_index].center) for k in (i,j)])
    print('minedge',sorted([round((m.vertices[a].co-m.vertices[b].co).length*1e3,2) for a,b in [e.vertices[:] for e in m.edges]])[:16])
if 'clay' in args:check()
if 'paint' in args:
    sc,rig,body=import_model(ref)
    import paint
    build()
    check()
    paint.paint(body.data)
    render_setup(sc)
    views('model')
    import glb
    glb.deliver(body,target)
def pose(action,frame):
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    a=bpy.data.actions[action]
    rig.animation_data.action=a
    rig.animation_data.action_slot=a.slots[0]
    sc.frame_set(frame)
    bpy.context.view_layer.update()
def motion_test():
    for a in bpy.data.actions:
        first,last=a.frame_range
        for j in range(5):
            frame=1+2*round(j*(last-1)/8)
            pose(a.name,frame)
            ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            corners=np.array([list(c) for c in ev.bound_box])
            focus=(corners.max(0)+corners.min(0))*.5
            shoot(f'{a.name}{frame:02}',-.54,.26,298,338,2.06,focus)
if 'review' in args:
    sc,rig,body=import_model(target)
    render_setup(sc)
    views('file')
    motion_test()
def stress():
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    import form
    body.data.calc_loop_triangles()
    ts=body.data.loop_triangles
    I=[list(tri.vertices) for tri in ts]
    tags=[form.tags[t.polygon_index] for t in ts]
    for a in bpy.data.actions:
        allhits=Counter()
        worst=(0,0)
        worstpairs=[]
        for frame in range(1,int(a.frame_range[1])+1,1):
            pose(a.name,frame)
            ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            v=[p.co.copy() for p in ev.data.vertices]
            b=BVHTree.FromPolygons(v,I,all_triangles=True)
            hits=[(i,j) for i,j in b.overlap(b) if i<j and not set(I[i]).intersection(I[j])]
            if len(hits)>worst[0]:
                worst=len(hits),frame
                worstpairs=hits
            allhits+=Counter((tags[i],tags[j]) for i,j in hits)
        print(a.name,'worst',worst,'contacts',allhits)
        if 'detail' in args:
            print([(str(tags[i]),str(tags[j]),tuple(round(c*1000) for c in body.data.vertices[I[i][0]].co),tuple(round(c*1000) for c in body.data.vertices[I[j][0]].co)) for i,j in worstpairs[:7]])
if 'stress' in args:
    if 'paint' not in args and 'clay' not in args:
        sc,rig,body=import_model(ref)
        build()
    stress()
if 'close' in args:
    sc,rig,body=import_model(target)
    render_setup(sc)
    for a,fr,ang in [('kick',7,1.57),('slide',7,.68),('run',13,1.2),('fall',13,1.63),('cheer',1,.2)]:
        pose(a,fr)
        shoot('look'+a,ang,.01,660,660,1.13,(0,0,.64))
if 'sheet' in args or 'verify' in args:
    sc,rig,body=import_model(target)
    if 'verify' in args:
        import inspect_asset
        text=inspect_asset.validate(ref,target)
        stats=inspect_asset.motion_check(sc,rig,body,pose)
        inspect_asset.notes(text,stats)
    if 'sheet' in args:
        import sheet
        render_setup(sc)
        sheet.compose(sc,rig,body,shoot,pose)
