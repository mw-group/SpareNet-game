"""World controls for the original planted rig. Metres, Z up, frames at 30 Hz."""
import sys
from pathlib import Path
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base/'refs'))
from breeze import *
from functools import lru_cache
from math import degrees,asin
T=dict(notice=36,mows=93,mows2=93,beats=63,settles=108,hurt=15,open=66,killed=48,rise=39,die=108)
S=pose('stands',0)
rx=lambda x:rot(X,x)
ry=lambda x:rot(Y,x)
rz=lambda x:rot(Z,x)
def F(t,*key):
    """Shape preserving Hermite, clamped & flat at the extremes, break on repeats."""
    if t<=key[0]:return key[1]
    if t>=key[-2]:return key[-1]
    j=0
    while t>=key[j+2]:j+=2
    def slope(i):return (key[i+3]-key[i+1])/(key[i+2]-key[i])
    def velocity(i):
        if i<=0 or i>=len(key)-2:return 0.
        l,r=slope(i-2),slope(i)
        return 2*l*r/(l+r) if l*r>0 else 0.
    h=key[j+2]-key[j];u=(t-key[j])/h
    return mix(key[j+1],key[j+3],smooth(u))+h*u*(1-u)*((1-u)*velocity(j)-u*velocity(j+2))
def path(t,*keys):
    return a(*(F(t,*(v for i in range(0,len(keys),2) for v in (keys[i],keys[i+1][j]))) for j in range(len(keys[1]))))
def ease(t,b,e):return smooth((t-b)/(e-b))
def bearing(v,s):return degrees(atan2(s*v[0],-v[1]))
def direction(s,yaw,pitch=0):return rz(s*yaw)@rx(-pitch)@-Y
def frame(drop=0):
    f=Frame();f.x['trunk']=(S.at('trunk')-Z*drop,S.R('trunk'))
    return f
def body(f,spine,chest,neck,head,wind=0,lift=0,part=0,lag=0,reach=O):
    for n,r,d in zip(['spine','chest','neck','head'],[spine,chest,neck,head],[.47*reach,.53*reach,O,O]):
        f.attached(n,r@S.R(n),d)
    for j,g in enumerate('ABC'):
        n='grass'+g
        anch='chest' if j==2 else 'neck'
        o=f.at(anch)+f.R(anch)@(bones[n][1]-bones[anch][1])
        # Top of the curtain follows the nape. The lower ends drag separately.
        rel=chest if j==2 else neck
        d=[-1,1,0][j]
        r=rel@rz((1 if j!=1 else .8)*lag)@rx((-1 if j!=2 else -.41)*lift)@ry([1,.83,.57][j]*wind+d*part)
        f.x[n]=(o+rel@a(d*part*.001,-lift*.0014 if j!=2 else .0005*lift,0),r@S.R(n))
def shoulder(f,k,Q,slide=O):
    f.attached('shoulder'+k,Q@S.R('shoulder'+k))
    f.attached('arm'+k,delta=slide)
    return f.at('arm'+k)
def neutral(k):
    s=sides[k]
    v=[S.R(n+k)@(bones[n+k][2]-bones[n+k][1]) for n in ('arm','mid','fore','hand')]
    return a(*(bearing(d,s) for d in v),*(S.at(n+k)[2] for n in ('mid','fore','hand')),degrees(asin(unit(v[3])[2])),s*degrees(atan2((axis(v[3],Z).T@S.R('hand'+k)@axis(arms[k][4]-arms[k][3],Z))[2,1],(axis(v[3],Z).T@S.R('hand'+k)@axis(arms[k][4]-arms[k][3],Z))[1,1])),2.1*curve(-16-(13 if s==1 else 0),[(0,-.65),(21,-.85),(68,1.05),(83,.95),(135,-.51),(150,-.65)],150))
