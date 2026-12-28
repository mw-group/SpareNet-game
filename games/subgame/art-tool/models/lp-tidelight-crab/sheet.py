"""Blender unlit turntable and action contact sheet, composited in sRGB."""
import bpy, numpy as np, os, math
from pathlib import Path
from mathutils import Vector


def read(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    # Read the exact PNG values rendered by Workbench
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    pixels=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(pixels)
    pixels=pixels.reshape(h,w,4)[::-1].copy()
    bpy.data.images.remove(im)
    return pixels


def store(pic):
    h,w,_=pic.shape
    im=bpy.data.images.new('Contact sheet',width=w,height=h,alpha=False)
    p=np.ones((h,w,4),np.float32)
    p[:,:,:3]=np.clip(pic[::-1]/255,0,1)
    im.pixels.foreach_set(p.ravel())
    im.update()
    im.filepath_raw=os.path.abspath('out/sheet.png')
    im.file_format='PNG'
    im.save()


def labels(sc,cam,render,captions):
    for ob in sc.objects:
        if ob!=cam:ob.hide_render=True
    sh=sc.display.shading
    sh.color_type='SINGLE'
    sh.single_color=(1,1,1)
    for caption,cx in captions:
        data=bpy.data.curves.new('Label','FONT')
        data.body=caption
        data.size=.097
        data.space_character=1.27
        data.align_x='CENTER'
        data.align_y='CENTER'
        ob=bpy.data.objects.new('Caption',data)
        sc.collection.objects.link(ob)
        ob.location=((cx-800)/200,0,0)
        ob.rotation_euler.x=math.pi/2
    render(sc,cam,0,0,8,3200,148,'tmp/titles.png',focus=(0,0,0))
    return read('tmp/titles.png')[:,:,3].reshape(74,2,1600,2).mean((1,3))


def compose(sc,arm,obj,cam,render):
    H=608; split=354
    sheet=np.zeros((H,1600,3))
    def fade(top,end,c1,c2):
        t=np.linspace(0,1,end-top)[:,None,None]
        sheet[top:end]=np.array(c1)*(1-t)+np.array(c2)*t
    fade(0,split,[219,229,230],[255,244,223])
    fade(split,H,[39,77,98],[112,161,171])
    captions=[]
    def plate(i,angle,elev,scale,cx,cy,shadow,action=None,frame=1):
        if action:
            arm.data.pose_position='POSE'
            arm.animation_data.action=bpy.data.actions[action]
            arm.animation_data.action_slot=arm.animation_data.action.slots[0]
            sc.frame_set(frame)
            captions.append((action.upper()+'  '+str(frame).zfill(2),cx))
        else:
            arm.data.pose_position='REST'
        bpy.context.view_layer.update()
        name='tmp/view-%02d.png'%i
        ss=3
        size=math.ceil(2.8*scale)
        render(sc,cam,angle,elev,size/scale,size*ss,size*ss,name)
        rgba=read(name)
        alpha=rgba[:,:,3]
        color=rgba[:,:,:3]*alpha[:,:,None]
        rgb=color.reshape(size,ss,size,ss,3).mean((1,3))*255
        a=alpha.reshape(size,ss,size,ss).mean((1,3))
        yy,xx=np.nonzero(a>.028)
        y0,y1,x0,x1=yy.min(),yy.max()+1,xx.min(),xx.max()+1
        width=x1-x0;height=y1-y0
        left=cx-width//2
        top=cy-height//2
        print('view',i,left,top,width,height)
        assert left>=0 and left+width<=1600
        # Soft pool below the body and a close shadow at the tips. No scene lights.
        X=width*.59;T=top+height-shadow
        ly=max(split if action else 0,T-int(.52*scale))
        hy=min(H if action else split,T+int(.49*scale))
        lx=max(0,int(cx-1.66*X));hx=min(1600,int(cx+1.66*X))
        v,u=np.mgrid[ly:hy,lx:hx]
        def shade(x,y,wr,hr):
            return np.exp(-((u-x)/wr)**2-((v-y)/hr)**2)
        m=.17*shade(cx,T,X*.63,scale*.058)+.09*shade(cx,T,X*.78,scale*.13)
        # Project the six tips into the same view as the crab
        o=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
        local=cam.matrix_world.inverted()@o.matrix_world
        for vert in obj.data.vertices:
            if vert.co.z<.033:
                px,py,d=local @ o.data.vertices[vert.index].co
                x=left+size*.5+px*scale-x0
                y=top+size*.5-py*scale-y0
                m+=.14*shade(x,y,.107*scale,.021*scale)
        m=np.clip(m,0,.43)[:,:,None]
        sheet[ly:hy,lx:hx]=sheet[ly:hy,lx:hx]*(1-m)+m*([24,44,50] if action else [83,44,26])
        sheet[top:top+height,left:left+width]*=(1-a[y0:y1,x0:x1,None])
        sheet[top:top+height,left:left+width]+=rgb[y0:y1,x0:x1]
    # Keep the views at a common world scale
    for i,(az,el,s,x,y,dy) in enumerate([
        (0,6,178,246,176,7),(90,21,174,591,176,39),
        (180,18,178,938,176,17),(38,18,178,1373,176,25)]):
        plate(i,az,el,s,x,y,dy)
    for i,(az,el,s,f) in enumerate([
        (-26,16,103,2),(5,23,99,6),(153,15,99,12),
        (0,7,108,1),(-19,26,106,5),(27,11,103,10)]):
        plate(4+i,az,el,s,round(1600*(i+.5)/6),458,9,'walk' if i<3 else 'snap',f)
    opacity=labels(sc,cam,render,captions)[:,:,None]
    sheet[534:608]=sheet[534:]*(1-opacity[:H-534])+[255,248,222]*opacity[:H-534]
    store(sheet)
