"""Parametric brushwork and relief lighting for the shared UV trims.
All colour math in artist (display) space. Coordinates from top left."""
from math import pi
import numpy as np
from numpy import sin,cos,exp,sqrt,abs,minimum as mn,maximum as mx,clip,arctan2 as ang
regions={}
atlas=np.zeros((1024,1024,3),'f')
S=3
def start(name,left,top,right,bottom):
    global x,y,w,h,pix,area,X,Y
    area=left,top,right,bottom
    w=right-left-12;h=bottom-top-12
    regions[name]=(left+6,top+6,w-1,h-1)
    Y,X=np.mgrid[0:h*S,0:w*S].astype('f')/S+.5/S-.5
    x=X/(w-1);y=Y/(h-1)
    pix=np.zeros((*x.shape,3),'f')
def uv(name,u,v):
    assert -.0001<=u<=1.0001 and -.0001<=v<=1.0001,(name,u,v)
    a,b,w0,h0=regions[name]
    return ((a+.5+u*w0)/1024,(b+.5+v*h0)/1024)
def finish():
    l,t,r,b=area
    atlas[t:b,l:r]=np.pad(pix.reshape(h,S,w,S,3).mean((1,3)),((6,6),(6,6),(0,0)),mode='edge')
def c(v):return np.array(bytes.fromhex(v) and list(bytes.fromhex(v)),dtype='f') if isinstance(v,str) else np.asarray(v,dtype='f')
def sat(z):return clip(z,0,1)
def col(z):return np.asarray(z)[...,None]
def mix(a,b,m):return c(a)+(c(b)-c(a))*col(sat(m))
def base(a,b=None,m=None):pix[:]=c(a) if b is None else mix(a,b,m)
def ink(a,m):pix[:]=mix(pix,a,m)
def light(z,t=(1,.86,.64)):pix[:]+=col(z)*c(t)
def gradient(a,bands):
    k,p=zip(*bands)
    return np.stack([np.interp(a,k,channel) for channel in np.array([c(i) for i in p]).T],-1)
def step(a,k=.8):return sat(.5+a/k)
def bell(a):return exp(-a*a)
def edge(d,r=1):return sat(1-abs(d)/r)
def hash2(i,j):
    a=sin((i.astype('f')*13.87+j*34.143))*4375.93
    return a-np.floor(a)
def noise(u,v):
    i=np.floor(u);j=np.floor(v)
    a=u-i;b=v-j
    a=a*a*(3-2*a);b=b*b*(3-2*b)
    return 2*((1-b)*((1-a)*hash2(i,j)+a*hash2(i+1,j))+b*((1-a)*hash2(i,j+1)+a*hash2(i+1,j+1)))-1
def grain(a,b,amount=1):
    # combed curved strokes, long earlywood lines and finer broken highlights
    f=b+2*noise(a*.016,b*.034)+1.9*sin(a*.031+sin(.06*b))+.3*noise(a/6,b/3)
    n=noise(a/24,f/6)
    light((13*n+9*noise(a/20,f/1.8)+4*noise(a/6,f/.85)-19*sat((-n-.65)*4)+5*noise(a/3,f/5))*amount)
    light((bell((sin(f*1.02+n)+.9)*6)-.19)*15*noise(a/21,b*.08)*amount)
    q=f*.66+.76*sin(f*.35)+noise(a/40,f/12)
    light((12*edge((q+1.6)%(2*pi)-pi,.76)-17*edge((q+.6)%(2*pi)-pi,.52))*sat(.67+noise(a/52,b/12))*amount)
def box(a,b,rx,ry,r=0):
    q=abs(a)-rx+r;s=abs(b)-ry+r
    return r-mn(mx(q,s),0)-sqrt(mx(q,0)**2+mx(s,0)**2)
def path(a,b,x0,y0,x1,y1,r):
    dx=x1-x0;dy=y1-y0;t=sat(((a-x0)*dx+(b-y0)*dy)/(dx*dx+dy*dy))
    return r-np.hypot(a-x0-t*dx,b-y0-t*dy)
