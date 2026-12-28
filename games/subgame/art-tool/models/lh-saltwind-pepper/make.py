"""Build, export, check and render Pepper with node blender.mjs make.py.
Use 'ref' for the source turnaround or 'close' for two additional inspection renders.
"""
import os,sys,bpy,numpy as np, math
from mathutils import Vector,Matrix
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
def path(s):return os.path.join(base,s)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def report(obs):
    for ob in obs:
        me=ob.data
        p=np.array([v.co[:] for v in me.vertices])
        parent=list(range(len(p)))
        def root(i):
            while parent[i]!=i:i=parent[i]
            return i
        for e in me.edges:
            a,b=e.vertices
            parent[root(a)]=root(b)
        print(ob.name,ob.matrix_world,'bounds',p.min(0),p.max(0), 'tris',sum(len(f.vertices)-2 for f in me.polygons))
        col=me.color_attributes.active_color
        for i in set(map(root,parent)):
            ids=[j for j in range(len(p)) if root(j)==i]
            print('%4d'%len(ids),p[ids].min(0).round(3),p[ids].max(0).round(3), (np.array(col.data[ids[0]].color_srgb[:3])*255).astype(int) if col else '')
def linear(c):return [((x/255+.055)/1.055)**2.4 for x in c]+[1]
from studio import Ground,chase
def render(obs,name,w,h,views,bg=(225,230,235),samples=4,ref=False,ground=False):
    if ground:stage=Ground(w,h)
    for mat in {slot.material for ob in obs for slot in ob.material_slots}:
        tr=mat.node_tree
        em=tr.nodes.new('ShaderNodeEmission')
        src=tr.nodes.new('ShaderNodeVertexColor') if ref else next(n for n in tr.nodes if n.type=='TEX_IMAGE')
        tr.links.new(src.outputs[0],em.inputs[0])
        tr.links.new(em.outputs[0],next(n for n in tr.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
    sc.world=bpy.data.worlds.new('sky')
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=linear(bg)
    sc.view_settings.view_transform='Standard'
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.cycles.device='CPU'
    sc.cycles.pixel_filter_type='BLACKMAN_HARRIS'
    sc.cycles.filter_width=1.2
    sc.render.dither_intensity=0.4
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    bpy.ops.object.camera_add(location=(0,0,80))
    cam=bpy.context.object
    sc.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)/100
    cam.data.clip_end=200
    pos=np.array([v.co[:] for ob in obs for v in ob.data.vertices])
    for ob in obs:ob.hide_render=True
    for x,y,ang,el,width in views:
        r=Matrix.Rotation(math.radians(el-90),4,'X') @ Matrix.Rotation(math.radians(-ang),4,'Z')
        pr=pos@np.array(r.to_3x3()).T
        s=float(width/100/np.ptp(pr[:,0]))
        mid=(pr.max(0)+pr.min(0))/2
        if ground:stage.cast(r,mid,x,y,s*100)
        for ob in obs:
            inst=ob.copy()
            sc.collection.objects.link(inst)
            inst.hide_render=False
            inst.matrix_world=Matrix.Translation(Vector(((x-w/2)/100,(h/2-y)/100,0))-s*Vector(mid))@r@Matrix.Scale(s,4)
    if ground:stage.setup()
    sc.render.filepath=path(name+'.png')
    bpy.ops.render.render(write_still=True)
    for ob in list(sc.objects):
        if ob not in obs:bpy.data.objects.remove(ob,do_unlink=True)
    for ob in obs:ob.hide_render=False
if 'ref' in args:
    bpy.ops.import_scene.gltf(filepath=path('refs/pepper.glb'))
    obs=list(sc.objects)
    report(obs)
    render(obs,'tmp/reference',1550,1460,[(380,145,0,0,710),(1160,145,180,0,710),(380,450,90,0,705),(1160,450,-90,0,705),(380,890,0,90,707),(1160,890,0,-90,707),(380,1300,38,21,590),(1160,1300,150,22,610)],ref=True)
else:
    from pepper import meshdata,model
    P,N,T=meshdata()
    from audit import test,check_tyres
    test(P,N,T)
    check_tyres(P,T)
    from paint import paint
    img=bpy.data.images.load(path("tmp/Pepper.jpg")) if "reuse" in args else paint(P,N,T,'draft' in args)
    obs=model(img)
    report(obs)
    final='draft' not in args
    if final:
        glb=path('out/lh-saltwind-pepper.glb')
        bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',export_image_format='AUTO',export_image_quality=100,export_yup=True,export_animations=False,export_draco_mesh_compression_enable=False)
        from audit import finalize_glb
        finalize_glb(glb,len(T))
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc=bpy.context.scene
        bpy.ops.import_scene.gltf(filepath=glb,merge_vertices=True)
        obs=list(sc.objects)
        print('Reimport',[(ob.name,len(ob.data.vertices),len(ob.data.polygons)) for ob in obs])
    render(obs,'tmp/look' ,1750,2060,[(430,187,0,0,824),(1310,187,180,0,824),(430,544,90,0,820),(1310,544,-90,0,820),(430,1145,0,90,814),(1310,1145,0,-90,814),(430,1780,38,21,731),(1310,1780,150,22,732)])
    if 'close' in args:
        render(obs,'tmp/close',1800,1380,[(902,678,38,18,1645)],bg=(222,228,218),samples=8)
        render(obs,'tmp/other',1750,1340,[(861,643,150,27,1600)],bg=(222,228,218),samples=8)

    if final:
        chase(sc,path('tmp/chase-'))
        render(obs,'out/sheet',1600,1620,[
            (800,451,33,20.8,1470),
            (401,1080,90,0,706),
            (1205,1065,-142,28,686),
            (410,1443,0,0,702),
            (1190,1443,180,0,702)],samples=16,ground=True)

        with open(path('out/notes.md'),'w') as notes:
            notes.write(f"""# Saltwind · Pepper

- {len(T):,} triangles. One continuous hull and two flush wingtip lenses make three shells across the two mesh objects.
- One embedded 1024 × 1024 JPEG for Base Color, with 10 px minimum spacing between UV islands.
- The span is 8.504 m, length 6.824 m and height 2.585 m. The spinner stays on the hull. Wheels and propeller blades are separate game assets and are omitted here.

The open forks look a little angular without the wheels, especially head-on. The smallest rivets fade at flight distance.
""")
