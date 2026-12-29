# Baked at 30 Hz. The same pose function drives skin previews and exported transform channels.
def tr(x=0,y=0,z=0):return M.Translation(V((x,y,z))*.001)
def rot(ax,deg):return M.Rotation(radians(deg),4,ax)
def around(pt,axis,ang):return tr(*pt)@rot(axis,ang)@tr(*[-x for x in pt])
def pose6(values):
    x,y,z,yaw,pitch,roll=values
    return tr(x,y,z)@rot('Z',yaw)@rot('X',pitch)@rot('Y',roll)
def blend(A,B,r):
    return M.Translation(A.translation.lerp(B.translation,r))@A.to_quaternion().slerp(B.to_quaternion(),r).to_matrix().to_4x4()
def ease(q):
    q=min(1,max(0,q))
    return q*q*(3-2*q)
def key(f,*k):
    if f<=k[0][0]:return np.asarray(k[0][1],float)
    for (s,x),(e,y) in zip(k,k[1:]):
        if f<=e:return np.array(x)+(np.array(y)-np.array(x))*ease((f-s)/(e-s))
    return np.array(k[-1][1])
idle=np.array([155.,229.,-202.,10.,4.45,-4.])
aim=np.array([0.,211.,-84.7,0.,0.,0.])
low=np.array([190.,166.,-470.,26,-38,24.])
load=np.array([140.,309.,-85.,51.,9.,55.])
animations={'idle':90,'run':18,'draw':21,'away':12,'fire':27,'aim-in':6,'aim-idle':60,'aim-fire':27,'reload-start':20,'reload-shell':15,'reload-end':18,'look':90}
def choreo(name,f):
    t=f/animations[name];a0=sin(t*tau);a1=1-cos(t*tau)
    r=idle.copy();stroke=0;pull=0;gate=0;ungrip=0;give=0
    case=tr(0,43,25)
    if name=='idle':r+=np.array([1.8*a0,1*a1,1.6*a1,.13*a0,.067*a1,.15*a0])
    if name=='run':
        r=key(f,(0,idle),(4,[176,214,-221,32,3,-23]),(8,[169,216,-208,38,1.6,-29]),(13,[151,226,-226,29,4,-18]),(18,idle))
    if name=='draw':r=key(f,(0,low),(7,[188,221,-265,29,-11,19]),(15,[145,251,-187,10.6,4,-6]),(21,idle))
    if name=='away':r=key(f,(0,idle),(4,[163,226,-216,21,-4,8]),(12,low))
    if name=='aim-in':r=key(f,(0,idle),(6,aim))
    if name=='aim-idle':r=aim+np.array([0,a0,.4*a0,0,0,.11*a0])
    if name in ('fire','aim-fire'):
        sight=name=='aim-fire';r=aim.copy() if sight else r
        kick=key(f,(0,0),(1,.83),(2,1),(5,.52),(9,.15),(13,0))
        pump=key(f,(0,0),(4,.02),(12,1),(16,.99),(22,.22),(27,0))
        stroke=key(f,(0,0),(7,0),(9,.22),(13,1),(15,1),(20,0),(27,0))*75
        pull=key(f,(0,0),(1,1),(5,1),(10,0))
        gate=.45*stroke/75
        r+=kick*np.array([4,-47,7,-1.3,7.5 if sight else 9.5,-4])
        r+=pump*np.array([41 if sight else 15,-21,-52 if sight else -8,6,1.4,-13])
        r[1]-=stroke*.13
    if name=='look':
        r=key(f,(0,idle),(9,[163,252,-122,27,13,-16]),(23,[129,311,-68,62,5,8]),
              (36,[113,324,-70,65,6,12]),(49,[129,316,-61,47,9,-19]),(62,[147,283,-53,49,4,-111]),
              (71,[155,269,-49,48,4,-118]),(83,[170,258,-155,21,8,-19]),(90,idle))
    if name.startswith('reload'):
        r=load.copy()
        ungrip=1.
        if name=='reload-start':
            r=key(f,(0,idle),(7,[169,242,-137,22,6,17]),(16,[142,303,-78,50,10,56]),(20,load))
            ungrip=key(f,(0,0),(4,.05),(15,1))
        if name=='reload-end':
            r=key(f,(0,load),(6,[151,284,-99,39,8,35]),(14,[149,251,-197,11,2,-6]),(18,idle))
            ungrip=key(f,(0,1),(10,0))
        if name=='reload-shell':
            give=key(f,(0,0),(2,1),(7,1),(10,.6),(14,0))
            gate=key(f,(0,0),(5,0),(8,1),(10,1),(13,0))
            r+=gate*np.array([0,4,4,.8,1,1])
            if 1<=f<13:
                case=pose6(key(f,(1,[-19,76,-141,0,20,0]),(4,[0,101,-77,1,12,0]),(6,[0,122,-23,0,7,0]),(8,[0,125,11,0,2,0]),(9,[0,136,23,0,0,0]),(10,[0,139,24,0,0,0]),(11,[0,43,25,0,0,0])))
                if f<5:
                    case=blend(pose6(r).inverted()@pose6([-72,275,-249,23,15,5]),case,ease((f-1)/4))
    return B@pose6(r),float(stroke),float(pull),float(gate),float(ungrip),float(give),case
