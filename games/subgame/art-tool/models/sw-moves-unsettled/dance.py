"""Direction in Blender metres and 30 Hz frames. Uses the original two-link rig."""
from motion import *
from functools import lru_cache
M=model()
def ramp(t,a,b):return ease((t-a)/(b-a))
def curve(t,*keys):
    if t<=keys[0][0]:return np.array(keys[0][1])
    if t>=keys[-1][0]:return np.array(keys[-1][1])
    return spline(t,keys)
def spline(t,keys):
    a=np.array([k[0] for k in keys]);i=np.searchsorted(a,t)-1
    h=a[i+1]-a[i];u=(t-a[i])/h
    p=np.array([k[1] for k in keys],float)
    def slope(j):
        if j==0 or j==len(p)-1:return 0.
        l=(p[j]-p[j-1])/(a[j]-a[j-1]);r=(p[j+1]-p[j])/(a[j+1]-a[j])
        return np.where(l*r<=0,0.,2*l*r/np.where(abs(l+r)<1.e-9,1.,l+r))
    return blend(p[i],p[i+1],ease(u))+u*(1-u)*h*((1-u)*slope(i)-u*slope(i+1))
def copy(f):
    q=PoseRest();q.p=f.p.copy();q.r=f.r.copy();return q
def update(f):
    for n in list(bones)[2:]:f.p[n]=f.joint(n)
    return f
def footZ(k,R):
    ix=feet[k]
    return -((M.p[ix]-bones['foot'+k][1])@R.T)[:,2].min()
feet={k:np.array([i for i,w in enumerate(M.w) if w.get('foot'+k,0)>.9]) for k in side}
def seatedlegs(p,d=0,load=0,up=0):
    for k,s in side.items():
        R=turn(-35+10*s,12*s,22*s)
        a=v((.356-.002*s)*s,-.632+.027*s+d,footZ(k,R)+up)
        p.leg(k,a,R,v((1.1+.24*s)*s,-.23,.49))
    return p
def sitting():
    f=Pose((.012,.025,.129),[(-41,-4,-5),(-11,4,1),(16,10,5),(22,16,1),(14,19,-8)])
    seatedlegs(f)
    f.arm('L',v(.615,-.025,.133),v(.46,-.96,-.16),-Z,v(.65,.92,-.61),lift=-1)
    f.arm('R',v(-.503,-.347,.457),v(-.31,-.56,-.89),v(-.83,-.4,.35),v(-.9,.7,-.76),reach=16)
    return f
def crosspose(b=0,d=0,up=0):
    f=Pose((0,.012,.137+.012*b),[(-47+b,0,-2),(-18+2*b,-1,0),(-2+3*b,0,1),(-13+2*b,2,1),(-20+3*b,3,-3)],(2*b,-2*b))
    seatedlegs(f,d,up=up)
    for k,s in side.items():
        f.arm(k,v(s*(.716+.005*b),.115-.017*b,.655+s*.026+.024*b),v(s*.72,-.29,-.62+.04*b),v(0,-1,.07),v(.8*s,.82,-.5),reach=1+b,lift=14+3*b)
    return f
def folded(hang=0,breath=0,slide=0,empty=0):
    # cheek at the near side of the embrace, with a ledge for each forearm
    e=empty;u=hang;b=breath;w=slide
    f=Pose((-.027,-.627+.056*e,.482+.045*u-.057*e-.014*b-.049*w),
       [(6+6*u-3*e,-4,-5),(43+7*e+3*u,-5,-4),(53+8*e-3*b,-3,1),(44+9*e,2,6),(37+13*e,4,8)],(2+2*b,3*b))
    f.r['head']=rx(37+18*e)@ry(5)@rz(48-14*e)
    for k,s in side.items():
        f.leg(k,v(s*(.231+.05*u),-.205-.086*u+.026*s,.241+.122*u+.017*s-.006*e),turn(117+5*u,6*s,s*22),v(.28*s,-1,-.52))
        f.arm(k,v(s*(.252-.065*e+.078*w),-1.271+.018*e+.071*w-.044*s,.622+.17*s-.094*e-.118*w+.008*b),
            v(-s,.16+.05*e,-.085-.46*w),v(-.16*s,.96,-.05),v(s,.2,-.43),reach=26+5*e,lift=4+9*s,twist=.74)
    return f
