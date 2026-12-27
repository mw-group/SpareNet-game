"""Performance controls. Distances are in metres, times in frames at 30 Hz."""
from asset import *
from functools import lru_cache
duration=dict(notice=72,noose=120,snapped=87,press=87,spool=90,spool2=90,lash=75,unwind=90,tether=60)
warnings=dict(noose=(12,36),press=(15,26),spool=(24,33),spool2=(24,33),lash=(15,34),unwind=(24,35),tether=(12,28))
contacts=dict(noose=(39,39),press=(28.5,30.6),spool=(34.5,42.6),spool2=(34.5,42.6),lash=(36,37.8),unwind=(37.5,43.5),tether=(31.5,31.5))
def ease(x):
 x=min(max(0,x),1);return x*x*(3-2*x)
def ramp(t,a,b):return ease((t-a)/(b-a))
def rz(a):return rot(Z,a)
def C(t,*keys):
 # Non-uniform piecewise cubic, breaks at reversals / equal keys.
 i=0
 if t<=keys[0][0]:return np.asarray(keys[0][1:],float)
 if t>=keys[-1][0]:return np.asarray(keys[-1][1:],float)
 while keys[i+1][0]<t:i+=1
 def delta(j):
  return (np.array(keys[j+1][1:])-keys[j][1:])/(keys[j+1][0]-keys[j][0])
 def slope(j):
  if j==0 or j+1==len(keys):return 0
  a,b=delta(j-1),delta(j)
  return np.divide(2*a*b,a+b,out=np.zeros_like(a),where=a*b>0)
 a,b=keys[i:i+2];h=b[0]-a[0];x=(t-a[0])/h
 return mix(np.asarray(a[1:]),np.asarray(b[1:]),ease(x))+x*(1-x)*h*((1-x)*slope(i)-x*slope(i+1))
def S(t,*keys):return C(t,*keys)[0]
def handbase(k):
 return np.r_[rest.t['grip'+k][0],unit(DR if k=='R' else DL),unit(TR if k=='R' else TL),PR if k=='R' else PL,0.,0.]
R0,L0=[handbase(k) for k in sides]
def guardbase(k):
 s=sides[k];d=unit(v(-s,-.58,.18 if s==1 else .2495));t=perp(v(.14,.05,1),d)
 return np.r_[place(guard,'grip'+k),d,t,s,.13,-.22,1,0]
RG,LG=map(guardbase,sides)
# grip, direction of fingers, thumb ridge, pole, curl, thumb spread
def H(g,d,t,p,f=0,b=0):return np.r_[g,unit(d),unit(t),p,f,b]
def rotate(h,a):
 h=h.copy();h[:12]=(h[:12].reshape(4,3)@rz(a).T).ravel();return h
def path(t,*k):return C(t,*[(x,*q) for x,q in k])
B0=np.zeros(6)
# chest yaw, pitch, bank, x/y translation and heave at the base of the breast
BG=v(2,15,0,0,-.084,0)
def body(p,B,face=1,pan=0,tilt=0,trail=0,sw=None,lift=0):
 yaw,pitch,bank,x,y,z=B
 sw=yaw if sw is None else sw
 p.body(yaw=sw)
 Q=rz(yaw)@rot(X,pitch)@rot(Y,bank)
 p.t['chest']=(v(x,y+.06,z+2.13),Q)
 p.link('shoulderR');p.link('shoulderL')
 # Counter-pose the heavy hood, then articulate the knot independently.
 center=p.point('chest',bones['coils'][1])
 pitch2=pitch*(1-.82*face)+tilt
 yaw2=yaw*(1-face)+pan
 q=rz(yaw2)@rot(X,tilt+pitch*(1-face))@rot(Y,bank*(1-face*.8))
 h=rz(yaw-.64*yaw*face+pan*.62)@rot(X,pitch2)@rot(Y,bank*(1-face*.65))
 p.t['coils']=center+Z*lift,h
 p.link('ends',h@rot(X,trail),p.point('coils',bones['ends'][1])+Z*.003*abs(trail))
 pos=p.point('coils',eye)
 true=center+Z*lift+q@(eye-bones['coils'][1])
 p.t['eye']=mix(pos,true,.80)+q@v(0,-.088*face*min(1,abs(yaw)/45+abs(pitch)/40),0),q
 p.yaw=yaw;p.B=B