def disk(a,b,r):return r-np.hypot(a,b)
def dot(a,b,r,t):ink(t,step(disk(a,b,r)))
def line(a,b,x0,y0,x1,y1,r,t):ink(t,step(path(a,b,x0,y0,x1,y1,r)))
def bevel(d,wide=4,strength=1):
    dy,dx=np.gradient(d)
    val=(dy*.98+dx*.43)*S
    light(strength*(val*38*bell((d-wide*.45)/(wide*.6))+26*bell((d-wide*.55)/.95)-22*bell(d/(wide*.25))))
def pin(a,b,r,red=False):
    d=disk(a,b,r)
    ink('572624',.73*sat(1+disk(a-1,b-2,r)/(r*.44)))
    ink('932d1e' if red else '874320',step(d+.55))
    ink(mix('ff9e5d' if red else 'ffe871','cc3022' if red else 'cb7021',.42+.63*b/r+.24*a/r),step(d-.55))
    ink('ffec98',edge(d-.65,.55)*.69*sat(b/r))
    dot(a+.27*r,b+.43*r,.24*r,'fff8c0')
def leaf(a,b,length,tilt,hue=False):
    u=a*cos(tilt)+b*sin(tilt);v=b*cos(tilt)-a*sin(tilt)
    v-=length*.09*sin(u/length*pi)
    d=length*.186*sin(pi*sat(u/length))**.8-abs(v)-abs(u-clip(u,0,length))
    ink('672721',sat(1+(d+1.1)/1.6)*.72)
    ink(mix('ffeb85' if hue else 'babc4d','b45b20' if hue else '485529',.48+.6*np.tanh(v)+.28*cos(u/length*pi)),step(d))
    ink('ffed94' if hue else 'e2cf63',edge(v+.5,1)*sat(d)*.86)
def flower(a,b,r,gold=False,leaves=True):
    if leaves:
        for s in [-1,1]:
            leaf(s*a-r*1.10,b-.32*r,r*1.62,-.24,gold)
            leaf(s*a-r*1.35,b-.20*r,r*.82,-.77,gold)
    R=np.hypot(a,b);k=2*pi/8;A=(ang(b,a)+k/2)%k-k/2
    u=R*cos(A)/r;v=R*sin(A)/r
    d=(.26-np.hypot((u-.64)*.68,v))*r
    ink('722818',.7*sat(1+(d+1.2)/2))
    ink(mix('ffc250' if gold else 'ffd694','fff5b6' if gold else 'fffde6',.05+u*.92-5*abs(v)**2),step(d))
    light((16*bell((v+.1)*16)-20*bell(v*26)*sat((.8-u)*2)-18*edge(d,2))*step(d))
    pin(a,b,r*.321)
def wood(name,l,t,r,b,mode=0):
    start(name,l,t,r,b)
    cream=mode in (1,2)
    if cream:base('fff1c7','e6b27a',y*.93)
    elif mode==3:base('ce7940','ffbf64',1-y)
    elif mode==4:base('b66733','eea754',1-y)
    elif mode==5:base('6a3224','b76534',1-y)
    else:base('b46433','e69647',1-y)
    grain(X,Y,1 if not cream else .64)
    if w>290:
        for xo,yo in [(w*.24,h*.69),(w*.88,h*.27)]:
            d=np.hypot((X-xo)*.32,Y-yo+.85*sin((X-xo)*.13))
            light((10*sin(2*d)-18*bell(d*.5))*bell(d/5))
    d=box(X-w/2,Y-h/2,w/2,h/2,6)
    bevel(d,5)
    light(-15*edge(Y-h+2,6)+16*edge(Y-2,1.4))
    light(29*edge(d-2,1)*sat(noise(X/13,Y/5)+.4))
    if mode in (1,2,3,4):
        for u in (.107,.893):
            pin(X-w*u,Y-h*.50,7 if cream else 4.6)
    if mode in [1,2]:
        # pin shadows
        light(-8*edge(Y-h,7))
    if mode==1:flower(X-w*.5,Y-h*.51,h*.409)
    finish()
