import numpy as np
from numpy import sin,cos,exp,sqrt,abs,pi,maximum as mx,minimum as mn
source=None
def sat(v):return np.clip(v,0,1)
def ga(u):return exp(-u*u)
def band(x,w,aa=.009):return sat(.5+(w-abs(x))/aa)
def ramp(a,b,t):return sat((t-a)/(b-a))
def image(px,py):
    x=np.clip(px,.1,source.shape[1]-1.1);y=np.clip(py,.1,source.shape[0]-1.1)
    i=x.astype(int);j=y.astype(int);s=(x-i)[:,None];t=(y-j)[:,None]
    return (1-t)*(source[j,i]*(1-s)+source[j,i+1]*s)+t*(source[j+1,i]*(1-s)+source[j+1,i+1]*s)
def col(r,g,b):return np.stack(np.broadcast_arrays(r,g,b),axis=1)
def mul(a,b):return np.asarray(a)*np.array(b)[...,None]
def mix(a,b,t):return mul(a,1-t)+mul(b,t)
def color(name,u,v,x,y,z,nx,ny,nz,occ):
    # Work directly in display RGB to keep cool ink and warm paint in the half tones.
    ax=abs(x);an=abs(nx)
    side=np.sign(x);X=side*nx
    up=sat(.5+.50*nz)
    front=sat(.5-.5*ny)
    key=sat(.49+.39*nz-.22*ny-.166*nx)
    fill=ga((nz+.25)/.22)*(.34+.66*an)
    rim=ga((nz-.18)/.27)*sat(ny*1.2+.47*an)
    sheen=ga((nz-.63+.19*nx+.095*ny)/.19)
    glint=ga((nz-.74+.235*nx+.14*ny)/.048)*sat(-nx-ny+.1)
    light=col(1.0*key,.96*key,1.04*key)
    dark=col(15+15*key,14+15*key,26+20*key)
    ink=col(10+5*key,8+5*key,19+8*key)
    cloth=[18,16,25]+mul([40,41,52],key**1.45)+mul([9,12,18],fill)+mul([12,11,10],sheen)+mul([11,14,21],rim)
    black=[14,12,23]+mul([31,32,42],key)+mul([13,17,23],sheen+fill*.4)+mul([7,13,22],rim)
    red=col(126+133*key**.83,8+41*key**1.52,28+23*key**2)+mul([19,27,24],sheen)+mul([10,17,14],rim)+mul([28,8,6],fill)
    gloss=red+mul([38,24,18],ramp(.58,.61,up)*sheen)+mul([90,112,108],glint)
    redshade=[86,4,27]+mul([75,11,8],key)
    gold=[175,71,12]+mul([93,134,29],key**.75)+mul([49,43,54],sheen*up)
    white=[138,144,171]+mul([108,103,81],key)
    def metal(t):
        l=.32+.38*key-.24*ga((t-.07)/.17)+.24*ga((t+.37)/.1)+.38*ga((t-.56)/.29)+.18*ga((t-.38)/.08)-.22*ga((t-.92)/.1)
        return mul([228,224,234],l)+col(9+10*up,5+9*up,8+15*up)
    steel=metal(nz)
    m=cloth
    def put(c,mask):
        nonlocal m
        m=mix(m,c,sat(mask))
    def boost(f):
        nonlocal m
        m+=mul([1,.94,1],f)
    def ridge(d,w=.04,k=1):
        boost(k*(24*ga((d-w*1.35)/w)-25*ga(d/w)-7*ga((d+w)/w)))
    def patch(d,c,ed,g=.075,s=.03):
        # outlined and rolled edge
        put(ink,ramp(2*g,1.24*g,d));put(ed,ramp(1.37*g,1.05*g,d));put(c,ramp(.33*g,.02*g,d))
        boost(43*ga((d+.57*g)/s)-27*ga((d+1.31*g)/g))
    def buckle(q):
        put(ink,ramp(1.1,.98,q));put(steel,ramp(.96,.88,q));put(dark,ramp(.69,.59,q));put(white,ramp(.46,.36,q));put(black,ramp(.3,.16,q))
        boost(42*ga((q-.78)/.07))
    def fold(d,h):
        boost(.73*h*(17*ga((d-.11)/.078)-20*ga(d/.086)-6*ga((d+.09)/.115)))
    if name=='face':
        pic=image(u,v)
        return pic*(1-.24*ga((abs(u-249)-66)/10)-.25*ga((v-98)/7))[:,None]
    if name in ('helm','occiput'):
        m=gloss.copy()
        # helmet trim wraps around the cheek and up to the nape
        d=z-1.469-(y+.29)*.32
        put(black,ramp(.025,.019,d));put(gold,band(d-.036,.004,.003))
        ridge((d-.024)*16,.042)
        if name=='helm':
            put(redshade,ramp(1.29,1.04,v));put(black,ramp(1,.93,v))
            put(ink,ramp(.46,.13,v));boost(47*ga((v-.83)/.056)+46*ga((v-1.24)/.058))
        stripe=ax-.036-.0035*cos(13*y)
        mask=ramp(1.535,1.539,z)
        if name=='helm':mask*=ramp(.99,1.08,v)
        put(redshade,mask*ramp(.005,.002,stripe));put(gold+mul([0,29,4],up),mask*ramp(.001,-.001,stripe))
        boost(mask*(50*ga((stripe+.005)/.002)+68*ga((x+.019)/.009)*ga((y+.304)/.065)))
        boost(90*ga((z-1.7+(x+.082)*.7)/.009)*ga((y+.247)/.057)*ramp(.046,.06,ax))
        boost(147*ga((z-1.698+.18*(y+.24))/.006)*ga((y+.227)/.048)*ramp(.043,.059,ax))
        boost(104*ga((z-1.679-.67*(ax-.09))/.005)*ga((y+.084)/.026))
        boost(80*ga((z-1.682)/.006)*ga((x+.016)/.017)*ramp(-.17,-.096,y))
        # inlet whiskers
        for k in (0,1):
            w=(ax-.085)/.036
            l=(z-1.588-.5*(ax-.085)+k*.028)/(.008-k*.002)
            q=abs(w)**2+abs(l)**1.4
            put(ink,(y>-.13)*ramp(1.15,.8,q));boost((y>-.13)*43*ga((l+1)/.33)*ga(w**3))
        q=np.hypot((y+.238)/.035,(z-1.59)/.035)
        buckle(q+100*(ax<.11))
        boost(68*ga((q-.73)/.15)*ga((z-1.611)/.012))
    elif name=='jacket':
        a=abs(u-8)
        m=cloth.copy()
        # quilted waist, double seams, gold dart
        l=v-1.32+.23*cos(1.7*a)
        put(black,ramp(.18,.12,l));ridge(l,.047);ridge(l+.73,.05)
        for i in range(4):fold(v-1.09-i*.49+.32*sin(a*1.72+i)-.21*a,ga((a-2.35)/.98)*.81)
        ridge(a-2.43+.38*cos(v*1.27),.04)
        line=a-2.05-.45*ramp(2,4,v)+.24*cos(v*1.25)
        put(ink,band(line,.13)*band(v-3.6,2.28));put(gold,band(line,.051,.036)*band(v-3.6,2.28))
        ridge(a-7.93,.063)
        d=abs(a-5.56)+.19*cos(v*2)-.03*v
        put(red,band(d,.35)*band(v-5.47,1.39))
        put(gold,band(d-.41,.044)*band(v-5.47,1.39))
        ridge(8-a-.77+.32*(v-4),.045)
        # tiger mantlet 
        pw=1.63+.91*ga((v-5.62)/1.68)
        dd=mx(a-pw,mx(2.48-v+.19*ga(a/1.6),v-8.48+.25*a))
        patch(dd,red,redshade,.117,.041)
        boost(23*ga((dd+.14)/.053)+34*ga((dd+.29)/.075)*ga((v-5.03)/1.5))
        px=1717+(u-8)*35;py=108+(6.72-v)*29.4
        emblem=image(px,py)
        mask=band(px-1717,72)*band(py-162,57)*ramp(85,144,emblem[:,1])*ramp(.0,-.1,dd)
        put(gold+[14,14,4],mask)
        d=v-8.18-.22*cos(a*1.58)
        put(ink,ramp(-.035,.01,d));put(cloth,ramp(.06,.13,d))
        ridge(d-.24,.04)
        for i in range(3):fold(d-.47-i*.59+.22*sin(2.6*u+i),.81)
        put(black,ramp(1.9,2.2,d))
        # pressed chest yoke and brass collar zip
        j=8-a
        line=j-.36-.84*ramp(5,7,v)
        put(ink,band(line,.14)*band(v-6.38,1.24))
        put(gold,band(line,.044,.022)*band(v-6.46,1.14))
        put(ink,band(j-1.74-(v-4.1)*.12,.053)*band(v-4.27,1.78))
        put(ink,band(v-4.06,.043)*band(j-2.15,.55))
        put(steel,band(j,.091)*band(v-6.78,.32))
        boost(17*ga((j-.98)/.76)*ga((v-4.88)/.986))
    elif name=='arm':
        a=abs((u-.9+5)%10-5)
        d=v-2.48-.37*cos(u*1.84)
        for i in range(4):fold(d-1.36-i*.65+.29*sin(2.64*u+i),.85)
        ridge(a-2.82+.24*sin(v*1.48),.057)
        patch(((a/2.86)**2+((v-1.31)/1.81)**2)**.5-1,red,gold,.073,.025)
        l=mx(v-2.59,a*.74-1.6)
        b=a+.23*cos(v*1.72)
        boost(40*ga((b-.78)/.53)*ga((v-1.73)/.55))
        boost(88*ga((b-.92)/.088)*ga((v-1.76)/.38))
        boost(47*ga((v-1.08-.13*a*a)/.067)*ga(a/1.65))
        boost(31*ga((l+.14)/.067)*ramp(2.85,2.5,v))
        patch(mx(abs(v-5.82)-.73,a-1.59),black,ink,.072,.05)
        w=abs((u-.62+5)%10-5)
        d=v-7.38-.25*cos(w*1.57)
        put(black,ramp(-.31,-.21,d))
        patch(mx(-d,v-10.75),red,gold,.1,.04)
        put(redshade,band(w-3.75,.79)*band(v-9.1,1.56))
        ridge(w-1.9+.19*cos(v),.045)
        boost(39*ga((w-1.68+.13*sin(v))/.13)*ga((v-8.71)/1.34))
        boost((48*ga((w-.72)/.21)+42*ga((w-.56)/.064))*ga((v-8.88)/1.125))
        put(black,ramp(10.27,10.35,v));put(gloss,band(v-10.68,.19))
        ridge(v-10.49,.05)
        # curled leather fingers and protective knuckle scales
        hand=ramp(11.2,11.85,v)
        q=(ax-.335)/.03+2
        c=q-np.floor(q)-.5
        k=v-12.51-.18*cos((q-2)*1.41)
        p=(c/.44)**4+(k/.51)**4
        put(cloth,hand*band(q-2,1.97))
        put(ink,hand*band(abs(c)-.5,.133,.06))
        boost(hand*(22*ga((v-13.72)/.15)*ga(c/.36)+12*ga((v-14.54)/.09)))
        put(red,hand*ramp(1.2,.92,p)*band(q-2,1.96))
        boost(hand*(22*ga((abs(c)-.29)/.068)-22*ga((abs(c)-.46)/.08)+31*ga((k+.27)/.07)*ga(c/.29)))
        for s in (13.4,14.2):fold(v-s+.06*sin(4*q),hand)
    elif name=='leg':
        a=abs((u-3.7+5)%10-5)
        put(black,ramp(2.51,2.63,a))
        d=a-1.04+.22*cos(v*1.87)
        ridge(d-.43,.044)
        put(gold,band(d,.065,.047)*band(v-2.23,1.88))
        for i in range(4):fold(v-3.72-i*.63+.23*sin(u*1.63+i),ramp(.66,2.89,a))
        k=abs((u-5.42+5)%10-5)
        patch(((k/1.93)**2.65+(abs(v-5.48)/1.24)**2.54)**.41-1,red,redshade,.115,.034)
        # inner raised pad with a painted bevel
        d=((k/1.45)**2.35+(abs(v-5.25)/.89)**2.25)**.43
        ridge(d-1,.061,1.17)
        boost(49*ga((v-4.83-.11*k)/.19)*ga((k-.21)/1.2)+50*ga((k-.46)/.089)*ga((v-5.2)/.61))
        patch(np.hypot((a-.28)/.65,(v-6.73)/.94)-1,red,ink,.09,.05)
        # molded tall shinguards and boot
        d=v-8.16-.28*cos(u*1.59)
        put(black,ramp(-.39,-.31,d));put(gold,band(d+.1,.062,.037))
        ridge(d+.23,.042)
        put(cloth,band(k,1.6)*band(v-9.82,1.8))
        ridge(k-1.6+.13*sin(v*1.8),.061)
        put(gold,band(k-1.5,.044,.04)*band(v-9.83,1.45))
        for i in range(3):fold(v-11-i*.39+.21*cos(u*2.21+i),.72)
        buckle(np.hypot(a/.43,(v-11.7)/.39))
        put(ink,ramp(14.12,14.22,v));put(gold,band(v-14.03,.055))
        ridge(v-13.69-.12*cos(u*1.96),.042)
        put(red,band(a-3.03,.76)*band(v-12.62,.43))
        put(gold,band(v-12.84-.39*cos((u-6)*1.57),.047)*band(k,1.55))
        boost(31*ga((v-13.26)/.12)*ga((k-.69)/.56))
    elif name=='sole':
        m=dark.copy();ridge(sin(80*y+21*ax),.24,.67)
    elif name in ('collar','palm'):
        m=dark.copy()
    else:
        m=motor(name,u,v,x,y,z,ax,nx,ny,nz,key,red,redshade,gloss,cloth,black,steel,ink,white,gold,metal)
    return m*(1-.57*occ[:,None])+mul([0,1,5],occ)
