"""Straightener control rig. Blender world space, in metres. Rotations are deltas in world axes."""
import numpy as np
from math import sin, cos, pi, radians, sqrt
def V(*p):return np.array(p,float)
X,Y,Z=I=np.eye(3)
O=Z*0
def unit(a):return a/max(1e-12,np.linalg.norm(a))
def Rx(d):
 c,s=cos(radians(d)),sin(radians(d))
 return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(d):
 c,s=cos(radians(d)),sin(radians(d))
 return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(d):
 c,s=cos(radians(d)),sin(radians(d))
 return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
def lerp(a,b,t):return a+(b-a)*t
def arc(a,b):
 a,b=unit(a),unit(b)
 x,y,z=np.cross(a,b);c=np.dot(a,b)
 k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 if c<-.999999:return 2*np.outer(unit(np.cross(a,Y)),unit(np.cross(a,Y)))-I
 return I+k+k@k/(1+c)
def basis(a,b):
 a=unit(a); c=unit(np.cross(a,b))
 return np.stack((a,np.cross(c,a),c),axis=1)
def key(t,N,*knots):
 # shape preserving cubic Hermite, periodic on uneven keys
 t=t%N; k=np.array([(knots[-2][0]-N,*knots[-2][1:]),*knots,(N+knots[1][0],*knots[1][1:])])
 j=k[:,0].searchsorted(t,side='right')-1
 d=np.diff(k[:,1:],axis=0)/np.diff(k[:,0,None],axis=0)
 def vel(i):
  a,b=d[i-1],d[i];return np.where(a*b>0,2*a*b/np.where(abs(a+b)>1e-9,a+b,1),0)
 h=k[j+1,0]-k[j,0];u=(t-k[j,0])/h
 return lerp(k[j,1:],k[j+1,1:],smooth(u))+h*u*(1-u)*((1-u)*vel(j)-u*vel(j+1))
sides={'R':-1,'L':1}
Bones={};clips={'idle':120,'idle2':120,'walk':54,'walk2':51}
def bone(n,p,a,b):Bones[n]=(p,a,b)
def B(n):return Bones[n][1]
bone('root',None,O,-Y*.22)
for i,(n,p,z,e) in enumerate([('hips','root',2.34,2.66),('spine','hips',2.66,3.19),('chest','spine',3.19,3.745),('neck','chest',3.745,3.92),('head','neck',3.92,4.4)]):bone(n,p,Z*z,Z*e)
for k,s in sides.items():
 h=V(.126*s,0,2.34);knee=V(.126*s,-.031,1.24);ank=V(.126*s,0,.14)
 bone('leg'+k,'hips',h,knee);bone('shin'+k,'leg'+k,knee,ank);bone('foot'+k,'shin'+k,ank,ank-.27*Y-.097*Z)
 a=V(s*.365,0,3.632);d=Ry(-s*20)@-Z;e=a+.765*d;w=e+.71*d
 bone('shoulder'+k,'chest',V(.053*s,0,3.605),a);bone('arm'+k,'shoulder'+k,a,e)
 bone('fore'+k,'arm'+k,e,w);bone('hand'+k,'fore'+k,w,w+d*.19)
 bone('thumb'+k,'hand'+k,w+.068*d-Y*.064,w+.21*d-Y*.084)
 bone('fingers'+k,'hand'+k,w+.19*d,w+.42*d)
for k,r in zip('FBLR',[-Y*.16,Y*.16,X*.23,-X*.23]):
 a=Z*2.34+r
 bone('coat'+k,'hips',a,a-Z*.745);bone('coat'+k+'2','coat'+k,a-Z*.745,a-Z*1.525)
bone('staff','chest',V(0,.278,2.015),V(0,.278,4.915))
bone('bob1','chest',V(.045,-.232,3.792),V(.045,-.232,3.208))
bone('bob2','bob1',Bones['bob1'][2],V(.045,-.232,2.991))
bone('ruler','root',V(-.295,-.54,0),V(-.295,-.54,6.4))
def ik(a,b,hint,l,u):
 axis=unit(b-a); d=np.clip(np.linalg.norm(b-a),abs(l-u)+.001,l+u-.00001)
 z=(l*l-u*u+d*d)/(2*d)
 return a+axis*z+unit(hint-axis*(hint@axis))*sqrt(max(0,l*l-z*z)),a+axis*d
