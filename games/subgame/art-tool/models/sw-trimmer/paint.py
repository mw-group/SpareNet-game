"""Unlit base colour bake, using joint-friendly 3D coordinates across the UV cuts."""
import numpy as np
from form import mix
def clip(x):return np.clip(x,0.,1.)
def step(a,b,x):
    t=clip((x-a)/(b-a))
    return t*t*(3-2*t)
def patch(x):return np.exp(-x*x)
def fetch(a,u,v):
    x=u*a.shape[1]-.5;y=v*a.shape[0]-.5
    i=np.floor(x).astype(int);j=np.floor(y).astype(int); x-=i;y-=j
    def f(a0,b0):return a[(j+b0)%a.shape[0],(i+a0)%a.shape[1]]
    return mix(mix(f(0,0),f(1,0),x),mix(f(0,1),f(1,1),x),y)
def cloth(k,pos,N,A,brush,face,joint):
    x,y,z=pos.T
    u,v,w=N.T
    t,l,h=A.T
    r=abs(x)
    s=np.sign(x)
    def stroke(a,b):return (fetch(brush,a,b)-69)*.044
    def scumble(a,b,c):
        # Blended projections keep the same bristle at the two sides of each chart.
        return (stroke(a,c)*v**2+stroke(b+.1,c)*u**2+stroke(a,b)*w**2)
    g=scumble(x*4,y*4,z*3.3)
    j=scumble(-x*7,y*7,z*6)
    dry=scumble(x*17,-y*17,z*13)
    # Dark wool, with increasing diffuse bounce towards the milk pool.
    light=(-.9*w+.31*u+.29*v)
    wash=step(-.47,.78,light+.16*g+.065*j)
    low=step(.93,.05,z)
    tone=25+25*wash+g*4+j*2.3+dry*1.5
    tone+=step(.44,.72,light+.12*g)*10
    rim=0.
    # The V-shaped clavicle and the two hunched shoulder blades
    if k==0:
        front=step(.15,.75,v)
        back=step(.06,-.75,v)
        keel=z-.959-r*.62+.005*j
        tone+=front*(12*patch((keel-.029)/.049)-11*patch(keel/.017)-11*patch(r/.029))
        tone-=front*14*patch((z-1.066-r*.41)/.055)
        tone+=back*(15*patch((z-.933-r*1.62+.009*g)/.067)-11*patch((r-.008)/.021))
        tone+=17*patch((z-.783-.25*r+.012*g)/.041)*(.6+.4*back)
        tone-=6*patch((z-.7)/.048)
        # long middle values turning around the ribcage
        tone+=front*(13*patch((z-.969-r*.68+.009*g)/.021)+13*patch((z-.914-r*.71+.008*j)/.034)-9*patch((z-.856-r*.48+.011*g)/.022))
        tone+=back*(15*patch((z-.881-r*1.43+.014*g)/.045)+12*patch((z-.966-r*.9+.017*g)/.048)-7*patch((z-.899-r*1.15)/.027))
        tone+=11*patch((z-.91+.6*r)/.043)*abs(u)
        # outer hip, cut-off shoulder and nape
        rim=.76*step(.86,.97,.92*abs(u)+.34*v+.026*j)*patch((z-.801+.034*v+.01*s+.004*g)/.038)
        rim+=.6*step(.83,.98,.826*abs(u)-.48*v+.036*j)*patch((z-.803+.034*v+.009*s)/.028)
        tone+=9*step(.57,.93,abs(u)+.17*j)*patch((z-.801)/.077)
        rim+=.63*step(.81,.936,.82*abs(u)-.36*v+.03*g)*patch((z-.927+.02*v+.021*s+.009*j)/.038)
        rim+=step(.67,.896,w-.04*v+.042*g)*step(1.06,1.12,z)
        rim+=.68*step(.79,.992,w+.4*abs(u)+.021*g)*step(1.059,1.14,z)*step(.03,.085,r)
        # broad planes of lit charcoal beneath the thin crown
        tone+=17*step(.065,.7,w-.12*v+.15*g)*step(.94,1.1,z)
        skin=step(11.62,11.96,t+.57*front-.28*back+.12*g)
        cord=patch((r-.027+.01*v+.002*g)/.009)*front
        neck=80+27*wash+10*g+6*j+3*dry+42*cord-15*patch((r-.019+.012*v+.003*g)/.007)*front-21*patch((y-.207)/.04)*front
        neck+=26*step(.48,.95,-w+.3*u)+23*step(.6,1,u)
        tone=mix(tone,neck,skin)
        tone-=11*patch((t-11.54+.57*front-.28*back+.12*g)/.31)
        rim=mix(rim,.74*step(.9,1,w+.13*u+.05*g),skin)
    elif k==1:
        # across the angular planes of the mandible; wrap the dark hollows into the temples
        a=.5-x*5.58
        b=(1.306-z)*3.88
        portrait=fetch(face,np.clip(a,.115,.875),np.clip(b,.026,.795))
        portrait=128+1.15*(portrait-128)
        eye=patch((z-1.215)/.013)*patch((r-.039)/.021)
        portrait-=20*eye
        eyeDot=patch((z-1.2174)/.00165)*patch((x-.040*s-.001)/.00185)
        portrait+=eyeDot*229
        side=step(.343,.919,v+.05*g)
        cranium=124+31*u+29*w+14*v+11*g+6*j+4*dry
        cranium+=24*step(.53,.92,u*.75-w*.8+g*.1)
        cranium-=36*patch((z-1.208+.014*g)/.024)*step(.20,.71,abs(u))
        cranium-=18*patch((z-1.185)/.044)
        neck=91+26*wash+9*g+6*j+3*dry+26*step(.48,.95,-w+.3*u)+23*step(.6,1,u)
        tone=mix(cranium,portrait,side)
        tone+=9*step(.06,.64,-w)*step(.205,.328,y)
        tone=mix(neck,tone,step(15,16.6,t))
        rim=step(.60,.93,w+.27*u+.035*g)*step(1.229,1.279,z)
        rim+=step(.69,.94,-u*.55+w*.83+.05*j)*patch((z-1.285)/.048)
        rim+=step(.62,.98,-w+.05*j)*step(.257,.316,y)
    elif k in (2,3):
        # upper planes, inner leg kept in shadow, lifted kneecap, narrow ankle
        outside=u*s
        tone+=13*step(-.32,.89,outside+.18*j)-10*step(.595,.687,z)
        tone-=step(.11,-.85,outside)*13
        tone+=12*patch((z-.524-.104*outside+.018*g)/.094)*step(-.1,.62,v)
        tone+=21*patch((z-.432+.02*outside+.009*j)/.032)*step(.17,.72,v)
        tone-=14*patch((z-.387+.01*g)/.019)*(.62-v*.38)
        tone+=10*patch((z-.29+.07*outside+.02*g)/.065)
        tone+=10*low*wash-12*patch((z-.127)/.049)
        # tipped strokes across the outer turning plane
        sw=outside*.84+.51*v+.019*g
        # dry, diagonal, in short arcs round the turn of thigh, knee and calf
        rim=step(.823,.961,sw)*(.96*patch((z-.671+.041*v+.019*s+.004*g)/.032)+
            1.07*patch((z-.343+.036*v+.007*s)/.029)+.86*patch((z-.145+.043*v)/.022))
        rim+=step(.825,.977,outside*.79-.52*v+.023*g)*(
            .95*patch((z-.469+.044*v+.008*s)/.037)+.82*patch((z-.259+.04*v+.012*s+.004*g)/.036)+
            .97*patch((z-.592+.048*v)/.036))
        rim+=.72*step(.844,.963,v*.81+outside*.54+.16*w+.03*g)*patch((z-.446+.017*outside)/.018)
        rim*=.89-.48*step(.43,.06,abs(v))
        rim+=.61*step(.84,.99,.88*outside-.35*v+.027*j)*patch((z-.276+.028*v+.054*s)/.022)
        rim+=.64*step(.873,.98,-.67*v+.72*outside+.16*w+.026*g)*patch((z-.368+.034*outside)/.029)
        tone+=20*step(.55,.93,outside-.14*v+.09*j)
        tone+=16*step(.43,.98,-v+.7*w+.23*g)
        tone+=14*step(.5,.86,w+.44*outside+.06*g)
        tone+=12*patch((z-.343-.093*outside+.01*g)/.039)*step(.05,.62,v)
        tone=mix(25+25*wash+g*4+j*2.3+dry*1.5-7,tone,step(.712,.636,z))
        rim+=.78*step(.88,.98,.86*outside+.5*v+.024*g)*patch((z-.219+.027*v+.007*s)/.034)
        rim+=.64*step(.87,.97,.86*outside-.52*v+.012*j)*patch((z-.543-.018*v+.011*s)/.024)
        # A narrow mark on the outside plane running into the shin.
        rim+=.68*step(.80,.949,outside*.71+v*.63+.022*g)*patch((z-.301+.04*v+.025*s)/.052)
        rim+=.57*step(.856,.985,outside*.78+v*.6+.018*j)*patch((z-.591+.047*v+.017*s)/.052)
        rim+=.58*step(.813,.958,outside*.85-v*.47+.025*j)*patch((z-.126+.02*v+.02*s)/.024)
        shoe=step(.094,.042,z)
        heel=step(.03,-.05,y)
        tone=mix(tone,32+22*wash+23*w+9*g+4*j+3*dry+24*step(.026,.105,y),shoe)
        tone=mix(tone,16+g*5+heel*9,step(.017,.012,z))
        tone+=22*patch((z-.016+.002*j)/.004)*step(.024,.103,y)
        rim+=.84*step(.635,.95,.84*v+.3*outside+.39*w+.04*j)*patch((z-.031)/.015)
        rim+=.49*step(.714,.97,-.74*v+.54*outside+.3*w+.03*j)*patch((z-.04+.016*outside)/.016)
    else:
        outside=s*l
        tone+=21*step(-.31,.96,outside+.13*g)
        tone+=12*step(5.8,8,t)*step(12,10,t)
        tone-=14*patch((t-5.5+.41*g)/.8)*step(0,-.5,outside)
        tone+=14*patch((t-6+.41*g)/.91)*step(0,.5,outside)
        tone-=12*step(10,12,t)
        ridge=patch((t-1.06+.25*g+.27*s)/1.55)+.87*patch((t-3.36+.12*g+.45*h)/.53)+.9*patch((t-6.09+.2*s+.63*h+.1*j)/.72)+.93*patch((t-8.77+.38*s+.99*h+.11*g)/.58)
        rim=step(.741,.946,outside+.14*h+.026*j)*ridge
        rim+=.91*step(.78,.978,.94*outside-.39*h+.025*g)*(patch((t-9.92+.26*s+.7*h)/.8)+patch((t-4.99+.87*h+.3*s)/.74))
        rim*=.9-.55*step(.39,.065,abs(h))
        rim+=.84*step(.81,.95,.76*outside+.61*h+.02*j)*(patch((t-7.94+.61*h-.23*s+.12*g)/.83)+.71*patch((t-10.34-.28*s+.27*h)/.57))
        # Keep this wash continuous right across the armhole
        rim=mix(step(.64,.88,w-.04*v+.042*g)*step(1.05,1.107,z),rim,step(0,1.35,t))
        rim+=.64*step(.85,.985,.73*w+.45*abs(u)+.045*g)*step(1.05,1.115,z)*step(2.9,1.1,t)
        tone+=17*step(.27,.91,w+.12*g)
        tone+=8*step(.28,.82,outside+.16*g)
        tone=mix(25+25*wash+g*4+j*2.3+dry*1.5+13*step(.05,.62,w+.17*g),tone,step(0,1.36,t))
    # Soft absorbent wool. The steepest side planes keep only a few oblique dabs
    # of full white. Avoid a continuous vertical band in profile.
    if k==0:
        rim*=1-.53*step(.74,.98,abs(u))*step(.961,.826,z)
    if k in (2,3):
        inc=step(.39,.66,abs(v))
        rim*=.32+.50*inc+.23*step(.11,.43,w)
        plane=.95*outside+.30*v+.019*g
        rim+=.66*step(.9,.991,plane)*step(.024,.008,abs(z-.31-.025*v-.012*s+.003*j))
        rim+=.56*step(.886,.991,plane)*step(.022,.009,abs(z-.523-.028*v+.011*s+.002*g))
        rim+=.69*step(.886,.969,.8*outside-.57*v+.01*j)*patch((z-.419+.03*v+.003*g)/.014)
        rim+=.64*step(.88,.98,.84*outside+.51*v+.023*g)*patch((z-.189-.03*v+.013*s)/.021)
    if k in (4,5):
        rim*=1-.52*step(.86,.12,abs(h))*step(1.6,3.1,t)
        rim+=.69*step(.84,.976,outside*.9+.42*h+.022*j)*step(.65,.24,abs(t-8.07+.78*h-.34*s))
    # A common swathe of pigment over the armhole and the fork.
    if k!=1:
        amount=step(.10,.79,joint)
        shoulder=step(.85,1.005,z)
        turn=step(.05,.72,w+.14*g)
        mid=25+25*wash+g*4+j*2.3+dry*1.5+17*turn*shoulder-6*(1-shoulder)
        tone=mix(tone,mid,amount)
        shared_rim=step(.56,.86,w+.01*v+.04*g)*step(1.06,1.109,z)
        rim=mix(rim,shared_rim,amount)
    # Do not let broken reflected accents become paired contour lines.
    pigment=step(-1.14,-.04,g*.67+j*.47+dry*.21+.16)
    rim=clip((rim+.037*g+.018*j)*1.26-.134)*(.72+.28*pigment)
    return mix(tone,240+dry*8,rim)
