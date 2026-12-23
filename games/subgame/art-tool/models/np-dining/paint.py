"""The hotel paint box. All coordinates within a swatch are in the range 0..1, y up."""
import numpy as np
from numpy import sin, cos, exp, sqrt, abs, minimum as mn, maximum as mx, pi
rng=np.random.default_rng(2317)
palette={}
canvas=np.zeros((1024,1024,3),np.float32)
def clamp(a):return np.clip(a,0,1)
def blur(a,scale):return exp(-(a/scale)**2)
def ease(a):
    s=clamp(a)
    return s*s*(3-2*s)
def noise(x,y,n,m):
    table=rng.normal(0,1,(m+3,n+3))
    xx=clamp(x)*n; yy=clamp(y)*m
    i=xx.astype(int);j=yy.astype(int)
    u=ease(xx-i);v=ease(yy-j)
    return (table[j,i]*(1-u)+table[j,i+1]*u)*(1-v)+(table[j+1,i]*(1-u)+table[j+1,i+1]*u)*v
def tile(name,a,b,w,h):
    global x,y,W,H,dx,dy,X,Y,r,t,rim,mote,fog,patch,stain,brush
    W=w-12;H=h-12
    palette[name]=(a+6,b+6,W,H)
    y,x=np.mgrid[0:H*2,0:W*2]
    x=(x+.5)/W/2;y=(y+.5)/H/2
    X=x*2-1;Y=y*2-1;r=np.hypot(X,Y);t=np.arctan2(Y,X)
    dx=.5-abs(x-.5);dy=.5-abs(y-.5)
    rim=mn(dx*W,dy*H)
    mote=rng.normal(0,1,x.shape)
    fog=noise(x,y,7,8)
    patch=noise(x,y,24,28)
    stain=noise(x,y,56,47)
    brush=1.5*mote+1.3*stain+2*patch+2*fog
def base(rgb,d=0,scale=(1,.85,.77)):
    global C
    C=np.zeros(x.shape+(3,))+np.array(rgb)+np.asarray(d)[...,None]*scale
def wash(d,scale=(1,.86,.78)):
    C[:]+=np.asarray(d)[...,None]*scale
def ink(c,a):
    k=clamp(a)[...,None]
    C[:]=C*(1-k)+k*np.asarray(c)
def finish(name):
    a,b,w,h=palette[name]
    if name in ('walnut','bloom','panel','post','lyre','trim','crown','turned','sidewood','mirror','oak'):
        wash(-6-13*blur(y,.105)-7*blur(1-y,.055)+6*blur(y-.89,.083),(.95,.69,.44))
    if name in ('roseband','mossband'):
        wash(14*blur(y-.815,.14)-11*blur(y-.14,.09))
    if name in ('brass','gold'):
        wash(12*blur(y-.9,.044)-16*blur(y,.12))
    P=C.reshape(h,2,w,2,3).mean(axis=(1,3))
    canvas[b-6:b+h+6,a-6:a+w+6]=np.pad(P,((6,6),(6,6),(0,0)),mode='edge')
def wood(hue=(133,77,51),angle=False,shade=1):
    u,v=(y,x) if angle else (x,y)
    k=noise(u,v,6,3)*.019+.0028*patch
    z=u+.014*sin(12*v+9*u)+.008*sin(16*u+8*v)+k
    for a,b in [(.2,.36),(.77,.82),(.48,.08)]:
        z+=.6*(u-a)*exp(-((u-a)**2*95+(v-b)**2*25))
    g=noise(z,v,38,3);f=noise(z,v,97,8)
    grain=sin(z*144+sin(z*65+v*5)*1.6+g*.25)
    d=5*g+f*3.8-9*clamp(grain)**5+3*sin(z*287)+brush+3*noise(z,v,10,2)
    worn=clamp((noise(z,v,106,22)-1.8)*1.2)
    base(hue,d+12*worn+shade*(20*y-8-14*blur(y,.2)-12*blur(1-y,.085)),(1,.79,.52))
    wash(fog*2,(.3,.1,1))
def lip(d,s=1,strength=1):
    q=d/s
    wash(strength*(-29*blur(q,.96)+29*blur(q-1.85,1.26)+6*blur(q-3,2)-7*blur(q-6,2)))
def edge(m=1):
    wash(m*(-23*blur(rim,4)+19*blur(rim-2,1.25)+6*blur(rim-4,2.2)))
