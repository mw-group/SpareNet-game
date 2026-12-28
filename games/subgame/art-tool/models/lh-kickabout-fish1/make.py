"""Build from the two original paint sources and the reference rig.

node blender.mjs make.py              build, render and check both GLBs
node blender.mjs make.py ref          old model and armature inspection
node blender.mjs make.py geo          studio clay and manifold diagnostics
node blender.mjs make.py paint        bake, inspect colour from five sides
node blender.mjs make.py test         per-frame deformation diagnostics
node blender.mjs make.py poses field  motion and gameplay previews
"""
import bpy,sys,os,math
from mathutils import Matrix
import numpy as np
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def loadref(file='refs/fish1.glb'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(file),bone_heuristic='BLENDER')
    sc=bpy.context.scene
    arm=next(o for o in sc.objects if o.type=='ARMATURE')
    ob=next(o for o in sc.objects if o.type=='MESH')
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    return sc,arm,ob
def camera(sc,w,h,scale,path,ang=0):
    cam=bpy.data.cameras.new("eye")
    co=bpy.data.objects.new("eye",cam)
    sc.collection.objects.link(co)
    co.location=(0,-10*math.cos(ang),10*math.sin(ang))
    co.rotation_euler=(math.pi/2-ang,0,0)
    sc.camera=co
    cam.type='ORTHO'
    cam.ortho_scale=scale
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.filepath=os.path.abspath(path)
    sc.view_settings.view_transform='Standard'
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sc.world=bpy.data.worlds.new('paper')
    sc.world.color=(.47,.53,.56)
    sc.display.render_aa='16'
    return sh
def reference():
    sc,arm,ob=loadref()
    me=ob.data
    print(arm.name,ob.name,ob.matrix_world,len(me.vertices),me.color_attributes.keys())
    for b in arm.data.bones:
        print(b.name,[round(k,4) for k in b.head_local],[round(k,4) for k in b.tail_local])
    print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    P=np.array([v.co[:] for v in me.vertices])
    print(P.min(0),P.max(0))
    for g in ob.vertex_groups:
        p=np.array([v.co[:] for v in me.vertices if any(e.group==g.index and e.weight>.49 for e in v.groups)])
        if len(p): print(g.name,len(p),p.min(0).round(3),p.max(0).round(3))
    sh=camera(sc,1650,540,5.5,'tmp/ref.png')
    sh.color_type='VERTEX'
    if len(me.color_attributes):
        me.color_attributes.active_color=me.color_attributes[0]
    for i,a in enumerate([0,-90,180,90,-38]):
        dup=bpy.data.objects.new("show",me)
        sc.collection.objects.link(dup)
        dup.location=(1.1*(i-2),0,-.81)
        dup.rotation_euler.z=math.radians(a)
    ob.hide_render=True
    bpy.ops.render.render(write_still=True)
if 'ref' in args: reference()
sys.path.insert(0,base)
from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
def prepare():
    from sculpt import V,W,F,T
    P=np.array(V)
    edges=defaultdict(list)
    for n,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]):
            edges[min(a,b),max(a,b)].append((n,int(a>b)))
    print('edge multiplicity',Counter(map(len,edges.values())))
    ngh=defaultdict(list)
    for e,s in edges.items():
        (i,a),(j,b)=s
        ng=int(a==b)
        ngh[i].append((j,ng));ngh[j].append((i,ng))
    rev={}
    for m in range(len(F)):
        if m in rev:continue
        que=[m];rev[m]=False
        for u in que:
            for v,d in ngh[u]:
                if v not in rev:rev[v]=rev[u]^d;que.append(v)
                else:assert rev[v]==rev[u]^d
        print('shell',len(que))
    tri=[];charts=[]
    for i,f in enumerate(F):
        name,uv=T[i]
        if len(f)==3: idx=[(0,1,2)]
        else:
            a,b,c,d=P[f]
            idx=[(0,1,2),(0,2,3)] if (np.linalg.norm(a-c)<np.linalg.norm(b-d) and not (name.startswith("leg") and uv[0]==(0,0))) else [(0,1,3),(1,2,3)]
        for t in idx:
            if rev[i]:t=t[::-1]
            tri.append([f[j] for j in t])
            charts.append((name,np.array([uv[j] for j in t],float)))
    tri=np.array(tri)
    A,B,C=P[tri].transpose(1,0,2)
    if np.sum(np.cross(B-A,C-A)*A)<0:
        tri=tri[:,::-1]
        charts=[(name,q[::-1]) for name,q in charts]
    return P,W,tri,charts
