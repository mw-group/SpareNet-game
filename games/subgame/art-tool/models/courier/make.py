"""Build and validate the Courier. Run with node blender.mjs make.py.
Optional preview passes after -- are clay, details, test, and roundtrip.
All persistent inputs are concept.png, refs/hero.glb, and the scripts here.
"""
import bpy,bmesh,os,sys,math,numpy as np
from mathutils import Vector
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
from sculpt import sculpt,boxes
args=[s for s in sys.argv[sys.argv.index('--')+1:] if s!='--'] or ['all','quality']
for path in ['tmp','out']:os.makedirs(path,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=os.path.abspath('refs/hero.glb'))
arm=bpy.data.objects['hero']
old=bpy.data.objects['body']
prop=bpy.data.objects['opener']
arm.data.pose_position='REST'
bpy.data.objects.remove(old,do_unlink=True)
if bpy.data.meshes.get('body'):bpy.data.meshes.remove(bpy.data.meshes['body'])
for o in list(sc.objects):
    if o not in (arm,prop):bpy.data.objects.remove(o,do_unlink=True)
def focus(o):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=o
    o.select_set(True)
def apply(o,mod):
    focus(o)
    bpy.ops.object.modifier_apply(modifier=mod.name)
def count(o):
    return sum(len(f.vertices)-2 for f in o.data.polygons)
def newobj():
    o=bpy.data.objects.new('body',bpy.data.meshes.new('body'))
    sc.collection.objects.link(o)
    for b in arm.data.bones:o.vertex_groups.new(name=b.name)
    focus(o)
    sculpt(o)
    return o
def subsurf(o,levels):
    mod=o.modifiers.new('Round carved edges','SUBSURF')
    mod.levels=levels;mod.uv_smooth='PRESERVE_BOUNDARIES'
    apply(o,mod)
def reduce(o,target):
    mod=o.modifiers.new('Retain silhouette','DECIMATE')
    mod.ratio=min(1,(target-.1)/count(o))
    mod.use_collapse_triangulate=True
    if target<1200:
        from refine import detail_group
        detail_group(o,mod)
    apply(o,mod)
    if target<1200:o.vertex_groups.remove(o.vertex_groups["Preserve"])
def fit(o):
    z=max(v.co.z for v in o.data.vertices)
    z0=min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices:
        v.co.z=max(0,v.co.z-z0)
        v.co.z+=max(0,v.co.z-1.16)*((1.84341025-1.16)/(z-z0-1.16)-1)
    o.data.update()
def examine(o):
    from mathutils.bvhtree import BVHTree
    b=bmesh.new();b.from_mesh(o.data)
    bmesh.ops.triangulate(b,faces=b.faces[:])
    b.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(b)
    uv=b.loops.layers.uv.active
    def label(f):
        x,y=sum((l[uv].uv for l in f.loops),Vector((0,0)))/len(f.loops)
        x*=1024;y=(1-y)*1024
        return next((k for k,(a,c,w,h) in boxes.items() if a-.01<=x<=a+w+.01 and c-.01<=y<=c+h+.01),'?')
    from collections import Counter
    print('mesh',len(b.verts),len(b.faces),'non-contiguous',len([e for e in b.edges if not e.is_contiguous and not e.is_boundary]))
    hits=Counter()
    for i,j in tree.overlap(tree):
        if i<j and not set(b.faces[i].verts)&set(b.faces[j].verts):
            hits[tuple(sorted((label(b.faces[i]),label(b.faces[j]))))]+=1
    print('Selfhits',sum(hits.values()),hits)
    print('small edges',Counter(label(e.link_faces[0]) for e in b.edges if e.calc_length()<.008))
    b.free()
def render(o,angles,w,h,path,scale=1.99,mid=(0,0,.926),flat=False):
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='16'
    sh=sc.display.shading
    sh.light='FLAT' if flat else 'STUDIO'
    sh.color_type='TEXTURE' if flat else 'SINGLE'
    sh.show_cavity=not flat
    sh.show_specular_highlight=not flat
    sh.show_object_outline=False
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Studio',bpy.data.cameras.new('Studio'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=scale*max(1,w/h)
    pixels=[]
    for a in angles:
        ang=math.radians(a)
        cam.location=Vector(mid)+Vector((math.sin(ang),-math.cos(ang),.05))*5
        cam.rotation_euler=(Vector(mid)-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/view.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.array(im.pixels[:],dtype='f').reshape(h,w,4)
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.958,.92,.85])*(1-p[:,:,3:])
        p[:,:,3]=1
        pixels.append(p)
        bpy.data.images.remove(im)
    savepic(np.concatenate(pixels,axis=1),path)
    bpy.data.objects.remove(cam,do_unlink=True)
