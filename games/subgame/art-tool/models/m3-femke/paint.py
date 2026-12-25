import bpy,numpy as np,os
from math import pi
from numpy import sin,cos,exp,abs,sqrt,maximum as mx,minimum as mn
from bake import surface_bake,expand
def load(path):
    im=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    w,h=im.size;buf=np.empty(w*h*4,dtype='f')
    im.pixels.foreach_get(buf)
    bpy.data.images.remove(im)
    return buf.reshape(h,w,4)[::-1,:,:3].copy()*255.
def save(a,path,quality=87):
    h,w=a.shape[:2]; im=bpy.data.images.new('Gouache',width=w,height=h,alpha=False)
    im.colorspace_settings.name='sRGB'
    b=np.ones((h,w,4),dtype='f');b[:,:,:3]=np.clip(a[::-1,:,:3]/255,0,1)
    im.pixels.foreach_set(b.ravel());im.filepath_raw=os.path.abspath(path)
    if path.endswith('.jpg'):
        sc=bpy.context.scene;s=sc.render.image_settings;s.file_format='JPEG';s.quality=quality;s.color_mode='RGB'
        im.file_format='JPEG';im.save(quality=quality)
    else:im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
def sample(a,x,y):
    h,w=a.shape[:2]
    x=np.clip(x,0,w-1.001);y=np.clip(y,0,h-1.001)
    i=x.astype(int);j=y.astype(int);u=(x-i)[...,None];v=(y-j)[...,None]
    return (1-v)*((1-u)*a[j,i]+u*a[j,i+1])+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def mix(a,b,t):return a+(np.asarray(b)-a)*t[...,None]
def mul(a,t):return np.asarray(a)*t[...,None]
def g(u,w=1):return exp(-(u/w)**2)
def norm(u):return u-np.floor(u)
def rep(u):return norm(u+.5)-.5
def light(nx,ny,nz,ao):
    return .91+.17*(-.55*nx-.36*ny+.82*nz)-.46*ao
