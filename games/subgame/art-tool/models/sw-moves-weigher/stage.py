"""Morning Weigher. Performance controls in the reference rig's working axes.
The timelines below use frames at 30 fps, including fractional beats.
Transform matrices are world-space deltas from bind. The baker handles
conversion to the parent frame and quaternion continuity.
"""
from rigmath import *
from controls import *
from asset import Asset,C
src=Asset()
pal=dict(zip(src.names,src.palette('waits',0)))
idle=Pose()
for n,(par,x,b) in bones.items():
    a=pal[n];u,d,w=np.linalg.svd(a[:,:3])
    idle.d[n]=(a[:,:3]@x+a[:,3],u@w)
idle.d['root']=O,I
def angles(R):
    return np.degrees([atan2(R[0,1],R[1,1]),-asin(np.clip(R[2,1],-1,1)),atan2(-R[2,0],R[2,2])])
def orient(ang):
    a,p,l=ang
    return yaw(a)@pitch(p)@lean(l)
order=[list(bones).index(n) for n in src.names]
def skin(f):return src.skin(f.palette()[order])
if __name__=='__main__':
    for n in bones:print(n,angles(idle.r(n)).round(3))
    f=Pose();f.torso(idle.a('hips'),*[idle.r(n) for n in ['hips','spine','chest','neck','head']])
    for k,s in sides.items():
        f.leg(k,idle.a('foot'+k),idle.r('foot'+k))
        f.arm(k,idle.a('hand'+k),idle.r('hand'+k),None if k=='R' else v(-.38,-1,-.88))
    for n in f.d: print(n,norm(f.a(n)-idle.a(n)),np.max(abs(f.r(n)-idle.r(n))))
    from render import ras,grid
    grid([ras(skin(idle),src.f,src.uv,src.texture(),a,5,600,400,141,227,ss=2) for a in (0,90,-36,180)],2,'original')

from functools import lru_cache
lengths=dict(notice=27,weigh=66,nod=42,bend=102,dip=63,tail=63,round=69,kick=42,hurt=13.5,open=66,killed=48,rise=33,die=90)
@lru_cache(maxsize=1024)
def spline(rows):
    # Bounded Hermite. A change of direction has separate incoming and outgoing arcs.
    a=np.array(rows,float);t=a[:,0];y=a[:,1:];h=np.diff(t)
    assert np.all(h>0),rows
    s=np.diff(y,axis=0)/h[:,None];d=np.zeros_like(y)
    for i in range(1,len(t)-1):
        p,q=s[i-1],s[i]
        same=p*q>0
        d[i,same]=2*p[same]*q[same]/(p[same]+q[same])
    return t,y,h,d
def key(t,*rows):
    tx,y,h,d=spline(rows)
    if t<=tx[0]: return y[0].copy()
    if t>=tx[-1]:return y[-1].copy()
    i=tx.searchsorted(t)-1
    u=(t-tx[i])/h[i]
    return mix(y[i],y[i+1],smooth(u))+h[i]*u*(1-u)*((1-u)*d[i]-u*d[i+1])
def ramp(t,a,b):return smooth((t-a)/(b-a))
def mono(t,*pairs):return key(t,*pairs)[0]
def rotation(f,n,r):f.d[n]=f.a(n),r
def loc(f,n,delta):f.d[n]=f.a(n)+delta,f.r(n)
def restpts(n):
    return src.P[src.W[:,src.names.index(n)]>.999]-bones[n][1]
sole=restpts('footR')
parts={n:restpts(n) for n in ('handR','handL','dish','poise','footR','footL')}
def clearance(n,r):return -np.min(parts[n]@r[2])
def foot(k):return v(sides[k]*.139,-.07+.107*sides[k],.091)
def defpole(k):return v(.28,-1,-.27) if k=='R' else v(-.38,-1,-.88)
def defknee(k):return v(.055*sides[k],1,0)
def hang(k):return idle.a('hand'+k)-idle.a('arm'+k)
def wrist(k):return angles(idle.r('hand'+k))
initial=(*idle.a('hips'),0,*[angles(idle.r(n))[1] for n in ('spine','chest')])
gaze=(*angles(idle.r('neck')),*angles(idle.r('head')))
roll=(0,*[angles(idle.r(n))[2] for n in ('spine','chest')])
mount=(*idle.a('beam'),-.2244,7.5)
plumb=(*angles(idle.r('dish'))[1:],*angles(idle.r('poise'))[1:])
class Take(Pose):
    def __init__(self,name,t):
        super().__init__()
        self.t=t;self.name=name;self.end=lengths[name]
    def line(self,init,*rows,delay=0,end=None):
        t=self.t-delay
        return key(t,(.14,*init),*rows,(self.end-.14-delay,*(init if end is None else end)))
    def wave(self,*rows,delay=0):
        return self.line((0,),*rows,delay=delay)[0]
    def body(self,body,view=gaze,turn=(0,0,0),side=roll):
        x,y,z,h,s,c=body
        a,b,d=turn;l,m,n=side
        self.az=d
        self.torso(v(x,y,z),yaw(a)@pitch(h)@lean(l),yaw(b)@pitch(s)@lean(m),yaw(d)@pitch(c)@lean(n),
                   yaw(d)@orient(view[:3]),yaw(d)@orient(view[3:]))
    def hem(self,f,b,a=0,up=0,back=0):
        self.tails(f,b,yaw(a))
        if up:loc(self,'coatF',yaw(a)@v(0,up*.8,up))
        if back:loc(self,'coatB',yaw(a)@v(0,-back*.7,back))
    def plant(self,k,pos=None,angle=0,a=0,pole=None,turn=None,lift=0):
        # Toe pivots are solved from the actual outsole, including the turned-up tip.
        p=foot(k) if pos is None else pos.copy()
        r=yaw(a+6.5*sides[k] if turn is None else turn)@pitch(angle)
        p[2]=max(p[2],clearance('foot'+k,r)+lift)
        self.leg(k,p,r,yaw(a)@(defknee(k) if pole is None else pole))
    def stand(self):
        for k in sides:self.plant(k)
    def sleeve(self,k,delta=None,angles0=None,pole=None,to=None,amount=1,shrug=0,spread=0):
        s=sides[k]
        r=yaw(self.az)
        h=yaw(-s*spread)@lean(-s*shrug)
        self.attach('shoulder'+k,self.r('chest')@h);self.attach('arm'+k)
        aim=self.a('arm'+k)+r@(hang(k) if delta is None else delta)
        if to is not None:aim=mix(aim,to,amount)
        rot=r@orient(wrist(k) if angles0 is None else angles0)
        r0=aim-self.a('arm'+k)
        if norm(r0)>.884:
            aim=self.a('arm'+k)+unit(r0)*(.884+.032*tanh((norm(r0)-.884)/.032))
        self.arm(k,aim,rot,r@(defpole(k) if pole is None else pole),h)
    def balance(self,b=mount,swing=plumb,slide=0,twist=None):
        x,y,z,p,a=b;fd,fl,bd,bl=swing
        R=yaw(a)@pitch(p)@spar.T
        self.d['beam']=v(x,y,z),R
        tw=a-7.5 if twist is None else twist
        self.attach('dish',yaw(tw+.5*fl)@pitch(fd)@lean(fl))
        self.attach('poise',yaw(tw+.36*bl)@pitch(bd)@lean(bl))
        # A sliding collar on the counterweight. Keep the hanger under the wood.
        if slide:loc(self,'poise',-R@spar@Y*slide)
    def mounted(self,p=-.2244,a=7.5,swing=plumb,offset=O,slide=0):
        self.attach('beam')
        self.balance((*self.a('beam')+offset,p,a),swing,slide)

