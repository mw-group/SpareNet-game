"""The Underfloor / choreography in 30 Hz time. The stage's Z is height.
The control frames, skeleton, reach solver and joint pivots come from theatre.
"""
from theatre import *


lengths={'notice':18,'clutch':81,'clutch-hold':30,'hurt':13.5,
         'open':66,'killed':48,'rise':30,'die':90}
def keys(name):
    return sorted(set(np.arange(int(lengths[name])+1).tolist()+[lengths[name]]+
                      {'clutch':[22.5,23.5,24.25,24.5,24.75,25.25,25.5,28.5,79.5],'clutch-hold':[7.5],
                       'open':[2.5,4.5,6.5,7.5,8.5,9.5,10.5,11.5,12.5,13.5,14.5,15.5,16.5],'killed':[31.5]}.get(name,[])))

def ease(t,a,b):return ramp((t-a)/(b-a))
def bump(t,a,b,c):return ease(t,a,b)-ease(t,b,c)
def curve(t,*ks):
    # Shape preserving Hermite. Stop on a reversal, carry speed through a passing pose.
    if t<=ks[0][0]:return ks[0][1]
    if t>=ks[-1][0]:return ks[-1][1]
    i=next(j-1 for j,k in enumerate(ks) if k[0]>=t)
    def speed(i):
        if i==0 or i==len(ks)-1:return 0
        a,b,c=ks[i-1:i+2]
        v=(b[1]-a[1])/(b[0]-a[0]);w=(c[1]-b[1])/(c[0]-b[0])
        return 2*v*w/(v+w) if v*w>0 else 0.
    a,x=ks[i];b,y=ks[i+1];u=(t-a)/(b-a)
    return ler(x,y,ramp(u))+(b-a)*u*(1-u)*((1-u)*speed(i)-u*speed(i+1))
def path(t,*ps):
    return [curve(t,*zip([p[0] for p in ps],ys)) for ys in list(zip(*ps))[1:]]
def spread(f,k,angle=0):
    # The outer three rays share a base. Fan the two groups from the web.
    s=sides[k]
    for n,c in [('fingA',1),('fingB',-.65),('thumb',1.55)]:
        j=n+k
        orig=f.d[j][1]
        f.d[j]=f.d[j][0],orig@ry(s*c*angle)
        if n!='thumb':
            child=n+'2'+k
            f.follow(child,f.d[j][1]@orig.T@f.d[child][1])
# The resting four tips are in a relief in the positive-X joint.
def up(s):return rz(90*s)@ry(180)
def notice(t):
    if t<=3 or t>=17:return pose('listens')
    a=bump(t,3,12,17);b=bump(t,4,13,17)
    f=pose('listens')
    f.reach('L',X*(.174+.006*b+.009*bump(t,12,15,16.6))-Y*(.04-.052*a)-Z*(.357+.156*b),
            rx(10*bump(t,3,9,16))@up(1),16+2*a,
            bend=(0,25-27*bump(t,3,8,17.0)**.30,0,19-21*bump(t,3,7,17)**.30,-8))
    return f

def deck(f,top,tilt,dx,mid,angle,back=0,split=0):
    # Rotate each rigid board about its long arris. Heights are measured at top edges.
    for n,s in [('left',-1),('right',1)]:
        r=ry(-s*(tilt+split*s))
        f.d[n]=s*(.63+dx)*X+(top+split*s*.004)*Z-r@(.225*s*X+.02*Z),r
    r=rx(-angle)
    f.d['board']=Y*(.65+back)+Z*mid-r@(.65*Y+.02*Z),r
def basement(h,bank=0,nod=0):
    f=Stage();f.place(h-DECK)
    if bank or nod:
        for n,r in [('spine',ry(bank*.32)),('chest',ry(bank)),('neck',ry(bank)@rx(nod*.4)),('head',ry(bank*.36)@rx(nod))]:
            f.follow(n,r)
    return f

