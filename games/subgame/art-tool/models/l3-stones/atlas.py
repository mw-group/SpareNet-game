"""Surface swatches and UV trim coordinates. Coordinates use atlas pixels, top down."""
import numpy as np
from numpy import sin,cos,pi,exp,sqrt
tau=2*pi
def grid(w,h):
    y,x=np.mgrid[:h,:w].astype('f')
    return (x+.5)/w,(y+.5)/h
def msk(f): return np.clip(f,0,1)
def mix(a,b,t): return a+(np.array(b)-a)*msk(t)[...,None]
def bell(x,c,w): return exp(-((x-c)/w)**2)
def pal(t,stops):
    return np.stack([np.interp(t,*[np.array(r) for r in (list(stops.keys()),ch)]) for ch in zip(*stops.values())],-1)
def sample(tex,x,y):
    h,w=tex.shape[:2]
    X=np.clip(x*w-.5,0,w-1.001);Y=np.clip(y*h-.5,0,h-1.001)
    i=X.astype(int);j=Y.astype(int)
    return mix(mix(tex[j,i],tex[j,i+1],X-i),mix(tex[j+1,i],tex[j+1,i+1],X-i),Y-j)
def filtermap(tex,x,y):
    # Antialiased texture sampling with a grid footprint
    dy,dx=np.gradient(x);ey,ex=np.gradient(y)
    return sum(sample(tex,x+dx*i+dy*j,y+ex*i+ey*j) for i in (-.34,0,.34) for j in (-.34,0,.34))/9
def noise(x,y,seed):
    r=np.random.default_rng(seed).standard_normal((128,128)).astype('f')
    return sample(r[...,None],(x%126+.5)/128,(y%126+.5)/128)[...,0]
def stone(rock):
    x,y=grid(778,584)
    # UV side wrap, with a long shaded scoop under the head and light bouncing off the sand.
    u=x+.016*sin(2*tau*x)*sin(y*8)
    v=y+.026*sin(tau*x+.9)*sin(y*pi)+.009*sin(tau*x*3+1.2)*sin(y*pi)
    c=filtermap(rock,u,v)
    c=mix(c,filtermap(rock,1-u,v),.5*msk(1-np.minimum(x,1-x)*13)**2)
    a=.5-.5*cos(tau*x+.3)
    b=bell(y,.293+.054*sin(tau*x-1),.105)
    occl=(.10+.23*a)*b+.145*(1-a)+.16*bell(y,.75,.12)+.14*y**3
    c=mix(c,[87,43,61],occl)
    c=mix(c,[86,53,59],.24*bell(v,.246,.054))
    c=mix(c,[32,68,63],.24*msk((y-.8)*8))
    return c
def crown(rock):
    x,y=grid(380,408)
    a=x-.5;b=y-.5;r=np.hypot(a,b)
    q=noise(x*6,y*6,14)*.017
    s=filtermap(rock,.06+.86*x,.345+.29*y+.046*sin(6*x+2*y))
    c=mix(s,[255,213,139],.42)
    c+=(10*sin(6*x-3*y)+noise(x*8,y*7,10)*4-10*r)[...,None]
    # Salt freckles caught in the shallow pans
    for u,v,R in [(.34,.59,.032),(.39,.58,.017),(.33,.55,.012),(.7,.26,.013),(.73,.22,.021)]:
        d=np.hypot(x-u+.06*q,(y-v)*1.2)-R
        c=mix(c,[255,237,168],bell(d,0,.005)*.72)
        c=mix(c,[174,92,43],msk(-d*270)*(.5-.33*(y-v)/R))
    return c
def blocks(src):
    x,y=grid(612,296)
    # The horizontal course boundaries register to whole pixels
    c=filtermap(src,x*5/6,np.interp(y,[0,.25,.5,.75,1],[.001,.252,.502,.746,.999]))
    shade=msk((y-.25)*7)*.10+.10*msk((y-.52)*4)
    c=mix(c,[73,39,59],shade)
    c=mix(c,[31,78,71],.22*msk((y-.57)*4))
    return c
