import numpy as np
from numpy import sin,cos,exp,abs,arctan2 as atan,sqrt,pi,minimum as mn,maximum as mx
art=None
def sat(t):return np.clip(t,0,1)
def sm(a,b,t):
    k=sat((t-a)/(b-a))
    return k*k*(3-2*k)
def mix(a,b,f):return np.array(a)+(np.array(b)-a)*np.asarray(f)[...,None]
def add(a,h,f):return np.array(a)+np.array(h)*np.asarray(f)[...,None]
def G(x,w):return exp(-(x/w)**2)
def src(x,y):
    x,y=np.broadcast_arrays(x,y)
    x=np.clip(x,0,1534.99);y=np.clip(y,0,1022.99)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(art[j,i],art[j,i+1],x-i),mix(art[j+1,i],art[j+1,i+1],x-i),y-j)
def noise(x,y):
    u=sin(x*23.11+y*48.21)*7387.753
    return u-np.floor(u)
def tex(x,y):
    i=np.floor(x);j=np.floor(y)
    u=sm(0,1,x-i);v=sm(0,1,y-j)
    return ((noise(i,j)*(1-u)+noise(i+1,j)*u)*(1-v)+(noise(i,j+1)*(1-u)+noise(i+1,j+1)*u)*v)-.5
def gold(k,t,light):
    # amber base, thin dark accents and long highlights in the direction of growth
    b=k+.16*sin(t*5+.9*k)+.29*t
    thread=sin(12*b+2*sin(7*t))*.32+sin(25*b+cos(6*t))*.14+sin(47*b)*.09
    thread+=tex(b*8,t*5)*.6+tex(b*36,t*3)*.23
    stripe=.15*sin(5*b)+thread*.21-.17*G(sin(6*b+.4),.22)
    a=.48+light*.42+stripe
    color=mix([142,58,23],[251,166,48],sm(-.17,.72,a))
    color=mix(color,[255,237,152],sm(.50,1.31,a))
    return add(color,[19,18,18],G(t-.37-.065*sin(b*6),.10)*(1+thread))
def rose(c):
    r,g,b=c.T
    return np.stack([r*1.01+6,g*.98+1,b*.99+(r-g)*.46],axis=1)