def floorcue(t):
    # middle back edge, front-up angle, outside lip, outside pitch, additional width
    return path(t,(1,.02,0,-.01,0,0),(9,.15,0,.15,0,.016),
                (18,.15,0,.30,36,.094),(21,.15,0,.30,36,.094),
                (22.5,.117,7,.322,36,.12),(24,.026,18,.335,32,.116),
                (27,.018,17,.33,31,.116),(29,.018,17,.33,31,.116),
                (36,.026,4,.181,10,.148),(42,.047,0,.112,1,.148),
                (49,.047,0,.105,0,.148),(60,.046,0,.09,0,.148),
                (68,.039,0,.085,0,.148),(73,.036,0,.08,0,.148),
                (75,.02,0,.08,0,.148),(79.5,.02,0,-.01,0,0))

def hands(t,k):
    # x, y, wrist height, outward pitch, pronation, sweep, A/knuckle,
    # A/tip, B/knuckle, B/tip, thumb, fan, elbow pole, forearm roll
    s=sides[k]
    start=(.174,-.04,-.357,0,0,0,0,25,0,19,-8,0,-15.642246,29) if s>0 else (.265,.02,-.57,0,0,0,0,0,0,0,0,0,-15.642246,29)
    load=(.274,.027*s,-.502,0,0,0,4,8,1,13,-5,3,-13,29)
    hit=(.221,.026*s,.005+.009*s,0,0,0,32,64,35,61,34,2,-14,29)
    tall=(.27,-.012*s,.17+.038*s,8,61,-9,18,41,11,30,12,8,84,-44)
    if s<0:
        seek=[(38,.259,-.16,.235,68,153,-28,8,29,16,19,3,10,75,-47),
              (41,.25,-.18,.151,91,180,-22,-2,5,-2,4,-8,12,90,-61),
              (44,.25,-.19,.145,91,180,-22,-2,4,-2,4,-8,11,90,-61),
              (48,.246,-.096,.24,72,168,1,5,26,11,21,1,14,87,-49),
              (55,.25,.147,.133,91,180,24,-2,4,-3,3,-7,11,90,-61),
              (58,.25,.157,.127,91,180,24,-2,4,-3,3,-7,10,90,-61),
              (64,.25,.069,.19,79,174,9,5,19,3,12,2,10,88,-57)]
    else:
        seek=[(36,.252,.14,.265,58,143,28,4,26,13,23,0,14,82,-42),
              (39,.252,.185,.206,80,174,29,4,11,4,11,-4,12,87,-58),
              (43,.252,.111,.264,69,167,3,10,23,8,26,2,14,83,-52),
              (48,.25,-.062,.141,91,180,-24,-3,5,-2,4,-8,14,90,-61),
              (51,.25,-.073,.139,91,180,-25,-2,3,-2,3,-8,12,90,-61),
              (59,.25,.085,.239,78,161,13,1,20,7,29,3,15,86,-53),
              (65,.25,.179,.122,91,180,22,-3,4,-2,4,-8,13,90,-61)]
    return path(t,(1,*start),(4,*((.183,-.035,-.398,0,0,0,0,1,0,1,-8,0,-15,29) if s>0 else start)),(9,.237,.02*s,-.485,0,0,0,0,4,0,8,-3,1,-15,29),
                 (17,*load),(21,*load),
                 (22.5,.268,.025*s,-.244,14,0,0,-4,-4,-3,1,-7,11,-13,29),
                 (23,.271,.023*s,-.103,15,0,0,-6,3,-5,5,-8,11,-14,29),
                 (24.25,.266,.023*s,-.012,9,0,0,9,18,5,16,6,9,-14,29),
                 (25.5,*hit),(28.5,*hit),(33,*tall),*seek,
                 (68,.25,.118*s,.215,65,154,13*s,12,25,4,24,3,10,86,-49),
                 (71,.257,.066*s,.124,22,71,5*s,9,22,11,15,2,7,80,-33),
                 (74,.24,.03*s,-.325,0,0,0,5,14,3,11,1,1,3,25),
                 (76,.211 if s>0 else .267,-.03 if s>0 else .02,-.53,0,0,0,0,5,0,6,-4,0,-15,29),
                 (78,*((.184,-.038,-.418,0,0,0,0,0,0,0,-8,0,-15,29) if s>0 else start)),(80,*start))
