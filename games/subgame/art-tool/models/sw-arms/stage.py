import bpy,math,numpy as np,os
from pathlib import Path
from mathutils import Matrix
from pose import ready,read_glb

def material(path):
    key=Path(path).stem
    if key in bpy.data.materials:return bpy.data.materials[key]
    m=bpy.data.materials.new(key)
    m.use_nodes=True
    tree=m.node_tree
    tree.nodes.clear()
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    sh=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(sh.outputs[0],out.inputs['Surface'])
    pic=tree.nodes.new('ShaderNodeTexImage')
    pic.image=bpy.data.images.load(os.path.abspath(path),check_existing=True)
    pic.interpolation='Linear'
    tree.links.new(pic.outputs[0],sh.inputs['Color'])
    return m
def make_object(name,v,t,tri,mat):
    m=bpy.data.meshes.new(name)
    m.from_pydata(v,[],tri)
    m.update()
    data=m.uv_layers.new()
    data.data.foreach_set('uv',(t[tri.ravel()]*[1,-1]+[0,1]).astype('f').ravel())
    m.materials.append(mat)
    return m
def from_glb(path,mat):
    g,r,_=read_glb(path)
    pr=g['meshes'][0]['primitives'][0]
    return make_object(Path(path).stem,r(pr['attributes']['POSITION']),r(pr['attributes']['TEXCOORD_0']),r(pr['indices']).reshape(-1,3),mat)
def mat3(yaw,pitch=0,roll=0):
    def sc(d):
        return math.sin(math.radians(d)),math.cos(math.radians(d))
    s,c=sc(yaw); v,u=sc(pitch); w,t=sc(roll)
    return np.array([[t,-w,0],[w,t,0],[0,0,1]])@np.array([[1,0,0],[0,u,-v],[0,v,u]])@np.array([[c,0,-s],[0,1,0],[s,0,c]])
def tf(r):
    a=np.eye(4);a[:3,:3]=r
    return a
def stage(W,H,samples=4):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.device='CPU'
    sc.cycles.samples=samples
    sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False
    sc.cycles.use_adaptive_sampling=False
    sc.cycles.pixel_filter_type='BOX'
    sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.dither_intensity=0
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=False
    sc.world=bpy.data.worlds.new('Blank')
    sc.world.color=(.19,.18,.17)
    camera=bpy.data.cameras.new('Elevations')
    camera.type='ORTHO'
    camera.ortho_scale=max(W,H)/1000
    camera.clip_end=50
    co=bpy.data.objects.new('Camera',camera)
    bpy.context.collection.objects.link(co)
    co.location=(W/2000,-H/2000,10)
    sc.camera=co

def add(mesh,x,y,size,rot=0,pitch=0,roll=0,pivot=(0,0,0),pre=None,layer=0):
    o=bpy.data.objects.new('Proof',mesh)
    bpy.context.collection.objects.link(o)
    a=tf(mat3(rot,pitch,roll)*size/1000)
    a[:3,3]=np.array([x,-y,layer])/1000-a[:3,:3]@pivot
    if pre is not None: a=a@pre
    o.matrix_world=Matrix(a.tolist())
    return o
def ink_material(color):
    name='ink'+str(color)
    if not name in bpy.data.materials:
        m=bpy.data.materials.new(name);m.use_nodes=True
        sh=m.node_tree.nodes.new('ShaderNodeEmission')
        m.node_tree.links.new(sh.outputs[0],m.node_tree.nodes.get('Material Output').inputs['Surface'])
        sh.inputs[0].default_value=tuple(v/(255*12.92) if v<11 else ((v/255+.055)/1.055)**2.4 for v in color)+(1,)
    return bpy.data.materials[name]

def box(x,y,w,h,color,layer=-4000):
    m=bpy.data.meshes.new('paper')
    m.from_pydata([(0,0,0),(0,-h,0),(w,-h,0),(w,0,0)],[],[(0,1,2,3)])
    m.materials.append(ink_material(color))
    return add(m,x,y,1,layer=layer)
def write(path):
    bpy.context.scene.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
    for ob in list(bpy.context.scene.objects): bpy.data.objects.remove(ob,do_unlink=True)
def fixtures():
    ink=material('tmp/ink.jpg')
    ma=from_glb('out/sw-maul.glb',ink)
    po=from_glb('out/sw-pole.glb',ink)
    Path('tmp/ref.jpg').write_bytes(read_glb('refs/sw-sword.glb')[2])
    sw=from_glb('refs/sw-sword.glb',material('tmp/ref.jpg'))
    parts,grip,jpeg=ready()
    Path('tmp/ready.jpg').write_bytes(jpeg)
    he=[make_object('Hero',*a,material('tmp/ready.jpg')) for a in parts]
    hold=grip@tf(mat3(90))
    return ma,po,sw,he,hold

