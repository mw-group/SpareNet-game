"""From this folder run node blender.mjs make.py
Options after -- : preview, fast (use existing JPEG), or individual asset names.
"""
import bpy, os, sys,math
from pathlib import Path
from mathutils import Matrix,Vector
ROOT=Path(__file__).resolve().parent
os.chdir(ROOT)
sys.path.insert(0,str(ROOT))
import finishes, models
from models import Mesh,specs
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for folder in ['tmp','out']:Path(folder).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
atlas=bpy.data.images.load(str(ROOT/'tmp/station.jpg')) if 'fast' in args else finishes.bake()
def material(title,im=None,color=(1,1,1,1)):
    mat=bpy.data.materials.new(title); mat.use_nodes=True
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
flat=material('Print',atlas)
def game_material():
    mat=bpy.data.materials.new('Station')
    mat.use_nodes=True
    mat.use_backface_culling=True
    t=mat.node_tree.nodes.new('ShaderNodeTexImage')
    t.image=atlas
    shader=mat.node_tree.nodes.get('Principled BSDF')
    mat.node_tree.links.new(t.outputs[0],shader.inputs['Base Color'])
    shader.inputs['Roughness'].default_value=1
    return mat
game=game_material()
builders={'crate':'crate','crate-low':'crate','crate-steel':'case','barrel':'drum','barrel-three':'drumset'}
objects={};stats={}
for name in specs:
    fn=getattr(models,builders.get(name,name),None)
    if fn is None or (set(args)&set(specs) and name not in args):continue
    m=Mesh(name)
    fn(m)
    obj,stats[name]=m.build(game)
    if 'preview' not in args:
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        bpy.ops.export_scene.gltf(filepath=str(ROOT/'out'/(name+'.glb')),export_format='GLB',
             use_selection=True,export_normals=True,export_texcoords=True,export_image_format='AUTO',
             export_yup=True,export_animations=False,export_cameras=False,export_lights=False,
             export_morph=False,export_vertex_color='NONE',export_draco_mesh_compression_enable=False)
    obj.data.materials[0]=flat
    obj.hide_render=True
    objects[name]=obj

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
        printpage(f'tmp/review-{1+index//5}.png')
if 'detail' not in args:review()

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
    printpage('tmp/play.png')
    camera.type='ORTHO';cam.location=(0,-40,0);cam.rotation_euler=(math.pi/2,0,0)

def contact_sheet():
    page(1600,2460)
    scene.cycles.samples=12
    def ink(name,r,g,b):
        return material(name,color=tuple((i/255)**2.2 for i in (r,g,b))+(1,))
    title=ink('Warm white',232,231,222)
    faint=ink('Faded chalk',177,187,189)
    rule=ink('Joint',79,89,93)
    mark=ink('Safety',223,166,76)
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.039,.047,.054,1)
    def draw(data,finish,x,y,z):
        obj=bpy.data.objects.new('plate',data)
        scene.collection.objects.link(obj)
        obj.location=((x-width/2)/100,z,(height/2-y)/100)
        obj.rotation_euler=(math.pi/2,0,0)
        data.materials.append(finish)
        items.append(obj)
        return obj
    def label(message,x,y,sz,finish,right=False,spacing=1):
        data=bpy.data.curves.new('index','FONT')
        data.body=message;data.size=sz/100;data.align_y='CENTER'
        data.align_x='RIGHT' if right else 'LEFT'
        data.space_character=spacing
        draw(data,finish,x,y,-7)
    def line(x,y,w,h,finish):
        me=bpy.data.meshes.new('rule')
        me.from_pydata([(0,0,0),(w/100,0,0),(w/100,-h/100,0),(0,-h/100,0)],[],[(0,1,2,3)])
        draw(me,finish,x,y,6)
    label('Canyon research station',48,60,59,title)
    label('COVER    /    10 MODELS',1552,47,23,mark,True,1.14)
    label('Unlit views     •     Shared 1024 × 1024 atlas',1552,83,22,faint,True)
    line(48,122,1504,2,mark)
    line(800,156,1.5,2251,rule)
    ordered=['crate','crate-low','crate-steel','container','barrel','barrel-three','barrier','sandbags','pallets','gold']
    for i,name in enumerate(ordered):
        y=152+i//2*454
        x=49+(i%2)*779
        if i>=2:line(x,y-13,723,1.5,rule)
        label('%02d'%(i+1),x,y+27,27,mark)
        label(name,x+53,y+24,37,title)
        label(f'{stats[name][0]} tris',x+722,y+26,22,faint,True)
        a,e={'container':(49,17),'barrel':(27,29),'gold':(24,16),'sandbags':(27,22),'barrier':(24,19),
             'crate-low':(30,20),'pallets':(26,22),'crate-steel':(30,25)}.get(name,(32,24))
        show(name,x+200,y+233,398,322,a,e)
        show(name,x+578,y+232,287,247,198 if name!='barrel' else 220,11 if name not in ['pallets','barrel-three'] else 27)
    line(48,2412,1504,2,rule)
    printpage('out/sheet.png')

