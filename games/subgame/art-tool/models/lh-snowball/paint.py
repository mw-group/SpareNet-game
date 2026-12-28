"""The hand-authored colour pass. All gradients, highlights and grain land in sRGB
in the atlas. Each chart is shaded in its own pattern space and in rest space."""
import numpy as np
from numpy import cos,sin,pi,sqrt,maximum as mx,minimum as mn,exp,hypot,clip
T=2*pi
def sat(x):return clip(x,0,1)
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def step(a,b,x):return smooth((x-a)/(b-a))
def blend(A,B,t):
    assert np.ndim(A)!=1 or len(A)==3
    assert np.ndim(B)!=1 or len(B)==3
    c=np.asarray(t)[...,None]
    return np.asarray(A)*(1-c)+np.asarray(B)*c
def plus(c,t,tint=(1,1,1)):
    return c+np.asarray(t)[...,None]*np.array(tint)
def glow(x,s=1):return exp(-((x/s)**2))
def mask(x,r=1,f=.05):return step(r+f*.5,r-f*.5,x)
def line(x,r,f=.008):return mask(abs(x),r,f)
def band(x,a,b,f=.006):return step(a-f*.5,a+f*.5,x)*step(b+f*.5,b-f*.5,x)
def cyc(x):return (x+.5)%1-.5
def norm(x,y,z):return np.array([x,y,z])/mx(1e-9,np.sqrt(x*x+y*y+z*z))
def ink(x,y):
    # multi-scale broken pencil strokes
    return (sin(x*1.32+y*1.6+cos(y*2.55))+sin(x*2.3+y*1.7+cos(.34*x+2*y))*.55+sin(x*.37-y*.45+sin(x*.32))*.57)
def flake(x,y,width=1):
    # 6 branches with forks
    th=np.arctan2(x,y); rad=hypot(x,y)
    a=(th+pi/6)%(pi/3)-pi/6
    u,v=abs(sin(a)*rad),cos(a)*rad
    def seg(x1,y1,x2,y2):
        t=sat(((u-x1)*(x2-x1)+(v-y1)*(y2-y1))/((x2-x1)**2+(y2-y1)**2))
        return hypot(u-(x1+t*(x2-x1)),v-(y1+t*(y2-y1)))
    d=mn(mn(seg(0,0,0,1)-.055*width,seg(0,.53,.225,.76)-.053*width),
         mn(seg(0,.285,.145,.225)-.045*width,hypot(u,v-.955)-.09*width))
    return d
def snow(c,x,y,z,strength=1):
    grain=ink((x+y*.35)*114,z*150+y*110)*1.9+ink(y*52-x*40,z*58)*1.65
    c=plus(c,grain*strength)
    a=x*11+y*9;b=z*12+y*3
    w=sin(np.floor(a)*18.3+np.floor(b)*12.61)
    d=hypot(cyc(a-.21*w),cyc(b+.26*w))
    c=plus(c,(27*mask(d,.047,.027)-12*glow(d-.068,.03))*(w>.57)*strength)
    return c
def coal(c,x,y,sz,eye=False):
    # Glazed rounded coal with an off-axis warm catchlight
    X=x/sz; Y=y/sz
    if eye:X*=1.2
    else:
        X=X+.05*sin(Y*3)
        Y=Y+.04*cos(X*4)
    r=hypot(X,Y)
    c=blend(c,[92,68,101],.36*glow(hypot(X-.05,Y+.16),1.22))
    c=blend(c,[144,113,133],.44*mask(hypot(X,Y-.01),1.06,.24))
    c=plus(c,29*glow(hypot(X-.08,Y+.145)-1.07,.105))
    gem=blend([24,19,38],[78,67,75],step(.16,.93,Y))
    gem=blend(gem,[93,106,146],.76*glow(hypot(X-.16,(Y+.66)*1.65),.53))
    gem=plus(gem,36*glow(r-.82,.064)*sat(Y*.6-X*.65))
    gem=blend(gem,[29,21,38],.85*step(.8,1.,r))
    if eye:
        gem=blend(gem,[12,13,27],mask(hypot(X+.04,Y-.075),.57,.11)*.88)
        gem=blend(gem,[255,248,218],mask(hypot(X+.245,Y-.379),.234,.057))
        gem=blend(gem,[233,246,255],mask(hypot(X-.271,Y-.19),.088,.066))
        gem=plus(gem,34*glow(hypot(X+.21,Y-.5),.33))
    else:
        gem=plus(gem,110*glow(hypot((X+.26)*.77,Y-.412),.205))
    return blend(c,gem,mask(r,.99,.077 if eye else .132))
