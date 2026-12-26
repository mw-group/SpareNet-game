"""Performance controls in metres, degrees and 30 Hz frames. +X is his left."""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from control import *
from control import frame as idle
A=idle('idle',0); U=idle('idle2',0)
lengths=dict(zip('brace up-brace2 stand look1 look2 look3 up-look1 up-look2 up-look3 hurt up-hurt open killed rise up-rise die'.split(),[78,78,102,123,78,39,123,78,39,15,15,90,54,42,42,180]))
def e(t,a,b):
 u=min(1.,max(0.,(t-a)/(b-a)));return u*u*(3.-2.*u)
def k(t,*pts):
 # Non-periodic broken Hermite tangents. A direction reversal parks a control.
 if t<=pts[0][0]:return pts[0][1]
 for i,(v,b) in enumerate(pts[1:]):
  if t<=v:
   u,a=pts[i];s=(t-u)/(v-u)
   def slope(j):
    if j<=0 or j==len(pts)-1:return 0
    x,p=pts[j-1];y,q=pts[j];z,r=pts[j+1]
    l=(q-p)/(y-x);h=(r-q)/(z-y)
    return (2*l*h/(l+h)) if l*h>0 else 0.
   return a+(b-a)*s*s*(3-2*s)+(v-u)*s*(1-s)*((1-s)*slope(i)-s*slope(i+1))
 return pts[-1][1]
def mixrot(a,b,t):
 if t<=0:return a
 if t>=1:return b
 r=a.T@b;v=np.array([r[2,1]-r[1,2],r[0,2]-r[2,0],r[1,0]-r[0,1]])
 theta=np.arctan2(np.linalg.norm(v),np.trace(r)-1)
 x,y,z=unit(v);K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return a@(I+sin(t*theta)*K+(1-cos(t*theta))*K@K)
def feet():return {j:(A.p['foot'+j],A.r['foot'+j],Rz(s*6)@-Y) for j,s in sides.items()}
def height(x,y,targets,hip=I):
 H=99
 for j,s in sides.items():
  d=targets[j][0]-hip@(s*.126*X)-V(x,y,0)
  H=min(H,d[2]+sqrt(max(0,2.2007**2-d[0]**2-d[1]**2)))
 return H
def body(h,hip,spine,chest,head,targets,swing=0,fwd=0):
 f=Pose();f.body(h,hip,spine,chest,head,swing)
 f.r['bob1']=Ry(swing)@Rx(fwd);f.add('bob2',Ry(.84*swing)@Rx(.9*fwd))
 for j,args in targets.items():
  f.leg(j,*args)
  # Use the oriented knee hinge through deep flexion. Projecting the pole
  # separately onto the calf would reverse its roll past ninety degrees.
  ankle,_,pole=args
  hinge=np.cross(ankle-f.p['leg'+j],pole)
  for n,m in [('leg','shin'),('shin','foot')]:
   f.r[n+j]=basis(f.p[m+j]-f.p[n+j],hinge)@basis(B(m+j)-B(n+j),-X).T
 f.holds={}
 return f
def staff(f,angle=0,out=0):
 C=f.r['chest']
 f.r['staff']=C@Rx(angle)
 f.p['staff']=f.p['chest']+C@V(0,.278+out,.41)-f.r['staff']@(Z*1.585)
def armorigin(f,j,lift=0,reach=0):
 s=sides[j];n='shoulder'+j;C=f.r['chest']
 return f.p['chest']+C@(B(n)-B('chest')+Rz(-s*reach)@Ry(-s*lift)@(B('arm'+j)-B(n)))
LL=np.linalg.norm(A.p['handL']-A.p['armL'])
def free(f,lean,sway=-1.6,out=0,bend=0,curl=0,thumb=0,reach=0,lift=0,turn=0):
 a=armorigin(f,'L',lift,reach)
 d=Rz(turn)@Ry(lean-8.8-out)@Rx(sway)@-Z
 f.arm('L',a+d*(LL-bend),None,Rz(turn)@V(.11,1,.04),6+2*sin(-9*2*pi/120)+curl,3+1.5*sin(-7*2*pi/120)+thumb,lift,reach)
P=V(-.47,.22,-1)
def rule(f,base,bar,height,opening=0,pole=P,lift=0,reach=7,j='R'):
 f.add('ruler',bar,base)
 f.grip(j,base+bar[:,2]*height,bar,pole,opening,lift,reach)
 f.holds[j]=height
def linger(up):
 return (U,0.,0.,3.17) if up else (A,9.,.316,3.275)
def gaze(up,yaw=0,pitch=0,tilt=0):
 return Ry(tilt)@(U if up else A).r['head']@Rz(yaw)@Rx(pitch)
