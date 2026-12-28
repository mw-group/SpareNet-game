# All colours painted in display space. Repeated stitches, incised strokes, wood and flecking.
S=np.sin; C=np.cos; atan=np.arctan2
def bump(x):return np.exp(-x*x)
def frac(x):return x-np.floor(x)
def ping(x):return abs(frac(x)-.5)*2
def dots(x,y):return frac(52.982*frac(.06711*x+.005837*y))
def hash2(x,y):return frac(S(127.1*x+311.7*y+31.)*4375.2)
def noise(x,y):
    a=np.floor(x);b=np.floor(y)
    u=smooth(0,1,x-a);v=smooth(0,1,y-b)
    return ((hash2(a,b)*(1-u)+hash2(a+1,b)*u)*(1-v)+(hash2(a,b+1)*(1-u)+hash2(a+1,b+1)*u)*v)*2-1
def gl(x,y):return np.sqrt(x*x+y*y+1e-9)
def desat(a):return np.mean(a,axis=-1)
def gold(x):
    return mix(mix([121,48,25],[245,140,30],sat(2*x)),[255,247,151],sat(2*x-1))
def add(col,v,tone=(1,1,1)):return col+V(v)*tone
def stroke(c,d,w,weight=1.):
    # carved gold inlay, warm dark bevel then a bright lip
    c=add(c,-64*bump(d/(w*1.52))*weight)
    return mix(c,gold(.53-.36*S(d*2/w)+.12*sun),smooth(w*1.12,w*.67,abs(d))*weight)
def flake(x,y):
    a=atan(y,x)
    r=gl(x,y)
    theta=(a+pi/8)%(pi/4)-pi/8
    u=r*C(theta);v=abs(r*S(theta))
    pet=abs(u-.534)*2.34+v*6.19
    pet=np.minimum(pet,abs(u-.091)*6+v*8)
    return smooth(1.06,.91,pet)
def petal(x,y,a,b):
    return smooth(1.09,.91,abs(x/a)+abs(y/b))
def paw(x,y):
    # padded central palm, four separately turned toes
    m=gl(x/.589,(y+.273-.139*C(5*x))/.365)
    for a,b,rx,ry,r in [(.227,.523,.211,.265,-.29),(.611,.253,.177,.235,-.533)]:
        dx=abs(x)-a;dy=y-b
        m=np.minimum(m,gl((dx*C(r)+dy*S(r))/rx,(dy*C(r)-dx*S(r))/ry))
    return m
def tuft(c,f,g,h,red=False):
    # selvage, crochet line perpendicular to hem
    q=ping(g+.135*f/h)
    t=smooth(.5,.25,q)*smooth(1.18,.79,abs(f/h))
    c=add(c,-43*bump(f/(1.18*h))-31*bump((f-h)*6/h))
    col=mix([118,38,42],[255,119,77],sat(.76-.7*q+.2*S(g*6.28))) if red else gold(.75-.69*q)
    return mix(c,col,t)
