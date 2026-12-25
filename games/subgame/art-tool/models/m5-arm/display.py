"""Studio stills from the export. The background and lettering are separate
from the model. All arm colours are shown through a unit emission shader."""
import bpy,os,rig,math
from math import sin,cos,radians
from mathutils import Vector
import numpy as np
from sheet import emission
def savepic(pic,path):
    h,w=pic.shape[:2]
    im=bpy.data.images.new('board',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    im.pixels.foreach_set(np.clip(pic[::-1],0,1).astype('f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def setup(body,samples=4):
    global cam,sc,ground
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=samples
    sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
    sc.cycles.device='CPU'
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';emission(body)
    bpy.ops.mesh.primitive_plane_add(size=100)
    ground=bpy.context.object
    mat=bpy.data.materials.new('Mask');mat.use_nodes=True
    tr=mat.node_tree;hd=tr.nodes.new('ShaderNodeHoldout')
    tr.links.new(hd.outputs[0],tr.nodes['Material Output'].inputs[0])
    ground.data.materials.append(mat)
def shot(w,h,scale=1):
    sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
    sc.render.filepath=os.path.abspath('tmp/take.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    a=np.empty(w*h*4*scale**2,'f');im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    p=a.reshape(h*scale,w*scale,4)[::-1].copy()
    p[:,:,:3]*=p[:,:,3:]
    return p.reshape(h,scale,w,scale,4).mean((1,3))
def over(page,x,y,p):
    h,w=p.shape[:2];area=page[y:y+h,x:x+w,:3]
    area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
def view(body,arm,w,h,act,frame,az,e,crop=None,scale=1,grounded=True):
    rig.action(arm,act,frame)
    ground.hide_render=not grounded
    deps=bpy.context.evaluated_depsgraph_get()
    a=radians(az)
    ray=Vector((sin(a),-cos(a),e)).normalized()
    rot=(-ray).to_track_quat('-Z','Y')
    inv=rot.inverted()
    pts=[v.co for v in body.evaluated_get(deps).data.vertices]
    show=[p for p in pts if not grounded or p.z>-.02]
    if crop: show=[pt for pt,v in zip(pts,body.data.vertices) if crop[0]<=v.co.z<=crop[1]]
    xy=np.array([(inv@p)[:] for p in show])
    dx,dy,dz=np.ptp(xy,axis=0)
    ppm=min((w-25)/dx,(h-40)/dy)
    center=(xy.min(0)+xy.max(0))*.5
    cam.location=rot@Vector(center)+ray*18;cam.rotation_euler=rot.to_euler()
    cam.data.ortho_scale=max(w,h)/ppm
    return shot(w,h,scale)
def review(body,arm):
    setup(body,4)
    pic=np.ones((1570,1800,4),'f')
    pic[:,:,:3]=[.973,.943,.89];pic[880:,:,:3]=[.857,.891,.893]
    for i,a in enumerate([0,90,180,-90,-42]):
        p=view(body,arm,360,880,'idle',16,a,.12)
        over(pic,i*360,0,p)
    for i,(a,e) in enumerate([(0,.16),(123,.15),(-76,.41)]):
        over(pic,i*600,889,view(body,arm,600,680,'idle',19,a,e,(5.4,8.42)))
    savepic(pic,'tmp/review.png')
    p2=np.ones((940,1536,4),'f');p2[:,:,:3]=[.89,.91,.89]
    for i,a in enumerate([-40,58,175,255]):
        over(p2,i*384,0,view(body,arm,384,940,None,1,a,.09,None,1,False))
    savepic(p2,'tmp/rest.png')
    p3=np.ones((1090,1600,4),'f');p3[:,:,:3]=[.875,.90,.86]
    for j,(act,f,a,e) in enumerate([('lie',5,-70,.49),('sweep',11,116,.48),('grow',20,-98,.19),('slam',6,-82,.27),('wilt',21,-104,.4),('wind-sweep',28,-31,.28)]):
        over(p3,j%2*800,j//2*360,view(body,arm,800,360,act,f,a,e))
    savepic(p3,'tmp/acts.png')

def distances(body,arm):
    setup(body,7)
    img=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    img.scale(512,512)
    cam.data.type='PERSP';cam.data.angle=radians(54)
    pic=np.ones((1200,1600,4),'f')
    pic[:,:,:3]=[.773,.853,.827]
    for i,(act,f,az,depth,elevation,location) in enumerate([
            ('idle',59,-41,3,.36,(-.07,.72,2.44)),('idle',57,-53,10.8,.26,(.3,-.39,3.44)),
            ('idle',31,-42,25,.21,(.15,-.22,3.17)),('lie',1,-57,3.2,.9,(0,-6.45,.58)),
            ('lie',31,-90,10.4,.67,(0,-4.1,.1)),('wind-sweep',30,0,13,.23,(3.4,-2,.72))]):
        rig.action(arm,act,f)
        a=radians(az);ray=Vector((sin(a),-cos(a),elevation)).normalized()
        cam.location=Vector(location)+ray*depth
        cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
        if i<4:over(pic,i*400,0,shot(400,760,1))
        else:over(pic,(i-4)*800,760,shot(800,440,1))
    savepic(pic,'tmp/distances.png')
def variations(body,arm):
    setup(body,3)
    page=np.ones((1350,1620,4),'f')
    page[:,:,:3]=[.973,.943,.89]
    for ii,f in enumerate([1,39,68]):
        for j,az in enumerate([0,90,-90,180,-47,44]):
            over(page,j*270,ii*450,view(body,arm,270,450,'idle',f,az,.075))
    savepic(page,'tmp/variations.png')

def vignette(w,h,y):
    j,i=np.ogrid[:h,:w]
    p=np.ones((h,w,4),'f')
    p[:,:,:3]=np.array([.985,.961,.916])-.052*np.exp(-((j-y+60)/192)**2)[:,:,None]*[.54,.89,1.12]
    p[y:,:,:3]=[.919,.926,.914]
    p[y,:,:3]=[.824,.803,.777]
    return p

def scale_figure(page,x,y,height,flip=1):
    """A small grey traveller for the plate only. Height includes the cap."""
    scale=5
    size=int(np.ceil(height))
    left=int(round(x-size*.5));top=int(round(y-size))
    a,b=np.mgrid[:size*scale,:size*scale]
    u=flip*((b+.5)/scale-size*.5)*100/height
    v=((a+.5)/scale-(size-height))*100/height
    p=np.zeros((*u.shape,4),'f')
    def shape(q,l,d=.028):
        t=np.where(q,l+d*(.35-u/22),0)
        p[q,:3]=t[q,None]*[.955,.989,1.]
        p[q,3]=1.
    def oval(x,y,w,h,shade,slope=0):
        shape(((u-x)/w)**2+((v-y-slope*(u-x))/h)**2<=1,shade)
    def path(c,shade):
        m=np.zeros_like(u,dtype=bool)
        for (x1,y1),(x2,y2) in zip(c,c[1:]+c[:1]):
            if y1==y2:continue
            m^=((v>y1)!=(v>y2))&(u<(x2-x1)*(v-y1)/(y2-y1)+x1)
        shape(m,shade)
    path([(-9,52),(-15,86),(-7,91),(1,73),(8,91),(15,92),(9,53)],.39)
    path([(-17,76),(-5,77),(-8,93),(-9,99),(-23,99),(-23,96),(-17,91)],.48)
    path([(3,77),(16,75),(14,92),(17,96),(16,100),(3,100),(6,93)],.51)
    path([(-12,29),(-18,49),(-22,57),(-15,62),(-4,40)],.49)
    oval(-18,60,3.5,5,.52)
    path([(-10,30),(-14,58),(-16,67),(-3,69),(0,65),(1,69),(15,67),(10,29)],.554)
    oval(-2,18,12.5,13,.56)
    path([(-13,13),(-18,17),(-14,19),(-12,24),(-6,23),(-4,12)],.56)
    oval(3,18,11,10,.43)
    oval(9,23,5.9,5,.42)
    oval(0,10,16,8.45,.497,.22)
    oval(4,2.8,1.9,2.8,.47,-.47)
    path([(-12,28),(-16,36),(-17,42),(-9,43),(9,49),(25,48),(17,39),(10,28)],.496)
    oval(0,30,13,4.8,.61,.1)
    path([(6,37),(15,39),(19,54),(16,61),(8,57),(9,52)],.46)
    oval(14,59,3.4,5.8,.537)
    path([(1,52),(13,51),(16,62),(5,64)],.395)
    over(page,left,top,p.reshape(size,scale,size,scale,4).mean((1,3)))
def labels(page,lines,ss):
    h,w=page.shape[:2]
    mat=bpy.data.materials.new('Lettering');mat.use_nodes=True
    tr=mat.node_tree;em=tr.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.114,.084,.067,1)
    tr.links.new(em.outputs[0],tr.nodes['Material Output'].inputs[0])
    for x,y,t,size in lines:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=size;f.space_character=1.34
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(mat);obj.location=(x-w/2,h/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=w
    ground.hide_render=True
    over(page,0,0,shot(w,h,ss))

def plate(body,arm,proof=False):
    setup(body,6 if proof else 11)
    W,H=1600,1400;top=802
    ss=1 if proof else 2
    page=vignette(W,H,top)
    captions=[]
    def panel(x0,x1,y0,y1,act,f,az,e,title,hero=False,left=False,ppm=None):
        rig.action(arm,act,f)
        deps=bpy.context.evaluated_depsgraph_get()
        ray=Vector((sin(radians(az)),-cos(radians(az)),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        pts=[Vector(v.co) for v in body.evaluated_get(deps).data.vertices]
        show=[p for p in pts if p.z>-.03]
        xyz=np.array([(inv@p)[:] for p in show])
        lo=xyz.min(0);hi=xyz.max(0)
        lo[1]=min(lo[1],-.05)
        w=x1-x0;h=y1-y0
        # Orthographic measurements of the scale figure at this elevation.
        meter=1/math.sqrt(1+e*e)
        fh=1.6*meter
        fz=0
        if not hero:
            fz=max(lo[1]+.008, min(hi[1]*.16,lo[1]+.15))
            hi[1]=max(hi[1],fz+fh)
            if left:
                fx=lo[0]-.66
                lo[0]=fx-.46
            else:
                fx=hi[0]+.65
                hi[0]=fx+.46
        dx,dy,dz=hi-lo
        ppm=ppm or min((w-46)/dx,(h-34)/dy)
        center=(lo+hi)/2
        if hero:center[1]=lo[1]+(h/2-19)/ppm
        else:center[1]-=max(0,h/2-17-dy*ppm*.5)*.22/ppm
        print('view',title,round(ppm,2),'ppm','size',round(dx*ppm),round(dy*ppm))
        cam.location=rot@Vector(center)+ray*20;cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(w,h)/ppm
        def project(x,y):
            return w/2+(x-center[0])*ppm,h/2-(y-center[1])*ppm
        def shadow(x,y,sx,sy,value):
            p,q=project(x,y);sx*=ppm;sy*=ppm
            u0=max(0,int(p-sx*2.8));u1=min(w,int(p+sx*2.8)+1)
            v0=max(0,int(q-sy*2.8));v1=min(h,int(q+sy*2.8)+1)
            if u0>=u1 or v0>=v1:return
            j,i=np.ogrid[v0:v1,u0:u1]
            fall=value*np.exp(-((i-p)/sx)**2-((j-q)/sy)**2)
            fade=np.clip(np.minimum(i,w-i)/22,0,1)
            page[y0+v0:y0+v1,x0+u0:x0+u1,:3]-=(fall*fade)[:,:,None]*[.789,.93,1.04]
        shadow(.025,-.009,.97,.128+.29*e,.11)
        shadow(.0,.0,.637,.046+.39*e,.25)
        if not hero:
            # A diffused shadow runs under the sections that meet the floor.
            for bone in arm.pose.bones:
                for j in range(5):
                    q=bone.head.lerp(bone.tail,j*.2)
                    if q.z>1.88 or q.z<-.55:continue
                    loc=inv@Vector((q.x,q.y,0))
                    strength=.044*np.exp(-1.7*max(q.z-.35,0))
                    shadow(loc.x,loc.y,.57+.23*q.z,.082+e*.45+.124*max(0,q.z),strength)
            shadow(fx+.035,fz,.421,.055+e*.087,.175)
            x,y=project(fx,fz)
            scale_figure(page,x0+x,y0+y,fh*ppm,-1 if left else 1)
        over(page,x0,y0,shot(w,h,ss))
        captions.append(((x1+x0)/2,765 if hero else y1+11,title,17 if hero else 16))
    # Top plate is a single instant turned around the vertical axis.
    for a,b,az,title in [(6,310,0,'FRONT'),(310,847,90,'SIDE'),(847,1147,180,'BACK'),(1147,1596,-42,'THREE QUARTERS')]:
        panel(a,b,9,747,'idle',38,az,.054,title,True,ppm=102.4)
    for j,(a,b,act,f,az,e,left) in enumerate([
         (12,341,'grow',17,-54,.1,False),(341,638,'wind-slam',32,-118,.16,True),
         (638,1090,'slam',4,72,.13,False),(1090,1588,'lie',14,-64,.657,False),
         (12,362,'rise',19,73,.135,True),(362,734,'wind-sweep',11,-41,.21,False),
         (734,1180,'sweep',10,114,.37,True),(1180,1588,'wilt',20,-41,.382,False)]):
        y=812+289*(j//4)
        panel(a,b,y,y+252,act,f,az,e,act.upper().replace('-',' '),left=left)
    body.hide_render=True
    labels(page,captions,ss)
    savepic(page,'tmp/plate.png' if proof else 'out/sheet.png')

def auditions(body,arm):
    setup(body,3)
    page=np.ones((1430,1600,4),'f')
    page[:,:,:3]=[.93,.917,.89]
    for i,(act,items) in enumerate([
          ('slam',[(3,-65,.12),(4,72,.13),(5,78,.22),(4,-88,.12)]),
          ('wind-sweep',[(11,-41,.21),(17,-25,.31),(29,-16,.3),(24,86,.31)]),
          ('sweep',[(6,-12,.38),(9,26,.48),(10,114,.37),(12,-76,.22)]),
          ('lie',[(23,-55,.58),(29,62,.72),(23,-81,.47),(22,-139,.58)]),
          ('wilt',[(14,72,.3),(19,-86,.245),(22,54,.24),(20,-30,.39)]),
          ('wind-slam',[(27,84,.18),(32,-118,.16),(33,61,.12),(28,-64,.13)])
          ]):
        for j,(f,a,e) in enumerate(items):
            over(page,j*400,i*238,view(body,arm,400,238,act,f,a,e))
    savepic(page,'tmp/audition.png')
