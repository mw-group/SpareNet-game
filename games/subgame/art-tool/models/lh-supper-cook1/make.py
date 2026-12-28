"""Build and verify the cook. Run with node blender.mjs make.py
Optional flags after -- are ref (original turnaround), check (cage only),
test (quick paint), and motion (additional action contact frames).
"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
from math import sin,cos
from pathlib import Path
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
Path('tmp').mkdir(exist_ok=True)
Path('out').mkdir(exist_ok=True)
arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.gltf(filepath=str(base/'refs/cook1.glb'),bone_heuristic='BLENDER')
rig=next(o for o in scene.objects if o.type=='ARMATURE')
old=next(o for o in scene.objects if o.type=='MESH')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def render_setup():
    scene.render.engine='CYCLES'
    scene.cycles.samples=2
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    cam.data.type='ORTHO'
    scene.camera=cam
    return cam
def emission(mat,target):
    nt=mat.node_tree
    em=nt.nodes.new('ShaderNodeEmission')
    nt.links.new(target,em.inputs[0])
    nt.links.new(em.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
def view(cam,az,el,dims,scale,center,fn):
    scene.render.resolution_x,scene.render.resolution_y=dims
    scene.render.resolution_percentage=100
    cam.data.ortho_scale=scale
    az,el=map(math.radians,(az,el))
    cam.location=Vector(center)+Vector((sin(az)*cos(el),-cos(az)*cos(el),sin(el)))*(6 if cam.data.type=='ORTHO' else scale)
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(base/fn)
    bpy.ops.render.render(write_still=True)
if 'ref' in arg:
    print([(o.name,o.type,o.dimensions[:],o.location[:]) for o in scene.objects],[(b.name,b.head_local[:],b.tail_local[:]) for b in rig.data.bones])
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions],old.data.color_attributes.keys())
    v=np.array([old.matrix_world @ p.co for p in old.data.vertices])
    print(v.min(0),v.max(0))
    mat=old.data.materials[0]
    c=mat.node_tree.nodes.new('ShaderNodeVertexColor')
    c.layer_name=old.data.color_attributes[0].name
    emission(mat,c.outputs[0])
    cam=render_setup()
    for i,az in enumerate([0,90,180,270,38,140]):
        view(cam,az,20 if i>3 else 0,(416,440),max(np.ptp(v,axis=0))*1.16,(0,0,v[:,2].max()/2),f'tmp/ref{i}.png')
else:
    import build as B
    bm=B.sculpt()
    me=B.assemble(bm,old)
    if 'check' not in arg:B.unwrap(me)
    if 'check' not in arg:
        import paint
        mesh=np.load('tmp/mesh.npz')
        ao=paint.ambient(mesh['v'],mesh['f'],mesh['n'])
        np.save('tmp/ao.npy',ao)
        ref=paint.read_concept()
        tex=paint.bake(mesh,ref,ao,1 if 'test' in arg else 2)
        def save_image(path,data,jpeg=False):
            h,w,c=data.shape
            im=bpy.data.images.new('Painted',w,h,alpha=False,float_buffer=False)
            im.colorspace_settings.name='Non-Color'
            rgba=np.ones((h,w,4),dtype='f')
            rgba[:,:,:3]=data/255.
            im.pixels.foreach_set(rgba.ravel())
            im.filepath_raw=str(base/path)
            im.file_format='JPEG' if jpeg else 'PNG'
            im.save(quality=98)
            bpy.data.images.remove(im)
        save_image('tmp/paint.jpg',tex,True)
        mat=bpy.data.materials['wax']
        me.materials.append(mat)
        img=mat.node_tree.nodes.new('ShaderNodeTexImage')
        img.image=bpy.data.images.load(str(base/'tmp/paint.jpg'))
        emission(mat,img.outputs[0])
        for v in me.vertices:v.co*=1.13671875/np.max(mesh['v'][:,2])
        me.update()
        bpy.context.view_layer.update()
        cam=render_setup()
        for i,az in enumerate([0,90,180,270,38,138]):
            view(cam,az,23 if i>3 else 0,(526,651),1.263,(0,0,.568),f'tmp/test{i}.png')
        import asset
        asset.write(me,old)
        stats=asset.verify()
        def animate(action,frame):
            rig.data.pose_position='POSE'
            ad=rig.animation_data
            ad.use_nla=False
            ad.action=None
            for bone in rig.pose.bones:bone.matrix_basis.identity()
            ad.action=bpy.data.actions[action]
            ad.action_slot=ad.action.slots[0]
            scene.frame_set(int(frame),subframe=frame%1)
            bpy.context.view_layer.update()
        if 'motion' in arg:
            for i,act in enumerate(['idle','glad','haul','chop','scrub','walk','hold']):
                for j,f in enumerate([1.25,4,7.5,10,13.75]):
                    animate(act,f)
                    view(cam,[-10,45,91,145,-49][j],18,(300,370),1.48,(0,0,.56),f'tmp/act{i*5+j}.png')
        if 'motion' in arg:
            from mathutils.bvhtree import BVHTree
            from collections import Counter
            for name in ['chop','walk','haul','hold','idle','scrub','glad']:
                allpairs=Counter(); bad=set()
                for f in np.arange(0,bpy.data.actions[name].frame_range[1]+.1,1.25):
                    animate(name,f)
                    e=old.evaluated_get(bpy.context.evaluated_depsgraph_get())
                    vv=[v.co[:] for v in e.data.vertices]
                    tree=BVHTree.FromPolygons(vv,B.F,all_triangles=True)
                    pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(B.F[i])&set(B.F[j])]
                    allpairs.update(tuple(sorted((B.P[i],B.P[j]))) for i,j in pairs)
                    bad.update(pairs)
                print(name,len(bad),allpairs.most_common(11))
                with open('tmp/audit-'+name,'w') as fi:
                    for i,j in sorted(bad):
                        print(*[str(B.P[k])+' '+str(np.rint(np.mean(np.array(B.V)[B.F[k]],axis=0)).astype(int).tolist()) for k in (i,j)],file=fi)
        if 'test' not in arg:
            import uvcheck, sheet
            uvstats=uvcheck.measure(mesh['uv'])
            assert uvstats[1]>=8
            bpy.ops.wm.read_factory_settings(use_empty=True)
            scene=bpy.context.scene
            scene.render.fps=30
            bpy.ops.import_scene.gltf(filepath=str(base/asset.output),bone_heuristic='BLENDER')
            rig=next(o for o in scene.objects if o.type=='ARMATURE')
            old=next(o for o in scene.objects if o.name=='soft')
            mat=old.data.materials[0]
            emission(mat,next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE').outputs[0])
            sheet.display(scene,base,render_setup,view,animate,save_image,rig,old)
            samples=asset.playback()
            asset.notes(stats,uvstats,samples)
