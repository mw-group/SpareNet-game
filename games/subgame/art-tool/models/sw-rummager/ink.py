"""Pigment sampled from the design study in form-following coordinates.
The only final material is the sRGB base-colour bake."""
import bpy,os
import numpy as np
from form import mix
from numpy import cos,sin,pi,exp,maximum as mx,minimum as mn,interp
def sat(x):return np.clip(x,0,1)
def step(x):
    x=sat(x)
    return x*x*(3-2*x)
def ramp(x,a,b):return step((x-a)/(b-a))
def tent(x,w):return sat(1-abs(x)/w)
def sample(I,x,y):
    x=np.clip(x,0,I.shape[1]-1.001);y=np.clip(y,0,I.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(I[j,i],I[j,i+1],x-i),mix(I[j+1,i],I[j+1,i+1],x-i),y-j)
def read(path):
    pic=bpy.data.images.load(os.path.abspath(path),check_existing=False)
    pic.colorspace_settings.name='Non-Color'
    x,y=pic.size
    buf=np.empty(x*y*4,np.float32)
    pic.pixels.foreach_get(buf)
    bpy.data.images.remove(pic)
    return buf.reshape(y,x,4)[::-1,:,:3]*255
def prep():
    global source,portrait,worsted,noise
    source=read('concept.png')@np.array([.38,.48,.14])
    portrait=read('expression.png')@np.array([.38,.48,.14])
    worsted=read('wool.png')@np.array([.38,.48,.14])
    noise=np.random.default_rng(149).normal(size=(512,512))
def ref(x,y):return sample(source,np.asarray(x),np.asarray(y))
def grain(x,y):
    return sample(noise,x%510,y%510)

def expression(x,z,l,g):
    """Project the new study in the head's own frontal plane. The corners
    of the lids, nose tip and lower lip have separate vertical landmarks."""
    px=interp(z,[569,599,614,657,689,730],[631,633,643,639,648,644])+x*interp(z,
        [564,582,600,620,642,657,681,704,733],[7.3,6.95,6.14,5.55,5.86,6.06,6.05,6.15,6.4])
    py=interp(z,[546,564,582,592,597,602,614,624,644,652,663,675,689,705,723,765],
               [1230,1150,1039,959,937,916,843,760,646,590,538,461,371,271,164,25])
    f=sample(portrait,px,py)
    # Milky irises, cast off to one side. Keep the upper lid across the pupils.
    for left,right,top,bottom,cx,cy in (
        (393,557,[562,555,546,541,554],[562,581,589,579,554],498,562),
        (728,889,[558,550,553,564,579],[558,585,599,598,579],829,578)):
        t=(px-left)/(right-left)
        up=interp(t,[0,.23,.48,.79,1],top)
        low=interp(t,[0,.23,.48,.79,1],bottom)
        visible=ramp(t,-.02,.06)*ramp(t,1.04,.93)
        white=visible*ramp(py,up-4,up+6)*ramp(py,low+5,low-5)
        iris=((px-cx)/34.)**2+((py-cy)/26.)**2
        eye=mix(199,122+33*ramp(py,cy-6,cy+24),ramp(iris,1.29,.68))
        eye=mix(eye,62,ramp(iris,.33,.075))
        f=mix(f,eye-32*ramp(py,up+16,up)-13*ramp(py,low-9,low),white)
        f=mix(f,42,ramp(abs(py-up+5),11,3)*visible)
    # Keep the centre of the forehead open and the two inner brows raised.
    f=(f-128)*1.14+130
    f+=12*l-16*ramp(abs(x),37,68)
    # Match the area of the kerchief in front of the hair to the existing crown.
    crown=interp(abs(x),[0,38,66,76],[764,750,718,665])
    t=interp(abs(x),[0,38,66,76],[0,1,2,3])
    cloth=ref(305+70*np.sign(x)*sin(t*pi/6),298+(t/6)**2*74)
    f=mix(f,cloth,ramp(z-crown,-26,1)*ramp(z,677,710)*ramp(t,2.55,1.9))
    f=mix(f,48+.15*(f-50),ramp(abs(x),64,75)*ramp(z,727,695))
    f=mix(f,46+g,ramp(z,565,551))
    return f