def head(tag,u,v,x,y,z,nx,ny,nz,ao):
    from form import K
    X=x/K;A=abs(X);D=y/K+1266;H=688-(z-1.185)/K
    if tag=='bun':
        # Spiral curls wrap across the back of the knot, then tuck underneath.
        a=(u-.5)*2*pi-.77*v
        r=np.interp(v,[0,.227,.475,.716,.876,1],[.55,.92,1,.8,.48,0])
        swirl=a-2.6*v
        pattern=sample(face,1582+116*r*sin(a-.15),619-108*r*cos(a-.15))
        band=rep((swirl+.09*sin(a*3))*3/(2*pi))
        bump=1.18+.24*sin(6.28*band)-.32*g(band+.28,.11)-.35*g(v-.056,.161)-.29*g(v-1,.12)
        paint=mul(pattern*[.77,.8,.89]+[3,2,6],bump*(1.02+.19*nz-.36*ao))
        return mix(paint,[30,19,26],.88*sm(.235,.03,v))
    # Portrait paint and a second projection for the round of the face.
    # Register temple curls before fading the two views together.
    side=sm(1062,1168,D)*sm(118,229,A)*sm(315,412,H)
    hx=X*(1-.031*sm(161,242,A))+486-7*sm(130,233,A)
    hy=H+sm(235,420,H)*sm(480,400,H)*X*.023
    # one questioning brow
    hy+=g(H-261,56)*(29*g(A-53,57)-13*g(X-123,59)+8*g(X+113,85))
    ey=g(A-106,80)*g(H-369,48)
    hx-=(X-107*np.sign(X))*.118*ey+6*np.sign(X)*g(A-99,51)*g(H-372,34)
    hy-=(H-371)*.148*ey
    hx+=np.sign(X)*sm(208,295,A)*sm(440,360,H)*26
    bound=np.interp(H,[60,115,184,265,360,420],[571,612,687,755,802,819])
    hx-=np.logaddexp(0,(hx-bound)*.035)/.038
    hx=mx(hx,np.interp(H,[66,145,235,333,441],[352,201,110,76,63]))
    # Avoid projecting the underside shadow back up onto the cheek.
    hx-=np.sign(X)*sm(566,655,H)*sm(94,184,A)*34
    front=sample(face,hx,hy)
    # Soft chestnut lid with short smiling creases, light in both irises
    lids=sm(95,34,front[:,0])*sm(145,184,A)*g(H-377,23)
    front=mix(front,[155,70,42],lids*.89)
    lids=sm(80,30,front[:,0])*sm(29,43,A)*sm(183,148,A)*g(H-340,19)
    front+=mul([38,20,11],lids)
    front+=mul([13,11,8],ey)
    front+=mul([35,28,18],ey*sm(99,165,front[:,0]))
    front+=mul([110,113,112],g(hx-np.where(X>0,591,392),5.8)*g(hy-np.where(X>0,360,365),5.9))
    sx=mx(1087,mn(D+6,1235))
    prof=sample(face,sx,H)
    c=mix(front,prof,side)
    # Draw the silver over the ear then carry it back over the dark wave
    crest=sm(273,186,H)
    fr=sm(1038,1138,D-36*sm(240,330,H))*sm(478,399,H)
    fr+=(sm(208,309,A)-fr)*crest*sm(1254,1160,D)
    sy=H-26*np.logaddexp(0,(H-394-.19*(D-1180))/27)
    sx=mx(D+68,1160)
    sx+=(1198+.91*(A-249)-sx)*sm(1254,1140,D)*sm(336,223,H)
    sx+=np.logaddexp(0,(np.interp(H,[80,120,210,275,393],[1200,1140,1089,1080,1085])-sx)/23)*23
    sy=50+sy*.84
    c=mix(c,sample(face,sx,sy),fr)
    c=mul(c,1-.21*sm(171,77,H))
    back=sample(face,1470+.43*(D-1360)+22*sin(.018*H),205+H*.39+X*.12)
    c=mix(c,back,mx(sm(1365,1470,D),sm(1220,1357,D)*sm(387,458,H)))
    # wrap jaw around into neck, without projecting background or an ear
    jaw=sm(1218,1307,D+mx(H-578,0)*.23)*sm(511,615,H)
    dark=sample(face,1490+(.2*(D-1350)),520+(H-630)*.58)*.81
    c=mix(c,dark,jaw*sm(1480,1335,D))
    nape=sm(628,692,H-.22*(D-1200))*sm(1450,1315,D)
    c=mix(c,sample(face,1253+(D-1190)*.47,mn(814,731+.59*(H-688))),nape)
    c=mix(c,[114,56,44],sm(671,702,H)*sm(1230,1130,D)*.83)
    c=mix(c,[157,75,49],sm(699,790,H))
    if tag.startswith('ear'):
        # Radial unwrap round the helix, lobe and concha. Allow the root
        # to go into the hair and skin colors at the attachment.
        a=u*2*pi
        rr=np.interp(v,[0,.38,.74,.96,1],[0,.55,.94,1,1])
        sx=1330-66*rr*cos(a)+11*rr*sin(a)
        sy=510-78*rr*sin(a)+6*rr*cos(a)
        ear=sample(face,sx,mn(532+mx(sx-1319,0)*.64,sy))
        e=.7*(A-294)+.71*(D-1247)
        f=H-548
        ear=mix(ear,sample(face,1328+.71*(D-1262)+.5*(A-296),mn(H+7,530)),sm(.49,.265,v))
        ear=mix(ear,[172,79,45],sm(521,564,sy)*.66)
        stud=g(e,22)*g(f,21)
        ear=mul(ear,1+.12*g(v-.721,.125)-.32*sm(.748,1,v)-.42*stud)
        ear=mix(ear,sample(face,1300+.94*e,565+f),sm(.31,.48,stud))
        c=mix(c,ear,sm(.995,.777,v))
    # dark umber with cooler violet in the shadows
    c=c*[.749,.798,.883]+[6,1,5]
    c=mix(c,[30,19,26],.73*sm(1478,1566,D)*sm(328,421,H))
    c=mix(c,[123,57,45],sm(709,756,H))
    return mul(c,1-.245*ao+.045*nz-.055*nx)
