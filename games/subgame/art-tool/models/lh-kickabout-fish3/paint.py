import numpy as np
import math
from math import pi
from numpy import sin,cos,exp,sqrt,abs,maximum as mx,minimum as mn,clip
import sculpt as sc
def sm(a,b,f):
    t=clip((f-a)/(b-a),0.,1.)
    return t*t*(3-2*t)
def ramp(x,*pairs):
    return np.interp(x,pairs[::2],pairs[1::2])
def mix(a,b,t):
    return a+(b-a)*t[:,None]
def mul(c,g):
    return c*g[:,None]
def bloom(x,y,dx,dy):
    return exp(-(x/dx)**2-(y/dy)**2)
def sample(x,y):
    x=clip(x,0,1772.99);y=clip(y,0,885.99)
    a=x.astype(np.int32);b=y.astype(np.int32)
    return mix(mix(pic[b,a],pic[b,a+1],x-a),mix(pic[b+1,a],pic[b+1,a+1],x-a),y-b)
def fabric(x,y):
    return 1+.015*sin((x+y)*2.6+.3*sin(y*.14))*sin((x-y)*.85)+.012*sin((x-y)*2.9)
def head(x,y,z,u,v,nx,ny,nz,ao):
    # Blend painted views through the temples and nape, maintaining the eyelid contours.
    a=abs(x)
    lim=ramp(z,108,65,132,69,161,70,182,69,200,71,219,67,235,56,246,40,252,24,257,10)
    fx=mn(a,lim)*np.sign(x)
    fc=sample(397.25+mx(fx,-61.8),clip(z,110,254))
    cheek=sample(397.25+np.sign(x)*mn(lim,60),clip(z,113,249))
    cheek=mix(cheek,np.array([249,154,93]),sm(153,141,z))
    fc=mix(fc,np.array([249,154,93]),sm(60,69,a)*sm(162,149,z))
    skin=mix(fc,cheek,sm(-52,-25,y))
    skin=mix(skin,np.array([239,141,82]),sm(-67,-25,y)*sm(160,182,z)*sm(246,227,z))
    skin=mix(skin,np.array([247,140,86]),sm(60,70,a)*sm(171,187,z)*sm(222,201,z))
    skin+=np.array([17.,-14.,-10.])*bloom(a-52,z-201,26,18)[:,None]
    skin=mul(skin,1-.14*sm(-56,0,y)-.23*sm(242,255,z))
    basehair=sample(1378+x*.76,clip(156+(z-160)*.73,154,217-abs(x)*.21))
    temple=sample(397+np.sign(x)*ramp(y,-70,72,-42,76,-8,85,33,88),clip(124+(z-128)*.77,117,164))
    top=clip(146+.35*x*.2+4*sin(x*.11),152,157)
    back=sample(1380+x*.9,clip(152+(z-146)*.94,top,240-.0044*x*x-.43*abs(x)))
    hair=mix(temple,mix(basehair,back,sm(25,76,y)),sm(0,39,y))
    hairline=ramp(y,-85,99,-67,112,-60,133,-51,149,-42,180,-38,188,-30,161,-14,156,7,169,22,209,38,237,55,244)
    hairline+=4*sin(.15*y)*sm(-49,-38,y)
    hairline+=2.6*sin(y*.31+x*.1)+sin(y*.61)
    edge=z-hairline
    edge=mn(edge,abs(y+2)*.9+z-173)
    skin=mul(skin,1-.25*exp(-abs(edge)/4))
    c=mix(skin,hair,sm(1,-.7,edge))
    c=mix(c,np.array([169,74,43]),sm(.89,.966,v)*sm(-73,-41,y))
    # Paint the swept crown with lock direction and a soft overhead glint
    # Three brush directions around the whorl
    front=abs(u-.5)
    theta=(u-.5)*2*pi
    h=clip((v-.018)/.303,0,1)
    xf=clip(85*sin(theta*1.35)+4*cos(theta*8+h*4),-84,81)
    lo=ramp(xf,-84,72,-73,67,-56,49,-43,54,-23,36,0,27,27,36,48,51,68,58,81,67)
    hi=ramp(xf,-84,93,-59,86,-43,82,-37,85,-13,79,18,78,60,82,81,84)
    cf=sample(397+xf,lo+(hi-lo)*h)
    xb=89*sin((.5-front)*8)
    xb=np.sign(x)*xb
    lo=ramp(abs(xb),0,34,24,33,40,46,60,59,74,76,89,84)
    hi=116-abs(xb)*.245
    cb=sample(1379+xb,lo+(hi-lo)*h)
    cs=sample(1384-64*cos(theta)+15*sin(h*4),55+27*h+5*cos(theta*8+3*h))
    ch=mix(mix(cf,cs,sm(.132,.222,front)),cb,sm(.262,.355,front))
    ch=mix(ch,sample(1378+x*.9+y*.12,74+y*.58),sm(.109,.034,v))
    ch=mix(ch,cs,sm(45,92,ch[:,2])*sm(.4,.77,h))
    ch=mul(ch,1+.112*cos(14*pi*u+15*v)+.21*nz-.15*sm(.285,.331,v))
    c=mix(c,ch,sm(.332,.328,v))
    # candy stripe twisted cord
    d=clip((v-.335)/.141,0,1)
    phase=u*18+d*.83+.03*sin(d*pi*2)+.135
    r=cos(phase*pi)
    groove=exp(-abs(r)*9)
    bg=1.09-.42*(d-.36)**2*3-.15*groove+.04*sin(phase*6.28)+.04*cos(3*d)
    bc=mix(np.array([[43.,95.,195.]])+0*x[:,None],np.array([255.,235.,197.]),sm(-.06,.06,r))
    bc+=np.array([38,36,26])*bloom(d-.27,r, .18,1.7)[:,None]
    bc=mul(bc,bg*fabric(x,z))
    c=mix(c,bc,sm(.326,.336,v)*sm(.478,.47,v))
    return mul(c,(1-.41*ao)*(1.025+.08*nz-.063*ny-.04*nx))
