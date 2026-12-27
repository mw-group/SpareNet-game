import sys
from rig import *
from math import pi
lengths={'hangs':180,'hangs-talk':180,'looks':90,'held':120,'walk':36,'walk-talk':72,'stand':150}
# cloth landmarks of the master rig
bone('cape1','chest',v(0,-.13,1.42),v(0,-.16,1.05))
bone('cape2','cape1',v(0,-.16,1.05),v(0,-.17535,.72))
bone('skirtF','hips',v(0,.11,.98),v(0,.13,.55))
bone('skirtB','hips',v(0,-.12,.98),v(0,-.15,.55))
def rot(turn,tilt,roll=0):return yaw(turn)@pitch(tilt)@lean(roll)
def wave(t,l=180,phase=0):return sin((t-phase)*2*pi/l)
def bell(t,a,b,c,d):
    return smooth((t-a)/(b-a))*smooth((d-t)/(d-c))
def cue(t):return curve(t,[(0,0),(1,0),(16,1.037),(20,1),(66,1),(85,0),(90,0)])[0]
def cloth(f,a,b,side=0):
    f.attached('skirtF',f.rot('hips')@pitch(a)@lean(side))
    f.attached('skirtB',f.rot('hips')@pitch(b)@lean(side))
    f.attached('cape1',f.rot('chest')@pitch(.25*b))
    f.attached('cape2',f.rot('chest')@pitch(.6*b))
def solvearm(f,k,G,pole,reach=6,lift=0,axis=None,twist=0):
    s=sides[k];clav='shoulder'+k;n='arm'+k;m='fore'+k;hand='hand'+k
    f.attached(clav,f.rot('chest')@yaw(-s*reach)@lean(-s*lift))
    f.attached(n);A=f.pos(n)
    if axis is None:
        _,__,r1,r2=ik(A,G,pole,.315,.359)
        axis=r2[:,0]
    D=unit(axis)
    wrist=G-D*.092
    C,B,r1,r2=ik(A,wrist,pole,.315,.267)
    f.move(n,A,r1);f.move(m,C,r2)
    hint=-r2[:,1]*cos(radians(twist))+sin(radians(twist))*r2[:,2]
    f.move(hand,B,axes(D,hint))
    f.attached('fingers'+k);f.attached('grip'+k)
    f.errors[hand]=norm(B-wrist)
def hang(p,name,t,delay=0):
    f=Frame();L=p.L;S=p.scale
    if name=='held':tm=0;dy=.50*min(1,t/90)*(-1 if L else 1)
    elif name=='looks':tm=0;dy=0.
    else:tm=t;dy=0.
    active=(name=='hangs-talk')
    def speak(d):
        return bell(tm-d,0,26,59,86) if L else bell(tm-d,90,111,147,175)
    def listen(d):
        return bell(tm-d,90,121,146,176) if L else bell(tm-d,1,22,64,86)
    def look(d):return cue(t-d) if name=='looks' else 0
    say=speak(0)*active;avoid=listen(3)*active;answer=speak(4)*active
    chain=((3.5 if L else -1.6)+dy)/S
    if L:
        # Suspended from nearly extended wrists, left knee floating out, heels streaming aft.
        bob=.021*wave(tm,90)
        H=v(-.048+.012*wave(tm,180,18),-.248-.111*say,chain+.042+bob)
        hip=rot(9,-7,-4)
        spine=rot(4-4*look(0),-6+21*say,-6)
        chest=rot(-14+9*look(1)+8*say,-4+28*speak(2)*active,5-2*look(1))
        head=rot(24-24*look(4)-63*avoid-30*answer,39-9*look(4)+29*answer-25*avoid,7-6*look(4)-13*answer)
        f.trunk(H,hip,spine,chest,rot(15-15*look(2)-29*avoid,13+32*say-9*avoid,0),head)
        for k,s in sides.items():
            # wide slow scissor
            q=wave(tm,180,8 if s>0 else 67)
            B=H+v(.185*s+.035*q,-.433-.044*s+.049*wave(tm,90,13),-.259+.041*s+.036*q)
            f.leg(k,B,rot(9*s,70+9*q+8*s,5*s),v(.119*s,1,-.75))
            h=chain+.074 if s<0 else chain-.074
            solvearm(f,k,Z*h,v(s*1.15,-.19,.38),31 if s==1 else 17,-13 if s==1 else 7,-Z if s<0 else v(-.77,.22,-.67),8*s)
        cloth(f,-23+3*wave(tm,90,7),37+6*wave(tm,90,12),6+4*wave(tm,180,17))
    else:
        turn=8*wave(tm,180)
        spin=yaw(turn)
        H=spin@v(-.014,-.189,chain-1.109)
        hip=rot(turn,2,2)
        spine=rot(turn,-1,1)
        chest=rot(turn+9+3*say,1-5*say,7)
        head=rot(turn-23+23*look(4)+62*avoid+18*answer,-36-14*look(4)-22*answer+22*avoid,-6+6*look(4)+9*answer)
        f.trunk(H,hip,spine,chest,rot(turn-11+11*look(2)+26*avoid,-15-17*say+10*avoid,-2),head)
        for k,s in sides.items():
            B=H+spin@v(.112*s,.015+.054*s,-.868+.004*s)
            f.leg(k,B,rot(turn+15*s,41-12*s,4*s),spin@v(.29*s,1,0))
            solvearm(f,k,Z*(chain-(.067 if s==1 else .062)*s),spin@v(1.36*s,-.16,-.32),14 if s==1 else 22,26 if s==1 else 60,Z if s==1 else spin@v(.921,.24,.65),-3 if s==1 else 10)
        cloth(f,-2,3,1.7*wave(tm,180,7))
    return f