def poster(x0,y0,theta,i):
    a=(X-x0)*cos(theta)+(Y-y0)*sin(theta);b=(Y-y0)*cos(theta)-(X-x0)*sin(theta)
    w0=50;h0=65
    d=box(a,b,w0,h0,3)
    ink('441926',.8*sat(1+box(a-2,b-5,w0,h0,4)/7))
    ink('8b512b',step(d+1.1))
    ink(['fff1cd','ffe6a2','ffffdd'][i],step(d))
    light((6*noise(a/9,b/13)-11*b/65)*step(d));bevel(d,2)
    frame=box(a,b,44,59,1)
    ink(['e5b363','e1a149','71b8b6'][i],edge(frame,1.25))
    if i==0:
        # little cutter on the bay
        ink(mix('87c7d0','ffefc9',b/46+.6),step(box(a,b+12,39,34,3)))
        dot(a-23,b+31,9,'fff3a1')
        for t in range(2):
            ink(['559eaf','38688b'][t],step(box(a,b-26-t*9+2*sin(.18*a+t*3),39,13-t*4,3)))
            for px in [-31,4,28]:line(a,b,px-3,19+12*t,px+5,19+12*t,1,'a3ebdd')
        ink('944129',step(mn(29-abs(a)-.75*(b-9),mn(b-9,21-b))))
        line(a,b,0,10,0,-31,1.7,'773527');line(a,b,-29,10,30,10,2,'fbad43')
        ink('e65333',step(mn(mn(-3-a,5-b),a+5+(b+27)*.72)))
        ink('fffbe8',step(mn(mn(a-3,5-b),-a+5+(b+30)*.57)))
        line(a,b,1,-32,12,-30,2.7,'cf392b')
    if i==1:
        dot(a,b+5,36,'fabc68')
        for u in [-25,25]:
            line(a,b,u*.57,-14,u*1.43,-6,2,'fffadc')
        ink('fff6d4',step(mn(10+b*.16-abs(a),mn(b+13,27-b))))
        ink('dc4734',step(mn(10+b*.16-abs(a),mx(5-abs(b-12),4-abs(b+6)))))
        ink('a13427',step(mn(12-abs(a),mn(-22-b,b+34-.84*abs(a)))))
        line(a,b,-11,-14,11,-14,2,'963829')
        for u in [-7,7]:line(a,b,u,-14,u,-23,1.6,'72422c')
        dot(a,b+18,3,'fffda0')
        line(a,b,0,25,0,20,3.5,'51414a')
        for u in [-23,-12,5,20]:dot(a-u,(b-34+5*cos(u/9))*1.5,14,'809442')
    if i==2:
        ink('cee9df',step(box(a,b-1,40,47,4)))
        for k in range(-3,4):
            t=k*.35;dx=25*sin(t);dy=-28*cos(t)
            line(a,b,dx*.25,19+dy*.25,dx,24+dy*1.4,9,'c6553a')
            line(a,b,dx*.25,19+dy*.25,dx,24+dy*1.4,7.3,'ff9667')
            line(a,b,dx*.43-1,20+dy*.5,dx-1,23+dy*1.43,1.9,'ffce91')
        dot(a,b-22,6,'db5139')
        dot(a+26,b+28,4,'fffce9');dot(a-23,b+18,2.8,'fffce9')
    for u in [-17,8]:line(a,b,u-7,49,u+7,49,1,'ae835a')
    pin(a,b+54,6.7,True)
