import bpy,os,math,numpy as np
from mathutils import Vector
from rig import action
def savepic(p,file):
    im=bpy.data.images.new('page',width=p.shape[1],height=p.shape[0],alpha=False)
    im.pixels.foreach_set(np.ascontiguousarray(p,dtype='f').ravel())
    im.filepath_raw=os.path.abspath(file);im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def contact(obs,arm,clay=False):
    sc=bpy.context.scene
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='8'
    sh=sc.display.shading;sh.light='STUDIO' if clay else 'FLAT';sh.color_type='SINGLE' if clay else 'TEXTURE'
    sh.show_cavity=clay;sh.show_specular_highlight=clay
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    w,h=515,402
    sc.render.resolution_x=w;sc.render.resolution_y=h
    pixels=[]
    for index,(a,e) in enumerate([(0,.04),(90,.05),(180,.04),(43,.32),(-70,.14),(-163,1.28)]):
        action(arm,None,1)
        obs[1][0].hide_render=index==5
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        inv=rot.inverted()
        p=np.array([(inv@v.co)[:] for ob,_,_ in obs for v in ob.data.vertices])
        mid=rot@Vector((p.min(0)+p.max(0))/2)
        cam.location=mid+ray*5
        cam.rotation_euler=rot.to_euler()
        cam.data.ortho_scale=max(np.ptp(p[:,0]),np.ptp(p[:,1])*w/h)*1.08
        sc.render.filepath=os.path.abspath('tmp/view.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.array(im.pixels[:],dtype='f').reshape(h,w,4)
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.94,.917,.864])*(1-p[:,:,3:])
        p[:,:,3]=1
        pixels.append(p);bpy.data.images.remove(im)
    savepic(np.concatenate([np.concatenate(pixels[3:],axis=1),np.concatenate(pixels[:3],axis=1)],axis=0),'tmp/clay.png' if clay else 'tmp/paint.png')
    bpy.data.objects.remove(cam,do_unlink=True)
    obs[1][0].hide_render=False
def gestures(obs,arm):
    sc=bpy.context.scene
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
    w,h=373,280
    sc.render.engine='BLENDER_WORKBENCH';sc.display.render_aa='5'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w;sc.render.resolution_y=h
    pixels=[]
    for name,frames in [('wind-charge',[10,24,30,31]),('charge',[3,6,8,10]),('dazed',[13,20,26,33]),('run',[4,6,8,10]),('hit',[1,2,5,7])]:
        row=[]
        for frame,a in zip(frames,[84,-102,21,68]):
            action(arm,name,frame)
            angle=math.radians(a)
            ray=Vector((math.sin(angle),-math.cos(angle),.09 if a!=21 else .35)).normalized()
            rot=(-ray).to_track_quat('-Z','Y')
            inv=rot.inverted()
            p=np.array([(inv@v.co)[:] for ob,_,_ in obs for v in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices])
            mid=rot@Vector((p.min(0)+p.max(0))/2)
            cam.location=mid+ray*5;cam.rotation_euler=rot.to_euler()
            cam.data.ortho_scale=max(np.ptp(p[:,0]),np.ptp(p[:,1])*w/h)*1.08
            sc.render.filepath=os.path.abspath('tmp/view.png')
            bpy.ops.render.render(write_still=True)
            im=bpy.data.images.load(sc.render.filepath,check_existing=False)
            p=np.array(im.pixels[:],dtype='f').reshape(h,w,4)
            p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.85,.85,.842])*(1-p[:,:,3:])
            p[:,:,3]=1
            row.append(p);bpy.data.images.remove(im)
        pixels.append(np.concatenate(row,axis=1))
    savepic(np.concatenate(pixels[::-1],axis=0),'tmp/actions.png')
    bpy.data.objects.remove(cam,do_unlink=True)
    action(arm,None,1)
