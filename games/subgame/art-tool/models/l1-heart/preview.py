import bpy,bmesh
from forms import *
from mathutils import Matrix,Vector
def grounded(data):
    m=bmesh.new()
    m.from_mesh(data)
    bmesh.ops.bisect_plane(m,geom=list(m.verts)+list(m.edges)+list(m.faces),plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True)
    clone=data.copy()
    m.to_mesh(clone)
    m.free()
    return clone
def srgb(c):
    c=np.array(c)/255
    return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def flat(name,verts,faces,mat):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    ob=bpy.data.objects.new(name,mesh)
    mesh.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob
def backdrop(w,h,mat):
    x=w/2;z=h/2
    ob=flat('Background',[(-x,w,-z),(x,w,-z),(x,w,z),(-x,w,z)],[[0,1,2,3]],mat)
    layer=ob.data.uv_layers.new()
    layer.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],dtype='f'))
    return ob
def book(w,h,models,ink,place,orient):
    def model(key,x,y,size,az,el,roll=0):
        R=orient(az,el,roll)
        for m in models[key]:
            a=grounded(m) if key.startswith('heart') else m
            offset=Vector([0,0,0])
            if key=='wing':offset=R@Vector((.23,.014,0))*size
            if key=='bird':offset=R@Vector((0,0,.035))*size
            place(a,ink,Vector((x-w/2,0,h/2-y))-offset,R,size)
    return model
def comparison(models,ink,place,orient,emission,render):
    w,h=1540,1060
    backdrop(w,h,emission(srgb([255,244,225])))
    draw=book(w,h,models,ink,place,orient)
    for i,(a,b) in enumerate([(1,5),(145,13),(271,5)]):
        for j,key in enumerate(['heart','heart-far']):
            draw(key,139+i*511+j*243,323,104,a,b)
            draw(key,139+i*511+j*243,427,15.6,a,b)
    draw('heart',385,1002,186,-9,7)
    draw('heart',1135,1002,186,196,6)
    render('tmp/compare.png',w,h,w)
def sheet(models,ink,place,orient,emission,render):
    w,h=1600,1272
    draw=book(w,h,models,ink,place,orient)
    # The ground in the character sheet is at game elevation. Buried geometry stays in the GLBs.
    views=[('heart',327,664,219,-5,6),('heart',925,654,214,158,14),
           ('heart-far',1397,329,98,4,5),('heart-far',1397,670,98,150,12)]
    for a in views:draw(*a)
    draw('bird',283,867,592,-86,4,-3)
    draw('bird',283,1073,610,112,21,1)
    draw('wing',1331,882,558,13,70,-6)
    draw('wing',1331,1094,553,187,-69,-1)
    r=orient(-48,14,-10)
    for part,rot in [('bird',r),('wing',r@Matrix.Rotation(-.87,3,'Y')),('wing',r@Matrix.Rotation(pi+.87,3,'Y'))]:
        place(models[part][0],ink,(0,0,h/2-1090),rot,699)
    # Soft contact under each grounded plant, with a warm paper ground
    y,x=np.mgrid[0:h,0:w].astype(np.float32)+.5
    y=h-y
    field=np.exp(-((x-780)/1180)**2-((y-439)/947)**2)
    bg=np.array([248,232,209],np.float32)+field[...,None]*np.array([8,16,23],np.float32)
    for _,cx,cy,f,az,el in views:
        u=(x-cx)/f
        v=(y-cy)/f
        s=sin(pi*el/180)
        shadow=.192*np.exp(-((u-.04)/1.12)**2-(v/(s+.08))**2)
        shadow+=.34*np.exp(-(u/.959)**4-((v-.043)/(.047+s*.96))**2)
        shadow+=.21*np.exp(-(u/1.18)**6-((v-.041)/(.041+s*.74))**2)
        bg-=shadow[...,None]*np.array([162,178,168],np.float32)
    bg+=np.random.default_rng(159).normal(0,.52,(h,w)).astype(np.float32)[...,None]
    paper=bpy.data.images.new('Ivory',width=w,height=h,alpha=False,float_buffer=True)
    paper.pixels.foreach_set(np.dstack((srgb(bg),np.ones((h,w)))).astype('f').ravel())
    backdrop(w,h,emission(paper))
    color=emission(srgb([94,44,68]))
    gold=emission(srgb([192,129,74]))
    faint=emission(srgb([211,172,126]))
    def label(title,cx,cy,extent,space):
        curve=bpy.data.curves.new('Legend',type='FONT')
        curve.body=title
        curve.size=29
        curve.align_x='CENTER'
        curve.align_y='CENTER'
        curve.space_character=1.19
        ob=place(curve,color,(cx-w/2,-600,h/2-cy))
        ob.rotation_euler.x=pi/2
        for direction in (-1,1):
            def polygon(points,material):
                p=[(cx-w/2+i*direction,-597,h/2-cy-j) for i,j in points]
                flat('rule',p,[list(range(len(p)))],material)
            polygon([(space,0),(space+5,4),(space+10,0),(space+5,-4)],gold)
            polygon([(space+16,-.88),(extent,0),(space+16,.88)],faint)
    label('heart',625,746,531,61)
    label('heart-far',1397,746,157,90)
    label('bird',282,1212,192,51)
    label('bird + wing',800,1212,228,104)
    label('wing',1331,1212,172,55)
    bpy.context.scene.cycles.samples=12
    render('out/sheet.png',w,h,w)
def proof(place,orient,emission,render):
    models={}
    texture=None
    for key in ('heart','heart-far','bird','wing'):
        bpy.ops.import_scene.gltf(filepath=str((__import__('pathlib').Path.cwd()/'out'/(key+'.glb'))))
        objects=list(bpy.context.selected_objects)
        models[key]=[]
        for ob in objects:
            assert ob.type=='MESH'
            mesh=ob.data
            assert np.allclose(np.array(ob.matrix_world),np.eye(4))
            if texture is None:
                texture=next(node.image for node in mesh.materials[0].node_tree.nodes if node.type=='TEX_IMAGE')
            mesh.materials.clear()
            models[key].append(mesh)
            bpy.data.objects.remove(ob,do_unlink=True)
    w,h=1520,990
    ink=emission(texture)
    backdrop(w,h,emission(srgb([253,243,224])))
    draw=book(w,h,models,ink,place,orient)
    # Perspective size at the centre of the frame. Vertical FOV of 60 degrees on a 1080p screen.
    ppm=lambda d:1080/(2*d*np.tan(pi/6))
    for j,a in enumerate([0,55,90,180,235,270]):
        x=132+251*j
        draw('heart',x,282,ppm(11),a,9)
        draw('heart',x,409,ppm(40),a,9)
        draw('heart',x-47,507,ppm(60),a,9)
        draw('heart-far',x+47,507,ppm(60),a,9)
        draw('bird',x,650,ppm(6),a+66,23)
        draw('bird',x,745,ppm(30),a+66,23)
        draw('wing',x,838,ppm(4),a,49)
        draw('wing',x,942,ppm(30),a,49)
    bpy.context.scene.cycles.samples=8
    render('tmp/proof.png',w,h,w)
