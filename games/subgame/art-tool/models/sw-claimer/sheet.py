from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from math import pi
S=2
H=2924
def shade(a):return (a,a,a)
def pix(*a):return tuple(int(round(v*S)) for v in a)
canvas=Image.new('RGB',pix(1600,H),shade(211))
pen=ImageDraw.Draw(canvas)
def rect(x,y,w,h,tone):pen.rectangle(pix(x,y,x+w,y+h),fill=shade(tone))
def text(x,y,s,sz=16,tone=57,spacing=1.5,align=0):
    font=ImageFont.load_default(size=sz*S)
    widths=[font.getlength(c) for c in s]
    u=x*S-(sum(widths)+spacing*S*(len(s)-1))*align
    for c,w in zip(s,widths):
        pen.text((u,round(y*S)),c,fill=shade(tone),font=font,anchor='ls')
        u+=w+spacing*S
def cut(name,x,y,w,h,shadow=True):
    im=Image.open('tmp/'+name+'.png').convert('RGBA')
    l,t,r,b=im.getbbox()
    if min(l,t,im.width-r,im.height-b)==0:print('cropped',name,im.size,(l,t,r,b))
    im=im.crop((l,t,r,b))
    ratio=min(S*w/im.width,S*h/im.height)
    im=im.resize((round(ratio*im.width),round(ratio*im.height)),Image.Resampling.LANCZOS)
    x0=round(S*x-im.width*.5); y0=round(S*y-im.height)
    if shadow:
        rw=min(im.width*.94,im.height*.69)
        rh=im.height*.031
        a=Image.new('L',(int(rw*1.48),int(rh*3)),0)
        dr=ImageDraw.Draw(a)
        for i in range(18,0,-1):
            m=i/18.
            dr.ellipse((a.width/2-m*rw*.5,a.height/2-m*rh*.5,a.width/2+m*rw*.5,a.height/2+m*rh*.5),int(94*(1-m**1.6)))
        canvas.paste(shade(38),(round(x*S-a.width/2),round(y*S-rh*.21-a.height/2),round(x*S-a.width/2)+a.width,round(y*S-rh*.21-a.height/2)+a.height),a.filter(ImageFilter.GaussianBlur(radius=rh/6)))
    canvas.paste(im,(x0,y0),im)
rect(0,0,1600,72,32)
text(36,48,'THE CLAIMER',31,241,4.5)
text(1565,44,'3380 TRIANGLES     /     ONE 1024 x 1024 ATLAS     /     UNLIT',16,221,1.9,1)
for i,s in enumerate(['FRONT','PROFILE','BACK','THREE QUARTERS']):
    cut('large'+str(i),200+400*i,679,381,575)
    text(200+400*i,723,s,15,57,2.8,.5)
for i,col in enumerate([3,126,239]):
    rect(351*i,754,351,448,col)
    cut('greet',175.5+351*i,1150,311,362)
    text(175.5+351*i,1180,'2.5 M   /   EYE LEVEL',13,188 if i==0 else 232 if i==1 else 63,1.9,.5)
rect(1053,754,548,448,146)
im=Image.open('tmp/bust.png').convert('RGBA').resize(pix(547,448),Image.Resampling.LANCZOS)
canvas.paste(im,pix(1053,754),im)
text(30,1242,'MOTION STUDIES',19,44,3)
text(1565,1240,'30 FPS     /     FRAME NUMBER BELOW EACH POSE',14,66,1.6,1)
frames=[[0,28,42,64,88,110,139,167],[0,18,33,50,68,84,95,108],[0,5,9,13,18,23,27,32],[1,16,26,36,50,62,73,90],[0,18,32,47,70,91,114,136],[0,21,36,54,68,80,97,111]]
for j,(label,n) in enumerate(zip(['stay','talk','flinch','lifts','holds','talk2'],[180,120,36,90,150,120])):
    y=1266+274*j
    rect(0,y,1600,274,191 if j%2==0 else 204)
    rect(0,y,1600,32,53)
    text(27,y+22,label,17,237,2)
    text(1570,y+22,('%0.1f S     /     '%(n/30))+('LOOP' if j not in (2,3) else 'ONCE'),13,218,1.8,1)
    for i,t in enumerate(frames[j]):
        x=109+197.5*i
        cut('pose%d%d'%(j,i),x,y+241,188,199)
        text(x,y+263,'%03d'%t,12,71,1,.5)
rect(0,H-14,1600,14,32)
canvas.resize((1600,H),Image.Resampling.LANCZOS).convert('L').save('out/sheet.png')
