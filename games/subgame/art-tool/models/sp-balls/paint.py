"""Suncap Meadow color recipes. All shaders work in sRGB byte values.
Local coordinates are interpolated across the final low-poly UVs by make.py.
"""
import numpy as np
from math import pi,tau
from numpy import sin,cos,sqrt,abs,arctan2,exp


def unit(x):
    return x/np.maximum(1e-10,np.linalg.norm(x,axis=-1,keepdims=True))


def dot(v,d): return (v*np.asarray(d)).sum(axis=-1)


def sat(v): return np.clip(v,0,1)


def smooth(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)


def gauss(x,s): return exp(-(x/s)**2)


def add(c,x): return c+np.asarray(x)[...,None]


def mix(a,b,t): return np.asarray(a)+(np.asarray(b)-a)*np.asarray(t)[...,None]


def mod(c,t): return np.asarray(c)*np.asarray(t)[...,None]


def ramp(t,pts):
    return np.stack([np.interp(t,[p[0] for p in pts],[p[1][i] for p in pts]) for i in range(3)],axis=1)


def hashf(x):
    return np.mod(sin(x*12.9898+78.233)*43758.5453,1)


def noise(p,scale):
    q=p*scale
    ij=np.floor(q)
    a,b,c=(q-ij).T
    i=dot(ij,[1.,157.,113.])
    def plane(k):
        return ((1-b)*((1-a)*hashf(k)+a*hashf(k+1))+b*((1-a)*hashf(k+157)+a*hashf(k+158)))
    return 2*((1-c)*plane(i)+c*plane(i+113))-1
sun=unit(np.array([-.59,-.53,.72]))


def frame(lon,lat,rot=0):
    N=np.array([sin(lon)*cos(lat),-cos(lon)*cos(lat),sin(lat)])
    X=np.array([cos(lon),sin(lon),0])
    Y=np.cross(N,X)
    return N,X*cos(rot)+Y*sin(rot),Y*cos(rot)-X*sin(rot)
glove_frame=frame(.326,.55,.24)
leaf_frame=frame(-.515,.397,-.70)
glove_outline=np.array([[-.145,-.28],[-.07,-.305],[.045,-.315],[.136,-.267],[.173,-.19],[.175,-.105],
    [.215,-.132],[.268,-.113],[.28,-.064],[.24,.017],[.153,.081],[.142,.119],[.175,.147],[.175,.245],
    [.146,.276],[.065,.288],[-.07,.288],[-.154,.272],[-.18,.237],[-.18,.16],[-.15,.124],[-.16,.057],[-.18,-.105],[-.17,-.209]])
# five lobes, stem at top
leaf_outline=np.array([[-.085,-.145], [0,-.349],[.048,-.224],[.085,-.235],[.105,-.124],[.208,-.213],
 [.196,-.153],[.315,-.129],[.161,.015],[.202,.052],[.113,.076],[.269,.155],[.126,.171],[.051,.151],
 [0,.226],[-.034,.162],[-.136,.197],[-.28,.128],[-.109,.066],[-.199,.013],[-.16,-.006],[-.313,-.15],[-.19,-.152],[-.211,-.197]])


def path():
    t=np.linspace(0,1,155)
    a=pi/2+tau*1.4*(1-t)
    r=.028+.492*t
    N,U,V=frame(-.34,-.335)
    curl=np.outer(cos(r),N)+np.outer(sin(r)*cos(a),U)+np.outer(sin(r)*sin(a),V)
    a=np.linspace(-.34,tau-1.15,185)
    z=.086+.161*sin(a*1.56-1.26)+.258*exp(-((a+.34)/.52)**2)
    z+=.008*sin(a*15)-.64*smooth(4.12,5.45,a)
    arc=np.stack([sin(a)*cos(z),-cos(a)*cos(z),sin(z)],axis=1)
    return np.vstack([curl,arc])
roll=path()