def pose(name,t):
    if t<=.14 and name not in ('killed','rise'):return idle
    if t>=lengths[name]-.14 and name not in ('open','killed','die'):return idle
    f=Take(name,t);globals()[name+'_take'](f,t);polish(f,t)
    return f

def notice_take(f,t):
    # The pen is the last thing to be dismissed.
    u=f.wave((1,0),(11,1),(17,.92))
    g=f.line(gaze,(3,7,4,0,17,13,-5),(14,-3,-10,-3,-9,-18,4),(18,-4,-9,-3,-8,-16,3))
    f.body(f.line(initial,(9,-.026,-.09,1.454,-2,-3,-4),(16,-.029,-.086,1.452,-1,-3,-4)),g,side=roll+v(-.8,-1,-2)*u)
    f.stand();f.hem(5+.9*u,1+.4*u)
    f.sleeve('R',hang('R')+v(.017,-.049,.005)*u,wrist('R')+v(3,5,-5)*u)
    q=f.wave((4,1),(10,.89),(19,.1))
    f.sleeve('L',hang('L')+v(.047,.209,.243)*q,wrist('L')+v(1,-38,-11)*f.wave((5,1),(11,.91),(21,.08)))
    f.balance(f.line(mount,(3,.318,.261,2.391,3,8),(14,.264,.207,2.442,0,5),(20,.265,.206,2.442,0,5)),
        f.line(plumb,(6,1.7,.2,1,.3),(17,-.75,-.5,-.4,-.2),(22,0,0,0,0)))

def weigh_take(f,t):
    q=f.wave((2,0),(21,1),(48,1),(54,.85))
    f.body(f.line(initial,(8,-.043,-.11,1.317,9,14,9),(20,-.064,-.133,1.221,17,44,45),(45,-.082,-.128,1.207,18,45,46),(49,-.082,-.128,1.207,18,45,46),(59,-.01,-.055,1.392,4,15,21)),
           f.line(gaze,(6,9,5,0,17,8,-7),(22,9,32,9,20,26,23),(34,14,33,11,30,25,26),(48,21,22,6,36,14,14),(60,6,14,1,15,15,-3)),
           (0,-3*q,-4*q),side=roll+v(-1,-2,-4)*q)
    f.stand();f.hem(*f.line((5,1),(10,32,3),(20,43,2),(49,44,1),(60,31,2)))
    f.sleeve('R',f.line(hang('R'),(12,.32,.12,-.72),(25,.28,.135,-.745),(43,.22,.195,-.772),(54,.19,.37,-.685)),wrist('R')+v(-10,7,-16)*q)
    f.sleeve('L',f.line(hang('L'),(11,-.232,.5,-.524),(23,-.24,.65,-.379),(39,-.165,.673,-.33),(48,-.086,.7,-.285),(57,-.19,.52,-.527)),
             f.line(wrist('L'),(13,23,-41,0),(25,26,-39,6),(46,37,-60,13),(57,18,-59,8)))
    # With the dish held stationary, advance the weight to the next graduation.
    p=24;z=.931+F*sin(radians(p));a=0
    b=(.299,2.2-F*cos(radians(p)),z,p,a)
    f.balance(f.line(mount,(3,*mount),(12,.302,.355,2.104,13,3),(21,*b),(49,*b),(56,.331,.389,2.035,13,.6),(63,.331,.287,2.386,-.9,6.2)),
              f.line(plumb,(12,-3,-2,1,1),(21,0,0,0,0),(36,0,0,.5,0),(46,0,0,-.7,0),(51,0,0,0,0),(58,2,1,-1,-1)),f.wave((20,-.049),(31,-.049),(48,.012),(54,.012)))
