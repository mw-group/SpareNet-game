"""Controllers and acting beats in frame time for the gate inspector."""
from rig import *
lengths={'idle':90,'walk':33}
def beat(t,duration,keys):
    """Shape preserving Hermite keys on a circle. Times can be offset."""
    t=t%duration
    k=np.array(keys,float)
    k=np.vstack([k[-2],k,k[1]])
    k[0,0]-=duration;k[-1,0]+=duration
    j=k[:,0].searchsorted(t,side='right')-1
    dif=np.diff(k[:,1:],axis=0)/np.diff(k[:,:1],axis=0)
    def slope(j):
        a,b=dif[j-1],dif[j]
        return np.where(a*b<=0,0,2*a*b/np.where(abs(a+b)<1e-10,1,a+b))
    span=k[j+1,0]-k[j,0]
    u=(t-k[j,0])/span
    return lerp(k[j,1:],k[j+1,1:],smooth(u))+span*u*(1-u)*((1-u)*slope(j)-u*slope(j+1))
def body(f,h,hip,ch,look):
    def angles(a):
        return yaw(a[0])@nod(a[1])@lean(a[2])
    f.trunk(h,*[angles(a) for a in (hip,lerp(np.array(hip),np.array(ch),.56),ch,lerp(np.array(ch),np.array(look),.56),look)])
def upright(f,z=1075):
    body(f,v(0,0,z),[0]*3,[0]*3,[0]*3)
    for s in sides:f.leg(s,start('foot'+s))
def idle(t):
    f=Pose()
    def breath(d):return beat(t-d,90,[(0,0),(19,1),(29,.81),(54,-.55),(73,-.46),(90,0)])[0]
    def count(d):return beat(t-d,90,[(0,0),(11,.03),(17,1),(20,.83),(26,.15),(32,.91),(36,.73),(43,.16),(50,.85),(54,.61),(62,0),(90,0)])[0]
    def tip(d):return beat(t-d,90,[(0,0),(36,0),(46,-.14),(56,1),(62,.84),(68,.91),(82,-.04),(90,0)])[0]
    def sway(d):return beat(t-d,90,[(0,.04),(14,1),(35,-.79),(55,.45),(71,-.22),(81,.02),(86,-.02),(90,.04)])[0]
    a,b=breath(0),breath(3)
    body(f,v(5*a,1,1070+6*a),[1.8*a,-.5*a,0],[2*b-3,-.9*b,1.1*b],[2+10*tip(6),2*breath(7)-4*tip(6),-10*tip(7)])
    for s in sides:f.leg(s,start('foot'+s))
    f.arm('L',v(315+7*b,-119-27*count(5),1036+14*count(4)+5*b),v(.2,1,0),b,2)
    f.r['handL']=f.r['foreL']@yaw(-18)@nod(9-10*count(6))
    f.attach('fingerL',f.r['handL']@lean(-6-11*count(8))@nod(6+8*count(8)))
    f.attach('fingersL',f.r['handL']@lean(2+10*count(10)))
    x=sway(3)
    f.arm('R',v(-182+76*x,-398-18*b,527+18*x*x+9*b),v(-1.11,1,0),1+b,-4)
    f.r['hook']=yaw(7*breath(7))@lean(-14*sway(7))@nod(-18+5*breath(6))
    f.r['weights']=f.r['chest']@nod(-1.5-.6*breath(7))
    f.r['apron1']=yaw(2*breath(5))@nod(-1-.5*breath(5))
    f.r['apron2']=yaw(1.2*breath(7))@nod(-1-.7*breath(7))
    return f.swivel()

speed=2900/30
def plant(t):
    angle=beat(t,33,[(0,-28),(2.7,0),(10.2,0),(13,17),(15,43),(16.65,63),(19,69),(33,-28)])[0]
    anchor=v(0,-226 if angle>0 else 69,-93)
    ankle=v(0,-691+speed*t,93)+anchor-nod(angle)@anchor
    return (*ankle[1:],angle)
def step(f,t,s):
    k=sides[s]
    u=(t-(0 if k==1 else 16.5))%33
    if u<=16.65:y,z,a=plant(u)
    else:
        y,z,a=beat(u,33,[(0,*plant(0)),(8,100,93,0),(16.65,*plant(16.65)),(17.8,763,316,70),
            (20,668,378,81),(22.5,376,339,62),(25,-39,223,25),(28,-511,171,-10),
            (30.5,-682,171,-31),(31.9,-685,156,-31),(33,*plant(0))])
    f.leg(s,v(108*k,y,z),nod(a),v(.087*k,-1,0))
