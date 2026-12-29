from rig import readglb,access,trans,ref,rest,names,parents,g,b
from mathutils import Matrix, Quaternion, Vector
B=np.eye(4);B[:3,:3]=[[-1,0,0],[0,0,1],[0,1,0]]
def shift(x,y,z):
 a=np.eye(4);a[:3,3]=np.array([x,y,z])*.001;return a
def rot(ax,d):
 return np.array(Matrix.Rotation(radians(d),4,ax),dtype=float)
def pivot(p,A):return shift(*p)@A@shift(*(-np.array(p)))
def tf(params):
 x,y,z,yaw,pitch,roll=params
 return shift(x,y,z)@rot('Z',yaw)@rot('X',pitch)@rot('Y',roll)
def smooth(f,a,b):
 t=max(0,min(1,(f-a)/(b-a)));return t*t*(3-2*t)
def curve(f,keys):
 if f<=keys[0][0]:return np.array(keys[0][1])
 for (a,m),(b,n) in zip(keys,keys[1:]):
  if f<=b:
   t=smooth(f,a,b);return np.array(m)*(1-t)+np.array(n)*t
 return np.array(keys[-1][1])
def swing(v,w):return np.array(Vector(v).rotation_difference(Vector(w)).to_matrix())
def solve(world,i,goal,pole):
 # wrist goals fixed by prop-space contacts. Solve two bone arms and bake local transforms.
 shoulder,elbow,wrist=rest[i:i+3,:3,3]
 a=np.linalg.norm(elbow-shoulder);bb=np.linalg.norm(wrist-elbow)
 d=goal-shoulder;L=np.linalg.norm(d);d=d/L
 if L>a+bb-.001:
  shoulder=shoulder+d*(L-a-bb+.001);L=a+bb-.001
 p=B[:3,:3]@np.array(pole);p-=d*np.dot(d,p);p/=np.linalg.norm(p)
 axial=(L*L+a*a-bb*bb)/(2*L);el=shoulder+axial*d+p*sqrt(max(0,a*a-axial*axial))
 for j,start,end in [(i,shoulder,el),(i+1,el,goal)]:
  world[j,:3,:3]=swing(rest[j+1,:3,3]-rest[j,:3,3],end-start)@rest[j,:3,:3]
  world[j,:3,3]=start