def cloth(k,u,t):
    if k.startswith('pennant'):
        a=frac(u*2)*2
        fx=np.where(u<.5,1,-1)
        h=np.where(a<1,a,.5+fx*.5)
        d=t
        side=np.where(a>1,.01,.5-abs(h-.5))
        X=(h-.5)*(1-.86*d)*3.95
        Y=(.406-t)*4.18
        # restore two sides of seam instead of stretching the ink over the rounded edge
        a=np.minimum(a,1)
        a=np.where(u>=.75,1,a)
        h=a
        dx=(h-.5)*(1-.86*d)
        X=dx*3.95
        edge=np.minimum(t-.026,(side-.034)*(1-.82*d))
        q=np.where(edge==t-.026,h*12,t*14)
    else:
        h=t
        if k=='flag':
            d=np.interp(u,np.arange(11)/10,[0,.065,.5,.935,1,1,.935,.5,.065,0,0]).astype('f')
            X=(h-.465)*4.17;Y=(.49-d)*2.65-.166*X
        else:
            d=np.interp(u,np.arange(9)/8,[0,.065,.935,1,1,.935,.065,0,0]).astype('f')
            X=(h-.5)*10.1;Y=(.5-d)*2.49
        side=np.minimum(d,1-d)
        edge=np.minimum(side,np.minimum(h,1-h)*(1.6 if k=='flag' else 4))
        q=np.where(edge==side,h*(36 if k=='flag' else 52),d*19)
    grain=3*S(2*pi*49*d)*S(pi*154*h)+7*noise(25*h,14*d)+12*speck
    e=smooth(.09,0,edge)
    value=sat(.32+.71*sun-.186*e+.032*S(26*h+5*d))
    c=mix([176,145,162],[255,249,228],value)
    if k.startswith('pennant'):c=add(c,13)
    c=tuft(c,edge-.014,q,.039,k=='flag')
    if k.startswith('pennant'):
        c=stroke(c,edge-.038,.012)
        c=add(c,-17*bump((t-.101)*27))
    c=add(c,20*bump((edge-.075)/.014))
    if k=='banner':
        dist=np.minimum(d,1-d)
        c=stroke(c,dist-.047,.047)
        c=stroke(c,dist-.117,.013)
        motif=flake(X,Y)+flake((abs(X)-2.09)*1.56,Y*1.36)+petal(abs(X)-1.216,Y,.21,.284)
        c=mix(c,mix([117,36,57],[225,65,46],value),sat(motif))
        for offset in [.113,.887]:
            ribbon=abs(h-offset)
            c=mix(c,gold(.36+.42*C(h*486)),smooth(.045,.042,ribbon))
            c=mix(c,mix([137,33,39],[241,70,34],.49+.37*C(350*h)),smooth(.035,.031,ribbon))
        return add(c,grain)
    if k=='pennant1':
        c=mix(c,mix([123,32,38],[215,74,40],sun),flake(X,Y))
    else:
        m=paw(X,Y)
        c=add(c,-40*bump((m-1)*6))
        c=mix(c,mix([70,26,36],[141,65,37],sat(.83-.48*m+.19*Y)),smooth(1.016,.964,m))
        c=add(c,63*bump((m-.827)*28)*smooth(.12,.38,C(atan(Y,X)*52+m*2)))
        if k=='flag':
            for j in [-1,1]:
                x=X-j*1.191
                c=mix(c,gold(.85-.32*abs(Y)),petal(x,Y,.103,.168)+petal(x-j*.146,Y,.059,.086))
    return add(c,grain)
def wood(u,t,red=0):
    # long tapering whorls, interrupted streaks, varnished highlights
    seed=noise(u*11,t*3)
    f=u+.011*seed+.007*S(u*19+t*14)+.0028*S(t*21-u*59)+.0024*noise(52*u,10*t)
    cut=ping(f*17+.19*S(73*f+4*t)+.066*noise(43*u,t*10))
    s=.06*seed+.028*noise(38*f,t*5)+.024*S(f*312)
    s+=.084*bump((cut-.76)*6)-.165*bump((cut-1)*5)-.038*bump((cut-.21)*10)
    v=sat(sun+s+speck*.057)
    if red:
        return mix(mix([78,21,45],[196,41,39],sat(v*1.87)),[255,109,46],sat(v*2-1))
    return mix(mix([77,28,40],[172,73,36],sat(v*2)),[255,172,74],sat(v*2-1))
def snow(x,y,l=0.):
    salt=-.05+noise(x*6,y*6)*.055+.024*noise(x*24,y*24)
    v=sat(sun+salt+l+speck*.038)
    c=mix(mix([110,99,169],[188,172,220],sat(v*2.22)),[255,213,203],smooth(.356,.819,v))
    c=mix(c,[255,246,223],smooth(.709,1.02,v))
    # soft dimples with a grazing highlight, sugar sparkles
    u=x*7+.27*S(y*3);w=y*7+.35*C(x*8)
    m=hash2(np.floor(u),np.floor(w))
    a=(frac(u)-.5);b=(frac(w)-.5)
    r=gl(a,b)
    c=add(c,(-32*bump(r*6)+36*bump(gl(a-.043,b+.122)*8))*(m>.824))
    star=bump(a*32)*bump(b*4)+bump(b*35)*bump(a*4)
    c=add(c,145*(star+bump(r*11))*(m<.145))
    return c
def cap(c,x,y,d):
    c=add(c,-55*bump((d+.022)*19))
    return mix(c,snow(x,y,-.24*bump(d*27)),smooth(-.006,.008,d))
