"""Unlit contact sheet. All views come from imported GLB geometry and paint."""
from math import radians,tan
import numpy as np
import blf,imbuf

def compose(root,setup,shoot,save_pixels,load,clean):
    scene=setup(0)
    scene.cycles.samples=12
    shoot(scene,'hero',1600,896,-94,22,326,z=43)
    shoot(scene,'elevation',1600,496,-87,1.2,326,z=43)
    shoot(scene,'outside',1600,800,-104,35,dist=190,height=-152,fov=78,yaw=-16)
    shoot(scene,'inside',1600,728,-90,25,dist=90,height=26-240*tan(radians(25)),fov=66)
    scene=setup(1)
    scene.cycles.samples=12
    shoot(scene,'far-side',800,428,-87,1.2,352,z=43)
    shoot(scene,'far-return',800,466,65,27,352,z=42)
    clean()
    H=3600
    W=1600
    rng=np.random.default_rng(216)
    # Quiet paper ground with a very light tooth.
    def paper(h,w):
        col=np.empty((h,w,3),'f');col[:]=(249,245,238)
        grain=rng.normal(0,.85,(h,w)).astype('f')
        for n,amp in [(8,.7),(77,.45)]:
            a=rng.normal(0,amp,(h//n+2,w//n+2))
            y,x=np.indices((h,w),dtype='f')/n
            i=x.astype('i');j=y.astype('i')
            b=x-i;c=y-j
            grain+=((1-b)*a[j,i]+b*a[j,i+1])*(1-c)+((1-b)*a[j+1,i]+b*a[j+1,i+1])*c
        col+=grain[:,:,None]
        return col
    sheet=paper(H,W)
    def place(file,x,y,haze=0.):
        im=load('tmp/'+file+'.png',True)
        v=sheet[y:y+im.shape[0],x:x+im.shape[1]]
        a=(1-haze)*im[:,:,3:4]/255.
        v+=a*(im[:,:,:3]-v)
    def line(y,beg=64,end=1536):
        sheet[y:y+1,beg:end]=[162,148,130]
    def label(text,x,y,size,color=(62,53,45),align=False):
        blf.size(0,size)
        w,h=blf.dimensions(0,text)
        h=int(size*1.65)
        w=int(w+14)
        if align:x-=w
        buf=imbuf.new((w,h))
        with blf.bind_imbuf(0,buf):
            blf.color(0,1,1,1,1)
            blf.position(0,3,int(size*.46),0)
            blf.draw_buffer(0,text)
        imbuf.write(buf,filepath=str(root/'tmp/type.png'))
        alpha=load('tmp/type.png',True)[:,:,3:4]/255.
        y-=int(size*1.19)
        panel=sheet[y:y+h,x:x+w]
        panel+=alpha*(color-panel)
    place('hero',0,90)
    place('elevation',0,1000)
    place('far-side',0,1598)
    place('far-return',800,1592)
    place('outside',0,2072,.6)
    place('inside',0,2872,.6)
    label('sw-highpan',61,59,35)
    label('420 triangles',1543,57,20,align=True)
    line(81)
    label('sw-highpan-far',61,1566,32)
    label('118 triangles',1543,1563,20,align=True)
    line(1586)
    line(2072,0,1600)
    label('40 m outside the rim    /    35°',61,2812,24)
    label('60 m inside the rim    /    25°',61,3540,24)
    line(2872,0,1600)
    save_pixels(root/'out/sheet.png',np.clip(sheet+.5,0,255).astype('uint8'))
