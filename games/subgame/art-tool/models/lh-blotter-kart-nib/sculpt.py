"""Lofted control cages. Adjacent patches use the same edge loops."""
import numpy as np, math
from math import sin,cos,pi,sqrt,copysign
V=[]; W=[]; F=[]; tags=[]; chart=[]; params=[]
def vert(p,w='cart',uv=(0,0)):
 V.append(tuple(p)); W.append({w:1} if type(w)==str else w); params.append(uv)
 return len(V)-1
def face(f,tag,island=None):
 F.append(list(f)); tags.append(tag); chart.append(island or tag)
def link(a,b,tag,patch=None,skip=()):
 n=len(a)
 assert n==len(b)
 for i in range(n):
  if i in skip:continue
  j=(i+1)%n
  face([a[i],a[j],b[j],b[i]],tag,patch(i) if callable(patch) else patch)
def cap(r,tag,patch=None):
 face(r,tag,patch)
def port(grid,x,y,w,h):
 g=lambda i,j:grid[j][i%len(grid[j])]
 return [g(x+i,y) for i in range(w)]+[g(x+w,y+j) for j in range(h)]+[g(x+w-i,y+h) for i in range(w)]+[g(x,y+h-j) for j in range(h)]
def sew(a,b,tag,patch=None):
 i=j=0;n=len(a);m=len(b)
 while i<n or j<m:
  d=(i+.5)/n-(j+.5)/m
  f=[a[i%n]]
  if d<.001:i+=1;f.append(a[i%n])
  if d>-.001:f.append(b[(j+1)%m])
  f.append(b[j%m])
  face(f,tag,patch(i%n) if callable(patch) else patch)
  if d>-.001:j+=1