rest={k:neutral(k) for k in sides}
def palm(f,k,yaw,pitch,roll,curl):
    A,E,B,W,G,H=arms[k];s=sides[k]
    n='hand'+k
    v=direction(s,yaw,pitch)
    R=axis(v,Z)@rx(s*roll)@axis(G-W,Z).T
    f.attached(n,R)
    f.attached('fingers'+k,R@rot(unit(cross(G-W,Z)),curl))
def ground(f,k,c):
    """Four bearings and three ground-height targets. Invert the link inclinations
    analytically to hold the wet underside just clear of the mud."""
    s=sides[k]
    for i,n in enumerate(['arm','mid','fore']):
        n+=k
        if i:f.attached(n)
        b,e=bones[n][1:]
        dz=(c[4+i]-f.at(n)[2])/links[i]
        if abs(dz)>.987:dz=np.clip(dz,-.987,.987)
        v=direction(s,c[i],degrees(asin(dz)))
        f.x[n]=(f.at(n),axis(v,Z)@axis(e-b,Z).T)
    palm(f,k,c[3],*c[7:])
def fold(f,k,W,yaw,bz,hdir,pitch,roll,curl,ez):
    """Control two long elbows from the wrist, a lower bend and an outward pole."""
    s=sides[k];A=f.at('arm'+k)
    B=W+Z*(bz-W[2])-direction(s,yaw)*sqrt(links[2]**2-(bz-W[2])**2)
    e,b=ik(A* [1,1,0],B*[1,1,0],a(2.4*s,.3,0),sqrt(links[0]**2-(A[2]-ez)**2),sqrt(links[1]**2-(ez-bz)**2))
    return a(bearing(e-A,s),bearing(b-e,s),yaw,hdir,ez,bz,W[2],pitch,roll,curl)
def glance(t,hurt=False):
    f=frame()
    if hurt:
        h=F(t,0,0,3,1,6,.8,14,0);j=F(t,1,0,5,1,8,.74,14,0)
        w=F(t,2,0,6,1,8,.88,14,0)
        body(f,ry(-1.5*h),ry(-4*h)@rx(-3*h),rz(7*j)@rx(-6*j),rz(10*j)@rx(-9*j),-23*w,11*w,3*w,6*w)
    else:
        h=F(t,3,0,17,1,22,1,35,0)
        j=F(t,3,0,12,-6,23,.5,35,0)
        w=F(t,1,0,13,1,22,.76,35,0)
        body(f,rx(-1*h),rx(-2.8*h),rz(j*.54)@rx(-11*h),rz(j)@rx(-20*h),4*w,4*w,-11*w,-2*w,Z*(.027*h))
    for k,s in sides.items():
        if hurt:
            u=F(t,1+(s<0),0,5,1,8,.64,14,0)
            shoulder(f,k,ry((6 if s>0 else -3)*u)@rz(-3*u),s*X*.035*u)
            c=rest[k]+u*a(2,2,-3,0,(-.037 if s>0 else .019),.012,0,0,1,4)
        else:
            u=F(t,6+(s>0)*3,0,21+(s>0)*2,1,26,1,35,0)
            shoulder(f,k,rx(-2*h))
            c=rest[k]+u*a(-1,1.6,-1.3,-3,.013,.009,0,4,4,17 if s<0 else 15)
        ground(f,k,c)
    return f
