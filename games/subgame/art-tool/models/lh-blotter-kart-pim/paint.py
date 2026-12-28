"""Pim's one-layer illustration. sRGB paint, in object space (metres)."""
import numpy as np
from numpy import abs,cos,sin,pi,exp,sqrt,hypot,minimum as mn,maximum as mx
tau=2*pi
def col(x):
    if isinstance(x,str):return np.frombuffer(bytes.fromhex(x),dtype=np.uint8).astype(float)
    return np.asarray(x)
def vec(a):return np.asarray(a)[...,None]
def sat(x):return np.clip(x,0.,1.)
def S(x,l=0,h=1):
    u=sat((x-l)/(h-l))
    return u*u*(3-2*u)
def mask(x,w=.0018):return S(x,w,-w)
def G(x,w=1):return np.exp(-np.square(x/w))
def spot(x,z,u,v,w,h):return G(x-u,w)*G(z-v,h)
def mix(a,b,f):
    t=vec(sat(f))
    return col(a)*(1-t)+col(b)*t
def add(c,t,color=(1.,1.,1.)):return c+vec(t)*col(color)
def tint(c,t):return c*vec(t)
def ramp(x,*stops):
    c=col(stops[0][1])
    for (lo,_),(hi,b) in zip(stops,stops[1:]):c=mix(c,b,(x-lo)/(hi-lo))
    return c
def path(x,y,points):
    d=1.e3
    for (a,b,r),(e,f,q) in zip(points,points[1:]):
        u=sat(((x-a)*(e-a)+(y-b)*(f-b))/((e-a)**2+(f-b)**2))
        d=mn(d,hypot(x-a-u*(e-a),y-b-u*(f-b))-r-u*(q-r))
    return d
def oval(x,z,cx,cz,w,h):return (hypot((x-cx)/w,(z-cz)/h)-1)*mn(w,h)
def badge(c,x,z,scale):
    # Bas-relief, repeated as a smaller enamel transfer on Pim's cap
    x=abs(x)/scale;z=z/scale
    aa=.0021/scale
    def feature(c,d,ink,shine=True):
        c=mix(c,'471627',.46*mask(d-.010,aa+.009))
        c=mix(c,'6a2a16',mask(d-.0035,aa))
        c=mix(c,ink,mask(d,aa))
        if shine:c=mix(c,'fff7b9',.74*G(d+.0037,.003+aa*.25))
        return c
    wing=mn(path(x,z,[(.110,.012,.029),(.182,.031,.027),(.245,.060,.022),(.282,.094,.003)]),
        mn(path(x,z,[(.111,-.018,.027),(.16,-.016,.021),(.202,-.012,.013),(.242,-.003,.003)]),
           path(x,z,[(.098,-.043,.027),(.119,-.060,.021),(.154,-.063,.014),(.196,-.054,.002)])))
    wing=mx(wing,.079-x+mx(0,-z-.027)*(-.46))
    feather=ramp(z,(-.08,'ed9947'),(-.044,'ffdc89'),(.02,'ffebb3'),(.07,'fffde1'))
    feather=add(feather,-22*G(wing,.006))
    c=feature(c,wing,feather)
    point=mx(abs(x)-.012*sat((z+.182)/.111),mx(z+.011,-.182-z))
    c=feature(c,point,mix('ffd074','fffcec',G(x,.006)),False)
    center=mx(x-.045+.145*(z-.02),mx(z-.115,-.004-z))
    enamel=ramp(x,(0,'ffe257'),(.017,'ffbf08'),(.035,'ff900c'),(.044,'d25806'))
    c=feature(c,center,add(enamel,-55*G(z-.091,.018)),False)
    c=feature(c,oval(x,z,0,.115,.060,.022),mix('ee7900','ffda22',S(z,.092,.126)))
    c=feature(c,mn(oval(x,z,0,-.009,.068,.029),mx(x-.051+z*.76,mx(z-.016,-z-.016))),ramp(z,(-.042,'c05708'),(-.008,'ff9e00'),(.021,'ffe350')))
    c=add(c,29*G(x-.017,.006)*G(z-.06,.043))
    return c
