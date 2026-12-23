"""Build Runa and render the delivery from the exported mesh.
Run with node blender.mjs make.py
Add -- proof for a faster sheet or -- scan for deformation diagnostics.
"""
import bpy,sys,os,math
for path in ['tmp','out']:os.makedirs(path,exist_ok=True)
import numpy as np
from mathutils import Vector
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import rig
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def original():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/runa.glb"))
    arm=bpy.data.objects['runa']
    rig.action(arm,None,1)
    m=bpy.data.objects['body']
    bpy.data.objects.remove(m,do_unlink=True)
    for tag in [bpy.data.meshes,bpy.data.materials]:
        for d in list(tag):tag.remove(d)
    return arm
arm=original()
if "info" in args:
    print('RIG',arm.matrix_world,args)
    for b in arm.data.bones:print(b.name,np.round(b.head_local[:],3), np.round(b.tail_local[:],3))
    for a in bpy.data.actions:
        print(a.name,a.frame_range)
        for frame in range(1,int(a.frame_range[1])+1,4):
            rig.action(arm,a.name,frame)
            print(frame,*[np.round((arm.pose.bones[name].head)[:],3) for name in ['head','foreL','handL','foreR','handR']])
if 'orient' in args:
    for a,f in [('idle',1),('talk',9),('wave',8)]:
        rig.action(arm,a,f)
        for name in ['head','chest','armL','foreL','handL','handR']:
            bone=arm.pose.bones[name]
            mat=bone.matrix@bone.bone.matrix_local.inverted()
            print(a,name,'\n',np.round(np.array(mat)[:3],3))
import sculpt as s,paint,bmesh,checks
from collections import Counter
def object_for(arm):
    mesh=bpy.data.meshes.new('body')
    mesh.from_pydata(np.array(s.P)*.001,[],s.F)
    mesh.update()
    uv=mesh.uv_layers.new()
    tags=list(paint.boxes)
    mesh.attributes.new('cloth','INT','FACE')
    uv=mesh.uv_layers.active
    for i,(p,tag) in enumerate(zip(s.U,s.T)):
        x,y,r,b=paint.boxes[tag]
        mesh.attributes['cloth'].data[i].value=tags.index(tag)
        for l,(u,v) in zip(mesh.polygons[i].loop_indices,p):uv.data[l].uv=((x+u*(r-x))/1024,1-(y+v*(b-y))/1024)
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('boundary',sum(not e.is_manifold for e in bm.edges),'verts',len(bm.verts),'tris',len(bm.faces),Counter(s.T))
    bm.to_mesh(mesh);bm.free()
    for p in mesh.polygons:p.use_smooth=True
    mesh.update()
    o=bpy.data.objects.new('body',mesh)
    bpy.context.collection.objects.link(o)
    for bone in arm.data.bones:o.vertex_groups.new(name=bone.name)
    for i,w in enumerate(s.W):
        for name,value in w.items():
            if value>0:o.vertex_groups[name].add([i],value,'REPLACE')
    rig.bind(o,arm)
    return o
def camera():
    sc=bpy.context.scene
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa='8'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    return cam
def still(cam,w,h,mid,d,span,a,e=0):
    sc=bpy.context.scene
    sc.render.resolution_x=w;sc.render.resolution_y=h
    a=math.radians(a)
    ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
    cam.location=Vector(mid)+ray*abs(d)
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if d>0 else 'ORTHO'
    cam.data.ortho_scale=span;cam.data.lens=abs(d)*36/span
    sc.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    p=np.empty(w*h*4,'f');im.pixels.foreach_get(p)
    bpy.data.images.remove(im)
    p=p.reshape(h,w,4)[::-1]
    return p[:,:,:3]*p[:,:,3:]*255+np.array([249,238,218])*(1-p[:,:,3:])
def testheads():
    cam=camera()
    pp=[]
    for row in [[0,45,90],[-32,-80,157]]:
        pp.append(np.concatenate([still(cam,526,490,(0,-.049,1.211),1.7,.633,a) for a in row],1))
    paint.savepic(np.concatenate(pp),'tmp/faces.png')
def intersections(o):
    from mathutils.bvhtree import BVHTree
    def hit(v):
        tree=BVHTree.FromPolygons(v,s.F,all_triangles=True)
        return [(i,j) for i,j in tree.overlap(tree) if i<j and not set(s.F[i])&set(s.F[j])]
    hits=hit([v.co for v in o.data.vertices])
    print('intersections',Counter((s.T[i],s.T[j]) for i,j in hits),hits[:25])
    return hit
if not ('info' in args or 'orient' in args):
    neck=s.head()
    if "head" not in args:
        s.dress(s.cowl(neck));s.staff()
    s.finish()
    o=object_for(arm)
    checks.check(o,paint.boxes)
    hit=intersections(o)
    exec(open("preview.py").read())
    posecloud()
    if "detail" in args:
        import deliver
        o,arm=deliver.reopen();distance();sys.exit(0)
    if "scan" in args:stresses();sys.exit(0)
    paint.apply(o)
    if "head" in args:testheads()
    else:
        checks.motion_quality(o,arm)
        animationtest(o,arm)
        import deliver
        deliver.geometry(o)
        deliver.export(o,arm)
        o,arm=deliver.reopen()
        views()
        detail()
        distance()
        import display
        display.sheet(o,arm,"proof" in args)
        if "proof" not in args:deliver.notes()