def arm(p,k,H,reach=0,lift=0,slide=O,roll=0,thick=1,twist=0,bend=12,foretw=0):
 s=sides[k];A,E,B,U,F,P,M=arms[k]
 g,d,t,pole=H[:12].reshape(4,3);d=unit(d);t=perp(t,d)
 h=handbase(k)
 wrist=g-.38*d-.259*s*np.cross(d,t)
 Q=p.t['chest'][1]@rz(-s*reach)@rot(Y,-s*lift)
 p.link('shoulder'+k,Q)
 a=p.point('shoulder'+k,A)+slide
 line=unit(wrist-a);dist=length(wrist-a)
 # Reserve some elbow on all extended poses. Slide the acromion before 
 # letting either of the two sliding spool sections pay out.
 bend=max(bend,12+17*ramp(g[2]-a[2],.0,.48))
 c=cos(radians(bend*.5))
 over=dist-2.56*c
 extra=0 if over<-.14 else (over+.14)**2/.56 if over<.14 else over
 slip=min(.43,extra*.48)
 a=a+line*slip
 d1=dist-slip;stretch=max(0,extra-slip)/c
 short=max(0,1.04-d1)*.72
 l1,l2=1.29+stretch*.49-short*.5,1.27+stretch*.51-short*.5
 q=(l1*l1-l2*l2+d1*d1)/(2*d1)
 e=a+line*q+perp(pole,line)*sqrt(max(0,l1*l1-q*q))
 u,f=unit(e-a),unit(wrist-e)
 # Transport both axes through the outside of the shoulder. This chart
 # remains regular through the overhead poles and the full horizontal turn.
 side=s*X
 base=rz(p.yaw)
 upper=turn(base@side,u)@base@turn(U,side)
 upper=rot(u,twist)@upper
 lower=rot(f,foretw)@turn(u,f)@upper@turn(F,U)
 # Limit flexion after solving the pole. The retained rope moves with the fist.
 theta=np.degrees(np.arccos(np.clip(d@f,-1,1)))
 if theta>57:
  excess=theta-57
  q1=rot(np.cross(d,f),excess*excess/(excess+13))
  d=q1@d;t=q1@t
 hand=basis(d,t)@basis(hands[k][0],hands[k][2]).T
 p.link('arm'+k,upper,a)
 p.link('wind'+k,rot(u,roll)@upper@(I*thick+(1-thick)*np.outer(U,U)))
 p.link('fore'+k,lower,e)
 p.link('hand'+k,hand,wrist)
 p.link('grip'+k)
 p.link('fingers'+k,hand@rot(hands[k][2],-s*H[12]))
 p.link('fingers2'+k,hand@rot(hands[k][2],-s*H[12]*1.94))
 p.link('thumb'+k,hand@rot(hands[k][0],-s*H[13]))
 p.link('grip'+k)
# Calibrate the transport against the original arm roll at rest.
def angle(a,b,axis):
 return np.degrees(np.arctan2(axis@np.cross(a,b),a@b))
def calibrate(k):
 p=Pose();body(p,B0);arm(p,k,handbase(k))
 out=[]
 for n,i in [('arm',3),('fore',4)]:
  q=p.t[n+k][1];r=rest.t[n+k][1]
  out.append(angle(q@Y,r@Y,q@arms[k][i]))
 return out[0],out[1]-out[0]
cal={k:calibrate(k) for k in sides}
rawarm=arm
def arm(p,k,h,*args,twist=0,foretw=0,**kw):
 rawarm(p,k,h,*args,twist=cal[k][0]+twist,foretw=cal[k][1]+foretw,**kw)
def cable(p,track=1,guide=None):
 # Three sliding rope guides. The knot in the hand is rigid with the palm.
 g=p.t['gripL'][0];a0=rest.t['gripL'][0]
 A=p.point('shoulderL',guide1);B=p.point('shoulderL',guide2)
 up=p.t['handL'][1]@hands['L'][2]
 near=g+up*.67
 if guide is None:
  A=mix(A,near+.20*(anchor-near),track)
  B=mix(B,mix(A,anchor,.29),track)
 else:A,B=guide
 for j,(a,b,c,d) in enumerate(zip([a0,guide1,guide2],[guide1,guide2,anchor],[g,A,B],[A,B,anchor])):
  n='bundle'+str(1+j)
  R=turn(unit(b-a),unit(d-c))
  if j==0:c=mix(c,d-R@(b-a),.55)
  if j==1:c=mix(c,d-R@(b-a),.47)
  if j==2:
   u=unit(b-a);ratio=length(d-c)/length(b-a)
   R=R@(I+np.outer(u,u)*(ratio-1))
   c=anchor-R@(anchor-a)
  p.t[n]=c,R
 # Distribute slack between the two sliding controls. Fit their translation
 # against a curved run from the palm exit to the last fixed guide.
 gain=min(1,track*1.4)
 if gain:
  tip=p.point('handL',_lead)
  axis=unit(B-tip)
  q1=tip+.43*(A-tip)+.16*up
  q2=B-.35*length(B-tip)*unit(anchor-B)
  dest=(1-_h)**3*tip+3*_h*(1-_h)**2*q1+3*_h**2*(1-_h)*q2+_h**3*B
  pred=0
  for weight,j in zip(_weights.T,['bundle1','bundle2','bundle3']):
   pos,R=p.t[j]
   pred=pred+weight[:,None]*(pos+(_rings-rest.t[j][0])@R.T)
  for offset,j in zip(_coeff@(dest-pred),['bundle1','bundle2']):
   pos,R=p.t[j];p.t[j]=pos+gain*offset,R
