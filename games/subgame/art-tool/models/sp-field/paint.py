"""Offline colour bake in metre space. All palettes are in display sRGB."""
import numpy as np
from numpy import sin,cos,sqrt,exp,abs,hypot,maximum,minimum,clip,pi
from terrain import CX,CY,ICE,radius,sat,s,bell,raster
import time, foam, powder
F = np.float32
def blur1(a,n):
    if n<=0:return a
    tmp=np.cumsum(np.pad(a,((0,0),(n+1,n)),mode="edge"),axis=1,dtype='d')
    return ((tmp[:,n*2+1:]-tmp[:,:-n*2-1])/(2*n+1)).astype('f')
def blur(a,sigma,px,py,times=3):
    i,j=int(round(sigma/px*(3/times)**.5)),int(round(sigma/py*(3/times)**.5))
    for _ in range(times):
        a=blur1(a,i)
        a=blur1(a.T,j).T
    return a
def noise(x,y,w,h=None,seed=343):
    if h is None: h=w
    a,b=x/w,y/h
    i,j=np.floor(a).astype(np.int32),np.floor(b).astype(np.int32)
    u,v=s(a-i.astype('f')),s(b-j.astype('f'))
    i-=i.min()
    j-=j.min()
    samples=np.random.default_rng(seed).uniform(-1,1,(j.max()+2,i.max()+2)).astype('f')
    return ((1-u)*samples[j,i]+u*samples[j,i+1])*(1-v)+((1-u)*samples[j+1,i]+u*samples[j+1,i+1])*v
def overlay(im,col,t):
    im+=sat(t)[...,None]*(np.asarray(col,'f')-im)
def ramp(a,stops):
    xs,colors=zip(*stops)
    return np.stack([np.interp(a,xs,c).astype('f') for c in zip(*colors)],-1)
def value(x,y,xa,ya,arr):
    i=clip(((x-xa[0])/(xa[1]-xa[0])).round().astype(int),0,len(xa)-1)
    j=clip(((y-ya[0])/(ya[1]-ya[0])).round().astype(int),0,len(ya)-1)
    return arr[j,i]

def patch(xa,ya,x,y,r):
    p,q=xa.searchsorted([x-r,x+r])
    a,b=ya.searchsorted([y-r,y+r])
    return np.s_[a:b,p:q],xa[None,p:q]-x,ya[a:b,None]-y
def spline(points):
    # uniformly resample for steps and painted track edges
    p=np.array(points)
    a,b,c,d=np.stack([ar for ar in (np.vstack([2*p[0]-p[1],p[:-2]]),p[:-1],p[1:],np.vstack([p[2:],2*p[-1]-p[-2]]))])[:,:,None,:]
    t=np.arange(0,1,.007)[None,:,None]
    line=(b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)))).reshape(-1,2)
    m=np.r_[0,np.cumsum(np.linalg.norm(np.diff(line,axis=0),axis=1))]
    def at(u):
        return np.stack([np.interp(u,m,z) for z in line.T],axis=-1)
    def sample(u):
        x,y=at(u)
        v,w=at(u+.05)-at(u-.05)
        ang=np.arctan2(w,v)
        return x,y,cos(ang),sin(ang)
    return m[-1],sample

