from form import *
def surround(P,cx,base,w,h,col='blue'):
 # Spring the arch directly from the jambs, with a rolled oak bolection
 def arch(inset,depth,rect=False):
  r=w-inset;z=base+h-w
  a=[(-r,base+inset)]
  for i in range(13):
   t=pi*i/12;p=-cos(t);q=sin(t)
   if rect:p,q=p/max(abs(p),abs(q)),q/max(abs(p),abs(q))
   a.append((r*p,z+r*q))
  a.append((r,base+inset))
  return [P(cx+x,b,depth) for x,b in a]
 A=arch(0,0,True);B=arch(0,0)
 
 for ids in [[1,2,3,4,5,6,7],[7,8,9,10,11,12,13]]:
  ps=[B[i] for i in ids]+[A[ids[3]]]
  flat(ps,'porch' if col=='blue' else tile('porch',1,0,0,1),(0,2),(-1.395,base+h+.035,1.395,base))
 for s,d,m in [(.012,.078,'dark'),(.035,.116,'honey'),(.116,.116,'rim'),(.144,.083,'beam'),(.151,.03,'dark')]:
  N=arch(s,d)
  ring(B,N,[tile(m,.15,.1,.85,.88) if i in [0,13,14] else tile(m,.32,0,.47,1) for i in range(15)])
  B=N
 flat(B,col,(0,2),(cx-w+.151,base+h-.151,cx+w-.151,base+.151))