def watch(n,t):
 up=n.startswith('up-');d,lean,x,hh=linger(up)
 N=lengths[n];T=feet();long=n.endswith('1');look=n.endswith('2')
 a=b=c=back=load=yaw=side=nod=rock=0
 if long:
  # Two measured steps away and two back, studs fixed between steps.
  for j,w,z in [('L',17,91),('R',31,77)]:
   s=sides[j];p,r,pole=T[j];offset=e(t,w,w+13)-e(t,z,z+13)
   phase=max(0,min(1,(t-w)/13),min(1,(t-z)/13))
   h=sum(sin(pi*max(0,min(1,(t-i)/13)))**2 for i in (w,z))
   toe=(sin(2*pi*phase)*h*15)*(1 if t<65 else -1)
   T[j]=(p+.62*offset*Y+.158*h*Z+X*.042*s*h,r@Rx(toe),pole)
  back=k(t,(11,0),(19,.055),(29,.298),(40,.59),(47,.65),(69,.626),(77,.566),(91,.29),(104,.017),(111,-.015),(119,0))
  side=k(t,(10,0),(19,-.082),(35,.076),(49,0),(72,0),(83,.071),(97,-.075),(112,0))
  load=k(t,(12,0),(19,.042),(26,.018),(31,.035),(39,.014),(45,.035),(52,.004),(72,.006),(80,.043),(87,.02),(94,.036),(103,.021),(108,.031),(118,0))
  yaw=k(t,(2,0),(13,-54),(20,-51),(38,-48),(48,-32),(54,-29),(60,-31),(68,-53),(78,-50),(91,-40),(106,-38),(116,1.8),(122,0))
  nod=k(t,(2,0),(9,-19),(15,-32),(29,-26),(41,-29),(50,-6),(54,-7),(68,-31),(74,-30),(87,-9),(98,-6),(111,-4),(117,1),(122,0))
  nod+=k(t,(53,0),(55,2.4),(57,-.8),(59,1.7),(62,0))
  a=k(t,(13,0),(26,.18),(32,.16),(44,1.02),(51,1),(61,.95),(68,1.03),(73,1),(87,.34),(102,.21),(111,0),(121,0))
  b=k(t,(16,0),(32,.17),(45,1),(58,.92),(70,1.06),(79,.70),(98,.16),(114,0))
  c=k(t,(8,0),(21,.61),(36,.68),(47,1),(63,.91),(75,1),(88,.53),(102,.39),(118,0))
  rock=k(t,(16,0),(24,3),(33,-2.2),(43,1.5),(55,-.6),(69,.15),(80,-2),(93,2.6),(104,-1.8),(112,.9),(121,0))
 elif look:
  yaw=k(t,(1,0),(13,-55),(23,-52),(37,-32),(49,-29),(56,-30),(71,2),(77,0))
  nod=k(t,(1,0),(11,-30),(22,-27),(30,-29),(42,-2),(50,7),(55,5),(66,-2),(77,0))
  c=k(t,(6,0),(19,.65),(26,.62),(41,1),(53,.95),(71,-.05),(77,0))
  a=k(t,(12,0),(24,.12),(36,.71),(49,.69),(54,.66),(67,.08),(71,0))
  b=k(t,(16,0),(36,.63),(51,.51),(69,0))
  rock=k(t,(8,0),(19,-2),(34,1.3),(45,-1),(58,.9),(68,-.5),(76,0))
 else:
  yaw=k(t,(1,0),(10,-49),(14,-54),(21,-52),(31,3),(38,0))
  nod=k(t,(2,0),(12,-25),(20,-24),(30,6),(34,3),(38,0))
  f=idle('idle2' if up else 'idle',0);f.holds={'R':hh}
  head=gaze(up,yaw,nod,3*e(t,7,14)*(1-e(t,23,31)))
  f.add('neck',basis(f.r['chest'][:,0]+head[:,0],f.r['chest'][:,1]+head[:,1]));f.add('head',head)
  return f
 H=height(x+side,back,T)-(.001 if up else .003)-load
 C=Ry(lean)@Rz(-16*c)
 f=body(V(x+side,back,H),I,Ry(lean)@Rz(-7*c),C,gaze(up,yaw,nod,c*3),T,rock*.74,rock*.33)
 # Tilt the far end against an imagined sightline. The eye, shoulder and grip lead in turn.
 bar=Ry(-15*b)@Rx(9*b)@Rz(-6-8*b)
 gr=d.p['ruler']+hh*Z+Y*back+V(-.14*a+.41*b,-.72*a+.07*b,.73*a+.14*b)
 base=gr-bar[:,2]*hh
 rule(f,base,bar,hh,0,P+V(-.18*a,.19*a,0),15*a,7+12*a)
 if long:
  staff(f,k(t,(2,0),(13,-2),(26,-1.2),(40,-2.5),(49,1),(55,.2),(65,-2.6),(75,-2),(89,2),(110,0)),
   k(t,(2,0),(12,.049),(21,.069),(39,.086),(45,.057),(52,.007),(58,.025),(65,.087),(71,.088),(77,.079),(85,.012),(99,.003),(116,0)))
 else:
  staff(f,-2.1*e(t,1,15)*(1-e(t,33,43)),k(t,(1,0),(11,.052),(24,.059),(31,.081),(38,.037),(44,0)))
 arm=k(t,(11,0),(25,1),(39,-.28),(55,.2),(73,.12),(87,-.87),(101,.71),(112,-.22),(122,0)) if long else -.24*c
 free(f,lean,-1.6+arm*17+a*6,5*c+arm*3,.042*c,10*a,6*a,turn=-6*c)
 q=9*(e(t,16,29)-e(t,32,45)-e(t,77,90)+e(t,92,105)) if long else 0.
 f.cloth([1-abs(q)*1.5,-1+abs(q)*1.6,q,-q],.15+abs(q)*.33,lean+side*18,rock*.44)
 return f
