"""Hanne. Dimensions for modelling are millimetres. Each ring is an edge loop.
Open regions in a grid are continued by another grid sharing the rim."""
import bpy,bmesh,numpy as np
from math import sin,cos,pi,radians,sqrt,atan2,exp
from mathutils import Vector
from collections import Counter
V=[]; W=[]; F=[]; T=[]; UV=[]
boxes={'head':(5,5,532,320),'armL':(547,5,231,320),'armR':(788,5,231,320),
 'coat':(5,335,556,380),'legL':(571,335,219,380),'legR':(800,335,219,380),
 'plume':(5,725,127,294),'curl':(142,725,111,294),'fall':(263,725,113,294),
 'sweep':(386,725,119,183),'fringe':(386,918,119,101),
 'thumbL':(515,725,107,109),'thumbR':(632,725,107,109),
 'earL':(515,844,107,97),'earR':(632,844,107,97),
 'soleL':(749,725,56,79),'soleR':(815,725,56,79),
 'knot':(749,814,121,72),'tieA':(881,725,76,76),'tieB':(881,811,76,75),
 'mallet':(749,896,208,123),'haft':(967,725,52,294),
 'faceL':(515,951,68,68),'faceR':(593,951,68,68),'base':(671,951,68,68)}
def sat(a):return max(0,min(1,a))
def smooth(a):
 a=sat(a);return a*a*(3-2*a)
def vert(p,w):
 V.append(Vector(p));W.append({w:1} if isinstance(w,str) else w.copy());return len(V)-1
def mix(a,b,x):return {a:1-x,b:x}
def poly(key,vi,uv):
 if len(vi)==4:
  a,b,c,d=[V[j] for j in vi]
  ids=((0,1,2),(2,3,0)) if (c-a).length<=(d-b).length else ((1,2,3),(3,0,1))
  for idx in ids:poly(key,[vi[i] for i in idx],[uv[i] for i in idx])
 else:
  F.append(vi);T.append(key);UV.append(uv)
def strip(key,grid,vs,exclude=lambda i,j:False,us=None,cut=0,rows=None):
 n=len(grid[0]);cut%=n
 if us is None:us=[k/n for k in range(n+1)]
 for j,(A,B) in enumerate(zip(grid,grid[1:])):
  for k in range(n):
   i=(k+cut)%n;l=(i+1)%n
   if exclude(i,j):continue
   u,w=us[k:k+2];v,z=vs[j:j+2]
   if len(B)==1:poly(key,[A[i],A[l],B[0]],[(u,v),(w,v),((u+w)/2,z)])
   else:poly(key,[A[i],A[l],B[l],B[i]],[(u,v),(w,v),(w,z),(u,z)])
def rim(g,i0,i1,j0,j1):
 n=len(g[0])
 return [g[j][i%n] for i,j in ([(i,j0) for i in range(i0,i1)]+[(i1,j) for j in range(j0,j1)]+[(i,j1) for i in range(i1,i0,-1)]+[(i0,j) for j in range(j1,j0,-1)])]
def bridge(key,A,B,v,w,cutA=0,cutB=0,us=None):
 a=A[cutA:]+A[:cutA];b=B[cutB:]+B[:cutB]
 i=j=0;n=len(a);m=len(b)
 while i<n or j<m:
  p,q=i/n,j/m if not us else us[j]
  r=(j+1)/m if not us else us[min(j+1,m)]
  if (i+1)/n<(j+1)/m:
   poly(key,[a[i%n],a[(i+1)%n],b[j%m]],[(p,v),((i+1)/n,v),(q,w)]);i+=1
  else:
   poly(key,[a[i%n],b[(j+1)%m],b[j%m]],[(p,v),(r,w),(q,w)]);j+=1
def cap(key,A,uv,w):
 m=vert(sum([V[i] for i in A],Vector())/len(A),w)
 for k in range(len(A)):poly(key,[A[k-1],A[k],m],[uv[k-1],uv[k],(.5,.5)])
def side(s):return 'L' if s<0 else 'R'
def core(z):
 if z>1100:return mix('chest','neck',smooth((z-1140)/80)*.83)
 if z>=860:return mix('spine','chest',smooth((z-846)/142))
 return mix('hips','spine',smooth((z-691)/169))