_rings=np.array([[1.06,-1.264,3.223],guide1,[1.107,-.75,3.544],[1.021,-.478,3.686],guide2])
_weights=np.array([[.82,.18,0],[.45,.55,0],[.12,.88,0],[0,.79,.21],[0,.45,.55]])
_coeff=np.linalg.pinv(_weights[:,:2])
_h=np.array([.26,.44,.62,.82,1.])[:,None]
_lead=bones['handL'][1]+rest.t['handL'][1].T@(v(1.041,-1.714,2.952)-rest.t['handL'][0])
def restleft(p,yaw=0,dip=0,spread=0,reach=0):
 l=rotate(L0,yaw);l[:3]+=v(spread,0,dip)
 arm(p,'L',l,reach)
def notice(t,p):
 a=S(t,(0,0),(10,.03),(29,.82),(40,1),(54,.98),(72,0))
 b1=S(t,(3,0),(17,.31),(36,1),(51,1),(69,0))
 k=S(t,(6,0),(16,.08),(28,1),(33,1),(47,0))
 body(p,v(9*a,7*a,-3.6*a,-.06*a,-.10*a,-.11*a),face=0,pan=S(t,(0,0),(10,-23),(36,-9),(53,-9),(72,0)),tilt=2*b1,trail=-6*S(t,(7,0),(41,1),(72,0)))
 h=R0.copy();h[:3]+=v(-.21,-.42,.52)*b1;h[3:6]-=Y*.14*a;h[12:]=[-45*k,29*k]
 arm(p,'R',h,2*a)
 restleft(p,0,-.068*b1)
 cable(p,.08*b1)
def noose(t,p):
 B=C(t,(0,*B0),(5,-22,-4,-3,-.1,.05,.1),(12,-46,-10,-6,-.15,.13,.21),(33,-53,-13,-8,-.17,.19,.26),(36,-46,-9,-6,-.19,.06,.22),(38,9,22,3,-.12,-.56,-.1),(40,31,34,-6,0,-.76,-.18),(47,26,26,-8,0,-.72,-.13),(57,24,23,-9,0,-.7,-.1),(80,29,1,-10,.04,-.67,.02),(99,32,-12,-9,.06,-.57,.09),(106,14,1,0,0,-.24,0),(120,*B0))
 a=S(t,(0,0),(12,1),(35,1),(41,0))
 body(p,B,1,tilt=S(t,(35,0),(40,-7),(48,2),(57,0)),trail=S(t,(33,0),(40,13),(51,0)))
 # Accelerating turns take 10, 8, then 6 frames.
 phi=radians(S(t,(12,0),(22,360),(30,720),(36,1080)))
 loop=H((-2.02-.73*sin(phi),.75+1.02*cos(phi),4.99+.19*cos(phi-.55)),(-.21-.38*sin(phi),.48*cos(phi),.85),(.86,-.54,.06),(-1,.4,-.1))
 cast=H((0,-4.5,1.37),(.01,-1,-.04),(.7,0,.83),(-1,0,-.34),-44,34)
 load=ramp(t,57,99)
 taut=cast.copy();taut[2]-=.178*load;taut[12:]=[-3,2]
 h=path(t,(0,R0),(3,R0),(7,H((-3.04,-.46,2.39),(-.83,-.1,.26),(.2,-.86,.45),(-1,.52,-.43))),(12,loop),(36,loop),(37,H((-2.37,.45,4.95),(-.35,-.56,.76),(.81,-.57,.06),(-1,.37,-.12))),(38,H((-1.88,-2.19,3.55),(-.09,-.97,.16),(.92,-.08,.4),(-1,.1,-.05),-17,15)),(39,cast),(44,cast),(52,taut),(99,taut),(106,H((-1.42,-3.08,1.17),(.3,-.83,-.51),(.68,-.23,.8),(-1,.14,-.48))),(114,H((-2.14,-1.51,.49),(.16,-.53,-.8),TR,PR)),(120,R0))
 full=S(t,(36,0),(39,1),(99,1),(117,0))
 arm(p,'R',h,reach=34*full,lift=-11*full,slide=v(-.32,.1,0)*a,roll=720*load,thick=1+.1*load*(1-ramp(t,99,116)),bend=12+18*a,foretw=50*a+32*full+720*load)
 y=S(t,(1,0),(12,-13),(35,-16),(42,39),(58,35),(99,33),(119,0))
 restleft(p,y,S(t,(2,0),(13,-.54),(36,-.6),(44,-.74),(99,-.38),(119,0)),.19*a)
 cable(p,.46*a+.61*full)