def tremor(n,t):
 up=n.startswith('up-');d,lean,x,hh=linger(up)
 def impulse(dt):
  return k(t-dt,(1,0),(2,-.69),(3,1),(5,-.58),(7,.28),(9,-.13),(12,0))
 a=impulse(0);b=impulse(1);c=impulse(2)
 T=feet();dx=x+.022*b
 f=body(V(dx,.021*b,height(dx,.021*b,T)-(.001 if up else .003)-.022*abs(c)),Rx(-1.5*b),Ry(lean)@Rx(-4*b),Ry(lean)@Rz(6*a)@Rx(-6*a),gaze(up,-6*b,8*c),T,k(t,(1,0),(4,-6),(8,8),(12,-3),(14,0)),k(t,(1,0),(4,-6),(9,1.25),(14,0)))
 rule(f,d.p['ruler'],d.r['ruler'],hh+.023*c,0,P,2*b)
 free(f,lean,-1.6+5*c,4*abs(b),.06*abs(b),13*abs(c),5*abs(c))
 staff(f,5*a,.032*abs(a))
 f.cloth([1-4*c,-1+2*c,3*c,3*c],.15+abs(c)*1.7,lean,3*impulse(2.5))
 return f
def stand(t):
 T=feet()
 # Each detent engages a fraction later and rings once.
 def lock(a,b):
  return k(t,(a,0),(lerp(a,b,.43),.34),(lerp(a,b,.57),.39),(b-3,1.024),(b,1))
 lower=lock(33,55);hip=lock(39,61);mid=lock(47,70);top=lock(55,76);crown=lock(62,81)
 breath=k(t,(81,0),(90,1),(94,.84),(101,0))
 x=.316*(1-lower);load=k(t,(32,0),(39,.032),(46,.027),(54,.046),(62,.026),(72,.007),(80,.001),(88,0),(94,.0007),(101,0))
 H=height(x,0,T)-lerp(.003,.001,hip)-load
 yaw=k(t,(1,0),(7,9),(17,-4),(24,2),(31,1),(41,-48),(48,-45),(59,-53),(65,-51),(78,2),(84,0))
 nod=k(t,(1,0),(12,26),(28,27),(37,16),(47,-17),(55,-13),(63,-31),(69,-28),(78,2),(83,0),(90,-3),(101,0))
 swing=k(t,(1,0),(6,-13),(16,7),(24,-2),(30,0),(45,0),(54,2),(62,-1),(72,.65),(81,0))
 C=Ry(9*(1-top))@Rz(-4*abs(yaw)/51)@Rx(-.5*breath)
 f=body(V(x,0,H),Rx(k(t,(35,0),(46,-4),(56,-2),(66,0))),Ry(9*(1-mid)),C,mixrot(A.r['head'],U.r['head'],crown)@Rz(yaw)@Rx(nod),T,swing)
 move=lock(47,69);l=e(t,49,54)-e(t,62,68)
 rule(f,lerp(A.p['ruler'],U.p['ruler'],move)+Z*.064*l,Rz(-6),3.275-.105*lock(54,74)+.019*breath,0,P,4*breath,7)
 free(f,9*(1-lock(59,79)),-1.6+1.7*l+1.3*breath,2.2*l+1.2*breath,.021*l,4*l,1.6*l,lift=5.5*breath)
 staff(f,-2*e(t,47,59)*(1-e(t,69,78)),.068*e(t,49,59)*(1-e(t,70,77)))
 f.cloth([1,-1,0,0],.15,9*(1-lock(37,60)),.7*breath)
 return f

def held(f,j,hh,blend,pole,lift=0,reach=7,opening=0):
 """Approach the blade from the outside, then fold the fingers round it."""
 s=sides[j];bar=f.r['ruler'];ctr=f.p['ruler']+bar[:,2]*hh
 if blend>=1:
  f.grip(j,ctr,bar,pole,opening,lift,reach);f.holds[j]=hh
 elif blend>0:
  H=bar@Rx(-90)@Ry(s*20);w=ctr+bar@V(s*.163,.156,0)
  orig=f.p['hand'+j];Q=f.r['hand'+j]
  hump=4*blend*(1-blend)
  reach0=f.r['chest'].T@f.r['shoulder'+j]
  arm=f.p['fore'+j]-f.p['arm'+j];axis=unit(orig-f.p['arm'+j])
  old=unit(arm-axis*(axis@arm))
  r0=-s*np.degrees(np.arctan2(reach0[1,0],reach0[0,0]))
  l0=s*np.degrees(np.arcsin(np.clip(reach0[2,0],-1,1)))
  f.arm(j,lerp(orig,w,blend)+bar@V(s*.32,.095-.27*blend**3,0)*hump,mixrot(Q,H,blend),lerp(old,unit(pole),blend),lerp(13,68-opening,blend)-52*hump,lerp(6,49-.19*opening,blend),lerp(l0,lift,blend),lerp(r0,reach,blend))
