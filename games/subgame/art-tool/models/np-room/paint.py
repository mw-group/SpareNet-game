"""Paint the hotel joinery, linens and metals in a shared UV atlas.
All dimensions here are in texels. Coordinates in this file start at top left.
"""
import numpy as np
from math import pi,sin,cos
S=3
tiles={}
atlas=np.zeros((1024,1024,3),np.float32)
P=5
def color(h):
    if isinstance(h,str):return np.array(list(bytes.fromhex(h)),dtype=float)
    return np.asarray(h)
def clamp(x):return np.clip(x,0,1)
def bell(x,c,w):return np.exp(-((x-c)/w)**2)
def frac(x):return x-np.floor(x)
def start(name,x,y,w,h,base='78432f'):
    global a,X,Y,U,V,W,H,xy,rng
    tiles[name]=(x+P,y+P,w-2*P,h-2*P)
    xy=x,y
    rng=np.random.default_rng(x*83+y+199)
    W=w-2*P;H=h-2*P
    Y,X=(np.mgrid[0:H*S,0:W*S].astype(float)+.5)/S
    U=X/W;V=Y/H
    a=X[...,None]*0+color(base)
def finish(grain=2):
    rgb=a+rng.normal(0,grain,X.shape)[...,None]*S
    rgb=rgb.reshape(H,S,W,S,3).mean((1,3))
    x,y=xy
    atlas[y:y+H+10,x:x+W+10]=np.pad(rgb,((5,5),(5,5),(0,0)),mode='edge')
def tint(f,c=(1,.79,.57)):
    global a
    a+=np.asarray(f)[...,None]*color(c)
def mix(m,c):
    global a
    a+=(color(c)-a)*clamp(m)[...,None]
def fog(d,scale=1):
    return clamp(.5-d/scale)
def noise(x,y,n=256):
    field=rng.normal(0,1,(n,n))
    i=np.floor(x).astype(int)%n;j=np.floor(y).astype(int)%n
    t=frac(x);s=frac(y)
    return ((field[j,i]*(1-t)+field[j,(i+1)%n]*t)*(1-s)
        +(field[(j+1)%n,i]*(1-t)+field[(j+1)%n,(i+1)%n]*t)*s)
def dist(x,y):
    return np.hypot(X-x,Y-y)
def local(fn):
    def wrapped(*args,**kwargs):
        global a,X,Y
        if fn.__name__=='dot':
            x,y,r=args[:3]
            x2,y2=x,y
        else:
            (x,y),(x2,y2),r=args[:3]
        m=r+3
        v=np.s_[max(0,int((min(y,y2)-m)*S)):int((max(y,y2)+m)*S),max(0,int((min(x,x2)-m)*S)):int((max(x,x2)+m)*S)]
        old=a,X,Y
        a,X,Y=a[v],X[v],Y[v]
        fn(*args,**kwargs)
        a,X,Y=old
    return wrapped
@local
def dot(x,y,r,c,o=1):
    mix(o*fog(dist(x,y)-r,.55),c)
def border(s=0,r=1,top=None,bot=None):
    l=np.minimum(X,W-X)-s-r
    t=np.minimum(Y-(s if top is None else top),(H-s if bot is None else bot)-Y)-r
    return np.minimum(0,np.maximum(l,t))+r-np.hypot(np.minimum(l,0),np.minimum(t,0))
def mould(d,k=1,sign=1):
    z=d/k
    tint(-21*bell(z,0,4)-37*bell(z,-.4,.85)+46*bell(z,-2,1)*sign+31*bell(z,2.2,1.15)
         -26*bell(z,4.4,1.05)-18*bell(z,6,3)+12*bell(z,8.4,1.1))
def stroke(x,y,b,c,h,opacity=1,taper=0): # segment x,y -> b,c
    dx=b-x;dy=c-y
    t=clamp(((X-x)*dx+(Y-y)*dy)/(dx*dx+dy*dy+1e-6))
    return fog(np.hypot(X-x-t*dx,Y-y-t*dy)-h*(1-taper*t),.5)*opacity
