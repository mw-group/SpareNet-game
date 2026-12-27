"""Control track in the studio's right, forward, up coordinates. Time in frames."""
from rig import *
from math import pi
def about(axis,degs):
    x,y,z=unit(axis)
    A=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    t=radians(degs)
    return I+sin(t)*A+(1-cos(t))*(A@A)
def rollhand(k,az,drop,roll):
    s=sides[k]
    m=yaw(az)@pitch(drop)@lean(roll)
    return axes(m@Y,m@(-s*X))
def hand(f,k,G,M,curl,pole,reach,lift):
    # Convert knuckle line and thumb side to the studio arm target.
    s=sides[k]
    H,D,N=M.T
    f.arm(k,G,D+.51*H,H-.51*D,pole,reach,lift,1)
    # Radius turns over ulna in pronation. Distribute axial rotation so the
    # small wrist rings do not have to absorb it all.
    lo='fore'+k
    fore=f.rot(lo)@rest['hand'+k][1]
    a,b,c=fore.T
    # parallel transport the transverse axis from hand onto forearm
    E=D-(H+a)*np.dot(D,a)/(1+np.dot(H,a))
    angle_tw=degrees(atan2(c@E,b@E))
    f.twist[k]=angle_tw
    f.d[lo]=(f.pos(lo),about(a,.63*angle_tw)@f.rot(lo))
    f.attached('fingers'+k,about(D,curl*s)@f.rot('hand'+k))
    f.attached('grip'+k)
def pulse(t):
    # one slow intake and longer release, the seam lies in the quiet hold
    return curve(t,[(0,0),(6,0),(37,.49),(62,1),(70,1),(104,.56),(139,0),(150,0)],150)[0]
def anchor(f):
    for k,s in sides.items():
        a=v(-.005,.224,.048) if k=='R' else v(.004,.274,.144)
        foot=yaw(s*13)@lean(s*90)@pitch(77 if k=='R' else 70)
        f.leg(k,a,foot,v(s,0,.19 if k=='R' else .025),True)
def back(t,wash):
    f=Frame()
    f.twist={}
    def effort(x):
        if not wash:return O
        return curve(x,[(0,0,0,0),(6,0,0,0),(19,2.1,-2.2,1.2),(54,2.5,-2.6,1.3),
                        (68,2.2,-2.3,1.2),(81,1.8,-.5,.1),(89,1.4,1.1,-1.8),
                        (103,3.4,3.0,-3),(108,3.4,2.8,-3.2),(113,1.4,.93,-1.3),(117,0,0,0),(150,0,0,0)])
    def attitude(t0,amount,base):
        tilt,turn,side=amount*effort(t0)
        return yaw(turn)@pitch(base+tilt-.82*amount*pulse(t0))@lean(side)
    hip=pitch(-7)
    spine=attitude(t,.53,9)
    chest=attitude(t-2,1,21)
    # Head inclined toward the work, never following the individual circles
    hdir=curve(t,[(0,0,0),(71,0,0),(83,-2,.2),(94,-6,-4),(101,-9,-2),(110,-10,2),(120,-10,2),(150,-10,2)]) if wash else [0,0]
    hd,extra=hdir
    nod=2*pulse(t-5)
    neck=yaw(hd*.57)@pitch(31+.55*nod+extra*.6)
    head=yaw(hd)@pitch(44+nod+extra)
    f.trunk(v(0,0,.095),hip,spine,chest,neck,head)
    anchor(f)
    return f
def seated(f,t):
    for k,s in sides.items():
        b=pulse(t-3-(s==1))
        G=v(.069*s,.251 if s==1 else .263,.231 if s==1 else .218)
        M=rollhand(k,-s*55,10,s*10)
        hand(f,k,G,M,22 if s==1 else 26,v(.6*s,-1,-.27),5,-4+1.2*b)
def bowl(t):
    # attachment at the side of the lip. Axial roll and the arc across
    # the table have different eases.
    x,y,z=curve(t,[(0,0,500,395),(81,0,500,395),(86,-4,503,417),(93,-30,516,485),
                   (96,-47,523,495),(98,-62,529,495),(103,-91,544,449),
                   (105,-97,548,419),(108,-100,550,395),(150,-100,550,395)])
    roll,az=curve(t,[(0,0,0),(82,0,0),(87,14,1),(93,62,6),(98,116,15),
                     (102,161,24),(105,180,29),(108,180,30),(150,180,30)])
    return .001*v(x,y,z),yaw(az)@lean(-roll)
