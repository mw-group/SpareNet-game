from common import *
ready=sample(moves,'ready',0)
def rot(a,b,c):
 return yaw(a)@pitch(b)@lean(c)
def sit(h=v(0,0,.127),hip=v(0,-25,0),sp=v(0,2,1),ch=v(6,9,3),head=v(-4,-11,3),feet=None,
        right=v(.294,.364,.412),blade=v(-1,-.123,.274),hint=v(-.51,.9,0),
        left=v(-.31,.234,.56),lp=v(-1,-.33,-.95),rp=v(.87,-.29,-1),reach=5,lift=0,join=.32,lh=v(-.05,.9,-.3),ld=v(.9,.08,.25),cloth=v(0,0,0,0)):
 f=Frame()
 f.trunk(h,rot(*hip),rot(*sp),rot(*ch),rot(*mix(ch,head,.57)),rot(*head))
 if feet is None:
  feet=[(.292,.849,.088,17,-70,0,16),(-.274,.395,.08,-12,0,0,-25)]
 for (k,s),(x,y,z,a,p,r,pole) in zip(sides.items(),feet):
  f.leg(k,v(x,y,z),rot(a,p,r),yaw(pole)@Y+.24*Z)
 f.arm('R',right,blade,hint,rp,8,0)
 f.arm('L',left,ld,lh,lp,reach,lift,join)
 # Distribute roll through the upper arm while keeping IK wrist and elbow fixed.
 for k,s in sides.items():
  n='arm'+k
  R=f.rot(n)
  axis=unit(f.pos('fore'+k)-f.pos(n))
  outer=v(s*.643,0,.766)
  ideal=unit(v(s,0,.65))
  bias=R@outer
  strength=(.74 if k=='L' else .29)*smooth((axis[1]+.32)/1.14)
  desired=unit(mix(bias,ideal,strength))
  alt=axes(axis,desired)@axes(unit(bones[n][2]-bones[n][1]),outer).T
  f.d[n]=(f.pos(n),alt)
 for i,n in enumerate(names[-4:]):
  f.attached(n,rot([ch[0],ch[0],hip[0],hip[0]][i],[-3,-13,-121,-88][i]+cloth[i],0))
 return f
hip0=v(0,-25,0)
H0=v(0,0,.138)
C0=v(2,9,2);S0=v(2,4,0);N0=v(-4,-9,2)
feet0=np.array([(.284,.851,.087,17,-70,0,16),(-.244,.452,.08,-13,0,0,-18)])
G0=v(.217,.405,.333);D0=v(-1,-.14,.423)
L0=v(-.287,.222,.5312)
pole0=v(-.92,-.27,-.86);ld0=v(.91,-.16,.64);lh0=v(.38,.89,-.12)
def key(t,k,lag=0):return curve(t-lag,k)
def channels(t,k,delay):
 return np.array([key(t,k,d)[i] for i,d in enumerate(delay)])
def phrase(t,name):
 head=N0;left=L0;g=G0;blade=D0;lift=0;reach=6;lp=pole0;lh=lh0;ld=ld0;join=.62
 wave=0;turn=0;sink=0;grasp=0
 if name=='talk':
  head=channels(t,[(0,*N0),(7,*N0),(22,4,-20,-4),(33,2,-18,-2),(47,2,-18,-2),(62,-13,-13,3),(83,-3,-16,4),(96,-3,-16,4),(112,*N0),(120,*N0)],[0,2,4])
  wave=key(t,[(0,0),(5,0),(22,1),(33,.79),(46,.77),(67,.32),(74,.37),(96,0),(120,0)])[0]
  turn=key(t,[(0,0),(29,0),(52,-7),(72,-4),(98,0)])[0]
  le=[(0,*L0),(30,*L0),(42,-.351,.227,.631),(57,-.506,.259,.749),(66,-.505,.248,.728),(81,-.409,.197,.641),(95,-.293,.217,.545),(101,*L0),(120,*L0)]
  left=channels(t,le,[2,1,0])
  explain=key(t,[(0,0),(31,0),(51,.82),(61,1),(73,.79),(95,.06),(102,0)])[0]
  lift=explain*9;reach+=explain*9
  lp=mix(lp,v(-.5,-.55,-1),explain)
  ld=mix(ld,v(.36,.90,.22),explain)
  lh=mix(lh,v(-.66,.46,.55),explain)
  join+=.25*explain
 elif name=='flinch':
  # a single recoil, a glance to the ribs and a small yielding nod
  k=[(0,0),(3,0),(7,1),(12,.24),(16,.28),(25,-.14),(32,0),(36,0)]
  wave=key(t,k)[0]*3;turn=key(t,k,1)[0]*6
  sink=key(t,[(0,0),(5,0),(10,1),(16,.4),(24,0),(36,0)])[0]
  head=channels(t,[(0,*N0),(4,*N0),(7,1,-17,-4),(13,22,24,-6),(17,19,23,-5),(20,12,11,0),(24,7,21,1),(30,-4,-11,2),(34,*N0)],[0,1,2])
  left=L0+v(-.028,-.004,.033)*sink
  lift=2.9*sink
 else:
  # looking down the forearm, picking up the end, taking up the slack, forgetting
  head=channels(t,[(0,21,32,-7),(12,21,32,-7),(30,26,35,-9),(44,23,33,-5),(61,19,31,-6),(77,19,31,-6),(98,-31,-12,4),(111,-28,-10,3),(137,-28,-10,3),(157,18,25,-8),(167,22,33,-7),(175,21,32,-7),(180,21,32,-7)],[0,2,3])
  wave=key(t,[(0,0),(9,0),(34,-.67),(51,.16),(77,0),(109,1.45),(133,1.23),(167,0),(180,0)])[0]
  turn=key(t,[(0,0),(17,0),(42,4),(72,3),(91,-2),(117,-5),(137,-5),(170,0),(180,0)])[0]
  grasp=key(t,[(0,.17),(10,.17),(21,.54),(31,1),(36,.99),(49,0),(54,.05),(79,.05),(112,.23),(137,.23),(165,.17),(180,.17)])[0]
  g=v(.094,.452,.424);blade=v(-1,-.333,.224)
  lp=v(-.84,.26,.395)
  reach=27+grasp*4;join=1
  ld=v(-.04,-.88,.48);lh=v(.98,.18,-.39)
  pick=key(t,[(0,0),(18,0),(32,1),(42,.82),(57,.1),(78,.08),(99,0),(180,0)])[0]
  left=mix(v(.069,.316,.591),v(.177,.31,.4795),grasp)+v(-.016,.005,.012)*pick
  lift=2+2*grasp
 ch=C0+v(turn,-2.6*wave,-wave*.93)
 sp=S0+v(.32*turn,-1.22*wave,-.35*wave)
 f=sit(h=H0,hip=hip0,sp=sp,ch=ch,head=head,feet=feet0,right=g,blade=blade,left=left,lp=lp,lh=lh,ld=ld,join=join,lift=lift,reach=reach,cloth=v(-10-wave,-1,41,-5))
 f.attached('fingersL',f.rot('handL')@lean(-10*grasp))
 return f
