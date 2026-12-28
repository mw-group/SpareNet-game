"""Run node blender.mjs make.py to rebuild all three deliverables.
Optional reviews with -- ref, -- test, -- audit, -- paint or -- game.
"""
import bpy,sys,os
from mathutils import Matrix,Vector
import numpy as np
from math import pi,radians
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
for d in ("out","tmp"):Path(d).mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[arg for arg in args if arg!="--"]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30
    sc.view_settings.view_transform='Standard'
    return sc
def loadref():
    bpy.ops.import_scene.gltf(filepath=str(root/'refs/kart-moku.glb'))
    rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
    ob=next(o for o in bpy.context.scene.objects if o.type=='MESH')
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    return rig,ob
def emiss(mat,im=None,attr=''):
    mat.use_nodes=True
    nt=mat.node_tree
    nt.nodes.clear()
    output=nt.nodes.new('ShaderNodeOutputMaterial')
    em=nt.nodes.new('ShaderNodeEmission')
    if im:
        src=nt.nodes.new('ShaderNodeTexImage')
        src.image=im
    else:
        src=nt.nodes.new('ShaderNodeVertexColor')
        src.layer_name=attr
    nt.links.new(src.outputs[0],em.inputs[0])
    nt.links.new(em.outputs[0],output.inputs[0])
def arrange(ob,ang,tilt,x,z,mid=.88,scale=1,depth=0):
    deps=bpy.context.evaluated_depsgraph_get()
    data=bpy.data.meshes.new_from_object(ob.evaluated_get(deps), depsgraph=deps)
    dup=bpy.data.objects.new('render',data)
    bpy.context.collection.objects.link(dup)
    dup.matrix_world=(Matrix.Translation((x,0,z))@Matrix.Diagonal((scale,scale,scale,1))@Matrix.Rotation(radians(tilt),4,'X')@Matrix.Rotation(radians(ang),4,'Z')@Matrix.Translation((0,-depth,-mid))@ob.matrix_world)
    return dup
def render(sc,w,h,extent,name,samples=5):
    cam=bpy.data.cameras.new('Lens')
    ca=bpy.data.objects.new('Review',cam)
    bpy.context.collection.objects.link(ca)
    ca.location=(0,-15,0)
    ca.rotation_euler=(pi/2,0,0)
    cam.type='ORTHO'
    cam.ortho_scale=extent
    sc.camera=ca
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.color=(.764,.806,.841)
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(root/name)
    bpy.ops.render.render(write_still=True)
def allviews(sc,ob,name):
    for i,a in enumerate([0,90,180,-90,38,-142,0,180]):
        arrange(ob,a,[6,6,6,6,22,24,89,-89][i],(i%4-1.5)*2.15,(.5-i//4)*2.1,mid=.90)
    ob.hide_render=True
    render(sc,2000,990,8.6,name)
if 'ref' in args:
    sc=reset()
    rig,ob=loadref()
    print('ref',ob.name,rig.name,ob.matrix_world,ob.data.color_attributes.keys(),ob.material_slots.keys())
    for b in rig.data.bones:print(b.name,b.head_local[:],b.tail_local[:])
    for a in bpy.data.actions:print('action',a.name,a.frame_range[:],a.slots.keys())
    emiss(ob.data.materials[0],attr=ob.data.color_attributes[0].name)
    allviews(sc,ob,'tmp/ref.png')
sys.path.insert(0,str(root))
def build():
    global sc,rig,ob,m,mat
    import model as m
    import bmesh
    sc=reset();rig,ob=loadref()
    mat=ob.data.materials[0]
    orig=ob.data
    m.figure()
    m.kart()
    m.compact()
    print('tri',len(m.F),m.Counter(m.ID))
    me=bpy.data.meshes.new('cart.new')
    me.from_pydata((np.array(m.V)*.001).tolist(),[],m.F)
    me.update()
    me.materials.append(mat)
    ob.data=me
    bpy.data.meshes.remove(orig)
    me.name='cart'
    layer=me.uv_layers.new(name='Paint')
    layer.uv.foreach_set('vector',(np.array(m.UV,dtype='f')/1024.).ravel())
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    assert all(v.is_manifold for v in bm.verts)
    print('non-manifold',sum([int(not a.is_manifold) for a in bm.edges]),'tiny',sum([a.calc_length()<.008 for a in bm.edges]))
    bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    ob.vertex_groups.clear()
    groups={name:ob.vertex_groups.new(name=name) for name in rig.data.bones.keys()}
    for i,d in enumerate(m.W):
        for k,w in d.items():
            if w>0:groups[k].add([i],w,'REPLACE')
    bpy.context.view_layer.update()
    print('mods',ob.modifiers.keys())
def inspectmesh(verbose=True):
    import mathutils
    from collections import Counter
    V=[v.co for v in ob.data.vertices]
    F=[p.vertices[:] for p in ob.data.polygons]
    tree=mathutils.bvhtree.BVHTree.FromPolygons(V,F,all_triangles=True)
    hit=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i])&set(F[j])]
    def pos(i):return tuple(int(round(x*1000)) for x in V[i])
    tiny=[(pos(i),pos(j)) for e in ob.data.edges for i,j in [e.vertices] if (V[i]-V[j]).length<.008]
    assert not tiny and not hit, (tiny,hit[:8])
    for k,v in enumerate(ob.data.vertices):
        for p,_,i,d in tree.find_nearest_range(v.co,.004):
            if k not in F[i] and ob.data.polygons[i].normal.dot(v.normal)>.55:
                raise ValueError(('Surface clearance',k,i,d))
    print("Rest mesh passed surface and edge checks.")
