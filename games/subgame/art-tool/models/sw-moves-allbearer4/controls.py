"""Articulated turn controls, metres / degrees / frames. Uses the supplied Pose rig."""
from binary import GLB,source,older
from motion import *
clips=('turn','turn2','low-turn')
rests=('stoops','leans','crawls')
files=(GLB(source),GLB(older))
def reference(i):
    if i<2:return pose(rests[i],0)
    p=files[1].poses(rests[i],[0])[0]
    # Remove the tiny scale errors of the float inverse bind matrices.
    for n in bones:
        u,_,vt=np.linalg.svd(p.R(n))
        p.d[n]=p.at(n),u@vt
    return p
entry=list(map(reference,range(3)))
# Liftoff and touchdown. Outside these intervals every contact is locked.
timing=[
 {'footL':(.5,14.5),'footR':(15.5,29.5)},
 {'footL':(.5,14.5),'footR':(15.5,29.5),'handL':(7.75,22.25)},
 {'handL':(0,14.75),'footR':(3,17.25),'handR':(15,29.75),'footL':(17.75,30)}]
def contact(i,n,t): 
    a,b=timing[i][n]
    return not a<t%30<b

def gait(i,n,t):
    a,b=timing[i][n]
    u=min(1,max(0,(t-a)/(b-a)))
    # Peel flat off the ground before gaining horizontal speed.
    margin=.072 if n.startswith("hand") else .09
    x=np.clip((u-margin)/(1-2*margin),0,1)
    a=.232 if n.startswith("hand") else .34
    def ramp(x):
        y=x/a
        return a*y**3*(1-.5*y)/(1-a)
    d=ramp(x) if x<a else 1-ramp(1-x) if x>1-a else (x-.5*a)/(1-a)
    h=curve(u,[(0,0),(.175,.473),(.422,.96),(.53,1),(.835,.42),(1.,0)],2)
    return 60*d-2*t,h,u

def pole(p,a,b,c):
    v=p.at(b)-p.at(a);u=unit(p.at(c)-p.at(a))
    return unit(v-u*(u@v))
def axis_rot(u,a):
    x,y,z=unit(u)
    M=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+sin(radians(a))*M+(1-cos(radians(a)))*(M@M)
