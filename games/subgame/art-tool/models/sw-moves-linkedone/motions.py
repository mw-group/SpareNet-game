import sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from garment import *
m=create()
rest=pose('lies')
R=rot
def orient(x=0,y=0,z=0):
 return R(Z,z)@R(X,x)@R(Y,y)
def body(x,y,z,h,s,c,n,d,flip=False):
 rig=Rig()
 def mat(x=0,y=0,z=0):return R(Y,y)@R(X,x)@R(Z,z) if flip else orient(x,y,z)
 rig.d['hips']=v(x,y,z),mat(*h)
 for b,a in zip(('spine','chest','neck','head'),(s,c,n,d)):rig.link(b,mat(*a))
 for k in sides:
  for l in ['leg','shin','foot']:rig.link(l+k,R(Y,180) if flip else I)
 return rig
# Frame time throughout. Non-looping, non-uniform cubic handles with a stop
# at every local extremum. The impact uses extra samples within a frame.
lengths=dict(clutch=57,fallen=39,hurt=13.5,open=66,killed=48,rise=27,die=84)
def c(t,*points):
 a=np.array(points,float)
 if t<=a[0,0]:return a[0,1:]
 if t>=a[-1,0]:return a[-1,1:]
 j=np.searchsorted(a[:,0],t,side='right')-1
 h=np.diff(a[:,0]);b=a[:,1:]
 d=np.diff(b,axis=0)/h[:,None]
 def m(i):
  if i==0 or i==len(a)-1:return 0
  x,y=d[i-1:i+1]
  return np.where(x*y>0,2*x*y/np.where(abs(x+y)>1e-10,x+y,1),0)
 u=(t-a[j,0])/h[j]
 return b[j]+(b[j+1]-b[j])*u*u*(3-2*u)+u*(1-u)*h[j]*((1-u)*m(j)-u*m(j+1))
def ease(t,a,b):return c(t,(a,0),(b,1))[0]
def mix(a,b,u):return a+u*(b-a)
def mr(a,b,t):
 # shortest spherical arc
 Q=b@a.T
 e=np.degrees(np.arccos(np.clip(.5*(np.trace(Q)-1),-1,1)))
 if e<.00001:return a
 return R(v(Q[2,1]-Q[1,2],Q[0,2]-Q[2,0],Q[1,0]-Q[0,1]),e*t)@a
def palm(k):return bones['hand'+k][1]
def start(r,t,end=None):
 weight=ease(t,0,4)
 if end:weight=min(weight,ease(end-t,0,5))
 for n,(p,q) in rest.d.items():
  if n in ('root','hips'):continue
  else:r.link(n,mr(q,I,weight)@r.d[n][1])
 return r
def linkarm(r,k,cl,goal,pole,hand=I):
 r.link('shoulder'+k,r.d['chest'][1]@cl)
 A=r.link('arm'+k)
 d=np.linalg.norm(goal-A)
 if d>898:goal=A+unit(goal-A)*(917.6-19.6*np.exp(-(d-898)/19.6))
 r.arm(k,goal,hand,pole)
def wrist(k,x=0,y=0,z=0):
 return R(Z,z)@R(X,x)@R(Y,y)