def pose(a,f):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False
    ad.action=None
    for p in rig.pose.bones:p.matrix_basis=Matrix.Identity(4)
    act=bpy.data.actions[a]
    ad.action=act
    ad.action_slot=act.slots[0]
    sc.frame_set(int(f*1.25),subframe=f*1.25%1)
    bpy.context.view_layer.update()
def reopen():
    global sc,rig,ob,mat
    import deliver
    sc=reset()
    bpy.ops.import_scene.gltf(filepath=str(deliver.OUTPUT.absolute()))
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    ob=next(o for o in sc.objects if o.type=='MESH')
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    mat=ob.data.materials[0]
    im=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
    emiss(mat,im)
if 'game' in args:
    reopen()
    pose('idle',19)
    sc.world=bpy.data.worlds.new('Paper')
    sc.world.color=(.2,.22,.26)
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.18,.22,.27,1)
    cam=bpy.data.cameras.new('Lens')
    ca=bpy.data.objects.new('Review',cam)
    bpy.context.collection.objects.link(ca)
    ca.location=(0,3.89,2.05)
    ca.rotation_euler=(Vector((0,0,.89))-ca.location).to_track_quat('-Z','Y').to_euler()
    cam.lens=28
    sc.camera=ca
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=12
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.render.resolution_x=1000
    sc.render.resolution_y=560
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=str(root/'tmp/game.png')
    bpy.ops.render.render(write_still=True)
def audit():
    import mathutils
    actions=[(a.name,round(a.frame_range[1]/1.25)) for a in bpy.data.actions]
    for a,n in actions:
        stats=m.Counter()
        for f in range(0,n+1):
            pose(a,f)
            geo=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
            V=[v.co[:] for v in geo.data.vertices]
            tree=mathutils.bvhtree.BVHTree.FromPolygons(V,m.F,all_triangles=True)
            pairs={(m.ID[i],m.ID[j]) for i,j in tree.overlap(tree) if i<j and not set(m.F[i])&set(m.F[j])}
            stats.update(pairs)
        print("24 fps contact review",a,stats)
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()

if not args or any(k in args for k in ['test','audit','paint','export']):
    import paint,deliver
    build()
    inspectmesh()
    if not args or 'audit' in args:audit()
    if not args or 'paint' in args:
        im=paint.bake(sc,ob)
        if 'paint' in args:
            emiss(mat,im)
            allviews(sc,ob,'tmp/paint.png')
    if not args or 'export' in args:
        deliver.export(ob,sc,rig)
        deliver.compare()
if not args or 'sheet' in args:
    import layout
    reopen()
    layout.sheet(sc,ob,pose,arrange,emiss,render)