def route(xa,ya,rough):
    rng=np.random.default_rng(350)
    shape=rough.shape
    depth=np.zeros(shape,'f')
    tint=np.zeros_like(depth)
    paw=np.zeros_like(tint)
    berm=np.zeros_like(paw)
    # Small paws climb the high line. A wider and a lighter trail skirt the hill.
    routes=[
        (1.,[(-17.9,1.5),(-15.1,1.84),(-12.1,.3),(-8.8,-.5),(-5.3,-2.85),(-2,-2.22),(.9,.6),(3.3,1.71),(7.4,.14),(11.1,-1.3),(14.4,.05),(17.65,-1.25)]),
        (.81,[(-16.65,3.1),(-13.8,4.26),(-11.5,7.2),(-8.52,8.35),(-5.1,7.1),(-1.5,7.6),(1.15,6.02),(4.35,5.45),(5.75,5.75)]),
        (.91,[(-12.5,.7),(-10.73,-2.2),(-10.9,-5.4),(-8.72,-7.75),(-4.72,-8.37),(-.8,-7.15),(3.3,-7.22),(6.48,-5.36),(9.7,-4.6),(13.3,-2.6),(15.6,-1.)]),
        (.74,[(11.58,7.18),(13.84,6.16),(14.44,3.42),(16.4,.78)]),
        (.7,[(-2.86,-7.92),(-1.53,-5.84),(-1.38,-3.63),(-2.33,-2.16)])]
    for route_id,(size,points) in enumerate(routes):
        length,sample=spline(points)
        dist=np.full(shape,2.,'f')
        stroke=dist.copy()
        for j in np.arange(0,length,.052):
            x,y,u,v=sample(j)
            w=(.54+.073*cos(j*2.86)+.06*sin(j*1.29)+.03*cos(j*4.49))*size
            sub,a,b=patch(xa,ya,x,y,1.12)
            dist[sub]=minimum(dist[sub],hypot(a,b)/w)
            offset=(.30*cos(j*.69)+.092*sin(1.97*j))*size
            if sin(j*.86+2*route_id)+.43*sin(j*2.4)>.34:
                sub,a,b=patch(xa,ya,x-v*offset,y+u*offset,.21)
                stroke[sub]=minimum(stroke[sub],hypot(a,b))
        d=dist+.167*rough
        body=1-s((d-.48)/.81)
        edge=bell((d-1.19)/.46)
        tint=maximum(tint,body)
        depth+=(-.043*body+.017*edge)*size*(1+.37*rough)
        depth-=.021*bell(stroke/.08)
        t,i=.32,0
        while t<length-.2:
            x,y,u,v=sample(t)
            side=(-1)**i
            w=(side*rng.uniform(.082,.204)+.079*sin(t*1.81))*size
            x,y=x-v*w,y+u*w
            angle=np.arctan2(v,u)+side*.174+rng.normal(0,.088)
            u,v=cos(angle),sin(angle)
            zoom=size*rng.uniform(.95,1.13)
            sub,a,b=patch(xa,ya,x,y,.36*zoom)
            p=(a*u+b*v)/zoom
            q=(b*u-a*v)/zoom
            # Bean-shaped pad and toe beans, in a gently kicked-up ridge
            r=hypot((p+.052+.017*cos(q*32))/.093,q/.124)
            sdf=(r-1)*.091
            for z in [-1,0,1]:
                toe_p,toe_q=p-.113+.044*z*z,q-z*.105
                dd=hypot((toe_p+toe_q*z*.32)/.054,(toe_q-toe_p*z*.32)/.044)
                sdf=minimum(sdf,(dd-1)*.047)
            sdf+=rough[sub]*.006
            m=1-s((sdf+.022)/.042)
            ridge=bell((sdf-.032)/.046)
            paw[sub]=maximum(paw[sub],m)
            berm[sub]=maximum(berm[sub],ridge)
            depth[sub]+=(.013*ridge-.034*m)*zoom
            t+=zoom*((.89 if i%2==0 else .54)+rng.uniform(-.09,.09))
            if rng.random()<.124:t+=rng.uniform(.4,1.16)
            i+=1
    return depth,tint,paw,berm

def glints(im,xa,ya,amount,count,seed,scale=1.,exclude=None):
    # Pin lights on a handful of grains, in loose little constellations.
    rng=np.random.default_rng(seed)
    spark=np.zeros_like(amount)
    for i in range(count):
        x,y=rng.uniform(xa[0],xa[-1]),rng.uniform(ya[0],ya[-1])
        k=scale*rng.uniform(.017,.036)
        for _ in range(rng.integers(1,5)):
            m,dx,dy=patch(xa,ya,x,y,k*2.5)
            r2=(dx*dx+dy*dy)/(k*k)
            spark[m]+=exp(-1.54*r2)+.15*exp(-.46*r2)
            x+=rng.normal(.064,.085)*scale
            y+=rng.normal(.029,.059)*scale
            k*=.77
    if exclude is not None:spark*=1.-exclude
    overlay(im,[255,255,244],spark*1.19+amount)

