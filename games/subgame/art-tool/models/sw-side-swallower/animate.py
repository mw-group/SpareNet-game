"""Swallower. All times in 30 Hz frames, distances in metres in Blender coordinates."""
from rig import *
import moves
from math import atan2
from mathutils import Matrix
clips={'walk-left':60,'walk-right':60,'gulp-carry':27,'gulp-set':27,'walk':66}
speed={'walk-left':.8*X,'walk-right':-.8*X,'gulp-carry':-3.4*Y,'gulp-set':O,'walk':-1.2*Y}
idle=moves.idle(0)

def curve(t,keys,period=None):
    # Shape-preserving Hermite. Corners may use separate in/out velocities.
    if period:
        t%=period
        keys=[(keys[-1][0]-period,*keys[-1][1:])]+keys+[(keys[0][0]+period,*keys[0][1:]),(keys[1][0]+period,*keys[1][1:])]
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    i=next(i for i in range(len(keys)-1) if keys[i+1][0]>=t)
    def slope(i,out):
        k=keys[i]
        if len(k)>2:return k[-1] if out else k[2]
        if i==0 or i==len(keys)-1:return 0.
        a=(k[1]-keys[i-1][1])/(k[0]-keys[i-1][0])
        b=(keys[i+1][1]-k[1])/(keys[i+1][0]-k[0])
        return 2*a*b/(a+b) if a*b>0 else 0.
    a,b=keys[i:i+2];d=b[0]-a[0];u=(t-a[0])/d
    return lerp(a[1],b[1],u*u*(3-2*u))+d*u*(1-u)*((1-u)*slope(i,True)-u*slope(i+1,False))
def blendrot(A,B,x):
    q=Matrix(A).to_quaternion().slerp(Matrix(B).to_quaternion(),sat(x))
    w,i,j,k=unit(np.array(q))
    return rot(v(i,j,k),np.degrees(2*atan2(np.linalg.norm([i,j,k]),w)))
def cadence(name,k):
    # touchdown, lift, cycle start offset, period
    if name.startswith('walk-'):
        return (0 if sides[k]*speed[name][0]>0 else 30,30,45,60)
    if name=='walk':return (0 if k=='L' else 33,33,16,66)
    return (0,14,7,27) if k=='L' else (14,13,7,27)

def sole(name,t,k):
    s=sides[k]
    hit,stance,offset,N=cadence(name,k)
    a=(t+offset-hit)%N;duration=N-stance
    q=sat((a-stance)/duration)
    side=name.startswith('walk-')
    carry=name=='gulp-carry'
    base=pivot('foot'+k)+s*(.07 if side else .0)*X
    # Same derivative at both contacts. A moment of double support at touchdown.
    target=base-speed[name]*((a-stance*.5-N*q*q*(3-2*q))/30)
    if not q or q==1:return target,I,True
    h=curve(q,[(0,0),(.14,.12),(.43,1),(.67,.85),(.91,.23),(1,0,-.9)])
    if side:
        leading=s*speed[name][0]>0
        target+=h*(((.254 if leading else .186)-.024*s)*Z+(-.092 if leading else .073)*Y)
        a=sin(pi*q)**2
        R=roll(s*a*(-5.8 if leading else 4.7))@pitch(a*(3-4*cos(pi*q)))@yaw(s*5*a)
    else:
        target+=h*(((.202 if carry else .199)-.009*s)*Z+s*(.0 if carry else .084)*X)
        a=sin(pi*q)**2
        R=pitch(-sin(2*pi*q)*sin(pi*q)*(11 if carry else 7))@roll(3*s*a)@yaw(4*s*a)
    return target,R,False

def breath_arm(f,k,angle,fan,bend,raiseby,forward,tilt,twist,grip,flap):
    s=sides[k]
    moves.reach(f,k,roll(-s*fan)@pitch(angle),bend,
        pitch(tilt)@roll(s*twist),lift=raiseby,forward=forward,
        flap=pitch(flap)@roll(s*flap*.45),curl=(2+.58*grip,grip,.72*grip))

