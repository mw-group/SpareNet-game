"""Build with node blender.mjs make.py. Pass -- ref for the identity study,
-- quick for iterative model-only previews, or -- preview sheet to render an existing export.
Presentation uses the existing Python 3 installation with Pillow and NumPy.
"""
import os, sys, bpy, math
from mathutils import Vector
from math import sin,cos,radians
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
os.makedirs("out",exist_ok=True)
os.makedirs("tmp",exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(path),bone_heuristic='BLENDER')
    for o in sc.objects:
        print(o.name,o.type,o.location,o.dimensions)
        if o.type=='ARMATURE':
            for b in o.data.bones:print(b.name,b.head_local[:],b.tail_local[:])
            print('tracks',[(t.name,[(s.name,s.action.name,s.frame_start,s.frame_end) for s in t.strips]) for t in o.animation_data.nla_tracks])
            o.animation_data.action=None
            o.data.pose_position='REST'
        if o.type=='MESH':print(o.data.attributes.keys())
    print([(a.name,a.frame_range[:]) for a in bpy.data.actions])
    return sc
def camera(sc):
    cam=bpy.data.objects.new('Cam',bpy.data.cameras.new('Cam'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.data.type='ORTHO'
    sc.render.engine='CYCLES'
    sc.cycles.samples=2
    sc.cycles.use_denoising=False
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
    sc.render.image_settings.color_mode='RGBA'
    sc.render.image_settings.file_format='PNG'
    sc.render.resolution_percentage=100
    return cam
def render(sc,file,az,el,span,w,h,center=(0,0,.89),distance=5):
    a,e=radians(az),radians(el)
    cam=sc.camera
    cam.data.ortho_scale=span
    cam.location=Vector(center)+Vector((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*distance
    cam.rotation_euler=(Vector(center)-cam.location).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
    bpy.ops.render.render(write_still=True)
def emission(sc):
    for m in bpy.data.materials:
        if not m.node_tree: continue
        n=m.node_tree.nodes
        links=m.node_tree.links
        p=next(k for k in n if k.type=='BSDF_PRINCIPLED')
        s=n.new('ShaderNodeEmission')
        links.new(p.inputs[0].links[0].from_socket,s.inputs[0])
        links.new(s.outputs[0],next(k for k in n if k.type=='OUTPUT_MATERIAL').inputs[0])
if 'ref' in args:
    sc=load('refs/kart-orizu.glb')
    camera(sc);emission(sc)
    for i,(a,e) in enumerate([(0,3),(90,2),(180,5),(-90,5),(-38,21),(145,22),(0,90),(0,-90)]):
        render(sc,'ref'+str(i),a,e,2.55,520,520)
else:
    if not args:args=['sheet','check']
    import build
    build.run()
    import report
    report.report()
    if 'sheet' in args:
        import subprocess,shutil
        py=shutil.which('python3')
        print("Typesetting sheet",py)
        subprocess.run([py,'presentation.py'],check=True)
