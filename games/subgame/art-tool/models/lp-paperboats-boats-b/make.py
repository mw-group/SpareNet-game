"""Usage: node blender.mjs make.py
Optional passes after -- are ref, clay, paint, build, study, angles, distant,
persp, test, sheet and verify. Render passes read the exported GLBs.
"""
import sys, os, bpy, math, numpy as np
from mathutils import Vector, Matrix
from pathlib import Path
root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0,str(root))
for directory in ('out','tmp'):
    (root/directory).mkdir(exist_ok=True)
args = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if args and args[0]=='--': args.pop(0)
names=['boat%d-%d'%(h,w) for h in [2,3] for w in range(3)]
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def emit(mat,source):
    n=mat.node_tree.nodes
    output=n.new('ShaderNodeOutputMaterial')
    em=n.new('ShaderNodeEmission')
    mat.node_tree.links.new(source,em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],output.inputs[0])
    output.is_active_output=True
def load(name,ref=False):
    bpy.ops.import_scene.gltf(filepath=str(root/('refs' if ref else 'out')/(name+'.glb')))
    ob=bpy.context.selected_objects[0]
    m=ob.active_material
    if ref:
        src=m.node_tree.nodes.new('ShaderNodeVertexColor')
        src.layer_name=ob.data.color_attributes[0].name
    else:
        src=next(v for v in m.node_tree.nodes if v.type=='TEX_IMAGE')
    emit(m,src.outputs['Color'])
    ob.hide_render=True
    return ob
def layout(ob,x,y,angle,lift,sz=1.,center=True,roll=0):
    # screen pixels with the top left as origin, boresight down -Z
    inst=ob.copy()
    bpy.context.collection.objects.link(inst)
    inst.hide_render=False
    r=Matrix.Rotation(math.radians(roll),4,'Z')@Matrix.Rotation(math.radians(lift-90),4,'X')@Matrix.Rotation(math.radians(-angle),4,'Z')
    inst.matrix_world=Matrix.Translation((x,-y,0))@Matrix.Scale(sz,4)@r
    coords=np.array([inst.matrix_world@v.co for v in inst.data.vertices])
    lo,hi=coords.min(0),coords.max(0)
    if center:
        inst.location+=Vector((x,-y,0))-Vector((hi+lo)/2)
    return hi-lo
def render(path,W,H,bg=(.91,.92,.91),samples=3):
    sc=bpy.context.scene
    c=bpy.data.cameras.new("Ortho")
    cam=bpy.data.objects.new("Ortho",c)
    sc.collection.objects.link(cam)
    sc.camera=cam
    c.type='ORTHO'
    c.ortho_scale=max(W,H)
    c.clip_end=10000.
    cam.location=(W/2,-H/2,2000)
    sc.world=bpy.data.worlds.new("Sky")
    sc.world.color=[((v+.055)/1.055)**2.4 for v in bg]
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(*sc.world.color,1.)
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.cycles.device='CPU'
    sc.render.resolution_x=W
    sc.render.resolution_y=H
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.filepath=str(root/path)
    sc.view_settings.view_transform='Standard'
    sc.render.dither_intensity=0
    bpy.ops.render.render(write_still=True)
def references():
    clear()
    for i,name in enumerate(names):
        ob=load(name,True)
        for x,a,e in [(155,0,12),(515,90,6),(975,142,30),(1330,180,45)]:
            layout(ob,x,173+i*342,a,e,148)
    render('tmp/reference.png',1490,2052)
if __name__=='__main__':
    if 'ref' in args or not args: references()

def limits(name):
    import json,struct
    with open('refs/'+name+'.glb','rb') as f:
        b=f.read()
    g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
    a=g['accessors'][0]
    return np.array([a['min'][0],-a['max'][2],a['min'][1]]),np.array([a['max'][0],-a['min'][2],a['max'][1]])