def wood(src):
    v,u=grid(137,327)
    c=filtermap(src,u,v)
    c=mix(c,filtermap(src,u,1-v),msk(1-12*np.minimum(v,1-v))*.5)
    c=(c-[161,140,132])*[1.22,1.24,1.28]+[166,148,134]
    c=mix(c,[64,48,56],(.46*(.5+.5*cos(tau*v))**1.5+.10*bell(u,.6,.07)))
    return c
def endgrain():
    x,y=grid(48,48)
    d=np.hypot(x-.51,(y-.44)*1.05)+.017*sin(13*x+10*y)
    return pal(d,{0:(67,42,48),.07:(154,115,100),.12:(228,205,174),.16:(127,96,86),.2:(196,161,141),.29:(229,200,158),.32:(130,91,85),.36:(192,153,130),.4:(243,227,192),.49:(143,116,104)})+noise(16*x,y*16,50)[...,None]*6
def grass():
    u,v=grid(62,96)
    c=pal(v,{0:(255,234,118),.22:(226,198,57),.48:(168,166,41),.76:(98,121,44),1:(60,63,39)})
    return c+(sin(26*u+3*v)*20+sin(51*u+9*v)*12+16*noise(16*u+v,4*v,7))[...,None]
def scallop(gold):
    u,v=grid(78,96)
    # V runs from the rim to the hinge. Curved growth rings on fan ribs
    a=u+.01*sin(6*v+4*u)+.002*noise(u*9,v*6,1)
    t=v+.06*cos(pi*2*(u-.5))*(1-v)
    if gold:
        p=9*a*tau
    else:
        dx=(u-.5)*1.86
        dy=(1-v)
        angle=np.arctan2(dx,np.maximum(dy,.08))
        radius=np.hypot(dx,dy)
        p=(angle+.012*sin(radius*6+angle*2))*25.2+1.19
        t=1-radius+.015*sin(23*angle)
    h=(sin(p)*.5+.5)
    c=pal(t,({0:(255,229,170),.1:(232,135,58),.24:(255,225,164),.6:(232,159,86),1:(115,56,54)} if gold else {0:(255,245,210),.09:(224,86,69),.19:(255,141,93),.28:(255,209,154),.52:(246,127,104),.76:(221,85,80),1:(135,52,68)}))
    c=mix(c,[97,38,65],.44*h**2)
    c=mix(c,[255,245,208],.55*(1-h)**4)
    c+=(2.4*sin(128*t+h)+4*noise(u*17,v*21,2))[...,None]
    return c
def shell():
    # Body whorl, painted lip and descending nacre well in one continuous strip
    u,v=grid(216,242)
    a=tau*v
    light=.5+.5*cos(a-.4)
    w=u+.018*sin(a*3+7*u)*sin(u*pi)+noise(6*u,18*v,8)*.003
    f=cos(6*a+1.4*sin(w*23))
    h=sin(2*a+2*sin(11*w))*.38+.4*sin(7*a-10*w)
    t=w+.01*h
    c=pal(t,{0:(91,42,55),.065:(198,74,48),.1:(255,177,90),.18:(253,219,160),.22:(227,106,54),.26:(255,190,109),.38:(255,230,172),.42:(248,183,109),.51:(210,75,48),.55:(247,158,95),.62:(255,238,188),.68:(255,208,156),.72:(243,136,88),.745:(255,200,147),.78:(255,249,210),.80:(255,226,179),.84:(242,154,146),.88:(246,185,201),.92:(158,223,233),.96:(95,135,182),1:(48,35,77)})
    c=mix(c,[134,49,57],msk(3*(f-.68))*msk((.72-t)*22)*(.17+.36*bell(t,.36,.16)))
    c+=(5*sin(89*a+17*w+sin(5*a))+noise(19*w,v*36,6)*5)[...,None]
    c=mix(c,[93,42,62],msk(.56*(1-light)**1.7*msk((.8-t)*20)+.3*bell(t,.02,.07)))
    c=mix(c,[255,252,227],.4*bell(t,.34,.065)*bell(light,.92,.12)+.7*bell(t,.9,.009)*msk(2*sin(4*a)))
    # Carry the colour of the whorl right across the trumpet flare.
    # Parameterise the cut in the whorl by its 12 edges, the same way as the lip.
    perim=[(.607,9),(.607,10),(.607,11),(.607,12),(.514,12),(.337,12),(.117,12),(.117,11),(.117,10),(.117,9),(.337,9),(.514,9),(.607,9)]
    p,q=(np.interp((v*242-1)/20,np.arange(13),a) for a in zip(*perim))
    k=sample(c,(1+p*214)/216,(1+((q-1)/12)*240)/242)
    aurora=sin(2*a+.4)+.35*sin(6*a+.7)
    r=u+(.007*aurora+.003*sin(2*tau*u+11*a))*msk((1-u)*11)
    mouth=pal(r,{.656:(230,130,84),.718:(232,119,64),.76:(245,159,91),.796:(255,234,183),.825:(255,248,219),.852:(255,186,135),.875:(247,135,140),.896:(235,169,183),.916:(173,215,226),.934:(95,177,195),.959:(87,90,149),.982:(50,39,92),1:(42,30,64)})
    shine=bell(r,.904,.007)*msk(1.5*cos(a*3+.54))
    mouth=mix(mouth,[255,248,214],shine*.63+bell(r,.825,.023)*msk(sin(a))*.8)
    mouth=mix(mouth,[84,35,72],.32*msk(.5-.5*sin(a))**2*msk((1-u)*13))
    k=mix(k,mouth,msk((u-.649)*11)**.84)
    return np.where((u>.63)[...,None],k,c)