def page(body,crest,arm,proof=False):
    sc=bpy.context.scene
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    sc.render.engine='CYCLES'
    sc.cycles.samples=4 if proof else 9
    sc.cycles.max_bounces=0;sc.cycles.use_denoising=False;sc.cycles.device='CPU'
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    for m in body.data.materials:
        tree=m.node_tree
        tex=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        em=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(tex.outputs[0],em.inputs[0])
        tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    W,H=1600,1024
    scale=1 if proof else 2
    paper=np.ones((H,W,4),dtype='f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.989,.966,.926])-.044*np.exp(-((j-360)/105)**2)[:,:,None]*[.55,.86,1.17]
    paper[441:,:,:3]=[.929,.934,.924]
    paper[440,:,:3]=[.81,.805,.755]
    paper[441:,1280:,:3]=[.878,.907,.928]
    captions=[]
    def shot(x,y,w,h):
        sc.render.resolution_x=w*scale;sc.render.resolution_y=h*scale
        sc.render.filepath=os.path.abspath('tmp/exposure.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        frame=np.array(im.pixels[:],dtype='f').reshape(h*scale,w*scale,4)[::-1].copy()
        bpy.data.images.remove(im)
        frame[:,:,:3]*=frame[:,:,3:]
        p=frame.reshape(h,scale,w,scale,4).mean((1,3))
        area=paper[y:y+h,x:x+w,:3]
        area[:]=area*(1-p[:,:,3:])+p[:,:,:3]
    def draw(x0,x1,y0,y1,a,e,label,act=None,frame=1,show=True):
        crest.hide_render=not show
        action(arm,act,frame)
        deps=bpy.context.evaluated_depsgraph_get()
        angle=math.radians(a)
        ray=Vector((math.sin(angle),-math.cos(angle),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y');inv=rot.inverted()
        pts=[np.array([(inv@v.co)[:] for v in ob.evaluated_get(deps).data.vertices]) for ob in ([body,crest] if show else [body])]
        allv=np.concatenate(pts)
        w=x1-x0;h=y1-y0
        dx,dy,dz=np.ptp(allv,axis=0)
        ppm=min((w-29)/dx,(h-32)/dy)
        center=(allv.min(0)+allv.max(0))/2
        main=y0<400
        if main:
            ppm=min(191.,(w-30)/dx,(h-28)/dy)
            center[1]=allv[:,1].min()+(h/2-18)/ppm
        cam.location=rot@Vector(center)+ray*5
        cam.rotation_euler=rot.to_euler();cam.data.ortho_scale=max(w,h)/ppm
        feet=pts[0]
        uu=(feet[:,0]-center[0])*ppm+w/2+x0
        vv=(center[1]-feet[:,1])*ppm+h/2+y0
        yy=vv.max()-3
        xx=(uu[vv>yy-20].mean() if np.any(vv>yy-20) else x0+w*.5)
        if e<1.0:
            yy=yy-(.1*ppm if e>.11 else 0)
            wd=(.53+.23*abs(math.sin(angle)))*ppm
            paper[:,:,:3]-=.116*np.exp(-((i-xx)/wd)**2-((j-yy)/(.058*ppm))**2)[:,:,None]*[.78,.96,1.14]
            if main:
                for s in [-1,1]:
                    for x,y in [(.286,-.394),(.265,.554)]:
                        foot=inv@Vector((s*x,y,0))
                        u=(foot.x-center[0])*ppm+w/2+x0
                        v=(center[1]-foot.y)*ppm+h/2+y0
                        paper[:,:,:3]-=.188*np.exp(-((i-u)/31)**2-((j-v-2)/5)**2)[:,:,None]*[.78,.93,1]
        shot(x0,y0,w,h)
        captions.append(((x0+x1)/2,407 if main else y1+10,label,main))
    draw(8,285,5,389,0,.042,'FRONT')
    draw(285,822,5,389,90,.045,'SIDE')
    draw(822,1096,5,389,180,.047,'BACK')
    draw(1096,1592,5,389,39,.188,'THREE QUARTERS')
    row1=[('WALK','walk',8,-57,.16),('RUN','run',4,75,.155),('WIND-CHARGE  /  END','wind-charge',31,32,.32),('CHARGE  /  MID','charge',6,62,.22),('SHIELD OFF',None,1,0,.115)]
    row2=[('NOTICE','notice',11,41,.108),('HIT  /  MID','hit',7,-39,.16),('DAZED','dazed',20,21,.23),('REST','rest',23,-62,.238),('LETTER',None,1,-149,1.69)]
    for k,row in enumerate((row1,row2)):
        for l,(label,act,frame,a,e) in enumerate(row):
            draw(320*l,320*l+320,449+k*286,693+k*286,a,e,label,act,frame,l<4)
    body.hide_render=True;crest.hide_render=True
    ink=bpy.data.materials.new('Ink');ink.use_nodes=True
    tree=ink.node_tree;em=tree.nodes.new('ShaderNodeEmission')
    em.inputs[0].default_value=(.087,.063,.081,1)
    tree.links.new(em.outputs[0],tree.nodes['Material Output'].inputs[0])
    for x,y,t,main in captions:
        f=bpy.data.curves.new('caption','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=16.3 if main else 14.5;f.space_character=1.32 if main else 1.2
        obj=bpy.data.objects.new('caption',f);sc.collection.objects.link(obj)
        obj.data.materials.append(ink);obj.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    shot(0,0,W,H)
    savepic(paper[::-1].copy(),'tmp/page.png' if proof else 'out/sheet.png')
def distances(body,crest,arm):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='16'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_cavity=False;sh.show_specular_highlight=False
    sc.render.film_transparent=True;sc.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('Lens',bpy.data.cameras.new('Lens'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='PERSP';cam.data.angle=math.radians(53)
    w=407;h=430
    sc.render.resolution_x=w;sc.render.resolution_y=h
    row=[]
    for mat in body.data.materials:
        tex=next(n for n in mat.node_tree.nodes if n.type=='TEX_IMAGE')
        mat.node_tree.nodes.active=tex
    im=tex.image
    im.scale(512,512)
    for dist,angle,tilt,name,frame in [(4,13,.35,'idle',43),(5,36,.54,'wind-charge',31),(8,-44,.42,'run',7),(12,5,.44,'notice',3)]:
        action(arm,name,frame)
        a=math.radians(angle)
        mid=Vector((0,-.1,.87))
        cam.location=mid+Vector((math.sin(a),-math.cos(a),tilt)).normalized()*dist
        cam.rotation_euler=(mid-cam.location).to_track_quat('-Z','Y').to_euler()
        sc.render.filepath=os.path.abspath('tmp/view.png')
        bpy.ops.render.render(write_still=True)
        pic=bpy.data.images.load(sc.render.filepath,check_existing=False)
        p=np.array(pic.pixels[:],dtype='f').reshape(h,w,4)
        p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.814,.878,.944])*(1-p[:,:,3:])
        p[:,:,3]=1
        row.append(p);bpy.data.images.remove(pic)
    savepic(np.concatenate(row,axis=1),'tmp/distances.png')
    bpy.data.objects.remove(cam,do_unlink=True)
    action(arm,None,1)