def varnish(k,u,t,x,y,z):
    c=wood(u,t,1)
    # edge striping wrapping the curled tip
    if k=='ski':
        g=abs(frac(u*2)-.5)
        c=stroke(c,g-.327,.042)
        c=stroke(c,g-.272,.009)
        c=add(c,37*bump((g-.227)*46))
        c=mix(c,[255,223,129],sat(flake((x+.079)/.113,(z-1.73)/.15)+flake((x+.057)/.086,(z-.76)/.115)))
        for zz in [1.238,2.134]:
            a=abs(z-zz)
            c=stroke(c,a-.02,.035)
            riv=gl(x+.078,z-zz)
            c=add(c,-88*bump(riv/.029))
            c=mix(c,gold(sat(.6-(z-zz)*-13-(x+.078)*8)),smooth(.023,.018,riv))
        c=cap(c,u*1.5,z,.143+.024*S(u*31)+.01*C(u*56)-z)
    else:
        g=abs(frac(u*2+.167)-.5)
        c=stroke(c,g-.243,.043)
        c=stroke(c,g-.176,.009)
        c=add(c,40*bump((g-.136)*45))
        X=(y-.075)/.058;Y=(z-.064)/.054
        c=mix(c,[255,222,125],sat(flake(X,Y)+petal(abs(X)-1.46,Y,.359,.253)+petal(abs(X)-2.117,Y,.164,.151)))
        c=cap(c,t*1.56,z,.014+.012*S(t*32)+.006*S(t*81)-z)
    return c
def coat(k,p,u,t,X,N,ao):
    global sun,speck
    x,y,z=X.transpose(2,0,1)
    nx,ny,nz=N.transpose(2,0,1)
    sun=sat(.527-.292*nx-.218*ny+.374*nz-np.minimum(.58,ao[:,:,1])*.34+.014*S(u*19+t*11))
    speck=np.random.default_rng(63).random(t.shape,dtype='f')-.5
    if k in ['flag','banner','pennant0','pennant1']:c=cloth(k,u,t)
    elif k in ['ski','runner']:c=varnish(k,u,t,x,y,z)
    elif k=='arch':c=snow(u*2.8,t*7.9,.05*C(t*73+.65*S(u*21)))
    elif k in ('fir','wreath'):c=pine(k,u,t,x,y,z)
    elif k=='light':c=lantern(u,t,x,y,z)
    elif k=='post':c=post(u,t,x,y,z)
    elif k in ('leg','seat','end'):c=bench(k,u,t,x,y,z)
    elif k in ('deck','peg','tow','cord'):c=sled(k,u,t,x,y,z)
    else:c=hearth(k,p,u,t,x,y,z)
    c*=1-V(sat(ao[:,:,0]*(.19 if k.startswith('log') or k=='coals' else .81)))*[.526,.654,.456]
    return add(c,speck*6)
def berries(c,x,y):
    for dx,dy in [(.58,.15),(-.54,.32),(-.114,-.43)]:
        a=x-dx;b=y-dy
        r=gl(a,b)
        c=add(c,-87*bump((r-.42)*2))
        tone=sat(.88-1.25*r*r-.57*a+.59*b)
        fruit=mix([110,10,32],[255,70,34],tone)
        fruit=add(fruit,170*bump(gl(a+.178,b-.244)*9))
        c=mix(c,fruit,smooth(.646,.547,r))
    return c
