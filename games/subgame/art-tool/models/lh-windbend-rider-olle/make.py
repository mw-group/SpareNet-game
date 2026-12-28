"""Rebuild with node blender.mjs make.py
Optional passes: ref, oldmotion, clay, test, poses, sheet.
"""
import bpy, os, sys, numpy as np
from mathutils import Vector
from math import sin,cos,pi
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ("out","tmp"):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
bpy.ops.import_scene.gltf(filepath=root+'/refs/rider-olle.glb',bone_heuristic='BLENDER')
rig=next(o for o in sc.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
def cam():
    data=bpy.data.cameras.new('look')
    ob=bpy.data.objects.new('look',data)
    sc.collection.objects.link(ob)
    data.type='ORTHO'
    sc.camera=ob
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT'
    sc.display.shading.color_type='VERTEX'
    sc.display.render_aa='8'
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    return ob
def draw(ob,a,b,w,h,sz,target=(0,0,.94),name='temp'):
    d=Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    ob.location=Vector(target)+d*(sz if ob.data.type=='PERSP' else 5)
    ob.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    ob.data.ortho_scale=sz
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.filepath=root+'/tmp/'+name+'.png'
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath)
    img=np.array(im.pixels[:],np.float32).reshape(h,w,4)
    bpy.data.images.remove(im)
    return img[:,:,:3]*img[:,:,3:]+np.array([.82,.855,.87])*(1-img[:,:,3:])
def png(pic,path):
    h,w,_=pic.shape
    im=bpy.data.images.new('sheet',w,h,alpha=False)
    im.pixels.foreach_set(np.dstack((pic,np.ones((h,w)))).astype('f').ravel())
    im.filepath_raw=root+'/'+path
    im.file_format='PNG'
    im.save()
if 'oldmotion' in args:
    import poses
    for ob in list(sc.objects):
        if ob.type=='MESH' and ob.name not in ('frame','frame-light'):bpy.data.objects.remove(ob,do_unlink=True)
    c=cam()
    def view(a,b,w,h,d,t,name):
        return draw(c,a*pi/180,b*pi/180,w,h,d,t,'oldmotion'+name)
    poses.proof(sc,rig,view,[bpy.data.objects['frame']],png)
    os.replace('tmp/poses.png','tmp/oldmotion.png')
    raise SystemExit
if 'ref' in args:
    print(args,rig,rig.matrix_world)
    for b in rig.data.bones: print(b.name,*(tuple(round(v,4) for v in p) for p in (b.head_local,b.tail_local)))
    for o in sc.objects:
        if o.type=='MESH':print(o.name,o.matrix_world,o.bound_box[:],o.data.color_attributes.keys())
    for a in bpy.data.actions:print(a.name,a.frame_range[:],a.slots.keys())
    c=cam()
    pics=[draw(c,a,b,w,560,2.32,(0,0,1.01),'old'+str(i)) for i,(a,b,w) in enumerate([(0,0,330),(pi/2,0,540),(pi,0,330),(-pi/2,0,540),(.8,.35,500),(pi+.75,.3,500),(.001,1.57,370),(.001,-1.57,370)])]
    png(np.vstack([np.hstack(pics[4:]),np.hstack(pics[:4])]),'tmp/old.png')
else:
    import form,build
    form.body();form.relax();form.soften()
    import skin
    skin.condition(sc,rig)
    form.bike()
    import audit
    audit.trim();audit.small()
    tr=build.fix();audit.parallel(tr)
    box=build.layout()
    obs=build.meshes(sc,rig,box)
    if 'clay' in args:
        c=cam()
        sh=sc.display.shading
        sh.color_type='SINGLE';sh.light='STUDIO'
        sh.show_cavity=True;sh.cavity_type='BOTH'
        pics=[draw(c,a,b,600,620,1.32 if len(obs)==1 else 2.38,(0,-.05,1.07),'clay'+str(i)) for i,(a,b) in enumerate([(0,0),(pi/2,0),(pi,.13),(.81,.25),(-2.2,.53),(1.1,-.54)])]
        png(np.vstack([np.hstack(pics[3:]),np.hstack(pics[:3])]),'tmp/clay.png')
    else:
        import paint
        im=paint.bake(tr,box)
        for ob in obs:
            mat=ob.data.materials[0];mat.use_nodes=True
            tree=mat.node_tree;tree.nodes.clear()
            node=tree.nodes.new('ShaderNodeTexImage');node.image=im
            tree.nodes.active=node
            emit=tree.nodes.new('ShaderNodeEmission')
            out=tree.nodes.new('ShaderNodeOutputMaterial')
            tree.links.new(node.outputs[0],emit.inputs[0]);tree.links.new(emit.outputs[0],out.inputs[0])
        c=cam()
        sc.display.shading.color_type='TEXTURE'
        def view(a,b,w,h,d,t,name):
            return draw(c,a*pi/180,b*pi/180,w,h,d,t,name)
        if 'test' in args:
            pics=[view(a,b,600,563,2.21 if i<5 else .48,(0,-.02,1.015) if i<5 else (0,-.214,1.56),'test'+str(i)) for i,(a,b) in enumerate([(0,0),(90,0),(180,0),(49,14),(-142,16),(13,4)])]
            png(np.vstack([np.hstack(pics[3:]),np.hstack(pics[:3])]),'tmp/test.png')
        import bundle,poses
        bundle.write(obs)
        if 'poses' in args:poses.proof(sc,rig,view,obs,png)
        if 'sheet' in args or not args:
            import sheet
            # independent import verifies the UV convention, materials, bind pose and actions
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc=bpy.context.scene
            sc.render.fps=30
            bpy.ops.import_scene.gltf(filepath=root+'/'+bundle.dst,bone_heuristic='BLENDER')
            rig=next(o for o in sc.objects if o.type=='ARMATURE')
            obs=[o for o in sc.objects if o.name in ('frame','frame-light')]
            for ob in list(sc.objects):
                if ob.type=='MESH' and ob not in obs:bpy.data.objects.remove(ob,do_unlink=True)
            c=cam();sc.display.shading.color_type='TEXTURE'
            poses.race(sc,rig,c,view,png)
            sheet.draw_sheet(sc,rig,c,obs,view,png,len(form.F))
            import verify
            verify.verify(sc,rig,obs)