def roll_dist(d):
    md=np.full(len(d),10.)
    x,y,z=d.T
    for a,b,c in roll:
        md=np.minimum(md,(x-a)**2+(y-b)**2+(z-c)**2)
    return np.sqrt(md)


def paw(x,y):
    # A heart-shaped heel and four little toe impressions
    d=1e3
    for a,b,rx,ry,tilt in [(-.755,.174,.21,.274,-.39),(-.285,.542,.245,.3,-.19),(.275,.56,.23,.303,.14),(.741,.184,.207,.262,.35)]:
        u=x-a
        v=y-b
        d=np.minimum(d,(sqrt(((u*cos(tilt)-v*sin(tilt))/rx)**2+((u*sin(tilt)+v*cos(tilt))/ry)**2)-1)*rx)
    h=1e3
    for a,b,r in [(-.224,-.415,.353),(.234,-.427,.35),(.003,-.247,.37)]:
        w=sqrt((x-a)**2+(y-b)**2)-r
        h=np.minimum(h,w)-.085*sat(1-abs(h-w)/.34)**2
    return np.minimum(d,h)


def dents(c,d,p,mode):
    # Lips catch yellow light opposite the blue occluded edge.
    settings={
    'ball':[(.02,.25,-.23,.435),(3.26,-.017,.36,.286)],
    'giant':[(1.26,-.303,.14,.189),(2.32,.47,-.3,.225),(-1.36,.345,.5,.186)],
    'big':[(2.947,.056,.136,.315)],
    'top':[(.27,.208,-.21,.36)],
    'heap':[]}
    for a,b,k,r in settings.get(mode,[]):
        v,X,Y=frame(a,b,k)
        u=dot(d,X)/r
        w=dot(d,Y)/r
        df=paw(u,w)+.019*noise(p,12)
        df+=4*sat(-dot(d,v))
        lip=gauss(df-.033,.059)
        shade=smooth(.035,-.066,df)
        lower=sat((paw(u+.063,w-.08)-df)*8+.37)
        c=add(c,lip*(18+17*lower))
        c=mix(c,mix([105,105,166],[197,193,236],.13+.71*lower+.12*noise(p,18)),.92*shade)
    return c


def frost(c,d,mode):
    # Sugar flecks and scattered starbursts
    pitch=20 if mode in ['heap','giant','big'] else 11
    g=d*pitch
    k=dot(np.floor(g),[1.,87.,211.])
    seed=hashf(k)
    f=g%1-.5
    h=np.linalg.norm(f,axis=-1)
    crystal=gauss(h,.23)*smooth(.655,.96,seed)
    shade=gauss(h,.31)*smooth(.12,0,seed)
    c=add(c,crystal*64-shade*22)
    for i in range(36 if pitch==20 else 16):
        n,x,y=frame(2.4*i+1.58,np.arcsin(2*(i+.5)/(36 if pitch==20 else 16)-1),sin(16*i)*.22)
        u=dot(d,x)*pitch*.6
        v=dot(d,y)*pitch*.53
        star=(gauss(u,.111)*gauss(v,.48)+gauss(v,.10)*gauss(u,.39)+gauss(sqrt(u*u+v*v),.25))*(dot(d,n)>.85)
        c=add(c,star*104)
    return c