def pine(k,u,t,x,y,z):
    w=k=='wreath'
    f=(u+.25)%1 if w else u
    mid=frac(f*2)*2-1
    a=mid*.97
    # alternating fern-shaped needles following the arc
    length=8 if w else 22
    d=abs(t-.5)*length
    light=sat(sun*.73+.08*S(t*57+u*13)+.09*noise(u*13,t*34))
    c=mix([16,33,50],[52,109,68],light)
    for j in range(5):
        # Individual almond-shaped needles fanning away from each binding
        row=(j-2)
        lateral=a+.07*S(4.3*d+.3*j)+.048*C(7.2*d)
        shift=d+.153*j-.13*S(t*43)
        g=frac(shift)-.5
        delta=lateral-(.282*row+.37*g*np.sign(row))
        rim=gl(delta/.194,g/.615)
        bevel=abs(delta+.038)*4.2
        v=sat(.768-.42*bevel+.36*g+.53*(light-.36)+.146*C(j*9+d*3.12))
        leaf=mix(mix([12,45,56],[24,104,69],sat(v*1.8)),[161,189,64],sat(v*2.15-1.2))
        leaf=add(leaf,52*bump((delta+.042)*29)-38*bump(delta*56))
        c=add(c,-44*bump((rim-.91)*3))
        c=mix(c,leaf,smooth(1.05,.81,rim)*smooth(.504,.41,abs(g)))
    if w:
        c=berries(c,(frac(t*4+.039)-.5)*4.7,mid*2.6)
        c=cap(c,x,y,z-1.142+.026*S(t*44)+.018*C(t*23))
        # wide paired loops and striped tails turned over at a brass clasp
        X=x+.03;Y=z-.948
        u1=abs(X)
        l=gl((u1-.094)/.091,(Y-.16*u1)/.064)
        tails=np.maximum(abs(u1+.71*Y-.02)-.039,Y)
        bow=np.minimum(l-1,tails*19)
        fold=sat(.78-.31*C(Y*98+X*14)-l*.105)
        a=mix([128,12,35],[255,68,36],fold)
        a=mix(a,gold(.72+.2*S(Y*89)),bump((bow+.15)*18))
        a=mix(a,gold(.8+Y*4-X*5),smooth(.039,.031,gl(X,Y)))
        vis=smooth(-.192,-.227,y)
        c=add(c,-63*bump(bow*2.6)*vis)
        c=mix(c,a,vis*smooth(.076,-.071,bow))
    else:
        c=berries(c,(frac(t*6+.5)-.5)*9.6+np.where(abs(t-.5)>.44,10,0),mid*2.54)
    return c
def metal(u,t):
    glint=bump((ping(u*3)-.42)*8)
    return add(mix([24,29,57],[51,139,144],sun),glint*30)
def lantern(u,t,x,y,z):
    rad=gl(x-.778,y)
    v=sat(1.05-abs(t-.4)*2.83+.21*C(5*u*2*pi)-.064*C(17*u*2*pi+36*t))
    glass=mix(mix([242,63,6],[255,172,9],sat(v*2.1)),[255,252,149],sat(v*1.96-.95))
    # etched cut glass and soldered cage
    a=ping(u*5+.5)
    etch=a+abs(t-.39)*3.84
    glass=add(glass,38*bump((etch-.69)*24)+68*bump((a-.266)*14)*bump((t-.484)*30))
    glass=add(glass,-29*bump((etch-.739)*17)-55*bump(a*7))
    glass=stroke(glass,a-.008,.064)
    m=metal(u,t)
    m=stroke(m,t-.718,.025)
    m=stroke(m,t-.62,.015)
    m=stroke(m,t-.143,.033)
    m=stroke(m,t-.069,.015)
    m=stroke(m,t-.925,.035)
    m=mix(m,gold(sat(.53+.32*sun+.24*S(t*154))),sat(petal(ping(u*10),t-.784,.463,.048)+petal(ping(u*10+.5),t-.766,.182,.017)))
    m=cap(m,u*1.8,z,t-.832+.017*S(u*44)+.018*C(u*19)+.012*C(u*82))
    c=mix(m,glass,smooth(.16,.169,t)*smooth(.622,.606,t))
    return c
def post(u,t,x,y,z):
    m=metal(u,t)
    m=mix(m,gold(.32+.417*sun),petal(ping(9*u),z-.253,.64,.067))
    c=wood(u,t*1.52)
    c=mix(c,m,smooth(.354,.346,z)+smooth(.772,.801,t))
    for v,r in [(.082,.009),(.143,.013),(.174,.007),(.643,.013),(.672,.005),(.781,.008),(.95,.012)]:
        c=stroke(c,t-v,r)
    c=cap(c,u*1.1,z,.127+.026*C(29*u)+.013*S(67*u)-z)
    c=cap(c,x,y,(z-2.227+.021*S(x*15+y*23)+.009*C(78*x-24*y)))
    # knots under the varnish of the post
    dx=(x+.043)/.043;dy=(z-.675)/.103
    dist=gl(dx+.29*S(1.7*dy),dy)
    c=add(c,(-28*bump(dist*1.25)+24*S(9*dist)*smooth(1.68,.19,dist))*smooth(.16,.074,x))
    c=add(c,bump((z-1.573)*3.7)*sat((x+.022)*7)*75,[1,.673,.04])
    return c