actions={'idle':90,'run':18,'draw':21,'away':12,'fire':15,'aim-in':6,'aim-idle':60,'aim-fire':17,'reload':120,'reload-empty':120,'look':90}
idle=np.array([144.,310.,-223.,11.3,2.35,3.2])
aimed=np.array([0.,249.,-146.,0.,0.,0.])
aimref=ref('aim-idle')
center=B.copy();center[:3,3]=aimref[38,:3,3]
local=np.linalg.inv(center)@aimref
bind=rest[38]@np.linalg.inv(local[38])
def sample(action,f):
 N=actions[action];phase=f*2*pi/N
 pose=idle.copy();trigger=bolt=charge=feed=lid=0.
 lt=tf([0,4,-1,0,0,0]);rt=np.eye(4);mg=np.eye(4);bend=0;free=0;off=0
 if action=='idle':
  pose+=np.array([1.8*sin(phase),0,1.75*(1-cos(phase)),.135*sin(phase),.135*(1-cos(phase)),.17*sin(phase)])
 elif action=='run':
  k=sin(phase/2)**2
  pose+=k*np.array([-22+24*sin(phase),-39+9*sin(phase*2),-29+13*sin(2*phase),22+3*sin(phase),-12+2*sin(2*phase),26+6*sin(phase)])
 elif action in ['draw','away']:
  t=f/N if action=='draw' else 1-f/N
  pose=curve(t,[(0,[175,168,-522,26,-56,59]),(.48,[135,251,-276,18,-13,24]),(.837,[142,311,-217,10.8,3.4,2.6]),(1,idle)])
  off=1-smooth(t,0,.65)
 elif action=='aim-in':
  t=smooth(f,0,N);pose=(1-t)*idle+t*aimed+np.array([0,9,-3,0,.22,0])*sin(pi*t)
 elif action=='aim-idle':
  pose=aimed+np.array([.22*sin(phase),.62*sin(phase),.16*(1-cos(phase)),.026*sin(phase),.016*(1-cos(phase)),.10*sin(phase)])
 elif action in ['fire','aim-fire']:
  aim=action=='aim-fire'
  kick=curve(f,[(0,0),(1,.83),(2,1),(5,.60),(N-3,.055),(N,0)])
  pose=(aimed if aim else idle)+np.array([2.4,-31,5,.3,2.45,1.7])*kick*(.74 if aim else 1)
  trigger=curve(f,[(0,0),(1,1),(5,.95),(10,0)])
  bolt=curve(f,[(0,0),(1,.74),(2,1),(4,.15),(5,0)])
  feed=curve(f,[(0,0),(2,.15),(4,1),(7,0)])
 elif action=='look':
  pose=curve(f,[(0,idle),(13,[119,350,-174,19,4,9]),(32,[49,356,-106,55,-2,25]),(49,[42,354,-117,60,-4,44]),(68,[84,335,-190,27,6,-31]),(77,[85,328,-187,23,6,-26]),(90,idle)])
 elif action.startswith('reload'):
  empty=action.endswith('empty')
  pose=curve(f,[(0,idle),(10,[144,333,-178,24,3,21]),(21,[146,327,-192,25,-2,29]),(32,[129,359,-134,31,0,30]),(42,[119,345,-116,36,-2,31]),(53,[122,350,-115,34,1,29]),(66,[135,361,-126,31,1,30]),(76,[130,327,-169,30,1,22]),(88,[144,328,-186,26,-1,21]),(92,[142,324,-201,23,2,18]),(104,[132,339,-172,25,3,17] if empty else [148,317,-202,16,3,9]),(120,idle)])
  raised=smooth(f,6,18)-smooth(f,23,34)+smooth(f,66,76)-smooth(f,82,93)
  pose=pose+np.array([-32,28,-54,2.5,-2,-21])*raised
  lid=curve(f,[(0,0),(11,0),(23,77),(26,74),(79,74),(89,0),(90,2),(92,0)])
  mg=tf(curve(f,[(0,[0]*6),(34,[0]*6),(40,[-68,0,-29,0,0,4]),(46,[-151,-42,-162,3,5,9]),(51,[-162,-85,-369,-4,8,12]),(55,[-160,-88,-369,-3,10,16]),(61,[-101,-12,-71,4,1,5]),(67,[0]*6)]))
  bend=curve(f,[(33,0),(40,1),(66,1),(74,0)])
  if empty:charge=curve(f,[(96,0),(99,0),(105,1),(107,1),(109,0)]);bolt=charge
  # Each key describes the centre of the left grip in local coordinates.
  under=[0,274,60,0,0,0];pop=[-55,12,134,-46,26,47];loose=[-120,189,32,-35,19,37]
  latch=[-72,120,-112,-32,3,24]
  def reach(target):
   return tf(target)@shift(0,-270,-61)
  def hinge_point():
   loc=pivot((0,193,110),rot('X',-lid))@np.array([-.055,.012,.134,1])
   return [*(loc[:3]*1000),-46,26+lid*.13,47]
  if f<11:grip=curve(f,[(0,under),(6,loose),(11,pop)])
  elif f<=23:grip=hinge_point()
  elif f<34:grip=curve(f,[(23,hinge_point()),(28,[-143,135,101,-32,18,60]),(34,latch)])
  elif f<=67:grip=latch
  elif f<80:grip=curve(f,[(67,latch),(70,[-118,117,65,-37,21,42]),(74,[-52,125,134,-38,21,80]),(80,hinge_point())])
  elif f<=90:grip=hinge_point()
  elif empty:
   grip=curve(f,[(90,pop),(95,[-108,31,112,-33,20,38]),(99,[-58,42,90,-25,18,49]),(105,[-58,-14,90,-23,18,45]),(108,[-105,-12,87,-21,19,35]),(114,loose),(120,under)])
  else:grip=curve(f,[(90,pop),(97,[-105,58,120,-39,25,55]),(109,loose),(120,under)])
  lt=mg@reach(grip)
  if f>=11 and f<=90:
   # keep the grasp fixed relative to the hinge and blend back to the reach
   hand=pivot((0,193,110),rot('X',-lid))@reach(pop)
   grab=1.-smooth(f,23,28)+smooth(f,74,80)
   lt[:3,3]=lt[:3,3]*(1-grab)+hand[:3,3]*grab
   qa,qb=[Matrix(M[:3,:3]).to_quaternion() for M in (lt,hand)]
   lt[:3,:3]=np.array(qa.slerp(qb,grab).to_matrix())
  free=curve(f,[(0,0),(6,.95),(11,.3),(23,.32),(29,1),(34,.27),(67,.27),(74,.86),(80,.34),(91,.29),(96,.86),(100,.31),(106,.25),(112,.94),(120,0)])
 anim=B@tf(pose)
 W=rest.copy()
 W[38:]=anim@local[38:]
 W[39]=anim@shift(0,-bolt*49,0)@local[39]
 W[40:42]=anim@mg@local[40:42]
 W[42]=anim@pivot((0,39,39),rot('X',-17*trigger))@local[42]
 W[43]=anim@pivot((0,193,110),rot('X',-lid))@local[43]
 W[44]=anim@shift(0,-56*charge,0)@local[44]
 sway=pivot((-69,130,45),rot('Y',-42*bend+3*feed))
 W[45]=anim@mg@sway@shift(4*feed,0,1.3*feed)@pivot((-61,130,97),rot('Y',-48*bend))@local[45]
 W[46]=anim@mg@sway@shift(0,0,3.8*feed)@local[46]
 for j,p in [(47,(0,701,84)),(48,(28,117,77))]:
  W[j]=anim@shift(*p)
 W[4:20]=anim@lt@local[4:20];W[22:38]=anim@rt@local[22:38]
 if free:
  # open the four curled fingers about the knuckles on the reach
  for j in (5,8,11,14):
   for k,value in enumerate((26,27,15)):
    m=local[j+k];turn=pivot(m[:3,3]*1000,rot('Y',value*free))
    W[j+k:j+3]=anim@lt@turn@np.linalg.inv(anim@lt)@W[j+k:j+3]
 if action.startswith('reload'):
  pinch=smooth(f,6,11)-smooth(f,23,28)+smooth(f,75,80)-smooth(f,90,95)
  catch=smooth(f,67,72)-smooth(f,75,79)
  grabpin=(smooth(f,94,99)-smooth(f,107,111)) if empty else 0
  curl=smooth(f,30,34)-smooth(f,67,70)
  # close the thumb towards the metal catch or over the edge of the tin
  fold=anim@rot('X',-lid)
  fold[:3,3]=0
  for j,amount in [(17,49*pinch+29*grabpin+22*catch-20*curl),(18,17*pinch+26*grabpin+10*catch)]:
   A=pivot(W[j,:3,3]*1000,fold@rot('Y',amount)@fold.T)
   W[j:20]=A@W[j:20]
 if trigger:W[24:26]=anim@pivot(local[24,:3,3]*1000,rot('Z',17*trigger))@local[24:26]
 lift=(smooth(f,0,10)-smooth(f,109,120)) if action.startswith('reload') else 0
 up=raised if action.startswith('reload') else 0
 pickup=(smooth(f,34,44)-smooth(f,57,66)) if action.startswith('reload') else 0
 solve(W,2,W[4,:3,3],(-.74-1.05*lift+1.23*up,-.14+.79*lift-1.95*pickup,-1-.42*up))
 # transfer palm pronation along the forearm instead of putting all twist in the wrist
 palm=W[4,:3,:3]@rest[4,:3,:3].T
 dest=W[4,:3,3]-W[3,:3,3];bendv=palm@(rest[4,:3,3]-rest[3,:3,3])
 adjusted=swing(bendv,dest)@palm@rest[3,:3,:3]
 q=Matrix(W[3,:3,:3]).to_quaternion().slerp(Matrix(adjusted).to_quaternion(),.55)
 W[3,:3,:3]=np.array(q.to_matrix())
 solve(W,20,W[22,:3,3],(.78,-.32,-1))
 return W
