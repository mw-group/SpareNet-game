import bpy, numpy as np, os
from math import sin,cos,radians
from mathutils import Vector
from sheet import emission
from rig import action
def savepic(p,path):
    h,w=p.shape[:2]
    im=bpy.data.images.new('proof',width=w,height=h,alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(p[::-1],dtype='f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def studio(body,samples=4):
    sc=bpy.context.scene
    sc.render.engine='CYCLES';sc.cycles.device='CPU'
    sc.cycles.samples=samples;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100;sc.render.dither_intensity=.35
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    emission(body)
    def shot(w,h,a,e=.02,focus=(0,0,.852),span=1.81,dist=0):
        angle=radians(a)
        ray=Vector((sin(angle),-cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        cam.location=Vector(focus)+ray*(dist or 5)
        cam.rotation_euler=rot.to_euler()
        cam.data.type='PERSP' if dist else 'ORTHO'
        if dist:cam.data.lens=36*dist/span
        else:cam.data.ortho_scale=span
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        pixels=np.empty(4*w*h,dtype='f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        frame=pixels.reshape(h,w,4)[::-1].copy()
        frame[:,:,:3]*=frame[:,:,3:]
        return frame
    return shot
def proof(body,arm,full=False):
    shot=studio(body)
    def strip(name,chunks):
        p=np.concatenate(chunks,axis=1)
        p[:,:,:3]+=np.array([.956,.928,.869])*(1-p[:,:,3:])
        p[:,:,3]=1
        savepic(p,'tmp/'+name+'.png')
    strip('faces',[shot(548,528,a,0,(0,-.024,1.46),.676,1.7) for a in [0,45,90]])
    if full:
        strip('proof',[shot(531,753,a,e) for a,e in [(0,.02),(-90,.03),(180,.04),(-34,.088)]])
        strip('poses',[shot(492,656,a,.1,(0,-.04,.852),1.88) for act,i,a in [('idle',1,0),('talk',5,32),('wave',9,0)] if not action(arm,act,i)])
    else:strip('back',[shot(480,455,a,.18,(0,0,1.466),.619) for a in [-25,-117,177]])
def page(body,arm):
    sc=bpy.context.scene
    shot=studio(body,9)
    W,H=1600,1252
    paper=np.ones((H,W,4),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.982,.957,.911])-.043*np.exp(-((j-680)/172)**2)[:,:,None]*[.54,.89,1.12]
    paper[773:,:,:3]=[.908,.919,.908]
    paper[772,:,:3]=[.805,.784,.73]
    def over(x,y,p):
        h,w=p.shape[:2];area=paper[y:y+h,x:x+w,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    def draw(l,r,top,bottom,a,e,label,act,frame,ppm=0):
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=radians(a)
        ray=Vector((sin(angle),-cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        pts=np.array([(rot.inverted()@v.co)[:] for v in body.evaluated_get(deps).data.vertices])
        w=r-l;h=bottom-top
        dx,dy,dz=np.ptp(pts,axis=0)
        if not ppm:ppm=min((w-11)/dx,(h-22)/dy,199)
        assert dx*ppm < w-1,(label,ppm*dx,w)
        center=(pts.min(0)+pts.max(0))/2
        center[1]=pts[:,1].min()+(h/2-18)/ppm
        camfocus=rot@Vector(center)
        s=2
        p=shot(w*s,h*s,a,e,camfocus,max(w,h)/ppm)
        # Ground the actual projected boot soles.
        feet=pts
        uu=(feet[:,0]-center[0])*ppm+w/2+l
        vv=(center[1]-feet[:,1])*ppm+h/2+top
        yy=vv.max()-2
        xx=uu[vv>yy-11].mean()
        paper[:,:,:3]-=.146*np.exp(-((i-xx)/(.354*ppm))**2-((j-yy)/(.033*ppm))**2)[:,:,None]*[.75,.99,1.19]
        for sign in [-1,1]:
            pv=rot.inverted()@Vector((sign*.138,-.062,.002))
            x=(pv.x-center[0])*ppm+w/2+l
            y=(center[1]-pv.y)*ppm+h/2+top
            paper[:,:,:3]-=.201*np.exp(-((i-x)/((.111+.042*sin(angle)**2)*ppm))**2-((j-y-2)/(.018*ppm))**2)[:,:,None]*[.83,.93,1]
        over(l,top,p.reshape(h,s,w,s,4).mean((1,3)))
        captions.append(((l+r)/2,733 if top<50 else 1213,label))
    captions=[]
    draw(4,434,3,711,0,.04,'FRONT','idle',1,391)
    draw(434,730,3,711,90,.045,'SIDE','idle',1,391)
    draw(730,1160,3,711,180,.04,'BACK','idle',1,391)
    draw(1160,1598,3,711,-36,.091,'THREE QUARTERS','idle',1,391)
    action(arm,None,1)
    p=shot(834,784,14,.012,(0,-.047,1.45),.656,1.7)
    over(12,795,p.reshape(392,2,417,2,4).mean((1,3)))
    captions.append((220,1213,'BERTHE'))
    draw(431,643,799,1165,-19,.08,'IDLE','idle',73)
    draw(644,886,799,1165,-30,.096,'TALK  /  01','talk',4)
    draw(887,1123,799,1165,62,.11,'TALK  /  02','talk',23)
    draw(1124,1353,799,1165,14,.053,'WAVE  /  01','wave',10)
    draw(1354,1597,799,1165,-128,.1,'WAVE  /  02','wave',24)
    body.hide_render=True
    m=bpy.data.materials.new('Ink');m.use_nodes=True
    tree=m.node_tree
    em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.106,.084,.067,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=17;f.space_character=1.36
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    cam=sc.camera
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    sc.render.resolution_x=W*2;sc.render.resolution_y=H*2
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    pixels=np.empty(4*W*H*4,dtype='f');im.pixels.foreach_get(pixels)
    frame=pixels.reshape(H*2,W*2,4)[::-1].copy()
    frame[:,:,:3]*=frame[:,:,3:]
    over(0,0,frame.reshape(H,2,W,2,4).mean((1,3)))
    bpy.data.images.remove(im)
    savepic(paper,'out/sheet.png')
def game(body,arm):
    im=next(n.image for n in body.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    im.scale(512,512)
    action(arm,'idle',1)
    shot=studio(body,7)
    p=np.concatenate([shot(392,640,a,.04,(0,-.064,.87),d*1.04,d) for a,d in [(0,2),(45,2),(-90,2),(0,20)]],1)
    p[:,:,:3]+=(1-p[:,:,3:])*[.75,.809,.707]
    p[:,:,3]=1
    savepic(p,'tmp/distance.png')
    p=np.concatenate([shot(483,470,a,0,(0,-.04,1.46),.663,1.7) for a in [0,-45,-90]],1)
    p[:,:,:3]+=(1-p[:,:,3:])*[.96,.93,.881]
    p[:,:,3]=1
    savepic(p,'tmp/head512.png')