@local
def line(p,q,r,c='edb867',o=1,taper=0):
    mix(o*stroke(*p,*q,r,taper=taper),c)
@local
def leaf(p,q,w,c='da9845',light='ffe498',shadow=True):
    x,y=p; dx=q[0]-x;dy=q[1]-y
    l=np.hypot(dx,dy)
    if l<.01:return
    t=((X-x)*dx+(Y-y)*dy)/l**2
    d=((X-x)*dy-(Y-y)*dx)/l
    wid=w*np.maximum(0,1-(2*t-1)**2)**.92
    mask=np.maximum(np.abs(d)-wid,l*(abs(t-.5)-.5))
    if shadow:mix(.66*clamp(1-mask/1.12),'623622')
    mix(fog(mask,.58),c)
    mix(fog(mask+.23,.55)*clamp(.55+d*2)*(.86-.25*t),light)
def flower(x,y,r,c='f1c67e',shine='ffedb1',n=8):
    for i in range(n):
        ang=i*pi*2/n
        rr=r*(1 if i%2==0 else .78)
        leaf((x,y),(x+sin(ang)*rr,y+cos(ang)*rr),.139*r,c,shine)
    dot(x,y,r*.25,'834125')
    dot(x,y,r*.194,'f0a534')
    dot(x-r*.04,y-r*.055,r*.09,'fff2bc')
def branch(x,y,w,h,ct=4,c='d29548',light='ffdc89'):
    for s in [-1,1]:
        def path(t):
            return (x+s*w*t,y-h*(1-(1-t)**2)+h*.1*t)
        for i in range(12):
            p=path(i/12);q=path((i+1)/12)
            line(p,q,1.4,'6c361c',.55)
            line(p,q,.7,light,.92)
        for i in range(ct):
            t=.19+i*.64/max(1,ct-1)
            p=path(t)
            for side in [-1,1]:
                f=1 if side==-1 else .83
                q=(p[0]+s*w*(.18+.09*side)*f,p[1]-h*.25+h*.5*side)
                leaf(p,q,min(abs(w)*.047,abs(h)*.19),c,light)
        leaf(path(.88),path(1.15),.045*abs(w),c,light)
def fir(x,y,h):
    line((x,y+.02*h),(x,y+h*1.12),h*.032,'f5c475',taper=.58)
    for i in [3,2,1,0]:
        z=y+i*h*.195
        l=h*(.14+.045*i)
        t=clamp((Y-z)/(.34*h))
        k=(np.abs(X-x)-l*(t**1.42))
        m=np.maximum(np.maximum(k, z-Y),(Y-z-.288*h)-.22*np.abs(X-x))
        mix(fog(m-.86,.65)*.67,'6c3c23')
        mix(fog(m,.54),'d69544')
        mix(fog(m+.1,.57)*clamp(x-X+.4),'ffd986')
def wood(horizontal=False,dark=0,scale=1):
    # Flow long tapered grain strokes around the occasional burl.
    x,y=(Y,X) if horizontal else (X,Y)
    x=x/scale;y=y/scale
    d=x+4.2*np.sin(y*.042+x*.055)+1.8*np.sin(x*.161-y*.024)+.55*np.cos(y*.12-x*.16)
    d+=noise(x*.027,y*.026)*.81
    for _ in range(5):
        cx=rng.uniform(0,x.max());cy=rng.uniform(0,y.max())
        d+=(x-cx)*1.56*np.exp(-((x-cx)/17)**2-((y-cy)/35)**2)
    t=d*.106+.33*np.sin(d*.15)+noise(d*.07,y*.026)*.21
    f=noise(d*.125,y*.017)*8+noise(d*.52,y*.064)*4+noise(d*.048,y*.009)*11
    f+=5*np.sin(t*6.28)-14*bell(frac(t),.42,.05)+8*bell(frac(t),.5,.066)
    f+=6*noise(x*.038,y*.055)+3*noise(x*.2,y*.2)
    tint(f*1.08+13-24*V-11*(2*U-1)**2-dark,(1,.755,.51))