def split(c,x,width):
    d=abs(x)/width
    return add(c,32*bump((d-1.3)*2)-56*bump(d)-44*bump(d*2.83))
def knit(c,x,y):
    # Fair-isle wool with ribbed hem
    cord=abs(x)
    f=ping(11*x)
    g=frac(y*19-.39*f)
    l=sat(sun*.89+.113*C(13*x)+.054*S(37*x+y*3))
    knit=mix(mix([72,11,39],[193,21,43],sat(l*1.76)),[255,81,39],sat(2*l-1))
    a=ping(y/3.26+.82)*1.63
    # diamond chains framing a star and paired half stars
    icon=flake(x*1.365,(a-.003)*1.41)+petal(ping(x*2.8),a-.902,.744,.188)
    icon+=smooth(.136,.059,abs(a-1.346-ping(x*2)*.186))
    icon+=smooth(.049,.022,abs(a-1.193))+petal(ping(x*3.5+.5),a-.648,.38,.087)
    icon+=smooth(.047,.025,abs(cord-.896))+smooth(.025,.013,abs(cord-.815))
    rib=np.minimum(y-.19,11.87-y)
    icon=sat(icon+smooth(.45,.31,rib))
    knit=mix(knit,mix([183,110,102],[255,238,181],sat(.38+l*.86)),icon)
    knit=add(knit,(.56-f)*20+16*C(2*pi*(g-.48))-22*bump((f-.96)*8)+speck*38)
    edge=np.minimum((1.-cord)*1.7,rib)
    knit=add(knit,-52*bump((edge+.01)*9)+23*bump((edge-.113)*19)-34*sat(-rib*6))
    c=add(c,-85*bump((edge+.033)*5.1))
    return mix(c,knit,smooth(-.043,.008,edge))
def bench(k,u,t,x,y,z):
    if k=='end':
        c=wood(t*.785,u)
        c=cap(c,y,z,np.maximum(z-.795-.012*C(41*y),np.minimum(.146-y,z-.423+.013*S(35*y))))
        r=gl(y+.191,z-.384)
        spir=S(188*r+atan(z-.384,y+.191))
        c=add(c,42*spir*smooth(.106,.069,r))
        c=mix(c,[255,212,142],flake((y-.177)/.068,(z-.624)/.078))
        return c
    c=wood(u,t)
    if k=='leg':
        c=cap(c,x,y,.092+.017*S(34*u)+.017*C(20*u)-z)
        c=stroke(c,z-.245,.011)
        return c
    q=u*15
    c=split(c,np.minimum(abs(q-.921),abs(q-6.424)),.046)
    c=add(c,34*bump((q-5.918)*8)+39*bump((q-11.11)*8)-48*bump((q-7.031)*3))
    motif=flake((x+.318)/.142,(q-5.77)*2.065)+petal((abs(x+.318)-.211),q-5.745,.056,.188)
    motif+=petal((abs(x+.318)-.284),q-5.745,.029,.091)
    c=add(c,-28*motif)
    c=mix(c,[255,220,139],sat(motif))
    rear=smooth(2.48,1.65,q)
    swirl=flake((x+.281)/.134,(q-1.335)*2.97)
    for dx in [.203,.287]:
        swirl+=petal(abs(x+.281)-dx,q-1.335,.033,.046)
    c=mix(c,[255,188,96],sat(swirl)*.92)
    c=add(c,(24*bump((q-1.698)*8)+14*bump((q-.772)*14))*rear)
    c=stroke(c,q-11.844,.084)
    # crested snow, irregular ledges
    snowEdge=5.236+.102*S(x*16)+.071*C(x*36)+.043*S(x*56)
    top=np.minimum(q-1.785+.131*S(19*x)+.045*C(41*x),snowEdge-q)
    seat=np.minimum(q-6.87+.086*S(20*x),10.512-q+.31*S(x*14)+.136*C(x*33))
    depth=np.maximum(top,seat)
    c=add(c,-52*bump((depth+.054)*4.76))
    c=mix(c,snow(x,q*.127,-.2*bump(depth*4.9)-.18*bump((q-7.1)*2)),smooth(-.05,.05,depth))
    X=(x-.305+.007*S(q*2.6))/.221
    c=knit(c,X,q-.358+.044*C(X*5))
    return c
