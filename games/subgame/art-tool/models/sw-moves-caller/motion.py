"""The Caller | acting controls
The first seven controls are absolute pitch, lean, twist and scale for
spine, chest, three throat sections, skull and horn. Length is a separate
control so a short neck can have a wide cross section. Palm IK and bind
frames come from the supplied rig.
"""
from asset import C,form
import numpy as np
from controls import X,Y,Z,I,v,rx,ry,rz,bones,Pose,sides

lengths={'notice':18,'call':138,'choke':42,'hurt':12,'open':66,'killed':48,'rise':27,'die':72}
chain=['spine','chest','neck1','neck2','neck3','head','horn','bell']
def curve(t,*keys):
    # monotone cubic with independent incoming/outgoing key spacing
    if t<=keys[0][0]:return keys[0][1]
    if t>=keys[-1][0]:return keys[-1][1]
    j=0
    while keys[j+1][0]<t:j+=1
    x,y=keys[j];b,c=keys[j+1]
    if t==x:return y
    if t==b:return c
    def slope(i):
        if i<=0 or i>=len(keys)-1:return 0
        a,m=keys[i-1];b,n=keys[i];c,p=keys[i+1]
        h=(n-m)/(b-a);k=(p-n)/(c-b)
        return 2*h*k/(h+k) if h*k>0 else 0
    u=(t-x)/(b-x)
    return y+u*u*(3-2*u)*(c-y)+u*(1-u)*(b-x)*((1-u)*slope(j)-u*slope(j+1))
def table(t,keys):
    return np.array([curve(t,*zip([k[0] for k in keys],values)) for values in zip(*(k[1:] for k in keys))],float)
def lag(t,keys,delays):
    return np.array([curve(t-d,*keys) for d in delays],float)
def spread(x):
    if np.isscalar(x):return np.full(8,x,float)
    return np.array(x if len(x)==8 else [*x,x[-1]],float)
class Player(Pose):
    def attach(self,n,rot=None,scale=1.,extra=None):
        if n.startswith('arm'):
            extra=X*sides[n[-1]]*max(0,self.parts['chest'][2]-1.24)*125
        super().attach(n,rot,scale,extra)
class Act:
    def __init__(self):
        self.pitch=spread(0);self.lean=spread(0);self.yaw=spread(0);self.scale=spread(1)
        self.length=np.zeros(3) # axial offset relative to uniform scale
        self.slide=self.coat=self.flare=self.grip=self.fold=0
        self.dangle=np.zeros(2);self.wrist=np.zeros((2,3));self.roll=np.zeros(2)
        self.pole=np.zeros(2)
    def pose(self):
        p=Player()
        p.attach('hips',extra=-Y*self.slide)
        for i,n in enumerate(chain):
            q=rz(self.yaw[i])@ry(self.lean[i])@rx(self.pitch[i])
            extra=None
            if 3<=i<=5:
                parent=bones[n][0]
                extra=p.parts[parent][1]@(bones[n][1]-bones[parent][1])*self.length[i-3]
            if i==2:
                # Pivot at the top, inside the stiff collar
                extra=(p.parts['chest'][1]-q)@v(0,-8,79)
            p.attach(n,q,self.scale[i],extra)
        p.attach('coat',rx(self.coat),extra=Z*(self.slide*.049))
        for i,(k,s) in enumerate(sides.items()):
            for part in ('leg','shin','foot'):
                n=part+k;p.parts[n]=(bones[n][1],I,1.)
            # Palms are solved in the knee frame, including while the seat slides
            d=self.dangle[i]
            target=bones['hand'+k][1]+v(5*s,3,-5)*self.grip+(v(-16,-22,32) if i==0 else v(0,-1,0))*self.fold
            swing=4*d*(1-d)
            target=target*(1-d)+v(s*252,-290,329)*d+v(72*s,-26,91)*swing+self.wrist[i]
            p.elbow(k,target,self.flare+self.pole[i]+47*d)
            a,q,h=p.parts['hand'+k]
            p.parts['hand'+k]=(a,rz(s*(3*self.grip-(29 if i==0 else 3)*self.fold+4*d))@rx(1.3*self.grip+(-23 if i==0 else -.5)*self.fold+22*d+self.roll[i]),1.)
        p.attach('fingersR',p.parts['handR'][1]@rx(-13+14*self.grip+10*self.fold+11*self.dangle[1]))
        return p
