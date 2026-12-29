import numpy as np, math, json, struct,pickle,os
from inspectref import read
from math import sin,cos,pi,radians
arr=np.array
C=arr([[-1.,0,0],[0,0,1],[0,1,0]])
I=np.eye(3)
def unit(v):return v/max(np.linalg.norm(v),1e-10)
def turn(axis,a):
 x,y,z=unit(arr(axis));A=arr([[0,-z,y],[z,0,-x],[-y,x,0]])
 return I+sin(a)*A+(1-cos(a))*(A@A)
def rx(d):return turn([1,0,0],radians(d))
def ry(d):return turn([0,1,0],radians(d))
def rz(d):return turn([0,0,1],radians(d))
def rot(d):return rz(d[2])@rx(d[0])@ry(d[1])
def align(a,b):
 a=unit(a);b=unit(b);r=np.cross(a,b)
 return turn(r,math.atan2(np.linalg.norm(r),np.dot(a,b)))
def quat(r):
 k=np.argmax([r[0,0],r[1,1],r[2,2],r.trace()])
 if k==3:
  q=[r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1],1+r.trace()]
 else:
  i,j,l=k,(k+1)%3,(k+2)%3;q=np.zeros(4)
  q[i]=1+r[i,i]-r[j,j]-r[l,l];q[j]=r[i,j]+r[j,i];q[l]=r[i,l]+r[l,i];q[3]=r[l,j]-r[j,l]
 return unit(arr(q))
def mat(q):
 x,y,z,w=q
 return arr([[1-2*y*y-2*z*z,2*x*y-2*w*z,2*x*z+2*w*y],[2*x*y+2*w*z,1-2*x*x-2*z*z,2*y*z-2*w*x],[2*x*z-2*w*y,2*y*z+2*w*x,1-2*x*x-2*y*y]])
def T(p=(0,0,0),r=I):
 m=np.eye(4);m[:3,:3]=r;m[:3,3]=p
 return m
def pivot(r,p):return T(p-r@p,r)
def mix(a,b,w):return a*(1-w)+b*w
def ease(a,b,t):
 w=min(max((t-a)/(b-a),0),1);return w*w*(3-2*w)
def blend(a,b,w):
 if w<.00001:return a
 if w>.99999:return b
 x=quat(a[:3,:3]);y=quat(b[:3,:3])
 if np.dot(x,y)<0:y=-y
 return T(mix(a[:3,3],b[:3,3],w),mat(unit(mix(x,y,w))))
arms,get=read('refs/arms-police.glb')
nodes=arms['nodes'][:49]
parent={i:k for k,a in enumerate(nodes) for i in a.get('children',[])}
ids={n['name']:i for i,n in enumerate(nodes)}
bind=get(arms['skins'][0]['inverseBindMatrices'])
base=np.linalg.inv(bind.astype(float).reshape(-1,4,4).transpose((0,2,1)))
base=T(r=C)@base;base[:,:3,3]*=1000
base[0]=T()
rest=base[:,:3,3]
def ref(action,fr):
 j,g=read('refs/vm-rifle-carbine.glb')
 a=next(x for x in j['animations'] if x['name']==action)
 p=base.copy()
 for c in a['channels']:
  k=c['target']['node'];v=g(a['samplers'][c['sampler']]['output'])[fr]
  if c['target']['path']=='translation':p[k,:3,3]=v*1000
  if c['target']['path']=='rotation':p[k,:3,:3]=mat(v)
 p[0]=T(r=C)@p[0]
 for i in range(1,49):p[i]=p[parent[i]]@p[i]
 return np.linalg.inv(p[38])@p
if __name__=='__main__' and 'study' in __import__('sys').argv:
 for frame,part in [(44,40),(67,39)]:
  p=ref('reload-empty',frame)
  for i in [4,5,6,7,8,9,10,17,18,19,part]:print(i,p[i,:3,3].round(1),p[i,:3,1].round(2))
# Authored in view space in millimetres. The shared armature uses +Y along each bone.
restgun=T(rest[38])
anchor=rz(-13)
right=T([29,20,-8],anchor)@T(-rest[26])
left=T([13,117,4],rx(12)@anchor)@T(-rest[8])
support=left@base
primary=right@base
def finger(p,i,directions):
 for k,d in enumerate(directions):
  h=i+k
  p[h,:3,:3]=align(p[h,:3,1],arr(d))@p[h,:3,:3]
  if k<2:p[h+1,:3,3]=p[h,:3,3]+p[h,:3,1]*np.linalg.norm(rest[h+1]-rest[h])
