"""Blocking and controls in rig space. Times are frames, including fractions."""
from scene import *
from moves import torso
maul=Scene('refs/sw-moves-maul.glb')
steps=Scene('refs/sw-moves-walk.glb')
start=maul.pose('maul-light1',0)
dur={n:t[-1] for n,(t,channels) in steps.clips.items()}
dur['toss']=21.6
speed={'walk':1.6*Y,'jog':4.4*Y,'run':6.6*Y,'strafeL':-2.2*X,'strafeR':2.2*X,'back':-2*Y,'guard-walk':2.2*Y}
cloth=['cape1','cape2','skirtF','skirtB']
def periodic(t,end,keys):
    return curve(t,[*keys,(end,*keys[0][1:])],end)
def source(n,t):
    return steps.pose(n,t%dur[n])
def legs(f,ref,change):
    for k in sides:
        if not change:
            for part in ('leg','shin','foot','toe'):f.d[part+k]=ref.d[part+k]
        else:
            A=ref.pos('leg'+k)
            pole=unit(ref.pos('shin'+k)-A)
            line=unit(ref.pos('foot'+k)-A)
            pole=unit(pole-line*(pole@line))
            f.leg(k,ref.pos('foot'+k),ref.rot('foot'+k),pole)
            f.attached('toe'+k,ref.rot('toe'+k))
def left(f,g,pole,reach=6,lift=0):
    f.arm('L',g,Z,Y,pole,reach,lift)
def pump(f,a,b,splay,cross,reach,lift):
    # Humerus leads. The elbow is a moving pole, not a fixed pull to the rear.
    A=clavicle(f,'L',reach,lift)
    u=unit(pitch(-a)@-Z-splay*X)
    w=unit(pitch(-b)@-Z+cross*X)
    left(f,A+.315*u+.359*w,u,reach,lift)
def ready_base(f,offset,body,look):
    # Drift away from the exact accepted frame in absolute rig axes.
    h=start.pos('hips')+offset
    hp,sp,ch,ne,hd=[angles(start.rot(n)) for n in ('hips','spine','chest','neck','head')]
    f.trunk(h,rot(hp+body*.25),rot(sp+body*.65),rot(ch+body),rot(ne+body*.35+look*.65),rot(hd+look))
    legs(f,start,True)
def clavicle(f,side,reach,lift):
    s=sides[side]
    sh='shoulder'+side
    f.attached(sh,f.rot('chest')@yaw(-s*reach)@lean(-s*lift))
    f.attached('arm'+side)
    return f.pos('arm'+side)
D0=direction(start,'gripR'); H0=direction(start,'handR')
P0=(start.pos('gripR')+.41*D0-start.pos('armR'))@start.rot('chest')
pole0=direction(start,'armR')
def carry(f,swing=0,dip=0,depth=0,reach=6,lift=1,weight=0,altitude=None):
    # Pivot about the bearing point on the deltoid, leaving the head in
    # world space as the chest counter-rotates. Down impulse raises the fist.
    A=clavicle(f,'R',reach,lift)
    pivot=A+f.rot('chest')@(P0+weight*v(-.023,-.029,.005))
    if altitude is not None:
        # Solve for the long lever from a keyed flight arc. The fist must
        # adjust while the shoulders rebound, not fling the mass into the air.
        z=(altitude-pivot[2])/(1.32-.41-depth)
        dip=degrees(atan2(D0[2],-D0[1])-np.arcsin(z/norm(D0[1:])))
    d=yaw(swing)@pitch(-dip)@D0
    g=pivot-(.41+depth)*d
    hint=mix(yaw(swing)@pitch(-dip)@H0,v(-.24,.52,.86),weight)
    pole=mix(pole0,v(.63,-.24,-1),weight)
    f.arm('R',g,d,hint,pole,reach,lift)