def straw(u,v,x,y,z,nx,ny,nz,ao):
    a=(u-.5)*pi*2
    # braided plait spirals
    t=np.interp(v,[0,.204,.23,.48,.58,1],[0,10,11,21,24,34])+.08*sin(6*a)
    p=rep(t)
    weave=sin(2*pi*(norm(u*76)-abs(p)*.71))
    bright=1-.26*g(abs(p)-.49,.066)+.072*sin((p+.25)*6.28)+.102*weave+.045*weave**3+.035*sin(6.28*t*.2)
    bright*=light(nx,ny,nz,ao)*(.72+.36*sm(.194,.232,v))
    c=mul([247,174,73],bright)
    band=sm(.466,.478,v)*sm(.622,.61,v)
    red=mul([222,54,45],light(nx,ny,nz,ao)*(1-.23*g(v-.475,.018)+.115*sin(v*85+sin(a*5)*1.4)))
    red=dash(red,v-.598,u,79,.0039,[255,143,89])
    c=mul(c,1-.26*g(v-.473,.027))
    return mix(c,red,band)
def weave(u,v):
    return 1+.012*sin(1165*u+sin(v*154))+.012*sin(649*v+sin(u*113))+.008*sin(113*u+v*45)
def dot(u,v,w,h):
    return sm(1.12,.73,(u/w)**2+(v/h)**2)
def shadow(c,mask,amount=.3):return mul(c,1-mask*amount)
def line(c,d,width,col):
    return mix(c,col,sm(width+.002,width-.002,abs(d)))
def dash(c,d,u,n=64,b=.005,col=[255,189,83]):
    return mix(shadow(c,g(d-.004,b*1.32)*g(rep(n*u),.32)),col,sm(b+.003,b-.003,abs(d))*sm(.39,.265,abs(rep(u*n))))