OFFSET=v(-.063,-.096,0)
def washing(f,t):
    # Left. Block the rim contact through frame 111.
    B,R=bowl(t)
    L=B+R@OFFSET
    # As the weight comes off the table the fingers roll under the rim.
    # The attachment frame stays on the porcelain through the change in grip.
    side=curve(t,[(0,14),(81,14),(94,4),(98,4),(108,12),(111,12),(123,0),(150,0)])[0]
    L=L+.001*side*Z
    M=R@rollhand('L',12,-4,23)
    if t>=111:
        L=B+R@OFFSET+.012*Z
        L=.001*curve(t,[(110,*L*1000),(111,*L*1000),(114,-107,413,437),
                             (116.6,-141,419,455),(119.6,-198,453,427),(122,-227,469,402.5),(123,-230,470,400),(150,-230,470,400)])
        az,drop,roll=curve(t,[(110,18,4,-157),(111,18,4,-157),(115,32,-4,-113),
                              (118.5,28,4,-49),(121.5,17,1,-6),(123,15,0,0),(150,15,0,0)])
        M=rollhand('L',az,drop,roll)
    curl=curve(t,[(0,19),(108,19),(111,0),(115,-14),(119,-5),(123,0),(150,0)])[0]
    pole,down,reach,lift=curve(t-1,[(0,.75,-.68,13,-4),(74,.75,-.68,13,-4),(84,.75,-.68,13,-4),
                        (94,.79,-.65,14,-3),(102,.8,-.64,16,-3),(109,.8,-.64,16,-3),
                        (116,.89,-.48,14,-3.5),(121.5,.82,-.28,12,-6),(150,.82,-.28,12,-6)])
    hand(f,'L',L,M,curl,v(-pole,-1,down),reach,lift+1.25*pulse(t-3))
    # The socket follows the rim while held, then settles back to the palm.
    delta=-Z if t<=111 else M@rollhand('L',12,-4,23).T@Z
    f.d['gripL']=(f.pos('gripL')+.001*side*delta,f.rot('gripL'))
    # Right. Two circles with different durations and a small delay to the cloth.
    phase=curve(t,[(0,0),(12,0),(21,92),(28,178),(34,264),(40,360),
                   (48,455),(55.5,546),(62,640),(69,720),(81,720)])[0]
    u=radians(phase-13)
    az=-62+6*sin(u+.52)
    drop=38-5*cos(u-.2)
    roll=2+7*sin(u-.62)
    Q=v(.014+.020*cos(u),.495+.020*sin(u),.453+.003*cos(u+.34))
    if t>=69:
        keys=[(68,*Q*1000,az,drop,roll),(69,*Q*1000,az,drop,roll),(72.5,73,474,486,-51,26,5),
              (75.3,141,455,468,-32,13,4),(79,199,465,410,-17,2,1),(81,207,468,400,-16,0,0),(150,207,468,400,-16,0,0)]
        p=curve(t,keys);Q=.001*p[:3];az,drop,roll=p[3:]
    curl=curve(t,[(0,5),(68,5),(74,11),(81,0),(150,0)])[0]
    pole,down,reach,lift=curve(t-1,[(0,1,-.174,15,-4),(68,1,-.174,15,-4),(74,.91,-.245,14,-4),
                                      (80,.9,-.21,11,-6),(150,.9,-.21,11,-6)])
    hand(f,'R',Q,rollhand('R',az,drop,roll),curl,v(pole,-.55,down),reach,lift+1.25*pulse(t-4))
def pose(name,t):
    wash=name=='wash'
    f=back(t,wash)
    (washing if wash else seated)(f,t)
    if 'cape1' in bones:drape(f,name,t)
    return f

cloth_names=('cape1','cape2','skirtF','skirtB')
def add_cloth():
    bone('cape1','chest',v(0,-.13,1.42),v(0,-.16,1.05))
    bone('cape2','cape1',v(0,-.16,1.05),v(0,-.18,.62))
    bone('skirtF','hips',v(0,.11,.98),v(0,.13,.55))
    bone('skirtB','hips',v(0,-.12,.98),v(0,-.15,.55))
def drape(f,name,t):
    # The pelvis is fixed. The front fold is spread along the sunward thigh.
    def follow(x):
        u=back(x,name=='wash')
        a=u.rot('chest')@Z
        return a[0],a[1]-sin(radians(21)),pulse(x)
    x,y,b=follow(t-3)
    x2,y2,b2=follow(t-4)
    def place(n,direction):
        u,A,B=bones[n]
        f.attached(n)
        r=unit(B-A);s=unit(direction)
        f.d[n]=(f.pos(n),about(np.cross(r,s),degrees(acos(np.clip(r@s,-1,1)))))
    def to_floor(n,x,z):
        f.attached(n)
        dz=f.pos(n)[2]-z
        l=norm(bones[n][2]-bones[n][1])
        return v(x,-sqrt(l*l-dz*dz-x*x),-dz)
    place('cape1',v(-.012-.4*x,-.51-.67*y,-1))
    place('cape2',to_floor('cape2',-.013-.24*x2,.009+.002*b2))
    place('skirtB',to_floor('skirtB',.015-.08*x,.005+.001*b))
    place('skirtF',yaw(65+3*x)@pitch(-11-.3*b2-4*y2)@Y)