def nod_take(f,t):
    n=f.wave((9,1),(21,-.19),(27,-.12))
    f.body(f.line(initial,(8,-.013,-.063,1.423,1,4,5),(20,.008,-.083,1.45,-1,-2,-2),(32,.021,-.066,1.437,0,2,2)),
           f.line(gaze,(1,*gaze),(10.5,5,20,-1,6,32,-5),(21,0,-7,1,0,-12,2),(25,0,-6,0,-2,-10,2),(33,5,3,0,11,5,-1)),
           (0,n,2*n))
    f.stand();f.hem(5+3.6*n,1)
    f.sleeve('R',hang('R')+v(.025,.068,.049)*n,wrist('R')+v(0,-7,-3)*n)
    f.sleeve('L',f.line(hang('L'),(7,-.184,.427,-.68),(17,-.247,.648,-.314),(22,-.205,.672,-.26),(28,.13,.767,-.446),(31,.162,.731,-.467),(36,-.099,.591,-.641)),
             f.line(wrist('L'),(8,10,-31,0),(19,2,-79,-8),(22,6,-77,-8),(29,31,-56,6),(33,24,-48,3)))
    f.balance(f.line(mount,(4,*mount),(13,.349,.325,2.326,3,8.5),(24,.314,.221,2.418,-1.9,6),(34,.33,.276,2.39,1,7)),
              f.line(plumb,(14,2,.3,-1,0),(26,-1,-1,1,.6),(37,.2,.5,-.2,-.2)))
def bend_take(f,t):
    q=f.wave((3,0),(21,1),(84,1),(91,.72))
    f.body(f.line(initial,(9,-.026,-.028,1.161,14,33,23),(21,.003,.311,.947,30,73,75),(34,-.026,.329,.933,31,74,76),(49,-.032,.309,.957,29,72,74),(68,.048,.314,.935,31,73,76),(82,.022,.308,.945,30,73,75),(94,0,.042,1.258,14,32,40)),
           f.line(gaze,(10,4,22,0,9,31,6),(22,-7,54,2,-14,52,1),(37,5,53,-2,13,50,-4),(47,9,48,8,17,40,17),(55,11,49,10,20,41,16),(66,21,53,-2,27,58,-4),(79,9,54,-2,13,48,-5),(94,4,30,1,6,26,2)),
           (0,0,0),roll+v(0,-1,-1.5)*q)
    f.stand();f.hem(*f.line((5,1,0),(9,48,5,.006),(21,39,0,0),(84,39,1,0),(94,48,4,.018)))
    # Hook lifts to the rim a beat after the writing hand, then both draw clear.
    for k in sides:
        if k=='L':
            dest=key(t,(21,-.33,1.53,.318),(28,-.39,1.584,.258),(37,-.065,1.678,.383),(42,-.062,1.656,.362),(49,-.25,1.507,.294),(59,-.34,1.485,.258),(69,-.182,1.574,.275),(81,-.28,1.556,.29))
            ang=f.line(wrist(k),(18,4,-12,3),(27,4,-16,8),(38,31,-38,11),(43,30,-31,9),(55,6,-16,3),(72,18,-18,-4),(84,12,-12,0))
        else:
            dest=key(t,(21,.48,1.493,.39),(33,.516,1.46,.356),(49,.53,1.505,.391),(60,.65,1.508,.354),(70,.512,1.611,.488),(75,.495,1.60,.44),(83,.492,1.485,.38))
            ang=f.line(wrist(k),(19,-8,-14,-4),(38,-3,-8,-3),(59,3,-18,-8),(71,-35,-43,8),(76,-36,-35,7),(84,-8,-12,0))
        f.sleeve(k,hang(k)+v(.088*sides[k],.082,.111)*q,ang,defpole(k)+v(1.1*sides[k],.39,.15)*q,to=dest,amount=q,shrug=5*q,spread=10*q)
    p=19.8;a=-11
    b=(.549,1.9-F*cos(radians(p))*cos(radians(a)),.831+F*sin(radians(p)),p,a)
    f.balance(f.line(mount,(2,*mount),(10,.495,.256,1.934,9,0),(21,*b),(84,*b),(94,.458,.249,1.888,6,-4)),
              f.line(plumb,(12,-3,1,-1,-.9),(21,0,0,.4,0),(30,0,0,0,0),(84,0,0,0,0),(94,4,-1,1,.5)))