def soft(d,s=1):
    tint(-33*bell(d,0,5*s)-17*bell(d,0,1.1*s)+24*bell(d,2*s,.85*s))
def vignette(strength=1):
    tint(-strength*(26*(2*U-1)**6+26*(2*V-1)**6))
def cloth():
    tint(4*noise(X*.142,Y*.14)+6*noise(X*.045,Y*.05)+2*np.sin(2.7*X)+2*np.sin(3.1*Y),(1,1,.82))
def metal():
    sh=22*np.cos(U*2*pi-1.6)+19*np.sin(U*6*pi+1)+10*np.sin(5*U*pi)
    sh+=sum(bell(U,c,w)*k for c,w,k in [(.18,.029,58),(.26,.068,-44),(.62,.04,48),(.77,.023,32),(.98,.043,-47)])
    tint(sh+noise(X*.08,Y*.044)*6+noise(X*.22,Y*.19)*4,(1,.94,.63))
    tint(41-106*V+8*np.sin(pi*V)-22*bell(V,.79,.038)+32*bell(V,.134,.028),(1,.93,.6))
    mix(.43*bell(V,.03,.026),'ffedb8')
    mix(.35*bell(V,.967,.029),'542c20')
def silk(x,y):
    # small jacquard lattice
    s=np.cos(x)*np.cos(y)
    return 3*s+5*bell(s,.86,.083)+3*bell(s,.1,.06)
