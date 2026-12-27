"""Unlit turn, action studies and contact sheet using the actual delivery."""
import sys
sys.dont_write_bytecode=True
from review import model,shot
from steps import score,swingtime
from PIL import Image,ImageDraw,ImageFont
import numpy as np

ink=(32,34,35)
paper=(235,231,221)
off=(246,243,235)
line=(194,189,176)
dim=(90,88,81)
dark=(52,62,64)
cool=(188,201,200)
accent=(228,122,76)
wine=(153,62,34)
def sheet():
    m=model()
    page=Image.new('RGB',(1600,1930),paper)
    d=ImageDraw.Draw(page)
    def bar(x,y,w,h,c):
        d.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def label(x,y,s,size=15,c=ink,tracking=1.5,align=0,heavy=0):
        # Optical centre at y, align = 0 for flush left, 0.5 centre, 1 right
        font=ImageFont.load_default(size=size)
        widths=[font.getlength(z)+tracking for z in s]
        x-=(sum(widths)-tracking)*align
        mid=sum(font.getbbox('M')[1::2])/2
        for ch,dx in zip(s,widths):
            d.text((round(x),round(y-mid)),ch,font=font,fill=c,stroke_width=heavy,stroke_fill=c)
            x+=dx
    def photo(x,y,w,h,P,az=0,el=0,bg=paper,ss=3,**kw):
        page.paste(shot(m,P,az,el,w,h,bg=bg,ss=ss,**kw),(x,y))
    def arrow(x,y,sgn):
        x0=x-31*sgn;x1=x+31*sgn
        d.line((x0,y,x1,y),fill=accent,width=3)
        d.line([(x1-11*sgn,y-10),(x1,y),(x1-11*sgn,y+10)],fill=accent,width=3)
    bar(0,0,1600,102,ink)
    # Small clock-face emblem, echoing the round badge on the shirt.
    for r in [28,23]:
        d.ellipse((51-r,51-r,51+r,51+r),outline=accent,width=2 if r==28 else 1)
    for i in range(12):
        a=i*np.pi/6
        u=np.array([np.sin(a),-np.cos(a)])
        d.line([tuple(51+u*22),tuple(51+u*(15 if i%3==0 else 19))],width=2,fill=accent)
    d.line([(42,47),(51,51),(57,36)],fill=accent,width=3)
    label(103,52,'THE LEANER',43,off,4.2,heavy=1)
    bar(462,30,1,42,dim)
    label(494,52,'LATERAL WALK',19,accent,3.2)
    label(1564,52,'2 LOOPS     /     1.40 s EACH     /     30 FPS     /     UNLIT',16,off,1.7,1)

    P=m.pose('walk-right',0)
    for x,w,a,lab in [(0,427,0,'FRONT'),(427,325,90,'LEFT PROFILE'),(752,421,180,'BACK'),(1173,427,-43,'THREE QUARTERS')]:
        photo(x,114,w,542,P,a,2,scale=300)
        label(x+w/2,679,lab,15,dim,2.25,.5)
    bar(0,708,1600,440,dark)
    for i,(name,frame,az,desc) in enumerate([('walk-left',23,-19,'LEFT   /   23'),('walk-right',18,19,'RIGHT   /   18')]):
        x=i*550
        photo(x,711,550,389,m.pose(name,frame),az,10,bg=dark,scale=229)
        label(x+275,1116,desc,14,off,2,.5)
    bar(1100,708,500,440,cool)
    label(1350,746,'GAME VIEW',16,ink,2.7,.5)
    # Same field of view at both distances with a slightly elevated camera.
    for x,w,dist in [(1110,308,2.5),(1420,168,8)]:
        photo(x,771,w,298,m.pose('walk-left',18),0,15,bg=cool,scale=149/np.tan(np.radians(24))/dist,dist=dist,focus=(.065,-.05,.85),ss=4)
        label(x+w/2,1084,f'{dist} m',16,ink,1.2,.5)
    label(1350,1117,'48° VERTICAL FIELD OF VIEW',12,dim,1.7,.5)

    def film(top,name):
        direction=score[name][1]
        bar(0,top,1600,54,ink)
        label(32,top+27,name,24,off,1.1,heavy=1)
        arrow(229,top+26,direction)
        label(299,top+27,('+' if direction>0 else '-')+'X',17,accent,1.6)
        label(800,top+27,'BARS SHOW FOOT CONTACT',13,paper,1.5,.5)
        label(1567,top+27,'0.60 m/s      /      0.84 m PER CYCLE      /      42 FRAMES',15,paper,1.6,1)
        seq=[m.pose(name,j*3.5) for j in range(12)]
        all_p=np.concatenate(seq)
        # Fixed frustum over all twelve samples to preserve lateral shifts.
        cx=(all_p[:,0].min()+all_p[:,0].max())/2
        scale=min(79,118/np.ptp(all_p[:,0]))
        bar(0,top+54,1600,243,off)
        for j,P in enumerate(seq):
            x=18+j*124
            photo(x,top+65,124,151,P,bg=off,scale=scale,focus=(cx,0,.85),ss=4)
            label(x+62,top+225,('%04.1f'%(3.5*j)),12,dim,1,.5)
        # Mark the repeat separately from the twelve evenly spaced samples.
        d.arc((1530,top+119,1564,top+153),220,514,fill=wine,width=3)
        d.polygon([(1537,top+116),(1543,top+129),(1529,top+127)],fill=wine)
        label(1547,top+174,'LOOP',11,wine,1,.5)
        label(1568,top+225,'42.0',12,dim,1,.5)
        for j in range(13):bar(80+124*j,top+237,1,6,line)
        # Bars run continuously from frame zero to the repeat at 42.
        for k,y in [('L',top+254),('R',top+274)]:
            label(42,y,k,13,ink,align=.5)
            bar(80,y-2,1488,4,line)
            last=None
            for j in range(1489):
                s,dur=swingtime(name,k,42*j/1488)
                on=(s>=dur or s==0) and j<1488
                if on and last is None:last=j
                if not on and last is not None:
                    bar(80+last,y-3,j-last,7,wine if k=='L' else dark)
                    last=None
    film(1148,'walk-left')
    film(1445,'walk-right')
    bar(0,1742,1600,188,paper)
    bar(0,1742,1600,1,line)
    label(35,1771,'LOOP SILHOUETTES',15,ink,2.3)
    label(1567,1771,'NO HELD WARNINGS',14,dim,1.8,1)
    m.tex=np.zeros_like(m.tex)
    for i,name in enumerate(score):
        seq=[m.pose(name,j*7) for j in range(6)]
        for j,P in enumerate(seq):
            photo(22+i*796+j*128,1793,128,119,P,0,1,scale=65,ss=3)
    bar(799,1801,1,108,line)
    page.save('out/sheet.png',compress_level=6)
if __name__=='__main__':sheet()
