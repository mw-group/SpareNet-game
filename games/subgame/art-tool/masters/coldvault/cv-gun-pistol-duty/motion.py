from shared import *
import mathutils
def towards(a,b):
 a=unit(a);b=unit(b)
 c=np.cross(a,b);x,y,z=c
 W=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+W+W@W/(1+a@b+1e-12)
def quat(r):
 q=mathutils.Matrix(r.tolist()).to_quaternion()
 return np.array([q.x,q.y,q.z,q.w])
def blend(a,b,f):
 if f<=0:return a
 if f>=1:return b
 q=quat(rot(a));v=quat(rot(b))
 return tf(pos(a)*(1-f)+pos(b)*f,mat(unit(q*(1-f)+v*(f if q@v>=0 else -f))))
def grip(side):
 if side=='L':
  y=unit(np.array([0,1,-.60]));x=np.array([1.,0,0])
  A=np.array([unit([.22,-.976,0]),[0,0,1],unit([.976,.22,0])]);B=np.array([np.cross(y,x),x,y]).T@A
  B=rz(14)@B;O=np.array([-31,47,0])-B@pos(rest['index1.L'])
 else:
  B=rz(-19)@rx(11)
  O=np.array([27.5,29.7,-1])-B@pos(rest['middle1.R'])
 H={k:tf(O,B)@rest[k] for k in names if k.endswith('.'+side)}
 if side=='R':H['hand.R']=tf([9,-65,-14],rz(-15)@rot(H['hand.R']))
 def adjust(finger,joints):
  for z,(a,b) in enumerate(zip(joints,joints[1:])):
   k=finger+str(z+1)+'.'+side
   r=rot(H[k]);H[k]=tf(a,towards(r[:,1],np.subtract(b,a))@r)
 if side=='R':
  for i,k in enumerate(('middle','ring','little')):
   t=20*i;y=29.8-5.7*i
   adjust(k,[(24,y,-1-t),(12,y+9,-1-t),(-15,y+6,-2-t),(-32,y+2,-3-t)])
  adjust('index',[(24,31,22),(19,54,23),(4,61.8,23),(-12,65,24)])
  adjust('thumb',[(9,-44,28),(-12,-41,28),(-27,-18,25),(-38,5,24)])
 else:
  for i,k in enumerate(('index','middle','ring','little')):
   y=[46,37,28,19][i];z=-1-18.8*i
   adjust(k,[(-31,y,z),(-12,y+15,z),(11,y+11,z),(28,y+1,z)])
  adjust('thumb',[(-30,-8,11),(-29,14,29),(-26,38,31),(-25,57,30)])
 return H
hands={s:grip(s) for s in 'LR'}
def solve(P,s):
 # two-link wrist solve preserving reference twist
 a,b,c=['%s.%s'%(k,s) for k in ['upper','fore','hand']]
 A=pos(rest[a]);C=pos(P[c]);D=C-A;d=np.linalg.norm(D)
 u=unit(D);pole=np.array([-.41 if s=='L' else .45,.12,-1.65]);V=unit(pole-u*(pole@u))
 l=np.linalg.norm(pos(local[b]));h=np.linalg.norm(pos(local[c]))
 q=min(d*.5+(l*l-h*h)/(2*d),l)
 B=A+q*u+sqrt(max(0,l*l-q*q))*V
 for k,X,Y in [(a,A,B),(b,B,C)]:
  R=rot(rest[k]);P[k]=tf(X,towards(R[:,1],Y-X)@R)
def pose(G,L=None,slide=0,mag=None,press=0):
 P={'view':rest['view'],'chest':rest['chest']}
 P.update({k:G for k in names[38:]})
 P['slide']=G@tf([0,-slide,0])
 P['part1']=G@tf([0,-slide*.1,0])
 P['mag']=G if mag is None else mag
 P['mag2']=P['mag']
 P['muzzle']=P['part1']@tf([0,148.7,66.3])
 P['port']=G@tf([15,39-slide,68])
 P['trigger']=G@tf([0,44.2,34.45])@tf(r=rx(-11*press))@tf([0,-44.2,-34.45])
 for s in 'RL':
  T=G if s=='R' or L is None else L
  H=hands[s]
  for k in list(H):
   if not k.startswith(('fore','upper')):P[k]=T@H[k]
  solve(P,s)
 # Finger curls with the trigger shoe
 for k in ['index2.R','index3.R']:
  P[k]=G@tf([0,-2.3*press,0])@inv(G)@P[k]
 return P