def clutch(t):
 hip=c(t,(0,0,30,128,0,0),(8,24,46,149,-26,2),(10.5,29,49,151,-31,2),(21,29,49,151,-31,2),(24,-37,-53,163,-4,1),(27,-62,-88,139,0,0),(36,-62,-88,130,0,0),(44,-62,-88,130,0,0),(54,0,30,128,0,0))
 s=c(t,(.7,0,0),(9,-47,13),(10.5,-48,13),(21,-48,13),(24,-9,2),(28,7,0),(39,5,0),(44,2,0),(55,0,0))
 b=c(t,(1,0,0,0),(9.5,-42,31,-10),(10.5,-42,31,-10),(21,-42,31,-10),(23,-24,26,4),(24,-3,6,8),(28,5,-3,3),(38,4,-2,3),(44,3,0,2),(56,0,0,0))
 n=c(t,(2,0,0,0),(10,-18,10,-5),(21,-17,10,-5),(24,-10,5,4),(29,-3,1,1),(36,-3,0,1),(42,-5,-4,0),(48,-3,-4,-1),(56,0,0,0))
 d=c(t,(3,0,0,0),(10.5,-8,5,-9),(21,-6,5,-10),(24,-12,0,0),(30,-2,-9,4),(34,-2,-9,4),(42,-5,-12,-13),(46,-5,-12,-12),(57,0,0,0))
 r=body(*hip[:3],hip[3:],s,b,n,d)
 for k,u in sides.items():
  a=c(t,(0,0,0,0),(7.7,3.1,-u*.6,.8),(21,2.9,-u*.7,.7),(25.5,4,-u*2,1.4),(34,1,-u*1,.65),(39,0,-u*1,0),(42,0,-u*1,0),(49,3.8,-u*.5,1.8),(56,0,0,0))
  r.link('leg'+k,orient(a[0],0,a[1]))
  r.link('shin'+k,orient(a[2],0,a[1]*.6))
  r.link('foot'+k,orient(a[2]*1.7,0,a[1]*.32))
 # left support. Solve elbow then track the knuckles with the two-link IK.
 cl=c(t,(1,0,0,0),(10,0,0,3),(21,0,0,3),(25,0,4,4),(40,0,2,3),(56,0,0,0))
 r.link('shoulderL',r.d['chest'][1]@orient(*cl))
 A=r.link('armL')
 ez,ey,fx=c(t,(0,224,-281,-275),(9.5,44,-306,-171),(16.5,44,-306,-171),(21,44,-306,-171),(25,118,-246,-147),(29,61,-282,-156),(44,61,-282,-156),(51,243,-289,-230),(57,224,-281,-275))
 ez=max(ez,A[2]-448)
 E=v(A[0]+sqrt(max(0,L*L-(A[2]-ez)**2-(A[1]-ey)**2)),ey,ez)
 wz=c(t,(1,49),(5.5,79),(9.5,49),(16.5,49),(21,61),(24,133),(28,49),(44,49),(49,93),(56,49))[0]
 B=E+v(fx,-sqrt(max(0,M*M-fx*fx-(wz-ez)**2)),wz-ez)
 B=mix(palm('L'),B,ease(t,1,9.5)*(1-ease(t,44,56)))
 pl=mix(bind['L'][0],(E-A)/430,ease(t,.5,9)*(1-ease(t,45,55)))
 linkarm(r,'L',orient(*cl),B,pl)
 # right sleeve leads, palm stays behind the elbow until release
 cl=c(t,(1,0,0,0),(9,0,12,3),(21,0,12,3),(24,0,0,13),(29,0,-3,9),(44,0,-1,8),(56,0,0,0))
 B=c(t,(2,*palm('R')),(5,-789,-697,405),(8,-667,-190,1034),(10.5,-326,126,1196),(21,-323,134,1184),
     (22,-493,-242,1112),(23,-417,-770,846),(23.72,-182,-997,474),
     (24,-68.626,-1099.738,309.353),(24.258,-48,-1240,139),(25.7,-162,-1374,86),
     (32,-185,-1379,62),(44,-192,-1378,62),(50,-422,-1136,151),(56.8,*palm('R')))
 pl=c(t,(1,*bind['R'][0]),(6,-.7,.2,1),(10,-.88,.81,.17),(21,-.88,.81,.17),(23,-1,.15,.66),(24,-1,.1,.3),(27,-1,.03,.06),(45,-1,.12,.06),(53,-1,.22,.75),(57,*bind['R'][0]))
 a=c(t,(2,0,0,0),(5,14,-13,-25),(8,-44,-15,-17),(10.5,-105,-7,11),(21,-107,-8,12),(23,-27,-27,15),(23.72,-4,-60,27),(24,0,-78,21),(25.7,-13,-76,1),(29,-21,-71,-4),(44,-25,-68,-4),(50,-8,-49,-16),(57,0,0,0))
 linkarm(r,'R',orient(*cl),B,pl,wrist('R',*a))
 return start(r,t,57)
def hurt(t):
 w=lambda s,e,b:ease(t,s,e)*(1-ease(t,e+.7,b))
 h=w(.1,4,12);s=w(.7,4.6,12.5);q=w(1,5,13)
 n=w(1.8,5.5,13.2);d=w(2.4,6,13.5)
 r=body(-18*h,30+47*h,128+13*h,(-14*h,2*h),(-22*s,-3*s),(5*q,-8*q,-7*q),(23*n,-6*n,-18*n),(31*d,-13*d,-25*d))
 f=w(1.7,5.1,13)
 linkarm(r,'R',orient(0,0,-9*f),palm('R'),bind['R'][0]+v(0,.2,-.45)*f)
 g=w(2,5.9,13.4)
 B=mix(palm('L'),v(171,-398,54),g)+Z*13*sin(g*pi)
 linkarm(r,'L',orient(0,4*f,4*f),B,v(1,.42+.07*f,.044-.55*f),wrist('L',0,5*g,-15*g))
 return start(r,t,13.5)
