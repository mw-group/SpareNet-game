"""Analytic two-link IK rig in glTF space, sampled at 30 fps. Only FK keys are exported."""
from asset import *
from mathutils import Matrix,Quaternion
from wash import tally

def q(R):return Matrix(R.tolist()).to_quaternion()
def tween(a,b,u):return np.array(q(a).slerp(q(b),float(u)).to_matrix())
def smooth(t):
 t=np.clip(t,0.,1.);return t*t*(3-2*t)
def channel(t,*keys):
 # cubic Hermite with monotonic tangents, flat through holds
 a=np.array(keys,float)
 if t<=a[0,0]:return a[0,1]
 if t>=a[-1,0]:return a[-1,1]
 j=np.searchsorted(a[:,0],t)-1
 slopes=np.diff(a[:,1])/np.diff(a[:,0])
 def tangent(i):
  if i==0 or i==len(slopes) or slopes[i-1]*slopes[i]<=0:return 0
  return 2/(1/slopes[i-1]+1/slopes[i])
 w=a[j+1,0]-a[j,0];s=(t-a[j,0])/w
 return a[j,1]+(a[j+1,1]-a[j,1])*smooth(s)+w*s*(1-s)*((1-s)*tangent(j)-s*tangent(j+1))
def aim(y,x,z):return rot(Y,y)@rot(X,x)@rot(Z,z)

def pole_angle(k):
 a,b,c=[start[n+k][0] for n in ('arm','fore','hand')]
 axis=unit(c-a);ref=unit(np.cross(axis,Y));p=unit(b-a-axis*((b-a)@axis))
 return np.degrees(np.arctan2(p@np.cross(axis,ref),p@ref))
poles={k:pole_angle(k) for k in 'RL'}
tip=1006
tip_local=rest['handL'][1].T@(body[0][tip]-rest['handL'][0])
lines=[np.array([lidpos(*v) for v in np.array(group[-1]).reshape(2,2)]) for group in tally()[0][:2]]
contacts=[(26,35),(41,51)]
def trace(t):
 # Trace the actual diagonal cuts. Lift between them, then hesitate.
 (A,B),(C,D)=lines
 if t<26:return A+Z*.0004
 if t<=35:return A+(B-A)*smooth((t-26)/9)+Z*.0004
 if t<=41:
  s=smooth((t-35)/6)
  return B+(C-B)*s+Z*(.0004+.024*np.sin(np.pi*s))+X*.012*np.sin(np.pi*s)
 return C+(D-C)*smooth((t-41)/10)+Z*.0004
def contact_rot(t):
 z=unit([-.525,-.545,-.656])
 x=unit(np.cross(z,Y))
 return rot(Z,channel(t,(0,-26),(26,-25),(36,-9),(41,-5),(52,17),(58,12),(80,-20)))@np.array([x,np.cross(z,x),z])
class Controls:
 def __init__(self):
  self.L=initial.copy()
  self.W=world(self.L)
 def orient(self,n,R):
  parent=self.W[parents[n]][1]
  self.L[n]=(self.L[n][0],parent.T@R)
  self.W=world(self.L)
 def arm(self,k,goal,wrist,pole,twist=0,roll=0):
  # Shoulder socket supplied by the clavicle. Resolve the elbow on the
  # intersection of the two reach spheres. A swivel control sets the plane.
  upper,lower,hand=['arm'+k,'fore'+k,'hand'+k]
  A=self.W[upper][0]
  a,b=[np.linalg.norm(base[n][0]) for n in (lower,hand)]
  d=np.linalg.norm(goal-A);assert abs(a-b)<d<a+b
  axis=unit(goal-A);r=(d*d+a*a-b*b)/(2*d)
  B=A+r*axis+rot(axis,pole)@unit(np.cross(axis,Y))*math.sqrt(a*a-r*r)
  cross=unit(np.cross(goal-B,B-A))
  for name,axis in [(upper,unit(B-A)),(lower,unit(goal-B))]:
   R=np.stack((cross,axis,np.cross(cross,axis)),1)
   # Preserve the roll of the original seated shoulder.
   if name==upper:
    ref=start[upper][1];p=start[lower][0]-start[upper][0];v=start[hand][0]-start[lower][0]
    x=unit(np.cross(v,p))
    offset=np.degrees(np.arctan2(ref[:,0]@np.cross(unit(p),x),ref[:,0]@x))
    R=rot(axis,twist+offset)@R
   else:R=rot(axis,roll)@R
   self.orient(name,R)
  self.orient(hand,wrist)