def sp(x,p):return abs(x)**p*(1 if x>=0 else -1)
# skirt return, flared hem, waist and belt rolls, cuirass, collar and throat
torso=[]
def trunk():
 for j,(z,r,f,b) in enumerate([
  (524,230,144,143),(496,258,165,163),(516,259,166,164),(666,229,155,157),
  (778,186,135,134),(784,195,146,140),(846,188,141,134),(853,178,132,126),
  (921,166,155,126),(969,184,182,130),(1030,194,184,130),(1114,200,149,121),
  (1152,181,116,108),(1170,108,88,81),(1191,90,77,77),(1214,78,63,69)]):
  a=[]
  for i in range(16):
   t=pi*i/8;c=cos(t);s=sin(t)
   x=r*sp(s,.90);y=-(f if c>0 else b)*sp(c,.93)
   h=z;w=core(z)
   if j<=4:
    fold=(sin(t*7+.65)+.53*sin(t*11+1.1))*[3,5,5,3,1][j]
    x+=s*fold;y-=c*fold
    h+=abs(s)**3*22*(1-min(1,j/4))+3*sin(3*t+.6)
    if j<4:
     k=smooth((730-z)/260)
     w=mix('hips','leg'+side(x),(.27+.48*abs(s))*k)
     if abs(x)<1:w={'hips':1-.24*k,'legL':.12*k,'legR':.12*k}
   elif j<8:
    h+=5*sin(t-.6)-4*c
   if 9<=j<=12:
    if abs(s)>.85:
     x=sp(s,1)*[149,165,168,162][j-9]
     if abs(c)>.01:y=-(81 if c>0 else -76)
     if j==12:h+=14-18*abs(c)
     if j==9:h+=31+10*abs(c)
     q=[.27,.36,.38,.33][j-9] if abs(c)>.1 else [.37,.45,.50,.49][j-9]
     w=mix('chest','arm'+side(s),q)
    elif abs(s)>.6:w=mix('chest','arm'+side(s),.10)
   if j==13:h-=c*12
   if j==15:w=mix('neck','head',.45)
   a.append(vert((x,y,h),w))
  torso.append(a)
 strip('coat',torso,[1,.964,.94,.762,.642,.621,.54,.521,.455,.385,.317,.222,.163,.103,.066,0],
       lambda i,j:9<=j<12 and i in (3,4,11,12),cut=8)
# legs share an inseam with each other and an outer border with the skirt.
def legs():
 cr=[vert((0,y,525),{'hips':.7,'legL':.15,'legR':.15}) for y in (80,0,-80)]
 for sign in [-1,1]:
  k=side(sign);L='leg'+k;S='shin'+k;B='foot'+k
  g=[[torso[0][i*sign%16] for i in range(9)]+cr]
  # z, centre, lateral, front and rear lengths relative to ankle
  for j,(z,c,r,f,b) in enumerate([
   (490,122,106,124,100),(416,127,98,116,84),(374,135,103,100,99),(350,137,109,97,108),
   (306,136,83,84,82),(299,136,105,107,102),(276,137,106,109,104),(200,138,112,112,111),
   (205,138,87,91,91),(177,139,87,135,93),(159,139,94,195,96),(126,139,103,234,100),
   (62,139,105,247,101),(53,139,112,256,108),(12,139,112,256,108),(0,139,105,249,101)]):
   A=[]
   for i in range(12):
    t=i*pi/6;sn=sin(t);co=cos(t)
    h=z
    if j<5:h+=sin(t*2+j*.89)*9+(7 if j==3 else 0)*sin(3*t+.7)
    if j in (5,6):h+=3*sn-2*co
    if j in (7,8):h+=29*max(0,co)**3-11*sn
    if j in (9,10,11):
     h+=[1,7,3][j-9]*co-10*sn**2
     if j>=10:h-=10*max(0,-co)
    if j in (13,14,15):h+=10*max(0,1-abs(co-.08)*3)
    p=.90 if j<10 else (.91 if j<12 else .77)
    y=(b-f)*.5-(f+b)*.5*sp(co,p)
    x=r*sp(sn,p)*(1+(0 if j<10 else .08*co))
    yaw=.175*smooth((400-z)/220)
    xx=x*cos(yaw)-y*sin(yaw);yy=y*cos(yaw)+x*sin(yaw)
    if j<5:w=mix(L,S,smooth((473-h)/161))
    else:w=mix(S,B,smooth((192-h)/105))
    A.append(vert((sign*(c+xx),yy,h),w))
   g.append(A)
  vs=[0,.065,.16,.22,.251,.317,.338,.374,.485,.52,.61,.71,.76,.85,.88,.967,1]
  strip(L,g,vs,cut=6)
  cap('sole'+k,g[-1],[(.5+.5*sp(sin(t*pi/6),.67),.5+.5*sp(cos(t*pi/6),.67)) for t in range(12)],B)
