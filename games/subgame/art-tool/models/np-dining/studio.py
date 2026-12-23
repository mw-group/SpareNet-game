# Unlit orthographic contact proofs. The prop materials sample the JPEG directly.
from mathutils import Euler
def linear(rgb):
    return [((x/255+.055)/1.055)**2.4 for x in rgb]+[1]
def emission(name,col):
    m=bpy.data.materials.new(name);m.use_nodes=True
    tree=m.node_tree
    tree.nodes.clear()
    output=tree.nodes.new('ShaderNodeOutputMaterial')
    em=tree.nodes.new('ShaderNodeEmission')
    tree.links.new(em.outputs[0],output.inputs[0])
    if col:
        em.inputs[0].default_value=linear(col)
    else:
        im=tree.nodes.new('ShaderNodeTexImage')
        im.image=image;im.interpolation='Linear'
        tree.links.new(im.outputs[0],em.inputs[0])
    return m
unlit=emission('Grand Hotel',None)
for group in models.values():
    for ob in group:
        ob.data.materials.append(unlit);ob.hide_render=True
bpy.context.view_layer.update()
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=3
scene.cycles.use_denoising=False
scene.cycles.max_bounces=0
scene.world=bpy.data.worlds.new('Lobby')
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=linear((194,183,167))
camdata=bpy.data.cameras.new('Proof')
camdata.type='ORTHO';camdata.clip_end=500
cam=bpy.data.objects.new('Proof',camdata)
cam.location=(0,-120,0);cam.rotation_euler=(pi/2,0,0)
scene.collection.objects.link(cam);scene.camera=cam
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
stage=[]
def place(obj):
    stage.append(obj)
    scene.collection.objects.link(obj)
    return obj
def layout(w,h):
    global wid,ht
    wid=w;ht=h
    scene.render.resolution_x=w;scene.render.resolution_y=h
    camdata.ortho_scale=max(w,h)*.01
    for ob in stage:bpy.data.objects.remove(ob,do_unlink=True)
    stage.clear()
def draw(name):
    scene.render.filepath=str(ROOT/(name+'.png'))
    bpy.ops.render.render(write_still=True)
def instance(key,x,y,w,h,yaw,pitch,fixed=None,shadows=False):
    group=models[key]
    rotate=Matrix.Rotation(pitch*pi/180,4,'X')@Matrix.Rotation(yaw*pi/180,4,'Z')
    pts=np.array([rotate@(v.co+o.location) for o in group for v in o.data.vertices])
    u,v,d=pts.min(axis=0);U,V,H=pts.max(axis=0)
    s=fixed or min(w/(U-u),h/(H-d))
    a=Vector((x-wid/2-s*(U+u)/2,0,ht/2-y-s*(H+d)/2))*.01
    for o in group:
        obj=place(bpy.data.objects.new('angle',o.data))
        obj.matrix_world=Matrix.Translation(a)@rotate@Matrix.Scale(.01*s,4)@Matrix.Translation(o.location)
    if shadows and key!="setting":shadow(x,y+s*(H-d)*.483-.016*s*(V-v),s*(U-u)*.58,max(4,s*(V-v)*.06))
def proof(keys,label):
    layout(1800,300*len(keys))
    for i,key in enumerate(keys):
        for j,(yaw,pitch) in enumerate([(0,7),(90,8),(180,9),(-90,7),(34,23),(-144,31)]):
            if key=='setting':pitch+=30
            instance(key,136+j*270,149+300*i,251,275,yaw,pitch)
        instance(key,1712,150+300*i,155,155,25,17, fixed=75)
    draw('tmp/'+label)