def notice(t):
    a=Act()
    # Look up before the weight of the speaking trumpet follows
    a.pitch=table(t,[(0,0,0,0,0,0,0,0,0),(2,1,1,2,1,3,1,2,1),
        (4,-1,-2,1,2,-6,-17,-2,0),(6,-2,-4,-4,-7,-11,-16,-18,-14),
        (8,-2,-4,-5,-7,-9,-12,-23,-24),(11,-1,-3,-3,-6,-7,-12,-18,-19),
        (13,0,-2,-2,-4,-6,-11,-17,-17),(17,0,0,0,0,0,0,0,0)])
    a.yaw=spread([0,1,3,6,10,12,5,3])*curve(t,(0,0),(2.5,-1),(5,.25),(9,-.05),(13,0))
    a.lean=spread([0,1,3,6,5,4,3])*curve(t,(0,0),(3,-1),(7,.7),(11,.45),(17,0))
    a.scale+=lag(t,[(0,0),(5,1),(9,.85),(12,.9),(16,0)],[0,0,0,1,1,1,1,1])*[0,.085,.05,.035,.03,0,0,.08]
    a.grip=curve(t,(0,0),(3,-.08),(7,1),(11,.89),(13,.94),(17,0))
    a.flare=curve(t,(0,0),(6,39),(11,26),(16,0))
    return a
