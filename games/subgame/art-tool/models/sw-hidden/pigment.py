"""Procedural paint for the 512 square. Colour is authored in display space.
The brush field is evaluated in blade coordinates, including across the atlas cut.
"""
import numpy as np
from form import blade_panel, depth, width, grind
from math import pi
rng=np.random.default_rng(945)
paper=rng.standard_normal((512,512)).astype('f')
def n(x,y,a=1,b=1,k=0):
    x=x/a+31.85*k; y=y/b-21.39*k
    ix=np.floor(x).astype('i');iy=np.floor(y).astype('i')
    dx=x-ix;dy=y-iy
    def r(i,j):return paper[(iy+j)%512,(ix+i)%512]
    return (r(0,0)*(1-dx)+r(1,0)*dx)*(1-dy)+(r(0,1)*(1-dx)+r(1,1)*dx)*dy
def sat(v):return np.clip(v,0,1)
def soft(a,b,x):
    v=sat((x-a)/(b-a))
    return v*v*(3-2*v)
def mix(a,b,t):return a+(b-a)*t
def gauss(x,w):return np.exp(-(x/w)**2)
def rgb(v,r,g,b):return v[...,None]*np.array([r,g,b])
def wash(v):
    t=sat((v-8)/100)
    return np.stack((v*1.032-.6,v,v*.964+1.4-2*t),-1)
def brush(x,y):
    return n(x,y,5,70,3)+.48*n(x,y,1.4,37,17)+.28*n(x,y,.67,14,9)
def dust(x,y):
    return 2.8*n(x,y,.7,.7,40)+2.1*n(x,y,1.5,3,31)+2.3*n(x,y,4,4,31)
# Direction, width, value and sweep of individual loaded brush marks.
strokes=[
 (3,41,22,228,16,55,8),(9,151,60,351,23,48,17),(29,140,52,256,13,9,0),
 (63,172,49,481,21,7,9),(47,271,74,442,16,74,3),(4,353,27,609,12,71,-1),
 (7,306,61,619,25,45,8),(26,383,57,636,18,9,17),(68,430,47,748,14,42,11),
 (25,563,57,920,21,46,21),(13,605,48,847,20,16,17),(59,765,20,1019,13,59,20),
 (10,732,50,1001,18,36,-24),(55,787,70,1005,10,71,0),(27,860,72,1053,23,11,8),
 (42,920,81,1191,23,63,14),(17,1000,70,1221,22,79,14),(30,1020,62,1168,8,43,9),
 (43,1044,81,1255,8,97,17),(15,959,16,1226,15,45,13),(47,1085,7,1324,19,10,10),
 (7,1181,34,1373,12,59,-5),(12,1216,66,1413,14,54,18),(45,1152,72,1359,25,7,-9),
 (51,1243,70,1437,12,70,10),(13,1282,29,1477,17,45,-4)]
