"""Briar Post | hand-authored colour fields, stamps and highlights.
The painting is supersampled in sRGB, then reduced to the common JPEG.
All measurements refer to the final 512px atlas. No vertex colour or scene lights.
"""
import numpy as np
from numpy import sqrt,sin,cos,exp,abs,maximum as mx,minimum as mn,hypot,clip,pi

def sat(x):return clip(x,0.,1.)
def sm(a,b,x):
    v=sat((x-a)/(b-a))
    return v*v*(3-2*v)
def bump(x,r):return exp(-((x/r)**2))
def ink(hex):return np.array(list(bytes.fromhex(hex)),float)
def mix(a,b,t):
    if type(a)==str:a=ink(a)
    if type(b)==str:b=ink(b)
    return (1-t[...,None])*a+t[...,None]*b
def add(a,b):return a+b[...,None]
def ramp(t,*stops):
    c=stops[0][1]
    for (a,_),(b,d) in zip(stops,stops[1:]):c=mix(c,d,sm(a,b,t))
    return c
def line(x,y,A,B):
    a,b=A;u=B[0]-a;v=B[1]-b
    t=sat(((x-a)*u+(y-b)*v)/(u*u+v*v))
    return hypot(x-a-u*t,y-b-v*t)
def chain(x,y,*p):return np.minimum.reduce([line(x,y,a,b) for a,b in zip(p,p[1:])])
def roundbox(x,y,a,b,r):
    u=abs(x)-a+r;v=abs(y)-b+r
    return r-mn(0,mx(u,v))-hypot(mx(0,u),mx(0,v))
def oval(x,y,a,b,tilt=0):
    u=x*cos(tilt)+y*sin(tilt);v=y*cos(tilt)-x*sin(tilt)
    return (1-hypot(u/a,v/b))*mn(a,b)
def emboss(c,d,k=1.,gold=True):
    # Sculpt a raised rounded edge from the painted outline, with a soft
    # warm penumbra and a much narrower light reflected around the rim.
    v=d/k;dy,dx=np.gradient(d)
    l=(.49*dx+.88*dy)/mx(hypot(dx,dy),.0001)
    c=mix(c,'52132b',.59*sm(-.16,-.01,v-.045*l))
    c=mix(c,'601321',.53*sm(-.056,0.,v-.008))
    if gold:
        tint=ramp(v+.020*l,(-.025,'853517'),(.019,'d67922'),(.068,'ffca4c'),(.15,'ed8a1c'))
        tint=add(tint,l*(19+26*bump(v-.056,.052))+28*bump(v-.052,.018))
    else:
        tint=ramp(v,(-.04,'721629'),(.015,'b32326'),(.075,'ed4933'),(.18,'c83421'))
        tint=add(tint,l*38+24*bump(v-.045,.021))
    return mix(c,tint,sm(-.022,.01,v))

def stamp(c,x,y,mini=False):
    a=np.arctan2(y,x)
    r=hypot(x,y)+.022*sin(a*5+.6)+.017*sin(a*9-2)+.013*cos(a*3)
    sh=hypot((x-.06)*.96,(y-.116))
    c=mix(c,'763029',.48*sm(1.34,.86,sh))
    c=mix(c,'5e1224',.65*sm(1.12,.98,sh))
    rim=ramp(r,(.2,'c33325'),(.63,'aa1b28'),(.705,'651328'),(.755,'ad1423'),(.838,'f3472b'),(.926,'dc301f'),(1.,'881222'))
    rim=add(rim,-(x*.43+y*.80)*(28+23*bump(r-.87,.093)))
    rim=add(rim,75*bump(r-.862,.035)*sm(.15,.85,-y-.54*x)+32*bump(r-.654,.024)*sat(y+.65*x))
    # rolled wax glints
    for u,v,w,h,an in [(-.57,-.66,.15,.048,-.68),(-.79,-.344,.067,.037,-.94),(.40,.695,.14,.029,-.6)]:
        rim=mix(rim,'ffde93',sm(-.042,.021,oval(x-u,y-v,w,h,an))*.85)
    if not mini:
        u=x*.987-y*.16;v=x*.16+y*.987
        d=roundbox(u,v,.5,.34,.056)
        d=mn(d,chain(u,v,(-.49,-.32),(0,.062),(.49,-.32))-.044)
        d=mn(d,line(abs(u),v,(.48,.323),(.174,-.06))-.025)
        rim=emboss(rim,d,1,False)
        rim=add(rim,20*sm(0,.18,d))
    else:
        rim=add(rim,35*bump(r-.5,.12))
    return mix(c,rim,sm(1.015,.976,r))

