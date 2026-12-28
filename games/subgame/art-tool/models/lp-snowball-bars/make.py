import bpy,sys,os,math
from pathlib import Path
from mathutils import Matrix
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
for directory in ['out','tmp']:(ROOT/directory).mkdir(exist_ok=True)
sys.path.insert(0,str(ROOT))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
names=['crate','crateGo','fence','fenceGo','ice','iceGo','wall','arch']
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def show(folder,file,views,items,w=1600,h=1280,scale=.89,samples=3):
    clear()
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    bpy.ops.object.camera_add(location=(0,0,50))
    cam=bpy.context.object
    scene.camera=cam
    cam.data.type='ORTHO'
    cam.data.ortho_scale=max(w,h)/100
    for i,name in enumerate(items):
        bpy.ops.import_scene.gltf(filepath=str(ROOT/folder/(name+'.glb')))
        objs=list(bpy.context.selected_objects)
        for o in objs:
            m=o.active_material
            nt=m.node_tree
            node=nt.nodes.new('ShaderNodeEmission')
            tn=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
            if not tn:
                tn=nt.nodes.new('ShaderNodeVertexColor')
                tn.layer_name=o.data.color_attributes[0].name
            nt.links.new(tn.outputs[0],node.inputs[0])
            nt.links.new(node.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
        for j,(az,el) in enumerate(views):
            if file=='tmp/turns.png':
                az,el={'crate':[(160,13),(-34,20)],'fence':[(165,10),(-30,17)],'ice':[(166,11),(-30,18)],'wall':[(157,16),(-34,24)],'arch':[(170,9),(-24,17)]}[name.removesuffix('Go')][j]
            a=math.radians(az+(90 if name=='wall' else 0))
            r=Matrix.Rotation(math.radians(el-90),4,'X')@Matrix.Rotation(-a,4,'Z')
            vs=[r@v.co for o in objs for v in o.data.vertices]
            x,y,z=zip(*vs)
            cols=2 if len(items)>1 else 1
            rows=math.ceil(len(items)/cols)
            cw,ch=w/100/(cols*len(views)),h/100/rows
            x0=-w/200+cw*((i%cols)*len(views)+j+.5)
            y0=h/200-ch*(i//cols+.5)
            s=scale*min(cw/(max(x)-min(x)),ch/(max(y)-min(y)))
            mat=Matrix.Translation((x0-s*(min(x)+max(x))/2,y0-s*(min(y)+max(y))/2,0))@Matrix.Scale(s,4)@r
            for ob in objs:
                o=ob.copy()
                scene.collection.objects.link(o)
                o.matrix_world=mat
        for o in objs:bpy.data.objects.remove(o,do_unlink=True)
    scene.render.filepath=str(ROOT/file)
    bpy.ops.render.render(write_still=True)
if 'refs' in args:
    show('refs','tmp/ref.png',[(160,14),(-30,21)],names)
if 'refs' not in args:
    import model,subprocess
    subset=[n for n in names if n in args] or names
    if 'quick' not in args and 'views' not in args:
        subprocess.run(['python3','paint.py'],check=True)
    if 'views' not in args:
        for name in subset:
            clear()
            model.draw(name,ROOT/'tmp/Solstice.jpg',ROOT/'out')
    if len(subset)==1:show('out','tmp/test.png',[(158,15),(-30,24),(180,1)],subset,1650,530,samples=6)
    elif len(subset)<8 or 'quick' in args:show('out','tmp/test.png',[(158,13),(-32,22)],subset,1800,380*math.ceil(len(subset)/2),samples=5)
if 'inspect' in args:
    for i,angles in enumerate([[(180,0),(0,0)],[(90,5),(-90,5)],[(145,36),(-42,35)]]):
        show('out','tmp/study'+str(i)+'.png',angles,names,1920,1584,samples=8)

def approach():
    clear()
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=9
    scene.cycles.max_bounces=0
    scene.cycles.use_denoising=False
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=1280
    scene.render.resolution_y=800
    scene.render.resolution_percentage=100
    world=bpy.data.worlds.new('Winter sky')
    scene.world=world
    world.use_nodes=True
    world.node_tree.nodes.get('Background').inputs[0].default_value=(.536,.74,.914,1)
    bpy.ops.object.camera_add(location=(0,0,0))
    cam=bpy.context.object
    scene.camera=cam
    cam.data.angle=math.radians(69)
    cam.rotation_euler=(0,0,0)
    # Each row is at optical depth 5, 18, 23 or 40 m. The same unlit
    # camera is used across the field. Downward pitch 17 degrees.
    f=640/math.tan(cam.data.angle/2)
    for i,(name,u,v,D) in enumerate([('crate',450,568,5),('crateGo',830,568,5),
            ('fence',365,301,18),('iceGo',915,301,18),
            ('wall',144,328,23),('wall',1136,328,23),
            ('arch',640,114,40),('ice',216,98,40),('fenceGo',1064,98,40),('crate',370,111,40),('crateGo',907,111,40)]):
        bpy.ops.import_scene.gltf(filepath=str(ROOT/'out'/(name+'.glb')))
        objs=list(bpy.context.selected_objects)
        for o in objs:
            nt=o.active_material.node_tree
            node=nt.nodes.new('ShaderNodeEmission')
            tn=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
            nt.links.new(tn.outputs[0],node.inputs[0])
            nt.links.new(node.outputs[0],next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
        r=Matrix.Rotation(math.radians(-73),4,'X')@Matrix.Rotation(math.pi,4,'Z')
        z0=((max((r@w.co).y for o in objs for w in o.data.vertices)+min((r@w.co).y for o in objs for w in o.data.vertices))/2)
        for o in objs:
            o.matrix_world=Matrix.Translation(((u-640)*D/f,(400-v)*D/f-z0,-D))@r
    scene.render.filepath=str(ROOT/'tmp/approach.png')
    bpy.ops.render.render(write_still=True)

if 'approach' in args:approach()

if 'refs' not in args and subset==names and 'quick' not in args and ('views' not in args or 'sheet' in args):
    show('out','tmp/turns.png',[(160,13),(-34,20)],names,3200,2640,scale=.942,samples=12)
    subprocess.run(['python3','sheet.py'],check=True)
    subprocess.run(['python3','audit.py'],check=True)