def die(t):
 h=c(t,(0,0,30,128,0),(9,13,73,139,-9),(22,-53,-43,134,-4),(42,-66,-79,131,0),(58,-66,-79,129,0))
 s=c(t,(1,0,0),(11,-11,4),(24,-5,6),(46,5,0),(56,6,0))
 b=c(t,(2,0,0,0),(10,-4,12,-9),(23,-3,7,4),(34,-2,4,5),(48,10,-19,1),(54,11,-21,0))
 n=c(t,(3,0,0,0),(13,-1,6,-12),(27,-15,3,5),(34,-14,3,5),(46,-6,-18,6),(49,-5,-19,6))
 d=c(t,(4,0,0,0),(15,0,0,-17),(29,-21,-3,-6),(34,-19,-3,-6),(48,-4,-38,2))
 r=body(*h[:3],h[3:],s,b,n,d)
 for k,u in sides.items():
  sag=ease(t,6,43)
  r.link('leg'+k,R(Z,-u*6*sag));r.link('shin'+k,R(Z,-u*4*sag));r.link('foot'+k,R(Z,-u*9*sag))
 a=ease(t,3,36)
 goal=c(t,(5,*palm('L')),(29,471,-613,49),(55,844,-625,49))
 linkarm(r,'L',orient(0,-4*a,9*a),goal,mix(bind['L'][0],v(1,.95,-.57),ease(t,2,50)),R(Z,26*ease(t,27,55)))
 cl=c(t,(3,0,0,0),(11,0,9,-11),(25,0,-1,8),(43,0,-5,7))
 B=c(t,(6,*palm('R')),(12,-482,-824,102),(19,-323,-1113,210),(26,-286,-1439,182),(36,-289,-1435,166),(48,-349,-1410,79),(60,-374,-1385,34))
 pl=c(t,(4,*bind['R'][0]),(14,-1,.2,.61),(29,-1,.04,.4),(57,-1,0,-.3))
 a=c(t,(6,0,0,0),(13,-1,36,22),(21,-17,70,16),(32,-21,4,-12),(44,-8,0,-13),(60,0,0,-12))
 linkarm(r,'R',orient(*cl),B,pl,wrist('R',*a))
 return start(r,t)
def motion(name,t):
 return opened(t) if name=='open' else globals()[name](t)