def dip_take(f,t):
    # The sweep of the right shoe begins only after the pelvis has started forwards.
    step=.5*sat((t-18)/9)
    f.body(f.line(initial,(6,-.041,-.088,1.385,1,-3,-2),(15,-.081,-.135,1.37,1,-6,-8),(22.8,-.083,-.148,1.352,1,-6,-9),(25,-.054,-.095,1.322,6,9,-4),
        (27,.014,.094,1.153,21,39,27),(32,.054,.215,.981,35,68,75),(40,.046,.2,.996,34,68,73),(48,.034,.184,.994,32,67,72),(55,-.028,.031,1.225,14,33,47),(61,-.003,-.069,1.441,1,2,4)),
        f.line(gaze,(7,4,3,0,9,4,-2),(15,-4,0,-3,-10,7,-5),(23,-6,1,-3,-13,9,-6),(27,-4,16,0,-9,19,0),(33,0,53,1,1,52,4),(47,0,51,2,7,38,5),(56,1,33,0,6,29,1)),
        f.line((0,0,0),(15,5,9,14),(23,5,9,15),(28,0,0,0),(48,0,0,0)),
        f.line(roll,(15,-3,-3,-5),(23,-3,-4,-6),(32,1,5,5),(47,1,4,5)))
    # Positions along Y are in the lane. Subtract the engine's constant travel.
    ry,rz,ra=key(t,(19,.037,.091,0),(22.8,.283,.34,36),(25.2,.655,.21,15),(27,.79,.091,0),(48,.79,.091,0),(52,.702,.212,16),(56,.537,.091,0))
    ly,lz,la=key(t,(33,-.177,.091,0),(38,-.072,.239,24),(43,.265,.176,10),(46,.323,.091,0))
    f.plant('R',v(.139+.036*ramp(t,20,26)*(1-ramp(t,48,56)),ry-step,rz),ra)
    f.plant('L',v(-.139,ly-step,lz),la)
    f.hem(*f.line((5,1,0),(12,24,4,0),(22,36,5,0),(26,57,12,.023),(33,55,22,.024),(47,56,5,.025),(54,45,4,.012),(61,11,0,0)))
    for k,s in sides.items():
        if k=='R':
            vec=f.line(hang(k),(15,.288,.028,-.76),(23,.29,.013,-.76),(28,.39,-.04,-.64),(34,.346,.402,-.564),(48,.334,.405,-.584),(56,.251,.433,-.515))
            ang=f.line(wrist(k),(16,-14,23,-12),(23,-15,24,-12),(30,-12,3,-19),(36,-10,-22,-17),(49,-8,-25,-16),(58,-7,-10,-8))
        else:
            vec=f.line(hang(k),(15,-.329,.483,-.527),(23,-.324,.5,-.526),(29,-.431,.292,-.625),(34,-.354,.427,-.596),(47,-.341,.441,-.594),(57,-.27,.485,-.494))
            ang=f.line(wrist(k),(16,4,-52,-12),(23,4,-51,-12),(32,9,-26,6),(48,11,-21,6),(57,4,-41,5))
        f.sleeve(k,vec,ang)
    p0=25.8
    high=(.312,.139,2.363,p0,23)
    ready=(.308,.122,2.352,p0+1.4,24)
    # Rotate through the end of the short stroke. After contact the shoulder
    # can keep dropping while the suspension point stays where it landed.
    def planted(p):
        a=mix(-6.3,-9.85,ramp(t,27,33))
        return (*((v(.267,2.5,.831)-yaw(a)@pitch(p)@Y*F)),p,a)
    if t<22.8:b=f.line(mount,(2,*mount),(7,.309,.145,2.394,8,13),(15,*high),(22.8,*ready))
    elif t<27:
        u=(t-22.8)/4.2
        b=mix(np.array(ready),np.array(planted(31)),u**2.63)
        b[3]+=1.7*sin(pi*u*u)
        b[2]+=.029*u**6*(1-u**10)
        b[0]+=.074*sin(pi*u)**2
    elif t<=48:
        p=mono(t,(25,42),(27,31),(33,9),(41,8.55),(48,8.35))
        b=planted(p)
    else:b=key(t,(48,*planted(8.35)),(54,.668,.484,1.56,14,-2),(60,.354,.244,2.346,2,6),(62.86,*mount))
    f.balance(b,f.line(plumb,(9,3,2,-2,-1),(15,.56,.4,-.3,-.2),(22.8,0,0,0,0),(25.7,3,-3,-1,2),(27,0,0,1,2),(32,0,0,4,1),(43,0,0,0,0),(49,0,0,0,0),(56,-3,1.7,-2,-1)))

def tail_take(f,t):
    f.body(f.line(initial,(6,.015,-.126,1.354,9,15,9),(15,.076,-.169,1.332,18,37,42),(22.8,.079,-.179,1.321,19,39,44),(25,.054,-.268,1.208,1,16,30),(28,.004,-.409,.991,-25,-25,-23),(32,-.02,-.437,.932,-31,-34,-34),(46,-.023,-.435,.942,-31,-34,-33),(49,-.022,-.434,.947,-31,-33,-33),(56,.012,-.25,1.294,-12,-9,-18)),
        f.line(gaze,(8,-8,4,3,-15,13,3),(15,-8,22,4,-18,11,6),(23,-8,23,4,-19,12,7),(27,-8,-5,0,-11,2,0),(33,-5,-23,-6,-9,-30,-11),(46,-6,-21,-6,-9,-23,-9),(56,0,-8,0,2,-10,-4)),
        f.line((0,0,0),(15,-5,-12,-17),(23,-5,-12,-17),(30,1,0,-2),(49,0,0,0)),
        f.line(roll,(15,1,0,-2),(23,1,0,-2),(32,-2,-3,-6),(48,-2,-3,-5)))
    f.stand()
    f.hem(*f.line((5,1,0),(6,28,2,0),(14,38,3,0),(23,41,3,0),(29,82,11,.061),(34,86,8,.077),(48,85,8,.075),(55,60,11,.044),(61,14,3,.008)))
    for k,s in sides.items():
        if k=='L':
            vec=f.line(hang(k),(13,-.45,.217,-.598),(22.8,-.459,.21,-.61),(27,-.368,.462,-.41),(33,-.398,.671,-.14),(47,-.391,.668,-.174),(55,-.328,.488,-.46))
            ang=f.line(wrist(k),(15,13,-10,18),(23,13,-11,19),(32,20,-71,4),(48,22,-64,4),(58,14,-44,3))
        else:
            vec=f.line(hang(k),(14,.282,.305,-.692),(23,.278,.298,-.691),(27,.318,.256,-.622),(33,.27,.529,-.518),(48,.262,.504,-.526),(57,.221,.461,-.562))
            ang=f.line(wrist(k),(16,-3,-26,-5),(23,-3,-25,-6),(32,-12,-46,-13),(48,-13,-39,-15),(58,-8,-21,-8))
        f.sleeve(k,vec,ang)
    ready=(.315,.428,2.073,-60,-36)
    def strike(p):
        return (*((v(.374,-1.6,.485)-yaw(-4)@pitch(p)@Y*B)),p,-4)
    if t<=22.8:b=f.line(mount,(2,*mount),(8,.427,.397,2.224,-28,-13),(15,.311,.435,2.092,-60,-35),(22.8,*ready))
    elif t<27:
        u=(t-22.8)/4.2
        b=mix(np.array(ready),np.array(strike(-64)),u**2.25)
        b[2]+=.036*sin(pi*u)
        b[0]+=.104*sin(pi*u)**2
    elif t<=49:b=strike(mono(t,(27,-64),(33,-59),(49,-58.8)))
    else:b=key(t,(49,*strike(-58.8)),(55,.451,-.359,2.119,-42,-.5),(60,.342,.193,2.396,-5,6),(62.86,*mount))
    f.balance(b,f.line(plumb,(9,-3,-1,2,.7),(15,-.7,0,.7,.2),(22.8,0,0,0,0),(25,2,1,1,-2),(27,4,3,0,0),(33,-2,-1,0,0),(44,0,0,0,0),(50,0,0,0,0),(57,2,-2,-2,1)))

