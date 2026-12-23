"""Paint in the space of the draped pieces. All light goes into the one sRGB map."""
import bpy, os,numpy as np
from numpy import sin,cos,pi,abs,sqrt,minimum as mn,maximum as mx,exp
from bake import expand
def sat(t):return np.clip(t,0,1)
def S(t):
    e=sat(t);return e*e*(3-2*e)
def T(x,a,b):return S((x-a)/(b-a))
def G(x,w):return exp(-(x/w)**2)
def band(x,c,w):return G(x-c,w)
def f(t):return np.asarray(t)[...,None]
def blend(a,b,t):return a+(np.asarray(b)-a)*f(sat(t))
def rgb(c):return np.array(c,dtype='f')
def box(x,y,w,h,r):return np.hypot(mx(0,abs(x)-w+r),mx(0,abs(y)-h+r))+mn(0,mx(abs(x)-w+r,abs(y)-h+r))-r
def randtex(x,y):
    return np.mod(sin(x*41.2743+y*73.893)*15319.3202,1)-.5
def grain(x,y):
    i=np.floor(x);j=np.floor(y)
    a,b=S(x-i),S(y-j)
    return ((1-a)*randtex(i,j)+a*randtex(i+1,j))*(1-b)+b*((1-a)*randtex(i,j+1)+a*randtex(i+1,j+1))
def light(p,n,ao):
    x,y,z=p
    a,b,c=n
    V= .92+.18*c-.04*a-.033*b+.07*mx(0,c-.32*a-.45*b)**3
    return V*(1-.62*ao)
def grade(c,l):
    return c*f(l)+rgb([5,1,9])*f(T(1-l,0,.44))
def initref():
    global ref
    im=bpy.data.images.load(os.path.abspath('concept.png'))
    w,h=im.size[:]
    ar=np.empty((h,w,4),dtype='f')
    im.pixels.foreach_get(ar.ravel())
    ref=255*ar[::-1,:,:3]
    bpy.data.images.remove(im)
def sample(x,y):
    x=np.clip(x-.5,0,1534);y=np.clip(y-.5,0,1022)
    i=x.astype(int);j=y.astype(int)
    return blend(blend(ref[j,i],ref[j,i+1],x-i),blend(ref[j+1,i],ref[j+1,i+1],x-i),y-j)

def gold(u):
    return blend(blend(rgb([132,57,26]),[238,146,35],u*2.1),[255,233,139],2*u-1)
def edging(c,d,t,width=.012):
    # rolled gold piping, followed by thread
    e=d/width
    c=grade(c,1-.28*band(e,0,.97)-.18*band(e,1.45,.46))
    c=blend(c,gold(.35+.54*G(e-.72,.33)+.077*sin(t*40)),T(e,1.34,1.03)*T(e,-.3,-.03))
    return blend(c,[255,216,132],band(e,1.75,.145)*T(sin(t*244),-.8,0)*.77)
def buckle(c,a,b,w,h,r,t):
    d=box(a,b,w,h,r)
    c=grade(c,1-.55*G(box(a-.004,b+.006,w,h,r),t*1.8))
    c=blend(c,gold(.47+.38*G(d-.0016,t*.5)+.13*sin(b*720+a*53)),T(abs(d),t*1.3,t*.72))
    k=box(a+w*.5,b,w*.63,t*.6,t*.5)
    return blend(c,gold(.42+.46*G(b-.001,t*.35)),T(k,.002,-.0005))
def stud(c,x,y,r):
    d=np.hypot(x,y)/r
    c=grade(c,1-.61*G(d,1.25))
    return blend(c,gold(.23+.39*G(d,.82)+.52*G(np.hypot(x+.24*r,y-.36*r),r*.36)+.33*band(d,.87,.11)),T(d,1.12,.82))
def leather(c,d,t,size=1):
    d=d/size
    c=grade(c,1-.43*G(d,.0039)+.19*band(d,.005,.0027)-.11*band(d,.011,.004))
    return blend(c,[254,180,100],band(d,.011,.00155)*T(sin(t*460/size),-.8,0)*.93)

def mantle_edge(x,y,z):
    line=1.012-.412*sqrt((x+.107)**2+.00082)+.057*T(x,.101,.32)+.028*T(y,-.043,.103)
    return (z-line)/.57

