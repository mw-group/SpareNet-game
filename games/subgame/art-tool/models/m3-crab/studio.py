import bpy,os,numpy as np,math
from mathutils import Vector
import rig
from atlas import save
def film(arm,model,lid,quick):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.render_aa='5' if quick else '16'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_cavity=False;sh.show_specular_highlight=False;sh.show_backface_culling=True
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_percentage=100
    cam=bpy.data.objects.new('view',bpy.data.cameras.new('view'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO'
    def shot(w,h):
        sc.render.resolution_x=w;sc.render.resolution_y=h
        sc.render.filepath=os.path.abspath('tmp/frame.png')
        bpy.ops.render.render(write_still=True)
        im=bpy.data.images.load(sc.render.filepath,check_existing=False)
        pixels=np.empty(4*w*h,dtype='f')
        im.pixels.foreach_get(pixels)
        bpy.data.images.remove(im)
        frame=pixels.reshape(h,w,4)[::-1].copy()
        return frame
    def scene(w,h,a,e,clip='idle',frame=16,shield=True,dist=None):
        rig.action(arm,clip,frame);lid.hide_render=not shield
        ang=math.radians(a);ray=Vector((math.sin(ang),-math.cos(ang),e)).normalized()
        rot=(-ray).to_track_quat('-Z','Y')
        deps=bpy.context.evaluated_depsgraph_get()
        pts=np.array([(rot.inverted()@v.co)[:] for ob in ([model,lid] if shield else [model]) for v in ob.evaluated_get(deps).data.vertices])
        center=(pts.min(0)+pts.max(0))/2
        ppm=min((w-18)/np.ptp(pts[:,0]),(h-20)/np.ptp(pts[:,1]))
        cam.data.ortho_scale=max(w,h)/ppm
        cam.location=rot@Vector(center)+ray*(dist or 7.5)
        cam.data.type='PERSP' if dist else 'ORTHO'
        cam.data.angle=math.radians(56)
        cam.rotation_euler=rot.to_euler()
        return shot(w,h),ppm,center,rot
    def proof(rows,filename,w=389,h=328):
        strip=[]
        for row in rows:
            shots=[]
            for args in row:
                p=scene(w,h,*args)[0]
                p[:,:,:3]=p[:,:,:3]*p[:,:,3:]+np.array([.98,.95,.89])*(1-p[:,:,3:])
                p[:,:,3]=1
                shots.append(p)
            strip.append(np.hstack(shots))
        save(np.vstack(strip)[::-1].copy(),'tmp/'+filename+'.png')
    if quick:
        proof([[(0,.157,"idle",f) for f in row] for row in [(1,9,21,30,37),(43,48,55,62,69)]]+[[(a,.31,"sweep",8) for a in row] for row in [(-51,-40,-27,-19,-10),(0,10,18,25,34)]]+[[(-34,.3,"idle",f) for f in (1,13,38,47,62)]],"choices",302,236)
        proof([[(a,e,"sweep",f) for a,e in [(0,.11),(-64,.23),(19,.31),(-11,1.44)]] for f in (3,6,8,12,15)],"attack",310,259)
        proof([[(0,.093,"idle",17),(-41,.24,"idle",17)],[(84,.15,"hide",6),(170,.012,"idle",16)]],"close",765,657)
        proof([
            [(0,.08,'idle',16),(90,.09,'idle',16),(180,.088,'idle',16),(-37,.195,'idle',16)],
            [(0,.15,'hide',12),(-14,.17,'walk',1),(-12,.14,'notice',8),(-22,.219,'dazed',14)],
            [(30,.272,'wind-sweep',25),(-7,.34,'sweep',8),(24,.146,'hit',4),(0,.16,'idle',16,False)]],'try')
        proof([[(a,e,act,f) for a,e in [(0,.12),(90,.11),(-48,.33),(30,.487)]] for act,f in [('hide',21),('dazed',29),('notice',9),('rest',19),('walk',11)]],'trouble',320,258)
    else:
        original=next(n.image for n in model.data.materials[0].node_tree.nodes if n.type=="TEX_IMAGE")
        small=original.copy();small.scale(512,512)
        for m in model.data.materials:
            next(n for n in m.node_tree.nodes if n.type=="TEX_IMAGE").image=small
        proof([[(a,e,"idle",17,True,d) for a,d in [(0,4),(-28,6),(19,9),(0,12)]] for e in (.19,.42)],"distance",404,445)
        for m in model.data.materials:
            next(n for n in m.node_tree.nodes if n.type=="TEX_IMAGE").image=original
        page(arm,model,lid,cam,shot,scene)
    rig.action(arm,None,1)
    bpy.data.objects.remove(cam,do_unlink=True)

def page(arm,model,lid,cam,shot,scene):
    # Contact shadows are confined to the paper behind the silhouette.
    # The model's pixels are the flat texture, including inside the box.
    W,H=1600,1200
    paper=np.ones((H,W,4),dtype=np.float32)
    yy,xx=np.ogrid[:H,:W]
    paper[:,:,:3]=[.985,.962,.917]-.043*np.exp(-((yy-383)/124)**2)[:,:,None]*[.52,.89,1.12]
    paper[460:,:,:3]=[.919,.928,.897]
    paper[806:,:,:3]=[.97,.943,.878]
    paper[[459,805],:,:3]=[.812,.792,.729]
    captions=[]
    def over(x,y,p):
        h,w=p.shape[:2]
        rect=paper[y:y+h,x:x+w,:3]
        rect[:]=rect*(1-p[:,:,3:])+p[:,:,:3]*p[:,:,3:]
    def panel(left,right,top,base,angle,e,name,clip,frame,show=True):
        w=right-left;h=base-top
        p,ppm,mid,rot=scene(w*2,h*2,angle,e,clip,frame,show)
        def shadow(dx,dy,sx,sy,t):
            edge=np.exp(-((xx-left-dx)/sx)**2-((yy[top:base+20]-top-dy)/sy)**2)
            paper[top:base+20,:,:3]-=edge[:,:,None]*[.79*t,.98*t,1.12*t]
        deps=bpy.context.evaluated_depsgraph_get()
        inv=rot.inverted()
        pts=np.array([(inv@v.co)[:] for v in model.evaluated_get(deps).data.vertices])
        feet=np.array([v.co[:] for v in model.evaluated_get(deps).data.vertices])
        loc=feet[:,2]<max(.06,feet[:,2].min()+.1)
        ground=(pts[loc]-mid)*ppm*.5
        shadow(.5*w,.5*h-np.min(ground[:,1])-5,w*.303,h*.029,.142)
        for n in np.where(loc)[0]:
            foot=(pts[n]-mid)*ppm*.5
            shadow(.5*w+foot[0],.5*h-foot[1]+1,.061*w,3.8,.023)
        p[:,:,:3]*=p[:,:,3:]
        p=p.reshape(h,2,w,2,4).mean((1,3))
        p[:,:,:3]/=np.maximum(p[:,:,3:],.001)
        over(left,top,p)
        captions.append(((left+right)/2,base+22,name))
    panel(9,381,15,397,0,.172,'FRONT','idle',62)
    panel(388,804,59,397,90,.083,"SIDE",'idle',17)
    panel(812,1161,24,397,180,.044,'BACK','idle',17)
    panel(1169,1592,32,397,-33,.359,'THREE QUARTERS','idle',12)
    panel(14,342,481,745,-21,.17,'WALK','walk',5)
    panel(353,645,481,745,1,.086,'HIDE','hide',22)
    panel(659,957,481,745,-22,.17,'DAZED','dazed',9)
    panel(969,1277,481,745,-31,.198,'NOTICE','notice',8)
    panel(1291,1586,481,745,23,.212,'HIT','hit',5)
    panel(12,422,833,1140,32,.29,'WIND-SWEEP   /   25','wind-sweep',25)
    panel(429,862,833,1140,-24,.235,'SWEEP   /   08','sweep',8)
    panel(875,1205,833,1140,18,.128,'REST','rest',22)
    panel(1211,1585,833,1140,0,.156,'NO SHIELD','idle',55,False)
    sc=bpy.context.scene
    model.hide_render=lid.hide_render=True
    m=bpy.data.materials.new('ink');m.diffuse_color=(.095,.076,.059,1)
    for x,y,text in captions:
        f=bpy.data.curves.new('type','FONT');f.body=text;f.align_x='CENTER';f.align_y='CENTER'
        f.size=16 if y>440 else 17;f.space_character=1.32
        obj=bpy.data.objects.new('type',f);sc.collection.objects.link(obj)
        obj.data.materials.append(m);obj.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,20);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    sc.display.shading.color_type='MATERIAL'
    cap=shot(W*2,H*2)
    cap[:,:,:3]=[.338,.288,.243]
    over(0,0,cap.reshape(H,2,W,2,4).mean((1,3)))
    save(paper[::-1].copy(),'out/sheet.png',False)