def round_take(f,t):
    # Keep an unwrapped angle throughout the pirouette. The body leads the spar.
    spin=((22.8,56),(24,51),(26,20.3),(27,-8.213),(28,-38.9),(31,-117),(36,-219),(44,-304),(52,-332),(60,-355),(68.86,-360))
    def angle(t):return mono(t,(.14,0),(12,56),*spin)
    a=angle(t)
    # Join the two accelerating arcs at the directly frontal crossing.
    if 24<t<31:
        t0,t1,a0,a1,s0,s1=(24,27,51,-8.213,-8.9,-30.7) if t<=27 else (27,31,-8.213,-117,-30.7,-23)
        u=(t-t0)/(t1-t0)
        a=mix(a0,a1,smooth(u))+(t1-t0)*u*(1-u)*((1-u)*s0-u*s1)
    h=mono(t,(.14,0),(11,56),(22.8,56),(26,-6),(28,-60),(33,-182),(41,-286),(47,-316),(55,-351),(63,-360))
    c=mono(t,(1,0),(12,56),(22.8,56),(26,16),(28,-42),(33,-169),(41,-275),(48,-320),(58,-356),(66,-360))
    xyz=f.line(initial,(6,-.026,-.07,1.185,14,26,20),(12,-.037,-.089,.947,24,57,61),(22.8,-.043,-.09,.939,25,58,62),(27,0,0,1.01,29,60,64),(32,0,0,1.108,27,51,57),(39,0,0,1.038,24,45,54),(45,.045,-.091,1.056,23,56,60),(51,.072,-.117,1.084,24,46,56),(57,-.049,-.072,1.044,23,47,46),(65,-.012,-.084,1.39,5,9,14))
    # Rotate the pelvis around the bearing foot, so the shins never cross.
    weight=ramp(t,27,30)*(1-ramp(t,36,41))
    pivot_xy=v(-.206,.112,0)+yaw(h)@v(.159,-.146,0)
    xyz[:2]=mix(xyz[:2],pivot_xy[:2],weight)
    xyz[2]+=.085*weight
    f.body(xyz,f.line(gaze,(10,-9,35,0,-19,25,-6),(22,-12,34,0,-22,24,-8),(29,-15,36,0,-21,24,-11),(38,-14,35,0,-23,23,-9),(47,-4,53,1,-6,50,4),(58,3,21,0,6,17,4)),
           (h,(h+c)*.5,c),f.line(roll,(12,1,2,3),(23,1,2,3),(31,-1,-3,-6),(45,2,4,4),(56,-2,-4,-5)))
    for k,s in sides.items():
        # Both feet start on their marks. First the free foot tucks away, then
        # two separate toe-first catches, each with a compressed support knee.
        if k=='R':
            u,z,p,r=key(t,(22.8,0,0,0,0),(26,1,.128,15,0),(32,1,.207,21,0),(38,1,.163,18,0),(43,0,0,0,0),(49,0,0,0,0),(54,0,.198,19,1),(59,0,0,0,1))
            dst=mix(foot(k),v(.26,.143,.091),ramp(t,24,42)*(1-r))
            pos=mix(dst,yaw(h)@v(.195,.129,.091)+xyz[:3]*v(weight,weight,0),u);pos[2]+=z
            facing=(((h+180)%360)-180)*u
            knee=h*(.65+.35*ramp(t,22.8,26)) if t<33 else -360+(360+h)*(.65+.35*u)
            f.plant(k,pos,p,a=knee,turn=facing+6.5)
        else:
            # Pivot above the tip of the upturned shoe. After right contact
            # there is time to lift, unwind and place the left shoe quietly.
            footangle=mono(t,(22.8,0),(27,-16),(32,-158),(37,-254),(43,-300),(51,-360))-6.5
            p=mono(t,(22.8,0),(26,34),(31,44),(39,40),(43,36),(47,35),(51,0))
            tip=sole[np.argmin(sole@pitch(34)[2])]*v(-1,1,1)
            nail=foot(k)+yaw(-6.5)@tip
            nail[2]=0
            pos=nail-yaw(footangle)@pitch(p)@tip
            pos=mix(pos,foot(k),ramp(t,43,51))
            pos=mix(foot(k),pos,ramp(t,22.8,24.8))
            pos[2]=.091
            knee=h*(.65+.35*ramp(t,22,26)) if t<33 else -360+(360+h)*(1-.45*ramp(t,40,49))
            f.plant(k,pos,p,a=knee,turn=footangle,lift=mono(t,(43,0),(47,.084),(51,0)))
    f.hem(*f.line((5,1),(10,63,8),(14,68,8),(23,69,8),(33,69,21),(44,59,16),(56,67,11),(65,31,6)),h,up=.042*f.wave((13,1),(56,1)))
    for k,s in sides.items():
        if k=='R':
            vec=f.line(hang(k),(12,.334,.273,-.643),(23,.336,.256,-.647),(32,.491,-.048,-.59),(44,.348,.23,-.645),(51,.301,.352,-.606),(59,.274,.307,-.634))
        else:
            vec=f.line(hang(k),(12,-.474,.371,-.522),(23,-.473,.38,-.516),(30,-.605,.25,-.433),(43,-.546,.26,-.571),(51,-.439,.432,-.533),(59,-.323,.418,-.588))
        ang=wrist(k)+f.line((0,0,0),(12,0,-14,-14*s),(23,1,-15,-15*s),(33,3,3,-24*s),(48,0,-11,-17*s),(60,0,-5,-8*s))
        f.sleeve(k,vec,ang)
    x,y,z,p=f.line((*mount[:3],mount[3]),(3,.326,.287,2.358,0),(12,.424,.699,1.2,0),(22.8,.426,.712,1.2,0),(27,.4,.88628,1.2,0),(34,.472,.799,1.388,0),(41,.45,.765,1.325,0),(47,.477,.765,1.31,3),(54,.386,.697,1.432,-4),(62,.335,.431,2.072,-2))
    off=mono(t,(.14,7.5),(12,0),(56,0),(68.86,7.5))
    f.balance((*(yaw(a)@v(x,y,z)+pivot_xy*weight),p,a+off),f.line(plumb,(8,-2,3,1,-2),(13,0,0,0,0),(22.8,0,0,0,0),(25,1,-2,-1,2),(27,0,0,0,0),(32,-6,-1,4,1),(39,-5,1,3,-.6),(46,-1,5,2,-4),(53,2,-2,-1,1),(61,-1,-.8,.6,0)))