def textile(x,y):
    """Wrap the flat brush study. Bury the join in a hanging shadow."""
    u=x%1120
    return mix(sample(worsted,u+120,y),sample(worsted,u-1000,y),ramp(u,1000,1120))

def skirt(q,b,l,dry,rough):
    """Let the folds open out below the bearing point on the back."""
    w=abs(q)
    phase=q*pi/6
    warp=55*sin(3*phase+b*.85)+12*dry
    dx=q*(1120/3)+warp-58*b
    dy=interp(b,range(7),[683,487,301,120,8,210,379])+52*sin(phase*4)
    laid=textile(dx,dy)
    height=ramp(b+.05*rough,4.51,1.18)
    f=28+height*15+(laid-50)*(.47+.41*height)+5*l
    f+=3*dry+3*grain(q*15+.7*b,1.1*b+17)
    # Pools of dark ink in the valleys beside the broad strokes.
    for edge,lean,width in [(.33,.15,.3),(1.72,.18,.45),(2.44,-.12,.26),
                              (3.73,-.12,.47),(4.44,.18,.4),(5.62,-.11,.35)]:
        r=w-edge-lean*b+.036*dry
        f+=height*(13*ramp(r,-width,-.06)*ramp(r,.1,0)-17*tent(r-.17,.22))
    return np.clip(f,15,83)

def wool(a,b,l,dry,rough,nz,hand):
    # Map the torn edge to the elbow and tuck the last roll just inside the cuff.
    t=a*pi/4
    out=-cos(t)
    wa=interp(a,[0,1,2,3,4,5,6,7,8],[0,224,565,878,1190,1404,1677,1994,2240])
    x=wa+55*hand+48*sin(t+b*.74)+44*cos(t*2-b*.2)+4*rough
    y=interp(b,[0,.72,1,2,2.6,3,3.5,4,5,5.46],
             [0,95,190,537,708,783,891,978,1164,1251])
    y+=29*sin(t*3+hand*.52)+29*sin(2*t+b*.78)+4*dry
    brush=textile(x,y)
    f=interp(brush,[22,35,64,88,106,149],[15,34,66,79,85,95])
    f+=5*l+2*dry+8*ramp(out,-.4,.75)
    f*=.69+.31*ramp(out,-.88,.15)
    f=mix(17+rough*2,f,ramp(b+.039*rough,5.57,5.06))
    f=mix(25+dry*3,f,ramp(b,0,.83))
    # Wrap the rim across the ridge of the shoulder, tapering at both ends.
    summit=b-.993-.028*rough+.035*cos(t*2.1)
    rim=ramp(abs(summit),.17,.035)*ramp(out,.35,.83)*ramp(a,4.63,4.01)*ramp(nz,.05,.51)
    rim=mx(rim,ramp(abs(a-4+.03*dry),.28,.06)*ramp(b,.81,1.09)*ramp(b,1.71,1.05)*.73)
    # The outward fold picks up diffuse paper light only on the turn.
    edge=ramp(abs(a-4+.07*sin(b*3)+.048*rough),.49,.10)
    cuff=tent(b-3.88+.12*sin(t*3)+.055*dry,.85)
    f+=edge*(72*ramp(b,.4,.96)*ramp(b,2.22,1.51)+48*cuff)
    f+=ramp(out,.41,.94)*tent(b-3.75-.31*sin(t*2),.62)*13
    return np.clip(f,14,132),rim

