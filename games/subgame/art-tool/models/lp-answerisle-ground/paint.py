"""Colour atlas painted in UV space, in display sRGB units.
The procedural brushes have a fixed seed. No external inputs or image libraries."""
from flora import *
from numpy import sin, cos, exp, sqrt, arctan2, maximum, minimum
def col(s):
    if isinstance(s,str):return np.array(list(bytes.fromhex(s)),float)
    return np.asarray(s,dtype=float)
def sat(t):return np.clip(t,0,1)
def curve(a,b,x):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def mix(a,b,t):
    return col(a)+(col(b)-col(a))*sat(t)[...,None]
def grad(t,*stops):
    return np.stack([np.interp(t,[s[0] for s in stops],[col(s[1])[j] for s in stops]) for j in range(3)],axis=-1)
def tint(c,k,rgb=(1,1,1)):return c+k[...,None]*np.array(rgb)
def ga(x,width=1):return exp(-(x/width)**2)
def dot(x,y,a,b,w,h=None):return sqrt(((x-a)/w)**2+((y-b)/(w if h is None else h))**2)
def noise(x,y,n,m,rng):
    x=x*n;y=y*m
    i=x.astype(int);j=y.astype(int)
    u=curve(0,1,x-i);v=curve(0,1,y-j)
    d=rng.normal(size=(m+2,n+2))
    return ((1-u)*d[j,i]+u*d[j,i+1])*(1-v)+v*((1-u)*d[j+1,i]+u*d[j+1,i+1])
def mark(c,x,y,a,b,r,h,lit,shade,alpha=1):
    d=dot(x,y,a,b,r,h)
    c=mix(c,shade,ga(dot(x,y,a+r*.09,b-h*.24,r*1.12,h*1.1))*.94*alpha)
    c=mix(c,lit,curve(1.14,.74,d)*alpha)
    return tint(c,ga(dot(x,y,a-r*.18,b+h*.34,.57*r,.35*h))*34*alpha)