def savepic(arr,path):
    h,w=arr.shape[:2]
    im=bpy.data.images.new('Proof',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(arr,dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def build():
    import checks, preserve, rig
    if "path" in args:
        checks.swordpath(arm,prop)
    if "verify" in args:
        preserve.finalize('tmp/courier.glb','tmp/proof.glb')
    body=newobj()
    subsurf(body,1)
    from refine import relax
    relax(body)
    # The subdivided cage supplies the ambient rays before final retopology.
    high=body.data.copy()
    reduce(body,5808)
    from refine import inspectUV,trim,cloth_chart,unpinch,seat,face_chart,repair_seams,tab
    def finish_surface(o):
        relax(o)
        seat(o,boxes)
        tab(o,boxes)
        unpinch(o)
        fit(o)
        cloth_chart(o,boxes)
        face_chart(o,boxes)
        repair_seams(o,boxes)
        trim(o,boxes)
        examine(o)
    finish_surface(body)
    inspectUV(body,boxes)
    prop.hide_render=True
    if 'clay' in args:
        render(body,[0,54,90,180,-68],384,660,'tmp/clay.png')
    else:
        import bake,color
        if 'repaint' in args:
            attr=np.load('tmp/baked.npy')
        else:
            attr=bake.surface_bake(body,high)
            np.save('tmp/baked.npy',attr)
        import packing
        rig.feather(body,arm)
        far=body.copy();far.data=body.data.copy()
        sc.collection.objects.link(far)
        far.hide_render=True
        reduce(far,811)
        finish_surface(far)
        pixels=packing.layout((body,far),color.atlas(boxes,attr))
        mat=bake.material(body,pixels)
        far.data.materials.append(mat)
        render(body,[0,53,90,180,-113,-46],390,688,'tmp/colour.png',flat=True)
        render(body,[0,43,-68],736,646,'tmp/bust.png',.817,(0,0,1.49),flat=True)

        if 'details' in args:
            render(body,[0,51,-40],524,500,'tmp/detail.png',.57,(.251,-.05,.667),flat=True)
            render(body,[0,61,-43],524,500,'tmp/hand.png',.43,(-.387,-.054,.699),flat=True)
            render(body,[0,61,193],524,500,'tmp/boot.png',.49,(0,-.05,.197),flat=True)
        if 'test' in args or 'all' in args:
            rig.bind(body,arm)
            checks.check(body,boxes)
            checks.anchor_test(body,arm,boxes)
            if "quality" in args:checks.prop_clearance(body,arm,prop,boxes)
            if 'quality' in args:checks.motion_quality(body,arm)
            rig.export(body,arm,prop,'tmp/courier.glb')
            rig.pose_test(body,arm,prop,savepic)
            if "choice" in args:rig.trial(body,arm,prop,savepic)
            body.hide_render=True
            far.hide_render=False
            prop.hide_render=True
            rig.bind(far,arm)
            checks.check(far,boxes)
            if 'quality' in args:checks.motion_quality(far,arm)
            render(far,[0,45,90,180,-130,-45],245,380,'tmp/far.png',flat=True)
            rig.export(far,arm,prop,'tmp/far.glb')
            rig.distances(body,far,arm,prop,savepic)
            if 'all' in args:
                main=preserve.finalize('tmp/courier.glb','out/courier.glb')
                small=preserve.finalize('tmp/far.glb','out/courier-far.glb')
                assert main==small
                preserve.notes()
            if 'all' in args or 'sheet' in args:
                import sheet
                far.hide_render=True;body.hide_render=False
                sheet.page(body,arm,prop,savepic,'sheet' in args)

if "roundtrip" not in args:
    build()
if "roundtrip" in args or ("all" in args and "sheet" not in args):
    import checks
    checks.roundtrip()