def snow(p,n,mode):
    d=unit(p)
    s=1 if mode in ['giant','heap'] else .72 if mode in ['big','ball'] else .46
    b=noise(d,7*s)
    crystal=noise(d,33*s)
    gran=noise(d,72*s)
    cloud=noise(d,14*s)
    norm=unit(d*.78+n*.22) if mode not in ('heap','lump1','lump2') else unit(n*.8+d*.2)
    v=dot(norm,sun)
    up=norm[:,2]
    hue=.69*v+.31*up+.20*b+.126*cloud+.089*crystal
    c=ramp(hue,[(-1,[107,97,171]),(-.61,[132,144,211]),(-.24,[175,186,238]),(-.048,[216,202,236]),(.159,[254,203,199]),(.37,[255,226,198]),(.62,[255,239,208]),(1,[255,250,228])])
    c=mix(c,[255,184,191],sat(-up-.25)*.61)
    c=mix(c,[255,218,216],.35*smooth(.55,.99,d[:,1])+.13*sat(-v))
    c=add(c,8*cloud+11*crystal+7*gran+11*sat((gran-.49)*4))
    if mode=='giant':
        dist=roll_dist(d)+cloud*.009
        lt=roll_dist(unit(d-.026*sun))
        side=(lt-dist)/.03
        c=mix(c,[104,96,166],(.392+.28*side)*gauss(dist-.165,.056))
        c=add(c,gauss(dist,.107)*(21-22*side)+gauss(dist-.084,.069)*14*(-side))
    if mode in ('giant','big'):
        F,outline=(glove_frame,glove_outline) if mode=='giant' else (leaf_frame,leaf_outline)
        x,y=dot(d,F[1]),dot(d,F[2])
        dist=1e3
        for (a,b),(e,f) in zip(outline,np.roll(outline,-1,axis=0)):
            t=sat(((x-a)*(e-a)+(y-b)*(f-b))/((e-a)**2+(f-b)**2))
            dist=np.minimum(dist,sqrt((x-a-t*(e-a))**2+(y-b-t*(f-b))**2))
        c=mix(c,[77,53,119],gauss(dist,.059 if mode=='giant' else .063)*.59*sat(dot(d,F[0])))
        if mode=='big':
            r=np.linalg.norm(d-frame(.766,.78)[0],axis=1)
            c=mix(c,[98,69,120],gauss(r-.044,.113)*.83)
    if mode in ['base','top','heap']:
        c=ground_snow(c,p,d,n,mode,cloud)
    if mode.startswith('lump'):
        f=1 if mode=='lump1' else -1
        crack=d[:,2]+.18*sin(5*d[:,0]+1.6*f)+.17*cloud-.633
        c=mix(c,[157,148,202],.37*gauss(crack,.15))
        c=add(c,18*gauss(crack-.197,.096))
        c=mix(c,mix([175,184,230],[255,215,188],sat(.63+.58*cloud+.24*crystal)),.51*smooth(.02,.23,crack))
    c=dents(c,d,p,mode)
    if mode in ('giant','big','ball'):
        # A packed surface keeps the smaller impressions of claws and knuckles.
        for a,k,scale in [(-1.072,-.22,.7),(.94,.594,.63),(-2.194,.338,.89),(2.114,-.67,.61),(.594,-.662,.78)]:
            if mode=='giant' and a in (.94,-1.072):continue
            face,U,V=frame(a,k,k*1.7)
            xx=dot(d,U)/scale
            yy=dot(d,V)/scale
            for ox,oy,r in [(0,0,.128),(.165,.134,.081),(.234,-.04,.058)]:
                dx=(xx-ox)/r
                dy=(yy-oy)/(r*.84)
                h=sqrt(dx*dx+dy*dy)+cloud*.165
                vis=smooth(.81,.91,dot(d,face))
                c=mix(c,[105,109,177],vis*gauss(h,.795)*sat(.57+.29*dy-.225*dx))
                c=add(c,vis*gauss(h-1,.384)*sat(.26+dy-dx)*29)
    return frost(c,d,mode)


def star(x,y):
    a=arctan2(y,x)
    t=(a+pi/8)%(pi/4)-pi/8
    r=sqrt(x*x+y*y)
    u=r*cos(t)
    v=r*abs(sin(t))
    return np.maximum.reduce([u+v*1.76-1, v*1.2-u*.446+.029,.063-r])