def check(P,F,charts,details=True):
    b=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    pairs=[(i,j) for i,j in b.overlap(b) if i<j and not set(F[i])&set(F[j])]
    if details:
        print('overlaps',len(pairs),Counter(tuple(sorted([charts[i][0],charts[j][0]])) for i,j in pairs))
        seen=Counter()
        for i,j in pairs:
            key=tuple(sorted([charts[i][0],charts[j][0]]))
            if seen[key]<2:print(key,i,j,charts[i][1].mean(0).round(2),charts[j][1].mean(0).round(2),P[F[i]].mean(0).round(),P[F[j]].mean(0).round())
            seen[key]+=1
        print('bounds',P.min(0),P.max(0))
    return pairs
def show(sc,ob,mode):
    sh=camera(sc,2000,720,4.82,'tmp/'+mode+'.png')
    if mode=='geo':
        sh.light='STUDIO'
        sh.color_type='SINGLE'
        sh.single_color=(.79,.57,.38)
        sh.show_cavity=True;sh.cavity_type='BOTH'
    for i,rot in enumerate([0,-90,180,90,-36]):
        dup=bpy.data.objects.new("show",ob.data)
        sc.collection.objects.link(dup)
        dup.location=(.96*(i-2),0,-.81)
        dup.rotation_euler.z=math.radians(rot)
    ob.hide_render=True
    bpy.ops.render.render(write_still=True)
def geometry():
    sc,arm,ob=loadref()
    P,W,F,charts=prepare()
    check(P,F,charts)
    me=bpy.data.meshes.new('geo')
    me.from_pydata(P*.001,[],F)
    for p in me.polygons:p.use_smooth=True
    ob.data=me
    show(sc,ob,'geo')