def steel(x,h,front):
    y=h-90
    z=0 if front else 1871
    t=sat(y/1450)
    # account for the taper of the diagonal chisel
    f=grind(h)
    edge=x-78*f
    u=np.minimum(78,np.maximum(x,78*f-.55))
    d=u-78*f
    sp=78-u
    radius=np.hypot((78-u)*width(h)/78,h-161)
    notch=radius-15
    back=np.minimum(sp,notch)
    at=depth(h)*78/width(h)
    sm=78-at
    if front:
        # The blunt side occupies the rightmost strip.
        u=np.minimum(u,sm)
    down=n(u,y,2,5,81)
    q=dust(u,y+z)
    # black steel underpainting. Long, uneven dragged bristle fields
    Y=y+z
    v=u+4*n(u,Y,42,76,2)+.67*n(u,Y,4,20,9)+.32*down
    grain=brush(v,Y)
    light=soft(-.95,1.2,n(v,Y,36,190,17)+.28*grain)
    ink=14+13*light+7*grain+2.7*n(v,Y,1.3,48,21)
    for i,(a,b,c,e,r,tone,bow) in enumerate(strokes):
        if not front:
            b,e=1430-e,1430-b
            a,c=74-c,74-a
            bow*=-1.14
        if y.min()>e+45 or y.max()<b-45:continue
        p=(y-b)/(e-b)
        arc=(u-mix(a,c,p)-bow*4*p*(1-p)+1.65*n(u,Y,30,54,i)+.21*down)
        bristles=n(arc,Y,2.1,47,i)+.6*n(arc,Y,.84,24,i+3)
        pressure=1-np.abs(arc/r)**1.6-((p-.52)*1.9)**2
        mask=soft(-.055,.42,pressure+.155*bristles+.10*grain+.023*q)
        ink=mix(ink,tone+4*grain+bristles*4,.76*mask)
    # A few loaded and nearly dry passes. Stray bristles separate as the
    # light climbs across the old grain and falls away.
    for start,end,cx,dx,w,dv in [(192,335,6,51,10,32),(431,631,26,43,11,41),
                                   (743,915,34,-14,15,21),(1001,1170,21,59,16,49),
                                   (1162,1283,16,23,6,36),(1251,1372,60,-15,9,38)]:
        a=(y-start)/(end-start) if front else (1381-y-start)/(end-start)
        a=np.clip(a,-1,2)
        arc=cx+dx*a-26*a*(1-a)
        dist=(u if front else 78-u)-arc+1.8*grain
        br=brush(dist,Y*.84)
        blade=soft(.1,.6,1-((a-.5)*1.99)**2-(dist/w)**2+.26*br+.19*down)
        ink+=blade*dv*soft(-.68,.63,br)
    # The facets meet in narrow irregular bands of ground steel.
    ridge=u-78*(.665+.335*f)+1.4*n(u,Y,12,100,6)+.24*down
    ink+=soft(-1,1,ridge)*(5+8*grain+5*n(u,Y,14,150,43))
    ink+=gauss(ridge-1.4,1.6)*14*soft(.2,1,light+.2*grain)
    ink-=gauss(ridge+1.5,1.8)*7
    edgePlane=d-15*(1-f)+.85*n(u,Y,7,57,11)+.3*down
    ink+=soft(.43,-.44,edgePlane)*(14+7*grain+11*n(v,Y,13,106,3))
    ink+=soft(1340,1364,y)*soft(21,4,d)*(32+12*grain)
    ink-=gauss(edgePlane-1.1,1.7)*10
    ink=mix(ink,ink*.4+3,soft(20,1,y+4*grain))
    # The old bearing left a pale pressure scar around the hollow.
    patina=notch+.78*down+.45*grain
    ink=mix(ink,8+3*grain,.88*soft(12,7,patina))
    ink+=gauss(patina-10,1.2)*(17+8*grain)
    ink=mix(ink,145+19*grain,.85*soft(6.2,4.3,patina))
    ink=mix(ink,25+5*grain,.94*soft(4,3.3,patina))
    # Broken light dragged off the spine in long, intermittent sweeps.
    run=Y+14*grain
    broken=n(v,run,8,60,6)+.48*n(u,Y,1.55,26,18)
    shoulder=soft(-.17,.64,broken+.33*grain)
    ink=mix(ink,ink+68+28*grain,soft(17,4,back-.27*q)*shoulder*soft(19,39,notch))
    chips=n(u,Y,2,5,3)
    gather=n(u,Y,4,46,13)
    glint=2.9+1.55*gather+1.24*chips+1.1*grain+3.8*shoulder
    glint=mix(glint,2.55+.32*chips,soft(13,3,notch))
    rim=sat(.65+glint-back-.08*q)
    rimlight=227+12*n(u,Y,2.1,12,20)+5*grain
    loss=soft(-.6,-1.45,n(1,Y,1,34,1)+.39*chips)
    rimlight-=loss*132*soft(7,18,notch)
    ink=mix(ink,rimlight,rim)
    # The cutting land has a drawn-out red lip, then a hair of bare steel.
    drag=n(d,Y,3,55,16)+.35*n(d,Y,1,6,10)
    line=6.1-2.75*t-1.82*soft(.93,1,t)+.54*drag+.29*down
    slit=d-line
    bare=2.46+.48*drag+.43*chips+.55*gather
    flare=soft(.34,1.1,grain+.51*drag)*soft(6,20,notch)
    ink=mix(ink,9+.65*q,soft(bare+2.45,bare+.22,slit))
    ink=mix(ink,160+55*drag,flare*soft(11,0,slit-.25*q))
    ink=mix(ink,231-55*soft(-.31,-1.41,gather+.5*chips)+9*grain,sat(.64+bare-slit))
    ink=np.clip(ink+q,7,243)
    color=wash(ink)
    red=rgb(1+drag*.097+.04*down+.012*q+.065*grain,154,49,36)
    red*= (1-.29*gauss(slit-.3,1)-.20*gauss(y,18))[...,None]
    red=mix(red,wash(rimlight),(.89*sat(1.24-d-.11*q)*soft(.16,1.18,broken))[...,None])
    color=mix(color,red,(sat(.68-slit)*soft(.999,.978,t))[...,None])
    if front:
        spx=(x-sm)/(92-sm)
        # Run the same gouache over the two spine corners.
        m=n(x,y,4,82,20)+.45*n(x,y,2,13,23)
        side=54+22*m+6*brush(x,y)+dust(x,y)
        side+=68*soft(.1,1.2,m)*soft(.5,.15,spx)
        side*=1-.43*soft(17,10,np.abs(h-161))
        side=mix(side,225+7*m-78*loss,sat((abs(spx-.52)-.31)*7+.44*m))
        side=mix(side,203+9*m,soft(1509,1540,h))
        color=mix(color,wash(side),sat((x-sm-.2)*1.6)[...,None])
    return color

