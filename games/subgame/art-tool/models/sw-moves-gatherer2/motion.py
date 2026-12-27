"""Direct the accepted rope-gatherer controls in metres, Blender coordinates, frames from zero."""
from asset import *
from dataclasses import dataclass
clips=dict(grasp=102,glance=33,gather=90,hurt=15,hurt2=15,open=90,killed=48,rise=42,ties=186,tied=120,die=180)

def ease(t,a,b):
 u=max(0.,min(1.,(t-a)/(b-a)));return u*u*(3-2*u)
def path(t,*keys):
 # Broken, slope-limited cubic handles. No bounce at a stop or corner.
 if t<=keys[0][0]:return keys[0][1]
 if t>=keys[-1][0]:return keys[-1][1]
 j=next(k-1 for k,x in enumerate(keys) if x[0]>t)
 a,A=keys[j];b,B=keys[j+1];u=(t-a)/(b-a)
 def handle(i):
  if i==0 or i==len(keys)-1:return 0
  x,l=keys[i-1];y,m0=keys[i];z,h=keys[i+1]
  f=(m0-l)/(y-x);g=(h-m0)/(z-y)
  return np.where(f*g>0,np.sign(f)*np.minimum(abs((h-l)/(z-x)),1.7*np.minimum(abs(f),abs(g))),0.)
 return mix(A,B,u*u*(3-2*u))+(b-a)*u*(1-u)*((1-u)*handle(j)-u*handle(j+1))
def quat(R):
 a,b0,c=R[0];d,e,f=R[1];g,h,i=R[2]
 return np.linalg.eigh([[a-e-i,b0+d,c+g,h-f],[b0+d,e-a-i,f+h,c-g],[c+g,f+h,i-a-e,d-b0],[h-f,c-g,d-b0,a+e+i]])[1][:,-1]
def orient(t,*keys):
 q=[]
 for a,M in keys:
  Q=quat(M)
  if q and q[-1][1]@Q<0:Q=-Q
  q.append((a,Q))
 return quaternion(path(t,*q).reshape(1,4))[0]
def angle(A,B,t):return orient(t,(0,A),(1,B))
def wrist(k,d,t):return basis(d,t)@basis(hands[k][0],hands[k][-1]).T

# Controls live in the swivel's rotating frame. Keep lengths and pole directions
# separate from palm attitude. Forearm spin is independent of winding.
@dataclass
class Arm:
 w:np.ndarray
 pole:np.ndarray
 M:np.ndarray
 reach:float=0
 lift:float=0
 curl:float=0
 fan:float=0
 twist:float=0
 roll:float=0
 thick:float=1
 slide:object=None
 cuff:float=0
 def __post_init__(self):
  if self.slide is None:self.slide=O
def blendarm(keys,t,delays=(0,0,0,0)):
 out={}
 for name in Arm.__annotations__:
  lag=delays[0 if name in ('reach','lift','slide') else 1 if name in ('pole','twist','cuff') else 3 if name in ('M','curl','fan') else 2]
  out[name]=(orient if name=='M' else path)(t-lag,*[(a,getattr(ctrl,name)) for a,ctrl in keys])
 return Arm(**out)
def idle(k,second=False):
 s=sides[k]
 if second:
  d=unit(v(-s,-.58,.18 if s==1 else .2495));t1=perp(v(.14,.05,1),d)
  g=v(.012,-2.16,2.234) if s==1 else v(.027,-2.181,1.502)
  return Arm(g-.38*d-.259*s*np.cross(d,t1),v(s,.13,-.22),wrist(k,d,t1),8 if s>0 else 8.23,-2,1,0,-61.171295 if s>0 else 25.61984,-4*s)
 if k=='R':return Arm(WR,PR,wrist(k,DR,TR),twist=-3.67)
 return Arm(WL,PL,wrist(k,DL,TL),twist=-84.15)
