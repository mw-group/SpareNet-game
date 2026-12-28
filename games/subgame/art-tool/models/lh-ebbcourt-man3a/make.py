"""Blender 5.1. Run node blender.mjs make.py for the complete rebuild.
For individual previews add ref, clay, gallery, or close. Use check for pose diagnostics.
"""
import bpy,os,sys,math
from mathutils import Vector, Matrix
import numpy as np
from math import sin,cos,pi
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args:args=['export','sheet','report']
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)

def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path))
    global scene,arm,obj
    scene=bpy.context.scene
    arm=next(o for o in scene.objects if o.type=='ARMATURE')
    obj=next(o for o in scene.objects if o.type=='MESH')
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
def setup():
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    cam=scene.camera=bpy.data.objects.new('view',bpy.data.cameras.new('view'))
    scene.collection.objects.link(cam)
    cam.data.type='ORTHO'
    return cam
def face(cam,p,angle,tilt=0):
    v=Vector((sin(angle)*cos(tilt),-cos(angle)*cos(tilt),sin(tilt)))
    cam.location=Vector(p)+v*6
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
def ref():
    load('refs/man3a.glb')
    print(obj,obj.matrix_world,arm,arm.matrix_world)
    v=np.array([obj.matrix_world@i.co for i in obj.data.vertices])
    print(v.min(0),v.max(0))
    for b in arm.data.bones: print(b.name,[round(x,4) for x in arm.matrix_world@b.head_local],[round(x,4) for x in arm.matrix_world@b.tail_local])
    for a in bpy.data.actions: print(a.name,a.frame_range)
    print(obj.data.color_attributes.keys(), [n.name for n in obj.data.materials[0].node_tree.nodes])
    cam=setup()
    if obj.data.color_attributes: scene.display.shading.color_type='VERTEX'
    for i,t in enumerate([0,pi/2,pi,-pi/2,pi/4]):
        copy=obj.copy()
        copy.parent=None
        copy.modifiers.clear()
        copy.matrix_world=Matrix.Translation(((i-2)*.99,0,0))@Matrix.Rotation(t,4,'Z')@obj.matrix_world
        scene.collection.objects.link(copy)
    obj.hide_render=True
    face(cam,(0,0,v[:,2].max()/2),0)
    cam.data.ortho_scale=5.15
    scene.render.resolution_x=1750
    scene.render.resolution_y=670
    scene.render.filepath=root+'/tmp/ref.png'
    bpy.ops.render.render(write_still=True)