def binding(x,y):
    z=y*367/254
    a=(x-33)*2*pi/110
    # Cloth, rubbed through at the highest part of the weave.
    grain=dust(x,y)
    fold=n(x,z+.22*x,7,3,33)
    light=.54+.35*np.cos(2*a)+.25*np.cos(a+.44)
    cloth=65+43*light+8*fold+5*n(x,z,4,17,80)+grain
    cloth-=17*gauss(np.mod(z+6*np.sin(a)+.2*grain,26),2.2)
    # Crossed cords, each alternately passing above and below the other.
    u=(x-33)/55+.026*np.cos(.053*z)+.014*n(x,z,12,26,4)
    v=z/37.25+.034*np.sin(z*.095)+.028*n(x,z,13,68,1)+.021*np.cos(a*2-.5)
    def cord(hand):
        a=v-hand*u+.031*n(x,z,22,27,hand*4)+.035*np.cos(hand*3.3*u+v*1.55)
        loc=(a+.5)%1-.5
        b=(v+hand*u)*30
        dry=n(loc,b,.038,13,27)+.5*n(loc,b,.019,3,32)
        edge=loc+.006*grain+.006*dry
        core=soft(.183,.154,abs(edge))
        shade=.81*soft(.33,.135,abs(edge-.032))
        roll=soft(.17,.057,abs(loc+.035))
        val=11+(19+19*light+7*dry)*roll+5*light+grain*.68
        val+=gauss(edge+.092,.024)*(9+5*dry)*light
        val-=gauss(edge-.065,.026)*11
        val+=3*n(loc,b,.016,18,12)
        return core,shade,val
    def lay(base,layer):
        c,d,t=layer
        return mix(base*(1-d),t,c)
    A,B=cord(1),cord(-1)
    # One turn catches the other at each crossing.
    v0=mix(lay(lay(cloth,A),B),lay(lay(cloth,B),A),soft(-.25,.25,np.cos(2*pi*v)*np.cos(pi*u)))
    # tight finishing turns
    for dist,rev in [(z,1),(364-z,-1)]:
        d=dist+1.6*np.cos(a+.26)+.16*grain+1.1*n(x,z,15,16,4)
        q=(d+4)%8-4
        band=13+soft(4.2,1,abs(q+.6))*(19+17*light)+grain
        v0=mix(v0,band,soft(24,21,d))
        v0*=1-.52*soft(8,0,d)
    drift=soft(-.48,1.2,n(x,z,12,51,37)+.11*grain)
    v0+=drift*(12+21*light)*soft(8,39,z)*soft(350,300,z)
    low=soft(.72,.98,abs(np.sin(a)))
    v0+=low*(10+17*drift)
    near=np.minimum(np.abs(x%55-11),np.abs((x+27.5)%55-27.5))
    lit=soft(4.25,.38,near+.11*grain+.7*fold)
    v0+=lit*soft(-.47,.96,n(x,z,7,28,41)+.063*grain)*(77+27*light)
    return wash(v0)