def snapped(t,p):
 # The instant before the break is sampled in the loaded shot itself.
 src=Pose();noose(78,src)
 B=path(t,(0,src.B),(4,v(10,-28,-9,0,.25,.15)),(9,v(-3,-35,-3,0,.44,.2)),(16,v(0,-34,0,0,.41,.17)),(48,v(0,-34,0,0,.41,.14)),(66,v(-5,10,1,0,-.16,-.15)),(87,B0))
 a=ramp(t,0,9);end=ramp(t,48,87)
 body(p,B,1,tilt=S(t,(1,0),(12,-19),(23,-12),(48,-11),(66,9),(87,0)),trail=S(t,(3,0),(13,-17),(35,-4),(50,-4),(72,13),(87,0)))
 feel=S(t,(39,0),(50,.09),(60,1),(67,.93),(83,0))
 right=H((-3.13+.64*feel,.42-1.7*feel,4.58-.67*feel),(-.73,.18-.94*feel,.74),(.19,-.92,.47),(-.6,-.9,-.38),-43+45*feel,28-28*feel)
 h=path(t,(0,H((0,-4.5,1.281),(.01,-1,-.04),(.7,0,.83),(-1,0,-.34),-3,2)),(2,H((-.38,-3.98,1.79),(-.13,-1,.07),(.9,0,.63),(-1,0,-.34),-12,9)),(5,H((-2.79,-2.21,3.44),(-.69,-.67,.28),(.58,-.71,.49),(-.61,.16,-1),-36,23)),(9,right),(53,right),(63,right),(73,H((-2.4,-2.14,1.28),(-.23,-.6,-.78),TR,PR,-11,13)),(87,R0))
 arm(p,'R',h,34*(1-a),-11*(1-a),thick=1+.05*(1-a),bend=12+18*ramp(t,0,4)*(1-end))
 l=path(t,(0,rotate(L0,34)),(4,H((2.37,-.85,2.35),(.27,-.9,.35),Z,PL)),(9,H((3.21,.85,4.38),(.83,-.04,.63),(-.42,-.18,.89),(.78,-.43,-.6))),(48,H((3.16,.8,4.27),(.83,-.11,.57),(-.38,-.15,.89),(.72,-.61,-.6))),(69,H((2.57,-1.12,2.03),(.03,-.93,-.33),Z,PL)),(87,L0))
 arm(p,'L',l,bend=12+19*a*(1-end))
 cable(p,.95*(1-end))