def sidestep(name,t):
    sign=1 if name=='walk-left' else -1
    u=(t+45)%60
    def swing(lag):
        return curve(u-lag,[(0,.37),(10,1),(19,.71),(30,-.18),(42,-1),(51,-.77)],60)
    def drop(lag):
        return curve(u-lag,[(0,.79,.112),(3,1),(10,.46),(18,.08),(24,.16),(30,.63,.105),(34,.83),(42,.18),(48,0),(54,.22)],60)
    drag=sign*swing(0)
    sink=drop(0)
    hip=roll(2.85*drag)@pitch(-1.8-3.5*sink)
    rib=roll(-sign*6.85*swing(4))@pitch(4.8*drop(3)-1)
    f=Pose().body(v(.225*drag+.012,.033*drop(2)-.01,-.052-.146*sink-.037*curve(u,[(0,.78),(5,1),(11,0),(52,0)],60)-(.009 if sign>0 else 0)),
        hip,roll(-1.9*sign*swing(2))@pitch(1.7*drop(2)),rib,
        roll(-1.5*sign*swing(6))@pitch(2.2+2.3*drop(5)),
        neck=roll(-2.9*sign*swing(5))@pitch(2.3*drop(4)),
        jaw=.5+2.1*drop(6),bib=pitch(-2.2+2.4*drop(6))@roll(3*sign*swing(7)))
    f.gut(hip.T@roll(sign*6.5*swing(5))@yaw(sign*5.5*swing(5))@pitch(-5.4-3.5*drop(3)),
          roll(sign*7.5*swing(8))@pitch(2.9*drop(6)-.9),roll(sign*8*swing(11))@pitch(2*drop(9)),
          (1-.018*drop(4),1+.028*drop(7),1+.017*drop(10)),
          tails=(roll(6*sign*swing(6)),roll(9*sign*swing(9))))
    for k,s in sides.items():
        lead=(s==sign)
        ankle,orient,_=sole(name,t,k)
        f.leg(k,ankle,orient,v(s*(.25+.14*s*drag-.275*curve(u,[(0,0),(18,0),(31,1),(37,.84),(51,0)],60)),-1,0))
        # The key ring weighs down his own left. The right palm floats out.
        extra=curve(u-5,[(0,.6),(9,.08),(18,0),(36,.6),(48,1),(55,.88)],60) if lead else curve(u-4,[(0,.98),(5,1),(22,.32),(36,0),(47,.18)],60)
        fan=5.4+extra*(10 if s>0 else 17)+4.7*s*sign*swing(7)
        breath_arm(f,k,-4+s*sign*6*swing(6)-3*extra,fan,
            .024+.036*extra,2+7.9*extra-1.9*s,1.8*extra-2*s*sign*swing(3),
            4*drop(8)-1,2+5*extra+4.2*s*sign*swing(9),4+6*drop(9)+2*s,-4+6*drop(8))
    return f

def pronate(f,k,amount):
    # Turn the radius under the palm without changing either IK end point.
    n='fore'+k;ax=unit(axis(n))
    q=Matrix(f.r[n].T@f.r['hand'+k]).to_quaternion()
    a=2*atan2(np.array(q[1:])@ax,q.w)
    f.r[n]=f.r[n]@rot(ax,amount*np.degrees(a))
    n='arm'+k
    r=rot(axis(n),-sides[k]*amount*(30 if k=="L" else 25))
    f.r['flap'+k]=f.r[n]@r@f.r[n].T@f.r['flap'+k]
    f.r[n]=f.r[n]@r

def cradle(f,t,rollangle,heave):
    for k,s in sides.items():
        w=v(.704*s+.056*rollangle,-2.03+.023*s*rollangle,2.57+.084*heave-.032*s*rollangle)
        R=roll(3.1*rollangle)@yaw(-s*21)@pitch(-95+2.5*heave)
        f.arm(k,w,v(1.2*s,.81,.06),R,7+2*s*rollangle,15,roll(s*5),(4,9,6))
        pronate(f,k,.49)