def lead(x,y):
    # Dull lead in broad facets, scars where the jaws pressed the collar.
    a=(x/110-.23)*2*pi
    q=dust(x,y)
    ding=n(x,y,4,6,18)+.38*n(x,y,1.4,2,3)
    t=y+1.12*n(x,y,9,24,11)+.11*q
    light=.46+.32*np.cos(2*a+1.1)+.24*np.cos(a+1.)
    planes=39+75*light+10*ding+q
    planes+=np.floor(1.55*n(x,y+x*.51,9,7,65))*14
    # Hemispherical dents and angular interruptions of the beaten rim.
    for u,v,r in [(8,18,4.7),(15,25,7),(31,18,5),(38,21,9),(45,24,4.1),
                  (61,26,9),(72,20,5),(85,25,6.2),(97,20,7.5),(104,26,4)]:
        dx=x-u;dy=t-v-.22*dx
        p=np.hypot(dx,dy*1.2)+.35*ding
        planes+=soft(r+1.15,r-1.23,p)*(33*(dy-dx)/r-16)
        planes+=gauss(p-r,1.1)*soft(.22,.7,(dx-dy)/r)*36
    v=planes+52*soft(.08,1.37,ding)*soft(29,13,t)
    v+=gauss(t-15,.85)*55
    v+=soft(.72,.99,abs(np.sin(a-.16)))*soft(-1,.79,ding+.05*q)*110
    v=mix(v,184+44*light+q+11*ding,soft(14,11.9,t))
    v=mix(v,105+60*light+q+21*ding,soft(11,7,t))
    v=mix(v,20+5*ding+q,soft(5,1,t))
    v+=gauss(t-7.3,1.0)*(69+12*ding)
    v=mix(v,39+30*light+8*ding+q,soft(30,33,t))
    v+=gauss(t-33.7,1.4)*(42+11*ding)
    v+=gauss(t-30.5,.84)*soft(.01,1.,ding)*106
    v=mix(v,9+q,soft(35,41,t))
    return wash(v)
def bronze(x,y):
    a=x*pi/110
    b=(y-2.625)*pi/15.75
    q=dust(x,y)
    burnish=n(x,y,7,2,93)
    band=abs(np.sin(b))+.027*burnish
    light=.5+.42*np.sin(3.15*a-.18)+.18*np.cos(5*a)
    g=12+28*light+q+9*burnish
    g+=soft(.57,.95,band)*(8+45*light)
    g+=gauss(band-.85,.12)*soft(.0,.86,light+.09*burnish)*73
    g+=gauss(band-.98,.15)*soft(.6,1.26,burnish)*33
    g*=1-.73*gauss(x-55,19)
    g+=31*soft(.79,.9,band)*gauss(x-81,8)
    g-=gauss(x-22+.32*y,2.3)*22
    g+=gauss(x-19+.32*y,1.2)*47*band
    g+=43*soft(.71,1.62,burnish)*band
    return rgb(g,1.18,1,.782)
def silk(x,y,front):
    u=x*2*pi/50
    q=dust(x,y)
    fil=x+1.43*np.sin(y/13)+.16*q
    fibers=brush(fil,y)
    fold=n(fil,y,4,32,18)
    wear=n(fil,y,.82,12,2)
    g=.88+.17*fold+.123*fibers+.014*q
    g+=(.13+.069*wear)*np.sin(2*u+y*.096)
    g*=.60+.48*soft(28,60,y)
    # Pinched tuck at the eye. Transverse folds follow the change of direction.
    p=y-61+1.92*np.sin(u-.87)+.18*q
    g+=gauss(p+2.4,2.4)*.255-gauss(p+6,2.3)*.36-gauss(p-4,2.4)*.34
    g-=gauss(p-1,2)*.18
    g+=gauss((x+.52*np.sin(y*.13)+.08*q)%12.5-1.24,1.5)*.22
    g*=1 if front else .84
    g+=soft(105,133,y)*(wear*.19-.097)
    g=np.clip(g,.21,1.35)
    return rgb(g,157,43,29)+rgb(np.maximum(0,g-1.04),65,123,80)
def paint(ss=3):
    art=np.zeros((512,512,3))
    def area(x1,y1,x2,y2,func):
        sy,sx=np.mgrid[y1*ss:y2*ss,x1*ss:x2*ss]
        a=func((sx+.5)/ss,(sy+.5)/ss)
        art[y1:y2,x1:x2]=a.reshape(y2-y1,ss,x2-x1,ss,3).mean((1,3))
    for f in [True,False]:
        for high in (0,1):
            x=blade_panel(f,high)
            area(max(0,x-5-(x==6)),0,(x+97 if f else x+83),512,
                 lambda X,Y:steel(X-x,(505-Y)*725/498+90+725*high,f))
    area(391,0,512,265,lambda X,Y:binding(X-396,Y-6))
    area(391,265,512,319,lambda X,Y:lead(X-396,Y-270))
    area(391,319,512,361,lambda X,Y:bronze(X-396,Y-324))
    for i in range(2):
        area(391+i*60,361,451+i*60+i,512,lambda X,Y:silk(X-396-i*60,Y-366,i))
    return np.clip(art,4,252).astype('uint8')
