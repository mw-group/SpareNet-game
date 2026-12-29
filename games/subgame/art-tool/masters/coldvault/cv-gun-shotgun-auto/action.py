from rig import *
from math import sin,pi
from copy import deepcopy
# Rest-space transform between the common reference pose and the grip frame
R=world(ref(6,0))[38]@rw[38].inverted()
L=R.to_3x3().inverted()@D.to_3x3()
P=rw[38].translation
def delta(mm):return L@Vector(mm)*.001
def grip(mm):return P+delta(mm)
def ik(w,j,target,dest):
 # analytic two segment reach, original bend plane, wrist held against weapon
 shoulder,elbow,wrist=w[j:j+3]
 a,b,c=(m.translation for m in (shoulder,elbow,wrist))
 pole=b-a;d=target-a
 u=d.normalized();l,m=pole.length,(c-b).length
 h=min(l+m-.000001,max(.0001,d.length))
 mid=(h*h+l*l-m*m)/(2*h)
 joint=a+u*mid+(pole-u*pole.dot(u)).normalized()*math.sqrt(max(l*l-mid*mid,0))
 for i,mat,orig,new,loc in [(j,shoulder,b-a,joint-a,a),(j+1,elbow,c-b,target-joint,joint)]:
  w[i]=orig.rotation_difference(new).to_matrix().to_4x4()@mat;w[i].translation=loc
 w[j+2]=dest.copy();w[j+2].translation=target
def capture(idx):
 a=G['animations'][idx];name=a['name'];duration=A(a['samplers'][0]['input']).size-1
 frames={4:16,7:18,8:79,9:98}.get(idx,duration)
 paths={(ch['target']['node'],ch['target']['path']):A(a['samplers'][ch['sampler']]['output']) for ch in a['channels']}
 def sample(f):
  i=min(int(f),duration);j=min(i+1,duration)
  def get(n,k):
   s=paths[n,k]
   return s[i]+(s[j]-s[i])*(f-i)
  return [mat(get(n,'translation'),get(n,'rotation')) for n in range(49)]
 def ease(t):
  x=max(0,min(t,1));return x*x*(3-2*x)
 key=[]
 for frame in range(frames+1):
  u=frame/frames
  f=duration*u
  if idx==4:f=float(np.interp(frame,[0,2,7,16],[0,2,5.8,13]))
  if idx==7:f=float(np.interp(frame,[0,1,3,11,18],[0,7,9,15,22]))
  if idx in [8,9]:f=float(np.interp(frame,[0,14,22,29,36,49,54,frames],[0,13,20,27,33,44,48,duration]))
  local=sample(f)
  w=world(local)
  gun=w[38];fixed=gun@rw[38].inverted()
  # Accentuate the impulse, separate the leading shoulder from the settling stock.
  coeff=sin(math.pi*u)**2
  roll=pitch=yaw=0.
  off=Vector((0,0,0))
  if idx in [4,7]:
   impulse=float(np.interp(frame,[0,1,2,4,8,12,frames],[0,.89,1,.7,.31,.07,0]))
   pitch=impulse*(.038 if idx==4 else .029)
   roll=impulse*.022
   off=Vector((-.003,-.010,.003))*impulse
   travel=np.interp(frame,[0,1,2,3,4,5],[0,-76,-59,-31,-9,0])
   local[39].translation=rest[39].translation+rw[38].to_3x3().inverted()@delta((0,travel,0))
   local[44].translation=rest[44].translation+rw[38].to_3x3().inverted()@delta((0,max(-76,travel),0))
  elif idx in (8,9):
   e=ease(f/11)*ease((duration-f)/14)
   roll=-.07*e
   pitch=-.168*e
   off=Vector((.002,.002,-.007))*e
   if idx==9:
    local[39].translation=rest[39].translation+(local[39].translation-rest[39].translation)*1.18
    local[44].translation=rest[44].translation+(local[44].translation-rest[44].translation)*1.10
  elif idx==10:
   pitch=-.068*coeff;roll=.09*sin(2*pi*u)*coeff
   off=Vector((.017,.005,-.026))*coeff
   off.z-=.068*ease((f-45)/17)*ease((89-f)/8)
  elif idx==1:
   pitch=-.034*coeff;roll=.029*sin(4*pi*u)*coeff
  elif idx==0:
   roll=.004*sin(2*pi*u);off=Vector((0,.0012,0))*sin(2*pi*u)
  elif idx in [2,3]:
   e=ease(1-u if idx==2 else u)
   pitch=-.15*e
   off=Vector((0,0,-.055))*e
  # Mild yaw to keep the longer barrel right of the reticle
  hip=0 if idx in [6,7] else (1-ease(u) if idx==5 else 1)
  yaw=-.061*hip
  if idx in (8,9):yaw-=.058*e
  q=D@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pitch,4,'X')@Matrix.Rotation(roll,4,'Y')@D
  q.translation=gun.translation-q.to_3x3()@gun.translation+D.to_3x3()@off
  w[38]=q@gun
  for index in [2,20]:
   wrist=w[index+2];shift=Vector((0,0,0))
   if index==2:
    pull=ease((f-2)/10)*ease((56-f)/7) if idx in [8,9] else 0
    reach=ease((f-56)/6)*ease((76-f)/6) if idx==9 else 0
    shift=delta((.5,5,-2.8))*(1-pull-reach)+delta((5,-1,-2))*pull+delta((-1,-7,-2))*reach
   if index==20:shift=delta((0,-2.3,0))
   target=q@wrist.translation+q.to_3x3()@fixed.to_3x3()@shift
   ik(w,index,target,q@wrist)
   for j in range(index,index+3):
    local[j]=w[parents[j]].inverted()@w[j]
  # curl the support fingers over the leading magazine edge
  if pull>0:
   for j in (5,8,11,14):
    ax=w[4].to_3x3().inverted()@q.to_3x3()@fixed.to_3x3()@L@Vector((0,0,1))
    rot=Matrix.Rotation(-(.081 if j<11 else .132)*pull,4,ax)
    v=local[j].translation;local[j]=rot@local[j];local[j].translation=v
  local[38]=w[0].inverted()@w[38]
  # sockets retain the shared bind pose, their sampled positions describe this mesh
  for j,pos in [(47,(0,610,86)),(48,(22,96,82))]:
   local[j].translation=rw[38].inverted()@grip(pos)
  local[41]=local[40].copy()
  if idx==9 and frame<36:
   local[41].translation+=rw[38].to_3x3().inverted()@delta((0,0,-33*ease(frame/4)*ease((36-frame)/4)))
  key.append(local)
 return name,key
def all_actions():
 moves=dict(capture(idx) for idx in range(11))
 for name,x in moves.items():
  if name not in ('draw','idle','aim-idle'):x[0]=moves['aim-idle' if name=='aim-fire' else 'idle'][0]
  if name!='away':x[-1]=moves['aim-idle' if name in ('aim-idle','aim-fire','aim-in') else 'idle'][0]
 return moves