def notice():
    start('notice',0,0,420,270)
    base('8b4428','d99253',y)
    grain(Y,X,.8)
    d=box(X-w/2,Y-h/2,w/2,h/2,5)
    a=mn(X,w-X);b=mn(Y,h-Y)
    light(-18*edge((X+12)%69,2)-48*edge(d-26,19))
    ink(mix('ac552a','f2aa50',1-y),step(27-d))
    save=pix.copy()
    grain(np.where(a>b,X,Y),d,1.3)
    ink(save,step(d-27))
    light(-36*edge(a-b,1)*step(26-d))
    bevel(d,7);bevel(26-d,6);light(25*edge(d-5,1.4)-46*edge(d-27,3)+26*edge(d-23,1))
    for px in [14,w-14]:
        for py in [15,h-15]:pin(X-px,Y-py,4.7)
    poster(91,115,-.115,0);poster(204,139,.07,1);poster(316,109,-.075,2)
    light(-44*edge(Y,58))
    finish()
    start('back',862,270,1024,382)
    base('813c2a','be6d37',y)
    grain(Y,X)
    d=X%(w/5)
    light(-43*edge(d,2)+37*edge(d-2,1.3)-37*edge(Y,25)-15*edge(Y-h,12))
    for z in [16,h-16]:
        dy=Y-z
        ink('5f2a1d',.59*step(box(X-w/2,dy-3,w*.482,7,2),3))
        a=box(X-w/2,dy,w*.484,6,1.5)
        ink(mix('e59d54','a8502b',dy/13+.5),step(a))
        light(9*noise(X/10,Y)*step(a))
        bevel(a,3)
        for xo in [13,w-13]:pin(X-xo,dy,3)
    finish()
    start('gable',862,382,1024,486)
    base('e5994a','a3522e',abs(x-.5)*1.3)
    grain(X,Y)
    light(-51*edge(y-abs(x-.5)*1.28,.30)+31*edge(Y-h+4,2.1)-26*edge(Y-h+1,1.5))
    flower((X-w*.5)*3.65,Y-h*.586,25)
    finish()
def bronze():
    start('bell',420,0,765,270)
    base(gradient(y,[(0,'763525'),(.05,'ce792b'),(.17,'ffbe4a'),(.236,'ad5923'),(.26,'ffd861'),(.29,'b66a25'),(.305,'7e3722'),(.412,'c17128'),(.55,'dc892d'),(.67,'b36325'),(.71,'7d3924'),(.73,'ffc24c'),(.76,'a6531d'),(.775,'793527'),(.854,'d47527'),(.93,'f8a738'),(.955,'ffe56d'),(.988,'9e471e'),(1,'663021')]))
    n=noise(X*.072,Y*.071)+.55*noise(X/3,Y/4)
    light(5*n+2.6*noise(X,Y))
    q=x+.055*sin(y*4)-.015*sin(8*y)
    light((54*bell((q-.314)*7)+21*bell((q-.264)*24)+27*bell((q-.75)*10)-24*bell((q-.59)*9)-23*cos(2*pi*x))*(.8+n*.13), (1,1.05,.70))
    for t in [.235,.314,.674,.775,.9]:
        light(-34*edge(Y-h*t,1.45)+34*edge(Y-h*t-1.6,1.4))
    for t in [.26,.733,.949]:
        light(49*edge(Y-t*h,2.25))
    for u in [.046,.954]:
        pin(X-w*u,Y-h*.506,8)
    # hammered garland
    flower(X-w*.5,Y-h*.50,37,True)
    for u in [-1,1]:
        leaf(u*(X-w*.5)-94,Y-h*.48,32,.38,True)
        dot(u*(X-w*.5)-113,Y-h*.57,4.6,'8f4a23')
        pin(u*(X-w*.5)-113,Y-h*.565,4.2)
    finish()
    start('gold',914,586,1024,736)
    base(gradient(y,[(0,'7a361d'),(.08,'de8124'),(.19,'fff48a'),(.31,'eba439'),(.55,'b96120'),(.77,'7d3822'),(.93,'c97828'),(1,'703021')]))
    light(33*sin(x*pi)+3*noise(X/3,Y/4)+13*bell((x-.35)*12))
    finish()
def roof():
    start('roof',0,270,422,486)
    base('9a3224')
    # staggered scales, drawn from the eave towards the ridge
    for i in [2,1,0]:
        a=x*7+.5*(i%2)
        n=np.floor(a);u=2*(a-n)-1
        t=1-(2-i)*.283
        z=Y-t*(h-1)+11*(1-np.sqrt(mx(0,1-u**4)))+.8*sin(21*x+4*i)+1.4*sin(n*6.7)*(1-u*u)
        d=-z
        if i!=2:ink('6c2023',sat(1+d/14)*.87)
        save=pix.copy()
        base(gradient(d,[(0,'851f22'),(3,'b63425'),(7,'dc4326'),(9,'ff9a51'),(12,'ff6639'),(24,'f45230'),(47,'cf3123'),(61,'882023'),(94,'ab2421')]))
        grain(Y+i*17,X,.86)
        light(11*sin(n*14.44+i*4)-11*u-51*abs(u)**6+18*edge(u+.75,.14))
        light(19*bell((d-11)/1.1)*step(noise(X/7,Y/6)+.23))
        light(17*bell((u+.42)*5)*bell((d-17)*.07))
        ink(save,step(-d))
    d=Y-23+1.5*sin(16*x)
    ink('792022',sat(1-(d-1)/12)*.87)
    ink(gradient(d,[(-25,'db332a'),(-18,'ff8b4b'),(-14,'ff6736'),(-5,'dd3522'),(0,'8d281e')]),step(-d))
    light(11*noise(X/29,Y/4)*step(-d))
    finish()