def cloth(tag,u,v,x,y,z,nx,ny,nz,ao):
    a=2*pi*(u-.5)
    f=light(nx,ny,nz,ao)
    if tag=='skirt':
        hem=.706-.023*sin(a*11+.8)-.014*sin(a*3)
        tone=sm(.63,.80,v)
        c=mix([24,156,154],[17,84,106],tone)
        c=mix(c,[8,93,117],sm(hem-.004,hem+.004,v))
        c=line(c,v-hem-.012,.003,[90,180,175])
        # short rising breakers with linked tails
        u0=norm(10*u+.32)
        d=v-.718+.046*sin(u0*2*pi-1.34+.7*sin(6.28*u0-2.65))
        size=.0075+.018*g(u0-.414,.172)
        c=shadow(c,g(d-size-.003,.009),.26)
        c=mix(c,[254,232,183],sm(size+.004,size-.003,abs(d)))
        c=mix(c,[255,237,198],dot(rep(u0-.514),v-.666,.092,.024))
        c=mix(c,[254,232,183],dot(rep(u0-.573),v-.678,.045,.02))
        for xx,yy,r in [(.57,.609,.03),(.66,.63,.024),(.704,.66,.018),(.127,.739,.031)]:
            c=mix(c,[254,229,169],dot(rep(u0-xx),v-yy,r,r*.43))
        c=dash(c,v-.839-.003*sin(8*a),u,81,.007)
        c=line(c,v-.863,.003,[12,59,75])
        c=mul(c,1+.1*g(v-.875,.014)-.33*sm(.873,.899,v))
        t=a*8+.49+sin(a*3)*.4+cos(a*4+.5)*v*.42
        folds=1+.16*cos(t)-.23*g(rep(t/(2*pi)-.5),.105)+.072*sin(t*2+.6)+.05*sin(5*a-v*3)
        # second tier of gathering folds, tapering below the belt
        folds+=.094*sin(19*a+sin(a*6-v*4))*g(v-.14,.23)
        folds+=.048*sin(3*a+v*6)-.015*cos(41*a-v*14)
        folds-=.186*g(v,.13)
        folds-=.13*g(rep(17*u+sin(a*3)*.41),.083)*g(v,.34)
        c=mul(c,folds*(.923+.6*(f-.94))*(1-.55*sm(.889,.995,v)))
        return mul(c,weave(u,v))
    if tag=='dress':
        v=v*.86
        t=12*a+1.32*sin(6*a+v*4.5)+v*3
        c=mul([23,155,157],1+.08*cos(t)+.035*sin(t*2)-.136*g(rep(t/(2*pi)),.094)+.045*cos(a*5))
        c=mul(c,1-.284*g(v-.24,.072)-.18*g(v-.646,.065)-.18*g(v-.829,.057)+.08*g(v-.404,.09))
        c=shadow(c,g(x,.004)*sm(0,-.07,y))
        p=v+.009*sin(a*3+.04)+.005*cos(a*6)
        sash=mul([255,237,205],1-.141*g(p-.738-.017*sin(a*2+.6),.009)-.132*g(p-.783-.014*sin(a),.007)+.061*sin(p*100+cos(a*3)))
        sash=mul(sash,1-.16*g(v-.659,.012)-.24*g(v-.816,.02))
        sash=dash(sash,v-.683,u,53,.003,[211,154,94])
        c=mix(c,sash,sm(.637,.649,v)*sm(.863,.857,v))
        collar=mul([252,242,216],1+.044*sin(14*a+v*11)-.09*g(v-.187,.018))
        collar=line(collar,v-.137,.012,[18,121,127]);collar=line(collar,v-.113,.0033,[235,169,80])
        collar=dash(collar,v-.159,u,54,.003,[255,226,160])
        c=mix(c,collar,sm(.211,.201,v))
        # neckline
        d=.033+.113*mx(1-abs(u-.5)*10,0)**2
        neck=mul([150,69,51],.82+.18*sm(.025,.09,v))
        neck=mix(neck,[124,59,45],sm(.087,0,v))
        neck=mul(neck,(1-.24*ao+.045*nz-.055*nx)/f)
        c=mix(c,neck,sm(d+.004,d-.005,v))
        # sailor's knot with two short leaves
        r=sqrt(x*x+((z-.996)*1.04)**2)
        knot=[255,227,183]
        c=shadow(c,g(r-.034,.014)*sm(.005,-.15,y),.54)
        for sign in [-1,1]:
            l=(.993-z)/(.096 if sign<0 else .078)
            w=(x*sign-.062*l)/(.023 if sign<0 else .021)
            m=sm(.1,.8,sin(l*pi)*12)*sm(0,.02,l)*sm(1,.97,l)*sm(0,-.16,y)
            c=shadow(c,m*g(w,.984))
            c=mix(c,mul(knot,.97+.092*sin(w*3)-.14*g(w-.05,.25)),m*sm(.2,-.03,abs(w)-mx(0,sin(l*pi))**.62))
        painted=sample(concept,309+x*405,381+(.996-z)*408)
        c=mix(c,painted*1.14,sm(.037,.03,r)*sm(-.04,-.17,y))
        c=mul(c,1+.11*g(x+.009,.018)*g(z-.998,.017)*sm(-.04,-.17,y))
        return mul(c,f*weave(u,v))
def skin(x,y,z,nx,ny,nz,ao):
    l=.46+.3*nz-.31*nx-.22*ny-.51*ao
    c=mix([90,36,37],[190,94,63],sm(-.42,1.38,l))
    return c+mul([22,15,8],g(l-.96,.24))