class Pose:
 def __init__(self):
  self.p={'root':O};self.r={'root':I};self.err=[]
 def add(self,n,r=None,p=None):
  parent=Bones[n][0];R=self.r[parent]
  self.p[n]=self.p[parent]+R@(B(n)-B(parent)) if p is None else p
  self.r[n]=R if r is None else r
 def body(self,h,hip,spine,chest,head,swing=0):
  self.add('hips',hip,h);self.add('spine',spine);self.add('chest',chest)
  self.add('neck',basis(chest[:,0]+head[:,0],chest[:,1]+head[:,1]));self.add('head',head)
  self.add('staff');self.add('bob1',Ry(swing));self.add('bob2',Ry(.75*swing))
 def leg(self,k,ankle,foot,pole):
  n,m='leg'+k,'shin'+k;self.add(n);a=self.p[n]
  e,w=ik(a,ankle,pole,1.100437,1.100437)
  self.err.append((n,np.linalg.norm(w-ankle)))
  for name,j,l in [(n,a,e),(m,e,w)]:
   self.add(name,basis(l-j,pole)@basis(Bones[name][2]-B(name),-Y).T,j)
  self.add('foot'+k,foot,w)
 def arm(self,k,wrist,hand,pole,curl=0,thumb=0,lift=0,reach=0):
  s=sides[k];cl='shoulder'+k;n='arm'+k;m='fore'+k
  self.add(cl,self.r['chest']@Rz(-s*reach)@Ry(-s*lift))
  self.add(n);a=self.p[n];e,w=ik(a,wrist,pole,.765,.71)
  self.err.append((n,np.linalg.norm(w-wrist)))
  # Scapula to humerus. Split roll between elbow and wrist.
  rest=Ry(s*20)
  C=self.r[cl]
  upper=arc(C@-Z,e-a)@C@rest
  if hand is None:hand=arc(-Z,w-e)@Rz(-s*32)@rest
  fwd=unit(w-e)
  along=arc(unit(e-a),fwd)@upper
  y1=along@Y;y2=arc(hand@rest.T@-Z,fwd)@hand@Y
  lower=basis(fwd,.42*y1+.58*y2)@basis(-Z,Y).T@rest
  self.add(n,upper,a);self.add(m,lower,e);self.add('hand'+k,hand,w)
  self.add('fingers'+k,hand@rest.T@Ry(s*curl)@rest)
  self.add('thumb'+k,hand@rest.T@Ry(s*thumb)@rest)
 def grip(self,k,center,bar,pole,opening=0,lift=0,reach=0):
  # Local palm wraps the outside edge of the 60 mm thick blade
  s=sides[k];H=bar@Rx(-90)@Ry(s*20)
  offset=bar@V(-s*.163,-.156,0)
  self.arm(k,center-offset,H,pole,68-opening,49-.19*opening,lift,reach)
  return self.p['hand'+k]+offset
 def cloth(self,angles,side=0,bank=0,drag=0):
  for k,ang in zip('FBLR',angles):
   s=sides.get(k,0)
   self.add('coat'+k,Ry(bank-side*s)@Rx(ang))
   self.add('coat'+k+'2',Ry(bank-side*s*.83)@Rx(ang+drag))
 def skin(self):
  return np.array([np.column_stack((self.r[n],self.p[n]-self.r[n]@B(n))) for n in Bones])
def path(u,N,speed,contact,span,height):
 # Exact linear contact, matching tangents on the recovery
 t=(u%N)/N;D=N/30*speed
 if t<=contact:return -span+D*t,0.,0.
 r=(t-contact)/(1-contact)
 y=-span+D*(t-smooth(r))
 z,a=key(r,1,(0,0,0),(.16,.46,13),(.42,1,17),(.68,.62,-5),(.88,.22,-6),(1,0,0))
 return y,height*z,a
