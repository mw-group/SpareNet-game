"""Typeset the orthographic plates and six posed renders on the studio proof sheet."""
from PIL import Image,ImageFont,ImageDraw
import numpy as np
S=2
width,height=1600,1152
def gradient(w,h,base,edge,depth):
    y,x=np.ogrid[0:h*S,0:w*S]
    radius=np.minimum(1,.62*(x/(w*S)*2-1)**2+.38*(y/(h*S)*2-1)**2)
    C=np.array(base)+radius[:,:,None]*np.subtract(edge,base)
    C-=depth*np.exp(-((y/(h*S)-.93)/.06)**2)[:,:,None]
    return Image.fromarray(C.astype('uint8'))
canvas=Image.new('RGB',(width*S,height*S))
canvas.paste(gradient(1600,767,(250,248,238),(232,232,221),9),(0,0))
canvas.paste(gradient(1600,385,(231,239,226),(204,218,205),6),(0,767*S))
draw=ImageDraw.Draw(canvas)
draw.line((0,767*S,1600*S,767*S),fill=(195,199,185),width=2)
def grounding(cx,cy,rx,ry,amount):
    w,h=int(rx*S*2),int(ry*S*2); x,y=int(cx*S),int(cy*S)
    a,b=np.ogrid[-h:h,-w:w]
    g=np.exp(-((a/ry/S)**2+(b/rx/S)**2))
    canvas.paste((47,32,19),(x-w,y-h,x+w,y+h),Image.fromarray((amount*g*255).astype('uint8')))
def plate(n,cx,baseline,w,h):
    pic=Image.open('tmp/'+n+'.png').convert('RGBA')
    pic=pic.crop(pic.getbbox())
    scale=min(w*S/pic.width,h*S/pic.height)
    pic=pic.resize((int(pic.width*scale),int(pic.height*scale)),Image.Resampling.LANCZOS)
    x,y=round(cx*S-.5*pic.width),round(baseline*S-pic.height)
    canvas.paste(pic,(x,y),pic)
for i,x in enumerate((228,587,952,1359)):
    grounding(x,719,135,17,.16)
    grounding(x,718,86,6,.22)
    plate('plate'+str(i),x,718,426,679)
font=ImageFont.load_default(size=41)
for i,label in enumerate(('RUN','PASS','KICK','SLIDE','SPRINT','CHEER')):
    x=137+i*265
    grounding(x,1084,92,13,.16)
    plate('move'+str(i),x,1085 if i!=5 else 1062,249,295 if i!=5 else 280)
    lengths=[draw.textlength(c,font=font) for c in label]
    half=(sum(lengths)+6*(len(label)-1))*.5
    p=x*S-half
    for c,l in zip(label,lengths):
        draw.text((p,1100*S),c,font=font,fill=(66,88,81))
        p+=l+6
canvas.resize((width,height),Image.Resampling.LANCZOS).save('out/sheet.png')
field=Image.new('RGB',(980,350),(126,183,88))
for i in range(4):
    m=Image.open('tmp/field'+str(i)+'.png').convert('RGBA')
    field.paste(m,(245*i,0),m)
field.save('tmp/field.png')