def flowerpaint(x,y,n,back,rng):
    x=x*2-1;y=y*2-1
    a=arctan2(y,x)
    r=sqrt(x*x+y*y)
    count=5 if n in (2,4) else 4
    b=((a+pi/count)%(2*pi/count)-pi/count)*count/5
    if n==5:n=2
    d=np.abs(b)
    q=(a-b*5/count)*count/(2*pi)
    # Shape of the petal skirts in UV
    R=.988-.48*(d/.63)**2.73
    rr=r/R
    beam=cos(a-2.16)
    palettes=[('c04a10','fb9411','ffda21','fff588','ffffc9'),
              ('ac254c','e84066','ff87a9','ffc1ce','fff1de'),
              ('b86739','f2bf72','ffefd3','fffdf4','fffffe'),
              ('432f91','5653d9','6998ff','a5ceff','e8f7ff'),
              ('b83c21','fa6631','ffa34a','ffcd80','ffefd1')]
    dark,deep,mid,light,edge=palettes[n]
    stripes=2.4*sin(b*37+2*r+sin(q))+1.8*sin(b*87-r*3)+1.4*cos(b*114+q)
    if back:
        c=grad(r,(0,'385735'),(.26,'759523'),(.35,dark),(.685,mid),(1,light))
        c=mix(c,'714139',.24*ga(r-.48,.32))
        c=tint(c,6*beam+stripes-21*ga(d-.585,.16)+7*cos(5*a))
        v=.31+.22*curve(.64,.08,d)
        sep=grad(r,(0,'376332'),(.19,'598028'),(.49,'b6c747'))
        sep=tint(sep,12*ga(b,.06)-6*sin(5*a))
        c=mix(c,'703627',.51*ga(r-v,.054))
        c=mix(c,sep,curve(.016,-.012,r-v))
        return mix(c,mid,.57*curve(.895,1.,rr))
    c=grad(r,(0,dark),(.304,dark),(.39,deep),(.59,mid),(.855,light),(1.02,mid))
    c=tint(c,beam*6+5*sin(3*q)+stripes*curve(.29,.55,r),[1,1,1.3])
    # Crests, troughs and a brush of reflected colour on the petal lip
    c=mix(c,dark,.70*ga(d-.63,.105)*curve(.27,.46,r)+.115*ga(b-.2,.15))
    c=mix(c,light,.65*ga(b+.112,.137)*ga(r-.63,.36))
    c=mix(c,deep,.40*ga(b-.02,.043)*ga(r-.55,.17)+.28*ga(d-.21,.024)*ga(r-.47,.14))
    c=mix(c,dark,.47*curve(.912,1.025,rr))
    c=mix(c,edge,(.56+.18*cos(count*a))*ga(rr-.906+.021*sin(b*12),.063))
    c=mix(c,edge,.74*ga(b+.115,.085)*ga(r-.75,.084))
    # Tiny pairs of stamens on filaments
    for i in range(count*2):
        t=i*pi/count-.13
        rad=.374+.067*(i%2)+.018*sin(i*4)
        dist=x*cos(t)+y*sin(t)
        dif=x*sin(t)-y*cos(t)
        c=mix(c,'873419',.65*ga(dif,.016)*curve(rad+.025,rad-.03,dist)*curve(.21,.32,dist))
        c=mark(c,x,y,rad*cos(t),rad*sin(t),.027,.032,'ffdd46','973922')
    # Rounded, warm gold centre; an ochre contact crescent below
    c=mix(c,'75231d',.80*ga(dot(x,y,.006,-.032,.345),1.09)*curve(.409,.296,r))
    g=dot(x,y,-.082,.110,.368)
    hub=grad(g,(0,'fff9a0'),(.29,'ffdc2b'),(.57,'ffac0a'),(.84,'e77407'),(1,'b54a0c'),(1.4,'913119'))
    for i in range(28):
        t=i*2.399;rad=.268*sqrt(i/28)
        hub=mark(hub,x,y,cos(t)*rad,sin(t)*rad,.045,.041,'ffe44a' if i%3 else 'fff792','b94913',.41)
    hub=mix(hub,'fffaca',.94*ga(dot(x,y,-.097,.14,.068,.052)))
    return mix(c,hub,curve(.322,.293,r+.006*sin(a*12)))

def foliage(x,y,k,rng):
    sets=[
        ('20482c','3e7a33','72b235','abda3f','f6ed72','efff98'),
        ('123e32','256137','429844','79cc49','cef261','d3ff94'),
        ('713821','a05a28','d89731','efbd4a','ffdf81','ffed9c'),
        ('4b6e89','7695a3','adc9cb','d6ecec','fffdf4','ffffff'),
        ('2e4f36','546d34','96ad4f','c0ce68','f1de85','f9ec94'),
        ('5c4a31','8a753b','b49c50','d9bf6b','f4da88','fff0a4')]
    bot,root,mid,top,lit,edge=sets[k]
    h=y+.042*sin(x*5+1.3)+.032*cos(x*13+y*5)
    c=grad(h,(0,bot),(.173,root),(.414,mid),(.699,top),(1,lit))
    # alternating long gouache strokes following the fold, softly broken
    u=x+.012*sin(y*7+x*6)*sin(x*pi)
    mott=noise(x,y,27,5,rng)
    grain=noise(x,y,68,12,rng)
    levels=3.6*mott+2.3*grain+2*sin(63*u+sin(8*y))
    c=tint(c,levels)
    c=mix(c,bot,.24*curve(.480,.54,x)+.12*ga(x-.83,.106)+.10*ga(x-.14,.028))
    c=mix(c,lit,.25*ga(x-.35,.15)*ga(y-.67,.5))
    c=mix(c,root,.34*ga(u-.536,.019))
    c=mix(c,edge,ga(u-.48,.016)*(.27+.39*y)+.17*ga(u-.45,.038))
    c=mix(c,edge,.51*ga(x-.016,.012)*curve(.05,.7,y)+.26*ga(x-.993,.019))
    c=tint(c,7*cos(40*u+2*sin(y*14))*ga(y-.74,.17))
    # Staggered traces of the fine veins running towards the point
    if k<4:
        for j in range(6):
            t=.23+j*.094
            dx=(x-.49)*(-1 if j%2 else 1)
            d=dx-.40*(1-exp(-maximum(y-t,0)*6))
            mask=ga(y-t-.109,.081)*curve(.0,.07,dx)
            c=mix(c,bot,.19*ga(d-.015,.019)*mask)
            c=mix(c,edge,.23*ga(d,.014)*mask)
    if k==3:
        snow=.645+.057*sin(x*8)+.014*cos(x*22)+.025*mott
        c=mix(c,'71a1be',ga(y-snow+.016,.023)*.56)
        c=mix(c,'fffefa',(.61+.082*grain)*curve(-.005,.036,y-snow))
        c=mix(c,'ffffff',ga(y-snow-.017,.013))
    for i in range(17 if k==3 else 9):
        a=rng.uniform(.1,.89);b=rng.uniform(.42,.85)
        r=rng.uniform(.006,.019)
        c=mark(c,x,y,a,b,r,r*.63,edge,root,rng.uniform(.38,.72))
    return c

