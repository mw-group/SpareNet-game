"""Build and check the Claimer with node blender.mjs make.py
Optional arguments after -- are preview (turnaround), strip (pose review)
or export (only the binary, optionally with check and contact).
Inputs are the three paint plates and the original refs/rig.py and refs/sw-hero.glb.
"""
import os,sys,bpy,bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0,os.getcwd())
from ink import *
from acting import pose,palette
args=sys.argv[sys.argv.index('--')+1:]
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
def bitmap(name,data,path,quality=98):
    h,w=data.shape[:2]
    im=bpy.data.images.new(name,width=w,height=h,alpha=False)
    rgba=np.ones((h,w,4),np.float32)
    rgba[:,:,:3]=data[::-1,:,None]/255 if data.ndim==2 else data[::-1]/255
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='JPEG' if path.endswith('jpg') else 'PNG'
    im.save(quality=quality)
    return im
bitmap('ink',paint(),'tmp/ink.jpg')
im=bpy.data.images.load(os.path.abspath('tmp/ink.jpg'))
mat=bpy.data.materials.new('Carbon')
mat.use_nodes=True;nodes=mat.node_tree.nodes
tex=nodes.new('ShaderNodeTexImage');tex.image=im
nodes.active=tex
em=nodes.new('ShaderNodeEmission')
mat.node_tree.links.new(tex.outputs[0],em.inputs[0])
mat.node_tree.links.new(em.outputs[0],nodes['Material Output'].inputs['Surface'])
parts=[body(),frame(),cube(),cube(True)]
def compact(m):
    use=sorted(set(i for f in m.faces for i in f))
    new={j:i for i,j in enumerate(use)}
    m.faces=[[new[j] for j in f] for f in m.faces]
    m.P=np.array([m.P[j] for j in use])
    m.W=[m.W[j] for j in use]
def build(m):
    compact(m)
    me=bpy.data.meshes.new(m.name)
    me.from_pydata(m.P*[-1,-1,1],[],m.faces)
    me.update()
    uv=me.uv_layers.new()
    for loop,p in zip(uv.data,np.concatenate(m.uv)):
        loop.uv=(p[0]/1024,1-p[1]/1024)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
    bm.to_mesh(me);bm.free()
    me.update()
    ob=bpy.data.objects.new(m.name,me)
    scene.collection.objects.link(ob)
    me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    m.ob=ob
    m.F=np.array([p.vertices[:] for p in me.polygons])
    m.U=np.array([u.uv[:] for u in me.uv_layers.active.data]).reshape((-1,3,2))
    m.N=np.array([p.normal[:] for p in me.vertices])*[-1,-1,1]
    m.Wmat=np.zeros((len(m.P),32))
    for j,w in enumerate(m.W):
        for n,b in w.items():m.Wmat[j,bonelist.index(n)]=b
    m.P4=np.column_stack((m.P,np.ones(len(m.P))))
    print(m.name,len(m.P),len(m.F),m.N[m.P[:,1].argmax()])
    check(m,m.P)