def found(p,n,tag):
    d=unit(p)
    if tag=='knit':
        x,y=dot(d,glove_frame[1]),dot(d,glove_frame[2])
        return knit(x/.18,y/.29,unit(n*.6+d*.4),True,0)
    x,y=dot(d,leaf_frame[1])/.31,dot(d,leaf_frame[2])/.31
    warm=noise(d,24)*.09+noise(d,58)*.04
    c=ramp(.58-.34*y-.29*x+.12*sin(9*x+y*5)+warm,[(0,[157,60,30]),(.25,[219,75,24]),(.59,[252,141,24]),(1,[255,217,81])])
    h=abs(x)
    for i,b in enumerate([.68,-.32,-1.33]):
        v=y-.16-b*h
        c=add(c,(-65*gauss(v,.027)+49*gauss(v-.056,.063)+14*sin(v*11))*sat(3-3*h))
    return add(c,-70*gauss(x,.032)+54*gauss(x+.039,.05)+warm*52)


def wood(p,n,tag):
    x,y,_=p.T
    if tag:return mix([180,83,36],[255,199,112],x)
    u=sin(y*35+x*7+.53*sin(18*x))
    return add(mix([94,39,43],[218,121,56],.52+.42*cos(y*tau-3)),11*u+31*gauss(u-.81,.21)+6*sin(y*81-14*x))


def knit(x,y,n,small=False,palm=0,thumb=False):
    # Staggered V-shaped loops with dark valleys and a bright thread along each strand
    t=x*(5.5 if small else 7)+.089*sin(y*9)
    a=t%1-.5
    v=y*(7 if small else 9)-abs(a)*1.04
    loop=sin(v*tau)
    yarn=11*loop+11*cos(t*tau+pi)+6*sin(t*18+v*5)-27*gauss(loop+1,.21)-13*gauss(a,.084)
    grain=hashf(np.floor(x*116)+np.floor(y*157)*431)*14-7
    if small:
        y=-y
        L=.68-.35*x-.225*abs(y)+.065*sin(y*12)
        L-=.43*sat(x*7-5)
    else:
        L=.53+.39*dot(n,sun)+.13*n[:,2]
    c=ramp(L,[(0,[94,17,50]),(.27,[146,25,50]),(.54,[211,43,38]),(.79,[244,64,38]),(1,[255,109,57])])
    if not thumb:
        m=star(x/.77,(y-.166)/.393)
        if palm:
            m=paw(x/.755,(y-.145)/.408)
        edge=abs(abs(y-.155)-.515-.066*(abs((x*2.1)%1-.5)*4-1))-.028
        dots=sqrt((((x*2.1)%1-.5)*.52)**2+(abs(y-.15)-.517)**2)-.021
        motif=np.minimum(m*.48,np.minimum(edge,dots))
        if small: motif=np.where(x>1,1,motif)
        c=add(c,-35*gauss(motif-.012,.027))
        c=mix(c,mix([231,143,97],[255,245,190],sat(.25+L)),smooth(.009,-.011,motif))
        line=x*(5 if small else 6.5)+.065*sin(y*22)
        ribs=cos(line*tau)
        top=-.467+.016*cos(x*30)
        r=sat((-y-.49)/.5)
        gold=ramp(L+.11*ribs,[(0,[146,59,34]),(.38,[220,103,16]),(.69,[255,163,23]),(1,[255,211,70])])
        gold=add(gold,16*ribs-21*gauss(ribs+1,.25)+24*gauss(r-.21,.14)-23*gauss(r-1,.16)+6*sin(x*127-y*24))
        c=add(c,-53*gauss(y-top,.058))
        c=mix(c,gold,smooth(.012,-.011,y-top))
        yarn*=np.where(y>top,1,.33)
    return add(c,yarn+grain)


