from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np
from pathlib import Path
from math import exp
W,H=1600,1512
s=2
def bg():
    y,x=np.mgrid[:H,:W]
    u=(x/W-.5)
    def gradient(stops):
        return np.stack([np.interp(y,[h for h,c in stops],[c[i] for h,c in stops]) for i in range(3)],-1)
    c=gradient([(0,(34,63,83)),(313,(64,101,117)),(510,(58,95,113)),(875,(83,129,142)),(876,(20,43,66)),(1200,(36,71,91)),(H,(66,106,122))])
    c=c+np.exp(-(((abs(u)-.25)/.18)**2+(np.where(y<876,(y%438-200)/220,(y-1167)/360))**2))[:,:,None]*[9,11,10]
    return Image.fromarray(c.astype('uint8')).resize((W*s,H*s)).convert('RGBA')
page=bg()
def floor_shadow(x,y,w,h=10,strength=126):
    S=Image.new('RGBA',(int(w*2*s),int(h*6*s)))
    d=ImageDraw.Draw(S)
    d.ellipse((w*.5*s,h*2.3*s,w*1.5*s,h*3.7*s),fill=(9,31,51,strength))
    S=S.filter(ImageFilter.GaussianBlur(h*.72*s))
    page.alpha_composite(S,(int((x-w)*s),int((y-3*h)*s)))
def model(n,j,cx,cy,span):
    a=Image.open('tmp/out_'+n+'_'+j+'.png').convert('RGBA')
    a=a.crop(a.getbbox())
    k=span*s/max(a.size)
    a=a.resize(tuple(round(k*t) for t in a.size),Image.Resampling.LANCZOS)
    p=(round(cx*s-a.width/2),round(cy*s-a.height/2))
    if n.startswith('road'):
        S=Image.new('RGBA',(a.width+60*s,a.height+60*s),(14,30,50,0))
        S.paste((7,27,49,117),(30*s,30*s,30*s+a.width,30*s+a.height),mask=a.getchannel('A'))
        page.alpha_composite(S.filter(ImageFilter.GaussianBlur(s*9)),(p[0]-26*s,p[1]-17*s))
    else:
        floor_shadow(cx,1398,161 if n=='post' else 100,8 if n=='post' else 12,172 if n=='post' else 106)
    page.alpha_composite(a,p)
def nameplate(x,y,n):
    d=ImageDraw.Draw(page)
    f=ImageFont.load_default(size=24*s)
    d.text((s*x,s*y),n,font=f,anchor='mm',fill=(255,251,229),stroke_width=0)
    w=d.textlength(n,font=f)/s/2
    for z in (-1,1):
        t=s*(x+(w+24)*z)
        d.line((t+11*z*s,s*y,t+z*126*s,s*y),fill=(150,187,186),width=s)
        d.polygon([(t-4*s,y*s),(t,(y-5)*s),(t+4*s,y*s),(t,(y+5)*s)],fill=(255,210,114))
for i,n in enumerate(['road0','road1','road2','roadHole']):
    x,y=410+i%2*780,198+i//2*428
    model(n,'A',x-183,y+9,365)
    model(n,'B',x+193,y,347)
    nameplate(x,y+203,n)
for i,n in enumerate(['post','light']):
    x=412+775*i
    for j,v in enumerate('AB'):
        model(n,v,x+(j-.5)*(338 if i==0 else 371),1151,495 if not i else 353)
    nameplate(x,1457,n)
page.convert('RGB').resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