def frame(name,t):
 N=clips[name];t=(t+(10 if name.startswith("walk") else 0))%N;f=Pose()
 upright=name.endswith('2');walk=name.startswith('walk')
 speed=2 if upright else 1.7
 lean=0 if upright else 9
 phase=t*2*pi/N
 dx=0 if upright else .316
 if walk:
  side,twist=key(t,N,(0,-.016,5),(8,-.052,4),(18,-.036,-2),(N/2,.016,-5),(N/2+8,.052,-4),(N-6,.032,2),(N,-.016,5))
  dx+=side
  phase2=phase-2*pi*2/N
  ch=-5*cos(phase2);dip=.6+.58*sin(phase*2)
  gaze=2.3*cos(phase-.49)
  swing=1.4*sin(phase-.3)-.32*sin(phase*2)
  breath=0
 else:
  twist=ch=0.
  breath=key(t,120,(0,0),(29,1),(58,-.22),(75,.13),(101,-.18),(120,0))[0]
  gaze,dip=key(t-4,120,(0,-2,0),(20,-2,.4),(35,4.8,-1.2),(42,4,-.8),(59,4,-.9),(77,-3.3,1),(86,-2,.4),(120,-2,0))
  if upright:gaze*=1.48;dip+=1.6
  swing=key(t,120,(0,0),(24,0),(37,.6),(51,-.52),(66,.25),(79,-.13),(94,0),(120,0))[0]
 hip=Rz(twist)
 targets={}; heights=[]
 for k,s in sides.items():
  if walk:
   y,z,a=path(t-(N/2 if k=='L' else 0),N,speed,.535,N/30*speed*.2675,.235)
  else:y,z,a=s*.052,0,0
  foot=Rz(s*(3 if walk else 6))@Rx(a)
  ankle=V((.143 if walk else .151)*s,y,.14+z)
  targets[k]=ankle,foot,Rz(s*6)@-Y
  dif=ankle-hip@(s*.126*X)-dx*X
  heights.append(dif[2]+sqrt(2.2007**2-dif[0]**2-dif[1]**2))
 H=min(heights)-(.004 if walk else (.001 if upright else .003))+.001*breath
 if walk:
  H-=.021*np.exp(-abs(heights[0]-heights[1])*18)
 h=V(dx,0,H)
 c=Ry(lean)@Rz(ch)@Rx(1.7 if walk else .24*breath)
 f.body(h,hip,Ry(lean)@Rz((ch+twist)/2),c,Ry(lean-.7)@Rz(gaze)@Rx(5+dip),swing)
 for k,args in targets.items():f.leg(k,*args)
 if walk:
  y,z,a=path(t-2,N,speed,.245,.719+speed*N/30*.245/2,.22)
  opening=2*(1-cos(phase))
  bar=Rx(12*z+.08*a)@Rz(-6)
  hh=2.815 if upright else 2.91
 else:
  y,z=-.667,0
  hh=3.17 if upright else 3.275
  opening=key(t-3,120,(0,0),(21,0),(44,27),(51,22),(64,12),(73,.2),(86,1),(95,0),(120,0))[0] if upright else 0
  bar=Rz(-6)
 grip=V((-.53 if walk else -.575) if not upright else (-.853 if walk else -.70),y,z)+hh*(bar@Z)
 held=f.grip('R',grip,bar,V(-1.0 if walk else -.47,.66 if walk else .22,-1),opening,reach=7)
 f.add('ruler',bar,held-hh*(bar@Z))
 swingarm=key(t-3,N,(0,-17),(5,-19),(N*.44,16),(N*.56,19),(N*.83,-10),(N,-17))[0] if walk else -1.6+breath*.68
 a=f.p['chest']+c@(B('armL')-B('chest'))
 d=Ry(lean-8.8)@Rx(swingarm)@-Z
 trail=sin((t-6)*2*pi/N)
 f.arm('L',a+d*((1.453+.009*trail) if walk else 1.467),None,V(.11,1,.04),6+2*sin((t-9)*2*pi/N),3+1.5*sin((t-7)*2*pi/N))
 if walk:
  ang=[np.degrees(np.arctan2(-f.r['leg'+k][1,2],f.r['leg'+k][2,2])) for k in ('L','R')]
  q=max(ang);r=min(ang)
  f.cloth([r-5,q+9,ang[0]*.93+2,ang[1]*.93+2],3,lean*.93,1.8+1.3*sin(phase*2-.6))
  # Shift the base of the measuring stone slightly off the flying tails
  angle=max(0, q*.105+1.95)
  pivot=f.p["staff"]+c@(Z*1.799)
  f.r['staff']=c@Rx(angle)
  f.p['staff']=pivot-f.r['staff']@(Z*1.799)
 else:f.cloth([1,-1,0,0],.15,lean,.4*breath)
 return f