def ready(t):
    f=Frame()
    def r(k,lag=0):return periodic(t-lag,90,k)
    h=r([(0,0,0,0),(15,-.009,.017,-.016),(24,-.012,.018,-.013),(42,-.003,.002,.016),(56,.007,-.011,.013),(72,.014,-.018,-.011),(81,.009,-.011,-.008)])
    body=r([(0,0,0,0),(18,-1.8,1.9,-1.4),(28,-1.3,1.3,-1.1),(46,1.6,-1.65,.7),(61,2.4,-.9,1.2),(76,.8,1.35,.25)])
    eye=r([(0,0,0,0),(21,-2.4,1.2,-.8),(36,-2.8,.6,-.75),(48,-.3,-1,.1),(66,1.8,-.2,.4),(80,.7,.8,-.1)])
    ready_base(f,h,body,eye)
    swing,dip,dep,lift=r([(0,0,0,0,1),(22,-1.3,2.8,.011,-1),(31,-1.1,2.3,.009,-.8),(50,1.85,-1.8,-.008,2.7),(62,2.3,-.7,-.005,2.1),(79,.75,1.5,.005,.25)])
    carry(f,swing,dip,dep,6,lift)
    l=r([(0,0,0,0),(24,-.017,.011,-.024),(48,.011,.015,.018),(69,.023,-.016,.001),(82,.008,-.011,-.014)])
    left(f,f.pos('chest')+(start.pos('gripL')-start.pos('chest'))+l,direction(start,'armL'),12.58,-2.2)
    return f

# One unchanging point on the ground for the entire four-second idle.
idleD=unit(v(.07,-.185,-1))
idleHint=v(-.64,1,.06)
def rest_load():
    T=Frame();T.d['chest']=start.d['chest']
    T.arm('R',v(.34,.4,1.5),idleD,idleHint,v(1,-.2,-.9))
    local=(maul.meshes[1]['P']-rest['gripR'][0])@T.rot('gripR').T
    return v(.392,.375,-local[:,2].min()+.0005)
idleG=rest_load()
def idle(t):
    f=Frame()
    def r(k):return periodic(t,120,k)
    h=r([(0,.075,-.03,.923,6,4,4),(18,.087,-.021,.914,5,5,4.5),(43,.067,-.031,.932,3,3,3),(67,.059,-.046,.928,2,4,2.5),(91,.091,-.021,.913,6,5,5),(108,.088,-.019,.921,7,4,4.7)])
    ch=r([(0,7,9,10),(21,5,11,11),(40,2,8,9),(52,-5,6,7),(68,-6,7,8),(80,1,10,11),(96,6,12,12),(111,8,9,11)])
    look=r([(0,1,6,3),(22,3,9,4),(36,-2,6,2),(40,-5,4,1),(50,-48,-2,-4),(54,-51,-1,-5),(63,-48,1,-4),(70,-42,2,-4),(83,-2,8,3),(89,1,11,4),(101,2,8,4)])
    h[0]+=.011
    h[1]+=.024
    ch[1]+=5;ch[2]+=3
    torso(f,h,ch,look)
    planted(f,'L',-.093,.098,-13);planted(f,'R',.138,-.055,18)
    # The palm rests against the pommel end. Relax the usual combat rake,
    # leaving the shaft vertical through the fist and the weight on the floor.
    aim=unit(idleHint-idleD*(idleD@idleHint))
    H=unit(aim-.08*idleD)
    d=unit(idleD+.08*aim)
    sh=clavicle(f,'R',10,12)
    elbow,wrist,U,V=ik(sh,idleG-.092*H,v(1,-.13,.01),.315,.267)
    f.move('armR',sh,U);f.move('foreR',elbow,V)
    f.move('handR',wrist,axes(H,d))
    f.attached('fingersR')
    f.attached('gripR',axes(unit(aim+.51*idleD),unit(idleD-.51*aim))@rest['handR'][1].T)
    dx,dy,dz=r([(0,0,0,0),(25,.01,.015,-.015),(53,-.032,-.04,.028),(74,-.022,-.022,.011),(96,.017,.035,-.015)])
    left(f,v(-.281+dx,.177+dy,.928+dz),v(-1,-.78,-.29),1,1)
    return f