def wings(c,x,y):
    u=abs(x)
    # Three overlapping, tapered gold feathers on either side of the seal
    for i in (2,1,0):
        x0=.48
        w=[1.56,1.38,1.17][i]
        t=sat((u-x0)/w)
        yc=[-.135,.19,.48][i]-(.13+.16*(2-i))*t-.389*t**3
        h=(.25-i*.023)*(.90+.42*sin(pi*t)-.34*t)
        d=mn(h-abs(y-yc),(x0+w-u+.48*(y-yc))*.93)
        d=mn(d,oval(u-x0-w+.26,y-yc,.286,h*1.17,-.22)+mx(0,(.78-t)*w*1.4))
        d=mn(d,u-.59)
        c=emboss(c,d,.86)
        c=add(c,24*bump(y-yc+.045,.034)*sm(.3,.6,t)*sm(1,.88,t))
    return c

def paper(x,y,wing=True):
    u=abs(x);v=abs(y)
    # plan follows the six clipped corners of the folded letter
    edge=mn(mn(.984-v-.071*u,.986-u+.041*y),mn(1.21-.743*u-.678*v,1.19-.492*u-.891*v))
    c=mix('ffe6b4','e29a65',sat(.23+.34*y+.43*u**2+.10*x))
    c=add(c,13*cos(5*x+1.)+7*bump(y+.5,.48))
    seam=y-.87+.82*u
    c=add(c,-50*bump(seam-.006,.041)+25*bump(seam-.085,.05)+11*sm(.0,.65,seam))
    # shadow and folded-over triangular flap
    flap=y+.86-.98*(1-sqrt(x*x+.013))
    c=mix(c,'923b32',.50*sm(.15,.025,flap)*sm(-.045,.018,flap))
    c=mix(c,'752838',.66*bump(flap-.005,.018))
    face=mix('ffefc7','e39e6c',sat(.17+.31*y+.36*x+.21*u**2))
    face=add(face,20*bump(flap+.074,.05)-30*bump(flap+.006,.028)+14*bump(y+.69,.20))
    c=mix(c,face,sm(.006,-.012,flap))
    c=add(c,-40*sm(.14,0,edge)+21*bump(edge-.086,.029)+10*bump(edge-.16,.062))
    c=mix(c,'ac5335',sm(.011,-.037,edge)*.68)
    if wing:
        c=wings(c,x/.385,(y-.102)/.36)
        c=stamp(c,(x+.01)/.409,(y-.073)/.378)
    else:
        c=stamp(c,x/.32,(y+.023)/.445,True)
        # A little thorn pokes up through the sheet, with a violet split at its foot.
        a=x-.35;b=y+.48
        c=mix(c,'611d36',.87*sm(-.145,.04,oval(a,b,.195,.102,-.17)))
        t=sat((-b+.016)/.371)
        w=.139*(1-t**1.42)
        d=mn(mn(-b+.061,b+.347),w-abs(a-.131*t*t))
        spine=mix('a64d17','ffd234',sat(.78-3.42*a+.35*t))
        c=mix(c,add(spine,36*bump(a+.045-.135*t*t,.028)),sm(-.041,.018,d))
    return c