def check(m,p):
    b=BVHTree.FromPolygons(p.tolist(),m.F.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in b.overlap(b) if i<j and not set(m.F[i])&set(m.F[j])]
    from collections import Counter
    def tag(j):
        if m.name=="body":
            for q,r,l in [(0,252,28),(252,296,22),(296,464,28),(464,604,28),(604,734,26),(734,874,28),(874,930,14),(930,1168,14),(1168,1406,14),(1406,1548,10)]:
                if j<r:return str(q)+'+'+str((j-q)//l)
        return str(j)
    print(Counter(tuple(sorted([tag(m.F[i].min()),tag(m.F[j].min())])) for i,j in hits).most_common(30))
    print('crossings',len(hits),[(m.F[i].tolist(),m.F[j].tolist()) for i,j in hits[:4]])
bonelist=list(bones)+['cape1','cape2','skirtF','skirtB']
for m in parts: build(m)
def skin(m,f):
    mat=np.stack([f[n] for n in bonelist])
    return np.einsum('nij,nj->ni',(m.Wmat@mat.reshape(32,12)).reshape(-1,3,4),m.P4)
def display(name,t):
    f=pose(name,t)
    d=palette(f)
    for m in parts:
        m.ob.hide_render=(m.name=='block' and (name in ('holds','talk2') or name=='lifts' and t>=36)) or (m.name=='load' and (name in ('stay','talk','flinch') or name=='lifts' and t<36))
        m.points=skin(m,d)
        me=m.ob.data
        me.vertices.foreach_set('co',(m.points*[-1,-1,1]).astype('f').ravel())
        me.update()
    return f
def setup():
    global cam
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_cavity=False
    scene.display.shading.show_object_outline=False
    scene.display.shading.show_shadows=False
    scene.display.render_aa='8'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('view',bpy.data.cameras.new('view'))
    scene.collection.objects.link(cam);scene.camera=cam
def render(label,w,h,angle,tilt,span,ctr,pov=False):
    c=Vector(ctr)
    dir=Vector(yaw(angle)@pitch(tilt)@-Y)

    cam.location=c+dir*5
    cam.rotation_euler=(-dir).to_track_quat('-Z','Y').to_euler()
    cam.data.type='ORTHO'
    cam.data.ortho_scale=span*max(1,w/h)
    if pov:
        cam.location=Vector((0,-2.5,1.565))
        cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.type='PERSP'
        cam.data.sensor_fit='VERTICAL'
        cam.data.sensor_height=32
        cam.data.lens=33
    scene.render.resolution_x=w;scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.render.filepath=os.path.abspath('tmp/'+label+'.png')
    bpy.ops.render.render(write_still=True)
def preview():
    setup()
    f=display('stay',0)
    print(f.errors)
    check(parts[0],parts[0].points)
    for j,ang in enumerate([0,90,180,-41]):
        render('turn%d'%j,520,860,ang,-3,2.10,(0,-.12,.975))
    render('face',700,650,78,3,.40,f.pos('head')*[-1,-1,1]+v(0,-.036,.038))
samples={'stay':[0,28,42,64,88,110,139,167],'talk':[0,18,33,50,68,84,95,108],'flinch':[0,5,9,13,18,23,27,32],'lifts':[1,16,26,36,50,62,73,90],'holds':[0,18,32,47,70,91,114,136],'talk2':[0,21,36,54,68,80,97,111]}
def strip():
    setup()
    for j,(name,ts) in enumerate(samples.items()):
        for l,t in enumerate(ts):
            f=display(name,t)
            lo=parts[0].points[:,2].min()
            hi=max(m.points[:,2].max() for m in parts[:2])
            height=max(1.22,hi+.12)
            print(name,t,'height',np.round([lo,hi],3))
            render('strip_%d%d'%(j,l),248,315,[-22,44,-48,63,-71,30,-28,55][l],7,height,(0,-(.31 if height<1.52 else .161),height*.472))
def plate(rig):
    global scene
    scene=bpy.context.scene
    setup()
    scene.display.render_aa='16'
    for ob in scene.objects:
        if ob.type=='MESH' and ob.name not in ('body','block','frame','load'):
            ob.hide_render=True
    for mat in bpy.data.materials:
        if mat.node_tree:
            for n in mat.node_tree.nodes:
                if n.type=='TEX_IMAGE': mat.node_tree.nodes.active=n
    def take(label,time):
        rig.animation_data.action=bpy.data.actions[label]
        scene.frame_set(time)
        carry=label in ('holds','talk2') or label=='lifts' and time>=36
        bpy.data.objects['load'].hide_render=not carry
        bpy.data.objects['block'].hide_render=carry
    take('stay',0)
    for i,alpha in enumerate([0,90,180,-38]):
        render('large%d'%i,960,1320,alpha,4.5,2.02,(0,-.10,.908))
    render('greet',800,1100,0,0,0,(0,0,.851),True)
    h=pose('stay',0).pos('head')
    render('bust',1152,956,-10,5,.385,(-h[0],-h[1]-.035,h[2]+.004))
    turns=[[-30,-32,-32,-39,-26,-37,14,14],
    [-22,-31,-33,-28,-28,-15,-18,-26],
    [22,22,22,22,22,22,22,22],
    [32,38,35,35,35,38,36,32],
    [-30,-30,-35,-47,-47,-46,-30,-30],
    [20,22,28,30,30,23,22,20]]
    for j,(name,ts) in enumerate(samples.items()):
        for i,t in enumerate(ts):
            take(name,t)
            # Keep each heel line readable during the deep crouch
            render('pose%d%d'%(j,i),760,840,turns[j][i],9,2.24,(0,-.18,.944))
if 'preview' in args:preview()
elif 'strip' in args:strip()
else:
    from glb import bake
    from check import test,audit,reimport,motion,margins
    bake(parts,bonelist)
    audit(parts)
    margins(parts)
    from check import gap
    gap(parts[0],skin)
    if 'contact' in args or 'export' not in args:motion(parts,skin)
    rig=reimport()
    if 'check' in args or 'export' not in args:test(rig,parts,skin)
    if 'export' not in args:
        plate(rig)
        import subprocess,shutil
        python=shutil.which('python3')
        print('Sheet composer',python)
        if python is None:raise RuntimeError('Need python3 with Pillow and numpy to compose sheet.')
        subprocess.run([python,'sheet.py'],check=True)
        subprocess.run([python,'verify.py'],check=True)

        with open('out/notes.md','w',encoding='utf-8') as f:
            f.write('# The Claimer\n\n3,380 triangles total. The body uses 3,092, the frame 200, and each lead cube 44. One 1024 × 1024 grayscale JPEG supplies the unlit base color. The minimum UV gap is 8 pixels. The two cubes share their UVs.\n\nNine connected shells across four meshes. The body has one continuous figure and two slippers. The carrier has the wooden frame, two cords and the folded cloth. Each cube is one shell.\n\nThe 32 joints and bind matrices match `sw-human`. All six actions are baked at 30 fps. In `lifts`, hide `block` and show `load` at frame 36 (1.2 s). Their corners coincide at that frame.\n\nThe smile is painted. He speaks with his head and hands, with no lip animation. The hair still looks angular in profile, and the coat can pinch at the underarms during deep bends.\n')