def face(c,x,z):
    # The pupil is set slightly inwards in each eye. Upper lids, tiny lower waterline, amber iris.
    a=abs(x)
    cheek=spot(a,z,.176,1.187,.076,.045)
    c=mix(c,'ff7555',cheek*.74)
    c=mix(c,'ffc089',.56*spot(a,z,.181,1.198,.035,.016))
    for cx,cy,r in [(.174,1.176,.0075),(.198,1.19,.008),(.186,1.16,.006)]:
        c=mix(c,'b82320',.83*mask(hypot(a-cx,z-cy)-r))
    c=mix(c,'fff4a9',mask(oval(a,z,.202,1.207,.012,.005))*.77)
    u=(a-.118)-.060*(z-1.25)
    v=z-1.263+.004*(a-.118)/.065
    eye=(np.power(abs(u/.065)**2.2+abs(v/.076)**2.2,1/2.2)-1)*.065
    c=mix(c,'700c16',G(eye,.013)*.8)
    c=mix(c,'ffaf68',G(eye-.007,.004)*S(-v,.011,.047)*.9)
    c=mix(c,'37111a',mask(eye-.0035))
    c=mix(c,'230e16',mask(eye-.002-.009*S(v,.012,.05)))
    white=ramp(v,(-.08,'ffcc94'),(-.059,'fff1ce'),(-.009,'fffefa'),(.04,'fff8dd'),(.061,'e2b496'),(.075,'ba715d'))
    white=add(white,-36*G(eye,.011))
    iu=(u+.010)*np.sign(x)
    rr=hypot(iu/.046,(v-.001)/.065)
    iris=ramp(rr,(.19,'421919'),(.53,'9a4119'),(.77,'d16a20'),(.90,'74301a'),(.96,'30111a'))
    iris=mix(iris,'33131c',S(v,-.026,.032)*.86)
    iris=add(iris,54*spot(iu,v,.008,-.042,.031,.012),(1,.92,.34))
    iris=mix(iris,'1c1019',mask(oval(iu,v,.002,.009,.032,.044)))
    iris=mix(iris,'6b3630',.4*spot(iu,v,-.014,.033,.021,.017))
    white=mix(white,iris,mask(rr-1,.04))
    white=mix(white,'fffded',mask(hypot(iu+.015,v-.031)-.0135))
    white=mix(white,'fff6c4',mask(hypot(iu-.017,v+.014)-.0055))
    c=mix(c,white,mask(eye+.001+.008*S(v,.01,.06)))
    # Tapered brows
    b=(a-.124)/.057
    y=z-(1.373+.009*np.sign(x)+.009*b-.030*b*b)
    d=mx(abs(y)-.013*sqrt(sat(1-b*b)),abs(b)*.057-.057)
    c=mix(c,'a60f18',.58*G(d,.010))
    c=mix(c,mix('30101b','763123',S(y,-.001,.013)),mask(d))
    c=mix(c,'de6150',.48*spot(b,y,-.15,.007,.47,.003))
    # Laughing mouth. Pale enamel teeth and a curved pink tongue inside.
    m=a/.069
    top=1.171+.012*m*m
    bottom=1.108+.075*m**2.6
    mouth=mx(z-top,(bottom-z)/sqrt(1+6*m**3))
    mouth=mx(mouth,a-.069)
    c=mix(c,'ff9561',.89*G(mouth-.007,.005)*S(z,1.167,1.128))
    c=mix(c,'8b101d',G(mouth,.007)*.92)
    c=mix(c,'4a1019',mask(mouth))
    inside=mix('94142b','390f18',S(z,1.111,1.158))
    tongue=oval(x,z,-.002,1.111,.046,.024)
    inside=mix(inside,mix('f33444','ff8b77',S(z,1.11,1.137)),mask(tongue))
    tooth=mx(1.155+.011*(a/.046)**3-z,a-.046)
    inside=mix(inside,mix('fffddd','ecb392',S(z,1.163,1.176)),mask(tooth))
    c=mix(c,inside,mask(mouth+.005))
    c=mix(c,'64101c',mask(hypot(a-.067,z-1.180)-.006))
    return c