def reverse(x,y):
    # wine-red leather paper with a raised winding post horn
    u=abs(x);v=abs(y)
    d=mn(mn(.981-v-.07*u,.951-u+.032*y),mn(1.172-.755*u-.666*v,1.156-.456*u-.89*v))
    c=mix('551532','bb2e3b',sat(.78-.33*y-.13*x-.55*u**2-.37*y*y))
    c=add(c,-16*bump(u-.635,.112)+12*bump(u-.75,.11)+7*cos(x*7+y*2))
    c=emboss(c,.037-abs(d-.103),.47)
    c=add(c,-13*sm(.05,-.01,d)+22*bump(d-.210,.009))
    # Loop, curled bell and flared mouthpiece of a golden postal bugle
    X=-x*1.19-.022*y;Y=y-.018*x
    ring=.098-abs(hypot((X+.018)*1.04,Y+.017)-.317)
    arc=.073-abs(hypot((X+.065)*.84,Y+.221)-.529)
    arc=mn(arc,mn(Y+.225,.14-X))
    arc2=.054-abs(hypot((X-.087)*.95,Y+.212)-.50)
    arc2=mn(arc2,mn(Y+.197,X+.01))
    bell=mn(mn(Y+.265,.04-Y),.078+(.015-Y)*.385-abs(X+.653-Y*.16))
    lips=oval(X+.699,Y+.246,.203,.06,-.14)
    mouth=oval(X-.611,Y+.205,.112,.052,.19)
    return emboss(c,np.maximum.reduce([ring,arc,arc2,bell,lips,mouth]),.80)

def dart(x,y,top):
    a=abs(x)
    w=np.interp(y,[0,.449,.754,.988],[.20,.595,.851,1.0])
    edge=(w-a)
    if top:
        c=mix('ffecc0','db9060',sat(.08+.14*x+.15*y+.25*a))
        # centre pleat, curved striations running down the fold
        c=add(c,-50*bump(x,.036)+27*bump(abs(x)-.059,.034))
        f=(a-.096)/mx(w-.09,.05)
        c=add(c,8*cos(8*f+1.5)+14*bump(f-.32,.19)-10*bump(f-.78,.082))
        c=add(c,-35*sm(.064,.008,edge)+18*bump(edge-.043,.021))
        # Airmail barber-pole, rubbed bright at the creases.
        stripe=(y*5.38+.71*edge+.025*sin(9*y))%1
        for a0,col,shade in [(.20,'f95642','a52133'),(.727,'25b4ac','144760')]:
            airmail=mix(col,shade,sm(.18,-.03,edge)*.58)
            airmail=add(airmail,32*bump(edge-.036,.026)+9*sin(17*y))
            mask=sm(.152,.126,abs(stripe-a0))*sm(.187,.171,edge)*sm(.04,.14,y)*sm(.96,.89,y)
            c=mix(c,airmail,mask)
        c=add(c,-25*bump(edge-.193,.011)*sm(.08,.25,y)*sm(.94,.83,y))
        rear=.88+.085*a-y
        c=add(c,16*bump(rear-.024,.023)-28*bump(rear,.019))
        c=stamp(c,x/.365,(y-.642)/.132)
        c=add(c,-29*bump(y,.043))
    else:
        f=a/mx(w,.1)
        c=ramp(f,(0,'713455'),(.066,'582847'),(.134,'ac6391'),(.364,'744472'),(.45,'522747'),(.54,'ac78a9'),(.792,'f8cfe3'),(.969,'c589b1'),(1,'fbb1a0'))
        c=add(c,15*cos(6*y+2)-14*x+27*bump(f-.568,.038)+12*bump(f-.144,.033))
        c=mix(c,'f6bb87',sm(.926,.96,f))
    return c

def flame(u,t):
    a=2*pi*u
    swirl=a+.8*sin(t*8)+.57*t
    # lobed white core with licking ochre streams
    v=t+.039*cos(swirl*4-.4)+.014*sin(swirl*7+1)-.042*sin(a-1.24)
    c=ramp(v,(-.05,'fffcd7'),(.198,'ffffe9'),(.384,'fff991'),(.536,'ffd035'),(.721,'ff8b1c'),(.982,'ff5719'))
    c=mix(c,'fffce7',.74*sm(.52,.25,v))
    bright=sat((.56+.48*sin(5*swirl-1.37)+.23*sin(8*swirl+t*5)))
    c=mix(c,'fff679',.76*bright**2*sm(.36,.614,t))
    c=mix(c,'fffdf1',.73*bump(cos(swirl*3-1.14),.24)*sm(.22,.42,t)*sm(.686,.42,t))
    # honey around the edge, three pools of near-white light
    v1=hypot((t-.293)*2.3,cos(a)*.56)
    v2=hypot(t*2.70,.21*cos(a))
    w=mn(v1,v2)+.02*sin(swirl*5.0)
    col=ramp(w,(.103,'ffffee'),(.248,'fffcd7'),(.398,'fff366'),(.58,'ffb31c'),(.72,'f67a1b'))
    col=mix(col,'fffbd2',.33*bump(w-.364,.045)*sm(.27,.82,bright))
    return mix(col,c,sm(.451,.63,t))
