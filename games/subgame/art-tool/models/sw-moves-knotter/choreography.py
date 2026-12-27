"""Knotter acting controls. Angles are in degrees, stations in frames and mm.
The rig is the one in refs/motion.py. The contact points are absolute, except
during the rolls where all handles share a moving support frame.
"""
from source import *
lengths={'notice':24,'noose':66,'slap':51,'pulls':36,'hurt':18,'open':66,'killed':48,'rise':33,'die':90}

def blend(R,Q,u):
    a=Q@R.T
    ax=v(a[2,1]-a[1,2],a[0,2]-a[2,0],a[1,0]-a[0,1])
    return rot(ax,u*np.degrees(atan2(np.linalg.norm(ax),np.trace(a)-1)))@R
def ramp(t,a,b):
    x=min(max((t-a)/(b-a),0),1)
    return x*x*(3-2*x)
def one(t,*keys):return curve(t,keys)[0]

class Acting(Pose):
    def chain(self,n,q,target,pole):
        super().chain(n,q,target,pole)
        # Keep a little of the turning ribcage in the sleeve twist.
        if n.startswith('arm') and hasattr(self,'frame'):
            k=n[-1];F=self.frame
            for name in [n,q]:
                a,R=self.d[name]
                d=tip(name)-joint(name)
                self.d[name]=(a,swing(F@d,R@d)@F)
    def base(self,t,keys,look=None,late=2,ball=3):
        # hip travel, yaw / pitch / bank at pelvis, lumbar, ribs, chin.
        def body(d):return curve(t-d*(1-ramp(t,keys[-1][0]-8,keys[-1][0])),keys)
        h=body(0)
        hip=euler(*h[3:6]);sp=euler(*body(late*.5)[6:9])
        ch=euler(*body(late)[9:12])
        if keys[-1][0] in (18,36):
            sp=blend(sp,ch,.84)
            hip=blend(hip,ch,.54)
        b=euler(*body(late+ball)[9:12])
        face=body(late+1.5)[12:15] if look is None else curve(t,look)
        self.body(mm(*h[:3]),hip,sp,ch,blend(ch,euler(*face),.53),euler(*face),blend(ch,b,min(.48,.047/max(np.linalg.norm(ch-b),.01))))
        self.frame=turn(body(late)[9])
        # Keep the rapid turn of the face with the base of the neck.
        if np.linalg.norm(ch-euler(*face))>.64:
            faceR=blend(ch,euler(*face),.64/np.linalg.norm(ch-euler(*face)))
            self.child('neck',blend(ch,faceR,.53));self.child('head',faceR)
    def planted(self,pole=(.378,-1,1.16)):
        for k,s in sides.items():self.leg(k,pole=v(s*pole[0],*pole[1:]))
    def hands(self,k,t,keys,local=I,offset=0,twist=None,pole=None,d=None):
        s=sides[k]
        x,y,z,yaw,di,roll,c,f,lift,reach=curve(t,keys)
        # Separate sets of tendons for the thumb and first strand.
        digits,ends=grasp(k,c,f) if d is None else d
        wrist=mm(s*x,y,z)
        self.arm(k,local@wrist+offset,local@euler(-s*yaw,di,-s*roll) if twist is None else twist,
              pole=local@v(s*1.07,0,-.60) if pole is None else pole,lift=lift,reach=reach,digits=digits,ends=ends)
    def settle(self,R,origin=H,height=0):
        for n in self.d:
            if n!='root':self.d[n]=(R@(self.pos(n)-origin)+origin,R@self.r(n))
        bottom=deformed(m,self)[:,2].min()
        self.shift(Z*(height-bottom))
    def twist(self,n,amount):
        self.d[n]=(self.pos(n),self.r(n)@rot(tip(n)-joint(n),amount))
    def shift(self,d):
        for n in self.d:
            if n!='root':self.d[n]=(self.pos(n)+d,self.r(n))

base=(0,47,285,0,0,0,.131,-.178,.044,.351,-.51,.119,-4.086,-.248,.568)
initial={'R':(407,-536,435,15.124,-21.281,2.386,0,0,1.5,5),
         'L':(405.88,-540.57,428.28,21.496,-22.969,4.659,0,0,1.5,5)}