def face(u,v,x,y,z):
    a=(u-.5)*T
    # blue sky rim, lilac shadows, buttery reflected snow, and a shadow from the brim
    h=z+.18*x+.062*y
    sky=step(.6,.95,z)
    light=sat(.46+.39*sky-.28*x-.33*y-.38*step(1,1.23,h))
    c=blend([147,159,210],[255,252,245],light)
    c=plus(c,(9+8*sky)*sin(2*a)**2,(.35,.84,1.3))
    c=blend(c,[249,231,234],.35*glow(z-.7,.08))
    c=blend(c,[129,111,155],.53*step(.712,.608,z))
    c=blend(c,[112,116,163],(.49+.38*step(1.12,1.23,h))*step(1.023,1.185,h))
    c=plus(c,20*glow(h-1.235,.044))
    c=plus(c,18*glow(z-.909,.181)*step(.0,.43,y),[.86,.95,1.01])
    c=snow(c,x,y,z)
    # sparsely grouped ice crystals
    for xx,zz,ss in [(-.34,.891,1),(.371,.781,.84),(.15,.994,.73),(-.269,.735,.74)]:
        for dx,dz,r in [(0,0,.013),(.019,.027,.006),(.046,.008,.008),(-.055,-.03,.005)]:
            R=hypot(x-xx-dx,z-zz-dz)/ss
            c=plus(c,step(.24,.35,y)*(30*mask(R,r,.005)-18*glow(R-r,.005)))
    # Blue shading under arm sockets
    c=blend(c,[105,77,102],.81*glow(hypot(y+.006,z-.726),.079)*step(.397,.545,abs(x)))
    # Expression
    front=y<-.19
    X=x[front]; Z=z[front]; A=abs(X); side=np.sign(X)
    p=c[front]
    # warm blush with a dry-brush edge
    rr=hypot((A-.317)/.125,(Z-.868-.14*(A-.312))/.103)
    k=ink(X*129,Z*177)
    p=blend(p,[255,115,128],.72*glow(rr*.88)*(1+.069*k))
    p=blend(p,[255,171,163],.37*glow(rr,1.56))
    for dx,dz,r in [(.276,.884,.0085),(.312,.897,.011),(.341,.877,.007),(.294,.86,.006),(.364,.891,.005)]:
        p=blend(p,[200,64,55],mask(hypot(A-dx,Z-dz-.005*side),r,.005)*.8)
        p=plus(p,27*glow(hypot(A-dx,Z-dz-.005*side-r),r))
    # blush on the lower side of the carrot, reflected orange light
    p=blend(p,[182,93,81],.44*glow(hypot(X,Z-.852),.126))
    p=blend(p,[116,78,108],.44*glow(hypot(X-.016,Z-.824),.098))
    for sign in [-1,1]:
        xc=X-sign*.182
        zc=Z-1.007+.014*sign
        p=coal(p,xc-.12*sign*zc,zc,.081,True)
        # expressive tapered brows
        b=xc*sign/.078
        j=zc-.137+.029*b+.021*b*b
        r=.0165*sqrt(sat(1-b*b))+.0017
        p=blend(p,[74,54,70],.32*glow((j+.008),r*1.48)*mask(abs(b),1,.06))
        p=blend(p,[47,32,44],mask(abs(j),r,.004)*mask(abs(b),1,.045))
        p=plus(p,41*glow(j-.007,.004)*mask(abs(b),.8,.25),[1,.79,.66])
    # smile
    for i in range(-4,5):
        q=i/4
        p=coal(p,X-.259*q,Z-(.705+.094*q*q+.005*q),.034-.013*q*q)
    d=hypot((A-.267-.24*(Z-.805))/.014,(Z-.806+1.7*(A-.267))/.019)
    p=blend(p,[76,52,68],.75*mask(d,1,.365))
    c[front]=blend(c[front],p,step(-.19,-.332,y[front]))
    return c
