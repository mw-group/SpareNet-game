"""Independent swivel, scapulae, pole-vector IK, global anchors, delayed periodic controls."""
from form import *
import sys
sys.path.insert(0,'refs')
from rig import curve
sys.path.pop(0)
def ik(a,b,pole,l1=1.29,l2=1.27):
 line=unit(b-a);d=np.clip(length(b-a),.77,l1+l2-.0005)
 q=(l1*l1-l2*l2+d*d)/(2*d)
 return a+line*q+sqrt(l1*l1-q*q)*perp(pole,line),a+d*line

class Pose:
 def __init__(self):
  self.t={'root':(O,I)}
 def point(self,name,p):
  o,r=self.t[name];return o+r@(p-bones[name][1])
 def link(self,n,r=None,at=None):
  par,a,b=bones[n];self.t[n]=(self.point(par,a) if at is None else at,self.t[par][1] if r is None else r)
 def body(self,sp=0,ch=0,tw=0,bank=0,yaw=0,dr=0,nod=0,look=0,eyePitch=0,shift=O,tuck=0):
  self.swivel=rot(Z,yaw)
  self.link('drum',rot(Z,dr))
  self.link('spine',rot(Z,yaw),bones['spine'][1]+shift)
  c=rot(Z,yaw+tw)@rot(X,ch)@rot(Y,bank)
  self.link('chest',c,self.point('spine',bones['chest'][1])+rot(Z,yaw)@v(0,-.69*sin(radians(sp)),0))
  self.link('coils',c@rot(X,nod)@rot(Z,look*.21))
  self.link('eye',self.t['coils'][1]@rot(Z,look)@rot(X,eyePitch))
  self.link('ends',self.t['coils'][1]@rot(X,tuck),self.point('coils',bones['ends'][1]))
  a,R=self.t['eye']
  self.t['eye']=a-self.t['coils'][1]@Y*(.00032*look**2+.00041*eyePitch**2),R
 def arm(self,k,wrist,pole,D,T,roll=0,thick=1,reach=0,lift=0,fingers=0,thumb=0,slide=O):
  s=sides[k];A,E,B,U,F,P,C=arms[k]
  d,h,t=hands[k]
  r=self.t['chest'][1]@rot(Z,-s*reach)@rot(Y,-s*lift)
  self.link('shoulder'+k,r)
  a=self.point('shoulder'+k,A)+slide
  e,b=ik(a,wrist,pole)
  u,f=unit(e-a),unit(b-e)
  # Parallel transport across the two bends. Twist at the cuff shared with forearm.
  upper=turn(self.swivel@U,u)@self.swivel
  lower=turn(u,f)@upper@turn(F,U)
  hand=basis(D,T)@basis(d,t).T
  target=turn(unit(D),f)@hand@turn(F,d)
  ref=perp(-Y,F);a0=lower@ref;a1=target@ref
  twist=np.degrees(np.arctan2(f@np.cross(a0,a1),a0@a1))
  upper=rot(u,twist*.17)@upper
  lower=rot(f,twist*.61+roll*.76)@lower
  self.link('arm'+k,upper,a)
  self.link('wind'+k,rot(u,roll)@upper@(I*thick+(1-thick)*np.outer(U,U)))
  self.link('fore'+k,lower,e)
  self.link('hand'+k,hand,b)
  self.link('grip'+k)
  self.link('fingers'+k,hand@rot(t,-s*fingers))
  self.link('fingers2'+k,hand@rot(t,-s*1.94*fingers))
  self.link('thumb'+k,hand@rot(d,-s*thumb))
 def cable(self):
  g=self.point('handL',bones['gripL'][1])
  A=self.point('shoulderL',guide1);B=self.point('shoulderL',guide2)
  for j,(p,q) in enumerate(zip([g,A,B],[A,B,anchor])):
   n='bundle'+str(j+1)
   a,b=bones[n][1:];u=unit(b-a)
   self.link(n,turn(u,unit(q-p))@(I+np.outer(u,u)*(length(q-p)/length(b-a)-1)),p)
 def matrix(self):
  return np.array([np.column_stack((self.t[n][1],self.t[n][0]-self.t[n][1]@a)) for n,(_,a,b) in bones.items()])
def deform(m,M):
 return np.einsum('nij,nj->ni',(m.wt@M.reshape(len(bones),12)).reshape(-1,3,4),np.c_[m.p,np.ones(len(m.p))])