def loaded(rest=0,b=0,finger=0):
    # Stone in chest coordinates. The two broad blades lap at different heights.
    q=rest
    f=Pose((0,0,.159+.033*q),[(-45-45*q,0,0),(-21-69*q-b*2,0,0),(2-97*q+2*b,0,0),
        (12-143*q,0,0),(19-164*q,2,0)],(2*b,-b))
    f.r['head']=f.r['head']@rz(46*q)
    if not rest:seatedlegs(f)
    else:
        for k,s in side.items():
            f.leg(k,v(s*(.158+.022*s),-.796,.104),turn(-53+8*s,0,21*s),v(.34*s,-.55,1))
    p=f.p['chest'];R=f.r['chest']
    for k,s in side.items():
        f.arm(k,p+R@v(.206*s,-.527-.061*s,.068+.115*s),R@v(-s,-.207-.049*finger*(s==1),-.132*s),R@v(-.42*s,1,-.214*s),R@v(s,.41,-.46),reach=25,lift=4+8*s,twist=.77)
    if rest:
        neutral=loaded()
        for n in bones:
            if n.startswith(('shoulder','arm','hand','fore')):
                f.r[n]=R@neutral.r['chest'].T@neutral.r[n]
        f.r['handL']=R@rz(2.8*finger)@R.T@f.r['handL']
        update(f)
    return f
def reachstone(t=0):
    f=Pose((0,.022,.16),[(-37,0,1),(15,-3,3),(41,-3,1),(33,4,1),(29,9,-2)])
    seatedlegs(f)
    for k,s in side.items():
        f.arm(k,v(s*.278,-.507,.221+.047*s),v(-s*.48,-1,.03+.04*s),v(-s,.32,.27),v(s,.04,-.5),reach=26,lift=1)
    return f
def thrown(back=0,stroke=0,dead=0):
    c=back;h=stroke;e=dead
    f=Pose((-.025*c,.025+.028*c,.154),[(-73-2*c,2*c,0),(-60-3*c+2*h,-4*c,1),(-58-4*c-5*h,-2+3*c,-3),
       (-83-6*c-4*e,1,-6-2*c),(-103-5*c-4*h-4*e,-4,-9-9*c-6*e)],(4*h,-4*h))
    seatedlegs(f)
    for k,s in side.items():
        f.arm(k,v(s*(.35+.023*s)-.025*c,.255-.016*s,.074+.006*s),v(s*.31,-1,.02),-Z,v(s*.25,.18,-1),reach=-19+6*c+4*h,lift=-7)
    return f
def blade(touch=1):
    f=thrown(.5,.8)
    f.arm('R',v(-.175,.242,.52),v(1,-.37,.08),v(.08,-.32,-1),v(-.8,.1,-1),reach=22,lift=5,twist=.7)
    return f
def keyposes():
    return dict(sit=sitting(),cross=crosspose(),closing=folded(),empty=folded(empty=1),heavy=folded(1),letgo=folded(.25,0,.94,.56),feel=reachstone(),loaded=loaded(),sleep=loaded(1),open=thrown(),killed=blade())
# Cubic arcs on SO(3). Tangents are zero at reversals and break at holds.
def logR(r):
    u=v(r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1])
    w=np.linalg.norm(u)
    if w<1e-8:return O
    return u*(math.degrees(math.atan2(w,np.trace(r)-1))/w)
def expR(a):
    d=np.linalg.norm(a)
    return rot(a,d) if d>1.e-9 else I