def carrot(u,v,x,y,z):
    a=T*u
    t=v+.016*sin(a+.1)+.008*sin(a*3+v*19)
    lit=sat(.56-.43*cos(a)-.19*sin(a)+.083*v)
    c=blend([150,42,20],[255,145,28],lit)
    c=plus(c,43*glow(cyc(u-.556),.132),[.95,1,.55])
    c=plus(c,16*glow(cyc(u-.19),.07),[1,.44,.65])
    c=plus(c,ink(u*87,v*19)*4)
    for i,at in enumerate([.095,.185,.293,.361,.486,.588,.727,.843]):
        q=t-at+.01*cos(a+12*i)
        s=.41+.57*(.5+.5*cos(a*2+1.74*i))
        c=plus(c,s*(23*glow(q+.021,.021)-42*glow(q,.012)-17*glow(q-.017,.031)),[.9,1,.56])
    c=blend(c,[99,42,42],.42*step(.115,.0,v))
    c=plus(c,26*glow(v-.132,.037)*glow(cyc(u-.615),.096))
    return c
def felt(u,v,x,y,z):
    a=T*(u-.5)
    # Indigo wool with broad lobes of sky light
    edge=glow(v-.21,.036)
    dome=step(.47,.813,v)
    key=(.5+.5*cos(a+.825))**2
    rim=(.5+.5*cos(a-2.62))**3
    L=.097+.35*dome+.33*key+.16*rim+.08*sin(3*a+v*4)
    L=(.085+.11*key)*step(.581,.305,v)+L*step(.305,.581,v)+edge*(.3+.51*key+.31*rim)
    c=blend([14,16,39],[72,83,130],L)
    c=plus(c,glow(cyc(u-.335),.119)*glow(v-.713,.127)*28,[.93,.9,.84])
    c=plus(c,21*glow(v-.199,.007)+12*glow(v-.246,.015)+11*glow(v-.149,.01))
    c=plus(c,-9*glow(v-.291,.024)-12*glow(v-.491,.021))
    c=plus(c,ink(273*u,123*v)*3.7+ink(111*u,73*v)*2.3,[.78,.88,1.03])
    # deep linen underside and leather sweatband inside the bowler
    c=blend(c,[19,16,36],.96*step(.088,.049,v))
    c=blend(c,[83,32,44],band(v,.049,.066,.005))
    c=plus(c,32*glow(v-.065,.003)+15*glow(v-.082,.006),[1,.8,.68])
    c=plus(c,18*glow(v-.219,.019)*glow(cyc(u-.11),.095),[.62,.81,1.18])
    # red ribbon and piping
    red=blend([116,15,34],[245,56,38],sat(.22+.71*key+.37*rim+.28*sin(2*a+1)))
    red=plus(red,ink(256*u,82*v)*3.2+2*sin(1009*v))
    red=plus(red,-19*glow(v-.353,.017)+18*glow(v-.459,.014))
    e=abs(v-.412)
    red=plus(red,21*glow(e-.057,.0045)-34*glow(e-.065,.004))
    stitch=hypot(mx(abs(cyc(u*53))-.277,0)*.054,e-.039)
    red=blend(red,[91,30,22],mask(stitch,.008,.005)*.73)
    red=blend(red,[255,197,99],mask(stitch,.005,.003))
    red=plus(red,40*glow(e-.042,.0025)*mask(stitch,.004,.004))
    c=blend(c,red,mask(e,.065,.005))
    # Gold embroidered snowflake
    for t in [.377]:
        X=(u-t)*27.8;Y=(v-.429)*12.1
        d=flake(X,Y,1.3)
        c=blend(c,[42,20,43],.64*mask(flake(X-.025,Y+.067,1.85),.016,.066))
        gold=blend([220,111,23],[255,246,152],sat(.54+.33*Y+.38*cos(Y*28+X*16)))
        c=blend(c,gold,mask(d,0,.039))
        c=blend(c,[252,204,75],mask(hypot(X,Y),.197,.03))
        c=blend(c,[255,255,222],mask(hypot(X+.04,Y-.064),.099,.03))
    # broad streak of cool reflected light on the felt
    c=plus(c,10*glow(cyc(u-.60),.116)*glow(v-.71,.14),[.6,.8,1.26])
    # melting cap. continuous cut line with alternating long drops and small scallops
    edge=.812+.012*sin(6*a)+.014*sin(9*a+1.9)
    for at,depth,w in [(-2.83,.066,.024),(-2.11,.036,.018),(-1.41,.082,.029),(-.78,.049,.023),(.28,.119,.034),(.96,.047,.029),(1.73,.077,.03),(2.43,.121,.032),(3.13,.041,.018)]:
        edge-=depth*glow(cyc(u-.5-at/T),w)
    d=v-edge
    c=blend(c,[9,11,34],.72*glow(d+.013,.024))
    ice=blend([130,151,204],[255,251,243],sat(.02+.78*step(-.01,.062,d)+.25*key+.27*step(.812,.95,v)))
    ice=plus(ice,25*glow(d-.019,.009))
    ice=snow(ice,x,y,z,.85)
    c=blend(c,ice,step(-.003,.002,d))
    return c