def arms():
 for s in (-1,1):
  k=side(s);arm='arm'+k;fore='fore'+k;hand='hand'+k
  # cross section starts 54 degrees inside of anterior line
  g=[[torso[j][(s*i)%16] for j,i in [(9,3),(10,3),(11,3),(12,3),(12,4),(12,5),(11,5),(10,5),(9,5),(9,4)]]]
  # radius across, radius in depth, axial distance, shift in outer direction, orientation
  for j,(r,d,h,off,tilt) in enumerate([
   (108,115,62,21,.61),(101,107,111,9,.6),(112,119,119,7,.61),
   (113,116,158,5,.61),(90,92,167,4,.61),(92,94,192,5,.58),
   (81,85,232,7,.57),(91,94,284,10,.57),(75,81,331,11,.56),
   (94,96,339,11,.54),(91,93,357,11,.54),(72,75,430,10,.48),
   (59,61,438,9,.45),(58,74,482,7,.34),(54,80,524,-6,.17),
   (48,76,566,-27,-.14),(37,68,596,-55,-.52),(24,55,604,-76,-.69)]):
   A=[]
   for i in range(10):
    t=radians(i*36-54)
    co=cos(t);si=sin(t)
    # palm flattened, fingers slightly twisted in
    aa=r*sp(si,.84 if j>=13 else .97)
    bb=-d*sp(co,.81 if j>=13 else .97)
    if j>=13:
     a=.61 if j>=14 else .374
     aa,bb=aa*cos(a)+bb*sin(a),bb*cos(a)-aa*sin(a)
    H=h
    if j>=15:H-=(1-co)*[2,6,8][j-15]
    if j in (1,2,3,4):H+=4*sin(t*2-.7)
    if j==0:H+=max(0,-si)*35-3*max(0,si)
    add=[(-4,25),(12,36),(18,53),(20,50),(23,35),(24,28),(25,21),(23,22),(25,24),(24,25),(25,23),(25,7),(25,6),(25,4),(25,3),(23,1),(21,1),(20,1)][j]
    aa+=add[0]+add[1]*max(0,-si)
    if j in [1,2,3,4]:H+=max(0,-si)*(24-j*5)
    if j==1:H-=max(0,si)*16
    if j>=15:aa+=4*co
    if j==0:aa-=2*sat(si)
    if j==1:aa-=4*sat(si)
    x=196+.588*H+.809*off+sqrt(1-tilt**2)*aa
    z=1101.6-.809*H+.588*off+tilt*aa
    y=bb-17*sat((h-230)/208)-17*sat((h-428)/200)
    if j==0:w=mix('chest',arm,.71 if si>0 else .59)
    elif j==1:w=mix('chest',arm,.92)
    elif j<10:w=mix(arm,fore,smooth((h-146)/169))
    else:w=mix(fore,hand,smooth((h-392)/89))
    A.append(vert((s*x,y,z),w))
   g.append(A)
  # Partial extra shoulder loop across the deltoid from front to back.
  mid={}
  for i in [3,4,5]:
   pt=V[g[0][i]]*.43+V[g[1][i]]*.57
   pt+=Vector((s*(13 if i==4 else 8),(i-4)*10,26 if i==4 else 19))
   mid[i]=vert(pt,mix('chest',arm,.584))
  for i in range(2,6):
   u=(i+2)*.1
   h=.049
   a,b,c,d=g[0][i],g[0][i+1],g[1][i+1],g[1][i]
   L,R=mid.get(i),mid.get(i+1)
   TL=(u,0);TR=(u+.1,0);BL=(u,.089);BR=(u+.1,.089);ML=(u,h);MR=(u+.1,h)
   if not L:
    poly(arm,[a,b,R],[TL,TR,MR]);poly(arm,[a,R,d],[TL,MR,BL]);poly(arm,[d,R,c],[BL,MR,BR])
   elif not R:
    poly(arm,[a,b,L],[TL,TR,ML]);poly(arm,[b,c,L],[TR,BR,ML]);poly(arm,[L,c,d],[ML,BR,BL])
   else:
    poly(arm,[a,b,R,L],[TL,TR,MR,ML]);poly(arm,[L,R,c,d],[ML,MR,BR,BL])
  # thumb base on the front and palm side
  g.append([vert((s*486,-32,559),hand)])
  vs=[0,.089,.152,.169,.226,.244,.28,.342,.418,.496,.52,.551,.669,.695,.762,.825,.89,.941,.98,1]
  strip(arm,g,vs,lambda i,j: (i in (0,1) and 13<=j<15) or (j==0 and 2<=i<6),cut=8)
  # thumb local coords
  q=rim(g,0,2,13,15)
  A=[q]
  for (x,y,z,r,d,al,bet) in [(443,-110,686,34,32,.70,.52),(423,-121,655,32,31,.35,.16),(424,-121,632,25,25,-.18,0)]:
   B=[]
   axis=Vector((-al,-bet,-sqrt(1-al**2-bet**2)))
   U=Vector((.62,-.785,0));U=(U-axis*U.dot(axis)).normalized();D=U.cross(axis)
   for i in range(8):
    t=radians(i*45)
    X,Y,Z=Vector((x,y,z))+U*(r*cos(t))+D*(d*sin(t))
    B.append(vert((s*X,Y,Z),hand))
   A.append(B)
  A.append([vert((s*432,-119,617),hand)])
  orient(A)
  strip('thumb'+k,A,[0,.34,.63,.88,1])
