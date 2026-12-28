"""Rebuild from the supplied rig and the concept artwork with node blender.mjs make.py.
Optional -- ref, clay, report, action and detail modes exercise the art checks.
Blender handles geometry, deformation, AO, validation and rendering. The installed
Python, NumPy and Pillow handle supersampled texture projection and plate layout.
"""
import sys,os,math
import bpy,numpy as np
from mathutils import Vector
from math import sin,cos
sys.path.insert(0, os.getcwd())
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
ref=os.path.abspath('refs/greens2.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=ref, bone_heuristic='BLENDER')
arm=bpy.data.objects['greens2']
arm.data.pose_position='REST'
body=bpy.data.objects['body']
def render_setup():
    global cam
    bpy.ops.object.camera_add()
    cam=sc.camera=bpy.context.object
    cam.data.type='ORTHO'
    sc.render.engine='CYCLES'
    sc.cycles.samples=2
    sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
def emit(node=None):
    mat=body.data.materials[0]
    tree=mat.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    if node is None:
        node=tree.nodes.new('ShaderNodeVertexColor')
        node.layer_name=body.data.color_attributes[0].name
    tree.links.new(node.outputs[0],em.inputs[0])
    tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs[0])
def draw(name,deg,el,focus=(0,0,.78),width=430,height=650,span=1.8):
    a,e=map(math.radians,(deg,el))
    d=Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))
    cam.location=Vector(focus)+5*d
    cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=span*max(width/height,1)
    sc.render.resolution_percentage=100
    sc.render.resolution_x=width
    sc.render.resolution_y=height
    sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in args:
    render_setup()
    emit()
    for i,angle in enumerate([0,90,180,-90,40]):
        draw('ref'+str(i),angle,0 if i<4 else 22,width=590,height=730,span=2.12,focus=(0,0,.87))
else:
    from build import build
    mesh=build(body)
    if 'report' in args:
        from pose import inspect_joints,inspect_motion
        inspect_joints(body,arm)
        inspect_motion(body,arm)
    elif 'clay' in args:
        render_setup()
        sc.render.engine='BLENDER_WORKBENCH'
        sh=sc.display.shading
        sh.light='STUDIO'
        sh.color_type='SINGLE'
        sh.single_color=(.72,.49,.29)
        sh.show_cavity=True
        sh.cavity_type='BOTH'
        for i,a in enumerate([0,90,180,40,-125]):
            draw('clay'+str(i),a,0 if i<3 else 20,width=530,height=810,span=1.84,focus=(0,0,.85))
    else:
        from build import bake
        bake(mesh)
        from deliver import pack,compare
        pack(body,ref)
        compare(ref)
        nodes=body.data.materials[0].node_tree.nodes
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'))
        render_setup();emit(tex)
        sc.cycles.samples=5
        for i,a in enumerate([0,90,180,-90,44,-133]):
            draw('show'+str(i),a,0 if i<4 else 15,width=600,height=890,span=1.82,focus=(0,0,.85))
        for i,a in enumerate([0,58,90]):
            draw('face'+str(i),a,3,width=750,height=690,span=.717,focus=(0,-.03,1.394))
        if 'action' in args:
            from pose import inspect_motion
            inspect_motion(body,arm,draw)
        if 'detail' in args:
            from pose import pose
            for i,(n,f,d,e,h) in enumerate([('cheer',15,0,0,1.12),('cheer',2,55,2,1.12),('sprint',4,132,1,.67),('kick',5,-59,7,.64),('idle',11,32,39,.89)]):
                pose(arm,n,f)
                draw('detail'+str(i),d,e,focus=(0,0,h),width=820,height=630,span=1.08 if i<2 else 1.48)
        if 'paint' not in args or 'sheet' in args:
            # Render the shipped GLB, using the embedded texture as emission.
            from deliver import dest
            from pose import pose,posed
            import subprocess
            bpy.ops.wm.read_factory_settings(use_empty=True)
            sc=bpy.context.scene
            sc.render.fps=24
            bpy.ops.import_scene.gltf(filepath=str(dest.resolve()),bone_heuristic='BLENDER')
            arm=bpy.data.objects['greens2']
            arm.data.pose_position='REST'
            body=bpy.data.objects['body']
            tex=next(n for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
            assert tex.image.size[:]==(1024,1024)
            render_setup();emit(tex)
            sc.cycles.samples=6
            for i,a in enumerate([0,90,180,40]):
                draw('plate'+str(i),a,0 if i<3 else 5,focus=(0,0,.85),width=1024,height=1504,span=1.814)
            clips=[('run',12,-37,9),('pass',3,19,17),('kick',7,79,6),('slide',10,46,6),('sprint',4,-47,8),('cheer',15,-24,5)]
            for i,(n,f,a,e) in enumerate(clips):
                pose(arm,n,f)
                bound=np.array([v.co for v in posed(body).vertices])
                mid=(bound.max(0)+bound.min(0))*.5
                draw('move'+str(i),a,e,focus=mid,width=870,height=870,span=2.34)
            # A 26 degree vertical field covers these spans at pitch distance.
            for i,(a,n,distance) in enumerate([(27,'run',8),(-38,'sprint',15),(131,'kick',10),(0,'idle',15)]):
                span=2*distance*math.tan(math.radians(13))
                pose(arm,n,4)
                draw('field'+str(i),a,39,focus=(0,0,.84),width=245,height=350,span=span)
            subprocess.run(['/opt/homebrew/bin/python3','-B','sheet.py'],check=True)