# Range checks, excluded from the four published actions.
hard=['lift','level','left','right','bend','kneel','prone']
def testpose(kind):
 f=Pose()
 if kind=='bend':
  f=frame('idle',0);h=f.p['hips']
  f.body(h,I,Ry(24),Ry(30),Ry(30)@Rx(12))
  f.arm('L',f.p['chest']+V(.77,-.33,-.84),None,V(.5,.45,.5),14)
  bar=Rz(-6);c=f.grip('R',V(-.37,-.67,3.32),bar,V(-1,.4,-1))
  f.add('ruler',bar,c-Z*3.32)
  return f
 if kind=='prone':
  f=frame('idle2',0)
  for n in Bones:
   if n not in ['ruler','root']:
    f.r[n]=Rx(90)@f.r[n];f.p[n]=Rx(90)@(f.p[n]-B('hips'))+.31*Z
  for k,s in sides.items():f.r['foot'+k]=Rx(75)@Rz(s*47)
  f.r['head']=Rx(90)@Rz(53)
  f.r['bob1']=Rx(91);f.r['bob2']=Rx(92)
  f.arm('R',V(-1.11,-2.39,.214),None,V(-1,.35,.16),12,lift=28,reach=3)
  f.arm('L',V(.99,-2.47,.208),None,V(1,.1,.17),16,lift=28,reach=3)
  return f
 if kind=='kneel':
  C=Rx(45);f.body(V(0,0,1.186),Rx(-2),Rx(33),C,Rx(55))
  f.leg('L',V(.40,-1.827,.14),Rz(8),V(.05,-1,0))
  f.leg('R',V(-.27,1.08,.325),Rx(81),V(-.11,-1,-1))
  f.cloth([-92,33,-73,34],17,0,24)
  f.add('coatF2',Rx(-38));f.add('coatL2',Ry(-9)@Rx(-45));f.add('coatB2',Rx(71));f.add('coatR2',Ry(15)@Rx(77))
  for q in ['coatF','coatF2','coatL','coatL2']:
   f.p[q]+=V(.045,-.045,.076)
  f.arm('L',V(.825,-1.49,1.36),None,V(.78,.22,-.24),14,lift=5)
  r=f.grip('R',V(-.85,-1.81,2.16),I,V(-.64,.65,-1),lift=12,reach=4)
  f.add('ruler',I,r-Z*2.16)
  return f
 turn={'left':100,'right':-100}.get(kind,0)
 up=kind=='lift';low=turn!=0
 H=1.601 if low else (2.279 if up else 2.141)
 C=Rz(turn)@Rx(0 if up else 18 if not low else 38)
 f.body(Z*H,I,Rz(turn*.52)@Rx(0 if up else 12),C,Rz(turn)@Rx(-5 if up else 27 if low else 10))
 for k,s in sides.items():
  f.leg(k,V(s*(.33 if not up else .29),-.10*s if not up else .09*s,.14),Rz(15*s),V(s*.11,-1,0))
 f.cloth([-58,1,-47,-43],16,0,32) if low else f.cloth([-30,2,-17,-16],10,0,7)
 if low:
  f.p["coatF"]+=V(0,-.069,.086);f.p["coatF2"]+=V(0,-.069,.086)
 if low or not up:
  f.r['staff']=Rz(turn)@Rx(27 if low else 18)
  f.p['staff']=f.p['chest']+C@V(0,.328 if low else .29,.15)-f.r['staff']@(Z*1.325)
 bar=Rz(turn)@Ry(90)@Rz(-11 if up else 8)
 mid=Rz(turn)@V(0,-.70 if up else (-1.035 if low else -1.65),4.96 if up else 1.54 if low else 2.75)
 for k,s in sides.items():
  q=f.grip(k,mid+bar@(Z*(.55*s)),bar,Rz(turn)@V(s,.46,-.42),lift=40 if up else 4,reach=18)
 f.add('ruler',bar,mid-3.2*(bar@Z))
 return f
