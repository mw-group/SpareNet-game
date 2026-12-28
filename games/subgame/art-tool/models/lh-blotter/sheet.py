"""Lay out the actual unlit game renders in one contact sheet. No scene lights."""
import os,bpy,math
from mathutils import Vector
import numpy as np
from paint import box,seg,polygon,mix,fade,inside,gauss
from assemble import animate
angles=[(0,3.2),(90,3.2),(180,3.2),(-34,16)]
moments=[('idle',21,172,22),('lean',1,18,9),('air',4,-63,11),('hit',5,-13,8),('lean',31,143,16),('cheer',18,-37,12)]
def make_frames(arm,views):
    views('turn',angles,1250,2.34,(0,-.025,.965),'TEXTURE')
    for i,(name,time,a,e) in enumerate(moments):
        animate(arm,name,time)
        views('motion'+str(i),[(a,e)],850,2.45,(0,-.01,1.00),'TEXTURE')
    animate(arm,'idle',26)
    views('race',[(180,18),(155,20),(180,23)],470,2.5,(0,0,.93),'TEXTURE',distance=[3,4,5])
def image(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size
    im.colorspace_settings.name='Non-Color'
    data=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(data)
    bpy.data.images.remove(im)
    return data.reshape(h,w,4)[::-1]
def captions(triangle_count):
    # Blender's own built-in vector font, rendered just once for the legends
    sc=bpy.context.scene
    for ob in sc.objects:ob.hide_render=True
    cam=bpy.data.objects.new('Caption camera',bpy.data.cameras.new('Caption camera'))
    sc.collection.objects.link(cam)
    sc.camera=cam
    cam.location=(0,0,100)
    cam.data.type='ORTHO';cam.data.ortho_scale=1600;cam.data.clip_end=300
    sc.render.resolution_x=3200;sc.render.resolution_y=2048
    sc.display.shading.color_type='SINGLE';sc.display.shading.single_color=(1,1,1)
    sc.render.filepath=os.path.abspath('tmp/labels.png')
    def label(text,x,y,size,spacing=1.2,align='CENTER',shear=0):
        c=bpy.data.curves.new('Legend','FONT')
        c.body=text
        c.size=size;c.align_x=align;c.align_y='CENTER'
        c.space_character=spacing;c.shear=shear
        ob=bpy.data.objects.new('Legend',c)
        sc.collection.objects.link(ob)
        ob.location=(x-800,512-y,0)
    for name,x in zip(['FRONT','SIDE','BACK','THREE QUARTERS'],centers):
        label(name,x,601,16,1.35)
    for i,(name,f,a,e) in enumerate(moments):
        x=145+262*i
        label(name.upper(),x,938,21,1.22)
        label('%.2f s'%(f/24),x,967,16,1.15)
    label(f'{triangle_count:,} TRIANGLES     /     1024  x  1024 RGB     /     UNLIT',1540,70,17,1.16,'RIGHT')
    bpy.ops.render.render(write_still=True)
def stamp(b,x,y,w,path):
    # Area filter in sRGB at fixed supersampling.
    im=image(path)
    ys,xs=np.where(im[:,:,3]>.01)
    cx=(xs.min()+xs.max())*.5;cy=ys.max()
    h=ys.max()-ys.min()
    scale=w/h
    width=round((xs.max()-xs.min())*scale)
    x0=max(0,int(x-width/2)-3);x1=min(b.shape[1],int(x+width/2)+4)
    y0=max(0,int(y-w)-3);y1=min(b.shape[0],int(y)+3)
    aa=max(3,round(1/scale)+1)
    rgb=im[:,:,:3]*im[:,:,3,None]
    al=im[:,:,3]
    su=np.zeros((y1-y0,x1-x0,3),'f');t=np.zeros((y1-y0,x1-x0),'f')
    for i in range(aa):
        xx=np.clip(np.round((np.arange(x0,x1)-x+(i+.5)/aa-.5)/scale+cx).astype(int),0,im.shape[1]-1)
        for j in range(aa):
            yy=np.clip(np.round((np.arange(y0,y1)-y+(j+.5)/aa-.5)/scale+cy).astype(int),0,im.shape[0]-1)
            su+=rgb[yy[:,None],xx[None,:]]
            t+=al[yy[:,None],xx[None,:]]
    b[y0:y1,x0:x1]*=1-t[:,:,None]/aa**2
    b[y0:y1,x0:x1]+=su*(255/aa**2)
    return width
centers=[179,571,961,1345]
def graphics(b):
    # enamel pin and custom slanted wordmark
    y,x=np.mgrid[:130,:456].astype('f')
    X=x-94;Y=y-70
    c=b[:130,:456]
    def ink(d,col):c[:]=mix(c,col,inside(d,.78))
    dark=[26,48,64];teal=[5,146,138]
    for j in range(3):
        ink(seg(X,Y,-54+8*j,j*9-9,-19,j*9-9)-2.7,teal)
    ink(np.hypot(X,Y)-33,dark)
    ink(np.hypot(X,Y)-27,[255,183,33])
    ink(polygon(X,Y,[(2,-19),(12,-19),(3,-4),(14,-4),(-9,21),(-2,4),(-13,4)]),dark)
    y=y-48;x=x-145+.22*(y-22)
    for ch in 'BLOTTER':
        if ch=='B' or ch=='R':
            d=np.minimum(box(x-5.5,y-22,5.5,22,1),np.maximum(box(x-19,y-12,16,12,10),-box(x-17.7,y-12,6.3,3.3,2)))
            if ch=='B':
                d=np.minimum(d,np.maximum(box(x-20,y-31.5,16,12.5,10),-box(x-18,y-31,6.5,3.5,2)))
            else:
                d=np.minimum(d,polygon(x,y,[(11,22),(25,22),(37,44),(24,44)]))
            w=36
        elif ch=='L':
            d=np.minimum(box(x-5.5,y-22,5.5,22,1),box(x-15,y-39,15,5,1))
            w=30
        elif ch=='O':
            d=np.maximum(box(x-19,y-22,19,22,13),-box(x-19,y-22,7,12,5));w=38
        elif ch=='T':
            d=np.minimum(box(x-17,y-22,6,22,1),box(x-17,y-5,17,5,1));w=34
        elif ch=='E':
            d=box(x-6,y-22,6,22,1)
            for i in range(3):d=np.minimum(d,box(x-16,y-5-17*i,16-2*(i%2),5,1))
            w=32
        ink(d,dark)
        x=x-w-4
def compose(triangle_count):
    y,x=np.mgrid[:1024,:1600].astype('f')
    board=mix([244,240,231],[229,223,210],fade(y,126,620)).astype('f')
    board=mix(board,[255,254,246],.72*gauss(y-313,241)*gauss(x-722,820))
    blue=mix([35,61,75],[19,33,49],fade(y,655,1050))
    board=mix(board,blue,(y>=650)*1.).astype('f')
    board[644:650]=[18,162,147]
    board[644:650,:200]=[255,182,34]
    board[644:650,200:223]=[238,88,63]
    board[69:71,455:948]=[188,183,168]
    graphics(board)
    def shade(xx,yy,rx,ry,strength,ground):
        sl=board[yy-60:yy+60]
        a=x[yy-60:yy+60]-xx;p=y[yy-60:yy+60]-yy
        d=gauss(np.maximum(0,abs(a)-rx*.56),rx*.51)*gauss(p,ry)
        e=gauss(np.maximum(0,abs(a)-rx*.72),rx*.3)*gauss(p,ry*.35)
        sl[:]=mix(sl,ground,strength*(d*.5+e*.5))
    for i,(xx,w,r) in enumerate(zip(centers,[392,388,392,414],[139,221,139,183])):
        shade(xx,550,r,15 if i<3 else 24,.37,[76,57,50])
        print('Main width',stamp(board,xx,550,w,'tmp/turn%d.png'%i))
    for i,ht in enumerate([205,208,188,205,200,211]):
        xx=145+262*i
        shade(xx,891,103,12,.55,[7,15,26])
        print('Pose width',stamp(board,xx,890,ht,'tmp/motion%d0.png'%i))
    captions(triangle_count)
    a=image('tmp/labels.png')[:,:,3].reshape(1024,2,1600,2).mean((1,3))
    board=mix(board,[65,84,88],a*(y<650))
    board=mix(board,[250,244,222],a*(y>650)*(y<951))
    board=mix(board,[122,202,197],a*(y>951))
    sc=bpy.context.scene
    out=bpy.data.images.new('Sheet',width=1600,height=1024,float_buffer=True)
    b=np.clip(board[::-1]/255,0,1)
    pix=np.ones((1024,1600,4),'f')
    pix[:,:,:3]=np.where(b<.04045,b/12.92,((b+.055)/1.055)**2.4)
    out.pixels.foreach_set(pix.ravel())
    sc.render.image_settings.color_mode='RGB'
    out.save_render(os.path.abspath('out/sheet.png'),scene=sc)