def arm(f,k,p,lift=16):
    s=sides[k];x,y,z,tilt,roll,sweep,a,b,c,d,e,fan,phi,tw=p
    # tip away from the seam, then turn over onto the boards
    # Tuck the elbow toward the seam as weight settles on the heel of the hand.
    brace=ease(tilt,55,86)*ease(sweep,-19,6)
    phi+=11*brace
    sweep-=brace*(max(0,sweep)*.9+10)
    tw+=14*brace
    M=rz(s*sweep)@up(s)@rx(-tilt)@rz(s*roll)
    if s>0:
        tw=max(tw,-52)
        if phi<70 and phi>0 and z<-.12:tw-=19*bump(phi,0,18,70)*ease(-z,.12,.2)
    pole=rz(s*phi)@(s*X)
    err=f.reach(k,s*x*X+y*Y+z*Z,M,lift,pole,tw,(a,b,c,d,e))
    spread(f,k,fan)
    return err
def act(t):
    if t<=1 or t>=80:return pose('listens')
    h,bank,nod=path(t,(1,-3.364,0,0),(13,-3.275,5,8),(18,-3.25,8,15),
              (21,-3.184,8,16),(23,-2.879,8,10),(24.5,-2.727,8,6),
              (28.5,-2.738,8,4),(34,-2.627,9,12),(44,-2.652,6,10),
              (49,-2.632,7,4),(57,-2.647,6,7),(65,-2.68,8,10),
              (69,-2.644,7,7),(73,-2.94,5,5),(77,-3.287,2,2),(80,-3.364,0,0))
    f=basement(h,bank,nod)
    mid,angle,top,tilt,dx=floorcue(t)
    deck(f,top,tilt,dx,mid,angle)
    # Three distinct impacts on the way down. The worn joint closes last.
    if t>75:
        for n,s,end in [('left',-1,77.5),('right',1,79.5)]:
            q=ease(t,75,end)
            f.d[n]=s*(.405+.148*(1-q))*X+(.06-.09*q)*Z,I
    for k in sides:arm(f,k,hands(t,k))
    return f
def hold(t):
    if t<=1:return act(25.5)
    if t>=29:return act(48)
    down=curve(t,(2,0),(5,.035),(7.5,.135),(13,.031),(15,.054),(18,.177),(20,.164),(23,0))
    if t<=20:
        f=act(25.5)
        f.rotate(I,-Z*down)
        deck(f,.33,31,.116,.018,17-94*down)
        for k,s in sides.items():
            q=hands(25.5,k);q[2]-=down
            q[0]+=.13*down
            q[7]+=down*32;q[9]+=down*35
            arm(f,k,q)
        return f
    p=ease(t,20,29)
    f=basement(-2.738+.106*p-down,8-p,4)
    deck(f,.33-.224*p,31*(1-p),.116+.032*p+.045*bump(t,20,26,29),.018+.029*p,17*(1-p)-91*down)
    for k in sides:
        q=path(t,(20,*hands(28.5,k)),(23.5,*hands(33,k)),(29,*hands(48,k)))
        q[2]-=down-.054*bump(t,23,26.5,29);q[0]+=.13*down
        arm(f,k,q)
    return f
def hurt(t):
    if t<=.5:return act(48)
    if t>=11.5:return pose('listens')
    f=act(curve(t,(.5,68),(4.5,71),(7,75),(11.5,80)))
    q=ease(t,.5,3.6)
    for k in sides:arm(f,k,ler(np.array(hands(48,k)),np.array(hands(curve(t,(.5,68),(4.5,71),(7,75),(11.5,80)),k)),q))
    for n in ('board','left','right'):
        a,u=act(48).d[n];b,v=f.d[n]
        f.d[n]=ler(a,b,q),v
    return f