def limb(p,k,c):
 s=sides[k];Q=p.swivel;A,E,B,U,F,_,_=arms[k]
 scap=p.t['chest'][1]@rot(Z,-s*c.reach)@rot(Y,-s*c.lift)
 p.link('shoulder'+k,scap)
 a=p.point('shoulder'+k,A)+Q@c.slide
 target=Q@c.w-a
 reach=length(target)
 # Soft IK stop, including on the approach to and departure from a high reach.
 cap=2.493+.014*ease(-target[2],0,1.2)
 width=.068-.05*ease(-target[2],.4,1.6)
 if reach>cap-width:target=unit(target)*(cap-width*np.exp(-(reach-cap+width)/width))
 e,w=ik(a,a+target,Q@c.pole)
 u,f=unit(e-a),unit(w-e)
 upper=turn(Q@U,u)@Q
 lower=turn(u,f)@upper@turn(F,U)
 upper=rot(u,c.twist*.17)@upper
 lower=rot(f,c.twist*.61+c.cuff)@lower
 hand=Q@c.M
 p.link('arm'+k,upper,a)
 p.link('wind'+k,rot(u,c.roll)@upper@(I*c.thick+(1-c.thick)*np.outer(U,U)))
 p.link('fore'+k,lower,e)
 p.link('hand'+k,hand,w)
 p.link('grip'+k)
 d,h,t=hands[k]
 p.link('fingers'+k,hand@rot(t,-s*c.curl))
 p.link('fingers2'+k,hand@rot(t,-s*1.94*c.curl))
 p.link('thumb'+k,hand@rot(d,-s*c.fan))
def body(sp=0,ch=0,tw=0,bank=0,yaw=0,z=0,y=0,x=0,nod=0,look=0,pitch=0,tuck=0,ends=0,coil=O):
 p=Pose();p.body(sp,ch,tw,bank,yaw,nod=nod,look=look,eyePitch=pitch,tuck=tuck)
 off=p.swivel@v(x,y,z)
 for n in ['chest','coils','eye','ends']:
  a,R=p.t[n]
  if n!='chest':a=a+p.swivel@coil
  if n=='ends':a+=ends*.232*Z;R=R@np.diag([1-.244*ends,1,1])
  if n=='eye':
   # Keep the knot on the cowl even when he cranes his neck.
   a+=p.t['coils'][1]@Y*max(0,.00032*look**2+.00041*pitch**2-.11)
  p.t[n]=(a+off,R)
 return p

def line(p,amount=0,points=None,route=None):
 rope(p,r)
 if amount==0:return
 # Slide the two bends, keep the knots at the start and at the far cap.
 Q=p.swivel;g=Q.T@p.t['gripL'][0]
 A,B,C=points
 # Fit the three cable controls to the route, accounting for the six
 # hand-weighted rings below them and the long rigid tail above.
 exit=g+Q.T@p.t['handL'][1]@hands['L'][2]*.48
 start=v(1.041,-1.714,2.952)
 for j,(a,d,h,i) in enumerate(zip([start,guide1,guide2],[guide1,guide2,anchor],[exit,A,B],[A,B,C])):
  n='bundle'+str(j+1)
  axis=unit(d-a)
  R=Q@turn(axis,unit(i-h))
  if route is not None:
   u,drop=route
   D=[turn(axis,unit(u0)) for u0 in (v(-.32,-1,.04),v(.62,-.48,-.2))] if j==0 else [turn(axis,unit(u0)) for u0 in (v(.91,-.44,.02),v(-.65,-.71,-.22))]
   if j<2:R=Q@angle(I,angle(*D,drop),u)
   if j==1:R=R@rot(axis,152*u*(1-drop))
  pos=Q@(.5*(h+i))+R@(r.t[n][0]-.5*(d+a))
  old,T=p.t[n]
  if j==2:
   end=mix(old+T@(anchor-guide2),Q@C,amount)
   R=angle(T,R,amount) if amount<1 else R
   R=R@(I+amount*(length(i-h)/length(d-a)-1)*np.outer(axis,axis))
   pos=end-R@(anchor-guide2)
   p.t[n]=pos,R
  else:p.t[n]=mix(old,pos,amount),angle(T,R,amount) if amount<1 else R
def finish(p,amount=0,points=None):
 line(p,amount,points)
 return transforms(p,r)
def rest(name,t):
 return starts['sits2' if name in ('ties','hurt2') else 'sits']
