"""Arrange the flat renders in the same scale and layout as the team card."""
import os,bpy
import numpy as np
from math import pi,cos,sin
def imagefile(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    im.colorspace_settings.name='Non-Color'
    w,h=im.size
    p=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(p)
    p=p.reshape((h,w,4))[::-1].copy()
    bpy.data.images.remove(im)
    p[:,:,:3]/=np.maximum(p[:,:,3:],.0001)
    return np.clip(p,0,1)
def save(path,p):
    h,w,_=p.shape
    data=np.ones((h,w,4),'f')
    data[:,:,:3]=p[::-1].clip(0,1)
    im=bpy.data.images.new('Card',width=w,height=h,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(data.ravel())
    im.filepath_raw=os.path.abspath(path)
    im.file_format='PNG'
    im.save()
def place(dest,src,cx,cy,factor=2,edge='base'):
    h,w,_=src.shape
    y,x=np.where(src[:,:,3]>.016)
    dx=round(cx-(x.min()+x.max()+1)/2/factor)
    dy=round(cy-(y.max()+1 if edge=='base' else (y.min()+y.max()+1)*.5)/factor)
    a=src[:,:,3:]
    m=np.concatenate([a*src[:,:,:3],a],axis=2).reshape(h//factor,factor,w//factor,factor,4).mean((1,3))
    l=max(0,dx);r=min(dest.shape[1],dx+w//factor)
    t=max(0,dy);b=min(dest.shape[0],dy+h//factor)
    cut=m[t-dy:b-dy,l-dx:r-dx]
    dest[t:b,l:r]=dest[t:b,l:r]*(1-cut[:,:,3:])+cut[:,:,:3]
def shadow(p,x,y,w,h,amount):
    yy,xx=np.ogrid[:p.shape[0],:p.shape[1]]
    p*=(1-amount*np.exp(-((yy-y)/h)**2-((xx-x)/w)**2))[:,:,None]
def compose(sc,rig,body,shoot,pose):
    H,W=1152,1600
    yy,xx=np.ogrid[:H,:W]
    fall=((xx-800)/1230)**2+((yy-381)/719)**2
    p=np.where((yy<768)[:,:,None],
        np.array([246,245,236])-17*fall[:,:,None],
        np.array([223,234,219])-15*((xx-800)/1214)[:,:,None]**2-15*np.exp(-(yy-768)/125)[:,:,None].clip(0,1))
    p=p.astype('f')/255
    p[767:769]*=.92
    rig.data.pose_position='REST'
    for j,(angle,tilt,x) in enumerate([(0,0,210),(pi/2,0,579),(pi,0,956),(-.766,.09,1376)]):
        key='final'+str(j)
        shoot(key,angle,tilt,944,1488,1.785,(0,0,.816))
        src=imagefile('tmp/'+key+'.png')
        shadow(p,x,717,138,16,.106)
        shadow(p,x,718,72,6,.18)
        place(p,src,x,717)
    # actual in-game scale reference at 8, 11, 15 metres, looking down
    far=np.full((240,720,3),[.75,.83,.66])
    for i,(a,fr,ang,dist) in enumerate([('run',13,-.77,8),('idle',1,.38,11),('sprint',5,2.45,15)]):
        pose(a,fr)
        shoot('game'+str(i),ang,.76,240,240,dist*.286,(0,0,.8))
        place(far,imagefile('tmp/game'+str(i)+'.png'),120+240*i,122,1,'mid')
    save('tmp/distance.png',far)
    poses=[('run',13,-.42,.24),('pass',3,-.19,.18),('kick',7,.88,.18),
           ('slide',11,.38,.065),('sprint',5,.60,.27),('cheer',9,-.23,.13)]
    for i,(act,fr,ang,el) in enumerate(poses):
        pose(act,fr)
        ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        v=np.array([list(p.co) for p in ev.data.vertices])
        screen=v@np.array([[cos(ang),sin(ang),0],[-sin(ang)*sin(el),cos(ang)*sin(el),cos(el)]]).T
        height=np.ptp(screen[:,1]);width=np.ptp(screen[:,0])
        scale=min(291/height,241/width)
        mid=(v.max(0)+v.min(0))*.5
        key='action'+act
        shoot(key,ang,el,696,784,392/scale,mid)
        src=imagefile('tmp/'+key+'.png')
        x=(i+.5)*W/6
        print(act,scale,width*scale,height*scale)
        shadow(p,x,1082,91,10,.09)
        if i not in (3,5):shadow(p,x,1082,54,5,.13)
        place(p,src,x,1075 if i==5 else 1082)
    # Blender's internal font, no external font dependency
    body.hide_render=True
    sc.display.shading.color_type='SINGLE'
    sc.display.shading.single_color=(.076,.12,.106)
    for i,(act,*_) in enumerate(poses):
        curve=bpy.data.curves.new('type','FONT')
        curve.body=act.upper()
        curve.align_x='CENTER';curve.align_y='CENTER'
        curve.size=.028;curve.space_character=1.19
        obj=bpy.data.objects.new(act,curve)
        sc.collection.objects.link(obj)
        obj.rotation_euler.x=pi/2
        obj.location=((i-2.5)*W/6000,0,0)
    shoot('type',0,0,3200,92,.046,(0,0,0))
    place(p,imagefile('tmp/type.png'),800,1115,2,'mid')
    save('out/sheet.png',p)