def stone():
    start('stone',0,486,412,736)
    f=x*4
    i=np.clip(f.astype(int),0,3)
    u=f-i
    n=noise(X/18,Y/18)+.43*noise(X/8,Y/7)+.25*noise(X/3,Y/2.7)+.18*noise(X,Y)
    base(gradient(y,[(0,'493039'),(.17,'835e53'),(.302,'bf9378'),(.355,'ffe3bc'),(.48,'f4d8b2'),(.56,'fff4d2'),(.614,'dfb991'),(.7,'ceaa8d'),(.83,'b59079'),(.924,'a37c6c'),(1,'5d403f')]))
    light(np.array([2,-19,13,-6])[i]+n*12+6*noise(X/34,Y/27))
    # pillow edges of the individual blocks
    q=(.5-abs(u-.5))*w/4+1.7*n
    t=mn(abs(y-.598),abs(y-.325))*h
    d=q-6*edge(t,10)**2
    light(-50*sat(1-d/12)**2-34*edge(d,3.5)+24*bell((d-10)/3.0)*(.8-u))
    light(22*edge((y-.561)*h+2*n,3)*sat(q/10))
    light(-13*edge((y-.637)*h-n*2,5)*sat(q/10))
    for j in range(4):
        dx=X-(j+.5)*w/4
        for a,b in [(-23,185),(13,94),(0,157),(-31,75)]:
            s=dx+a*sin(28*j+b);k=Y-b-9*cos(a+4*j)
            light((-21*edge(k+s*.22,2)+19*edge(k+s*.22-2,1.5))*edge(s,4+3*cos(a+j)))
    # dots of lichen along the foot
    light(-16*edge(y-.892,.078))
    f=y-.965+.053*sin(16*x)+.026*noise(X/11,Y/9)+.012*n
    ink(mix('959035','605832',sat(f*6)),step(f,.009)*.72)
    light(10*n*step(f,.01)+10*edge(f-.01,.008))
    finish()
    start('water',412,486,612,686)
    a=x-.5;b=y-.5
    q=np.hypot(a,b);p=ang(b,a)
    base(gradient(q,[(0,'43bacc'),(.25,'35a5c4'),(.38,'2a89a9'),(.475,'184868'),(.51,'1b3a50')]))
    light(16*noise(X/25,Y/7)-15*cos(p*3)*q,(.88,1,1))
    for t,phase in [(.123,1),(.224,4),(.362,6),(.46,1)]:
        d=q-t-.013*sin(5*p+phase)
        ink('94ffed',.81*edge(d,.014)*sat(.6+sin(3*p+phase)))
        ink('effff8',.94*edge(d-.009,.008)*sat(.18+sin(6*p+phase)))
    for u,v,r in [(.26,.48,5),(.68,.59,4),(.44,.86,3),(.7,.29,5),(.32,.43,2.5)]:
        ink('fffede',step(r-abs(X-u*w)*1.36-abs(Y-v*h)))
    finish()
    start('dark',412,686,612,736)
    base('2a1c27','6b3a2c',y)
    light(4*noise(X/7,Y/4))
    finish()
