"""Build and verify Lune with node blender.mjs make.py.

Optional inspections after the script name include ref, clay, details, test,
scan, and check. The build has no dependency on intermediate renders.
"""
import bpy, numpy as np, os, sys, math
from mathutils import Vector,Matrix
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
os.makedirs("tmp",exist_ok=True)
os.makedirs("out",exist_ok=True)
sys.path.insert(0,here)
argv=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/lune.glb"))
rig=next(o for o in S.objects if o.type=='ARMATURE')
body=next(o for o in S.objects if o.type=='MESH')
rig.data.pose_position='REST'
print('ARGS',argv,'RIG',rig,body,body.matrix_world[:],S.render.fps)
for b in rig.data.bones: print(b.name,tuple(b.head_local),tuple(b.tail_local))
for a in bpy.data.actions: print(a.name,a.frame_range[:])
def setup():
    S.render.engine='BLENDER_WORKBENCH'
    sh=S.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sh.show_specular_highlight=False
    S.render.film_transparent=True
    S.display.render_aa='16'
    S.view_settings.view_transform='Standard'
    S.render.resolution_percentage=100
    S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGBA'
    camera=bpy.data.cameras.new('preview')
    co=bpy.data.objects.new('preview',camera); S.collection.objects.link(co)
    S.camera=co; camera.type='ORTHO'
def preview(angles,scale,f,w=400,h=640,z=.78,x=0):
    S.render.resolution_x=w;S.render.resolution_y=h
    cam=S.camera;cam.data.ortho_scale=scale
    result=[]
    for a in angles:
        a,elev=(a if type(a)==tuple else (a,0))
        cam.rotation_euler=(math.radians(90-elev),0,math.radians(a))
        cam.location=Vector((x,0,z))+cam.rotation_euler.to_matrix()@Vector((0,0,6))
        S.render.filepath=os.path.abspath('tmp/one.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(S.render.filepath,check_existing=False)
        Ar=np.empty(w*h*4,np.float32);im.pixels.foreach_get(Ar)
        result.append(Ar.reshape(h,w,4));bpy.data.images.remove(im)
    ar=np.hstack(result)
    pic=(ar[:,:,:3]*ar[:,:,3:]+np.array([.92,.905,.856])*(1-ar[:,:,3:]))
    if f is None:return pic
    savepic(f,pic)
def savepic(f,ar):
    h,w=ar.shape[:2]
    im=bpy.data.images.new(f,w,h,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(np.dstack([ar,np.ones((h,w))]),np.float32).ravel())
    im.filepath_raw=os.path.abspath(f);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
if 'ref' in argv:
    print(body.data.color_attributes[:])
    setup(); S.display.shading.color_type='VERTEX'
    preview([0,90,180,-90,(40,20)],1.75,'tmp/ref.png',350,560)
def install():
    global me
    old=body.data
    me=bpy.data.meshes.new('Lune')
    me.from_pydata(V.tolist(),[],[f for k,f,uv in F])
    me.update()
    mat=old.materials[0]
    me.materials.append(mat)
    body.data=me;bpy.data.meshes.remove(old)
    me.name='body'
    for m in me.polygons:m.use_smooth=True
    body.vertex_groups.clear()
    for n in rig.data.bones: body.vertex_groups.new(name=n.name)
    for i,w in enumerate(W):
        for bone,v in w.items():body.vertex_groups[bone].add([i],v/sum(w.values()),'REPLACE')
def collisions(v=(),case='hits',quiet=False):
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    if not len(v):v=V
    tr=BVHTree.FromPolygons(v.tolist(),[f for k,f,u in F],all_triangles=True)
    pairs=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(F[i][1]) & set(F[j][1])]
    if not quiet:print('intersections',len(pairs),Counter((F[i][0],F[j][0]) for i,j in pairs))
    if quiet:return pairs
    with open('tmp/'+case+'.txt','w') as f:
        for i,j in pairs:print(i,j,F[i][0],F[j][0],np.round(P[F[i][1]]).astype(int).tolist(),np.round(P[F[j][1]]).astype(int).tolist(),file=f)