def stem(t,u):
    a=2*pi*u
    k=cos(a+2.87+.29*sin(14*t))
    stripe=a*3+.64*sin(t*15)+1.5*sin(t*9)
    # one twisting ribbon, warm key and a quieter lavender reflected light
    c=ramp(k,(-1,'331536'),(-.42,'491738'),(.31,'7c2444'),(.78,'a73450'),(1,'ce5258'))
    c=add(c,12*sin(stripe)+9*cos(2*stripe+.5)+4*sin(stripe*5+4*t)+5*cos(t*31))
    c=mix(c,'ffa779',.39*sm(.3,.96,k)*sm(.66,1,cos(stripe+.2))*sm(-.75,1,sin(36*t)))
    c=mix(c,'4d1838',.6*bump(t-.65,.10)+.4*bump(t-.36,.058))
    return c

def tip(u,v,pink=False):
    # rectify UVs at fan tips
    f=(u-.5)/mx(.04,mn(1,(1-v)*((1/.286) if pink else 1)))+.5
    a=2*pi*f
    n=cos(a-2.66+.26*sin(v*4))
    if pink:
        c=ramp(n,(-1,'7a153b'),(-.25,'ae1940'),(.12,'dc3054'),(.84,'fa6272'),(1,'ff8a88'))
        c=mix(c,'ffa38b',sm(.58,1,v)*.57)
        c=add(c,40*bump(n-.985,.058)-50*bump(v,.054)+12*sin(3*a))
    else:
        c=ramp(n,(-1,'aa3619'),(-.27,'e7671e'),(.36,'ffac1d'),(.91,'ffda54'),(1,'fff099'))
        c=mix(c,'ffe065',sm(.52,1,v)*.5)
        c=add(c,-40*bump(v,.092)+19*bump(v-.24,.093))
    return c

def leaf(c,x,y):
    # lanceolate leaf, axil and two swept soft secondary veins
    k=sat(y)
    w=(sin(pi*k)**.804)*(.89+.27*k)
    X=x+.29*sin(k*5)
    g=mn((w-abs(X))*.5,mn(k,1-k))
    c=mix(c,'38112e',sm(-.205,.0,g)*.82)
    l=mix('437033','b9cb38',sat(.8-.37*y-.33*X+.21*sin(y*4)+.15*cos(X*6)))
    l=add(l,(-56*sm(.12,-.02,g)+52*bump(g-.075,.057)*sat(.3-X)))
    l=add(l,27*bump(X+.06,.10)-45*bump(X-.10,.115))
    for t in (.22,.45,.68):
        h=y-t-.25*abs(X)
        l=add(l,(25*bump(h+.035,.043)-22*bump(h,.055))*sm(.05,.3,abs(X))*sm(.9,.65,abs(X)))
    return mix(c,l,sm(-.016,.024,g))