def iron(k,P,N,A,brush,face,joint):
    x,z,y=A.T
    def gr(a,b):return (fetch(brush,a,b)-69)*.044
    g=gr(x*.009+k*.31,z*.003)
    i=gr(x*.022,z*.009)
    j=gr(x*.042,-z*.015)
    spine=np.interp(z,[0,28,66,121,255,437,534,576,600],[30,26,42,53,50,35,21,10,-3])
    edge=np.interp(z,[0,37,199,600],[-2,-2,-2,-4])
    inner=x-edge
    outer=spine-x
    bottom=step(98,566,z+18*g)
    val=39+13*g+8*i+5*j+51*bottom+20*step(30,45,inner)+16*step(16,27,y)
    val-=19*patch((z-81+9*g)/38)
    val+=30*patch((z-338+3*x+24*i)/82)
    val+=38*step(215,410,z)*step(21,5,outer)
    val+=75*step(4,.7,outer+.75*j)
    width=6.6+6.2*step(79,467,z)
    val-=35*patch((inner-width-2+.68*i)/4)
    val=mix(val,182+58*step(42,288,z)+11*j+42*step(5,1,inner),step(width+1,width-1,inner+.65*i)*step(37,87,z))
    val+=16*patch((z-501)/60)
    val=mix(val,206+16*i,step(560,603,z)*step(9,1,outer))
    val=mix(val,29+6*g+6*j,step(15,18,y)*step(26,23,y)*step(18,24,inner))
    # Painted concentric bearing and flush peened pin
    a=np.hypot(x,z)
    l=(x*.58+z*.79)/np.maximum(a,.3)
    hub=87+45*l+11*g+8*j
    hub=mix(hub,27+7*i,step(24,28,a))
    hub=mix(hub,173+72*l,patch((a-27)/1.56))
    hub=mix(hub,22+6*g,step(15,11,a))
    hub=mix(hub,144-59*l+13*i,step(11,8,a))
    hub+=73*patch((a-9.4)/1.34)
    return mix(val,hub,step(35,30,a))