def grasp(k,c,f):
    x,y=((1.4214,7.5763) if k=='R' else (1.072,5.0004))
    return ((x*.6+c*.62,x+c,y/1.33*.83+c*.88),(x*1.2+f*.7,y*.8+f*.81,y+f))
def acting(t,keys,k='R'):return [(0,*initial[k]),*keys,(t,*initial[k])]
def pulse(t,keys,T):return [(0,*base),*keys,(T,*base)]

def notice(t):
    p=Acting()
    # Hands continue as the eyes catch, palms arrest at two different heights.
    p.base(t,pulse(t,[(5,-5,38,273,0,2,0,-2,1,0,-3,2,-2,0,0,0),
                    (10,4,64,325,1,-5,0,3,-7,1,4,-9,2,0,0,0),
                    (15,4,59,322,1,-4,0,3,-7,1,4,-8,2,0,0,0)],24),
           [(0,*base[-3:]),(3,5,7,-6),(7,1,-11,4),(9,0,-9,3),(17,0,-8,3),(24,*base[-3:])],late=1.5)
    p.planted()
    p.hands('R',t,acting(24,[(4,363,-606,554,42,-38,14,14,19,3,10),
        (7,384,-604,601,47,-41,18,20,24,4,10),(16,384,-604,601,47,-41,18,20,24,4,10)]))
    p.hands('L',t,acting(24,[(4,392,-553,380,35,-21,5,9,9,1,8),
        (6,383,-557,367,40,-25,7,14,13,1,8),(16,383,-557,367,40,-25,7,14,13,1,8)],'L'))
    return p

def noose(t):
    if 28.8<t<36:
        t=one(t,(26,26),(28.8,28.8),(30.8,30.54),(31.2,31.03),(31.5,31.5),(31.85,32.05),(32.3,32.49),(34,34.08),(36,36),(37,37))
    p=Acting()
    tall=(6,5,787, -4,-16,1, -7,-22,2, -6,-17,3, 9,-8,0)
    p.base(t,pulse(t,[(2,19,48,283,-2,2,3,-4,3,3,-6,4,3,-3,5,2),
        (7,28,38,597,-4,-9,3,-9,-14,5,-13,-12,7,0,-17,5),
        (12,*tall),(23,-14,7,796,-6,-17,0,-10,-23,-2,-6,-17,-3,8,-6,-2),
        (28,-26,0,789,-8,-17,-1,-12,-23,-4,-7,-17,-3,8,-5,-3),
        (31.5,-25,-120,582,6,-7,-4,9,0,-4,13,7,-3,0,5,0),
        (36,-7,-100,406,4,0,0,6,7,0,9,12,0,2,6,0),
        (42,-7,-73,396,4,0,0,6,5,0,9,10,1,0,-5,-1),
        (50,-11,-63,389,4,1,0,5,6,0,8,11,1,0,-7,-1),
        (57,8,47,329,2,-2,0,3,0,0,5,-3,0,-3,-8,2)],66),late=1.2,ball=2.8)
    p.planted()
    p.hands('L',t,acting(66,[(5,486,-475,530,6,-10,-12,8,12,2,9),
        (11,517,-393,830,-22,9,-14,9,14,0,12),
        (19,512,-371,814,-25,12,-15,12,25,-2,13),
        (28,538,-362,834,-26,7,-14,7,19,0,12),
        (31,579,-558,769,-39,0,-13,3,10,1,14),
        (35,718,-354,530,-60,-6,-21,0,3,3,8),
        (40,649,-396,382,-39,-12,-7,0,-4,2,2),
        (51,602,-399,349,-22,-12,-3,4,1,1,4),
        (59,442,-528,445,11,-22,4,13,17,2,8)],'L'))
    # An off-axis wheel; the palm describes a smaller orbit than the hanging ends.
    def spin(t):
        u=one(t,(0,-128),(6,-82),(15,278),(22.8,638),(28.8,998),(31.5,1092),(36,1115))
        a=radians(u);l=radians(u-47)
        w=v(-.303+.156*cos(a),-.325+.136*sin(a),1.578+.036*sin(a-.4))
        R=bank(41*cos(l)-6)@pitch(37*sin(l)-112)
        return w,R
    inc=ramp(t,3.5,7.8)*(1-ramp(t,28.8,31.5))
    keys=acting(66,[(3,598,-514,808,-8,-61,-7,6,12,12,17),
          (6,484,-491,1280,-12,-93,-8,-2,-6,12,20),
          (10,270,-298,1500,0,-107,-4,-8,-11,17,21),
          (28.8,304,-423,1500,0,-112,-9,-9,-13,17,21),
          (30,365,-676,1391,8,-87,-10,-10,-13,16,22),
          (31.5,311,-972,974,13,-39,-7,-9,-14,5,21),
          (32.6,321,-987,746,13,-24,-6,-9,-11,3,22),
          (35,309,-976,678,8,-36,-4,0,-6,3,26),
          (39,339,-953,654,7,-34,-4,4,-2,4,25),
          (44,341,-950,656,10,-34,-6,5,4,5,23),
          (51,372,-944,653,9,-33,-5,7,6,4,22),
          (56,464,-645,578,21,-25,8,18,27,2,15),
          (62,469,-485,397,8,-18,-3,9,10,0,3)])
    x,y,z,a,b,c,h,f,l,r=curve(t,keys)
    w,R=spin(t)
    up=ramp(t,1,7)*(1-ramp(t,29,36))
    # The hand accelerates on a continuous swing across release, then
    # follows the ribs down. The last third of that arc is almost straight.
    wrist=mix(mm(-x,y,z),w,inc)
    if 28.8<t<35:
        r0=ramp(t,28.8,30.6)*(1-ramp(t,32,35))
        sweep=radians(one(t,(28.8,28),(30,40),(31,65),(31.5,84),(32,99),(33,102),(35,94)))
        reach=one(t,(28.8,.505),(30,.555),(31.4,.61),(35,.61))
        shoulder=p.r('chest')@turn(r)@bank(l)
        pivot=p.pos('chest')+p.r('chest')@(joint('shoulderR')-C)+shoulder@(joint('armR')-joint('shoulderR'))
        wrist=mix(wrist,pivot+v(-.132,-reach*sin(sweep),reach*cos(sweep)),r0)
    p.arm('R',wrist,blend(euler(a,b,c),R,inc),
          mix(v(-1.07,0,-.60),v(-1,-.46,-.12),up),l,r,*grasp('R',h,f))
    p.child('head',turn(15*ramp(t,25,30)*(1-ramp(t,31,36)))@p.r('head'))
    p.twist('armR',-23*ramp(t,3,7.6)*(1-ramp(t,7.6,10.5)))
    p.twist('foreR',-19*ramp(t,7,10)*(1-ramp(t,27,31)))
    return p