def light(P,cx,cz,w,h):
 def loop(s,t):return [P(cx+i*(w-s),cz+j*(h-s),t) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
 A=loop(0,0)
 for s,t,m in [(.008,.087,'dark'),(.027,.11,'rim'),(.094,.11,'beam'),(.12,.073,'honey')]:
  N=loop(s,t)
  ring(A,N,[m,m,m if t<.084 else 'rim',m])
  A=N
 a=w-.12;b=h-.12
 for i in range(4):
  j=(i+1)%4
  C=loop(.12,.034)
  for u,v in [(0,.5-.013/(a if i%2==0 else b)),(.5+.013/(a if i%2==0 else b),1)]:
   Q(mix(A[i],A[j],u),mix(A[i],A[j],v),mix(C[i],C[j],v),mix(C[i],C[j],u),'dark')
 for i in [-1,1]:
  for j in [-1,1]:
   pts=[(x*i,z*j) for x,z in [(.026,b),(a,b),(a,.026),(.026,.026)]]
   face([P(cx+x,cz+z,.034) for x,z in pts],'glass',[(.5+.5*x/a,.5-.5*z/b) for x,z in pts])
   for k in [0,3]:
    N=[P(cx+pts[k][0],cz+pts[k][1],d) for d in [.034,.073]]
    M=[P(cx+pts[2+k//3][0],cz+pts[2+k//3][1],d) for d in [.034,.073]]
    if k==0:M=[P(cx+pts[3][0],cz+pts[3][1],d) for d in [.034,.073]]
    else:M=[P(cx+pts[2][0],cz+pts[2][1],d) for d in [.034,.073]]
    Q(N[0],M[0],M[1],N[1],'dark')
 for i in [-1,1]:
  Q(*[P(cx+x,cz+z,.073) for x,z in [(.026*i,.026),(i*a,.026),(i*a,-.026),(.026*i,-.026)]],'rim')
 Q(*[P(cx+x,cz+z,.073) for x,z in [(-.026,b),(-.026,-b),(.026,-b),(.026,b)]],'rim')
def sill(P,cx,z,w,tray=False):
 h=.19 if tray else .089
 d=.37 if tray else .185
 A=[P(cx+x,z+y,0) for x,y in [(-w,0),(w,0),(w,-h),(-w,-h)]]
 B=[P(cx+x,z+y,t) for x,y,t in [(-w-.035,0,d),(w+.035,0,d),(w-.012,-h,d-.025),(-w+.012,-h,d-.025)]]
 ring(A,B,['under' if tray else 'honey','beam','trim','beam'])
 Q(*B,'table' if tray else 'beam')
def gable(P,h,profile,hut):
 # planar infill, braces or attic light
 pts=[(-x,z) for x,z in profile[:0:-1]]+profile
 if not hut:
  # carved king post and braces in the plane of the rear gable
  top=profile[0][1];s=profile[1][0];t=profile[1][1]
  Q(P(-s,t),P(-s,h),P(s,h),P(s,t),'dark')
  face([P(-s,t),P(0,top),P(s,t)],'beam')
  for i in [-1,1]:
   x3,z3=profile[2];x4,z4=profile[3]
   Q(P(i*s,t),P(i*x3,z3),P(i*.23,h),P(i*s,h),tile('siding',.24,.1,.53,.59))
   Q(P(i*x3,z3),P(i*x4,z4),P(i*.40,h),P(i*.23,h),'beam')
   flat([P(i*x,z) for x,z in profile[3:]]+[P(i*.40,h)],tile('siding',.1,.12,.55,.45),(0,2),(0,z4,1.6*i,h))
  return
 z0=2.394
 def wheel(r,d):return [P(a*r,z0+b*r,d) for a,b in circ(20)]
 A=wheel(.311,0)
 # Cut the circular attic opening in the gable using a constrained triangulation.
 flat([P(x,z) for x,z in pts],tile('siding',0,.08,1,.65),(0,2),(-1.6,profile[0][1],1.6,h))
 socket([A],(0,2),'siding')
 for r,d,m in [(.292,.063,'dark'),(.26,.098,'rim'),(.216,.093,'beam'),(.197,.041,'honey')]:
  B=wheel(r,d);ring(A,B,tile(m,.27,.17,.41,.85));A=B
 flat(A,'glass',(0,2),(-.197,z0+.197,.197,z0-.197))
def top(hut):
 # Eave soffits return to the gable and the shoulder line of the side walls.
 W=1.97;D=1.65
 def z(x):return 1.854+1.10*(1-x/W)**1.64
 xs=[0,.145,.60,.76,1.24,1.44,1.6,1.83,W]
 h=z(1.6)
 profile=[(x,z(x)) for x in xs[:7]]
 dh=.128 if hut else .154
 for j in [1,-1]:
  gable(lambda x,t,d=0:(x,j*(1.30+d),t),h,profile,hut and j==1)
 def lift(y):return .069*max(0,(abs(y)-1.30)/.35)
 # Outer envelope from the ridge round to the exposed soffit
 cross=[(0,3.318),(.084,3.297),(.155,3.243),(.194,3.168),(.202,3.101),(.154,z(.154)+.235)]
 for x in xs[2:]:cross.append((x,z(x)+.235+(.048 if x==W else 0)))
 cross.extend([(W-.009,z(W)+.14),(W-.042,z(W)+.113),(W-.069,z(W)+.016),(1.83,z(1.83)),(1.60,h)])
 ys=[-D,-1.3,-.73,-.27,.56,1.3,D]
 n=len(cross);col,cap=('terra','rt') if hut else ('jade','jt')
 def point(i,y,s):
  x,t=cross[i];return (x*s,y,t+lift(y))
 for s in [-1,1]:
  for k,(u,v) in enumerate(zip(ys,ys[1:])):
   for i in range(n-1):
    if hut and i==7 and s==1 and k==2:continue
    if i<5:
     a,b=[0,.16,.37,.59,.84,.99][i:i+2];m=cap
    elif i<=11:
     a,b=[0,.243,.326,.573,.691,.781,.90,.977][i-5:i-3];m=col
    elif i==12:a,b=.977,1;m=col
    else:
     a,b=0,1;m=['honey','rim','trim','dark'][i-13]
    P=lambda i,t:point(i,t,s)
    Q(P(i,u),P(i,v),P(i+1,v),P(i+1,u),tile(m,(u+D)/2/D,a,(v+D)/2/D,b))
  for j in [-1,1]:
   # undersides in the overhanging part
   lower=[(s*x,j*D,t+.069) for x,t in profile]
   back=[(s*x,j*1.3,t) for x,t in profile]
   ring(lower,back,'trim',False)
   # fascia cap strip and exposed cut tiles
   mid=[(s*x,j*D,t+.187) for x,t in profile]
   ring(lower,mid,[sliceuv('honey',xa/1.97,xb/1.97) for xa,xb in zip(xs,xs[1:])],False)
   edge=[point(i,j*D,s) for i in [0,5,6,7,8,9,10]]
   for k in range(1,6):
    Q(edge[k],edge[k+1],mid[k+1],mid[k],tile(cap,xs[k]/W,.1,xs[k+1]/W,.94))
   flat([point(i,j*D,s) for i in range(6)]+[mid[1],mid[0]],tile(cap,.16,.12,.231,.88),(0,2))
   flat([point(i,j*D,s) for i in range(10,14)]+[mid[-1]],tile(cap,.0,0,.19,1),(0,2))
   flat([point(i,j*D,s) for i in range(13,n)]+[mid[-1]],'honey',(0,2))
 if hut:
  A=[(x,y,z(x)+.235) for x,y in [(.76,-.27),(1.24,-.27),(1.24,-.73),(.76,-.73)]]
  loops=[A]+[poly(1,-.5,t,w,w) for t,w in [(3.12,.219),(3.16,.279),(3.31,.279),(3.35,.248),(3.35,.159),(3.21,.141)]]
  loft(loops,['brick','rock',tile('rubble',0,.2,.334,.87),'lightrock','lightrock','trim'],'under')
 return h
def home(hut=True):
 begin()
 h=top(hut)
 h1=h-.157
 X=1.60;Y=1.30;A=X-.205;B=Y-.205
 # Continuous perimeter with belled corner posts
 def corner(q,x,y,z):
  p,r,c=q
  return [(i*x,j*y,z) for i,j in [(A,Y),(A,Y+r),(X+p-c,Y+r),(X+p,Y+r-c),(X+p,B),(X,B)]]
 for s in [1,-1]:
  for t in [1,-1]:
   loops=[corner(q,s,t,z) for z,q in [(-.07,(.139,.139,.051)),(.24,(.106,.106,.051)),(.316,(.058,.058,.026)),(.89,(.024,.024,.021)),(h1,(.068,.068,.028))]]
   for q,(L,N) in enumerate(zip(loops,loops[1:])):
    m=['beam','rim','beam','beam'][q]
    ring(L,N,['trim',m,'honey' if q!=1 else 'birch',('dark' if q!=1 else 'beam'),'trim'],False,True)
   flat(loops[-1]+[(s*X,t*Y,h1)],'dark')
 for s in [1,-1]:
  for side in [False,True]:
   P=(lambda x,z,d=0:(s*(X+d),x,z)) if side else (lambda x,z,d=0:(x,s*(Y+d),z))
   a=B if side else A
   Q(P(-a,.22),P(a,.22),P(a,-.07),P(-a,-.07),'rubble')
   Q(P(-a,.303),P(a,.303),P(a,.22),P(-a,.22),'beam')
   length=X if not side else Y
   Q(P(-length,h),P(length,h),P(length,h1),P(-length,h1),'dark')
   holes=[]
   if not side and s==1:
    x=-.613 if hut else .613
    w=.575;z=.303;H=h1-.035-z
    holes.append((x-w,z,x+w,z+H));surround(P,x,z,w,H,'blue' if hut else 'red')
   if (side and (s==1 or hut)) or (not side and s==1):
    x=0 if side else (.73 if hut else -.73)
    w=.438 if side else .449;b=.407;z=1.148
    holes.append((x-w,z-b,x+w,z+b));light(P,x,z,w,b)
    tray=not side and hut
    holes.append((x-w,z-b-(.19 if tray else .089),x+w,z-b));sill(P,x,z-b,w,tray)
   mat='siding'
   if side and (s==1 or hut):mat='flank'
   if not side and s==1:mat='porch' if hut else tile('porch',1,0,0,1)
   plate(P,(-a,.303,a,h1),holes,mat)
 if hut:
  # cut stone doorstep, rooted in front of the sill
  slab(-.613,1.66,.222,.673,.36,.218,.082,.037,'lightrock','lightrock','birch',None)
  seat=[(x,1.3,z) for x,z in [(-1.204,.185),(-.022,.185),(-.022,.041),(-1.204,.041)]]
  for k,(ps,m,uv) in enumerate(faces):
   if m=='lightrock' and all(abs(p[1]-1.30)<.00001 for p in ps):
    seat=ps;faces.pop(k);break
  socket([seat],(0,2),'rubble')
  cut=[]
  for i,m in enumerate(['poppy','sun','petal','poppy','sun']):
   cut.append(flower(.351+i*.192,1.55+(.013 if i%2==0 else -.025),.841+[0,.079,.022,.097,.014][i],.096 if i!=2 else .102,m,i*.42))
  socket(cut,material='under')
 else:
  bench(-.712,1.766,.642,.233,.434)
  brackets=[];ties=[]
  for x in [-1.293,-.111]:
   def joint(y):return [(x+i*.018,y,1.71+j*.018) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1)]]
   socket([joint(1.30)],(0,2),'porch')
   ring(joint(1.30),joint(1.553),'beam',vert=True)
   brackets.append(joint(1.553))
  beam((-1.36,1.584,1.71),(.018,1.584,1.71),.031,side='beam',c=0,bevel=0)
  socket(brackets,(0,2),'beam')
  for i in range(5):
   x=-1.214+.269*i;m=['cream','leaf','cream','leaf','cream'][i]
   A=[(x+a,1.584-.011,z) for a,z in [(-.112,1.679),(.112,1.679),(.018,1.428-.032*(i%2)),(-.018,1.428-.032*(i%2))]]
   A[2]=(A[2][0],1.655,A[2][2]);A[3]=(A[3][0],1.655,A[3][2])
   C=[(a,b+.022,c) for a,b,c in A];ring(A,C,[None,'honey','honey','honey']);Q(*A,m);Q(*C,m)
   ties.append([A[0],A[1],C[1],C[0]])
  socket(ties,material='beam')
 emit('hut' if hut else 'oto')
def bench(x,y,w,d,h):
 slab(x,y,h,w,d,.11,.031,.016,'beam','table','honey','dark')
 holes=[]
 for i in [-1,1]:
  u=x+i*(w-.113)
  holes.append(poly(u,y,h-.11,.06,d*.84,.021))
  loft([poly(u+i*s,y,z,b,e,.021) for z,b,e,s in [(.01,.064,d*.83,.035),(.086,.057,d*.81,.031),(h-.165,.043,d*.65,0),(h-.11,.06,d*.84,0)]],['dark','beam','rim'],vert=True)
 socket(holes,material='dark')
def flower(x,y,z,r,m,t):
 # domed cushion with painted petals
 A=[];B=[]
 for i,(u,v) in enumerate(circ(10,t)):
  s=r*(1 if i%2 else .91)
  A.append((x+u*s,y+v*s*.68,z-v*s*.68))
  B.append((x+u*s*.69,y+v*s*.63-.032,.741))
 ring(A,B,'leaf')
 apex=(x,y+.03,z+.03)
 for i,a in enumerate(A):
  j=(i+1)%len(A);b=A[j]
  uv=lambda p:(.5+(p[0]-x)/r*.5,.5-(p[2]-z)/r*.73)
  face([a,b,apex],m,[uv(a),uv(b),(.5,.5)])
 return B

