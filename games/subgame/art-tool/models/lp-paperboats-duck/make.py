"""Rebuild the duck, sheet and report with `node blender.mjs make.py`.

Optional passes after -- are ref, clay, check, uv, paint, and review.
The review pass reimports the GLB on disk. Add sheet or audit to it to
re-render the plate or check the full actions without rebuilding the mesh.
"""
import os,sys,bpy,numpy as np
from mathutils import Vector,Matrix
from math import sin,cos,radians
root=os.path.dirname(os.path.realpath(__file__))
os.chdir(root)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=set(args)-{'--'}
if not args:args={'final'}
for folder in ('out','tmp'):os.makedirs(folder,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/duck.glb'))
arm=next(o for o in sc.objects if o.type=='ARMATURE')
meshes=[o for o in sc.objects if o.type=='MESH']
def setup(color):
    cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.data.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    s=sc.display.shading
    s.light='FLAT'
    s.color_type=color
    s.show_specular_highlight=False
    s.show_object_outline=False
    s.show_cavity=False
    s.show_shadows=False
    sc.display.render_aa='16'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
def view(yaw,pitch,w,h,sz=3.2,target=(0,0,.70),name='preview'):
    cam=sc.camera
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    phi,el=radians(yaw),radians(pitch)
    d=Vector((sin(phi)*cos(el),-cos(phi)*cos(el),sin(el)))
    cam.location=Vector(target)+d*8
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=sz
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    print('args',args)
    for o in list(sc.objects):
        print(o.type,o.name,o.matrix_world)
        if o.type=='MESH':
            print('colors',o.data.color_attributes.keys(),[m.name for m in o.data.materials],o.vertex_groups.keys())
            v=o.data.vertices
            for i,g in enumerate(o.vertex_groups):
                ps=np.array([tuple(a.co) for a in v if any(w.group==i and w.weight>.5 for w in a.groups)])
                if len(ps): print(g.name,len(ps),ps.min(axis=0),ps.max(axis=0))
    for b in arm.data.bones: print(b.name,b.head_local,b.tail_local)
    print('actions',[(a.name,a.frame_range[:]) for a in bpy.data.actions])
    print(arm.animation_data.action,[(t.name,[(s.action.name,s.frame_start,s.frame_end) for s in t.strips]) for t in arm.animation_data.nla_tracks])
    arm.data.pose_position='REST'
    setup('VERTEX')
    for i,(a,e) in enumerate([(35,16),(90,0),(155,28),(0,0)]):
        view(a,e,500,440,2.85,name='ref'+str(i))
def newskin(s,ob):
    import bmesh
    from collections import defaultdict
    me=bpy.data.meshes.new(ob.name+'_skin')
    me.from_pydata(s.p,[],s.f)
    me.update()
    bm=bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    if ob.name=='ring-light' and bm.faces[0].normal.z<0:
        bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:f.use_smooth=True
    old=ob.data
    ob.data=me
    bpy.data.meshes.remove(old)
    me.name=ob.name
    for b in arm.data.bones:
        if b.name not in ob.vertex_groups:ob.vertex_groups.new(name=b.name)
    for i,weights in enumerate(s.w):
        for g,w in weights.items():
            if w>0:ob.vertex_groups[g].add([i],w,'REPLACE')
    s.me=me
    s.ob=ob
    me.update()
    print('modifiers',ob.modifiers.keys(), 'triangles',len(me.loop_triangles))
    edges=defaultdict(set)
    for f,reg in zip(me.polygons,s.reg):
        for e in f.edge_keys:edges[e].add(reg)
    for e in me.edges:e.use_seam=e.key in s.seam or len(edges[e.key])>1
    return s

if not args.intersection({'ref','review'}):
    from sculpt import duck,wake
    for o in meshes:
        if o.name not in ['soft','ring-light']:o.hide_render=True
    arm.data.pose_position='REST'
    soft=newskin(duck(),sc.objects['soft'])
    ring=newskin(wake(),sc.objects['ring-light'])
    if 'clay' in args:
        setup('SINGLE')
        sh=sc.display.shading
        sh.light='STUDIO'
        sh.single_color=(.71,.472,.185)
        sh.show_cavity=True
        sh.cavity_type='BOTH'
        for i,(a,e) in enumerate([(0,0),(90,0),(130,32),(28,12),(60,-15),(180,0),(15,78)]):
            view(a,e,620,570,2.60,name='clay'+str(i))
        arm.data.pose_position='POSE'
        sc.frame_set(21)
        for i,(a,e) in enumerate([(0,8),(143,31),(80,-15)]):
            view(a,e,640,570,3.25,target=(0,0,1.02),name='flap'+str(i))
    if 'check' in args:
        from check import check
        check(soft,arm,True)
    if args.intersection({'uv','paint','fast','final'}):
        import atlas
        atlas.atlas(soft,ring)
        atlas.diagnose(soft)
    if args.intersection({'paint','fast','final'}):
        atlas.bake(soft,ring,'fast' in args)
        setup('TEXTURE')
        arm.data.pose_position='REST'
        for i,(a,e) in enumerate([(0,0),(90,0),(180,6),(34,14),(-70,24),(148,38),(-12,-8),(-90,5)]):
            view(a,e,760,690,2.65,name='paint'+str(i))
        if 'final' in args:
            import delivery
            delivery.export(arm,[ring,soft])
            report=delivery.verify()
if 'final' in args or 'review' in args:
    import delivery
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(delivery.OUTPUT))
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    for o in list(sc.objects):
        if o!=arm and o.name not in ['soft','ring-light']: o.hide_render=True
    for mat in bpy.data.materials:
        if mat.node_tree:
            tex=next((n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE'),None)
            if tex:mat.node_tree.nodes.active=tex
    setup('TEXTURE')
    def pose(action=None,index=0):
        ad=arm.animation_data
        arm.data.pose_position='POSE' if action else 'REST'
        for track in ad.nla_tracks:track.mute=True
        ad.action=None
        for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
        if action:
            act=bpy.data.actions[action]
            ad.action=act
            ad.action_slot=act.slots[0]
            sc.frame_set(int(index*2+1))
        bpy.context.view_layer.update()
    pose()
    view(-42,14,800,760,2.71,name='loaded')
    for i,(a,e) in enumerate([(173,30),(-132,29),(125,23)]):
        pose('swim',[2,6,19][i])
        dist=[4,10,20][i]
        cam=sc.camera
        cam.data.type='PERSP'
        cam.data.lens=33
        sc.render.resolution_x=720
        sc.render.resolution_y=480
        phi,el=radians(a),radians(e)
        d=Vector((sin(phi)*cos(el),-cos(phi)*cos(el),sin(el)))
        cam.location=Vector((0,0,.65))+d*dist
        cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/distance'+str(dist)+'.png')
        bpy.ops.render.render(write_still=True)
    sc.camera.data.type='ORTHO'
    for i,(act,t,angle,el) in enumerate([('swim',1,0,12),('swim',7,93,16),('swim',18,-147,28),('flap',3,16,11),('flap',9,-50,28),('flap',13,163,11)]):
        pose(act,t)
        view(angle,el,540,476,2.96 if act=='swim' else 3.22,target=(0,0,.75 if act=='swim' else .954), name='finish'+str(i))
    if 'audit' in args or 'final' in args:
        from check import final_audit
        result=final_audit(arm,pose)
    if 'sheet' in args or 'final' in args:
        from plate import sheet
        sheet(pose,view)
    if 'final' in args:
        delivery.notes(report,result)