def cap(x,y,rng,back):
    x=2*x-1;y=2*y-1
    r=sqrt(x*x+y*y)
    a=arctan2(y,x)
    if back:
        q=a*43+sin(6*a+r*2)+sin(22*a)
        c=grad(r,(0,'4a2030'),(.36,'793730'),(.79,'df975b'),(.899,'ffe199'),(.94,'ba4424'))
        return tint(c,curve(.18,.5,r)*curve(.95,.885,r)*(16*cos(q)-16*ga(sin(q*.5),.32)+7*sin(q*2)))
    k=dot(x,y,-.241,.35,1.2)
    c=grad(k,(0,'ffac63'),(.3,'fb763e'),(.62,'e34f2c'),(.97,'ae2f23'),(1.27,'702027'))
    c=tint(c,cos(a*24+r*3)*2+3*sin(31*x+18*y)*sin(22*y))
    c=mix(c,'ffb258',ga(r-.834,.062)*.24)
    c=mix(c,'802423',.60*curve(.79,.98,r))
    c=mix(c,'ffcd87',.89*ga(r-.923+.013*sin(9*a),.018))
    spots=[(-.45,.32,.135),(-.25,.46,.046),(-.125,-.11,.123),(.37,.28,.152),
           (.33,-.34,.073),(-.61,-.13,.062),(-.43,-.52,.095),(.63,-.19,.114),
           (-.04,.685,.102),(.58,.465,.048),(.135,-.71,.078),(-.28,-.245,.045)]
    for i,(u,v,w) in enumerate(spots):
        d=dot(x,y,u,v,w,w*.92)
        c=mix(c,'7c2016',.68*ga(dot(x,y,u+.004,v-.019,w*1.2,w*1.14)))
        spot=grad((y-v)/w,(-1,'ffbb72'),(-.48,'ffdf9d'),(.62,'fff6c7'),(.92,'fffdf3'))
        c=mix(c,spot,curve(1.02,.865,d+.046*sin(5*arctan2(y-v,x-u)+i)))
    return c
