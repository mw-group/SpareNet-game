"""Run node blender.mjs make.py to regenerate the model, sheet and report.
Inputs are refs/walker3.glb and the painted turnaround in concept.png.
Optional runs: ref (source views), clay, test (bake), samples, far, check.
"""
import bpy, sys, os, math
from mathutils import Vector
import numpy as np
dir=os.path.dirname(os.path.abspath(__file__))
os.chdir(dir)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,dir)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def loadfile(p):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(p))
    return next(o for o in bpy.context.scene.objects if o.type=='ARMATURE')
def setup(w,h,scale,target,angle=0):
    s=bpy.context.scene
    s.render.engine='BLENDER_WORKBENCH'
    s.display.render_aa='16'
    s.view_settings.view_transform='Standard'
    s.display.shading.light='FLAT'
    s.display.shading.color_type='VERTEX'
    s.world=bpy.data.worlds.new("World")
    s.world.color=(.044,.061,.09)
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    d=bpy.data.cameras.new("Cam");d.type='ORTHO';d.ortho_scale=scale
    c=bpy.data.objects.new("Cam",d);s.collection.objects.link(c);s.camera=c
    c.rotation_euler=(math.pi/2,0,angle)
    c.location=Vector(target)+Vector((10*math.sin(angle),-10*math.cos(angle),0))
    return s
def draw(s,name):
    s.render.filepath=os.path.abspath(name+'.png')
    bpy.ops.render.render(write_still=True)
def old():
    r=loadfile("refs/walker3.glb")
    r.data.pose_position='REST'
    for b in r.data.bones: print(b.name,tuple(round(f,4) for f in b.head_local),tuple(round(f,4) for f in b.tail_local))
    for a in bpy.data.actions:print(a.name, a.frame_range)
    for ob in [bpy.data.objects['body'],bpy.data.objects['glow']]:
        print(ob.name,ob.matrix_world,ob.bound_box[:],len(ob.data.vertices),[a.name for a in ob.data.color_attributes])
        for i in range(4):
            o=ob if i==0 else ob.copy()
            if i: bpy.context.scene.collection.objects.link(o)
            o.rotation_mode="XYZ";o.rotation_euler.z=math.pi/2*i;o.location.x=1.54*(i-1.5)
    s=setup(1800,700,6.16,(0,0,1.08))
    draw(s,'tmp/before')
if 'ref' in args:old()

import bmesh
from mathutils.bvhtree import BVHTree
def build():
    import geom as g
    g.layout()
    m=bpy.data.meshes.new('body')
    m.from_pydata(g.V,[],g.F);m.update()
    ob=bpy.data.objects.new('body',m);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    bm=bmesh.new();bm.from_mesh(m)
    li=bm.verts.layers.int.new('id0'); lf=bm.faces.layers.int.new('label')
    tags=sorted(set(g.C))
    for p in bm.verts:p[li]=p.index
    for p in bm.faces:p[lf]=tags.index(g.C[p.index])
    bmesh.ops.delete(bm,geom=[x for x in bm.verts if not x.link_edges],context='VERTS')
    bm.verts.index_update()
    for e in bm.edges:
        if not e.is_manifold: print("nonmanifold", [p[li] for p in e.verts])
        if tuple(sorted(x[li] for x in e.verts)) in g.seams:e.seam=True
        if set(tags[f[lf]] for f in e.link_faces)=={'wrist','palm'}:e.seam=True
        if set(tags[f[lf]] for f in e.link_faces)=={'neck','torso'}:e.seam=True
        if e.calc_length()<.0079:print('short',round(e.calc_length(),4),[p[li] for p in e.verts])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method="BEAUTY")
    bm.faces.index_update()
    bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    clashes=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    print('overlaps',len(clashes))
    for i,j in clashes[:30]:
        print(*(tags[bm.faces[x][lf]]+str([a[li] for a in bm.faces[x].verts]) for x in (i,j)))
    for f in bm.faces:f.smooth=True
    bm.to_mesh(m);bm.free()
    m.uv_layers.new()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.object.mode_set(mode='OBJECT')
    index=np.array([i.value for i in m.attributes['id0'].data])
    labs=[tags[i.value] for i in m.attributes['label'].data]
    edit_uv(m,labs)
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0055,shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.array([v.uv[:] for v in m.uv_layers.active.data]).reshape((-1,3,2))
    tri=np.array([f.vertices[:] for f in m.polygons])
    norms=np.array([v.normal[:] for v in m.vertices])
    print(len(m.vertices),len(tri))

    # Cosine hemisphere visibility on the fused, unwrapped surface.
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],tri.tolist(),all_triangles=True)
    ao=[]
    for p in m.vertices:
        nor=p.normal
        t=nor.orthogonal().normalized()
        b=nor.cross(t)
        shade=0.
        for j in range(64):
            a=j*2.39996;rr=math.sqrt((j+.5)/64)
            ray=nor*math.sqrt(1-rr*rr)+t*rr*math.cos(a)+b*rr*math.sin(a)
            hit=tree.ray_cast(p.co+nor*.002,ray,.125)
            if hit[-1]!=None:shade+=1-hit[-1]/.125
        ao.append(shade/64)
    np.savez('tmp/geo.npz',uv=uv,tri=tri,norms=norms,index=index,labs=labs,ao=ao)
    return ob,index,labs