def press(t,p):
 B=C(t,(0,*B0),(4,7,3,1,.04,-.09,-.07),(15,19,-14,-5,.07,.16,.39),(26.4,22,-17,-6,.08,.21,.42),(28,-2,15,7,.08,-.32,.08),(30,-32,49,13,.09,-.68,-.38),(36,-28,45,11,.08,-.6,-.32),(54,-29,47,12,.08,-.61,-.36),(65,-22,25,9,.02,-.42,-.14),(80,3,-4,-2,0,.04,.06),(87,*B0))
 fall=S(t,(26,0),(30,1),(55,1),(79,0))
 tall=S(t,(2,0),(15,1),(26,1),(30,0))
 body(p,B,tilt=S(t,(26,0),(31,-10),(43,-7),(56,-6),(72,5),(87,0)),trail=15*fall,lift=.21*fall)
 top=H((1.67,.27,5.56),(-.07,.15,1),(-.95,-.3,.03),(1,-.26,.06))
 flat=H((0,-2.90,.266),(-.15,-1,.07),(-1,.14,.07),(.35,.8,-.62))
 h=path(t,(0,L0),(3,L0),(8,H((1.78,-1.76,3.86),(-.44,-.34,.83),(-.44,.24,.91),PL)),(15,top),(26.4,H((1.72,.59,5.62),(-.05,.27,1),(-.91,-.32,.15),(1,-.34,0))),(27,H((1.62,.28,5.55),(0,.05,1),(-1,-.22,.07),(1,-.45,.1))),(28,H((1.46,-1.86,5.1),(-.18,-.57,.81),(-1,.05,-.13),(.99,-.5,-.14))),(29,H((1.18,-2.94,3.20),(-.2,-.94,.35),(-1,.14,-.04),(.94,-.75,-.24))),(30,flat),(54,flat),(63,H((.72,-2.67,.51),(-.4,-.86,.05),(-.93,.24,.45),(.84,.14,-.7))),(72,H((1.64,-1.97,1.72),(-.42,-.86,.16),(-.37,.24,.91),PL)),(81,H((1.13,-1.72,2.54),DL,TL,PL)),(87,L0))
 # Plant the entire striking arm while the body comes to rest above it.
 ground=Pose();body(ground,v(-32,49,13,.09,-.68,-.38))
 def socket(q):
  pt=q.point('chest',bones['shoulderL'][1])
  return pt+q.t['chest'][1]@rz(-15)@rot(Y,8)@(arms['L'][0]-bones['shoulderL'][1])
 hold=ramp(t,29.75,30)*(1-ramp(t,54,63))
 pin=hold*(socket(ground)-socket(p))
 old=p.yaw;p.yaw=mix(old,-32,hold)
 arm(p,'L',h,reach=15*fall,lift=-8*fall,slide=pin+v(-.09,-.37,-.015)*fall+X*.46*ramp(t,25,28)*(1-ramp(t,28,30)),bend=12+19*tall,foretw=-66*fall-30*tall)
 p.yaw=old
 r=path(t,(0,R0),(5,R0),(16,H((-2.77,-.68,1.57),(-.29,-.21,-.9),(.92,-.38,-.1),PR)),(26,H((-2.91,-.39,1.73),(-.46,-.2,-.87),(.79,-.52,-.12),PR)),(32,H((-2.56,1.36,1.66),(-.51,.47,-.72),(.83,.2,-.31),PR)),(51,H((-2.28,.71,.62),(-.27,.38,-.93),(.89,-.42,-.19),PR)),(68,H((-2.26,-.18,.46),DR,TR,PR)),(87,R0))
 arm(p,'R',r)
 # Tug over the outside shoulder on the way down.
 ctl=S(t,(0,0),(13,1),(27,1),(30,0))
 g=p.t['gripL'][0]
 A=mix(p.point('shoulderL',guide1),g+v(-.94,-.23,-.12),ctl)
 A=mix(A,v(-.91,-2.78,1.85),ramp(t,28,30))
 B=mix(p.point('shoulderL',guide2),v(.46,-.08,5.63),ctl)
 B=mix(B,v(-1.42,-1.77,3.25),ramp(t,28,30))
 follow=Z*.72*ramp(t,27,29)*(1-ramp(t,29,30))
 cable(p,track=max(fall,ctl),guide=(A+follow,B+follow*.76))