def redplastic(p,n,tag):
    x,y,z=p.T;nx,ny,nz=n.T
    L=nz*.65-nx*.28+abs(ny)*.27
    c=ramp(L,(-1,'650e28'),(-.52,'98112a'),(-.16,'cc1722'),(.29,'f42521'),(.66,'ff4131'),(1,'ff8659'))
    c=add(c,43*G(nz+.52,.35)*G(abs(nx)-.91,.12),(.8,.3,.46))
    if tag in ('crown','red'):
        # Rich warm fill on cheeks, cool bounce on rim
        t=np.arctan2(x,.25-y)
        aa=abs(t)
        c=add(c,42*G(z-1.203,.100)*G(aa,.86),(1,.46,.29))
        c=add(c,-39*G(z-1.331,.038)*G(aa,.87),(1,.5,.19))
        c=add(c,12*G(z-1.162,.039),(1,.45,.17))
        sh=G(z-1.419-.014*cos(3*t),.018)
        for a in [-2.38,-1.36,-.62,.54,1.56,2.59]:
            L=G(t-a,.145)
            c=add(c,98*L*G(z-1.423,.036),(1,1.12,1.35))
            c=mix(c,'fffde7',.95*S(L*sh,.34,.86))
        c=add(c,26*G(z-1.395-.015*cos(3*t),.005),(1,.45,.66))
        c=add(c,-58*G(hypot(x,y-.25)-.056,.019),(1,1,.63))
        c=add(c,54*G(z-1.466,.009)*G(t+1.1,.55))
        if tag=='red':
            m=y<.25
            c[m]=face(c[m],x[m]*(1+.29*S(abs(t[m]),.51,1.53)),z[m])
            c[~m]=badge(c[~m],x[~m],z[~m]-1.239,.640)
    else:
        c=add(c,71*G(nz-.68,.146)*G(abs(nx)-.54,.34),(1,1,1.12))
        c=add(c,54*G(nx+.63,.20)*G(nz-.52,.34))
    return c
def silk(p,n,uv,tag):
    x,y,z=p.T;nx,ny,nz=n.T
    u,v=uv.T
    if tag=='body':
        g=v-.42*sin(2*pi*u*2+.5*v)
        line=G(g-6.94,.255)+.65*G(g-8.73,.17)
        f=.49+.44*nz+.14*cos(g*3.14)-.46*line
        stroke=G(g-6.39,.111)+G(g-8.09,.099)
    else:
        g=cos(tau*(u-.5))-.26*sin(v*1.54)
        f=.54+.23*nz+.16*sin(g*5+.2*v)+.07*sin(2*v)
        stroke=1.47*G(g-.67,.075)+1.10*G(g+.63,.08)
    c=ramp(f,(-.1,'984004'),(.15,'cc5c05'),(.48,'ffa008'),(.72,'ffca20'),(.91,'ffeb73'),(1.15,'fff9c8'))
    return add(c,stroke*44,(.27,1,1.32))
def gloves(p,n,uv,tag):
    x,y,z=p.T; nx,ny,nz=n.T; q,v=uv.T
    c=ramp(nz-nx*.3,(-1.1,'7e4546'),(-.64,'bc785b'),(-.19,'efb67b'),(.18,'ffdfa9'),(.62,'ffefca'),(.99,'fffeee'))
    if tag=='arm':
        # Glove welt and finger channels
        c=add(c,22*G(v-7.58,.29)-86*G(v-8.94,.21)-46*G(v-6.52,.24),(1,1.33,1.15))
        c=mix(c,'b55527',mask(abs(v-7.08)-.09,.07))
        ups=(z-.8215)*.819-(y+.2)*.574
        s=S(v,9.67,10.8)
        rng=ups-.004+.005*sin((v-11)*1.4)
        groove=abs(rng)-.025
        c=add(c,s*(30*G(groove-.012,.007)-76*G(groove,.004)-40*G(groove,.010)),(.9,1,1.03))
    return c
def chrome(t):
    return ramp(t,(-1.1,'3c344a'),(-.78,'69617a'),(-.56,'ece4d3'),(-.44,'ada7a4'),(-.17,'555673'),(-.08,'37364d'),(.075,'7c859e'),(.36,'cfdeeb'),(.53,'fffce9'),(.72,'aeb8d1'),(.95,'fcfdf1'))