def knit(X,Y):
    # v-shaped stitches. Each yarn loop has a shaded underside and a glossy raised crest
    y=Y+.036*sin(T*(X+Y*.135))+.021*sin(Y*4+X*3)
    x=X+.04*sin(y*2)+.032*sin(y*4.26+X*1.54)
    q=abs(cyc(x))
    r=cyc(y-q*1.32)
    yarn=1.-mx(0,abs(r)*2-.14)**2
    val=12*yarn-8-18*glow(r+.41,.117)+9*glow(r-.14,.16)
    val+=9*glow(q-.24,.135)-15*glow(q-.5,.057)-8*glow(q,.059)
    val+=3.5*cos(x*25+y*5)+2.5*sin(y*37+x*2)
    return val
def wool(red,light,n):
    c=blend([114,15,44],[255,69,44],sat(light))
    c=blend(c,blend([164,80,63],[255,234,192],sat(.1+light*.96)),1-red)
    return plus(c,n,[1,.82,.71])
def wrap(u,v,x,y,z):
    a=(u+.25)*T
    f=9*u+.22*(v-.48)+.044*sin(2*a+v*4)+.01*sin(v*19+a*6)
    red=step(-.09,.09,cos(T*f)+.13)
    l=.24+.67*sin(pi*sat((v-.218)*1.34))-.145*sin(a+.38)+.043*sin(a*4+v*3)
    l-=.3*glow(v-.965,.085)+.31*glow(v-.204,.13)
    l+=.06*sin(12*a+v*3)+.07*glow(v-.638,.069)
    l-=.27*glow(hypot(x-.212,y-.518),.112)
    c=wool(red,l,knit(10*f,v*13.3)*.92+ink(198*u,v*87)*2.31)
    c=plus(c,12*glow(cos(T*f)+.32,.241))
    c=plus(c,-23*glow(v-.834,.109)-24*glow(v-.316,.075))
    return plus(c,-26*glow(cos(T*f)+.13,.166))
def tail(u,v,x,y,z):
    # woven diamond border on both sides of the scarf end
    a=T*u
    w=sin(a); light=.57-.36*cos(a)+.13*sin(v*15+1.)
    light-=.29*glow(v,.16)
    t=v+.008*sin(4*a)
    stripe=mx(band(t,.117,.198),band(t,.806,.861))
    # woven tapestry diamonds and four satellite dots
    X=abs(cyc((t-.328)*3.75))*2
    Y=abs(w)*1.38
    ring=line(Y+X-.745,.103,.045)
    diamond=mask(Y+X,.213,.05)
    dot=mask(Y+(1-X)*1.12,.176,.05)
    motif=mx(mn(1,ring+diamond+dot),line(abs(w)-.81,.045,.04))*band(t,.207,.796)
    cream=mx(mx(stripe,motif),step(.889,.903,t))
    threads=knit(u*23,v*28)
    c=wool(1-cream,light,threads*.86+2*ink(81*u,v*122))
    c=plus(c,-26*glow(abs(w)-.94,.061))
    c=plus(c,-39*glow(t-.887,.013)+18*glow(t-.91,.013))
    c=plus(c,step(.88,.92,t)*(21*cos(5*pi*w-5*v)-24*glow(cyc(w*2.5+.5-.71*v),.111)))
    c=blend(c,[241,189,141],step(.968,.991,v)*.9)
    c=plus(c,13*glow(t-.964,.009)-10*glow(t-.988,.011))
    return c
