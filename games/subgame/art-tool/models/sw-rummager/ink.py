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
    global source,noise
    source=read('concept.png')@np.array([.38,.48,.14])
    print('study',source.shape,source[370,300])
    noise=np.random.default_rng(149).normal(size=(512,512))
def ref(x,y):return sample(source,np.asarray(x),np.asarray(y))
def grain(x,y):
    return sample(noise,x%510,y%510)
def paint(tag,P,N,S):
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
        rim=ramp(abs(nx),.76,.985)*ramp(z,600,699)
    elif tag=='scarf':
        t=abs(a-6)
        py=interp(t,[0,1,2,3,4,5,6],[299,308,332,361,391,414,421])
        px=interp(b,[0,1,2,3,4],[721,691,662,631,595])+4*t
        val=ref(px,py)*.91+9*l
        val=mix(val,ref(305+70*sin(a*pi/6),298+(t/6)**2*74),ramp(b,3.26,4)*ramp(t,3.85,2.4))
        val*=.84+.16*ramp(b,0,1.4)
        rim=mx(tent(t-.38,.41),tent(t-2.6+.13*sin(b*2),.25)*ramp(b,2.35,2.99))*ramp(b,1,1.8)
    elif tag=='coat':
        q=a-12;w=abs(q);s=np.sign(q)
        px=306+q*58
        py=interp(b,[0,1,2,3,4,5,6],[685,618,545,488,443,403,376])
        fabric=ref(255+13*sin(q*4+b*.85)+9*cos(q*13),np.clip(673-38*b+12*sin(q*6),487,682))
        base=ref(1406+36*sin(2.6*q+.27*b)+25*cos(q*2.2),np.clip(680-19*b+8*sin(q*8),631,688))
        val=mn(80,.47*fabric+.42*base)+10*l
        val+=9*sin(8*q+1.7*b+dry*.14)+5*sin(21*q-.9*b)
        val=mix(val,ref(px,py)*.91,ramp(w,2.38,1.99)*ramp(b,2.57,2.07))
        # the open lining of each inverted side pocket
        for center,ht,sc in [(3.55,1.27,1.05),(4.24,2.6,.92)]:
            U=(w-center)/sc;V=(b-ht-.14*s)/sc
            edge=mx(abs(U)*1.43-.82,abs(V)*1.17-.95)
            val=mix(val,ref(950+55*U,596-63*V),ramp(edge,.2,.0))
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
        val+=18*tent(b-.25-.12*sin(w*13),.11)*ramp(w,1.27,3.7)
        val+=15*tent(b-.13-.1*sin(w*9),.091)*ramp(w,.1,1.3)
        # A heavy sheet tied around the breast, above the pocket linings.
        band=b-3.02-.81*w
        val=mix(val,138+22*cos(band*12)+15*sin(9*w+band*5)+g*2,ramp(abs(band),.32,.21)*ramp(b,3.06,3.4))
        rim=mx(tent(w-2.94,.14),tent(w-4.68,.09)*.64)*ramp(b,0,.5)*ramp(b,4.8,2.85)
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
    val=mix(val+g,246+g,blot*.93)
    val=np.clip(val,12,251)
    warmth=(1-abs(val-145)/170)
    return np.stack([val+6*warmth,val-.4*warmth,val-6*warmth],axis=1)

def draw(skins):
    prep()
    k=3;n=k*512
    buf=np.zeros((n,n,3),dtype='f');mask=np.zeros((n,n),bool)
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
            mask[y,x]=True
    print('coverage',mask.mean())
    for i in range(k*7):
        for ax in [0,1]:
            old=mask.copy()
            for off in [-1,1]:
                ok=(~mask)&np.roll(old,off,ax)
                buf[ok]=np.roll(buf,off,ax)[ok];mask[ok]=True
    buf[~mask]=56
    b=buf.reshape(512,k,512,k,3).mean((1,3))
    b=b+.285*(b-sum(np.roll(b,i,ax) for ax in [0,1] for i in [-1,1])*.25)
    img=bpy.data.images.new('Iron gall',width=512,height=512,alpha=False)
    img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.dstack([np.clip(b/255,0,1),np.ones((512,512))]).astype('f').ravel())
    img.file_format='JPEG';img.filepath_raw=os.path.abspath('tmp/linen.jpg')
    img.save(quality=99)
    return bpy.data.images.load(img.filepath_raw,check_existing=False)
