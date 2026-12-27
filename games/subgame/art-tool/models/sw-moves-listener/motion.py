"""Listener performance. Rig space follows gesture.py (mm, positive D faces us).
Time is authored in frames, including fractional contacts. Controls are absolute
to make the three long locks on metal insensitive to the joints above them."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from gesture import *
from sculpture import ua,fa,ha
clips={'knock':93,'hurt':13.5,'open':66,'killed':48,'rise':30,'die':108}
listening=pose('listens',0)
def at(tr,n,p):
 r,t=tr[n];return r@p+t
def axisangle(r):
 a=acos(np.clip(.5*(np.trace(r)-1.),-1,1))
 return unit(v(r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1])),degrees(a)
def turn(a,b,t):
 if t<=0:return a
 if t>=1:return b
 n,d=axisangle(b@a.T)
 return rot(n,d*t)@a
def angle(a,b):return degrees(acos(np.clip(unit(a)@unit(b),-1,1)))
def ramp(t,*pairs):return curve(t,pairs)[0]
def basis(u,h):
 a=unit(u);c=unit(np.cross(a,h))
 return np.stack((a,np.cross(c,a),c),1)
thumb0=v(37,682,1118)-knob
palmbasis=basis(ha,thumb0)
def aim(direction,thumb):return basis(direction,thumb)@palmbasis.T
def bend(r,direction):
 # Distal phalanx, relative to the hand.
 return arc(tip-fingerstart,r.T@unit(direction))
def lock(tr,n,p,r=I,origin=None):
 if origin is None:origin=roles[n][1]
 tr[n]=(r,p-r@origin)
def offset(tr,n,shift=O,r=I,origin=None):
 if origin is None:origin=roles[n][1]
 lock(tr,n,origin+shift,r,origin)
def plant(tr,pole=knee-hip):
 a=at(tr,'hips',hip)
 k,f,rl,rs=solve(a,ankle,pole,knee,ankle,hip)
 lock(tr,'legR',a,rl);lock(tr,'shinR',k,rs);lock(tr,'footR',ankle)
P0=elbow-shoulder
W0=at(listening,'handR',wrist)
H0=listening['handR'][0]
F0=H0.T@listening['fingersR'][0]
def reach(tr,s,w,p,h,f=I,extra=I,roll=(0,0)):
 c=roles['shoulderR'][1]
 offset(tr,'shoulderR',s-shoulder,extra@arc(shoulder-c,s-at(tr,'chest',c)),shoulder)
 e,b,r1,r2=solve(s,w,p,elbow,wrist,shoulder)
 r1=rot(e-s,roll[0])@r1;r2=rot(b-e,roll[1])@r2
 lock(tr,'armR',s,r1);lock(tr,'foreR',e,r2)
 lock(tr,'handR',b,h);lock(tr,'fingersR',at(tr,'handR',fingerstart),h@f)
 return tr
def trunk(tr,hipmove,spinemove,chestmove,neckmove,headmove,earmove,clothmove,legpole=knee-hip):
 for n,a in zip(('hips','spine','chest','neck','head','ear','cloth'),(hipmove,spinemove,chestmove,neckmove,headmove,earmove,clothmove)):
  offset(tr,n,*a,origin=C if n=='head' else None)
 plant(tr,legpole)
 return tr
def body(b=0,d=None,g=None,h=None,l=None):
 # Sag from the closed pose, with independent timing of each load
 if d is None:d=b
 if g is None:g=d
 if h is None:h=g
 if l is None:l=b
 return trunk({'root':(I,O)},(v(4,9,-32)*b,rot(X,-6*b)),
 (v(-12,4,-48)*b,rot(X,-8*b)),
 (v(-38,24,-141)*d,rot(D,-13*d)),
 (v(-19,66,-160)*g,rot(D,-18*g)),
 (v(-13,198,-222)*h,rot(X,-41*h)@rot(D,6*h)),
 (v(53,242,-232)*h,rot(D,16*h)@rot(Z,-6*h)),
 (v(-3,89,-104)*l,rot(D,-2*l)))
upS=v(-615,660,1290)
upW=v(-1174,762,2040)
upP=v(-731,233,-140)
upH=aim((.39,-.34,.88),(.12,.90,.33))
upF=bend(upH,v(.84,-.48,.21))
hitS=v(-628,750,930)
hitH=aim((.08,1,-.29),(-.82,.3,.42))
hitF=bend(hitH,v(-.18,1,.47))
hitW=v(-460,1480,73.375)-hitH@(knob-wrist)
hitP=v(-520,373,-130)
lowS=v(-620,641,965)
lowW=v(-985,958,99)
lowP=v(-391,259,-85)
lowH=aim((.92,.30,-.15),(-.3,1,-.04))
lowF=bend(lowH,v(1,.16,.21))
earS=v(-499,635,1196)
earW=v(185,398,1558)
earP=v(-438,527,249)
earH=aim((1,-.32,-.38),(.2,.69,.67))
earF=bend(earH,v(.88,-.54,-.47))
def death(q,k=None,j=None,a=None):
 if k is None:k=q
 if j is None:j=q
 if a is None:a=q
 tr={'root':(I,O)}
 # The outside edge slides on the plate. The inside edge clears the raised iron.
 earR=rot(Z,-33*a)@rot(X,3*a)@rot(D,6*a)
 erShift=v(-152,314,-420)*a+D*(6*a*(1-a))
 trunk(tr,(v(8,49,-42)*k,rot(X,-7*k)),
       (v(-20,14,-76)*q,rot(X,-9*q)),
       (v(-99,115,-209)*q,rot(D,2*q)@rot(X,-23*q)),
       (v(-130,176,-259)*j+v(0,-62,54)*j*(1-j),rot(Z,49*j)@rot(D,32*j)),
       (v(-191,378,-436)*j+v(111,135,27)*j*(1-j),rot(Z,-12*j)@rot(D,21*j)@rot(X,-49*j)),
       (erShift,earR),(v(-18,89,-128)*q,rot(D,-4*q)),mix(knee-hip,v(39,343,228),k))
 s=mix(earS,v(-639,775,982),q)
 p=mix(earP,v(-463,575,-73),q)
 w=at(tr,'ear',earW)
 return reach(tr,s,w,p,earR@earH,earF,roll=(0,37))

def brace(t):
 # The elbow describes a high arch over the crown, then the fingers close.
 a=ramp(t,(0,0),(.22,.16),(.71,.91),(1,1))
 w=curve(t,[(0,*W0),(.19,-183,942,1028),(.42,-108,1003,1376),(.67,82,789,1613),(.86,157,501,1612),(1,*earW)])
 p=mix(P0,earP,smooth(t)) + v(-300,60,105)*sin(t*pi)
 h=turn(H0,earH,smooth((t-.05)/.91))
 f=turn(F0,earF,smooth((t-.21)/.79))
 return mix(shoulder,earS,smooth(t*1.22)),w,p,h,f,37*a

def die(t):
 if t>=36:
  def down(lag):
   return ramp(t,(39+lag,0),(50+lag,.082),(66+lag,.616),(76+lag*.5,.922),(82+lag*.5,1))
  return death(down(1),down(0),down(2),down(3))
 a=ramp(t,(1,0),(9,.17),(21,.62),(31,.91),(36,1))
 s,w,p,h,f,r=brace(a)
 b=ramp(t,(1,0),(13,1),(36,0))
 tr=body()
 offset(tr,'hips',v(0,7,0)*b)
 offset(tr,'spine',v(-3,11,3)*b)
 offset(tr,'chest',v(-6,16,13)*b,rot(D,2*b))
 offset(tr,'head',v(0,-13,-6)*b,rot(Z,-5*b),C)
 plant(tr)
 return reach(tr,s+v(-21,28,8)*b,w,p,h,f,roll=(0,r))

def hurt(t):
 g=ramp(t,(1,0),(2,.39),(4,1),(5.75,.986),(8,.83),(11,.42),(13,0))
 l=ramp(t,(1,0),(3,.47),(5,1),(7,.975),(10,.58),(13,0))
 a=ramp(t,(1,0),(2,.14),(4,.695),(6,1),(7,1),(10,.53),(12,.082),(13,0))
 s,w,p,h,f,r=brace(a)
 tr=body()
 offset(tr,'hips',v(-5,1,-6)*g)
 offset(tr,'spine',v(-12,2,-6)*g,rot(D,2*g))
 offset(tr,'chest',v(-32,20,33)*g,rot(D,6*g))
 offset(tr,'neck',v(-18,40,41)*g,rot(D,-6*g))
 offset(tr,'head',v(-41,69,44)*g,rot(Z,-3*g)@rot(D,-9*g)@rot(X,-8*g),C)
 offset(tr,'ear',v(5,96,16)*l,rot(D,-3*l))
 offset(tr,'cloth',v(-15,58,24)*l,rot(D,4*l))
 plant(tr)
 return reach(tr,s+v(-45,35,23)*g,w+v(15,98,22)*l,p,h,f,roll=(0,r))

def strike_wrist(a):
 return curve(a,[(0,*upW),(.34,-1020,1427,1532),(.59,-843,1598,980),(.9,-539,1430,295),(1,*hitW),(1.2,-360,1188,-252)])
def strike_phase(t):
 if t>=42:return 1
 return np.interp(((t-39.6)/2.4)**2.12,distances,stations)
stations=np.linspace(0,1,301)
track=np.array([strike_wrist(a)+turn(upH,hitH,a)@(knob-wrist) for a in stations])
distances=np.r_[0,np.cumsum(norm(np.diff(track,axis=0),axis=1))]
distances/=distances[-1]

def knock(t):
 # independent beats: hear it, gather, freeze, fall, listen to the echo
 def pull(j):return ramp(t,(1+j*.5,0),(6+j,.48),(12+j*.52,.965),(17+j*.5,1),(39.6,1),(42+j*.5,0))
 def fold(j):return ramp(t,(39.6+j*.16,0),(41+j*.21,.38),(42+j*.39,.92),(44+j,1),(69,1),(78+j,.49),(88+j,0))
 g,d,l=fold(0),fold(1),fold(4)
 b=pull(0);u=pull(1)
 m=ramp(t,(2,0),(9,.5),(15,1),(39.6,1),(43,.14),(47,0))
 look=ramp(t,(40,0),(44,.53),(51,1),(69,1),(77,.75),(87,0))
 tr=trunk({'root':(I,O)},
    (v(-4,3,4)*b+v(8,15,-32)*g,rot(X,-7*g)),
    (v(-16,8,12)*b+v(-8,8,-54)*g,rot(X,-6*g)@rot(D,3*b)),
    (v(-44,32,47)*u+v(-42,51,-142)*d,rot(D,8*u-19*d)@rot(X,-11*d)),
    (v(-14,6,14)*u+v(-43,55,-117)*d,rot(D,-22*d)),
    (v(6,-29,-13)*m+v(-9,6,-47)*look,rot(Z,-10*m-30*look)@rot(X,-6*m+9*look)@rot(D,6*m+9*look)),
    (O,), (v(-28,23,32)*pull(2)+v(8,99,-97)*l,rot(D,3*pull(2)-2*l)))
 plant(tr,knee-hip+v(170,0,0)*g)
 if t<39.6:
  a=ramp(t,(1,0),(4,.128),(8,.54),(11,.853),(13.5,.963),(18,1))
  w=curve(a,[(0,*W0),(.23,-416,1040,1072),(.49,-790,1222,1367),(.71,-1095,1071,1679),(.965,-1174,792,2010),(1,*upW)])
  s=mix(shoulder,upS,u)
  p=curve(a,[(0,*P0),(.35,-533,184,-277),(.67,-680,274,-198),(1,*upP)])
  h=turn(H0,upH,ramp(a,(0,0),(.41,.27),(.8,.89),(1,1)))
  f=turn(F0,upF,smooth(a))
  r=-15*a
 elif t<=69:
  # Accelerate along the arc up to the contact, with no ease-out at the floor.
  a=strike_phase(t)
  w=strike_wrist(a)
  s=curve(t,[(39.6,*upS),(40.75,-616,734,1130),(42,*hitS),(45,-641,766,901),(52,-641,766,901),(69,-641,766,901)])
  p=mix(upP,hitP,a)+v(0,0,-225)*sin(pi*a)
  h=turn(upH,hitH,a);f=turn(upF,hitF,a)
  r=mix(-15,16,a)
 else:
  a=ramp(t,(69,0),(73,.09),(78,.48),(82,.834),(85.5,1))
  b=ramp(t,(87,0),(89,.34),(92,1))
  w=curve(a,[(0,*hitW),(.23,-491,1381,377),(.53,-366,1222,809),(.8,-186,914,982),(1,*(wrist-15*D))])+b*(W0-wrist+15*D)
  s=mix(shoulder,v(-641,766,901),fold(2))
  p=mix(hitP,P0,a)
  h=turn(turn(hitH,I,a),H0,b);f=turn(turn(hitF,I,a),F0,b)
  r=16*(1-a)
 sleeve=ramp(t,(2,0),(12,28),(39.6,28),(41.2,19),(42.8,0))
 return reach(tr,s,w,p,h,f,extra=rot(Z,sleeve),roll=(0,r))

def opening(t):
 def sag(j):return ramp(t,(1+j*.67,0),(5+j,.28),(10+j,.84),(14+j*.3,1))
 breath=ramp(t,(16,0),(35,1),(43,.963),(64,0))
 g=sag(0);h=sag(2)
 tr=body(g,sag(1)-.05*breath,h-.015*breath,sag(3)-.008*breath,sag(3))
 a=ramp(t,(1,0),(5,.238),(9,.62),(13,.945),(15,1))
 w=curve(a,[(0,*W0),(.23,-473,1029,845),(.48,-783,1115,646),(.79,-987,1020,297),(1,*lowW)])
 s=mix(shoulder,lowS,h)+v(1,7,6)*breath
 return reach(tr,s,w,mix(P0,lowP,a)+v(-313,103,-173)*sin(pi*a),rot(D,17*sin(pi*a))@turn(H0,lowH,a),turn(F0,lowF,a),extra=rot(D,17*sin(pi*a)),roll=(0,10*a))

ironW=v(-491,258,1476)
ironS=v(-574,644,1047)
ironP=v(-574,736,-186)
ironH=aim((.88,-.117,.50),(-.5,.8,.70))
ironF=bend(ironH,v(.88,-.572,.35))
def skewered(b,x,head,ear,c):
 # The chest is stopped by the blade. Movement behind that stop runs
 # down the fabric, then catches the head and the cartilaginous rim.
 tr=body(1)
 offset(tr,'hips',v(4,9,-32)+v(4,3,-9)*b,rot(X,-6))
 offset(tr,'spine',v(-12,4,-48)+v(0,-25,-10)*b,rot(X,-8+5*b))
 offset(tr,'chest',v(-38,24,-141)+v(8,-91,77)*x,rot(D,-13+12*x)@rot(X,15*x))
 offset(tr,'neck',v(-19,66,-160)+v(16,-57,97)*head,rot(D,-18+8*head))
 offset(tr,'head',v(-13,198,-222)+v(21,-91,162)*head,rot(X,-41+56*head)@rot(D,6-8*head),C)
 offset(tr,'ear',v(53,242,-232)+v(3,-79,106)*ear,rot(D,16-7*ear)@rot(Z,-6))
 offset(tr,'cloth',v(-3,89,-104)+v(9,-43,46)*c,rot(D,-2+5*c))
 plant(tr)
 return tr
def killed(t):
 def thrust(l): return ramp(t,(17+l,0),(18+l,.7),(20.5+l,1),(23.5+l,.968),(31.5,.968),(34+l,.56),(39+l,0))
 tr=skewered(thrust(1),thrust(0),thrust(1.3),thrust(2.8),thrust(3.6))
 a=ramp(t,(18,0),(24,.115),(32,.29),(39,.606),(45,.947),(47,1))
 s=mix(lowS,ironS,smooth(a))+v(-37,-18,57)*thrust(.9)
 w=curve(a,[(0,*lowW),(.19,-839,961,359),(.41,-584,1058,748),(.66,-365,963,1256),(.89,-462,412,1499),(1,*ironW)])
 p=mix(lowP,ironP,a)+v(-392,-237,269)*sin(pi*a)
 h=rot(D,16*sin(pi*a))@turn(lowH,ironH,a)
 f=turn(lowF,ironF,smooth(a))
 return reach(tr,s,w,p,h,f,extra=rot(v(.90,-.36,.17),38*smooth((a-.65)/.35))@rot(D,42*sin(pi*a)),roll=(0,mix(10,30,a)))
def rise(t):
 def up(start,end):
  r=clamp((t-start)/(end-start))
  return ramp(r,(0,1),(.35,.808),(.68,.242),(1,0))
 b,d,j,h,c=up(8,25),up(7,24),up(4,22),up(1,17),up(10,29)
 tr=body(b,d,j,up(3,20),c)
 offset(tr,"ear",v(53,242,-232)*h,rot(D,16*h)@rot(Z,-6*h))
 a=up(8,29)
 s=mix(shoulder,ironS,up(8,25))
 w=curve(a,[(0,*W0),(.28,-246,925,1025),(.563,-413,911,1288),(.83,-509,624,1474),(1,*ironW)])
 p=mix(P0,ironP,a)+v(-27,-34,73)*sin(pi*a)**2
 return reach(tr,s,w,p,turn(H0,ironH,a),turn(F0,ironF,a),extra=rot(v(.90,-.36,.17),38*smooth((a-.64)/.36)),roll=(0,30*a))
actions={'knock':knock,'hurt':hurt,'open':opening,'killed':killed,'rise':rise,'die':die}

def samples(name):
 length=clips[name]
 times=set(np.arange(0,length,1.)) | {length}
 if name=='knock':
  times.update((13.5,39.6,42.5,43.5,85.5))
  times.update(np.arange(40,42.5,.25))
  times.update([41.625,41.8125,41.875,41.90625,41.9375,41.96875])
 if name=='hurt':times.update(np.arange(1,13,.5))
 if name=='killed':times.update((17.5,18.25,18.5,18.75,19.25,19.5,19.75,20.5,31.5,41.5,42.5,43.5))
 return np.array(sorted(times),float)