def tangent(l,r):
    dot=l@r
    if dot<=0:return O
    return (l+r)*(2*dot/((l+r)@(l+r)))
def relative(n):
    if n.startswith(('fore','hand','shin','foot','flake')):return bones[n][0]
    if n.startswith(('shoulder','arm')):return 'chest'
    return 'root'
def arc(t,keys,delay=None):
    f=PoseRest()
    f.p['hips']=curve(t,*[(a,p.p['hips']) for a,p in keys])
    for n in list(bones)[1:]:
        base=relative(n)
        def at(i):
            a,p=keys[i]
            return a+(delay(i,n) if delay else 0.),p.r[base].T@p.r[n]
        i=0
        while i<len(keys)-2 and t>=at(i+1)[0]:i+=1
        a,A=at(i);b,B=at(i+1)
        if t<=a:R=A
        elif t>=b:R=B
        else:
            h=b-a;u=(t-a)/h
            d=logR(A.T@B)
            x=y=O
            if i>0:
                c,C=at(i-1);x=tangent(logR(C.T@A)/(a-c),d/h)
            if i+2<len(keys):
                c,C=at(i+2);y=tangent(d/h,logR(B.T@C)/(c-b))
            R=A@expR(d*ease(u)+u*(1-u)*h*((1-u)*x-u*y))
        f.r[n]=f.r[base]@R
    return update(f)
def lag(n):
    return {'hips':0,'spine':1,'chest':2,'neck':3,'head':4,'shoulder':3,'arm':4,'fore':5,'hand':6,
            'leg':1,'shin':2,'foot':3,'flake':6}[n.rstrip('LRAB')]
def offset(f,height):
    f.p['hips']=f.p['hips'].copy()
    f.p['hips'][2]=height
    return update(f)
def clear(f,height=0):
    return f.transform(offset=Z*max(0,height-f.skin(M)[:,2].min()))
R0=ry(-90)@rz(180)
LIE=lies(0,M)
LOCAL=copy(LIE).transform(R0.T)
SIT=sitting()
CROSS=crosspose()
EMPTY=folded(empty=1)
LOAD=loaded()
FLAT=loaded(1)
OPEN=thrown()
def notice(t):
    def listen(a):return curve(t,(2+a,0),(12+a,1),(20+a,.94),(35+.2*a,0))
    f=copy(LOCAL)
    f.r['spine']=ry(-15*listen(0))@f.r['spine']
    f.r['chest']=ry(-14*listen(1))@f.r['chest']
    f.r['neck']=rz(-10*listen(3))@ry(-7*listen(2))@f.r['neck']
    f.r['head']=rz(-21*listen(5))@rx(-9*listen(4))@ry(-6*listen(3))@f.r['head']
    f.r['shoulderR']=ry(-14*listen(1))@f.r['shoulderR']
    f.r['armR']=ry(-12*listen(1))@f.r['armR']
    f.r['foreR']=rz(-6*listen(5))@f.r['foreR']
    f.r['handR']=rz(-4*listen(6))@f.r['handR']
    for n in ['shoulderL','armL','foreL','handL']:
        f.r[n]=ry(-14*listen(1))@f.r[n]
    for n in ['flakeA','flakeB']:
        f.r[n]=f.r['chest']@rx(3*listen(5))
    return clear(update(f).transform(R0))
def getup(t):
    if t<=0:return copy(LIE)
    if t>=12:return copy(SIT)
    f=arc(t,[(0,LOCAL),(12,SIT)],lambda i,n:(1-i)*.49*lag(n))
    a=curve(t,(0,90),(6,55),(12,0));b=curve(t,(0,90),(5,32),(12,0))
    yaw=curve(t,(0,90),(6,41),(12,0))
    U=rz(yaw)@rx(-a)@rz(b)
    pos=curve(t,(0,LIE.p['hips']),(5,v(-.04,-.044,.369)),(9,v(-.018,-.01,.243)),(12,SIT.p['hips']))
    for k,s in side.items():
        swingarm(f,k,rz((33 if s>0 else -23)*curve(t,(2,0),(7.4,1),(11.8,0))))
    return clear(f.transform(U,pos-U@f.p['hips']))