def brace(n,t):
 up=n.startswith('up');d,lean,x,hh=linger(up)
 s=-1 if up else 1;strike='R' if up else 'L';hold='L' if up else 'R'
 T=feet()
 def weight(u,begin,end,depth=35):
  return k(u,(1,begin),(10,-10.4),(13,-12),(23.5,-12.6),(25,-12.3),(26,-10.9),(30.75,depth),(36,depth-.55),(41,depth-1.5),(49,22.5),(52,22.1),(60,13.5),(63,13.25),(72,end-.85),(77,end))
 angle=s*weight(t-.7,lean*s,lean*s)
 # Roll through the hips, then catch on the outside edge of the supporting foot.
 dx=s*2.105*sin(radians(weight(t,np.degrees(np.arcsin(x*s/2.105)),np.degrees(np.arcsin(x*s/2.105)),35.35)))
 hip=Ry(s*weight(t-.3,0,0,34)*.96)
 crouch=k(t,(1,0),(9,.023),(15,.013),(24,.016),(30,.053),(35,.11),(40,.116),(49,.053),(53,.068),(61,.022),(64,.03),(74,0))
 y=-k(t,(1,0),(14,.054),(24,.067),(32,.246),(37,.29),(48,.23),(62,.137),(75,0))
 H=height(dx,y,T,hip)-(.001 if up else .003)-crouch
 twist=s*k(t,(1,0),(13,13),(23,14.2),(31,-8),(36,-7),(45,10),(51,7),(57,-4),(68,0))
 forward=k(t,(1,0),(12,4),(24,4.6),(32,11),(37,15),(54,8),(71,0))
 C=Ry(angle)@Rx(forward)@Rz(twist)
 yaw=s*k(t,(1,0),(9,38),(22,41),(31,28),(36,12),(43,-22),(59,-17),(72,2),(77,0))
 pitch=k(t,(1,0),(12,11),(22,12),(31,9),(37,26),(44,31),(58,21),(72,-2),(77,0))
 f=body(V(dx,y,H),hip,Ry(s*weight(t-.37,lean*s,lean*s))@Rx(forward*.42),C,gaze(up,yaw,pitch,s*weight(t-1.1,lean*s,lean*s)-lean),T,s*k(t,(1,0),(10,-8),(18,3),(25,-1),(31,14),(39,-11),(47,6),(56,-4),(66,2),(76,0)),k(t,(24,0),(31,5),(40,-4),(49,2),(59,-1),(70,0)))
 f.cloth([1-forward*.58,-1+forward*.5,0,0],.15+crouch*39,s*weight(t-.88,lean*s,lean*s,33),-forward*.36)
 # The bearing hand catches low, the striking arm winds into a distinctive pointed elbow.
 xx=k(t,(1,d.p['ruler'][0]*s),(10,-.91),(14,-.92),(24,-.94),(26,-.8),(33,1.14),(60,1.14),(64,.77),(73,d.p['ruler'][0]*s-.04),(77,d.p['ruler'][0]*s))
 yy=k(t,(1,-.667),(9,-1.0),(14,-1.005),(24,-1.02),(33,-1.48),(60,-1.48),(71,-.75),(77,-.667))
 zz=k(t,(1,0),(9,.23),(16,.22),(24,.211),(28,.266),(33,0),(60,0),(66,.128),(74,0))
 bar=Ry(s*k(t,(2,0),(14,-6),(24,-6.6),(31,6),(36,6.8),(42,9),(49,1.6),(59,-8),(64,-3),(67,-1.3),(76,0)))@Rz(-6-s*10*e(t,33,40)*(1-e(t,45,53))-s*18*e(t,54,64)*(1-e(t,66,75)))
 # compensate for banking about the foot of the rule
 base=V(s*xx,yy,zz+abs(bar[2,0])*.12)
 if up:
  base[0]-=.57*e(t,2,7)*(1-e(t,8,14))
  base[1]-=.27*e(t,1,6)*(1-e(t,9,14))
 f.add('ruler',bar,base)
 low=k(t,(1,hh),(11,3.13),(23,3.12),(32,2.43),(37,2.37),(44,2.37),(51,3.45),(56,3.43),(63,3.40),(72,hh),(77,hh))
 high=k(t,(1,hh),(13,3.69),(24,3.68),(31,2.91),(40,2.895),(49,2.89),(55,2.96),(61,3.82),(66,3.91),(73,hh))
 mainpole=lerp(P,V(-s*.64,.46,-1),e(t,1,13)*(1-e(t,64,77)))
 brace_in=e(t,23,32)*(1-e(t,45,55))
 mainpole=lerp(mainpole,V(-s*1.25,-.28,-.18),brace_in)
 carry=(e(t,1,8)-e(t,64,75)) if up else 1.
 if up:
  mainpole=lerp(V(.88,.45,-.63),mainpole,e(t,8,15)*(1-e(t,63,69)))
  free(f,angle,-1.6,9*carry,.032*carry)
 opening=k(t,(44,0),(46,43),(49,34),(52,0))
 held(f,hold,low,carry,mainpole,0,7+10*e(t,16,30)*(1-e(t,60,73)),opening)
 # Load the elbow, carry the blow on the flank, then climb above the other fist.
 wing=k(t,(1,0),(11,.89),(16,1),(24,.96),(31,1.13),(38,.97),(48,.64),(61,.37),(76,0))
 fire=k(t,(24,0),(27,.15),(31,1),(35,.93),(42,.45),(50,0))
 D=armorigin(f,strike,6*wing-17*e(t,23,29)*(1-e(t,37,41)),7*wing+3*fire)
 local=V(.092*wing+.116*fire,-.62-.12*wing-.18*fire,-.92+.29*wing+.24*fire)
 w=D+Ry(angle)@V(local[0]*s,local[1],local[2])
 pole=V(s*(1.15-.17*fire),.32,-.32+.52*wing-.055*fire+.21*e(t,26,29)*(1-e(t,29,32)))
 f.arm(strike,w,None,pole,36,22,6*wing-17*e(t,23,29)*(1-e(t,37,41)),7*wing+3*fire)
 if not up:
  wr=f.p['handL'];ang=f.r['handL'];mix=e(t,2,15)-e(t,63,76)
  if mix<1:
   free(f,angle,-1.6-6*mix,5*mix,.15*mix)
   if mix>0:
    f.arm('L',lerp(f.p['handL'],wr,mix),mixrot(f.r['handL'],ang,mix),lerp(V(.11,1,.04),pole,mix),5+31*mix,2+20*mix,6*wing*mix,7*wing*mix)
 other=e(t,33,42)
 if up:other+=1-e(t,8,14)
 else:other-=e(t,61,69)
 held(f,strike,high,other,lerp(P,V(s*1.1,.1,-1.1),e(t,16,31)*(1-e(t,60,75))),-10*brace_in,7+(11+8*e(t,49,58))*e(t,15,27)*(1-e(t,59,75)),k(t,(53,0),(56,41),(59,24),(61,0)))
 # Alternating catches have a true release. The unloaded hand clears the other fist.
 for j,beg,end in ((hold,44,52),(strike,53,61)):
  if beg<t<end:
   swing=4*e(t,beg,end)*(1-e(t,beg,end))
   wrist=f.p['hand'+j]+bar@V(sides[j]*.19,.068,0)*swing
   cl=f.r['chest'].T@f.r['shoulder'+j]
   lift=sides[j]*np.degrees(np.arcsin(cl[2,0]))
   reach=-sides[j]*np.degrees(np.arctan2(cl[1,0],cl[0,0]))
   pole=f.p['fore'+j]-(f.p['arm'+j]+f.p['hand'+j])*.5
   f.arm(j,wrist,f.r['hand'+j],pole,68-54*swing,49-28*swing,lift,reach)
   f.holds.pop(j,None)
 return f