def call(t):
    a=Act()
    # Three ratcheted pulls, then a held, locked-in compression.
    pull=[(0,0),(3,-.028),(10,.34),(14,.327),(22,.68),(26,.664),(32,.973),(44,1),(45,1)]
    inhale=lag(t,pull,[0,1,2,3,4,5,6,7])
    if t<=45:
        a.pitch=inhale*[-4,-7,11,21,30,38,56.15,56.15]
        a.lean=inhale*[0,1,2,-4,-6,-4,0,0]
        a.yaw=inhale*[0,-1,-2,3,5,3,2,2]
        a.scale+=inhale*[0,.50,.22,.20,.01,0,0,-.11]
        a.length=inhale[2:5]*[-.66,-.66,-.17]
        a.grip=curve(t,(0,0),(8,.81),(15,.72),(22,.94),(27,.90),(38,1))
        a.flare=inhale[2]*63
        a.coat=1.2*inhale[3]
        return a
    # The snap is led by the sternum. The horn trails it through the arc.
    a.pitch=table(t,[
        (45,-4,-7,11,21,30,38,56.15,56.15),
        (46,-8,-12,1,10,20,27,42,45),
        (47,-9,-14,-4,-5,-19,-34,-28,-24),
        (48,-7,-11,0,-9,-44,-93,-112,-112),
        (50,-4,-6,3,-12,-51,-100,-119,-120),
        (54,0,-2,6,-5,-35,-88,-110,-108),
        (60,-3,-5,0,-16,-47,-94,-113,-114),
        (64,2,2,10,1,-28,-79,-105,-104),
        (69,-4,-6,3,-8,-39,-90,-110,-110),
        (74,-2,-5,-3,-16,-45,-96,-115,-115),
        (78,0,1,1,-11,-42,-93,-112,-112),
        (81,5,8,14,10,-14,-70,-98,-103),
        (85,10,15,26,33,25,-4,-15,-19),
        (89,13,18,27,58,72,48,37,32),
        (95,14,17,15,54,89,76,64,64),
        (100,11,15,13,57,89,70,60,60),
        (108,12,16,14,57,90,73,63,63),
        (126,12,16,14,57.5,91.5,74,64,64),
        (129,4,9,12,48,86,69,60,61),
        (133,-2,-3,-4,2,21,26,36,39),
        (135,0,0,-1,-4,-6,-1,7,9),
        (137,0,0,0,0,0,0,0,0)])
    a.scale[1:]=table(t,[
        (45,1.5,1.29,1.28,1.22,1,1,.89),
        (48,1.46,1.28,1.24,1.18,1,1,1.65),
        (52,1.40,1.07,1,.98,1,1,1.29),
        (61,1.25,1.11,1.1,1.07,1,1,1.34),
        (65,1.31,1.03,.99,.97,1,1,1.21),
        (74,1.10,1.10,1.10,1.07,1,1,1.33),
        (78,1.05,1.06,1.09,1.1,1,1,1.34),
        (84,.85,.95,.92,.91,1,1,1),
        (94,.79,.94,.95,.94,1,1,.88),
        (101,.84,.96,.97,.96,1,1,.89),
        (126,.81,.95,.96,.95,1,1,.87),
        (133,1.05,1.02,1.01,1,1,1,.94),
        (137,1,1,1,1,1,1,1)])
    # Separate traveling crests. Leave the jaw rigid.
    wave=lag(t,[(49,0),(53,1),(59,.76),(62,0),(65,.15),(68,1),(72,.8),(75,0)],[0,1,3,5,7,7,7,7])
    a.scale+=wave*[0,.028,.64,.74,.50,0,0,.24]
    a.length=table(t,[(45,-.66,-.66,-.17),(46,-.43,-.46,-.18),(47,-.08,-.17,-.20),(48,0,0,0)])
    a.length-=wave[2:5]*[.48,.54,.23]
    a.lean=table(t,[(45,0,1,2,-4,-6,-4,0,0),(49,0,0,0,0,0,0,0,0),
          (55,0,-2,-5,-7,-5,-1,1,1),(62,0,1,2,3,4,3,1,1),(71,0,2,4,6,6,2,0,0),
          (80,0,0,0,-2,-4,-3,-2,-2),(92,1,2,3,3,2,-4,-5,-5),(103,0,1,1,2,2,-6,-7,-7),
          (126,0,1,1,2,2,-6,-7,-7),(137,0,0,0,0,0,0,0,0)])
    a.yaw=spread([0,-1,-2,3,5,3,2])*curve(t,(45,1),(48,0),(80,0),(89,-1.3),(100,0),(127,0),(132,1),(137,0))
    a.grip=curve(t,(45,1),(74,.9),(83,.4),(95,.04),(126,0),(131,.6),(137,0))
    a.flare=curve(t,(45,63),(49,76),(54,46),(62,52),(67,35),(74,42),(84,30),(95,22),(126,20),(131,15),(137,0))
    a.coat=curve(t,(45,1.2),(50,-1),(60,1),(77,0),(96,2),(135,0))
    return a