def limbs(tag,u,v,x,y,z,nx,ny,nz,ao):
    f=light(nx,ny,nz,ao)
    s=skin(x,y,z,nx,ny,nz,ao)
    if tag.startswith('arm'):
        t=u*2*pi*5+sin(v*9+u*18)*.72
        c=mul([24,155,152],1+(.112*cos(t)+.051*sin(2*t+.4)-.135*g(rep(t/(2*pi)+.54),.105))*sm(0,.18,v))
        c=mul(c,1-.264*g(v-.306,.041)+.083*g(v-.2,.076))
        c=shadow(c,g(rep(u-.5),.016),.2)
        c+=mul([14,19,11],g(rep(t/(2*pi)-.133),.139)*g(v-.22,.097))
        c=shadow(c,g(rep(9*u+.15*sin(6.28*u*3+v*13)),.13)*g(v-.278,.06),.19)
        cuff=mul([82,174,159],1-.26*g(v-.331,.019)-.25*g(v-.462,.026)+.076*sin(v*58+sin(u*18))+.053*g(v-.407,.032))
        cuff=line(cuff,v-.451,.004,[33,91,90])
        cuff=dash(cuff,v-.438,u,29,.004,[212,214,141])
        for sign in [-1,1]:
            a=rep(u-.498)
            k=a+sign*.702*(v-.365)
            m=sm(.044,.032,abs(a))
            cuff=shadow(cuff,m*g(k,.016),.47)
            cuff=mix(cuff,[255,183,54],sm(.012,.004,abs(k))*m)
        c=mix(c,cuff,sm(.322,.33,v))
        s=mul(s,1-.35*g(v-.493,.054)-.078*g(v-.793,.012))
        return mix(mul(c,(.32+.68*f)*weave(u,v)),s,sm(.478,.491,v))
    if tag.startswith('f') or tag.startswith('thumb'):
        du=rep(u-(.08 if tag.startswith('thumb') else .61))
        c=mul(s,1-.092*g(v-.35,.063)-.116*g(v-.565,.032)-.064*g(v-.49,.036)+.082*g(v-.815,.135))
        c=shadow(c,g(du,.17)*g(v-.76,.107),.22)
        c=mix(c,mul([209,118,92],1+.09*sin(v*49)),.76*dot(du,v-.777,.119,.107))
        c+=mul([38,26,22],g(du+.04,.051)*g(v-.827,.057))
        return c
    # warm waxed leather
    a=(u-.5)*2*pi
    toe=cos(a);q=rep(u-.5)
    c=mul([159,76,42],.862+.28*g(v-.564,.105)*g(q,.22)+.083*sin(5*a+v*8))
    c+=mul([55,43,22],g(x-np.sign(x)*.116,.052)*g(y+.179,.058)*g(v-.56,.085))
    # Wear across the turned toes and polishing marks above the welt
    c+=mul([42,33,21],g(v-.612,.047)*g(q+.06,.107))
    scuff=g(rep(u*31+v*22+.2*sin(62*u)),.102)*g(v-.629,.022)*g(q,.18)
    c+=mul([52,45,34],scuff)
    c=line(c,v-.513,.009,[97,43,28]);c=dash(c,v-.532,u,32,.006,[231,159,81])
    c=shadow(c,g(rep(u),.02))
    c=dash(c,abs(rep(u))-.035,v,17,.005,[237,160,79])
    c=mul(c,1-.26*g(v-.709,.025))
    c=dash(c,v-.679,u,30,.008)
    c=mix(c,mul([67,36,33],1+.25*g(v-.762,.026)-.28*g(v-.842,.025)+.121*sin(37*a)),sm(.715,.73,v))
    c=line(c,v-.74,.008,[190,101,49])
    strap=v-.362+.034*toe
    c=shadow(c,g(strap-.06,.043),.39)
    c=mix(c,mul([184,92,50],1+.16*sin(strap*54)),sm(.054,.045,abs(strap)))
    c=line(c,abs(strap)-.043,.005,[231,142,73])
    b=abs(q-.223)
    c=line(c,mx(b-.044,abs(strap)*.64-.039),.009,[254,179,70])
    s=mul(s,.74+.29*g(v-.183,.12))
    return mix(s,mul(c,f),sm(.28,.293,v+.021*toe))