def paint(name,u,v,p,n,ao):
    x,y,z=p;nx,ny,nz=n
    L=light(p,n,ao)
    front=T(-y,0,.05)
    if name=='face':
        # Project the approved drawing onto the carved cheek and nose planes.
        X=306+x/.00239
        Y=267-(z-1.213)/.00241
        image=sample(X,Y)
        edge=60+11*G(Y-192,29)-.19*mx(Y-210,0)-.41*mx(166-Y,0)-.6*mx(Y-239,0)
        cut=abs(X-306)-edge
        ok=T(cut,2,-15)*T(Y,266,254)*T(Y,118,135)
        # Avoid picking up the edge of the hairline from the guide.
        ok*=1-T(Y,216,235)*T(image[:,0],227,161)
        ok=mx(ok,T(abs(X-306),39,28)*T(Y,247,234)*T(Y,214,222))
        ok*=1-(1-T(image[:,0],75,138))*T(Y,141,131)
        ok=mx(ok,T(Y,151,166)*T(Y,204,194)*T(abs(X-306),67,61))
        ok=mx(ok,T(Y,133,137)*T(Y,168,159)*T(abs(X-306),61,57))
        base=blend(rgb([246,155,96]),[212,85,48],.49*band(Y,214,25)*T(abs(x),.086,.182))
        c=blend(grade(base,.45+.57*L-.21*ao+.07*G(x,.096)),image*(1.023-f(.32*ao)),ok)
        shadow=T(abs(x),.149,.166)*T(z,1.358,1.423)
        hairline=mx(T(z,1.506+.063*G(x-.081,.08),1.518+.063*G(x-.081,.08)),shadow)
        hairline=mx(hairline,T(abs(x),.17,.183)*T(z,1.32,1.398))
        hairline=mx(hairline,T(abs(x),.159,.17)*T(z,1.332,1.38))
        c=blend(c,grade(rgb([93,43,30]),L),hairline)
        c=grade(c,1-.14*G(x-.115,.072)*T(z,1.434,1.51)-.08*G(x,.21)*T(z,1.277,1.215))
        return c
    if name=='jaw':
        return grade(blend(rgb([212,112,64]),[74,34,25],T(abs(u-.5),.155,.285)*v**2),L*1.12)
    if name.startswith('ear'):
        c=blend(rgb([251,143,91]),[168,57,33],T(v,.56,.87)*(.8+.12*sin(u*6.28)))
        rim=.074*cos(6.28*(u-.52))
        inner=.76+rim
        shade=.16*band(v,inner+.08,.064)-.14*band(v,inner,.055)
        return grade(c,L+.146*G(v-.47,.124)+shade)
    if name=='mane' or name.startswith('wave'):
        if name=='mane':
            t=u*8+.225*sin(v*6+u*7)+v*.53
            shine=G(v-.54+.07*sin(u*12),.23)
        else:
            nr=int(name[4:])
            t=2*u+.073*sin(v*4+nr*3.2)+.105*v
            shine=G(v-.59+.1*cos(t*2.1),.18)
        waves=cos(2*pi*t)
        line=cos(t*2*pi*4+.6*sin(t*13+v*4))*.045+cos(2*pi*9*t-v)*.023
        c=rgb([105,49,32])*f(.96+.147*waves+line*1.32-.235*G(waves+1,.122)+.174*shine)
        c+=rgb([46,29,16])*f(shine*(.43+.39*waves+.16*cos(t*32+.8*v))*(.54+.46*mx(0,nz)))
        c=grade(c,(L-.56)*1.29+.478-.114*G(v,.16)+.048*band(v,.72,.29))
        glint=G(waves-.68,.21)*shine*.23+G(waves-.92,.08)*shine*.15
        c+=rgb([42,25,14])*f(glint)
        if name=='mane':
            c=grade(c,1-.31*T(v,.54,.83))
            c=blend(c,rgb([66,29,21]),T(v,.61,.78)*.51)
        else:
            c=blend(c,grade(rgb([68,29,21]),L*.91),T(v,.305,.04)*.92)
        return c
    if name=='beret':
        base=blend(rgb([34,50,129]),[65,103,207],.51+.38*nz+.09*cos(u*26))
        c=grade(base,L+.065*cos(12*pi*u+.95*sin(v*8))*G(v-.28,.29))
        c=blend(c,grade(rgb([38,36,73]),L+.16*band(v,.945,.012)-.2*band(v,.91,.011)),mx(T(v,.865,.894),T(v,.07,.048)))
        # The winged mail pin is painted across the front roll.
        X=218+(x+.148)/.00203
        Y=83-(z-1.667)/.00203
        pin=sample(X,Y)
        sel=T(pin[:,0]-pin[:,2],35,87)*T(pin[:,0],111,158)*T(abs(X-216),47,42)*T(abs(Y-82),44,40)*front
        sh=sample(X-1.7,Y-2.6)
        c=grade(c,1-.65*T(sh[:,0]-sh[:,2],40,91)*T(abs(X-216),48,43)*T(abs(Y-82),47,42)*front)
        return blend(c,pin,sel)
    if name=='cape':
        # Deep madder underpaint beneath cinnabar ridges.
        l=.955+.168*nz-.088*nx-.57*ao-.095*G(v-.154,.05)-.089*(v-.65)**2
        phase=(u-.5)*2
        rip=cos(pi*(phase*4.72+.15*sin(phase*5+v*4)+v*.6))
        c=blend(rgb([172,31,28]),[243,65,44],.44+.334*rip+.165*sin(v*4.8)+.15*ny)
        c=grade(c,l+.053*cos(15*pi*u+v*3)+.04*G(rip-1,.16))
        c=grade(c,1-.17*band(v,.89+.012*sin(u*41),.039)+.054*band(rip,.89,.19))
        cowl=z-1.0-.084*(x/.228)**2
        shoulder=grade(rgb([211,41,31]),1+.206*G(cowl-.032,.022)-.235*G(cowl,.009)-.16*G(cowl-.066,.016)-.18*ao)
        c=grade(c,1-.335*G(cowl+.005,.023))
        c=blend(c,shoulder,T(cowl,-.008,.002)*T(abs(x),.24,.17))
        c=edging(c,mn(.941-v,mn(u,1-u)),u+.55*v,.02)
        c=grade(c,1-.37*T(v,.942,.98)+.048*band(v,.54,.24)*G(rip-.98,.11))
        # Winged seal, placed in model space so the emblem spans the pleats.
        X=1246-x/.00197;Y=423-(z-.824)/.00197
        stamp=sample(X,Y)
        mask=mx(T(stamp[:,1]-stamp[:,2],34,64)*T(stamp[:,1],60,118),T(np.hypot(X-1246,Y-436),42,37))
        around=T(abs(X-1246),107,100)*T(abs(Y-425),64,56)
        sh=sample(X+2,Y-5)
        drop=mx(T(sh[:,1]-sh[:,2],19,46)*T(sh[:,1],56,108),T(np.hypot(X-1246,Y-441),46,37))
        c=grade(c,1-.45*around*drop)
        return blend(c,stamp*f(1.018+.032*rip),mask*around)
    if name=='coat':
        c=grade(rgb([250,161,26]),L+.068*sin(u*67-v*6)+.04*sin(u*101+v*17)-.12*band(v,.292,.031))
        d=x+.01-.043*mx(0,.72-z)
        c=grade(c,1-.42*G(d,.008)*front+.103*G(d+.011,.007)*front)
        c=blend(c,[53,35,43],T(.69-z,.015,.13)*T(.13*(.696-z)-abs(d),-.002,.001)*front)
        c=leather(c,(v-.036)*.49,u*1.12)
        c=grade(c,1-.53*T(v,.033,0))
        belt=grade(rgb([102,53,34]),L+.1*band(v,.38,.023))
        belt=leather(belt,(.051-abs(v-.354))*.63,u*.95,.72)
        belt=blend(belt,[55,28,19],G((np.mod(x+.019,.038)-.019),.004)*band(v,.354,.012))
        c=blend(c,belt,T(abs(v-.354),.062,.049))
        c=blend(c,buckle(c,x,(v-.354)*.56,.039,.031,.009,.0065),front)
        # Tooled shoulder strap with a cast rectangular slider
        a=(x+.806*(z-.863)-.019)*.779;b=(z-.876-.806*x)*.779
        strap=grade(rgb([149,79,44]),L+.08*G(a,.018))
        strap=leather(strap,.028-abs(a),b,.7)
        st=front*T(z,.678,.701)
        c=grade(c,1-.41*band(a+.006,0,.035)*st)
        c=blend(c,strap,T(abs(a),.03,.026)*st)
        c=blend(c,buckle(c,a,b-.007,.032,.026,.006,.005),st)
        scarf=grade(rgb([219,46,33]),L+.12*band(v,.838,.019)-.28*band(v,.876,.015)+.105*band(v,.917,.018)-.09*band(v,.955,.018))
        d=mantle_edge(x,y,z)
        e=d
        scarf=grade(scarf,1+.068*band(e,.05,.022)-.108*band(e,.104,.024))
        scarf=edging(scarf,e,u,.022)
        c=grade(c,1-.42*G(e+.003,.034)-.18*G(x-.126,.05)*G(z-.649,.104)*front)
        c=blend(c,scarf,T(e,-.006,.005))
        c=blend(c,grade(rgb([224,131,22]),L),T(v,.953,.963))
        return blend(c,grade(rgb([235,140,81]),L-.116*T(v,.981,1)),T(v,.972,.984))
    if name.startswith('leg'):
        # indigo wool, turned leather cuff, polished cap toe, stacked sole
        a=(u-.5)*2*pi
        pants=grade(rgb([58,51,64]),L+.116*cos(5*a+v*30)-.18*G(v,.102)+.095*band(v,.321+.028*sin(a*2),.016))
        pants=leather(pants,.28*(u-.747),v*.48,.63)
        k=blend(rgb([125,59,32]),[175,90,45],.24+.4*G(v-.535,.068)+.37*G(v-.837,.078))
        boot=grade(k,L+.18*band(v,.59,.023)-.3*band(v,.635,.02)+.09*cos(a*3)*band(v,.544,.041))
        boot=leather(boot,(.606-v)*.76,u*.65,.98)
        boot=leather(boot,(v-.485)*.78,u*.64,.82)
        d=(v-.738)*.8-.024*cos(a)
        boot=leather(boot,d,u*.52,.95)
        boot=grade(boot,1-.25*G((1-abs(cos(a))),.006)*T(v,.64,.724)*T(v,.892,.798))
        boot=grade(boot,1-.168*band(v,.67+.025*cos(a*1.6),.012)+.144*band(v,.685+.025*cos(a*1.6),.011))
        boot+=rgb([74,56,33])*f(band(v,.82,.031)*G(a+.22,.58))
        boot=grade(boot,1-.147*band(v,.785-.047*cos(a),.008)*T(cos(a),-.31,.5))
        boot=grade(boot,1+.13*band(v,.794-.047*cos(a),.007)*T(cos(a),-.31,.5))
        boot=grade(boot,1+.164*G(a+.46,.355)*band(v,.526,.066)-.18*band(v,.902,.025))
        streak=G(v-.825+.017*a,.005)*G(a+.43,.19)+.79*G(v-.842+.041*a,.004)*G(a+.37,.085)
        boot+=rgb([32,24,16])*f(streak)
        boot=grade(boot,1+.103*band(v,.563+.022*sin(3*a),.018)-.14*band(v,.642,.016)+.073*cos(3*a-.35)*band(v,.831,.083))
        sole=grade(rgb([75,42,32]),L+.32*band(v,.926,.009)-.22*band(v,.971,.014)+.081*cos(a*14)*T(v,.936,.967))
        boot=leather(boot,(.916-v)*.61,u*.76,.89)
        boot=blend(boot,sole,T(v,.908,.922))
        return blend(pants,boot,T(v,.469,.485))
    if name.startswith('sole'):
        return grade(rgb([67,39,29]),.87+.11*cos(v*62)+.09*sin(u*16))
    if name.startswith('finger'):
        sk=grade(rgb([251,158,95]),.97*L+.078*G(v-.45,.14)-.095*G(v-.62,.044))
        nail=box(u-.24,v-.775,.081,.106,.048)
        return blend(sk,grade(rgb([255,185,137]),L+.06),T(nail,.024,-.033))
    if name.startswith('arm') or name.startswith('thumb'):
        glove=name.endswith('L')
        if name=='armR':v=v*302/350
        skin=rgb([251,161,98])
        if name.startswith('thumb'):
            return grade(rgb([143,73,42]) if glove else skin,L+.065*band(v,.64,.133))
        a=(u-1/3)*2*pi
        c=grade(rgb([247,159,24]),L+.087*sin(a*4+v*13)+.074*cos(13*a-v*28)*G(v-.252,.102)-.18*band(v,.342,.021))
        c=leather(c,(.452-v)*.6,u*.49,.68)
        # Shoulder part of the short mantle
        mantle=grade(rgb([212,41,28]),L+.116*band(v,.115,.064))
        d=mantle_edge(x,y,z)
        mantle=edging(mantle,d,u,.024)
        c=blend(grade(c,1-.34*band(d,-.006,.026)),mantle,T(d,-.007,.006))
        if glove:
            hand=grade(rgb([132,67,38]),L+.12*band(v,.673,.029)-.21*band(v,.617,.021)+.14*band(v,.8,.069))
            cuff=grade(rgb([157,80,43]),L+.18*band(v,.441,.026)-.12*band(v,.569,.023)+.156*G(a-.41,.61))
            cuff=edging(cuff,.582-v,u,.019)
            cuff=leather(cuff,(v-.41)*.65,u*.6,.82)
            cuff=stud(cuff,(u-.477)*.56,(.529-v)*.64,.013)
            hand=blend(hand,cuff,T(v,.606,.582))
            hand=leather(hand,(v-.724)*.56,u*.3,.81)
            patch=box((u-.587)*.395,(v-.808)*.57,.043,.036,.022)
            hand=grade(hand,1+.204*T(patch,.005,-.01))
            hand=leather(hand,-patch,u*.55+v*.41,.67)
            c=blend(c,hand,T(v,.39,.409))
        else:
            hand=grade(skin,L-.095*band(v,.724,.035)+.057*band(v,.816,.052))
            c=blend(c,hand,T(v,.456,.475))
        if not glove:return c
        across=cos(a)
        for i in [-.48,0,.48]:
            k=across-i-.096*sin((v-.88)*12)*sin(a)
            c=grade(c,1+(.165*G(k-.14,.118)-.48*G(k,.094))*T(v,.825,.902))
        c=grade(c,1-.09*G(v-.895,.008)*G(abs(sin(a))-1,.38)+.093*G(v-.913,.015))
        return c
    if name=='loop':return leather(grade(rgb([133,68,37]),L),.19*(.17-abs(u-.5)),v*.135,.53)
    if name=='bag':
        c=grade(rgb([129,66,39]),L+.13*band(v,.653,.19)+.07*cos(25*u)-.31*band(v,.421,.052))
        d=mn(.822-v,.151-abs(u-.5))
        c=leather(c,d*.372,(u+v)*.44,.81)
        flap=grade(rgb([163,86,48]),L+.19*G(v-.262,.088))
        flap=leather(flap,mn(.38-v,.173-abs(u-.5))*.41,(u+v)*.48,.85)
        c=blend(c,flap,T(v,.406,.377))
        c=stud(c,(u-.5)*.86,(.306-v)*.529,.016)
        c=grade(c,1-.187*G(abs(u-.5)-.198,.012)+.129*G(abs(u-.5)-.18,.011))
        c=grade(c,1+.109*band(v,.195,.023)-.14*band(v,.402,.021)+.065*band(abs(u-.5),.165,.012))
        c+=rgb([26,17,12])*f(band(v,.248,.038)*G(u-.423,.079))
        return c
    raise ValueError(name)
def atlas(boxes,attr):
    initref()
    pixels=np.zeros((1024,1024,3),dtype='f')
    mask=attr[:,:,7]>.5
    for name,(a,b,w,h) in boxes.items():
        region=np.s_[b:b+h,a:a+w]
        j,i=np.nonzero(mask[region])
        if len(i)==0:continue
        p=attr[region][j,i,:3].T
        n=attr[region][j,i,3:6].T
        n=n/mx(.01,np.linalg.norm(n,axis=0))
        ao=attr[region][j,i,6]
        c=paint(name,(i+.5)/w,(j+.5)/h,p,n,ao)
        graininess=1.2 if name=='face' else (6.2 if name.startswith(('leg','bag','arm')) else 3.7)
        brush=grain((i+j*.47)/4.4,(j-i*.32)/1.75)+grain(i/9,j/8)*.79+grain(i/19,j/25)*.61+1.08*randtex(i,j)
        pixels[region][j,i]=c+graininess*f(brush)
    return expand(pixels,mask,9)