def metal_band(c,r,z,R,w,inner,gold=False):
    s=(r-R)/w
    comp=z/(R+w*.5)
    if gold:
        ink=ramp(comp,(-1.1,'dd7316'),(-.56,'ffaf10'),(.12,'ffcc39'),(.63,'ffb20a'),(1.1,'fff09b'))
    else:ink=chrome(comp*.88+.42*cos(7*s))
    c=mix(c,'351930',mask(abs(s)-1.36,.23))
    c=mix(c,'854325',mask(abs(s)-1.17,.2))
    c=mix(c,ink,mask(abs(s)-1,.19))
    c=mix(c,inner,mask(s+1,.16))
    c=add(c,G(s-.76,.2)*(72*comp)+G(s+.82,.15)*(-62*comp),(1,.92,.89))
    return c
def lamp(c,x,z,R,rear):
    a=abs(x)
    r=hypot(a,z)/R
    t=np.arctan2(x,z)
    # Cast shadow under ferrule, bright bevel, fresnel ring, flareshaped specular
    c=mix(c,'301831',.63*mask(hypot(x,z+R*.12)-R,.018))
    c=mix(c,'28152c',mask(r-1,.021))
    bezel=chrome(.81*cos(t)+.40*sin(24*r)+.22*sin(4*t))
    c=mix(c,bezel,mask(r-.953,.017))
    c=mix(c,'fff5d4',.87*G(r-.925,.022)*S(z,-.02,.07))
    c=mix(c,'472334' if rear else 'a56233',mask(r-.81,.018))
    if rear:
        glass=ramp(r,(0,'fffed4'),(.17,'ffcf52'),(.31,'ff5727'),(.57,'ff2313'),(.68,'bd0016'),(.79,'ec1a15'))
        glass=add(glass,G(r-.71,.035)*64+G(r-.49,.03)*36+19*cos(25*t)*S(r,.17,.45),(1,.65,.8))
    else:glass=ramp(r,(.27,'fffffc'),(.51,'fff9b2'),(.62,'ffdc63'),(.7,'f7a42e'),(.76,'fff4a0'))
    c=mix(c,glass,mask(r-.755,.02))
    c=mix(c,'fffef6',mask(oval(x/R,z/R,-.27,.441,.136,.087),.019))
    c=add(c,72*G(r-.58,.037)*G(t+.23,.67))
    c=add(c,33*G(r,.72),(1,.62 if rear else 1.0,.28))
    return c