def paint():
    start('door',0,0,188,384)
    wood()
    vignette(.7)
    for t,b in [(34,237),(260,343)]:
        rise=bell(U,.5,.225)
        top=t-13*rise
        bot=b-7*rise
        d=border(22,4,top,bot)
        mould(d,1.31)
        inlay(d-12)
        tint(-19*bell(d,12,6)+7*bell(d,18,1.6))
    for d in [np.minimum(X,W-X)-17,Y-10,H-Y-11]:soft(abs(d),.55)
    branch(W/2,168,28,32,2)
    flower(W/2,120,18)
    line((W/2,136),(W/2,205),1,'edb25e',taper=.7)
    leaf((89,197),(89,214),3.6)
    for s in [-1,1]: leaf((89,154),(89+s*12,135),2.6)
    branch(89,314,32,9,3)
    fir(89,277,28)
    # Contact shadows below the lock and oval cartouche
    tint(-26*bell(X,161,10)*bell(Y,195,22)-24*bell(X,155,14)*bell(Y,191,3))
    tint(-17*bell(X,89,18)*bell(Y,89,9))
    finish()
    start('armoire',188,0,132,384)
    wood()
    vignette(.66)
    d=border(15,7,38-19*bell(U,.5,.29),H-34+11*np.sin(6.28*U-1.3))
    mould(d,1.14)
    tint(-19*bell(d,10,8)+11*bell(d,17,1.5))
    inlay(d-11)
    fir(W/2,92,72)
    line((61,160),(61,251),.91,'f6c474',taper=.58)
    for s in [-1,1]:
        for i in range(2):
            leaf((61,194+23*i),(61+s*(17+6*i),166+21*i),3.5)
    flower(61,251,9)
    tint(-41*bell(X,W-12,11)*bell(Y,H*.53,11))
    for y in (54,318):
        metal_hinge(5,y)
    finish()
    start('side',320,0,136,384)
    wood(dark=9)
    vignette(.92)
    mould(border(13,3),.84)
    tint(-21*bell(Y,0,32)-12*bell(Y,H,12))
    finish()
    start('post',456,0,72,384)
    wood(scale=.73)
    tint(35*np.cos((U-.45)*pi)-21+23*bell(U,.16,.044)-26*bell(U,.83,.05)+10*bell(U,.68,.034))
    tint(-38*bell(V,0,.099)-28*bell(V,1,.061)+22*bell(U,.068,.02)-13*bell(U,.99,.04))
    finish()
    start('trim',528,0,100,384)
    wood(scale=.78)
    tint(-23+22*np.sin(pi*U)+29*bell(U,.14,.031))
    mould((U-.32)*W,.9)
    mould((U-.84)*W,.81)
    inlay(2*(X-52))
    finish()
    start('curtain',628,0,160,384,'a24c49')
    # outer edge on left, gold rope at 60 percent down
    t=U*5.5+.05*np.sin(V*10+U*23)
    q=2*pi*t
    folds=24*np.cos(q-1.35)+11*np.cos(2*q-1.3)-24*bell(frac(t),.75,.15)
    tint(folds+silk(U*44+np.sin(q),V*72)-21*(U-.5)**2-31*bell(V,0,.075)-21*bell(V,1,.11),(1,.78,.63))
    tint(-46*bell(V,.59,.061)+12*bell(V,.523,.028)+12*bell(V,.655,.036))
    cloth()
    tint(13*bell(V,.21,.24)-19*bell(V,.98,.064)+8*bell(V,.89,.042))
    for d in [W-X-6,H-Y-8]:
        mix(.76*bell(d,0,1.5)+.67*bell(d,4,.8),'e7a868')
    k=Y-.59*H-6*np.sin(pi*U)
    twist=2*pi*(X*.11-k*.075)
    mix(fog(abs(k)-9)*.8,'51232a')
    mix(fog(abs(k)-7),'cc873b')
    tint(fog(abs(k)-7)*(23*np.cos(twist)+42*np.sin(twist)+39*bell(k,-3,3)-42*bell(k,6,2)))
    finish(2.7)
    start('moss',788,0,236,384,'737546')
    cloth()
    tint(10*np.cos(U*9+.7)-8*bell(U,.1,.045)-4*bell(U,.91,.07)+silk(37*U,57*V),(1,.98,.81))
    tint(-29*(2*U-1)**8-25*bell(V,0,.11)-16*bell(V,1,.05)+6*np.cos(V*27+3*U),(1,.9,.45))
    k=Y-H*.686
    for s in [-1,1]:
        for d in [31,35,52,61]:
            mix(.95*bell(k,s*d,1.7 if d==35 or d==52 else .81),'edc47b')
        for x in range(-3,W+8,9):
            for j in [-1,1]:
                line((x, H*.686+s*43),(x+4.9,H*.686+s*43+j*4.8),1.3,'e5b86b',taper=.48)
        for x in range(6,W,6):dot(x,H*.686+s*57,1,'eacd89')
    for x in range(5,W+31,36):
        fir(x,H*.686-22,38)
        for s in [-1,1]:
            leaf((x+18,H*.686+12*s),(x+18,H*.686+23*s),3,'ddb46b')
    tint(-24*(2*U-1)**8-14*bell(V,1,.02)+5*np.sin(U*41+V*9))
    for t in (U,1-U):
        f=(t-.095+.013*np.sin(17*V+.5))
        tint(12*bell(f,.024,.035)-23*bell(f,-.045,.06))
        for ym,slope in [(.19,.32),(.105,-.49),(.86,.27),(.935,-.64)]:
            k=V-ym+.04-slope*t
            tint(bell(t,.113,.134)*(11*bell(k,-.024,.019)-22*bell(k,0,.014)))
    tint(3*np.cos(2.89*X+2.21*Y)+3*np.sin(3.03*X-2.22*Y),(1,1,.73))
    finish(3.4)
    start('board',0,384,248,256,'854d32')
    wood(True,scale=.93)
    vignette(.68)
    d=border(7,11)
    tint(16*bell(d,-4,1.3))
    inlay(d)
    inlay(d-4,.65)
    tint(14*bell(d,-4,1.12)+5*bell(V,.6,.39))
    finish()
    start('linen',248,384,224,256,'ebd2ac')
    cloth()
    tint(silk(40*U,43*V)-31*(2*U-1)**6-21*bell(V,0,.19)-15*bell(V,1,.03),(1,1,.85))
    for s in [-1,1]:
        t=U if s>0 else 1-U
        for yu,j in [(.12,.58),(.27,-.22),(.8,.41),(.94,-.4)]:
            b=V-yu-t*j-.04*np.cos(t*21)
            tint((12*bell(b,.027,.02)-23*bell(b,0,.022))*bell(t,.1,.13),(1,.9,.77))
    # Pillow contact, soft enough for either placement.
    r=((np.abs(U-.493)/.323)**3.5+(np.abs(V-.257)/.25)**3.5)**(1/3.5)
    tint(-37*clamp((1.31-r)*2.7)-12*bell(r,.94,.15)+7*bell(V,.889,.036),(1,.92,.78))
    for y in [H-23,H-18,H-7]:tint(-37*bell(Y,y,1.1)+15*bell(Y,y-2,1))
    finish()
    for i in range(2):
        start('dent' if i else 'pillow',472,384+i*128,224,128,'f2dab2')
        cloth()
        u=U*2-1;v=V*2-1
        d=(u**4+v**4)**.25
        tint(-51*d**5+silk(X*.19,Y*.19)+7*V,(.86,.94,.82))
        for s in [-1,1]:
            for j in [-1,1]:
                for f in [.22,.65,1.22]:
                    b=(1-s*u)*f-(1-j*v)
                    tint((13*bell(b,.072,.044)-25*bell(b,0,.051))*bell(1-s*u,.14,.22)*bell(1-j*v,.14,.22))
        if i:
            r=np.hypot((u-.05)*1.68,v+.048)
            t=np.arctan2(v,u)
            tint(-72*bell(r,.12,.47)+13*bell(r,.74,.14)+bell(r,.63,.24)*(8*np.cos(t*13)-15*bell(np.cos(7*t+r),.78,.18)),(.88,1,.88))
        tint(21*bell(d,.96,.025)-27*bell(d,.92,.017))
        finish()
    start('gold',696,384,168,256,'ae7134')
    metal()
    finish()
    start('china',864,384,160,256,'dcccb3')
    tint(11*np.sin(U*2*pi)-22*bell(U,.87,.118)+20*bell(U,.17,.035)+12*bell(U,.57,.023)+21-71*V**2,(.91,1,.89))
    tint(3*noise(X*.096,Y*.071))
    finish(1.1)
    start('head',0,640,300,126)
    wood()
    d=border(9,7)
    mould(d)
    inlay(d-8)
    flower(W/2,36,18)
    branch(W/2,65,83,17)
    tint(-23*V**3+28*bell(Y,4,1.22)-12*bell(d,0,1.4))
    finish()
    start('frieze',0,766,300,66)
    wood(True)
    soft(np.minimum(Y,H-Y),.78)
    for y in [7,H-6]:inlay(Y-y,.69)
    flower(W/2,H/2,17)
    branch(W/2,43,90,17,5)
    finish()
    start('drawer',300,640,180,90,'85492e')
    wood(True)
    mould(border(7,4),.82)
    inlay(border(14,2),.63)
    branch(W/2,57,50,12,3)
    tint(-55*bell(dist(W/2,H/2),0,16))
    finish()
    start('night',300,730,180,102)
    wood()
    mould(border(9,4,18-9*bell(U,.5,.23)),.95)
    fir(85,23,38)
    branch(85,72,43,12,3)
    finish()
    start('rose',480,640,160,192,'b06055')
    cloth()
    d=(abs(2*U-1)**4+abs(2*V-1)**4)**.25
    tint(-52*d**4+silk(X*.32,Y*.34)*1.35+7*np.sin(U*10-V*4))
    tint(-38*bell(d,.9,.03)+31*bell(d,.94,.023))
    for x in [41,108]:
        for y in [52,129]:
            k=dist(x,y)
            tint(-39*bell(k,0,8)+15*bell(k,9,5))
            dot(x,y,3.5,'662f2b')
            dot(x,y,2.5,'c57759')
            dot(x-.5,y-1,1,'e7ac78')
    finish(2.9)
    start('silver',640,640,128,192,'899fa4')
    d=border(3,5)
    tint(9*np.cos(U*3-2)-11*V+11*noise(X*.029,Y*.019)+4*noise(X*.1,Y*.1),(.6,.68,.7))
    k=U+.96*V
    tint(20*bell(k,1.05,.21)+13*bell(k,.73,.04)-36*bell(d,0,5)+22*bell(d,5,1.3),(.84,.81,.77))
    finish(1.7)
    start('petals',768,640,128,192,'9b784e')
    for j in range(10):
        for i in range(-1,7):
            x=(i+j%2*.5)*20.2+rng.uniform(-4,4);y=5+j*19+rng.uniform(-4,4)
            flower4(x,y,rng.uniform(12,18))
    tint(-72*V**2+11*noise(X*.068,Y*.037))
    finish()
    start('frost',896,640,128,192,'567788')
    d=border(3)
    f=noise(X*.14,Y*.11)*7+noise(X*.047,Y*.087)*11
    tint(f+22*V-22*bell(d,0,4),(.88,.95,1))
    mix(clamp(.8-d/25+f/36)*.51,'c0ced1')
    for x in range(W):
        yy=H-abs(noise1(x))*21
        mix(.44*bell(X,x,.59)*clamp((Y-yy)/3),'cbdbd7')
    for k in [X-W/2,Y-H*.33]:
        mix(fog(abs(k)-2.7),'603225')
        mix(.83*bell(k,-1.6,.72),'c68a54')
        tint(-32*bell(abs(k),3.5,2))
    finish()
    start('foot',0,832,240,112)
    wood(True)
    mould(border(8,9))
    inlay(border(16,5))
    fir(115,23,41)
    branch(115,75,58,16,3)
    for x in (87,143):fir(x,44,20)
    finish()
    start('inner',0,944,240,80,'5b3429')
    wood(dark=11,scale=.73)
    vignette(.81)
    finish()
    start('flute',240,832,160,192,'834331')
    wood(scale=.73)
    n=U*4
    tint(4+29*np.cos(n*2*pi-2)+16*bell(frac(n),.18,.066)-22*bell(frac(n),.93,.12)-31*bell(V,0,.105)-24*bell(V,1,.1))
    tint(-23*bell(V,.97,.078)-22*bell(V,.052,.09)+15*bell(V,.68,.21))
    finish()
    start('lamp',400,832,180,192,'f0ce94')
    cloth()
    k=X-W/2
    tint(19*np.cos(U*pi*2-pi)-26*V**4+10*np.sin(pi*V)-24*bell(V,0,.13)+silk(X*.42,Y*.33),(.72,.87,.83))
    for d in [X,W-X]:
        tint(-32*bell(d,0,4)+11*bell(d,6,2))
    for i in range(3):
        x=W*(i+.5)/3
        y=H*(.46 if i==1 else .52)
        flower(x,y,16,'b77730','e49e32')
        for s in [-1,1]:
            for j in range(2):leaf((x,134-j*15),(x+s*(20-5*j),111-j*16),3.6,'806038','c08634')
        line((x,y+12),(x,142),1.17,'996331')
    piping(Y-8)
    piping(H-Y-10)
    tint(11*bell(V,.62,.2)-16*bell(V,1,.021))
    finish(1.8)
    start('sprig',580,832,100,192,'e4cfad')
    tint(13*np.sin(2*pi*U)-29*(U*2-1)**4-32*V**2-27*bell(V,0,.1)+4*noise(X*.09,Y*.12))
    for s in [-1,1]:
        for j in range(3):leaf((45,131-j*17),(45+s*(25-4*j),98-j*17),4,'93713a','c19448')
    line((45,55),(45,148),1.23,'99632e')
    flower(45,46,17,'c08539','f6c972')
    for d in [Y-12,H-Y-15]:piping(d)
    finish()
    start('plate',680,832,100,192,'bd813a')
    metal()
    mould(border(7,18),.79)
    for y in [21,H-21]:
        dot(45,y,4,'663622')
        dot(45,y-1,3,'e6ae57')
        line((43,y-2),(47,y),.7,'633421')
    tint(-53*bell(dist(45,68),0,29))
    dot(45,119,9,'e2b269')
    dot(45,118,8,'452829')
    mix(fog(abs(X-45)-(2+(Y-116)*.15))*fog(Y-141)*fog(117-Y),'452829')
    finish()
    start('opal',780,832,100,192,'ffdda1')
    tint(19*np.cos(2*pi*U-pi)+19*np.sin(pi*V)-61*V**5-10*bell(V,.03,.1)+4*noise(X*.08,Y*.03),(.6,.95,1))
    tint(-31*bell(U,0,.08)-31*bell(U,1,.08))
    # Fine curving etching at the base of each glass flute.
    for t in (U,1-U):
        d=V-.812+.37*(t-.5)**2
        tint(-29*bell(d,0,.008)+12*bell(d,.011,.009))
    k=np.abs(U-.5)-.061*clamp(1-((V-.681)/.105)**2)
    tint(clamp((.11-np.abs(V-.681))*155)*(-21*bell(k,0,.013)+9*bell(k,.021,.017)))
    finish()
    start('bowl',880,832,144,192,'ecdbc2')
    d=(abs(U*2-1)**3+abs(V*2-1)**3)**(1/3)
    tint(-41*d**3-31*bell(d,.8,.25)+46*bell(d,.973,.037)+14*V+5*noise(X*.08,Y*.1),(.95,.98,.85))
    for r,c in [(12,'b1a089'),(10,'754932'),(8,'c6965b'),(6,'593a2d'),(4,'473131')]:dot(W/2,H*.39,r,c)
    finish()
    return np.clip(atlas,14,255).astype(np.uint8)
