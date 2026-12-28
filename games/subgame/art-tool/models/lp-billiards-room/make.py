"""Build and audit the billiard hall. Run with node blender.mjs make.py.
Optional flags after -- include ref (reference only), detail, angles, check (magenta
backs) or quick (reuse the atlases and skip the sheet and release audit).
The host Python supplies Pillow and NumPy for texture and sheet preparation.
"""
import bpy,os,sys,subprocess,shutil
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root)
for folder in ('tmp','out'):os.makedirs(folder,exist_ok=True)
sys.path.insert(0,root)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def load(ref):
    reset()
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(ref))
    for m in bpy.data.materials:
        t=m.node_tree
        texture=next(n for n in t.nodes if n.type=='TEX_IMAGE')
        out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL')
        sh=t.nodes.new('ShaderNodeEmission')
        t.links.new(texture.outputs[0],sh.inputs[0])
        t.links.new(sh.outputs[0],out.inputs[0])
def render(filename,eye,look,lens=18,w=960,h=540):
    s=bpy.context.scene
    s.render.engine='CYCLES';s.cycles.samples=8 if w<=1300 else 12
    s.cycles.max_bounces=0;s.cycles.use_denoising=False
    s.view_settings.view_transform='Standard'
    if not s.camera:
        bpy.ops.object.camera_add()
        s.camera=bpy.context.object
    ca=s.camera
    ca.data.lens=lens;ca.data.clip_start=.01
    ca.location=eye
    ca.rotation_euler=(Vector(look)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    s.render.resolution_percentage=100
    s.render.resolution_x=w;s.render.resolution_y=h
    s.render.image_settings.file_format='PNG'
    s.render.filepath=os.path.abspath('tmp/'+filename+'.png')
    bpy.ops.render.render(write_still=True)
views=[((0,-3,.82),(0,2.4,.65),19),((0,2.84,.83),(0,-3,.65),20),((2,0,.75),(-4,0,.66),27),((-2,0,.74),(4,0,.68),27),((-3.65,-2.8,.97),(.68,1,.34),19),((3.6,2.68,.84),(-.65,-.86,.43),18)]
def survey(prefix):
    for i,v in enumerate(views):
        render(prefix+str(i),*v)
if 'ref' in args:
    load('refs/room.glb')
    survey('ref_')
python=shutil.which('python3') or '/opt/homebrew/bin/python3'
if 'ref' not in args:
    reset()
    if 'quick' not in args:subprocess.run([python,'paint.py'],check=True)
    import build
    build.hall()
    build.things()
    path=os.path.abspath('out/room.glb')
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_apply=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',export_image_format='AUTO',export_draco_mesh_compression_enable=False)
    load(path)
    survey('game')
    if 'quick' not in args or 'sheet' in args:
        for i,v in enumerate([((-3.78,-2.87,.84),(.73,1.04,.45),19.06),((3.7,2.42,.84),(-.98,-1.64,.5),19.4)]):
            render('plate'+str(i),*v,2720,1394)
        subprocess.run([python,'sheet.py'],check=True)
        subprocess.run([python,'verify.py'],check=True)
    if 'detail' in args:
        for i,v in enumerate([((.5,.23,.37),(3.85,.25,-.15),34),((-.75,-.58,.43),(.46,2.72,.36),25),((-.5,1,.61),(-4,-.48,.46),29),((.3,-.43,.47),(-1.33,-3,.77),28),((1,-1,.28),(3.85,-2.7,.08),32)]):
            render('dt'+str(i),*v,1260,760)
    if 'check' in args:
        for m in bpy.data.materials:
            tree=m.node_tree;e=next(n for n in tree.nodes if n.type=='EMISSION')
            mix=tree.nodes.new('ShaderNodeMixRGB')
            tree.links.new(tree.nodes.new('ShaderNodeNewGeometry').outputs['Backfacing'],mix.inputs[0])
            tree.links.new(e.inputs[0].links[0].from_socket,mix.inputs[1])
            mix.inputs[2].default_value=(1,0,1,1)
            tree.links.new(mix.outputs[0],e.inputs[0])
        survey('check')
        render('check6',(0,1,-.45),(.14,-2.8,2),18)
    if 'angles' in args:
        for i,(a,b) in enumerate([((3.94,2.89,1.34),(.8,2.94,1.063)),((3.34,-2.18,.66),(3.87,-.16,.04)),((-2.36,-1.7,1.65),(-2,-3.04,1.93)),((1,2.76,.76),(-.4,-.73,.02)),((-1.49,1.11,.52),(-1.4,3.15,1.1))]):render('ang'+str(i),a,b,23)