def paint(tag,P,N,S,ground=False):
    """The ground pass recreates the prior palette at shared JPEG block edges."""
    a,b=S.T
    x,y,z=(P*1000).T
    nx,ny,nz=N.T
    # coarse bristle breakup in object coordinates
    l=-.52*nx-.35*ny+.71*nz
    u=x+y*.47+z*.23;h=z-y*.46
    rough=grain(u/10,h/16)+grain((x-y)/4,h/7)*.57
    dry=grain(u/22,h/48)+rough*.42
    g=rough*3.6
    rim=0.
    if tag=='face':
        z=z+34-.1*(y+310)
        if ground:
            px=306+.70*x
            py=interp(z,[546,565,584,604,616,634,657,679,707,733,765],[469,446,434,422,412,398,378,362,342,319,293])
            # Broken angular planes of the chin meet the darker scarf.
            jaw=interp(py,[290,350,388,410,437,445,460],[64,58,54,45,27,12,8])
            px=306+np.clip(px-306,-jaw,jaw)
            f=ref(px,py)
            f=mix(f,ref(294+x*.23,292+abs(x)*.36)*.65,ramp(abs(x),54,79)*ramp(py,383,440))
            f=mix(f,44+g,ramp(py,443,451))
            q=((abs(x)-29)/9.8)**2+((z-657-abs(x)*.042)/4.9)**2
            f=mix(f,222-30*q,ramp(q,1.14,.5)*ramp(z,663+.086*x,658+.086*x))
            f=mix(f,41,ramp(((abs(x+1.7)-28)/3.35)**2+((z-657)/3.2)**2,1,.38))
            val=(f-95)*1.12+96+12*l
        else:
            val=expression(x,z,l,g)
        rim=ramp(abs(nx),.76,.985)*ramp(z,600,699)
    elif tag=='scarf':
        t=abs(a-6)
        py=interp(t,[0,1,2,3,4,5,6],[299,308,332,361,391,414,421])
        px=interp(b,[0,1,2,3,4],[721,691,662,631,595])+4*t
        val=ref(px,py)*.91+9*l
        val=mix(val,ref(305+70*sin(a*pi/6),298+(t/6)**2*74),ramp(b,3.26,4)*ramp(t,3.85,2.4))
        val*=.84+.16*ramp(b,0,1.4)
        if ground:
            rim=mx(tent(t-.38,.41),tent(t-2.6+.13*sin(b*2),.25)*ramp(b,2.35,2.99))*ramp(b,1,1.8)
        else:
            # At the temples let the stroke die into the loose grey hairs.
            temple=ramp(t,1.86,2.55)*ramp(t,4.34,3.32)*ramp(b,3.33,3.89)
            val=mix(val,43+g+5*dry+.16*(val-52),temple)
            rim=tent(t-.38,.41)*ramp(b,1,1.8)
    elif tag=='coat':
        q=a-12;w=abs(q);s=np.sign(q)
        px=306+q*58
        py=interp(b,[0,1,2,3,4,5,6],[685,618,545,488,443,403,376])
        if ground:
            fabric=ref(255+13*sin(q*4+b*.85)+9*cos(q*13),np.clip(673-38*b+12*sin(q*6),487,682))
            base=ref(1406+36*sin(2.6*q+.27*b)+25*cos(q*2.2),np.clip(680-19*b+8*sin(q*8),631,688))
            val=mn(80,.47*fabric+.42*base)+10*l
            val+=9*sin(8*q+1.7*b+dry*.14)+5*sin(21*q-.9*b)
        else:
            val=skirt(q,b,l,dry,rough)
        # Retain the linings and the shadow each casts across the wool.
        front=ref(px,py)
        val=mix(val,front*.91,ramp(w,2.38,1.99)*ramp(b,2.57,2.07))
        pockets=0
        # the open lining of each inverted side pocket
        for center,ht,sc in [(3.55,1.27,1.05),(4.24,2.6,.92)]:
            U=(w-center)/sc;V=(b-ht-.14*s)/sc
            edge=mx(abs(U)*1.43-.82,abs(V)*1.17-.95)
            paper=ramp(edge,.2,.0)
            pockets=mx(pockets,paper)
            val=mix(val,ref(950+55*U,596-63*V),paper)
        # folded cloth crossing the chest, drawn tight at a low asymmetric knot
        dist=b-2.65-.39*w+.16*sin(w*2)
        mask=ramp(w,2.8,1.7)
        val=mix(val,13+g,ramp(abs(dist),.24,.15)*mask)
        val=mix(val,134+28*cos(dist*26)+rough*9+16*l,ramp(abs(dist),.17,.129)*mask)
        val=mix(val,ref(1460+q*111,407-(b-2.6)*92)*.85,ramp((q/.39)**2+((b-2.62)/.36)**2,1.2,.91))
        for sign in [-1,1]:
            d=(q-.25*sign*(3.23-b))
            val=mix(val,132+25*sin(d*26)+g*2,ramp(abs(d),.155,.103)*ramp(b,1.52+.5*sign*d,1.58+.5*sign*d)*ramp(b,2.6,2.27))
        # lifted corner and pocket shadows at the bottom of the coat
        val*=.70+.30*ramp(b,.05,.48)
        if ground:
            val+=18*tent(b-.25-.12*sin(w*13),.11)*ramp(w,1.27,3.7)
            val+=15*tent(b-.13-.1*sin(w*9),.091)*ramp(w,.1,1.3)
            # A heavy sheet tied around the breast, above the pocket linings.
            band=b-3.02-.81*w
            val=mix(val,138+22*cos(band*12)+15*sin(9*w+band*5)+g*2,ramp(abs(band),.32,.21)*ramp(b,3.06,3.4))
            rim=mx(tent(w-2.94,.14),tent(w-4.68,.09)*.64)*ramp(b,0,.5)*ramp(b,4.8,2.85)
        else:
            val+=10*tent(b-.13-.056*dry,.12)
            # The dull fold of the collar sits above the pale sheet tie.
            band=b-3.02-.81*w
            collar=textile(q*430+45*dry,1064+band*462)
            val=mix(val,26+collar*.68+6*l+g,ramp(abs(band+.03*dry),.38,.21)*ramp(b,3.06,3.4)*ramp(w,2.13,1.68))
            hip=w-2.93+.041*dry+.05*(b-1.5)
            crest=ramp(b,.32,1.33)*ramp(b,3.1,2.2)*(1-pockets)
            val+=41*crest*ramp(abs(hip),.36,.047)
            rim=ramp(abs(hip),.18,.025)*crest*.58
    elif tag.startswith('sleeve'):
        t=a*pi/4
        u=-cos(t)
        # capelet, rumpled wool and turned cuff, then bare forearm and knuckles
        cy=interp(b,range(11),[380,407,457,490,516,541,558,631,665,708,742])
        cx=interp(b,range(11),[401,410,424,434,448,447,449,469,470,465,461])
        cw=interp(b,range(11),[21,34,42,26,41,39,13,10,12,18,24])
        val=ref(cx+u*cw,cy)
        val=mn(val,118+40*ramp(b,3.2,4))*(1-ramp(b,5.6,6.1))+val*ramp(b,5.6,6.1)
        val*=.72+.30*ramp(u,-.82,.13)+.09*l
        val+=l*15+9*sin(9*t+b*2.5)
        val-=29*tent(b-5.79,.32)
        val+=22*ramp(b,6.21,7.38)
        rim=mx(tent(a-4.00-.089*sin(b*1.87),.39)*(.99-.69*tent(b-3.35,.67)),ramp(nz,.84,.99))
        rim=mx(rim,tent(a-2.12,.25)*ramp(b,1,4)*.72)
        if not ground:
            cloth,selvedge=wool(a,b,l,dry,rough,nz,1 if tag.endswith('L') else -1)
            val=mix(cloth,val,ramp(b,5.74,6.01))
            rim=mix(selvedge,rim,ramp(b,5.99,6.18))
    elif tag.startswith('finger'):
        j=int(tag[6]);v1=cos(pi*(a-.5)*.5)
        val=148+52*l+21*v1+12*sin(5*b+.3)+g-22*tent(b-1,.17)
        val+=24*tent(b-.79,.18)+11*tent(b-1.56,.21)-26*tent(b-1.34,.109)
        if j==3:val-=75*tent(a-3.5,.17)*ramp(b,.21,.51)
        val+=25*tent(a-3.5,.33)*tent(b-1.81,.155)
        rim=ramp(abs(nx),.9,.995)
    elif tag=='tip':val=117+55*l
    elif tag.startswith('leg'):
        t=a*pi/4;u=sin(t);d=-cos(t)
        px=interp(b,range(9),[344,346,346,345,343,344,347,367,367])
        py=interp(b,range(9),[695,712,728,751,784,811,830,856,867])
        w=interp(b,range(9),[19,22,19,15,12,13,17,36,38])
        val=ref(px+w*u,py)
        val*=.78+.22*ramp(-d,-.86,.32)
        val=val*(.45+.58*ramp(b,1.38,3))+14*l
        val=mix(val,ref(859+np.clip(y*.56,-95,38),interp(b,[5,6,7,8],[801,824,854,866])),ramp(b,5.2,7)*ramp(d,-.72,-.07))
        val-=30*tent(b-8,.22)
        toes=(u+.82)*2.55
        groove=abs(toes-np.round(toes))
        val+=(28*tent(groove-.43,.35)-106*tent(groove,.21))*ramp(b,6.52,7.09)*ramp(-d,.34,.73)
        val-=32*tent(b-7.68,.16)*ramp(-d,.34,.73)
        rim=tent(a-10,.42)*ramp(b,.45,2)
    elif tag=='sole':val=48+g
    elif tag=='sheet':
        t=a*pi/7;u=sin(t);d=-cos(t)
        # Three paint fields meet on the oblique turns of the parcel.
        backY=interp(b,range(7),[444,424,383,284,190,118,77])
        backX=1471-u*interp(b,range(7),[121,191,221,235,212,176,94])
        frontY=interp(b,range(7),[389,347,274,213,155,105,71])
        frontX=292+u*interp(b,range(7),[140,164,196,221,205,149,90])
        sideY=interp(b,range(7),[443,401,353,278,219,144,91])
        sideX=interp(b,range(7),[1048,1036,1016,946,903,870,897])+d*121
        side=ref(sideX,sideY)
        front=ref(frontX,frontY)
        back=ref(backX,backY)
        frontmask=ramp(-d,.3,.68)*ramp(b,1.81,2.59)
        frontmask*=1-ramp(frontX,399,430)*ramp(frontY,236,209)
        val=mix(mix(side,front,frontmask),back,ramp(d,.11,.51))
        val=(val-125)*1.02+127+8*l+6*nz
        val*=.76+.24*ramp(b,.1,1.9)
        rim=mx(ramp(nz,.925,.99),ramp(abs(nx),.98,1))*.69
    elif tag=='underside':val=69+g+25*l
    elif tag=='crown':val=ref(1492-x*.43,73+y*.11)+19+12*l
    elif tag=='tie':
        c=sin(pi*a/3)
        py=interp(b,range(5),[376,399,426,500,577])
        px=1462-c*interp(b,range(5),[24,35,24,42,47])
        val=ref(px,py)+l*20+6
        val*=.8+.2*ramp(-cos(pi*a/3),-.68,.15)
        rim=ramp(abs(nx),.73,.91)
    elif tag=='wood':
        t=a*pi/3; yy=interp(b,range(6),[127,104,81,44,31,18])
        val=ref(94+.39*(30-yy)*-1+sin(t)*12,yy)+l*26
        val+=36*tent(b-1.95,.33)+30*tent(b-4.65,.18)-36*tent(b-3.13,.25)
        rim=ramp(abs(nx),.67,.94)
    elif tag=='pewter':
        val=68+28*l+161*tent(b-1,.12)+50*tent(b-1.19,.08)
        rim=ramp(abs(nx),.76,.97)
    elif tag=='bowl':val=ref(461+(a-442)*2.2,172+(b-461)*1.65)+21*l
    elif tag=='handle':val=67+48*l+99*tent(a-1,.44)
    elif tag=='remnant':
        val=ref(1421+a*15,437+b*22)+12*l+18*sin(9*b+.7*a)+6*rough
        val-=50*tent(b-1,.23)
        rim=ramp(nz,.8,.99)
    elif tag=='lead':
        val=27+l*17+9*sin(7*a+1.3*b)+g
        rim=mx(ramp(b,1.77,2),ramp(abs(nx),.79,.98))
        r=abs((a+.5)%1.75-.875)
        val=mix(val,120+23*cos(r*37)+18*sin(b*72+a*34),ramp(r,.077,.048))
    elif tag=='leadhigh':
        val=34+12*l+g
        val=mix(val,136+20*sin(a*2+b),ramp(mn(abs(a-497),abs(b-144)),1.67,1))
    else:val={'woodtop':144,'wooddark':53,'bowlbase':54,'hemp':105,'iron':82,'leadcap':24}[tag]+l*24
    # skips and drags in the thick outside brushstroke
    blot=ramp(rim+.10*dry+.065*rough,.34,.80)*ramp(dry,-1.91,-.45)
    if tag not in ('lead','leadhigh'):
        blot*=.22+.78*ramp(.73*grain(u/12,h/29)+.52*grain(u/6,h/11)+.24*rough,-.59,.4)
    if not ground and (tag=='coat' or tag.startswith('sleeve')):
        nap=.55*grain(x/17+y/11,z/30)+dry*.39+.25*rough
        edge=ramp(rim+.16*nap,.21,.84)*ramp(rim,0,.31)*(.25+.73*ramp(nap,-.81,.12))
        blot=edge if tag=='coat' else mix(edge,blot,ramp(b,5.95,6.03))
    val=mix(val+g,246+g,blot*.93)
    val=np.clip(val,12,251)
    warmth=(1-abs(val-145)/170)
    return np.stack([val+6*warmth,val-.4*warmth,val-6*warmth],axis=1)

