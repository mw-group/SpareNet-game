import bpy,os,math
from mathutils import Vector
import numpy as np
import rig,sheet
def savepic(ar,path):
    h,w=ar.shape[:2]
    im=bpy.data.images.new('sheet',width=w,height=h,alpha=False,float_buffer=False)
    im.pixels.foreach_set(np.ascontiguousarray(ar,dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format="PNG";im.save()
    bpy.data.images.remove(im)
def begin(body,samples=4):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=samples
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    sheet.emission(body)
def view(ar,w,h,angle,scale,mid=(0,0,.7),e=.03,pose=None,f=1,dist=0,bg=(.83,.813,.758)):
    rig.action(ar,pose,f)
    sc=bpy.context.scene;cam=sc.camera
    a=math.radians(angle)
    ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
    cam.location=Vector(mid)+ray*(dist or 5)
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    cam.data.type='PERSP' if dist else 'ORTHO'
    if dist:cam.data.angle=2*math.atan(scale*.5/dist)
    else:cam.data.ortho_scale=scale
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=os.path.abspath('tmp/frame.png')
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    p=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(p);bpy.data.images.remove(im)
    p=p.reshape(h,w,4)
    p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array(bg)*(1-p[:,:,3:])
    p[:,:,3]=1
    return p
def proof(ar,body,poses=True):
    begin(body)
    def show(path,panels):savepic(np.concatenate(panels,axis=1),path)
    show('tmp/proof.png',[view(ar,432,720,a,1.49) for a in (0,90,180,-42)])
    show('tmp/heads.png',[view(ar,520,520,a,.612,(0,-.02,1.106),.025,dist=1.7) for a in (0,45,90)])
    if poses:
        show('tmp/poses.png',[view(ar,348,554,a,1.55,pose=m,f=f,e=.1) for a,m,f in [(0,'idle',24),(-20,'talk',9),(51,'talk',44),(0,'wave',8),(-24,'wave',24)]])

def game(ar,body):
    """Inspect mobile mip and unlit walk-up distance before making the full sheet."""
    img=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    half=img.copy();half.scale(512,512)
    node=next(n for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    node.image=half
    row=[]
    for a in (0,-45,-90):row.append(view(ar,438,480,a,.605,(0,-.02,1.112),.03,dist=1.7))
    savepic(np.concatenate(row,1),'tmp/mip.png')
    row=[]
    for angle,dist in [(0,2),(-40,2),(92,3),(165,4),(0,10),(0,20)]:
        row.append(view(ar,284,544,angle,.92*dist,(0,0,.738),.15,'idle',29,dist,(.7,.776,.61)))
    savepic(np.concatenate(row,1),'tmp/game.png')
    node.image=img
    bpy.data.images.remove(half)

def page(ar,body):
    """Make the turnaround from the reimported GLB. Only emission, no lighting."""
    sc=bpy.context.scene
    w,h=1600,1220
    sc.cycles.samples=12
    sc.render.dither_intensity=.36
    paper=np.ones((h,w,4),'f')
    j,i=np.ogrid[:h,:w]
    paper[:,:,:3]=np.array([.986,.967,.928])-.057*np.exp(-((j-698)/172)**2)[:,:,None]*[.54,.89,1.12]
    paper[792:,:,:3]=[.915,.922,.904]
    paper[791,:,:3]=[.81,.802,.759]
    labels=[]
    def get(w,h):
        K=2
        sc.render.resolution_x=w*K;sc.render.resolution_y=h*K
        sc.render.filepath=os.path.abspath('tmp/print.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.empty(4*w*h*K*K,'f')
        im.pixels.foreach_get(p);bpy.data.images.remove(im)
        p=p.reshape(h*K,w*K,4)[::-1].copy()
        p[:,:,:3]*=p[:,:,3:]
        return p.reshape(h,K,w,K,4).mean((1,3))
    def over(x,y,p):
        dy,dx=p.shape[:2]
        area=paper[y:y+dy,x:x+dx,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    def draw(left,width,angle,e,caption,mode=None,frame=1,portrait=False):
        rig.action(ar,mode,frame)
        cam=sc.camera
        a=math.radians(angle)
        ray=Vector((math.sin(a),-math.cos(a),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        points=np.array([(inv@v.co)[:] for v in body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
        cam.rotation_euler=rot.to_euler()
        mid=(points.min(0)+points.max(0))/2
        cam.data.type='ORTHO'
        if portrait:
            y=792;height=428
            cam.data.type='PERSP';cam.data.angle=2*math.atan(.48/3.4)
            cam.location=Vector((0,-.04,1.065))+ray*1.7
            over(left,y,get(width,height));return
        if not mode:
            ppm=463
            y=12;height=723
            mid[1]=.695
        else:
            y=811;height=348
            ppm=min(231,(width-8)/np.ptp(points[:,0]))
            mid[1]=.685
        cam.location=rot@Vector(mid)+ray*5
        cam.data.ortho_scale=max(width,height)/ppm
        def shade(x,y,rx,ry,op):
            paper[:,:,:3]-=op*np.exp(-((i-x)/rx)**2-((j-y)/ry)**2)[:,:,None]*[.78,.94,1.13]
        def project(p):
            x,z,d=(inv@Vector(p))
            return left+width/2+(x-mid[0])*ppm,y+height/2-(z-mid[1])*ppm
        fac=ppm/463
        X,Y=project((0,-.04,0))
        shade(X,Y+2*fac,128*fac,14*fac,.113)
        for side in [-1,1]:
            X,Y=project((side*.087,-.051,0))
            shade(X,Y+1*fac,(40+19*math.sin(a)**2)*fac,6*fac,.25 if not mode else .165)
        X,Y=project((.311,-.098,0))
        shade(X,Y+1*fac,14*fac,4*fac,.16)
        p=get(width,height)
        assert not np.any(p[:,[0,-1],3]>.4),(caption,points.min(0),points.max(0))
        over(left,y,p)
        labels.append((left+width/2,747 if not mode else 1181,caption))
    for k,(a,e,label) in enumerate([(0,.037,'FRONT'),(-90,.043,'SIDE'),(180,.039,'BACK'),(-36,.09,'THREE QUARTERS')]):
        draw(k*400,400,a,e,label)
    draw(0,436,-7,.042,'',portrait=True)
    paper[792:,436,:3]=[.82,.811,.779]
    for k,(a,e,label,mode,f) in enumerate([(-4,.08,'IDLE','idle',34),(18,.098,'TALK  /  01','talk',10),
                (-39,.11,'TALK  /  02','talk',46),(11,.075,'WAVE  /  01','wave',8),(-28,.085,'WAVE  /  02','wave',23)]):
        draw(441+k*230,230,a,e,label,mode,f)
    body.hide_render=True
    ink=bpy.data.materials.new('Ink');ink.use_nodes=True
    tree=ink.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.113,.075,.086,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,label in labels:
        font=bpy.data.curves.new('Title','FONT')
        font.body=label;font.align_x='CENTER';font.align_y='CENTER'
        font.size=18 if y<800 else 16;font.space_character=1.36
        obj=bpy.data.objects.new('Title',font);sc.collection.objects.link(obj)
        obj.data.materials.append(ink);obj.location=(x-w/2,h/2-y,0)
    cam=sc.camera
    cam.location=(0,0,32);cam.rotation_euler=(0,0,0)
    cam.data.ortho_scale=w;cam.data.type='ORTHO'
    sc.cycles.samples=6
    over(0,0,get(w,h))
    savepic(paper[::-1].copy(),'out/sheet.png')