def briar(u,t,j):
    a=j*pi/4-.046
    h=[1,-1,1,1,-1,1,-1,-1][j]
    f=(u-.5)/mx(.025,mn(1,(1-t)/.236))+.5
    theta=f*2*pi-pi
    swirl=theta+.36*h*sin(t*9+.17)+.23*sin(t*4-j)
    light=cos(swirl+a+2.28)
    # model the two round ridges of the rising, twisting stem
    ribs=.5+.5*cos(2*swirl-1.8*h*t+1.)
    n=sat(.59+.28*light+.26*ribs-.19*cos(3*swirl+2*t))
    root=ramp(n,(0,'2f1733'),(.34,'411939'),(.68,'6d2349'),(.96,'a4425c'))
    body=ramp(n,(0,'481532'),(.36,'7b1c38'),(.70,'bd3140'),(.985,'ee6050'))
    c=mix(root,body,sm(.172,.82,t))
    # sweeping bark brush strokes
    stroke=swirl+.68*h*t
    c=add(c,5*sin(7*stroke)+3*sin(11*stroke-.27)+2*sin(16*stroke+sin(t*16)))
    c=add(c,19*bump(cos(stroke*3+.5)+.98,.115)*sat(light+.48)*bump(t-.534,.228))
    c=add(c,-35*sm(.31,-.01,t)+14*bump(t-.55,.117))
    # arches where each stem divides into its two neighbours
    v=abs(u-.5)
    arc=t-.19-.099*cos((u-.25)*4*pi)-.032*sin(u*13+j)
    c=mix(c,'2c1131',.86*bump(arc,.037)*sm(.085,.245,v)*sm(.50,.31,v))
    c=add(c,22*bump(arc+.064,.042)*sm(.08,.24,v))
    # Two low interlacing arcs, the darker one rolls under the next stalk.
    braid=t-.165-.081*sin((u-.25)*2*pi*h)
    fold=sm(.105,.32,t)
    c=add(c,(21*bump(braid-.002,.051)-20*bump(braid-.092,.031)+6*bump(braid+.1,.032))*(1-.62*fold))
    # small buds tucked in along the root, turned toward the sky
    if j in (0,3,4,5,7):
        sg=-1 if j in (0,3) else 1
        l=(u-.5)*sg
        c=leaf(c,((l-.037)*.63-(t-.248)*.79)/.090,((l-.037)*.79+(t-.248)*.63)/.280)
    if j in (1,2,6):
        c=leaf(c,((u-.273)*.75+(t-.30)*.67)/.086,(-(u-.273)*.67+(t-.30)*.75)/.257)
    if j in (2,6):
        c=add(c,-24*bump((u-.5),.18)*bump(t-.263,.14))
    # Gold grows in scalloped tongues rather than a straight colour change
    v=t-.717+.048*sin(3*theta+.3*j)+.024*sin(5*theta-.7*j)+.02*cos(theta*2)
    sun=cos(swirl+a+2.42-.48*h)
    gold=ramp(sun,(-1,'ba4218'),(-.52,'e46115'),(.22,'ffac18'),(.887,'ffda47'),(1.,'ffec87'))
    gold=add(gold,7*sin(7*theta+.4)+29*bump(sun-.96,.096)-36*sm(.11,-.02,v)+26*sm(.8,.98,t))
    c=add(c,-31*bump(v+.008,.028))
    c=mix(c,gold,sm(-.009,.012,v))
    return c