def resolve(buf,mask,k):
    for i in range(k*7):
        for ax in [0,1]:
            old=mask.copy()
            for off in [-1,1]:
                ok=(~mask)&np.roll(old,off,ax)
                buf[ok]=np.roll(buf,off,ax)[ok];mask[ok]=True
    buf[~mask]=56
    b=buf.reshape(512,k,512,k,3).mean((1,3))
    b=b+.285*(b-sum(np.roll(b,i,ax) for ax in [0,1] for i in [-1,1])*.25)
    return b

def border_lock(b,prior,fixed):
    """Preserve adjacent UV islands through 4:2:0 JPEG encoding.
    Lock luma in the 8 px blocks touching them. In the larger shared
    chroma blocks the new brushwork can change value, keeping hue intact.
    Allow for bilinear sampling, including JPEG chroma upsampling."""
    def blocks(n,padding):
        sel=fixed.copy()
        for axis in [0,1]:
            sel=np.logical_or.reduce([np.roll(sel,i,axis) for i in range(-padding,padding+1)])
        touch=sel.reshape(512//n,n,512//n,n).any((1,3))
        return touch.repeat(n,axis=0).repeat(n,axis=1)
    ylock=blocks(8,1)
    hue=blocks(16,2)
    ink=np.floor(np.clip(prior[hue],0,255)+.5)
    offset=np.rint((b[hue]-ink).mean(axis=1))
    b[hue]=ink+np.clip(offset,-ink.min(1),255-ink.max(1))[:,None]
    b[ylock]=prior[ylock]
    return b

def draw(skins):
    prep()
    k=3;n=k*512
    buf=np.zeros((n,n,3),dtype='f');mask=np.zeros((n,n),bool)
    prior=np.zeros_like(buf);fixed=np.zeros_like(mask)
    for m in skins:
        batches={}
        for f,uv,tag,st in zip(m.f,m.uv,m.tag,m.st):
            u=uv*k-.5
            lo=np.ceil(u.min(0)).astype(int);hi=np.floor(u.max(0)).astype(int)
            y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
            w=np.linalg.inv(np.vstack([u.T,[1,1,1]]))@np.array([x,y,np.ones_like(x)])
            ok=(w>=-1e-7).all(0)
            w=w[:,ok].T
            if not len(w):continue
            batches.setdefault(tag,[]).append(np.column_stack([x[ok],y[ok],w@m.p[f],w@m.n[f],w@st]))
        for tag,batch in batches.items():
            B=np.vstack(batch);x,y=B[:,:2].astype(int).T
            N=B[:,5:8];N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-7)
            buf[y,x]=paint(tag,B[:,2:5],N,B[:,8:])
            if tag in ('face','scarf','coat','sleeveL','sleeveR'):
                prior[y,x]=paint(tag,B[:,2:5],N,B[:,8:],ground=True)
                if tag.startswith('sleeve'):
                    # Below the rolled cuff the same UV strip holds bare skin.
                    fixed[y,x]=B[:,9]>=6
            else:
                prior[y,x]=buf[y,x]
                fixed[y,x]=True
            mask[y,x]=True
    print('coverage',mask.mean())
    fixed=fixed.reshape(512,k,512,k).any((1,3))
    b=border_lock(resolve(buf,mask.copy(),k),resolve(prior,mask,k),fixed)
    img=bpy.data.images.new('Iron gall',width=512,height=512,alpha=False)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.dstack([np.clip(b/255,0,1),np.ones((512,512))]).astype('f').ravel())
    img.file_format='JPEG';img.filepath_raw=os.path.abspath('tmp/linen.jpg')
    img.save(quality=99)
    return bpy.data.images.load(img.filepath_raw,check_existing=False)