def noise1(x):return .42+sin(.46*x)*.29+.3*cos(x*1.42)+sin(.17*x)*.26
def inlay(d,k=1):
    mix(bell(d,0,.89*k)*.79,'ce894a')
    mix(bell(d,-.34,.52*k)*.56,'f9cb78')
def metal_hinge(x,y):
    k=abs(X-x)
    mix(fog(k-3)*fog(abs(Y-y)-13),'492a21')
    mix(fog(k-2.2)*fog(abs(Y-y)-12),'ba7935')
    mix(bell(X,x-1,.73)*fog(abs(Y-y)-11),'ffdc81')
def flower4(x,y,r):
    theta=rng.uniform(0,pi)
    u=(X-x)/r;v=(Y-y)/r
    light=rng.uniform(-19,14)
    for i in range(4):
        t=theta+i*pi/2
        a=u*cos(t)+v*sin(t); b=-u*sin(t)+v*cos(t)
        d=(np.abs((a-.53)/.48)**2.4+np.abs(b/(.24+.16*clamp(a*2)))**2.4)**(1/2.4)
        m=clamp((1-d)*10)
        mix(.68*clamp((1.27-d)*5),'6c4b31')
        mix(m,'ecddba' if i%2 else 'faf0d6')
        tint(m*(light-24*v-15*bell(b,0,.08)+18*bell(d,.78,.15)-63*bell(a,0,.42)))
    dot(x,y,r*.146,'8d592d')
    dot(x,y-.8,r*.082,'f6cf77')
def piping(d):
    mix(fog(abs(d)-3),'b67a35')
    mix(bell(d,-2,1),'ecc06c')
    mix(.92*bell(d,5,.91),'986134')
if __name__=='__main__':
    from PIL import Image
    Image.fromarray(paint()).save('tmp/test.jpg',quality=97,subsampling=0)
