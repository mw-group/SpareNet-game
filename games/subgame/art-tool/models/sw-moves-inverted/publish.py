"""Produce delivery art and measured notes from the released GLB."""
from audit import *
from functools import lru_cache
from PIL import ImageOps
@lru_cache(None)
def font(face,size):
    return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+face,size)
roman='Baskerville.ttc'
regular='Arial.ttf'
bold='Arial Bold.ttf'
ink='#19232b'
ochre='#e4b673'
rust='#884735'
white='#f2eee4'
mid='#9eafb7'
pale='#dbdedb'
W=1600
def label(x,y,s,color=ink,sz=14,face=regular,space=0,justify='left'):
    f=font(face,sz)
    length=sum(f.getlength(c)+space for c in s)-space
    if justify=='center':x-=length/2
    if justify=='right':x-=length
    for c in s:
        pen.text((round(x),y),c,font=f,anchor='lm',fill=color)
        x+=space+f.getlength(c)
def rect(x,y,w,h,color):
    pen.rectangle((x,y,x+w-1,y+h-1),fill=color)
def tile(p,x,y,w,h,d,up=Z,bg=184,scale=None,center=None,black=False,dist=0,ss=4):
    part=a.draw(p,w,h,d,up,bg,ss,scale,center,black,dist)
    page.paste(part,(x,y))
def view(p,d,up):
    u=unit(d);x=unit(np.cross(up,u));y=np.cross(x,u)
    return p@np.array([x,y,u]).T
def closeup(x,y,w,h,n,t,d,up,focus,scale):
    p=a.skin(n,t)
    tile(p,x,y,w,h,d,up,90,scale,view(focus,d,up))
heights_px=[194,239,252,182,186,185,182,199,234,164,166,172,167]
views=[
    (-Z-Y*.26,-Y),(-Y+.64*X-.16*Z,Z),(-Y+.62*X,Z),(-Z-.58*Y,-Y),
    (X-.63*Y+.21*Z,Z),(-X-.38*Y+.25*Z,Z),(X+.57*Y+.42*Z,Z),
    (-Y-.74*X-.36*Z,Z),(X+.45*Y+.22*Z,Z),
    (X+.26*Y+.7*Z,Z),(-X+.26*Y+.62*Z,Z),(X+.29*Y+.76*Z,Z),(-X-.89*Y+.94*Z,Z)]