def paint(P,W,F,UV,A,K,brush,face):
    a,b,c=P[F].transpose(1,0,2)
    n=np.cross(b-a,c-a)
    n/=np.maximum(1.e-12,np.linalg.norm(n,axis=1))[:,None]
    N=np.zeros_like(P)
    for i in range(3):
        u=P[F[:,(i+1)%3]]-P[F[:,i]];v=P[F[:,(i-1)%3]]-P[F[:,i]]
        angle=np.arctan2(np.linalg.norm(np.cross(u,v),axis=1),(u*v).sum(1))
        np.add.at(N,F[:,i],n*angle[:,None])
    N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1.e-8)
    ss=3
    L=512*ss
    canvas=np.zeros((L,L),np.float32)
    owner=np.full((L,L),-1,int)
    bary=np.zeros((L,L,3),np.float32)
    for i,q in enumerate(UV*ss-.5):
        lo=np.ceil(q.min(0)).astype(int);hi=np.floor(q.max(0)).astype(int)
        y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
        d=(np.stack((x,y),1)-q[2])@np.linalg.inv(q[:2]-q[2])
        weights=np.column_stack((d,1-d.sum(1)))
        ok=weights.min(1)>=-1.e-6
        y,x=y[ok],x[ok]
        owner[y,x]=i;bary[y,x]=weights[ok]
    shared=np.zeros(len(P))
    shared[np.intersect1d(F[K==0],F[(K>=2)&(K<=5)])]=1.
    for k in range(10):
        y,x=np.nonzero((owner>=0)&(K[owner]==k))
        sel=owner[y,x];B=bary[y,x]
        def interp(q):return np.einsum('ni,nij->nj',B,q[F[sel]])
        ns=interp(N);ns/=np.linalg.norm(ns,axis=1)[:,None]
        source=A
        if k in (2,3,4,5):
            # Shared vertices inherit a separate local brush coordinate at the sleeve opening.
            source=A.copy()
            armhole=np.intersect1d(F[K==k],F[K==0])
            source[armhole]=[0,0,0]
        canvas[y,x]=np.clip((cloth if k<6 else iron)(k,interp(P),ns,interp(source),brush,face,interp(shared[:,None]).ravel()),6,254)
    mask=owner>=0
    print('coverage',mask.mean())
    for j in range(6):
        m=mask.copy()
        for ax in (0,1):
            for d in (1,-1):
                use=~mask&np.roll(m,d,ax);canvas[use]=np.roll(canvas,d,ax)[use];mask[use]=1
    atlas=canvas.reshape(512,ss,512,ss).mean((1,3))
    mask=atlas>0
    for j in range(5):
        m=mask.copy()
        for ax in (0,1):
            for d in (1,-1):
                use=~mask&np.roll(m,d,ax);atlas[use]=np.roll(atlas,d,ax)[use];mask[use]=1
    atlas[~mask]=28
    return np.uint8(atlas)
if __name__=='__main__':
    from form import *
    from proof import *
    from PIL import Image
    mesh=finish(design());P,W,F,UV,A,K=mesh
    src=lambda n:np.asarray(Image.open(n+'.png').convert('L'),float)
    atlas=paint(*mesh,src('stroke'),src('face'))
    Image.fromarray(atlas).save('tmp/map.jpg',quality=98)
    p=skin(P,W,stand())
    inspect(p,F,UV,atlas,'tmp/inspect.png')
    draw(p,F,UV,atlas,(580,590),(0,0),2130,p[385],ground=118).save('tmp/head.png')