def snow(v,f):
    tm=time.time()
    px,py=20/1008,14/1008
    xa=(np.arange(-1016,1016,dtype='f')+.5)*px
    ya=(np.arange(-1016,1016,dtype='f')+.5)*py
    x,y=xa[None,:],ya[:,None]
    h=raster(v,f,xa,ya)
    hm=blur(h,.285,px,py)
    hs=blur(h,.95,px,py)
    hl=blur(h,2.02,px,py)
    dhy,dhx=np.gradient(hm,py,px)
    g=.801*dhx+.598*dhy
    broad=(hm-hs)*.46+(hm-hl)*.255
    print('snow surface',time.time()-tm,flush=True)
    # Lower afternoon light and reflected colour in the basins
    shadow=np.zeros_like(h)
    for r in (.56,1.25,2.,3.2,4.45,5.82,7.56,9.5):
        i,j=round(.801*r/px),round(.598*r/py)
        shadow[j:,i:]=maximum(shadow[j:,i:],(hm[:-j,:-i]-hm[j:,i:])/r-.19)
    blade=x*.95+y*.32
    cross=y*.95-x*.32+.15*sin(x*1.45+y)
    cloud=noise(blade,cross,1.8,.93,10)
    drift=noise(blade,cross,.82,.385,26)
    fluff=noise(blade,cross,.37,.209,277)
    grain=noise(blade,cross,.126,.089,17)
    rough=.48*fluff+.51*grain+.34*drift
    depth,tint,paw,berm=route(xa,ya,rough)
    winds,pits,piles=powder.scatter(xa,ya,tint,cloud,drift,fluff,grain,hm)
    print('snow tracks',time.time()-tm,flush=True)
    r=hypot(x-CX,y-CY)
    t=np.arctan2(y-CY,x-CX)
    shore=foam.shore(t,r)
    edge,mask,under=rolls(xa,ya,cloud,drift,fluff)
    glaze,crown,loop=foam.ruffle(t,shore)
    ding,dark=kisses(xa,ya)
    crust=(cloud*.027+drift*.008+fluff*.0032+grain*.00086+ding)*(1.-.68*tint)
    hh=blur(depth,.012,px,py,1)+blur(crust+winds,.015,px,py,1)
    hh+=(piles+pits)*.78+blur(piles+pits,.017,px,py,1)*.22
    relief,ao,sun=powder.relief(hh,px,py)
    comb,gleam,fold,brush=powder.comb(x,y,hm,cloud,drift,fluff,grain)
    # Value groups and warm reflected light
    direct=g*.82+broad*1.03+.039*cloud+.012*hm
    direct-=.125*shadow+.085*s((shadow-.024)/.073)
    # Basin fill, sun on the inclined faces and a narrow honey glaze on top
    direct-=.068*bell((hm-.013)/.68)*s((-g+.26)/.52)
    direct+=.043*bell((hm+.53)/.41)
    direct-=.012+.023*(x/20+y/14)
    direct+=.086*s((g+.076)/.24)-.175*s((g-.14)/.39)
    direct+=.023*s((hm-.19)/1.63)
    direct-=.048*s((1.92-hm)/1.16)*s((hm-.17)/.63)
    sails=np.zeros_like(g)
    for ox,oy,theta,L,W,curve,a in [
        (-2.9,-.77,.84,4.36,.68,.087,.253),(-3.81,-.50,.93,3.86,.51,.086,.112),
        (-.15,-1.32,.55,2.99,.61,.091,.155),(1.22,3.85,.64,2.56,.47,.076,.126),
        (3.4,-3.39,.39,2.8,.46,.086,.107),(-1.49,6.1,.59,3.4,.72,.099,.141),
        (3.3,9.04,-.24,2.65,.57,-.12,.156),(2.81,-10.12,.25,3.32,.52,.062,.153),
        (-12.12,6.69,.81,3.13,.68,.185,.223),(-14.34,-2.74,.62,4.0,.91,-.12,.17),
        (-6.77,2.62,.46,2.36,.72,.123,.163),(-7.57,3.11,.46,2.14,.42,.11,.139),
        (11.51,-3.78,1.05,3.58,.44,.13,.132),(13.07,-3.14,1.14,4.28,.82,.091,.187),
        (14.11,-3.36,1.06,4.14,.42,.15,.197),(14.91,1.46,1.01,3.08,.68,.108,.216),
        (14.72,7.57,.41,2.73,.71,-.11,.236),(9.08,-8.73,.52,3.07,.69,.08,.161),
        (-5.77,-9.94,.23,3.46,.75,.18,.164),(-14.45,-8.34,-.61,3.44,.55,.187,.141),
        (-16.04,5.2,.79,3.15,.74,.09,.176),(-15.48,5.72,.73,2.37,.38,.085,.157),
        (-18.34,-2.42,1.32,4.92,.51,.062,.231),(-16.11,-7.66,.51,3.03,.52,.14,.17),
        (-10.64,1.25,.48,3.18,.53,.14,.11),(-9.36,-5.7,-.02,3.22,.43,.13,.201),
        (-9.74,-10.36,-.23,3.09,.54,.064,.141),(-4.93,-4.58,.7,3.11,.53,.13,.21),
        (-2.31,-4.44,.32,1.71,.35,.17,.134),(-4.32,4.98,.51,4.64,.47,.074,.163),
        (.4,-.77,.61,3.38,.6,.111,.185),(3.37,-4.78,.46,2.86,.31,.089,.158),
        (5.87,-3.11,.24,3.48,.57,.099,.121),(3.8,1.47,-.29,4.5,.59,.072,.142),
        (7.84,-1.15,-.5,3.62,.51,-.085,.162),(7.4,10.55,-.23,2.93,.38,.09,.183),
        (15.41,-6.18,.96,2.55,.35,-.16,.177),(17.32,4.24,1.19,3.15,.51,.13,.159)]:
        sub,dx1,dy1=patch(xa,ya,ox,oy,L*1.27)
        aa=dx1*cos(theta)+dy1*sin(theta)
        bb=dy1*cos(theta)-dx1*sin(theta)+curve*aa*aa+.098*drift[sub]+.023*fluff[sub]
        ww=W*(1.01+.167*cloud[sub])
        sails[sub]+=a*bell(aa/L)*(bell(bb/ww)+.52*bell((bb+.87*ww)/(.27*ww))-.68*bell((bb-ww)/(.69*ww)))
    direct+=sails*(1-.79*tint)*1.29
    direct-=tint*(.153+.022*fluff)+dark*(1-tint)
    direct=direct*(1-mask*.92)+edge*mask+.029*mask*rough
    direct=direct*(1-crown)+crown*glaze+crown*.034*rough
    strength=(1.-crown*s((.14-shore)*9.))*(1.-.42*under)
    grooves=strength*(1-.76*tint)*(.86+.27*cloud)
    direct+=comb*grooves
    # Keep a glimmer of blue in the deepest part of the snow, peach bounce
    # on the edge of the light. Shorter shadows at the tops of the slopes.
    fill=sat(.53+direct*1.18)
    direct+=(relief*(.88+.21*fill)-.165*ao)*strength
    im=foam.tonal(direct)
    overlay(im,[255,252,221],gleam*.39*grooves)
    overlay(im,[193,156,207],fold*.24*grooves)
    overlay(im,[255,180,172],.36*under**1.71)
    # Sky fill, peach rim lighting and powder caught in the prints
    shade=sat(-direct*2+.24)
    im+=shade[...,None]*(drift+.7*cloud)[...,None]*np.array([6,2,-2],'f')
    im+=np.array([-5.,4.,7.],'f')*(shade*bell((hm+.41)/.53))[...,None]
    overlay(im,[255,197,167],.13*bell((direct-.062)/.38)*(1.-tint)*strength)
    overlay(im,[254,220,203],.074*(.7+.3*drift)*shade)
    overlay(im,[229,171,196],tint*(.19+.096*fill))
    im+=np.array([-6,0,8],'f')*tint[...,None]
    overlay(im,[156,120,178],ao*strength*(.48-.082*fill))
    overlay(im,[255,251,226],sun*strength*(.63+.18*fill)*(1.-.55*berm))
    # Warm translucent rims, cooler undercuts and reflected light down in
    # each impression. Retain the depth of the original toe and pad masks.
    overlay(im,[255,220,195],berm*.13)
    inside=blur(paw,.021,px,py,1)
    lip=np.roll(inside,(2,2),axis=(0,1))
    bounce=np.roll(inside,(-2,-2),axis=(0,1))
    overlay(im,[133,82,137],paw*(.53-.33*lip))
    overlay(im,[248,158,141],paw*fill*.23)
    overlay(im,[245,197,223],paw*lip*(1.-bounce)*.34)
    overlay(im,[255,249,217],berm*bounce*.58)
    overlay(im,[202,154,194],berm*lip*.27)
    # A warm line on the scalloped edge, then a thin band of reflected ice.
    curl=shore-.139-.047*loop-.026*fluff-.011*grain
    overlay(im,[255,247,217],bell(curl/.107)*.52*s(shore/.119))
    overlay(im,[149,196,235],.24*bell((shore-.027)/.094))
    # Restore small local light/dark changes that disappear at game scale.
    luma=im[:,:,0]*.28+im[:,:,1]*.58+im[:,:,2]*.14
    im+=((luma-blur(luma,.042,px,py))*(.35-.1*tint))[...,None]

    # Sugary flecks and variegated dry brush
    rng=np.random.default_rng(197)
    grit=rng.normal(size=h.shape).astype('f')
    fine=noise(blade,cross,.072,.034,297)
    im+=(grit*2.48+fine*3.91+grain*1.7+brush*4.13)[...,None]
    im+=np.array([5.,.5,-2.3],'f')*(fine+grain+.6*brush)[...,None]
    sugar=rng.random(h.shape,dtype='f')
    spark=maximum(0,sugar-.993)*135
    spark*=.85+.42*fluff+.24*cloud
    spark*=1-.82*paw
    spark+=blur(spark,.021,px,py,1)*1.54
    glints(im,xa,ya,spark,620,455,1.,paw)
    overlay(im,[255,239,185],sat(sails*2.32)**1.28*(1-tint)*.31)
    print('snow complete',time.time()-tm,flush=True)
    return clip(im,0,255).astype('uint8')