def mow(t,k):
    s=sides[k];left=k=='L'
    pre=4 if left else 1
    def swing(t):
        front=49.65 if left else 49.5
        # Integral of an ease-in to a single velocity peak, flat at contact.
        def arc(x,p):
            x=clamp(x)
            return (2*x**(p+1)/(p+1)-x**(2*p+1)/(2*p+1))/(2/(p+1)-1/(2*p+1))
        return (110*(1-arc((t-38.4)/(front-38.4),2.77 if left else 2.5))
                if t<front else -80*(1-arc((57-t)/(57-front),2.47 if left else 2.23)))
    v=swing(t)
    def wind(t):
        return F(t,pre+2,0,17,.67 if left else .77,27,.982,38.4,1,42,1,70,1,77,.8,88,.08,91,0)
    h=wind(t)
    through=ease(t,39,56)
    yaw=s*F(t,pre+1,0,18,56,27,78.2,38.4,80,42,56,46,-15,49.5,-88,54,-123,58,-134,66,-135,72,-135,79,-93,86,-16,91,0)
    bearing0=s*F(t,0,110,38,110,43,79,47,34,49,0,53,-65,56,-80,72,-80,82,10,91,65)
    u=F(t,38.4,0,44,.29,49.5,1,55,.38,61,.12,72,.09,81,.03,89,0)
    dir=rz(bearing0)
    tilt=dir@rx((20+left*6)*h+15*u)@dir.T
    b=dir@rx(24*h+12*u)@dir.T
    chest=tilt@rz(yaw)
    spine=b@rz(.55*yaw)
    headyaw=s*F(t,5,0,28,(17 if left else 4),39,(16 if left else 3),50,-24 if left else -6,59,-105 if left else -79,72,-109 if left else -84,86,-18,92,0)
    head=rz(headyaw)@rx(-9*h+33*h*through)@ry(s*h*6)
    neck=rz(.72*yaw+.28*headyaw)@rx(-3*h+23*h*through)
    f=frame()
    body(f,spine,chest,neck,head,s*(7*h-16*u),h*13+12*u,3*h,s*(-9*h+24*u),dir@(-Y)*(.104-.034*left)*u)
    # Open the working shoulder, lead the wrist through the central arc.
    Q=rz(yaw+s*F(t,pre,0,27,-17,38,-18,48,0,53,-4,58,-9,71,-9,83,12,92,0))@ry(s*(6*h+4*left*h-9*u))
    A=shoulder(f,k,Q,rz(yaw)@(s*X)*(.071*h-.056*u)+Z*(.025*left*h))
    lead=F(t,38,0,43,4,48,5,50,5,54,2,57,0)
    # compensate the off-axis position of the socket to sight along a ray from the root
    radial=direction(s,v)
    correction=degrees(asin(np.clip(-s*(A@cross(Z,radial))/2.532,-.4,.4)))
    theta=v+correction
    tar=a(theta+3-lead,theta-2,theta-2+.65*lead,theta-2+lead,
          .337-.048*left+.035*u,.202-.009*left+.017*u,.098-.002*left,-4.5,29-6*left,-21)
    c=rest[k].copy()
    for i,delay in enumerate([1,2,3,4,1,2,3,4,4,4]):
        d=pre+delay
        c[i]=mix(c[i],tar[i],F(t,d,0,19,.82 if not left else .68,27,.983,38.4,1))
    if t>57:
        stop=tar.copy()
        stop[:4]=[-78,-87,-87,-86]
        stop[4:]=[.32,.199,.091,-3,9,-11]
        c=mix(c,stop,ease(t,57,65))
        # pull in at the second crook before redistributing the weight on the two palms
        for i,d in enumerate([0,1,2,3,0,1,2,3,3,3]):
            half=[54,2,-29,-48,.45,.20,.096,-1,0,6][i]
            c[i]=F(t,72+d,c[i],81+d,half,91.5+d*.25,rest[k][i])
    ground(f,k,c)
    other='R' if left else 'L'
    p=wind(t-1.5)
    shoulder(f,other,tween(rz(yaw-s*(8*p))@ry(-s*5*p),chest,.74*h),rz(yaw)@(-s*X)*(.13*h+.075*u))
    # brace the short side; it rotates about the root in the slipstream
    o=rest[other]
    n=mix(o,a(112,34,-31,-55,.46,.211,.114,1,11,10),p)
    n[:4]-=s*yaw
    ground(f,other,n)
    return f
def tween(A,B,x):
    if x<=0:return A
    if x>=1:return B
    M=A.T@B
    ax=a(M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1])
    return A@rot(ax,degrees(atan2(.5*length(ax),.5*(np.trace(M)-1)))*x)