def orient(g):
 # match a bridge to the perimeter of the cutout
 base=g[0];n=len(base)
 def cost(seq):return sum((V[i]-V[j]).length_squared for i,j in zip(seq,g[1]))
 g[0]=min([q[i:]+q[:i] for q in [base,base[::-1]] for i in range(n)],key=cost)
ang=[0,6,12,21,32,45,60,75,92,113,143,180]
ang=ang+[-a for a in ang[-2:0:-1]]
head=[]
def skull():
 # front height, temple height, nape height, width, nose plane, occiput, nose relief
 for j,(zf,zs,zb,r,f,b,nose) in enumerate([
  (1221,1256,1263,95,142,82,0),(1239,1270,1277,124,165,99,0),
  (1271,1286,1291,144,174,118,0),(1298,1304,1306,152,179,129,0),
  (1323,1334,1321,155,175,139,8),(1341,1360,1337,157,177,145,36),
  (1357,1382,1354,160,178,151,38),(1397,1411,1368,162,177,155,12),
  (1441,1433,1380,163,182,160,5),(1496,1450,1394,161,175,166,0),
  (1520,1468,1417,165,166,169,0),(1530,1479,1427,183,180,180,0),
  (1563,1516,1460,186,163,180,0),(1587,1544,1496,173,133,162,0),
  (1599,1566,1534,140,92,137,0),(1603,1584,1565,90,46,92,0)]):
  A=[]
  for t in ang:
   a=radians(t);s=sin(a);c=cos(a)
   z=zs+(zf-zs)*max(0,c)**(2 if j<4 else .86)+(zb-zs)*max(0,-c)
   if j<9 and c>0:z=zf+(zs-zf)*smooth((abs(t)-45)/47)
   if j<3 and c>0:z+=max(0,1-c)*[25,18,10][j]*smooth((92-abs(t))/32)
   y=(b-f)*.5-(b+f)*.5*c
   x=r*s
   if j>=2 and j<=10 and c>0:
    y-=13*sin(2*a)**2
    y-=nose*exp(-(abs(x)/(37 if j<7 else 25))**2)
    if j==5:y-=6*exp(-((abs(x)-33)/15)**2)
    if j==7:y+=6*exp(-((abs(x)-43)/22)**2)-3*exp(-((abs(x)-80)/25)**2)
    if j in (2,3):y-=(6 if j==2 else 8)*exp(-(abs(x)/51)**2)
    if j in (5,6):y-=6*exp(-((abs(x)-95)/30)**2)
    if j>=8:y-=(24 if j==9 else 16)*exp(-((x+76)/48)**2)
    if j in [4,7] and abs(t)<10:y+=3
   if j in (9,10,11) and -60<t<0:
    z+=[13,6,4][j-9]*exp(-((t+18)/14)**2)
   if j>=10:
    z+=8*sin(2*a+.5)*max(0,c)
    y-=7*cos(a*3)
   W0='head' if j>=2 or c>.45 else mix('neck','head',.73+.13*j)
   x*=1.072
   if j in [3,4,5,6,7] and 75<=abs(t)<=113:
    y=-19+.505*(y+19)
    z=1356+.74*(z-1356)
   if j in (3,7) and abs(t) in (75,113):z+=(8 if j==3 else -8)
   A.append(vert((x,y,z),W0))
  head.append(A)
 head.append([vert((0,28,1597),'head')])
 def skip(i,j):
  if j==9 and i in [17,18]:return True
  if j>=3 and j<7 and i in (7,8,13,14):return True
  return 13<=j<15 and 10<=i<12
 # unequal angular spacing preserves most pixels for the portrait
 us=[0,.061,.101,.136,.165,.205,.257,.318,.38,.429,.465,.5]
 us=us+[1-a for a in us[-2::-1]]
 strip('head',head,[.949,.904,.834,.77,.713,.669,.625,.539,.442,.344,.276,.242,.172,.112,.065,.025,0],
       skip,us,11)
 bridge('head',torso[-1],head[0],1,.949,8,11,us)
 for s in (-1,1):
  k=side(s)
  # The helix is a tilted ellipse standing out from the cheek. Front of
  # the ear has a planar chart, with a broad lobe for the painted earring.
  root=rim(head,7 if s==1 else 13,9 if s==1 else 15,3,7)
  shell=[];helix=[]
  for i in range(12):
   a=i*pi/6;c=cos(a);t=sin(a)
   x=186+24*c+7*t
   z=1357+46*t
   shell.append(vert((s*(x+2-3*c),-15+19*c+4*t,z+1*t),'head'))
   helix.append(vert((s*(x+2),-35+18*c+3*t,z),'head'))
  A=[root,shell];orient(A);root=A[0]
  mid=vert((s*188,-32,1356),'head')
  def point(i,r):return (.5+r*cos(i*pi/6),.5-r*sin(i*pi/6))
  for i in range(12):
   j=(i+1)%12
   for A,B,h,v in [(root,shell,.5,.43),(shell,helix,.43,.355)]:
    poly('ear'+k,[A[i],A[j],B[j],B[i]],[point(i,h),point(j,h),point(j,v),point(i,v)])
   poly('ear'+k,[helix[i],helix[j],mid],[point(i,.355),point(j,.355),(.5,.5)])