def sole(f,k,x,y,turn,tilt=0,z=0):
    R=yaw(turn)@pitch(tilt)
    pivot=v(0,.199 if tilt>0 else -.061,-.08)
    B=v(x,y,.08+z)+yaw(turn)@pivot-R@pivot
    f.leg(k,B,R,yaw(10*sides[k]+.5*turn)@Y)
def street(p,name,t):
    f=Frame();L=p.L;S=p.scale
    # Positive local X is the wearer's right, which is screen left.
    x=(.35 if L else -.35)/S
    side=-1 if L else 1
    walk=name.startswith('walk')
    if walk:
        y=(.15 if L else -.15)/S
        step=t+(0 if L else 4)
        sway=wave(step,36,1)
        beat=wave(step,18,4)
        look=bell(t,5,25,45,67) if name=='walk-talk' else 0
        shake=curve(t,[(0,0),(15,0),(30,14),(49,-15),(68,0),(72,0)])[0] if name=='walk-talk' else 0
        H=v(x+.026*sway,y,(.934 if L else .889)+.026*beat)
        hip=rot(6*wave(step,36,-9),0,2*sway)
        chest=rot(6*wave(step,36,8)+side*(7+19*look),-3 if L else 9,-2*sway)
        head=rot(-9-75*look if L else 13+shake,6+6*look if L else 8,-8*look if L else 1.2)
        f.trunk(H,hip,rot(3*side,1 if L else 6,-sway),chest,rot(-6-43*look if L else 8+shake*.45,3 if L else 7,0),head)
        for k,s in sides.items():
            u=(step-(18 if s<0 else 0))%36
            stop=18.5 if L else 20
            # foot moves at -1 m/s in contact. Swing is C1 at each plant.
            if u<stop:
                track=.31-u/30
                tilt=atfoot(u,L)
                z=0
            else:
                b=(u-stop)/(36-stop)
                track=.31-u/30+1.2*smooth(b)
                tilt=atfoot(stop,L)+(atfoot(0,L)-atfoot(stop,L))*smooth(b)+ (19 if L else 14)*sin(pi*b)**2
                z=(.125 if L else .068)*sin(pi*b)**2
            sole(f,k,x+s*(.102 if L else .125),y+track/S,s*(7 if L else 10),tilt,z)
            if s==side:
                G=v((.204 if L else -.204)/S,(.368 if L else .079)/S,(1.012 if L else .989)+.013*beat)
                solvearm(f,k,G,v(s*.72,-1,-.27),9,-7)
            else:
                drive=-s*wave(step,36,-8)
                G=H+v(s*(.281+.016*sway),.05+(.25 if L else .166)*drive,-.11+.077*drive**2)
                solvearm(f,k,G,v(.41*s,-1,-.14),drive*10,-7)
        cloth(f,-15+3*wave(step,18,3),20+4*wave(step,18,6),3*wave(step,36,4))
    else:
        # crooked weight transfer with an actual recovery step
        shift=curve(t,[(0,0),(27,0),(60,1),(91,.83),(128,0),(150,0)],150)[0]
        breath=wave(t,150,16)
        turn=curve(t,[(0,0),(14,0),(53,1),(83,.91),(125,0),(150,0)],150)[0]
        y=(.015 if L else -.05)/S
        H=v(x+(.014*breath if L else .053*shift-.018),y,(1.00 if L else .925)+(.014*breath if L else -.011*shift))
        hip=rot(-8 if L else 5,1,3*side)
        chest=rot(side*(16+4*turn),-5 if L else 7,7*side)
        head=rot(-9-45*turn if L else 30-29*turn,4+9*turn if L else 8-8*turn,side*6)
        f.trunk(H,hip,rot(13*side,0 if L else 4,4*side),chest,rot(-15-19*turn if L else 26-17*turn,-1 if L else 5,3*side),head)
        for k,s in sides.items():
            off=bell(t,37,65,85,116) if s==-1 and not L else 0
            rise=bell(t,35,46,52,65)+bell(t,85,98,102,117) if s==-1 and not L else 0
            sole(f,k,x+(.085 if L else .139+.055*off)*s,y+.066*s+.092*off,s*(11 if L else 18+6*off),25+5*s if L else 0,.043*rise)
            if s==side:
                # B's knuckles on the upper edge of A's iron
                G=v((-.005 if L else -.021)/S,(.309 if L else .236)/S,(1.067 if L else 1.16)+.011*breath)
                solvearm(f,k,G,v(-s*.28,-.66,-1),17 if L else 11,-4)
            else:
                G=H+v(s*.26,.078+.047*s*turn,-.094+.013*breath)
                solvearm(f,k,G,v(.58*s,-1,-.17),3,-9)
        cloth(f,-7 if L else -4,18 if L else 4,3*breath if L else -2*shift)
    return f