def kick_take(f,t):
    f.body(f.line(initial,(5,-.071,-.143,1.368,-9,-7,-5),(9,-.124,-.165,1.393,-16,-16,-16),(15.6,-.126,-.167,1.391,-16,-16,-16),(19.5,-.08,-.087,1.417,-24,-17,-19),(24,-.067,-.097,1.38,-26,-15,-18),(28,-.059,-.13,1.335,-20,-4,0),(32,-.113,-.133,1.252,1,13,14),(36,-.1,-.14,1.322,5,9,13)),
       f.line(gaze,(9,-6,-5,4,-11,5,8),(16,-6,-5,4,-11,6,8),(21,1,-7,1,4,1,4),(32,3,14,3,9,15,5)),
       f.line((0,0,0),(9,1,9,18),(15.6,2,9,18),(21,-5,0,4),(32,2,3,6)),
       f.line(roll,(9,-3,-3,-3),(16,-3,-3,-3),(22,-3,-5,-7),(32,-3,-4,-5)))
    f.plant('L')
    x,y,z,p,a=f.line((.139,.037,.091,0,6.5),(1,.139,.037,.091,0,6.5),(5,.348,-.398,.558,54,18),
      (9,.411,-.836,.952,99,32),(15.6,.416,-.84,.967,100,32),(17,.383,-.533,.826,85,23),(18,.246,.057,.714,53,14),(18.8,.281,.805,1.10,-20,7),(19.9,.243,1.216,1.427,-83,0),(22,.231,1.215,1.424,-82,0),(26,.189,.973,1.051,-45,4),(31,.205,.343,.477,20,10),(35,.16,.082,.216,22,8),(38,.139,.037,.091,0,6.5))
    pole=f.line(defknee('R'),(5,-.105,1,-.6),(9,-.30,1,-1),(15.6,-.31,1,-1),(17,.105,.92,-.63),(18,.31,1,.06),(18.8,.13,.55,.91),(20,.07,.2,1),(23,.04,.14,1),(31,.1,1,.43))
    f.plant('R',v(x,y,z),p,pole=pole,turn=a)
    f.hem(*f.line((5,1,0),(5,42,18,.04),(9,35,29,.026),(15.6,35,29,.026),(18,106,20,.107),(20,122,12,.089),(25,118,7,.082),(32,84,4,.044),(38,32,2,.004)))
    for part in ('coatF','coatB'):loc(f,part,X*f.wave((6,.051),(10,.026),(16,.026),(19,.028),(32,.019)))
    for k,s in sides.items():
        if k=='R':
            vec=f.line(hang(k),(9,.415,.046,-.681),(15.6,.419,.04,-.681),(22,.322,-.023,-.723),(32,.331,.293,-.67))
        else:
            vec=f.line(hang(k),(9,-.456,.563,-.222),(15.6,-.465,.56,-.225),(22,-.46,.53,-.382),(32,-.283,.523,-.453))
        ang=wrist(k)+f.line((0,0,0),(9,2,28*s,-19*s),(16,2,28*s,-19*s),(24,5,11*s,-18*s),(34,1,-12,-6*s))
        f.sleeve(k,vec,ang)
    f.balance(f.line(mount,(3,.296,.198,2.379,0,11),(9,.119,-.267,2.378,0,31),(15.6,.116,-.269,2.378,0,31),(21,.165,-.155,2.431,0,19),(26,.19,.117,2.341,3,9),(34,.277,.386,2.138,-2,5)),
              f.line(plumb,(6,-3,3,1,-2),(10,0,0,0,0),(16,0,0,0,0),(22,3,-2,-2,1),(31,-2,-2,1,.6),(38,1,1,-.7,-1)))

def hurt_take(f,t):
    q=f.wave((2.3,1),(5,.71),(9,.18))
    f.body(f.line(initial,(2.4,-.08,-.138,1.315,-6,-9,-4),(4.4,-.079,-.151,1.307,-5,-10,-14),(8,-.038,-.11,1.371,-2,-2,-6)),
        f.line(gaze,(2,3,1,-1,9,-1,0),(6,13,2,5,26,6,9),(8.6,15,6,3,31,14,4)),
        (-2*q,-6*q,-7*q),roll+v(-1,-5,-9)*q)
    f.stand()
    f.hem(*f.line((5,1),(2,25,3),(5,32,6),(9,27,4)))
    for k,s in sides.items():
        f.sleeve(k,hang(k)+v(.12*s,.117,.164)*f.wave((4,1),(7,.72)),wrist(k)+v(0,-17,-9*s)*f.wave((6,1)))
    f.balance(f.line(mount,(1,*mount),(4,.193,.061,2.307,-7,10),(8,.221,.127,2.21,11,15)),
        f.line(plumb,(4,3,1,-1,-2),(9,-3,-3,2,2)))

# The two supported poses are shared by four actions. Knees and toes stay
# anchored while the breast yields to the thrust.
KNEEL=(.0,-.133,.689,0,41,39)
END=(.0,-.133,.689,0,56,55)
LOW=(-18,26,-3,-29,24,-9)
SUNK=(-18,57,8,-36,65,13)
def grounded(x=.88,y=.082,a=2):
    p=degrees(asin((.485-.831)/(F-B)))
    return (x,y,.831+F*sin(radians(p)),p,a)