def maple(p,n,uv,tag):
    x,y,z=p.T; nx,ny,nz=n.T
    a=abs(x);b=abs(y)
    z=z-.58
    r=hypot(x,z);theta=np.arctan2(x,z)
    # Long and short fibres with undulating grain
    if tag=='wood':
        u=theta*.422;v=b
    else:u=x*.92+z*.39;v=x*.39-z*.92
    g=v+.005*cos(18*u+15*v)+.013*sin(7*u-22*v)+.003*cos(v*65+28*u)+.002*sin(v*129-u*51)
    grain=4*sin(g*214)+3.3*sin(g*396+.9*sin(u*85))+3*cos(g*680-u*18)+2.7*sin(v*1265+u*47)
    k=.47+.43*nz-.13*nx+.1*z
    if tag=='end':k=.53+.43*z+.25*G(r-.459,.011)*sin(theta+1.6)
    c=ramp(k,(-.2,'713224'),(.13,'af5929'),(.34,'d97f36'),(.65,'f3ae58'),(.78,'ffd482'),(1.14,'fff2c9'))
    c=add(c,grain,(.83,1,1))
    if tag=='wood':
        c=add(c,28*G(b-.718,.009)+21*G(b-.598,.007)-31*G(b-.556,.025),(1.,1,.81))
        c=add(c,-34*G(b-.628,.005)+18*G(b-.634,.005),(1.,1,.79))
        c=add(c,68*G(nz-.76,.105)*G(b-.69,.078))
        c=mix(c,'743823',.68*mask(abs(b-.698)-.0026))
        c=add(c,34*G(b-.692,.0025))
        d1=hypot(b-.66,z-.018)
        brass=ramp((z-.018)/.04,(-1,'8e4420'),(-.63,'ffcc6e'),(-.25,'9b501f'),(.4,'efa738'),(.86,'fff8ca'))
        c=mix(c,'793d20',mask(d1-.039))
        c=mix(c,brass,mask(d1-.032))
        slot=mx(abs(b-.66+.47*(z-.018))-.006,d1-.020)
        c=mix(c,'713318',mask(slot))
    else:
        edge=G(r-.447,.008)
        c=add(c,(53*edge-29*G(r-.476,.013))*cos(theta),(1.,.92,.89))
        back=y>0
        paper=ramp(z,(-.45,'0c122e'),(-.13,'162453'),(.18,'223571'),(.43,'314a82'))
        paper=add(paper,1.6*sin(1330*z+sin(500*x))+1.6*cos(1099*x+sin(700*z)))
        blue=add(paper,-23*G(r-.333,.015))
        center=mix(c,blue,back)
        c=mix(c,'7d3e2e',mask(r-.409))
        c=mix(c,paper,mask(r-.403))
        c=add(c,-15*G(r-.40,.005)+36*G(r-.407,.003)*cos(theta))
        c=metal_band(c,r,z,.354,.020,center,True)
        c=add(c,22*G(r-.328,.004)*cos(theta))
        c[back]=badge(c[back],x[back],z[back]-.043,1.)
        c[back]=lamp(c[back],a[back]-.278,z[back]+.144,.089,True)
        fore=~back
        r1=r[fore];z1=z[fore];x1=x[fore]
        d=r1-.133
        hub=c[fore]
        hub=mix(hub,'74311a',.76*mask(hypot(x1,z1+.027)-.139,.041))
        hub=mix(hub,'6e321a',mask(d-.008))
        core=ramp(z1,(-.13,'8a371b'),(.025,'ca6e2e'),(.123,'eeaa55'))
        core=add(core,grain[fore]+63*G(d+.014,.009)*cos(theta[fore])+42*G(d+.026,.004)*-cos(theta[fore]))
        hub=mix(hub,core,mask(d,.003))
        hub=add(hub,-24*G(d+.024,.004))
        c[fore]=lamp(hub,abs(x1)-.268,z1-.035,.108,False)
    return c
def cotton(p,n,uv):
    x,y,z=p.T
    t=np.arctan2(x,z-.55)
    radius=hypot(x,z-.55)
    # Wound thread. Small variation in twist and highlights, two diagonal binding strands.
    k=uv[:,1]+.045*sin(2*t)*S(abs(x)+.01,.01,.36)
    h=k%2-1
    bright=.35+.38*cos(t)+.27*G(abs(t)-.795,.28)-.08*sin(t)-.07*abs(y)
    bright+=.125*cos(h*pi)-.199*G(abs(h)-1,.13)
    bright-=.19*G(abs(y)-.552,.03)
    r=sin(t)
    thread=y+.22*r-.091*cos(2*t)+.19*cos(t)+.004*sin(10*t+6*y)+.006*cos(20*y)
    fibrils=(6.2*cos(thread*533+4*sin(y*21))+6*cos(thread*860+sin(t*12+y*11))+4*sin(thread*1240+3*sin(y*36+t*4))+3.8*sin(thread*247+2*cos(t*7)))
    c=ramp(bright,(-.3,'080e27'),(-.06,'0b1842'),(.22,'123779'),(.51,'185ab3'),(.72,'2585ce'),(.9,'3d9ede'),(1.18,'9ceafa'))
    c=add(c,fibrils*sat(bright+.33),(.75,1,1.22))
    c=add(c,33*G(abs(h)-.795,.044)*sat(bright),(.66,.84,1))
    c=add(c,15*G(abs(t)-.96,.11)*cos(h*2.17),(.63,.94,1.15))
    for j in [0,1]:
        off=(.46*y+(.14 if j else .01)) if j else (-.43*y-.10)
        d=z-.55-off
        stripe=G(d,.025)*S(abs(t),.72,.97)
        c=mix(c,'061333',.74*G(d+.029,.036)*S(abs(t),.66,.96))
        edge=mask(abs(d)-.026,.003)*S(abs(t),.76,.96)
        silk=ramp(d,(-.03,'101738'),(-.014,'194285'),(.001,'2682d2'),(.017,'66d0fd'),(.026,'2471b2'))
        c=mix(c,add(silk,21*cos(d*652)+13*G(d-.021,.004)),edge)
    return c
