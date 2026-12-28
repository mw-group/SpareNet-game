"""The pond's shared, padded atlas. Coordinates below run from lower left, in pixels."""
import numpy as np
from numpy import cos,sin,exp,pi,sqrt,abs,arctan2,maximum,minimum
tau=2*pi
regions={
 'pad':(0,0,332,332),'cap':(332,0,264,264),'edge':(332,264,264,68),
 'cloud':(596,0,284,208),'crimp':(880,0,144,146),
 'dew':(596,208,124,124),'pearl':(720,208,66,62),'dot':(720,270,66,62),'tuft':(786,208,138,124),'tuft2':(880,146,61,62),
 'daisy':(924,208,100,124),'ripple':(941,146,83,62),
 'moss':(0,332,446,240),'stone':(446,332,112,174),'basalt':(558,332,96,174),'silt':(654,332,92,174),
 'petal':(746,332,140,240),'cream':(886,332,138,240),
 'pollen':(446,506,168,66),'green':(614,506,132,66),
 'paper':(0,572,436,244),'twig':(436,572,124,452),
 'bamboo':(560,572,148,452),'leaf':(708,572,104,206),
 'lacquer':(812,572,212,84),'silk':(812,656,124,122),'rope':(936,656,88,122),
 'gold':(708,778,144,114),'red':(852,778,172,114),
 'race':(708,892,316,132),
 **{'flag'+str(i):(i*87,816,87,208) for i in range(5)}
}
M=6
def uv(key,a,b):
    x,y,w,h=regions[key]
    return ((x+M+a*(w-2*M))/1024,(y+M+b*(h-2*M))/1024)

def cl(x):return np.clip(x,0,1)
def S(a,b,x):
    t=cl((x-a)/(b-a))
    return t*t*(3-2*t)
def band(x,c,w):return exp(-((x-c)/w)**2)
def rgb(c):
    if isinstance(c,str):return np.array(list(bytes.fromhex(c)),dtype=float)
    return np.asarray(c,dtype=float)
def mix(a,b,x):
    a,b=rgb(a),rgb(b)
    return a+(b-a)*cl(x)[...,None]
def add(col,x,c=(1,1,1)):
    return col+x[...,None]*rgb(c)
def ramp(x,*stops):
    # Pigment stops, smoothed between successive pairs
    c=rgb(stops[0][1])
    for (a,_),(b,d) in zip(stops,stops[1:]):c=mix(c,d,S(a,b,x))
    return c
def noise(x,y,sx,sy,seed=0):
    rand=np.random.default_rng(seed).normal(size=(sy,sx))
    u,v=x*sx,y*sy
    a,b=np.floor(u).astype(int),np.floor(v).astype(int)
    s,t=S(0,1,u-a),S(0,1,v-b)
    return (1-t)*((1-s)*rand[b%sy,a%sx]+s*rand[b%sy,(a+1)%sx])+t*((1-s)*rand[(b+1)%sy,a%sx]+s*rand[(b+1)%sy,(a+1)%sx])