idle=tf([114,246,-142],rz(15)@rx(5)@ry(-6))
aim=tf([0,282,-82.95])
def smooth(t):
 u=min(1,max(0,t))
 return u*u*(3-2*u)
def track(t,keys):
 for (i,a),(j,b) in zip(keys,keys[1:]):
  if t<=j:
   f=smooth((t-i)/(j-i))
   if isinstance(a,np.ndarray) and a.shape==(4,4):return blend(a,b,f)
   return a+f*(b-a)
 return keys[-1][1]
def hold(x,f,h,yaw=0,pitch=0,roll=0):
 return tf([x,f,h],rz(yaw)@rx(pitch)@ry(roll))
def index_clear(P,f):
 # straighten the trigger finger along the frame during handling
 G=P['gun']
 for i,(a,b) in enumerate(zip([(25,31,24),(23,54,28),(22,70,32)],[(23,54,28),(22,70,32),(21,85,38)])):
  k='index%d.R'%(i+1);r=rot(hands['R'][k])
  T=tf(a,towards(r[:,1],np.subtract(b,a))@r)
  P[k]=blend(P[k],G@T,f)
 return P
def fingers(P,L,spread,cup=0):
 # Progressive release at each knuckle before regripping.
 for i,k in enumerate(('index','middle','ring','little')):
  first=pos(hands['L'][k+'1.L'])
  A=tf(first,rz((17+3*i)*spread-(7+3*i)*cup)@rx((1-i)*spread*5))@tf(-first)
  for j in range(1,4):
   name=k+str(j)+'.L';B=hands['L'][name];q=pos(B)
   if j>1:A=A@tf(q,rz(13*spread-8*cup))@tf(-q)
   P[name]=L@A@B
 for i in range(1,4):
  k='thumb'+str(i)+'.L';P[k]=L@tf([-6*spread+4*cup,-5*cup,5*spread])@hands['L'][k]
 return P
def reload_pose(f,empty):
 # Hold high, cant the well, draw down the old magazine. The new one enters from below frame.
 G=track(f,[(0,idle),(10,hold(111,313,-92,23,17,24)),(18,hold(103,328,-85,31,14,24)),(32,hold(111,315,-92,28,16,21)),(43,hold(101,336,-84,30,15,23)),(50,hold(107,323,-90,26,16,22)),(53,hold(105,325,-85,26,17,22)),(56,hold(104,326,-88,26,16,22)),(62 if empty else 58,hold(113,315,-101,23,13,16)),(74 if empty else 68,idle)])
 sl=track(f,[(0,0),(2,33),(59,33),(61,0)]) if empty else 0
 if empty and 60<f<66:G=G@tf([0,3*sin((f-60)*pi/6),0],rx(-1.8*sin((f-60)*pi/6)))
 travel=track(f,[(0,0),(12,0),(19,96),(25,250),(29,290),(32,266),(42,90),(45,69),(51,0)])
 M=G@tf([0,-.28*travel,-travel])
 # once clear of the mouth the support hand arcs towards the belt
 if travel>74:
  d=smooth((travel-74)/167)
  M=tf([-85*d,20*d,0])@M@tf(r=ry(-15*d))
 cup=tf([3,-26,-27],rz(1))
 if f<12:
  C=track(f,[(0,tf()),(6,hold(-22,-9,-33,7,-7,-6)),(12,cup)])
 elif f<53:C=cup
 else:
  back=68 if empty else 64
  C=track(f,[(53,cup),(57,hold(-17,-11,-28,5,-7,-6)),(back,tf())])
 P=pose(G,M@C,sl,M)
 loosen=track(f,[(0,0),(6,.85),(12,0),(53,0),(57,.78),(65 if empty else 63,0)])
 hold_mag=track(f,[(0,0),(10,0),(15,1),(46,1),(53,0)])
 fingers(P,M@C,loosen,hold_mag)
 # press release
 for i in range(2,4):
  k='thumb'+str(i)+'.R'
  w=track(f,[(0,0),(8,1),(13,1),(17,0)])
  P[k]=G@tf([w*4,w*9,w*2])@inv(G)@P[k]
 # lift thumb onto slide catch
 if empty:
  a=track(f,[(0,0),(51,0),(57,1),(60,1),(65,0)])
  for i in range(1,4):
   k='thumb'+str(i)+'.R';P[k]=G@tf([3*a,5*a,5*a])@tf(r=rx(12*a))@inv(G)@P[k]
 return index_clear(P,smooth(min(f,(76 if empty else 69)-f)/7))