DOWN=grounded()
def legs_down(f,t,first=0):
    for k,s in sides.items():
        u=t-first-(0 if k=='R' else 11)
        y,z,p=key(u,(0,*foot(k)[1:],0),(4,-.213,.332,45),(8,-.499,.35,103),(12,-.635,.13,146))
        w=ramp(u,0,12)
        f.plant(k,v((.139+.018*w)*s,y,z),p,pole=mix(defknee(k),v(.037*s,1,-.3),w))
def onfloor(f,k,amount=1):
    s=sides[k]
    angle=np.array((-8,-24,-4) if k=='R' else (12,-14,3),float)
    target=v(s*.50,.674 if k=='R' else .631,clearance('hand'+k,orient(angle)))
    f.sleeve(k,hang(k)+amount*v(.137*s,.066,.133),mix(wrist(k),angle,amount),
        mix(defpole(k),v(1.2*s,-.68,-.37),amount),to=target,amount=amount)
def fallen(f,body,look,side,beam,sw):
    f.body(body,look,side=side)
    legs_down(f,32)
    f.hem(38,43,up=.016,back=.025)
    for k in sides:onfloor(f,k)
    f.balance(beam,sw)
def open_take(f,t):
    f.body(key(t,(.14,*initial),(8,.082,-.105,1.337,3,5,5),(17,.134,-.15,1.201,8,10,11),(29,.036,-.148,.863,5,14,19),(36,*KNEEL[:4],21,25),(48,*KNEEL[:4],46,42),(58,*KNEEL),(65.86,*KNEEL)),
        key(t,(.14,*gaze),(11,9,2,0,18,4,3),(23,18,12,3,32,18,7),(37,3,27,-2,6,26,0),(49,-14,35,-6,-22,39,-6),(60,*LOW)),
        side=key(t,(.14,*roll),(11,3,7,11),(21,4,11,18),(36,0,0,2),(49,0,-5,-9),(60,0,-4,-6)))
    legs_down(f,t,10)
    f.hem(*key(t,(.14,5,1),(8,29,6),(16,41,21),(29,51,39),(40,38,43)),up=.016*ramp(t,9,32),back=.025*ramp(t,23,36))
    for k,s in sides.items():onfloor(f,k,ramp(t,12+3*s,44+2*s))
    f.balance(key(t,(.14,*mount),(4,*mount),(14,.618,.251,2.085,6,10),(24,.829,.212,1.579,14,6),(36,.904,.117,.993,1,1),(45,.88,.082,.686,-5,2),(58,*DOWN)),
        key(t,(.14,*plumb),(15,-2,4,1,3),(29,4,-4,-3,-3),(44,-2,2,1,.5),(58,0,0,0,0)))
def killed_take(f,t):
    fallen(f,key(t,(.14,*KNEEL),(15,*KNEEL),(18,*KNEEL[:4],36,32),(21,*KNEEL[:4],34,29),(31.5,*KNEEL[:4],35,30),(40,*KNEEL[:4],54,49),(46,*END)),
           key(t,(.14,*LOW),(14,*LOW),(18,-18,22,-5,-28,19,-10),(22,-12,3,-6,-24,-5,-12),(31.5,-12,5,-6,-24,-4,-12),(39,-19,41,5,-34,43,6),(47,*SUNK)),
           key(t,(.14,0,-4,-6),(16,0,-4,-6),(22,0,-7,-10),(31.5,0,-7,-10),(44,0,-3,-4)),
           key(t,(.14,*DOWN),(17,*DOWN),(23,.884,.076,DOWN[2]+.024,DOWN[3]-.72,2.3),(31.5,.884,.076,DOWN[2]+.024,DOWN[3]-.72,2.3),(43,*DOWN)),
           key(t,(.14,0,0,0,0),(18,0,0,0,0),(24,-2,-1,.5,0),(31.5,-1.7,-.9,.2,0),(43,0,0,0,0)))
def rise_take(f,t):
    f.body(key(t,(.14,*END),(6,*END[:4],50,52),(14,.018,-.165,.823,6,29,35),(21,.052,-.163,1.158,11,18,24),(28,.004,-.083,1.422,2,0,4),(32.86,*initial)),
        key(t,(.14,*SUNK),(5,-17,40,6,-32,35,9),(12,-5,24,1,-8,14,4),(23,5,9,0,12,4,0),(29,4,-4,-1,10,-9,-1),(32.86,*gaze)),
        side=key(t,(.14,0,-3,-4),(6,0,-3,-4),(16,2,8,13),(25,0,2,3),(32.86,*roll)))
    legs_down(f,36-t,6)
    f.hem(*key(t,(.14,38,43),(14,49,35),(21,41,15),(30,13,3),(32.86,5,1)),up=.016*(1-ramp(t,9,26)),back=.025*(1-ramp(t,7,19)))
    for k,s in sides.items():onfloor(f,k,1-ramp(t,4+2*s,26+2*s))
    f.balance(key(t,(.14,*DOWN),(6,*DOWN),(14,.812,.154,1.059,3,5),(23,.556,.318,1.858,11,8),(30,.354,.259,2.392,1,8),(32.86,*mount)),
              key(t,(.14,0,0,0,0),(6,0,0,0,0),(16,3,-3,-2,-2),(26,-3,2,2,1),(32.86,*plumb)))