def choke(t):
    a=Act()
    b=call(33)
    a.pitch=table(t,[(0,*b.pitch),(1,-3,-4,6,20,26,33,47,47),
        (3,-8,-15,-10,8,17,24,39,42),(5,-6,-12,-16,-25,-22,-10,6,10),
        (8,6,9,5,7,-2,-21,-25,-23),(10,8,12,10,18,20,5,-3,-5),
        (12,2,5,3,5,14,8,19,22),(14,5,10,6,13,24,13,14,11),
        (19,14,19,16,48,73,61,63,62),(21,11,15,12,43,70,60,59,60),
        (24,15,17,14,50,75,65,66,66),(30,9,13,14,38,52,47,45,45),
        (34,8,11,10,33,47,42,41,41),(39,-1,-1,-2,2,5,9,12,14),(41,0,0,0,0,0,0,0,0)])
    st=curve(t,(0,1),(2,.72),(6,0))
    a.scale=1+(b.scale-1)*st
    a.length=b.length*st
    gasp=lag(t,[(0,0),(1,0),(4,1),(8,.1),(10,.75),(13,.3),(17,.91),(20,.66),(23,1),(27,.68),(34,.56),(39,-.11),(41,0)],[0,0,1,2,2,1,0,0])
    a.scale+=gasp*[0,-.16,.06,.04,.03,0,0,-.25]
    a.length-=gasp[2:5]*[.14,.22,.22]
    bend=lag(t,[(0,0),(4,.14),(8,-.28),(10,-.15),(17,1),(20,.91),(22,.99),(27,.70),(32,.67),(38,-.11),(39,0)],[0,0,1,1,2,2,2,2])
    a.lean=b.lean*st+bend*[-3,-6,-16,-34,-31,-14,5,5]
    a.yaw=b.yaw*st+bend*[-2,-8,-7,-6,-3,-6,-8,-8]
    a.grip=curve(t,(0,b.grip),(5,1),(10,.25),(20,.02),(33,.4),(41,0))
    a.flare=curve(t,(0,b.flare),(5,90),(9,44),(15,43),(23,49),(32,37),(40,0))
    a.coat=b.coat*st
    a.wrist[1]=v(-27,1,61)*curve(t,(0,0),(10,0),(17,.96),(21,.85),(24,.64),(31,.1),(36,0))
    return a
def hurt(t):
    a=Act()
    jolt=lag(t,[(0,0),(2.6,1),(4,.94),(6,.89),(9,-.06),(10,0)],[0,.3,.7,1,1.25,1.5,1.8,2])
    a.pitch+=jolt*[-6,-9,8,22,23,13,20,20]
    a.lean+=jolt*[-1,-3,-6,-11,-14,5,4,4]
    a.yaw+=jolt*[0,-4,-9,-13,-16,-15,-12,-12]
    a.scale+=jolt*[0,.17,.18,.12,-.04,0,0,-.19]
    a.length-=jolt[2:5]*[.72,.69,.21]
    a.flare=jolt[3]*67;a.grip=jolt[4]
    return a
def loose(t):
    a=Act()
    # Hesitate on the seat, then let each hand lose its purchase separately.
    slide=[(0,0),(7,-.025),(15,.17),(21,.19),(38,.93),(45,1.03),(54,.994),(64,1)]
    a.slide=63*curve(t,*slide)
    a.coat=curve(t,(0,0),(7,-.2),(18,1),(21,.35),(37,3),(49,-1),(57,.5),(65,0))
    shift=lag(t,[(0,0),(6,-.12),(19,.38),(24,.33),(40,1),(52,.92),(58,.96),(63,.96)],[0,1,2,4,6,8,10,11])
    lean=lag(t,[(0,0),(10,.08),(17,-.05),(33,.71),(48,1.08),(54,.96),(59,1)],[0,1,2,3,4,5,6,7])
    a.lean=lean*[-2,-3,-26,-42,-49,-22,-16,-16]
    a.yaw=lean*[-1,-2,-6,-9,-12,-20,-23,-23]
    a.pitch=shift*[3,-4,5,14,19,25,28,29]+lag(t,[(0,0),(8,.24),(17,-.29),(30,1),(37,.81),(49,-.23),(56,0)],[0,2,3,4,5,6,7,8])*[9,14,11,12,9,5,2,2]
    a.scale-=shift*[0,.05,.035,.04,.02,0,0,.11]
    a.dangle=lag(t,[(0,0),(12,0),(17,.05),(22,.38),(29,.44),(41,1.017),(47,.967),(53,1.01),(58,1)],[0,5])
    a.flare=curve(t,(0,0),(10,26),(17,54),(22,85),(34,40),(43,13),(57,18),(64,17))
    a.roll=lag(t,[(0,0),(13,0),(23,-17),(32,-13),(42,-20),(49,8),(55,-2),(60,0)],[0,4])
    return a