for i in (5,8,11,14):
 finger(support,i,[(.73,.0,.72),(-.06,.01,1),(-.16,.08,1)])
finger(support,17,[(.33,.72,.53),(.13,.29,.94),(.08,.2,1)])
for i in (26,29,32):
 finger(primary,i,[(-.62,.79,-.09),(-.99,-.035,-.04),(-.64,-.78,.06)])
finger(primary,23,[(-.28,.96,-.02),(-.89,.42,-.015),(-.97,-.25,-.05)])
finger(primary,35,[(-.93,-.36,-.06),(-.86,.52,-.09),(-.31,.95,.01)])
def from_ref(frame,at,target,r):
 p=ref('reload-empty',frame)
 return T(target,r)@T(-p[at,:3,3])@p
maggrip=from_ref(44,8,[-21,-16,-114],rx(-28)@rz(-13))
for i in [5,8,11,14]:
 finger(maggrip,i,[(.32,.92,.21),(.97,.13,.09),(.71,-.7,.07)])
finger(maggrip,17,[(.52,.79,.34),(.81,.54,.18),(.62,.77,.03)])
charge=from_ref(67,7,[-43,66,77],rz(-12))
finger(charge,5,[(.68,.61,.4),(.96,.12,-.12),(.8,-.15,-.56)])
finger(charge,8,[(.82,.48,.31),(.99,-.15,.14),(.79,-.57,.2)])
def ik(p,u,h,pole):
 w=p[h,:3,3];a=p[u,:3,3];d=np.linalg.norm(w-a);v=unit(w-a)
 pole=arr(pole);e=unit(pole-v*np.dot(v,pole))
 l,m=[np.linalg.norm(rest[j+1]-rest[j]) for j in [u,u+1]]
 proj=(l*l-m*m+d*d)/(2*d)
 elbow=a+v*proj+e*math.sqrt(max(0,l*l-proj*proj))
 p[u+1,:3,3]=elbow
 for i,offset in [(u,elbow-a),(u+1,w-elbow)]:
  p[i,:3,:3]=align(base[i,:3,1],offset)@base[i,:3,:3]
