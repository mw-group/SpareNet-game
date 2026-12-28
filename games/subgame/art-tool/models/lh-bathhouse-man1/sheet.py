import bpy, numpy as np, os
from mathutils import Vector
import motion
from math import pi,sin,cos
from pathlib import Path
H,W=1280,1600
ink=(86,40,71)
rose=(142,49,99)
gold=(223,151,59)
paper=(252,246,234)
sc=bpy.context.scene
def readback(path):
    pic=bpy.data.images.load(os.path.abspath('tmp/'+path+'.png'),check_existing=False)
    w,h=pic.size
    p=np.empty(w*h*4,np.float32)
    pic.pixels.foreach_get(p)
    bpy.data.images.remove(pic)
    a=p.reshape(h,w,4)[::-1]
    a[:,:,:3]=linear(a[:,:,:3])*a[:,:,3:]
    return a
def down(p):
    h,w,_=p.shape
    return p.reshape(h//2,2,w//2,2,4).mean((1,3))
def linear(p):
    return np.where(p>.04045,((p+.055)/1.055)**2.4,p/12.92)
def write(file,p):
    h,w=p.shape[:2]
    pic=bpy.data.images.new('Display',w,h,alpha=True,float_buffer=True)
    rgba=np.ones((h,w,4),dtype=np.float32)
    rgba[:,:,:3]=np.clip(p[::-1],0,1)
    pic.pixels.foreach_set(rgba.ravel())
    pic.update()
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    pic.save_render(filepath=os.path.abspath(file),scene=sc)
def typeset(render,hide,labels):
    # render the title and labels on a single plate using Blender's built-in outline font
    hide.hide_render=True
    for txt,x,y,size,spacing,align in labels:
        f=bpy.data.curves.new('caption','FONT')
        f.body=txt;f.size=size/1000;f.align_x=align;f.align_y='CENTER'
        f.space_character=spacing;f.resolution_u=10
        ob=bpy.data.objects.new('lettering',f)
        sc.collection.objects.link(ob)
        ob.location=(x/1000,0,(H-y)/1000)
        ob.rotation_euler=(pi/2,0,0)
    sc.display.shading.color_type='SINGLE'
    render('labels',0,W/1000,W*2,H*2,(W/2000,0,H/2000))
    return down(readback('labels'))[:,:,3]
def make(arm,ob,render):
    motion.sc=sc
    y,x=np.ogrid[:H,:W]
    def blend(c,t):
        f=np.asarray(t)[:,:,None]
        a[:]+=f*(np.array(c)-a)
    def show(p,cx,cy):
        h,w=p.shape[:2];l=int(round(cx-w/2));t=int(round(cy-h/2))
        src=p[max(0,-t):min(h,H-t),max(0,-l):min(w,W-l)]
        out=a[max(0,t):min(t+h,H),max(0,l):min(l+w,W)]
        out[:]=out*(1-src[:,:,3:])+src[:,:,:3]
    def shadow(cx,cy,r=116,d=15):
        for k,off,opacity in [(1,0,.105),(.64,-.5*d,.135)]:
            blend([93,48,50],opacity*np.exp(-((x-cx)/(r*k))**2-((y-cy)/(d*k))**2))
    def ellipse(cx,cy,r,color):
        blend(color,np.clip(.5+r-np.hypot(x-cx,y-cy),0,1))
    a=np.ones((H,W,3),dtype=np.float32)*paper
    a+=np.exp(-((x-826)/930)**2-((y-420)/450)**2)[:,:,None]*4
    a[810:]=[244,232,231]
    a[810:]+=np.exp(-((y[810:]-1044)/176)**2)[:,:,None]*6
    a[:9]=ink;a[9:13]=gold
    a[86:88,48:-48]=[227,210,185]
    a[809:811]=[223,202,196]
    for i in range(5):ellipse(69+13*sin(2*pi*i/5),49-13*cos(2*pi*i/5),10.5,rose)
    ellipse(69,49,6,gold)
    a[32:67,313:315]=[207,171,145]
    labels=[('Koume',107,49,59,1.01,'LEFT'),('BATHHOUSE GUEST',342,51,23,1.21,'LEFT'),('TABLE TENNIS     /     CHARACTER STUDY',1549,51,21,1.23,'RIGHT')]
    for i,(angle,cx,desc) in enumerate([(0,224,'Front'),(90,589,'Profile'),(180,951,'Back'),(-36,1350,'Three-quarter')]):
        shadow(cx,727)
        labels.append((desc,cx,767,32,1.03,'CENTER'))
    for i in range(6):
        cx=146+i*262;shadow(cx,1195,87,11)
    a=linear(a/255)
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    for i,(angle,cx) in enumerate([(0,224),(90,589),(180,951),(-36,1350)]):
        render('view'+str(i),angle,1.607,720,1320,(0,0,.748),[2.4,1,2.4,5][i])
        show(down(readback('view'+str(i))),cx,417)
    motion.prepare(arm)
    for i,(act,t,angle,pitch) in enumerate([('ready',.3,-11,5),('serve',.28,-15,4),('fore',.49,26,7),('back',.33,214,6),('smash',.266,14,6),('cheer',.32,-32,6)]):
        motion.pose(arm,act,t)
        m=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        pts=np.array([p.co[:] for p in m.data.vertices])
        center=Vector((pts.min(0)+pts.max(0))/2)
        render('play'+str(i),angle,2.2,960,960,center,pitch)
        plate=readback('play'+str(i))
        indexes=np.where(plate[:,:,3]>.012)
        plate=plate[indexes[0].min():indexes[0].max()+1,indexes[1].min():indexes[1].max()+1]
        # uniform screen scale, big poses fit their cells
        h,w=plate.shape[:2];scale=min(237/w,345/h,.55)
        dh,dw=round(h*scale),round(w*scale)
        def resize_axis(p,count,axis):
            length=p.shape[axis]
            d=length/count
            x=np.arange(count)*d
            filt=np.clip(np.minimum(np.arange(length)+1,x[:,None]+d)-np.maximum(np.arange(length),x[:,None]),0,1)/d
            return np.moveaxis(np.tensordot(filt,p,axes=(1,axis)),0,axis)
        panel=resize_axis(resize_axis(plate,dh,0),dw,1)
        cx=146+i*262
        show(panel,cx,1189-dh/2-(15 if act=='cheer' else 0))
        labels.append((act.upper(),cx,1234,23,1.26,'CENTER'))
    alpha=typeset(render,ob,labels)
    blend(linear(np.array(ink)/255),alpha)
    write('out/sheet.png',a)