if len(objects)==10 and 'detail' not in args:
    gameplay()
    contact_sheet()

def checks():
    from verify import audit
    import struct
    lines=['# Canyon research station','',
           'All ten models embed the same 1024 × 1024 JPEG. The Station material uses only Base Color. Repeated faces share UVs, with eight pixels between atlas regions.','',
           '| Model | Triangles | Limit | Shells | Width × depth × height (m) |',
           '| --- | ---: | ---: | ---: | --- |']
    hashes=set()
    for name,limits in specs.items():
        result,n,count,size=audit(ROOT/'out'/(name+'.glb'),limits)
        hashes.add(result)
        assert (n,count,0,0)==stats[name],(name,n,count,stats[name])
        dims=' × '.join('%.3f'%x for x in size)
        lines.append(f'| {name} | {n} | {limits[-1]} | {count} | {dims} |')
    assert len(hashes)==1
    print('Shared JPEG SHA256',next(iter(hashes)))
    assert tuple(atlas.size)==(1024,1024)
    assert struct.unpack_from('>I',(ROOT/'out/sheet.png').read_bytes(),16)[0]==1600
    lines+=['','The three drums use a square 1.30 m pallet. Shell counts treat UV splits as shared edges. The cage and tray form one shell, with four wheels, three bags and one stepped stack of bullion.',
            '','## Close-up limits','',
            'The repeated grain and canvas folds are visible up close. Some of the money bags, sandbag ends, fork openings, trim and undersides fall below 5 px/cm. The chest ribs and most of the container corrugations rely on painted depth at grazing angles.',
            '','Rebuild from the project folder with `node blender.mjs make.py`. The script bakes the atlas from the included source plates, exports the models and renders the sheet.']
    (ROOT/'out/notes.md').write_text('\n'.join(lines)+'\n')
if len(objects)==10 and 'preview' not in args:checks()

# An optional point-blank review. Only review renders are created in this step.
def detail():
    camera.type='PERSP'
    camera.lens=24
    for name,where,target in [
        ('crate-steel',(.48,-1.08,1.142),(.56,-.43,.78)),
        ('barrel',(.32,-.71,1.19),(.02,-.07,.67)),
        ('crate-low',(-.56,-1.08,1.145),(-.41,-.45,.78)),
        ('sandbags',(-.54,-.94,1.172),(-.37,-.23,.757)),
        ('gold',(-.1,-1.061,1.089),(.03,-.34,.86))]:
        page(880,520)
        cam.location=where
        cam.rotation_euler=(Vector(target)-Vector(where)).to_track_quat('-Z','Y').to_euler()
        o=objects[name];o.hide_render=False
        printpage(f'tmp/near-{name}.png')
        o.hide_render=True
if 'detail' in args and len(objects)==10:detail()