def clay():
    from boat import Skiff
    clear()
    for w in [0,1,2]:
        obj=Skiff(2,w).make(*limits(names[w]))
        me=obj.data
        col=me.color_attributes.new(name='paint',type='FLOAT_COLOR',domain='CORNER')
        for p in me.polygons:
            d=np.dot(p.normal,Vector((-.37,.49,.78)))*.33+.46
            for n in p.loop_indices:
                col.data[n].color=(d,d*.87,d*.61,1)
        m=bpy.data.materials.new('clay')
        m.use_nodes=True
        src=m.node_tree.nodes.new('ShaderNodeVertexColor')
        src.layer_name='paint'
        emit(m,src.outputs[0]);me.materials.append(m)
        obj.hide_render=True
        for x,a,e in [(340,-90,9),(958,130,29),(1440,184,44)]:
            layout(obj,x,244+490*w,a,e,220)
    render('tmp/clay.png',1630,1470)
if __name__=='__main__' and 'clay' in args: clay()

def build():
    from boat import Skiff
    for i,name in enumerate(names):
        clear()
        ob=Skiff(i//3+2,i%3).make(*limits(name))
        mat=bpy.data.materials.new("solid")
        mat.use_nodes=True
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Roughness'].default_value=.75
        tex=mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image=bpy.data.images.load(str(root/'tmp/paper.jpg'))
        mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
        ob.data.materials.append(mat)
        ob.select_set(True)
        bpy.context.view_layer.objects.active=ob
        bpy.ops.export_scene.gltf(filepath=str(root/'out'/(name+'.glb')),export_format='GLB',use_selection=True,export_yup=True,
            export_normals=True,export_image_format='AUTO',export_apply=True,export_animations=False,export_cameras=False,export_lights=False)
def study():
    clear()
    for i,name in enumerate(names):
        ob=load(name)
        for x,a,e,s in [(337,85,9,214),(969,-129,26,216),(1450,171,38,182)]:
            layout(ob,x,227+455*i,a,e,s)
    render('tmp/study.png',1610,2730,samples=5)
if __name__=='__main__' and 'ref' not in args and 'clay' not in args:
    if not args or 'paint' in args:
        clear()
        from paint import atlas
        atlas(2 if args else 3)
    if not args or 'build' in args: build()
    if not args or 'study' in args: study()

def angles(boat,output):
    clear()
    ob=load(boat)
    for i,(a,e) in enumerate([(0,14),(180,17),(-90,6),(90,12),(-45,17),(45,16),(-149,28),(149,28)]):
        layout(ob,367+734*(i%2),255+i//2*526,a,e,240)
    render('tmp/'+output+'.png',1468,2104,samples=6)
def distant():
    clear()
    for i,name in enumerate(names):
        ob=load(name)
        for x,ang,r in [(182,180,4),(530,159,5),(885,-162,6),(1177,180,10),(1370,153,20)]:
            layout(ob,x,205+410*i,ang,27,705/r)
    render('tmp/fleet.png',1460,2460,samples=4)
if 'angles' in args or not args:
    angles('boat3-0','crisp')
    angles('boat2-2','soggy')
if 'distant' in args: distant()
if 'test' in args:
    from check import inspect
    inspect(names,False)

def inkmat(hexstr):
    if hexstr in bpy.data.materials:return bpy.data.materials.get(hexstr)
    mat=bpy.data.materials.new(hexstr)
    mat.use_nodes=True
    rgb=mat.node_tree.nodes.new('ShaderNodeRGB')
    rgb.outputs[0].default_value=(*[((int(hexstr[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4)],1.)
    emit(mat,rgb.outputs[0])
    return mat
def mark(coords,color,z=-800):
    m=bpy.data.meshes.new('Ink')
    m.from_pydata([(x,-y,z) for x,y in coords],[],[list(reversed(range(len(coords))))])
    m.materials.append(inkmat(color))
    bpy.context.collection.objects.link(bpy.data.objects.new('Mark',m))
def line(x,y,w,h,color,z=-800):
    mark([(x,y),(x+w,y),(x+w,y+h),(x,y+h)],color,z)
def words(s,x,y,color,size,spacing=1.,align='LEFT'):
    curve=bpy.data.curves.new('Label','FONT')
    curve.body=s;curve.size=size;curve.space_character=spacing
    curve.align_x=align
    curve.align_y='CENTER'
    ob=bpy.data.objects.new(s,curve)
    bpy.context.collection.objects.link(ob)
    ob.location=(x,-y,500)
    curve.materials.append(inkmat(color))
def sheet(samples):
    clear()
    W=1600
    step=477
    H=step*3+93
    line(0,0,W,H,'faf6ec',-970)
    for row,col in enumerate(['f9f5eb','edf3eb','dcecea']):
        line(0,93+row*step,W,step+1,col,-950)
    mark([(61,46),(87,25),(97,46)],'ffb95b')
    mark([(87,25),(97,46),(80,46)],'fa7142',-780)
    mark([(48,46),(119,46),(105,63),(62,63)],'cf4432')
    words('PAPERBOATS',140,46,'232e49',27,1.32)
    words('POND RACERS    /    02   +   03',1552,46,'526f73',22,1.28,'RIGHT')
    for i,name in enumerate(names):
        row=i%3
        col=i//3
        x=col*800
        y=93+row*step
        ob=load(name)
        sz=191
        layout(ob,x+288,y+219,-78,8,sz)
        layout(ob,x+666,y+223,149,31,137)
        words(name,x+288,y+440,'202d49',27,1.05,'CENTER')
    for i in range(3):
        y=93+i*step
        line(44,y,1512,1.35,'d8d8cc')
    render('out/sheet.png',W,H,samples=samples)

def perspective():
    # 50 degree horizontal field of view. Each boat gets an independent
    # camera, with distance measured to the centre of its box.
    clear()
    sc=bpy.context.scene
    c=bpy.data.cameras.new('Lens')
    cam=bpy.data.objects.new('Lens',c)
    sc.collection.objects.link(cam);sc.camera=cam
    c.type='PERSP'
    c.sensor_fit='HORIZONTAL'
    c.angle=math.radians(50)
    sc.world=bpy.data.worlds.new('Mist')
    sc.world.use_nodes=True
    sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.54,.77,.8,1)
    sc.render.engine='CYCLES'
    sc.cycles.samples=5
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.render.resolution_x=800
    sc.render.resolution_y=530
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard'
    board=np.zeros((1590,1450,4),'f')
    for i,name in enumerate(['boat2-0','boat3-1','boat2-2']):
        ob=load(name);ob.hide_render=False
        cen=Vector((0,0,ob.dimensions.z*.5))
        for d,az,left,half in [(4,177,0,290),(10,151,580,240),(20,184,1060,195)]:
            theta,phi=math.radians(az),math.radians(29)
            cam.location=cen+Vector((math.sin(theta)*math.cos(phi),-math.cos(theta)*math.cos(phi),math.sin(phi)))*d
            cam.rotation_euler=(cen-cam.location).to_track_quat('-Z','Y').to_euler()
            sc.render.filepath=str(root/'tmp/lens.png')
            bpy.ops.render.render(write_still=True)
            img=bpy.data.images.load(sc.render.filepath,check_existing=False)
            rgb=np.empty(530*800*4,'f')
            img.pixels.foreach_get(rgb)
            board[(2-i)*530:(3-i)*530,left:left+half*2]=rgb.reshape((530,800,4))[:,400-half:400+half]
            bpy.data.images.remove(img)
        ob.hide_render=True
    result=bpy.data.images.new('View',width=1450,height=1590)
    result.pixels.foreach_set(board.ravel())
    result.filepath_raw=str(root/'tmp/race.png')
    result.file_format='PNG'
    result.save()
if 'persp' in args or not args: perspective()
if 'sheet' in args or not args: sheet(8 if args else 36)
if 'verify' in args or not args:
    from check import inspect
    inspect(names)
