from asset import *
from math import pi
clips={'slab-down':9.,'slab-lie':90.,'slab-hit':10.5,'slab-up':9.}
def matrix(m):
    a,b,c=m
    return yaw(a)@pitch(b)@lean(c)
def angles(a):
    return v(degrees(atan2(a[0,1],a[1,1])),degrees(np.arcsin(-a[2,1])),degrees(atan2(-a[2,0],a[2,2])))
def cc(t,*args):return curve(t,args)
# The rig uses +Y forward. All control times are in frames at 30 Hz.
# Foot positions follow the guard sole for the push and the landing. In
# kneeling support solve backwards from the knee arc to the ankle effector.
def legctrl(f,t,k,jerk,up):
    s=sides[k]
    H=f.pos('hips')+f.rot('hips')@(.093*s*X)
    x,y,a=(.171,-.302,43) if s>0 else (-.171,.269,-6)
    turn=31.12 if s>0 else -14.1
    if s>0:
        lift=cc(t,(0,0),(1.65,0),(2.65,12),(3.5,33),(4.6,68))[0]
        q=v(0,.194,-.068)
        rot=yaw(a)@pitch(lift)
        B=v(x,y,.08)+yaw(a)@q-rot@q
        w=smooth((t-2.9)/1.7)
        A=mix(B,v(.143,-.324,.217),w)
        slope=mix(a,6,w)
        elev=lift
        pole=yaw(mix(turn,20,w))@pitch(mix(0,70,w))@Y
    else:
        u=t-.04*up*smooth(t/1.75)*smooth((5-t)/2)
        ax,ay,az,slope,elev=cc(u,(0,x,y,.08,a,0),(1.3,x,y,.08,a,0),(2.32,-.222,.139,.176,-13,21),(3.5,-.252,-.121,.26,-15,60),(4.6,-.19,-.277,.241,-10,86))
        A=v(ax,ay,az)
        pole=yaw(mix(turn,-30,smooth(t/4)))@pitch(70*smooth((t-1.4)/3.6))@Y
    if k=='L' and up:
        # Place the leading toe first, then transfer the weight to the heel.
        w=1-smooth((t-1.35)/1.28)
        a1=cc(t,(0,0),(.65,0),(1.7,15),(3.1,43))[0]
        pivot=v(0,.19,-.08)
        A=mix(A,v(x,y,.08)+yaw(a)@(pivot-pitch(a1)@pivot)+Z*.048*smooth((t-1.7)/.96),w)
        slope=mix(slope,a,w);elev=mix(elev,a1,w)
    rot=yaw(slope)@pitch(elev)
    if t>3.55:
        w=smooth((t-3.55)/1.45)
        kx,kz,ax,az,b,e,d=cc(t,(3.55,.182,.152,.17,.245,slope,51,2),(4.6,.19,.063,.154,.225,6,79,9),
             (5.05,.19,.048,.148,.215,5,97,11),(6.1,.187,.053,.13,.178,2,116,18),
             (7.55,.178,.054,.112,.101,0,135,32),(8.6,.173,.055,.102,.071,2,142,39),(9,.173,.055,.102,.071,2,142,39))
        if k=='L':
            kz+=.018*smooth((5.5-t)/1.2)
            off=smooth((t-5.25)/3.4)
            kx+=.046*off;ax-=.012*off;d+=14*off;e-=3*off;b-=9*off
            az+=.027*smooth((6.1-t)/1.5)
            e+=8*smooth((5.9-t)/1.4)
        ax-=.018*jerk;az+=.036*jerk;e-=8*jerk;d-=9*jerk
        # The up stroke rolls over the balls of the feet before the knee lifts.
        spring=up*smooth((9-t)/1.8)*smooth((t-4.7)/1.2)
        az+=spring*.014;e-=spring*7
        Q=v(s*kx,0,kz)
        Q[1]=H[1]-sqrt(max(.0002,.4442**2-(Q[0]-H[0])**2-(Q[2]-H[2])**2))
        an=v(s*ax,Q[1]-sqrt(.43616**2-(ax-kx)**2-(az-kz)**2),az)
        if k=='L':
            an[1]+=cc(t,(3.55,0),(4.3,.065),(4.7,.018),(5.25,0),(9,0))[0]
        A=mix(A,an,w)
        p=unit(Q-H-unit(an-H)*((Q-H)@unit(an-H)))
        pole=mix(pole,p,w)
        rot=yaw(mix(slope,b*s,w))@lean(-d*s*w)@pitch(mix(elev,e,w))
    f.leg(k,A,rot,pole,t<=(1.65 if s>0 else 1.3))

