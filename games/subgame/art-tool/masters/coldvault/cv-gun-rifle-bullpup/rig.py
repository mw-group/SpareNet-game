from refsdata import *
from math import sin,cos,sqrt,pi
A[0,0]=-1;D[0,0:3]*=-1
R=fk(rest())
bind=inv(A)@A@R[38]@inv(D)
def move(x,y,z):
 m=np.eye(4);m[:3,3]=np.array([x,y,z])*.001;return m
def turn(i,a):
 m=np.eye(4);j=(i+1)%3;k=(i+2)%3
 m[j,j]=m[k,k]=cos(a);m[j,k]=-sin(a);m[k,j]=sin(a);return m
def smooth(t,a,b):
 u=max(0.,min(1.,(t-a)/(b-a)));return u*u*(3-2*u)
def unit(q): return q/np.maximum(np.linalg.norm(q,axis=-1,keepdims=True),1.e-12)
def swing(u,v):
 u=unit(u);v=unit(v)
 a,b,c=np.cross(u,v)
 k=np.array([[0,-c,b],[c,0,-a],[-b,a,0]])
 return np.eye(3)+k+k@k/max(1e-8,1+u@v)
def retarget(pose,target,j):
 # Keep the pole on the anatomical side of the arm. Preserve reference twists.
 parent=parents[j]
 s=pose[j,:3,3]; e=pose[j+1,:3,3]; h=pose[j+2,:3,3]
 l1=np.linalg.norm(e-s);l2=np.linalg.norm(h-e)
 t=target[:3,3];dir=unit(t-s);length=np.linalg.norm(t-s)
 plane=unit((e-s)-unit(h-s)*np.dot(e-s,unit(h-s)))
 hint=np.array([.55 if j==2 else -.75,-1.,.15])
 plane=unit(plane+.5*hint)
 pole=unit(plane-dir*(dir@plane))
 reach=min(length,l1+l2-.001)
 u=(reach**2+l1*l1-l2*l2)/(2*reach)
 mid=s+dir*u+pole*sqrt(max(0,l1*l1-u*u))
 if length>l1+l2-.001:mid+=dir*(length-reach)*.5
 root=pose[j].copy();root[:3,:3]=swing(e-s,mid-s)@root[:3,:3]
 fore=pose[j+1].copy();fore[:3,3]=mid;fore[:3,:3]=swing(h-e,t-mid)@fore[:3,:3]
 return [inv(pose[parent])@root,inv(root)@fore,inv(fore)@target]
def keys(name):
 ref=poses('idle' if name=='fire' else 'aim-idle' if name=='aim-fire' else name)
 if name in ('fire','aim-fire'):
  ref=np.repeat(ref[:1],21,axis=0);finger_poses=poses('fire')
 for i,local in enumerate(ref):
  w=fk(local);refgun=A@w[38]@inv(D);relative=inv(refgun)@A@w
  aim=float(name.startswith('aim-') and name!='aim-in')
  if name=='aim-in':aim=smooth(i,0,6)
  reload=name.startswith('reload');empty=name=='reload-empty'
  phase=smooth(i,0,13)*smooth(i,len(ref)-1,75 if empty else 53) if reload else 0.
  look=smooth(i,0,17)*smooth(i,90,69) if name=='look' else 0.
  gun=move(8*(1-aim),38+42*aim,-27+.67*aim)@refgun
  gun=move(-119*phase,81*phase,128*phase)@gun@turn(2,.265*phase)@turn(0,-.135*phase)@turn(1,.18*phase)
  gun=move(-47*look,20*look,74*look)@gun
  if reload:
   # pivot the action in the shoulder, keeping the front sight below the crosshair
   gun=move(37*phase,450+32*phase,-77*phase)@turn(1,.034*phase)@turn(0,-.47*phase)@move(0,-450,0)@gun
  if empty:gun=move(0,0,-38*smooth(i,48,57)*smooth(i,82,74))@gun
  if look:
   gun=move(20*look,425+10*look,-105*look)@turn(1,-.28*look)@turn(0,-.14*look)@move(0,-425,0)@gun
  if name=='draw' or name=='away':
   t=smooth(i,16,0) if name=='draw' else smooth(i,1,12)
   gun=move(0,0,-106*t)@gun
  bolt=0;pull=0;fire=name in ['fire','aim-fire']
  if fire:
   kick=0
   for j in (0,3,6):
    t=i-j
    if t>=0:
     kick+=(smooth(t,0,1)*smooth(t,12,1)**1.8)
     if t==1:bolt=56
     if t==2:bolt=17
   if aim:
    # Shoulder the burst. The post moves just clear of the centre within the peep.
    drift=min(1.,kick*3.5)
    gun=move(1.6*drift,-17*kick,1.55*kick)@gun@turn(2,-.010*drift)@turn(0,.008*kick)@turn(1,.003*kick)
   else:
    gun=move(1.2*kick,-16*kick,3*kick)@gun@turn(0,.043*kick)@turn(1,.009*kick)
   pull=smooth(i,0,1)*smooth(i,13,7)
   local[23:26]=finger_poses[min(i,2) if i<8 else min(13,i-5),23:26]
  if empty:bolt=max(0,71-relative[44,1,3]*1000)
  mag=relative[40]@inv(D)@move(0,-110,-23)
  hand=relative[4].copy()
  # compensate the magazine pivot even while the hand and magazine turn below the eye
  off=move(0,-255,-8)
  mag=off@mag@inv(off)
  delta=move(1.4,-97,-6)
  if reload:
   t=smooth(i,2,13)*smooth(i,61 if empty else 63,49)
   c=smooth(i,52,62)*smooth(i,84,72) if empty else 0.
   shift=off[:3,3]*t+delta[:3,3]*(1-t-c)+np.array([.007,0,.002])*c
   hand[:3,3]+=shift+np.array([.003,-.017,.001])*t+np.array([-.001,-.002,.002])*c
   hand[:3,:3]=turn(0,-.092*t)[:3,:3]@hand[:3,:3]
   hand[0,3]-=.035*(sin(t*pi)+sin(c*pi)*.5)
  else: hand=delta@hand
  # Arm roots left in the supplied shoulder frame
  for j,h in [(2,hand),(20,relative[22])]:
   local[j:j+3]=retarget(w,inv(A)@gun@h,j)
  local[38]=inv(w[0])@inv(A)@gun@D
  for j in range(39,49):
   prop=move(0,-bolt,0) if j in [39,44] else mag if j in [40,41] else move(0,37,42)@turn(0,-.29*pull)@move(0,-37,-42) if j==42 else np.eye(4)
   local[j]=inv(D)@prop@D@rest()[j]
  local[47]=inv(D)@move(0,377.5,77)@D
  local[48]=inv(D)@move(21,-114,85)@D
 return ref