def pigment(m,p,n,t,ao):
    x,d,z=p.T;nx,nd,nz=n.T
    u,v,w,q=t.T
    X=abs(x)
    ell=atan(x,d)
    # key at upper left with broad sky fill, warm bounce beneath the chin
    light=.76*nz-.33*nx+.28*nd
    rim=(1-abs(nd))**2*sm(-.2,.8,nz)
    gr=tex(x*.16+d*.08,z*.20-x*.06)*6+tex(x*.44,z*.48+d*.17)*5
    coarse=tex(x*.043+d*.017,z*.06)*5
    amb=.76; strength=1; grain=1.25
    if m in ['face','chin','ear0']:
        h=x/1.7;y=(1568.309-z)/1.65+26
        k=abs(h)
        # Project the painted eyes and expression. Feather onto sculpted temples and jaw.
        brow=np.interp(h,[-104,-75,-61,-42,-24,0,20,65,81,100],[183,161,155,154,150,135,113,113,153,180])
        side=np.interp(y,[130,150,180,226,248,264,286,296],[70,81,85,84,80,68,38,6])
        col=src(269+h,np.clip(y,brow+1,291))
        # Lift the second eyebrow into the opening under the sweep.
        browleft=src(270-h,np.clip(y-5.,132,165))
        col=mix(col,browleft,sm(-16,-24,h)*sm(-84,-70,h)*sm(173,163,y)*sm(126,133,y))
        brow=np.where(h<-19,mn(135,brow),brow)
        fill=mix([215,109,64],[255,177,113],sm(298,210,y))
        fill=add(fill,[13,-31,-23],G(k-65,28)*G(y-230,28))
        c=mix(fill,col,sm(1,10,side-k)*sm(0,6,y-brow)*sm(289,278,y)*sm(60,105,d))
        c=add(c,[4,6,8],1.)
        # continuous mass underneath the loose locks
        line=np.interp(h,[-130,-89,-67,-42,-25,0,24,44,64,83,102],[186,166,136,131,129,116,108,106,116,156,195])
        hair=mx(sm(83,77,d+12*G(y-241,35)+7*sin(.045*y)),sm(3,-1,y-line))
        hair=mx(hair,sm(2,-2,104+sin(.1*y)*4-k)*sm(211,161,y))
        hair*=sm(260,253,y+.10*d+sin(ell*10)*4)
        hair=mx(hair,sm(-10,-16,d)*sm(276,261,y+sin(ell*11)*5))
        hh=gold(abs(ell)*1.43+.013*y+.32*sin(y*.033+abs(ell)), .008*(y-119), light-.29)
        c=add(c,[-25,-21,-8],G(y-line,10)+G(d-79,12)*sm(236,212,y))
        shadow=G((d-26),34)*G(y-226,28)
        c=mix(c,hh,hair)
        c=add(c,[-40,-39,-17],shadow)
        c=add(c,[-24,-23,-18],G(d-117,12)*G(abs(h)-89,22)*G(y-218,50))
        c=add(c,[-27,-36,-18],sm(268,304,y)*sm(108,20,d))
        strength=.42;amb=.46;grain=.31
    elif m.startswith('ear'):
        step=int(m[3:])
        if step==1:
            c=mix([187,74,44],[255,146,93],sm(-.8,.4,nd))
            c=add(c,[15,16,8],G(w-.83,.25))
        else:
            c=mix([149,52,28],[255,148,93],sm(3.3,1.95,w))
            c=add(c,[77,43,25],G(u+.21,.35)*G(v-.47,.45))
            c=add(c,[48,22,12],G(u-.45,.36)*G(v+.02,.46))
        amb=.58;grain=.4
    elif m in ('neck','skin','palm','finger','thumb'):
        c=mix([229,115,64],[255,177,112],.5+.45*nd)
        if m=='neck':
            c=add(c,[-42,-48,-28],sm(1075,1122,z))
        if m in ('palm','thumb','finger'):
            c=add(c,[6,-24,-12],sm(688,600,z))
            if m=='finger':
                c=add(c,[-46,-36,-25],sm(.49,1,abs(v)))
                c=add(c,[20,39,38],G(q-.86,.39)*G(v,.74)*sm(.4,.9,u))
                c=add(c,[-20,-18,-14],G(q-.36,.12))
            if m=='thumb':c=add(c,[19,37,33],G(z-600,8)*G(d-88,6))
        if m=='skin':
            c=add(c,[-48,-46,-25],G(z-775-.58*(X-320),35))
        strength=1.0;grain=.4
    elif m in ('scarf','band'):
        y=1568.31-z
        # Pleats spiral in from a wider crown to the point of the knot.
        a=ell*6+.018*y-.8*sin(ell*2)
        stripe=sin(a)*9+cos(2*a-.5)*6-16*G(sin(a+.34),.23)
        stripe+=7*tex(a*1.5,y*.018)+6*tex(a*6,y*.03)
        level=sm(1332,1550,z)+.14*nz
        c=mix([70,23,104],[150,74,188],level)
        c=add(c,[1,.68,1.08],stripe*sm(6.8,3.3,v)+10*G(v-1.6,.28)-18*G(v-.5,.48))
        if m=='band':c=mix([68,22,83],[121,54,157],sm(1300,1455,z))
        c=add(c,[-24,-17,-25],G(v-.12,.48))
        c=add(c,[12,7,18],G(v-.96,.19))
        c=add(c,[1,.64,1.1],(12*cos(ell*9+.035*y)+9*sin(a*2))*G(y-129,95))
        # Folds fan out from the tie beneath the ponytail
        pleat=6*ell+.013*y+cos(ell*2+.045*y)*.38
        c=add(c,[1,.81,1.15],G(y-193,106)*(16*sin(pleat)-24*G(sin(pleat+.58),.27)))
        c=add(c,[12,6,9],G(y-73,45)*G(x+42,138))
        c=add(c,[-34,-21,-30],G(X,92)*G(d+187,72)*G(z-1337,92))
        strength=.83
    elif m in ('flick','swoop','curl1','curl-1','tail'):
        phi=atan(u,v)
        c=gold(phi*(1.11 if m=='tail' else .73)+.21*cos(w*7+phi*.6),w,.66*light+G(w-.44,.31)*.53-.37)
        c=add(c,[-28,-31,-18],G(w,.14)+.5*G(w-1,.15))
        if m=='tail':
            c=add(c,[1,.81,.69],9*sin(6*phi+5*w)+11*cos(12*phi+w*5)-21*G(sin(3*phi+w*3),.25))
        amb=.75;strength=.59;grain=.63
    elif m.startswith('ribbon'):
        c=mix([65,21,84],[148,64,176],sat(.57+.36*v-.32*cos(u*6+w*3)))
    elif m=='petal':
        r=np.hypot(u,v)
        a=atan(u,v)-.05
        line=cos(5*a)
        fall=sm(20,54,r)
        c=mix([255,208,169],[255,252,238],sat(.42+fall*.89-.74*sm(.08,.95,line)))
        c=add(c,[1,1,1],6*cos(24*a+sin(r*.1))-26*G(r-27,5)-31*sm(.74,1,line))
        c=mix(c,mix([200,87,4],[255,207,38],sat(.6+light*.5+noise(x,z)*.3)),sm(28,23,r))
        c=add(c,[32,49,54],G(r-12,4)*sm(1,7,v))
        amb=.62;strength=.77;grain=.5
    elif m=='shirt':
        # Neck vent and straps curve out over the chest. Continue the fabric around the back.
        bx=269+np.clip(x*.564,-72,72)
        by=np.interp(z,[740,760,914,956,999,1045,1068],[468,464,391,368,350,329,319])
        by=mx(by,np.interp(X,[0,35,62,80,118,163],[334,332,320,323,328,340]))
        front=src(bx,by)
        # cut a warm notch at the neckline
        inset=(z-1023)-1.72*X
        front=mix(front,[248,144,90],sm(-1,3,inset)*sm(55,65,d))
        folds=sin(z*.065+x*.038+cos(x*.034)*2)*G(z-803,65)
        c=mix([193,49,94],[255,139,177],sat(.22+.66*(z-760)/276+.28*nz+.15*folds))
        c=add(c,[12,6,9],sin(x*.049+z*.039)*G(z-850,102))
        c=add(c,[24,18,20],G(z-983+X*.10,4)*(d<0))
        c=add(c,[-27,-20,-24],G(z-988+X*.10,3)*(d<0))
        c=mix(c,rose(front),sm(56,88,d)*sm(118,104,X))
        # straps beyond the collar
        strap=X-63-.13*(1064-z)
        c=mix(c,[158,35,91],sm(1034,1048,z)*sm(19,15,abs(strap))*sm(-47,26,d))
        crease=sin(.055*z+sin(.056*X+z*.01)*2+.024*X)
        c=add(c,[19,16,18],crease*sm(949,836,z)*sm(715,783,z)*(1-sm(50,95,d)))
        c=add(c,[-29,-21,-19],G(z-757,13))
        # Shoulder seam follows the sleeve inset
        c=add(c,[1,.84,.87],(14*G(X-117,4)-21*G(X-123,4))*sm(862,922,z))
        c=add(c,[-20,-20,-16],G(X-118,17)*G(z-896,55))
        strength=.84
    elif m in ('sleeve','roll'):
        a=atan(v,u)
        if m=='sleeve':
            w=(X-168)*.566+(999.6-z)*.825
            a=atan(d,(X-168)*.825-(999.6-z)*.566)
            f=sin(a*5-.014*w+.6*sin(2*a))
            c=mix([205,48,102],[255,136,180],sat(.60+.22*u+.22*sin(a*3+w*.016)))
            c=add(c,[1,.89,.91],(26*f-24*G(f+1,.40))*G(w-180,55)+10*sin(2*a+w*.063))
            c=add(c,[-49,-39,-29],G(w-201,17)+.72*G(w-14,24))
            c=add(c,[1,.62,.68],9*G(w-38,6)-13*G(w-33,4))
            blend=sm(165,128,X)*sm(859,912,z)
            c=mix(c,mix([198,56,108],[255,135,176],sm(893,1035,z)),blend)
            c=add(c,[-30,-23,-24],sm(193,126,X)*G(z-896,55))
        else:
            c=mix([213,148,133],[255,249,224],sat(.27+.72*G(w-239,39)))
            c=add(c,[1,1,1],-31*G(w-247-sin(2*a)*5,6)+13*G(w-256-sin(2*a)*5,6)-16*G(w-277,4))
        strength=.91
    elif m=='belt':
        y=z+5*cos(ell)
        c=mix([133,20,72],[222,62,125],sm(701,745,y))
        c=add(c,[1,.74,.93],9*sin(ell*6+y*.14)-20*G(y-744,3)+9*G(y-739,2)-23*G(y-705,3)+11*G(y-714,4))
        strength=.61
    elif m in ('apron','hem'):
        # One matching pocket on each side of the vent.
        U=(X-82)*1.15
        V=np.interp(z,[403,421,509,575,662,707],[704,692,643,583,516,490])
        V+=.00020*X**2
        # Floral work on one side, plain matching pocket on the other
        pic=rose(src(270+np.clip(U,-71,71),mn(698,V)))
        plain=add([175,40,107],[1,.60,.71],9*sin(.046*V+.023*U)+5*sin(.11*V+.05*U)+7*tex(.096*U,.09*V))
        pic=mix(pic,plain,(x<0)*sm(537,546,V)*sm(626,615,V)*sm(56,47,abs(U)))
        pic=mix(pic,rose(src(270+x*.59,mn(698,V))),sm(639,652,V))
        pic=mix(pic,rose(src(270+x*.58,V)),sm(522,501,V))
        pic=add(pic,[-27,-19,-10],G(X-10,7)*sm(687,638,z))
        c=mix([146,29,81],[219,54,122],sm(695,440,z))
        c=add(c,[-36,-10,-15],G(X-128,9)+G(z-697,19))
        c=mix(c,pic,sm(87,109,d)*sm(164,147,X)*sm(9,18,X))
        c=add(c,[-46,-19,-24],G(X-10,8)*sm(650,589,z))
        c=add(c,[-39,-30,-18],G(z-697,15))
        c=add(c,[1,.80,.85],G(z-668,24)*(8*cos(.091*X)-19*G(X-44,9)))
        if m=='hem': c=c*.58
        strength=.45; amb=.65
    elif m=='trouser':
        a=atan(X-88,d)
        c=mix([77,17,54],[145,40,99],.44+.25*sin(a*4-.01*z)+.12*sin(z*.05+a*2))
        c=add(c,[1,.63,.83],12*sin(.12*z+1.73*sin(2*a))*G(z-320,46)+9*sin(.067*z+2*cos(2*a))*G(z-369,45))
        c=add(c,[1,.7,.65],-21*G(a-1.64,.047)+10*G(a-1.58,.05)-22*G(z-263-3*cos(a),5))
        c=add(c,[-21,-7,-10],G(x,15)*sm(475,561,z))
        c=add(c,[1,.8,.85],6*cos(a*6+.01*z)+13*G(z-306+8*sin(2*a),19)-17*G(z-352+5*sin(2*a),12))
        c=add(c,[-22,-17,-14],G(z-670,38)*sm(12,-60,d)*G(X,130))
        strength=1.05
    elif m.startswith(('tie','loop','knot')):
        c=mix([137,19,64],[227,59,123],sat(.3+.39*v+.26*sin(5*u+2*w)))
        c=add(c,[30,16,24],G(abs(u)-.76,.1))
        if m.startswith('loop'):c=add(c,[-41,-20,-26],G(w-.82,.24)*G(nz+.6,.3))
        if m.startswith('tie'):c=add(c,[35,16,24],G(w-.83,.03))
    elif m=='fleece':
        c=mix([221,135,65],[255,228,166],sat(.28+.71*G(w-6.25,1.85)))
        c=add(c,[1,1,1],tex(x*.3+d*.12,z*.22)*21-24*G(w-7.46,.18)+10*G(w-6.8,.16))
    elif m=='boot':
        c=mix([223,108,6],[255,191,26],.53+.28*nd+.15*nz)
        seam=d-93+(.004*(X-90)**2)
        c=add(c,[1,.85,.57],-31*G(seam,4)+15*G(seam-6,5)-30*G(w-8.1,.46)-25*G(z-35,5))
        c=add(c,[1,.85,.54],-24*G(d,3)*sm(115,68,d)-16*G(z-93+.08*d,4)+15*G(z-98+.08*d,5))
        c=add(c,[19,32,46],G(X-82,33)*G(z-69,11)*sm(120,160,d))
        c=add(c,[20,19,13],G(X-74,13)*G(z-137,30)*sm(20,65,d))
        c=add(c,[-29,-22,-8],G(z-165,15))
        c=add(c,[19,14,9],G(z-74+.006*(X-88)**2,4)*sm(135,166,d))
        c=add(c,[1,.77,.65],(16*G(d-85,3)-21*G(d-91,3))*sm(100,55,z))
        grain=.70
    elif m in ('sole','bottom'):
        c=mix([46,23,28],[95,52,43],sm(0,34,z))
        c=add(c,[1,.83,.62],-19*G(z-29,2.3)+14*G(z-25,2))
        tread=sm(.25,.68,sin((abs(X-90)*.46+d)*.21))
        c=add(c,[-19,-14,-11],tread*sm(25,9,z))
    else: raise KeyError(m)
    c=add(c,[1,.83,.73],(gr+coarse)*grain)
    c=add(c,[41,39,38],(light-.16)*strength)
    c=add(c,[18,13,21],rim*strength)
    c=add(c,[4,0,8],sat(-nz))
    c=c*(1-(sm(0,.79,ao)*amb)[:,None]*np.array([.53,.66,.56]))
    return np.clip(c,5,255)