durations={'idle':90,'run':18,'draw':21,'away':12,'fire':12,'aim-in':6,'aim-idle':60,'aim-fire':14,'reload':72,'reload-empty':90,'look':90}
def pose(action,k):
 m=durations[action];u=k/m;cycle=2*pi*u
 position=arr([132.,316.,-183.]);angle=arr([3.2,-5.,17.2])
 kick=slide=trigger=hand=bolt=reach=swing=0
 offset=np.zeros(3);mag=T();travel=0
 if action=='idle':
  position+=[1.6*sin(cycle),1.2*sin(cycle*2),2.6*(1-cos(cycle))]
  angle+=[.21*sin(cycle),.19*sin(cycle),.14*sin(cycle)]
 if action.startswith('aim'):
  f=ease(0,m,k) if action=='aim-in' else 1
  position=mix(position,arr([0.,286.,-116.]),f);angle*=1-f
  if action=='aim-idle':
   position+=[.18*sin(cycle),1.8*sin(cycle),.21*(1-cos(cycle))]
 if action=='run':
  f=sin(pi*u)**2
  position+=f*arr([-26+21*sin(cycle),-17+9*sin(2*cycle),-26+13*sin(2*cycle)])
  angle+=f*arr([-11+4*sin(cycle*2),-17+11*sin(cycle),29+8*sin(cycle)])
  swing=17*f*sin(cycle)
 if action in ('draw','away'):
  t=u if action=='draw' else 1-u
  f=1-ease(0,.87,t);g=ease(.45,.8,t)*(1-ease(.8,1,t))
  position+=f*arr([78,-111,-221])+g*arr([-7,7,8])
  angle+=f*arr([-46,22,11])+g*arr([3,-4,-1]);swing=-14*f+11*g
 if action in ('fire','aim-fire'):
  kick=ease(0,1.5,k)*(1-ease(1.5,m,k))**1.65
  slide=29*ease(0,1,k)*(1-ease(1,4,k));trigger=ease(0,1,k)*(1-ease(4,m,k))
  a=action=='fire'
  angle+=kick*arr([6.7 if a else 4.5,2.1 if a else .8,1.1 if a else .38])
  position+=kick*arr([1,-26 if a else -21,7]);swing=sin(cycle)*8
 if action=='look':
  a=ease(0,21,k)*(1-ease(34,57,k));b=ease(35,58,k)*(1-ease(67,90,k))
  angle+=a*arr([7,-14,45])+b*arr([11,48,19])
  position+=a*arr([-117,54,48])+b*arr([-62,22,14]);swing=-9*a+10*b
 if action.startswith('reload'):
  empty=action.endswith('empty')
  f=ease(0,13,k)*(1-ease(52,69,k))
  g=ease(50,63,k)*(1-ease(72,90,k)) if empty else 0
  angle+=f*arr([16,23,30])+g*arr([12,2,24])
  position+=f*arr([26,27,151])+g*arr([34,10,51])
  reach=ease(2,13,k)*(1-ease(50,66 if not empty else 63,k))
  bolt=ease(51,63,k)*(1-ease(72,86,k)) if empty else 0
  travel=ease(14,22,k)*(1-ease(39,49,k))
  drop=ease(21,29,k)*(1-ease(31,40,k))
  shift=arr([-110,-40,-226])*drop+arr([0,-20.4,-120])*travel
  shift+=arr([drop*(-34+89*ease(26,35,k)),drop*26*ease(27,36,k),0])
  mag=T(shift)@pivot(ry(-18*drop)@rx(-16*drop),arr([0,0,-80]))
  slide=29*ease(63,69,k)*(1-ease(70,73,k)) if empty else 0
  swing=-14*ease(2,14,k)+10*ease(16,25,k)-11*ease(38,49,k)+15*ease(49,m,k)
 gun=T(position,rot(angle))
 p=base.copy()
 p[38]=gun
 parts={39:T([0,-slide,0]),40:mag,42:pivot(rx(-12*trigger),arr([0,42,21])),45:pivot(rx(swing-angle[0]*.48)@ry(-angle[1]*.46),arr([0,149,1]))}
 for j in range(39,49):
  local=rest[j]-rest[38]
  if j==47:local=arr([0,201,69])
  elif j==48:local=arr([21,37,71])
  p[j]=gun@parts.get(j,T())@T(local)
 active=primary.copy()
 finger(active,23,[(-.28,.96,-.02),(-.89,.42-.22*trigger,-.015),(-.97,-.25-trigger*.1,-.05)])
 p[22:38]=gun@active[22:38]
 for j in range(4,20):
  l=blend(support[j],mag@maggrip[j],reach)
  l=blend(l,T([0,-slide,0])@charge[j],bolt)
  l[:3,3]+=arr([-77*reach*(1-reach)*4-34*bolt*(1-bolt)*4,0,-18*reach*(1-reach)*4])
  p[j]=gun@l
 # reconnect finger chains exactly after the hand transition
 for i in range(5,20):
  par=parent[i];local=base[par,:3,:3].T@(rest[i]-rest[par])
  p[i,:3,3]=p[par,:3,3]+p[par,:3,:3]@local
 ik(p,2,4,[-.57,-.24,-1])
 ik(p,20,22,[.82,-.18,-1])
 return p
def tracks():
 absolute={};local={}
 for name,m in durations.items():
  p=np.array([pose(name,k) for k in range(m+1)])
  absolute[name]=p
  v=p.copy()
  v[:,0]=T(r=C)
  for i in range(1,49):v[:,i]=np.linalg.inv(p[:,parent[i]])@p[:,i]
  q=np.array([[quat(a[:3,:3]) for a in frame] for frame in v])
  for k in range(1,m+1):q[k,np.sum(q[k-1]*q[k],axis=1)<0]*=-1
  local[name]=(v[:,:,:3,3]*.001,q)
 return local,absolute
if __name__=='__main__' and 'study' not in __import__('sys').argv:
 for p,bones in [(primary,range(22,38)),(support,range(4,20)),(maggrip,range(4,20))]:
  print([(i,p[i,:3,3].round(1).tolist()) for i in bones])
 local,absolute=tracks()
 for a,(p,q) in local.items():
  print(a, np.linalg.norm(p[:,4],axis=1).max(),np.linalg.norm(p[:,22],axis=1).max())