WR=v(-2.095,-1.135,.804);WL=v(1.52,-1.627,2.269)
PR=v(-1,.335,-.19);PL=v(1,.28,-.64)
DR=v(.177,-.385,-.926);TR=v(.818,-.57,.13);DL=v(-.57,-.75,.34);TL=v(.08,.1,1)
def bind():
 p=Pose();p.body();p.arm('R',WR,PR,DR,TR);p.arm('L',WL,PL,DL,TL);p.cable()
 return p
# The cable is keyed in world space, rigid transforms with sliding joints.
def rope(p,r):
 g=p.t['gripL'][0];g0=r.t['gripL'][0]
 A=p.point('shoulderL',guide1);B=p.point('shoulderL',guide2)
 for j,(a,b,c,d) in enumerate(zip([g0,guide1,guide2],[guide1,guide2,anchor],[g,A,B],[A,B,anchor])):
  n='bundle'+str(j+1);R=turn(unit(b-a),unit(d-c))
  if j==2:c=anchor-R@(anchor-a)
  p.t[n]=c,R

def transforms(p,r):
 out=[]
 for n in bones:
  a,A=r.t[n];b,B=p.t[n]
  rot=B@A.T if not n.startswith('bundle') else B
  out.append(np.column_stack([rot,b-rot@a]))
 return np.array(out)

duration={'sits':120,'sits2':78,'turns':60}
def solve(r,name,t):
 p=Pose()
 def c(keys,delay=0):
  def phase(j):return curve(j-delay,keys,duration[name])
  if t==1 or t==duration[name]-1:
   return phase(0)+(phase(1)-phase(-1))*(.5 if t==1 else -.5)
  return phase(t)
 def yieldto(delay):
  return c([(0,0),(17,.065),(45,.88),(58,1),(76,.693),(105,-.051),(120,0)],delay)[0]
 if name=='sits':
  a,b,d,e,f,g=map(yieldto,[0,2,5,8,11,14])
  look,nod=c([(0,-9,1),(26,-3,-4),(59,12,-7),(87,4,3),(120,-9,1)],9)
  p.body(-2.65*f,-3.8*e,-2.2*f,-2.05*d,nod=-1.9*g,look=look,eyePitch=nod)
  p.arm('L',WL+v(-.033,.017,.187)*a,PL+.13*b*X,DL-.083*b*Y+.079*b*Z,TL,5*d,1+.016*e,reach=1.6*b,lift=2*b,fingers=1.05*b)
  p.arm('R',WR+v(-.067,-.114,.078)*f,PR,DR-.098*e*Y,TR,-5*g,1-.013*f,reach=2*e,fingers=-4.6*g,thumb=1.6*g)
 elif name=='sits2':
  a=c([(0,0),(42,1),(78,0)])[0]
  p.body(7,15,tw=2,nod=3,eyePitch=5,tuck=0)
  for k in ['chest','coils','eye','ends']:
   b,B=p.t[k];p.t[k]=b-.03*a*Z,B
  a0,R0=p.t['ends']
  p.t['ends']=a0+.232*Z,R0@np.diag([.756,1.,1.])
  for k,s in sides.items():
   d=unit(v(-s,-.58,.18 if s==1 else .2495));t1=perp(v(.14,.05,1),d)
   g=v(.012,-2.16,2.234) if s==1 else v(.027,-2.181,1.502)
   p.arm(k,g-.38*d-.259*s*np.cross(d,t1),v(s,.13,-.22),d,t1,-4*s,1.,reach=8 if s>0 else 8.23,lift=-2,fingers=1)
 elif name=='turns':
  def lag(i):
   return c([(0,0),(12,-4),(28,-12),(41,-8.2),(54,1.42),(60,0)],i)[0]
  a,b,d,e=[lag(i) for i in (0,2,5,8)]
  p.body(-a*.12,-d*.23,tw=b-a,bank=.16*b,yaw=a,dr=-90*t/60,nod=.19*e,look=-.51*e)
  for k,w,pole,D,T in [('L',WL,PL,DL,TL),('R',WR,PR,DR,TR)]:
   s=sides[k];Q=rot(Z,b+.25*(d-b))
   p.arm(k,Q@w-.006*e*Z,Q@pole,Q@D,Q@T,roll=.115*e*s,reach=-.025*b*s)
 else:stress(p,name)
 rope(p,r)
 return p