def proof():
    # Optional large contact sheets in tmp/ for checking texture joins.
    ma,po,sw,he,hold=fixtures()
    stage(2040,1300,8)
    for j,r in enumerate([0,52,90,180,-90,-37]):
        x=170+j*340
        bg=[(0,0,0),(127,125,120),(225,221,213)][j%3]
        box(j*340,0,340,1300,bg)
        tilt=[0,15,0,0,0,-24][j]
        add(ma,x-64,744,420,r,tilt)
        add(po,x+97,744,420,r,tilt)
        yaw=[-38,-58,-82,120,-128,-105][j]
        for m in he: add(m,x+(-60 if j!=3 else 98),1250,114,yaw,6)
        add([ma,po][j%2],x+(-60 if j!=3 else 98),1250,114,yaw,6,pre=hold)
    write('tmp/proof.png')
    stage(1820,1260,8)
    box(0,0,1820,650,(114,110,106),-3500)
    box(0,650,1820,610,(156,152,148),-1600)
    for i,r in enumerate([0,48,180,-37]):
        x=295+(i%2)*590
        y=250+(i//2)*650
        if i<2:
            add(ma,x,y,1140,r,[0,37][i],pivot=(0,1.33,0),layer=-2400)
        else:
            add(ma,x,y,1100,r,[0,-31][i-2],pivot=(0,1.33,0))
    for i,r in enumerate([0,146]):
        add(po,1336+i*310,325,974,r,7,pivot=(0,1.40,0),layer=-2400)
        add(po,1415+i*246,948,1350,r,-7,180,pivot=(0,-.43,0))
    write('tmp/heads.png')

def label(message,x,y,px,color,align='LEFT',tracking=1.12):
    font=bpy.data.curves.new('Lettering','FONT')
    font.body=message
    font.align_x=align
    font.align_y='CENTER'
    font.size=px/.72
    font.space_character=tracking
    font.resolution_u=8
    font.materials.append(ink_material(color))
    add(font,x,y,1,layer=4000)
def sheet(samples=16):
    ma,po,sw,he,hold=fixtures()
    w,h=1600,2160
    stage(w,h,samples)
    soot=(35,34,32); paper=(235,231,222); quiet=(184,179,168)
    bg=[(0,0,0),(128,125,121),paper]
    # Close views occupy the back plane so that the comparison strip masks
    # the cropped handles. The comparison and pose passes have no scenery.
    box(0,0,w,641,(182,177,169),-6900)
    add(ma,409,324,987,23,-10,-25,pivot=(0,1.29,0),layer=-5400)
    add(po,1145,339,1220,32,-5,-61,pivot=(0,1.35,0),layer=-5400)
    add(po,776,256,1100,4,0,-61,pivot=(0,-.54,0),layer=-5400)
    box(0,0,w,71,soot,2000)
    label('THE WEIGHING GATE',36,36,30,paper,tracking=1.08)
    label('SW-MAUL    /    SW-POLE',1560,37,15,paper,'RIGHT',1.23)
    box(0,614,w,48,soot,3000)
    label('01    WEIGHT MAUL',35,638,16,paper)
    label('1.77 M',666,638,14,quiet,'RIGHT')
    label('02    STEELYARD BEAM',794,638,16,paper)
    label('2.30 M',1563,638,14,quiet,'RIGHT')
    for k,left in enumerate([0,533,1067]):
        box(left,662,534 if k==1 else 533,h-662,bg[k],-3400)
        scale=285
        baseline=1185
        add(ma,left+82,baseline,scale)
        add(ma,left+220,baseline,scale,149,4)
        add(sw,left+294,baseline,scale)
        add(po,left+370,baseline,scale)
        add(po,left+465,baseline,scale,-152,3)
        ink=paper if k!=2 else soot
        for x,text in [(151,'sw-maul'),(294,'sw-sword'),(417,'sw-pole')]:
            label(text,left+x,1402,15,ink,'CENTER',1.072)
    box(0,1438,w,49,soot,2600)
    label('READY',36,1462,16,paper)
    label('RIGHT HAND    /    5 M',1560,1462,14,paper,'RIGHT',1.16)
    for k,left in enumerate([0,533,1067]):
        for j,arm in enumerate([ma,po]):
            yaw,tilt=[(-54,6),(-81,9),(-126,11)][k]
            px=left+[196,164,182][k]-18*j
            py=1799+j*328
            # At 5 m this matches a 720-line viewport with a 47.15 degree vertical FOV.
            siz=165
            for m in he:add(m,px,py,siz,yaw,tilt)
            add(arm,px,py,siz,yaw,tilt,pre=hold)
    write('out/sheet.png')