locks={}
def lock(name,base,rows,direction):
 A=[base];prev=Vector(direction)
 for j,(x,y,z,r,d) in enumerate(rows[:-1]):
  center=Vector((x,y,z))
  before=Vector(rows[j-1][:3]) if j else sum([V[i] for i in base],Vector())/len(base)
  axis=(Vector(rows[j+1][:3])-before).normalized()
  u=(prev-axis*prev.dot(axis)).normalized();prev=u
  v=axis.cross(u)
  B=[]
  for i in range(len(base)):
   a=i*2*pi/len(base)
   B.append(vert(center+u*(r*sp(cos(a),.88))+v*(d*sp(sin(a),.88)),'head'))
  A.append(B)
 orient(A);A.append([vert(rows[-1][:3],'head')])
 locks[name]=A
 strip(name,A,np.linspace(0,1,len(A)),cut=4)
def hair():
 lock('fringe',rim(head,17,19,9,10),[
  (-96,-190,1511,22,27),(-124,-190,1495,28,28),(-154,-176,1478,24,23),
  (-173,-136,1478,16,15),(-181,-96,1500,0,0)],(0,0,1))
 # The folded scarf, tie ends and locks all share edges with the scalp.
 # A cinched neck splits into four quadrants, each continued by one lock.
 collar=rim(head,10,12,13,15)
 for k,point in {(13,10):(81,141,1501),(13,11):(0,169,1482),
                (14,10):(105,111,1532),(14,11):(0,139,1534),
                (15,10):(74,69,1578),(15,11):(0,56,1590)}.items():
  j,i=k
  for sign in [-1,1]:V[head[j][sign*i]]=Vector((point[0]*sign,*point[1:]))
 scarf=[collar]
 for x,y,z,r,d in [(10,153,1554,98,76),(24,193,1575,77,59)]:
  row=[]
  for i in range(8):
   t=i*pi/4;c=cos(t);s=sin(t)
   puff=1+.18*max(0,-c)
   row.append(vert((x+r*c*puff,y-d*s*.57-10*c,z+d*s*.82+6*c),'head'))
  scarf.append(row)
 orient(scarf)
 strip('knot',scarf,[0,.50,1],lambda i,j:j==1 and i in [3,4],cut=0)
 lock('tieA',rim(scarf,3,4,1,2),[
  (-125,163,1575,36,34),(-149,131,1545,33,19),(-179,121,1503,35,16),
  (-196,109,1438,0,0)],(0,1,0))
 lock('tieB',rim(scarf,4,5,1,2),[
  (-107,207,1537,29,21),(-160,217,1496,38,23),(-167,201,1433,29,22),
  (-154,169,1353,0,0)],(1,0,0))
 end=scarf[-1]
 mid=vert((35,206,1572),'head')
 ribs=[vert((V[end[2*i]]+V[mid])*.5+Vector((1,5,1)),'head') for i in range(4)]
 def part(i):return [end[2*i],end[2*i+1],end[(2*i+2)%8],ribs[(i+1)%4],mid,ribs[i]]
 # Upper, outermost hooked lock, swept to her left.
 lock('sweep',part(0),[
  (91,206,1633,52,52),(158,212,1615,66,59),(205,211,1573,64,59),
  (221,206,1524,57,57),(246,194,1484,43,39),(287,178,1494,25,26),
  (305,139,1553,0,0)],(0,1,0))
 # High left arc and centre cascade.
 lock('plume',part(1),[
  (-7,263,1635,56,48),(-9,331,1612,84,68),(-5,381,1554,86,69),
  (11,395,1482,89,67),(-14,381,1409,75,62),(-43,365,1351,61,56),
  (-47,336,1291,50,43),(-16,318,1258,28,25),(38,285,1264,0,0)],(1,0,0))
 lock('curl',part(2),[
  (-22,251,1536,41,35),(-69,269,1492,63,51),(-84,258,1436,69,49),
  (-55,227,1380,56,47),(-30,207,1326,50,44),(-54,188,1283,30,26),
  (-106,167,1279,0,0)],(1,0,0))
 lock('fall',part(3),[
  (94,266,1527,47,41),(153,312,1504,71,65),(194,303,1444,78,69),
  (206,272,1396,78,74),(223,233,1345,60,60),(209,192,1290,45,44),
  (174,164,1264,23,22),(124,145,1286,0,0)],(1,0,0))