restGun=B@pose6(idle)
restRound=restGun@tr(0,43,25)
refInv=ref.inverted()
def handpose(G,name,f,stroke,pull,ungrip,give,case):
    # Independent support and firing grips in the weapon's space
    lp=G@tr(6,73-stroke,-53)@refInv
    rp=G@tr(-3,-14,-3)@rot('X',-42)@refInv
    if ungrip>0:
        free=B@pose6([-72,303,-259,3,16,14])@tr(9,-270,-73)@refInv
        if name=='reload-shell':
            if 1<=f<14:
                carry=G@case@rot('Y',-38)@tr(0,-243,-68)@refInv
                push=G@pose6(key(f,(6,[1,153,-19,0,6,0]),(8,[5,148,-1,6,-4,0]),(9,[12,151,-4,11,-2,-3]),(11,[14,181,-7,24,0,-4]),(13,[-12,175,-91,14,6,-6])))@rot('Y',float(key(f,(6,-38),(9,-17),(11,-8))))@tr(0,-270,-71)@refInv
                free=blend(free,blend(carry,push,ease((f-5)/3)),ease(f/1.75)*ease((14-f)/4.1))
        lp=blend(lp,free,ungrip)
        lp.translation+=B.to_3x3()@V((-.095,0,-.067))*sin(ungrip*pi)
    poses={}
    for j in range(4,20):poses[j]=lp@base[j]
    for j in range(22,38):poses[j]=rp@base[j]
    # wrap each finger around the wider oval of the pump
    def turn(j,end,axis,deg):
        p=poses[j].translation
        m=M.Translation(p)@G.to_quaternion().to_matrix().to_4x4()@rot(axis,deg)@G.to_quaternion().inverted().to_matrix().to_4x4()@M.Translation(-p)
        for i in range(j,end):poses[i]=m@poses[i]
    for j in (5,8,11,14):
        turn(j,j+3,'Y',7+ungrip*8-give*21)
        turn(j+1,j+3,'Y',-10+ungrip*8-give*7)
        turn(j+2,j+3,'Y',-19+ungrip*4)
    turn(17,20,'Y',24+7*give)
    turn(18,20,'Y',-12)
    turn(17,20,'Z',-8*give)
    for j in (26,29,32):
        turn(j,j+3,'Y',36)
        turn(j+1,j+3,'Y',-26 if j==26 else -22)
        turn(j+1,j+3,'Z',8)
        turn(j+2,j+3,'Z',36)
        turn(j+2,j+3,'Y',22)
    turn(23,26,'X',-1)
    turn(24,26,'Z',-21+9*pull)
    turn(35,38,'Y',-27)
    turn(36,38,'Y',16)
    turn(37,38,'Y',-34)
    return poses
def align(p,axis,src,twist):
    q=twist.to_quaternion()@src.to_quaternion()
    rotq=(q@V((0,1,0))).rotation_difference(axis.normalized())@q
    return M.Translation(p)@rotq.to_matrix().to_4x4()
def solve(name,f,diagnose=False):
    G,stroke,pull,gate,ungrip,give,case=choreo(name,f)
    H=handpose(G,name,f,stroke,pull,ungrip,give,case)
    pos=list(base)
    # The shoulder can lead the support arm while the stock is raised.
    stretch=0
    wrist=H[4].translation
    delta=wrist-base[2].translation
    stretch=max(0,-delta.y-sqrt(max(.01,.564**2-delta.x**2-delta.z**2)))
    stretch=min(.151,stretch)
    pos[1]=tr(0,-stretch*1000,0)@base[1]
    for k,sign in [(2,1),(20,-1)]:
        S=base[k].translation+V((0,-stretch,0))
        W=H[k+2].translation
        delta=W-S;ln=delta.length;direction=delta.normalized()
        a0=(base[k+1].translation-base[k].translation).length
        b0=(base[k+2].translation-base[k+1].translation).length
        if ln>a0+b0-.005:
            S+=direction*(ln-a0-b0+.005);ln=a0+b0-.005
        along=(ln**2+a0**2-b0**2)/(2*ln)
        pole=V((.37 if sign==1 else -.72,.18,-1))
        normal=(pole-direction*pole.dot(direction)).normalized()
        elbow=S+along*direction+sqrt(max(0,a0*a0-along**2))*normal
        tw=H[k+2]@base[k+2].inverted()
        pos[k]=align(S,elbow-S,base[k],M.Identity(4))
        pos[k+1]=align(elbow,W-elbow,base[k+1],blend(M.Identity(4),tw,.43))
    for i,v in H.items():pos[i]=v
    model={i:G.copy() for i in range(38,49)}
    model[39]=G@tr(0,-stroke,0)
    model[45]=G@tr(0,-stroke,0)
    model[42]=G@tr(0,0,-.91*pull)@around((0,54,1),'X',-11*pull)
    model[44]=G@tr(0,0,30*gate)@around((0,118,7),'X',2.8*gate)
    model[41]=G@case
    for j in range(38,49):pos[j]=model[j]@(restRound if j==41 else restGun).inverted()@base[j]
    pos[47]=G@tr(0,678,56)
    pos[48]=G@tr(21,159,54)
    return pos,model