def act(t):
 if t<=2 or t>=88:return initial
 rig=Controls()
 def lean(lag):
  return channel(t-lag,(5,0),(22,.8),(31,.74),(46,1.05),(52,1),(58,.98),(71,-.09),(82,0))
 def shrug(lag):return channel(t-lag,(57,0),(62,-.16),(70,1),(73,.83),(82,-.065),(86,0))
 def bend(lag):return channel(t-lag,(8,0),(20,.81),(27,1),(32,.96),(51,1),(56,.98),(69,.18),(77,-.045),(84,0))
 look=channel(t,(2,0),(12,.56),(25,.95),(31,.90),(44,1.025),(54,1.01),(58,.93),(68,-.08),(75,.025),(84,0))
 down=channel(t-2,(2,0),(17,.97),(25,.93),(33,1),(42,.935),(51,.95),(55,.94),(65,-.11),(72,-.05),(82,0))
 tilt=channel(t-3,(3,0),(19,-5),(30,-1),(49,-7),(54,-7),(68,9),(74,7),(84,0))
 l=lean(0);b=bend(1);s=shrug(1)
 rig.orient('spine',aim(3*l,3*b-2*s,-6*l)@start['spine'][1])
 rig.orient('chest',aim(9*lean(2),9*bend(3)-4*s,-11*lean(2)-2*s)@start['chest'][1])
 rig.orient('neck',aim(26*look,22*down,.47*tilt-6*l)@start['neck'][1])
 rig.orient('head',aim(46*look,35*down,tilt)@start['head'][1])
 for sign,k in [(1,'L'),(-1,'R')]:
  R=rig.W['shoulder'+k][1]
  rig.orient('shoulder'+k,rot(Y,-7*b if sign>0 else 0)@rot(Z,sign*(shrug(1 if sign>0 else 3)*(15 if sign>0 else 9)+bend(2)*(8 if sign>0 else -4)))@R)
 # Right hand and weapon use one fixed grip, the blade follows the breath.
 r=lean(3);h=shrug(4)
 rig.arm('R',start['handR'][0]+np.array([.012*r,.006*r+.012*h,.014*r]),rot(Z,1.2*r+1.2*h)@start['handR'][1],poles['R']-3*r)
 # Left wrist swings out from the knee, fingers trailing behind the elbow.
 reach=channel(t,(8,0),(15,.38),(26,1),(53,1),(58,.90),(67,.59),(78,.025),(82,0))
 drag=channel(t,(11,0),(18,.48),(26,1),(52,1),(58,.83),(65,.44),(74,.07),(81,0))
 swivel=channel(t,(7,0),(16,.44),(28,1),(42,.95),(51,1),(58,.94),(65,.74),(72,.4),(79,0))
 W=contact_rot(t)
 goal=trace(t)-W@tip_local
 orig=start['handL'][0]
 wp=orig+(goal-orig)*reach
 lift=channel(t,(6,0),(16,1),(26,0),(51,0),(61,.61),(70,.51),(83,0))
 wp+=np.array([.092,.065,.005])*lift+np.array([.019,.055,.0])*shrug(2)
 wp+=X*channel(t,(11,0),(18,.020),(24,0),(51,0),(63,-.062),(74,-.018),(78,0))
 wp+=Z*channel(t,(51,0),(58,.025),(64,.012),(70,0))
 wp+=Y*channel(t,(3,0),(10,.021),(18,0),(75,0),(83,.011),(88,0))
 wrist=tween(start['handL'][1],W,drag)
 rig.arm('L',wp,wrist,poles['L']+(224-poles['L'])*swivel,-32*swivel,channel(t,(15,0),(29,-10),(47,-15),(52,-19),(63,-29),(73,-10),(78,0)))
 flex=channel(t,(12,0),(19,7),(25,0),(53,0),(63,10),(76,-2),(83,0))
 rig.orient('fingersL',wrist@rot(Z,-flex)@initial['fingersL'][1])
 for k,lag in [('cape1',2),('cape2',4)]:
  rig.orient(k,aim(3*lean(lag),3*bend(lag)-4*shrug(lag),-4*lean(lag))@start[k][1])
 return rig.L

def bake():
 frames=[act(i) for i in range(91)]
 result={}
 for (name,path),a in old['talk'].items():
  vals=np.repeat(a[:1],91,axis=0)
  if path=='rotation':
   for i,L in enumerate(frames):
    if L[name] is not initial[name]:
     v=q(L[name][1]);vals[i]=[v.x,v.y,v.z,v.w]
    if i and vals[i]@vals[i-1]<0:vals[i]*=-1
  result[name,path]=vals
 return result