def bodyctrl(f,t,up,crush):
    h=cc(t,(0,-.017,.024,.789,20,8,-1),(.88,-.026,.015,.764,21,10,-1.7),
        (2.3,-.037,.045,.653,15,17,-3),(3.6,-.021,.127,.535,8,26,-2),
        (4.55,-.006,.244,.467,4,36,-1),(5.5,.004,.363,.392,1,48,1),
        (6.6,.003,.461,.244,0,70,.5),(7.55,0,.496,.144,0,84,0),(8.25,0,.492,.116,0,88,0),(9,0,.492,.116,0,88,0))
    ch=cc(t,(0,40,10,-3),(1.2,39,13,-5),(2.8,22,29,-7),(4.6,6,46,-2),(5.5,2,59,0),(6.85,0,83,0),(7.7,0,92,0),(8.4,0,91,0),(9,0,91,0))
    hd=cc(t,(0,4,4,-2),(1.3,2,7,-6),(2.9,-8,36,-8),(4.3,0,64,-4),(6,0,80,0),(7.4,0,93,0),(9,0,93,0))
    w=up*smooth((9-t)/1.8)*smooth(t/3)
    h[0]+=.014*w;h[4]+=4*w
    # Move around the load-bearing knee once the shins take the weight.
    h[1]+=cc(t,(0,0),(4,0),(4.55,-.01),(5,-.029),(5.5,-.023),(6.25,-.005),(7.45,-.007),(8.25,0),(9,0))[0]
    ch[1]-=13*w
    # Back and gaze precede the pelvis in recovery. Finish with a soft catch.
    ch[0]+=10*w
    hd[1]-=21*w
    h[2]+=up*cc(t,(0,0),(.42,.006),(1.95,.040),(3.75,0),(5,0),(7.2,-.006),(9,0))[0]
    sp=mix(h[3:],ch,v(.56,.55,.52))
    nk=mix(ch,hd,v(.66,.55,.7))
    side=cc(t,(0,0),(3.75,0),(5,14),(6.75,54),(7.9,71),(9,71))[0]*(1-.36*w)
    f.trunk(h[:3],matrix(h[3:]),matrix(sp)@pitch(1.1*crush),matrix(ch)@pitch(.65*crush),matrix(nk)@yaw(side*.53),matrix(hd)@yaw(side))
def leftctrl(f,t,up,dz):
    u=t-up*.54*smooth((9-t)/.95)*smooth(t/2)
    a,b,c=angles(socket(guard))
    x,y,z,yw,pt,ln,slide=cc(u,(0,*guard.pos('gripL'),a,b,c,0),
       (1,-.115,.544,1.431,161,-35,-21,9),(2.55,-.169,.545,1.462,167,-19,-12,37),
       (3.7,-.179,.588,1.326,173,-6,-4,62),(5,-.151,.72,1.072,178,1,2,82),
       (6.15,-.088,.914,.711,182,4,3,90),(7.5,-.038,1.044,.335,181,1.9,.7,90),
       (8.7,-.034,1.055,.256,180,0,0,90),(9,-.034,1.055,.256,180,0,0,90))
    M=matrix((yw,pt,ln))
    pole=cc(t,(0,-.315,.044,-.948),(1,-.55,.15,-.79),(2,-.84,.38,-.53),(3.65,-.97,.61,-.25),(5.4,-1,.75,-.17),(7,-.79,1,-.02),(9,-.71,1,.07))
    reach,lift=cc(t,(0,19,6),(2,12,16),(4,1,26),(6,-6,17),(7.55,6,3),(9,9,-2))
    # M is the world frame of the unmodified glTF socket. The hand rolls
    # about the handle (local +Y) as the forearm folds under the stone.
    f.arm('L',v(x,y,z+dz),M@Y,M@lean(-slide)@Z,pole,reach,lift,1)
    f.d['gripL']=(f.pos('gripL'),M@socket0.T)