def beat(t):
    f=frame()
    def up(t):return F(t,1,0,6,-.11,17,.95,20,.99,28.2,1,33,0)
    def down(t):return F(t,28.2,0,30,.36,33,1,37,.92,47,.955,48,.955,61,0)
    sp=-28*up(t)+39*down(t)
    ch=-23*up(t-.68)+49*down(t-.76)
    neck=-29*up(t-1)+44*down(t-1)
    head=-37*up(t-1.6)+52*down(t-1.45)
    # don't anticipate the slam with the drape
    body(f,rx(sp),rx(ch),rx(neck),rx(head),-6*up(t)+7*down(t),-11*up(t-1)+49*down(t-1),6*up(t),0,-Y*.181*down(t))
    for k,s in sides.items():
        lag=.65 if s==1 else 0
        load=F(t,2+lag,0,18,.985,20,1,28.2,1,31,.52,33,0)
        A=shoulder(f,k,rx(ch)@ry(-s*(35+4*s)*load),X*s*(.162*load+.023*down(t)+F(t,28.2,0,30.18,.036,33,0))+a(0,.051*down(t),(.025+.043*(s==1))*load))
        low=fold(f,k,a(s*.252,-1.591-.003*s,.107),-68 if s<0 else -58,.207,-3,-3,0,-16,.42)
        drag=a(101,13,-2,4,.355,.174,.13,1,4,0)
        c=path(t,48,low,55,drag,62,rest[k])
        ground(f,k,c)
        # Guide frames carried over the top of the arc so that twisting the
        # palms inwards never encounters a vertical up-vector singularity.
        for i,nm in enumerate(['arm','mid','fore','hand']):
            n=nm+k;b,e=bones[n][1:]
            delay=1.5*i+lag
            rise=F(t,1.2+delay,0,8+delay,.24,17+delay*.45,.92,19.8,.998,28.2,1)
            elev=[63,115,114.1,100.7][i]
            tilt=[11,5,6,8][i]
            # Start all the way from the grass with tip drag.
            axis0=axis(s*X,Z)@axis(e-b,Z).T
            upper=rx(tilt)@ry(-s*elev)@axis0
            if t<28.2:
                yaw=rest[k][i];v=S.R(n)@(e-b)
                elev0=degrees(asin(unit(v)[2]))
                az=mix(yaw,90,smooth(min(1,rise*1.45)))
                ang=mix(elev0,elev,rise)
                R=rx(tilt*rise)@rz(s*(az-90))@ry(-s*ang)@rx(rest[k][8]*(1-rise) if i==3 else 0)@axis0
            elif t<34:
                q=.27*i+.11*lag
                fall=F(t,28.2+q,0,29.55+q,.08,31.4+q,.52,32.6+q,.942,33.1+q*.55,1)
                # Splay first two joints to lose reach as the striking palms meet mud
                steer=F(fall,0,0,.37,.23,.85,.88,1,1)
                R=rx(90*fall)@tween(upper,rx(-90)@f.R(n),steer)
            else:R=f.R(n)
            if i:f.attached(n,R)
            else:f.x[n]=(f.at(n),R)
        f.attached('fingers'+k,f.R('hand'+k)@rot(unit(cross(arms[k][4]-arms[k][3],Z)),F(t,9,rest[k][-1],19,-17,28.4,-18,33.65,-12,48,-12,55,0,62,rest[k][-1])))
    return f