def killed(t):
    a=loose(66)
    # A straight thrust at frame 18, resistance, release at 31.5.
    a.pitch+=table(t,[(0,0,0,0,0,0,0,0,0),(14,1,1,2,2,3,4,5,5),
        (16,1,1,1,2,3,4,4,4),(17,-2,-5,0,1,3,4,4,4),
        (18,-15,-24,-14,-6,0,3,4,4),(20,-18,-28,-40,-35,-26,-14,0,2),
        (23,-16,-26,-32,-40,-52,-55,-47,-43),(26,-16,-25,-25,-27,-36,-43,-49,-49),
        (30,-16,-25,-25,-24,-27,-31,-32,-33),(31.5,-16,-25,-24,-24,-27,-31,-32,-33),
        (35,10,20,13,0,-15,-26,-30,-31),(38,17,26,22,29,33,25,19,18),
        (43,13,19,20,28,40,40,43,43),(47,14,21,23,31,41,40,40,40)])
    shock=lag(t,[(0,0),(16,0),(19,1),(22,.8),(31.5,.8),(35,-.29),(40,-.17),(44,-.18)],[1,0,1,2,3,3,4,4])
    slump=lag(t,[(0,0),(31.5,0),(38,1.12),(42,.94),(45,1)],[0,0,1,1,2,2,3,3])
    a.scale+=shock*[0,.07,.06,.04,.03,0,0,.14]-slump*[0,.10,.01,.02,.04,0,0,.04]
    a.lean+=shock*[-2,-4,-5,-6,-9,-12,-9,-9]+slump*[3,6,5,11,15,17,18,18]
    a.yaw+=shock*[0,2,5,5,-1,-6,-9,-9]+slump*[0,3,7,6,7,11,14,14]
    a.coat=curve(t,(0,0),(17,0),(22,-1),(30,-.2),(38,3),(46,1))
    a.flare+=curve(t,(0,0),(16,0),(21,38),(31,16),(37,41),(46,8))
    a.roll+=lag(t,[(0,0),(18,0),(23,16),(29,4),(33,4),(38,-14),(43,3),(47,1)],[1,0])
    a.pole[0]-=shock[1]*38
    a.wrist+=shock[1]*v(0,0,86)+slump[3]*v(0,-25,-8)
    return a
def rise(t):
    a=killed(48)
    b=lag(t,[(0,1),(2,1.04),(8,.56),(11,.45),(16,-.075),(20,.021),(22,0)],[0,1,1,2,3,3,4,4])
    a.pitch*=b;a.lean*=b;a.yaw*=b
    a.scale=1+(a.scale-1)*b
    a.slide*=curve(t,(0,1),(3,1),(13,-.027),(19,0))
    a.coat=curve(t,(0,1),(5,0),(11,-1),(19,.6),(25,0))
    a.flare=curve(t,(0,a.flare),(5,37),(12,80),(17,48),(25,0))
    a.dangle=lag(t,[(0,1),(2,1),(8,.41),(12,.32),(18,.025),(21,0)],[2,0])
    a.roll=lag(t,[(0,1),(2,1),(9,-18),(15,-10),(21,1),(24,0)],[1,0])
    a.wrist*=b[5]
    a.pole*=b[3]
    return a