if 'ref' in args: ref()
sys.path.insert(0,root)
def create():
    global form,used,mesh
    import form
    load('refs/man3a.glb')
    mesh,used=form.build()
    saved=[v.co.copy() for v in mesh.vertices]
    mesh.calc_loop_triangles()
    tris=[t.vertices[:] for t in mesh.loop_triangles]
    form.tags=[form.tags[t.polygon_index] for t in mesh.loop_triangles]
    bpy.data.meshes.remove(mesh)
    mesh=bpy.data.meshes.new('soft')
    mesh.from_pydata(saved,[],tris)
    mesh.update()
    for e in mesh.edges:
        i,j=e.vertices
        e.use_seam=form.edge(used[i],used[j]) in form.seams
    for p in mesh.polygons:p.use_smooth=True
    obj.data=mesh
    for bone in arm.data.bones:obj.vertex_groups.new(name=bone.name)
    for i,j in enumerate(used):
        for name,w in form.W[j].items():obj.vertex_groups[name].add([i],w,'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    import flex
    flex.refine(form,used,mesh,obj,arm,action)
def roundview(name,shaded=False):
    cam=setup()
    if shaded:
        s=scene.display.shading
        s.light='STUDIO';s.color_type='SINGLE';s.show_cavity=True
        s.cavity_type='BOTH'
    for i,t in enumerate([0,pi/2,pi,-pi/2,-pi/4]):
        copy=obj.copy();copy.parent=None;copy.modifiers.clear()
        copy.matrix_world=Matrix.Translation(((i-2)*.88,0,0))@Matrix.Rotation(t,4,'Z')
        scene.collection.objects.link(copy)
    obj.hide_render=True
    face(cam,(0,0,.9),0)
    cam.data.ortho_scale=4.44
    scene.render.resolution_x=2000
    scene.render.resolution_y=870
    scene.render.filepath=root+'/tmp/'+name+'.png'
    bpy.ops.render.render(write_still=True)
def inspect(mesh,pts=None):
    from mathutils.bvhtree import BVHTree
    mesh.calc_loop_triangles()
    tris=mesh.loop_triangles
    vv=[v.co.copy() for v in mesh.vertices] if pts is None else pts
    TT=[tuple(t.vertices) for t in tris]
    tree=BVHTree.FromPolygons(vv,TT,all_triangles=True)
    bad={}
    for i,j in tree.overlap(tree):
        if i>=j or set(TT[i])&set(TT[j]):continue
        a,b=[form.tags[tris[t].polygon_index] for t in (i,j)]
        bad.setdefault((a,b),[]).append([list(map(round,np.mean([vv[u] for u in TT[t]],axis=0)*1000)) for t in (i,j)])
    if bad:print('clashes',[(k,len(d),d[0]) for k,d in bad.items()])
    return sum(len(d) for d in bad.values())
def uv_coords():
    U=np.zeros(len(mesh.loops)*2,'f')
    mesh.uv_layers.active.data.foreach_get('uv',U)
    return U.reshape(-1,2).astype('d')
def diagnose():
    U=uv_coords()
    tri=np.array([t.loops[:] for t in mesh.loop_triangles])
    a,b,c=U[tri].transpose(1,0,2)
    area=((b-a)[:,0]*(c-a)[:,1]-(c-a)[:,0]*(b-a)[:,1])*.5
    tags=np.array([form.tags[t.polygon_index] for t in mesh.loop_triangles])
    print('UV used',abs(area).sum())
    print('flipped tris',[(tags[i],round(area[i]*1e6,1)) for i in np.where(area<0)[0][:28]])
    print('degenerate',int((abs(area)<1e-11).sum()))
    assert np.all(area>0)
def chart_ids():
    group=list(range(len(mesh.polygons)))
    def root(i):
        while i!=group[i]:i=group[i]
        return i
    owners={}
    for f in mesh.polygons:
        for l in f.loop_indices:
            e=mesh.edges[mesh.loops[l].edge_index]
            if e.use_seam:continue
            if e.index in owners:
                a,b=root(f.index),root(owners[e.index]);group[max(a,b)]=min(a,b)
            else:owners[e.index]=f.index
    return np.array([root(i) for i in range(len(group))])
def unwrap():
    mesh.uv_layers.new()
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=20,margin=.001)
    bpy.ops.uv.average_islands_scale()
    bpy.ops.object.mode_set(mode='OBJECT')
    uv=uv_coords()
    island=chart_ids()
    faceid=island[next(i for i,p in enumerate(mesh.polygons) if form.tags[i]=='skin' and p.center.y<-.1)]
    for f in mesh.polygons:
        tag=form.tags[f.index]
        sc=1.
        if tag=='skin':
            sc=2.16 if island[f.index]==faceid else .93
        if tag in ['arm','hand','band','leg','sole','foot']:sc=.85
        if tag.startswith('curl'):sc=1.08
        if tag=='finger':sc=.95
        uv[list(f.loop_indices)]*=sc
    mesh.uv_layers.active.data.foreach_set('uv',uv.astype('f').ravel())
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=4.6/1024,shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    mesh.calc_loop_triangles()
    diagnose()