def ground_snow(c,p,d,n,mode,cloud):
    x,y,z=p.T
    if mode=='heap':
        scoops=gauss(x-.223,.32)*gauss(y+.39,.28)
        c=mix(c,[111,105,175],.68*scoops)
        c=mix(c,[120,122,201],.49*gauss(z-.22,.247)*sat(.81+.72*x+.16*cloud))
        c=add(c,29*gauss(scoops-.39,.18)*sat(y*2+1.53))
        c=add(c,14*gauss(scoops-.43,.144))
        for a,b,r in [(-.59,-.38,.208),(.58,.38,.184),(-.14,.33,.238),(-.45,.46,.162)]:
            h=sqrt((x-a)**2+(y-b)**2)/r+.088*cloud
            c=mix(c,[127,114,178],.42*gauss(h-.19,.71))
            c=add(c,12*gauss(h-1.02,.28))
        for a,b,scale in [(-.34,-.35,.19),(.06,.555,.161)]:
            df=paw((x-a)/scale,(y-b)/scale)
            c=mix(add(c,18*gauss(df-.06,.046)),[119,117,175],.73*smooth(.01,-.14,df))
        h=z
    else:
        c=mix(c,[106,94,166],sat(-z-.05)*.48)
        c=mix(c,[107,92,161],.49*sat(abs(x)**4+.8*y))
        c=mix(c,[105,96,157],.24*sat(y+.13))
        if mode=='top':return c
        c=mix(c,[99,91,155],.42*gauss(x,.59)*gauss(y-.65,.61))
        c=mix(c,[120,109,173],.51*smooth(.5,.95,z)*smooth(-.7,.3,y))
        h=(z+.38)*.42
    h+=.016*cloud+.012*sin(18*x+3*y)
    c=mix(c,[128,111,175],gauss(h-.084,.038)*.57)
    c=mix(c,mix([163,164,218],[255,222,199],sat(.46-.62*x-.295*y)),smooth(.086,.057,h))
    c=add(c,24*gauss(h-.048,.021))
    return c


def wool(p,n,thumb):
    u,v,x,y,z=p.T
    if thumb:
        c=knit((u-.5)*1.72,v*.854,n,False,False,True)
        return mod(c,.75+.25*smooth(.02,.32,v))
    angle=tau*(u-.5)
    x=np.arcsin(sin(angle))*1.05
    c=knit(x,y,n,False,0)
    back=knit(x,y,n,False,1)
    c=mix(c,back,smooth(.1,-.1,cos(angle)))
    seam=gauss(cos(angle),.053)
    c=add(c,(28*gauss(cos(angle)-.075,.062)-28*seam)*(y>-.49))
    return mix([94,38,35],c,smooth(.047,.169,v))