def die(t):
    if t<=1:return act(48)
    h,bank,nod=path(t,(1,-2.632,7,4),(20,-2.697,8,14),(37,-2.731,7,18),
           (49,-2.842,6,13),(60,-3.08,5,5),(71,-3.234,3,0),(80,-3.29,2,0))
    f=basement(h,bank,nod)
    top,dx,mid=path(t,(1,.1063,.148,.047),(26,.054,.148,.04),(44,.038,.166,.035),
                    (55,.029,.213,.032),(64,.027,.186,.03),(72,.02,.121,.028),(76,.011,.063,.026),(78,.007,.027,.024))
    deck(f,top,0,dx,mid,0)
    for k,s in sides.items():
        a=hands(48,k);delay=3 if s<0 else 0
        p=path(t,(1,*a),(20+delay,.25,.086*s,top+.042,90.4,180,12*s,-2,4,-2,4,-8,10,90,-61),
              (36+delay,.25,.093*s,.08,90.4,180,14*s,-2,4,-2,4,-8,8,90,-61),
              (42+delay,.23,.075*s,.076,89,180,8*s,0,4,0,4,-6,5,90,-61),
              (48+delay,.219,.065*s,-.012,61,180,4*s,24,7,25,6,4,4,90,-61),
              (54+delay,.216,.058*s,-.155,26,180,0,43,14,41,16,7,3,90,-61),
              (62+delay,.212,.034*s,-.298,10,180,0,21,23,19,22,2,2,86,-64),
              (70+delay,.214,.024*s,-.384,3,180,0,4,9,3,11,0,1,86,-63),
              (78,.184,.018*s,-.439,0,180,0,0,2,0,2,-4,0,86,-61),
              (84,.184,.018*s,-.446,0,180,0,0,1,0,1,-4,0,86,-61))
        arm(f,k,p)
    return f