def guard_pose(f):
    # Same geometry in chest coordinates for both shield cycles.
    carry(f,4.5,5,.005,7,-1,.25)
    c=f.rot('chest')
    left(f,f.pos('chest')+c@v(-.285,.362,.435),c@v(-.43,-.37,-1),19,6)
def guard(t):
    f=Frame()
    def r(k):return periodic(t,90,k)
    h=r([(0,-.019,.026,.793,20,8,-2),(19,-.035,.045,.776,18,9,-3),(43,-.015,.027,.803,20,7,-3),(69,.003,.004,.786,23,8,-1),(80,-.006,.012,.787,22,8,-1)])
    c=r([(0,38,10,-14),(22,36.4,12,-15.5),(48,39,8.4,-13),(72,39.6,10.6,-13.4)])
    torso(f,h,c,r([(0,2,2,-4),(24,0,3,-5),(50,2,1,-4),(68,3.5,2,-3)]))
    legs(f,source('guard',0),True)
    guard_pose(f)
    return f

def travel(n,t):
    ref=source(n,t)
    h=ref.pos('hips').copy()
    c0=angles(ref.rot('chest'))
    hp=angles(ref.rot('hips'))
    L=dur[n];f=Frame()
    def r(k,lag=0):return periodic(t-lag,L,k)
    def b(k,lag=0):return periodic(t-lag,L/2,k)
    if n=='walk':
        h+=r([(0,-.004,0,-.006),(4,-.009,.002,-.012),(10,-.003,0,-.005),(15,-.004,0,-.008),(18.8,-.009,.005,-.032),(20,-.01,.006,-.029),(24,-.007,.002,-.002),(26,-.005,0,-.003)])
        ch=r([(0,-2,10,-12),(3,-3,11,-13),(8,1,8,-11),(14,9,9,-9),(18,11,12,-9),(20,10,13,-10),(25,4,8,-12)])
        gaze=r([(0,0,2,-3),(5,-1,3,-4),(12,.5,1,-3),(18,2,2,-1),(21,2.5,4,-2),(26,1,1,-3)])
    elif n=='jog':
        h+=b([(0,-.004,.005,-.011),(3.6,-.01,.012,-.022),(6.5,-.008,.009,-.005),(8.4,-.005,.006,-.002)])
        ch=r([(0,-4,20,-15),(2.5,-5.5,22,-16),(4.8,-2,23,-15.5),(8,9,18,-12),(10.2,12,20,-10),(12.7,13.5,23,-9),(15,10,24,-10),(18,-.5,19,-14)])
        gaze=r([(0,-2,5,-4),(4,-1,7,-5),(8,2,3,-4),(12,3.5,5,-2),(15,2,7,-2),(19,-1,3,-4)])
    elif n=='run':
        ch=r([(0,2,38,-10),(2.4,-1,41,-11),(4.6,4,40,-10),(8.8,19,35,-4),(11.5,20,39,-3),(14.2,15,38,-4),(17,5,36,-8)])
        gaze=r([(0,-3,10,-3),(3.6,-3,13,-4),(8,1,8,-1),(12,3,11,-.5),(16,0,8,-2)])
    elif n.startswith('strafe'):
        s=1 if n=='strafeR' else -1
        h[2]=.736+(h[2]-.74)*.39
        h[0]-=.008
        ch=v(c0[0]-4+2*s,10+(.6*(c0[1]-9)),-10+3*s+.36*c0[2])
        gaze=v(3+2*s+.16*(ch[0]-30),1.5,-2+s)
    elif n=='back':
        h+=v(-.009,.005,-.01)
        ch=v(c0[0]-4,8+1.3*(c0[1]-9),-9+.72*c0[2])
        gaze=v(2+.14*(c0[0]-30),1+.55*(c0[1]-9),-2)
    elif n=='guard-walk':
        ch=v(38,10,-14)
        gaze=v(2,2,-4)
    torso(f,np.r_[h,hp],ch,gaze)
    if n.startswith('strafe'):
        # Preserve the source roll, clear the trailing toe as it unweights.
        x=t%L
        k='R' if n=='strafeL' else 'L'
        up=.012*smooth((x-.88)/.64)*smooth((4.1-x)/2.5)
        ref.d['foot'+k]=(ref.pos('foot'+k)+up*Z,ref.rot('foot'+k))
        k='L' if n=='strafeL' else 'R'
        up=.0075*smooth((x-8.6)/.48)*smooth((11.8-x)/2.7)
        ref.d['foot'+k]=(ref.pos('foot'+k)+up*Z,ref.rot('foot'+k))
    legs(f,ref,n not in ('run','guard-walk'))
    if n=='guard-walk':
        guard_pose(f)
        return f
    if n=='run':
        reach,lift,drop,out=r([(0,-15,1,38,.23),(3,-10,-3,43,.25),(6,-13,-1,39,.21),(10,-24,2,29,.15),(12,-25,2,30,.13),(16,-20,1,35,.17)])
        A=clavicle(f,'R',reach,lift)
        wrist=A+.578*unit(v(out,-cos(radians(drop)),-sin(radians(drop))))
        sweep,high=r([(0,.11,.28),(4,.18,.207),(6,.16,.22),(10,.055,.296),(13,.018,.24),(15.5,.04,.21)])
        hint=v(.62,.12,-1)
        d=unit(v(sweep,-1,-.52))
        for _ in range(4):
            hand=unit(unit(hint-d*(hint@d))+.51*d)
            g=wrist+.092*hand
            slope=np.arcsin((g[2]-high)/1.32)
            d=unit(v(sweep,-1,0))*cos(slope)-Z*sin(slope)
        f.arm('R',g,d,hint,v(.65,-1,.25),reach,lift)
        pump(f,*r([(0,-65,52,.39,-.07,-13,2),(1.6,-68,43,.38,-.11,-15,3),(4.4,-29,62,.5,-.03,-7,-3),(7,14,106,.51,.15,10,3),(9,37,141,.41,.34,20,8),(10.35,38,146,.38,.31,21,9),(12.7,23,124,.43,.26,14,5),(15.5,-24,75,.57,-.12,-3,-1)]))
        return f
    altitude=None
    if n=='walk':
        sw,dip,dep,lift=r([(0,4,1,.0,0),(5,5,5,.011,-1),(10,2,-1,-.006,2),(14,-2,-2,-.011,3),(17,-4,.5,-.005,1),(20.6,-4.4,7,.02,-3),(22,-3,6,.017,-2),(26,1,-2,-.009,3)])
        sw-=3.6
        altitude=r([(0,1.973),(3.9,1.916),(6,1.936),(10.7,2.034),(14,2.012),(17,1.949),(20.1,1.878),(21.3,1.889),(23.5,1.969),(26.6,2.049)])[0]
        la=r([(0,-31,13,.31,-.09,-7,-1),(2.7,-35,10,.29,-.06,-9,-1),(7,-18,21,.36,-.045,-5,-4),(12,14,60,.44,.11,6,-1),(16.7,24,83,.35,.24,12,1),(20,16,74,.38,.11,10,0),(25,-8,36,.42,-.08,-1,-4)])
    elif n=='jog':
        sw=r([(0,3),(3.7,5.2),(9,-1),(13.9,-5.6),(18,0)])[0]
        dip,dep,lift=b([(0,-.2,-.009,2),(2,3,.004,-.3),(4.7,9,.016,-3.6),(5.6,8.1,.015,-2.3),(8.6,-1.8,-.013,3)])
        sw-=5.3
        altitude=b([(0,1.967),(2.5,1.899),(4.45,1.837),(5.3,1.85),(7,1.921),(9.34,1.974)])[0]
        altitude+=r([(0,.004),(5,.011),(10,-.006),(14.65,-.013),(18,.002)])[0]
        la=r([(0,-53,53,.38,-.11,-10,-1),(1.9,-54,48,.36,-.07,-12,0),(5.4,-17,66,.48,-.05,-4,-4),(9.3,28,120,.52,.24,12,3),(11.1,34,138,.46,.31,15,6),(12.6,27,133,.43,.30,14,5),(15.5,1,89,.53,.07,6,-2),(18.6,-32,61,.43,-.11,-6,-4)])
    elif n.startswith('strafe'):
        sw,dip,dep,lift=r([(0,1,3,0,0),(5,-2,5,.008,-2),(12,-2.5,.4,-.007,2),(15,1,1,0,1),(20,4,5,.01,-1)])
        sw=sw*s+2*s
        if s<0:
            la=r([(0,-.373,.457,-.031,13),(5,-.265,.498,-.003,14),(11,-.141,.558,.071,15),(15,-.213,.526,.046,13),(21,-.411,.397,-.055,12)])
        else:
            la=r([(0,-.116,.538,.035,15),(5,-.234,.51,-.027,14),(12,-.372,.416,-.103,12),(17,-.295,.505,.02,15),(21,-.122,.539,.059,16)])
    elif n=='back':
        sw=r([(0,1),(6,3.5),(13,-1),(19,-3.5)])[0]
        dip,dep,lift=b([(0,-.5,0,1),(4.5,4.3,.011,-1),(9,-1.5,-.008,2)])
        la=r([(0,-.078,.585,.036,15),(4,-.089,.583,.051,15),(10,-.18,.514,-.045,10),(15,-.245,.466,-.087,7),(21,-.135,.54,-.011,11)])
    carry(f,sw,dip,dep,7,lift,1 if n=='jog' else .60 if n=='walk' else .36,altitude)
    if n in ('walk','jog'):pump(f,*la)
    else:left(f,f.pos('chest')+la[:3],v(-.77,-.6,-1),la[3])
    return f