def tumble(p,fall=0,kill=None,release=0,getup=0):
 # p=0 prone, 8 on the side, 15 face up
 t=p
 def path(*a,dt=0):return c(t+dt,*a)
 h=path((0,0,30,128,0,0,0),(3,23,49,167,2,29,3),(7,33,37,240,6,89,7),(11,-14,20,213,12,151,0),(14,-33,18,151,15,180,-3))
 s=path((.5,0,0,0),(4,-9,32,0),(8,-5,92,-19),(12,28,164,-2),(14,30,180,0))
 b=path((1,0,0,0),(4,-15,23,4),(8,-6,89,-29),(11,8,139,-26),(12,11,155,-11),(14.5,15,180,2))
 n=path((2,0,0,0),(6,-17,43,-26),(9,-4,98,-37),(12,-7,143,-6),(15,-12,180,-7))
 d=path((2.5,0,0,0),(6,-13,31,-20),(9,-4,92,-39),(13,-5,158,-7),(15,-15,184,-12))
 # The slant of the sword drives the sternum back into the iron.
 def load(lag=0):
  if kill is None:return 0
  return c(kill-lag,(18,0),(21,1),(25,.91),(31.5,.87),(36,0))[0]
 def draw(lag=0):
  if kill is None:return 0
  return c(kill-lag,(31.5,0),(35.8,1),(42,0))[0]
 g=load(1);i=draw(1)
 h+=v(5,49,13,1,0,0)*g+v(-4,-26,9,3,0,0)*i+v(-4,8,0,0,0,0)*release
 s+=v(-3,1,1)*load(.5)+v(6,-3,2)*draw(.5)
 b+=v(-3,-2,1)*load()+v(8,3,0)*draw()
 n+=v(27,-5,11)*load(1.2)+v(-4,6,2)*draw(1.2)+v(1,3,-1)*release
 d+=v(36,-21,17)*load(2)+v(10,4,0)*draw(2)+v(2,10,-10)*release
 h=mix(h,v(37,48,218,-10,90,5),fall)
 s=mix(s,v(10,89,-14),fall)
 b=mix(b,v(10,79,-23),fall)
 n=mix(n,v(-2,66,-10),fall)
 d=mix(d,v(19,42,-5),fall)
 r=body(*h[:3],h[3:],s,b,n,d,flip=True)
 for k,u in sides.items():
  def rolled(a):return R(Y,a[1])@R(X,a[0])@R(Z,a[2]*u)
  thigh=path((0,0,0,0),(4,4+u*4,31,0),(8,0+u*2,92,3),(12,10,142,3),(15,14,180,-8))
  shin=path((.7,0,0,0),(4,3+u*4,24,2),(8,12+u*3,82,10),(12,8,133,0),(15,8,180,2))
  foot=path((1,0,0,0),(6,4,40,5),(9,4,90,6),(13,9,144,-7),(15,14,180,-9))
  thigh=mix(thigh,v(-17 if u>0 else -60,90,6 if u>0 else 8),fall)
  shin=mix(shin,v(21 if u>0 else 18,90,8 if u>0 else 42),fall)
  foot=mix(foot,v(23 if u>0 else 3,87,6 if u>0 else 33),fall)
  if u>0:thigh[2]+=8*4*fall*(1-fall)
  thigh+=v(-1,2,2)*load(2)+v(-1,1,1)*draw(1.7)
  shin+=v(1,4,4)*load(3)+v(1,2,1)*draw(3)
  foot+=v(5,3,7)*load(4)+v(3,1,2)*draw(4)
  for nm,j in zip(['leg','shin','foot'],[thigh,shin,foot]):r.link(nm+k,rolled(j))
 # Tuck below. Pull the lower sleeve through first
 ang=b[1]
 cl=path((0,0,0,0),(4,0,3,-26),(8,0,3,-12),(11,0,3,-12),(14,0,0,-8))
 B=path((0,*palm('L')),(4,494,-1068,89),(7,292,-1297,148),(9,-128,-1320,125),(11,-524,-1216,96),(12,-704,-1053,77),(14,-854,-686,44))
 pl=path((0,*bind['L'][0]),(4,1,.42,.17),(7,1,0,-.02),(9,1,.02,-.46),(11,1,.23,-.4),(12,1,.63,-.16),(14,1,1,.0))
 a=path((0,0,0,0),(4,0,30,0),(8,0,82,12),(12,0,148,-18),(14.5,0,180,25))
 B+=v(378,94,321)*load(2.2)+v(46,10,94)*draw(2)+v(-44,40,0)*release
 a+=v(18,-24,26)*load(2.5)+v(-6,-18,0)*draw(2.6)
 B=mix(B,v(399,-1334,44),fall)+v(0,-25,0)*4*fall*(1-fall)
 pl=mix(pl,v(1,.12,.02),fall)
 a=mix(a,v(0,96,10),fall)
 linkarm(r,'L',orient(*cl),B,R(Y,ang)@pl,R(Y,a[1])@R(X,a[0])@R(Z,a[2]))
 cl=path((0,0,0,0),(5,0,2,4),(10,0,3,-7),(15,0,0,-12))
 B=path((0,*palm('R')),(3,-419,-893,34),(6,-548,-819,456),(9,-109,-680,926),(12,575,-587,586),(15,943,-545,20))
 pl=path((0,*bind['R'][0]),(5,-1,.4,.18),(9,-1,.9,.15),(12,-.8,.9,0),(15,-1,1,.0))
 a=path((0,0,0,0),(4,0,0,0),(8,6,66,-12),(12,-3,135,-24),(15,0,180,-30))
 B+=v(-344,-40,434)*load(2.7)+v(-32,-59,91)*draw(2.6)+v(21,65,0)*release
 a+=v(8,-30,-26)*load(3.3)+v(-8,-12,2)*draw(3.2)+v(0,0,-9)*release
 cl+=v(0,-39,0)*fall
 B=mix(B,v(-498,-612,133),fall)+v(-73,-57,142)*4*fall*(1-fall)
 pl=mix(pl,v(-.89,.47,-.16),fall)
 a=mix(a,v(15,28,45),fall)
 B+=v(117,-115,-112)*getup
 pl+=v(0,-.42,.33)*getup
 linkarm(r,'R',orient(*cl),B,R(Y,ang)@pl,R(Y,a[1])@R(X,a[0])@R(Z,a[2]))
 return start(r,p)
def opened(t):return tumble(min(t,15))
def fallen(t):
 return tumble(c(t,(21,7.7),(27,6.55),(32,3.8),(39,0))[0],fall=1-ease(t,21,34))
def killed(t):return tumble(15,kill=t,release=ease(t,34,46))
def rise(t):
 return tumble(c(t,(0,15),(7,12),(12,8),(19,3.9),(27,0))[0],release=1-ease(t,0,7),getup=ease(t,0,10)*(1-ease(t,13,22)))