if 'ref' not in argv:
    from sculpt import *
    install();collisions()
    setup()
    if 'clay' in argv:
        sh=S.display.shading
        sh.light='STUDIO';sh.color_type='SINGLE';sh.single_color=(.76,.6,.49)
        sh.show_cavity=True;sh.cavity_type='BOTH'
        preview([0,90,180,(-42,8)],1.72,'tmp/clay.png',470,720)
        preview([(21,14),(-102,-15),(150,25)],1.1,'tmp/clay2.png',600,560,1.165)
    else:
        from finish import bake
        im=bake(me,1 if 'fast' in argv else 2)
        m=me.materials[0]
        m.use_nodes=True
        tree=m.node_tree;tree.nodes.clear()
        tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
        surf=tree.nodes.new('ShaderNodeBsdfPrincipled')
        surf.location.x=330
        tree.links.new(tex.outputs[0],surf.inputs[0])
        out=tree.nodes.new('ShaderNodeOutputMaterial');out.location.x=660
        tree.links.new(surf.outputs[0],out.inputs[0])
        tree.nodes.active=tex
        preview([0,90,180,(-42,8)],1.72,'tmp/check.png',470,720)
        preview([(24,4),(-102,-10),(149,22)],1.08,'tmp/close.png',600,560,1.15)
def pose(action,f):
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    rig.animation_data.action=None
    for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
    a=bpy.data.actions[action]
    rig.animation_data.action=a
    rig.animation_data.action_slot=a.slots[0]
    S.frame_set(f)
def deform():
    o=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data=np.empty(3*len(o.data.vertices),'f')
    o.data.vertices.foreach_get('co',data)
    return data.reshape(-1,3)
if 'test' in argv:
    for grids in [[('walk',5,153,29),('wave',31,5,2),('fish',23,37,10),('pick',8,31,18),('sit',30,21,10),('cheer',22,0,6)],[('reel',12,-31,8),('talk',28,6,0),('work',11,20,10),('pick',8,90,5),('sit',40,90,5),('wave',27,180,30)]]:
        poses=[]
        for ac,f,az,el in grids:
            pose(ac,f)
            v=deform()
            print(ac,f,v.min(0),v.max(0))
            collisions(v,ac)
            poses.append(preview([(az,el)],2.04,None,342,498,.78))
        savepic('tmp/'+grids[0][0]+'.png',np.hstack(poses))
if 'details' in argv:
    rig.data.pose_position='REST'
    preview([0,35,67],.38,'tmp/hands.png',444,560,.478,.445)
    preview([(-28,46),(164,48),(90,55)],1.09,'tmp/top.png',564,510,1.23)
    preview([0,27,70],.66,'tmp/feet.png',500,380,.18)
def inspect_clips(record=None):
    from collections import Counter
    tested=0; nbad=0
    for a in bpy.data.actions:
        st,end=map(int,a.frame_range)
        cases=Counter();badframes=[]
        for i in range(st,end+1):
            pose(a.name,i)
            xyz=deform()
            if record is not None:record[a.name,i]=xyz
            pairs=collisions(xyz,quiet=True)
            tested+=1
            if pairs:
                nbad+=1
                if not badframes:collisions(xyz,a.name)
                badframes.append(i)
                cases.update((F[u][0],F[v][0]) for u,v in pairs)
        print('scan',a.name,'frames',st,end,'contacts',badframes,cases)
    print('checked',tested,'frames with',nbad,'exceptions')
    return tested,nbad
if 'scan' in argv:
    inspect_clips()
if not argv or 'final' in argv:
    import finish,pack
    rig.data.pose_position='REST'
    pack.export(body,rig,im.filepath)
    sampled={}
    times=inspect_clips(sampled)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(pack.dest))
    rig=next(o for o in S.objects if o.type=='ARMATURE')
    body=next(o for o in S.objects if o.type=='MESH')
    print('READBACK',len(body.data.polygons),len(body.data.vertices),rig.name,body.name,body.data.materials[0])
    m=body.data.materials[0]
    m.node_tree.nodes.active=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(m.node_tree.nodes.active.image.size)==(1024,1024)
    setup()
    rig.data.pose_position='REST'
    preview([0,90,180,(38,5)],1.72,'tmp/readback.png',470,720)
    # Verify the actual exported weights, transforms and sampling after import.
    # Match the UV-split export vertices to their unsplit Blender vertices.
    from mathutils.kdtree import KDTree
    lookup=KDTree(len(V))
    for i,v in enumerate(V):lookup.insert(v,i)
    lookup.balance()
    indices=np.array([lookup.find(v.co)[1] for v in body.data.vertices])
    assert len(np.unique(indices))==len(V)
    err=0.
    for (name,frame),points in sampled.items():
        pose(name,frame)
        err=max(err,float(np.max(np.linalg.norm(deform()-points[indices],axis=1))))
    print('Maximum reimport error in metres',err)
    assert err<.00001
    pack.check(times,finish.coverage)
    import showcase
    showcase.distances(S,pose,savepic)
    showcase.sheet(S,rig,body,pose,savepic)
if 'check' in argv or not argv:
    from audit import islands,spacing
    import finish
    spacing(V,F)
    islands(F,finish.box)