def swingarm(f,k,R):
    for tag in ['arm','fore','hand']:f.r[tag+k]=R@f.r[tag+k]
    return update(f)
def swingleg(f,k,R):
    for tag in ['leg','shin','foot']:f.r[tag+k]=R@f.r[tag+k]
    return update(f)
def arcwing():
    f=Pose((-.003,-.277,.391),[(-18,-2,-2),(18,-4,0),(35,-3,2),(8,2,12),(-4,3,22)],(4,-3))
    for k,s in side.items():
        f.arm(k,v(s*.627,-.728,.754+.088*s),v(.2*s,-1,-.22),v(-s,-.5,.09),v(s,.4,-.57),reach=22,lift=13+4*s)
        f.leg(k,v(.238*s,.121+.016*s,.264),turn(111,5*s,s*24),v(.11*s,-1,-.52))
    return f
WING=arcwing()
def skim():
    f=Pose((0,0,.326),[(-24,0,0)]*5)
    for k,s in side.items():
        f.leg(k,v(s*.517,-.056,.236),turn(19,0,s*61),v(.2*s,-1,.18))
        f.arm(k,v(s*.6,0,.74),v(s,-.23,0),-Y,v(s,.47,-.36))
    return f
SKIM=skim()
def release():
    f=Pose((-.06,-.241,.37),[(-21,-9,-7),(4,1,-8),(17,-3,-14),(23,3,-13),(17,13,-16)])
    for k,s in side.items():
        f.arm(k,v(s*.602,-.571,.643+s*.094),v(.26*s,-1,-.4),v(-s,-.19,-.4),v(s,.21,-.81),reach=13,lift=2)
        f.leg(k,v(s*.294,.205+.018*s,.24),turn(94,8*s,s*21),v(.13*s,-1,-.48))
    for k,s in side.items():
        f.leg(k,v(.264*s,-.659+.076*s,.152),turn(-11,11*s,18*s),v(s*.76,-.27,.68))
    return f
RELEASE=release()
def hugs(t):
    if t<=12:return getup(t)
    if t<18.6:
        return seatedlegs(arc(t,[(12,SIT),(18.6,CROSS)],lambda i,n:(1-i)*.27*lag(n)))
    if t<=28.2:return crosspose(ramp(t,18.6,28.2),max(0,t-24)/18)
    if t<34.5:
        blow=curve(t,(28.2,28.2),(30,29.65),(31,30.38),(32,31.41),(33,32.78),(34.5,34.5))
        f=arc(blow,[(28.2,crosspose(ramp(t,18.6,28.2),4.2/18)),(31.25,WING),(34.5,folded())],
            lambda i,n:((lag(n)-2.9)*.18 if i==1 else (.12*lag(n) if i==0 else 0)))
        legs=arc(t,[(28.2,crosspose(1,4.2/18)),(31,SKIM),(33.5,WING),(34.5,folded())])
        for k,s in side.items():
            for n in ['leg','shin','foot']:f.r[n+k]=legs.r[n+k]
            swingleg(f,k,ry(-s*curve(t,(28.2,0),(29.56,16),(31,2),(32,4),(33.5,0),(34.5,0))))
            swingleg(f,k,rx(-7*curve(t,(28.2,0),(29,1),(30.9,0))))
        f.r['legL']=rot(f.r['legL']@seg('legL'),-41*curve(t,(28.2,0),(30.35,1),(31.65,.98),(34.2,0)))@f.r['legL']
        return clear(f)
    if t<=51:
        return folded(empty=curve(t,(34.5,0),(36,.86),(43,.97),(51,1)))
    if t<=57:
        f=arc(t,[(51,EMPTY),(57,RELEASE)],lambda i,n:(1-i)*.37*lag(n))
        for k,s in side.items():
            legs=arc(t,[(51,EMPTY),(52.3,WING),(54.5,SKIM),(57,RELEASE)])
            for n in ['leg','shin','foot']:f.r[n+k]=legs.r[n+k]
            swingleg(f,k,ry(-s*curve(t,(51,0),(53,2),(54.5,0),(55.84,15),(57,0))))
        f.r['legL']=rot(f.r['legL']@seg('legL'),-34*curve(t,(51,0),(54.5,1),(57,0)))@f.r['legL']
        return clear(f)
    if t>=69:return copy(LIE)
    f=arc(t,[(57,RELEASE),(69,LOCAL)],lambda i,n:(1-i)*.54*lag(n))
    a=curve(t,(57,0),(64,41),(69,90))
    b=curve(t,(57,0),(62,51),(69,90))
    U=rz(90*ramp(t,57,69))@rx(-a)@rz(b)
    pos=curve(t,(57,RELEASE.p['hips']),(61,v(-.02,-.049,.306)),(69,LIE.p['hips']))
    f.transform(U,pos-U@f.p['hips'])
    swingleg(f,'L',ry(-curve(t,(58,0),(64,26),(66,18),(69,0))))
    swingleg(f,'R',ry(-curve(t,(60,0),(65,12),(69,0))))
    return clear(f)