def stride(name,t):
    carry=name=='gulp-carry'
    N=clips[name];u=(t+cadence(name,'L')[2])%N
    def phase(lag):
        a=(u-lag)%N
        return a/(14 if carry else 33) if a<(14 if carry else 33) else 1+(a-(14 if carry else 33))/(13 if carry else 33)
    def wave(lag):return sin(pi*phase(lag))
    def twist(lag):return cos(pi*phase(lag))
    def down(lag):
        return curve(phase(lag),[(0,.79,2.2),(.118,1),(.31,.57),(.58,0),(.78,.19)],1)
    shift=wave(0)
    fall=down(0)
    d=.135 if carry else .149
    z=-.088-.107*fall if carry else -.063-.107*fall
    hip=yaw(-(17.8 if carry else 16.5)*twist(.2))@roll((3.9 if carry else 3.2)*shift)@pitch(-3.9 if carry else -1.3)
    chest=yaw((5.1 if carry else 8)*twist(2.3))@roll(-(4.8 if carry else 4.5)*wave(3))@pitch((14 if carry else 0)+4.2*down(2.2)-1.2)
    spine=yaw(-5*twist(1.3))@roll(-1.4*wave(1))@pitch((4.8 if carry else .1)+1.63*down(1.3))
    head=yaw(1.87*twist(3.7))@roll(-1.3*wave(4))@pitch((13.5 if carry else 1.5)+2.8*down(4))
    f=Pose().body(v(d*shift,.025*wave(2)**2-.012,z),hip,spine,chest,head,
        neck=yaw(2.9*twist(3))@roll(-2.3*wave(3.4))@pitch((17.5 if carry else 2)+1.6*down(3)),
        jaw=.7+down(5)*(3.1 if carry else 1.4),bib=pitch((-9 if carry else -2)+2*down(5))@roll(2.4*wave(5)))
    f.gut(hip.T@yaw((6 if carry else 4.9)*wave(2.7))@roll((4.8 if carry else 5.7)*wave(3.7))@pitch((-9 if carry else -5.3)-3.8*down(3)),
        roll(5.3*wave(6))@pitch(3.4*down(5)-1.1),roll(6*wave(8.7))@pitch(2*down(8)-.5),
        (1-.012*down(3),1+.021*down(6),1+.022*down(9)),
        tails=(roll(6*wave(4)),roll(10*wave(7))))
    for k,s in sides.items():
        ankle,R,_=sole(name,t,k)
        f.leg(k,ankle,R,v(s*(.52 if carry else .56),-1,0))
        if not carry:
            breath_arm(f,k,9.7*s*twist(4)-4,9+2.7*wave(2)*twist(2)+s*1.1,
                .035+.012*down(5),3.3+2.1*s*wave(2),-3*s*twist(2),
                -4.2*s*wave(5),2.3*s*twist(7),7+5*s*twist(7),-4.1*s*wave(5))
    if carry:cradle(f,t,wave(4),1-down(4))
    return f