def seg(x,y,x0,y0,x1,y1):
    t=cl(((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2))
    return np.hypot(x-(x0+(x1-x0)*t),y-(y0+(y1-y0)*t)),t
def grad(x,y,x0,y0,rx,ry):
    return exp(-(((x-x0)/rx)**2+((y-y0)/ry)**2))
def glint(c,x,y,a,b,w,h,f=1):
    dx,dy=(x-a)/w,(y-b)/h
    d=abs(dx)**.62+abs(dy)**.62
    c=add(c,grad(dx,dy,0,0,.83,.65)*f,(48,44,18))
    return mix(c,'fffdec',S(1.18,.86,d)*f)
def disk(x,y):return np.hypot(x,y),arctan2(y,x)
def grain(u,v):return noise(u,v,26,34,4)*2+noise(u+.32*v,v,61,82,5)*1.6+noise(u,v,159,151,3)*1.6
def leafpad(u,v):
    x,y=u*2-1,v*2-1
    r,a=disk(x,y)
    e=a+.024*sin(5*a)+.05*(r-.58)*sin(3*a)
    d=abs((e+pi/9)%(tau/9)-pi/9)
    # nine ribs, one replaced by the split. Shallow scoops between the veins
    n=noise(x,y,6,6)
    d=minimum(d,abs(abs(a)-.238)+.018)
    c=ramp(r,(0,'246044'),(.22,'519b49'),(.54,'67b74c'),(.80,'4ca94f'),(.90,'2c8448'),(.922,'216a43'),(.979,'a9d550'),(1,'bdd84a'))
    c=add(c,cos(a-2)*r,(8,12,4))
    c=add(c,(sin(9*e)*.65-cos(9*e)*.55)*S(.05,.4,r)*S(.96,.88,r),(10,10,1))
    c=add(c,n*3.8+grain(u,v))
    # pinnate veinlets with fine lit shoulders
    D=d*r
    da=(r-.74*D-1.35*D**2+.019*sin(11*a)+.007*n)
    s=(da+.06)%.162-.081
    k=S(.31,.18,d)*S(.05,.42,r)*S(.934,.8,r)*S(.003,.034,D)
    c=add(c,(band(s,0,.008)-.54*band(s,.014,.015))*k,(41,28,-1))
    w=.018-.013*r
    k=S(.96,.76,r)
    c=mix(c,'1a683e',.61*band(D,0,.016+w)*k)
    c=mix(c,'bbdd58',.86*S(w+.006,w-.004,D)*k)
    c=add(c,band(D,.003,.005)*k,(27,24,18))
    c=add(c,band(r,.979,.015)*(1+.24*cos(a-1)),(40,41,10))
    # waxy flecks gathered toward the rim
    rng=np.random.default_rng(405)
    for i in range(66):
        az=rng.uniform(.32,tau-.32)
        b=rng.uniform(.63,.9)
        w=rng.uniform(.004,.021)
        c=mix(c,'e0df63' if i%3 else '217349',S(w+.006,w-.004,np.hypot(x-b*cos(az),y-b*sin(az)))*rng.uniform(.23,.68))
    for px,py in [(-.303,.526),(.471,-.305)]:
        c=mix(c,'13553e',.86*grad(x,y,px+.007,py-.022,.071,.065))
        c=add(c,grad(x,y,px+.03,py-.053,.043,.014),(55,51,18))
    return c
def star(x,y,r):
    a=(arctan2(x,y)+pi/5)%(tau/5)-pi/5
    R=np.hypot(x,y)
    x,y=R*sin(abs(a)),R*cos(a)
    w,h=.482*r*sin(pi/5),.482*r*cos(pi/5)
    d,t=seg(x,y,0,r,w,h)
    return np.where(x*(r-h)+y*w>r*w,d,-d),a,R
def cap(u,v):
    x,y=u*2-1,v*2-1
    r,a=disk(x,y)
    n=noise(u,v,34,34,11)
    c=ramp(r,(0,'fa5431'),(.53,'ef3623'),(.717,'da2322'),(.749,'ff6c42'),(.774,'94192a'),(.8,'742a1a'),(.83,'ffa52f'),(.87,'ffde63'),(.912,'fff295'),(.964,'ffbe31'),(1,'d7801c'))
    c=add(c,(.47*sin(a+1)+.46*cos(3*a+1.6)+.50*sin(7*a))*S(.77,.86,r),(40,61,53))
    c=add(c,grad(x,y,-.25,.51,.76,.37),(21,37,20))
    c=mix(c,'ffd66a',S(.013,.005,abs(r-.656))*.92)
    c=mix(c,'ffe98a',S(.012,.005,abs(r-.708))*.5)
    c=mix(c,'fff399',S(.021,.010,np.hypot(r-.601,.59*sin(15*a)))*.91)
    d,sa,sr=star(x,y,.556)
    c=mix(c,'9b101e',S(.058,.004,star(x-.011,y+.025,.556)[0])*.87)
    gold=mix('ffb02c','fff587',cl(.42+.42*cos(a-.35)+.22*sa+.28*sin(a*5)*S(.01,.14,sr)))
    gold=add(gold,(S(-.018,.0,d)*.8+band(d,-.022,.008)*.4),(25,57,78))
    gold=add(gold,(np.sign(sa)*cos(a-2)*.47+.28)*S(0,.32,sr),(16,40,43))
    c=mix(c,gold,S(.006,-.006,d))
    rng=np.random.default_rng(425)
    for i in range(52):
        h=rng.uniform(-pi,pi);rr=rng.uniform(.72,1)
        w=rng.uniform(.008,.058)
        sd,t=seg(x,y,rr*cos(h),rr*sin(h),(rr-w)*cos(h+.025),(rr-w)*sin(h+.025))
        c=mix(c,'ffea88' if i%2 else '9e431e',.62*S(.009,.001,sd))
    for a,b,w in [(-.69,.58,.119),(.798,-.363,.092),(-.29,.15,.08)]:c=glint(c,x,y,a,b,w,w*1.35)
    return add(c,grain(u,v)+1.3*n)
def metal(u,v):
    c=ramp(v,(0,'924523'),(.22,'4c2630'),(.32,'743326'),(.39,'ffbf3a'),(.427,'ffe275'),(.49,'ef931f'),(.76,'f1a022'),(.96,'ffce43'),(1,'e5941e'))
    p=cos(tau*u)
    k=S(.31,.40,v)*S(1,.76,v)
    c=add(c,(-.89*p+.35*sin(tau*u)+.69*band(u,.343,.056)-.29)*k,(73,78,37))
    c=add(c,(.46+.21*sin(3*tau*u))*band(v,.91,.04),(45,48,39))
    return add(c,grain(u,v))
def drop(key,u,v):
    x,y=u*2-1,v*2-1
    r,a=disk(x,y)
    if key=='dew':
        c=ramp(r,(0,'64bb89'),(.54,'79cc96'),(.78,'cffff5'),(.90,'ebffff'),(.97,'7acad2'),(1,'157784'))
        c=mix(c,'197f84',.72*grad(x,y,-.03,.34,.74,.33))
        c=mix(c,'efffcc',.96*grad(x,y,.18,-.51,.4,.25))
    if key=='dot':
        c=ramp(r,(0,'40456a'),(.68,'30335a'),(.86,'262447'),(1,'12112e'))
        c=add(c,grad(x,y,-.29,.44,.58,.38),(56,60,64))
    if key=='pearl' or key=='daisy':
        c=ramp(r,(0,'fffdf2'),(.5,'fffcf5'),(.74,'f6ebec'),(.89,'e3d7eb'),(1,'bdabd3'))
        c=add(c,(y*.65-.35)*r,(25,32,7))
        if key=='daisy':
            c=add(c,cos(a*7)*r,(13,21,17))
            c=mix(c,ramp(r,(0,'ffef77'),(.22,'ffbf18'),(.32,'ed6913'),(.38,'a54c23')),S(.43,.33,r))
            return add(c,grad(x,y,-.11,.13,.096,.09),(45,72,85))
    c=mix(c,'ffffff',S(1.07,.85,np.hypot((x+.33)/.26,(y-.35)/.19))*(.58 if key=='dot' else .94))
    return mix(c,'ffffff',S(.13,.08,np.hypot(x-.066,y-.59)))
def cloud(u,v):
    x,y=2*u-1,2*v-1
    r,a=disk(x,y)
    c=ramp(r,(0,'fffaf4'),(.55,'fffdfa'),(.69,'f5f1f6'),(.87,'e6e2ee'),(.97,'cbc1df'),(1.03,'998fc6'))
    c=add(c,(y*.63-.31)*r,(42,39,14))
    c=add(c,band(r,.938,.035)*cl(y+.12),(38,41,48))
    for i in range(6):
        a=i*tau/6-.085
        X,Y=x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
        c=add(c,grad(X,Y,.688,.04,.237,.29),(18,16,9))
        c=mix(c,'ffffff',.84*grad(X,Y,.82,.091,.051,.133))
        a+=pi/6
        X,Y=x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)
        c=mix(c,'9d8ac5',.50*grad(X,Y,.962,.016,.25,.076))
        c=add(c,grad(X,Y,.652,.099,.25,.074),(4,9,11))
    c=add(c,grad(x,y,-.29,.51,.77,.31),(3,0,-7))
    return add(c,grain(u,v)*.48)
