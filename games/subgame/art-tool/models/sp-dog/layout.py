"""Assemble the Blender plates with the labels and illustrated ground. Run via python3."""
from PIL import Image,ImageDraw,ImageFont
from math import *
import numpy as np,random
def sheet():
    W=1600;H=1640;K=2
    rng=np.random.default_rng(41)
    y=np.arange(H)
    bands=[(0,'fff3df'),(322,'ffebcf'),(512,'ffe0c4'),(583,'fbd4bf'),(642,'f2d2cf'),(698,'f8e2d9'),(710,'f9e6d8'),
           (711,'fff3e6'),(940,'fff0df'),(1048,'ffe4cc'),(1107,'f6d4c4'),(1164,'f7dbd3'),(1187,'fbe7dd'),
           (1188,'fff2e6'),(1420,'ffeed8'),(1504,'ffe1ce'),(1543,'f7d2c9'),(1639,'f6e1dd')]
    col=np.stack([np.interp(y,[a for a,b in bands],[int(b[i:i+2],16) for a,b in bands]) for i in (0,2,4)],1)
    x=np.arange(W)
    paper=col[:,None,:]+(rng.normal(0,1.65,(H,W))+.64*np.cos(x[None,:]/104))[:,:,None]
    sheet=Image.fromarray(np.clip(paper,0,255).astype('uint8')).resize((K*W,K*H))
    d=ImageDraw.Draw(sheet)
    ink='#133f4b'; rose='#bb3d30';sea='#087779';cocoa='#744349'
    def circle(x,y,r,color):
        d.ellipse([round((x-r)*K),round((y-r)*K),round((x+r)*K),round((y+r)*K)],fill=color)
    def rule(x1,y1,x2,y2,w,color):
        d.line((round(x1*K),round(y1*K),round(x2*K),round(y2*K)),fill=color,width=max(1,round(w*K)))
    def typeat(x,y,s,size,c,stroke=0,anchor='mm',tr=0):
        font=ImageFont.load_default(size=int(size*K))
        if tr:
            width=sum(d.textlength(a,font=font) for a in s)+tr*K*(len(s)-1)
            x=x*K-({'r':1,'m':.5,'l':0}[anchor[0]])*width
            for a in s:
                d.text((int(x),y*K),a,font=font,anchor='lm',fill=c,stroke_width=stroke,stroke_fill=c)
                x+=tr*K+d.textlength(a,font=font)
        else:d.text((x*K,y*K),s,font=font,anchor=anchor,fill=c,stroke_width=stroke,stroke_fill=c)
    def flake(x,y,r,color):
        for i in range(6):
            a=pi*i/3+.1;dx,dy=sin(a),cos(a)
            rule(x,y,x+dx*r,y+dy*r,r*.105,color)
            for j in (-1,1):
                rule(x+.58*r*dx,y+.58*r*dy,x+.79*r*dx-j*.23*r*dy,y+.79*r*dy+j*.23*r*dx,r*.086,color)
            circle(x+dx*r,y+dy*r,r*.074,color)
    def sparkle(x,y,r):
        d.polygon([(K*(x+cos(t*pi/4)*r*(.78 if t%2==0 else .21)),K*(y+sin(t*pi/4)*r*(1 if t%2==0 else .21))) for t in range(8)],fill='#fffdf0')
    rand=random.Random(171)
    for i in range(580):
        x,y=rand.randrange(W),rand.randrange(98,H)
        if (645<y<740 or 1117<y<1200 or y>1574):continue
        r=rand.uniform(.7,3.4)
        if i%11==0:sparkle(x,y,r*3.5)
        elif i%24==0:flake(x,y,rand.randint(9,17),'#fffbec')
        else:circle(x,y,r,'#fffef4')
    flake(71,57,27,'#e1412e')
    typeat(118,56,"Snowball Fight",47,ink,3,'lm')
    typeat(1550,44,'BISCUIT  /  DOG',32,ink,2,'rm',2.2)
    typeat(1550,78,'21 MOTIONS   /   30 FPS   /   UNLIT',15,cocoa,1,'rm',1.7)
    for yy in (711,1188):
        for x in range(48,1548,16):rule(x,yy,x+8,yy,1.4,'#dba58c')
    # Ground shadows are confined to the sheet, never multiplied into the file.
    def shadow(cx,cy,w,alpha):
        side=round(w*1.5)
        x,y=np.meshgrid(np.arange(-side*K,side*K)/K,np.arange(-50*K,50*K)/K)
        g=np.exp(-((x/w)**2*2+(y/20)**2))*.26+np.exp(-((x/w)**2*3+(y/9)**2))*.46
        im=Image.new('RGBA',(side*2*K,100*K),(116,61,98))
        im.putalpha(Image.fromarray((g*255*alpha).astype('uint8')))
        sheet.paste(im,((cx-side)*K,(cy-50)*K),im)
    labels=['FRONT','SIDE','BACK','THREE-QUARTER','KNEAD','THROW','FALL-BACK','FALL-FRONT','DIZZY','RUN','GLAD','SAD']
    for i,label in enumerate(labels):
        pic=Image.open('tmp/plate%02d.png'%i).convert('RGBA')
        pic=pic.crop(pic.getbbox());w,h=pic.size
        j=i%4;k=i//4
        cx=218+388*j; cy=[612,1105,1555][k]
        sc=min([494,355,328][k]/h,[358,343,354][k]/w)
        if i==3:sc=min(506/h,358/w)
        end=cy-[0,0,0,0,0,0,18,19,0,18,12,0][i]
        if i in [6,7,9,10]:shadow(cx,cy,157,.46)
        elif i in [0,2]:
            shadow(cx,cy,141,.7)
            for s in (-1,1):shadow(cx+s*44,cy,52,.62)
        else:shadow(cx,cy,132,.93)
        pic=pic.resize((round(sc*w*K),round(sc*h*K)),Image.Resampling.LANCZOS)
        sheet.paste(pic,(cx*K-pic.width//2,end*K-pic.height),pic)
        if not k:
            typeat(cx,665,label,17,ink,1,'mm',2.6)
        else:
            typeat(cx,cy+44,label,19,ink,1,'mm',2.1)
            if i<8:circle(cx,cy+19,3.3,rose)
            else:circle(cx,cy+19,3.3,sea)
    sheet.resize((W,H),Image.Resampling.LANCZOS).save('out/sheet.png')
if __name__=='__main__':sheet()