hard=['draw','cast','haul','reach','strike','tie','slump']
def stress(p,name):
 if name=='draw':
  p.body(-5,-9,tw=-32,bank=8,nod=8,look=13)
  p.arm('R',v(-2.477,2.35,2.373),v(-1,0,-.5),v(.04,.92,.27),X,reach=0,lift=0,slide=v(-.24,.07,-.06))
  p.arm('L',v(.62,-2.63,1.91),v(1,.4,-.48),v(-1,-.28,.32),Z,reach=17)
 if name=='cast':
  p.body(21,29,tw=28,bank=-9,nod=-9,look=-14)
  p.arm('R',v(-.62,-4.13,1.436),v(-1,0,-.2),-Y,.5*X+Z,reach=29,lift=-8,fingers=-14)
  p.arm('L',v(2.514,.48,1.071),v(1,0,.6),v(.21,.11,-1),Y,reach=-4,slide=v(.14,-.05,0))
 if name=='haul':
  p.body(4,14,tw=11,bank=4,nod=4)
  p.arm('L',v(.47,-2.256,2.356),v(1,.24,-.32),v(-1,-.86,.266),Z,reach=17,slide=v(.165,-.076,.08))
  p.arm('R',v(-.25,-2.378,1.421),v(-1,.48,-.41),v(.89,-.35,.21),Z,reach=16)
 if name=='reach':
  p.body(-7,-12,tw=7,bank=13,nod=0,look=-11)
  p.arm('R',v(-2.2,-.99,6.08),v(-1,-.18,.5),Z,-Y,reach=2,lift=0,fingers=-24,slide=v(-.75,-.52,.06))
  p.arm('L',v(2.435,-1.38,.979),v(1,.32,-.26),v(-.18,-.76,-.61),-X)
 if name in ('strike','tie','slump'):
  angle=180 if name=='tie' else 0;R=rot(Z,angle)
  sp,ch={'strike':(28,41),'tie':(46,48),'slump':(27,43)}[name]
  p.body(sp,ch,yaw=angle,nod=-9 if name!='tie' else -4)
  if name=='strike':
   # The sleeves settle over the joint as the two spindles meet the ground.
   p.arm('R',v(-1.507,-2.98,.478),v(-.21617844,.22058498,-1),v(0,-1,.21),v(1,0,.2),
         reach=10.5294,lift=-16.93525,fingers=-2,slide=v(-.360074,-.524753,-.402774),thick=.81)
   p.arm('L',v(1.507,-2.98,.398),v(.375,-.155,-1),v(0,-1,.21),v(-1,0,.2),
         reach=19.185,lift=-16.613,fingers=-2,slide=v(.355,-.47768,-.481))
   for k in sides:
    a,f=p.t['fore'+k];u=p.t['arm'+k][1]@arms[k][3]
    p.t['fore'+k]=a+(.10547*u if k=='R' else .03405*f@arms[k][4]),rot(f@arms[k][4],-3 if k=='R' else 38)@f
   return
  for k,s in sides.items():
   w,pole,d,t,reach,lift,op={
    'tie':((.868*s,-2.81,.445),(1.12*s,.1,-.36),(-s,-.82,-.21),(0,0,1),11,-11,6),
    'slump':((1.79*s,-2.29,.278),(.71*s,.21,-.86),(.106*s,-1,-.208),(s,0,.04),4,-14,-19)
   }[name]
   p.arm(k,R@v(*w),R@v(*pole),R@v(*d),R@v(*t),reach=reach,lift=lift,fingers=op,slide=R@v(.192*s,-.183,-.11) if name=='tie' else R@v(.124*s,-.302,-.291))
   if name=='slump' and k=='R':p.arm('R',v(-1.79,-2.36,.36),v(-.67,.14,-1),v(-.025,-1,-.44),v(-1,0,-.13),reach=4,lift=-14,fingers=-19,slide=v(-.156,-.26,-.17))
   # Roll the axle to keep the dangling tails clear of the floor.
   a,R0=p.t['fore'+k]
   roll={'tie':(-9,-58),'slump':(-64,-24)}[name][s>0]
   p.t['fore'+k]=a,rot(R0@arms[k][4],roll)@R0