def rigging(tag,u,v,x,y,z,nx,ny,nz,ao):
    f=light(nx,ny,nz,ao)
    if tag=='net':
        # perspective of the mesh changes as the hanks gather and spread
        U=u*8+.095*sin(v*33+u*7)
        V=v*14+.24*sin(u*24+v*11)+.12*cos(v*13)
        c=mul([50,67,91],1+.26*cos(u*2*pi*3+.3*sin(v*23))+.1*sin(V*1.87))
        for t in (1,-1):
            d=rep(U+V*t)
            bright=1+.16*cos(109*u+v*437)-.22*sin(d*17)
            c=shadow(c,g(d-.12,.085),.48)
            c=mix(c,mul([157,175,181],bright),sm(.164,.055,abs(d)))
        c=mix(c,[189,184,153],dot(rep(U+V),rep(U-V),.136,.157))
        for j,q in enumerate([.035,.246,.4,.603]):
            k=u-q+sin(v*18+q*9)*.011
            r=.033 if j==1 else .025
            d=k/r
            c=shadow(c,g(d-1,.85),.61)
            a=rep(v*91-d*.249)
            bright=1.08-.29*d*d-.1*d-.25*g(a-.29,.14)+.118*sin(2*pi*a)
            col=[255,183,90] if j==1 else [130,150,174]
            c=mix(c,mul(col,bright),sm(1.1,.8,abs(d)))
        c=mul(c,(1-.36*sm(.7,.78,u))*(.9+.19*cos(u*30+.4*sin(v*6))+.052*sin(u*60)))
        return mul(c,1+.68*(f-1))
    if tag.startswith('float'):
        cork=tag=='float0'
        t=(u-.5)*2*pi
        col=[250,166,83] if cork else [246,67,43]
        radial=np.interp(v,[0,.162,.31,.59,.812,1],[1,.62,1,1,.72,0])
        K=radial*cos(t);L=radial*sin(t)
        c=mul(col,.97-.116*K+.10*L-.26*L**2)
        if cork:
            c=mul(c,1+.124*sin(t*15)*sin(v*81)-.4*g(rep(u*24+sin(v*48)*.36),.18)*g(rep(v*11+cos(t*2)*.48),.16))
            c=shadow(c,g(abs(K)-.72,.064),.32)
        else:
            mark=(z-(.914 if tag=='float1' else .537))/.05+.16*L
            c=shadow(c,g(mark,.086),.48)
            c=mix(c,[255,193,133],sm(.091,.039,abs(mark-.074)))
            c=shadow(c,g(K-.656,.076),.3)
            salt=g(rep(u*24+sin(v*23)*.45),.124)*g(rep(v*14+cos(t*6)*.48),.15)
            c=mix(c,[255,217,159],salt*.77)
        c=mul(c,1-.41*sm(.53,.04,v))
        c+=mul([90,85,65],g(K+.44,.18)*g(L-.32,.27)*sm(.3,.68,v))
        # keep the golden cord running out of the base of the float
        c=mix(mul([183,118,57],1+.215*sin(167*v+u*23)),c,sm(.15,.206,v))
        return mul(c,f)
    if tag=='knot':return mul([210,41,27],f*(1+.12*sin(u*19)))
    if tag=='bow':
        p=sin(u*6*pi+sin(v*6))*.5+.5
        fold=g(abs(v-.5)-.152,.12)
        c=mul([235,51,40],.88+.22*p-.29*g(abs(v-.5)-.102,.05)+.21*sin(u*30+v*7.1)*fold)
        c=mix(c,mul([250,71,48],.96+.14*sin(v*100)+.09*cos(12*u)),sm(.078,.058,abs(v-.5)))
        c=dash(c,abs(v-.5)-.384,u,21,.01,[255,157,83])
        return mul(c,1.13*f)
    if tag=='ends':
        p=sin(u*20+v*3)
        c=mul([255,239,207],.94+.129*p-.066*sin(u*39)-.27*g(v-.338,.056))
        c=mix(c,mul([253,232,195],1+.11*sin(u*33-v*11)-.174*g(v-.164+.047*sin(2*pi*u),.032)),sm(.32,.289,v))
        p=rep(u-.516)-.032*sin(v*6.2)
        c=mul(c,1-.26*g(p,.031)*sm(.32,.54,v))
        c=dash(c,v-.897,u,17,.009)
        return mul(c,f)
    if tag=='shuttle':
        # burnished wooden netting shuttle with yarn around the spindle
        a=abs(rep(2*u))
        c=mul([208,111,43],.95+.115*sin(60*u+v*3)+.079*cos(u*137+sin(v*14)))
        c=line(c,a-.215,.031,[255,185,69])
        c=mix(c,[68,34,26],sm(.161,.124,a)*sm(.115,.203,v)*sm(.745,.701,v))
        c=mix(c,[247,144,59],sm(.056,.023,a)*sm(.27,.398,v))
        thread=mul([251,186,97],.88+.169*cos(v*177-u*11))
        c=mix(c,thread,sm(.46,.488,v)*sm(.801,.745,v)*sm(.137,.116,a))
        return mul(c,f)