def glove(u,v,x,y,z,thumb):
    a=T*u
    n=knit(16*u,v*17)*.75+ink(122*u,v*61)*2.3
    light=.51-.21*cos(a)+.09*sin(2*a)+.22*step(.39,.8,v)-.31*glow(v-.32,.106)
    if thumb:
        return wool(1,.54+.26*cos(a)+.2*v-.21*glow(v,.234),knit(12*u,v*12)*.94+2*ink(43*u,27*v))
    X=cyc(u*2-.5)*3.33
    Y=(v-.659)*5.22
    d=flake(X,Y,1.32)
    fl=mask(d,.003,.057)*band(v,.392,.91)
    c=wool(1-fl,light,n)
    c=plus(c,-27*glow(d-.047,.046)*band(v,.415,.9))
    c=plus(c,27*glow(abs(cos(a))-.79,.09)*band(v,.377,.87))
    c=plus(c,-32*glow(cyc(u-.50),.153)*glow(v-.56,.174))
    # fleecy cuff
    h=v+.009*sin(9*a+.42)+.006*sin(13*a)
    c=plus(c,-55*glow(h-.304,.038))
    tufts=cos(a*12+sin(v*54))+sin(a*8+v*63)+.6*cos(a*17-v*72)
    cuff=wool(0,.56+.3*cos((v-.176)*15)-.12*cos(a),tufts*8+ink(u*91,v*110)*6)
    cuff=plus(cuff,24*glow(v-.265,.018))
    return blend(c,cuff,step(.32,.293,h))
def branch(u,v,x,y,z):
    a=u*T
    s=a+sin(v*8+4*a)*.11+.09*sin(v*22+a)
    L=.46-.33*cos(a)-.09*sin(a*2)+.19*glow(cyc(u-.44),.09)
    c=blend([62,26,31],[201,122,53],L)
    c=plus(c,6*cos(s*11)+8*sin(s*7+v*3)+11*sin(4*s-3*v)+3*ink(76*u,29*v))
    c=plus(c,-24*glow(v-.976,.128)-33*glow(v-.092,.09))
    c=plus(c,(14*glow(v-.625,.085)-14*glow(v-.59,.027))*glow(cyc(u-.5),.21))
    return c
def grain(x,y):
    k=x+.044*cos(1.7*y+5*x)+.03*sin(3*y-8*x)+.02*sin(y+4*x)
    return 6*cos(k*46)+3*sin(k*103+y)+4*sin(k*19+y*3)-16*glow(cyc(k*3+.21*y),.048)
def brass(t):
    c=blend([147,68,21],[255,190,66],sat(.36+.6*cos(t*T)))
    c=plus(c,86*glow(cyc(t-.09),.064)+33*glow(cyc(t-.33),.048),[.89,1,1.4])
    return c
def deck(u,v,x,y,z):
    # plank grain on a single solid laminated top
    top=step(.28,.376,z)
    rad=hypot(x,y)
    L=.26+.68*top-.078*x-.15*step(.61,.34,rad)
    L-=.32*glow(rad,.478)+.105*glow(z-.331,.009)
    c=blend([86,29,17],[255,175,65],L)
    div=abs(x)-.163
    g=1.2*grain(7*x,2*y)+ink(x*148,25*y)*3
    c=plus(c,g)
    c=plus(c,22*glow(abs(y-.03)-.768,.016)+21*glow(abs(x)-.467,.009))
    c=plus(c,23*glow(abs(div)-.019,.009)-55*glow(div,.013))
    c=blend(c,[75,31,26],line(div,.007,.008))
    c=plus(c,-34*glow(z-.31,.009))
    c=plus(c,17*glow(z-.358,.006))
    c=plus(c,10*glow(abs(div)-.082,.059))
    c=plus(c,step(.451,.486,abs(x))*(-16*glow(z-.342,.004)+18*glow(z-.351,.005)))
    for r in [.0,.33]:
        d=hypot(abs(x)-r,abs(y-.03)-.697)
        c=blend(c,[112,53,20],mask(d,.027,.008)*top)
        c=blend(c,brass(y*11),mask(d,.019,.008)*top)
    return c