def sweep(t,p,left):
 s=1 if left else -1;k='L' if left else 'R'
 time=t-.65*left*(1-ramp(t,13,24))
 a=S(time,(0,0),(5,.043),(13.5,.5),(24,1),(33,1),(43,1),(66,1),(78,.49),(90,0))
 # The chest leads the travelling edge. Angular speed crests at centre.
 angle=S(t,(33,115),(34.5,115),(36,81),(37.5,40),(38.4,0),(39.5,-46),(41,-90),(42.6,-115),(46,-124),(53,-122),(66,-119),(79,-44),(90,0))
 yaw=s*S(time,(0,0),(5,12),(13.5,48),(24,83),(33,86),(34.5,70),(36,20),(38.4,-63),(41,-132),(43,-154),(49,-160),(66,-147),(77,-81),(85,-9),(90,0))
 ang=s*angle; Q=rz(ang)
 r=S(t,(0,0),(13.5,.49),(24,1),(33,1),(43,1),(66,.43),(87,0))
 dr=S(t,(0,0),(34,0),(43,1),(66,1),(90,0))
 drop=S(t,(42,0),(52,.6),(66,1),(87,0))
 pos=Q@v(0,-.75*r,-.31*a-.16*drop-.059*left*a)
 B=v(yaw,18*a+9*drop,s*(16*a-9*dr),*pos)
 face=1-ramp(t,38.5,45)+ramp(t,65,88)
 body(p,B,face,pan=S(t,(38.5,0),(42,s*(9+5*left)),(51,-s*4),(64,0)),tilt=6*drop,trail=(12+5*left)*dr,lift=.26*a)
 h0=L0 if left else R0
 # Use polar targets throughout contact. Each side gathers at a different depth.
 hgt=S(t,(24,1.1-.07*left),(34,1.1-.07*left),(38.4,1.1-.15*left),(42.6,1.1-.1*left),(49,.81),(66,.51))
 reach=S(t,(24,4.7),(42.6,4.7),(48,4.51),(66,3.62))
 tip=rotate(H((0,-reach,hgt),(-s*.12,-1,.09),(-s*.82 if left else -s*.29,.05,1),(s,-.08,-.48)),ang)
 half=H((s*3.39,.68,1.32 if left else .88),(s*.91,.25,-.3),(-s*.34,-.45,.91),(s,.64,-1.68))
 recover=rotate(H((s*1.88,-2,1.76 if left else .79),(s*.15,-.76,-.59),(-s*.63,-.36,.84),(s,0,-.55)),-s*69)
 h=path(time,(0,h0),(3,h0),(13.5,half),(24,tip),(66,tip),(78,recover),(90,h0))
 arm(p,k,h,reach=37*a,lift=-12*a,slide=Q@v(0,-.15*r,-.23*a),foretw=85*ramp(t,40,57)*(1-ramp(t,68,79))*left)
 # Free hand folds on the safe side. Its grip stays clear of the knot.
 free=-s;other='R' if left else 'L'
 start=R0 if left else L0
 held=H((free*1.96,-.39,1.08 if left else 1.52),(-free*.3,-.72,-.62 if left else .17),(-free*.41,-.12,.91),(free,.25,-.53))
 trail=S(t,(33,0),(38,s*22),(44,s*9),(53,0))
 u=rotate(mix(start,held,a),yaw+trail)
 u[:3]+=pos*.68+X*(free*.9*a*(1-ramp(t,34,41)))
 lock=a*(1-ramp(t,35,41))
 u[9:12]=mix(u[9:12],rz(yaw)@v(.62*free,-.22,.68),ramp(t,7,17)*(1-ramp(t,70,86)))
 arm(p,other,u,reach=-24*lock,lift=-19*lock,slide=v(.21*free,-.18,-.18)*lock+rz(yaw)@X*free*(.19*a+.49*ramp(t,34,37)*(1-ramp(t,38,42))))
 loc,orient=p.t['eye']
 p.t['eye']=loc+v(-.14*free,-.11 if left else -.02,.26)*lock,orient
 cable(p,track=.97*a)
def lash(t,p):
 B=C(t,(0,*B0),(5,-22,1,-2,-.07,-.1,-.02),(15,-41,-19,5,-.13,.17,.19),(34.5,-48,-21,7,-.18,.26,.23),(36,11,24,-9,-.17,-.45,-.06),(38,34,48,-13,-.05,-.85,-.34),(44,30,43,-12,0,-.73,-.31),(48,29,44,-11,0,-.73,-.34),(60,14,24,-5,0,-.32,-.17),(70,-3,-3,1,0,.04,.03),(75,*B0))
 fall=S(t,(34,0),(38,1),(48,1),(69,0))
 body(p,B,tilt=-9*fall,trail=14*fall,lift=.23*fall)
 hook=H((-2.59,1.56,2.98),(-.28,.38,-1),(.79,-.61,-.3),(-.17,-.3,1),-8,7)
 hit=H((0,-4.4,.4),(.09,-1,-.25),(.88,-.12,.53),(-.74,.1,.84),-24,15)
 h=path(t,(0,R0),(2,R0),(8,H((-3.09,.18,2.56),(-.8,.2,-.59),(.1,-.91,-.28),(-.76,-.55,.83))),(15,hook),(34.5,H((-2.58,1.8,2.91),(-.2,.39,-1),(.8,-.6,-.26),(-.19,-.23,1),-6,5)),(35,H((-2.93,1.66,3.42),(-.22,.96,-.24),(.65,-.4,-.39),(-.27,-.26,1))),(36,H((-2.42,.28,5.04),(.03,.58,.8),(.92,-.39,.03),(-.91,-.16,.69))),(37,H((-.86,-3.73,3.68),(.12,-.87,.55),(.89,-.16,.44),(-.9,.1,.55),-14,8)),(37.8,hit),(48,hit),(57,H((-.92,-3.17,.52),(.1,-1,-.28),(.95,-.12,.25),(-1,.15,-.36),-28,23)),(68,H((-2.07,-1.32,.53),DR,TR,PR)),(75,R0))
 arm(p,'R',h,reach=36*fall,lift=-10*fall,slide=v(0,-.15,-.14)*fall+v(-.36,.16,.00)*ramp(t,3,10)*(1-ramp(t,36,38))+v(-.32,-.16,-.04)*ramp(t,36,37)*(1-ramp(t,37,38)))
 a=S(t,(2,0),(15,1),(34,1),(40,0))
 swing=rotate(L0,-16*a+37*fall)
 swing[:3]+=v(.21*a+.52*fall,-.34*fall,-.69*a-.87*fall)
 swing[9:12]+=v(.5,-.81,.2)*fall
 arm(p,'L',swing,slide=v(.23,0,0)*fall)
 cable(p,.56*a+.69*fall)