def slap(t):
    # Weight stays behind the elbow, then runs ahead through the hero line.
    t=one(t,(0,0),(16.8,16.8),(19.4,19.1),(20.6,20.54),(22.2,22.2),(26,26),(51,51))
    p=Acting()
    # Shoulder turn is 56 degrees past the pelvis on the held windup.
    p.base(t,pulse(t,[(5,37,51,395,-20,-6,3,-39,-10,6,-55,-10,7,-64,-10,4),
        (10,45,-8,496,-39,-8,3,-69,-10,4,-95,-11,6,-115,-4,7),
        (16.8,42,-11,489,-40,-8,3,-70,-10,4,-96,-12,6,-118,-5,7),
        (19,-32,-169,604,2,-3,1,13,-7,0,-14,-7,1,-3,-10,1),
        (20.7,-14,-195,600,23,-2,-2,54,-1,-3,65,-1,-4,71,-3,-5),
        (23,-22,-117,539,39,-3,-3,73,-5,-5,101,-3,-6,114,1,-3),
        (27,-47,-46,479,42,-5,-3,76,-8,-4,113,-7,-6,126,-1,-4),
        (33,-42,-25,485,38,-6,-3,70,-8,-5,103,-7,-7,114,4,-5),
        (39,-40,-21,471,37,-6,-3,69,-7,-5,102,-6,-8,112,6,-6),
        (45,-17,-51,495,9,-5,-2,21,-6,-2,32,-6,-4,28,-6,-4)],51),late=.85,ball=2.3)
    p.planted()
    q=ramp(t,18,20)*(1-ramp(t,22,24))
    p.child('neck',p.r('chest')@blend(p.r('chest').T@p.r('neck'),turn(12),q))
    p.child('head',p.r('chest')@blend(p.r('chest').T@p.r('head'),turn(16)@pitch(-7),q))
    use=ramp(t,0,4.8)*(1-ramp(t,43,51))
    F=blend(I,p.r('chest'),use)
    O=(p.pos('chest')-F@C)*use
    p.hands('L',t,acting(51,[(4,439,-514,864,-5,-21,-4,12,14,3,14),
        (11,453,-553,544,19,-37,-9,27,38,2,14),
        (17,451,-552,540,20,-37,-9,28,38,2,14),
        (21,568,-501,499,4,-25,-6,17,23,2,11),
        (25,705,-357,426,-30,-17,3,5,10,2,7),
        (32,634,-382,342,-35,-15,4,1,0,1,7),
        (40,604,-384,327,-36,-17,2,2,0,1,7),
        (47,498,-465,434,-5,-19,1,8,9,2,6)],'L'),F,O)
    keys=acting(51,[(4,618,-463,564,-21,-28,7,7,10,4,8),
        (9,648,-392,746,-45,-49,14,17,29,8,12),
        (12,615,-412,815,-61,-61,18,24,39,9,15),
        (16.8,613,-415,816,-62,-62,18,25,40,9,15),
        (18.5,700,-507,692,-60,-40,10,11,14,8,17),
        (19.8,482,-747,591,-34,-35,7,-6,-10,4,22),
        (20.5,310,-805,571,-18,-37,6,-10,-13,3,26),
        (21.5,264,-795,539,-3,-38,4,-9,-11,3,28),
        (23,246,-767,462,19,-37,2,-6,-8,3,26),
        (26,246,-724,349,26,-25,5,3,0,2,24),
        (31,313,-670,273,17,-23,7,6,8,2,21),
        (39,341,-651,291,13,-22,4,7,10,1,19),
        (44,357,-682,590,11,-18,6,11,16,5,16),
        (47,487,-559,601,9,-17,5,11,16,2,10)])
    x,y,z,yaw,di,roll,c,f,l,r=curve(t,keys)
    p.arm('R',F@mm(-x,y,z)+O,F@euler(yaw,di,roll),F@v(-1.07,-.1*use,-.6),l,r,*grasp('R',c,f))
    return p