def die(t):
    a=Act()
    # The bell offers one last word. A careful folding of the hands.
    hope=lag(t,[(0,0),(4,-.10),(11,.91),(15,.84),(18,1),(25,.06),(29,-.04),(33,0)],[0,1,2,3,4,5,6,7])
    a.pitch+=hope*[-2,-5,0,-8,-23,-36,-49,-49]
    a.scale+=hope*[0,.105,.07,.06,.03,0,0,.43]
    a.fold=curve(t,(0,0),(14,0),(19,0),(31,1.03),(34,1),(42,1))
    a.wrist[0]=v(6,-9,33)*curve(t,(0,0),(16,0),(24,1),(32,0))
    a.flare=curve(t,(0,0),(9,17),(19,13),(29,0),(38,8),(47,26),(56,34),(62,38))
    sigh=lag(t,[(0,0),(20,0),(29,.91),(36,1),(43,.94),(53,.36),(61,.27),(65,.29)],[0,1,2,3,4,5,6,7])
    a.pitch+=sigh*[5,8,10,21,31,29,34,34]
    a.scale-=sigh*[0,.082,.06,.05,.03,0,0,.11]
    tip=lag(t,[(0,0),(13,-.04),(23,.025),(31,.19),(38,.34),(47,.78),(50,1),(55,.36),(59,.22),(63,.29),(65,.26)],[0,1,2,3,4,5,6,7])
    a.lean+=tip*[6,10,17,24,27,20,16,16]
    a.yaw+=tip*[1,2,4,8,12,14,10,10]
    ground=spread(curve(t,(50,0),(60,1),(63,.91),(67,1)))
    a.pitch+=ground*[-3,0,1,0,-8,-12,-16,-16]
    a.lean+=ground*[5,7,2,-7,-11,-5,-1,-1]
    a.yaw+=ground*[0,0,0,0,0,3,4,4]
    a.coat=curve(t,(0,0),(15,-.6),(32,1.7),(43,1),(53,-3),(59,2),(64,-.2),(69,0))
    # The shoulder takes the weight first. The hollow rim follows and rocks twice.
    a.lean+=spread([0,0,.13,.27,.34,.34,.46])*curve(t,(51,0),(59,-5),(61,-3),(62.6,8),(65,-1),(67,-1),(70,.41),(72,.24))
    a.yaw+=spread([0,0,.02,.08,.13,.5,.86])*curve(t,(50,0),(61,-4),(63,5.9),(65,.5),(67,-.7),(70,.2),(72,.14))
    a.pole[0]+=curve(t,(52,0),(60,7),(62,6),(68,6))
    p=a.pose()
    # Once the soles leave the floor the boots settle together, after the hip.
    for k,s in sides.items():
        drop=curve(t-(k=='R'),(44,0),(51,.12),(58,.42),(62,.83),(65,.91),(70,1))
        q=ry((-24.5 if k=="L" else -18)*drop)@rx((-4 if s==1 else -9)*drop)
        p.attach('shin'+k,q)
        p.attach('foot'+k,q@rx(10*curve(t,(49,0),(61,.26),(64,1),(69,.8),(72,.84))))
    # Roll about the seat edge onto the side. The legs leave only with the fall.
    angle,dx,dz=table(t,[(38,0,0,0),(43,4,26,11),(47,12,73,42),(50,23,140,75),(53,38,240,86),
                      (56,57,368,57),(59,79,547,-12),(61,90,641,-98),(63,88,666,-88),(67,90,670,-97),(71,90,670,-97)])
    rot=ry(angle)
    pivot=bones['hips'][1]
    for n,(q,r,h) in p.parts.items():
        if n=='root':continue
        p.parts[n]=pivot+v(dx,0,dz)+rot@(q-pivot),rot@r,h
    # Both tails share one bone. Let them fold towards the shins on contact.
    fall=curve(t,(56,0),(60,.12),(65,.86),(68,.94),(72,1))
    if fall>0:
        q,r,h=p.parts['coat']
        fold=r@ry(-18*fall)@rx(11*fall)
        sc=1-.20*fall
        # Use the outside edge of the hanging panel as a floor constraint.
        edge=np.array([[264,209,6],[235,201,6],[261,133,47],[272,-74,128]])-bones['coat'][1]
        ground=min(0.,(q[2]+sc*(edge@fold[2])).min())
        p.parts['coat']=q-ground*Z-15*fall*X,fold,sc
    return p

def pose(name,t):
    if t==0 and name not in ('killed','rise','choke') or t==lengths[name] and name in ('notice','call','hurt','choke','rise'):
        return C.idle(0)
    if name=='die':return die(t)
    if name=='open':return loose(t).pose()
    return globals()[name](t).pose()