def rise(t):
 f0=phrase(0,'talk')
 H=channels(t,[(0,*H0),(5,*H0),(12,.005,.045,.166),(22,.036,.139,.31),(32,.022,.209,.59),(41,-.045,.172,.744),(49,.024,.039,.866),(56,.001,-.027,.831),(60,0,-.025,.837)],[1,0,1])
 hip=key(t,[(0,*hip0),(5,0,-22,0),(12,6,0,-4),(23,9,22,-8),(34,6,15,-3),(46,15,7,1),(57,20,5,-2)])
 sp=key(t,[(0,*S0),(3,*S0),(13,5,31,-3),(23,10,34,-9),(37,14,14,-5),(49,24,4,-1),(58,28,7,-3)],1)
 ch=key(t,[(0,*C0),(4,*C0),(12,4,34,-7),(21,10,43,-8),(38,23,19,-3),(48,36,4,-3),(55,35,9,-4),(60,35,8,-4)],2)
 head=key(t,[(0,*N0),(2,*N0),(11,11,23,-6),(18,9,21,-3),(29,2,3,-2),(45,3,-4,-1),(55,5,2,-2),(60,4,1,-2)],1)
 # folding the trailing leg, planting, pushing through and stepping out
 r=key(t,[(0,*feet0[0]),(6,*feet0[0]),(11,.347,.733,.152,29,-42,3,30),(18,.417,.33,.15,54,-5,0,48),(24,.301,.073,.08,52,0,0,47),(31,.301,.073,.08,52,0,0,47),(37,.252,-.102,.182,45,26,0,38),(43,.157,-.25,.08,49,0,0,34),(60,.157,-.25,.08,49,0,0,34)])
 l=key(t,[(0,*feet0[1]),(41,*feet0[1]),(47,-.203,.332,.151,-11,8,0,-18),(54,-.157,.20,.08,-6,0,0,-14),(60,-.157,.20,.08,-6,0,0,-14)])
 left=channels(t,[(0,*L0),(2,*L0),(12,-.508,.394,.667),(21,-.515,.586,.701),(30,-.442,.648,.885),(41,-.32,.566,1.074),(50,-.264,.445,1.227),(58,-.246,.421,1.182)],[1,0,1])
 g=channels(t,[(0,*G0),(4,*G0),(10,.304,.444,.547),(17,.447,.554,.645),(26,.573,.483,.659),(37,.478,.329,.76),(49,.411,.252,1.006),(57,.368,.211,.947),(60,.37,.204,.955)],[2,1,0])
 bl=key(t,[(0,*D0),(5,*D0),(11,-.91,.49,.191),(18,-.44,1,.13),(26,.17,1,-.19),(39,.76,.95,-.23),(51,.04,.95,-.18),(60,.052,.97,-.225)])
 h=key(t,[(0,-.51,.9,0),(7,-.51,.9,0),(15,.53,.88,-.13),(24,.94,.12,-.39),(39,.7,.12,-.85),(55,-.26,0,-1)])
 cloth=channels(t,[(0,-10,-1,41,-5),(7,-10,-1,41,-5),(17,-3,1,18,7),(26,-21,-31,39,40),(37,-18,-26,71,65),(48,7,-9,89,82),(58,-7,-2,90,81)],[0,2,1,2])
 f=sit(h=H,hip=hip,sp=sp,ch=ch,head=head,feet=[r,l],right=g,blade=bl,hint=h,left=left,rp=mix(v(.87,-.29,-1),v(.79,-1,-.37),smooth((t-7)/11)),reach=6,join=.62*(1-smooth((t-5)/18)),lp=pole0,lh=lh0,ld=ld0,cloth=cloth)
 return f
def blend(A,B,t):
 out={}
 for n,(p,M) in A.items():
  x,R=B[n];a,b=quat(M),quat(R)
  out[n]=mix(p,x,t),mat(mix(a,b if a@b>0 else -b,t))
 return out
def act(name,t):
 if name=='stand':
  L=frame_local(rise(t))
  return blend(L,ready,smooth((t-51)/9)) if t<60 else ready
 return frame_local(phrase(t,name))
durations={'stay':180,'talk':120,'stand':60,'flinch':36}
def actions():
 return {name:[act(name,i) for i in range(end+1)] for name,end in durations.items()}