def pulls(t):
    p=Acting()
    p.base(t,pulse(t,[(6,-22,2,344,1,-6,-2,4,-7,-3,7,-9,-5,3,-12,-1),
          (14,-49,109,441,-6,-19,-4,-11,-27,-6,-13,-29,-8,0,-10,-2),
          (19,-46,132,412,-7,-22,-4,-13,-30,-6,-16,-31,-8,2,-5,0),
          (26,-47,130,394,-7,-21,-4,-12,-30,-6,-15,-31,-8,2,-5,0),
          (31,-23,62,319,-2,-9,-1,-4,-15,-1,-6,-16,-1,3,-10,1)],36),late=1.3)
    p.planted()
    p.hands('R',t,acting(36,[(6,351,-664,724,35,-56,9,17,26,3,14),
        (11,370,-542,756,35,-62,10,27,53,2,15),
        (17,433,-338,642,35,-59,19,45,66,0,10),
        (21,467,-302,596,39,-57,21,46,74,-1,8),
        (27,469,-300,583,39,-57,21,46,74,-1,8),
        (32,417,-481,563,21,-45,10,18,18,0,7)]))
    p.hands('L',t,acting(36,[(7,351,-651,677,38,-40,9,18,31,5,15),
        (12,315,-547,782,43,-43,16,25,48,3,22),
        (18,166,-419,803,55,-46,21,40,61,0,28),
        (22,137,-429,807,61,-48,20,42,65,0,29),
        (27,141,-422,803,61,-48,20,42,64,0,29),
        (32,361,-537,712,40,-35,10,14,29,2,18)],'L'))
    return p