def tuft(u,v,large):
    x,y=u*2-1,v*2-1
    r,a=disk(x,y)
    c=ramp(r,(0,'9dbc2d'),(.53,'b3d239'),(.94,'99c231'),(1,'8bb729'))
    c=add(c,(y-x)*7+noise(u,v,7,7,17)*7+grain(u,v))
    n=noise(u,v,32,32,3)
    c=add(c,n*4+S(.90,1.68,n)*29)
    if large:
        for a,b in [(-.15,-.21),(.49,.12)]:
            c=mix(c,'3e6b1d',.76*grad(x,y,a+.023,b-.014,.13,.104))
    for a,b in [(-.51,-.28),(.32,-.44),(-.21,.45),(.53,.36),(-.58,.154)]:
        for i in range(3):
            X=x-a-(i-1)*.082
            Y=y-b-.055*(i%2)
            dd,t=seg(X,Y,0,0,(i-1)*.033,.096)
            c=mix(c,'639729',S(.042,.016,dd)*.7)
            c=mix(c,'dce855',S(.036,.008,abs(dd+.006))*.9*t)
    return c
def rock(key,u,v):
    u=u+dict(basalt=.53,silt=.29).get(key,0)
    a=tau*u
    n=noise(u,v,11,7,26)
    w=v+.027*n+.047*cos(3*a+v*8)
    c=ramp(v,(0,'3c3348'),(.29,'4a4156'),(.39,'423d57'),(.445,'625876'),(.49,'797492'),(.68,'9691a1'),(.83,'aaa4ad'),(1,'bfb3af'))
    # Broad planes of slate, brushed across the strike
    facets=noise(u,v,15,8,1)
    strokes=noise(u,w-.11*sin(2*a),31,52,2)
    light=(-.37*cos(a)+.68*sin(2*a+1.2)+.21*cos(6*a+1.7)+.45*sin(3*a+.51))
    c=add(c,(light*17+n*5.2+(np.round(2.1*facets)/2)*5.3+strokes*2.5)*S(0,.5,v)*S(1,.86,v))
    c=add(c,S(.37,.48,v)*S(.58,.45,v)*(.75+.5*sin(6*a)),(-13,3,8))
    c=add(c,grain(u,v))
    h=v+.046*cos(a+2.7)+.055*cos(3*a+.7)+.006*noise(u,v,38,23)
    for j,(cc,th,opacity) in enumerate([(.636,.008,.38),(.611,.002,.25),(.474,.004,.24),(.875,.013,.5),(.348,.009,.2)]):
        line=band(h+.009*j*cos(4*a+1.7*j),cc,th)*S(-.6,.44,cos(4*a+1.7*j)+.65*facets)
        c=mix(c,'fedcc4',opacity*line)
    for az,b,d in [(.15,.53,.055),(.354,.59,-.080),(.761,.64,.061),(.855,.51,-.079),(.66,.72,-.078)]:
        x=(u-az)*1.74+.006*strokes
        y=v-b
        q=x-d*sin(y*18)-.27*y-.011*n
        f=S(.11,.0,abs(y))
        c=mix(c,'393249',S(.010,.0,abs(q))*f*.85)
        c=add(c,band(q,.011,.006)*f,(34,28,28))
    p=noise(u,v,108,50,7)
    c=add(c,S(1.35,2.3,p)*32-S(-1.0,-2.0,p)*27)
    if key!='moss':
        c=mix(c,'b0a5ab',S(.72,.98,v)*.86)
        if key=='silt':c=c*[1.18,1.05,.92]+[18,6,-4]
        if key=='basalt':c=c*[.72,.82,.846]+[-2,0,8]
        if key=='stone':c=c*[.91,.94,.99]
        k={'silt':.89,'basalt':.07,'stone':.37}[key]
        c=mix(c,'302740',.62*band(cos(tau*(u-k)),1,.76)*band(v,.512,.193))
        return c
    # Moss rim has a dark overhang, smaller lobes and scattered tufts
    border=.754+.026*cos(5*a+.31)+.008*sin(12*a)+.011*n+.019*abs(cos(12*a+.6*n))+.006*strokes
    z=v-border
    c=mix(c,'292438',.56*band(z,-.006,.027))
    c=add(c,-14*band(z,0,.093))
    green=ramp(z,(-.012,'273e25'),(.0,'455825'),(.025,'729328'),(.067,'86b328'),(.16,'a7cc31'),(.24,'c3db43'))
    g=noise(u,v,44,14,18)
    green=add(green,((.58*n+.46*g+.29*strokes+.25*p+.46*light)*S(1,.93,v)),(16,16,5))
    green=add(green,S(.72,2,p+g*.42),(38,27,22))
    green=add(green,grain(u,v))
    c=mix(c,green,S(-.004,.004,z))
    c=mix(c,'969e4e',S(-.119,-.029,z)*S(1.2,2,p+n*.3)*S(.01,-.04,z))
    c=add(c,band(v,.667,.064)*S(.32,1.5,n+.38*facets),(13,11,9))
    return mix(c,'90b92d',band(v,.823,.01)*.73)