if 'check' in args:
    keys=list(models)
    for idx in range(0,len(keys),5):proof(keys[idx:idx+5],'proof'+str(idx//5))
if 'piano' in args:
    layout(1600,800)
    instance('piano',410,400,780,760,69,18)
    instance('piano',1200,400,770,760,-13,26)
    draw('tmp/keys')
def ink_material(name,c):
    return emission(name,c)
def graph(data,mat,name='Art'):
    ob=place(bpy.data.objects.new(name,data));ob.data.materials.append(mat)
    return ob
def quad_s(x0,y0,x1,y1,level,mat):
    me=bpy.data.meshes.new('Card')
    verts=[((u-wid/2)/100,level,(ht/2-v)/100) for u,v in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
    me.from_pydata(verts,[],[[0,1,2,3]])
    return graph(me,mat)
def label(title,x,y,size,mat,space=1,align='CENTER'):
    data=bpy.data.curves.new('Captions','FONT')
    data.body=title;data.size=size/100;data.align_x=align;data.align_y='CENTER'
    data.space_character=space
    ob=graph(data,mat)
    ob.rotation_euler[0]=pi/2
    ob.location=((x-wid/2)/100,-10,(ht/2-y)/100)
def elliptical(name,c1,c2):
    mat=emission(name,c1)
    tree=mat.node_tree
    tc=tree.nodes.new('ShaderNodeTexCoord')
    m=tree.nodes.new('ShaderNodeVectorMath');m.operation='DISTANCE';m.inputs[1].default_value=(.5,.5,.5)
    tree.links.new(tc.outputs['Generated'],m.inputs[0])
    ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.interpolation='EASE'
    ramp.color_ramp.elements[0].color=linear(c1)
    ramp.color_ramp.elements[1].color=linear(c2);ramp.color_ramp.elements[1].position=.495
    tree.links.new(m.outputs['Value'],ramp.inputs[0])
    tree.links.new(ramp.outputs['Color'],tree.nodes.get('Emission').inputs[0])
    return mat
def shadow(x,y,w,h):
    quad_s(x-w,y-h*1.95,x+w,y+h*1.95,12,shade)
def blossom(x,y,r):
    for i in range(8):
        a=i*pi/4
        points=[(x+r*(u*cos(a)-v*sin(a)),y+r*(u*sin(a)+v*cos(a))) for u,v in [(.22,0),(.52,.148),(1,0),(.52,-.148)]]
        me=bpy.data.meshes.new('Petal')
        me.from_pydata([((u-wid/2)/100,-8,(ht/2-v)/100) for u,v in points],[],[[0,1,2,3]])
        graph(me,cream if i%2 else gold)
    quad_s(x-.109*r,y-.109*r,x+.109*r,y+.109*r,-8,gold)
def sheet():
    global gold,cream,shade
    bg=(54,68,68)
    layout(1600,3240)
    background=emission('Evergreen',bg)
    cream=ink_material('Vellum',(246,227,193));gold=ink_material('Leaf',(216,171,103))
    rule=ink_material('Thread',(91,103,98))
    shade=elliptical('Footing',(36,48,49),bg)
    quad_s(-5,-5,wid+5,ht+5,20,background)
    blossom(102,94,42)
    label('HOTEL  EDELWEISS',181,84,54,cream,1.18,'LEFT')
    label('DINING ROOM    /    LIFT    /    ENTRANCE',186,132,19,gold,1.3,'LEFT')
    label('1956',1527,85,41,cream,1.19,'RIGHT')
    label('WINTER SEASON',1527,129,18,gold,1.26,'RIGHT')
    quad_s(50,183,1550,185,5,gold)
    items=[('dine',24,18,-148,35),('setting',-16,49,157,37),
        ('diner',-27,12,145,16),('stool',17,12,-140,33),
        ('piano',29,14,-119,21),('side',-24,13,149,17),
        ('candle',19,11,-133,29),('easel',-20,8,139,14),
        ('linen',25,11,-126,13),('cart',-25,10,145,23),
        ('lift',-6,-7,128,15),('gate',17,6,-145,7),
        ('door2',-20,5,145,11),('entrance',18,6,-148,10)]
    for i,(name,ya,pa,yb,pb) in enumerate(items):
        cx=400+(i%2)*800
        cy=192+429*(i//2)
        if i%2==0:
            if i:quad_s(50,cy,1550,cy+1,5,rule)
            quad_s(799.5,cy+34,800.5,cy+395,5,rule)
        instance(name,cx-169,cy+189,389,311,ya,pa,shadows=True)
        instance(name,cx+194,cy+196,292,274,yb,pb,shadows=True)
        label('np-'+name,cx,cy+380,28,cream,1.06)
        quad_s(cx-193,cy+380,cx-111,cy+381,5,rule)
        quad_s(cx+111,cy+380,cx+193,cy+381,5,rule)
    quad_s(50,3196,1550,3198,5,gold)
    scene.cycles.samples=12
    draw('out/sheet')
if 'sheet' in args or not args:sheet()