def hurt(t):
    p=Acting()
    p.base(t,pulse(t,[(3,31,126,438,5,-22,2,9,-25,4,14,-28,6,21,-33,12),
        (6,39,144,419,6,-27,4,12,-29,7,17,-32,9,26,-31,15),
        (10,32,102,304,5,-19,2,9,-20,5,10,-22,5,14,-14,9),
        (14,2,45,274,0,1,0,2,1,1,2,1,1,0,1,4)],18),late=1,ball=2.2)
    p.planted()
    for k,s in sides.items():
        a=1 if s>0 else 0
        p.hands(k,t,acting(18,[(3+a,469,-451,671-39*a,28,-47,7,2,-4,7,13),
            (6+a,234+63*a,-362-76*a,999-177*a,51,-81+8*a,28,20,19,10,19),
            (9+a,262+74*a,-457-43*a,965-125*a,47,-72+9*a,32,25,22,9,17),
            (13,427,-477,640-40*a,34,-46+5*a,15,18,30,5,16)],k))
    p.twist('armL',16*ramp(t,3,7)*(1-ramp(t,9,13)))
    return p

def down(t,mode='open'):
    p=Acting()
    # Common support transform links all three clips without a crossfade.
    a=t if mode=='open' else (66 if mode=='killed' else 66-t*2)
    def thrust(delay):
        if mode=='open':return 0
        if mode=='rise':return .46*(1-ramp(t,0,9))
        return one(t-delay,(0,0),(18,0),(20.5,.96),(31.5,1),(40,.46),(48,.46))
    hit=thrust(0)
    kick=thrust(1);hands=thrust(2);cord=thrust(3.5)
    sweep=0 if mode!='rise' else ramp(t,1,10)*(1-ramp(t,10,26))
    lean=one(a,(0,0),(9,-5),(16,12),(26,60),(32,79),(43,69),(59,71),(66,71))
    if mode=='rise':lean=one(t,(0,71),(4,76),(8,74),(17,31),(23,4),(26,-4),(33,0))
    lean-=hit*6
    relax=ramp(a,6,32)
    recoil=ramp(a,1,8)*(1-ramp(a,8,18))
    p.body(H+mm(9*relax,52*recoil,47*recoil),pitch(-3*recoil),pitch(-2*recoil+2*hit),
           euler(.351-.351*relax,-.51+1*relax+7*hit,.119),
           euler(-1.8+6*relax,1-5*relax+9*hit,4*relax),
           euler(-4.086+19*relax,-.248-12*relax+25*thrust(1)+19*sweep,.568+9*relax),
           pitch(1.3*(one(a,(0,0),(11,-1),(21,2),(30,1),(40,-1),(55,0)))+2*hit))
    for k,s in sides.items():
        d=0 if s<0 else 2
        b=ramp(a,14+d,31+d)
        move=one(a-d,(0,0),(13,0),(32,1.12),(44,.96),(60,1))
        ankle=joint('foot'+k)+mm(s*(154+17*s)*move,(-299-29*s)*move-133*kick-132*sweep,(-302+14*s)*move+78*kick+74*sweep)
        p.leg(k,ankle,euler(14*s*b,(-11+8*s)*move+13*kick+19*sweep,4*s*b),v((.378+.79*b-.10*sweep)*s,-1,1.16))
        e=a-d
        if mode=='rise':e=one(t,(0,66),(5,42),(13,23),(17,19),(25,5),(33,0))
        keys=[(0,*initial[k]),(9,489,-521,655-69*s,3,-48,-2,7,9,8,6),
          (17,621,-383,671-33*s,-26,-29,-9,1,-4,6,8),
          (25,738,-180,481,-61,-24,-8,0,-7,3,6),
          (35,629,103,248+21*s,-95,-29,-2,4,2,0,5),
          (48,592,143,222+20*s,-87,-34,-4,6,9,-3,2),
          (61,590,144,217+20*s,-87,-34,-4,6,9,-3,2)]
        x,y,z,u,h,j,c,f,l,r=curve(e,keys)
        p.arm(k,mm(s*(x+49*hands),y-28*hands,z+37*hands),euler(-s*(u+23*hands),h-5*hands,-s*j),
              mix(v(s*1.07,0,-.60),v(s*.34,-.30,-1),b),l,r,*grasp(k,c+16*cord,f+24*cord))
    p.twist('foreL',20*ramp(e,13,18)*(1-ramp(e,24,32)))
    p.twist('armL',-19*ramp(e,11,18)*(1-ramp(e,32,44)))
    if mode=='rise':p.twist('armL',-19*ramp(t,15,17.8)*(1-ramp(t,19,22)))
    R=pitch(-lean)
    p.settle(R)
    p.shift(Y*one(lean,(-6,0),(0,0),(15,.067),(40,.145),(71,.29),(80,.35)))
    for k,s in sides.items():
        if mode=='killed':continue
        # While the body rolls, convert back into its frame for the two-link solve.
        u=ramp(t,18,24) if mode=='open' else 1-ramp(t,13,18)
        if u>=1:continue
        foot='foot'+k
        ankle=mix(joint(foot),p.pos(foot),u)
        ankle[2]+=.071*4*u*(1-u)
        rotFoot=blend(I,p.r(foot),u)
        pole=mix(v(.378*s,-1,1.16),R@v((.378+.79*ramp(a-(0 if s<0 else 2),14,31)-.10*sweep)*s,-1,1.16),u)
        # Build the knee from the rolled pelvis, with its original twist.
        p.leg(k,ankle,rotFoot,pole)
        for n in ['leg'+k,'shin'+k]:
            jointPos,r=p.d[n];d=tip(n)-joint(n);p.d[n]=(jointPos,swing(R@d,r@d)@R)
    return p

