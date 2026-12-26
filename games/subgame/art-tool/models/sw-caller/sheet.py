"""Unlit proof sheet, rendered in software from the embedded JPEG and GLB skin."""
import sys
import numpy as np
from PIL import Image,ImageFont,ImageDraw
import look
import math
from functools import lru_cache

INK=(36,34,32)
DARK=(55,52,49)
CHALK=(237,233,224)
GREY=(198,193,185)
@lru_cache(None)
def font(size,style):
    return ImageFont.truetype('Avenir Next.ttc',size,index=style)

def label(page,x,y,text,size=15,colour=DARK,track=2,style=5,align='center'):
    face=font(size,style)
    dr=ImageDraw.Draw(page)
    widths=[face.getlength(g) for g in text]
    offset=(sum(widths)+(len(text)-1)*track)*dict(left=0,center=.5,right=1)[align]
    x-=offset
    for char,w in zip(text,widths):
        dr.text((round(x),y),char,fill=colour,font=face,anchor='lm')
        x+=w+track

def dial(page,x,y):
    # A small handless dial, the shape of the lapel pin.
    w=216
    pic=Image.new('RGB',(w,w),INK)
    d=ImageDraw.Draw(pic)
    d.ellipse((6,6,w-6,w-6),outline=CHALK,width=6)
    for i in range(12):
        a=math.pi*i/6
        def point(r):
            return 108+r*math.sin(a),108-r*math.cos(a)
        d.line([point(58 if i%3==0 else 67),point(82)],CHALK,7 if i%3==0 else 5)
    d.ellipse((98,98,118,118),fill=CHALK)
    page.paste(pic.resize((43,43),Image.Resampling.LANCZOS),(x-21,y-21))

def make(src,dest,aa=2):
    viewer=look.Viewer(src)
    page=Image.new('RGB',(1600,2112),GREY)
    def rect(a,b,c):page.paste(c,(0,a,1600,b))
    def photo(x,y,angle,elev,w,h,scale,frame=None,distance=None):
        offset=(0,0)
        centre=None
        if distance:
            centre=(0,0,1.25)
            points=np.vstack([p[0] for p in viewer.pose(frame)])*.001
            view=look.panel((angle,elev),points-centre)
            xy=view[:,:2]*(scale*distance)/(distance-view[:,2:])
            offset=-.5*(xy.max(0)+xy.min(0))
        im=viewer.photo(angle,elev,frame,w=w,h=h,ppm=scale,aa=aa,dist=distance,offset=offset,ctr=centre)
        look.paste(page,im,x-w//2,y-h//2)
    rect(0,82,INK)
    dial(page,58,40)
    label(page,103,42,'THE CALLER',32,CHALK,4,5,'left')
    label(page,1558,42,'2,194 TRIANGLES     /     512 × 512     /     UNLIT',16,CHALK,2,5,'right')
    for x,w,angle,elev,title in [
        (184,338,0,0,'FRONT'),(568,446,90,0,'PROFILE'),(947,320,180,0,'BACK'),
        (1344,462,-45,4,'THREE QUARTERS')]:
        photo(x,492,angle,elev,w,802,501)
        label(page,x,908,title)
    # All three fields have the same real perspective. Distance is measured
    # from the camera to the vertical through the stool. Focal length 620 px.
    y=938
    for j,c in enumerate([(0,0,0),(128,128,128),(244,241,234)]):
        left=round(j*1600/3)
        page.paste(c,(left,y,round((j+1)*1600/3),y+444))
        colour=DARK if j==2 else CHALK
        for x,angle,dist,w,caption in [
             (100,0,3,182,'3 m'),(219,0,10,76,'10 m'),(380,135,3,302,'3 m')]:
            photo(left+x,y+202,angle,0,w,398,620/dist,distance=dist)
            label(page,left+x,y+414,caption,17,colour,1,5)
    rect(1382,1788,(184,179,172))
    for x,w,frame,angle,elev,scale,title in [
        (184,330,'sky',-73,4,161,'FULL BREATH'),
        (571,410,'knees',78,6,297,'FOLDED'),
        (1174,812,'fall',-16,17,382,'FALL')]:
        photo(x,1567,angle,elev,w,362,scale,frame)
        label(page,x,1759,title)
    rect(1788,2052,(211,207,199))
    # Keep a fixed camera on all ten animation samples so the stool stays put.
    angle=-28
    elev=2
    scale=153
    for i,f in enumerate(range(0,120,12)):
        poses=viewer.pose(f)
        points=np.vstack([p[0] for p in poses])*.001
        camera=look.panel((angle,elev),points)[:,:2]
        shift=scale*((camera.min(0)+camera.max(0))*.5-[.051,-.745])
        panel=look.shade(poses,viewer.texture,angle,elev,158,258,scale,aa=aa,offset=shift)
        look.paste(page,panel,1+i*160,1791)
    rect(2052,2112,INK)
    label(page,45,2083,'IDLE',18,CHALK,3,2,'left')
    label(page,1555,2083,'4 s     /     30 FPS     /     LOOP',15,CHALK,2,5,'right')
    page.save(dest)
    print('Saved',dest,page.size)

if __name__=='__main__':
    if len(sys.argv)>1:
        make(*sys.argv[1:3],aa=int(sys.argv[3]) if len(sys.argv)>3 else 2)
    else:
        make('out/sw-caller.glb','out/sheet.png',3)