def held(t):
    b=curve(t,(0,0),(11,1),(25,-.26),(39,.88),(55,-.37),(72,0))
    u=curve(t,(0,0),(16,1),(45,.88),(63,.51),(72,0))
    w=curve(t,(51,0),(63,1),(69,.57),(72,0))
    return folded(u,b,w,ramp(t,57,72))
def recoil():
    p=Pose((-.01,.044,.169),[(-45,-7,-7),(-20,-9,-4),(-7,-11,-8),(8,-3,-10),(17,6,-18)],(19,-15))
    p.arm('L',v(.643,.043,.155),v(.43,-1,-.15),-Z,v(.72,.74,-.7),lift=-4)
    p.arm('R',v(-.576,-.211,.552),v(-.3,-.63,-.92),v(-.81,-.46,.34),v(-1,.36,-.82),reach=10)
    return seatedlegs(p)
def knocked():
    p=copy(SIT)
    p.r['head']=rx(34)@ry(13)@rz(-25)
    p.r['neck']=rx(29)@ry(8)@rz(-18)
    p.r['chest']=rx(12)@ry(2)@rz(-5)
    p.r['flakeA']=p.r['chest']@rx(10)
    p.r['flakeB']=p.r['chest']@ry(-7)
    return update(p)
def hurt(t):
    f=arc(t,[(0,SIT),(2.8,recoil()),(7.7,knocked()),(13.5,SIT)],lambda i,n:lag(n)*[.19,.34,.14,0][i])
    return seatedlegs(f)
def brace():
    p=Pose((-.024,.046,.178),[(-64,-6,-4),(-41,-11,-2),(-14,-14,2),(8,-11,6),(26,-5,4)])
    for k,s in side.items():
        p.arm(k,v(.588*s,.162,.261+.021*s),v(.49*s,-1,-.22),v(-s*.5,0,-1),v(.5*s,1,-1),reach=-18,lift=-4)
    return seatedlegs(p)
BRACE=brace()
def opening(t):
    f=seatedlegs(arc(t,[(0,SIT),(14,BRACE),(25,thrown(.94)),(36,thrown(.49)),(66,OPEN)],
        lambda i,n:lag(n)*[.63,.85,.94,.91,0][i]))
    return swingarm(f,'L',ry(-curve(t,(17,0),(24.7,18),(30,0))))
def offer():
    p=thrown(.32,.73)
    p.arm('R',v(-.416,.255,.343),v(.53,-.58,.39),v(.64,-.33,-1),v(-.31,.53,-1),reach=7,lift=4)
    return p