def blossom(key,u,v):
    # The upper and lower faces are two halves of one continuous silk-like petal
    t=cos(tau*u)
    x=sin(tau*u)
    tip=v+.067*x*x
    if key=='petal':
        c=ramp(tip,(0,'80142e'),(.22,'be2b54'),(.47,'ec5385'),(.77,'ff94b3'),(.94,'ffb3cc'),(1,'ffe4da'))
        c=add(c,t*S(.13,.73,v)*S(1,.89,v),(19,44,25))
    else:
        c=ramp(tip,(0,'ab3743'),(.23,'f07d72'),(.48,'ffb3ac'),(.74,'ffede0'),(1,'fffcf2'))
        c=add(c,t*S(.13,.55,v)*S(1,.77,v),(11,25,16))
    c=add(c,(.52*cos(7*tau*u+.23*cos(v*5))+.9*noise(u+.016*sin(7*v),v,34,3,15))*sin(pi*v),(3,6,4))
    c=add(c,(band(t,0,.24)-.48*band(t,-.5,.24))*sin(pi*v),(14,26,13))
    c=add(c,(band((u*11+.12*sin(v*4))%1,.55,.12)-.4)*sin(pi*v),(11,14,14))
    return add(c,grain(u,v)*.64)
def paper(u,v):
    x=u*1.8
    h=cos(tau*(v-.5))
    c=ramp(v,(0,'d23619'),(.12,'ff7125'),(.37,'ffb333'),(.55,'ffe566'),(.76,'ffbe44'),(.91,'ff8627'),(1,'e64918'))
    c=add(c,(.36-.36*cos(tau*u))*band(v,.52,.21),(19,21,33))
    # wave block print, three arcing breakers
    ink=ramp(v,(0,'a4231e'),(.21,'cb2920'),(.39,'ea4521'),(.72,'e14521'),(1,'bd2829'))
    d=np.full_like(u,2.)
    for i in range(3):
        xx=(x+.1-i*.6+.9)%1.8-.9
        y=v-[.203,.165,.195][i]
        for j in range(49):
            t=j/48
            a=-.4+7.52*t
            R=.149*(1-t)+.02
            X=-cos(a)*R
            Y=sin(a)*R*.81
            d=minimum(d,np.hypot(xx-X,y-Y)-(.036-.017*t))
        for j in range(32):
            t=j/31
            X=-.152-.334*t
            Y=-.042-.086*t+.062*sin(t*pi*1.6)
            d=minimum(d,np.hypot(xx-X,y-Y)-(.032+.027*sin(t*pi)))
    d=minimum(d,abs(v-.064-.048*cos(tau*(3*u+.4)))-.022)
    c=add(c,band(d,.008,.006),(24,28,11))
    c=mix(c,ink,S(.003,-.003,d))
    # curved-bodied red dragonfly with four distinct teardrop wings
    X=(x-.934)*1.07;Y=(v-.685)*1.19
    a=.70
    x=X*cos(a)+Y*sin(a)
    y=Y*cos(a)-X*sin(a)
    d=minimum(np.hypot(x,y)-.042,np.hypot(x-.066,y)-.04)
    tail=cl(-x/.394)
    d=minimum(d,np.hypot(x+.394*tail,y+.062*tail**2)-(.019-.009*tail))
    for sg in [-1,1]:
        for xx,yy,w in [(.082,.306,.054),(-.168,.287,.046)]:
            dd,t=seg(x,y,-.018,sg*.021,xx,sg*yy)
            width=w*(.28+.98*t**.93)*cl(1-t**9)**.46
            d=minimum(d,dd-width)
    c=add(c,band(d,.006,.005),(39,43,33))
    c=mix(c,ink,S(.004,-.002,d))
    c=add(c,grad(x,y,.076,.011,.016,.013),(33,69,29))
    # compression rings
    t=(v*7+.5)%1-.5
    c=add(c,(-.82*band(t,0,.057)-.42*band(t,.02,.16)+.41*band(t,.18,.10))*(.78+.14*h),(21,49,31))
    fiber=noise(u+.024*v,v,132,24,2)+noise(u,v,201,124,7)
    return add(c,grain(u,v)+fiber*1.42)