def halves(name,n,start=0):
 return lambda i:name+str(int((i-start)%n>=n//2))
def mix(a,b,t):return {a:1-t,b:t}
def pw(x,p):return copysign(abs(x)**p,x)
def spin(r,k):return r[k:]+r[:k]

wing_uv={}
def penguin():
 # body and neck
 g=[]
 for j,(z,xr,yr,cy,hipBase) in enumerate([
  (.649,.161,.169,.232,.72),(.694,.205,.204,.23,.52),(.751,.232,.234,.231,.369),
  (.807,.247,.246,.232,.077),(.866,.252,.243,.238,0),(.914,.232,.207,.239,0),
  (.946,.202,.188,.238,0),(.962,.177,.167,.231,0)]):
  row=[]
  for i in range(20):
   a=i*pi/10
   x=xr*sin(a);y=cy-yr*cos(a)
   y-=max(0,-cos(a))**2*(.02 if j<5 else .009)
   s='armR' if x>0 else 'armL'
   arm=max(0,min(1,(abs(x)-.158)/.08))*(1-min(1,abs(z-.884)/.15))
   hip=min(.99,hipBase*1.92+max(0,(y-.29)*3.45)*[1,1,1,1,.96,.64,.31,.10][j])
   w={'cart':hip,'body':(1-hip)*(1-.28*arm),s:(1-hip)*.28*arm}
   row.append(vert((x,y,z),w))
  g.append(row)
  if j:
   link(g[-2],row,'body',halves('bib',20,5),[*range(3,6),*range(14,17)] if 3<j<=6 else ())
 cap(g[0],'body','rump')
 for s in [1,-1]:
  arm=port(g,3 if s==1 else 14,3,3,3)
  if s==-1:arm=[arm[(3-i)%12] for i in range(12)]
  rings=[arm]
  name='armR' if s==1 else 'armL'
  # flipper bows out, curls around the outside of the wheel
  for j,(x,y,z,angle,r,h,wt) in enumerate([
    (.272,.17,.868,23,.094,.078,.39),(.305,.128,.868,50,.087,.073,.65),
    (.328,.064,.856,73,.075,.066,.88),(.326,.008,.844,99,.072,.06,1),
    (.305,-.048,.836,119,.066,.057,1),(.271,-.113,.84,133,.06,.058,1),
    (.241,-.156,.845,143,.059,.062,1),(.216,-.19,.861,157,.056,.062,1),
    (.192,-.208,.877,170,.048,.056,1),(.17,-.216,.89,172,.037,.041,1)]):
   b=math.radians(angle)
   loop=[]
   for i in range(12):
    a=(i-4.5)*pi/6
    dr=r*cos(a)
    vy=y+cos(b)*dr;vz=z+h*sin(a)-.35*dr*(j>=6)+[.034,.029,.017,.005,0,0,0,0,0,0][j]*max(0,-sin(a))**.8
    dd=.828*(vy+.193)+.56*(vz-.824)
    if dd<.05 and j>=5:
     amt=.84*max(0,.036-dd)+.009*math.exp(-abs(.036-dd)*55)
     vy+=.828*amt; vz+=.56*amt
    loop.append(vert((s*(x+sin(b)*dr),vy,vz),mix('body',name,min(1,max(0,wt+([.115,-.07,-.13,-.055][j] if j<4 else 0)*max(0,-cos(a))))),(j,a)))
   link(arm,loop,'wing',halves(name,12,1))
   arm=loop;rings.append(loop)
  end=vert((s*.147,-.222,.902),name,(10,0))
  for side in (0,1):
   mapping=wing_uv[name+str(side)]={end:(0,.693)}
   for row,loop in enumerate(rings):
    for k in range(7):
     ix=loop[(1+6*side+k)%12]
     w=[.294,.268,.252,.227,.201,.18,.177,.178,.167,.151,.114][row]
     t=[0,.072,.142,.21,.277,.35,.423,.49,.54,.589,.638][row]
     mapping[ix]=((k/6-.5)*w,t)
  for i in range(12):face([arm[i-1],arm[i],end],'wing',halves(name,12,1)((i-1)%12))
 # red wrap
 prev=g[-1];collar=[]
 for j,(z,xr,yr,w) in enumerate([
  (.969,.222,.218,0),(.979,.249,.241,0),(.994,.257,.25,0),
  (1.018,.245,.24,.03),(1.035,.254,.249,.05),(1.065,.25,.247,.09),
  (1.079,.23,.232,.16),(1.073,.182,.187,.29)]):
  row=[]
  for i in range(20):
   a=pi*i/10
   off=(.014*sin(2*a+.27*j)-.009*cos(a-.45)-.006*cos(3*a+.6))*(.28 if j in [0,7] else (.58 if j in [1,6] else .92))
   anchor=max(0,-cos(a))**4*.45*max(0,1-j*.15)
   row.append(vert((xr*sin(a),.23-yr*cos(a),z+off),{'cart':anchor,'body':1-w-anchor,'head':w},(j,off)))
  link(prev,row,'scarf',halves('fold',20,4),[8,9] if j in [2,3,5,6] else ())
  prev=row;collar.append(row)
 for flag in range(2):
  old=port(collar,8,flag*3+1,2,2)
  # ribbon tangent goes from back to the right
  path=([( .108,.499,1.002,.022,.022),(.174,.538,1.004,.025,.031),
          (.25,.567,1.004,.022,.034),(.32,.595,.997,.021,.042),
          (.38,.612,.974,.019,.048),(.398,.62,.966,.012,.04)] if not flag else
         [(.117,.496,1.062,.022,.021),(.16,.53,1.095,.025,.039),
          (.235,.541,1.135,.026,.056),(.303,.566,1.162,.026,.06),
          (.375,.601,1.143,.025,.061),(.421,.623,1.126,.024,.061),(.437,.628,1.119,.015,.052)])
  for j,(x,y,z,r,h) in enumerate(path):
   loop=[]
   for i in range(8):
    a=(i-3)*pi/4
    u=pw(cos(a),.53);v=pw(sin(a),.53)
    d=u*r+v*.007*sin(j)
    loop.append(vert((x-.48*d+.012*v*sin(.87*j+.2),y+.88*d+.01*v,z+h*v),mix('body','cart', min(.72,.28+j*.16) if not flag else min(.55,.13+j*.14)),(j-len(path)+1,v)))
   link(old,loop,'tail',halves('flag%d'%flag,8,1))
   old=loop
  cap(old,'tail','hem%d'%flag)
 # broad cheeks, a tighter crown and a low chin tucked into the scarf
 g=[]
 for j,(z,xr,yr,cy,wt) in enumerate([
   (1.096,.199,.203,.223,.45),(1.119,.23,.226,.219,.73),
   (1.15,.247,.245,.217,1),(1.174,.258,.254,.218,1),
   (1.201,.266,.261,.219,1),(1.226,.269,.265,.22,1),
   (1.254,.267,.264,.222,1),(1.305,.257,.251,.228,1),
   (1.354,.23,.225,.233,1),(1.39,.194,.189,.235,1),
   (1.407,.16,.154,.235,1)]):
  row=[]
  for i in range(24):
   a=i*pi/12
   x=xr*sin(a); y=cy-yr*cos(a)
   if cos(a)<0:x*=1-.08*(-cos(a));y+=.01*cos(a)
   if cos(a)>0: y-=.016*math.exp(-((abs(x)-.124)/.078)**2-((z-1.231)/.082)**2)
   row.append(vert((x,y,z),mix('body','head',wt)))
  if j==0:sew(prev,row,'head',halves('chin',20,5))
  else:link(g[-1],row,'head',halves('face',24,6),[23,0] if j>2 and j<=6 else ())
  g.append(row)
 # sculpted bill
 old=port(g,-1,2,2,4)
 for j,(y,rx,rz,cz,smile) in enumerate([
   (-.056,.066,.044,1.201,.008),(-.083,.068,.037,1.201,.012),
   (-.109,.056,.03,1.2,.009),(-.127,.037,.022,1.201,.004),
   (-.135,.019,.016,1.202,0)]):
  loop=[]
  for i in range(12):
   a=(i-4)*pi/6; u=cos(a);v=sin(a)
   loop.append(vert((rx*u,y+.006*u*u,cz+rz*v+smile*u*u),'head',(u,v)))
  link(old,loop,'bill',halves('bill',12,1))
  old=loop
 end=vert((0,-.1377,1.201),'head')
 for i in range(12):face([old[i-1],old[i],end],'bill','billtip')
 # crown is a square grid, two swept feather tufts grow from it
 top=[[None]*5 for i in range(5)]
 for i in range(5):
  for j in range(5):
   dx=(i-2)*.05;dy=(j-2)*.047
   top[j][i]=vert((dx,.229+dy,1.436-1.2*(dx**2+dy**2)),'head')
 sew(g[-1],spin(port(top,0,0,4,4),2),'head','crown')
 for j in [0,3]:
  for i in range(4): face(port(top,i,j,1,1),'head','crown')
 for k in [0,1]:
  old=port(top,2*k,1,2,2)
  path=([(-.053,.232,1.456,.046,.039),(-.04,.258,1.476,.043,.031),(-.009,.302,1.487,.039,.022),(.03,.355,1.492,.025,.015),(.073,.407,1.488,.014,.011)] if not k else
        [(.061,.223,1.451,.044,.032),(.083,.253,1.464,.042,.024),(.117,.304,1.468,.035,.022),(.155,.346,1.466,.026,.017),(.19,.379,1.455,.014,.012)])
  for j,(x,y,z,r,h) in enumerate(path):
   q=[.24,.82,1.3,1.55,1.86][j]
   row=[]
   for i in range(8):
    a=pi/4*(i-3)
    u=cos(a);v=sin(a)
    row.append(vert((x+r*u,y+h*v*cos(q)-(.1 if j==0 else .44)*r*u,z-h*v*sin(q)),'head',(j,u)))
   link(old,row,'lock',halves('tuft%d'%k,8,3));old=row
  cap(old,'lock','tip%d'%k)
 print('character',len(V),sum(len(f)-2 for f in F))
def kart():
 # cork, annular roll of glass, neck through to the broad shoulders
 def circle(y,r,z=.557):
  return [vert((r*sin(i*pi/10),y,z+r*cos(i*pi/10)+.018*max(0,-cos(i*pi/10))**4)) for i in range(20)]
 def square(y,xr,zr,cz=.551):
  points=[(0,1),(.4,.995),(.702,.98),(.876,.885),(.974,.63),(1,0)]
  loop=[]
  for i in range(20):
   k=i%10
   u,v=points[min(k,10-k)]
   loop.append(vert(((-1 if i>=10 else 1)*u*xr,y,cz+(-1 if 5<i<15 else 1)*zr*v)))
  return loop
 r=circle(-.919921875,.164);cap(r,'cork','bung')
 for j,(y,rad) in enumerate([(-.913,.182),(-.896,.19),(-.701,.201),(-.702,.213),(-.686,.226),(-.656,.226),(-.631,.214),(-.565,.207)]):
  nr=circle(y,rad)
  tag='cork' if j<3 else 'neck'
  link(r,nr,tag,halves(tag,20,5));r=nr
 g=[]
 for j,(y,w,h) in enumerate([(-.534,.29,.191),(-.509,.401,.191),(-.477,.459,.196),(-.401,.49,.195),(.51,.49,.195),(.596,.471,.187),(.64,.419,.164)]):
  nr=square(y,w,h)
  skip=[18,19,0,1,8,9,10,11] if j==4 else []
  if j==5:skip=[18,19,0,1]
  link(r,nr,'glass',lambda i:('throat'+str(i//10) if j<3 else 'backwall' if j==6 else 'glassR' if 2<=i<8 else 'glassL' if 12<=i<18 else 'deck' if i in [0,1,18,19] else 'floor'+str(j)),skip)
  r=nr;g.append(nr)
 cap(r,'glass','backwall')
 # metal sled is inset underneath, continuous with bottle foot
 base=port(g,8,3,4,1)
 def bumper(b,z):
  q=[(0,-.86),(.4,-.86),(.474,-.848),(.51,-.809),(.504,-.749),(.475,-.719),(.426,-.702),(.426,.702),(.475,.719),(.504,.749),(.51,.809),(.474,.848),(.4,.86)]
  q=q+[(0,.86)]+[(-x,y) for x,y in q[-1:0:-1]]
  return [vert((x-math.copysign(b,x) if x else x,y-math.copysign(b,y),z)) for x,y in q]
 r=bumper(.029,.338)
 # patch surface between lid of chassis and bottom of bottle
 f=[vert((V[i][0],V[i][1],.331)) for i in base]
 link(base,f,'base',lambda i:'foot'+str(i//5))
 import mathutils
 def bridge(outline,holes,tag,ch):
  a=outline+sum(holes,[])
  def edges(loop): return [(a.index(i),a.index(j)) for i,j in zip(loop,loop[1:]+loop[:1])]
  xy=[mathutils.Vector(V[i][:2]) for i in a]
  pts,e,faces,*_=mathutils.geometry.delaunay_2d_cdt(xy,sum((edges(q) for q in [outline]+holes),[]),[],0,1e-6)
  assert len(pts)==len(xy)
  for t in faces:
   q=[a[xy.index(pts[i])] for i in t]
   x,y=np.mean([V[i][:2] for i in q],axis=0)
   if not sum((v>y)!=(w>y) and x<u+(t-u)*(y-v)/(w-v) for (u,v,_),(t,w,_) in zip(map(V.__getitem__,outline),map(V.__getitem__,outline[1:]+outline[:1])))%2:continue
   if any(all(i in loop for i in q) for loop in holes):continue
   face(q,tag,ch)
 bridge(r,[f],'base','sill')
 for b,z in [(0,.315),(0,.267),(.012,.244),(.036,.22998046875)]:
  nr=bumper(b,z)
  link(r,nr,'base',lambda i:'rail'+str(0 if i in [6,19] else 1 if i<6 or i>19 else 2)+('b' if i==19 else ''))
  r=nr
 face(r,'base','underside')
 # driver's well and surrounding deck
 front=[g[3][i] for i in range(-2,3)]
 rear=[g[4][i] for i in range(-2,3)]
 edge=[vert((u,-.079,.737)) for u in [-.309,-.19,0,.19,.309]]
 mounts=[]
 r=[edge[0],edge[-1],rear[-1],rear[0]]
 face([front[0],edge[0],rear[0]],'glass','deck')
 face([front[-1],edge[-1],rear[-1]],'glass','deck')
 rim=edge+rear[::-1]
 def tub(w,h,y,z):
  return [vert((w*sin(a*pi/5),y-h*cos(a*pi/5),z)) for a in [-2,-1,0,1,2,3,4,5,6,7]]
 for j,(w,h,z) in enumerate([(.311,.274,.732),(.295,.265,.699),(.273,.251,.614)]):
  nr=tub(w,h,.219,z)
  link(rim,nr,'glass' if j==0 else 'tub','coaming' if j==0 else halves('well',10,3))
  rim=nr
 cap(rim,'tub','wellbottom')
 # seat pad
 r=rear+[g[5][i] for i in range(2,-3,-1)]
 for j,(z,w,y,d) in enumerate([(.757,.344,.553,.054),(.875,.34,.576,.056),(.91,.317,.586,.052),(.93,.282,.597,.032)]):
  nr=[]
  for i in range(10):
   k=i if i<5 else 9-i
   u=[-1,-.849,0,.849,1][k]
   nr.append(vert((w*u,y+(-1 if i<5 else 1)*d*(.52 if abs(u)==1 else 1)-.025*u*u,z-.015*(u*u if j else 0))))
  link(r,nr,'seat',halves('pad',10))
  r=nr
 cap(r,'seat','pad1')
 # black steering yoke with an integral centre spoke
 wheel=[]
 for j in range(15):
  a=(j-7)*math.radians(16.7)
  row=[]
  for i in range(6):
   b=i*pi/3
   radius=.148+.027*cos(b)
   t=.028*sin(b)
   row.append(vert((sin(a)*radius,-.193-.56*cos(a)*radius+.828*t,.824+.828*cos(a)*radius+.56*t)))
  if j in [0,14]:
   for i in row:
    x,y,z=V[i];V[i]=(x,y-.021,.74)
  if j:link(wheel[-1],row,'wheel',halves('rim',6,0),[2,3] if j in (7,8) else ())
  wheel.append(row)
 r=port(wheel,2,6,2,2)
 for j,(y,z,rx,ry) in enumerate([(-.232,.886,.027,.019),(-.203,.843,.026,.02),(-.21,.811,.039,.037),(-.277,.74,.045,.044)]):
  nr=[]
  for i in range(8):
   a=(i-5)*pi/4
   nr.append(vert((rx*cos(a),y+ry*sin(a),z+(.012 if j<3 else 0)*sin(a))))
  link(r,nr,'wheel',halves('post',8,1));r=nr
 import mathutils
 outline=front+edge[::-1]
 holes=[wheel[0],wheel[-1],r]
 a=outline+sum(holes,[])
 for i in a:
  x,y,z=V[i]; V[i]=(x,y,.74)
 def edges(loop): return [(a.index(i),a.index(j)) for i,j in zip(loop,loop[1:]+loop[:1])]
 xy=[mathutils.Vector(V[i][:2]) for i in a]
 pts,e,faces,*_=mathutils.geometry.delaunay_2d_cdt(xy,sum((edges(q) for q in [outline]+holes),[]),[],0,1e-6)
 assert len(pts)==len(xy)
 for t in faces:
  f=[a[xy.index(pts[i])] for i in t]
  if any(all(i in loop for i in f) for loop in holes):continue
  face(f,'glass','deck')
 for f in F:
  for a,b in zip(f,f[1:]+f[:1]):
   pa,pb=np.array(V[a]),np.array(V[b]);e=pb-pa;d=np.linalg.norm(e)
   if d<.0083:
    shift=e*(.0084/d-1)*.5;V[a],V[b]=tuple(pa-shift),tuple(pb+shift)
 mx=max(z for _,_,z in V)
 for i,(x,y,z) in enumerate(V):
  if z>1.44:V[i]=x,y,1.44+(z-1.44)*(.0687890625/(mx-1.44))
 print('total' ,len(V),sum(len(f)-2 for f in F))
