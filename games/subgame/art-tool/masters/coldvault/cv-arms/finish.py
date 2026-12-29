"""Paint independent 4K atlases in pattern coordinates. The image plates are sampled at native resolution."""
from PIL import Image,ImageDraw
import os,sys,subprocess
from pathlib import Path
import numpy as np
from math import pi,sin,cos
if 'paint' not in sys.argv:
    subprocess.run(['clang++','-O3','-ffast-math','-std=c++17','bake.cpp','-o','tmp/bake'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
    for key,sets in [('carbine',['carbine']),('arms',['police','robber'])]:
        with open('tmp/'+key+'.project','wb') as dest:
            subprocess.run(['tmp/bake']+['tmp/'+a+'.bin' for a in sets],stdout=dest,check=True)
W=4096
plates=[]
for f in ('mill','hide','patina'):
    p=np.asarray(Image.open('source/'+f+'.png').convert('RGB'))
    for j in range(4):
        x=p.shape[1]//2*(j%2);y=p.shape[0]//2*(j//2)
        cut=p[y+12:y+p.shape[0]//2-12,x+12:x+p.shape[1]//2-12].astype('f')
        g=cut.mean(2)
        plates.append(((cut-cut.mean((0,1)))/g.std(),(g-g.mean())/g.std()))
def sat(x):return np.clip(x,0,1)
def bell(x,w):return np.exp(-(x/w)**2)
def mask(d,w=.22):return sat(.5-d/w)
def mix(a,b,t):return a+(b-a)*t
def byte(z):return np.clip(z+.5,0,255).astype('uint8')
def tone(q,c=(1,1,1)):
    rgb[:]+=np.asarray(q,'f')[...,None]*np.array(c,'f')
def put(c,t):
    rgb[:]+=(np.asarray(c,'f')-rgb)*np.asarray(t,'f')[...,None]
def metal(v,t):metallic[:]+=t*(v-metallic)
def gloss(v,t):rough[:]+=t*(v-rough)
def rect(x,y,w,h,r=0):
    a=abs(X-x)-w/2+r;b=abs(Y-y)-h/2+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def oval(x,y,r):return np.hypot(X-x,Y-y)-r
def seg(x,y,u,v,r):
    a=u-x;b=v-y;t=sat(((X-x)*a+(Y-y)*b)/(a*a+b*b))
    return np.hypot(X-x-a*t,Y-y-b*t)-r
def start(name):
    global rnd,maps,bake
    rnd=np.random.default_rng(972219 if name=='carbine' else 468144)
    bake=np.memmap('tmp/'+name+'.project',dtype='f',shape=(4096,4096,4),mode='r')
    maps=np.empty((3,W,W,3),'B')
    maps[:]=np.array([(46,45,44),(128,128,255),(255,160,0)])[:,None,None,:]
def export(name):
    for i,suffix in enumerate(['','-normal','-orm']):
        im=Image.fromarray(maps[i]);im.save('tmp/'+name+suffix+'.jpg',quality=95,subsampling=0)
        im.thumbnail((850,850))
        im.save('tmp/'+name+suffix+'-preview.png')
def sample(j,ox=0,oy=0):
    a,b=plates[j];h,w=b.shape
    xx=(np.arange(sw)+ox+seed)%(w*2)
    yy=(np.arange(sh)+oy+seed*2)%(h*2)
    return np.minimum(yy,h*2-1-yy)[:,None],np.minimum(xx,w*2-1-xx)
def pat(j):return plates[j][1][sample(j)]
def startpanel(x0,y0,w,h,base=(58,64,70),roughness=135,m=190,plate=0,strength=6,scale=7,wear=1):
    global X,Y,px,py,sw,sh,rgb,rough,metallic,height,grain,dab,mist,fine,ao,curve,tan,scale0,seed,wear0
    px=x0;py=y0;sw=w;sh=h;scale0=scale;wear0=wear;seed=int(rnd.integers(0,608))
    Y,X=np.mgrid[:h,:w].astype('f')/scale
    def noise(k):
        # cubic value noise at the target sampling grid
        y,x=np.mgrid[:h,:w].astype('f')/k
        i=x.astype(int);j=y.astype(int);u=x-i.astype('f');v=y-j.astype('f')
        a=rnd.standard_normal((h//k+2,w//k+2),dtype='f')
        u*=u*(3-2*u);v*=v*(3-2*v)
        return mix(mix(a[j,i],a[j,i+1],u),mix(a[j+1,i],a[j+1,i+1],u),v)
    grain=rnd.standard_normal((h,w),dtype='f')
    fine=noise(4);dab=noise(19);mist=noise(87)
    tan=bake[py:py+h,px:px+w]
    ao=np.where(tan[:,:,2]>.001,tan[:,:,2],1)
    # integrate neighbouring AO samples over a small footprint
    ao=.3*ao+.175*(np.roll(ao,1,0)+np.roll(ao,-1,0)+np.roll(ao,1,1)+np.roll(ao,-1,1))
    curve=tan[:,:,3]
    arr=plates[plate][0][sample(plate)]
    rgb=arr*strength+np.array(base,'f')
    tone(2*grain+1.7*fine+1.9*dab+2.2*mist)
    tone(1.9*dab+mist,(1,.44,-.23))
    rough=roughness+grain*3+fine*3+dab*6+mist*5-arr[:,:,0]*4
    metallic=m+3*grain+3*fine
    height=.042*arr.mean(2)+.018*grain+.024*fine
def finish():
    # Convex wear and dirt are unlit surface colour. No world-space light vector.
    if wear0:
        wear=sat((curve-.045)*2.45)*sat(.54+.32*fine+.21*grain+.32*dab+.23*mist)*wear0
        tone(wear*89,(1,.97,.91))
        metal(244,wear*.86);gloss(85,wear*.83)
        grime=sat((1-ao)*1.55+.19*fine+.18*dab-.24)
        tone(grime*19,(1,.64,.31));gloss(203,grime*.5)
    else:
        tone(15*curve)
    rgb[:]*=(.31+.69*ao)[...,None]
    dy,dx=np.gradient(height)
    tx=tan[:,:,0]-dx;ty=tan[:,:,1]+dy
    tz=np.sqrt(np.maximum(.06,1-tan[:,:,0]**2-tan[:,:,1]**2))
    # Guards against overshoot at packed bevel edges
    n=127.4/np.sqrt(tx*tx+ty*ty+tz*tz)
    region=np.s_[py:py+sh,px:px+sw]
    maps[0][region]=byte(rgb)
    maps[1][region]=byte(np.stack((128+n*tx,128+n*ty,128+n*tz),2))
    maps[2][region]=byte(np.stack((ao*255,rough,metallic),2))
def lip(d,h=1,w=.4,wear=.7):
    edge=bell(d,w)
    tone(-20*bell(d-1.15*w,1.85*w))
    tone(46*wear*edge*sat(.63+.25*grain+.38*fine+.25*dab),(1,.95,.88))
    height[:]+=h*mask(d,2*w)
    ao[:]*=1-.13*bell(d-.81*w,w)
    gloss(106,wear*edge*.65)
def groove(d,w=.4):
    tone(-21*bell(d,w));height[:]-=1.25*bell(d,w)
    tone(13*bell(d+w*1.5,w*.56))
def pin(x,y,r,screw=True):
    d=oval(x,y,r)
    tone(-29*bell(d,.55)-9*mask(d))
    lip(d+.68,.7,.33,1.5)
    if screw:
        k=seg(x-r*.49,y+.26*r,x+r*.49,y-.26*r,.49)
        put((17,17,18),mask(k));lip(k,-1.58,.24)
def scratch(q=1):
    im=Image.new('L',(sw,sh));d=ImageDraw.Draw(im)
    for i in range(int(sw*sh*q/3410)):
        x,y=rnd.uniform((0,0),(sw,sh));l=rnd.exponential(22)+3
        a=rnd.uniform(-.55,.32) if i%2 else rnd.uniform(0,2*pi)
        d.line([x,y,x+cos(a)*l,y+sin(a)*l],int(rnd.integers(55,240)),1+(i%16==0))
    q=np.asarray(im,dtype='f')/255*sat(.66+.23*fine+.26*dab+.17*grain)
    tone(84*q,(1,.94,.83))
    height[:]-=q*.44;gloss(83,q);metal(247,q)
def stripe(d,w):
    q=mask(abs(d)-w+.28*fine+.18*dab+.08*grain)*sat(.86+.23*grain+.17*fine+.25*dab+.2*mist)
    put((204,148,62),q*.88);tone(q*(6*grain+9*dab+6*mist))
    gloss(177,q);metal(22,q);height[:]+=q*.55
def gun():
    global X,Y
    start('carbine')
    for j in range(2):
        startpanel(0,j*508,4010,508,base=(53,59,66) if j else (52,57,64),plate=(0 if j else 8),scale=9,strength=5)
        X-=68+16/9;Y=27-(Y*9-16)/8.75
        tone(9*bell(Y-16,6)+3*bell(Y+13,3))
        tone(-7*mask(185-X))
        groove(Y-18.8,.48);groove(Y+14.4,.61)
        for x in [-64,-59,-24,141,145,158,173,181,187,194,199,362,366,370]:
            groove(X-x,.52)
        if j:
            d=rect(35,1.6,169,16.4,6.9)
            put((20,24,28),mask(d+1))
            lip(d,-1.6,.6)
            f=rect(32,1.6,145,10.4,4)
            put((74,78,82),mask(f)*.96)
            lip(f,1,.37)
            for i in range(14):
                groove(seg(-32+i*3.3,4,-34+i*3.3,-.8,.28),.4)
            groove(rect(74,1.55,56,6.9,3),.51)
            for a in (21,25,98,102):
                lip(rect(a,1.6,1.1,10,.3),-.8,.35)
            pin(128,1.5,4.85);pin(-57,1.5,4.85)
        else:
            lip(rect(88,2,89,17.5,2.25),-1.6,.66)
            put((18,20,22),mask(rect(88,2,85,14,2)))
            pin(32,1.5,4.85);pin(-57,1.5,4.85)
            lip(rect(-13,1.7,69,15,4.6),1.4,.6)
            for i in range(13):lip(seg(-40+i*4.3,5,-37+i*4.3,-1,.68),-.7,.36)
        for x in (151,179,192,358):
            pin(x,.4,4.6)
        for x in (-52,132,154):
            pin(x,-11,2.5,False)
        lip(rect(41,-10.45,150,3.35,1.52),.88,.32)
        d=rect(282,-1,161,28,4.7);lip(d,1,.52)
        for i in range(9):
            x=214+16.55*i
            for y in (6.4,-8.5):
                d=rect(x,y,12.7,5.65,2.56)
                put((13,16,19),mask(d+.6));lip(d,-1,.35)
            d=rect(x,-1.05,12.25,7.8,1.95)
            tone(7*mask(d));lip(d,1.3,.48,.42)
            lip(d+1.85,-.58,.38,.23)
        stripe(X-Y*.085-339,4.3)
        scratch(1.25);finish()
    startpanel(0,1016,4010,256,scale=9,base=(61,67,73))
    X-=16/9+68; Y=(Y*9-130)/10
    for j in (-1,1):groove(Y-8.32*j,.28)
    tone(-7*bell(Y,4))
    path=np.load('tmp/rack.npy')
    rail=np.interp((X+68)*9+16,path[1],path[0]).astype('f')
    stripe(rail-339,4.3)
    scratch(1.75);finish()
    startpanel(0,1272,4010,200,base=(41,46,49),plate=8)
    groove(Y-6,.56);groove(Y-23,.56);lip(rect(182,14,183,9,2),1.2)
    stripe((X*7-16)/9-68-339,4.3);scratch();finish()
    for j in range(2):
        startpanel(0,1476+1002*j,1502,996,(55,60,67),142,175,8,5,7.1)
        X-=53+14/7.1;Y=(Y*7.1-12)/7.35+18
        lip(rect(11,29,95,18,6),.8,.58)
        lip(rect(108,40,78,39,6),1.3,.64)
        lip(rect(107,45,55,25,4),-1.4,.73)
        for i in range(3):
            d=rect(107,38.6+i*6.4,43,3.4,1.65);lip(d,1.66,.7)
            tone(9*mask(d))
        for x,y,r in [(-26,29,5.8),(9,32,5.7),(44,29,3.1),(65,29,7.35),(138,29,5.5)]:
            pin(x,y,r,x in (9,138))
        lip(seg(6,33,-4,37,3),1.4,.43)
        for y in (26,28,30,32):groove(seg(61,y,69,y,.19),.32)
        for x,y,c in [(-4,28,(187,66,36)),(8,23,(215,191,155)),(19,26,(203,176,134))]:
            put(c,mask(oval(x,y,1.46))*sat(.94+.15*fine+.12*grain))
        groove(Y-62-.057*(X-73),.66)
        f=mask(61-Y)*mask(X-24)
        put((36,36,37),f*.85);metal(0,f);gloss(178,f);tone(f*pat(1)*5)
        X+=.3*(Y-109)
        d=rect(-15,109,30,68,6)
        lip(d,1.4,.8,.35)
        t=mask(d+2)
        knurl=(np.cos((X-Y)*3.85)*np.cos((Y+X)*3.85))
        tone((11*knurl+2.2*grain-4)*t);height[:]+=knurl*t*.45
        for y in (87,101,115,129):lip(rect(-15,y,25,1.75,.8),1,.5,.22)
        scratch(.7);finish()
        startpanel(1506,1476+j*1002,1054,994,(43,46,49),162,8,1,4,7.12,.48)
        X-=270+13/7.12;Y=23-(Y*7.12-12)/7.12
        lip(rect(-197,6,116,24,9),1.5,.83,.37)
        for i in range(10):
            d=seg(-232+i*8.5,12,-228+i*8.5,2,1.83)
            lip(d,1,.44,.41);tone(8*mask(d))
        for x in (-258,-252,-248,-136):groove(X-x,.61)
        for i in range(16):
            t=mask(X+256)
            height[:]+=t*bell(Y-11+i*7.5,1)*1.8
            tone(-t*bell(Y-11+i*7.5,1.5)*18)
        for x,y in ((-244,-8),(-143,-7),(-253,-73)):pin(x,y,4.6)
        d=rect(-215,-19,33,9,4);put((13,13,15),mask(d));lip(d,-2,.66)
        for i in range(5):groove(seg(-189+i*4,-28,-187+i*4,-34,.4),.53)
        lip(seg(-193,-40,-250,-99,3),1,.74,.37)
        tone((pat(9)*4+3*dab)*.86)
        scratch(.35);finish()
    for j in (0,1):
        startpanel(2566+j*492,1474,492,1178,(64,70,72),144,186,0,6,6.7)
        X-=250/6.7;Y=(Y*6.7-14)/6.63
        tone(-25*bell(Y,36))
        for x in (-22,-8,7,22):
            d=rect(x,93,7.85,129,3.5)
            tone(-13*mask(d));lip(d,-1.8,.73)
        for y in (46,124,163):groove(Y-y,.75)
        for y in range(88,144,11):pin(-.65,y,1.55,False)
        tone(-17*mask(163-Y));stripe(Y+X*.052-148,1.66)
        scratch(1.5);finish()
    startpanel(3554,1474,542,1178,base=(51,56,59))
    stripe((Y*7-14)/6.63-148,1.66);scratch();finish()
    for j in range(3):
        startpanel(2570+j*464,2658,464,462,(58,64,70),135,185,0,6,10.8)
        if j<2:
            X-=226/10.8;Y=66-(Y*10.8-16)/10.55
            r=oval(0,54,10.4)
            lip(r,.93,.38);lip(r+3,-1,.31)
            t=np.arctan2(Y-54,X)
            m=mask(abs(r+1.32)-.65)*mask(abs(np.sin(16*t))-.15)
            tone(71*m);height[:]-=m*.67
            d=rect(0,32.4,18,7.9,2.3)
            tone(-18*mask(d));lip(d,-1.4,.49)
            for sign in (-1,1):
                pin(sign*13.4,32.1,3.2)
                d=oval(5*sign,32.2,.94);put((232,197,122),mask(d));metal(0,mask(d))
            groove(Y-27.6,.41)
        else:
            X=(X*10.8-240)/11;Y=63-(Y*10.8-16)/11.5
            pin(0,32,4.4)
            put((228,165,67),mask(rect(0,52,2.5,4,.36)))
            for sign in (-1,1):lip(seg(14*sign,40,10*sign,58,.91),-1,.46)
        scratch(1.6);finish()
    for x,w in [(2570,542),(3112,550),(3662,434)]:
        startpanel(x,3122,w,352,base=(46,50,57))
        for a in (.1,.14,.82,.87,.91):groove(X-a*w/7,.38)
        scratch();finish()
    for y,h,m in [(3480,214,180),(3694,224,12),(3918,178,197)]:
        startpanel(0,y,2800,h,base=(51,55,59) if m>50 else (42,44,46),plate=0 if m>50 else 1,m=m)
        groove(Y-3,.34);groove(Y-(h/7-3),.34)
        tone(-10*bell(Y-h/14,7))
        scratch(.68);finish()
    startpanel(3,3694,658,222,(29,30,31),196,2,9,4.6,6,.21)
    # friction ribs on the shoulder pad
    d=abs((X+.25*np.abs(Y-18))%5.7-2.85)-1.6
    lip(d,1.9,.51,.18)
    tone(8*np.sin(4*Y)*np.sin(3*X))
    for a0 in (12,95):pin(a0,18,3.1)
    finish()
    startpanel(2800,3476,300,620,(43,46,50))
    for a,b in ((130,114),(152,469)):
        pin(a/7,b/7,7.8);lip(oval(a/7,b/7,10.15),1,.45)
    scratch();finish()
    for u in (3098,3439,3780):
        startpanel(u,3476,min(341,4096-u),440,(56,61,67),136,215)
        t=np.cos(2*pi*Y*7/12.95)
        tone(9*t);height[:]+=.58*t;groove(X-4,.6);groove(X-39,.46)
        scratch();finish()
    startpanel(3100,3918,996,178,(96,98,99),109,216)
    lip(rect(54,9.3,51,9,3),-1,.8);scratch(1.8);finish()
    for j in (0,1):
        startpanel(806,2060+j*1000,580,240,(32,32,33))
        if not j:
            d=seg(13,14,43,14,5);put((167,121,60),mask(d));lip(d,2)
            lip(seg(46,14,65,14,3),1.4);groove(X-16,.68)
            for y in (7,25):lip(seg(11,y,44,y,2),2)
        else:lip(rect(41,17,68,24,5),1)
        scratch();finish()
    export('carbine')
if 'arms' not in sys.argv:gun()
def stitch(d,t,c=(161,132,92),spacing=3.25,fac=1):
    q=abs((t+.16*fine)%spacing-spacing*.5)
    dist=np.hypot(d+.045*grain,np.maximum(q-spacing*.276,0))
    dot=bell(q-spacing*.31,.225)*bell(d,.33)*fac
    tone(-24*dot-15*bell(d,.52)*fac)
    height[:]-=dot*.69
    thread=bell(dist,.208)*fac
    put(c,thread*sat(.88+.16*grain))
    tone(11*np.cos(12*t+d*14)*thread)
    height[:]+=thread*1.1
def binding(d,t,fac=1):
    tone((-23*bell(d,.61)+13*bell(abs(d)-1.1,.69))*fac)
    height[:]+=(-1.7*bell(d,.6)+1.09*bell(abs(d)-1.19,.81))*fac
    stitch(d+1.75,t,fac=fac)
    q=sat(.45+.34*fine+.24*dab+.19*grain)*bell(abs(d)-1.03,.79)*fac
    tone(q*48,(1,.72,.45))
def duck(rob,left,off):
    if left:bx=(0,off,1944,2048)
    else:bx=(3332,off,764,762)
    colour=(139,76,46) if rob else (37,52,78)
    startpanel(*bx,colour,201,1,3 if rob else 2,6.1,7,0)
    u=(X*7-12)/(sw-24);v=(Y*7-12)/(sh-24)
    a=u*2*pi
    # Warp and weft, thinned where they rub on the outside of the elbow
    x=u*335;y=np.interp(v,[0,.185,.34,1],[-334,-91,20,181 if rob else 227]).astype('f')
    # The wider and denser parts of the tailoring pattern need less grain.
    tone((-3*pat(3 if rob else 2))*sat((.32-v)*5))
    if not left:
        tone(-2*pat(2 if not rob else 3))
    if not rob:
        lines=bell(abs((x+.2*np.sin(.05*y))%6.7-3.35),.21)+bell(abs(y%6.7-3.35),.23)
        tone(6.4*lines);height[:]+=.18*lines
    tone(pat(9)*1.5+1.3*mist+1.5*dab)
    for pos in (.16,.68):
        d=x-335*pos+(6*np.sin(v*8) if pos>.5 else 0)
        tone(-24*bell(d,.83)+11*bell(d+2,1.28))
        height[:]+=1.32*bell(d+2,1.53)-1.64*bell(d,.71)
        for a0 in (-2.7,2.7):stitch(d-a0,y,(181,116,73) if rob else (80,98,123))
    # doubled curved elbow panel
    d=(np.hypot((x-153)/66,(y+8)/84)-1)*66
    tone(6*mask(d));lip(d,1.5,.72,.24)
    stitch(d+2.5,x*.78+y*.64,colour if rob else (67,83,103))
    stitch(d+5,x*.78+y*.64,(169,102,62) if rob else (76,92,116))
    for i in range(18):
        z=.195+i*.0433
        t=u*2*pi
        depth=v-z+.041*np.sin(t*2+i*2.3)+.024*np.sin(3*t+.65*i)
        change=sat(.53+.49*np.cos(t*2+.61*i))
        tone((-11*bell(depth,.007)+5*bell(depth+.012,.009))*change)
        height[:]-=1.31*bell(depth,.005)*change
    for z in ((.79,.836,.886,.916,.968,.987) if rob else (.958,.983)):
        d=(v-z)*269
        groove(d,.81)
        if z in (.836,.968,.983):stitch(d+2,x,(198,131,84) if rob else (98,113,132))
    tone(14*sat(curve*1.3)-13*bell(v-1,.01))
    finish()
def skin(mask0=1):
    q=pat(7)
    put((169,112,83),mask0)
    tone(mask0*(q*7+grain*3+2.5*fine+3*dab+4*mist),(1,.82,.74))
    tone(mask0*(5*dab+4*mist),(1,.14,0))
    height[:]+=mask0*q*.072
    gloss(157,mask0)
def tape(d,k):
    m=mask(abs(d)-k+.08*fine+.065*grain)
    put((193,175,143),m)
    q=pat(6);tone(m*(q*9+4*grain+5*fine+6*dab+8*mist))
    height[:]+=m*(2.55+.17*q+.15*np.sin(d*8))
    tone(12*bell(abs(d)-k+.6,.45)-28*bell(abs(d)-k-.24,.53))
    ao[:]*=1-.18*bell(abs(d)-k-.5,1.22)
    gloss(211,m)
def nylon(d,t):
    m=mask(d)
    f=pat(10);put((34,34,35),m*.87)
    tone(m*(6*f+5*np.cos(4.2*X+1.9*Y)*np.cos(4*Y-1.84*X)))
    height[:]+=.13*f*m;gloss(195,m);binding(d,t)
def hand(rob,off):
    global X,Y
    hide=(65,44,32) if rob else (45,43,42)
    startpanel(1944,off,1388,598,hide,151,1,4+rob,8,6.4,0)
    X=(X*6.4-694)*212/1364;Y=(Y*6.4-12)*91/574
    tone(3.8*pat(11)+3.1*dab)
    d=Y-44+7*np.cos(X*.071)+.11*X
    e=Y-78+4*np.cos(X*.089)
    if not rob:
        nx=np.maximum(abs(X)-44+6*np.sin(Y*.116),np.maximum(8-Y,d+4))
        nylon(nx,X+.41*Y)
    q=np.maximum(np.maximum(-d,e),abs(X)-50+.08*(Y-47))
    binding(q,X+.31*Y);stitch(q+4.3,X+.25*Y,(142,115,78))
    inside=mask(q+5)
    tone(6*inside)
    for sign in (-1,1):
        line=(Y+sign*X*.92)%16-8
        tone((-18*bell(line,1.1)+13*bell(abs(line)-5,2))*inside)
        height[:]+=(-1.44*bell(line,1.23)+.56*bell(abs(line)-4,2.1))*inside
        stitch(line,X*1.39,(140,108,70),3.1,inside)
    for j in (-1,1):
        d=abs(X)-72+11*np.cos(Y*.067)
        binding(d,Y)
        if not rob:nylon(86-abs(X)+6*np.cos(Y*.064),Y)
        d=Y-18+sin(j)*13*np.sin(X*.043)
        tone(-18*bell(d,.9)*.73+9*bell(d-2,1.13))
        height[:]-=.82*bell(d,.77)
    binding(Y-4,X)
    tone(-16*bell(Y-92,5))
    if rob:
        tape(Y-57-8.6*np.sin(X*pi/106)+1.6*np.sin(X*.11855),5.6)
        tape(Y-64+6*np.sin(X*pi/106)+1.7*np.sin(X*.08891),6.25)
        tape(Y-73-2*np.sin(X*pi/106)+1.65*np.cos(X*.08891),5.15)
    finish()
    for i in range(5):
        startpanel(1944+i*430,1202+off,430,594,hide,157,1,4+rob,7,6.3,0)
        X=(X*6.3-216)*66/408;Y=(Y*6.3-12)*90/570
        d=abs(X)-9-1.1*np.sin(Y*.16)
        y=Y+1.7*np.cos(X*.28+i*.65)
        if not rob:
            nylon(np.maximum(d,y-59),Y+.22*X)
            binding(y-60,X)
            m=sat(.42+.19*grain+.2*fine+.24*dab+.18*mist+.19*pat(11))
            t=sat((Y-57)/16)*sat(.43+.27*np.sin(X*.48+i*.79)+.42*m)
            tone(t*m*77,(1,.78,.5));gloss(126,t*m)
            binding(abs(X)-15.5,Y)
            for j in (14,42,73):
                d=y-j-1.2*np.sin(X*.34+i)
                tone(-17*bell(d,.56)*bell(abs(X)-20,8))
                height[:]-=bell(d,.53)*bell(abs(X)-20,8)
        else:
            f=y-27.9
            skin(mask(-f))
            binding(f,X)
            if i<4:tape(y-16.5+.071*X,5.8)
            tone(-32*bell(f-1.6,1.56))
        for j in (27,32,55,60):
            d=Y-j-2.25*np.cos(X*.27+i*.4+j*.06)+fine*.08
            v=bell(X,12)+bell(abs(X)-29,8)
            tone(v*(-28*bell(d,.39)+11*bell(d-1,.71)))
            height[:]-=v*1.1*bell(d,.43)
            for k in (-1,1):
                d2=d+1.5*k+.48*np.sin(X*.75+j)
                tone(-14*bell(d2,.32)*v)
                height[:]-=.51*v*bell(d2,.39)
        if rob:
            nail=rect(0,76.8,12.7 if i==4 else 10.6,13,4.4)
            put((198,145,117),mask(nail)*.97)
            tone(14*bell(X,3)*mask(nail)+3*grain*mask(nail))
            tone(28*mask(nail)*mask(81.23-Y+.043*X*X))
            lip(nail,1.9,.4,.21)
            tone(-23*bell(nail,.35))
            gloss(115,mask(nail))
        tone(-12*bell(Y,4)-9*bell(Y-89,3))
        finish()
def cuff(rob,off,left):
    global X,Y
    startpanel(*((1944,598+off,1388,604) if left else (1944,1796+off,1088,252)),(38,49,70),178,1,2,6,6.36,0)
    X=(X*6.36-12)*214/(sw-24);Y=(Y*6.36-12)*162/(sh-24)
    if rob:
        skin()
        for i in range(4):
            d=X-54*i+5*np.sin(i+Y*.033)+Y*.074
            tone(-5*bell(d,3.5),(1,.14,.16));height[:]+=.62*bell(d,3)
        for j in range(7):
            along=(X+j*17+Y*.22)%43-21
            q=Y-23-j*14-3.3*np.sin(.213*X+j*7)
            tone(-14*bell(q,.32)*bell(along,9))
        d=Y-105
        put((114,29,17),mask(abs(d)-3.96))
        tone(bell(d,2.9)*(29+14*np.cos(2.47*X+.93*d)))
        height[:]+=mask(abs(d)-3.76)*(2+.46*np.sin(2.47*X+.96*d))
        tone(-36*bell(abs(d)-4.7,1.7))
        d2=np.hypot((X-74)*.68,(Y-105)*.48)-3.5
        put((105,30,19),mask(d2))
        tone(21*np.cos(X*2.2+Y*.61)*mask(d2));height[:]+=mask(d2)*2
        lip(d2,.84,.55,.42)
    else:
        for y in (13,53):
            groove(Y-y,1.3);stitch((Y-y+4)*.43,X,(96,108,132))
        d=abs(Y-109)-36
        t=mask(d)
        put((50,42,36),t)
        tone(t*(7*pat(4)+3*grain+4*dab+3*mist))
        binding(d*.47,X);stitch(d*.47+3.8,X)
        for i in range(6):pin0=np.hypot(X-i*11-12,(Y-109)*.44)-1.64;put((15,15,15),mask(pin0));lip(pin0,-1.6,.398)
        if not left:
            d=rect(100,109,19,60,3)
            put((111,101,86),mask(abs(d)-2));metal(213,mask(abs(d)-2))
            lip(abs(d)-2,1.3)
    put((46,33,25) if rob else (38,36,35),mask(151-Y))
    tone(-17*bell(Y-152,2.1))
    finish()
def clock():
    global X,Y
    startpanel(3658,762,438,440,(111,100,80),101,208,8,5,9.65,0)
    X-=218/9.65;Y-=221/9.65
    r=np.hypot(X,Y)
    for rd in (20,18.5,16.7,15.8):
        groove(r-rd,.19);tone(31*bell(r-rd+.4,.19))
    put((191,171,132),mask(r-15.58));metal(12,mask(r-15.6));gloss(145,mask(r-15.6))
    tone((-57*bell(r-15.58,1.6)+2.8*grain+3.2*dab)*mask(r-15.6))
    for i in range(60):
        a=pi*i/30;l=3.55 if i%5==0 else 1.18
        d=seg(14*cos(a),14*sin(a),(14-l)*cos(a),(14-l)*sin(a),.47 if l>3 else .124)
        put((33,30,24),mask(d))
    for ang,l,w in [(3.99,9.4,.63),(5.76,12.9,.46),(1.76,13,.21)]:
        d=seg(-2.5*cos(ang),-2.5*sin(ang),l*cos(ang),l*sin(ang),w)
        put((148,47,22) if w<.3 else (28,27,24),mask(d));height[:]+=mask(d)*.44
    pin(0,0,1.3,False)
    finish()
    startpanel(3032,1796,1064,252,(97,86,71),129,204,0,6,7.6,.71)
    for j in [4,8,15,17,25]:groove(Y-j,.46)
    tone(12*np.cos(4*X)*mask(19-Y));scratch();finish()
def suits():
    start('arms')
    for rob in (False,True):
        off=2048*rob
        for left in (True,False):
            duck(rob,left,off)
            cuff(rob,off,left)
        hand(rob,off)
    clock()
    for rob in (False,True):
        startpanel(3559,784+2048*rob,81,402,(84,71,55),154,0,4,9,7,0)
        if rob:skin()
        finish()
        startpanel(3332,992+2048*rob,216,210,(124,69,45) if rob else (34,46,70),211,0,2+rob,3,7,0)
        finish()
    export('arms')
if 'gun' not in sys.argv:suits()