def unwind(t,p):
 low=S(t,(0,0),(9,.22),(24,1),(35,1),(39,0))
 yaw=S(t,(0,0),(11,31),(24,77),(35.4,80),(38,-12),(40,-163),(43,-309),(49,-352),(60,-360))
 turn=ramp(t,35,39)
 d=S(t,(43,0),(62,1),(75,.76),(90,0))
 body(p,v(yaw,28*low+16*d,-5*low-6*d,-.27*low,-.23*low-.12*d,-.52*low-.19*d),1-ramp(t,35,39),tilt=-6*low+5*d,trail=14*low-12*d,lift=.19*low)
 pos,q=p.t["eye"];p.t["eye"]=pos+v(-.1,-.13,.075)*low,q
 for k,s in sides.items():
  start=R0 if s<0 else L0
  cross=H((-.67*s,-1.78 if s<0 else -1.89,2.39 if s<0 else 1.71),(-s,-.13,.37 if s<0 else .7),(.13*s,.09,1),(s*.94,-.56,-.94 if s<0 else -.12))
  half=H((s*.62,-1.97,1.33 if s<0 else 1.94),(-s,-.55,.32),(.1,.12,1),(s,.2,-.7))
  spread=H((s*3.6,-.06,1.80),(s,-.02,-.08),(-s*.16,-.24,.91),(.37*s,.8,-.62),-19 if s<0 else 0,13 if s<0 else 0)
  spread[:3]+=v(-s*.73,-.22,-1.04)*d
  spread[3:6]+=v(-s*.31,-.12,-.71)*d
  free=H((s*2.26,-1.03,.53 if s<0 else 1.19),(.16*s,-.56,-.79),(-s*.81,-.34,.76),(s,.3,-.47))
  h=path(t,(0,start),(3 if s<0 else 5,start),(13,half),(24,cross),(35.4,cross),(37,H((s*1.87,-1.8,1.72),(-s*.2,-1,.09),Z,(s,.21,-.41))),(38,spread),(63,spread),(76,free),(90,start))
  lag=S(t,(35,0),(37,22),(40,6),(44,0),(55,-5),(64,0))
  arm(p,k,rotate(h,yaw+lag),reach=32*low,lift=-5*low-13*turn*(1-ramp(t,57,87)),slide=rz(yaw)@v(.27*s*low+.21*s*d+.28*s*ramp(t,36.7,37.5)*(1-ramp(t,37.5,38.7)),-.23*low,.04*low))
 cable(p,max(low*.56,turn*(1-ramp(t,66,90))*.97))
def tether(t,p):
 B=C(t,(0,*BG),(4,-19,21,-6,-.11,-.15,-.12),(12,-58,34,-13,-.13,-.27,-.28),(28.5,-61,36,-15,-.15,-.32,-.3),(31,12,34,-11,-.06,-.55,-.23),(33,26,37,-9,0,-.68,-.24),(42,21,32,-8,0,-.52,-.19),(60,*BG))
 fall=S(t,(28,0),(32,1),(38,1),(56,0))
 a=S(t,(0,0),(12,1),(28,1),(32,0))
 body(p,B,1,tilt=-6*a,trail=13*fall,lift=.21*a+.16*fall)
 ang=radians(S(t,(12,0),(28.5,360)))
 low=H((-2.58-.60*sin(ang),1.06+.6*cos(ang),.53+.036*sin(ang)),(-.19-.39*sin(ang),.64+.29*cos(ang),-.56),(.71,-.49,.62),(-.84,-.25,-.39))
 hit=H((.03,-4.08,.56),(.14,-1,-.14),(.71,-.11,.71),(-.96,0,-.32),-44,32)
 h=path(t,(0,RG),(2,RG),(7,H((-2.41,-.89,.62),(-.32,-.44,-.81),(.57,-.64,.52),PR)),(12,low),(28.5,low),(29,H((-2.81,1.41,.56),(-.44,.5,-.68),(.47,-.57,.65),PR)),(30,H((-3.17,-.68,.54),(-.71,-.34,-.54),(.36,-.67,.67),(-1,.03,-.39))),(31,H((-1.63,-2.81,.54),(-.32,-1,-.13),(.79,-.23,.64),(-1,.33,-.32),-17,13)),(31.5,hit),(38,hit),(49,H((-.64,-2.87,1.03),(.62,-.75,.01),(.39,.01,.92),(-1,.15,-.52),-11,12)),(60,RG))
 arm(p,'R',h,reach=8.23*(1-a)+23*fall,lift=-2-6*fall,slide=v(-.34,.12,0)*a+v(-.13,-.18,.02)*ramp(t,0,2)*(1-ramp(t,3,8)))
 l=path(t,(0,LG),(12,H((.83,-1.82,1.56),(-.89,-.41,.15),(.18,0,1),PL)),(29,H((.88,-1.88,1.49),(-.91,-.37,.16),(.18,0,1),PL)),(35,H((1.34,-1.65,1.93),DL,TL,PL)),(60,LG))
 l[9:12]=mix(l[9:12],v(.39,-1,.85),ramp(t,0,11)*(1-ramp(t,30,36)))
 l[:3]+=v(.14,-.42,.13)*fall+v(0,-.12,.48)*a
 arm(p,'L',l,reach=8,lift=-2,slide=v(.1,-.31,.06)*a+v(.29,-.19,-.12)*ramp(t,29,31)*(1-ramp(t,31,34)))
 cable(p,.78*a+.39*fall)