def fallen(x,y,i,rng):
    dark,mid,light=[('9d2d17','f9711b','ffca43'),('b0450b','ffb422','fff17e'),('7c1821','e54523','ff982a')][i]
    d=x-.5
    c=grad(y,(0,dark),(.45,mid),(.99,light))
    c=mix(c,dark,.28*curve(-.05,.04,d)+.14*ga(d-.38,.09))
    for j in range(4):
        for side in [-1,1]:
            a=d*side
            z=y-.12-.17*j-.39*a-.45*a*a-.024*side
            f=curve(-.02,.07,a)*curve(.52,.13,a)
            c=mix(c,dark,.63*ga(z+.021,.023)*f)
            c=mix(c,light,.99*ga(z,.013)*f)
    c=mix(c,dark,.71*ga(d-.029,.031))
    c=mix(c,'ffdf7d',.89*ga(d,.024))
    for j in range(10):
        c=mark(c,x,y,rng.uniform(.14,.87),rng.uniform(.2,.72),.013,.009,light,dark,.55)
    return c
def berry(x,y,rng):
    x=x*2-1;y=y*2-1
    a=arctan2(y,x)
    r=sqrt(x*x+y*y)
    beam=cos(a+1.99)
    f=r-.135*beam*curve(.1,.57,r)*curve(.845,.556,r)
    c=grad(f,(0,'b1241e'),(.20,'fa5931'),(.39,'ff4934'),(.61,'e51d2b'),(.743,'922033'),(.86,'621b29'),(1,'672822'))
    c=mix(c,'ff9949',ga(f-.33,.122)*curve(.41,1.,beam)*.45)
    c=mix(c,'ff8071',.43*ga(r-.691,.041)*curve(.06,-.89,beam))
    # an inset, dried five-point calyx, warm rim and two windows of light
    star=.115+.076*cos(5*a+.72)+.017*sin(10*a)
    c=mix(c,'71182a',ga(r-.091,.158)*.69)
    c=mix(c,'ff9358',.62*ga(r-star-.02,.027))
    c=mix(c,'461c20',curve(.016,-.013,r-star))
    c=mix(c,'dc7d41',ga(r,.040))
    d=dot(x,y,-.296,-.365,.145,.110)
    c=mix(c,'ffb575',ga(d,1.3)*.87)
    c=mix(c,'fffacb',curve(1.,.27,d)*.99)
    c=mix(c,'fff8bd',.98*ga(dot(x,y,-.114,-.454,.046,.041)))
    for i in range(33):
        u,v=rng.uniform(-.63,.63),rng.uniform(-.63,.63)
        c=mix(c,'ffe490',.55*ga(dot(x,y,u,v,.012,.018)))
    c=mix(c,grad(y,(-1,"481f23"),(-.74,"801b25")),curve(-.68,-.745,y)*curve(-.65,-.729,x))
    return c
def shafts(x,y,key,rng):
    a=2*pi*x
    w=x+.012*sin(y*10+x*7)+.009*sin(17*y)
    grain=noise(x,y,31,5,rng)
    q=cos(a-4.21)
    if key=='rush':
        c=grad(y,(0,'646531'),(.058,'d4994d'),(.089,'6b341d'),(.249,'934923'),(.76,'ae6731'),(.83,'d18a48'),(.897,'793620'),(.935,'c88c45'),(1,'fcd578'))
        c=tint(c,26*q+10*cos(2*a-1.6)+4*grain)
        for j in range(26):
            v=.121+j*.027
            b=12*x+.27*sin(j*4.)+.23*cos(j)+.08*grain
            h=y-v-.007*cos(b*2*pi)
            c=mix(c,'59261f',.42*ga(h,.009))
            c=mix(c,'ffd373',(.19+.11*q)*ga(h-.009,.006))
        for i in range(84):
            c=mark(c,x,y,rng.random(),rng.uniform(.124,.8),.013,.0045,'ffc971','592314',.58)
        return c
    if key=='stipe':
        c=grad(y,(0,'a35434'),(.27,'f6b981'),(.49,'ffe5ad'),(.62,'edac68'),(.675,'a65433'),(.717,'fff4c9'),(.832,'ffdb99'),(1,'a05835'))
        return tint(c,14*q+6*grain+7*cos(w*87))
    if key in ('bark','twig'):
        if key=='bark':
            c=grad(y,(0,'412932'),(.43,'885338'),(.5,'65382c'),(.54,'b2794b'),(.65,'936547'),(.89,'79513a'),(1,'542b26'))
            c=tint(c,grain*5+5*cos(w*53)+20*q+4*sin(16*y+34*w))
            for i in range(7):
                u,v=rng.uniform(.07,.9),rng.uniform(.18,.88)
                c=mark(c,x,y,u,v,.046,.012,'daa578','492326',.72)
        else:
            c=grad(y,(0,'204232'),(.2,'3b762f'),(.47,'4b912c'),(.54,'366f2d'),(.77,'6a9d2c'),(.92,'729f33'),(1,'34632b'))
            c=tint(c,19*q+4*grain+6*cos(w*32))
        return c
    c=grad(y,(0,'44472e'),(.17,'79803f'),(.4,'a1a84a'),(.73,'babe66'),(.91,'dcc372'),(1,'94502a'))
    c=tint(c,22*q+5*grain+4*sin(w*50))
    for v in (.255,.601,.906):
        h=y-v+.006*cos(a)
        c=mix(c,'5c471c',.81*ga(h,.009)+.31*ga(h-.028,.024))
        c=mix(c,'f8e48d',.77*ga(h+.012,.006))
    return c
