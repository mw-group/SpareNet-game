"""Paint the hotel trim sheet. Coordinates on each panel are in hundredths, y down."""
import json, math
from math import sin,cos,pi
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=3
layout=[
 (210,dict(tuft=174,back=144,vel=106,flute=62,clock=194,panel=206,pend=138)),
 (168,dict(pillow=162,cush=146,scroll=90,green=86,rose=124,leaf=84,pot=120,iron=52,gold=90,black=70)),
 (174,dict(radio=262,case=280,side=144,dial=162,page=140,paper=36)),
 (174,dict(wood=290,disc=184,trim=165,rock=135,brick=118,stone=76,ring=56)),
 (144,dict(lid=280,counter=290,vents=240,bell=106,handset=108)),
 (154,dict(crest=294,slot=166,hole=148,ebony=132,log=130,leg=72,hide=82))]
rng=np.random.default_rng(1205)
atlas=Image.new('RGB',(1024,1024))
uv={}
def grid(a,b):
    return np.array(Image.fromarray(rng.normal(size=(b,a)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
def G(z,s):return np.exp(-(z/s)**2)
def E(z):return np.clip(z,0,1)
def waves(u,v):
    j=u+1.4*np.sin(.094*v+u*.12)+1.8*np.sin(.042*v-u*.1)+1.6*n
    return 3.1*np.sin(j*.64)+1.6*np.sin(j*2.65)+5*np.sin(j*.25)+6*grid(23,6)+12*grid(78,5)*.56+4*n
def base(color,f=0,tint=(1,.88,.65)):
    global im,d
    arr=np.zeros((H,W,3))+np.array(color)+np.asarray(f)[...,None]*tint
    im=Image.fromarray(np.clip(arr,0,255).astype('uint8'))
    d=ImageDraw.Draw(im,'RGBA')
def pts(lst):
    return [(round(a*W/100),round(b*H/100)) for a,b in lst]
def pen(w):return max(1,round(w*D/100))
def path(points,col,w=1):
    d.line(pts(points),col,pen(w),joint="curve")
def poly(points,col):
    d.polygon(pts(points),col)
def box(a,b,c,e,col,r=0,o=None,w=1):
    d.rounded_rectangle(pts([(a,b),(c,e)]),pen(r) if r else 0,col,o,pen(w))
def circle(a,b,r,col,o=None,w=1,ry=None):
    if ry==None:ry=r*W/H
    d.ellipse(pts([(a-r,b-ry),(a+r,b+ry)]),col,o,pen(w))
def rim(a,b,c,e,r=2,gold=False,w=1):
    for i,j,f,t in [(0,0,(38,15,18,65),6),(0,0,(49,21,24,170),3.3),(0,.75,(248,173,87,185) if gold else (241,164,95,158),1.25),(0,-.32,(70,33,24,230),1.2)]:
        box(a+i,b+j,c+i,e+j,None,r,f,t*w)
def rivet(a,b,r=.92):
    circle(a,b,r*1.5,(48,25,22,210))
    circle(a,b,r,'#c58242')
    circle(a-.18*r,b-.3*r*W/H,.62*r,'#f6d092')
def flower(cx,cy,s):
    # tapered leaves and three enamel gentians, brushed gold underpaint
    def leaf(x0,y0,x1,y1,x2,y2,w,c):
        p=[];q=[]
        for t in np.linspace(0,1,18):
            a=x0*(1-t)**2+2*(1-t)*t*x1+t*t*x2
            b=y0*(1-t)**2+2*(1-t)*t*y1+t*t*y2
            h=math.atan2((y1-y0)*(1-t)+(y2-y1)*t,(x1-x0)*(1-t)+(x2-x1)*t)
            off=w*math.sin(pi*t)**.9
            p.append((cx+(a+off*sin(h))*s,cy+(b-off*cos(h))*s*W/H))
            q.append((cx+(a-off*sin(h))*s,cy+(b+off*cos(h))*s*W/H))
        poly(p+q[::-1],c);path(p,(255,214,126,185),.58)
    for k in [-1,1]:
        leaf(0,20,7*k,1,24*k,7,2.3,'#bb7436')
        leaf(0,20,5*k,-3,14*k,-4,.94,'#db994b')
        leaf(k*1.5,10,k*1,-1,k*6,-4,1.25,'#cb893d')
        leaf(0,21,8*k,9,19*k,10,.9,'#d48b41')
    leaf(0,21,0,2,0,-13,.86,'#da9742')
    for k in [-1,0,1]:
        a,b=k*14,(-5 if k else -13)
        for i in [-1,1]:
            leaf(a,b,a+1*i,b-11,a+8*i,b-3,2.05,'#b47a44')
            leaf(a,b-1,a+3*i,b-9,a+7*i,b-3,1.27,'#6b8782')
        leaf(a,b,a-1,b-7,a,b-10,2.5,'#c18a44')
        leaf(a,b-1,a-.3,b-5,a,b-9,1.7,'#89a69a')
        rivet(cx+a*s,cy+b*s*W/H,s*1.26)
    rivet(cx,cy+22*s*W/H,1.42*s)
def tuft():
    u=x/25;v=y/27
    m=(u+v)%1-.5
    l=(u-v)%1-.5
    t=np.sqrt(l*l+m*m)
    f=9*np.cos(pi*(x-50)/72)+11-y*.13-21*(l*l+m*m)-50*G(t,.18)-30*G(t,.055)
    f+=(-17*G(l,.025)-16*G(m,.025)+7*G(abs(l)-.06,.025)+6*G(abs(m)-.06,.025))*G(t,.34)
    f+=-20*(G(l,.034)+G(m,.034))+9*(G(l-.053,.03)+G(m-.05,.03))
    f+=14*np.cos(pi*l)*np.cos(pi*m)
    f-=23*G(X,7)+45*G(100-y,17)
    f+=32*G(t,.095)*G(X,4)
    base((98,106,55),f+vel*.76)
    for i in range(1,8):
        for j in range(1,8):
            if (i+j)%2==1:
                a,b=i*12.5,j*13.5
                circle(a,b,2.4,(32,32,18,205))
                circle(a,b,1.82,'#838343')
                circle(a,b-.43,1.16,'#b4a562')
def braid(a,b,c,e,r=3):
    box(a,b+.52,c,e+.52,None,r,(37,28,18,145),3.25)
    box(a,b,c,e,None,r,(191,161,88,223),1.7)
    box(a,b-.46,c,e-.46,None,r,(242,213,137,190),.68)
def upholstery():
    if name=='tuft':tuft();return
    f=vel*.83+18-y*.28
    if name=='pillow':
        f+=14-32*G(X,8)-27*G(Y,7)-28*G(y,13)-13*G(Y-7,3)*grid(19,3)
        base((113,116,65),f);braid(3,3,97,97,12)
    elif name=='cush':
        f+=18*G(y-20,22)-25*G(y,7)-35*G(y-100,18)-13*G(X,8)
        base((98,104,53),f-10*G(y-77,18))
        for j in [16,84]:braid(-10,j,110,j+117)
    elif name=='scroll':
        f+=16*G(y-9,17)-20*G(X,11)-25*G(Y,8)
        base((98,104,53),f)
        p=[(23,115),(21,65)]
        for t in np.linspace(3.35,10.8,70):
            r=(1-(t-3.35)/10)
            p.append((53+37*cos(t)*r,26+19*sin(t)*r))
        for k,c in [(8,(45,33,14,125)),(4,'#6c5926'),(2.5,'#d3b367'),(.8,'#eaca7e')]:
            path(p,c,k)
    elif name=='back':
        base((91,99,55),f-25*G(X,11)-24*G(Y,5)+15*G(y-3,4))
        braid(5,2,95,98,5)
        for i in [9,91]:
            path([(i,3),(i,98)],'#524d29',1.2)
            path([(i+.68,3),(i+.68,98)],'#ad924b',.7)
        flower(50,41,.86)
    else:
        f+=27*G(y-7,10)-35*G(y-100,7)-25*G(X,11)-9*G(y-45,22)
        if name=='green': f+=-22*G(y-55,7)+8*G(y-49,3)
        base((104,110,60),f)
        for j in [6,95]:braid(-10,j,110,j+115)
def brass(shade=0):
    return (18+14*np.cos(x*.086-2.6)+28*G(x-24,8)+25*G(x-75,5)-30*G(x-57,12)+9*n+4*n2+shade)
def metal():
    if name=='gold':
        base((170,114,51),brass(32*G(y-20,18)-37*(y*.01)**2-24*G(y,5)-20*G(y-98,4)),(1,1,.83))
    elif name=='iron':
        base((61,54,55),brass(-.48*y)*.58+18*G(x-30,13),(1,.95,.93))
    elif name=='ring':
        base((161,107,48),brass(45*G(y-24,14)-45*G(y-70,12)+19*G(y-81,7)-31*G(Y,5)))
    elif name=='bell':
        base((180,118,48),brass(46*G(y-27,24)-54*G(y-84,18)-24*G(y,9)+30*G(y-92,3)),(1,1,.84))
        for j in [82,90,97]:
            path([(0,j),(100,j)],'#714023',1.5);path([(0,j+1),(100,j+1)],'#d09548',.8)
    elif name=='leg':
        base((120,64,35),wood*.54-30*G(y,9)+14-y*.25-28*G(X,12)+22*G(x-26,9))
        for j in [16,83]:
            box(-2,j-3,102,j+3,'#5b2b1e')
            box(-2,j-3,102,j+1,'#c7853f')
            path([(0,j-2.4),(100,j-2.4)],'#ebc481',1.8)
    elif name=='hide':
        base((102,43,30),12+10*n+9*n2-24*G(Y,9)-y*.28+22*G(y-12,5))
        for j in [16,84]:
            path([(0,j+1),(100,j+1)],'#50231d',3)
            for i in range(0,100,9):path([(i,j),(i+5,j)],'#d79855',1)
    else:
        f=3*n+3*n2+19*G(y-13,9)-16*G(y-97,8)-y*.12
        if name=='black':f+=brass()* .42
        if name=='handset':f+=34*G(y-12,11)+13*G(y-90,5)-16*G(X,4)-18*G(y-60,17)
        if name=='ebony':f+=24*G(X-4,5)-12*G(X,3)+13*G(y-91,3)-22*G(y-78,3)
        base((56,48,51),f,(1,.88,.78))
def shade():
    # one scallop
    a=(y-5)/76
    f=14*n+3*n2+37*G(X-3,4)-20*G(X,2)-12*G(X,12)+15*G(x-36,32)-12*a
    base((176,95,83),f,(1,.91,.8))
    for j in (2,71):
        path([(-1,j+1),(102,j+1)],'#783935',8)
        path([(-1,j),(102,j)],'#d79956',5.4)
        path([(-1,j-1),(102,j-1)],'#f1c77d',1.5)
    for i in range(0,101,4):
        circle(i,75+sin(i*.25)*2,2.6,'#843e30')
        circle(i,74+sin(i*.25)*2,1.7,'#ffcd82')
    for i in range(0,101,3):
        j=rng.integers(-14,16).item()
        path([(i,78),(i-.9,102)],(160+j,94+j,47+j),3.8)
        path([(i,79),(i-.6,99)],(220+j,157+j,85+j),2)
        path([(i,87),(i-.5,99)],(248+j//2,198+j,113+j),.93)
    flower(50,50,.57)
def botanical():
    if name=='pot':
        f=brass(-35*G(y-14,7)-30*y*.01+36*G(y-5,3)+17*G(y-26,12)-28*G(Y,4))
        base((48,94,72),f*.84,(1,.94,.8))
        for j in [5,10,80,91]:
            path([(0,j+1),(101,j+1)],'#573d22',2.9);path([(0,j),(101,j)],'#dfa959',1.7)
        flower(50,48,1.13)
    else:
        l=x-50;m=np.abs(l)
        s=y-0.65*m-5*np.sin(m*.054+y*.027)
        f=12*n+4*n2+6*np.sin(.27*l)+5*np.cos(.58*s)-27*G((s%9)-4,.55)*E(m/26)-50*G(y-100,24)+29*G(y-32,27)+21*G(X,3)
        base((75,110,52),f+np.where(l<0,11,-11)+50*G(l,2.1)-14*G(l-4,2.3),(1.13,.97,.48))
        for i in range(12,94,9):
            for k in [-1,1]:
                poly([(50+k*3,i),(50+k*49,i-35),(50+k*20,i-11)],(225,231,102,85))
def woodwork():
    if name=='disc':
        r=np.hypot(x-50,y-50)
        base((141,79,45),waves(x*.6,y*.85)+14-22*G(r-51,3)+12*G(r-48,1.5)-16*G(r-41,1.2))
        for rr,c,w in [(45,'#582d20',1),(44,'#e6ab5d',1),(41,'#e5a356',.7),(39,'#683521',.8)]:
            circle(50,50,rr,None,c,w,rr)
        for i in range(16):
            t=i*pi/8
            def dot(r,t):return (50+r*cos(t),50+r*sin(t))
            poly([dot(42.5,t-.071),dot(44,t),dot(42.5,t+.071),dot(41,t)],'#d49546')
        return
    f=10-y*.28-15*G(X,6)-25*G(Y,7)+8*n
    if name=='flute':
        u=(x/33.333)%1*100
        f+=27*G(u-23,17)-35*G(u-75,19)-14*G(X,7)+14*G(y-10,7)
    if name=='trim':
        f+=35*G(y-16,12)-32*G(y-57,9)+16*G(y-74,12)-10*G(Y,7)
    if name=='hole':
        f+=-52-22*G(X,15)-42*G(y,37)+22*G(y-97,7)
    if name=='slot':
        f+=-18*G(y,14)
    if name in ('wood','trim','counter','crest','log','slot'):g=waves(y,x)
    else:g=wood
    if name=='counter':f+=19-16*G(y,12)
    if name=='wood': f+=8-9*G(y,12)
    base((133,72,41) if name!='log' else (94,54,39),f+g)
    if name=='hole':
        base((83,54,42),f+46+g*.55)
    if name=='panel':
        rim(4,4,96,96,2,True);rim(9,10,91,90,5,True,.68)
        for i in [-1,1]:
            for j in [-1,1]:
                path([(50+41*i,50+25*j),(50+29*i,50+40*j)],'#d49548',1)
                rivet(50+36*i,50+34*j,1.12)
        flower(50,51,1.22)
    if name=='pend':
        box(4,0,96,100,(54,21,20,92),2)
        rim(4,0,96,100,5,True);rim(12,4,88,96,7,True,.65)
        path([(50,1),(50,68)],'#57321d',10)
        path([(50,0),(50,66)],'#bd7539',6)
        path([(49,0),(49,65)],'#f1c178',2)
        medallion(50,69,25)
    if name=='crest':
        rim(1,5,99,95,4,True,.81)
        for k in [-1,1]:
            for i in range(3):
                j=40+i*10
                path([(50+k*11,j),(50+k*(38-abs(i-1)*6),j)],'#e5a659',1.35)
                rivet(50+k*(40-abs(i-1)*6),j,.9)
        flower(50,50,.44)
    if name=='vents':
        rim(4,6,96,94,5)
        for i in range(18,85,6):
            box(i-1.6,28,i+1.6,75,'#ce8852',3)
            box(i-1.7,26,i+1.7,73,'#462626',3)
        for a in (9,91):
            for b in (15,85):rivet(a,b)
    if name=='trim':
        for j in [37,49,82]:
            path([(-1,j),(101,j)],'#4e261d',2)
            path([(-1,j+1),(101,j+1)],'#d89957',1.25)
    if name=='counter':
        rim(2,4,98,96,4,True,.77)
        rim(4,8,96,92,3,True,.49)
    if name=='slot':
        box(27,10,73,46,'#512c20',3)
        box(28,10,72,42,'#d79850',3,'#f1c27c',1.4)
        box(34,14,66,38,'#986033',1)
        box(35,16,65,38,'#f3d59f',1)
        for a in (31,69):rivet(a,25,1.65)
        circle(50,76,11,(45,18,21,173))
        circle(50,73,9,'#c1863b','#efbf73')
    if name=='log':
        r=np.hypot(x-50,y-50)+1.8*n
        inner=np.asarray(im).copy()
        f=5*n2+14*np.cos(.99*r)-37*G(r-45,8)-27*G(r-4,7)
        base((176,114,66),f)
        for a in (0.1,2.45,3.61):
            poly([(50+47*cos(a),50+47*sin(a)),(50+28*cos(a-.07),50+28*sin(a-.07)),(50+47*cos(a+.12),50+47*sin(a+.12))],'#633521')
    if name=='flute':
        for j in [6,94]:
            path([(0,j),(101,j)],'#603422',4)
            path([(0,j-1),(101,j-1)],'#dc9b47',2)
def medallion(cx,cy,r):
    def dot(x,y,r,c):
        circle(x,y,r,c,ry=r*W/H*(.53 if name=='pend' else 1))
    for i,c in [(1.13,'#49251b'),(1.035,'#ca8d46'),(.96,'#713e21'),(.9,'#f5cc7c'),(.84,'#a56229')]:
        dot(cx,cy,r*i,c)
    for i in range(71):
        t=i/70
        dot(cx-r*.24*t,cy-r*.41*t*W/H*(.53 if name=='pend' else 1),r*(.81-t*.56),(158+int(t*85),92+int(t*104),47+int(t*68)))
def instrument():
    a,b,r=dict(clock=(50,54,39),dial=(50,50,43),radio=(31,50,23))[name]
    ratio=1.303 if name=="clock" else H/W
    dx=x-a;dy=(y-b)*ratio
    rad=np.hypot(dx,dy)/r
    aa=np.arctan2(dx,dy)
    f=wood+14-y*.25-31*G(X,7)-19*G(Y,6)-22*G(rad-1.12,.1)
    if name=='dial':f=-57+3*n
    bg=np.array((130,70,39))+f[:,:,None]*(1,.87,.64)
    if name=='dial':bg=np.zeros_like(bg)+np.array((57,47,46))+n[...,None]*4
    def layer(R,c,f):
        bg[rad<R]=(np.array(c)+f[...,None]*(1,.91,.69))[rad<R]
    for i,c in [(1.12,-74),(1.085,-21),(1.055,5),(1.01,-57),(.96,-30),(.935,-65)]:
        layer(i,(177,115,54),-24*np.cos(aa)+17*np.sin(aa*4)+4*n+c)
    if name=='radio':
        h=np.sin((x+y*H/W)*1.5)+np.sin((x-y*H/W)*1.5)
        layer(.915,(181,124,73),h*18-45*G(rad-.934,.116)+13*n)
        base((0,0,0));im.paste(Image.fromarray(np.clip(bg,0,255).astype('uint8')))
        rim(2,4,98,96,13,True,.68)
        for i in [42,48,54,60]:
            path([(11,i+1),(51,i+1)],(46,22,21,154),4.25)
            path([(11,i),(51,i)],'#66331e',2.85)
            path([(11,i-.7),(51,i-.7)],'#d18745',.89)
        box(61,18,92,44,'#4f2e22',3,'#d9a35e',2)
        box(63,21,90,41,'#d8ac6f',2)
        for j in range(65,90,2):
            path([(j,24),(j,30+(j%3)*2)],'#7a4428',.76)
        path([(79,22),(79,39)],'#9e3d2a',1.5)
        path([(64,36),(89,36)],'#683c28',1)
        medallion(76.5,67,11.4)
        return
    layer(.918,(226,191,129),-44*G(rad-.96,.19)+5*n+5*n2-8*dy/r)
    base((0,0,0));im.paste(Image.fromarray(np.clip(bg,0,255).astype('uint8')))
    if name=='clock':
        for rr in (.61,.868):circle(a,b,r*rr,None,'#a67543',.89,r*rr/ratio)
        for j in range(12):
            t=j*pi/6
            def tick(j,k):return (a+r*j*sin(t)+k*cos(t),b-(r*j*cos(t)-k*sin(t))/ratio)
            poly([tick(.84,-1.3),tick(.84,1.3),tick(.65,.79),tick(.65,-.79)],'#573626')
        for k in [-1,1]:
            for l in [-1,1]:
                rivet(50+k*40,52+l*38,1.5)
    else:
        for j in range(10):
            t=pi*.57-j*pi/5.6
            u=a+r*.698*sin(t);v=b-r*.698*cos(t)*W/H
            circle(u,v+1,7.1,'#fff0b0')
            circle(u,v,6.7,'#8b5d35')
            circle(u,v-.66,5.88,'#462e25')
            circle(u,v+1.16,4.2,'#79553b')
        medallion(a,b,17)
        circle(a,b,13,'#e8cd99','#774825',1.4)
        flower(a,b,.39)
        box(70,70,92,77,'#533322',1);box(70,68,92,74,'#b47735',1,'#f4cd82')
def leather():
    lid=name=='lid';side=name=='side'
    f=9*n+5*n2-23*G(X,6)-24*G(Y,8)+18*G(y-9,7)-.19*y
    base((107,71,47) if lid else (96,62,44),f)
    # lock seam, stitching, protective caps
    if not lid:
        box(0,30,100,34,'#361d19')
        path([(0,29),(100,29)],'#bd7e45',1.3)
        flower(50,69,.52 if side else .43)
    for a in ([7,93] if side else [21,79]):
        k=6 if side else 4
        if side:k=4
        box(a-k-1,-3,a+k+1,104,(40,19,14,140))
        box(a-k,-2,a+k,103,'#965032',0,'#d3864b',1.2)
        for i in range(0,100,4):
            for j in [-1,1]:path([(a+j*(k-.84),i),(a+j*(k-.84),i+2)],'#dda05d',.59)
        if not lid and not side:
            box(a-5,23,a+5,45,'#593324',3)
            box(a-4.8,22,a+4.8,42,None,2,'#daa058',3.5)
            box(a-3.6,27,a+3.6,57,'#82452e',3,'#bc7947',1)
            rivet(a,38);rivet(a,51);rivet(a,88)
            path([(a-4.8,22),(a+4.8,22)],'#ffdd8f',1)
        if lid: rivet(a,11);rivet(a,89)
    for s in [-1,1]:
        for j in [-1,1]:
            def p(i,k):return (50+s*(50-i*H/W),50+j*(50-k))
            for offs,c in [(2,'#522b1e'),(1,'#e1a457'),(0,'#bb7d3c')]:
                poly([p(0,0),p(16+offs,0),p(16+offs,5),p(11+offs,8),p(8,11+offs),p(5,16+offs),p(0,16+offs)],c)
            path([p(2,14),p(2,2),p(14,2)],'#f0c777',1.34)
            rivet(*p(6,6),1.5*H/W)
    if not side and not lid:
        box(42,20,58,49,'#4c281c',4)
        box(42,20,58,46,'#be7d3d',4,'#f5c17a',1.2)
        box(46,24,54,42,'#8b502e',2,'#5d371f',1)
        box(46,22,54,39,'#d69953',2,'#efc278',1)
        circle(50,30,1.48,'#412117')
        box(49,31,51,36,'#412117')
        rivet(44,32,.8);rivet(56,32,.8)
def pages():
    if name=='page':
        base((234,207,164),8+4*n+3*n2-31*G(X,6)-19*G(Y,6)-46*G(x,9))
        for i in range(14,94,5):
            path([(10,i),(94,i)],(104,86,73,116),.58)
        for j in (9,10):path([(9,j),(95,j)],(175,94,63,165),.58)
        path([(78,10),(78,93)],(156,77,61,119),.55)
    else:
        base((197,157,108),6*n+5*n2+7*grid(2,50)+18*np.sin(132*y/100)+12-.18*y-42*G(y-100,13))
def stones():
    if name=='stone': a,b=1,1
    if name=='rock':a,b=2,4
    if name=='brick':a,b=3,5
    u=x*a/100+.013*n;v=y*b/100+.015*n
    if name!='stone':u+=np.floor(v)%2*.48
    l=np.minimum(u%1,1-u%1);h=np.minimum(v%1,1-v%1)
    r=.145 if name!='brick' else .061
    ed=r-np.sqrt(np.maximum(r-l,0)**2+np.maximum(r-h,0)**2)
    f=9*grid(10,10)+5*n2+10*n+7*np.sin(u*7+v*5)-38*G(ed,.045)+23*G(ed-.077,.035)*np.where(v%1<.52,1,.26)
    f+=np.sin(np.floor(u)*3.4+np.floor(v)*4.64)*10
    if name=='brick':
        base((76,53,44),f*.48-23*G(X,15)-17*G(Y,21)-23*G(y,31))
    else:
        base((164,150,134) if name=='stone' else (128,119,114),f+11-y*.22-12*G(Y,7),(1,.95,.89))
top=0
for height,items in layout:
    left=0
    assert sum(items.values())==1024
    for name,width in items.items():
        W=(width-10)*S;H=(height-10)*S;D=min(W,H)
        y,x=np.mgrid[0:H,0:W];x=x*100/W;y=y*100/H
        X=np.minimum(x,100-x);Y=np.minimum(y,100-y)
        n=grid(6,6)*.65+grid(16,16)*.35
        n2=grid(W//6,H//6)
        vel=n*7+n2*4+grid(19,49)*3
        wood=waves(x,y)
        if name in ('tuft','back','vel','pillow','cush','scroll','green'):upholstery()
        elif name in ('gold','black','ring','iron','bell','leg','hide','handset','ebony'):metal()
        elif name=='rose':shade()
        elif name in ('leaf','pot'): botanical()
        elif name in ('clock','radio','dial'): instrument()
        elif name in ('case','side','lid'): leather()
        elif name in ('page','paper'):pages()
        elif name in ('brick','rock','stone'):stones()
        else:woodwork()
        img=np.array(im,dtype=float)
        patina=2.6*n2+2.2*grid(W//3,H//3)+4*grid(W,H)+1.8*grid(30,42)
        img+=(patina[...,None]*(1,.9,.8))
        rgb=Image.fromarray(np.clip(img,14,255).astype('uint8')).resize((width-10,height-10),Image.Resampling.LANCZOS)
        tile=np.pad(np.array(rgb),((5,5),(5,5),(0,0)),mode='edge')
        atlas.paste(Image.fromarray(tile),(left,top))
        uv[name]=(left+5.5,top+5.5,width-11,height-11)
        left+=width
    top+=height
assert top==1024
atlas.save('tmp/Linden.jpg',quality=97,subsampling=0)
json.dump(uv,open('tmp/uv.json','w'))