def shader(tag,p,n,uv,ao):
    x,y,z=p.T
    nx,ny,nz=n.T
    u,v=uv.T
    if tag in ('red','crown','body','arm','silk','thumb'):
        if tag=='silk':
            c=silk(p,n,uv,tag)
            c=mix(c,'ffba17',((v==0)&(u==0))*.94)
        elif tag=='thumb':c=gloves(p,n,uv,tag)
        else:
            c=redplastic(p,n,tag)
            if tag=='body':c=mix(c,silk(p,n,uv,tag),mask(abs(v-7)-2,.07))
            if tag=='arm':c=mix(c,gloves(p,n,uv,tag),mask(6.27-v,.065))
    if tag=='pin':
        t=np.arctan2(x,.25-y)
        c=chrome(cos(3*t-.7+.78*(z-1.5))*.79+.11)
        c=add(c,-64*G(z-1.487,.02)+38*G(z-1.516,.005)+32*G(z-1.73,.04))
    if tag in ('end','wood'):c=maple(p,n,uv,tag)
    if tag=='cotton':c=cotton(p,n,uv)
    if tag=='seat':
        c=ramp(v,(0,'143b81'),(.43,'2784c0'),(.98,'6dd5ff'),(1.36,'1364a9'),(2,'102641'),(3,'1d1c2d'),(4,'302139'))
        c=mix(c,redplastic(p,n,tag),S(u,11.8,12.9)*S(v,0,1))
        c=add(c,23*G(v-1,.13))
        seam=mask(abs(v-1.94)-.069,.06)*S(u,11.88,12.99)
        c=mix(c,'741725',seam)
        c=mix(c,'ffc77a',G(v-1.76,.094)*mask(cos(x*214)+.09,.2)*S(u,11.95,12.96))
    if tag=='frame':
        q=abs(x);f=abs(y)
        t=nz-.21*nx
        iron=chrome(t+.055*cos(x*38)+.12*cos(y*26))
        iron=add(iron,75*G(q-.397,.023)+61*G(f-.71,.023))
        iron=add(iron,32*G(t-.42,.055))
        dark=ramp(t,(-1,'10121d'),(-.42,'20203a'),(-.14,'38344d'),(.11,'242336'),(.47,'63657a'),(.79,'37374e'),(1.1,'717484'))
        dark=add(dark,32*G(t+.23,.076)+48*G(nz-.46,.065))
        cap=mn(f-.69,q-.34)
        c=mix(dark,iron,mask(-cap,.003))
        c=mix(c,'292438',mask(abs(cap)-.007))
        c=add(c,52*G(cap-.016,.004))
        c=mix(c,ramp(nz,(-1,'93441c'),(-.2,'ec8511'),(.5,'ffdc59'),(1,'ffeaa8')),mask(abs(cap+.026)-.008))
        c=add(c,23*G(nz-.32,.083)*mask(cap+.01))
        r=hypot(q-.392,z-.272)
        c=mix(c,'30293d',mask(r-.021)*S(f,.832,.846))
        c=mix(c,chrome((z-.272)/.017),mask(r-.015)*S(f,.832,.846))
    if tag in ('grip','hub','spoke','post'):
        c=ramp(nz,(-1,'0d091c'),(-.4,'252437'),(.2,'3c374f'),(.76,'615b6b'),(.97,'8a8191'))
        c=add(c,33*G(nz-.81,.066))
        if tag=='hub':
            d=hypot(x,-.574*(y+.20)+.819*(z-.8215))
            c=mix(c,'fba91b',mask(d-.032))
            c=mix(c,'fff9ce',mask(d-.014))
    c=tint(c,1.-mn(.73,ao*.78))
    return c