def soil(x,y,wet,rng):
    # Brow, occlusion under the rolled shoulders, and ambient bounce from
    # the next furrow. Coordinates tied to the 40 cm pitch of the planting rows.
    a=abs(x-.5)
    n=noise(x,y,9,12,rng)
    k=noise(x,y,23,27,rng)
    g=noise(x,y,62,48,rng)
    f=noise(x,y,125,145,rng)
    t=(y-.5)/(.674*.40)+.015*k+.024*n+.005*g
    z=t-np.round(t)
    end=curve(.412,.298,a+.007*n)
    height=curve(.48,.127,abs(z))*end
    light=curve(-.49,-.08,z)*curve(.43,.15,z)
    grad1=.32+.44*height+.24*light*end-.27*ga(z+.322,.11)*end
    grad1+=.055*n+.035*k+.024*g+.018*f
    grad1+=.084*ga(z-.175,.065)*end+.10*ga(x-.161,.029)*height
    grad1-=.27*ga(x-.845,.032)*height
    m=maximum(a,abs(y-.5))
    grad1-=.14*ga(m-.391,.012)
    grad1+=.15*ga(m-.416,.023)
    grad1-=curve(.413,.469,m)*.46
    if wet:
        ramps=[(-.3,'321e1c'),(.015,'4b2822'),(.33,'61362a'),(.6,'7d4633'),(.95,'955638'),(1.3,'bc7952')]
        shade='3e2020'
    else:
        ramps=[(-.3,'462022'),(.015,'663425'),(.33,'8d5133'),(.6,'ad6a42'),(.95,'ce8950'),(1.3,'fbbb6e')]
        shade='582a20'
    c=grad(grad1,*ramps)
    # Blunt, crumbling cut round the four sides
    d=m+.0035*k+.0015*g
    c=mix(c,shade,.51*ga(d-.443,.004)+.27*ga(d-.479,.005))
    c=mix(c,'ffc982',(.21 if wet else .39)*ga(d-.433,.005))
    # fissures in each ridge
    for j in range(3):
        for i in range(10):
            u=rng.uniform(.141,.862)
            v=.5+.2696*(j-1)+rng.uniform(-.07,.07)
            for L in range(rng.integers(2,6)):
                u1=u+rng.uniform(-.03,.03)
                v1=v+rng.uniform(.006,.022)
                p=sat(((x-u)*(u1-u)+(y-v)*(v1-v))/((u1-u)**2+(v1-v)**2))
                dx=x-u-p*(u1-u);dy=y-v-p*(v1-v)
                r=.0011+.0011*sin(pi*p)
                c=mix(c,shade,.64*ga(sqrt(dx*dx+dy*dy),r))
                c=mix(c,'ffcf88',(.14 if wet else .25)*ga(sqrt((dx-.0015)**2+(dy+.0035)**2),r))
                u,v=u1,v1
    # Broken soil, little stones and bits of husk. Paint just the region
    # underneath the tip of the brush for the scatter.
    for j in range(1570):
        u,v=rng.uniform(.041,.961,2)
        r=rng.uniform(.0034,.0145) if j<280 else rng.uniform(.0011,.005)
        if abs(((v-.5)/.27+.5)%1-.5)<.176:r*=.78
        h=r*rng.uniform(.34,.85)
        angle=rng.normal()*.42
        rect=(slice(max(0,round((v-2*r)*len(c))),round((v+2*r)*len(c))+1),
              slice(max(0,round((u-2*r)*len(c))),round((u+2*r)*len(c))+1))
        a0=x[rect]-u;b0=y[rect]-v
        X=(a0*cos(angle)+b0*sin(angle))/r
        Y=(b0*cos(angle)-a0*sin(angle))/h
        R=sqrt(X*X+Y*Y)+.11*cos(arctan2(Y,X)*5+j)
        W=rng.uniform(.37,.92)
        lit=rng.choice(['ffc16c','ebae72','ab724c','d59251','b77247','884a33'])
        if j%6==1:lit='e1ac75' if not wet else 'c68b64'
        if j%7==0:lit=shade
        chip=mix(shade,lit,curve(-.87,.47,Y-.32*X))
        c[rect]=mix(c[rect],shade,.84*ga(dot(X,Y,.15,-.4,1.17,1.28))*W)
        c[rect]=mix(c[rect],chip,curve(1.23,.69,R)*W*(.79 if wet else 1))
        c[rect]=tint(c[rect],W*ga(dot(X,Y,-.25,.45,.52,.25))*35)
    if wet:
        pool=curve(.35,.49,abs(z)+.032*n+.04*k+.013*g+.012*f)*curve(.39,.25,a)
        c=mix(c,'392326',pool*.86)
        c=mix(c,'a17157',pool*curve(.15,.49,g*.3+n*.2+sin(y*510)*.14)*.70)
        c=tint(c,32*curve(.83,1.14,grad1)*curve(.0,1.,f+.27*k))
        c=mix(c,'efb879',.7*pool*curve(.9,1.46,g+.45*f)*ga(sin(y*592),.43))
    return c