def rolls(xa,ya,cloud,drift,fluff):
    # A soft turned edge with crescent highlights and lavender scallops
    x,y=xa[None,:],ya[:,None]
    ex,ey=20-abs(x),14-abs(y)
    e=minimum(ex,ey)-.39*maximum(1-abs(ex-ey)/2.28,0)**2
    light=np.zeros_like(e)
    mask=np.zeros_like(e)
    for d,p,l in ((ex,y,14),(ey,x,20)):
        front=(-np.sign(x)*.8 if l==14 else -np.sign(y)*.6)
        w=s(((ey if l==14 else ex)-d+1.3)/2.6)
        j=e-.061*drift-.088*cloud-.016*fluff
        arg=p*2.29+.55*sin(p*1.41)+.213*sin(p*3.82)+1.22*j+.26*j*j
        ridge=cos(arg)+.62*cos(.56*arg-.22)
        wid=1.2+.13*ridge+.124*cloud
        u=(j-1.05-.126*ridge)/wid
        glow=.142+.042*front+.044*cloud+.109*ridge
        glow+=.207*bell((u+.345*front+.131*sin(arg))/.509)
        glow-=(.49-.185*front)*s((-.018-u)/.653)
        glow-=(.37+.26*front)*s((u+.063)/.761)
        glow-=.16*np.maximum(0.,-.71-ridge)
        c=s((1.283-u)/.94)
        mask+=w*c
        light+=w*glow
    under=sat((.62+.043*drift+.072*cloud-e)/.61)
    return light-.47*under**1.31,mask,under