def make(res=4):
    # Subsample the brush masks before compressing the image. Allow a gutter
    # past all UV boundaries so blends remain clean through the mip chain.
    img=np.zeros((512*res,512*res,3),float)+ink('491934')
    def paint(area,fn,*args):
        a,b,d,e=area
        sy=slice(b*res,e*res);sx=slice(a*res,d*res)
        X,Y=np.meshgrid((np.arange(a*res,d*res)+.5)/res,(np.arange(b*res,e*res)+.5)/res)
        img[sy,sx]=fn(X,Y,*args)
    paint((0,0,160,160),lambda x,y:paper((x-80)/72,(y-80)/72))
    paint((160,0,319,160),lambda x,y:reverse((x-239.5)/72.5,(y-80)/72))
    paint((319,0,512,160),lambda x,y:flame((x-326)/180,(y-6)/148))
    for j in [0,1]:
        paint((141*j,160,141+136*j,329),lambda x,y:dart((x-[71,209][j])/[66,63][j],(y-166)/158,j==0))
    paint((277,160,512,221),lambda x,y:stem((x-282)/224,(y-166)/50))
    for j in range(2):
        paint((276+j*58,221,334+j*58,277),lambda x,y:paper((x-304-58*j)/22,(y-248.5)/21.5,False))
    for j in range(4):
        def spur(x,y):
            u=(x-400-29*j)/19;t=(271-y)/45
            if j==2:
                return leaf(stem(t*.2+.52,u), (u-.5)*2.5+.11,.95-t*.90)
            return mix(stem(t*.1+.32,.32+u*.34),tip(u,t),sm(.31,.44,t+.05*sin(2*pi*u)))
        paint((395+29*j,221,424+29*j if j<3 else 512,277),spur)
    for j in range(2):
        paint((1,161+28*j,30,189+28*j),lambda x,y:tip((x-7)/16,1-(y-167-28*j)/17))
    paint((104,161,158,211),lambda x,y:paper((x-131)/21,(y-186.5)/20.5,False))
    paint((244,161,276,200),lambda x,y:paper((x-260)/11,(y-180.5)/14.5,False))
    for j in range(2):
        def edge(x,y):
            d=(y-282-14.6*j)/5.9;t=(x-282)/171
            stripe=(t*5.38)%1
            c=mix('ffe2ac','ae513f',sm(-.12,1,d))
            for p,col in [(.2,'db4032'),(.727,'157382')]:
                c=mix(c,col,sm(.165,.13,abs(stripe-p))*sm(.03,.1,t)*sm(.96,.89,t))
            return add(c,40*bump(d-.138,.27))
        paint((277,277+16*j,458,293+16*j),edge)
    paint((277,307,458,329),lambda x,y:ramp(y,(310,'fff5b0'),(314,'ffcb85'),(316,'a95651'),(319,'764267'),(324,'ce7da0')))
    paint((458,277,512,329),lambda x,y:tip((x-463)/44,(324-y)/43,True))
    for j in range(8):
        paint((j*64,348,(j+1)*64,512),lambda x,y:briar((x-j*64-5)/54,(507-y)/154,j))
    img=img.reshape(512,res,512,res,3).mean((1,3))
    rng=np.random.default_rng(5143)
    y,x=np.indices((512,512))
    grain=rng.normal(0,1.08,(512,512))+.87*sin(2*x+.46*y+sin(y*.1))+.75*cos(1.32*y-.54*x+cos(.48*x))
    return clip(add(img,grain),0,255)

def brush_seams(pixels,surfaces):
    """Continue brush colour across split UVs on round forms.
    Match the two sides of a cut in edge coordinates, leaving the original
    highlights at the centre of each chart. Paper folds stay sharply creased.
    """
    def sample(xy):
        x,y=np.clip(xy.T-.5,0,510.999)
        i,j=x.astype(int),y.astype(int)
        return mix(mix(pixels[j,i],pixels[j,i+1],x-i),mix(pixels[j+1,i],pixels[j+1,i+1],x-i),y-j)
    sums=np.zeros_like(pixels);weight=np.zeros((512,512))
    for form in surfaces:
        edges={}
        for f,tri in zip(form.f,np.array(form.xy).reshape(-1,3,2)):
            for k in range(3):
                a,b=sorted((f[k],f[(k+1)%3]))
                uv=tri[f.index(a)],tri[f.index(b)]
                if (a,b) not in edges:
                    edges[a,b]=uv
                    continue
                other=edges[a,b]
                if np.allclose(uv,other):continue
                # The bottom of the buried wreath and the envelopes are separate materials.
                if form.name=='thorn' and min(np.array([uv,other])[:,:,1].ravel())<350:continue
                for (l,r),(L,R) in [(uv,other),(other,uv)]:
                    x0,y0=np.floor(mn(l,r)-4).astype(int).clip(0,512)
                    x1,y1=np.ceil(mx(l,r)+4).astype(int).clip(0,512)
                    y,x=np.mgrid[y0:y1,x0:x1].reshape(2,-1)
                    P=np.stack([x+.5,y+.5],axis=1)
                    t=sat((P-l)@(r-l)/np.dot(r-l,r-l))
                    A=l+(r-l)*t[:,None];B=L+(R-L)*t[:,None]
                    dist=np.linalg.norm(A-P,axis=1)
                    w=sm(3.8,.4,dist)
                    weight[y,x]+=w
                    sums[y,x]+=(sample(A)+sample(B))*(.5*w[:,None])
    avg=sums/mx(1.e-8,weight[...,None])
    return mix(pixels,avg,sat(weight))