def runner(u,v,x,y,z):
    # v is measured along arc length of scroll
    d=abs(cyc(u-.406))
    t=abs(cyc(2*u+.186))
    high=step(.5,.59,u)*step(.78,.72,u)
    edge=glow(t-.205,.06)
    f=.42+.14*sin(2*T*v+.4)+.29*high+.13*edge+.14*(u<.5)
    f+=.21*step(.2,.4,z)-.16*glow(z,.035)
    c=blend([90,20,38],[242,61,30],f)
    c=plus(c,grain(1.8*u,6*v)+ink(u*127,v*19)*2.1)
    c=plus(c,34*edge+32*glow(t-.276,.022)-26*glow(t-.34,.041))
    # high-polish brass line w/ curled termination
    stripe=line(t-.084,.031,.022)*band(v,.045,.932)
    stripe=mx(stripe,mask(hypot(t*1.35,(v-.04)*6.8),.124,.037))
    c=blend(c,brass(2.25*v+u*1.35),stripe)
    c=plus(c,32*glow(t-.18,.03)*glow(v-.58,.26))
    # white hand-painted spear tip at the bend 
    X=(u-.157)*10;Y=(v-.807)*24
    decal=mx(mask(abs(X)*3+abs(Y)*1.54,.86,.065),line(abs(X)-.49+Y**2,.086,.044)*band(Y,-.4,.5,.12))
    decal=mx(decal,mask(abs(X)*3.3+abs(Y+1)*2.3,.53,.128))
    decal=mx(decal,mask(abs(X)*3.3+abs(Y-1)*2.3,.53,.128))
    c=blend(c,[255,214,126],decal)
    c=plus(c,-28*glow(v-.86,.029)*glow(u-.41,.11))
    # echo gold trim on rear of skis
    c=blend(c,[251,163,48],.86*line(t-.2,.03,.04)*step(.057,.0,v))
    c=plus(c,glow(v-.023,.026)*(22*glow(t-.302,.08)-21*glow(t-.105,.049)))
    c=blend(c,[144,28,35],.96*step(.022,.004,v))
    return c
def fittings(u,v,x,y,z,key):
    if key=='bar':
        return plus(brass(u-.28),-49*glow(abs(x)-.321,.021)+21*glow(abs(x)-.294,.011))
    if key.startswith('finial'):
        c=plus(brass(u+.29),34*glow(v-.49,.09)-33*glow(v-.24,.069))
        return blend(c,[255,221,120],step(.61,.95,v))
    l=.59-.14*abs(sin(4*T*u))-.28*glow(v-1,.165)-.2*glow(v,.12)
    c=blend([86,18,31],[238,57,38],l)
    c=plus(c,grain(2*u,v)*.9)
    c=blend(c,brass(v*.72),line(abs(cyc(u*4))-.137,.045,.035))
    d=hypot(cyc(u*4+.5)*.69,v-.24)
    c=blend(c,[68,25,28],mask(d,.121,.03))
    c=blend(c,brass(v*3+.232),mask(d,.097,.023))
    return c
def paint(k,u,v,P):
    if k.startswith(("ski","bark")) or k=="bar":u,v=1-v,u
    a=(u,v,*P.T)
    if k.startswith('mitten') or k.startswith('thumb'):return glove(*a,k.startswith('thumb'))
    if k.startswith('bark'):return branch(*a)
    if k.startswith('ski'):return runner(*a)
    if k.startswith('endgrain'):return plus(deck(*a),16*glow(v-.79,.18)-12*glow(v-.25,.12))
    if k in ('face','carrot','felt','wrap','tail','deck'):return globals()[k](*a)
    return fittings(*a,k)

def bake(models):
    atlas=np.zeros((1024,1024,3),dtype=np.float32)
    rng=np.random.default_rng(2112)
    for model in models:
        for k,(x,y,W,H) in model.chart.items():
            w,h=W-10,H-10
            X,Y=np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
            P=np.zeros((h,w,3))
            good=np.zeros((h,w),bool)
            for key,f in model.faces:
                if k!=key:continue
                ind,st=zip(*f)
                xy=np.array(st)
                i,j=(xy.min(0)*[w,h]).astype(int)
                n,m=np.ceil(xy.max(0)*[w,h]).astype(int)
                A=np.stack((X[j:m,i:n]-xy[0,0],Y[j:m,i:n]-xy[0,1]),-1)
                B=A@np.linalg.inv(xy[1:]-xy[0])
                inner=(B.min(-1)>-1e-7)&(B.sum(-1)<1.0000001)
                good[j:m,i:n]|=inner
                tri=model.xyz[list(ind)]
                P[j:m,i:n][inner]=tri[0]+B[inner]@(tri[1:]-tri[0])
            rgb=np.zeros((h,w,3))
            rgb[good]=paint(k,X[good],Y[good],P[good])
            rgb[good]+=rng.standard_normal((good.sum(),1))*1.83
            # extend into cutouts, tips and 5px gutters
            for it in range(32):
                if good.all():break
                for axis in [0,1]:
                    for shift in [-1,1]:
                        add=np.roll(good,shift,axis)&~good
                        if axis==0:add[0 if shift==1 else -1,:]=False
                        rgb[add]=np.roll(rgb,shift,axis)[add]
                        good|=add
            atlas[y:y+H,x:x+W]=np.pad(rgb,((5,5),(5,5),(0,0)),mode='edge')
    return clip(atlas,0,255).astype(np.uint8)