callouts={'drop':'HIT   0.95 – 1.10 s','leap':'STEP   2.40 m       /       HIT   0.90 – 1.15 s','creeps':'LOOP       /       0.95 m/s','cling':'LOOP','killed':'THRUST   0.60 s       /       RELEASE   1.05 s','die':'HAIR FALLS   1.80 s'}
def sheet():
    global page,pen
    y0=1452
    H=y0+sum(heights_px)+13*71+52
    page=Image.new('RGB',(W,H),white)
    pen=ImageDraw.Draw(page)
    rect(0,0,W,116,ink)
    label(33,32,'CHARACTER MOTION     /     01 – 13',ochre,14,bold,2.4)
    label(30,77,'The Upside-Down',white,58,roman,.05)
    label(1564,46,'SW–INVERTED',white,19,bold,3,'right')
    label(1564,79,'28 BONES    /    30 FPS    /    UNLIT',mid,14,regular,1.9,'right')
    y=116
    p=a.skin('drop-hold',12)
    for x,w,v,s in [(0,419,-Y,'FRONT'),(419,308,X,'SIDE'),(727,410,Y,'BACK'),(1137,463,-Y+X*.85,'THREE QUARTERS')]:
        tile(p,x,y,w,552,v,bg=177,scale=220)
        rect(x,y+552,w,41,'#b1b1b1')
        label(x+w//2,y+569,s,ink,13,bold,2.3,'center')
    y=709
    # Vignettes of the face, empty embrace and the camera-distance read.
    f=pose('notice',24)
    d=f.r['head']@Y
    closeup(0,y,505,292,'notice',24,d,-Y,f.pt('head',0,.021,.098),1100)
    f=pose('drop',32.4)
    closeup(506,y,505,292,'drop',32.4,-Y+.13*X,Z,V(-.015,.454,-1.985),476)
    tile(a.skin('notice',24),1012,y,378,292,-Z-.56*Y,-Y,90,126)
    tile(a.skin('drop',28.5),1390,y,210,292,-Y-.19*Z,Z,90,81,dist=6)
    for x,s in [(24,'NOTICE    /    0.80 s'),(531,'DROP    /    1.08 s'),(1034,'FROM BELOW'),(1431,'GAME    /    6 m')]:
        label(x,y+273,s,white,12,bold,1.5)
    y=1001
    rect(0,y,W,47,ink)
    label(29,y+24,'READING THE WARNING',white,16,bold,2.4)
    label(1570,y+24,'HERO VIEW     /     6 m',ochre,14,regular,2,'right')
    y+=47
    poses=[(None,0,'CLINGS','REFERENCE'),('drop',17,'DROP','ONE HAND'),('drop',28.5,'DROP','OPEN ARMS'),('leap',14,'LEAP','COIL'),('cling',0,'CLING','REFERENCE')]
    for i,(n,t,s,cap) in enumerate(poses):
        x=i*320
        p=a.skin(n,t)
        tile(p,x,y,320,289,V(.41,-6,-1.28 if i<3 else 1.04),bg=233,black=True,dist=6)
        rect(x,y+289,320,49,'#e9e9e9')
        label(x+160,y+307,s+'   /   '+cap,ink if i in [0,4] else rust,13,bold,1.25,'center')
    y+=338
    rect(0,y,W,66,ink)
    label(28,y+34,'Performance',white,36,roman,.1)
    label(1568,y+33,'12 EVEN SAMPLES PER CLIP     /     SECONDS',mid,14,regular,1.8,'right')
    y+=66
    assert y==y0
    for i,(n,e) in enumerate(lengths.items()):
        h=heights_px[i]
        bg=199 if i%2==0 else 172
        rect(0,y,W,44,white)
        label(29,y+23,'%02d'%(i+1),rust,15,bold,1.7)
        label(82,y+23,n,ink,25,roman,.35)
        label(315,y+23,('CEILING' if n in ceiling_clips else 'FLOOR'),ink,13,bold,1.72)
        label(519,y+23,'%4.2f s'%(e/30),ink,15,regular,1)
        label(1569,y+23,callouts.get(n,''),rust,14,bold,1.25,'right')
        y+=44
        rect(0,y,W,h+27,'#c7c7c7' if i%2==0 else '#acacac')
        d,up=views[i]
        T=np.linspace(0,e,12)
        ps=[a.skin(n,t) for t in T]
        qs=[view(p,d,up) for p in ps]
        allq=np.vstack(qs)
        centre=(allq.min(0)+allq.max(0))*.5
        # A fixed scale and ground reference for all twelve samples.
        scale=min(124/max(np.ptp(q[:,0]) for q in qs),(h-10)/np.ptp(allq[:,1]))
        for c,(t,p,q) in enumerate(zip(T,ps,qs)):
            x=20+c*130
            centre[0]=(q[:,0].min()+q[:,0].max())*.5
            tile(p,x,y,130,h,d,up,bg,scale,centre,ss=5)
            label(x+65,y+h+8,'%0.2f'%(t/30),'#343b40',12,regular,1,'center')
            if c:rect(x,y+h+2,1,10,'#919191')
        y+=h+27
    rect(0,y,W,52,ink)
    label(29,y+26,'THE UPSIDE-DOWN',white,14,bold,2)
    label(1569,y+26,'2 792 TRIANGLES      /      1 SHELL      /      FLAX   1 024 × 1 024',mid,13,regular,1.5,'right')
    page.save('out/sheet.png')
    page.resize((800,H//2),Image.Resampling.LANCZOS).save('tmp/half.png')
    page.crop((0,0,1600,1452)).save('tmp/main.png')
if __name__=='__main__':
    a=Actor()
    sheet()