def put(t):
    wave0=sin(pi*3/14)
    start=stride('gulp-carry',0)
    if t==0:return start
    if t==27:return idle
    def c(*keys):return curve(t,list(keys))
    def bend(lag=0):return curve(t-lag,[(0,0),(3,.23),(9,.92),(12,1),(16,.978),(21,.51),(26,0)])
    f=Pose()
    x=c((0,.135),(5,.035),(11,.003),(17,-.01),(23,.023),(27,0))
    y=c((0,.013),(2,-.053),(6,.27),(12,.883),(15,.874),(21,.35),(27,idle.pos['hips'][1]))
    z=c((0,start.pos['hips'][2]-1.69),(3,-.234),(10,-.436),(13,-.47),(17,-.445),(24,-.041),(27,idle.pos['hips'][2]-1.69))
    def torso(n,R,lag):
        return blendrot(blendrot(start.r[n],idle.r[n],ramp(0,7,t)),R,bend(lag))
    hip=torso('hips',pitch(-14.5),0)
    f.body(v(x,y,z),hip,torso('spine',roll(2)@pitch(20),.7),torso('chest',yaw(-5)@roll(-6)@pitch(33),1.2),
        torso('head',roll(-5)@pitch(39),1.9),neck=torso('neck',roll(-8)@pitch(40),1.5),jaw=c((0,2),(6,4),(14,.5),(23,1.7),(27,.88)))
    f.follow('apron',torso('apron',yaw(-5)@roll(-7)@pitch(-10),1.4))
    rr=[];ss=[]
    for j in range(3):
        n='belly'+str(j+1);p=bones[n][0]
        def local(a):return a.r[p].T@a.r[n] if j else a.r[n]
        r=blendrot(local(start),local(idle),ramp(0,9,t))
        rr.append(blendrot(r,pitch([-15,-1,4][j]),bend(j*.67)))
        sc=lerp(start.scale[n]/start.scale[p],idle.scale[n]/idle.scale[p],ramp(0,8,t))
        ss.append(lerp(sc,[.798,.824,.97][j],bend(j*.5)))
    f.gut(hip.T@rr[0],*rr[1:],scales=ss)
    for k,s in sides.items():
        ankle,R,_=sole('gulp-carry',0,k)
        f.leg(k,lerp(ankle,pivot('foot'+k),ramp(0,3,t)),blendrot(R,I,ramp(0,3,t)),v(s*c((0,.52),(10,.57),(15,.57),(27,.14)),-1,0))
        w=start.pos['hand'+k];end=idle.pos['hand'+k]
        # The centre between the distal knuckles is the release guide.
        release=yaw(s*9)@pitch(1)@roll(s*33)
        goal=v(s*.508,-1.20,.20)-release@(axis('hand'+k)+roll(s*(9-21*ramp(10.6,15.7,12)))@axis('fingers1'+k))
        wx=c((0,w[0]*s),(4,.759),(8,.875),(12,s*goal[0]),(16,1.19),(20,1.881),(23,2.11),(27,end[0]*s))
        wy=c((0,w[1]),(3,-2.16),(6,-1.994),(9,-1.61),(12,goal[1]),(16,-1.455),(19,-1.648),(21,-1.35),(24,-.68),(27,end[1]))
        wz=c((0,w[2]),(3,2.38),(6,1.72),(10,.964),(12,goal[2]),(14,.979),(17,1.01),(21,1.36),(24,1.55),(27,end[2]))
        palm=blendrot(start.r['hand'+k],release,ramp(1,12,t))
        palm=blendrot(palm,pitch(-18)@roll(-s*9),ramp(12,19,t))
        palm=blendrot(palm,idle.r['hand'+k],ramp(18,27,t))
        pole=lerp(v(s*1.2,.81,.06),v(s*1.28,.14 if s==1 else -.03,.08),ramp(0,9,t))
        ray=unit(end-idle.pos['arm'+k])
        last=idle.pos['fore'+k]-idle.pos['arm'+k]
        pole=lerp(pole,unit(last-ray*(last@ray)),ramp(17,26,t))
        lift=(1 if s==1 else 7)*bend()+c((0,7+2*s*wave0),(9,4),(14,4),(21,5),(27,0))
        reach=2*bend()+c((0,15),(9,32),(15,31),(21,16),(27,0))
        target=v(s*wx,wy,wz)
        f.follow('shoulder'+k,f.r['chest']@yaw(-s*reach)@roll(-s*lift))
        f.follow('arm'+k)
        org=f.pos['arm'+k]
        r=np.linalg.norm(target-org)
        # Time the elbows separately. Ease away from full extension as the
        # palms spread, so neither pole snaps across the wrist trajectory.
        span=c((0,1.804 if s>0 else 1.672),(3,1.865 if s>0 else 1.806),
               (6,2.021 if s>0 else 2.034),(9.6,2.096 if s>0 else 2.086),
               (12,2.0898 if s>0 else 2.0511),(14.2,2.036 if s>0 else 2.009),
               (17,2.061 if s>0 else 2.056),(20,2.068),(24,2.098),
               (27,np.linalg.norm(end-idle.pos['arm'+k])))
        target=org+unit(target-org)*lerp(r,span,ramp(2,6,t)*ramp(0,1,abs(t-12)))
        openhand=v(-8,-12,-6)
        grip=lerp(lerp(v(4,9,6),openhand,ramp(10.6,15.7,t)),v(5,8,6),ramp(17,25,t))
        f.arm(k,target,pole,palm,lift,reach,flap=roll(s*5*(1-ramp(0,11,t))),curl=grip)
        pronate(f,k,.49*(1-ramp(17,26,t)))
        if t>22:
            for n in ['thumb','fingers1','fingers2']:
                j=n+k;par=bones[j][0]
                f.follow(j,f.r[par]@blendrot(f.r[par].T@f.r[j],idle.r[par].T@idle.r[j],ramp(22,27,t)))
    return f

def sample(name,t):
    if name=='gulp-set':return put(t)
    if name.startswith('walk-'):return sidestep(name,t)
    return stride(name,t)


def bake_frames():
    frames={name:[sample(name,i) for i in range(N+1)] for name,N in clips.items()}
    # The join bisects a single constant-speed segment in each local channel.
    for name,F in frames.items():
        if name=='gulp-set':continue
        mid=Pose()
        a,b=F[-2],F[1]
        for n,(p,*_) in list(bones.items())[1:]:
            R=blendrot(a.r[p].T@a.r[n],b.r[p].T@b.r[n],.5)
            mid.follow(n,mid.r[p]@R,(a.scale[n]/a.scale[p]+b.scale[n]/b.scale[p])*.5)
            if n=='hips':mid.pos[n]=(a.pos[n]+b.pos[n])*.5
        F[0]=F[-1]=mid
    frames['gulp-set'][0]=frames['gulp-carry'][0]
    return frames
