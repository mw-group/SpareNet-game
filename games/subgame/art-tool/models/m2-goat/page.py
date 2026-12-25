"""Unlit ortho sheet, rendered from the reimported shipping file."""
import bpy,math,os,numpy as np
import display
from mathutils import Vector
from rig import action
def sheet(obj,arm,savepic):
    sc,cam=display.setup()
    sc.display.render_aa='16'
    W,H=1600,1232
    paper=np.ones((H,W,4),'f')
    j,i=np.ogrid[:H,:W]
    paper[:,:,:3]=np.array([.984,.96,.918])-.044*np.exp(-((j-532)/158)**2)[:,:,None]*[.63,.94,1.14]
    paper[610:,:,:3]=[.916,.922,.908]
    paper[610:,:555,:3]=[.947,.919,.876]
    paper[609,:,:3]=[.826,.793,.744]
    paper[610:,554,:3]=[.826,.793,.744]
    captions=[]
    def put(x,y,w,h,s=2):
        p=display.shot(sc,w*s,h*s)
        p[:,:,:3]*=p[:,:,3:]
        p=p.reshape(h,s,w,s,4).mean((1,3))
        part=paper[y:y+h,x:x+w,:3]
        part[:]=part*(1-p[:,:,3:])+p[:,:,:3]
    def addshadow(x,y,rx,ry,depth):
        x0=int(max(0,x-rx*3));x1=int(min(W,x+rx*3))
        y0=int(max(0,y-ry*3));y1=int(min(H,y+ry*3))
        fall=np.exp(-((i[:,x0:x1]-x)/rx)**2-((j[y0:y1]-y)/ry)**2)
        paper[y0:y1,x0:x1,:3]-=depth*fall[:,:,None]*[.72,.95,1.2]
    def frame(box,a,e,label,act=None,num=1,ppm=None):
        x,y,w,h=box
        action(arm,act,num)
        pts,center=display.camera(cam,obj,a,e)
        if ppm is None:ppm=min((w-20)/np.ptp(pts[:,0]),(h-18)/np.ptp(pts[:,1]))
        cam.data.ortho_scale=max(w,h)/ppm
        px=lambda u:x+w*.5+(u-center[0])*ppm
        py=lambda v:y+h*.5-(v-center[1])*ppm
        bottom=py(pts[:,1].min())
        if act not in ['hop','run']:
            addshadow(x+w/2,bottom-4,w*.39,10 if not act else 6,.10)
            base=np.array([v.co[:] for v in obj.data.vertices])
            for s in (-1,1):
                for r in (-1,1):
                    ids=(base[:,0]*s>0)&(base[:,1]*r>0)&(base[:,2]<.019)
                    foot=pts[ids];mid=foot[:,0].mean();height=foot[:,1].min()
                    gap=bottom-py(height)
                    addshadow(px(mid),py(height)-1,.086*ppm,ppm*.014,.166*math.exp(-max(0,gap-.04*ppm)/(.044*ppm)))
        else:
            addshadow(x+w/2,y+h-5,w*.32,6,.08)
        if act=='hop':
            cam.data.ortho_scale*=1.075
            cam.location-=cam.rotation_euler.to_quaternion()@Vector((0,.064,0))
        put(x,y,w,h)
        captions.append((x+w/2,y+h+17,label))
    frame((8,6,300,557),0,.028,'FRONT',ppm=414)
    frame((308,6,518,557),90,.029,'SIDE',ppm=414)
    frame((826,6,280,557),180,.03,'BACK',ppm=414)
    frame((1106,6,485,557),34,.10,'THREE QUARTERS',ppm=414)
    # close-up
    action(arm,None,1)
    display.camera(cam,obj,8,-.023)
    cam.location=Vector((0,-.43,.907))+cam.rotation_euler.to_quaternion()@Vector((0,0,5))
    cam.data.ortho_scale=.726
    put(0,610,554,H-610)
    frame((559,625,281,244),-22,.123,'IDLE','idle',37)
    frame((840,625,405,244),-71,.09,'GRAZE','graze',75)
    frame((1245,625,349,244),64,.115,'WALK','walk',9)
    frame((560,933,275,243),-69,.11,'RUN  /  01','run',3)
    frame((835,933,277,243),100,.125,'RUN  /  02','run',10)
    frame((1112,933,203,243),-22,.105,'TALK','talk',4)
    frame((1315,933,278,243),-57,.128,'HOP','hop',11)
    obj.hide_render=True
    # Use Blender's own font and a single transparent caption plate
    sc.display.shading.color_type='SINGLE'
    sc.display.shading.single_color=(.114,.089,.072)
    for x,y,t in captions:
        f=bpy.data.curves.new('Small cap','FONT')
        f.body=t;f.align_x='CENTER';f.align_y='CENTER'
        f.size=17 if y<610 else 15.5;f.space_character=1.37
        o=bpy.data.objects.new('Caption',f);sc.collection.objects.link(o)
        o.location=(x-W/2,H/2-y,0)
    cam.location=(0,0,25);cam.rotation_euler=(0,0,0);cam.data.ortho_scale=W
    put(0,0,W,H,1)
    savepic(paper[::-1],'out/sheet.png')