def toss(t):
    f=Frame()
    # The small throw is led by the left clavicle. Pinch back, drive the
    # elbow forwards, unroll the forearm through release, brake and fold.
    def k(keys,base=(0,0,0)):
        return curve(t,[(0,*base),*keys,(21.6,*base)])
    shift=k([(2,.014,-.012,-.013),(4.8,.033,-.031,-.026),(6,.029,-.02,-.019),(8,-.012,.039,.01),(10.6,-.042,.067,-.019),(12.5,-.044,.058,-.038),(16,-.016,.017,-.004),(18.8,.003,-.003,.004)])
    body=k([(2,-2,2,0),(5.3,-14,-4,1.5),(6.5,-12,-3,2),(9.5,7,4,-2),(11.5,10,9,-3),(14.5,5,6,-2),(18,-.8,-1,.5)])
    look=k([(3,-3,-1,-1),(6,-4,-3,1),(9,-2,0,-2),(12,2,4,-1),(17,1,.5,1)])
    ready_base(f,shift,body,look)
    sw,dip,dep=k([(3,-.3,1,.001),(6,-2.4,2,.004),(8,-2.2,-1,-.008),(12,3,-1.5,.009),(14,2.2,1.5,.004),(18,-.35,.1,0)])
    carry(f,sw,dip,dep)
    cl,li=k([(2,9,1),(5,-5,11),(6,-5,13),(9.1,17,15),(10.9,25,9),(12.6,22,3),(16,11,-3),(19,12,-2.5)],(12.58,-2.2))
    A=clavicle(f,'L',cl,li)
    u=unit(k([(2,-.58,.42,-.71),(4,-.89,.22,-.38),(6.2,-.99,-.12,-.13),(7.55,-.945,.34,-.025),(8.55,-.59,.75,.072),(9.75,-.31,.9,.31),(11.1,-.16,.98,.041),(12.9,-.22,.89,-.43),(15.4,-.47,.5,-.74),(18.7,-.34,.41,-.86)],direction(start,'armL')))
    w=unit(k([(1.9,.3,.8,.54),(3.8,.44,.49,.81),(6.2,.64,.05,.75),(7.3,.59,-.17,.8),(8.35,.39,-.055,.92),(9.65,.255,.63,.72),(11,.26,.94,.18),(12.9,.14,.96,-.23),(15,.036,1,.026),(18.7,.39,.86,.34)],direction(start,'foreL')))
    left(f,A+.315*u+.359*w,u,cl,li)
    return f
