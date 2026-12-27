"""Render the exported GLB at fixed framing. python3 -B review.py <round>"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
sys.path.insert(0,str(Path('refs').absolute()))
import numpy as np,math,io
from PIL import Image,ImageFont,ImageDraw
from asset import File,M,OUT
import look
from functools import lru_cache
src=File()
levels=look.mipmaps(Image.open(io.BytesIO(src.view(0))).convert('RGB'))
@lru_cache(None)
def at(n,t):
    return src.play(n,t)[1]
def shot(n,t,angle=0,elev=0,w=280,h=480,ppm=265,dist=None,ctr=(0,-.17,.75),aa=1):
    data=at(n,t)
    p=np.vstack([q[0] for q in data])*.001
    proj=look.panel((angle,elev),p-ctr)
    off=(0,0) if dist else .5*ppm*(proj[:,:2].min(0)+proj[:,:2].max(0))
    return look.shade(data,levels,angle,elev,w,h,ppm,dist,aa,ctr,off)
def paste(page,im,x,y):
    page.paste(im,(int(x),int(y)),im.getchannel('A'))
@lru_cache(None)
def font(size,index=5):
    return ImageFont.truetype('Avenir Next.ttc',size,index=index)
def inspect(roundno):
    for view,angle,elev in [('front',0,0),('side',90,0),('hero',-9,26)]:
        for n,T in M.clips.items():
            w,h=284,456
            page=Image.new('RGB',(6*w,2*h),'#c6c1b9')
            draw=ImageDraw.Draw(page)
            for i,t in enumerate(range(0,T,T//12)):
                x=i%6*w;y=i//6*h
                if i%2:draw.rectangle((x,y,x+w-1,y+h-1),'#bfbab2')
                if view=='hero':
                    im=shot(n,t,angle,elev,w,h,224,3.30,ctr=(0,0,.75))
                else:im=shot(n,t,angle,elev,w,h,265)
                paste(page,im,x,y)
                draw.text((x+10,y+9),str(t),'#433f3d',font=font(14))
            page.save('tmp/'+roundno+'-'+n+'-'+view+'.jpg',quality=95)
            print(view,n,flush=True)
    detail(roundno)
def detail(roundno):
    page=Image.new('RGB',(6*312,3*369),'#c6c1b9')
    for j,a in enumerate([0,74,144]):
        for i,t in enumerate([71,74,76,78,80,83]):
            im=shot('idle',t,a,4,600,850,476,ctr=(0,-.22,.75),aa=2)
            paste(page,im.crop((200,138,512,507)) if j==0 else im.crop((67 if j==1 else 48,138,379 if j==1 else 360,507)),312*i,369*j)
    page.save('tmp/'+roundno+'-contact.jpg',quality=96)
if __name__=='__main__':inspect(sys.argv[1])