def emerge(t,death=0,retreat=None):
    if t<=0:return pose('listens')
    f=Stage()
    f.place(-DECK)
    # Keep all the controls in a body frame until the pull through the trap.
    # y is the distance to the crown, measured along the floor in front.
    y,z,pitch=path(t,(1,0,-1.264,0),(4,.01,-1.015,1),(7,.056,-.371,9),
                   (9,.232,.118,28),(11,.595,.334,49),(13,1.103,.282,73),
                   (15,1.566,.144,87),(16.5,1.73,.079,90),(20,1.752,.078,90))
    if retreat!=None:
        draw=.267*bump(retreat,2,14,20)
        y-=draw
    # A single guarded lift into the glare. The head drops and turns away.
    glance=bump(t,21,35,45);flinch=bump(t,36,43,54);turn=ease(t,36,61)
    gasp=bump(death,14,18,29);impact=bump(death,17,20,35);release=bump(death,31.5,37,47)
    tense=ease(death,4,17)
    pull=death
    if retreat!=None:
        pull=curve(retreat,(1,48),(3,40),(8,32),(13,24),(16,20),(19,0))
        gasp=impact=release=0
        tense=1-ease(retreat,3,16)
        turn=1-ease(retreat,4,16)
        glance=flinch=0
    f.follow('neck',rx(-11*glance+2*flinch-7*gasp))
    f.follow('head',rx(-18*glance+3*flinch-10*gasp-4*release)@rz(9*glance-15*turn-5*impact)@ry(9*turn+5*release))
    # An uneven trailing shin catches up after the chest hits, then goes slack.
    for k,s in sides.items():
        delay=1 if s>0 else 0
        trailing=bump(t,9+delay,14+delay,22+delay)
        knee=trailing*17+bump(death,17+delay,22+delay,38+delay)*(8-3*s)
        f.follow('leg'+k,ry(-s*(4+s)*ease(t,9+delay,24+delay))@rx(3*trailing))
        f.follow('shin'+k,f.d['leg'+k][1]@rx(knee))
        f.follow('foot'+k,f.d['shin'+k][1]@rz(-s*(7+4*s)*ease(t,15,26)))
        a=hands(0,k)
        long=2.938+s*.061
        x,h,v,fan,roll,splay=path(t,(1,a[0],a[1],3.364+a[2],0,90,0),
                (5,.264,.014,2.832,0,85,2),(9,.292,.054,2.934+s*.05,7,56,6),
                (14,.345,.035,long+.009,8,16,9),(17+delay,.388,-.029,long,4,4,10),
                (25,.382,-.035,long-.011,2,0,8),(51,.353,-.034,long-.026,0,0,6))
        tuck=ease(t,36+delay,57+delay)
        fold=bump(death,15+delay,21+delay,42+delay)
        if retreat!=None:fold=0
        v-=.046*fold+.026*tense
        x+=.069*fold;h+=.072*fold
        M=ry(s*fan)@rz(s*roll)@ry(180)
        adj=ease(t,1,12)
        curl=11*tuck+17*fold+8*impact
        bends=(curl*.65,ler(a[7],curl*1.8,adj),curl,ler(a[9],curl*1.36,adj),ler(a[10],curl*.3,adj))
        pole=s*X-.28*(1-adj)*Y;tw=29*roll/90
        if k=='L' and pull>21:
            # Sweep in the plane of the floor. The elbow leads the hand around
            # the ribs, then the palm cups the packet through the shirt.
            reach=ease(pull,21,42)
            angle=curve(pull,(21,0),(27,37),(34,100),(42,158),(46,164))
            radius=curve(pull,(21,.87),(29,.782),(34,.719),(41,.65),(47,.655))
            A=f.d['chest'][0]+(bones['shoulderL'][1]-bones['chest'][1])+ry(-16)@(shoulder('L')-bones['shoulderL'][1])+X*.041+Z*.14
            r=ler(norm(np.array([x,h,v])-A),radius,ease(pull,21,29))
            th=angle+np.degrees(np.arctan2(x-A[0],v-A[2]))*(1-ease(pull,21,29))
            h=ler(h,curve(pull,(21,0),(28,.135),(34,.205),(40,.188),(45,.142)),ease(pull,21,28))
            x,_,v=A+ry(th)@Z*sqrt(max(0,r*r-h*h))
            pole=ry(th)@rz(180*ease(pull,24,34))@X
            hand,roll,tw=path(pull,(21,0,0,0),(28,60,33,22),(34,133,99,46),(41,218,169,70),(45,238,180,74))
            M=ry(hand)@rz(roll)@ry(180)
            bends=ler(np.array(bends),np.array([7,24,9,22,13]),ease(pull,22,44))
            splay*=1-.55*reach
        # Hands precede the shoulders over the lip. Keep the hands running low
        # over the forward floor until the wrists are clear.
        lead=curve(t-(.35*s),(6,0),(9,23),(11,34),(13,18),(16.25,0))
        if lead:
            fulcrum=2.051 if s>0 else 1.927
            _,h,v=Z*fulcrum+rx(lead)@np.array([0,h,v-fulcrum])
            M=rx(lead*1.27)@M
        f.reach(k,s*x*X+h*Y+v*Z,M,16,pole,tw,bends)
        if k=='L' and pull>21:
            a,R=f.d['armL'];axis=orient(elbow(k)-shoulder(k),Y)
            f.d['armL']=a,R@axis@rx(65*ease(pull,25,36))@axis.T
        spread(f,k,splay)
    # Compress into the thrust, then recoil just once along its withdrawal.
    if death>0 and retreat==None:
        spring=bump(death,6,16,20)+.6*bump(death,31.5,38,46)
        for n in ('spine','chest','neck','head','shoulderL','shoulderR'):
            p,M=f.d[n]
            weight={'spine':.56,'chest':1}.get(n,.89)
            f.d[n]=(p+Y*weight*.054*spring-Z*.038*impact*weight,rx(-4*spring)@M)
    f.rotate(rx(pitch),-y*Y+z*Z-rx(pitch)@(2.1*Z))
    # Kick the centre up off its rear edge and let it catch at the back.
    top,tilt,dx,mid,angle,back=path(t,(1,-.01,0,0,.02,0,0),
          (4,.146,6,.18,.025,24,.01),(7,.126,14,.539,.02,72,.03),
          (10,.155,18,.518,.02,88,.052),(15,.048,6,.417,.02,83,.05),
          (21,.01,1,.299,.02,81,.05),(32,-.01,0,.294,.02,81,.05))
    deck(f,top,tilt,dx,mid,angle,back+.316*bump(t,8,13,22)+(draw if retreat!=None else 0))
    return f
def killed(t):return emerge(66,t)
def rise(t):
    return emerge(curve(t,(1,66),(10,27),(13,17),(18,11),(24,5),(29,0)),retreat=t)
moves={'notice':notice,'clutch':act,'clutch-hold':hold,'hurt':hurt,'open':emerge,'killed':killed,'rise':rise,'die':die}