def cradle(t):
    drop=F(t,63,0,67.5,.132,71,.136,76,.136,89,.327,102,.45)
    f=frame(drop)
    dip=F(t,1,0,24,1,32,1,55,.04,60,.14,64,.18,69,.38,75,.37,102,.41)
    chin=F(t,6,0,29,1,44,.45,52,.24,63,1.28,69,1.34,78,1.34,103,1.42)
    g=F(t,4,0,24,1,54,1,63,1,103,1.1)
    reach=F(t,1,0,24,.183,32,.193,56,.081,65,.072,101,.047)
    body(f,rx(9*g+24*dip),rx(9*g+18*dip),rx(18*chin),rx(25*chin),4*g,22*g+24*drop,7*g,-7*g,-Y*reach+Z*drop*.263)
    for k,s in sides.items():
        d=(s==1)*1.45
        A=shoulder(f,k,rx(9*g+21*dip)@ry(s*(5*g-6*drop)),a(-s*.033*drop,.11*drop,.14*drop))
        # cup the game stone from the outside with two inward-facing thumbs
        z=.115+F(t-d*.4,32,0,41,.077,55,.251,57,.253,63,.25,67.5,.143,76,.14,99,0)
        grab=F(t-d*.25,24,0,32,1,56,1)
        back=F(t-d*.25,33,0,49,.72,57,1)
        el=F(t,23,.313,33,.315,55,.32,63,.317,68,.313,75,.313,99,.32)
        W=a(s*(.58-.148*grab-.008*back),-1.205-.076*grab+.297*back+.021*drop-.027*s,z)
        c=fold(f,k,W,-71-(11 if s<0 else 7)*back,.195+.22*(z-.115),-68-4*grab+4*back,2+18*back,5+29*grab,3+13*grab-3*back,el)
        probe=a(98,11,-6,-29,.312,.174,.113,3,4,1)
        for i,delay in enumerate([1,2,3,4,1,2,3,4,4,4]):
            c[i]=F(t,d+delay,rest[k][i],11+delay+d,probe[i],23.8+d*.2,c[i])
        ground(f,k,c)
    return f
def exposed(name,t):
    if name=='open':o=t;v=0;r=0
    elif name=='killed':o=66;v=t;r=0
    else:o=66;v=48;r=t
    def tilt(d):
        return F(o,1+d,0,19+d,.25,41+d,.89,53+d,.96,61+d,1)*(1-F(r,1+d,0,11+d,.21,27+d,.9,34+d,1))
    def cut(d):
        return F(v,17.6+d,0,20.6+d,1,24+d,.86,31.5+d,.86,37+d,.12,45+d,0)
    def lose(d):
        return F(v,31.5+d,0,46+d,1)*(1-ease(r,d,17+d))
    f=frame()
    i=tilt(0);h=tilt(1);l=tilt(2);u=cut(0);w=cut(1);q=lose(1)
    spine=ry(-22*i+5*u)@rx(34*i-6*u+6*q)
    ch=ry(-28*h+9*w)@rx(39*h-9*w+6*q)@rz(-23*h-8*w)
    neck=ry(-25*l+6*w)@rx(39*l-11*cut(2)+9*q)@rz(-19*l)
    head=ry(-23*l+7*w)@rx(46*tilt(3)-16*cut(3)+12*q)@rz(-24*l)
    body(f,spine,ch,neck,head,-9*tilt(4)+11*cut(3),42*l+8*q-13*cut(2),4*l,-9*l,a(-.057*h,-.18*h,0))
    for k,s in sides.items():
        A=shoulder(f,k,ry(-14*h+3*u)@rx(28*h)@rz(-15*h),a(s*(.13 if s<0 else .085)*h,-.05*h,0))
        dest=a(26 if s<0 else 29,-11 if s<0 else -3,-8 if s<0 else 5,-11 if s<0 else 9,.348 if s<0 else .365,.198,.112,0,3,-10)
        c=rest[k].copy()
        d=1 if k=='L' else 0
        for j,b in enumerate([1,2,3,4,1,2,3,4,4,4]):
            drag=[81,23,39,30,.35,.174,.105,0,2,-5][j]
            c[j]=F(o,3+b+d,rest[k][j],21+2*b+d*5,drag,46+b*2+d*5,dest[j])
            c[j]=F(r,4+b+d,c[j],18+1.6*b+d,drag,34+.8*b,rest[k][j])
        c[9]+=F(v,18+2*d,0,26+2*d,27,32+2*d,27,46+d,-4)*(1-ease(r,1,11))
        c[7]+=F(v,18+d,0,26+d,7,32+d,7,46+d,0)
        ground(f,k,c)
    return f
