from common import *
g,b=glb('refs/arms-police.glb')
L=local(g)
B=L[0].copy();L[0]=np.eye(4)
R=world(g,L)
par=hierarchy(g)
for a in [L,R]:
 for m in a:m[:3,3]*=1000
def aimrot(a,b):
 a=unit(a);b=unit(b)
 u,v,w=np.cross(a,b)
 k=np.array([[0,-w,v],[w,0,-u],[-v,u,0]])
 return np.eye(3)+k+k@k/max(.000001,1+a.dot(b))
def unit(a):return a/np.linalg.norm(a)
def clamp(v):return min(1.,max(0.,v))
def sm(t,a,b):
 u=clamp((t-a)/(b-a))
 return u*u*(3-2*u)
def lerp(a,b,u):return np.asarray(a)*(1-u)+np.asarray(b)*u
def interp(t,keys):
 for (a,x),(b,y) in zip(keys,keys[1:]):
  if t<=b:return lerp(x,y,sm(t,a,b))
 return np.asarray(keys[-1][-1])
def at(m,p):return m[:3,:3]@p+m[:3,3]
def pivot(p,a=0,b=0,c=0):
 return T(*p,r=rot(a,b,c))@T(*(-np.array(p)))
times={'idle':90,'run':18,'draw':21,'away':12,'fire':18,'aim-in':6,'aim-idle':60,'aim-fire':21,'reload':72,'reload-empty':87,'look':90}
marks={'reload':[17,50,66],'reload-empty':[18,53,78]}
def pose(action,f):
 # All target points and rotations are in view space, in mm.
 t=f/times[action];s=sin(t*2*pi);h=(1-cos(t*2*pi))*.5
 idle=[107,325,-147,5.5,-5,12.3];aim=[0,403,-92.6,0,0,0]
 base=np.array(idle,dtype=float);slide=kick=trigger=catch=mag=release=free=take=0.
 if action=='idle':base+=np.array([1.8*s,2*h,3.6*h,-.35*h,.57*s,-.32*s])
 if action=='run':
  a=sin(t*4*pi);c=.5-.5*cos(t*4*pi)
  base+=[26*s,-48*h+6*a,-30*h-14*c,-11*h-3*c,17*h+8*s,34*h+6*s]
 if action in ('away','draw'):
  u=1-t if action=='away' else t
  base=interp(u,[(0,[160,195,-359,-62,-18,30]),(.37,[141,247,-234,-29,-12,22]),(.81,[105,312,-159,6.8,-4,12]),(1,idle)])
 if action.startswith('aim'):
  base=lerp(idle,aim,sm(t,0,1)) if action=='aim-in' else np.array(aim,dtype=float)
  if action=='aim-idle':base+=[.25*s,.85*h,.47*h,-.05*h,.21*s,-.05*s]
 if action in ('fire','aim-fire'):
  kick=interp(f,[(0,0),(1,.67),(2,1),(4,.82),(7,.43),(13,-.055),(times[action],0)])
  slide=interp(f,[(0,0),(1,34),(2,43),(3,25),(4,0)])
  trigger=interp(f,[(0,0),(1,1),(5,.92),(10,0)])
  base+=np.array([7,-49,18,19,-5,-2.8])*kick
 if action.startswith('reload'):
  a,b,c=marks[action]
  base=interp(f,[(0,idle),(11,[103,305,-110,14,22,20]),(a+2,[112,337,-50,17,44,28]),(b-11,[110,332,-44,14,44,26]),(b,[101,326,-60,13,32,26]),(b+3,[101,330,-52,15,32,26]),(c+1,idle),(times[action],idle)])
  release=sm(f,1,10)*(1-sm(f,b+3,c))
  free=sm(f,2,10)*(1-sm(f,b+2,c-1))
  take=sm(f,9,15)*(1-sm(f,b+2,b+8))
  mag=interp(f,[(0,0),(a-3,0),(a,20),(a+7,144),(a+13,321),(b-15,321),(b-8,114),(b-3,24),(b,0)])
  if action=='reload-empty':
   slide=41*sm(f,0,4)*(1-sm(f,b+7,b+10));catch=slide/41
   base+=np.array([0,-5,-4,-2,0,0])*sm(f,b+7,b+10)*(1-sm(f,b+10,b+15))
 if action=='look':
  base=interp(f,[(0,idle),(21,[95,296,-89,9,8,66]),(39,[101,303,-84,11,20,69]),(58,[61,313,-99,4,61,9]),(70,[60,323,-109,3,37,-12]),(90,idle)])
  free=sm(f,3,20)*(1-sm(f,65,87));release=free
 G=T(*base[:3],r=rot(*base[3:]))
 M=T(0,-.29*mag,-mag)
 if mag>114:
  side=(.59-.24*sm(f,a+12,b-14))*(mag-114)
  M=T(side,0,0)@M@pivot((0,0,-35),7*sm(mag,114,255),-10*sm(mag,114,255),0)
 mats=[m.copy() for m in R];mats[38]=G
 for i in range(39,49):mats[i]=G@L[i]
 for i,A in [(39,T(0,-slide,0)),(40,M),(41,M),(42,pivot((0,60,42),-10*trigger)),(43,pivot((0,-29,54),46*sm(slide,0,37))),(44,pivot((-13,58,49),-2.5*catch))]:
  mats[i]=G@A@L[i]
 mats[47]=G@T(0,210,72);mats[48]=G@T(14,55,80)
 # independent left hand and magazine arcs
 rw=T(15,-63,1,r=rot(3,3,-8))
 lw=T(-62,-23,-71,r=rot(-18)@np.array([[0,0,1],[1,0,0],[0,1,0]])@R[4,:3,:3])
 if action=='look':
  lp=lerp(at(G,lw[:3,3]),[-112,310,-284],free)
  LH=T(*lp,r=rot(*lerp(base[3:],[22,0,11],free))@lw[:3,:3])
 else:
  # hand cups floorplate as it clears the well
  trg=at(M,[-62,-54,-106])
  off=31*free*(1-take)
  lp=lerp(lw[:3,3],trg,free)+[-off,0,-off*.5]
  LH=G@T(*lp,r=rot(-5*free,0,-5*free)@lw[:3,:3])
 RH=G@rw
 # two-bone arm solve with stable outward pole
 for hand,H,side in [(4,LH,-1),(22,RH,1)]:
  shoulder=R[hand-2][:3,3];wrist=H[:3,3];diff=wrist-shoulder;axis=unit(diff)
  pole=np.array([side*.56,-.48,-1.])
  u=unit(pole-axis*axis.dot(pole))
  A=L[hand-1][1,3];D=L[hand][1,3];d=np.linalg.norm(diff)
  z=(A*A-D*D+d*d)/(2*d)
  elbow=shoulder+axis*z+u*math.sqrt(max(4,A*A-z*z))
  for j,a,bp in [(hand-2,shoulder,elbow),(hand-1,elbow,wrist)]:
   mat=R[j][:3,:3];mat=aimrot(mat[:,1],bp-a)@mat
   mats[j]=T(*a,r=mat)
  mats[hand]=H
  if hand==4:
   q=quat(mats[3][:3,:3].T@H[:3,:3]@L[4][:3,:3].T)
   twist=np.degrees(2*math.atan2(q[1],q[3]))%360
   mats[3][:3,:3]=mats[3][:3,:3]@rot(0,twist*.69)
   mats[2][:3,:3]=mats[2][:3,:3]@rot(0,twist*.345)
 # curl chains with individual joint axes, keeping phalanx lengths fixed
 def finger(i,targets,space,straight=0):
  ref=mats[par[i]]@L[i]
  if i in [23,26,29,32]:
   ref[:3,3]=at(G,{23:[26,29,27],26:[27,27,5],29:[28,23,-16],32:[28,16,-37]}[i])
  for j,target in enumerate(targets):
   a=ref[:3,3]
   pt=at(space,target)
   old=ref[:3,:3]
   axis=old[:,1]
   if j==2:
    distal={5:[-6,-1,13],8:[-6,-1,12],11:[-6,-1,11],14:[-5,-1,7],17:[2,4,9],23:[-11,-3,-1],26:[-3,-16,2],29:[-3,-16,3],32:[-3,-16,3],35:[-7,17,1]}
    axis=old@R[i+j,:3,:3].T@distal[i]
   ori=aimrot(axis,pt-a)@old
   mats[i+j]=T(*a,r=ori)
   if j<2:ref=mats[i+j]@L[i+j+1]
 finger(23,lerp([[22,57,31],[10,68-3*trigger,32],[-13,69-3*trigger,31]],[[22,54,44],[21,71,46],[19,99,47]],release),G)
 for j in range(3):
  y=38-5.7*j;z=1-20*j
  finger(26+j*3,[[14,y,z],[-18,y-2,z-1],[-28,y-23,z-3]],G)
 finger(35,[[-23,-16,30],[-26,12,32],[-22,41,35]],G)
 for j in range(4):
  z=2-18*j;y=55-j*6
  a=[[-5,y,z],[19,y-3,z],[34,y-23,z]]
  # targets relative to left wrist so that the hand can leave the gun
  rel=np.array(a)-lw[:3,3]
  pick=[[59,65,74-16*j],[81,56,71-16*j],[94,32,68-16*j]]
  if action=='look':pick=[[37,123-11*j,63-10*j],[51,138-10*j,58-10*j],[70,142-10*j,44-10*j]]
  finger(5+3*j,lerp(rel,pick,free),T(*LH[:3,3],r=G[:3,:3] if action!='look' else rot(*lerp(base[3:],[0,0,0],free))))
 finger(17,lerp([[28,38,79],[32,63,91],[35,87,96]],[[32,40,93],[36,65,103],[53,89,103]],free),T(*LH[:3,3],r=G[:3,:3] if action!='look' else rot(*lerp(base[3:],[0,0,0],free))))
 out=np.array([np.linalg.inv(mats[par[j]])@m if j else B.copy() for j,m in enumerate(mats)])
 out[:,:3,3]*=.001
 return out
def quat(M):
 t=M[:3,:3];x,y,z=t.diagonal()
 m=np.array([[x-y-z,0,0,0],[t[0,1]+t[1,0],y-x-z,0,0],[t[0,2]+t[2,0],t[1,2]+t[2,1],z-x-y,0],[t[2,1]-t[1,2],t[0,2]-t[2,0],t[1,0]-t[0,1],x+y+z]])
 q=np.linalg.eigh(m)[1][:,-1];return q if q[-1]>=0 else -q