def reaction(name,t):
 second=name=='hurt2'
 if name=='glance':
  D=starts['sits'].copy()
  f=ease(t,1,10.5)-ease(t,22.5,33)
  center=point(D,'eye')
  R=rot(Z,8*f)@rot(X,-34*f)@D[5,:,:3]
  D[5]=np.c_[R,center+v(.042,-.171,.169)*f-R@eye]
  return D
 a=path(t,(0,0),(2,.71),(4,1),(7,.79),(12,.12),(15,0))
 b0=path(t,(1,0),(3,.68),(6,1),(10,.55),(15,0))
 c=path(t,(2,0),(5,.77),(7,1),(11,.64),(15,0))
 if second:p=body(7+3*a,15+10*a,2-5*a,-3*b0,z=-.118*a,nod=3-6*b0,pitch=5+3*c,ends=1,tuck=-6*c)
 else:p=body(-6*a,-9*a,5*b0,4*b0,z=-.086*a,y=.066*a,nod=6*b0,pitch=-3*c,look=-7,tuck=7*c)
 for k,s in sides.items():
  ctrl=idle(k,second)
  ctrl.w=ctrl.w+((v(.014,-.045,-.27) if second else v(-.05,.11,-.043 if s==1 else .136))*c)
  if second:ctrl.cuff=-3.04*s
  ctrl.curl+=2*c;limb(p,k,ctrl)
 return finish(p)
def grasp(t):
 # Torso makes room first, elbows swing out, the empty palms travel last.
 a=path(t,(0,0),(8,.25),(20,.84),(29,1),(72,1.13),(82,.5),(90,-.28),(102,0))
 f=path(t,(1,0),(10,.57),(25,1),(72,1.09),(81,.46),(91,-1.34),(102,0))
 h=path(t,(2,0),(10,1),(29,1.22),(72,1.31),(82,.81),(94,-.13),(102,0))
 p=body(-9*a,-13*f,tw=-3*a,bank=-2*a,z=.43*a,nod=-13*h,look=-7+10*h,pitch=-16*h,tuck=-7*f,ends=.55*f)
 for k,s in sides.items():
  up=Arm(v(2.65*s,-1.57,3.38+.25*s),v(s,.48,-.5),wrist(k,v(-.23*s,-1,.6),-.9*s*X+.6*Z),3,4,-21,17,-38*s,slide=s*.1*X)
  peak=Arm(v(2.047*s,-.98,5.66+.04*s),v(s,.13,-.1),wrist(k,v(-s*.24,-.18,1),-s*X+.27*Y),4,8,-35,29,-88*s,slide=v(.278*s,-.096,.016))
  far=Arm(v(1.974*s,-1.01,5.81+.04*s),v(s,.12,-.11),wrist(k,v(-s*.27,-.16,1),-s*X+.26*Y),4,9,-36,31,-89*s,slide=v(.28*s,-.096,.016))
  sink=Arm(v(2.28*s,-1.65,3.76),v(s,.27,-.39),wrist(k,v(-s*.4,-.89,.62),-.76*s*X+.79*Z),3,4,1,1,-36*s,slide=.11*s*X)
  down=Arm(v(2.27*s,-1.34,.99+.13*s),v(s,.18,-.39),wrist(k,v(-s*.15,-.65,-.73),-.32*s*X+Z),4,-6,4,0,-44*s)
  keys=[(2,idle(k)),(15 if s<0 else 14,up),(28,peak),(70,far),(80 if s<0 else 81,sink),(89 if s<0 else 90,down),(100,idle(k))]
  ctrl=blendarm(keys,t,(0,1,2,2))
  ctrl.curl=path(t,(4,0),(17,-23),(29,-35),(72,-36),(84,3),(92,5),(102,0))
  ctrl.fan=path(t,(6,0),(26,30),(72,31),(86,0))*(.18 if s>0 else 1)
  limb(p,k,ctrl)
 u=ease(t,4,28)-ease(t,75,99)
 return finish(p,u,(v(1.,-1.04,5.84),v(.73,-.64,5.73),anchor))
