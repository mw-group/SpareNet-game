import sys,os,bpy
from math import radians
from mathutils import Vector,Matrix
base=os.path.dirname(os.path.abspath(__file__))
os.chdir(base)
sys.path.insert(0,base)
names='ice water pad bridge button buttonOn gate gateOpen crate posts'.split()
arg=[v for v in sys.argv[sys.argv.index('--')+1:] if v!='--'] if '--' in sys.argv else []
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
def render(folder,file,views,w,h,ncol,density=1,samples=4):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=samples
    sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    sc.render.filter_size=1.25
    sc.cycles.filter_width=1.2
    width=w*ncol;height=h*((len(names)*len(views)+ncol-1)//ncol)
    sc.render.resolution_x=int(width*density)
    sc.render.resolution_y=int(height*density)
    bpy.ops.object.camera_add(location=(0,-40,0),rotation=(radians(90),0,0))
    sc.camera=bpy.context.object
    sc.camera.data.type='ORTHO'
    sc.camera.data.ortho_scale=max(width,height)/300
    for k,n in enumerate(names):
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(folder+'/'+n+'.glb'))
        objs=[ob for ob in bpy.context.selected_objects if ob.type=='MESH']
        for ob in objs:
            m=ob.data.materials[0];t=m.node_tree
            source=next((a for a in t.nodes if a.type=='TEX_IMAGE'),None)
            if not source:
                source=t.nodes.new('ShaderNodeVertexColor')
                source.layer_name=ob.data.color_attributes[0].name
            e=t.nodes.new('ShaderNodeEmission')
            t.links.new(source.outputs[0],e.inputs[0])
            t.links.new(e.outputs[0],next(a for a in t.nodes if a.type=='OUTPUT_MATERIAL').inputs[0])
        for j,(az,el) in enumerate(views):
            i=k*len(views)+j
            rot=Matrix.Rotation(radians(el),4,'X') @ Matrix.Rotation(radians(-az),4,'Z')
            co=[rot @ v.co for ob in objs for v in ob.data.vertices]
            xmin,xmax=min(p.x for p in co),max(p.x for p in co)
            zmin,zmax=min(p.z for p in co),max(p.z for p in co)
            scale=min(w*.885/(xmax-xmin),h*.90/(zmax-zmin),w*1.03)/300
            x=((i%ncol+.5)*w-width/2)/300-(xmin+xmax)*scale/2
            z=(height/2-(i//ncol+.5)*h)/300-(zmin+zmax)*scale/2
            for ob in objs:
                obj=ob if j==0 else ob.copy()
                if j:sc.collection.objects.link(obj)
                obj.matrix_world=Matrix.Translation((x,0,z)) @ rot @ Matrix.Scale(scale,4)
    sc.render.filepath=os.path.abspath('tmp/'+file+'.png')
    bpy.ops.render.render(write_still=True)
if 'ref' in arg:
    render('refs','ref',[(26,44), (152,24)],330,240,4)
else:
    from model import build
    if "pick" in arg:names=arg[arg.index("pick")+1:]
    build(names)
    if "pick" not in arg:
        import verify
        verify.verify()
    render("out","review",[(28,48),(-143,26)],345,260,4)
    if "audit" in arg:
        render("out","facades",[(0,6),(90,7),(180,6),(-90,7)],322,155,4,samples=8)
        render("out","details",[(-32,34),(153,50)],595,462,4,samples=8)
    if 'pick' not in arg and 'check' not in arg:
        from sheet import present
        present()
