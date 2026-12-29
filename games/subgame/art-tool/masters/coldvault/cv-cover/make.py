"""From this folder run node blender.mjs make.py
Options after -- include preview, fast (reuse baked images), quick (skip high),
draft, detail, sheet, noprint and individual asset names. See README.md.
"""
import bpy, os, sys,math
from pathlib import Path
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
import finishes
args=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
for folder in ['hd','out']:Path(folder).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
import models,struct,json
from models import Mesh,specs
def material(title,im=None,color=(1,1,1,1)):
    mat=bpy.data.materials.new(title);mat.use_nodes=True
    nodes=mat.node_tree.nodes;links=mat.node_tree.links
    nodes.clear()
    out=nodes.new('ShaderNodeOutputMaterial')
    em=nodes.new('ShaderNodeEmission')
    links.new(em.outputs[0],out.inputs[0])
    if im:
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=im
        links.new(tex.outputs[0],em.inputs[0])
    else:em.inputs[0].default_value=color
    return mat

def game_material():
    mat=bpy.data.materials.new('Station');mat.use_nodes=True;mat.use_backface_culling=True
    nodes=mat.node_tree.nodes;link=mat.node_tree.links.new
    sh=nodes['Principled BSDF']
    textures=[]
    for im in images:
        t=nodes.new('ShaderNodeTexImage');t.image=im;textures.append(t.outputs[0])
    link(textures[0],sh.inputs['Base Color'])
    nm=nodes.new('ShaderNodeNormalMap')
    link(textures[1],nm.inputs['Color']);link(nm.outputs[0],sh.inputs['Normal'])
    sep=nodes.new('ShaderNodeSeparateColor')
    link(textures[2],sep.inputs[0]);link(sep.outputs[1],sh.inputs['Roughness']);link(sep.outputs[2],sh.inputs['Metallic'])
    return mat
game=bpy.data.materials.new('Sculpt')
def export(obj,name):
    dst=ROOT/'out'/(name+'.glb')
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True);bpy.context.view_layer.objects.active=obj
    bpy.ops.export_scene.gltf(filepath=str(dst),export_format='GLB',export_materials='NONE',
        use_selection=True,export_normals=True,export_tangents=True,export_texcoords=True,
        export_yup=True,export_animations=False,export_cameras=False,export_lights=False,
        export_morph=False,export_vertex_color='NONE',export_draco_mesh_compression_enable=False)
    # Append the three master JPEG streams without recompressing. One texture
    # reference for both AO and MR, one draw per object.
    raw=dst.read_bytes();n=struct.unpack_from('<I',raw,12)[0]
    gl=json.loads(raw[20:20+n]);data=bytearray(raw[n+28:])
    gl['images']=[];gl['textures']=[]
    for i,key in enumerate(finishes.names):
        jpg=(ROOT/'hd'/(key+'.jpg')).read_bytes()
        view={'buffer':0,'byteOffset':len(data),'byteLength':len(jpg)}
        gl['images'].append({'name':'Station_'+key,'bufferView':len(gl['bufferViews']),'mimeType':'image/jpeg'})
        gl['bufferViews'].append(view);gl['textures'].append({'source':i})
        data+=jpg;data+=bytes(-len(data)%4)
    gl['buffers'][0]['byteLength']=len(data)
    gl['materials']=[{'name':'Station','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicRoughnessTexture':{'index':2}},
        'normalTexture':{'index':1},'occlusionTexture':{'index':2}}]
    gl['meshes'][0]['primitives'][0]['material']=0
    js=json.dumps(gl,separators=(',',':')).encode();js+=b' '*(-len(js)%4)
    dst.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON')+js+struct.pack('<I4s',len(data),b'BIN\x00')+data)
objects={};stats={}
builders={'crate':'crate','crate-low':'crate','crate-steel':'case','barrel':'drum','barrel-three':'drumset'}
def construct(high):
    for name in specs:
        fn=getattr(models,builders.get(name,name),None)
        if fn is None or (args&set(specs) and name not in args):continue
        m=Mesh(name,high);fn(m)
        v=models.np.array(m.verts)
        v-=(v.max(0)+v.min(0))/2
        v*=models.np.array(specs[name][:3])/models.np.ptp(v,axis=0)
        v[:,2]+=specs[name][2]/2
        m.verts=list(v)
        obj,st=m.build(game)
        mesh=obj.data
        if high:
            obj.name=name+' • source'
            if name!='sandbags':
                be=obj.modifiers.new('Rolled edge','BEVEL');be.width=.003;be.segments=4;be.limit_method='ANGLE'
                be.angle_limit=.45
                be.harden_normals=True
            else:
                mod=obj.modifiers.new('Packed cloth','SUBSURF');mod.levels=2;mod.render_levels=2
            obj.location=(list(specs).index(name)*3.6,0,0)
            continue
        mesh.set_sharp_from_angle(angle=math.radians(54 if name not in ['barrel','barrel-three','sandbags'] else 66))
        for p in mesh.polygons:p.use_smooth=True
        if name not in ['sandbags','barrel','barrel-three']:
            mod=obj.modifiers.new('Surface normals','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=32
            bpy.context.view_layer.objects.active=obj
            bpy.ops.object.modifier_apply(modifier=mod.name)
        stats[name]=st
        objects[name]=obj
        if 'preview' not in args:export(obj,name)
        obj.data.materials[0]=flat;obj.hide_render=True
if 'quick' not in args:
    construct(True)
    if 'fast' not in args:
        import cavity
        finishes.bake(cavity.capture())
images=[bpy.data.images.load(str(ROOT/'hd'/(k+'.jpg'))) for k in finishes.names]
for im in images[1:]:im.colorspace_settings.name='Non-Color'

game=game_material()
flat=material('Print',images[0])
if 'quick' not in args:
    for ob in scene.objects:ob.data.materials[0]=game
    # Embed the same three master images for portable inspection of the high meshes.
    for im in images:im.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'hd/masters.blend'),compress=True)
    for ob in list(scene.objects):bpy.data.objects.remove(ob,do_unlink=True)
    for mesh in list(bpy.data.meshes):
        if mesh.users==0:bpy.data.meshes.remove(mesh)