def cast_shadows(o,boxes,attr,pix):
    """Bake soft contact and a short cast shadow under the separate pieces.
    Sample over the actual surfaces, including across chart boundaries."""
    from mathutils.bvhtree import BVHTree
    import form
    pts=[v.co for v in o.data.vertices]
    polys=[p.vertices[:] for p in o.data.polygons]
    # A broad source high on camera left. Nearby hems have a much narrower
    # penumbra than the cords coming away from the chest.
    for receivers,casters,reach,opacity in [
          (['skirt','dress','arm-1'],['net','shuttle','ends'],.127,.53),
          (['hat'],['bow','knot'],.104,.57),
          (['net'],['float0','float1','float2'],.056,.44),
          (['shuttle'],['ends'],.055,.50)]:
        tris=[p for p,t in zip(polys,form.T) if t in casters]
        tree=BVHTree.FromPolygons(pts,tris,all_triangles=True)
        def distances(loc):
            return np.fromiter((tree.find_nearest(p,reach)[3] or reach for p in loc),float,len(loc))
        for tag in receivers:
            x,y,w,h=boxes[tag]
            sl=np.s_[y:y+h,x:x+w]
            j,i=np.nonzero(attr[sl][:,:,7])
            p=attr[sl][j,i,:3]
            near=distances(p)
            # Integrate a few positions over the cast shadow on the dress.
            k=near<reach
            near=near[k];p=p[k]
            s=.44*g(near,.52*reach)
            for d in [.13,.28,.46,.73]:
                dist=distances(p+np.array([-.52,-.32,.81])*reach*d)
                s+=.188*g(dist,reach*(.113+.43*d))
            col=pix[sl][j[k],i[k]]
            pix[sl][j[k],i[k]]=mix(col,col*[.26,.21,.39]+[3,3,6],s*opacity)

def bake(o,boxes):
    global face,concept
    face=load('face.png');concept=load('concept.png')
    attr=surface_bake(o,o.data,104)
    mask=attr[:,:,7]>0
    pix=np.zeros((1024,1024,3),dtype='f')+[99,63,54]
    rng=np.random.default_rng(39)
    for tag,(x,y,w,h) in boxes.items():
        sl=np.s_[y:y+h,x:x+w];j,i=np.nonzero(mask[sl])
        u=(i+.5)/w;v=(j+.5)/h
        values=attr[sl][j,i,:7].T
        args=(u,v,*values)
        if tag in ['bun','portrait'] or tag.startswith('ear'):c=head(tag,*args)
        elif tag=='hat':c=straw(*args)
        elif tag in ('dress','skirt'):c=cloth(tag,*args)
        elif tag in ['net','bow','ends','shuttle','knot'] or tag.startswith('float'):c=rigging(tag,*args)
        else:c=limbs(tag,*args)
        pix[sl][j,i]=c+rng.normal(0,2.1,(len(i),1))
    cast_shadows(o,boxes,attr,pix)
    pix=expand(pix,mask,13)
    save(pix,'tmp/paint.jpg')
    print('JPG',os.stat('tmp/paint.jpg').st_size)
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(os.path.abspath('tmp/paint.jpg'))
    mat.node_tree.links.new(node.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    mat.node_tree.nodes.active=node
    o.data.materials.append(mat)