def gone():
    p=thrown(.98,0,1)
    p.arm('R',v(-.559,.28,.111),v(-.38,-1,-.12),-Z,v(-.62,.86,-1),reach=-17,lift=-8)
    return p
END=gone()
OFFER=offer()
def killed(t):
    return seatedlegs(arc(t,[(0,OPEN),(15,thrown(.08)),(18.3,thrown(.69,1)),(22.3,OFFER),(27.1,blade()),(32.3,blade()),(40,OFFER),(48,END)],
        lambda i,n:lag(n)*[.9,0,.27,.31,0,0,.43,0][i]))
def rise(t):
    return seatedlegs(arc(t,[(0,END),(14,BRACE),(28,knocked()),(33,SIT)],
        lambda i,n:lag(n)*[.98,.94,.48,0][i]))
def cup():
    f=Pose((0,.022,.154),[(-40,0,0),(1,1,-2),(25,1,-2),(29,4,-5),(32,5,-6)])
    for k,s in side.items():
        f.arm(k,v(s*.26,-.435-.089*s,.46+.055*s),v(-s*.93,-.74,-.16*s),v(-s*.62,1,-.3*s),v(s,.31,-.15),reach=27,lift=9)
    return seatedlegs(f)
def reachup():
    p=Pose((0,.02,.166),[(-40,0,0),(4,0,1),(32,5,1),(31,14,1),(23,17,-3)])
    for k,s in side.items():
        p.arm(k,v(s*.47,-.375,.662+.02*s),v(-.35*s,-1,-.35),v(-s,.04,-.37),v(s,0,-.4),reach=19,lift=4)
    return seatedlegs(p)
def lowers(t):
    pulse=curve(t,(49,0),(75,1),(82,.9),(96,0))
    f=loaded(1,pulse)
    old=f.r["chest"]
    for n,a,b in [('hips',48,68),('spine',50,73),('chest',53,78),('neck',58,79),('head',64,87)]:
        A=LOAD.r[n];B=f.r[n]
        f.r[n]=A@expR(logR(A.T@B)*ramp(t,a,b))
    f.p['hips']=blend(LOAD.p['hips'],FLAT.p['hips'],ramp(t,48,69))
    for n in list(bones)[2:]:
        if n.startswith(('shoulder','arm','hand','fore','flake')):
            f.r[n]=f.r['chest']@old.T@f.r[n]
    f.r['head']=ry(2)@rx(19-164*ramp(t,58.4,83.4))@rz(46*ramp(t,72,88))
    update(f)
    for k,s in side.items():
        a=56 if s>0 else 64
        u=ramp(t,a,a+19)
        point=blend(LOAD.p['foot'+k],FLAT.p['foot'+k],u)+v(.039*s,-.028,.086)*4*u*(1-u)
        R=LOAD.r['foot'+k];A=FLAT.r['foot'+k]
        f.leg(k,point,R@expR(logR(R.T@A)*ramp(t,a+2,a+22)),blend(v((1.1+.24*s)*s,-.23,.49),v(.34*s,-.55,1),u))
    return update(f)
FEEL=reachstone()
CUP=cup()
REACH=reachup()
def settles(t):
    if t<=48:
        p=seatedlegs(arc(t,[(0,SIT),(11,REACH),(21,FEEL),(25,FEEL),(35,CUP),(48,LOAD)],
                             lambda i,n:lag(n)*[.73,.41,0,0,.31,0][i]))
        return swingarm(p,'L',rx(-curve(t,(35,0),(43,7),(48,0))))
    return lowers(t)
def sleep(t):
    return loaded(1,curve(t,(2,0),(69,1),(80,.98),(170,0)),curve(t,(64,0),(88,1),(137,0)))