def fold(n,t):
 # Independent time maps for bearing, elbow, head and coat on the way up.
 up=n=='up-rise';d,lean,x,hh=linger(up)
 ascent=n.endswith('rise');blade=n=='killed'
 if ascent:
  u=k(t,(1,90),(8,68),(20,49),(30,26),(41,0))
 elif blade:u=90
 else:u=t
 T=feet()
 # Free boot reaches out to catch him. Right foot picks up before turning onto the toe.
 footL=e(u,13,43);footR=e(u,43,65)
 for j,w,z,h,l,pt,r,pole in [('L',13,43,.246,footL,V(.66,-1.49,.14),Rz(22),V(.64,-1,.15)),('R',43,65,.16,footR,V(-.245,.088,.324),Rx(85)@Rz(-7),V(-.16,-1,-1))]:
  a,b,c=T[j]
  lift=sin(pi*min(1,max(0,(u-w)/(z-w))))**2
  T[j]=(lerp(a,pt,l)+Z*h*lift+X*sides[j]*.073*lift,mixrot(b,r,l)@Rx((-6 if j=='L' else 0)*lift),lerp(c,pole,l))
 a=e(u,18,66);b=e(u,32,72);c=e(u,43,79)
 dx=k(u,(1,x),(13,x-.099),(27,.06),(43,.207),(51,.182),(62,.012),(75,.03))
 y=k(u,(1,0),(16,-.081),(38,-.234),(52,-.277),(68,-.245))
 z=k(u,(1,d.p['hips'][2]),(12,2.274),(25,2.09),(41,1.72),(51,1.37),(64,.904),(69,.857),(76,.869),(84,.857))
 hip=Rx(k(u,(1,0),(16,-4),(42,-16),(52,-12),(65,7),(72,8),(86,7)))
 z=min(z,height(dx,y,T,hip)-.0007)
 h=V(dx,y,z)
 thrust=k(t,(15,0),(17,.07),(19,1),(22,.63),(27,.74),(31.5,.72),(35,-.29),(40,.09),(48,0)) if blade else 0.
 see=k(t,(1,0),(13,.23),(20,.4),(29,1),(33,.92),(42,.62),(52,0)) if blade else 0.
 heave=k(t,(1,0),(6,1),(21,.35),(38,0)) if ascent else 0.
 roll=lerp(lean,9,e(u,9,54))
 spine=Ry(lerp(lean,6,a))@Rx(k(u,(1,0),(19,6),(38,26),(51,32),(67,62),(71,63),(82,62))-4*thrust-2*heave)
 C=Ry(roll)@Rx(k(u,(1,0),(24,3),(41,18),(53,26),(67,62),(74,77),(79,75),(86,76))-6*thrust-5*heave)
 head=mixrot(d.r['head'],Ry(9)@Rx(51),e(u,16,79))@Rz(k(u,(4,0),(18,-8),(51,6),(78,0))-27*see)@Rx(k(u,(1,0),(12,-7),(33,7),(56,0),(74,13),(88,0))-13*see-8*thrust-8*heave)
 sw=k(u,(1,0),(12,5),(25,-5),(37,3),(50,-4),(62,5),(72,-3),(81,1),(89,0))
 lag=k(u,(1,0),(21,2),(38,-3),(54,5),(66,8),(73,-10),(81,4),(89,0))
 if blade:
  sw=k(t,(12,0),(21,8),(29,-4),(37,6),(45,-3),(53,0))
  lag=k(t,(16,0),(21,-12),(29,5),(36,10),(42,-5),(49,2),(53,0))
 if ascent:lag*=-.9
 f=body(h,hip,spine,C,head,T,sw,lag)
 # Right hand slides down the fixed rule. Left arm flares clear of the raised knee.
 base=lerp(d.p['ruler'],A.p['ruler'],e(u,11,41));bar=Rz(-6)
 hh=k(u,(1,hh),(16,hh+.012),(30,3.07),(39,2.82),(48,2.16),(57,1.45),(68,.967),(75,.936),(89,.959))+.051*thrust+.098*heave
 release=e(u,28,61)
 if release==0:
  rule(f,base,bar,hh,0,lerp(P,V(-.46,.92,-.25),e(u,15,28)))
 else:
  f.add('ruler',bar,base)
  # Roll off the rear corner and slide the palm along the narrow outside bevel.
  q=4*release*(1-release)
  wrist=base+bar@V(-.163-.037*release,.156*(1-release),hh)
  wrist+=V(k(u,(28,0),(32,-.28),(36,-.072),(43,.535),(51,.56),(56,.12),(59,-.031),(61,0)),k(u,(28,0),(31,.017),(35,.423),(38,.48),(43,.146),(49,-.735),(54,-.789),(61,0)),k(u,(28,0),(36,-.45),(44,-.842),(51,-.584),(61,0)))
  hand=bar@Rx(k(u,(28,-90),(36,-48),(44,-25),(51,-21),(61,0)))@Ry(-20-8*release)
  pole=lerp(V(-.46,.92,-.25),V(-.51,1,-.36),e(u,32,44))
  pole=lerp(pole,V(-1,-.63,.055),e(u,51,59))
  f.arm('R',wrist,hand,pole,68-84*release-27*q-39*e(u,28,33)*(1-e(u,34,42)),49-72*release-23*q,0,7-15*release+16*e(u,37,44)*(1-e(u,53,59)))
  if release==1:f.edge=True
 start=armorigin(f,'L');g=e(u,14,69)
 reach=4*g;lift=2*g
 w=start+Ry(lean-8.8)@Rx(-1.6)@(-Z*LL)
 hand=d.r['handL']
 palm=Rx(-90)@Rz(-90)@Ry(20)
 # The heel of the palm touches first, fingers uncurl against the floor.
 target=V(.415,-1.52,.064)-.096*Y*e(u,56,71)
 travel=k(u,(1,0),(17,.14),(29,.5),(43,.55),(56,.81),(70,1))
 off=k(u,(1,0),(19,.074),(31,.41),(39,.08),(49,-.142),(56,-.08),(68,0))
 w=lerp(w,target,travel)+V(off,-.72*max(0,off)-.39*sin(pi*travel),.26*abs(off))
 origin=armorigin(f,'L',lift,reach)
 w=origin+unit(w-origin)*min(np.linalg.norm(w-origin),LL-.105*abs(off)-.27*sin(pi*travel))
 f.arm('L',w,mixrot(hand,palm,e(u,29,70)),V(.11-.127*g-.048*e(u,47,53)+.022*heave*(1-e(u,58,64)),1-.65*g,.04),lerp(6+2*sin(-9*2*pi/120),-6,g),lerp(3+1.5*sin(-7*2*pi/120),-43,g),lift,reach)
 # Hem follows the lifted thigh, the back panel settles over the trailing calf.
 flap=k(u,(5,0),(24,.26),(39,.49),(51,.64),(68,1),(78,.97),(89,1))
 f.cloth([1-84*flap,-1+39*a,-78*flap,36*a],.15+15*a,lean*(1-a)-11*flap-4*e(u,14,24)*(1-e(u,32,44)))
 for j,da,db in [('F',46,-14),('L',30,-24),('B',71,0),('R',76,21)]:
  name='coat'+j
  f.add(name+'2',mixrot(f.r[name+'2'],Ry(db)@Rx(da),b))
 staff(f,k(u,(1,0),(18,2.3),(30,6.1),(38,6),(50,4.6),(55,5.4),(62,3),(66,0),(73,-3.8),(78,-3.5),(86,-8))-4*see-1.5*heave,
  k(u,(1,0),(14,.006),(30,.009),(46,.005),(57,.008),(62,.016),(67,.012),(73,.035),(78,.038),(86,.061))+.062*see+.038*heave+.016*thrust)
 return f

