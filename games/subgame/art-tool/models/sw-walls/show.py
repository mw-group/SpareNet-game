"""Orthographic emission studies and a perspective placement test from GLB data."""
import bpy,numpy as np
from math import sin,cos,pi,radians
from mathutils import Vector,Matrix,Euler
from pathlib import Path
from pigment import srgb,linear,write_image,read_image
from inspect_gate import unpack,welded
scene=bpy.context.scene
def node(mat,kind):
    return mat.node_tree.nodes.new('ShaderNode'+kind)
def link(mat,n,i,m,j):
    mat.node_tree.links.new(n.outputs[i],m.inputs[j])
def basic(name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.node_tree.nodes.clear()
    em=node(mat,'Emission')
    output=node(mat,'OutputMaterial')
    link(mat,em,0,output,0)
    return mat,em
def paper(name,col):
    mat,em=basic(name)
    em.inputs[0].default_value=(*linear(np.array(col)/255),1)
    return mat
def painted(name='set'):
    mat,em=basic(name)
    tex=node(mat,'TexImage')
    tex.image=bpy.data.images.load(str(Path('tmp/ink.jpg').resolve()),check_existing=True)
    tex.interpolation='Linear'
    link(mat,tex,0,em,0)
    # Cull reverse faces as for an opaque, one-sided glTF primitive.
    geo=node(mat,'NewGeometry')
    mix=node(mat,'MixShader')
    skip=node(mat,'BsdfTransparent')
    link(mat,geo,'Backfacing',mix,0)
    link(mat,em,0,mix,1)
    link(mat,skip,0,mix,2)
    out=next(x for x in mat.node_tree.nodes if x.type=='OUTPUT_MATERIAL')
    link(mat,mix,0,out,0)
    return mat,em,tex
def spawn(name,data,loc=(0,0,0)):
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    obj.location=loc
    return obj
def mesh_of(name):
    v,uv,i=unpack(name)
    pts,idx=welded(v,i)
    mesh=bpy.data.meshes.new('hard')
    mesh.from_pydata(pts.tolist(),[],idx.tolist())
    mesh.update()
    layer=mesh.uv_layers.new()
    for a,b in zip(layer.data,uv[i.ravel()]):a.uv=(b[0],1-b[1])
    mesh.materials.append(ink)
    return mesh
def piece(name):
    if name not in library:library[name]=mesh_of(name)
    return spawn(name,library[name])
def clear():
    for ob in list(scene.objects):
        bpy.data.objects.remove(ob,do_unlink=True)
    library.clear()
def bg(rgb):
    scene.world=bpy.data.worlds.new('washi')
    scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(*linear(np.array(rgb)/255),1)
def orth(w,h):
    cam=bpy.data.cameras.new('studio')
    cam.type='ORTHO'
    cam.ortho_scale=max(w,h)
    cam.clip_end=5000
    ob=spawn('eye',cam,(0,0,1700))
    scene.camera=ob
def study(name,x,y,size,yaw=0,tilt=0):
    ob=piece(name)
    ob.rotation_euler=Euler((radians(tilt)-pi/2,0,0)).to_matrix().to_euler()
    R=ob.rotation_euler.to_matrix()@Matrix.Rotation(radians(yaw),3,'Z')
    raw=np.array([v.co[:] for v in ob.data.vertices])@np.array(R).T
    a=raw.min(axis=0); b=raw.max(axis=0)
    scale=min(size[0]/max(.001,b[0]-a[0]),size[1]/(b[1]-a[1]))
    ob.scale=(scale,)*3
    ob.rotation_euler=R.to_euler()
    ob.location=Vector((x,y,0))-Vector((a+b)*.5*scale)
    return ob
def snap(file,w,h,samples=2):
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=samples
    scene.cycles.use_denoising=False
    scene.cycles.max_bounces=0
    scene.cycles.transparent_max_bounces=6
    scene.render.resolution_x=w
    scene.render.resolution_y=h
    scene.render.image_settings.color_mode='RGB'
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(Path(file).resolve())
    bpy.ops.render.render(write_still=True)
def proofs():
    for k,names in enumerate([['wall-mid-a','wall-mid-b','wall-top','low'],['frame','door','pillar','corner'],['cliff','cliff-top','earth','earth-top','cliff-corner']]):
        clear()
        W=2000
        H=515*len(names)
        orth(W,H)
        bg((229,225,216))
        for i,name in enumerate(names):
            for j,(angle,t) in enumerate([(0,0),(180,0),(38,14),(89,6),(0,0)]):
                study('sw-'+name+('-far' if j==4 else ''),[-748,-245,252,570,799][j],
                      H*.5-515*(i+.5),([482,482,470,135,310][j],483),angle,t)
        snap('tmp/check%d.png'%k,W,H)
library={}
def render(parts,action):
    global ink
    ink=painted()[0]
    if action in ('cliff-b','check','all'):
        cliff_study()
    if action=='revise':
        revised_views()
        repetitions()
    if action in ('proof','turn','check','all'):
        proofs()
        distant_studies()
    # Preserve the approved placement plates when only the cliff changes.
    def stale(plate,names,files=()):
        pic=Path('tmp/'+plate+'.png')
        inputs=[Path('out/sw-'+name+ext+'.glb') for name in names for ext in ('','-far')]
        return not pic.exists() or any(f.stat().st_mtime>pic.stat().st_mtime for f in inputs+list(files))
    if action in ('plates','all','sheet'):
        if action!='sheet' or stale('runs',['pillar','corner','wall-top']):
            repetitions()
        ink=painted()[0]
        for far in (0,1):catalogue(far)
    if action in ('stage','sheet','all','check','review'):
        for pit,names in [(False,['wall-top','wall-mid-a','wall-mid-b','corner','frame','door']),
                          (True,['cliff','cliff-top','earth','earth-top'])]:
            if action!='sheet' or stale('pit' if pit else 'wall',names):
                stage(pit)
            if action not in ('review','sheet'):stage(pit,True)
    if action in ('cliff-study','stage','sheet','all','check','plates'):
        for mist in (False,True):
            plate='crag-mist' if mist else 'crag'
            if action!='sheet' or stale(plate,['cliff','cliff-b'],[Path(__file__)]):
                crag(plate,mist)
    if action in ('plates','sheet','all'):assemble()

def cliff_study():
    clear()
    orth(1600,1040)
    bg((228,223,213))
    for row,suffix in enumerate(['','-far']):
        for x,w,yaw,tilt in [(-548,474,0,0),(-98,392,39,12),(174,84,89,0),
                              (287,84,-89,0),(561,418,180,0)]:
            study('sw-cliff-b'+suffix,x,260-row*520,(w,485),yaw,tilt)
    snap('tmp/cliff-study.png',1600,1040,5)
    clear()
    cam=bpy.data.cameras.new('distance')
    cam.lens=28
    eye=spawn('eye',cam,(0,0,0))
    eye.rotation_euler.x=pi/2
    scene.camera=eye
    for r,d in enumerate((50,50,120)):
        for j in range(12):
            place(('cliff' if j in (1,5,9) else 'cliff-b')+('-far' if r else ''),4*j-22,d,(1-r)*.092*d-2)
    snap('tmp/cliff-distance.png',1600,362,8)


# Perspective plates. Only the ground, distant ridges and scale figure live in
# the viewing scene. The modules here are instances of the decoded GLBs.
def polygon(name,pts,mat,uvs=None):
    data=bpy.data.meshes.new(name)
    data.from_pydata(pts,[],[list(range(len(pts)))])
    data.update()
    if uvs:
        layer=data.uv_layers.new()
        for x,y in zip(layer.data,uvs):x.uv=y
    data.materials.append(mat)
    return spawn(name,data)
def flat_image(name):
    mat,e=basic(name)
    t=node(mat,'TexImage')
    t.image=bpy.data.images.load(str(Path(name).resolve()),check_existing=False)
    link(mat,t,0,e,0)
    return mat
def human(pos,side,value):
    # A 1.80 m traveller in a windblown half cloak, drawn as a silhouette.
    # Articulate the negative space under the sword arm and between the feet.
    x,y=pos
    route=[(-19,0),(-22,2),(-21,5),(-16,8),(-15,17),(-15,27),(-17,34),(-16,39),
        (-20,48),(-18,55),(-19,68),(-22,66),(-26,60),(-25,66),(-31,62),(-28,69),(-38,64),
        (-35,69),(-43,68),(-38,73),(-30,85),(-27,96),(-32,90),(-32,96),(-29,104),
        (-32,107),(-25,117),(-24,132),(-26,137),(-21,145),(-14,147),(-15,151),(-9,155),
        (-5,154),(-6,159),(-9,162),(-8,166),(-12,165),(-9,170),(-10,173),(-6,172),
        (-4,177),(-3,174),(1,180),(2,177),(7,178),(6,176),(10,173),(9,170),(12,167),
        (9,166),(8,160),(5,157),(6,154),(13,155),(15,149),(21,147),(24,142),
        (24,137),(26,134),(24,131),(27,121),(25,117),(29,109),(30,101),(33,96),
        (33,91),(30,88),(26,88),(24,92),(24,98),(19,110),(16,114),(16,121),(14,115),
        (14,105),(17,102),(15,98),(21,86),(24,75),(20,77),(21,67),(18,70),(18,62),
        (20,54),(18,49),(20,40),(18,36),(19,33),(17,31),(19,13),(22,8),(28,5),
        (29,1),(21,0),(11,1),(10,5),(11,10),(7,29),(8,35),(5,42),(3,55),(0,68),
        (-2,61),(-6,46),(-8,41),(-6,38),(-8,34),(-9,26),(-10,18),(-9,6),(-8,1)]
    mat=paper('figure',(value+2,value,value-3))
    for i,curve in enumerate([route,[(21,103),(23,105),(34,91),(75,36),(69,39),(31,86)],[(25,82),(39,94),(41,93),(35,87),(27,80)]]):
        pts=[(x+side[0]*a*.01+side[1]*i*.003,y+side[1]*a*.01-side[0]*i*.003,z*.01+.016) for a,z in curve]
        polygon('traveller',pts,mat)
def place(k,x,y,z,theta=0,sx=1,sz=1):
    item=piece('sw-'+k)
    item.location=(x,y,z)
    item.rotation_euler.z=radians(theta)
    item.scale=(sx,1,sz)
    return item
def atmosphere():
    # Unlit colour with camera-distance mist in the two scale plates.
    mat,e,t=painted()
    eye=node(mat,'CameraData')
    curve=node(mat,'ValToRGB')
    r=curve.color_ramp
    r.elements.remove(r.elements[1])
    for j,(d,f) in enumerate([(0,0),(10,.009),(15,.038),(21,.14),(28,.43),(47,.69),(70,.875),(110,.98)]):
        pt=r.elements[0] if j==0 else r.elements.new(d/114)
        pt.color=(f,f,f,1)
    v=node(mat,'Math')
    v.operation='DIVIDE'
    v.inputs[1].default_value=114
    link(mat,eye,1,v,0)
    link(mat,v,0,curve,0)
    blend=node(mat,'MixRGB')
    blend.inputs[2].default_value=(*linear(np.array([233,226,216])/255),1)
    link(mat,curve,0,blend,0)
    link(mat,t,0,blend,1)
    link(mat,blend,0,e,0)
    return mat
def field(is_pit,figures,depth=14):
    from pigment import sample,clip,mix
    u,v=np.linspace(-25,27,2100)[None,:],np.linspace(3,-depth,680)[:,None]
    def paint(k):
        im=read_image('paint/quiet-'+k+'.png',True)[:,:,1]*255
        return lambda x,y:sample(im,x*(im.shape[1]-1),y*(im.shape[0]-1))
    soil=paint('soil')
    slab=paint('lintel')
    w=paint('wall')
    r=paint('rock')
    swipe=slab(.08+.47*(.5+u/40),.41-.042*v)
    val=w(.485+u/42,.06-v/21)-151
    grit=r(.18-(v+.13*u)*.071,.5+u*.026)-154
    bank=soil(.6+u*.018,.54-.039*v)-135
    a=169+.79*val+grit*.74+.56*bank+.075*(swipe-137)
    scuff=slab((u*.083-.05*v)%1*.62,.25+(-v*.36+u*.033)%1*.67)
    a+=.13*(scuff-132)*clip(-v*.18)*np.sin((u*.083-.05*v)*pi)**2
    a-=26*np.exp(-abs(v+.27)*1.8)+19*np.exp(-abs(v+.24)*6)
    for x,y in figures:
        for x0,y0,dx,dy,weight in [(x,y,.51,.129,43),(x+.29,y+.07,.99,.118,33),(x+.72,y+.19,1.15,.179,19)]:
            a-=weight*np.exp(-((u-x0)/dx)**2-((v-y0-.21*(u-x0))/dy)**2)
    a=mix(a,212,.68*clip((abs(u)-7)/16)**2)
    def save(name,im):
        path='tmp/'+name+'.png'
        write_image(path,linear((im[:,:,None]+[4,0,-7])/255))
        return flat_image(path)
    surface=save('dust',a)
    polygon('floor',[(-25,-depth,.006),(27,-depth,.006),(27,3,.006),(-25,3,.006)],surface,[(0,0),(1,0),(1,1),(0,1)])
    # A painted horizon beyond the geometry, like a skybox. It never enters
    # the shared atlas and never paints over the models.
    cam=scene.camera
    sky=flat_image('paint/quiet-horizon.png')
    z=112
    wide=z*36/cam.data.lens
    high=wide*(.60 if is_pit else .61)
    centre=wide*cam.data.shift_y
    here=Vector(cam.location)
    rot=cam.rotation_euler.to_matrix()
    corners=[here+rot@Vector(((x+cam.data.shift_x)*wide,centre+y*high,-z)) for x,y in
                  [(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]]
    lo,hi=(.96,.056) if is_pit else (.01,1)
    polygon('paper sky',corners,sky,[(lo,0),(hi,0),(hi,1),(lo,1)])
def distance(is_pit):
    if is_pit:
        x=-26.
        for j,width in enumerate([5.7,5.13,4.12,5.89,4.58,4.3,5.72,5.21,4.2,5.6]):
            h=8.4+.18*sin(j*1.12)+.06*cos(j*1.386)
            place('cliff',x+width/2,10,h-4,0,width/4)
            place('cliff-top',x+width/2,10,h,0,width/4)
            x+=width
def wall_run():
    for z,order in enumerate(['babaab','aababa','tttttt']):
        for i,k in enumerate(order):
            turn=[[1,0,0,0,1,1],[0,0,0,1,1,0],[1,1,0,0,1,1]][z][i]
            place('wall-top' if k=='t' else 'wall-mid-'+k,-10+i*4,0,z*4,180*turn)
    for end in (-1,1):
        for z in (0,4,8):
            place('corner',12*end,-.153,z)
            place('wall-top' if z==8 else 'wall-mid-b',end*12,2,z,90)
    for i in range(4):
        x=14+i*4
        place('frame' if not i else 'wall-mid-a',x,0,0)
        place('wall-top',x,0,4,180*(i%2))
    place('door',13,0,0,-29)
    place('door',15,0,0,191)
    for i in range(4):
        place('wall-mid-a',-14-i*4,0,0)
        place('wall-top',-14-i*4,0,4)
def burial():
    for j,(z,n) in enumerate([(0,'earth'),(4,'earth-top')]):
        x=-19.
        for width in ([5.4,4.0,5.35,5.92,4.24,5.97,4.77,5.33] if j else
                      [4.,4.43,5.93,5.4,5.84,4.,5.49,5.18]):
            place(n,x+width/2,0,z,0,width/4)
            x+=width
    # The bank turns onto the pit flanks in the foreground.
    for side in (-1,1):
        x=side*11.55
        for k in range(3):
            place('cliff',x,-2-k*4,0,-90*side)
            place('cliff-top',x,-2-k*4,4,-90*side)
def stage(pit=False,both=False):
    global ink
    clear()
    ink=atmosphere()
    bg((233,227,215))
    pos=(6.8,-11.75,2.38) if pit else (-10.05,-16.6,1.92)
    yaw=radians(-22 if pit else 27)
    path=np.array((sin(yaw),cos(yaw)))
    side=np.array((cos(yaw),-sin(yaw)))
    cam=bpy.data.cameras.new('pass')
    cam.lens=19.9 if pit else 18.2
    cam.shift_y=.057 if pit else .113
    cam.clip_end=900
    ob=spawn('view',cam,pos)
    ob.rotation_euler=(pi/2,0,-yaw)
    scene.camera=ob
    forshift=[-2.99,2.99] if both else [2.42 if pit else -2.22]
    figures=[np.array(pos[:2])+path*np.sqrt(100-dx**2)+side*dx for dx in forshift]
    for i,p in enumerate(figures):human(p,side,[60,200][i])
    field(pit,figures)
    distance(pit)
    if pit:burial()
    else:wall_run()
    snap('tmp/'+('pit' if pit else 'wall')+('-test' if both else '')+'.png',1600,846 if pit else 894,6)

def crag(plate,mist):
    """Identical 10 by 4 placement in both views. No per-instance paint."""
    global ink
    clear()
    ink=atmosphere()
    bg((233,227,215))
    rng=np.random.default_rng(104)
    layout=rng.permutation(['cliff','cliff-b']*20).reshape(4,10)
    for row,names in enumerate(layout):
        # Use the same stretches as the pass. Only the source UVs are
        # reflected. Every instance stands upright and faces the camera.
        widths=rng.uniform(4.,4.8,5)
        widths=rng.permutation(np.r_[widths,9.6-widths])
        x=-24.
        for name,w in zip(names,widths):
            place(str(name),x+w/2,0,4*row,sx=w/4)
            x+=w
    x,d,z,yaw=(17,32,2.9,radians(-21)) if mist else (0,15,2.2,0)
    path=np.array((sin(yaw),cos(yaw)))
    side=np.array((cos(yaw),-sin(yaw)))
    cam=bpy.data.cameras.new('forty')
    cam.lens=26.7 if mist else 11.25
    cam.shift_x=.021 if mist else 0
    cam.shift_y=.129 if mist else .116
    ob=spawn('pass',cam,(x,-d,z))
    ob.rotation_euler=(pi/2,0,-yaw)
    scene.camera=ob
    traveller=np.array([x,-d])+path*(19 if mist else 9.34)+side*(3.1 if mist else -3.55)
    human(traveller,side,60)
    field(False,[traveller],28 if mist else 14)
    snap('tmp/'+plate+'.png',1600,842 if mist else 656,8)

def label(text,x,y,size,mat):
    data=bpy.data.curves.new('caption','FONT')
    data.body=text
    data.size=size
    data.align_x='CENTER'
    data.align_y='CENTER'
    data.space_character=1.18
    data.materials.append(mat)
    return spawn(text,data,(x,y,300))
def catalogue(far):
    clear()
    names=['wall-mid-a','wall-mid-b','wall-top','low','frame','door','cliff','cliff-b','cliff-top','cliff-corner','earth','earth-top','pillar','corner']
    cols=3 if far else 2
    w=1600
    step=298 if far else 429
    h=step*((len(names)+cols-1)//cols)+32
    orth(w,h)
    bg((218,212,201) if far else (228,223,213))
    caption=paper('lampblack',(51,45,40))
    rule=paper('rule',(136,127,112))
    for i,k in enumerate(names):
        row=i//cols
        count=min(cols,len(names)-row*cols)
        cx=(i-row*cols+.5-count/2)*w/count
        cy=h/2-16-(row+.5)*step
        name='sw-'+k+('-far' if far else '')
        # A second oblique on parts open to the mountain, looking in along the face.
        angles=[(0,0),(155,11)]
        if k=='door':angles=[(-18,5),(139,13)]
        if k in ('pillar','corner'):angles=[(-24,7),(143,15)]
        if k=='low':angles=[(-10,17),(155,30)]
        if k in ('cliff-top','earth-top'):angles=[(-14,8),(39,27)]
        if k in ('cliff','earth'):angles=[(-6,3),(41,14)]
        if k=='cliff-b':angles=[(0,0),(67,9)]
        if k=='cliff-corner':angles=[(-15,6),(-72,18)]
        if k=='wall-top':angles=[(-9,7),(150,17)]
        if k=='frame':angles=[(-5,3),(151,9)]
        if k in ('wall-mid-a','wall-mid-b'):angles=[(0,0),(161,8)]
        gap=126 if far else 190
        if k in ('pillar','corner','cliff-corner','door'):gap=81 if far else 112
        if count==4:gap=min(gap,94)
        for j,(ang,t) in enumerate(angles):
            study(name,cx+(-1 if not j else 1)*gap,cy+17,(gap*1.89,step-76),ang,t)
        y=cy-step/2+24
        obj=label(name,cx,y,24 if far else 28,caption)
        bpy.context.view_layer.update()
        for sign in (-1,1):
            a=cx+sign*(obj.dimensions.x*.5+19)
            b=cx+sign*(w/count*.5-25)
            polygon('rule',[(a,y-.5,250),(a,y+.5,250),(b,y+.5,250),(b,y-.5,250)],rule)
    snap('tmp/'+['near','far'][far]+'.png',w,h,8)
def assemble():
    segments=[]
    for key in ('crag','crag-mist','wall','pit','runs','near','far'):
        if segments:segments.append(np.full((2,1600,3),.119,np.float32))
        segments.append(linear(read_image('tmp/'+key+'.png',True)[:,:,:3]))
    write_image('out/sheet.png',np.vstack(segments))

def distant_studies():
    # 1600px viewport, 65 degree horizontal field. The first two rows are
    # the change at 50 m, the third is the far version at 120 m.
    clear()
    bg((226,221,212))
    cam=bpy.data.cameras.new('distance')
    cam.lens=28
    eye=spawn('eye',cam,(0,0,0))
    eye.rotation_euler.x=pi/2
    scene.camera=eye
    names=['wall-mid-a','wall-mid-b','wall-top','low','cliff','cliff-top','cliff-corner','earth','earth-top','pillar','door','frame','corner']
    for r,d in enumerate((50,50,120)):
        for j,k in enumerate(names):
            x=(j-6)*d*.097
            h=1.1 if k=='low' else 3 if k in ('door','cliff-top') else 2.5 if k=='earth-top' else 4
            place(k+('-far' if r else ''),x-(.5 if k=='door' else 0),d,(1-r)*.095*d-h/2,-33 if k=='cliff-corner' else 0)
    snap('tmp/range.png',1600,352,8)

def revised_views():
    clear()
    orth(1800,1520)
    bg((227,221,209))
    for k,angle in enumerate([0,-40,90,180,-138,-90]):
        for j,name in enumerate(['pillar','corner']):
            study('sw-'+name,-830+151*k,507-j*511,(143,482),angle,0)
            study('sw-'+name+'-far',79+151*k,507-j*511,(143,482),angle,0)
    for x,yaw,tilt,width in [(-657,0,0,475),(-166,180,0,475),(330,-24,24,467),(612,90,1,81),(773,0,73,242)]:
        study('sw-wall-top',x,-508,(width,470),yaw,tilt)
    snap('tmp/revised.png',1800,1520,4)
    clear()
    bg((226,221,212))
    cam=bpy.data.cameras.new('50 metres')
    cam.lens=28
    eye=spawn('eye',cam,(0,0,0))
    eye.rotation_euler.x=pi/2
    scene.camera=eye
    for r,d in enumerate((50,50,120)):
        for j in range(10):
            place('wall-top'+('-far' if r else ''),4*j-18,d,(1-r)*.1*d-2)
        for j in (-1,1):
            for k in (22,25,28):
                place(('pillar' if j<0 else 'corner')+('-far' if r else ''),j*k,d,
                      (1-r)*.1*d-2,(k-22)*15)
    snap('tmp/revised-range.png',1600,372,6)

def repetitions():
    # Elevations from the exported files. Match scale within each comparison.
    clear()
    orth(1600,1300)
    bg((228,223,213))
    caption=paper('lampblack',(51,45,40))
    rule=paper('rule',(136,127,112))
    def note(body,x,y,half):
        ob=label(body,x,y,24,caption)
        bpy.context.view_layer.update()
        for sign in (-1,1):
            a=x+sign*(ob.dimensions.x*.5+16)
            b=x+sign*half
            polygon('rule',[(a,y-.5,250),(a,y+.5,250),(b,y+.5,250),(b,y-.5,250)],rule)
    for j,k in enumerate(['pillar','pillar-far','corner','corner-far']):
        cx=-600+400*j
        for a,yaw in enumerate((0,-38)):
            for h in range(3):
                study('sw-'+k,cx+156*a-78,486-h*240,(145,240),yaw,0)
        note('sw-'+k+'   /   3x',cx,-156,169)
    for r in range(2):
        name='sw-wall-top'+('-far' if r else '')
        # A common 37.5 pixels/m on both rows, with a shared baseline.
        for i in range(10):
            obj=piece(name)
            obj.rotation_euler.x=-pi/2
            obj.scale=(37.5,)*3
            obj.location=(150*(i-4.5),-367-r*233,0)
        note(name+'   /   10x',0,-394-r*233,751)
    snap('tmp/runs.png',1600,1300,8)