def motor(name,u,v,x,y,z,ax,nx,ny,nz,key,red,redshade,gloss,cloth,black,steel,ink,white,gold,metal):
    m=black.copy()
    def put(c,mask):
        nonlocal m
        m=mix(m,c,sat(mask))
    def boost(f):
        nonlocal m
        m+=mul([1,.94,1],f)
    def seam(d,w=.003,k=1):
        boost(k*(-43*ga(d/w)+48*ga((d-w*1.49)/w)))
    def bolt(d):
        put(ink,ramp(1.3,1,d));put(steel,ramp(.92,.8,d));put(black,ramp(.61,.5,d));put(white,ramp(.37,.31,d))
    if name=='body':
        a=abs(u-6)
        # finned crankcase
        m=steel*.49
        put(ink,ramp(.72,.735,z))
        b=z-.57+y*.11;d=abs((b/.048)%1-.5)
        ribs=ramp(.76,.694,z)*ramp(.49,.51,z)*band(y+.075,.262)
        put(ink,ribs)
        put(metal(1-3*d),ribs*band(d-.17,.156,.04))
        for cy,cz,r in [(-.165,.445,.082),(.043,.483,.114)]:
            k=np.hypot(y-cy,z-cz)/r
            put(ink,ramp(1.1,.98,k));put(metal((z-cz)/r)*.74,ramp(.98,.91,k))
            put(black,band(k-.73,.053,.04));boost(44*ga((k-.84)/.04))
            put(steel*.54,ramp(.53,.45,k))
            for t in np.arange(6)*pi/3:
                bolt(np.hypot(y-cy-r*.83*sin(t),z-cz-r*.83*cos(t))/.0095)
        # tank with pinstripe
        line=z-.834-.05*cos(8*y)
        tank=ramp(.009,.014,line)*ramp(.218,.097,y)
        put(gloss,tank);put(ink,band(line,.011,.004)*ramp(.21,.17,y))
        boost(tank*ga((line-.028)/.006)*44)
        bar=ax-.043
        put(redshade,tank*ramp(.009,.006,bar));put(gold,tank*ramp(.002,-.001,bar))
        boost(tank*ga((bar+.005)/.003)*52)
        d=np.hypot(x/.048,(y+.211)/.047)
        bolt(d+10*(z<.96))
        # seat and tail
        l=z-.711-.24*(y-.101)
        c=ramp(.092,.151,y)
        put(black,c);put(gloss,c*ramp(-.049,-.034,l))
        p=l+.021+.017*cos(y*11)
        put(gold,band(p,.004,.002)*ramp(.44,.61,y))
        boost(58*ga((l-.045)/.006)*c)
        seat=mx(a-2.05+.18*cos(y*19),mx((y-.594)*21,(.137-y)*23))
        put(ink,ramp(.14,.026,seat));put(cloth,ramp(-.02,-.16,seat))
        boost(19*ga((seat+.255)/.031)*ramp(.3,.5,sin(y*380)))
        put(redshade,band(ax-.029,.004)*ramp(.61,.65,y)*ramp(.912,.96,z))
        put(gold,ramp(.029,.025,ax)*ramp(.61,.65,y)*ramp(.912,.96,z)*band(a,1.5))
        put(ink,ramp(3,3.5,a)*ramp(.54,.69,y))
        put(black,ramp(2.4,3.4,a)*ramp(.245,.277,y))
        lip=z-.714-.36*(y-.24)
        put(gold,band(lip-.016,.0045,.003)*ramp(.37,.51,y)*band(a-2.16,.84,.08))
        # rear wheel recess and squared red mounting bridge
        rear=ramp(.1,.22,y)*ramp(.711,.61,z)
        q=mx(ax-.072,abs(z-.547)-.074)
        put(cloth*.88,ramp(.009,-.001,q)*rear)
        boost(rear*(22*ga(q/.005)-13*ga((q+.01)/.006)))
        put(ink,ramp(.02,.028,y)*ramp(.71,.62,z)*ramp(.057,.111,ax)*ramp(.161,.24,y))
        mask=ramp(.838,.893,y)*ramp(.97,.93,z)
        put(redshade,band(a-3.13,.51)*mask)
        boost(30*ga((a-3.38)/.078)*mask)
        boost(53*ga((l-.077)/.004)*ramp(.59,.82,y))
    elif name=='fair':
        k=(z-.65)*3.25
        m=cloth*.72+mul([15,18,24],k)
        d=z-.865+.104*abs((y+.352)/.342)**1.7
        put(gloss,ramp(-.004,.001,d));put(gold,band(d+.01,.006,.003))
        boost(60*ga((d-.025)/.005)*ramp(.27,.48,-y))
        # gold cat graphic drawn on outer panel
        px=695+(y+.503-(.84-z)*.535)*635
        py=445+(.833-z)*694
        pix=image(px,py)
        mask=ramp(103,170,pix[:,1])*band(px-805,114)*band(py-561,116)*ramp(-.014,-.026,d)
        put(gold+mul([16,28,5],k),mask)
        line=z-.47-(y+.26)*1.63
        put(red,band(line,.041)*ramp(.72,.58,z)*ramp(-.32,-.25,y))
        boost(35*ga((line-.062)/.009)*ramp(.71,.56,z))
    elif name=='fairrim':
        m=cloth*.84;put(red,ramp(.81,.86,z));boost(44*ga((v-1.8)/.137))
    elif name=='cowl':
        m=gloss.copy()
        put(ink,ramp(.56,.37,v));put(steel,band(v-.17,.092,.05))
        boost(60*ga((v-.61)/.071))
        d=(z-.897)-ax*.48-.19*(y+.809)
        put(redshade,ramp(.008,-.003,d));seam(d)
        d=ax-.096-.42*(z-.994)
        put(gold,band(d,.009,.003)*ramp(.967,1.005,z)*ramp(-.64,-.721,y))
        boost(80*ga((d-.021)/.003)*ga((z-1.037)/.031))
        put(redshade,ramp(3.64,3.86,v))
        boost(37*ga((v-3.57)/.065))
        # blade-shaped recess along the lower front
        d=z-.891+.024*ga((y+.748)/.057)-.21*(y+.763)
        put(black,band(d,.012,.005)*ramp(.074,.118,ax))
        boost(46*ga((d+.021)/.004)*ramp(.074,.118,ax))
        boost(36*ga((v-1.32)/.11))
    elif name=='lamp':
        d=(abs(x/.074)**4+abs((z-.949)/.034)**4)**.25
        m=mul([255,158,62],.9+.1*key)
        put([255,231,154],ramp(1.02,.86,d));put([255,255,237],ramp(.86,.65,d))
    elif name=='brim':
        m=ink.copy();boost(39*ga((v-.39)/.13))
    elif name=='brake':
        k=(abs(x/.067)**4+abs((z-.966)/.027)**4)**.25
        m=mul([203,8,34],.91+.09*key)
        put([255,51,34],ramp(1,.84,k));put([255,178,103],ramp(.88,.67,k))
        put([255,89,59],ramp(.58,.42,k))
    elif name.startswith('screen') or name=='mirrorB':
        a=abs(x) if name!='mirrorB' else (ax-.409)*3
        r=ramp(1.066,1.23,z)
        m=col(35+88*r,95+117*r,154+94*r)
        boost(53*ga((a-.086+.031*r)/.018)+38*ga((a-.096+.031*r)/.005)+19*ga((a-.045)/.009))
        if name=='screen':
            put(white,band(v-2.88,.12));put(white*.86,band(abs(u-2)-1.94,.056))
        elif name=="mirrorB":
            put(red,ramp(.69,.81,np.hypot(u,v)))
        boost(83*ga((x+.045+.17*(z-1.12))/.008))
    elif name.startswith('mirror'):
        m=gloss.copy();boost(66*ga((z-1.173-(ax-.40)*.32)/.004))
    elif name.startswith('fork'):
        m=metal(nx*np.sign(x))
        put(gold,ramp(.674,.693,z))
        boost(ramp(.695,.725,z)*ga((nx-.29)/.21)*69);put(black,band(z-.698,.026))
        put(ink,band(z-.73,.004));put(steel*.54,ramp(.404,.395,z))
        bolt(np.hypot(y+.739,z-.332)/.029)
        seam(z-.39)
    elif name=='pipe':
        k=cos(pi*(u+1.05)/4)
        m=metal(k)*[1.055,1.046,1.01]+mul([36,32,26],ga((k-.52)/.065))
        put(mul([216,188,165],.57+.38*key),band(v-5.39,.103))
        for h in [6.74,7.24,10.68,11.19]:
            put(ink,band(v-h,.058,.037));boost(74*ga((v-h-.114)/.051))
        put(black,band(v-10.95,.19))
        put(black,band(v-7.62,.126,.05))
        put(gold,band(v-7.68,.044,.033))
        put(ink,ramp(12.19,12.26,v))
        boost(62*ga((v-12.08)/.079))
    elif name=='guard':
        m=cloth.copy()
        put(ink,band(y+.976,.008,.005))
        put(ink,band(y+.689,.007,.004))
        put(white,band(y+.989,.006,.004)*ramp(.01,.026,ax))
        put(gold,band(ax-.016,.005)*ramp(-.822,-.972,y));put(ink,band(ax-.054,.007))
        boost(42*ga(x/.008)*ramp(.711,.744,z))
    elif name=='swing':
        m=steel*.63;put(black,band(u-1.5,.255))
        bolt(np.hypot(y-.68,z-.338)/.031)
    elif name=='rod':
        m=steel*.46
        put(ink,band(ax,.01))
    elif name=='plateB':
        a=mx(ax/.088,abs(z-.661)/.068)
        m=ink.copy();put([255,240,204],ramp(.95,.88,a));put(gold,band(a-.787,.039,.037))
        # slanted stencil 05
        q=z-.661;xx=-x-q*.18
        o=mx(abs(xx+.026)/.021,abs(q)/.042)
        put(ink,band(o-.787,.229,.057))
        five=mx(abs(xx-.024)/.021,abs(q)/.042)
        put(ink,ramp(1,.96,five)*mx(band(q,.009,.003),mx(ramp(.021,.025,abs(q)),ramp(.004,.007,(xx-.024)*np.sign(-q)))))
    elif name in ['peg','pegB','gripB','swingB']:m=steel*.8
    elif name=='grip':
        boost(18*ga(sin(446*x)/.32));put(steel,band(ax-.408,.01))
    else:boost(11*key)
    return m