def die(t):
 # The last inspection. Set the foot of the rule gently, sight high, listen to the weight.
 if t<74:
  T=feet()
  a=e(t,2,23);b=e(t,8,28);c=e(t,13,31)
  x=.316*(1-a);dip=k(t,(1,0),(10,.041),(15,.035),(22,0))
  z=height(x,0,T)-lerp(.003,.001,a)-dip
  yaw=k(t,(1,0),(14,-38),(22,-46),(29,-49),(38,-63),(44,-62),(56,1),(65,3),(73,0))
  pitch=k(t,(1,0),(12,6),(20,17),(26,12),(38,-28),(43,-27),(57,25),(64,26),(67,21),(69,24),(71,20),(74,23))
  head=mixrot(A.r['head'],U.r['head'],c)@Rz(yaw)@Rx(pitch)
  f=body(V(x,0,z),I,Ry(9*(1-b)),Ry(9*(1-c)),head,T,k(t,(1,0),(13,5),(22,-4),(33,2),(45,-.8),(54,0)))
  f.cloth([1,-1,0,0],.15,9*(1-e(t,4,26)))
  free(f,9*(1-c),-1.6+3*(b-c),1.3*(b-c))
  slide=e(t,9,28)
  rule(f,lerp(A.p['ruler'],V(-.831,-.27,0),slide)+Z*k(t,(5,0),(16,.19),(25,.047),(29,0)),Rz(-6*(1-slide)),k(t,(1,3.275),(14,3.36),(29,3.07),(47,3.091),(61,2.99),(73,2.95)),k(t,(64,0),(70,.3),(71,.65),(72,32),(73,33)))
  return f
 # Lower the knees symmetrically, then unroll only after both knees have accepted the weight.
 T=feet()
 roll=k(t,(76,0),(88,37),(101,86),(112,92),(125,129),(136,148))
 thigh=k(t,(74,0),(86,26),(98,41),(104,37),(114,10),(123,-48),(134,-86))
 knee=.063
 # Integrate the arc of the boot over each corner of the actual toe profile.
 profile=np.array([[-.305480,-.139930],[-.307457,-.102907],[-.299469,-.071837],[-.269596,-.050837]])
 dist=0.;prev=0.
 for i,v in enumerate(profile):
  if i+1==len(profile):a=roll
  else:
   dy,dz=profile[i+1]-v
   a=min(roll,np.degrees(np.arctan2(dz,-dy)))
  dist+=(Rx(prev)[1,1:]-Rx(a)[1,1:])@v
  if a==roll:break
  prev=a
 boot=Rx(roll);ank=max(.14 if roll<1 else 0,-min(profile@boot[2,1:]))
 # With knees down the boots lift clear and draw together under the hem.
 unload=e(t,99,112)*(1-e(t,125,135))
 ank+=.082*unload
 gather=e(t,103,120)
 dist=lerp(dist,-.55,gather)
 K=V(0,dist,ank)
 beta=k(t,(74,0),(81,23),(91,62),(101,101))
 zK=max(knee,ank+1.100437*cos(radians(beta)))
 zK+=.042*e(t,118,136)
 if t>=100:
  zK=k(t,(100,.1227),(101,.101),(104,.095),(109,.076),(113,.061),(118,.064),(124,.074),(128,.081),(136,.105))
 yK=dist-sqrt(max(0,1.100437**2-(zK-ank)**2))
 center=V(0,yK+1.1*sin(radians(thigh)),zK+1.1*cos(radians(thigh)))
 w=e(t,74,96)
 center=lerp(U.p['hips'],center,e(t,74,81))
 for j,s in sides.items():
  p,r,pole=T[j]
  T[j]=lerp(V(s*.151,s*.052,ank)+r@(Y*dist),K+X*s*.151,gather),mixrot(r,I,gather)@boot,lerp(pole,V(.015*s,-1,-1.8),w)
 center[2]=min(center[2],height(*center[:2],T)-.0006)
 H=k(t,(76,0),(88,-7),(102,13),(111,45),(121,71),(135,87))
 S=k(t,(80,0),(89,12),(103,42),(112,63),(127,81),(137,87))
 C=k(t,(84,0),(97,21),(109,61),(120,69),(129,75),(138,89))
 pitch=k(t,(74,29.6),(85,21),(98,36),(112,53),(120,60),(134,83),(139,95))
 yaw=k(t,(109,0),(121,13),(136,56),(141,59))
 f=body(center,Rx(H),Rx(S),Rx(C),Rx(pitch)@Rz(yaw),T)
 # Pendulum trails the moving hook until the floor turns its line back underneath him.
 anchor=f.p['bob1'][2]
 ang=k(t,(76,0),(88,-5),(101,5),(112,-6),(121,6),(132,0))
 def blocked(z,L):
  return np.degrees(np.arccos(min(1,max(-.10,(z-.057)/L))))
 br=Rz(-69*e(t,120,132))
 f.r['bob1']=br@Rx(max(ang,blocked(anchor,.795)))
 f.add('bob2',br@Rx(max(.8*ang,blocked(anchor,.795))))
 fall=k(t,(132,0),(138,2),(144,10),(149,27),(153,57),(156,90))
 bar=Rx(fall);base=V(-.831,-.27-.03*(1-cos(radians(fall))),.03*sin(radians(fall)))
 f.add('ruler',bar,base)
 # Hands track just outside the knees. Palms land lengthwise at the seams of the coat.
 for j,s in sides.items():
  a=armorigin(f,j)
  reach=e(t,80,108)
  hang=V(s*.244,-.041,-1.445)
  if j=='R':hang=V(-.08-.232*e(t,86,97),.14-.417*e(t,84,95),-1.392)
  final=V(.414*s,center[1]+.174,.093)
  arcY=k(t,(80,0),(98,-.47),(107,-.88),(115,-.39),(126,.04),(137,0))
  aim=a+hang+V(s*.18*reach,arcY,0)
  aim[2]=max(.38,aim[2]+.17*reach)
  aim=lerp(aim,final,e(t,111,136))
  goal=a+unit(aim-a)*min(np.linalg.norm(aim-a),1.463)
  pole=V(.30*s,.9,-.03)
  pole=lerp(pole,V(.45*s,.38,.68),e(t,96,127))
  endhand=Rx(90)@Rz(90*s)@Ry(20*s)
  Q=mixrot(U.r['handL'] if s>0 else Rx(-14)@Ry(-24),endhand,e(t,99,130))
  f.arm(j,goal,Q,pole,lerp(5,-7,e(t,96,127)),lerp(2,-32,e(t,96,127)))
  if s<0:
   released=e(t,74,84)
   if released<1:
    q=4*released*(1-released)
    hand=mixrot(Rx(-90)@Ry(-20),Q,released)
    w=lerp(base+V(-.163,.156,2.95),goal,released)+V(-.385,.241,.014)*q
    f.arm(j,w,hand,lerp(P,pole,released)-.12*q*X+1.42*q*Y,35-30*e(t,74,79),42.73-40.73*released,0,7*(1-released))
    if t==74:f.holds[j]=2.95
  elif t<81:
   q=e(t,74,81);wrist=f.p['handL']
   f.arm('L',lerp(a+U.p['handL']-U.p['armL'],wrist,q),Q,lerp(V(.11,1,.04),pole,q),5,2)
 # Split vents fan around the shins, fold back, and settle as a narrow stroke.
 fan=e(t,77,100)*(1-e(t,106,135))
 fa=k(t,(77,1),(95,-55),(101,-67),(112,-39),(122,41),(132,98),(137,98))
 sa=k(t,(77,0),(94,-30),(101,-40),(112,-9),(122,57),(132,91),(138,89))
 ba=k(t,(77,-1),(97,43),(111,51),(126,83),(138,90))
 f.cloth([fa,ba,sa,sa],.15+20*fan)
 for j,rot in [('F',k(t,(80,1),(94,16),(103,45),(112,62),(118,82),(127,95),(136,98))),('B',k(t,(81,-1),(101,84),(114,82),(138,91))),('L',k(t,(80,0),(94,47),(104,81),(114,81),(133,91))),('R',k(t,(80,0),(94,47),(104,81),(114,81),(133,91)))]:
  f.add('coat'+j+'2',Ry(-sides.get(j,0)*16*fan)@Rx(rot))
 # Roll the back scale about its mount as the spine curls under the head.
 staff(f,k(t,(78,0),(88,3.85),(95,4),(101,2.5),(106,-.25),(110,-1.7),(116,-1.1),(122,2.1),(129,5.2),(132,4.1),(138,0)),
   k(t,(78,0),(89,.009),(99,.008),(106,.017),(111,.027),(117,.042),(123,.047),(126,.046),(130,.021),(133,.009),(138,0)))
 return f

def pose(n,t):
 if 'look' in n:f=watch(n,t)
 elif 'hurt' in n:f=tremor(n,t)
 elif 'brace' in n:f=brace(n,t)
 elif n=='stand':f=stand(t)
 elif n=='die':f=die(t)
 else:f=fold(n,t)
 return f


def times_for(n):
 # Engine clock is 30 Hz. Subdivide the fastest arcs so linear interpolation
 # also preserves the planted feet and the closed hand between tick marks.
 times=set(range(lengths[n]+1))
 if 'brace' in n:
  times.update(np.arange(25,32,.25))
 if n=='up-brace2':
  times.update(np.arange(3,14,.5))
  times.update(np.arange(63,73,.5))
 return np.array(sorted(times),dtype=float)