def hammer():
 # Forged head and tapered haft share a squared socket, with keeper band.
 def h(x,y,z):return vert((-147+x+.166*z,-171+y-.28*x-.029*z,747+z-.166*x+.04*y),'hips')
 A=[]
 octa=[(-.68,-1),(.68,-1),(1,-.68),(1,.68),(.68,1),(-.68,1),(-1,.68),(-1,-.68)]
 for x,r in [(-78,34),(-68,44),(-32,41),(32,41),(65,32),(76,24)]:
  A.append([h(x,r*y,r*z) for y,z in octa])
 strip('mallet',A,[0,.105,.321,.673,.89,1],lambda i,j:j==2 and i==0,cut=3)
 for i,k in [(0,'L'),(-1,'R')]:cap('face'+k,A[i],[(.5+.5*y,.5+.5*z) for y,z in octa],'hips')
 B=[[A[2][0],A[3][0],A[3][1],A[2][1]]]
 for z,r in [(-54,23),(-97,24),(-104,32),(-153,33),(-159,24),(-242,28),(-256,22)]:
  B.append([h(r*1.18*cos(t*pi/3),r*1.085*sin(t*pi/3),z) for t in range(6)])
 B[0]=[A[2][0],A[3][0],A[3][1],A[2][1]]
 bridge('haft',B[0],B[1],0,.075,0,4)
 strip('haft',B[1:],[.075,.26,.307,.536,.572,.926,1],cut=4)
 cap('base',B[-1],[(.5+.5*cos(t*pi/3),.5+.5*sin(t*pi/3)) for t in range(6)],'hips')
def simplify():
 # Keep fine spacing over the eyes, lips and nose. Terminate redundant
 # loops on the wrap and nape where the curvatures are much gentler.
 links={}
 for j in (0,1,2,10,11,12,13,14,15):
  for sign in (-1,1):
   for i in range(1,2 if j<11 else 4 if j<14 else 6,2):
    links[head[j][i*sign]]=head[j][(i-1)*sign]
 for j in (2,4,6,8):
  for i in (10,11,12):links[head[j][i]]=head[j-1][i]
 lookup={}
 for tri,t,uv in zip(F,T,UV):
  for i,q in zip(tri,uv):lookup[t,i,int(q[0]>.75)]=q
 for j in reversed(range(len(F))):
  tri,t,uv=F[j],T[j],UV[j]
  if not any(i in links for i in tri):continue
  ids=[links.get(i,i) for i in tri]
  if len(set(ids))<3:
   for arr in (F,T,UV):arr.pop(j)
  else:
   UV[j]=[lookup[t,i,int(q[0]>.75)] for i,q in zip(ids,uv)]
   F[j]=ids
 # Join the two triangle tips on each side of the nape to the crown UVs.
 for t,tri,q in zip(T,F,UV):
  if t=='head' and head[16][0] in tri:
   for i,(u,v) in enumerate(q):
    if v==0 and (u<.10 or u>.90):q[i]=(.061 if u<.1 else .939,0)