if 'geo' in args:geometry()
def texture():
    from paint import bake
    sc,arm,ob=loadref()
    P,W,F,charts=prepare()
    uv=bake(P,F,charts)
    me=bpy.data.meshes.new('new')
    me.from_pydata(P*.001,[],F)
    m=ob.data.materials[0]
    im=bpy.data.images.load(os.path.abspath('tmp/wax.jpg'))
    tree=m.node_tree
    t=tree.nodes.new('ShaderNodeTexImage');t.image=im
    tree.nodes.active=t
    tree.links.new(t.outputs['Color'],next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'])
    me.materials.append(m)
    layer=me.uv_layers.new()
    uv[:,:,1]=1-uv[:,:,1]
    layer.data.foreach_set('uv',uv.astype('f').ravel())
    ob.data=me
    show(sc,ob,'paint')
if 'paint' in args:texture()
def build(mode):
    import package,paint
    sc,arm,ob=loadref()
    P,W,F,charts=prepare()
    check(P,F,charts)
    if mode=='test':
        package.inspect_actions(sc,arm,P,W,F,charts,check)
        return
    if mode=='reuse':uv=paint.uv_map(paint.atlas(),charts)/1024
    else:uv=paint.bake(P,F,charts)
    me=bpy.data.meshes.new('body')
    me.from_pydata(P*.001,[],F)
    for p in me.polygons:p.use_smooth=True
    layer=me.uv_layers.new()
    layer.data.foreach_set('uv',(uv*[1,-1]+[0,1]).astype('f').ravel())
    ob.data=me
    for bone in arm.data.bones:ob.vertex_groups.new(name=bone.name)
    for i,binding in enumerate(W):
        for j,w in binding.items():ob.vertex_groups[j].add([i],w,'REPLACE')
    package.export(P,W,F,uv,me)
if 'test' in args:build('test')
if 'reuse' in args:build('reuse')
def staged(sc,arm,ob,action,frame,angle,tilt,xy,box,zoom=1,keep=False):
    import package
    if action:package.apply_action(sc,arm,action,frame)
    else:
        arm.data.pose_position='REST'
        bpy.context.view_layer.update()
    evaluated=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me=bpy.data.meshes.new_from_object(evaluated)
    me.transform(Matrix.Rotation(math.radians(tilt),4,'X')@Matrix.Rotation(math.radians(angle),4,'Z'))
    o=bpy.data.objects.new("turn",me)
    sc.collection.objects.link(o)
    P=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get("co",P)
    P=P.reshape(-1,3)[:,[0,2]]
    c=(P.max(0)+P.min(0))/2
    if keep:c[0]=0
    scale=min(np.array(box)/(P.max(0)-P.min(0)))*zoom
    o.scale=(scale,)*3
    o.location=(xy[0]-scale*c[0],0,xy[1]-scale*c[1])
    return (P.max(0)-P.min(0))*scale
def staging():
    import package
    sc,arm,ob=loadref(package.dst)
    for m in ob.data.materials:
        tree=m.node_tree
        tree.nodes.active=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
    return sc,arm,ob
def poses():
    sc,arm,ob=staging()
    actions=['run','sprint','fall','slide','kick','pass','sad','cheer']
    frames=[[1,4,8,13],[1,4,7,11],[6,13,18,23],[3,9,14,17],[1,5,7,10],[1,4,7,10],[1,43,67,91],[5,10,20,31]]
    for j,a in enumerate(actions):
        for k,f in enumerate(frames[j]):
            x=(4*(j%2)+k-3.5)*1.3
            y=(1.5-(j//2))*1.85
            staged(sc,arm,ob,a,f,[-25,10,-48,75][k],8,(x,y),(1.27,1.78))
    camera(sc,2200,1565,10.4,'tmp/poses.png')
    ob.hide_render=True
    bpy.ops.render.render(write_still=True)
if 'poses' in args:poses()
def detail():
    sc,arm,ob=staging()
    camera(sc,1880,690,1.93,'tmp/detail.png')
    for i,ang in enumerate([0,-79,121]):
        dup=bpy.data.objects.new("show",ob.data)
        sc.collection.objects.link(dup)
        dup.location=(.64*(i-1),0,-1.31)
        dup.rotation_euler.z=math.radians(ang)
    ob.hide_render=True
    bpy.ops.render.render(write_still=True)
if 'detail' in args:detail()
def distances():
    P,W,F,charts=prepare()
    tree=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
    C=P[F]
    E=np.linalg.norm(C-np.roll(C,1,1),axis=2)
    print('edges',np.min(E),np.sum(E<8))
    for i in np.where(E.min(1)<8)[0][:24]:print(i,charts[i][0],F[i],E[i].round(2))
    N=np.cross(C[:,1]-C[:,0],C[:,2]-C[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]
    hits={}
    for i,f in enumerate(F):
        for point in [*C[i],*((C[i]+np.roll(C[i],1,axis=0))*.5),C[i].mean(0)]:
            for _,n,j,d in tree.find_nearest_range(point,4):
                if not set(f)&set(F[j]) and N[i]@N[j]>0:
                    key=tuple(sorted([i,j]))
                    if key not in hits or d<hits[key]:hits[key]=d
    print('close',len(hits))
    for (i,j),v in sorted(hits.items(),key=lambda k:k[1])[:130]:print(i,j,charts[i][0],charts[j][0],round(v,3),F[i],F[j])
if 'distance' in args:distances()
if 'sheet' in args:
    import board
    board.studio(camera,staging,staged)
if 'field' in args:
    import board
    board.field(camera,staging,staged)

if not args or 'all' in args:
    import package,board
    build('final')
    distances()
    board.studio(camera,staging,staged)
    board.field(camera,staging,staged)
    package.compare(check,staging)
elif 'verify' in args:
    import package
    package.compare(check,staging)