def timbers():
    for j,(l,r) in enumerate([(612,688),(688,764),(764,840),(840,914)]):
        start('timber'+str(j),l,486,r,736)
        base(['faac56','d27b37','fea957','995127'][j],['bb602c','8d4426','bf652b','683223'][j],y)
        grain(Y,X,1.24)
        d=mn(X,w-1-X)
        light(-24*edge(Y-h,24)-26*edge(d,5)+17*edge(d-4,1.8)-42*edge(Y,40)-38*edge(Y-h,32)-27*x+12)
        light(19*edge(d-3,1.2)*sat(noise(X/4,Y/9)+.45))
        if j==2:
            for b in [129,142,155]:
                s=(b//10)%2*2-1
                leaf(s*(X-w*.5),Y-b,21,-.76)
            line(X,Y,w*.5,158,w*.5,98,1.6,'606127')
            flower(X-w*.5,Y-94,20,False,False)
        if j==0 or j==1:
            for t in [.123,.874]:
                pin(X-w/2,Y-h*t,7.3)
        if j==3:
            for p in [54,132]:
                d=np.hypot((X-24),(.43*(Y-p)))
                light((11*sin(1.72*d)-20*bell(d/3))*bell(d/13))
        finish()
    start('end',914,486,1024,586)
    d=np.hypot(X-36,Y-48)+2*noise(X/21,Y/18)
    base('d28541','ac5128',y)
    light(8*sin(d*.89)+8*noise(X/6,Y/6)+6*noise(X/3,Y/3))
    bevel(box(X-w/2,Y-h/2,w/2,h/2,6),7)
    finish()
    for i,(t,b,m) in enumerate([(736,800,0),(800,850,5),(850,897,4),(897,944,5)]):
        wood('rail'+str(i),756,t,1024,b,m)
    start('spindle',756,944,1024,982)
    base(gradient(y,[(0,'764022'),(.2,'d88c39'),(.32,'ffbd60'),(.63,'954c26'),(.84,'5d3123'),(1,'794126')]))
    grain(X,Y,.7)
    light(-39*edge(X,40)-39*edge(X-w,40))
    finish()
    start('iron',756,982,1024,1024)
    base(gradient(y,[(0,'202139'),(.18,'708192'),(.25,'a1b5b9'),(.36,'495b69'),(.9,'232237'),(1,'6f5652')]))
    light(noise(X/12,Y/2)*7)
    finish()
def glasswork():
    start('lamp',0,736,162,1024)
    base(gradient(y,[(0,'ffa02a'),(.024,'fff797'),(.052,'ad521a'),(.067,'492937'),(.091,'546273'),(.177,'2d3449'),(.189,'c47826'),(.196,'ffcf4b'),(.21,'5d3027'),(.227,'252034'),(.24,'6c432b'),(.26,'ffc749'),(.28,'a95820'),(.296,'484257'),(.35,'212134'),(.36,'e08024'),(.37,'ffe779'),(.385,'ac4e22'),(.39,'2c273b'),(.55,'58697b'),(.68,'39455a'),(.70,'30253b'),(.71,'f79325'),(.723,'ffe669'),(.733,'a05621'),(.743,'262237'),(.814,'495466'),(.87,'292739'),(.88,'9c5729'),(.89,'e69b35'),(.9,'65504a'),(.91,'556473'),(.978,'292836'),(1,'191927')]))
    q=sin(x*pi*2)
    light(-16*cos(2*pi*x)+23*bell((x-.31)*12)+8*bell((x-.75)*20)+4*noise(X/4,Y/7),(.95,1,1.14))
    light((.5-((x*4)%1))*17*sat(1-abs(y-.536)*5.5))
    finish()
    start('glass',402,736,570,872)
    base('fffda4','ff912c',sat((abs(y-.48)*1.8)**1.45))
    light(44*bell((y-.49)*3),(1,1,1.25))
    for t in [0,1]:
        a=abs(X-w*t)
        ink('cf6214',.66*edge(a,31))
        ink(gradient(a,[(0,'f8aa36'),(4,'925022'),(7,'352538'),(10,'6d4226')]),step(9-a))
        b=mn(Y,h-Y)
        ink('c0621b',edge(b,18)*.68)
        ink('6b3926',step(5-b))
        ink('bf611e',edge(b+a*.69-26,2))
        ink('fff375',edge(b+a*.69-29,1.9))
    d=abs(X-w/2)*1.51+abs(Y-h*.47)
    ink('fffded',step(24-d)*.91)
    finish()
def bucket():
    start('bucket',402,872,570,998)
    base('ffa343','9a4726',y)
    grain(Y,X,.97)
    u=(x*5%1-.5)*w/5
    light(-30*abs(u/16)**4+15*edge(u+12,1.4)-19*cos(2*pi*x))
    for t in [.19,.81]:
        a=Y-t*h
        ink('50202a',sat(1+(10-abs(a-2))/6)*.85)
        ink(gradient(a,[(-9,'a85826'),(-7,'ffea85'),(-5,'ffbb39'),(3,'d87720'),(6,'ffb429'),(9,'8f451c')]),step(9-abs(a)))
        for j in range(5):pin(X-(j+.5)*w/5,a,3.1)
    light(-17*cos(x*2*pi)+21*edge(Y-3,1.75)-23*edge(Y-1,1.28))
    finish()
    start('rope',402,998,756,1024)
    u=(x*19+y*.32)%1
    base('92522d','ffe094',sin(u*pi)**.76)
    light(-51*y**2+12*edge(u-.4,.15))
    finish()
def fan():
    for j in [0,1]:
        start(['red','cream'][j],162+120*j,736,282+120*j,1024)
        d=box(X-w/2,Y-h/2,w/2,h/2,16)
        if j:base('fff1bd','ffe5ad',y)
        else:base('ff6b43','c52d27',y)
        grain(Y,X,.92 if not j else .5)
        light(-22*x+11-37*edge(d,8)-43*edge(Y-h,61))
        bevel(d,11)
        light(18*edge(d-6,2.3)*sat(.42+noise(X/19,Y/14)))
        ink('de9a55' if j else 'ffbd63',.84*edge(Y-29,2))
        ink('ffba52' if not j else 'd67734',.85*edge(Y-20,4))
        pin((X-w*.5)*.704,(Y-h*.83)*1.30,6.45)
        finish()
    start('pump',570,736,756,870)
    base(gradient(y,[(0,'236c8a'),(.14,'6ecbd5'),(.31,'40abc9'),(.7,'236897'),(1,'163a63')]))
    d=box(X-w/2,Y-h/2,w/2,h/2,24)
    light(-16*edge(d,10)+4*noise(X/8,Y/4))
    bevel(d,9);light(29*edge(d-9,1.8))
    for a in [23,w-23]:
        for t in [23,h-23]:pin(X-a,Y-t,6)
    for a in [-21,0,21]:
        light(-52*step(box(X-w/2-a,Y-h/2,5,28,5))+37*edge(box(X-w/2-a,Y-h/2-2,6,29,5),1.55),(1,1.2,1.2))
    finish()
    start('tail',570,870,756,998)
    base('ff7142','be3026',y)
    grain(X,Y)
    d=box(X-w/2,Y-h/2,w/2,h/2,11)
    bevel(d,6);light(-36*edge(X,33))
    for v in [.33,.67]:light(-41*edge(Y-h*v,2)+19*edge(Y-h*v-2,1.5))
    for u in [w-17,w-23]:ink('ffcf76',edge(X-u,3))
    flower(X-87,Y-57,22,False,False)
    finish()
def paint():
    notice();bronze();roof()
    for i,(t,b) in enumerate([(270,324),(324,376),(376,431),(431,486)]):
        wood('seat'+str(i),422,t,862,b,i+1)
    stone();timbers();glasswork();bucket();fan()
    for i in [0,1]:
        start('sky'+str(i),765,135*i,1024,135*(i+1))
        base('fff6dd','b4b5d7',y)
        finish()
def save():
    import bpy, os
    im=bpy.data.images.new('Paint',1024,1024,alpha=False)
    rgba=np.ones((1024,1024,4),'f');rgba[:,:,:3]=clip(atlas[::-1]/255,0,1)
    im.pixels.foreach_set(rgba.ravel())
    s=bpy.context.scene
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='JPEG';s.render.image_settings.color_mode='RGB';s.render.image_settings.quality=98
    im.save_render(os.path.abspath('tmp/atlas.jpg'),scene=s)