def silhouette():
 # Local silhouette refinements along the high arc and curl returns. Subdivide
 # the edge in both charts at a UV seam, interpolate on one surface throughout.
 def bow(key,row,i,nextrow,j,offset):
  ids=locks[key]
  a,b=ids[row][i],ids[nextrow][j]
  m=vert((V[a]+V[b])*.5+Vector(offset),'head')
  hits=0
  for k in range(len(F)):
   if a not in F[k] or b not in F[k]:continue
   hits+=1
   f,q=F[k],UV[k]
   ia=f.index(a);ib=f.index(b);ic=3-ia-ib
   C=f[ic]
   mid=tuple((q[ia][l]+q[ib][l])*.5 for l in range(2))
   F[k]=[a,m,C];UV[k]=[q[ia],mid,q[ic]]
   poly(T[k],[m,b,C],[mid,q[ib],q[ic]])
  assert hits==2
 bow('plume',1,5,2,5,(1,2,2))
 bow('plume',1,3,1,4,(-8,0,5))
 bow('plume',2,4,3,4,(-4,6,6))
 bow('plume',7,3,8,3,(-9,-2,-8))
 bow('plume',8,4,9,0,(4,-5,-9))
 bow('sweep',1,2,2,2,(0,-2,6))
 bow('sweep',2,2,3,2,(8,1,7))
 bow('sweep',4,4,5,4,(-7,1,-4))
 bow('sweep',5,5,6,5,(5,-1,-8))
 bow('sweep',6,0,7,0,(6,0,-1))
 bow('fall',2,5,3,5,(10,4,5))
 bow('fall',5,4,6,4,(8,-3,-7))
 bow('fall',6,4,7,4,(-1,-3,-5))
 bow('fall',7,4,8,0,(-7,-2,-8))
def finish():
 simplify()
 # A light relaxation pass across broad areas. Preserve hard tooling, cuff
 # welts and the custom planes that shape the face.
 from collections import defaultdict
 adj=defaultdict(set)
 tags=defaultdict(set)
 for f,t in zip(F,T):
  for i in f:
   adj[i].update(set(f)-{i})
   tags[i].add(t)
 pos=np.array(V)
 for i in adj:
  x,y,z=pos[i];h=abs(x)
  patch=tags[i]
  strength=0.
  if patch & {'armL','armR'}:
   d=(h-196)*.588+(1101.6-z)*.809
   if d<98:strength=.38
   if d>465:strength=.22
   if d>560:strength=.48
   if len(patch)>1:strength=.24
  if patch & {'thumbL','thumbR'}:strength=.19
  if patch & {'plume','fall','curl','fringe','sweep'}:strength=.29
  if patch & {'knot','tieA','tieB'}:strength=.23
  if patch & {'earL','earR'}:strength=.25
  if patch=={'head'} and z<1300:strength=.17
  if not strength:continue
  nbr=pos[list(adj[i])]-pos[i]
  ww=1/np.linalg.norm(nbr,axis=1)**1.5
  V[i]=Vector(pos[i]+strength*np.average(nbr,axis=0,weights=ww))
 # Let the arches of the two high locks read as a single mass at the root.
 # Position the covering rim as a continuous arc across the part.
 def adjust(tag,row,changes):
  for i,delta in changes.items():
   V[locks[tag][row][i]]+=Vector(delta)
 adjust('plume',1,{3:(-4,-6,4),4:(1,-4,-5),5:(24,8,8)})
 adjust('plume',2,{4:(18,0,4),5:(47,-5,5)})
 adjust('plume',3,{4:(-4,-1,20),5:(14,-11,18)})
 adjust('plume',4,{3:(-5,3,10),4:(0,1,9),5:(0,-2,5)})
 adjust('plume',6,{3:(-2,-4,0),4:(1,1,5)})
 adjust('plume',7,{3:(-13,-6,1),4:(-17,1,7),5:(-10,5,4)})
 adjust('plume',8,{3:(-4,0,-6),4:(-10,-7,-2),5:(4,-3,0)})
 adjust('plume',9,{0:(23,-21,9)})
 adjust('plume',8,{4:(1,3,6),3:(3,1,7)})
 adjust('sweep',1,{1:(-8,10,3),2:(-48,18,-1),3:(-11,0,4)})
 adjust('sweep',2,{1:(-7,0,-1),2:(-21,-9,0),3:(-2,-4,6),4:(2,-5,-9)})
 adjust('sweep',3,{1:(-6,2,3),2:(-23,-2,16),3:(0,-4,0),4:(-12,-2,1)})
 adjust('sweep',4,{1:(-5,1,4),2:(-6,0,7),3:(-2,-7,1),4:(-12,0,-5)})
 adjust('sweep',5,{0:(10,0,-3),3:(4,-8,0),4:(-6,0,-1),5:(-2,1,1)})
 adjust('sweep',6,{0:(2,-3,5),1:(6,-4,3),2:(5,-5,6),4:(-6,-7,-7),5:(-7,-3,-8)})
 adjust('sweep',7,{0:(-9,-12,6)})
 adjust('sweep',6,{0:(-3,1,3),4:(0,0,-3),5:(0,-2,5)})
 adjust('tieB',1,{0:(0,-9,-4)})
 adjust('curl',1,{2:(0,5,-1),3:(0,4,0),4:(-7,9,7),5:(0,7,4)})
 adjust('curl',2,{3:(-8,8,7),4:(-6,11,54),5:(0,0,14)})
 adjust('curl',3,{4:(0,10,-2)})
 adjust('curl',2,{3:(1,1,21),4:(-2,-1,8)})
 adjust('curl',1,{3:(-3,0,9),4:(-4,1,3)})
 adjust('curl',4,{0:(10,5,2),1:(12,1,0)})
 adjust('curl',5,{0:(11,1,-4),1:(11,0,-3)})
 adjust('fall',1,{4:(-1,0,12)})
 adjust('fall',2,{0:(-1,3,1),4:(-11,2,38),5:(-9,3,31)})
 adjust('fall',3,{4:(-9,8,12),5:(-6,3,2)})
 adjust('fall',4,{4:(-5,12,6),5:(-5,1,-4)})
 adjust('fall',5,{4:(12,8,1),5:(-9,-6,-5),0:(-3,-5,0)})
 adjust('fall',6,{3:(4,-7,-6),4:(0,-10,7),5:(-2,0,1)})
 adjust('fall',4,{1:(-23,-16,0),2:(-21,-9,2),0:(-7,2,1)})
 adjust('fall',5,{1:(-16,-9,4),2:(-13,-6,1)})
 adjust('fall',7,{2:(-2,-4,2),3:(-7,0,7),4:(3,-2,-3)})
 adjust('fall',8,{0:(-16,-6,12)})
 adjust('fall',7,{4:(-4,-2,4)})
 # Curve the long cascade across the back, with the last turned tip
 # falling free of the inner lock seen behind the ear.
 for row,dx,dy in [(4,8,1),(5,48,12),(6,89,10),(7,98,5),(8,78,10),(9,58,8)]:
  adjust('plume',row,{i:(dx,dy,0) for i in range(len(locks['plume'][row]))})
 adjust('plume',8,{0:(0,4,-9),3:(-8,-10,6)})
 adjust('sweep',2,{4:(-2,-1,-11),5:(1,-5,-9)})
 adjust('sweep',3,{4:(-6,0,-9)})
 # Emphasize the rounding on the lobes and taper the rear ear attachments.
 for j in (3,4,5,6,7):
  for i in [9,13]:
   p=V[head[j][i]]
   p[1]-=10 if j in (3,7) else 5
 # Smooth the armhole blend on all sides, including under the arm.
 for k in ('armL','armR'):
  for _ in range(3):
   prev=[w.get(k,0) for w in W]
   for i in adj:
    if set(W[i])!={'chest',k}:continue
    js=list(adj[i])
    length=np.linalg.norm(pos[js]-pos[i],axis=1)
    average=np.average([prev[j] for j in js],weights=1/length**1.3)
    W[i]=mix('chest',k,.54*prev[i]+.46*average)
 # Relax very short edges at concave creases and inside rolled hems.
 for _ in range(3):
  for i in adj:
   for j in adj[i]:
    if i>=j:continue
    d=V[i]-V[j]
    if d.length<10.3:
     offset=d*((10.45-d.length)*.5/d.length)
     V[i]+=offset
     V[j]-=offset
 silhouette()
 top=max(p[2] for p in V)
 for p in V:
  if p[2]>1610:p[2]=1610+(p[2]-1610)*80/(top-1610)