def haul(t):
 a=path(t,(0,0),(13,1),(29,-.15),(36,.47),(44,-.31),(49,.12),(57,-.6),(66,-.46))
 w=path(t,(0,0),(13,6),(28,-9),(43,9),(58,-5),(67,2))
 stop=ease(t,49,66);lead=ease(t,3,14)-stop
 nod=path(t,(0,0),(16,-9),(31,6),(38,-1),(47,5),(54,0),(61,6),(68,3))
 p=body(7*stop-5*a*(1-stop),15*stop-8*a*(1-stop),w,bank=-.41*w*(1-stop),z=.245*a*(1-stop),nod=nod,look=-7*(1-lead-stop)-.45*w*(1-stop),pitch=5*stop-8*lead,ends=ease(t,5,27))
 for k,s in sides.items():
  def take(x,y,z,openhand=-3):
   d=unit(v(-s,-.61,.26));T=perp(Z,d)
   return Arm(v(x,y,z)-.38*d-.259*s*np.cross(d,T),v(1.42*s,.16,-.51),wrist(k,d,T),11,1,openhand,-.7*openhand,-55*s,slide=v(.32*s,-.435 if s<0 else -.16,0))
  if s==1:keys=[(1,idle(k)),(14,take(.53,-1.62,4.36)),(17,take(.51,-1.68,4.3,2)),(29,take(.39,-2.13,2.38,3)),(36,take(1.11,-2.28,3.19,-20)),(43,take(.45,-1.85,3.89,1)),(46,take(.44,-1.87,3.81,2)),(56,take(.24,-2.34,2.05,3)),(65,idle(k,True))]
  else:keys=[(1,idle(k)),(8,Arm(v(-1.45,-1.99,2.52),PR,wrist(k,v(.5,-.82,.26),Z+.22*X),8,0,-17,16,20)),(14,take(.096,-1.905,3.56)),(17,take(-.29,-2.024,3.77,-12)),(22,take(-.47,-2.17,4.34,-17)),(29,take(.27,-2.02,3.85,3)),(44,take(.21,-2.16,2.03,3)),(54,take(-.22,-2.33,1.32,2)),(65,idle(k,True))]
  c=blendarm(keys,t,(0,.5,1,1))
  c.roll=-s*(57*ease(t,17,30)-103*ease(t,32,45)+50*ease(t,46,57))
  c.thick=1+.057*(ease(t,17,30)-ease(t,33,45))+.043*(ease(t,46,57)-ease(t,57,66))
  c.cuff=.41*c.roll
  if t>=66:c.cuff=-s*4*.76
  else:c.cuff+=(-s*4*.76-.41*c.roll)*ease(t,58,66)
  limb(p,k,c)
 z=p.t['gripL'][0][2]
 return finish(p,ease(t,4,15)-ease(t,51,66),(v(.44,-1.85,max(3.58,z+.83)),v(.42,-1.30,max(4.15,z+1.18)),anchor))

def ground(k):
 s=sides[k]
 return Arm(v(1.72*s,-2.99,.42),v(.205*s,.09,-1),wrist(k,v(.048*s,-1,-.46),s*X+.06*Z),12,-15,-28,21,-94*s,slide=v(.31*s,-.36,-.323 if s<0 else -.398),cuff=132 if s<0 else -119)