dispatch=dict(notice=notice,noose=noose,snapped=snapped,press=press,spool=lambda t,p:sweep(t,p,False),spool2=lambda t,p:sweep(t,p,True),lash=lash,unwind=unwind,tether=tether)
def raw(name,t):
 p=Pose();dispatch[name](t,p)
 return transforms(p,rest)
def sample(name,t):
 L=duration[name]
 end=guard if name=='tether' else idle
 start=sample('noose',78) if name=='snapped' else end
 if t==0 or t==1 and name!="snapped":return start
 if t>=L-1:return end
 D=raw(name,t)
 for target,a,frame in [(start,1-ramp(t,0,5 if name=='snapped' else 10),0),(end,ramp(t,L-10,L),L)]:
  if a>0:
   # carry small posture offsets from the actual exported seams
   base=boundary(name,frame)
   for i,n in enumerate(names):
    R=base[i,:,:3];R1=target[i,:,:3]
    T=mix(I,np.linalg.solve(R.T,R1.T).T,a)
    U,_,V=np.linalg.svd(T)
    q=(U@V)@D[i,:,:3]
    if n in ('ends','windR','windL','bundle3'):
     axes=original.bind[i,:3,:3]
     def stretch(M):return np.linalg.norm(M@axes,axis=0)
     q=q@axes@np.diag(1+a*(stretch(R1)-stretch(R))/stretch(q))@axes.T
    at=place(D,n)+a*(place(target,n)-place(base,n))
    D[i]=np.column_stack((q,at-q@rest.t[n][0]))
 # Lock each brake at its precise imported angle, including sits2's
 # nonzero preload. Only the hauling drive can change the relative spin.
 for k in sides:
  iw=N('wind'+k);ia=N('arm'+k)
  U=rest.t['arm'+k][1]@arms[k][3]
  drumaxis=np.outer(U,U)
  thickness=np.sqrt(np.linalg.det(D[iw,:,:3]))
  preload=np.linalg.solve(end[ia,:,:3],end[iw,:,:3])
  R,_,Q=np.linalg.svd(preload)
  spin=720*ramp(t,57,99) if k=='R' and name=='noose' else 0
  wheel=D[ia,:,:3]@(R@Q)@rot(U,spin)@(I*thickness+drumaxis*(1-thickness))
  D[iw]=np.column_stack([wheel,place(D,'arm'+k)-wheel@rest.t['wind'+k][0]])
 D[N('bundle3'),:,3]=anchor-D[N('bundle3'),:,:3]@anchor
 return D
boundary=lru_cache(None)(raw)
extra=dict(press=[26.4,29.5,29.75],spool=[34.5,38.4,42.6],spool2=[34.5,38.4,42.6],lash=[34.5,37.8],unwind=[35.4,37.5,43.5],tether=[28.5,31.5])
def times(n):
 return sorted(list(range(duration[n]+1))+extra.get(n,[]))
def detailed():
 return {n:np.array([sample(n,t) for t in times(n)]) for n in duration}
def bake():
 return {name:np.array([sample(name,t) for t in range(L+1)]) for name,L in duration.items()}
if __name__=='__main__':
 print(cal)
 data=bake();np.savez('tmp/keys.npz',**data)