def gold(u,v):
    c=ramp(v,(0,'6d2522'),(.14,'ab401a'),(.39,'ed8119'),(.62,'ffc033'),(.84,'ffeb79'),(1,'fff5b0'))
    c=add(c,(sin(2*tau*u+.5)+.51*sin(5*tau*u))*sin(v*pi),(21,26,12))
    c=add(c,band(v,.21,.047),(24,29,9))
    for x in [.18,.68]:
        c=add(c,grad(u,v,x,.69,.076,.119),(62,61,43))
        c=glint(c,u,v,x,.69,.054,.124)
    return add(c,grain(u,v))
def cord(u,v,wrap=2):
    p=(wrap*v+u+.5)%1-.5
    c=ramp(abs(p),(0,'ff5843'),(.25,'e83023'),(.41,'a5181d'),(.50,'5d1720'))
    c=add(c,band(p,.14,.075),(37,46,41))
    c=add(c,cos(tau*(4*u-1.5*v))*sin(pi*v)*5)
    c=add(c,cos(tau*(u-.17)),(38,16,13))
    c=mix(c,'571429',S(.25,.0,minimum(v,1-v))*.78)
    return add(c,grain(u,v))
def wood(key,u,v):
    a=tau*u
    n=noise(u,v,16,7)
    twist=.024*sin(v*16)+.014*n
    q=u+twist
    streak=noise(q,v,29,5)+.43*noise(q,v,68,6)
    light=.42*cos(a-1.0)+.71*cos(a*2-1.6)+.24*sin(a*3-.4)
    if key=='twig':
        c=ramp(v,(0,'3c2430'),(.17,'804125'),(.38,'a1542c'),(.61,'934125'),(.73,'75361f'),(.93,'ab592c'),(1,'eca852'))
        c=add(c,light,(37,28,14))
        c=add(c,streak,(9,7,4))
        c=add(c,(band((q*9+.1*sin(v*13))%1,.5,.039)-band((q*9+.1*sin(v*13))%1,.43,.044)),(24,15,6))
        for x,y in [(.26,.41),(.73,.22),(.42,.66),(.83,.81)]:
            r,b=disk((u-x)*11,(v-y)*33)
            c=add(c,(band(r,1.2,.15)-band(r,1.5,.11))*cos(b+1),(23,16,5))
            c=mix(c,ramp(r,(0,'572321'),(.37,'d47428'),(.52,'ad5022'),(.67,'fdad4a'),(.76,'5c2724'),(1,'70321e')),S(1,.8,r))
        wraps=[(.674,.722),(.855,.895),(.949,.982)]
    else:
        c=ramp(v,(0,'163f31'),(.11,'488121'),(.34,'80a731'),(.56,'83ae27'),(.9,'a6ca39'),(1,'527927'))
        c=add(c,light,(49,40,16))
        c=add(c,streak,(7,6,4))
        c=add(c,S(.85,1.0,sin(12*a+twist*17))*(.46+.24*n),(34,29,21))
        for z in [.18,.40,.62,.84]:
            k=v-z+.0014*sin(3*a)
            c=add(c,-band(k,-.01,.021)*35)
            c=mix(c,add(ramp(k,(-.014,'264323'),(-.006,'b38a2e'),(.0,'f6ce51'),(.006,'e0ef6a'),(.012,'395624'),(.016,'47692f')),light*23),S(.019,.012,abs(k)))
        wraps=[(.095,.144),(.568,.614),(.88,.968)]
    for start,stop in wraps:
        k=(v-start)/(stop-start)
        c=mix(c,'361829',band(k,.5,.75)*.95)
        c=mix(c,cord(u,k),S(-.05,.03,k)*S(1.05,.97,k))
    return add(c,grain(u,v))