def frame(d):
    a=sin(t+.3)*.8
    wash(-18*blur(d-3,5)-29*blur(d-7,1.35)+24*blur(d-10,1.8)-9*blur(d-12,1))
    wash((-16*a-5)*blur(d-15,2.8)-21*blur(d-18,1.15)+15*blur(d-20,1.36)-11*blur(d-22,3))
    ink((200,140,72),.74*blur(d-10,.78))
    wash(-15*blur(d-24,7)*ease(d-19))
    edge()
def relief(dist,col=(214,157,75),strength=1):
    ink((70,36,29),strength*.85*ease((1.9-dist)/1.6))
    ink(col,strength*ease((.54-dist)/.93))
    wash(strength*(30*blur(dist+.75,.6)-9*blur(dist+2,.7))*ease(.7-dist))
def ellipse(u,v,ang,l,w):
    a=(x-u)*W;b=(y-v)*H
    i=(a*cos(ang)+b*sin(ang))/l;j=(-a*sin(ang)+b*cos(ang))/w
    return i,j
def star(u,v,s=1,cloth=False):
    a=(x-u)*W;b=(y-v)*H
    ang=np.arctan2(b,a)
    p=sqrt(a*a+b*b)
    def petal(n,r0,rad):
        q=cos(n*ang+r0)
        return p-s*rad*(.45+.55*((q+1)*.5)**1.7)
    relief(petal(8,pi,15),(165,84,57) if cloth else (179,117,48))
    relief(petal(8,0,19),(197,105,86) if cloth else (245,212,141))
    ink((125,65,45),.44*ease(1-petal(8,0,15))*clamp(cos(8*ang)*14-13)*ease(p-5*s))
    relief(p-5.8*s,(223,157,50))
    ink((252,223,146),blur(p-2*s,1.3))
def leaf(u,v,ang,l,w,c):
    i,j=ellipse(u,v,ang,l,w)
    j+=.25*(1-i*i)
    d=(abs(j)-(1-abs(i)**1.4))*w
    relief(d,c)
    wash(-27*blur(j,.11)*ease(-d))
    wash(14*ease(-d)*j)
def scroll(u,v,span,height,s=1,cloth=False):
    k=abs(x-u)/span
    def vine(k):
        return v+height*(.24*sin(k*2*pi-1)+.46*k-.08)
    d=abs(y-vine(k))*H
    relief(mx(d-1.3*s,mx((.09-k)*W*span,(k-.99)*W*span)),(164,111,55) if not cloth else (143,119,62))
    for sign in (-1,1):
        for pos,off,ang,L,w in [(.32,.075,.84,12,3.5),(.48,-.061,-.17,14,3.7),(.66,.048,.51,12,3.6),(.84,.052,1,9,3.2)]:
            leaf(u+sign*pos*span,vine(pos)+off*s*95/H,ang if sign==1 else pi-ang,L*s,w*s,(196,152,72) if not cloth else (144,132,69))
        leaf(u+sign*.963*span,vine(.967),.71 if sign==1 else pi-.71,7*s,3*s,(179,98,78) if cloth else (227,185,98))
    star(u,v,s*1.15,cloth)
def bouquet():
    a=abs(X)
    relief(mx((a-.012)*W*.5,abs(y-.467)*H-.185*H))
    for s in (-1,1):
        for i in range(2):
            q=(y-.25-i*.076)/(.16+i*.085)
            relief(mx(abs(a-.065-q*q*.27)*W*.5-1.13,mx(-q,q-1)*40),(196,137,59))
            leaf(.5+s*(.147+.019*i),.407+.154*i,.52+i*.51 if s==1 else pi-.52-i*.51,17+i*5,4+i*.7,(198+9*i,150+10*i,66))
    star(.5,.687,1.17)
    relief((abs(y-.242)*H+a*W*.32)-5)
def bevelrect(x,y,w,h,roundness=13):
    u=(.5-abs(x-.5))*w;v=(.5-abs(y-.5))*h
    return mn(mn(u,v),(u+v-roundness)*.707)
def velvet(color):
    base(color,brush+2*mote+1.3*stain+2*patch+3*fog+17*y)
    damask=cos(7*pi*(X+Y))*cos(7*pi*(X-Y))
    wash(5*damask,(1,.87,.53))
    q=(abs(X)**3+abs(Y)**3)**(1/3)
    wash(-64*q**3/(q**3+.83)+9*blur(q-.86,.075)+10*blur(y-.84,.14)-22*blur(y,.21))
def fabric():
    base((222,200,162),brush+2*stain+1.7*mote+1.6*cos(390*x)+1.6*sin(410*y))
    wash(1.6*cos(45*(x+y))*sin(45*(x-y)),(.75,.91,1))
