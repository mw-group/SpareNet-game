"""Straightener • movement studies. Positions in the stage's XYZ, time in frames.
Controls are blocked in mechanical runs, with individual clocks for the hinges.
The weapon drives the hand targets and the foot pins drive the two leg chains.
"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from control import *
from math import atan2,degrees
from functools import lru_cache
norm=np.linalg.norm
lengths={'notice':72,'rule':84,'rule2':108,'level':69,'plumb':57,'plumb-parried':48,
         'up-rule2':108,'up-rule3':129,'up-level2':69,'up-plumb':57,'up-plumb-parried':48}
events={'rule':[45],'rule2':[48,61.5],'up-rule2':[48,61.5],'up-rule3':[51,64.5,78],
        'level':[30],'up-level2':[30],'plumb':[24],'up-plumb':[24]}
holds={'rule':[41.4],'rule2':[44,57],'up-rule2':[44,57],'up-rule3':[47,60,74],
       'level':[22],'up-level2':[22],'plumb':[17],'up-plumb':[17]}
def sat(v):return min(1.,max(0.,v))
def ramp(t,a,b,soft=.12):
 u=sat((t-a)/(b-a))
 if soft==0:return u
 if u<soft:return u*u/(2*soft*(1-soft))
 if u>1-soft:return 1-(1-u)**2/(2*soft*(1-soft))
 return (u-soft*.5)/(1-soft)
def mixrot(a,b,w):
 if w<=0:return a
 if w>=1:return b
 d=a.T@b
 x=np.array([d[2,1]-d[1,2],d[0,2]-d[2,0],d[1,0]-d[0,1]])
 theta=atan2(norm(x),np.trace(d)-1)*w
 x,y,z=unit(x);k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return a@(I+sin(theta)*k+(1-cos(theta))*k@k)
def track(t,keys,soft=.12):
 for a,b in zip(keys,keys[1:]):
  if t<=b[0]:return lerp(np.asarray(a[1:],float),np.asarray(b[1:],float),ramp(t,a[0],b[0],soft))
 return np.array(keys[-1][1:],float)
def line(t,*keys,soft=.12):return track(t,keys,soft)[0]
def lag(t,keys,lags):
 return V(*(track(t-l,keys,.23)[i] for i,l in enumerate(lags)))
def wave(t,start,mag=1.,duration=16):
 u=sat((t-start)/duration)
 return mag*sin(2.5*pi*u)*(1-u)**2*1.65
def footpath(k,amount,height):
 s=sides[k]
 return V(.151*s+amount[0],s*.052-amount[1],.14+height),Rz(s*6)
@lru_cache(None)
def ready(up):return frame('idle2' if up else 'idle',0)
class Rig(Pose):
 def __init__(self,up):
  super().__init__();self.up=up;self.lean=0 if up else 9;self.home=g=ready(up)
  self.dx,self.H=g.p['hips'][[0,2]];self.mid=3.17 if up else 3.275;self.x=g.p['ruler'][0]
  self.rest=[self.dx,0,self.H,0,0,0,0,0]
  self.gaze=[-2.96 if up else -2,6.6 if up else 5,-.7]
  self.feet={k:footpath(k,(0,0),0) for k in sides}
  self.spread=.04;self.drag=self.bank=0.;self.swing=0
  self.grasp={};self.poles={}
 def torso(self,values,head):
  # hips x, advance, height, swivel, pitch, then spine and chest bends, chest swivel
  x,y,h,b,a,c,d,e=values;self.turn=e
  hip=Rz(b)@Rx(a)
  for k,s in sides.items():
   delta=self.feet[k][0]-V(x,-y,0)-hip@(s*.126*X)
   h=min(h,delta[2]+sqrt(max(.01,2.20068**2-delta[:2]@delta[:2])))
  self.hip=hip
  self.rot=Rz(e)
  head=head.copy()
  head[1]=max(d-22,min(head[1],d+30))
  self.C=Ry(self.lean)@self.rot@Rx(d)
  self.body(V(x,-y,h),hip,Ry(self.lean)@Rz(.54*e+.46*b)@Rx(c),self.C,
            Ry(self.lean)@Rz(head[0])@Ry(head[2])@Rx(head[1]),self.swing)
  # The stone is rigid. Pivot high and let the bottom trail the spine.
  pivot=self.p['staff']+self.C@(Z*1.34)
  wide=sat((abs(e)-12)/55)
  tilt=d-np.clip((d-c)*.51,-5,17)+self.bank*.35+sat((abs(e)-75)/40)*6
  self.r['staff']=Ry(self.lean)@self.rot@Rx(tilt)
  # Weight on the back tracks both spine links. Lift the catch off the collar on turns.
  gap=.043*wide+.012*sat((d-51)/38)+.26*sat((abs(e)-100)/36)+.041*sat((d-head[1])/18)+.15*sat((-tilt-2)/10)
  if d<8:
   self.p['bob1']-=self.rot@Y*min(.21,(8-d)*.016)*sat((abs(e)+abs(d))/9)
   self.add('bob2',self.r['bob2'])
  self.p['staff']=pivot+self.C@Y*gap-self.r['staff']@(Z*1.34)
  self.bends=[]
  for k,s in sides.items():
   foot,r=self.feet[k]
   pole=Rz(self.spread*s*57+.15*b)@-Y
   self.leg(k,foot,r,pole)
   # Keep the shin frame on the same side of the plane even in a deep lunge.
   axis=unit(foot-self.p['leg'+k]);normal=np.cross(axis,pole)
   for bone in ('leg'+k,'shin'+k):
    vec=self.r[bone]@(Bones[bone][2]-B(bone))
    self.r[bone]=basis(vec,np.cross(normal,vec))@basis(Bones[bone][2]-B(bone),-Y).T
   v=self.p['shin'+k]-self.p['leg'+k]
   self.bends.append(degrees(atan2(v[1],-v[2])))
  self.tails(a)
 def tails(self,a):
  r,l=self.bends
  k=sat(max(abs(r),abs(l))/28)
  lead=min(r,l);trail=max(r,l)
  side=lerp(.15,8+min(12,abs(r-l)*.14),k)
  f=lerp(1.,lead-7,k);b=lerp(-1.,max(2,trail+8),k)
  self.cloth([f,b,l*k,r*k],side,self.lean,0)
  for suffix,deg in zip('FBLR',[f,b,l*k,r*k]):
   s=sides.get(suffix,0)
   upper=Ry(self.lean-s*side)@Rx(deg)
   lower=Ry(self.lean-s*side*.95)@Rx(deg*.52+max(0,-deg-30)*.24+self.drag)
   nm='coat'+suffix
   offset=V(0,-.11 if suffix=='F' else .02,.115)*k
   self.add(nm,upper,self.p['hips']+B(nm)-B('hips')+offset)
   self.add(nm+'2',lower)
   # Keep the long rear vent folded above the heel in the deep lunge.
   h=.98 if suffix=='B' else .87
   dz=max(0,h-self.p[nm+'2'][2])
   if dz>0:
    shift=Z*dz
    self.p[nm+'2']+=shift
 def blade(self,p,r):
  self.add('ruler',r,p)
 def gripat(self,k,dist,amt=1,*,openhand=0,free=(12,3,0),pole=None,back=0):
  s=sides[k];bar=self.r['ruler'];base=self.p['ruler']
  center=base+dist*bar[:,2]
  # The palm is tangent to the bevel, the fingertips turn under the far edge.
  H=bar@Rx(-90)@Ry(s*20)
  w=center+bar@V(.163*s,.156+back,0)
  A=self.p['shoulder'+k] if 'shoulder'+k in self.p else self.p['chest']+self.C@(B('shoulder'+k)-B('chest'))
  shoulder0=self.C@Rz(-s*(7 if k=='R' else 0))
  v=shoulder0@(B('arm'+k)-B('shoulder'+k))
  # Move the collar before extension reaches the hard limit.
  across=norm(w-A-v)
  gain=sat((across-1.17)/.52)*amt*(1-.52*sat((w[2]-3.45)/.55))
  shoulder=mixrot(I,arc(v,w-A),gain*.89)@shoulder0
  self.add('shoulder'+k,shoulder);self.add('arm'+k);a=self.p['arm'+k]
  if amt<1.:
   out,ang,bend=free
   rw=self.rot@Ry(self.lean-out*s)@Rx(ang)
   h0=a+rw@-Z*(1.467-.025*abs(bend))
   w=lerp(h0,w,amt)+self.rot@V(.22*s,-.59,0)*sin(pi*amt)
  pref=self.rot@V(s*1.85,.34,-.105) if pole is None else pole
  if amt<1:pref=lerp(self.rot@V(s*.11,.98,-.12),pref,amt)
  if not getattr(self,'overarm',False) or s>0:pref=lerp(pref,self.rot@V(s*1.98,-.21,-.14),sat((w[2]-3.65)/.72)*amt)
  self.poles[k]=pref
  e,m=ik(a,w,pref,.765,.71)
  self.err.append(('arm'+k,norm(m-w)))
  rest=Ry(s*20)
  upper=arc(shoulder@-Z,e-a)@shoulder@rest
  if amt<1:
   H=mixrot(arc(-Z,m-e)@Rz(-s*32)@rest,H,amt)
  # Split the twist over the radius and the wrist.
  fw=unit(m-e);along=arc(e-a,fw)@upper
  dest=arc(H@rest.T@-Z,fw)@H@Y
  roll=along@Y
  fore=basis(fw,.74*roll+.26*dest)@basis(-Z,Y).T@rest
  if k=='L':
   twist=15*sat((w[2]-3.37)/.37)*amt
   upper=upper@rest.T@Rz(-twist)@rest
  if k=='R' and getattr(self,'overarm',False):
   upper=upper@rest.T@Rz(-29*sat(((self.C.T@(e-a))[1]-.18)/.25))@rest
  self.add('arm'+k,upper,a);self.add('fore'+k,fore,e);self.add('hand'+k,H,m)
  cl=lerp(5,68-openhand,amt);th=lerp(2.5,49-.19*openhand,amt)
  self.add('fingers'+k,H@rest.T@Ry(s*cl)@rest)
  self.add('thumb'+k,H@rest.T@Ry(s*th)@rest)
  if amt==1:self.grasp[k]=dist
def standard(t,keys,delay=(0,0,0,0,0,.55,1,1)):
 return lag(t,keys,delay)
def idlecut(f,t,n,start=True):
 # A locked two-frame splice is shared with the reference idle.
 if (start and t<=1) or t>=n-1:return f.home
 blend=min(ramp(t,1,6,.24) if start else 1,ramp(n-t,1,7,.24))
 if blend<1:
  g=f.home
  # Keep the wrist attached while the sleeve absorbs pronation at the splice.
  vw=unit(f.p['handR']-f.p['foreR'])
  base=arc(g.p['handR']-g.p['foreR'],vw)@g.r['foreR']
  f.r['foreR']=mixrot(base,f.r['foreR'],blend)
  # Fade only the secondary controls at the splice. Retain both foot pins and the dominant grip.
  for k in ['armL','foreL','handL','fingersL','thumbL','coatF','coatF2','coatL','coatL2','coatR','coatR2','coatB','coatB2']:
   if k.endswith('L') and not k.startswith('coat') and ('L' in f.grasp or not start and t<7):continue
   p=Bones[k][0]
   f.r[k]=mixrot(g.r[k],f.r[k],blend)
   f.p[k]=f.p[p]+f.r[p]@(B(k)-B(p))
 return f
def notice(t):
 f=Rig(False);x=f.x
 v=standard(t,[(1,*f.rest),(12,.29,-.07,2.27,-30,0,0,-3,-76),(23,.29,-.07,2.27,-30,0,0,-3,-76),
  (31,.32,0,2.29,-19,0,0,0,-54),(38,.32,0,2.29,-19,0,0,0,-54),
  (49,.29,.11,2.22,-4,3,6,9,-7),(58,.29,.11,2.22,-4,3,6,9,-7),(68,*f.rest)])
 g=track(t,[(1,*f.gaze),(10,-104,-14,0),(14,-105,-14,0),(20,-100,21,0),(24,-100,21,0),
  (27,-97,14,0),(30,-97,18,0),(34,0,19,-1),(38,0,19,-1),(43,-6,14,-24),
  (50,-5,12,-22),(59,-5,12,-22),(68,*f.gaze)],.24)
 f.swing=wave(t,11,-1)+wave(t,34,3)+wave(t,56,-1,12)
 f.drag=wave(t,7,-4)+wave(t,41,3,18)
 f.torso(v,g)
 bx,by,bz,yaw,tilt,roll,d=track(t,[(1,x,.667,0,0,0,-6,f.mid),
   (14,-.86,-.12,.09,-70,0,4,3.39),(24,-.86,-.12,.09,-70,0,4,3.39),
   (34,-.95,.36,.05,-27,0,-5,3.35),(38,-.95,.36,.05,-27,0,-5,3.35),
   (49,.125,1.05,.85,0,15,-2,3.16),(59,.125,1.05,.85,0,15,-2,3.16),
   (69,x,.667,0,0,0,-6,f.mid)])
 r=Rz(yaw)@Rx(tilt)@Rz(roll);f.blade(V(bx,-by,bz),r)
 f.gripat('R',d,pole=lerp(V(-.47,.22,-1),f.rot@V(-1,.6,-.7),min(ramp(t,1,9),ramp(71-t,1,8))))
 f.gripat('L',d,0,free=track(t,[(1,8.8,-1.6,0),(15,18,9,1),(39,16,13,2),(50,21,-13,2),(69,8.8,-1.6,0)]))
 return idlecut(f,t,72)
def rule(t,up,n):
 f=Rig(up)
 name=('up-' if up else '')+'rule'+(str(n) if n>1 else '')
 hits=events[name];N=lengths[name];H=hits[0];Q=hits[-1];end=N-18
 S=H-3.6 if n==1 else H-4.5
 drawend=31.5 if n==1 else 30
 liftend=41 if n==1 else S-4
 turns={1:[0],2:[0,1],3:[0,-1,1]}[n]
 strokes={1:[(3,25.5)],2:[(3,15),(16.5,28.5)],3:[(2.4,11.4),(12,20.4),(21,29.4)]}[n]
 # Foot of the rule inscribes each ray, the wrist rides a second rail.
 lines=[(1,f.x,.667,.0,f.x,.667,f.mid,-6)]
 for i,((a,b),j) in enumerate(zip(strokes,turns)):
  if j==0:
   lines.extend([(a,0,.77,0,-.08,.77,3.22,0),(b,0,3.10 if n==1 else 2.35,0,-.035,1.73 if n==1 else 1.48,2.97,0)])
  else:
   lines.extend([(a,-2.4*j,0,0,-.675*j,1.04,3.18,-16*j),(b,-1.04*j,2.72*cos(pi/6),0,-.44*j,1.51,2.99,4*j)])
 # Different gauges have different locks. Position, grip spacing and height are the cue for the count.
 hx={1:.145,2:(-.69 if up else .87),3:.36}[n]
 high=V(hx,-(1.21 if n!=2 else 1.26),4.18 if n==1 else 4.035 if n==2 else 4.36)
 hp=.17 if up else .34
 front=2.885
 L=t
 stride=line(L,(liftend-4,0),(liftend,.11 if n==1 else .19 if n==2 else .26),(S,.11 if n==1 else .19 if n==2 else .26),(H-.35,1),soft=.23)*(1-ramp(L,end+.5,N-4,.22))
 rise=sin(pi*stride)*(.60 if t>end else 1)
 f.feet['R']=footpath('R',(-1.18*stride,(front-.052)*stride),rise*.54)
 f.spread=.04+.31*stride
 low=lambda j:[(.05 if up else .15)-j*(.20 if up and j>0 else .265),1.79,1.205,0,28,78,113,-j*15]
 lift_bias=(.13 if n==3 else -.10 if not up else 0.)
 half=lambda j:[(.04 if up else .12)-j*.21,1.68,1.45+lift_bias*.48,0,27,68-26*lift_bias,80-42*lift_bias,-j*19]
 keys=[(1,*f.rest),(10,.04 if up else .19,.13,2.24,-3,5,8,10,-5)]
 for i,((a,b),j) in enumerate(zip(strokes,turns)):
  if j!=0:keys.append((a+1.1,(-.145*j)+hp*.53,.09,2.17,-10*j,6,9,10,-20*j))
  keys.append((b-1,(-.14*j)+hp*.53,.28,2.12,-7*j,8,13,19,-17*j))
 keys.extend([(drawend-1,*keys[-1][1:]),(liftend-1,hp*.51,.29,2.23,0,0,-3,-6,hx*23),
              (S-.02,hp*.51,.29,2.23,0,0,-3,-6,hx*23)])
 for i,(j,h) in enumerate(zip(turns,hits)):
  keys.append((h-.42,*low(j)))
  if i+1<n:
   keys.extend([(h+2.45,*low(j)),(h+7,*half(turns[i+1])),(h+9,*half(turns[i+1]))])
 keys.extend([(Q+4,*low(turns[-1])),(end-.7,*low(turns[-1])),(end+7,hp*.6,1.28,1.74,0,19,42,55,-8*turns[-1]),(N-3,*f.rest)])
 v=standard(t,keys,(0,0,0,0,.18,.4,.48,.53))
 v[2]-=sum(wave(t,h,.054,11) for h in hits)
 gaze=[(1,*f.gaze),(5,0,52,-7)]
 for (a,b),j in zip(strokes,turns):
  if j:gaze.append((a+1.5,-47*j,42,-4))
  gaze.append((b,(-19*j),42,-12))
 gaze.extend([(drawend,*(gaze[-1][1:])),(liftend,hx*6,14,1),(S,hx*6,14,1)])
 for i,(j,h) in enumerate(zip(turns,hits)):
  gaze.append((h+.25,-j*8,62,-6))
  if i+1<n:gaze.extend([(h+3,-j*8,62,-6),(h+7,-turns[i+1]*28,27,-3),(h+9,turns[i+1]*6,26,-3)])
 gaze.extend([(Q+5,-10*turns[-1],61,-8),(end-4,turns[-1]*14,43,-14),(end+2,turns[-1]*14,43,-14),(N-2,*f.gaze)])
 f.swing=wave(t,drawend,1.5,10)+sum(wave(t,h,(-1 if i%2 else 1)*3,13) for i,h in enumerate(hits))+wave(t,end,-3,14)
 f.drag=wave(t,S,14,16)+wave(t,end,8,15)
 f.bank=wave(t,H,4,12)
 f.torso(v,track(t,gaze,.22))
 # The split front of the coat trails the step and folds back under itself.
 fold=max([min(ramp(t,h+2,h+6),ramp(h+13.5-t,0,2.5)) for h in hits[:-1]]+[min(ramp(t,end,end+5),ramp(N-t,1,7))])
 for piece,amount in [('F',.52),('R',.38),('L',.26)]:
  nm='coat'+piece+'2'
  f.p[nm]+=Y*(amount*fold)
  f.r[nm]=f.r[nm]@Rx(17*fold)

 right=.15;left=.48
 # Explicit pressure on the heel of the blade keeps the long edge and fingers clear of the ground.
 def down(j):
  d=Rz(30*j)@-Y
  return V(-2.4*j,0,.031)+3.1*d
 def ray(j,ang):
  return Rz(30*j)@Rx(ang)
 def gesture(u):
  x,y,z,gx,gy,gz,sw=track(u,lines,0)
  p=V(x,-y,z);g=V(gx,-gy,gz)
  R=arc(Z,g-p)@Rz(sw)
  p[2]=.03*abs(R[2,1])+.12*abs(R[2,0])
  return p,R,norm(g-p)
 def raised():
  return high,I,.19 if n!=2 else .14
 spread={1:.38,2:.42,3:.29}[n]
 pressure=0
 if t<=drawend:
  p,R,right=gesture(t);left=right+.44
 elif t<=S:
  p0,r0,d0=gesture(drawend)
  u=ramp(t,drawend,liftend,.19)
  R=mixrot(r0,I,u)
  right=lerp(d0,raised()[2],u)
  left=right+lerp(.44,spread,u)
  p=lerp(p0+d0*r0[:,2],high+raised()[2]*Z,u)-R[:,2]*right
 elif t<=end:
  i=sum(t>h for h in hits)
  if i==0:
   u=ramp(t,S,H,0)
   ang=90*u**1.82
   R=Rx(ang)
   right=lerp(raised()[2],.15,u);left=right+lerp(spread,.33,u)
   p=lerp(high,down(0),u**1.45)+V(0,-.71-1.32*u,-.54*(1-u))*sin(pi*u)
   pressure=ramp(t,H-1,H)
  elif i<n:
   j=turns[i-1];m=turns[i];h=hits[i-1]
   lift=ramp(t,h+3,h+7,.18);drop=ramp(t,h+9.5,h+13.5,0)**1.65
   turn=ramp(t,h+4,h+9,.16)
   R=ray(lerp(j,m,turn),90-40*(lift-drop))
   p=lerp(down(j),down(m),turn)+V(0,-.32,.88+lift_bias)*(lift-drop)
   left+=max(0,lift_bias*.64)*(lift-drop)
   pressure=1-lift+drop
  else:
   j=turns[-1];R=ray(j,90);p=down(j);pressure=1
 else:
  u=ramp(t,end,N-2,.2);j=turns[-1]
  R=Rz(30*j*(1-u))@Rx(90*(1-u))@Rz(-6*u)
  right=lerp(.15,f.mid,u);left=right+.33
  center=lerp(down(j)+.15*ray(j,90)[:,2],V(f.x,-.667,f.mid),u)
  center+=V(0,-1.16,.16)*sin(pi*u)
  center[0]+=(.64 if n==1 else .87)*sin(pi*u)
  p=center-right*R[:,2]
  pressure=1-ramp(t,end,end+3)
 f.blade(p,R)
 load=min(ramp(t,17,26) if n==1 else ramp(t,drawend-7,drawend),1-ramp(t,end+3,end+10))
 pol=lerp(V(-.47,.22,-1),f.rot@V(-1.42,-.07,-.58),min(ramp(t,1,9),ramp(N-t,1,8)))
 if n>1:
  pull=min(ramp(t,Q-4,Q-1),ramp(end+6-t,1,5))
  pol=lerp(pol,V(-1.28,-1.9,-.16),pull)
 if n>1:
  right+=.25*pull
  left+=.21*pull
 f.gripat('R',right,pole=pol,back=.052*pressure)
 f.gripat('L',left,load,free=(10+14*stride,4+18*stride,0),back=.052*pressure)
 return idlecut(f,t,N)
def level(t,up):
 f=Rig(up);s=1 if up else -1
 # Compass sweep: the measured reach is a radius, not the length of the blade.
 # Root and tip share the bearing at the wall. Bring the guard inside on the arc.
 a=13.5;b=26.4;h=34.5
 u=ramp(t,1,a,.17)
 swing=line(t,(b,0),(29,.10),(30,.26),(31,.48),(32,.70),(33,.85),(h,1),soft=0)
 back=ramp(t,47,67,.2)
 angle=s*lerp(105,-28,swing)
 # The chest tries twice to pull the level off the stop.
 tension=wave(t,h,9,10)+wave(t,40,5,8)
 low=[(.09 if not up else 0)+.175*s,.035,1.54,24*s,22,45,62,93*s]
 stop=[(.07 if not up else 0)-.88*s,-.27,1.55,-11*s,21,39,56,-42*s]
 q=standard(t,[(1,*f.rest),(a-1,*low),(b,*low),(31.55,*.5*(np.array(low)+stop)),(h-.55,*stop),(47.5,*stop),
               (55,.11 if up else .23,.1,1.92,0,14,28,31,-16*s),(66,*f.rest)])
 q[7]-=s*tension;q[6]+=tension*.45;q[2]-=tension*.004
 f.swing=wave(t,h,4*s,17)+wave(t,51,-2*s,14)
 f.drag=wave(t,5,8,10)+wave(t,h,10,16)+wave(t,51,-9,16)
 f.bank=wave(t,h,3,16)
 f.spread=.04+min(u,1-back)*.44 - .43*min(ramp(t,30,34),ramp(54-t,0,5))
 g=track(t,[(1,*f.gaze),(10,s*47,33,2*s),(a,s*47,34,3*s),(b,s*47,34,3*s),
      (32,-s*11,23,0),(37,-s*36,34,4*s),(46,-s*36,34,4*s),(54,0,24,0),(65,*f.gaze)])
 f.torso(q,g)
 # The skirts open over the flexed knee.
 w=min(ramp(t,30,34),ramp(54-t,0,5))
 side='L' if up else 'R'
 nm='coat'+side+'2'
 f.p[nm]+=V(.055*s,.085,0)*w
 # Move the fulcrum outboard of the knees. Adjust the tail offset to keep the tip on its circle.
 offset=(.59+.28*swing)*(1-ramp(t,31,34.5)+1.25*ramp(t,47,53))*s
 ang=angle-s*degrees(np.arcsin(abs(offset)/5.4))*swing
 pivot=sqrt(5.4**2-offset**2)
 d=2.04
 def sweep(ang):
  r=Rz(ang)@Rx(90)
  return Rz(ang)@V(offset,6.4-pivot,1.20),r
 p,r=sweep(ang)
 l=0
 if t<a or t>47:
  m=u if t<a else 1-back
  w=s*105 if t<a else ang
  d=lerp(f.mid,d,m)
  # Passing through a two-handed guard lets the left hand take the mirrored sweep.
  if up:
   pick=ramp(m,.00,.38)
   l=ramp(m,.04,.42)
   A=ramp(m,.28,1)
   yaw=w*A
   r=Ry(-25*sin(pi*sat((m-.03)/.71)))@Rz(yaw)@Rx(90*A)@Rz(-6*(1-pick))
   guard=lerp(V(f.x,-.667,f.mid),V(.08,-1.06,2.94),pick)
   pos=lerp(guard,Rz(yaw)@V(offset,6.4-pivot-2.04,1.2),A)+Rz(yaw)@X*((.95 if t<a else .66)*sin(pi*A))
  else:
   yaw=w*m
   r=Rz(yaw)@Rx(90*m)@Rz(-6*(1-m))
   pos=Rz(yaw)@lerp(V(f.x,-.667,f.mid),V(offset,6.4-pivot-2.04,1.20),m)
  p=pos-r[:,2]*d
 else:l=1 if up else 0
 p[2]=max(p[2],abs(r[2,:2])@V(.12,.03))
 r=r@Rz(s*43*min(u,1-back))
 p[2]=max(p[2],abs(r[2,:2])@V(.12,.03))
 f.blade(p,r)
 gain=min(u,1-back)
 pol=lerp(V(-.47,.22,-1),f.rot@V(-1.48,-.68,-.21),gain)
 if not up:pol+=Y*min(ramp(t,1,5),ramp(11-t,0,4))*.98
 if not up:pol-=X*min(ramp(t,47,56),ramp(66-t,0,5))*.79
 f.gripat('R',d,1-ramp(gain,.42,.52) if up else 1,free=(9+52*gain,16*gain,2*gain),pole=pol)
 if up:
  twist=43*min(ramp(t,55,58),ramp(62-t,0,3))
  f.r['armR']=f.r['armR']@Ry(20)@Rz(twist)@Ry(-20)
 f.gripat('L',d-.22*(1-ramp(gain,.42,.62)),l,free=(8.8+56*gain,24*gain-1.6,2*gain))
 return idlecut(f,t,69)
def plumb(t,up,parry):
 f=Rig(up);x=f.dx
 main=t if not parry else 26.4
 # The thrust is guided from behind the ear. The heel clears the right flank.
 anchor=-.82 if up else -.38
 prep=[x-.05,-.22,2.26,5,1,1,0,10]
 attack=[.07 if up else .27,.41,1.81,-5,20,39,57,-12]
 start=V(f.x,-.667,f.mid);guard=V(anchor,-.14,3.92)
 strike=V(-.58 if up else -.47,-1.64,1.20)
 aim=degrees(np.arcsin(-strike[0]/4.76))
 strike[1]=-6.40+sqrt(4.76**2-strike[0]**2)
 wait=20.4;hit=27.3
 a=ramp(main,1,9,.16)
 z=line(main,(wait,0),(22,.16),(23,.30),(24,.48),(25,.7),(26,.9),(hit,1),soft=0)
 stab=line(main,(22.8,0),(24,.06),(25,.26),(26,.56),(27,.94),(hit,1),soft=0)
 recoil=ramp(main,30,55,.2)
 q=standard(main,[(1,*f.rest),(8,*prep),(wait,*prep),(26,*attack),(31,*attack),
      (41,x,.17,2.03,3,9,19,32,1),(54,*f.rest)])
 g=track(main,[(1,*f.gaze),(8,1,20,-16),(wait,1,20,-16),(26,1,24,-7),(32,1,23,-7),(44,0,15,0),(55,*f.gaze)])
 r=Rx(90*a*(1-ramp(recoil,.43,1)))@Rz(-6*(1-a+recoil)-32*ramp(a,0,.70)*(1-ramp(z,.46,.95)))
 center=lerp(start,guard,a)+(strike-guard)*V(z,stab,z)
 center-=X*(.30*sin(pi*a)+.24*sin(pi*z))
 d=lerp(f.mid,3.71,a)-2.07*stab
 if recoil:
  center=lerp(strike,start,recoil)+V(-.16,0,.13)*sin(pi*recoil)
  d=lerp(1.64,f.mid,recoil)
 sight=aim*ramp(z,.29,.91)*(1-ramp(recoil,.05,.57))
 r=Rz(sight)@r
 left=ramp(main,23.4,26.4)*(1-ramp(main,31,43))
 f.swing=wave(main,hit,3.1,17)+wave(main,41,-1.2,14)
 f.drag=wave(main,hit,11,17)+wave(main,39,-6,15)
 f.spread=.04+.34*z*(1-recoil)
 f.bank=wave(main,hit,4,15)
 if parry:
  T=t
  q=standard(T,[(0,*q),(5,.29,.21,2.,27,9,23,31,49),(12,.35,-.23,2.17,47,0,-2,-4,143),
                 (17,.26,-.36,2.04,45,0,-5,-8,153),(23,-.16,-.19,2.13,24,0,6,12,104),
                 (32,x-.19,.15,2.16,3,2,16,22,16),(40,x+.08,-.04,2.25,-5,0,1,-5,-12),(45,*f.rest)],
                 (0,0,0,.45,.3,.65,1,.83))
  g=track(T,[(0,*g),(6,89,11,-5),(15,159,-7,11),(19,142,4,12),(28,32,16,-8),(38,0,11,-4),(45,*f.gaze)],.17)
  yaw,tilt,roll=track(T,[(0,sight,90,0),(3,47,53,-4),(7,84,42,-3),(13,159,27,0),(18,165,18,0),
          (24,117,21,0),(34,19,6,0),(41,-8,-4,-6),(46,0,0,-6)],.15)
  r=Rz(yaw)@Rx(tilt)@Rz(roll)
  aj,bj,cj,d=track(T,[(0,*center,d),(4,-.43,-1.65,2.68,1.83),(9,-.51,-1.36,3.54,2.29),
       (16,-.78,-.99,3.78,2.65),(22,-.83,-1.01,3.39,2.72),(32,-.96,-1.05,2.98,2.92),(40,f.x,-.68,f.mid+.09,f.mid),(45,*start,f.mid)])
  center=Rz(q[7])@V(aj,bj,cj)
  center=lerp(lerp(strike,guard,1-stab)*V(1,1,0)+Z*lerp(guard[2],strike[2],z),center,ramp(T,0,2))
  left=1-ramp(T,.35,6)
  f.swing=wave(T,2,-5,25)+wave(T,21,3.8,18)
  f.drag=wave(T,4,13,23)+wave(T,26,-8,18)
  f.bank=wave(T,1,6,16)
  f.spread=.04+.34*ramp(46-T,1,17)
 f.torso(q,g)
 center[2]=max(center[2],d*r[2,2]+abs(r[2,:2])@V(.12,.03))
 if parry:
  center+=r[:,1]*(.12*min(ramp(t,9,12),ramp(15-t,0,3)))
 f.blade(center-d*r[:,2],r)
 strength=min(a,1-recoil) if not parry else ramp(47-t,1,9)
 pp=lerp(V(-.47,.22,-1),f.rot@V(-2.26,1.65,-.28),strength)
 if not parry:
  f.overarm=True
  pp=track(main,[(1,-.47,.22,-1),(3,-.69,.79,-.3),(5,-.38,.71,.63),(7,-.16,.69,.71),(9,-.24,.86,.59),(20.4,-.24,.86,.59),
                 (22,-.49,.70,.72),(23,-.41,.44,.83),(25,-.7,.28,.73),(26.4,*pp),(41,-1,.58,-.3),(55,-.47,.22,-1)])
 f.gripat('R',d,pole=pp)
 free=track(t,[(0,24,-20,2),(8,62,-4,2),(14,71,23,4),(26,35,20,2),(42,8.8,-1.6,0)]) if parry else track(t,[(1,8.8,-1.6,0),(9,29,-38,2),(wait,29,-38,2),(25,24,-20,2),(40,16,-8,1),(53,8.8,-1.6,0)])
 f.gripat('L',d+.27,left,free=free,pole=f.rot@V(1.85,-.46,.12))
 return idlecut(f,t,48 if parry else 57,not parry)
def pose(name,t):
 up=name.startswith('up-');kind=name.removeprefix('up-')
 if kind=='notice':return notice(t)
 if kind.startswith('rule'):return rule(t,up,int(kind[4:] or 1))
 if kind.startswith('level'):return level(t,up)
 if kind.endswith('parried') and t==0:return plumb(26.4,up,False)
 return plumb(t,up,kind.endswith('parried'))
def times(name):
 extra={'rule':[25.5,31.5,41.4],'rule2':[16.5,28.5],'up-rule2':[16.5,28.5],
        'up-rule3':[2.4,11.4,20.4,29.4]}
 if 'level' in name:plus=[13.5,26.4,34.5]
 elif name.endswith('plumb'):plus=[20.4,26.4,27.3]
 else:plus=extra.get(name,[])
 if 'rule' in name:
  if 'rule3' in name:plus.extend([10.5,11.2,11.6,11.8,20.6,20.8,21.25,21.5,21.75])
  elif name!='rule':plus.extend([15.25,15.5,15.75,16.25,16.75,17.5])
  plus.extend(np.arange(events[name][0]-4,events[name][0],.125))
  for h in events[name]:
   plus.extend(np.arange(h-4.5,h,.25))
   if h!=events[name][-1]:plus.extend(np.arange(h+3,h+9,.5))
 if 'level' in name:plus.extend(np.arange(27,35,.5))
 if name=='level':plus.extend([*np.arange(3,10,.5),*np.arange(53,63,.5)])
 if name=='up-level2':
  plus.extend(np.arange(4,10,.25));plus.extend(np.arange(54,61,.25))
 if name.endswith('plumb'):plus.extend(np.arange(2,9,.25))
 if name.endswith('plumb'):plus.extend(np.arange(21,27.5,.25))
 if name.endswith('parried'):plus.extend(np.arange(.5,8,.5))
 return np.array(sorted({*range(lengths[name]+1),*plus,*events.get(name,[])}),float)