actions={'idle':90,'run':18,'draw':21,'away':12,'fire':14,'aim-in':6,'aim-idle':60,'aim-fire':15,'reload':69,'reload-empty':76,'look':90}
def action(name,f):
 duration=actions[name];t=f/duration;phase=t*2*pi
 if name.startswith('reload'):return reload_pose(f,name=='reload-empty')
 if name=='idle':
  G=idle@tf([1.45*sin(phase),1.4*(1-cos(phase)),2.5*sin(phase)],rx(.41*sin(phase))@ry(.42*(1-cos(phase))))
 elif name=='aim-idle':
  G=aim@tf([0,2*(1-cos(phase)),0],ry(.25*sin(phase)))
 elif name=='aim-in':G=blend(idle,aim,smooth(t))
 elif name=='run':
  a=sin(phase);b=sin(phase*2)
  G=blend(idle,hold(127+30*a,245+13*b,-166-10*b,33-8*a,3-3.5*b,-26-10*a),smooth(min(f,18-f)/4))
 elif name in ('draw','away'):
  t=t if name=='draw' else 1-t
  G=track(t,[(0,hold(175,144,-423,9,-27,23)),(.38,hold(151,228,-258,17,-13,8)),(.77,hold(112,256,-144,14,6,-7)),(1,idle)])
 elif name in ('fire','aim-fire'):
  ads=name=='aim-fire'
  kick=track(f,[(0,0),(1,.69),(2,1),(4,.77),(7,.36),(11,-.04),(duration,0)])
  shove=track(f,[(0,0),(1,1),(3,.74),(7,.22),(duration,0)])
  G=(aim if ads else idle)@hold(3*kick,-22*shove,12*kick,-1.9*kick,(10 if ads else 12.5)*kick,-3.3*kick)
  return pose(G,slide=track(f,[(0,0),(1,34),(2,28),(4,0)]),press=track(f,[(0,0),(1,1),(5,1),(10,0)]))
 elif name=='look':
  G=track(f,[(0,idle),(16,hold(98,273,-93,47,17,-20)),(26,hold(92,250,-79,64,12,-11)),(38,hold(89,246,-77,61,10,-7)),(54,hold(75,282,-88,24,11,45)),(66,hold(75,292,-83,14,13,60)),(74,hold(78,319,-90,17,14,51)),(90,idle)])
  L=G@track(f,[(0,tf()),(17,hold(-31,10,-89,13,-15,1)),(27,hold(-42,12,-181,24,-18,8)),(65,hold(20,-5,-278,12,-17,3)),(81,hold(-25,8,-42,6,-5,-1)),(90,tf())])
  spread=track(f,[(0,0),(10,.86),(28,.17),(70,.18),(80,.74),(90,0)])
  return index_clear(fingers(pose(G,L=L),L,spread),smooth(min(f,90-f)/10))
 return pose(G)
def frames():
 return {k:[action(k,f) for f in range(n+1)] for k,n in actions.items()}