def atfoot(t,L):
    if L:return curve(t,[(0,9),(8,14),(15,23),(18.5,34)])[0]
    return curve(t,[(0,-5),(4,0),(13,0),(20,22)])[0]
def pose(p,name,t):
    if name in ('walk','walk-talk','stand'):return street(p,name,t)
    if name=='held' and t>90:return release(p,t)
    return hang(p,name,t)
def points(p,f):
    M=f.palette(list(rest))
    P=np.array(p.V)
    A=(p.WT@M.reshape(-1,12)).reshape(-1,3,4)
    return (np.einsum('ijk,ik->ij',A[:,:,:3],P)+A[:,:,3])*p.scale
def bank(p):
    f=Frame()
    S=p.scale
    if p.L:
        H=v(.704,1.009,.933)/S
        f.trunk(H,rot(-44,10,-17),rot(-62,26,-10),rot(-70,38,-11),rot(-75,38,-6),rot(-77,33,7))
        sole(f,'L',.791/S,.939/S,-41,24)
        sole(f,'R',1.01/S,.861/S,-33,33)
        solvearm(f,'L',v(.044,1.133,.886)/S,v(.94,-.6,-.53),25,1)
        solvearm(f,'R',v(.38,1.48,.959)/S,v(.49,.58,-1),6,0)
        cloth(f,-21,5,-9)
    else:
        H=v(-.60,1.20,.143)/S
        f.trunk(H,rot(2,-8,0),rot(22,2,11),rot(39,7,14),rot(55,-8,11),rot(58,-27,3))
        for k,s in sides.items():
            footangle=24*s
            B=v(-.60+.324*s,1.20+(.712 if s==1 else .531),.0935 if s==1 else .0923)/S
            f.leg(k,B,rot(footangle,-43 if s>0 else -27,9*s),v(.20*s,.22,1))
        solvearm(f,'R',v(.161,1.161,.853)/S,v(.2,-1,-.81),4,19)
        solvearm(f,'L',v(-.849,1.112,.056)/S,v(-1,-.4,0),7,-11)
        cloth(f,-98,-63,0)
    return f
def release(p,t):
    from mathutils import Matrix
    A=hang(p,'held',90);B=bank(p)
    f=Frame()
    d=t-90
    # Approach to the lip is separate from the fall onto the bank. 
    if p.L:
        dx,dy,dz=curve(d,[(-1,0,0,.0056),(0,0,0,0),(4,.017,.21,-.042),(12,.204,1.47,-.18),(18,.49,1.9,-.76),(26,.692,1.24,-1.89),(30,.704,1.009,-2.11),(33,.704,1.009,-2.11)])
    else:
        dx,dy,dz=curve(d,[(-1,0,0,-.0056),(0,0,0,0),(5,-.011,.39,.044),(12,-.072,1.58,.21),(18,-.28,1.82,1.347),(23,-.509,1.68,2.37),(27,-.594,1.34,2.326),(30,-.60,1.2,2.29),(32,-.60,1.2,2.29)])
    a=A.pos('hips')*p.scale;b=B.pos('hips')*p.scale
    q=smooth(d/30)
    H=v(dx,dy,dz)+(1-q)*a+q*(b-(v(.704,1.009,-2.11) if p.L else v(-.60,1.2,2.29)))
    for name,(parent,h,tail) in bones.items():
        if name=='root':continue
        lag=0 if name in ['hips','spine','chest'] else 1 if name.startswith(('arm','leg','shoulder','neck')) else 2 if name.startswith(('fore','shin','head')) else 3
        amt=smooth((d-6-lag)/(22.8-.53*lag))
        if name=='head':amt=smooth((d-1)/23)
        if not p.L and name in ('armL','foreL','handL'):amt=smooth((d-11)/(18-.1*lag))
        if name.startswith(('leg','shin','toe','foot')) and not p.L:amt=smooth((d-6-lag*.66)/(18-.34*lag))
        qa=Matrix(A.rot(name)).to_quaternion()
        qb=Matrix(B.rot(name)).to_quaternion()
        R=np.array(qa.slerp(qb,amt).to_matrix())
        if not p.L and name in ('armL','foreL'):R=lean(16*bell(d,17,22,25,30))@R
        if name.startswith('hand'):
            def local(frame):return Matrix(frame.rot(parent).T@frame.rot(name)).to_quaternion()
            R=f.rot(parent)@np.array(local(A).slerp(local(B),amt).to_matrix())
        if name.startswith(('fingers','grip')):R=f.rot(parent)
        if name=='hips':f.d[name]=(H/p.scale,R)
        else:f.attached(name,R)
    if d>=30:return B
    return f