def paint(name,x,y,z,u,v,nx,ny,nz,ao):
    if name=='head':return head(x,y,z,u,v,nx,ny,nz,ao)
    a=abs(x);sg=np.sign(x)
    light=1.035+.222*nz-.075*ny-.059*nx-.53*ao
    if name.startswith('ear'):
        r=np.hypot(u-.5,v-.5)
        c=np.array([240,135,76])+x[:,None]*0
        c=mix(c,np.array([155,54,19]),sm(.26,.128,r))
        c+=np.array([26,28,24])*bloom(r-.277,v-.25,.066,.4)[:,None]
        f=bloom(u-.43,v-.535,.084,.077)
        c=mix(c,np.array([236,124,68]),sm(.04,.69,f))
        c-=np.array([66,23,20])*bloom(u-.535,v-.463,.106,.095)[:,None]
        c+=np.array([32,25,15])*bloom(u-.585,v-.616,.074,.078)[:,None]
        c=mul(c,1-.40*ao+.08*nz-.07*ny)
        root=head(x,y,z,u,0*v+.74,nx,ny,nz,ao)
        return mix(c,root,sm(.351,.475,r))
    if name.startswith('tie') or name=='knot':
        t=v;w=sin(2*pi*u)
        c=np.array([255,223,176])[None,:]+x[:,None]*0
        if name=='knot':
            c=mul(c,1-.19*exp(-((v-.42)*7)**2)+.07*sin(v*15))
        else:
            c=mul(c,.79+.35*sm(0,.54,v)-.32*exp(-w*w*13)*sm(1,0,v))
        return mul(c,light)
    if name=='coat':
        # shirt, straps, brass buttons, waistband and pocket
        lim=ramp(z,235,22,268,23,276,29,286,48,299,70,330,74,373,67,406,61,430,66,439,68,462,68,480,72,520,76)
        ff=sample(397+sg*mn(lim,a),clip(z,255,524))
        bb=sample(1379+sg*mn(lim,a),clip(z-2,249,519))
        collarskin=np.array([203,105,58])+0*x[:,None]
        collarskin=mul(collarskin,.91+.19*sm(241,274,z))
        ff=mix(ff,collarskin,sm(280,267,z))
        bb=mix(bb,collarskin,sm(275,265,z))
        c=mix(ff,bb,sm(-24,12,y))
        # paint sky blue into the side gusset
        blue=np.array([110,150,199])+x[:,None]*0
        blue=mul(blue,.93+.2*sm(399,300,z)+.08*sin(z*.221+y*.06))
        c=mix(c,blue,sm(-46,-18,y)*sm(38,16,y)*sm(56,74,a)*sm(441,432,z)*sm(272,298,z))
        c=mix(c,blue,sm(277,288,z)*sm(315,298,z)*sm(31,48,a)*sm(19,-2,abs(y)))
        c=mix(c,collarskin,sm(279,269,z)*sm(-23,0,y))
        # apron rounds the hips
        ds=sample(1378+sg*(54+12*sin(y*.058)),clip(z+48,529,604))
        ds=mix(ds,np.array([40,65,114]),.74+0*z)
        ds=mix(ds,np.array([240,177,116]),sm(.3,.74,bloom(y+13,(z%9)-4,1.3,3.7)))
        ds=mix(ds,np.array([35,43,73]),sm(-4,16,y)*sm(461,495,z))
        c=mix(c,ds,sm(461,475,z)*sm(51,70,a)*sm(65,24,y)*sm(-60,-34,y))
        c=mix(c,np.array([32,42,71]),sm(55,74,a)*sm(461,507,z)*sm(1,23,y))
        c=mul(c,1-.14*exp(-((a-60)/9)**2)*sm(287,300,z)*sm(361,326,z))
        c=mix(c,np.array([93,149,209]),.21*sm(120,164,c[:,2])*sm(4,44,c[:,2]-c[:,0]))
        c=mix(c,np.array([33,39,68]),sm(466,519,z)*sm(44,64,a)*sm(-4,19,y))
        c=mix(c,np.array([40,65,114]),sm(465,482,z)*sm(50,69,a)*sm(-67,-35,y)*sm(-12,-29,y))
        strap=abs(a-46)
        st=sm(11,6,strap)*sm(26,12,y)*sm(263,286,z)*sm(303,282,z)
        c=mix(c,np.array([237,209,170]),st)
        return mul(c,light*fabric(x,z))
    if name.startswith('leg'):
        xx=mn(a,ramp(z,519,78,550,81,620,90,665,96))
        fz=mn(z,662-8*(a/99)**2)
        fx=sg*xx
        apron=sample(397+fx,clip(fz,519,662))
        back=sample(1379+sg*mn(a,68),clip(z-2,517,576))
        # indigo, low folds and a center seam
        navy=sample(1378+sg*(43+25*sin(u*2*pi)),clip(680+13*cos(z*.054-1.2*u),666,705))
        navy=mix(navy,np.array([31,39,69]),.53+0*z)
        navy=mul(navy,.66+.29*sm(24,55,a)+.25*sm(615,539,z))
        pants=mix(navy,back,sm(576,539,z)*sm(20,50,y))
        pants=mix(pants,navy,sm(42,69,a))
        pants=mix(pants,np.array([33,39,68]),sm(569,519,z)*sm(44,64,a)*sm(-4,19,y))
        side=sample(792+clip(51+y,-2,39),clip(z,519,657))
        side=mix(side,np.array([42,68,118]),sm(620,537,z)*.78)
        apron=mix(apron,side,sm(-59,-28,y)*sm(46,90,a))
        # stitched side and rolled bottom edge
        outer=sm(68,88,a)
        hem=mx((v-.393)*375,y+12)
        sidehem=sm(-64,-28,y)*outer
        apron=mix(apron,np.array([37,63,116]),mx(sm(-9,-2,hem)*sidehem,sm(.37,.4,v)))
        stitch=mx(bloom(y+13,(z%9)-4,1.4,3.6)*outer,bloom((a+y*.5)%9-4,(v-.387)*375,3.5,1.22))
        apron=mix(apron,np.array([243,188,110]),sm(.18,.73,stitch))
        c=mix(pants,apron,sm(0,-5,y)*sm(2,7,a)*sm(.422,.399,v)*sm(-10,-34,y+sm(45,77,a)*-38))
        # turn the inside edge toward the inseam; paint stitch lengths in cloth space
        di=mn(u,1-u)*328
        inside=(sm(530,565,z)*sm(36,12,di)*sm(40,23,a))
        border=np.array([39,66,120])+0*x[:,None]
        border=mix(border,np.array([241,174,95]),sm(.10,.64,bloom(di-5.8,z%9-4,1.25,3.6)*sm(.7,.4,u)))
        c=mix(c,mix(navy,border,sm(-49,-65,y)*sm(.421,.391,v)),inside)
        footx=clip((a-48),-30,30)
        fz=clip(z,669,706)
        f=sample(397+sg*(47+footx),fz)
        b=sample(1378+sg*(47+footx),fz)
        lower=mix(f,b,sm(-20,16,y))
        lower=mix(lower,navy,sm(.55,.92,abs(nx)))
        cuff=sample(445+footx,714+clip((v-.561)*310,0,24))
        cuff=mix(cuff,sample(878+clip(y,-35,30),715+clip((v-.561)*310,0,24)),sm(.39,.84,abs(nx)))
        lower=mix(lower,cuff,sm(.544,.56,v)*sm(.665,.639,v))
        cream=np.array([244,219,184])[None,:]+0*a[:,None]
        bootface=sample(445+footx*.9,clip(z,748,831))
        by=clip(y+876, ramp(z,741,846,780,846,795,834,805,801,817,789,830,784),907)
        boot=mix(bootface,sample(by,clip(z,745,829)),sm(.39,.86,abs(nx)))
        boot=mix(boot,cream,sm(.657,.642,v))
        lower=mix(lower,boot,sm(.643,.65,v))
        rubber=sample(445+footx,clip(835+(v-.935)*280,835,852))
        rubber=mix(rubber,sample(875+clip(y,-88,30),clip(836+(v-.935)*265,835,851)),sm(.51,.87,abs(nx)))
        lower=mix(lower,rubber,sm(.924,.934,v))
        c=mix(c,lower,sm(.422,.455,v))
        c=mix(c,navy,sm(.76,.86,u)*sm(.987,.94,u)*sm(-28,4,y)*sm(.467,.434,v))
        c=mix(c,np.array([38,62,115]),sm(61,84,a)*sm(536,519,z)*sm(-42,-22,y)*sm(12,-2,y)*.54)
        return mul(c,light*fabric(a,z))
    if name.startswith('sole'):
        q=(y+abs(a-50)*.66)%23
        col=np.array([65,47,48])[None,:]+0*x[:,None]
        return mul(col,1+.12*nz-.42*sm(15,19,q)+.16*sm(8,15,q))
    # sleeves, rolled cuffs, and hands
    if name.startswith('arm'):
        cs=cos(2*pi*u)
        d=clip((v-.327)/.275,0,1)
        h=clip((v-.01)/.32,0,1)
        col=sample(481+49*h+cs*22,331+46*h-14*cs)
        col=mix(col,np.array([107,169,232]),.55+.25*abs(cs))
        col=mul(col,1.005-.274*exp(-((v-.059)*61)**2)-.17*exp(-((v-.317)*36)**2)+.05*sin(19*v))
        col=mul(col,1+.166*cos(36*v+2*cs)-.11*exp(-((v-.249+.027*cos(12*u))/.019)**2))
        cre=sample(535+cs*20+25*d,384-14*cs+38*d)
        cre=mix(cre,np.array([254,222,175]),.65+0*d)
        cre=mul(cre,.91+.17*sin(pi*d)-.16*cos(4*pi*d+.6*sin(u*19)))
        col=mul(col,1-.17*exp(-((v-.019)/.015)**2)-.13*sm(.1,.22,v)*sm(.38,.28,v)*sm(0,-1,cs))
        cre=mul(cre,1-.16*exp(-((d-.05)/.075)**2)-.13*sm(.59,.88,d))
        sleeve=mix(col,cre,sm(.327,.34,v))
        skin=np.array([247,146,83])+x[:,None]*0
        skin=mul(skin,1-.52*exp(-((v-.589)*21)**2)-.115*sm(.83,.99,v)+.05*cos((u-.12)*6.28))
        skin=mul(skin,1-.065*sm(.93,1,v)*(.5+.5*cos(23*y*.02)))
        skin=mix(skin,np.array([233,126,72]),sm(.914,.985,v)*.7)
        return mul(mix(sleeve,skin,sm(.575,.602,v)),light*fabric(a,z))
    skin=np.array([240,133,73])[None,:]+x[:,None]*0
    nail=bloom(u-(.75 if 'thumb' in name else .135),v-.73,.092,.105)
    return mul(mix(skin,np.array([255,182,137]),sm(.34,.58,nail)),light*(1+.042*sin(4*pi*v)-.13*sm(.18,.25,u% .25)*sm(.0,.19,v)))
