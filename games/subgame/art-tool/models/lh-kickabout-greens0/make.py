"""Rebuild with node blender.mjs make.py
Use -- ref for the original turnaround, -- clay for a shape study,
-- motion or -- detail for larger pose proofs, -- close for portraits.
The default build checks deformation every quarter-frame.
"""
from pathlib import Path
import bpy,sys,os
from math import pi,radians
from mathutils import Matrix,Vector
import numpy as np
base=Path(__file__).resolve().parent
os.chdir(base)
for name in ['tmp','out']:(base/name).mkdir(exist_ok=True)
sys.path.insert(0,str(base))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=24
ref='refs/greens0.glb'
bpy.ops.import_scene.gltf(filepath=str(base/ref))
rig=next(o for o in scene.objects if o.type=='ARMATURE')
body=next(o for o in scene.objects if o.type=='MESH')
mat=body.data.materials[0]
rig.data.pose_position='REST'
def setup(w,h,scale,ycenter):
    scene.render.engine='CYCLES'
    scene.cycles.samples=3
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_percentage=100
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=True
    bpy.ops.object.camera_add(location=(0,-12,ycenter),rotation=(pi/2,0,0))
    cam=bpy.context.object
    cam.data.type='ORTHO'
    cam.data.ortho_scale=scale
    scene.camera=cam
def emit(material,source):
    nt=material.node_tree
    e=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(source,e.inputs[0])
    nt.links.new(e.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def snap(obj,loc,angle=0,tilt=0,scale=1):
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg)
    o=bpy.data.objects.new('study',mesh)
    scene.collection.objects.link(o)
    o.matrix_world=Matrix.Translation(loc)@Matrix.Rotation(radians(tilt),4,'X')@Matrix.Rotation(radians(angle),4,'Z')@Matrix.Scale(scale,4)@obj.matrix_world
    return o
def render(name):
    scene.render.filepath=str(base/name)
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    setup(1680,560,5.7,.88)
    print('rig',rig,rig.matrix_world,'body',body,body.matrix_world)
    for b in rig.data.bones: print(b.name, *[tuple(round(c,5) for c in v) for v in (b.head_local,b.tail_local)])
    print([(a.name,tuple(a.frame_range)) for a in bpy.data.actions])
    print('colors',body.data.color_attributes.keys())
    col=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    col.layer_name=body.data.color_attributes[0].name
    emit(mat,col.outputs[0])
    for i,angle in enumerate([0,90,180,-90,40]):snap(body,((i-2)*1.14,0,0),angle)
    body.hide_render=True
    render('tmp/old.png')