def painted(ss=1):
    create()
    assert inspect(mesh)==0
    unwrap()
    import bake
    img=bake.bake(mesh,used,uv_coords(),ss)
    mat=bpy.data.materials['wax']
    nt=mat.node_tree
    t=nt.nodes.new('ShaderNodeTexImage');t.image=img
    nt.links.new(t.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
    nt.nodes.active=t
    obj.data.materials.append(mat)
    bpy.context.view_layer.update()

def action(name,frame):
    anim=arm.animation_data
    anim.use_nla=False
    arm.data.pose_position='POSE'
    anim.action=None
    for p in arm.pose.bones:p.matrix_basis=Matrix.Identity(4)
    act=bpy.data.actions[name]
    anim.action=act
    anim.action_slot=act.slots[0]
    scene.frame_set(int(frame),subframe=frame%1)
    bpy.context.view_layer.update()
def photo():
    dep=bpy.context.evaluated_depsgraph_get()
    o=obj.evaluated_get(dep)
    meshcopy=bpy.data.meshes.new_from_object(o)
    return meshcopy
def gallery(poses,cols,rows,w,h,name,pad=.9):
    obj.hide_render=True
    cam=setup(); face(cam,(0,0,0),0)
    cam.data.ortho_scale=w
    scene.render.resolution_x=w;scene.render.resolution_y=h
    cellx=w/cols;celly=h/rows
    images=[]
    for i,(act,f,angle,tilt) in enumerate(poses):
        if act:action(act,f)
        else:arm.data.pose_position='REST';bpy.context.view_layer.update()
        m=photo()
        o=bpy.data.objects.new('pose',m)
        scene.collection.objects.link(o)
        R=Matrix.Rotation(-tilt,4,'X')@Matrix.Rotation(-angle,4,'Z')
        p=np.array([R@v.co for v in m.vertices])
        mid=(p.max(0)+p.min(0))*.5
        scale=min(cellx/np.ptp(p[:,0]),celly/np.ptp(p[:,2]))*pad
        loc=Vector((cellx*(i%cols+.5)-w*.5,0,h*.5-celly*(i//cols+.5)))
        o.matrix_world=Matrix.Translation(loc)@Matrix.Scale(scale,4)@Matrix.Translation(Vector(-mid))@R
        images.append(o)
    cam.location.y=-2000;cam.data.clip_end=6000;cam.data.clip_start=1
    scene.render.filepath=root+'/tmp/'+name+'.png'
    bpy.ops.render.render(write_still=True)
    for o in images:bpy.data.objects.remove(o,do_unlink=True)
    bpy.data.objects.remove(cam,do_unlink=True)
def imported():
    import fileio_glb as gl
    load(gl.dest)
    m=obj.data.materials[0]
    nt=m.node_tree
    nt.nodes.active=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    print('imported',obj,'verts',len(obj.data.vertices),'poses',bpy.data.actions.keys())
def checkrig():
    import collections
    from mathutils.bvhtree import BVHTree
    T=np.array([t.vertices[:] for t in mesh.polygons],int)
    def areas(p):
        r=p[T]
        return np.linalg.norm(np.cross(r[:,1]-r[:,0],r[:,2]-r[:,0]),axis=-1)
    v0=np.array([v.co for v in mesh.vertices])
    A0=areas(v0)
    def part(i):
        x,y,z=v0[i]*1000
        name=form.tags[next(t for t in one[i])]
        if name in ['arm','hand','finger','band']:return ('upper' if z>1070 else 'elbow' if z>847 else 'palm')+('+' if x>0 else '-')
        if name in ['skin','hair','ear'] or z>1360:return 'head'
        if name in ['neck','collar']:return 'neck'
        if name in ['short','leg','foot','sole']:return name+('+' if x>0 else '-')
        return name
    one=collections.defaultdict(list)
    for i,t in enumerate(T):
        for j in t:one[j].append(i)
    parts=[part(i) for i in range(len(v0))]
    alltags=[collections.Counter([parts[v] for v in t]).most_common(1)[0][0] for t in T]
    for act in bpy.data.actions:
        hits=collections.Counter();pinch=collections.Counter()
        for f in range(round(act.frame_range[0]),round(act.frame_range[1])+1):
            action(act.name,f)
            dep=bpy.context.evaluated_depsgraph_get();o=obj.evaluated_get(dep)
            p=np.zeros(3*len(v0),'f');o.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)
            ar=areas(p)/A0
            assert np.all(np.isfinite(p)) and ar.min()>0
            for i in np.where(ar<.2)[0]:pinch[alltags[i]]+=1
            tree=BVHTree.FromPolygons(p.tolist(),T.tolist(),all_triangles=True)
            for i,j in tree.overlap(tree):
                if i>=j or set(T[i])&set(T[j]):continue
                a,b=sorted([alltags[i],alltags[j]])
                hits[a+' '+b]+=1
        print(act.name,'pinch',pinch.most_common(6),'touch',hits.most_common(12))
if 'clay' in args:
    create()
    assert inspect(mesh)==0
    roundview('clay',True)
if 'export' in args:
    import fileio_glb
    painted(2)
    fileio_glb.pack(mesh,obj)
    checkrig()
elif 'check' in args:
    create()
    checkrig()
if 'gallery' in args:
    imported()
    gallery([(a.name,round(a.frame_range[1]*f),angle,.05) for a in bpy.data.actions for f,angle in [(.25,.4),(.48,-.8),(.73,pi-.35)]],9,5,2106,1510,'moves')
if 'close' in args:
    imported()
    cam=setup()
    for i,t in enumerate([0,-.68,1.17]):
        copy=obj.copy();copy.parent=None;copy.modifiers.clear()
        copy.matrix_world=Matrix.Translation(((i-1)*.49,0,0))@Matrix.Rotation(t,4,'Z')
        scene.collection.objects.link(copy)
    obj.hide_render=True
    face(cam,(0,0,1.525),0,.04)
    cam.data.ortho_scale=1.49
    scene.render.resolution_x=1620
    scene.render.resolution_y=670
    scene.render.filepath=root+'/tmp/close.png'
    bpy.ops.render.render(write_still=True)
if 'sheet' in args:
    imported()
    import proofs
    for small in (True,False):proofs.sheet(root,scene,obj,arm,setup,face,action,photo,small)
if 'report' in args:
    import fileio_glb
    fileio_glb.verify(record=True)