def atlas():
    img=np.zeros((1024,1024,3))
    for key,(u,v,w,h) in boxes.items():
        seed=117 if key.startswith('soil') else sum(map(ord,key))+75
        rng=np.random.default_rng(seed)
        # Supersample the flower disks. Fine details are already band limited
        # on the other patches.
        k=2 if key.startswith(('petal','cap','calyx','berry','fall')) else 1
        y,x=np.mgrid[0:h*k,0:w*k]
        x=(x+.5)/(k*w);y=(y+.5)/(k*h)
        if key.startswith('soil'):c=soil(x,y,int(key[-1]),rng)
        elif key.startswith(('petal','calyx')):c=flowerpaint(x,y,int(key[-1]),key.startswith('calyx'),rng)
        elif key.startswith(('leaf','sedge')):c=foliage(x,y,int(key[-1])+(4 if key.startswith('sedge') else 0),rng)
        elif key.startswith('fall'):c=fallen(x,y,int(key[-1]),rng)
        elif key in ('cap','gill'):c=cap(x,y,rng,key=='gill')
        elif key=='berry':c=berry(x,y,rng)
        else:c=shafts(x,y,key,rng)
        if k>1:c=c.reshape(h,k,w,k,3).mean((1,3))
        c+=rng.normal(size=(h,w,1))*1.32
        img[v-6:v+h+6,u-6:u+w+6]=np.pad(c,((6,6),(6,6),(0,0)),mode='edge')
    return np.clip(img,0,255)