def walk(t):
    f=Pose()
    def cycle(offset):return beat(t-offset,33,[(0,-1),(3,-.85),(10,.25),(16.5,1),(19.5,.85),(26.5,-.25),(33,-1)])[0]
    def bounce(offset):return beat(t-offset,16.5,[(0,.12),(1.7,0),(7.5,.95),(9.6,1),(14,.41),(16.5,.12)])[0]
    a=cycle(0)
    body(f,v(19*cycle(7),0,873+79*bounce(0)),[20*a,2,-2*cycle(5)],
           [-4.8*cycle(3),4+1.4*bounce(2),1.8*cycle(6)],[-1.3*cycle(6),1.7-1.2*bounce(4),1.1*cycle(9)])
    for s in sides:step(f,t,s)
    f.arm('L',v(331+12*cycle(4),-69-256*cycle(5),925+50*bounce(5)),v(.25,1,-.05),0,6*cycle(3))
    f.r['handL']=f.r['foreL']@nod(-6+8*cycle(7))
    f.attach('fingersL',f.r['handL']@lean(10))
    f.attach('fingerL',f.r['handL']@lean(-8)@nod(4*cycle(9)))
    f.arm('R',v(-77+35*cycle(6),-794+24*cycle(4),1254+55*bounce(4)),v(-.83,-.2,-1),5,7*cycle(3))
    f.r['hook']=yaw(-9+6*cycle(8))@lean(-104+8*bounce(7))@nod(-16)
    f.r['weights']=f.r['chest']@nod(-4+2.1*bounce(6))
    # Stiff leather lifted by the foremost thigh, back edge trails the passing leg.
    a1,a2=[np.degrees(np.arctan2(-y,-z)) for x,y,z in [f.p['shin'+s]-f.p['leg'+s] for s in sides]]
    for i,(a,b) in enumerate([(a1,a2),(a2,a1)]):
        f.r['apron'+str(i+1)]=nod(-max(10,a+11,b*.73+7)-2*bounce(4+i*2))@yaw(2*cycle(6+i))
    return f.swivel()
def extend(f,direction,raise_by=0,sweep=0):
    d=unit(direction)
    f.attach('shoulderR',f.r['chest']@yaw(sweep)@lean(raise_by))
    f.attach('armR')
    a=f.p['armR']
    clav=f.r['shoulderR']
    base=turn(clav@unit(W-A),d)@clav
    # remove the rest elbow angle while transporting both sleeve sections together
    upper=base@turn(unit(E-A),unit(W-A))
    lower=base@turn(D,unit(W-A))
    f.arm('R',a+1600*d,v(-.6,1,0),raise_by,sweep,(upper,lower))
    f.r['hook']=turn(-Z,d)
    # Translation of the scapula across the ribcage
    offset=f.r['chest']@(v(-67,0,10) if d[2]>.95 else v(-35,-32,0))
    for name in ['shoulderR','armR','foreR','cord','hook']:f.p[name]+=offset
def test_pose(kind):
    f=Pose()
    upright(f)
    if kind=='high':
        extend(f,Z,43)
    if kind=='span':
        extend(f,-X,26)
        f.attach('shoulderL',lean(-26))
        f.attach('armL')
        f.arm('L',f.p['armL']+(length(axis("armL"))+length(axis("foreL")))*X,Y,26)
    if kind=='across':
        body(f,1074*Z,[14,0,0],[81,0,0],[79,-4,0])
        for s in sides:f.leg(s,start('foot'+s))
        extend(f,X,34,46)
    if kind=='reach' or kind=='cast':
        extend(f,F,32,41)
        f.r['hook']=frame(-Y,-Z)@frame(-Z,-X).T
        if kind=='cast':f.fly(55)
    if kind=='twist':
        body(f,1070*Z,[0,0,0],[70,0,0],[81,-6,0])
        for s in sides:f.leg(s,start('foot'+s))
        f.arm('R',yaw(70)@v(-486,-260,478),yaw(70)@v(-.6,1,0))
        f.r['hook']=yaw(70)
    if kind=='kneel':
        body(f,545*Z,[-4,-10,0],[3,17,-5],[0,5,1])
        f.leg('R',v(-119,440,228),nod(90))
        f.leg('L',v(140,-555,93),pole=v(.035,-1,0))
        f.r['apron1']=nod(-73)
        f.r['apron2']=nod(-99)
        extend(f,v(-.09,-1,-.48),18,34)
        f.r['hook']=frame(unit(v(-.09,-1,-.48)),-Z)@frame(-Z,-X).T
    if kind not in ['span']:
        f.arm('L',f.p['chest']+f.r['chest']@v(336,-127,-367),f.r['chest']@v(.42,1,0))
    return f.swivel()
tests=['high','span','across','reach','twist','kneel','cast']