def sled(k,u,t,x,y,z):
    if k=='tow' or k=='cord':
        w=24 if k=='tow' else 55
        coil=frac(t*w+u*3+.046*S(t*27))
        v=S(pi*coil)
        return add(gold(sat(.52*sun+.558*v-.074+.075*S(2*pi*coil))),-41*bump(v*3.65)+.042*speck)
    c=wood(u,t)
    if k=='deck':
        # planks cut from one curved top, with elliptical knots and brass fixings
        c=split(c,abs(x)-.096,.0114)
        c=add(c,-30*bump((abs(x)-.283)*64)+33*bump((abs(x)-.273)*66))
        riv=gl(abs(x)-.205,abs(y-.137)-.225)
        c=add(c,-83*bump(riv/.029))
        c=mix(c,gold(.78+.126*C(u*96)-.142*S((y-.137)*63)),smooth(.027,.021,riv))
        c=mix(c,[255,234,162],.89*flake(x/.073,(y-.034)/.081)*smooth(.317,.35,z))
    if k=='peg':c=stroke(c,t-.214,.056)
    return c
def hearth(k,p,u,t,x,y,z):
    r=gl(x,y)
    n=noise(u*15,t*6)*.09+noise(u*32,t*23)*.052+speck*.11
    if k.startswith('rock'):
        j=p.kw['index']
        v=sat(sun+n+.08*C(j*3.8))
        c=mix(mix([60,37,73],[137,91,113],sat(v*1.6)),[245,165,129],sat(v*1.8-.93))
        # radiate colour onto the inner rim
        f=smooth(.404,.254,r-z*.219)
        c=mix(c,mix([200,43,24],[255,167,46],sat(f*f+n)),f)
        if j%2==0:
            motif=flake((frac(u+.551)-.487)*14,(z-.085+sin(j*2)*.021)/.052)
            c=mix(c,[255,216,157],motif*.94)
        d=t-.645-.072*S(6*pi*u+j)+.034*S(31*u+2*j)-smooth(.421,.301,r)*.663
        c=cap(c,x*2,y*2,d*.4)
        c=cap(c,u,z,.024+.014*C(u*19+j)-z-.043*f)
        return c
    if k=='coals':
        s=noise(x*19,y*19)
        hot=sat(.46+.34*C(76*x+s*4.4)*S(75*y-.2+s*5)+s*.83+speck*.31)
        c=mix(mix([53,16,42],[255,54,1],sat(hot*2.26)),[255,231,51],sat(hot*2.07-.946))
        return c
    # hot bark with islands of charcoal, cracked luminous growth rings on the ends
    tip=np.minimum(t,1-t)
    g=frac(7*u+.08*C(39*u+13*t)+.046*S(t*44)+.054*S(t*32+u*39))
    b=ping(16*u+.32*S(12*t+7*u)+.18*S(91*u))
    f=ping(t*3.4+u*1.88+.2*C(u*39+t*8))
    v=sat(.465+.512*sun+n+.087*S(g*2*pi)+.11*C(u*111+6*t)+.087*S(u*211+t*18)-.273*bump(b*5))
    face=mix(mix([46,19,40],[131,46,30],sat(v*1.75)),[255,141,46],sat(v*1.83-.881))
    heat=sat(.57-.37*S(2*pi*u)+.59*bump((t-.5)*5)+n*.86-.33*ping(8*u))
    c=mix(face,[54,16,36],smooth(.38,.76,heat))
    molten=sat(bump((g-.5)*9.3)+bump(f*9)*.68+bump(b*15)*.76)*smooth(.281,.78,heat)
    c=mix(c,[255,56,3],sat(.78*heat+molten*1.26))
    c=mix(c,[255,230,51],sat((molten+heat-.87)*1.083))
    rr=tip*8+.038*C(5*u*2*pi)+.022*S(39*u)
    warm=sat(.588+.19*S(26*rr+2*u)+.215*C(2*pi*u)+.14*n-.28*bump((rr-.88)*16))
    cut=mix([188,57,21],[255,224,101],warm)
    cut=add(cut,-108*bump(ping(u*4+rr*.116)*13)*smooth(.39,.91,rr))
    c=mix(c,cut,smooth(.143,.132,tip))
    c=add(c,43*bump((tip-.138)*137),[1,.785,.256])
    return c