def die(t):
    g=F(t,64,0,79,.175,91,.273,100,.30)
    f=frame(g)
    def slouch(d):return F(t,1+d,0,19+d,.37,43+d,.74,65+d,.93,94+d,1)
    h=slouch(0);j=slouch(1);l=slouch(3)
    give=F(t,45,0,62,.22,78,.74,94,1)
    sp=rx(44*h)@rz(27*give)
    ch=ry(-8*give)@rx(69*j)@rz(-20*give)
    neck=rx(67*l)@ry(3*give)
    head=rx(73*l)@rz(-6*give)
    body(f,sp,ch,neck,head,-6*l,78*l,9*l,3*l,a(-.064*give,-.337*j,.185*give))
    for k,s in sides.items():
        shoulder(f,k,ry(s*(9 if s>0 else -5)*give)@rx(47*j)@rz(-6*give),a(s*.126*j,-.099*j,.073*give))
        dest=a(32 if s<0 else 24,-9,-14,-9,.31,.201,.114,2,-21,-8)
        c=rest[k].copy()
        for i,d in enumerate([2,3,4,5,2,3,4,5,5,5]):
            c[i]=mix(c[i],dest[i],F(t,d+(s>0)*3,0,23+d,.32,46+d,.81,70+d,.965,92+d,1))
        ground(f,k,c)
    return f
def drive(n,t):
    if n in ('notice','hurt'):return glance(t,n=='hurt')
    if n.startswith('mows'):return mow(t,'R' if n=='mows' else 'L')
    if n=='beats':return beat(t)
    if n=='settles':return cradle(t)
    if n=='die':return die(t)
    return exposed(n,t)
@lru_cache(None)
def feelers():
    m=build()
    out={}
    for n in ['grassA','grassB','grassC']:
        vs=[i for i,w in enumerate(m.w) if w.get(n,0)>.04 and m.p[i][2]<1.03]
        W=np.array([[m.w[i].get(j,0.) for j in bones] for i in vs])
        off=np.array(m.p)[vs,None]-np.array([q[1] for q in bones.values()])[None]
        out[n]=W,off
    return out
def drape(f):
    # Hinge the long locks out across the grass at contact instead of letting the
    # tips vanish into the floor. The shoulder side is partially pinned to chest.
    for n,(wt,off) in feelers().items():
        j=list(bones).index(n)
        q=wt[:,j]
        z=np.array([f.at(k)[2] for k in bones])
        r=np.array([f.R(k)[2] for k in bones])
        v=(wt*(z[None]+(r[None]*off).sum(2))).sum(1)
        D=off[:,j]
        pos,Q=f.x[n]
        rear=n=='grassC'
        if v.min()>=.001:continue
        def gap(b):
            R=Q@(rot(a(-.55,.85,0),b) if n=='grassA' else rx(b if rear else -b))
            d=((.001-v)/q-D@(R[2]-Q[2])).max()
            return d,R
        lo=0;hi=67.
        for it in range(14):
            c=(lo+hi)/2
            if gap(c)[0]>0:lo=c
            else:hi=c
        dz,r1=gap(hi)
        f.x[n]=(pos+Z*max(0,dz),r1)
    return f
def motion(n,t):
    f=drape(drive(n,t))
    # The largest stone is shared between clavicle and rib cage. Seat it on the
    # forward lip of the shoulder as the arm passes overhead.
    def load(k,v):
        n='shoulder'+k
        f.x[n]=(f.at(n)+v,f.R(n))
    if n=='beats':
        u=F(t,3,0,10,.38,17,.98,20,1,28.2,1,31,.66,34,0)
        load('L',a(-.05,-.215,.158)*u+a(0,.05,.055)*F(t,30,0,35,1,48,1,54,0))
    if n in ('open','killed','rise','die'):
        w=ease(t,9,47) if n=='open' else (1-ease(t,3,26) if n=='rise' else ease(t,1,66) if n=='die' else 1)
        load('L',a(-.06,.085,.118)*w)
    if n=='mows2':
        v=F(t,5,0,26,1,38,1,48,.88,57,1,72,1,90,0)
        load('L',a(0,0,.105)*v)
    return f