def sidepose(a=0):
    p=Pose((0,0,.9),[(-11,-4,2),(1,1,-3),(12,2,3),(17,-7-14*a,-6),(13-2*a,-17-14*a,-8-14*a)])
    for k,s in side.items():
        p.leg(k,v(s*(.125+.033*s),-.111*s,.184+.044*s),turn(41+7*s,4*s,6*s),v(.112*s,-1,0))
    p.arm('L',v(.102,-.437-.034*a,1.219),v(-.13,-.27,-.85),v(-1,-.32,.41),v(.34,.07,-1),reach=23)
    p.arm('R',v(-.185,-.389+.021*a,1.433),v(.064,.087,.98),X,v(-.083,-.12,-1),reach=23,lift=-3)
    return p
DOWN=sidepose()
CHEEK=sidepose(1)
DOWN_H=-min((DOWN.skin(M)-DOWN.p['hips'])[:,0])
def dying(t):
    if t<43:
        f=arc(t,[(0,SIT),(43,DOWN)],lambda i,n:(1-i)*lag(n)*1.1)
        u=curve(t,(0,0),(15,.23),(37,.964),(43,1))
        U=ry(-90*u)
        pos=blend(SIT.p['hips'],v(.023,0,.188),u)+v(-.081,0,.062)*(4*u*(1-u))
        f.transform(U,pos-U@f.p['hips'])
        lift=curve(t,(0,0),(13,22),(22,34),(29,20),(38,0))
        f.r['hips']=rot(v(-1,.053*lift-.65,0),lift)@f.r['hips']
        for k,s in side.items():
            a=curve(t,(0,0),(13,21-3*s),(22,37+6*s),(29,21+3*s),(38,0))
            d=f.p['foot'+k]-f.p['leg'+k]
            swingleg(f,k,rot(np.cross(d,Z),a))
        swingleg(f,'R',rz(-curve(t,(10,0),(20,31),(26.7,53),(30,44),(41,0))))
        swingarm(f,'L',rx(-curve(t,(8,0),(23,26),(34,0))))
        return offset(f,curve(t,(0,.129),(16,.195),(34,.269),(43,DOWN_H)))
    f=arc(t,[(43,DOWN),(64,CHEEK),(78,CHEEK)],lambda i,n:lag(n)*[.26,.6,0][i])
    return f.transform(ry(-90),v(.923,0,0)).ground(M,.022*ramp(t,65,78))
def drifting():
    p=Pose((0,0,.9),[(-7,-5,2),(-2,0,3),(4,7,3),(4,9,-2),(-8,6,-18)])
    for k,s in side.items():
        p.leg(k,v(.16*s,-.15*s,.158+.033*s),turn(56,0,8*s),v(.23*s,-1,0))
        p.arm(k,v(.287*s,-.383,1.064-.156*s),v(.12*s,-.63,-.71),v(-s,-.66,.32),v(.5*s,.09,-1),reach=12)
    return p
DRIFT=drifting()
START_H=dying(78).p['hips'][2]
def again(t):
    if t>=90:return copy(LIE)
    f=arc(t,[(0,CHEEK),(34,DRIFT),(87,LOCAL)],lambda i,n:lag(n)*[1,.97,.48][i])
    U=rx(curve(t,(4,0),(32,-54),(62,-161),(80,-180)))@ry(-90)
    pos=curve(t,(0,v(.023,0,0)),(36,v(.103,-.08,0)),(75,v(-.019,0,0)),(90,LIE.p['hips']*v(1,1,0)))
    f.transform(U,pos-U@f.p['hips'])
    return offset(f,curve(t,(0,START_H),(30,START_H+.35),(44,.561),(58,.491),(77,.264),(90,LIE.p['hips'][2])))
actions={'notice':(notice,36),'hugs':(hugs,69),'hugs-hold':(held,72),'settles':(settles,96),'settled':(sleep,180),'again':(again,90),'hurt':(hurt,13.5),'open':(opening,66),'killed':(killed,48),'rise':(rise,33),'die':(dying,78)}