def mesh(arm):
 import rig
 trunk();legs();arms();skull();hair();hammer();finish()
 used=sorted(set(i for f in F for i in f));remap={k:i for i,k in enumerate(used)}
 print('faces',len(F),Counter(T),'verts',len(used))
 data=bpy.data.meshes.new('body')
 data.from_pydata([V[i]*.001 for i in used],[],[[remap[i] for i in f] for f in F])
 data.update()
 uv=data.uv_layers.new()
 a=[]
 for key,pts in zip(T,UV):
  x,y,w,h=boxes[key]
  for u,v in pts:a.extend(((x+w*u)/1024,1-(y+h*v)/1024))
 uv.data.foreach_set('uv',np.array(a,dtype='f'))
 data.attributes.new('cloth','INT','FACE').data.foreach_set('value',np.array([list(boxes).index(t) for t in T],dtype='i'))
 o=bpy.data.objects.new('body',data)
 bpy.context.collection.objects.link(o)
 bm=bmesh.new();bm.from_mesh(data)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 print('non-manifold',sum(not e.is_manifold for e in bm.edges))
 bm.to_mesh(data);bm.free()
 data.update()
 for p in data.polygons:p.use_smooth=True
 for b in arm.data.bones:o.vertex_groups.new(name=b.name)
 for i in used:
  for k,w in W[i].items():
   if w>.0001:o.vertex_groups[k].add([remap[i]],w,'REPLACE')
 rig.bind(o,arm)
 return o