if 'ref' not in args:
    from forms import *
    neck=torso()
    print('body',len(V),len(F))
    head(neck)
    print('all',len(V),len(F))
    extras()
    import bmesh
    from mathutils.bvhtree import BVHTree
    print('total',len(V),len(F))
    me=bpy.data.meshes.new("field")
    me.from_pydata(np.array(V)*.001,[],[f[0] for f in F])
    me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    print('open',[(e.index,[v.index for v in e.verts]) for e in bm.edges if not e.is_manifold][:35])
    bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    me.update()
    for p,(idx,key,st) in zip(me.polygons,F):
        assert set(p.vertices)==set(idx)
    # check for accidental intersections including tight folds
    tree=BVHTree.FromPolygons(V,[p.vertices[:] for p in me.polygons],all_triangles=True)
    intersect=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a][0])&set(F[b][0])]
    print('intersections',len(intersect))
    assert not intersect
    from collections import Counter
    print(Counter((F[i][1],F[j][1]) for i,j in intersect))
    for a,b in intersect:print('X',F[a][1],F[a][2],F[b][1],F[b][2])
    print('short',[(e.vertices[:],np.round(np.array(V[e.vertices[0]]),1)) for e in me.edges if (me.vertices[e.vertices[0]].co-me.vertices[e.vertices[1]].co).length<.008][:12])
    body.data=me;me.name='body'
    me.materials.append(mat)
    body.vertex_groups.clear()
    for b in rig.data.bones:
        g=body.vertex_groups.new(name=b.name)
        for i,w in enumerate(W):
            if b.name in w:g.add([i],w[b.name],'REPLACE')
    if 'clay' in args:
        setup(1800,700,4.9,.88)
        mat.node_tree.nodes.clear()
        out=mat.node_tree.nodes.new('ShaderNodeOutputMaterial')
        n=mat.node_tree.nodes.new('ShaderNodeNewGeometry')
        dot=mat.node_tree.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
        dot.inputs[1].default_value=(.26,-.32,.41)
        mat.node_tree.links.new(n.outputs['Normal'],dot.inputs[0])
        col=mat.node_tree.nodes.new('ShaderNodeMath')
        col.operation='MULTIPLY_ADD';col.inputs[1].default_value=.7;col.inputs[2].default_value=.35
        mat.node_tree.links.new(dot.outputs[1],col.inputs[0])
        emit(mat,col.outputs[0])
        for i,angle in enumerate([0,90,180,-42]):snap(body,((i-1.5)*1.18,0,0),angle)
        body.hide_render=True
        render('tmp/clay.png')
    print('range', np.min(V,axis=0),np.max(V,axis=0))
    print('area',sum(w*h for w,h,_ in charts.values()))
    if 'clay' not in args:
        import atlas,paint
        unwrap=atlas.unwrap(me)
        paint.read_picture(base/'concept.png')
        scene.view_settings.view_transform='Standard'
        im=atlas.raster(me,tree,unwrap,paint.paint)
        img=atlas.save_jpg(im,base/'tmp/wax.jpg')
        col=mat.node_tree.nodes.new('ShaderNodeTexImage')
        col.image=img
        emit(mat,col.outputs[0])
        setup(2000,780,4.9,.88)
        for i,angle in enumerate([0,90,180,-42]):snap(body,((i-1.5)*1.18,0,0),angle)
        body.hide_render=True
        render('tmp/test.png')
        def pose(name,frame):
            rig.data.pose_position='POSE'
            anim=rig.animation_data
            anim.use_nla=False
            anim.action=bpy.data.actions[name]
            anim.action_slot=anim.action.slots[0]
            scene.frame_set(int(frame),subframe=frame-int(frame))
            bpy.context.view_layer.update()
        def show_motion(poses,filename,rows=1,cols=6,tilt=5):
            for o in scene.objects:
                if o.type=='MESH' and o!=body:o.hide_render=True
            scene.camera.data.ortho_scale=cols*1.64
            scene.camera.location=(0,-30,.95)
            scene.render.resolution_x=cols*355
            scene.render.resolution_y=rows*432
            for j,(name,frame,spin) in enumerate(poses):
                pose(name,frame)
                o=snap(body,(0,0,0),spin,tilt)
                pts=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
                c=(pts.min(axis=0)+pts.max(axis=0))*.5
                o.location+=Vector(((j%cols-(cols-1)*.5)*1.64-c[0],0,.95+((rows-1)/2-j//cols)*1.99-c[2]))
            render('tmp/'+filename+'.png')
        if 'motion' in args:
            show_motion([('run',5,30),('pass',6,0),('kick',7,-24),('slide',12,29),('sprint',6,55),('cheer',15,-18),
                ('catch',5,-20),('hold',20,46),('diveL',14,0),('fall',12,0),('ready',23,0),('step',5,170)],'motion',2,6,7)
            show_motion([('idle',23,0),('run',6,33),('sprint',4,75),('run',3,144),('kick',6,-33),('throw',6,-15)],'high',1,6,36)
        if 'audit' in args or not args:
            polys=[p.vertices[:] for p in me.polygons]
            labels=[(key,int(np.mean(st,axis=0)[1])) for idx,key,st in F]
            hits=Counter()
            pairs=Counter()
            for a in bpy.data.actions:
                worst=(0,0)
                count=0
                for frame in np.arange(a.frame_range[0],a.frame_range[1]+.01,.25):
                    frame=float(frame)
                    pose(a.name,frame)
                    ebody=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
                    xyz=np.empty(len(V)*3,np.float32); ebody.data.vertices.foreach_get('co',xyz)
                    tree2=BVHTree.FromPolygons(xyz.reshape(-1,3)*1000,polys,all_triangles=True)
                    intersections=[(i,j) for i,j in tree2.overlap(tree2) if i<j and not set(polys[i]).intersection(polys[j])]
                    worst=max(worst,(len(intersections),frame))
                    count+=len(intersections)
                    pairs.update(set((labels[i][0],labels[j][0]) for i,j in intersections))
                    hits.update(set((labels[i],labels[j]) for i,j in intersections))
                print(a.name,worst,count)
            print(pairs.most_common(30))
            print(hits.most_common(32))
            minsep=[]
            for i,v in enumerate(V):
                for point,normal,j,d in tree.find_nearest_range(Vector(v),4.01):
                    if i in polys[j]:continue
                    if me.vertices[i].normal.dot(me.polygons[j].normal)>.5:minsep.append((i,j,labels[j],round(d,1)))
            print('separation',len(minsep),minsep[:24])
            assert not hits and not minsep, "Check these areas before rebuilding the sheet"
        if 'detail' in args:
            show_motion([(n,f,r) for n,f in [("diveL",21),("diveR",24),("fall",20),("throw",12),("slide",15),("kick",7)] for r in [35,-80]],"extreme",2,6,15)
            show_motion([(n,f,r) for n,f in [('sad',20),('hold',20),('idle',36),('cheer',20),('slide',15),('kick',6)] for r in [0,92]],'detail',2,6,0)
        import export_glb
        path=base/'out/lh-kickabout-greens0.glb'
        export_glb.export(me,body,ref,base/'tmp/wax.jpg',path)
        export_glb.compare(ref,path)
        if not any(x in args for x in ('quick','audit','detail','close')):
            # Render only the asset reimported from the final GLB.
            bpy.ops.wm.read_factory_settings(use_empty=True)
            scene=bpy.context.scene
            scene.render.fps=24
            bpy.ops.import_scene.gltf(filepath=str(path))
            body=next(o for o in scene.objects if o.type=='MESH')
            rig=next(o for o in scene.objects if o.type=='ARMATURE')
            assert body.name=='body' and len(bpy.data.actions)==17 and len(rig.data.bones)==18
            rig.data.pose_position='REST'
            mat=body.data.materials[0]
            col=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
            emit(mat,col.outputs[0])
            setup(1600,1152,1600,576)
            scene.camera.location=(0,-6000,576)
            scene.camera.data.clip_end=10000
            scene.cycles.samples=14
            scene.render.film_transparent=False
            def label(text,x,z):
                data=bpy.data.curves.new('caption',type='FONT')
                data.body=text.upper()
                data.align_x='CENTER';data.align_y='CENTER'
                data.space_character=1.28
                data.size=21
                o=bpy.data.objects.new('title',data)
                scene.collection.objects.link(o)
                o.location=(x,500,z);o.rotation_euler.x=pi*.5
                m=bpy.data.materials.new('ink')
                nt=m.node_tree
                e=nt.nodes.new('ShaderNodeEmission')
                e.inputs[0].default_value=(.066,.126,.101,1)
                nt.links.new(e.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
                data.materials.append(m)
            def backdrop(colors):
                h,w=colors.shape[:2]
                im=bpy.data.images.new('Background',w,h,alpha=False)
                im.colorspace_settings.name='sRGB'
                rgba=np.dstack([np.clip(colors/255,0,1),np.ones((h,w))])
                im.pixels.foreach_set(rgba.astype('f').ravel());im.update()
                bpy.ops.mesh.primitive_plane_add(size=2.003,location=(0,1080,h/2),rotation=(pi/2,0,0))
                o=bpy.context.object
                o.scale=(w/2,h/2,1)
                m=bpy.data.materials.new('paper')
                bg=m.node_tree.nodes.new('ShaderNodeTexImage');bg.image=im
                bg.extension='EXTEND'
                emit(m,bg.outputs[0]);o.data.materials.append(m)
            Y,X=np.mgrid[0:1152,-800:800]
            g=lambda x: np.exp(-x*x)
            shade=(X/820)**2*4+8*((Y-803)/415)**2
            back=np.where((Y>=385)[:,:,None],np.array([247.,245.,234.])-shade[:,:,None],np.array([223.,234.,219.])-((X/790)**2*5+7*((Y-185)/206)**2)[:,:,None])
            back-=g((Y-385)/1.2)[:,:,None]*[21,23,22]
            def shadow(x,z,r,h,f):
                back[:]-=(f*g((X-x)/r)*g((Y-z)/h))[:,:,None]*[61,51,53]
            for x,angle in [(-573,0),(-207,-90),(148,180),(586,-43)]:
                o=snap(body,(x,0,433),angle,0,387)
                shadow(x,432,156,19,.42)
                shadow(x,431,94,9,.72)
                shadow(x,431,60,5,.55)
            body.hide_render=True
            for j,(name,f,spin,tilt) in enumerate([('run',5,31,6),('pass',6,-19,5),('kick',6,11,7),('slide',12,-41,8),('sprint',6,52,8),('cheer',15,-13,8)]):
                x=(j-2.5)*260
                pose(name,f)
                o=snap(body,(0,0,0),spin,tilt)
                pts=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices])
                low=pts.min(axis=0); high=pts.max(axis=0)
                c=(low+high)*.5; a,b,h=high-low
                k=min(171,241/a,286/h)
                o.scale*=k
                floor=69+min(26,(292-k*h)*.26)+(12 if name in ('sprint','cheer') else 0)
                o.location=Vector((x-c[0]*k,0,floor-low[2]*k))
                shadow(x,65,92,11,.30)
                shadow(x,65,47,6,.45)
                label(name,x,37)
            backdrop(back)
            render('out/sheet.png')
            for o in scene.objects:o.hide_render=True
            scene.camera.hide_render=False
            scene.camera.location.z=124
            scene.camera.data.ortho_scale=1240
            scene.render.resolution_x=1240;scene.render.resolution_y=248
            scene.cycles.samples=5
            for j,(name,f,spin,sc) in enumerate([('run',6,35,98),('kick',8,-20,97),('sprint',5,-78,89),('idle',7,0,80),('ready',6,177,72),('cheer',18,130,64),('step',7,-42,59),('pass',3,12,53)]):
                pose(name,f)
                o=snap(body,((j-3.5)*153,0,114-.76*sc),spin,38,sc)
            backdrop(np.ones((248,1240,3))*[127,172,100])
            render('tmp/distance.png')
        if 'close' in args:
            rig.data.pose_position='REST'
            for o in scene.objects:
                if o.type=='MESH' and o!=body:o.hide_render=True
            scene.camera.data.ortho_scale=1.96
            scene.camera.location=(0,-30,1.403)
            scene.cycles.samples=9
            scene.render.resolution_x=2050
            scene.render.resolution_y=570
            for i,ang in enumerate([0,47,-70,176]):snap(body,((i-1.5)*.49,0,0),ang)
            render('tmp/faces.png')