def fall(name,t):
 # One chain through the fall, wound and recovery. Impact and release
 # perturb the breast but leave both hands borne by the floor.
 f=90 if name=='killed' else t
 if name=='rise':
  f=18+(90-18)*(1-ease(t,0,11)) if t<=11 else 18*(1-ease(t,11,42))
 l=path(f,(0,0),(5,.12),(14,.87),(18,1),(90,1.065))
 c=path(f,(1,0),(7,.19),(15,.95),(18,1),(90,1.033))
 h=path(f,(3,0),(9,.26),(18,1),(90,1.06))
 thrust=turning=after=0
 if name=='killed':
  thrust=path(t,(16,0),(19,.83),(21,1),(31.5,1),(36,.11),(39,0))
  turning=ease(t,19,44)
  after=ease(t,32,47)
 if name=='rise':
  turning=1-ease(t,6,38);after=1-ease(t,0,24)
 p=body(43*l-8*thrust,56*c-7*thrust+1.5*after,tw=-3*thrust,
        z=-.054*l+.092*thrust-.018*after,y=.078*thrust-.031*l,nod=-23*h-8*turning,
        look=-7+11*turning,pitch=-12*h-21*turning,tuck=-15*h,ends=h*.66)
 for k,s in sides.items():
  floatout=Arm(v((2.31 if s<0 else 2.12)*s,-2.27,1.19 if s<0 else 1.65),v(.85*s,.17,-.7),wrist(k,v(-.12*s,-1,-.14),s*X+.8*Z),9,-6,-11,9,-61*s,slide=v(.21*s,-.17,-.18),cuff=72 if s<0 else -55)
  keys=[(1,idle(k)),(9,floatout),(16,ground(k))]
  ctrl=blendarm(keys,f,(0,1,2,2))
  if name=='rise':
   q=1-ease(t,6,40);h0=1-ease(t,10,42)
   ctrl=blendarm([(0,idle(k)),(.5,floatout),(1,ground(k))],q)
   if k=='L':ctrl.w+=v(.14,-.16,.74)*sin(pi*h0)
   else:ctrl.w+=v(.21,0,.28)*sin(pi*q)
   ctrl.curl=-28*(1-ease(t,4,35))
  ctrl.slide=ctrl.slide+v(0,.031*l,-.006*l)
  ctrl.curl+=3*thrust
  if s>0:ctrl.fan*=.035
  limb(p,k,ctrl)
 phi=ease(f,4,18) if name!='rise' else 1-ease(t,9,39)
 return finish(p,phi,(v(2.58,-2.99,1.27),v(1.23,-1.61,3.33),anchor))
def resting(k):
 s=sides[k]
 return Arm(v(.744*s,-2.66,.553),v(s,.19,-.58),wrist(k,v(-.27*s,-1,-.42),v(-s,.3,.37)),12,-10,-16,6,-38*s,roll=-92*s,slide=v(.18*s,-.25,-.16),cuff=-61 if s<0 else 127)
def tiearm(k,t):
 s=sides[k];base=resting(k)
 if t<=27:
  a=idle(k,True);a.cuff=.76*a.roll
  b0=Arm(v(.88*s,-2.08,1.56+.26*s),v(s,.12,-.46),wrist(k,v(-s,-1,-.42),Z),10,-5,-2,2,-49*s,roll=-4*s,slide=v(.12*s,-.16,-.09))
  b0.cuff=-3.04*s
  c=blendarm([(1,a),(14,b0),(25,base)],t,(0,1,2,2))
  c.roll=-4*s
  return c
 # Six sets of hand paths. The last stroke has the longer lay-down.
 j=min(5,int((t-27)/25.8));lead=(j%2==0)==(k=='L')
 u=(t-27-25.8*j)*(25.8/30 if j==5 else 1)
 # One broad oval during the feed. Work toward the centre of the ring.
 width=(.06,.035,.015,0,-.008,-.014)[j]
 lift=(.045,.095,.02,.048,0,-.032)[j]
 def reach(x,y,z,aim,T,curl,fan,slide=0):
  return Arm(v(x*s,y,z+.121),v(s,.18,-.6),wrist(k,v(aim*s,-1,-.16),v(-s,.14,T)),12,-10,curl,fan,-38*s,slide=v(.18*s,-.25-slide,-.16),cuff=-61 if s<0 else 127)
 if lead:
  keys=[(0,base),(5,reach(1.09+width,-2.22,1.09+lift,-.61,1.4,-15,12)),(8,reach(.915+width,-2.32,.975+lift,-.71,2.44,1,0)),(12.3,reach(.57,-2.987,.516,-.12,1.29,3,0,.14)),(15,reach(.751,-2.798,.436,-.23,.49,2,0,.11)),(19,reach(1.34+width,-2.65,.56,-.65,1.05,2,0)),(24,base)]
 else:
  keys=[(0,base),(5,reach(.65,-2.73,.45,-.17,.77,-10,7)),(11,reach(.77,-2.58,.48,-.36,1.37,-5,1)),(14,reach(.79,-2.56,.49,-.17,1.44,3,0)),(19,reach(1.21+width,-2.68,.52,-.52,1.24,1,0)),(23,base)]
 c=blendarm(keys,u,(0,.65,1,1.5))
 c.roll=-s*(4+(j+ease(u,15,20))*88/6)
 c.cuff=-61 if s<0 else 127
 return c