socket0=C@body.bind[body.ids['gripL']][:3,:3].T
def rightctrl(f,t,up):
    u=t+.22*up*smooth(t/1.7)*smooth((9-t)/3)
    x,y,z,a,b,c=cc(u,(0,*guard.pos('gripR'),*angles(socket(guard,'gripR'))),
         (1.25,.493,.061,1.018,0,30,-193),(2.62,.659,-.055,1.009,0,93,-228),
         (3.85,.655,.01,.831,0,138,-252),(5.2,.565,.167,.512,0,164,-271),
         (6.7,.444,.325,.157,1,176,-275),(7.7,.382,.379,.065,4,180,-269),(8.65,.371,.382,.057,5.5,180,-266),(9,.371,.382,.057,5.5,180,-266))
    M=matrix((a,b,c))
    pole=cc(t,(0,.185,-.967,.175),(1.25,.76,-.39,.5),(2.7,.48,.08,.82),(4.6,.66,.35,.56),(6,1,.24,.19),(7.4,1,.1,-.095),(9,1,.16,-.15))
    reach,lift=cc(t,(0,-11,-2),(2,-7,1),(4.5,8,2),(6.6,12,-9),(9,15,-10))
    # Ease into extension in the last few centimetres of reach.
    f.attached('shoulderR',f.rot('chest')@yaw(-reach)@lean(-lift))
    f.attached('armR')
    # Brace the sword hand until the right shoulder comes off the mat.
    G=v(x,y,z)+up*cc(t,(0,0,0,0),(1,.031,.025,-.014),(2.6,.03,.067,.033),(4.9,.02,.048,.025),(6.25,.023,.053,-.025),(7.15,.009,.012,-.029),(7.5,0,.005,-.012),(9,0,0,0))
    # Keep some air in the axilla while the elbow sweeps past the ribs.
    if not up:
        G+=cc(t,(0,0,0,0),(3.25,0,0,0),(4.45,.017,.051,.011),(5.5,.043,.082,.022),(6.45,.047,.064,.018),(7.49,.008,.01,0),(8.5,0,0,0),(9,0,0,0))
    line=G-.092*unit(M@v(0,.51,1))-f.pos('armR')
    if norm(line)>.547:
        G-=unit(line)*(norm(line)-.547-.032*np.tanh((norm(line)-.547)/.032))
    f.arm('R',G,M@Y,M@Z,pole,reach,lift)
def cloth(f,t,up):
    for name,keys in [
        ('cape1',[(2,20),(4,46),(5.3,65),(6.8,88),(7.8,92),(9,87)]),
        ('cape2',[(2.5,14),(4.6,36),(6.2,68),(7.55,87),(9,80)]),
        ('skirtF',[(2.3,-58),(3.1,-47),(4.1,4),(4.8,33),(5.7,57),(6.7,78),(7.7,90.5),(8.6,92.2),(9,92.2)]),
        ('skirtB',[(2.6,23),(4,50),(5.6,73),(7,95),(9,88)])]:
        y,p,l=angles(guard.rot(name))
        p=curve(t,[(0,p),*keys])[0]
        if name=='skirtF':
            p-=cc(t,(0,0),(5.9,0),(6.85,2.25),(7.3,1.35),(7.9,0),(9,0))[0]
        rel=smooth((t-.8)/5.2)
        f.attached(name,matrix(((1-rel)*y,p+up*(2 if name in ("skirtF","skirtB") else -3)*smooth(t/3)*smooth((9-t)/2),(1-rel)*l)))
# Recovery shares the knee arc and exact endpoints. Its timing, weight
# shift, sight line, wrist and toe contacts are independently controlled.
def move(n,time):
    up=n=='slab-up'
    if up:t=cc(time,(0,9),(.7,8.23),(2,6.9),(3.5,5.14),(5.2,3.34),(7.45,1.26),(8.5,.2),(9,0))[0]
    elif n=='slab-down':t=time
    else:t=9.
    if t<=0:return guard
    dz=crush=jerk=fingers=0.
    if n=='slab-lie':
        dz=.004*(1-cos(time*2*pi/90))
    if n=='slab-hit':
        crush=cc(time,(0,0),(.45,.18),(1.5,1),(2.35,.94),(4.8,.43),(8,.058),(10.5,0))[0]
        dz=-.03*crush
        jerk=cc(time,(0,0),(1,0),(2.65,1),(3.35,.986),(6.5,.38),(9.8,0),(10.5,0))[0]
        fingers=cc(time,(0,0),(.44,0),(1.95,1),(3.1,.91),(7.7,0),(10.5,0))[0]
    f=Frame()
    bodyctrl(f,t,up,crush)
    for k in sides: legctrl(f,t,k,jerk,up)
    leftctrl(f,t,up,dz)
    rightctrl(f,t,up)
    for k in sides:
        n='fingers'+k
        f.d[n]=(f.pos(n),f.rot(n)@rest['hand'+k][1]@yaw(-18*fingers)@rest['hand'+k][1].T)
    cloth(f,t,up)
    return f