def pail(p,n,mode):
    if mode=='lid':
        x,y,z=p.T
        h=np.linalg.norm(p[:,:2],axis=1)
        c=snow(p-[0,0,.221],n,'lid')
        return add(c,16*gauss(h-.16,.034))
    u,v,x,y,z=p.T
    a=tau*(u-.5)
    p=p[:,2:]
    flicker=.074*noise(p,24)+.047*noise(p,79)+.026*noise(p,202)
    if mode=='inside':
        return ramp(.48*v-.13*sin(a)+.14*flicker,[(0,[49,28,49]),(.3,[85,49,60]),(.61,[170,98,63])])
    q=a+.018*sin(4*a+v*11)+.042*noise(p,9)
    dent=(gauss(a+.77,.379)+.54*gauss(a-2.25,.38))*gauss(z-.30,.065)
    q+=.36*dent
    light=.47+.31*cos(q+.67)+.078*sin(q*4+1)+.054*sin(q*8)+flicker+.065*v
    light+=.19*gauss(q+.73,.236)+.26*gauss(q-1.25,.094)+.17*gauss(q+2.33,.231)
    light+=.19*cos(35*z+.4)*dent
    c=ramp(light,[(0,[26,41,76]),(.26,[23,71,99]),(.48,[17,109,128]),(.72,[28,149,148]),(.95,[78,188,177]),(1.29,[189,226,196])])
    line=v+.003*sin(a*18)
    c=add(c,26*gauss(line-.232,.014)-29*gauss(line-.215,.012)+16*gauss(line-.867,.01)-31*gauss(line-.882,.01))
    c=add(c,43*gauss(q+.762,.042)*gauss(v-.414,.25)+31*gauss(q-1.399,.05))
    brass=ramp(light+.12*sin(37*v),[(0,[103,43,44]),(.39,[176,83,38]),(.7,[240,137,42]),(.87,[255,186,73]),(1.22,[255,247,157])])
    dist=paw(sin(a)*2.49,(v-.536)*4.29)
    c=add(c,-39*gauss(dist-.019,.032))
    c=mix(c,mix([231,141,87],[255,247,193],sat(.145+light)),smooth(.016,-.012,dist))
    c=add(c,27*gauss(dist+.039,.026))
    # Chipped enamel, small old scratches, gilt band and turned side rivets
    for aa,b,s in [(-.88,.74,.163),(.528,.239,.114),(-.64,.216,.077),(2.7,.823,.085),(-2.36,.385,.078),(1.14,.861,.056),(-1.785,.26,.11)]:
        r=(a-aa)/s
        k=(v-b+.117*(a-aa)+.015*sin(r*2))/.012
        chip=sqrt(r*r+k*k)+.45*noise(p,88)+.14*sin(r*8)
        c=add(c,gauss(chip-1,.388)*49)
        c=mix(c,[136,60,41],smooth(1.06,.44,chip))
        c=mix(c,brass,smooth(.904,.63,chip))
    riv=sqrt((cos(a)*.252)**2+((v-.358)*.423)**2)
    c=mix(c,[54,42,57],.64*gauss(riv-.034,.014))
    c=mix(c,brass,smooth(.039,.036,riv))
    c=add(c,49*gauss(riv-.033,.003)-63*gauss(riv-.019,.004)+62*gauss(riv,.012))
    edge=v+.021*noise(p,18)+.015*noise(p,81)
    trim=smooth(.138,.106,edge)+smooth(.91,.945,edge)
    c=add(c,-35*gauss(edge-.12,.024))
    c=mix(c,brass,trim)
    c=add(c,62*gauss(v-.086,.018)-52*gauss(v-.018,.024)+29*gauss(v-.932,.015))
    # Glints on the rolled metal and scattered nicks at the dent
    for ox,oy,r in [(-.97,.811,.065),(-.901,.766,.027),(.876,.157,.059),(-2.48,.224,.077),(2.81,.757,.026),(-1.99,.783,.055)]:
        w=(a-ox)/r
        h=(v-oy)/(.51*r)+.42*w
        chip=sqrt(w*w+h*h)+.39*noise(p,113)
        c=mix(c,brass,smooth(1.23,.41,chip))
    for ox,oy,r in [(-.813,.774,.081),(-.39,.096,.068),(1.23,.378,.043),(-2.167,.08,.103),(-1.52,.375,.061)]:
        w=(a-ox)/r
        h=(v-oy)/(.688*r)
        c=add(c,144*(gauss(w,.169)*gauss(h,1)+gauss(w,1)*gauss(h,.145)))
    rim=.99-.085*gauss(a+.44,.34)-.08*gauss(a-1.73,.55)-.057*gauss(a+2,.51)+.015*sin(a*15)+.023*noise(p,35)
    c=add(c,-53*gauss(v-rim+.008,.017))
    c=mix(c,mix([175,163,212],[255,230,205],sat(light+.15)),smooth(-.006,.006,v-rim))
    return c
mallows=[(-.054,-.042,.052,.347),(.062,-.036,.049,.337),(.000,.073,.051,.35)]


