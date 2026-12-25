import bpy, os, math
import numpy as np
from mathutils import Vector
import sheet,rig,paint
def setup(obj,samples):
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.samples=samples;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
    sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    sheet.emission(obj)
    return sc,cam
def shoot(w,h,ang,tilt,center,ppm,dist=0,scale=1):
    sc=bpy.context.scene;cam=sc.camera
    a=math.radians(ang)
    ray=Vector((math.sin(a),-math.cos(a),tilt)).normalized()
    rot=(-ray).to_track_quat('-Z','Y')
    cam.location=Vector(center)+ray*(dist if dist else 5)
    cam.rotation_euler=rot.to_euler()
    px=max(w,h)/ppm
    cam.data.type='PERSP' if dist else 'ORTHO'
    if dist:cam.data.lens=36*dist/px
    else:cam.data.ortho_scale=px
    sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
    sc.render.filepath=os.path.abspath('tmp/view.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    pixels=np.empty(4*w*h*scale**2,dtype='f')
    im.pixels.foreach_get(pixels)
    bpy.data.images.remove(im)
    frame=pixels.reshape(h*scale,w*scale,4)[::-1].copy()
    frame[:,:,:3]*=frame[:,:,3:]*255
    return frame.reshape(h,scale,w,scale,4).mean((1,3))
def flat(p):
    return p[:,:,:3]+(1-p[:,:,3:])*[238,230,211]
def preview(o,arm):
    setup(o,5)
    paint.write(np.concatenate([flat(shoot(526,493,a,.025,[0,-.01,1.36],761,1.7)) for a in (-90,-45,0,45,90)],1),'tmp/faces.png')
    paint.write(np.concatenate([flat(shoot(w,706,a,.05,[0,0,.82],400)) for w,a in [(525,0),(360,-90),(525,180),(480,-38)]],1),'tmp/proof.png')
    tiles=[]
    for a,f,i in [('idle',16,0),('talk',7,32),('wave',9,0)]:
        rig.action(arm,a,f)
        tiles.append(flat(shoot(455,650,i,.06,[0,-.018,.816],366)))
    paint.write(np.concatenate(tiles,1),'tmp/poses.png')

def distance(obj,arm):
    tex=next(n for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    full=tex.image
    mip=full.copy();mip.scale(512,512);tex.image=mip
    rig.action(arm,'idle',7)
    shots=[]
    for a,dist in [(0,2),(37,2),(-90,2),(155,4),(0,20)]:
        p=shoot(321,515,a,.035,[0,0,.852],512/dist,dist)
        shots.append(p[:,:,:3]+(1-p[:,:,3:])*[180,199,165])
    paint.write(np.concatenate(shots,1),'tmp/range.png')
    tex.image=full;rig.action(arm,None,1)

def page(obj,arm,proof=False):
    sc=bpy.context.scene
    sc.cycles.samples=6 if proof else 15
    scale=1 if proof else 2
    w,h=1600,1120
    paper=np.zeros((h,w,3),dtype='f')
    j,i=np.ogrid[:h,:w]
    paper[:]=[250,244,232]-11*np.exp(-((j-606)/184)**2)[:,:,None]*[.53,.86,1.21]
    paper[700:]=[234,236,231]
    paper[699]=[206,197,180]
    labels=[]
    def over(x,y,p):
        a=paper[y:y+p.shape[0],x:x+p.shape[1]]
        a[:]=a*(1-p[:,:,3:])+p[:,:,:3]
    def draw(x0,x1,angle,e,label,clip=None,f=1):
        rig.action(arm,clip,f)
        deps=bpy.context.evaluated_depsgraph_get()
        a=math.radians(angle)
        ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        pts=np.array([(inv@v.co)[:] for v in obj.evaluated_get(deps).data.vertices])
        mid=(pts.min(0)+pts.max(0))*.5
        tw=x1-x0
        top,th=(716,350) if clip else (8,634)
        ppm=min((tw-10)/np.ptp(pts[:,0]),(th-16)/np.ptp(pts[:,1]))
        ppm=min(ppm,198 if clip else 350)
        baseline=1047 if clip else 612
        mid[1]=pts[:,1].min()+(baseline-top-th/2)/ppm
        xx=(x1+x0)/2
        for sign in [-1,0,1]:
            xx0=xx;yy=baseline-1
            if sign:
                foot=inv@Vector((sign*(.145 if clip else .112),-.072,.012))
                xx0+=(foot.x-mid[0])*ppm;yy+=(pts[:,1].min()-foot.y)*ppm+3
            radius=(.13+.05*math.sin(a)**2 if sign else .34)*ppm
            paper[:]-=(44 if sign else 25)*np.exp(-((i-xx0)/radius)**2-((j-yy)/((.018 if sign else .027)*ppm))**2)[:,:,None]*[.74,.9,1]
        over(x0,top,shoot(tw,th,angle,e,rot@Vector(mid),ppm,scale=scale))
        labels.append((xx,1083 if clip else 658,label))
    draw(3,454,0,.035,'FRONT')
    draw(454,739,-90,.042,'SIDE')
    draw(739,1185,180,.035,'BACK')
    draw(1185,1599,-37,.095,'THREE QUARTERS')
    rig.action(arm,None,1)
    p=shoot(373,355,-9,.027,[0,-.032,1.374],561,1.7,scale)
    over(0,708,p)
    labels.append((186,1083,'SIGNE'))
    draw(373,582,-7,.09,'IDLE','idle',20)
    draw(582,863,-26,.08,'TALK  /  01','talk',7)
    draw(863,1128,27,.135,'TALK  /  02','talk',52)
    draw(1128,1353,6,.07,'WAVE  /  01','wave',9)
    draw(1353,1600,35,.062,'WAVE  /  02','wave',23)
    obj.hide_render=True
    m=bpy.data.materials.new('Captions');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.121,.086,.069,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in labels:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=16.5;f.space_character=1.39
        ob=bpy.data.objects.new('label',f);sc.collection.objects.link(ob)
        ob.data.materials.append(m);ob.location=(x-w/2,h/2-y,0)
    cam=sc.camera;cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=w
    # Camera looks along the negative Z axis for lettering
    sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
    sc.render.filepath=os.path.abspath('tmp/lettering.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    buf=np.empty(w*h*scale**2*4,dtype='f')
    im.pixels.foreach_get(buf)
    frame=buf.reshape(h*scale,w*scale,4)[::-1].copy()
    frame[:,:,:3]*=frame[:,:,3:]*255
    over(0,0,frame.reshape(h,scale,w,scale,4).mean((1,3)))
    paint.write(paper,'tmp/layout.png' if proof else 'out/sheet.png')
