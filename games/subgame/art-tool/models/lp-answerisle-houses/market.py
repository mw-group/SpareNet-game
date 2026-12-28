from form import *
from cottages import bench
def shed():
 begin()
 # pent roof with curved side gutters
 w=1.086;front=.754;back=-.967
 def floor(x,y):return 1.786+y*.205
 def joint(P,x1,x2,side=False):
  a,b=x1,x2
  # band beneath eaves
  def roof(x):return floor(*P(x,0)[:2])
  for k in [1,-1]:
   q=a if k==1 else b;r=q+.134*k
   Q(P(q,.01),P(q,roof(q)-.114),P(r,roof(r)-.114),P(r,.01),'dark')
  a+=.134;b-=.134
  if side:
   H=roof(a)-.114;K=roof(b)-.114
   Q(P(a,H),P(b,H),P(b,.165),P(a,.165),'boards')
   if K>H+.01:
    face([P(a,H),P(b,K),P(b,H)],'beam',[(0,1),(1,0),(1,1)])
  else:
   # Sliding jamb return and a recessed open tool cupboard
   Q(P(a,roof(a)-.114),P(b,roof(b)-.114),P(b,1.684),P(a,1.684),'table')
   Q(P(a,1.684),P(-.438,1.684),P(-.438,.165),P(a,.165),tile('boards',.02,.03,.26,.54))
   Q(P(.659,1.684),P(b,1.684),P(b,.165),P(.659,.165),tile('boards',.814,.39,.99,.93))
   Q(P(-.438,1.684),P(.659,1.684),P(.659,1.647),P(-.438,1.647),'dark')
  Q(P(a,.165),P(b,.165),P(b,.01),P(a,.01),'beam')
  for i,j in [(x1,a),(a,b),(b,x2)]:
   Q(P(i,roof(i)),P(j,roof(j)),P(j,roof(j)-.114),P(i,roof(i)-.114),'beam')
 for i in [-1,1]:
  joint(lambda y,z:(i*w,y,z),back,front,True)
  joint(lambda x,z:(x,front if i==1 else back,z),-w,w,i<0)
 def frame(s,d):
  return [(x,front+d,z) for x,z in [(-.438+s,1.647-s),(.659-s,1.647-s),(.659-s,.165+s),(-.438+s,.165+s)]]
 A=frame(0,0)
 for s,d,m in [(.014,.052,'beam'),(.079,.052,'honey'),(.109,.013,'beam'),(.109,-.43,'trim')]:
  B=frame(s,d);ring(A,B,m);A=B
 Q(*A,'tools')
 # Swung door: frame, ledge, and field in one profile
 def swing(u,v,z):return (.581+u*.427+v*.904,.828+u*.904-v*.427,z)
 L=[]
 for e,s in [(-.048,.069),(-.052,.017),(-.031,0),(.029,0),(.051,.019),(.048,.069)]:
  L.append([swing(x,e,z) for x,z in [(s,1.553-s),(.72-s,1.553-s),(.72-s,.24+s),(s,.24+s)]])
 for A,B,m in zip(L,L[1:],['beam','honey','dark','honey','beam']):ring(A,B,m)
 Q(*L[0],'boards');Q(*L[-1],'boards')
 # Flush brass hinge leaves fasten the door to the jamb.
 wall=[];door=[]
 for h in [.46,1.356]:
  A=[swing(0,q,h+z) for q,z in [(.0,.061),(.017,.061),(.017,-.061),(.0,-.061)]]
  B=[(x,.806,z) for x,y,z in A]
  wall.append(B);door.append(A)
  ring(A,B,'brass')
 socket(wall,(0,2),'honey')
 socket(door,(0,2),'dark')
 # Pitch folded out from the shoulder rim
 def edge(x,y,t=0):return (x,y,floor(x,y)+t)
 outer=[edge(x,y) for x,y in [(-1.28,1.117),(1.28,1.117),(1.28,-1.117),(-1.28,-1.117)]]
 inner=[edge(x,y) for x,y in [(-w,front),(w,front),(w,back),(-w,back)]]
 ring(inner,outer,'trim')
 A=outer
 for x,y,t,m in [(1.299,1.133,.046,'beam'),(1.299,1.133,.132,'steel'),(1.265,1.112,.172,'steel')]:
  B=[edge(x*i,y*j,t) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
  ring(B,A,m);A=B
 xs=[]
 for k in range(7):
  r=-1.265+k*2.53/6
  if k>0:xs.extend([(r-.035,0),(r-.013,.026)])
  if k<6:xs.extend([(r+.013,.026),(r+.035,0)])
 xs[0]=(-1.265,.026);xs[-1]=(1.265,.026)
 for y in [-1.112,1.112]:
  for (x,a),(t,b) in zip(xs,xs[1:]):
   if a+b:Q(edge(x,y,.172),edge(t,y,.172),edge(t,y,.172+b),edge(x,y,.172+a),'steel')
 for x in [-1.265,1.265]:
  Q(edge(x,-1.112,.172),edge(x,1.112,.172),edge(x,1.112,.198),edge(x,-1.112,.198),'steel')
 for (x,a),(t,b) in zip(xs,xs[1:]):
  Q(edge(x,-1.112,.172+a),edge(t,-1.112,.172+b),edge(t,1.112,.172+b),edge(x,1.112,.172+a),sliceuv('tin',x/2.53+.5,t/2.53+.5))
 bench(-.783,1.152,.49,.239,.519)
 # Forged head with a narrowed haft
 def handle(x,z,w):return [(x,1.135+a,z+b) for a,b in outline(w,w,.012)]
 shaft=[handle(-1.054,.555,.031),handle(-1.033,.555,.036),handle(-.842,.565,.031),handle(-.678,.584,.029)]
 flat(shaft[0],'end',(1,2))
 for i,m in enumerate(['honey','beam','dark']):ring(shaft[i],shaft[i+1],m,vert=True)
 hammer=[]
 for y,w,r in [(.995,.055,.052),(1.011,.069,.065),(1.061,.069,.065),(1.082,.057,.057),(1.19,.057,.057),(1.265,.034,.04)]:
  hammer.append([(-.621+a,y,.584+b) for a,b in outline(w,r,.017)])
 for k,(a,b) in enumerate(zip(hammer,hammer[1:])):
  ring(a,b,['steel']*4+[None]+['steel']*3 if k==1 else 'steel',vert=True)
 socket([[hammer[k][j] for k,j in [(1,4),(1,5),(2,5),(2,4)]]],material='table')
 flat(hammer[0],'steel',(0,2));flat(hammer[-1],'iron',(0,2))
 socket([shaft[-1]],(1,2),'steel')
 emit('shed')

def stall():
 begin()
 # Scalloped awning. Both its welt and its drop turn back onto the canvas.
 def path(x,f):
  l=abs(x)/1.772
  a=.066*l*l
  r=.5-.5*cos(2*pi*f)
  b=.016*r
  # depth, height, mapping
  return [(x,y,z+a+b) for y,z in [(-.975,2.455),(-.59,2.295),(-.25,2.16),(.45,2.006),(.91,1.982),(1.065,1.981),(1.12,1.939),(1.113,1.804-.109*r),(1.079,1.803-.109*r),(1.075,1.926),(.92,1.945),(.45,1.969),(-.25,2.123),(-.59,2.258),(-.975,2.418)]]
 for k in range(8):
  col='scarlet' if k%2==0 else 'cream'
  for j in range(3):
   f=(k+j/3)/8;g=f+1/24
   A=path(-1.772+3.544*f,j/3);B=path(-1.772+3.544*g,(j+1)/3)
   for i in range(15):
    t=(i+1)%15
    uv=[0,.129,.36,.703,.912,.993,1]
    if i<=5:m=tile('awning',f,uv[i],g,uv[i+1])
    elif i<=8:m=tile(col,j/3,.0,(j+1)/3,1) if i!=7 else tile(col,.2,.44,.56,.68)
    elif i<14:m=tile('awning',f,uv[14-i],g,uv[13-i])
    else:m=tile(col,0,.32,1,.52)
    Q(A[i],B[i],B[t],A[t],m)
   if k==j==0:flat(A,'scarlet',(1,2))
   if k==7 and j==2:flat(B,'cream',(1,2))
 holes=[]
 # bent trestles and planked back
 for s in [-1,1]:
  for j in [-1,1]:
   x=s*1.4025;y=.666 if j==1 else -.759
   z1=1.99 if j==1 else 2.329
   z0=.969 if j==1 else .0
   levels=[(z0,.078),(z0+.107,.084),(z0+.151,.068),(z1-.135,.064),(z1-.091,.069),(z1,.069)]
   L=[poly(x,y,z,b if j==1 else .069,b,0) for z,b in levels]
   def height(a,b):
    f=(a/3.544+.5)*24
    def l(t):return .066*(2*t/24-1)**2+.008*(1-cos(2*pi*t/3))
    aa=l(int(f))*(1-f%1)+l(int(f)+1)*(f%1)
    return aa+(2.418-.16*(b+.975)/.385 if j<0 else 1.969-.024*(b-.45)/.47)
   L[-1]=[(a,b,height(a,b)) for a,b,c in L[-1]]
   socket([L[-1]],material='awning')
   if j==1:holes.append(L[0])
   loft(L,['dark','honey','post','honey','beam'],vert=True)
 # the rear windbreak is bound in oak
 def screen(x):
  return [(x,-.759+y,z) for y,z in [(-.04,1.265),(.04,1.265),(.049,1.23),(.049,.212),(.04,.17),(-.04,.17),(-.049,.212),(-.049,1.23)]]
 a=screen(-1.3335);b=screen(1.3335)
 for L in [a,b]:socket([L],(1,2),'post')
 ring(a,b,['honey','beam','boards','beam','trim','beam','boards','beam'],vert=True)
 # counter folds back under a bright maple lip
 L=[poly(0,.502,z,w,d,c) for z,w,d,c in [(.01,1.47,.271,.042),(.078,1.498,.296,.048),(.845,1.498,.296,.048),(.865,1.552,.349,.053),(.891,1.601,.40,.054),(.948,1.601,.4,.054),(.969,1.572,.377,.053)]]
 loft(L,['beam',['apron','beam','table','beam','table','beam','table','beam'],'dark','beam','birch','honey'],'counter')
 # enamel crock, from the foot to the acorn knob
 lathe(-.914,.501,[(.969,.178),(.999,.199),(1.07,.252),(1.189,.286),(1.256,.26),(1.281,.211),(1.303,.228),(1.328,.209),(1.372,.128),(1.382,.047),(1.43,.062),(1.463,.042)],['iron',('pot',1,.8),('pot',.8,.25),('pot',.25,0),'iron','brass','iron','steel','steel','brass','brass' ],12,'brass',wrap=True)
 for i in range(3):
  x=-.044+.515*i
  L=[poly(x,.476,z,w,d,0) for z,w,d in [(.969,.206,.21),(1.091,.242,.251),(1.127,.239,.251),(1.127,.207,.213),(1.084,.201,.206)]]
  loft(L,['beam','honey','birch','beam'],'under')
  holes.append(L[0])
  spots=[]
  for k,(dx,dy) in enumerate([(-.10,-.09),(.10,-.09),(0,.081)]):
   spots.append(fruit(x+dx,.476+dy,1.084,i,k))
  socket(spots,material='under')
 holes.append([(-.914+.178*a,.501+.178*b,.969) for a,b in circ(12)])
 socket(holes,material='counter')
 emit('stall')
def fruit(x,y,z,i,k):
 m=['apple','pear','lemon'][i]
 level=[(z,.055),(z+.062,.095),(z+.125,.094),(z+.172,.067),(z+.163,.023)]
 if i==1:level=[(z,.058),(z+.061,.095),(z+.137,.068),(z+.192,.038),(z+.208,.016)]
 if i==2:level=[(z,.039),(z+.063,.095),(z+.107,.095),(z+.159,.055),(z+.172,.023)]
 lathe(x,y,level,[(m,1,.67),(m,.67,.31),(m,.31,.059),(m,.059,0)],8,'leaf',wrap=True)
 z=level[-1][0];s=1 if k==1 else -1
 p=(x,y+level[-1][1],z);a=(x+s*.041,y-.036,z+.044);b=(x+s*.092,y-.024,z+.077);c=(x+s*.067,y+.023,z+.05)
 d=(x+s*.052,y-.013,z+.018)
 for r,t in [(p,a),(a,b),(b,c),(c,p)]:
  face([r,t,d],'moss')
 face([p,a,b],'leaf');face([p,b,c],'leaf')
 return [(x+level[0][1]*a,y+level[0][1]*b,level[0][0]) for a,b in circ(8)]

def bath():
 begin()
 # One loop of keyed stones. Keep joints pinched, with a continuous waterline.
 rng=np.random.default_rng(27)
 def rect(w,d):
  return [(x,y) for x,y in [(-w+.37,d),(-.89,d),(-.394,d),(.063,d),(.481,d),(.965,d),(w-.37,d),(w,d-.37),(w,.231),(w,-.207),(w,-d+.37),(w-.37,-d),(.928,-d),(.439,-d),(-.107,-d),(-.532,-d),(-.97,-d),(-w+.37,-d),(-w,-d+.37),(-w,-.16),(-w,.25),(-w,d-.37)]]
 inner=rect(1.399,.745)
 outer=rect(1.764,1.048)
 # octagonal corners
 A=[];B=[]
 for i,(p,q) in enumerate(zip(outer,inner)):
  j=(i+1)%len(outer)
  t=rng.uniform(.409,.465)
  for a in [0,.108,.89]:
   x,y=mix(p,outer[j],a);u,v=mix(q,inner[j],a)
   h=t if a else .373
   r=rng.uniform(.066,.123) if a else .169
   L=[]
   for offset,z in [(.136,-.0366),(.064,.051),(.022,.326),(.202,h),(.793,h+.003),(.953,.366),(1,.282)]:
    if a==0:offset+=.078*(1-2*offset)
    elif z>.3:offset+=.025*math.sin(i*3)
    L.append((*mix((x,y),(u,v),offset),z))
   A.append(L);B.append(L[-1])
 for k,(P,U) in enumerate(zip(A,A[1:]+A[:1])):
  i=k//3;c=['lightrock','rock','lightrock','lightrock','rock','lightrock'][i%6]
  mats=['rock',c,c,'lightrock' if c=='lightrock' else 'rock',c,'rock']
  if k%3!=1:mats=['rock',c,c,c,c,'rock']
  for n,m in enumerate(mats):
   Q(P[n+1],U[n+1],U[n],P[n],m)
 flat(B,'water',(0,1))
 # Hinoki slats, bowed slightly, bound together at the ends
 holes=[]
 for i in [-1,1]:
  holes.append(poly(1.595*i,-1.118,2.108,.091,.091,.023))
  loft([poly(1.595*i,-1.118,z,b,b,.023) for z,b in [(0,.092),(.145,.102),(.23,.077),(1.938,.065),(2.031,.091),(2.108,.091)]],['dark','rim','post','honey','beam'],vert=True)
 X=[-1.95,-1.87,-1.72,-.75,.75,1.72,1.87,1.95]
 def cap(x):
  z=2.108+.093*max(0,(abs(x)-1.72)/.23)**1.25
  h=.023 if abs(x)>1.9 else 0
  return [(x,y,z+t) for y,t in [(-1.31,.146-h),(-.335,.146-h),(-.259,.11-h),(-.25,.027+h),(-.306,h),(-1.312,h),(-1.346,.041+h),(-1.346,.121-h)]]
 for i,(x,t) in enumerate(zip(X,X[1:])):
  a=cap(x);b=cap(t)
  for k,m in enumerate(['table','birch','beam','honey','trim','dark','beam','honey']):
   if k==4 and max(abs(x),abs(t))<=1.72:continue
   j=(k+1)%len(a)
   Q(a[k],b[k],b[j],a[j],sliceuv(m,x/3.9+.5,t/3.9+.5))
 for x in [-1.95,1.95]:flat(cap(x),'end',(1,2))
 Q(cap(-1.72)[4],cap(1.72)[4],cap(1.72)[5],cap(-1.72)[5],'trim')
 for i in range(5):
  cx=(i-2)*.600
  def drape(s):
   loops=[]
   for h in [0,.37,1]:
    L=[]
    for a in [0,.235,.544,.79,1]:
     x=cx+(a-.5)*(.554+.017*h)+.024*h*sin(i+1)
     z=2.108-.808*h+.058*h*(2*a-1)**2+.027*h*sin(i)
     y=-1.06+.059*h+.049*sin(a*3*pi+.7*i)*(1+.48*h)
     L.append((x,y+s*.015,z))
    loops.append(L)
   return loops
  F=drape(1);R=drape(-1)
  holes.append(F[0]+R[0][::-1])
  for G in [F,R]:
   for j,(L,M) in enumerate(zip(G,G[1:])):
    for k in range(4):Q(L[k],L[k+1],M[k+1],M[k],tile('bath',k*.25,[0,.37][j],(k+1)*.25,[.37,1][j]))
  ring(F[-1],R[-1],'ocean',False)
  for k in [0,4]:ring([L[k] for L in F],[L[k] for L in R],'ocean',False)
 socket(holes,material='trim')
 emit('bath')