def cacao(p,n,mode):
    if mode=='glaze':
        u,v,x,y,z=p.T
        p=p[:,2:]
        a=tau*(u-.5)
    else:x,y,z=p.T
    brush=noise(p,53)
    grain=noise(p,201)
    d=sqrt(x*x+y*y)
    if mode=='base':
        return mix([128,40,52],[231,140,84],gauss(d-.094,.015))
    if mode=='drink':
        a=arctan2(y,x)
        light=.31+.09*brush+.177*sin(64*d+sin(a*3))+.063*grain+.18*cos(a-1)
        light+=.25*gauss(d-.118,.005)
        for i,j,r,h in mallows:
            dist=sqrt((x-i)**2+(y-j)**2)-r
            light+=.34*gauss(dist-.009,.004)-.32*gauss(dist,.009)
        c=ramp(light,[(0,[65,26,36]),(.39,[111,45,30]),(.74,[165,76,40]),(1,[245,154,78])])
        return add(c,77*gauss(light-.96,.131)+90*gauss(grain-.84,.085))
    if mode=='mallow':
        light=.65+.23*dot(n,sun)+.12*n[:,2]
        c=mix([217,116,75],[255,246,202],light)
        c=mix([134,53,31],c,smooth(.282,.305,z))
        speck=noise(p,128)
        toast=np.zeros(len(x))
        for i,j,r,h in mallows:
            dx,dy=(x-i)/r,(y-j)/r
            toast+=gauss(dx,.617)*gauss(dy,.74)
        return mix(c,[221,98,25],sat(toast+.33*speck+.28*grain)*.84)
    if mode=='handle':
        intensity=.55+.47*dot(n,sun)+.077*brush
        # Bring the handle roots back into the glaze at the join.
        v=np.interp(z,[.042,.118,.181,.239],[.157,.37,.547,.719])
        a=arctan2(x,-y)
        join=.54+.264*cos(a+.636)+.268*cos((v-.715)*pi)+.04*grain+.039*brush
        join-=.22*gauss(a-1.57,.39)*gauss(z-.151,.154)
        w=smooth(.18,.24,x)
        light=(1-w)*join+w*intensity
    else:
        light=.54+.264*cos(a+.636)+.268*cos((v-.715)*pi)+.04*grain+.039*brush
        light-=.22*gauss(a-1.57,.39)*gauss(z-.151,.154)
    c=ramp(light,[(0,[87,21,49]),(.31,[153,32,49]),(.61,[211,40,32]),(.86,[244,62,34]),(1,[255,93,43]),(1.3,[255,153,79])])
    if mode=='handle':
        return add(c,78*w*gauss(dot(n,unit(np.array([-.28,-.65,.68])))-1,.09)-46*(1-w)*gauss(v-.708,.027))
    # Fired gold foot, cream slip and a single dribble over the lip.
    q=np.arcsin(sin(a))/.538
    t=(v-.415)/.267
    df=star(q,t)
    h=abs(q)-1.626
    cross=np.minimum(np.maximum(abs(h)-.082,abs(t)-.281),np.maximum(abs(h)-.231,abs(t)-.095))
    df=np.minimum(df,cross)
    biscuit=mix([213,121,84],[255,244,193],sat(.14+light*.84))
    c=add(c,-38*gauss(df-.019,.039))
    c=mix(c,biscuit,smooth(.019,-.012,df))
    c=add(c,19*gauss(df+.046,.025)-27*gauss(v-.079,.026))
    c=mix(c,[253,165,71],gauss(v-.063,.012)*.89)
    rim=smooth(.714,.726,v)
    c=add(c,-53*gauss(v-.708,.027))
    c=mix(c,add(biscuit,28*gauss(v-.881,.064)-55*gauss(v-.99,.03)+13*brush),rim)
    c=add(c,63*gauss(v-.894,.024))
    c=add(c,gauss(a+.947,.089)*(85*gauss(v-.602,.052)+79*gauss(v-.808,.027))+36*gauss(a-1.26,.109)*gauss(v-.475,.193))
    dx=(a+.36+.018*sin(v*11))
    bottom=.997-.322*gauss(dx,.091)-.147*gauss(dx-.062,.115)
    drip=np.maximum(smooth(bottom-.021,bottom+.007,v),smooth(1.1,.864,sqrt((dx/.091)**2+((v-.646)/.051)**2)))
    chocolate=mix([100,39,30],[190,95,44],.56+.28*sin(v*22)+.065*brush)
    chocolate=add(chocolate,86*gauss(dx+.032,.014)+147*gauss(dx+.024,.021)*gauss(v-.621,.015))
    c=mix(c,chocolate,drip)
    return add(c,48*gauss(a+.704,.089)*gauss(v-.551,.128)+38*gauss(a+.618,.033)*gauss(v-.602,.051)+17*gauss(v-.898,.036))
