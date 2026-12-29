import bpy,os,sys,time,math
from mathutils import Vector,Matrix
import numpy as np
folder=os.path.dirname(os.path.abspath(__file__))
os.chdir(folder);sys.path.insert(0,folder)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
stage=args[0] if args else 'preview'
from design import *
if stage!="base":from sculpt import head
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def camera(ang,center,span,w,h,up=0):
    cam=bpy.data.objects.get("studio")
    if not cam:
        cam=bpy.data.objects.new('studio',bpy.data.cameras.new('studio'));sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';cam.data.ortho_scale=span*max(1,w/h)
    d=Vector((sin(radians(ang)),-cos(radians(ang)),tan(radians(up))))
    cam.location=Vector(center)+5*d;cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
def snap(name):
    sc.render.image_settings.file_format='PNG';sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
def preview():
    sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL'
    sc.display.shading.show_cavity=True;sc.display.shading.cavity_type='BOTH';sc.display.render_aa='8'
    sc.view_settings.view_transform='Standard'
    for tag in sorted(set(c[0] for c in charts)):
        mat=bpy.data.materials.new('prev'+tag)
        rgb=next((c for c,t in [((.48,.23,.14),'arm neck jaw face hand ear finger'),((.046,.04,.05),'hair bun lock sneaker sole'),((.17,.24,.36),'tuck cuff yoke shirt collar'),((.71,.66,.56),'band lace'),((.14,.032,.028),'tie knot'),((.06,.067,.098),'trousers waist')] if tag in t.split()),(.045,.06,.09))
        mat.diffuse_color=(*rgb,1);me.materials.append(mat)
    for f,(_,_,ch) in zip(me.polygons,F):
        f.material_index=me.materials.find('prev'+charts[ch][0])
    for i,a in enumerate([0,90,180,-35]):
        camera(a,(0,0,.89),1.88,435,950);snap('draft'+str(i))
    for i,a in enumerate([0,42,90,135,180,-70]):
        camera(a,(0,0,1.633),.326,520,644);snap('study'+str(i))
if stage=='neckcheck':import neckcheck
elif stage=='inspecthead':import inspecthead
elif stage in ('detail','look','action','sheet','check','far','test','spacing'):
    if stage=='spacing':import spacing
    elif stage=='test':
        import motion
        motion.examine()
    else:exec(compile(open('studio.py').read(),'studio.py','exec'))
else:
    bpy.ops.import_scene.gltf(filepath=os.path.abspath("refs/cv-moves.glb"),bone_heuristic='BLENDER')
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    for o in list(sc.objects):
        if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
    rig.data.pose_position='REST'
    head(torso())
    if 'tailor' in globals():tailor()
    import fit;fit.fit();stats()
    me=bpy.data.meshes.new('body');me.from_pydata(np.array(V)*.001,[],[f for f,u,ch in F]);me.update()
    body=bpy.data.objects.new('body',me);sc.collection.objects.link(body)
    for f in me.polygons:f.use_smooth=True
    for b in rig.data.bones:body.vertex_groups.new(name=b.name)
    for i,d in enumerate(W):
        for k,q in d.items():
            if q>0:body.vertex_groups[k].add([i],q,'REPLACE')
    body.parent=rig;body.modifiers.new('Skeleton','ARMATURE').object=rig
    if stage=='preview':preview()
    if stage in ('bake','quick','base'):
        import surface
        surface.build(body,'bake' if stage=='base' else stage,stage!='base')