def edit_uv(m,labs):
    arr=m.uv_layers.active.data
    for f,lab in zip(m.polygons,labs):
        for i in f.loop_indices:
            arr[i].uv*=1.95 if lab in ('head','eye') else .56 if lab in ('lining','sole') else 1.0
def preview(ob):
    for i,theta in enumerate([0,90,180,-32]):
        o=ob if i==0 else ob.copy()
        if i:bpy.context.scene.collection.objects.link(o)
        o.rotation_euler.z=math.radians(theta)
        o.location.x=[-1.65,-.61,.42,1.75][i]
    s=setup(1920,900,4.85,(0,0,1))
    s.display.shading.color_type='SINGLE';s.display.shading.light='STUDIO'
    s.display.shading.show_cavity=True
    draw(s,'tmp/clay')
if 'clay' in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob,index,labs=build();preview(ob)
def cached():
    import geom as g
    g.layout()
    q=np.load('tmp/geo.npz')
    m=bpy.data.meshes.new('body')
    m.from_pydata(np.array(g.V)[q['index']].tolist(),[],q['tri'].tolist());m.update()
    ob=bpy.data.objects.new('body',m);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    for f in m.polygons:f.use_smooth=True
    layer=m.uv_layers.new()
    layer.data.foreach_set('uv',q['uv'].ravel().astype('f'))
    return ob,q['index'],q['labs']
