"""Run node blender.mjs make.py to build the GLB, proof sheet and notes.
Use -- check for geometry diagnostics or -- roundtrip for a clean GLB import and distance renders.
The four source paintings and the prompt log stay beside this file.
"""
import os,sys,bpy
sys.path.insert(0,os.getcwd())
sys.dont_write_bytecode=True
from cottage import *
from mathutils import Vector,Matrix
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0;scene.frame_end=180
os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
def material(name,im):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    nd=mat.node_tree.nodes
    img=nd.new('ShaderNodeTexImage');img.image=im
    mat.node_tree.links.new(img.outputs['Color'],nd.get('Principled BSDF').inputs['Base Color'])
    nd.active=img
    return mat
def camera():
    global cam
    cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Lens'))
    scene.collection.objects.link(cam)
    cam.data.type='ORTHO'
    scene.camera=cam
    scene.render.engine='BLENDER_WORKBENCH'
    scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE'
    scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_shadows=False
    scene.display.shading.show_cavity=False
    scene.display.render_aa='16'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.resolution_percentage=100
def render(path,ang=0,el=0,sz=840,width=8.4,aim=(0,0,3.18),persp=0):
    ang,el=np.radians([ang,el])
    offset=Vector((sin(ang)*cos(el),-cos(ang)*cos(el),sin(el)))
    cam.location=Vector(aim)+offset*(persp or 30)
    cam.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if persp else 'ORTHO'
    cam.data.ortho_scale=width
    if persp:cam.data.lens=36*persp/width
    scene.render.resolution_x=scene.render.resolution_y=sz
    scene.render.filepath=os.path.abspath('tmp/'+path+'.png')
    bpy.ops.render.render(write_still=True)
    # Project caster contact patches separately. Only the paper beneath the model receives them.
    from bpy_extras.object_utils import world_to_camera_view
    import json
    deps=bpy.context.evaluated_depsgraph_get()
    points=[]
    for ob in scene.objects:
        if ob.type!='MESH' or 'leg' not in ob.name or ob.hide_render:continue
        q=ob.evaluated_get(deps)
        for vert in q.data.vertices:
            p=q.matrix_world@vert.co
            if abs(p.z)>.005:continue
            a=world_to_camera_view(scene,cam,p)
            points.append([round(a.x*sz,2),round((1-a.y)*sz,2)])
    with open('tmp/'+path+'.json','w') as fh:json.dump(points,fh)
h=cabin();doorleaf();step();table(h);canopy()
if 'body' not in args:
    from household import *
    legs();arms();seating()
print('triangles',{k:m.tris() for k,m in Form.all.items()},sum(m.tris() for m in Form.all.values()))
im=Plate.bake()
mats=[material(name,im) for name in ('Indian ink','Lamp_shine')]
objects=[m.mesh(mats) for m in Form.all.values()]
clearance(objects)
for ob in objects:ob.hide_render=ob.name.startswith("stub")
if 'body' in args or 'look' in args:
    camera()
    for i,(angle,el) in enumerate([(0,0),(39,12),(90,0),(180,4),(-47,-7),(-90,0)]):render('look'+str(i),angle,el)
if 'check' in args:
    from checks import examine,pairs
    examine(objects);pairs(objects)
    from checks import ground
    from checks import impact
    impact()
    ground()
if not set(args).intersection(['check','look','body']):
    from conducting import *
    arm=bind(objects)
    if 'test' not in args:
        bake(arm);publish(arm,objects);finish_file()
    camera()
    def show(name,t=0,cuts=(),**kw):
        for ob in objects:
            ob.hide_render=(ob.name.startswith('stub') and ob.name[4:] not in cuts) or ob.name[3:] in cuts or (name=='fallen' and ob.name in ('hands','legsB','sill','legF1','legF2','legM1','legM2')) or (name=='inside' and ob.name in ('roof','hands'))
        controls(arm,pose(name,t))
        bpy.context.view_layer.update()
        render(name+str(t),**kw)

    from proofs import sheet
    sheet(show)
    import subprocess
    subprocess.run(['python3','sheet.py'],check=True)
    if 'test' not in args:subprocess.run(['python3','verify.py'],check=True)
    if 'roundtrip' in args:
        from proofs import roundtrip
        arm=roundtrip(render)
        scene=bpy.context.scene
        scene.view_settings.view_transform='Standard'
        camera()
        for act in bpy.data.actions:
            arm.animation_data.action=act
            scene.frame_set(18)
            render('import-'+act.name,ang=12,el=3,sz=580,width=8.4)
            if act.name.startswith('idle'):
                for distance in [5,20,60]:
                    # Measure from the door, 55 degree horizontal lens on the approach
                    run=distance+2.12
                    hyp=sqrt(run*run+1.4**2)
                    render('distance'+str(distance),ang=3,el=-math.degrees(math.atan2(1.4,run)),aim=(0,0,3.2),persp=hyp,width=1.13*hyp,sz=720)

    if 'test' not in args:
        with open('out/notes.md','w') as notes:
            notes.write('''# The Household

6,948 triangles across 14 meshes, including all four spare stumps. 33 connected shells before UV splits. The floor, walls, reveals and underside share one continuous shell. One embedded 1024 × 1024 JPEG serves both materials.

The footprint is 6 × 5 m. The bowed ridge rises to 5.2 m, with the pipe cap at 6.47 m. The sill is at 1.30 m.

The game should hide the four `stub` meshes until each replaces its matching leg. Keep `hands` visible during `count` for the six knocks. The collapse and other stress poses are demonstrations in the sheet. The only clips are `count`, `idle` and `walk`.

I would refine the cloth folds where the legs tuck into the belly. They pinch in deep compression. The window light and passing figure use opaque painted surfaces, so there is little view into the room through the curtains.
''')