construct(False)
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.cycles.filter_width=1.1
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGB'
world=bpy.data.worlds.new('Slate')
world.use_nodes=True
scene.world=world
world.node_tree.nodes['Background'].inputs['Color'].default_value=(.065,.074,.081,1)
camera=bpy.data.cameras.new('Print camera');cam=bpy.data.objects.new('Print camera',camera)
scene.collection.objects.link(cam)
scene.camera=cam;cam.location=(0,-40,0);cam.rotation_euler=(math.pi/2,0,0)
camera.type='ORTHO'
def page(w,h):
    global width,height,items
    items=[];width=w;height=h
    W=scene.render
    W.resolution_x=w;W.resolution_y=h
    camera.ortho_scale=max(w,h)/100
def show(name,x,y,w,h,az=30,el=21,scale=None):
    obj=objects[name]
    proj=Matrix.Rotation(math.radians(el),4,'X')@Matrix.Rotation(math.radians(az),4,'Z')
    v=[proj@p.co for p in obj.data.vertices]
    x0,x1=min(p.x for p in v),max(p.x for p in v)
    z0,z1=min(p.z for p in v),max(p.z for p in v)
    sz=scale or min(w/(x1-x0),h/(z1-z0))
    pos=Matrix.Translation(((x-width/2)/100,0,(height/2-y)/100))
    dup=bpy.data.objects.new('view',obj.data)
    scene.collection.objects.link(dup)
    dup.matrix_world=pos@Matrix.Scale(sz/100,4)@Matrix.Translation((-(x1+x0)/2,0,-(z1+z0)/2))@proj
    items.append(dup)
    return sz
def printpage(path):
    scene.render.filepath=str(ROOT/path)
    bpy.ops.render.render(write_still=True)
    for dup in items:bpy.data.objects.remove(dup,do_unlink=True)
def review():
    for index in range(0,len(objects),5):
        entries=list(objects)[index:index+5]
        page(1920,len(entries)*295)
        for i,name in enumerate(entries):
            for j,(az,el) in enumerate([(0,0),(90,0),(180,0),(270,0),(33,25),(213,22)]):
                show(name,160+j*320,147+i*295,302,269,az,el)
        printpage(f'hd/review-{1+index//5}.png')
if 'detail' not in args and 'sheet' not in args:review()

def gameplay():
    page(1740,860)
    camera.type='PERSP';camera.lens=25.5
    cam.location=(0,0,1.62);cam.rotation_euler=(math.radians(81),0,0)
    def stand(name,x,y,az):
        dup=bpy.data.objects.new('game',objects[name].data)
        scene.collection.objects.link(dup);items.append(dup)
        dup.location=(x,y,0)
        dup.rotation_euler.z=math.radians(az)
    for nm,x,y,a in [('barrel',-.91,1.96,-31),('gold',1.54,3.32,25),('crate-low',-.17,4.65,-16),
                     ('crate',-2.68,5.03,-46),('pallets',3.88,7.57,23),('barrel-three',-1.77,7.33,26),
                     ('barrier',1.64,8.27,-20),('sandbags',-4.53,9.4,-14),('crate-steel',.19,10,33),
                     ('container',-4.71,13.64,38),('container',5.89,18.2,228),
                     ('gold',-1.72,16,5),('container',1.32,36.3,-23),('barrel-three',-5,30,-22),('crate',-1.68,38,9)]:
        stand(nm,x,y,a)
    printpage('hd/play.png')
    camera.type='ORTHO';cam.location=(0,-40,0);cam.rotation_euler=(math.pi/2,0,0)

if len(objects)==10 and 'sheet' not in args:gameplay()
import gallery
gallery.setup(globals())
if 'detail' in args or ('quick' not in args and 'draft' not in args):gallery.closeups()
if 'noprint' not in args:
    if 'sheet' not in args:gallery.plates(12 if 'draft' in args else 40)
    if len(objects)==10:gallery.contact()
# Check the embedded streams after the exports finish.
if len(objects)==10 and 'preview' not in args and 'noprint' not in args:
    import verify
    verify.report(specs,stats)