def pennant(i,u,v):
    bright=['fc4433','fff7e6','3895ff','ffd435','58cc55']
    dark=['9d1523','d39672','213095','e76515','107457']
    x=u-.5
    d=minimum(v*.5-abs(x),1-v)
    c=mix(dark[i],bright[i],.63+.28*sin(2.1*tau*u+.51*v)+.18*sin(v*pi))
    c=mix(c,dark[i],S(.11,.02,v)*.78+.61*band(v,.90,.055)+.48*band(d,0,.029))
    c=add(c,band(v,.966,.018)*38)
    c=mix(c,'fff4ad',S(.011,.004,abs(d-.042))*.84*S(.75,.38,sin(21*u+26*v)))
    # circle of colour on each flag, with a little folded boat in reserve
    y=(v-.62)*1.10
    r=np.hypot(x,y)
    c=mix(c,dark[i],S(.19,.17,r))
    c=mix(c,bright[(i+1)%5],S(.173,.153,r))
    k=maximum(abs(x)-.124-y*.65,maximum(y,-.061-y))
    sail=maximum(maximum(-y+.012,y-.129+1.32*abs(x+.012)),x-.018)
    c=mix(c,'fff8cc' if i!=0 else 'f54323',S(.01,-.003,minimum(k,sail)))
    return add(c,grain(u,v))