def sample(which,t):
    i=which if type(which)==int else clips.index(which)
    t=float(t)%30;ref=entry[i];p=Pose()
    low=i==2
    def beat(keys,delay=0,period=15):
        return curve(t-delay,keys,period)-curve(-delay,keys,period)
    # A heavier downbeat, followed by a shorter second transfer.
    def drift(delay=0):
        return beat([(0,0),(4,-.75),(7.7,-1),(11,-.68),(15,.09),(20,.87),(22.6,.923),(26,.57)],delay,30)
    def twist(delay=0):
        return beat([(0,0),(2.6,.38),(5.95,1),(7.25,.94),(11,.25),(13.65,-.05)],delay)
    def rise(delay=0):
        return beat([(0,0),(1.6,-.13),(4.45,.48),(7.6,1),(9.65,.86),(12.65,.34)],delay)
    def sweep(delay=0):
        return beat([(0,0),(3.7,1),(6.8,.76),(9.65,.18),(11.3,-.035),(13.1,-.23)],delay)
    def bow(delay=0):
        return beat([(0,0),(4,.45),(7.3,1),(10.6,.72),(15,0),(18.2,-.56),(22.9,-1),(26.7,-.64)],delay,30)
    def sink(delay=0):
        return beat([(0,0),(3.4,.236),(7.6,.49),(13.5,1),(17.4,.96),(22,.61),(27,.26)],delay,30)
    D=drift();U=sink()
    # A contact sink, the long drive above the supporting foot, then the catch.
    # The first stance must also pass through the high idle on the way down.
    liftZ=beat([
        [(0,0),(2.5,-.045),(6.9,-.017),(9.7,-.044),(13.4,-.137),(16.2,-.18),(18.8,-.139),(23.7,.013),(26,.031),(28,.022)],
        [(0,0),(1.9,-.032),(5.1,.014),(7.65,.046),(9.6,.026),(13.6,-.055),(16.4,-.102),(20.25,-.028),(23.75,.044),(26,.033)],
        [(0,0),(8,.048),(16,0),(22,.036)]
        ][i],0,30)
    # Keep the belly forward of both thighs as the rear contacts advance.
    fold=beat([(0,0),(3.4,.082),(7.8,.391),(11.3,.786),(14.1,.946),(17.65,1),(20.5,.942),(23,.63),(26.5,.195)],0,30) if low else 0.
    hipYaw=3.1*twist(.1)-1.6*bow()+2.1*fold if low else 6.8*twist(.2)+1.9*bow() 
    hip=rz(hipYaw)@ry(-2.9*D)@ref.R('hips')@rx(1.65*D-6.5*fold)
    H=ref.at('hips')+v([.203,.177,-.076][i]*D+[.04,-.045,0][i]*U,[.133,.157,0][i]*U-.665*fold,liftZ)
    moves={n:gait(i,n,t) for n in timing[i]}
    if low:
        # The two planted shins are rigid. Intersect the two spheres described
        # by thigh length to find the point on their circle nearest the pelvis.
        piv=[]
        for k,s in sides.items():
            ang,lift,u=moves['foot'+k]
            R=rz(ang)
            foot=R@ref.at('foot'+k)+.074*lift*Z
            knee=R@ref.at('shin'+k)+.074*lift*Z
            p.d['foot'+k]=foot,R@ref.R('foot'+k)
            p.d['shin'+k]=knee,R@ref.R('shin'+k)
            piv.append(knee-hip@(.391*s*X))
        ax=unit(piv[0]-piv[1]);ctr=(piv[0]+piv[1])/2
        d=H-ctr
        r2=length('legL')**2-np.linalg.norm(piv[0]-ctr)**2
        H=ctr+sqrt(max(0,r2))*unit(d-ax*(ax@d))
    chestYaw=[3.72,3.65,3.77][i]*sweep(.87)+[.82,.86,.65][i]*bow(1.5)
    bank=[4.7,5.2,3.8][i]*drift(2.1)
    pitch=-[2.15,2.9,1.3][i]*rise(1.9)+[3.1,2,.25][i]*sink(1.5)
    spine=rz(.42*hipYaw+.58*chestYaw)@ry(.53*bank)@ref.R('spine')@rx(pitch*.73+9.75*fold)
    chest=rz(chestYaw)@ry(bank)@ref.R('chest')@rx(pitch)
    face=rz([6.35,6.45,5.9][i]*sweep(-.96)+2.1*bow(-.96))@ry(bank*.55)@ref.R('head')@rx(-2.65*rise(1.2)+1.3*sink(3))
    p.trunk(H,hip,spine,chest,face)
    p.attach('neck',rz(.31*(6*sweep(-.96)-chestYaw))@chest)
    p.attach('head',face)
    p.attach('jaw',face@ref.R('head').T@ref.R('jaw')@rx(1.8*rise(3.4)))
    for n,s in [('coatF',-1),('coatB',1)]:
        p.attach(n,rz(4*twist(2.6))@ry(2*drift(3.2))@ref.R(n)@rx(s*(3.3*rise(3.3)+3*sink(2))))
    for k,s in sides.items():
        n,l,f=[b+k for b in ('leg','shin','foot')]
        a=p.attach(n)
        ang,lift,u=moves[f]
        if low:
            p.d[n]=(a,swing(restD(n),p.at(l)-a))
            p.err[f]=abs(length(n)-np.linalg.norm(p.at(l)-a))
        else:
            R=rz(ang)
            target=R@ref.at(f)+.0755*lift*Z+rz(ang)@X*(s*.063*lift**2)
            aim=rz(ang*.55+hipYaw*.45)@v(s*[.48,.68][i],-1,0)
            p.leg(k,target,R@ref.R(f),aim,contact(i,f,t))
        p.contact[f]=contact(i,f,t)
        n,l,f=[b+k for b in ('arm','fore','hand')]
        down=f in moves
        sh='shoulder'+k
        # Scapula opens to send the bracing hand around the outside.
        a0,h0,u0=moves.get(f,(0,0,0))
        reach=(a0*1.13+(10 if s>0 else .2)*s*fold if low else a0*.48)
        shR=rz(.82*chestYaw+reach)@ry(bank*.7-s*(2.1*rise(2.6)+6*h0-(3 if s>0 else -1)*fold))@ref.R(sh)
        p.attach(sh,shR);a=p.attach(n)
        if down:
            R=rz(a0)
            target=R@ref.at(f)+Z*([0,.199,.191][i]*h0)
            target-=unit(target*v(1,1,0))*.062*h0**2
            if low and s<0:
                # Rock by about half a degree over the planted middle
                # fingertip. The wrist pad compresses as this shoulder loads.
                toe=rz(12*s)
                rock=toe@rx(.525*fold)@toe.T
                pivot=toe@v(0,-.934,-.18)
                target+=R@(pivot-rock@pivot)
                R=R@rock
            R=R@rx(3.3*h0)
            swingPlane=rz(a0*.66+chestYaw*.34)
            free=.55*h0
        else:
            handYaw=4.4*sweep(4.3)+1.3*bow(4.3)
            # The hanging fingers part from the knees as the chest sinks.
            flare=beat([(0,0),(5,.49),(10,.90),(15,.98),(21,.9),(25,.61)],3.,30)
            R=rz(handYaw)@ry(2.8*drift(4.6)-s*[8.2,12,0][i]*flare)@rx(4.8*rise(4.3)-2.2*U)
            target=(ref.at(f)+v(.113*drift(4)+s*(.09*rise(4)+.174*sink(2)+[.026,.108,0][i]*flare),.043*U+s*(.092*sweep(4)+.128*bow(4)),.074*rise(4)+.023*s*drift(4.6)+.05*U))
            swingPlane=rz(.61*chestYaw+.39*handYaw)
            free=3.8*rise(5.4)-2*drift(5.4)
        orig=ref.at(f)-ref.at(n)
        goal=target-a
        aim=swing(swingPlane@orig,goal)@swingPlane@pole(ref,n,l,f)
        if low:aim=axis_rot(goal,a0*.74)@aim
        c,b=ik(a,target,aim,length(n),length(l))
        for name,beg,end in [(n,a,c),(l,c,b)]:
            base=ref.R(name)
            p.d[name]=beg,swing(swingPlane@base@restD(name),end-beg)@swingPlane@base
        if low:
            p.d[l]=c,axis_rot(b-c,(-1.40 if s>0 else -1.52)*a0)@p.R(l)
        p.d[f]=b,R@ref.R(f)
        for name,amt in [('fingers',1),('fingers2',1.83),('thumb',-.67)]:
            name+=k
            p.attach(name,R@ref.R(name)@ry(s*amt*(free+2.35*h0)))
        p.err[f]=np.linalg.norm(b-target)
        p.contact[f]=down and contact(i,f,t)
    def delay(tau):
        yaw=[3.72,3.65,3.77][i]*sweep(.87+tau)+[.82,.86,.65][i]*bow(1.5+tau)
        roll=[2.5,2.5,2.38][i]*drift(2.1+tau)
        tilt=-[1.6,2.1,.91][i]*rise(1.9+tau)+[1.85,1.3,.2][i]*sink(1.5+tau)
        return yaw,roll,tilt
    yaw,roll,tilt=delay(3.6)
    r=rz(yaw)@ry(roll)@ref.R('hill')@rx(tilt)
    heel=p.at('chest')+chest@ref.R('chest').T@(ref.at('hill')-ref.at('chest'))
    heel+=Z*(.100*fold)
    p.d["hill"]=heel,r
    for n,j in [('hillC',0),('hillB',.49),('hillA',1)]:
        delta=ry(.73*j*drift(7))@rz(.82*j*sweep(7.5))@rx(.68*j*rise(6.7))
        p.attach(n,r@delta@ref.R('hill').T@ref.R(n))
    return p
