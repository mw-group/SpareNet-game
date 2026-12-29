import struct,json,numpy as np, math
from math import cos,sin,pi
def readglb(path):
 with open(path,'rb') as f:
  f.seek(12)
  l,i=struct.unpack('<II',f.read(8))
  g=json.loads(f.read(l))
  f.read(8)
  data=f.read()
 return g,data
def acc(pair,i):
 g,data=pair
 a=g['accessors'][i]
 v=g['bufferViews'][a['bufferView']]
 return np.frombuffer(data,offset=a.get('byteOffset',0)+v.get('byteOffset',0),dtype={5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
def mat(t=(0,0,0),r=None):
 m=np.eye(4);m[:3,3]=t
 if r is not None:m[:3,:3]=r
 return m
def qm(q):
 x,y,z,w=q/np.linalg.norm(q)
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def inv(m):return np.linalg.inv(m)
def vec(m,v):return np.asarray(v)@m[:3,:3].T+m[:3,3]
def xyz(m):return m[:3,3]
arms=readglb('refs/arms-police.glb')
ref=readglb('refs/vm-rifle-carbine.glb')
nodes=arms[0]['nodes'][:49]; names=[n['name'] for n in nodes]
parents={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
basis=mat(r=np.array([[-1.,0,0],[0,0,1],[0,1,0]]))
def world(ls):
 m=[]
 for i,t in enumerate(ls):
  m.append(m[parents[i]]@t if i else basis@t)
 return np.array(m)
def readanim(name=''):
 if not name:return np.array([mat(n['translation'],qm(n['rotation'])) for n in nodes])
 a=next(a for a in ref[0]['animations'] if a['name']==name)
 d={(c['target']['node'],c['target']['path']):acc(ref,a['samplers'][c['sampler']]['output']) for c in a['channels']}
 return np.array([[mat(t,qm(q)) for t,q in zip(d[i,'translation'],d[i,'rotation'])] for i in range(49)]).transpose(1,0,2,3)
rest=readanim();bind=world(rest)
# Orientation of the reference gun in its rest pose, recovered from aligned sights.
align=mat(r=world(readanim('aim-idle')[0])[38,:3,:3])
gunbind=bind[38]@inv(align)
def norm(x):return x/max(np.linalg.norm(x),1e-12)
def swing(a,b):
 a,b=norm(a),norm(b);x,y,z=np.cross(a,b)
 K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+K+K@K/max(1.e-6,1+a@b)
def solve_arm(ls,orig,j,goal):
 # target is a wrist pose; solve with the elbow plane from the performance
 a,b,c=orig[j:j+3,:3,3];d=xyz(goal)
 u=norm(d-a);pole=norm((b-a)-u*((b-a)@u))
 r1=np.linalg.norm(b-a);r2=np.linalg.norm(c-b)
 length=np.clip(np.linalg.norm(d-a),abs(r1-r2)+.00005,r1+r2-.00005)
 t=(length**2+r1**2-r2**2)/(2*length)
 e=a+t*u+math.sqrt(max(0,r1*r1-t*t))*pole
 upper=mat(a,swing(b-a,e-a)@orig[j,:3,:3])
 fore=mat(e,swing(c-b,d-e)@orig[j+1,:3,:3])
 ls[j]=inv(orig[1])@upper;ls[j+1]=inv(upper)@fore;ls[j+2]=inv(fore)@goal
def ease(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def motion():
 allkeys={}
 for ac in ref[0]['animations']:
  key=ac['name'];src=readanim(key)
  if key=='aim-fire':src=src[6:20].copy()
  out=[]
  for i,t in enumerate(src):
   ls=t.copy();orig=world(ls)
   isaim=1. if key in ['aim-idle','aim-fire'] else ease(i,0,6) if key=='aim-in' else 0.
   oldgun=orig[38]@inv(align)
   offset=np.array([-.008*(1-isaim),.0,.009*isaim+.007*(1-isaim)])
   if key in ['draw','away']:offset[2]-=.045*ease(i,11,0) if key=='draw' else .045*ease(i,6,12)
   # New sights and shoulder pocket. Keep recoil against the stock.
   if key=='look':
    offset+=np.array([-.026,.016,-.024])*ease(i,0,18)*ease(i,90,73)
    offset[2]-=.046*ease(i,38,54)*ease(i,89,76)
   if key=='reload-empty':offset[2]-=.015*ease(i,50,64)*ease(i,87,74)
   if key=='aim-in':offset[2]-=.014*ease(i,2,5)*ease(i,6,5)
   if key=='aim-fire':
    # Keep the post clear of the point of aim while the stock beds in.
    kick=1.-min(1.,xyz(oldgun)[1]/.22)
    offset[2]-=kick*.104
    offset[1]+=kick*.049
   ls[38,:3,3]+=offset
   gun=oldgun.copy();gun[:3,3]+=offset
   if key=='aim-fire':
    # pitch about the forward hand, preserving the reference roll
    a=-kick*.252
    gun[:3,:3]=np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])@gun[:3,:3]
    ls[38]=inv(orig[0])@gun@align
   for j,pt in [(47,[0,359,82]),(48,[22,92,87])]:
    ls[j,:3,3]=align[:3,:3].T@(np.array(pt)*.001)
   # Working travel in gun space
   if key in ['fire','aim-fire']:
    slide=np.interp(i,[0,1,2,4],[0,46,32,0])
    a=.24*ease(i,0,1)*ease(i,7,3)
    rot=mat(r=np.array([[1,0,0],[0,cos(a),sin(a)],[0,-sin(a),cos(a)]]))
    ls[42,:3,:3]=(inv(align)@rot@align)[:3,:3]
    ls[39,:3,3]=rest[39,:3,3]+align[:3,:3].T@[0,-slide*.001,0]
   if key=='reload-empty':
    ls[39,:3,3]=rest[39,:3,3]+(ls[44,:3,3]-rest[44,:3,3])*.76
   fg=1.
   lshift=np.array([2.1,-62.,-11.7])
   if key.startswith('reload'):
    normal=key=='reload'
    fg=ease(i,10,0)+ease(i,54,63) if normal else ease(i,10,0)+ease(i,76,85)
    mg=ease(i,7,14)*ease(i,55,49)
    charge=ease(i,50,61)*ease(i,80,72) if not normal else 0
    lshift=lshift*fg+np.array([7.,-28.,-6.])*mg+np.array([0.,82.1,4.])*charge
   # On the empty change the wrist rolls the spent magazine outboard.
   # Keep the feed lips turned away until the hand is below frame.
   carry=mat()
   if key=='reload-empty' and 14<i<34:
    t0=ease(i,13,19)*ease(i,34,25)
    a=-.56*t0;b=.36*t0
    spin=mat(r=np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])@
               np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]]))
    place=align@ls[40]@inv(rest[40])@inv(align)
    pivot=mat(vec(place,[0,.102,-.015]))
    carry=pivot@spin@inv(pivot)
    ls[40]=inv(align)@carry@align@ls[40]
   for j,shift in [(2,lshift),(20,np.array([-.95,-1.6,-.7]))]:
    goal=gun@(carry if j==2 else mat())@mat(shift*.001)@inv(oldgun)@orig[j+2]
    solve_arm(ls,orig,j,goal)
   # Ease the support fingers around the moulded handguard
   for finger in [5,8,11,14,17]:
    parent=inv(oldgun)@orig[4]
    R=parent[:3,:3]
    def bend(a):
     return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
    turn=(-.105 if finger==17 else .098)*fg
    ls[finger,:3,:3]=R.T@bend(turn)@R@t[finger,:3,:3]
    if finger!=17:
     D=R@t[finger,:3,:3]
     ls[finger+1,:3,:3]=D.T@bend(-.115*fg)@D@t[finger+1,:3,:3]
   out.append(ls)
  allkeys[key]=np.array(out)
 # all shared keys are literally identical at boundaries
 neutral=allkeys['idle'][0];aim=allkeys['aim-idle'][0]
 for name,a in allkeys.items():
  if name!='draw':a[0]=aim if name in ['aim-fire','aim-idle'] else neutral
  if name!='away':a[-1]=aim if name.startswith('aim-') else neutral
 return allkeys
def posed_arms():
 for m in arms[0]['meshes']:
  p=m['primitives'][0];a=p['attributes']
  v=vec(basis,acc(arms,a['POSITION']))
  J=acc(arms,a['JOINTS_0']).astype(int);w=acc(arms,a['WEIGHTS_0'])
  w/=w.sum(axis=1,keepdims=True)
  tri=acc(arms,p['indices']).reshape(-1,3).astype(int)
  uv=acc(arms,a['TEXCOORD_0']);uv[:,1]=1-uv[:,1]
  def pose(m,v=v,J=J,w=w):
   ts=np.einsum('ijkl,ij->ikl',(m@inv(bind))[J],w)
   return (np.einsum('ijk,ik->ij',ts[:,:3,:3],v)+ts[:,:3,3])*1000
  yield pose,tri,uv