def bake(img,normals,occ,ss):
    global pic
    pic=img[:,:,:3]*255
    pic=np.clip(pic+1.4*(pic-sum(np.roll(pic,k,axis=j) for k in (-1,1) for j in (0,1))/4),0,255)
    N=1024*ss
    rgba=np.zeros((N,N,3),dtype=np.float32)
    mask=np.zeros((N,N),bool)
    for name,(x0,y0,w,h) in sc.BOX.items():
        ind=[i for i,r in enumerate(sc.REG) if r==name]
        if not ind:continue
        block=np.zeros((int(h*ss),int(w*ss),8),np.float32)
        for i in ind:
            uv=np.array(sc.UV[i])*[w*ss,h*ss]
            a,b,c=uv
            start=uv.min(axis=0).astype(int);end=np.ceil(uv.max(axis=0)).astype(int)
            X,Y=np.meshgrid(np.arange(start[0],end[0]),np.arange(start[1],end[1]))
            r,p=b-a;t,q=c-a
            d=r*q-t*p
            assert abs(d)>1e-7
            U=((X+.5-a[0])*q-(Y+.5-a[1])*t)/d
            T=((Y+.5-a[1])*r-(X+.5-a[0])*p)/d
            inside=(T>=-1e-7)&(U>=-1e-7)&(U+T<=1.0000001)
            alpha=np.stack([1-U-T,U,T],axis=2)[inside]
            val=np.array([(*sc.V[j],*normals[j],occ[j],1) for j in sc.F[i]])
            block[Y[inside],X[inside]]=alpha@val
        yy,xx=np.where(block[:,:,7]>.5)
        x,y,z,nx,ny,nz,ao,_=block[yy,xx].T
        rgb=paint(name,x,y,z,(xx+.5)/(w*ss),(yy+.5)/(h*ss),nx,ny,nz,ao)
        rgba[y0*ss+yy,x0*ss+xx]=rgb
        mask[y0*ss+yy,x0*ss+xx]=1
    print('coverage',mask.mean())
    for _ in range(6*ss):
        missing=np.logical_not(mask)
        for d,j in [(1,0),(-1,0),(1,1),(-1,1)]:
            hit=missing&np.roll(mask,d,axis=j)
            yy,xx=np.where(hit)
            rgba[hit]=rgba[(yy-d*(j==0))%N,(xx-d*(j==1))%N]
            missing[hit]=False
        mask=~missing
    rgba[~mask]=[82,50,43]
    denim=sm(8,65,rgba[:,:,2]-rgba[:,:,0])*sm(206,98,rgba[:,:,0])
    rgba+=np.array([0.,10,16])*denim[:,:,None]
    rgba=rgba*1.075-.075*rgba.mean(axis=-1,keepdims=True)
    return clip(rgba.reshape(1024,ss,1024,ss,3).mean(axis=(1,3))/255.,0,1)