def die_take(f,t):
    # Tuck the knees, lower the shoulder under the spar and slide the feet
    # behind. Lower the face on its cheek, leaving room for the long nose.
    f.body(key(t,(.14,*initial),(10,-.04,-.149,1.267,9,9,7),(19,-.019,-.17,.932,8,16,14),(26,*KNEEL[:4],15,17),(36,*KNEEL[:4],28,31),(41,0,-.13,.721,10,37,36),(44,0,-.131,.716,16,42,39),(49,0,-.139,.636,40,52,44),(54,0,-.153,.462,58,59,47),(62,0,-.18,.263,78,67,48),(70,0,-.187,.228,82,71,48)),
        key(t,(.14,*gaze),(14,5,8,1,13,17,4),(24,15,9,4,27,9,9),(36,18,18,2,30,18,7),(46,0,29,1,1,23,2),(54,-17,29,0,-28,22,2),(65,-24,14,21,-46,2,48),(73,-26,11,24,-49,4,54)),
        side=key(t,(.14,*roll),(23,0,3,4),(36,0,7,9),(49,0,0,0),(67,0,-2,-4)))
    if t<=36:legs_down(f,t,1)
    else:
        for k,s in sides.items():
            tt=t
            y,z,p=key(tt,(36,-.635,.13,146),(41,-.786,.152,145),(44,-.921,.172,143),(48,-1.136,.195,141),(54,-1.384,.189,141),(60,-1.517,.171,143),(66,-1.548,.125,146))
            w=ramp(tt,36,62)
            f.plant(k,v((.157+.063*w)*s,y,z),p,pole=mix(v(.037*s,1,-.3),v(.094*s,.05,-1),w))
    f.hem(*key(t,(.14,5,1),(6,34,9),(12,45,29),(22,52,41),(31,37,44),(41,29,46),(49,-18,56),(56,-62,81),(64,-81,94)),
          up=.019*ramp(t,6,25)*(1-ramp(t,37,48)),back=.0256*ramp(t,16,27)*(1-ramp(t,39,53)))
    loc(f,'coatF',Z*mono(t,(36,0),(44,.045),(49,.241),(53,.316),(58,.215),(66,.137)))
    for k,s in sides.items():
        a=ramp(t,25+2*s,53+2*s)
        if s==1:
            dest=key(t,(32,.575,.466,.656),(45,.609,.829,.344),(55,.537,1.162,.12),(64,.502,1.317,.101))
            ang=key(t,(.14,*wrist(k)),(20,-3,-11,-7),(33,11,-36,-12),(47,4,-47,-4),(59,-6,-75,1),(68,-9,-77,1))
        else:
            dest=key(t,(32,-.443,.614,.496),(44,-.521,.894,.217),(56,-.48,1.223,.123),(65,-.48,1.363,.086),(74,-.48,1.363,.086),(79,-.554,1.402,.094),(86,-.407,1.466,.081))
            ang=key(t,(.14,*wrist(k)),(22,6,-34,4),(38,3,-27,3),(45,8,-42,4),(61,8,-69,2),(74,8,-69,2),(79,-6,-65,4),(86,21,-68,1))
        dest[2]=max(dest[2],clearance('hand'+k,orient(ang))+.003)
        f.sleeve(k,hang(k)+v(s*.153,.138,.243)*ramp(t,4,26),ang,mix(defpole(k),v(s,-.11,-.41),a),to=dest,amount=a)
    f.balance(key(t,(.14,*mount),(3,*mount),(14,.367,.239,2.025,5,12),(26,.478,.229,1.528,8,17),(35,.522,.104,1.419,4,33),(45,.378,-.014,1.243,1,69),(55,.184,-.015,1.023,0,92),(63,.118,-.029,.911,0,95),(75,.11,-.031,.88,0,96)),
        key(t,(.14,*plumb),(15,2,1,-1,-1),(26,-1,-2,1,1),(42,-3,3,2,-2),(53,2,-2,-1,2),(64,-1,1,1,-1),(74,0,0,0,0)))
    for i,d in enumerate((61,57,53)):
        n='pans'+str(i+1)
        u=mono(t,(d,0),(d+9,1),(d+17,.92))
        rotation(f,n,lean(18*u)@f.r(n))
        loc(f,n,v(0,(i-1)*.035*u,(.048 if i==0 else .028)*ramp(t,49,59)))

def polish(f,t):
    # Transfer the beam over the outside seam of the shoulder. Offsets in
    # metres are along the beam's lateral axis and along the world vertical.
    clear={
     'notice':((2,0,.012),(6,0,.036),(11,0,.024),(14,0,0)),
     'nod':((6,0,0),(15,0,.059),(20,0,.048),(25,0,0)),
     'bend':((12,0,0),(17,.038,.035),(21,0,0),(81,0,0),(84,.024,0),(88,.066,.084),(94,.051,.052),(99,.019,.037)),
     'tail':((54,0,0),(58.5,.013,.042)),
     'round':((4,.008,.017),(9,.088,0),(12,.074,0),(22.8,.07,0),(26,0,0),(35,0,0),(42,.156,0),(48,.234,0),(55,.053,.03),(65,.049,.042)),
     'kick':((3,0,.004),(7,.034,.061),(12,.037,.064),(16,.037,.064),(23,.045,.058),(28,.04,.048),(34,.009,.015),(39,.01,.024)),
     'hurt':((2,0,.022),(5,.083,.068),(9,.148,.062),(11.5,.118,.026)),
     'open':((3,.012,0),(7,.087,0),(13,0,0)),
     'rise':((23,0,0),(27,.021,.017)),
     'die':((22,0,0),(30,.033,.053),(36,0,.027),(45,0,.252),(49,0,.231),(56,0,.109),(62,0,.041),(69,0,0))}
    q=f.r('beam')@spar
    if f.name in clear:
        x,z=f.line((0,0),*clear[f.name])
        for n in ('beam','poise','dish'):loc(f,n,x*(q@X)+z*Z)
    # Keep the contact plane steady when the suspended piece moves
    # out around an inclined end cap.
    # Both pendulums stay independent of the direction of the wood.
    a=degrees(asin(q[2,1]))
    for n,s in [('dish',1),('poise',-1)]:
        d=mono(a*s,(-70,.016),(-24,.015),(-13,.009),(-6,0),(0,0),(9,.018),(30,.049),(60,.063),(80,.065))
        shift=s*d*unit((q@Y)*v(1,1,0))
        loc(f,n,shift)
        if (s==1 and f.name in ('weigh','bend','dip')) or (s==-1 and f.name=='tail'):
            for j in ('beam','poise','dish'):loc(f,j,-shift)
