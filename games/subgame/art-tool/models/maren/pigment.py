"""Hand-placed paint landmarks and tailored panels baked in UV space. Includes
multi-directional portrait projection, material accents and local occlusion."""
import bpy,numpy as np,os,math
from numpy import sin,cos,exp,pi,minimum as mn,maximum as mx,abs,clip,where,sqrt
from atelier import boxes
import bake
def load(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    a=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(a)
    a=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
    bpy.data.images.remove(im)
    return np.ascontiguousarray(255*a)
def s(a,x,y):
    x=clip(x-.5,0,a.shape[1]-1.001)
    y=clip(y-.5,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    u=(x-i)[...,None];v=(y-j)[...,None]
    return ((a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v)
def C(x,y):return s(con,x,y)
def Q(x,y):return s(study,x,y)
def original(x,y):return s(pic,x,y)
def sm(a,b,x):
    t=clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def lerp(a,b,t):
    u=np.asarray(t)[...,None]
    return (1-u)*a+u*b
def ramp(v,r):return np.interp(v,np.arange(len(r)),r)
def line(x,w):return exp(-(x/w)**2)
def light(c,l):return c*np.asarray(l)[...,None]
def shade(c,w):
    return c+np.asarray(w)[...,None]*[1,.91,.79]
def hat(u,v,x,y,z):
    a=(u-.5)*2*pi
    # mottled oilskin and sun bleaching
    sw= C(1180+26*sin(6*a+.2*v)+6*cos(a*13),557+52*cos(a*4+.13*v)+28*sin(v))
    sw=sw+[5,6,2]
    ridge=6*cos(a*8+sin(v)*.5)+5*cos(a*13-.7*v)
    sw=shade(sw,15+ridge+9*cos(a*3))
    # brim, heavy bound edge and embroidered hem
    sw=light(sw,.50+.53*sm(2.12,3.15,v)+.14*sm(1.1,2,v)*sm(2.2,1.6,v))
    sw=shade(sw,18*line(v-2.7,.19)-38*line(v-3.17,.062)+32*line(v-3.26,.051))
    sw=lerp(sw,[255,235,151],sm(.05,.55,cos(2*pi*u*64))*line(v-3.39,.039))
    # hand-set gores
    seam=abs(sin(4*a))*(1-.6*sm(6,9,v))
    sw=shade(sw,(-42*line(seam,.049)+27*line(seam-.105,.092))*sm(3.4,3.67,v))
    sw=shade(sw,-42*line(v-5.15,.21)-33*line(v-6.02,.094)+34*line(v-6.14,.09))
    band= C(1200+55*sin(4*a),107+11*sin(a)+2*sin(a*17))
    band=lerp(band,[134,63,27],.6)
    band=shade(band,28*line(v-5.43,.14)-28*line(v-5.67,.063)+48*line(v-5.95,.055))
    band=lerp(band,[255,199,102],sm(-.15,.35,cos(2*pi*u*47))*line(v-5.76,.054))
    sw=lerp(sw,band,sm(5.17,5.23,v)*sm(6,5.96,v))
    return sw
def forelock(x,z):
    # Continue the exact same brush marks over the turn at the temple.
    k=sm(134,218,-x)
    tx=473+x/.649
    ty=730-(z-1198)/.575-37*k
    return Q(tx,mn(ty,338+19*k))
def temple(x,y,z):
    tx=655+(x-112)*1.34
    ty=730-(z-1198)/.575-41+sm(131,180,x)*12
    return Q(tx,mn(ty,360))
def portrait(u,v,x,y,z):
    h=abs(u)
    # maintain interocular distance and front-to-profile registration
    sx=x/.649
    py=730-(z-1198)/.575
    py=clip(py,70,726)
    lim=np.interp(py,[70,178,305,420,505,550,615,660,700,726],[222,220,217,207,192,178,169,153,89,38])
    px=473+clip(sx,-lim,lim)
    # Shape the brows and the lip corners with separate projection landmarks.
    # The inner brow lifts while the upper lid rests low over the iris.
    brow=sm(254,309,py)*sm(357,331,py)*sm(17,51,abs(sx))
    fy=py+brow*(13-15*sm(40,165,abs(sx)))
    fy+=(7.5+1.7*np.sign(x))*sm(21,92,abs(sx))*sm(132,96,abs(sx))*line(py-602,26)
    fy-=5.0*line(py-375,19)*sm(36,75,abs(sx))*sm(195,155,abs(sx))
    # Both eyes look forward. Keep the same amount of iris under each lid.
    eye=where(u>0,577,365)
    r=sqrt(((abs(sx)-107)/39)**2+((py-403)/38)**2)
    px+=where(u>0,-3,1)*sm(1.46,.71,r)
    fy-=sm(1.38,.6,r)*where(u>0,5.,6.)
    c=Q(px,fy)
    # Fade the outer eyelashes into the adjacent temple. A soft brown lid
    # stops at the corner of the eye, even in a three-quarter view.
    end=where(u>0,px-641,301-px)
    c=lerp(c,Q(where(u>0,667+end*.28,279-end*.3),fy),sm(-4,7,end)*sm(367,394,fy)*sm(433,412,fy))
    d=sqrt(((px-eye)/30)**2+((fy-401)/29)**2)
    iris=sm(1.09,.86,d)*sm(.36,.53,d)*sm(375,391,fy)
    l=c[:,1]
    teal=np.stack([l*.83+6,1.01*l+10,l*.94+9],1)
    c=lerp(c,teal,iris)
    c=shade(c,27*line(d-.61,.17)*sm(401,435,fy))
    # Separate reference sampling for the planes that turn around the face.
    tx=clip(1349-1.22*y,1330,1513)
    ty=clip(py+2,160,665)
    # Use the cheek and jaw from the side study without its earlobe or bangs
    low=np.interp(ty,[330,420,520,588,643,665],[1442,1396,1355,1356,1410,1443])
    tx=mx(low+(tx-low)*.33,tx)
    profile=Q(tx,ty)
    turn=sm(4.47,5.79,h)*sm(476,555,py)
    turn=mx(turn,sm(4.99,6.28,h)*sm(336,391,py))
    turn=mx(turn,sm(608,717,py)*sm(2.6,5.3,h))
    c=lerp(c,profile,turn)
    # oblique temple hairline
    q=sm(5.18,7.42,h)*sm(430,296,py)
    lock=Q(680+32*(h-5.4),mn(387,py-43+34*(h-5)))
    lock=lerp(lock,Q(251-39*(h-5.3),py-41+25*(h-5)),sm(0,-.3,u))
    c=lerp(c,lock,q)
    fore=lerp(forelock(x,z),[49,23,18],sm(-107,-66,y))
    c=lerp(c,fore,sm(-4.93,-5.92,u)*sm(1413,1423,z)*sm(1512,1474,z))
    c=lerp(c,[50,23,18],sm(-5.88,-6.88,u)*sm(1401,1427,z)*sm(-120,-68,y))
    c=lerp(c,temple(x,y,z),sm(5.18,5.96,u)*sm(1362,1393,z))
    # Taper to a short sideburn in front of the ear.
    cut=sm(5.29,6.18,h)*sm(349,394,py)*sm(518,452,py)
    c=lerp(c,Q(1290-1.27*y,py+18),cut*sm(380,410,py))
    c=lerp(c,[56,29,20],sm(5.42,6.44,h)*sm(435,382,py)*sm(296,352,py)*.94)
    c=lerp(c,[53,26,20],sm(-36,-1,y)*sm(1274,1300,z))
    jawshade=sm(642,730,py+18*mx(h-3,0))
    c=light(c,(1-.16*sm(5.9,8,h)-.3*sm(230,120,py))*(1-.24*jawshade))
    c=lerp(c,[143,78,54],.46*sm(1.17,0,v)*sm(1.8,5,h))
    return c
def ringlet(u,v,span):
    # U wraps across the grain. Carry the brush right around the bend,
    # with narrow warm edges and a broader reflected band over each turn.
    t=v/span
    a=2*pi*u
    phase=a+.21*sin(t*6-.9)+.12*cos(a*3+t*3)
    glint=sm(-.85,.5,cos(a+.85))
    d=12*cos(3*phase-.7)+6*sin(5*phase+.3)+4*cos(11*phase+3*t)
    d+=4*sin(17*phase+2.3*t)+3*sin(31*phase+2*t)
    d+=16*line(cos(2*phase-.7),.34)
    d=d*(.39+.61*glint)*sm(1,.84,t)
    d+=18*glint-11+glint*(26*line(t-.32+.03*sin(phase*4),.115)+18*line(t-.74-.06*cos(phase*2),.09))
    return np.array([59,30,23])+d[:,None]*[1.,.72,.56]
def tuck(x,y,z):
    # A low turn of hair cupping the jaw on either side. Keep the grain
    # continuous around the ear and under the inner lip of the bob.
    dx=abs(x)-134-11*sm(-10,80,y)
    dz=z-1295
    arc=sqrt(dx**2+dz**2*.82)
    theta=np.arctan2(dz,dx)
    p=arc+.055*dz+1.8*sin(theta*3)
    bulge=line(p-46,16)
    strand=11*cos(.37*p-.6*theta)+6*sin(.91*p)+3*cos(1.5*p)
    shine=(21*line(theta+.9,.44)+10*line(theta+.05,.47))*bulge
    tone=30*bulge+shine+1.22*strand*line(p-48,30)+17*line(p-53,3)-9*line(p-30,4)
    roll=np.array([48,25,19])+tone[:,None]*[1,.69,.52]
    grain=Q(1084+(arc-43)*1.33,487-68*theta)
    return lerp(roll,grain,.29)
def paint(t,u,v,x,y,z,nx,ny,nz,occ):
    whereL=t.endswith('L')
    S=-1 if whereL else 1
    a=2*pi*u
    rate=.2
    ao=.5
    if t=='face':
        c=portrait(u,v,x,y,z);rate=.068;ao=.17
    elif t.startswith('ear'):
        # Rim in 3/4 view from the matching study
        r=sqrt((u-.5)**2+(v-.5)**2)
        c=Q(1246+166*(u-.50),482-230*(v-.5))
        c=lerp(c,[194,115,78],sm(.29,.42,r)*.81)
        c=shade(c,16*line(r-.351,.043))
        c=light(c,1-.22*sm(.24,.50,r)*sm(.41,.15,u))
        c=lerp(c,[52,26,20],sm(-19,3,y)*sm(.31,.46,r))
        c=shade(c,-13*sm(.30,.49,r)*sm(-32,-12,y))
        ao=.21
    elif t=='neck':
        c=original(448+82*sin(u*2*pi),810-49*v)*[.96,.87,.75]
        c=light(c,.74+.31*sm(0,.95,v))
        c=lerp(c,[150,84,59],sm(-8,-65,y)*sm(.2,.97,v))
        c=lerp(c,[51,24,19],sm(-78,-52,y)*sm(80,109,abs(x)))
        c=lerp(c,[48,21,16],sm(65,110,y))
        c=shade(c,28*sm(-68,-143,y))
    elif t=='hair':
        q=mn(u,12-u)
        low=sm(1355,1265,z)
        xx=clip(131-1.18*(abs(x)-180)+.52*y,87,144+81*low)
        yy=clip(640-1.54*(z-1260),334,719)
        root=Q(xx,yy)
        back=ringlet(u*.86+.038*sin(v),6-v,6)
        c=lerp(back,root,sm(3.47,1.21,q))
        c=light(c,.76+.53*sm(.13,1.92,v))
        c=lerp(c,[54,27,20],sm(0,1,x)*sm(3.7,2.3,q)*sm(1.38,2.21,v)*.92)
        c=lerp(c,tuck(x,y,z),.77*sm(86,9,y)*sm(1377,1311,z))
        rate=.25;ao=.39
    elif t in ('curl','turn'):
        span=7 if t=='curl' else 5
        c=ringlet(u,v,span)
        p=a+.78+.17*sin(v*1.35-.6)
        comb=Q(1071+74*sin(p)+13*cos(.82*v),390+249*v/span)
        c=lerp(c,comb,.41)
        gloss=sm(.05,.96,cos(p))
        edge=23*line(sin(p-.25),.21)+14*line(sin(p+.73),.31)-21*line(sin(p+.27),.27)
        edge+=5*cos(17*p)+3*sin(27*p-.3*v)
        c+=((edge*sm(.36,1.69,v)+17)*gloss*sm(1,.84,v/span)-4)[:,None]*[1,.72,.59]
        c=lerp(c,[48,24,17],.78*sm(1.11,.07,v))
        if t=='curl':
            c=lerp(c,temple(x,y,z),sm(1.96,.33,v))
            c=shade(c,8*line(v-2.1,.94)+6*line(v-5.21,.52))
        else:
            c=shade(c,12*line(v-2.37,.66))
            c=lerp(c,tuck(x,y,z),sm(1.13,.1,v)*sm(1267,1239,z))
            c=shade(c,10*line(v-2.7,.81)*gloss)
        rate=.23;ao=.37
    elif t=='hat':
        c=hat(u,v,x,y,z)
    elif t=='crown':
        c=C(1241+x*.51,47+y*.26)
    elif t=='coat':
        k=abs(u); b=12-k
        # The front pattern follows the flare, lapels and waist. Paint the spyglass separately.
        vf=ramp(v,[748,744,738,637,541,454,450,417,410,356,313,275,220,216,237,224])
        vf+=sm(10,12,v)*sm(14,12,v)*sm(3,.1,k)*66
        vf+=sm(4,2,v)*5*cos(u*2.2)
        wf=ramp(v,[218,214,212,184,150,94,92,84,86,90,131,85,88,83,40,25])
        ctr=ramp(v,[284,284,283,280,277,275,275,275,275,272,271,265,265,265,265,265])
        frac=where(k<3,sin(pi*k/12),.7071+.11*(k-3))
        frac=mn(.95,frac)
        xf=ctr+np.sign(u)*wf*frac
        # Paint mirrored clear panel under the tube, keeping the asymmetric fold in the placket.
        limit=np.interp(vf,[205,250,269,295,319,354,416,434,455,504,560,630,742],[190,191,185,157,142,185,190,190,184,149,126,101,69])
        left=mx(limit,ctr-wf*frac)
        front=lerp(C(xf,vf),C(left,vf),sm(300,319,xf)*sm(401,422,vf)*sm(643,611,vf))
        front=lerp(front,C(left,vf),mx(sm(0,-.2,u),sm(2.2,3.65,k)))
        vb=ramp(v,[746,744,739,637,541,455,449,417,413,360,317,271,237,234,245,232])
        wb=ramp(v,[189,189,185,149,121,83,78,75,73,76,105,75,80,78,38,29])
        xb=1236-np.sign(u)*wb*mn(.96,sin(pi*mn(b,6)/12))
        back=C(xb,vb)
        flank=C(1176+21*sin(u*1.2),clip(vb,282,739))
        flank=lerp(flank,C(1182+17*cos(u*1.46),vb),sm(4.5,5.8,v)*sm(7.7,7,v))
        c=lerp(front,flank,sm(3.91,5.32,k))
        c=lerp(c,back,sm(5.7,7.55,k))
        c=lerp(c,C(1172+9*cos(u*2),431+13*(6.57-v)),sm(4,5.2,k)*sm(7.56,6.65,k)*sm(5.73,6.11,v)*sm(7.29,6.9,v))
        c=lerp(c,[75,38,23],sm(77,146,c[:,2])*sm(5.9,6.28,v)*sm(7.55,6.95,v))
        c=shade(c,-35*line(k-5.85,.068)+20*line(k-5.968,.064))
        c=shade(c,13*line(v-6,.08)-28*line(v-5.9,.12)+10*line(v-7,.13))
        c=light(c,.29+.70*sm(.63,1.93,v))
        # High knit inset
        phase=(z-1004+8*cos(.8*u))*.24
        knit=lerp([25,35,60],[227,210,177],sm(.06,.45,cos(phase)))
        knit=shade(knit,7*cos(22*u)-7*sm(14,15,v))
        knit=light(knit,1-.41*sm(37,82,abs(x))-.22*sm(12.5,13.9,v))
        neck=np.asarray([196,104,58])+np.zeros((len(u),1))
        neck=light(neck,.91-.18*sm(14,15,v)+.034*cos(2*u))
        c=lerp(c,knit,mx(sm(13.5,14.24,v),sm(10.24,10.55,v)*sm(1.29,.84,k-(v-11)*.19)))
        c=lerp(c,[27,36,54],sm(13.49,13.94,v)*.88)
        c=lerp(c,neck,sm(14.18,14.33,v))
        c=shade(c,-13*line(v-13.9,.24))
        c=shade(c,-6*line(v-13.81,.26))
        c=shade(c,(-33*line(k-4,.14)+14*line(k-3.81,.085))*sm(8,9,v)*sm(11.6,11,v))
        # subtle shadow below spyglass
        c=light(c,1-.25*line(x-150+.24*(z-652),46)*sm(-20,-130,y)*sm(460,561,z)*sm(860,795,z))
    elif t.startswith('arm'):
        # forearm and cuff mapped along their grain
        a=a-.33*pi/5
        cx=ramp(v,[186,161,153,139,134,123,120,100,102,74,68,66])
        cy=ramp(v,[288,311,344,371,391,402,414,446,452,498,502,507])
        w=ramp(v,[30,30,34,35,35,34,34,35,42,40,34,30])
        h=sin(a+.27)
        c=C(cx-h*w*.848,cy-h*w*.495)
        # yoke continues out onto the arms
        armx=150-19*h-10*(v-2)
        army=366+28*(v-2)-7*h
        base=C(armx,army)
        c=lerp(c,base,sm(3.84,3.08,v))
        c=lerp(c,base,sm(133,190,c[:,2])*sm(7,5.6,v))
        top=C(1194+32*cos(a)+5*sin(5*a),281+29*v+12*sin(2*a))
        seam=v-(1.92-.22*cos(a*3))+.4*sm(-.24,-1,sin(a))
        top=shade(top,18-19*line(seam+.23,.08)+32*line(seam+.11,.11))
        top=lerp(top,[255,238,140],sm(-.51,.1,cos(29*a))*line(seam+.26,.044))
        c=lerp(c,top,sm(.07,-.06,seam))
        c=shade(c,-50*line(seam-.12,.13))
        c=light(c,1-.17*sm(2.3,0,v))
        c=shade(c,-41*line(v-.12,.15)+11*line(v-.36,.15))
        # storm cuff
        cuff=C(99-35*h-19*(v-8),458-20*h+36*(v-8))
        cuff=shade(cuff,-30*line(v-8,.078)+26*line(v-8.24,.089)-28*line(v-9.14,.07))
        cuff=lerp(cuff,[255,231,144],sm(-.37,.31,cos(a*28))*(line(v-8.18,.033)+line(v-8.92,.033)))
        cuff=lerp(cuff,[114,49,12],sm(9.05,9.61,v))
        c=lerp(c,cuff,sm(7.65,7.85,v))
        c=shade(c,-34*line(v-7.21,.34))
        c=lerp(c,C(122+19*sin(a),410+12*cos(a+.7*v)),sm(139,199,c[:,2])*sm(7,6,v))
    elif t.startswith('palm') or t.startswith('thumb'):
        if t.startswith('palm'):
            a=a-.33*pi/5
            h=cos(a)
            h=clip(h+(clip((-y-54)/44,-1,1)-h)*sm(4.6,5.98,v),-.975,.975)
            cy=ramp(v,[524,532,558,582,604,622,634,642])-10*h*h
            c=C(692+28*h*sm(-.41,1.7,v),cy)
            c=lerp(c,[191,100,59],.74*sm(1.8,.15,v))
            c=lerp(c,original(480+39*h,686-13*v),sm(4.4,6.3,v)*sm(.62,.93,abs(h)))
            c=shade(c,-39*sm(2,4,v)*sm(.67,.98,cos(pi*(3.86*h+.08))))
        else:
            c=original(480+36*cos(a),680-10*v)*[.90,.76,.70]
            c=lerp(c,[235,157,108],line(v-2.38,.39)*line(u-.36,.15))
            c=light(c,.92+.1*sin(a))
        c=lerp(c,[202,109,68],.19)
        c=shade(c,5*sin(4*a))
        c=lerp(c,[200,117,76],sm(152,201,c[:,2]))
        rate=.12;ao=.36
    elif t.startswith('leg'):
        a=u*pi*2
        dx=sin(a);dy=cos(a)
        lv=ramp(v,[1000,979,971,944,927,913,892,827,817,812,790,762,747,746])
        lx=ramp(v,[745,745,745,745,734,711,702,700,700,700,700,700,700,700])
        w=ramp(v,[100,98,94,88,81,57,45,56,55,46,65,58,54,49])
        prof=C(lx+w*dy,lv)
        fx=ramp(v,[381,381,381,380,375,368,362,358,358,360,359,356,356,356])
        fw=ramp(v,[69,69,67,64,48,44,41,50,50,41,63,57,50,49])
        front=C(fx+dx*fw,lv)
        back=C(1329-dx*fw*.85,lv)
        c=lerp(prof,lerp(back,front,sm(-.25,.25,dy)),sm(.48,.93,abs(dy)))
        c=light(c,1-.68*sm(10.5,12.5,v))
        c=lerp(c,[45,31,28],sm(.81,.56,v)*sm(68,115,c[:,0]))
        c=shade(c,8*line(v-2,.19)-12*line(v-1,.13))
        rate=.26
        c=c*[.96,1.06,1.17]
        c=shade(c,12*line(v-7.8,.11)+11*line(v-8.1,.075)-14*line(v-8.62,.19))
        c=shade(c,-12*line(v-3.1,.10)+14*line(v-3.28,.1))
        c=shade(c,17*line(v-6.74,.42)*line(dx+.45,.23)*sm(0,.8,dy))
    elif t.startswith('sole'):c=C(164+40*u,981+10*v)*.6
    elif t=='keeper':
        c=C(201+10*u,425+14*v)*[.87,.81,.79]
    elif t=='silver':
        # Continue the diagonal streak across the sweep following its local change of tangent.
        c=forelock(x,z)
        c=shade(c,6*cos(13*a-.1*v)*sm(1,3,v))
        base=ringlet(u,v,5)
        c=lerp(c,base,sm(-101,-61,y)*sm(235,190,-x))
        c=light(c,1-.37*sm(-96,-34,y))
        c=lerp(c,[50,23,18],sm(1417,1395,z)*sm(217,143,-x))
        rate=.074;ao=.235
    elif t=='tube':
        q=cos(a-pi+.39)
        g=sm(-.94,1,q)
        brass=lerp([90,39,15],[242,158,52],g)
        brass=shade(brass,91*line(q-.999,.055)+43*line(q-.66,.065)-47*line(q-.35,.13))
        brass=shade(brass,15*sin(14*a)+8*sin(21*a+.3*v))
        hide=C(211+17*sin(a),425+14*(v%1))
        c=brass
        for j,d in [(1.3,.12),(2.1,.07),(2.45,.07),(3.6,.08),(4,.06),(5.7,.045),(6.25,.072),(6.93,.1)]:
            c=shade(c,53*line(v-j+d,d)-63*line(v-j,d*.75))
        barrel=light(hide,.61+.65*g)
        barrel=lerp(barrel,[226,160,77],line(v-5.37,.035)+line(v-4.42,.035))
        c=lerp(c,barrel,sm(4.03,4.13,v)*sm(5.71,5.58,v))
        c=lerp(c,light(hide,1.1),sm(1.17,.92,v))
        hole=sqrt(((u-.5)/.095)**2+((v-.56)/.29)**2)
        c=lerp(c,brass,sm(1.16,.96,hole))
        c=shade(c,-31*line(hole-1.18,.15))
        c=lerp(c,[241,161,72],sm(.40,.89,cos(a*19))*line(v-.13,.038))
        rate=.12
    elif t=='glass':
        d=sqrt((u-.5)**2+(v-.5)**2)
        c=lerp([12,38,51],[204,124,47],sm(.31,.37,d))
        c=lerp(c,[98,185,192],line(u-.37,.065)*line(v-.64,.091))
    elif t=='tab':c=original(550+20*u,75+14*v)
    else:raise Exception(t)
    if t in ('turn','hair'):
        # Carry the same reflected band from the cheek side out to the curl.
        dist=sqrt(((x-187)*.93)**2+((z-1253)*.85)**2)
        w=sm(185,218,x)*sm(12,-39,y)*sm(1341,1298,z)
        d=18*line(dist-57,11)+11*line(dist-48,3)-12*line(dist-35,8)
        d+=6*sin(.68*dist+.05*z)+4*cos(1.25*dist)
        c+=((d+3)*w)[:,None]*[1,.67,.54]
    # Directional illumination and bounced skylight multiplied into base colour.
    d=(-.53*nx-.44*ny+.70*nz)
    c=light(c,(1+rate*(d-.02))*(1-ao*occ))
    c+=sm(.37,.95,nz-.3*nx)[:,None]*[6,5,4]
    return c

def texture(o,quality=90):
    global pic,con,study
    con=load('concept.png');pic=load('portrait.png')
    study=load('portrait-v2.png')
    attr=bake.surface_bake(o,o.data,96)
    rgb=np.zeros((1024,1024,3),'f')
    mask=attr[:,:,7]>.5
    for t,(x0,y0,x1,y1,*q) in boxes.items():
        iy,ix=np.nonzero(mask[y0:y1,x0:x1])
        iy+=y0;ix+=x0
        u=(ix+.5-x0)/(x1-x0)
        v=(y1-iy-.5)/(y1-y0)
        if q:
            lo,hi,ys=q
            u=lo+u*(hi-lo)
            v=np.interp(v*(y1-y0),ys,np.arange(len(ys)))
        x,y,z,nx,ny,nz,ao=attr[iy,ix,:7].T
        c=paint(t,u,v,x*1000,y*1000,z*1000,nx,ny,nz,ao)
        rgb[iy,ix]=clip(c,0,255)
    rgb=bake.expand(rgb,mask.copy(),22)
    rgb[rgb.sum(2)==0]=[100,58,32]
    im=bpy.data.images.new('Maren | Salt air',width=1024,height=1024,alpha=False)
    arr=np.ones((1024,1024,4),'f')
    arr[:,:,:3]=rgb[::-1]/255
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw=os.path.abspath('tmp/colour.jpg');im.file_format='JPEG'
    im.save(quality=quality)
    while os.stat(im.filepath_raw).st_size>258000:
        quality-=1
        assert quality>=84
        im.save(quality=quality)
    print("JPEG quality",quality)
    print('JPEG',os.stat(im.filepath_raw).st_size)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(os.path.abspath('tmp/colour.jpg'),check_existing=False)
    im.pack()
    mat=bpy.data.materials.new('body')
    mat.use_nodes=True;mat.use_backface_culling=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
    tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    tree.nodes.active=tex
    o.data.materials.append(mat)