def spire():
    u,v=grid(84,84)
    x=(u-.50)*2.13;y=(v-.5)*2.13
    r=np.hypot(x,y)
    a=np.arctan2(y,x)
    # terminal coil, deep rust shadow curling around a raised cream edge
    arc=(1.82*r+a/tau+.24+.025*sin(a*3+r*5))%1
    c=pal(arc,{0:(137,52,45),.093:(255,182,108),.19:(255,231,167),.46:(255,181,101),.64:(237,112,61),.78:(195,74,40),.95:(124,47,47),1:(137,52,45)})
    c=mix(c,[253,209,157],msk((r-.76)/.21))
    c=mix(c,[107,52,62],.53*msk(.5-.5*cos(a-.4))**1.7*r)
    return c+noise(x*14,y*14,8)[...,None]*5
def paint(load,drift):
    atlas=np.zeros((1024,1024,3),dtype='f')
    def put(x,y,a):
        h,w=a.shape[:2];p=6
        atlas[y-p:y+h+p,x-p:x+w+p]=np.pad(a,((p,p),(p,p),(0,0)),mode='edge')
    rock=load('paint/rock.png')
    put(8,8,stone(rock));put(636,608,crown(rock))
    put(932,932,spire())
    put(8,608,blocks(load('paint/blocks.png')))
    grain=load('paint/grain.png')
    bole=wood(grain)
    # Each branch patch starts at the exact trunk colour where it breaks away.
    by,bx=np.mgrid[:327,:137]
    for u,v in ((54,60),(81,191)):
        d=np.hypot(bx-u,by-v)
        bole=mix(bole,[81,57,61],.32*bell(d,21,11))
    put(800,8,bole)
    for j,r in enumerate(drift.collars):
        s,t=grid(67,161 if j else 138)
        v=(t if j else t*.85)
        x,y=[np.interp(s*6,np.arange(7),a) for a in zip(*r)]
        knot=sample(bole,(x-800)/137,(y-8)/327)
        sprig=filtermap(grain,.06+v*.88,.06+.87*s+.057*sin(v*8+j))
        sprig=mix(sprig,[67,47,57],.19*(1+cos(tau*s+.8))+.12*(1-t))
        sprig=mix(sprig,[255,237,208],.28*msk((t-.74)*4))
        put(949,174 if j else 8,mix(knot,sprig,msk(v*3.35)**1.6))
    put(800,350,shell())
    put(8,920,scallop(False));put(100,920,scallop(True))
    put(192,920,grass());put(268,920,endgrain())
    return atlas