def paint():
    tile('bloom',0,0,192,256)
    wood();frame(bevelrect(x,y,W,H,36));bouquet();finish('bloom')
    tile('panel',192,0,192,256)
    wood((126,73,48));frame(bevelrect(x,y,W,H,21))
    wash(4*blur(X,.6));finish('panel')
    tile('mirror',384,0,192,256)
    wood();d=bevelrect(x,y,W,H,39);frame(d)
    m=Y+.7*X
    val=16*Y+27*blur(m-.3,.38)+14*blur(m-.94,.1)-21*blur(m+.45,.34)+brush+2*fog-42*blur(d-18,9)
    ink(np.array([139,138,123])+val[...,None]*(1,.96,.91),ease(d-17))
    ink((100,73,54),ease((29+7*stain+4*fog-d)/17)*ease(d-17)*.71)
    relief(abs(d-16)-1.8)
    finish('mirror')
    tile('frost',576,0,160,256)
    base((147,165,166),Y*17+brush+3.2*patch+11*blur(X-Y*.6,.29)-25*blur(rim,12))
    for u,v,ang in [(.04,.02,.83),(.97,.03,2.17),(.98,.99,-2.36),(.02,.98,-.88)]:
        for a in [ang-.39,ang,ang+.39]:
            i,j=ellipse(u,v,a,94,31)
            k=j+.23*sin(i*4)
            fern=(blur(k,.026)+clamp(1-abs(k)/(1.01-i+.001))*clamp(.3+cos(52*i-15*abs(k))))*ease(5*(1-i))*ease(15*i)
            wash(32*fern,(1,.94,.88))
    wash(9*(blur(abs(X)+abs(Y)-.77,.014)+blur(abs(X)+abs(Y)-.84,.012)))
    p=r-.108-.146*clamp(cos(8*t))**2
    ink((239,233,202),.54*ease(.6-p*38)+.81*blur(p-.047,.012))
    ink((116,139,144),.64*blur(r-.064,.018))
    ink((111,68,48),ease(6-rim))
    lip(rim-5)
    ink((211,163,95),blur(rim-3,1.24))
    lip(rim-1);finish('frost')
    tile('slate',736,0,160,256)
    base((60,61,60),brush*.81+3*noise(x,y,3,29)-21*blur(rim,8)+7*y)
    ink((182,135,77),.85*blur(rim-7,.74)+.5*blur(rim-10,.58))
    ink((193,151,86),blur(abs(dx*W-10)+abs(dy*H-10)-10,1.43))
    finish('slate')
    tile('post',896,0,128,185)
    wood((142,81,51));wash(12*blur(X+.52,.36)-19*blur(X-.85,.32)-16*blur(X+1,.12))
    lip(dx*W-10);lip(dx*W-17,.77,.6);edge()
    for h in [18,27,H-18,H-27]:
        lip(y*H-h)
    finish('post')
    tile('damask',896,185,128,71)
    fabric()
    wash(7-11*blur(dy,.096)-19*blur(y,.15)+3*cos(X*40))
    ink((172,90,69),.96*blur(dx-.104,.032)+.87*blur(dx-.16,.012))
    ink((163,125,65),.84*blur(dx-.052,.009))
    star(.5,.5,.79,True)
    finish('damask')
    tile('crown',0,256,320,144)
    wood((124,69,45),True);scroll(.5,.502,.388,.18,1.42);finish('crown')
    tile('trim',0,400,320,48)
    wood((126,68,45),True,0);wash(-10+17*y-18*blur(y,.12))
    lip(y*H-8);lip(y*H-23,1.7);wash(24*blur(y-.96,.07))
    ink((218,156,84),.93*blur(y*H-11,1.1));finish('trim')
    tile('walnut',320,256,192,192)
    wood((141,83,54),False,.35);wash(8*blur(X+.4,.63)-11*blur(X-.9,.34)-18*blur(rim,6));finish('walnut')
    tile('rose',512,256,192,192)
    velvet((168,79,72));finish('rose')
    tile('moss',704,256,160,192)
    velvet((122,126,69));finish('moss')
    tile('stone',864,256,160,192)
    d=rim+.65*fog+.44*patch
    base((166,143,122),brush+5*patch+3*stain+4*fog+8*Y+4*noise(x,y,11,27)-7*clamp(-mote-1))
    wash(-49*blur(d,5)+23*blur(d-6,3)-5*blur(d-11,1.7))
    finish('stone')
    tile('hem',0,448,320,192)
    fabric()
    scroll(.5,.245,.481,.065,.94,True)
    ink((166,90,68),ease((.079-y)*241)+.9*blur(y-.105,.006))
    ink((222,170,104),blur(y-.037,.011)+.83*blur(y-.119,.005))
    wash(-19*blur(y,.025)+5*blur(y-.083,.01))
    k=x*3+.018*sin(y*6)*sin(x*pi)**2
    a=2*pi*k+.49*sin(2*pi*k)
    fold=(15*cos(a)-33*blur(cos(a)+1,.31)+5*sin(a)+4*cos(4*pi*k))*(1-ease((y-.59)*2.38)*.88)
    wash(fold-21*blur(y,.2)+14*y,(.94,1,1))
    finish('hem')
    tile('cloth',320,448,192,192)
    fabric();wash(14-3*r**4+3*cos(24*t+sin(8*r))*r*r)
    wash(-9*blur(r-.834,.006)-10*blur(r-.875,.006)-7*blur(r-.853,.02)*(cos(t*72)>0))
    finish('cloth')
    tile('china',512,448,192,192)
    base((238,220,181),-21*blur(r-.666,.088)-17*blur(r-.97,.024)+6*Y+brush*.47)
    for ra,w in [(.56,1),(.61,1),(.736,.8),(.92,1.75),(.98,1.35)]:
        relief(abs(r-ra)*W/2-w,(211,155,67))
    ink((110,126,89),blur(r-.83-.022*cos(t*12),.012))
    ink((117,130,76),ease(48*(.044-abs(r-.83-.042*cos(t*12+.8)) ))*clamp(1.25*cos(t*36)))
    for a in np.arange(6)*pi/3:
        star(.5+.415*cos(a),.5+.415*sin(a),.365,True)
    star(.5,.5,.96);finish('china')
    tile('towel',704,448,160,192)
    fabric()
    for i in range(3):
        v=(y*3-i)+.024*sin(x*6+i*4)+.013*(patch*.35+fog*.45)
        f=mn(v,1-v)
        wash(ease(8*(f+.068))*(6+9*v-48*blur(f,.085)-16*blur(f,.19)+9*blur(v-.78,.12))*(f>-.056))
        if i!=1:
            ink((150,115,90),.55*blur(mx(abs(v-.48)-.023,x-.43),.034)*ease((x-.04)*12))
        ink((143,126,88),.68*blur(x-.79-.014*sin(v*6),.011)*ease(f*10)+.53*blur(x-.83-.012*sin(v*6),.007)*ease(f*10))
    wash(-24*blur(dx,.047)-12*blur(y,.1))
    finish('towel')
    tile('oak',864,448,80,110)
    wood((162,98,57))
    lip((dx-.045)*W);lip((x-.499)*W,.7,.62);edge();finish('oak')
    tile('hub',864,558,80,82)
    base((62,50,45),brush+10*Y)
    relief(r*36-22);relief(r*36-16,(99,68,44));relief(r*36-10)
    finish('hub')
    tile('lattice',944,448,80,192)
    q=(x*1.5-.046)/.352;w=(y*2.2-.104)/.664
    a=(q+w+.5)%1;b=(q-w+.5)%1
    a=mn(a,1-a);b=mn(b,1-b)
    base((191,133,63),brush+12*Y+16*sin(7*q)-23*blur(mn(a,b)-.09,.043)+24*blur(a,.038))
    p=mn(np.hypot(abs(q%1-.5),mn(w%1,1-w%1)),np.hypot(abs(w%1-.5),mn(q%1,1-q%1)))
    wash(-13*blur(p,.183)+12*blur(p-.10,.05))
    ink((113,72,37),ease((.089-p)*43))
    ink((238,194,102),ease((.057-p)*57))
    ink((142,94,38),.91*blur(dx-.04,.006)+.85*blur(dx-.009,.005))
    wash(25*blur(dx-.022,.012))
    wash(17*blur(dy-.008,.008)-19*blur(dy,.004))
    finish('lattice')
    tile('keys',0,640,384,96)
    k=x*52;f=(k%1);d=mn(f,1-f)
    base((237,218,179),brush*.53+2*sin(29*k)-33*blur(y-1,.24)-26*blur(y,.084)-91*blur(d,.098))
    p=((k+.5)//1)%7
    b=mx(abs((k+.5)%1-.5)-.299,(.4-y)*5)
    mask=(p!=2)&(p!=5)
    wash(-41*blur(b,.21)*mask)
    ink(np.array([47,34,34])+(14*blur(y-.48,.067)+17*blur(b+.093,.067)-10*blur(y-.415,.018))[...,None],mask*ease(.5-7*b))
    finish('keys')
    tile('lyre',0,736,384,96)
    wood((114,60,44),True);edge();lip(dy*H-5)
    scroll(.5,.51,.294,.227,1.12)
    for u in [.095,.905]:
        relief(abs((x-u)*W)+abs(Y)*18-8)
        wash(10*blur(abs((x-u)*W)+abs(Y)*18-12,1.4))
    finish('lyre')
    tile('floor',384,640,192,192)
    wood((128,73,45),True,.2)
    q=abs((Y*5-abs(X)*4+.5)%1-.5)
    wash(-18*blur(q,.045)+5*sin((Y*5-abs(X)*4+.5)//1*12.81)-33*blur(rim,12))
    ink((206,154,85),blur(rim-16,1.1)+.93*blur(rim-11,1.55))
    finish('floor')
    tile('lamp',576,640,192,192)
    base((254,223,158),-56*r**4+brush*.39+14*blur(r-.4,.3))
    wash(-39*blur(sin(t*6)*r,.036)-48*blur(r-.65,.021)-58*blur(r-.92,.026))
    relief(r*90-12);finish('lamp')
    tile('crystal',768,640,128,192)
    base((161,177,169),11*Y+brush*.68+17*sin(x*6*pi)-18*blur(y-.28,.13)+13*cos(x*16*pi))
    wash(38*blur(x-.18,.048)+31*blur(x-.62,.036)+16*blur(y-.9,.045)-26*blur(y,.053))
    wash(-17*blur(y-.803,.012)+29*blur(y-.82,.014))
    ink((214,161,85),blur(y-.945,.015)+blur(y-.977,.021))
    finish('crystal')
    tile('wax',896,640,128,192)
    fabric();wash(17+13*cos(x*pi*4)-20*blur(y,.13))
    wash(19,(.01,.34,1))
    for u,h in [(.12,.19),(.31,.38),(.66,.24),(.74,.12),(.88,.39)]:
        d=mx(abs(x-u)*W-4,(1-y-h)*H)
        wash(-15*blur(d,1.4)+13*blur(d+2,1.5))
    finish('wax')
    tile('brass',0,832,256,96)
    g=2*pi*x
    base((170,113,56),brush+2*fog+14*y+39*sin(g+.47)+48*blur(x-.12,.057)+64*blur(x-.62,.073)-34*blur(x-.448,.067)+17*blur(x-.9,.065)-26*blur(y,.12),(1,1,.76))
    ink((91,105,69),.44*ease((-1.5-fog-.48*stain)*1.55))
    finish('brass')
    tile('gold',0,928,256,96)
    base((191,136,65),brush+19*sin(6*x)+21*blur(x-.7,.14)+23*Y-31*blur(dy,.104)+33*blur(y-.86,.065)-26*blur(y-.29,.08))
    wash(24*blur(y-.13,.028)+12*blur(y-.66,.13))
    finish('gold')
    tile('iron',256,832,128,192)
    base((86,73,65),brush+patch*3+12*Y+14*blur(X+.36,.28))
    edge(1.3);lip(rim-8,.87,.61)
    for h in [.12,.88]:
        d=np.hypot(X*W/2,(y-h)*H)
        wash(-40*blur(d-8,1.5)+37*blur(d-5,1.68)+18*blur(d,3))
    finish('iron')
    tile('dark',384,832,128,96)
    wood((69,45,39));wash(-14*blur(rim,8));finish('dark')
    tile('prongs',384,928,128,96)
    base((182,181,159),brush+13*sin(x*8*pi)+21*y)
    ink((62,49,42),ease((.122-abs((4*x+.5)%1-.5))*24)*ease((y-.2)*17)*ease((dx-.05)*25))
    finish('prongs')
    tile('turned',512,832,256,96)
    wood((124,71,46),False,0)
    wash(17*sin(x*2*pi+.26)+24*blur(x-.14,.057)-17*blur(x-.53,.09)+13*blur(x-.81,.064)-25*blur(y,.12)-17*blur(1-y,.14))
    finish('turned')
    tile('sidewood',512,928,256,96)
    wood((137,79,49),True);edge(.68);finish('sidewood')
    for n,b,col in [('roseband',832,(158,73,65)),('mossband',928,(113,116,60))]:
        tile(n,768,b,256,96)
        velvet(col);wash(-18*blur(y,.21)+13*blur(y-.75,.23))
        lip(y*H-14,1.7)
        if b==928:
            for u in np.arange(8)/8+.0625:
                relief(np.hypot((x-u)*W,(y-.29)*H)-4)
        else:
            ink((219,146,112),blur(y-.22,.012)*clamp(sin(x*128)))
        finish(n)
    return np.clip(canvas/255,0,1)