def die(t):
    p=Acting()
    p.base(t,[(0,*base),(9,-9,38,264,0,2,0,0,4,1,0,5,3,2,6,2),
        (22,1,34,263,1,3,0,2,5,-1,4,8,-3,9,12,-3),
        (32,0,42,265,1,4,0,1,7,-1,1,11,-2,2,14,-4),
        (50,0,40,269,0,3,0,1,6,0,2,8,1,0,11,3),
        (59,0,44,260,0,4,0,0,7,1,0,10,2,0,14,4),
        (67,4,47,268,0,3,0,0,6,1,0,8,1,0,10,5),
        (80,4,47,268,0,4,0,0,7,0,0,10,0,0,14,3)],late=2)
    p.shift(mm(0,0,64*ramp(t,0,16)))
    p.planted()
    for k,s in sides.items():
        keys=[(0,*initial[k]),(8,562,-435,395,-8,-15,-9,5,6,1,-3),
           (17,486,-507,349-43*s,27,-22,9,9,18,0,7),
           (30,383,-618,404-96*s,66,-45,17,7,16,4,14),
           (36,392,-601,422-105*s,57,-52,21,12,18,5,15),
           (42,411,-595-81*s,437-19*s,49,-41,23,17,21,4,17),
           (48,388,-615,422+90*s,65,-44,14,19,32,4,17),
           (54,407,-605+10*s,397+61*s,71,-39,27,2,21,2,9),
           (60,390,-597+11*s,393+26*s,74,-40,30,1,20,2,8),
           (82,390,-597+11*s,393+26*s,74,-40,30,1,20,2,8)]
        p.hands(k,t,keys)
    theta=one(t,(0,0),(60,0),(65,9),(73,42),(81,84),(86,82),(90,82))
    rotback=one(t,(0,0),(60,0),(69,-12),(80,-39),(86,-42),(90,-42))
    R=pitch(-12*ramp(t,71,82))@bank(theta)@pitch(rotback)
    p.settle(R)
    pivot=m.p[m.marks['soleL'][3]]
    track=pivot-(R@(pivot-H)+H)
    p.shift(v(track[0],track[1],0))
    return p

def pose(name,t):
    if (t<=0 and name not in ('killed','rise')) or (t>=lengths[name] and name not in ('open','killed','die')):return start
    if name=='pulls':
        t=min(36,max(0,(t-.25)*36/35.5))
        if t==0 or t==36:return start
    p=down(t,name) if name in ('open','killed','rise') else globals()[name](t)
    u=1
    if name not in ('rise','killed'):u=min(u,ramp(t,0,2))
    if name not in ('die','killed','open'):u=min(u,ramp(lengths[name]-t,0,2))
    if u<1:
        for n in names[2:]:
            if n.startswith(('foot','leg','shin')):continue
            if name=='rise' and n not in ['spine','chest','neck','head','ball']:continue
            p.child(n,blend(start.r(n),p.r(n),u))
    return p