def act(n,t):
    if n in speed:return travel(n,t)
    return globals()[n](t)

def drape(n,fs,ts):
    # Ballistic follow-through. Resolve skirt panels against the envelope
    # swept by both thighs. Read the driver at actual frame delays.
    L=dur[n]
    def track(k,lag=0):
        x=ts-lag
        if n!='toss':x=x%L
        if np.ndim(k)==1:return np.interp(x,ts,k)
        return np.array([np.interp(x,ts,c) for c in np.asarray(k).T]).T
    hip=np.array([angles(f.rot('hips')) for f in fs])
    ch=np.array([angles(f.rot('chest')) for f in fs])
    thigh=np.array([[direction(f,'leg'+s)@yaw(h[0]) for s in sides] for f,h in zip(fs,hip)])
    flex=np.degrees(np.arctan2(thigh[:,:,1],-thigh[:,:,2]))
    def peak(x):
        # Wind deflection plus a delayed broad swell and a contact stop.
        a=sum(track(x,i)*w for i,w in zip([1.1,1.8,2.5,3.2,3.9],[.1,.22,.36,.22,.1]))
        bound=(x+a+np.sqrt((x-a)**2+36))*.5
        # Hem flares just before the thigh would catch the cloth. Spread
        # the reaction over several samples, then let the panel hang back.
        if n in speed:
            broad=sum(track(bound,i) for i in (-1.2,-.8,-.4,0,.4,.8,1.2))/7
            return broad+2.
        return bound
    front=peak(np.maximum(flex.max(1)-4,10))
    rear=peak(np.maximum(-flex.min(1)-5,5))
    travel=speed.get(n,O)
    run=travel[1]
    d=ch-track(ch,2.7)
    bounce=np.array([f.pos('hips')[2] for f in fs])
    lift=(track(bounce,2.6)-track(bounce,4.1))*65
    drag=travel[0]*5
    tail=track(ch,3.7)
    lag=track(hip,2.6)
    for i,f in enumerate(fs):
        hy,hp,hl=hip[i];cy,cp,cl=ch[i]
        c1=(cy-.48*d[i,0], max(11,cp+4)+2.1*max(run,0)+.41*lift[i]-.48*d[i,1],cl*.68-.65*d[i,2]+drag*.75)
        c2=(tail[i,0],13+5.6*max(run,0)+.73*lift[i]+tail[i,1]*.27,drag+tail[i,2]*.45)
        sf=(mix(hy,lag[i,0],.34),-front[i],drag*.31-.35*lag[i,2])
        sb=(mix(hy,lag[i,0],.55),max(rear[i],7+6*max(run,0))+.6*lift[i],drag*.54-.42*lag[i,2])
        for j,(boneName,a) in enumerate(zip(cloth,[c1,c2,sf,sb])):
            ang=v(*a)
            if n in ('ready','toss'):
                # Preserve all four anchor rotations at the common ready station.
                init=angles(start.rot(boneName))
                if j==0:ang=init+v(cy-30.67-.5*d[i,0],.6*(cp-2)+lift[i]-.75*d[i,1],.8*(cl+10.43)-.52*d[i,2])
                if j==1:ang=init+(tail[i]-angles(start.rot('chest')))*v(.9,.85,.7)+lift[i]*Y
                if j>=2:
                    panel=front if j==2 else rear
                    ang=init+v(lag[i,0]-lag[0,0],(panel[i]-panel[0])*(-1 if j==2 else 1)+.46*(lift[i]-lift[0]),lag[i,2]-lag[0,2])
                if n=='toss':ang=mix(init,ang,smooth(ts[i]/3)*smooth((L-ts[i])/4))
            f.attached(boneName,rot(ang))
def sample(n):
    l=dur[n]
    if n in speed:ts=steps.clips[n][0]
    elif n=='toss':ts=np.unique(np.r_[np.arange(0,l,.5),np.arange(2,15,.2).round(4),21.6])
    else:ts=np.r_[0.,.05,np.arange(1,l),l-.05,l]
    fs=[act(n,t) for t in ts]
    drape(n,fs,ts)
    if n in ('ready','toss'):fs[0]=fs[-1]=start
    else:fs[-1]=fs[0]
    return fs,ts