def paint(key,u,v):
    if key.startswith('tuft'):return tuft(u,v,key=='tuft')
    if key=='pad':return leafpad(u,v)
    if key=='cap':return cap(u,v)
    if key=='crimp':return metal(u,v)
    if key=='cloud':return cloud(u,v)
    if key in ('dew','pearl','daisy','dot'):return drop(key,u,v)
    if key in ('moss','stone','silt','basalt'):return rock(key,u,v)
    if key in ('petal','cream'):return blossom(key,u,v)
    if key=='paper':return paper(u,v)
    if key=='gold':return gold(u,v)
    if key=='red':return cord(u,v)
    if key in ('twig','bamboo'):return wood(key,u,v)
    if key.startswith('flag'):return pennant(int(key[-1]),u,v)
    a=tau*u
    if key=='edge':
        c=ramp(v,(0,'1f573e'),(.25,'287446'),(.45,'1d5c40'),(.68,'338438'),(.83,'74aa32'),(.932,'b4d744'),(1,'b0dc50'))
        c=add(c,cos(4*a+v)*5+sin(9*a)*5)
    if key=='green':
        c=ramp(v,(0,'133c35'),(.55,'74a729'),(.73,'91b830'),(.88,'456522'),(1,'382229'))
        c=add(c,cos(4*a+v)*12+sin(a)*16)
    if key=='ripple':
        c=ramp(v,(0,'629eae'),(.23,'85d4df'),(.50,'acfbff'),(.71,'efffff'),(.85,'fffdf6'),(1,'83c7dc'))
        c=add(c,cos(3*a+v)*11+sin(6*a)*6)
    if key=='leaf':
        x=sin(a)
        c=ramp(v,(0,'175239'),(.5,'83bf24'),(.79,'a4d927'),(1,'f9ec66'))
        c=add(c,cos(a-.6),(31,24,7))
        c=add(c,band(x,0,.075)*71-band(abs(x),.135,.099)*24+band(abs(x),.985,.043)*31)
        c=add(c,(band(((v-.21*abs(x))*5)%1,.5,.056)*21)*sin(v*pi))
    if key=='lacquer':
        c=ramp(v,(0,'331e26'),(.04,'ed8d27'),(.09,'ffdc64'),(.15,'753019'),(.25,'361e28'),(.72,'743326'),(.85,'9d4925'),(1,'4d2120'))
        c=add(c,8*cos(a*3)+9*sin(a))
        x=(u*4+.5)%1-.5
        r,b=disk(x,v-.515)
        g=r-.047*cos(5*b+.55)
        c=mix(c,'35162a',S(.234,.205,g))
        c=mix(c,'ffbe31',S(.19,.157,g))
        c=add(c,band(g,.130,.038)*34)
        c=mix(c,'fffcd4',S(.073,.04,r))
    if key=='pollen':
        c=ramp(v,(0,'97301e'),(.25,'e33f17'),(.56,'ff9512'),(.84,'ffce2a'),(.93,'fff372'),(1,'ffbd48'))
        c=add(c,cos(a*8-.5)*(1-v)*41+band(v,.72,.1)*band((u*8)%1,.44,.16)*61)
    if key=='silk':
        c=ramp(v,(0,'861825'),(.09,'db2229'),(.45,'f64224'),(.73,'cb2422'),(.81,'881722'),(.92,'ffb731'),(1,'91142a'))
        c=add(c,(20*cos(a*9+v)+13*sin(14*a)+21*cos(a)+8*noise(u,v,51,4))*S(.94,.75,v))
    if key=='rope':
        k=(v*3+u)%1
        c=ramp(k,(0,'b46021'),(.16,'f8b647'),(.47,'fff7ae'),(.85,'ffda7a'),(1,'b46021'))
        c=add(c,29*sin(a))
    if key=='race':
        i=(u*4).astype(int)
        x=(u*4)%1
        y=(v*2)%1
        c=mix('182940','fffdeb',(i+(v>=.5))%2)
        c=add(c,12*cos(tau*u*4)+8*sin(tau*v*2))
        c=mix(c,'df8a29',S(.058,.017,minimum(v,1-v)))
        c=add(c,band(minimum(v,1-v),.035,.013)*51)
    return add(c,grain(u,v))
def atlas():
    A=np.zeros((1024,1024,3),dtype=np.float32)
    for name,(x,y,w,h) in regions.items():
        v,u=np.mgrid[.5:h:1.,.5:w:1.]
        u=cl((u-M)/(w-2*M))
        v=cl((v-M)/(h-2*M))
        A[y:y+h,x:x+w]=paint(name,u,v)
    return np.clip(A,0,255)/255
if __name__=='__main__':
    from PIL import Image
    Image.fromarray((atlas()[::-1]*255).astype(np.uint8)).save('tmp/paint.png')