def kisses(xa,ya):
    # Little snowball dings, dotted with the powder that sprang loose
    rng=np.random.default_rng(3214)
    h=np.zeros((len(ya),len(xa)),'f')
    shade=np.zeros_like(h)
    for i in range(58):
        x,y=rng.uniform(-18.,18.),rng.uniform(-11.5,11.5)
        z=rng.uniform(.09,.23)
        m,a,b=patch(xa,ya,x,y,z*2.3)
        ang=rng.uniform(0,pi)
        u=(a*cos(ang)+b*sin(ang))/z
        v=(-a*sin(ang)+b*cos(ang))/z
        r=hypot(u,v*1.14)
        h[m]+=z*(.078*bell((r-1.06)/.46)-.161*bell(r/1.25))
        shade[m]+=bell(r/1.03)*.126
        for j in range(rng.integers(4,13)):
            angle=rng.normal(ang,1.66)
            l=rng.uniform(1.27,3.46)*z
            size=rng.uniform(.034,.109)
            m,a,b=patch(xa,ya,x+cos(angle)*l,y+sin(angle)*l,size*1.65)
            r=hypot(a,b)/size
            h[m]+=.29*size*bell(r)
            shade[m]+=.088*bell((r-1.)/.51)-.08*bell(r)
    return h,shade