def bake(ob):
    import paint
    im=bpy.data.images.load(os.path.abspath('concept.png'))
    im.colorspace_settings.name='Non-Color'
    buf=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(buf)
    img=buf.reshape((im.size[1],im.size[0],4))[::-1,:,:3]*255
    tex=paint.raster(np.load('tmp/geo.npz'),img)
    im=bpy.data.images.new('Amber',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(np.dstack([tex/255,np.ones((1024,1024))]).astype('f').ravel())
    s=bpy.context.scene
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98;s.view_settings.view_transform='Standard'
    path=os.path.abspath('tmp/tallow.jpg')
    im.save_render(path,scene=s)
    s.render.image_settings.file_format='PNG'
    im=bpy.data.images.load(path)
    mat=bpy.data.materials.new('wax');mat.use_nodes=True
    nt=mat.node_tree;node=nt.nodes.new('ShaderNodeTexImage')
    node.image=im;nt.nodes.active=node
    nt.links.new(node.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    ob.data.materials.append(mat)
def turn(obs):
    for i,theta in enumerate([0,90,180,-36]):
        for ob in obs:
            o=ob if i==0 else ob.copy()
            if i:bpy.context.scene.collection.objects.link(o)
            o.rotation_mode='XYZ';o.rotation_euler.z=math.radians(theta)
            o.location.x=[-1.745,-.677,.39,1.81][i]
    s=setup(2120,916,5.04,(0,0,1))
    s.display.shading.color_type='TEXTURE'
    draw(s,'tmp/turn')
    s=setup(1440,720,1.61,(-1.745,0,1.616))
    s.display.shading.color_type='TEXTURE'
    draw(s,'tmp/detail')
if 'test' in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ob,index,labs=cached() if 'quick' in args else build()
    bake(ob)
    turn([ob])

def start():
    arm=loadfile('refs/walker3.glb')
    for o in list(bpy.context.scene.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.object.select_all(action='DESELECT')
    return arm
def action(arm,name,t):
    a=bpy.data.actions[name]
    arm.data.pose_position='POSE'
    arm.animation_data.action=a
    arm.animation_data.action_slot=a.slots[0]
    bpy.context.scene.frame_set(t)
    bpy.context.view_layer.update()
def freeze(obs,dx,angle,scale=1,dz=0):
    deps=bpy.context.evaluated_depsgraph_get()
    for ob in obs:
        obj=bpy.data.objects.new('Pose',bpy.data.meshes.new_from_object(ob.evaluated_get(deps)))
        bpy.context.scene.collection.objects.link(obj)
        obj.location=(dx,0,dz);obj.scale=(scale,)*3
        obj.rotation_euler.z=math.radians(angle)
def poses(path):
    arm=loadfile(path)
    obs=[bpy.data.objects[k] for k in ('body','glow')]
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
    for i,(name,t) in enumerate([('idle',23),('walk',9),('attack',13),('hit',7),('melt',15),('rise',23)]):
        action(arm,name,t)
        freeze(obs,(i-2.5)*1.29,[0,-28,5,28,-30,20][i])
    arm.data.pose_position='REST'
    for i,angle in enumerate([0,90,180,-90,-34,35]):freeze(obs,(i-2.5)*1.29,angle,.76,2.28)
    for ob in obs:ob.hide_render=True
    s=setup(2210,1260,7.74,(0,0,1.91))
    s.display.shading.color_type='TEXTURE'
    draw(s,'tmp/poses')
if not args or 'glb' in args:
    import ship
    arm=start()
    ob,index,labs=cached() if 'quick' in args else build()
    bake(ob)
    ship.export(ob,index,labs,arm)
    ship.compare()
    if 'audit' in args or not args:
        import motion
        motion.audit(arm,ob,labs,index,action)
    poses(ship.outpath)
def sample_poses():
    import ship
    r=loadfile(ship.outpath)
    obs=[bpy.data.objects[k] for k in ('body','glow')]
    for m in bpy.data.materials:
        for n in m.node_tree.nodes:
            if n.type=='TEX_IMAGE':m.node_tree.nodes.active=n
    for row,title in enumerate(['melt','rise']):
        for i,num in enumerate([7,12,16,19,23,27,30,34]):
            action(r,title,num)
            freeze(obs,(i-3.5)*1.61,-26 if row==0 else 17,1,.44+(1-row)*2.42)
    for i,ang in enumerate([0,-28,32,90,-50,12,-35]):
        action(r,['walk','walk','walk','attack','attack','attack','hit'][i],[3,11,22,13,14,19,4][i])
        freeze(obs,(i-3)*1.81,ang,.91,5.43)
    for ob in obs:ob.hide_render=True
    s=setup(2048,1240,13,(0,0,3.8));s.display.shading.color_type='TEXTURE'
    draw(s,'tmp/samples')
if 'samples' in args:sample_poses()
if 'sheet' in args or not args:
    import board,ship
    board.render(loadfile,action,setup,draw,ship.outpath)
if 'check' in args or not args:
    import safety
    safety.look()
if 'far' in args or not args:
    import ship,far
    far.lineup(ship.outpath,loadfile,action,freeze,setup,draw)
if 'notes' in args or not args:
    import ship
    ship.report()