def returned(p,t,drop=0):
 # The high line comes over the outside of his left arm into the lap.
 # Guide the loose tail around the edge, clear of the floor and drum.
 u=ease(t,3,27)
 if u==0:return finish(p)
 g=p.swivel.T@p.t['gripL'][0]
 A=mix(guide1,v(-.156,-3.58,.162),u)+sin(pi*u)*v(.85,-.57,.15)
 B=mix(guide2,v(.41,-4.08,.193),u)+sin(pi*u)*v(1.57,-.72,.42)
 C=mix(anchor,v(1.66,-3.66,.133),u)+sin(pi*u)*v(2.56,-.5,.28)
 A+=v(.64,.32,.62)*(g[2]-.14)*u
 A=mix(A,v(3.04,-3.52,.32),drop)
 B=mix(B,v(2.56,-4.06,.2),drop)-v(0,.78,0)*sin(pi*drop)+Z*.08*sin(pi*drop)
 C=mix(C,v(1.03,-4.21,.124),drop)+Z*.055*sin(pi*drop)
 line(p,1,(A,B,C),(u,drop))
 # Crossfade from precisely the shoulder routing at the start.
 if t<10:
  cable={n:p.t[n] for n in names[-3:]};rope(p,r)
  for n,(a,R) in cable.items():
   b0,S=p.t[n];q=ease(t,3,10)
   if n=='bundle3':
    u0=unit(anchor-guide2)
    stretch=length(R@u0)
    R0=R@(I+(1/stretch-1)*np.outer(u0,u0))
    R1=angle(S,R0,q)@(I+q*(stretch-1)*np.outer(u0,u0))
    p.t[n]=mix(anchor,p.swivel@C,q)-R1@(anchor-guide2),R1
   else:p.t[n]=mix(b0,a,q),angle(S,R,q)
 return transforms(p,r)
def ties(t,breath=0):
 a=ease(t,0,23);b0=ease(t,4,27);d=ease(t,8,27)
 yaw=180*a;turns=180*ease(t,1,25)-yaw
 # Pick a side and let his weight travel after the hand. The return
 # through centre is part of the next reach, with no vertical bob.
 def carry(delay):
  u=t-delay
  return path(u,(22,0),(35,1),(60.8,-.94),(86.6,.84),(112.4,-.81),(138.2,.74),(164,-.64),(181,0))
 lead,lean,settle=carry(0),carry(1.5),carry(4)
 fatigue=ease(t,28,166)
 # He leads the turn with the drum bearing. Nothing in the drum travels.
 p=body(7+39*b0,15+31*b0,2*(1-b0)+turns+3*lead,bank=-4*sin(pi*a)+3.55*lean,yaw=yaw,
        nod=3-17*d+2.5*(d-fatigue),look=3*settle,pitch=5-14*d,tuck=-9*d,ends=1-.26*d,z=-.036*b0+breath+.064*(d-fatigue),x=.053*lead)
 for k in sides:limb(p,k,tiearm(k,t))
 return returned(p,t)
def die(t):
 sink=path(t,(0,0),(21,.19),(53,.81),(78,1))
 loose=path(t,(2,0),(25,.21),(64,.73),(91,1))
 slide=ease(t,35,120)
 bow=ease(t,96,150)
 p=body(46+15*sink,46+24*sink,yaw=180,z=-.036-.622*sink,y=-.435*sink,
        nod=-14-10*slide+26*bow,pitch=-9+13*bow,tuck=-9+12*slide,
        ends=.74-.65*slide,coil=v(0,-.171,-.13)*slide)
 for k,s in sides.items():
  c0=resting(k)
  end=Arm(v(2.29*s,-2.86,.405),v(.837*s,.14,-.76),wrist(k,v(.17*s,-1,-.411),v(s,0,.05)),5,-13,-30,3,-94*s,roll=88*s,thick=.8,slide=v(.23*s,-.065,.015),cuff=-175 if s<0 else 151)
  mid=Arm(v(1.45*s,-2.83,.637),v(s,.16,-.63),wrist(k,v(-.22*s,-1,-.19),Z),9,-12,-14,4,-58*s,roll=-12*s,thick=.94,slide=v(.21*s,-.18,-.09),cuff=-65 if s<0 else 117)
  c=blendarm([(2,c0),(31,mid),(74,end)],t,(0,2,3,4))
  c.roll=s*(-92+180*loose);c.thick=1-.2*loose
  if s>0:c.cuff+=25*sin(pi*ease(t,36,75))
  limb(p,k,c)
 a,R=p.t['eye']
 p.t['eye']=a+v(0,.025,-.0781)*bow,R
 D=returned(p,186,ease(t,3,78))
 return D

def controls(n,t):
 if n in ('hurt','hurt2','glance'):return reaction(n,t)
 if n=='grasp':return grasp(t)
 if n=='gather':return haul(t)
 if n in ('open','killed','rise'):return fall(n,t)
 if n=='ties':return ties(t)
 if n=='tied':return ties(186,.01*(1-cos(t*pi/60)))
 if n=='die':return die(t)
 raise ValueError(n)
def build(n):
 M=np.stack([controls(n,t) for t in range(clips[n]+1)])
 # Absorb the tiny offset of the live idle control cycle at frame zero.
 if n in ('grasp','open','gather','hurt','rise'):
  if n!='rise':
   off=starts['sits']-M[0]
   for i in range(7):M[i]+=(1-ease(i,0,7))*off
  if n not in ('open','gather'):
   off=starts['sits']-M[-1]
   for i in range(7):M[-1-i]+=(1-ease(i,0,7))*off
 if n=='tied':
  # Exact zero tangents at the seam, easing from rest.
  M[1]=M[-2]=M[0]
 if n in ('ties','tied','die','open','rise','killed','grasp','gather'):
  # Filter only the cable's radial attitude at the bends. Preserve centres.
  for j,site in zip([25,26],[v(1.06,-1.264,3.223),v(1.107,-.75,3.544)]):
   A=M[:,j,:,:3].copy()
   for _ in range(3 if n!='die' else 8):
    A[1:-1]=.25*A[:-2]+.5*A[1:-1]+.25*A[2:]
   U,_,V=np.linalg.svd(A);Q=U@V
   assert np.min(np.linalg.det(Q))>0
   M[:,j,:,3]+=(M[:,j,:,:3]-Q)@site
   M[:,j,:,:3]=Q
 # The swivel, drum and ratchets have no idle play. Retain the tiny
 # starting bias of the accepted winding tracks until the first pull.
 if n in ('grasp','hurt','gather','open','killed','rise'):
  S=starts['sits']
  # Idle offsets are blended in Cartesian space. Retain bone head
  # positions but remove the small shear before conversion to local TRS.
  for j,q in enumerate(names):
   if q.startswith('wind') or q in ('bundle3','ends'):continue
   U,sv,V=np.linalg.svd(M[:,j,:,:3])
   R=U@V
   base=r.t[q][0]
   M[:,j,:,3]+=(M[:,j,:,:3]-R)@base
   M[:,j,:,:3]=R
  for k in sides:
   j=names.index('wind'+k)
   rel=np.linalg.solve(S[j-1,:,:3],S[j,:,:3])
   pivot=r.t['arm'+k][0]
   for i in range(len(M)):
    if n=='gather' and i>17:continue
    R=M[i,j-1,:,:3]@rel
    M[i,j]=np.c_[R,point(M[i],'arm'+k)-R@pivot]
  # Reproject the blended bone frames onto SO(3), removing tiny scale
  # errors before solving the stationary top of the rope.
  j=27;axis=unit(anchor-guide2)
  for i in range(len(M)):
   R=M[i,j,:,:3];scale=length(R@axis)
   U,H,V=np.linalg.svd(R)
   R=U@V@(I+(scale-1)*np.outer(axis,axis))
   M[i,j]=np.c_[R,anchor-R@anchor]
 return M
