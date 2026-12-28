"""Editable control cages. Units are millimetres. Each chart is unwrapped along the flow of the rings."""
import numpy as np
from math import *
from collections import defaultdict,Counter
P=[];W=[];F=[];C={};hard=set()
def weight(a,b,t):
 t=min(1,max(0,t));return {a:1-t,b:t}
def vert(p,w):
 P.append(np.array(p,dtype=float))
 W.append({w:1} if isinstance(w,str) else {k:v for k,v in w.items() if v>0})
 return len(P)-1
def rim(r,cyc=True):
 for a,b in zip(r,r[1:]+r[:int(cyc)]):hard.add(tuple(sorted((a,b))))
def chart(name,size):
 assert name not in C,name
 C[name]=size
def tri(n,f,u):
 F.append((n,tuple(f),tuple(u)))
def quad(n,f,u):
 a,b,c,d=f
 if np.linalg.norm(P[b]-P[d])<np.linalg.norm(P[c]-P[a]):f=f[1:]+f[:1];u=u[1:]+u[:1]
 tri(n,f[:3],u[:3]);tri(n,[f[0],f[2],f[3]],[u[0],u[2],u[3]])
def grid(n,size,rows,closed=True,skip=lambda j,i:False,us=None,vs=None,uv=None):
 chart(n,size)
 l=len(rows[0])-int(not closed)
 if vs is None:vs=np.linspace(0,1,len(rows))
 if us is None:us=np.linspace(0,1,l+1)
 for j in range(len(rows)-1):
  for i in range(l):
   if skip(j,i): continue
   ij=[(j,i),(j,i+1),(j+1,i+1),(j+1,i)]
   f=[rows[y][x%len(rows[y])] for y,x in ij]
   u=[(us[x],vs[y]) if uv is None else uv(y,x) for y,x in ij]
   quad(n,f,u)
def cap(n,r,s=30,kink=False,center=None):
 if kink:rim(r)
 if isinstance(s,int):s=(s,s)
 chart(n,s)
 if center is None:center=np.mean([P[i] for i in r],0)
 v=vert(center,W[r[0]])
 def uv(i):
  a=2*pi*i/len(r)
  return (.5+.5*sin(a),.5+.5*cos(a))
 for i,a in enumerate(r):tri(n,[a,r[(i+1)%len(r)],v],[uv(i),uv(i+1),(.5,.5)])
def join(n,size,a,b):
 chart(n,size)
 i=j=0
 while i<len(a) or j<len(b):
  x=i/len(a);y=j/len(b)
  if (i+1)/len(a)<(j+1)/len(b):
   tri(n,[a[i%len(a)],b[j%len(b)],a[(i+1)%len(a)]],[(x,0),(y,1),((i+1)/len(a),0)]);i+=1
  else:
   tri(n,[a[i%len(a)],b[j%len(b)],b[(j+1)%len(b)]],[(x,0),(y,1),((j+1)/len(b),1)]);j+=1
def circle(c,u,v,n,w,offset=0,expo=1):
 def h(x):return copysign(abs(x)**expo,x)
 return [vert(np.array(c)+np.array(u)*h(cos(t))+np.array(v)*h(sin(t)),w) for t in [(i+offset)*2*pi/n for i in range(n)]]
def mirror(x):
 return x+[(-a,b,c) for a,b,c in x[-2:0:-1]]
def person():
 # Saddle to neck. Broad cut-outs are shared with the front of each leg and both sleeves.
 T=[]
 def add(pts,w):
  T.append([vert(p,w if not callable(w) else w(i)) for i,p in enumerate(mirror(pts))])
 add([(0,289,904),(56,293,898),(104,311,891),(152,344,892),(174,395,901),(161,444,906),(121,483,910),(69,502,909),(0,510,905)],'hips')
 add([(0,276,960),(50,273,966),(135,294,971),(183,334,973),(193,387,971),(177,449,973),(133,494,977),(72,518,981),(0,526,982)],'hips')
 add([(0,228,1023),(64,237,1035),(127,270,1047),(165,316,1052),(178,368,1054),(162,420,1056),(125,463,1057),(65,486,1056),(0,491,1055)],weight('hips','spine',.09))
 # y,z,width,front depth, rear,tilt, spine weight
 for j,(y,z,a,b,d,t,w) in enumerate([(302,1090,153,109,128,.43,.36),(273,1115,145,105,123,.64,.6),(236,1130,140,107,122,.80,.85),(169,1180,150,120,126,.87,1),(99,1236,181,143,145,.88,1),(41,1287,192,148,155,.88,1),(-22,1333,195,121,152,.87,1),(-64,1366,173,89,118,.78,1),(-79,1383,100,77,92,.66,1),(-102,1402,81,68,72,.47,1),(-122,1419,74,63,69,.33,1)]):
  pts=[]
  for i in range(9):
   q=i*pi/8
   p=-cos(q)*(d if i>4 else b)
   if i>4 and 3<=j<=7: p+=max(0,(i-6))*[1,6,10,11,4][j-3]
   pts.append((a*sin(q),y+p*cos(t),z+p*sin(t)))
  def tw(i):
   if j>7:return weight('spine','head',[.12,.35,.62][j-8])
   side='R' if i<=8 else 'L'
   if 4<=j<=7 and 3<=min(i,16-i)<=5:return weight('spine','arm'+side,[.12,.29,.40,.39][j-4] if min(i,16-i)==4 else .12)
   return weight('hips','spine',w)
  add(pts,tw)
 def skip(j,i):
  i=min(i,15-i)
  return (j<2 and i<4) or (7<=j<10 and i in (3,4))
 grid('suit',(402,246),T,skip=skip,vs=[0,.084,.17,.235,.276,.33,.437,.552,.653,.754,.839,.91,.95,1])
 cap('seatpants',T[0],66,center=(0,394,883))
 for s,k in [(1,'R'),(-1,'L')]:
  A='arm'+k;B='fore'+k;H='thigh'+k;K='shin'+k
  def sel(j,i):return T[j][i*s]
  leg=[[sel(j,i) for j,i in [(2,1),(2,2),(2,3),(2,4),(1,4),(0,4),(0,3),(0,2),(0,1),(0,0),(1,0),(2,0)]]]
  for point,amt in zip(leg[1:9],[.1,.18,.22,.26,.21,.19,.11,.045]):
   W[point]=weight('hips',H,amt)
  # The leading edge follows the patella to the toe. Angles measured from the top.
  for j,(x,y,z,a,b,t,w) in enumerate([
    (155,226,942,105,102,11,-.70),(192,113,906,96,92,12,-.93),
    (226,12,879,87,81,23,.047),(245,-45,864,87,85,47,.24),
    (249,-68,844,91,90,74,.52),(245,-61,809,86,83,105,.78),
    (238,-20,751,74,73,124,.98),(229,56,661,74,84,126,1),
    (219,139,556,59,64,123,1),(211,183,498,57,66,111,1),
    (210,161,467,64,108,91,1),(212,130,444,68,151,90,1),
    (212,128,412,70,154,90,1),(212,131,392,67,149,90,1)]):
   wt=weight('hips',H,-w) if w<0 else weight(H,K,w)
   r=[]
   for i in range(12):
    q=i*pi/6;az=radians(t);u=sin(q);v=cos(q)
    if j>9:u=copysign(abs(u)**.73,u);v=copysign(abs(v)**.68,v)
    dy=-b*sin(az)*v;dz=b*cos(az)*v
    if j==3 and v<0:dy*=.48;dz*=.56
    if j==4 and v<0:dy*=.49;dz*=.54
    if j==5 and v<0:dy*=.60;dz*=.55
    if j==9 and v<0:dz*=.52
    if j>=10:dz+=max(0,v-.38)*[6,3,7,21][j-10]
    if j==0:dy+=u*27
    if w>=0 and 2<=j<=6:
     # Reinforce the patella in the fully extended stunt
     sblend=[.048,.19,.41,.84,.978][j-2]
     wt=weight(H,K,sblend+(.035 if v<-.3 else -.021))
     if v<-.4:
      dz+=[9,15,0,-11,-8][j-2]*(-v)
    if j<=6 and u<0:
     a2=a-[51,43,16,9,14,18,4][j]*(-u)**1.3
    else: a2=a
    if j==1:dy+=u*23
    r.append(vert((s*(x+a2*u),y+dy,z+dz),wt))
   leg.append(r)
  # chart seam inside leg
  grid('leg'+k,(204,411),[r[9:]+r[:9] for r in leg],vs=[0,.13,.225,.313,.381,.45,.517,.59,.69,.793,.845,.897,.947,.979,1])
  cap('sole'+k,leg[-1],(49,102),True,center=(s*212,130,390))
  # 10 edge armhole with highest point on shoulder
  arm=[[sel(j,i) for j,i in [(10,4),(10,5),(9,5),(8,5),(7,5),(7,4),(7,3),(8,3),(9,3),(10,3)]]]
  # basis start towards head, rotate around to back
  for j,(x,y,z,a,b,axis,up,w) in enumerate([
   (225,-39,1294,88,86,(.87,-.24,-.48),(.34,-.69,.64),-.75),
   (259,-73,1256,86,83,(.64,-.48,-.63),(.24,-.66,.8),-.98),
   (304,-112,1191,71,69,(.53,-.48,-.7),(.36,-.59,.82),0),
   (349,-149,1124,65,66,(.42,-.61,-.68),(.49,-.43,.79),.2),
   (367,-176,1096,68,69,(.21,-.78,-.57),(.53,-.25,.76),.49),
   (372,-210,1073,65,65,(0,-.87,-.49),(.47,-.19,.74),.82),
   (364,-271,1047,65,64,(-.15,-.9,-.4),(.39,0,.9),1),
   (348,-347,1014,49,49,(-.15,-.9,-.4),(.27,0,.9),1),
   (343,-364,1008,47,46,(-.15,-.91,-.39),(.24,0,.9),1),
   (338,-397,996,59,54,(-.1,-.92,-.38),(.11,0,1),1),
   (337,-438,984,60,57,(0,-1,-.26),(0,0,1),1),
   (337,-462,974,55,48,(0,-1,-.14),(0,0,1),1),
   (337,-475,971,48,36,(0,-1,-.05),(0,0,1),1)]):
   # back side of upper arm, transported around the elbow
   axis=np.array(axis);axis=axis/np.linalg.norm(axis)
   v=np.cross(up,axis);v/=np.linalg.norm(v)
   u=np.cross(axis,v)
   wt=weight('spine',A,-w) if w<0 else weight(A,B,w)
   exp=.68 if j>=9 else 1
   arm.append(circle((s*x,y,z),a*u*[s,1,1],b*v*[s,1,1],10,wt,expo=exp))
  grid('arm'+k,(164,283),[r[5:]+r[:5] for r in arm],skip=lambda j,i:j in (9,10) and i==1,vs=[0,.108,.20,.33,.453,.52,.582,.685,.789,.816,.866,.927,.971,1])
  # Curled fingers share a palm, with four rounded crests over the grip
  palm=arm[-1]
  for i in (2,3,7,8):P[palm[i]][0]+=s*(11 if i<5 else -11)
  mid=[vert((s*(337+(i-3)*12.7),-490 if i%2==0 else -476,971-abs(3-i)),B) for i in range(7)]
  chart('knuckle'+k,(53,43))
  def handface(i,j,h):
   tri('knuckle'+k,[i,j,h],[((s*P[q][0]-290)/94,(P[q][2]-921)/100) for q in [i,j,h]])
  handface(palm[7],palm[8],mid[0])
  handface(palm[2],palm[3],mid[6])
  for ii in [[8,9,0,1,2],[7,6,5,4,3]]:
   row=[palm[i] for i in ii]
   t=m=0
   for step in range(10):
    if (t+1)/4<(m+1)/6:
     handface(row[t],row[t+1],mid[m]);t+=1
    else:
     handface(row[t],mid[m],mid[m+1]);m+=1
  thumb=[[arm[j][i] for j,i in [(9,7),(9,6),(10,6),(11,6),(11,7),(10,7)]]]
  for coords in [[(285,-365,991),(294,-366,969),(290,-382,947),(283,-410,937),(270,-416,953),(266,-387,974)],[(281,-374,969),(284,-375,951),(284,-387,936),(276,-405,924),(261,-405,938),(259,-386,957)]]:
   thumb.append([vert((a*s,b,c),B) for a,b,c in coords])
  grid('thumb'+k,(45,30),thumb)
  cap('tip'+k,thumb[-1],16,center=(271*s,-397,919))
 head(T[-1])
def head(neck):
 # curved face inset. First six points of each half ring form one facial latitude
 R=[]
 def layer(front,side,w=1):
  R.append([vert(p,weight('spine','head',w)) for p in mirror(front+side)])
 layer([(0,-300,1439),(30,-294,1440),(53,-272,1446),(68,-252,1453),(82,-232,1459),(94,-211,1460)],[(93,-182,1461),(86,-148,1460),(70,-114,1457),(39,-89,1456),(0,-80,1456)],.87)
 # curvature changes at lip, nose tip, orbit, forehead
 for j,(z,half,ys) in enumerate([
  (1450,73,[333,331,320,302,279,249]),
  (1475,86,[351,350,346,329,303,272]),
  (1492,94,[353,351,344,334,313,280]),
  (1510,101,[365,358,354,340,318,285]),
  (1523,105,[380,361,351,340,321,286]),
  (1540,109,[368,354,348,341,324,288]),
  (1566,111,[365,355,353,346,327,289]),
  (1590,111,[368,366,361,351,331,294]),
  (1621,106,[366,365,359,348,329,302])]):
  ft=[]
  for i,f in enumerate([0,.147,.364,.604,.842,1]):
   zz=z+(1-f**2)*(-6 if j==0 else 0)
   if j==0:zz+=f*f*25
   if j==1:zz+=f*f*10
   if j==8:zz-=f*f*12
   ft.append((half*f,-ys[i],zz))
  s=[
   [(111,-222,1474),(117,-164,1479),(100,-113,1481),(54,-78,1484),(0,-69,1485)],
   [(123,-241,1476),(131,-166,1487),(111,-105,1498),(63,-70,1504),(0,-60,1506)],
   [(131,-250,1485),(143,-171,1500),(121,-96,1519),(66,-58,1529),(0,-47,1532)],
   [(135,-255,1508),(148,-177,1524),(129,-92,1540),(72,-49,1550),(0,-39,1553)],
   [(137,-257,1525),(150,-180,1545),(131,-89,1561),(75,-43,1571),(0,-29,1573)],
   [(140,-263,1543),(151,-184,1565),(132,-92,1582),(74,-42,1591),(0,-27,1593)],
   [(143,-270,1568),(153,-188,1592),(131,-97,1607),(72,-49,1616),(0,-37,1619)],
   [(143,-277,1590),(151,-197,1616),(126,-106,1634),(70,-61,1642),(0,-50,1645)],
   [(140,-281,1613),(145,-204,1639),(121,-117,1654),(65,-77,1663),(0,-68,1666)]][j]
  layer(ft,s)
 layer([(0,-383,1635),(20,-381,1635),(45,-374,1635),(72,-363,1633),(97,-344,1629),(119,-311,1620)],[(138,-277,1632),(139,-203,1656),(112,-130,1671),(62,-90,1675),(0,-81,1678)])
 layer([(0,-385,1647),(22,-383,1647),(48,-375,1646),(74,-361,1642),(97,-341,1638),(118,-309,1636)],[(130,-265,1650),(127,-207,1675),(104,-140,1686),(57,-109,1691),(0,-101,1694)])
 layer([(0,-360,1682),(24,-357,1682),(42,-351,1681),(63,-341,1679),(84,-325,1675),(102,-298,1672)],[(110,-259,1684),(106,-207,1698),(87,-164,1707),(50,-140,1710),(0,-133,1712)])
 layer([(0,-312,1712),(18,-310,1712),(32,-307,1711),(45,-300,1709),(57,-290,1707),(64,-276,1706)],[(72,-251,1711),(68,-214,1719),(54,-184,1722),(31,-172,1723),(0,-168,1723)])
 low=circle((0,-164,1430),(0,-85,-7),(85,0,0),20,weight('spine','head',.83))
 join('throat',(185,31),neck,low)
 grid('under',(215,42),[low,R[0]])
 grid('jaw',(119,44),[r[-5:]+r[:6] for r in R[:2]],False)
 grid('face',(185,164),[r[-5:]+r[:6] for r in R[1:11]],False,skip=lambda j,i:j>=7 and 1<=i<8,uv=lambda j,i:((P[R[j+1][i-5]][0]+121)/242,(P[R[j+1][i-5]][2]-1441)/213))
 grid('helm',(270,145),[r[5:16] for r in R],False,skip=lambda j,i:j>=11 and i in (4,5))
 grid('brow',(143,56),[r[-5:]+r[:6] for r in R[10:]],False,skip=lambda j,i:j>=1 and i in (4,5))
 # A ridge cut into the helmet, sharing its full perimeter
 tops=[]
 for k,s in [('L',-1),('R',1)]:
  mid=vert((22*s,-240,1730),'head')
  tops.append(mid)
  r=[R[13][s*i] for i in range(1,10)]+[mid]
  cap('crown'+k,r,(40,76),center=(45*s,-238,1722))
 rim(R[10][-5:]+R[10][:6],False)
 fin=[]
 for i,(y,z,w) in enumerate([(-370,1668,15),(-343,1700,18),(-296,1727,19),(-234,1741,18),(-145,1747,17),(-73,1750,14),(-20,1752.44140625,9)]):
  a,b=(R[11+i][-1],R[11+i][1]) if i<3 else tops if i==3 else (R[17-i][-9],R[17-i][9])
  fin.append([a,vert((-w,y,z-6),'head'),vert((0,y,z),'head'),vert((w,y,z-6),'head'),b])
 grid('fin',(66,143),fin,False)
 for name,idx,c in [('finstart',0,R[11][0]),('finend',-1,R[11][10])]:
  chart(name,(56,26))
  for i in range(4):tri(name,[c,fin[idx][i],fin[idx][i+1]],[(.5,0),(i/4,1),((i+1)/4,1)])
 # forelocks swept to rider right
 locks=[
 [(4,-361,1626,16,15),(25,-394,1616,21,22),(67,-382,1610,18,22),(103,-351,1602,17,21),(132,-327,1602,15,14),(150,-317,1612,9,9)],
 [(-41,-357,1621,12,16),(-32,-393,1604,12,16),(-9,-410,1593,12,14),(17,-412,1585,11,13),(37,-408,1582,9,9)],
 [(-61,-351,1626,11,17),(-78,-382,1609,15,19),(-107,-359,1592,14,18),(-130,-321,1587,13,14),(-148,-303,1594,9,9)]]
 for j,l in enumerate(locks):
  rows=[]
  for i,(x,y,z,a,b) in enumerate(l):
   dx,dy,dz=np.array(l[min(len(l)-1,i+1)][:3])-l[max(0,i-1)][:3]
   q=atan2(dy,abs(dx))
   rows.append(circle((x,y,z),(0,0,b),(copysign(1,dx)*sin(q)*a,-cos(q)*a,0),6,'head'))
  a,b=[(-1,3),(-2,-1),(-4,-2)][j]
  root=list(range(b,a-1,-1))
  start=[R[10][h] for h in root]+[R[9][a]]+[R[8][h] for h in root[::-1]]+[R[9][b]]
  shift=[2,0,1][j]
  start=start[shift:]+start[:shift]
  if j==2:start=[start[0]]+start[:0:-1]
  join('rootlock'+str(j),(55,27),start,rows[1])
  grid('lock'+str(j),(53,77),rows[1:])
  cap('endlock'+str(j),rows[-1],10,center=(x+copysign(9,dx),y+2,z+8))
def bike():
 # Single spine for the fuel tank, fairings, belly pan, saddle and rising tail
 M=[]
 # y, top, shoulder (w,z), lip, flank, waist, block, bevel, bottom
 for y,top,h,b,c,d,e,f,z in [
  (-453,911,(53,904),(105,890),(145,881),(149,865),(115,826),(57,810),807),
  (-396,962,(77,943),(158,917),(207,890),(188,813),(147,700),(104,653),644),
  (-315,1022,(92,1004),(165,967),(225,915),(210,744),(160,554),(122,493),486),
  (-240,1059,(94,1044),(162,986),(228,907),(209,715),(181,409),(136,326),310),
  (-99,1070,(104,1057),(128,994),(142,918),(141,748),(165,452),(141,316),306),
  (35,1034,(89,1017),(127,972),(117,885),(125,746),(151,476),(127,338),323),
  (143,965,(77,958),(106,921),(99,855),(104,730),(122,536),(102,429),411),
  (203,910,(53,887),(79,864),(94,836),(92,759),(79,614),(63,539),531),
  (315,878,(79,869),(111,859),(107,837),(90,797),(71,775),(51,743),737),
  (443,876,(90,880),(111,875),(111,858),(86,832),(73,821),(48,808),803),
  (558,919,(85,917),(111,915),(118,897),(94,879),(72,863),(56,857),852),
  (647,1068,(79,1056),(108,1022),(119,991),(95,957),(75,932),(49,921),917),
  (777,1138,(72,1129),(100,1110),(106,1091),(88,1062),(68,1036),(51,1028),1023),
  (926,1188,(60,1178),(85,1165),(87,1150),(78,1121),(64,1104),(48,1097),1091),
  (962,1194,(57,1187),(78,1177),(78,1163),(69,1131),(56,1120),(40,1112),1107)]:
  row=[(x,y,u) for x,u in [(0,top),h,b,c,d,e,f,(0,z)]]
  if y in (-396,-315,-240):
   for i,off in enumerate([0,0,-18,-38,8,23,8,0]):
    x,yy,zz=row[i];row[i]=(x,yy+off,zz)
  if y==-99:row[3]=(149,-69,877);row[4]=(143,-112,717)
  if y==35:row[3]=(119,47,819)
  if y==203:row[5]=(86,183,612);row[6]=(66,152,525)
  if y==315:row[6]=(51,282,740)
  if y==962:row[3]=(78,972,1163);row[4]=(70,970,1131)
  M.append([vert(p,'frame') for p in mirror(row)])
 # separate chart sections
 for name,a,b,sz in [('tank',0,8,(597,353)),('tail',8,14,(200,195))]:
  grid(name,sz,M[a:b+1],us=[0,.042,.081,.122,.24,.401,.465,.5,.535,.599,.76,.878,.919,.958,1] if name=='tank' else None,vs=([0,.11,.23,.36,.535,.69,.823,.907,1] if not a else [0,.17,.355,.52,.71,.94,1]))
 for i in [3,11]:
  rim([r[i] for r in M],False)
 rim(M[0])
 throat=circle((0,-551,909),(0,0,53),(67,0,0),8,'frame')
 join('radiator',(110,43),M[0],throat)
 # LED lamp integrated into tail end
 r=M[-1]
 rim(r)
 inner=[vert((P[i][0]*.84,979,1148+(P[i][2]-1150)*.61),'frame') for i in r]
 grid('tailrim',(133,13),[r,inner])
 cap('lightTail',inner,(79,33),center=(0,985,1145))
 # high swept stainless muffler
 ex=[]
 for x,y,z,r,h in [(94,32,366,26,120),(136,86,326,28,110),(152,136,320.015625,29,90),(205,330,320.015625,29,90),(215,441,379,31,73),(219,491,396,56,73),(220,838,501,65,73),(220,930,527,61,66),(220,963,538,53,62),(220,965,539,41,62),(220,940,531,37,62)]:
  ex.append(circle((x,y,z),(0,-r*cos(radians(h)),r*sin(radians(h))),(r,0,0),8,'frame'))
 grid('pipe',(152,337),ex,vs=[0,.098,.238,.42,.50,.555,.818,.89,.928,.955,1])
 for i in [5,8,9]:rim(ex[i])
 cap('exhole',ex[-1],30,center=(220,918,523))
 for s,k in [(1,'R'),(-1,'L')]:
  # swingarms and foot pegs
  sw=[]
  for x,y,z,w,d in [(86,123,524,34,68),(131,279,446,32,58),(130,666,335,23,40),(130,728,324,22,30)]:
   sw.append(circle((s*x,y,z),(0,d*.27,d),(w*s,0,0),6,'frame',expo=.59))
  grid('swing'+k,(84,176),sw,vs=[0,.31,.884,1])
  cap('hub'+k,sw[-1],18,True)
  pe=[circle((s*114,239,449),(0,-19,0),(19*s,0,0),6,'frame'),circle((s*117,252,382),(0,-20,0),(14*s,0,14),6,'frame'),circle((s*144,252,369),(0,-20,0),(0,0,19),6,'frame'),circle((s*275,252,369),(0,-20,0),(0,0,19),6,'frame')]
  grid('peg'+k,(38,51),pe)
  # Delete the wedge concealed by the swingarm
  del F[-31]
  cap('pedal'+k,pe[-1],15,True)
 # plate / bracket
 br=[]
 for y,z,w,d in [(821,1048,23,17),(955,759,18,15),(971,731,78,13),(1053,578,78,13)]:
  br.append([vert((a*w,y+b*d,z+b*d*.5),'frame') for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]])
 grid('plate',(114,122),br,us=[0,.425,.5,.925,1],vs=[0,.506,.618,1])
 cap('plateend',br[-1],(54,10))
 # nose cone with inset lights + upswept blue shield
 N=[]
 for z,front,side,w,back in [
   (813,-870,-762,98,-588),(846,-873,-749,148,-549),
   (901,-852,-716,180,-509),(963,-813,-683,191,-490),
   (1009,-775,-654,178,-473),(1087,-717,-609,150,-478),
   (1109,-688,-599,136,-500),(1169,-670,-590,114,-525),
   (1211,-621,-563,110,-515),(1298,-555,-520,100,-501)]:
  f=front;g=side;b=back
  pts=[(0,f,z),(.39*w,f*.9+g*.1,z+8),(.82*w,.51*f+.49*g,z+20),(w,g,z+23),(.86*w,.48*g+.52*b,z+15),(.58*w,b,z+4),(0,b+8,z)]
  if z==901 or z==963:
   pts[1]=(.26*w,f*.93+g*.07,z-9)
   pts[2]=(.85*w,f*.49+g*.51,z+36)
  if z>=1140:
   pts=[(0,f,z),(.5*w,f*.76+g*.24,z-8),(.86*w,.3*f+.7*g,z-24),(w,g,z-34),(.88*w,g+19,z-28),(.5*w,f*.76+g*.24+23,z-14),(0,f+24,z-7)]
  N.append([vert(p,'fork') for p in mirror(pts)])
 grid('nose',(310,153),N[:8],skip=lambda j,i:j==2 and i in [1,10])
 cap('chin',N[0],(62,88),True,center=(0,-714,803))
 for i,k in [(1,'R'),(10,'L')]:
  ids=N[2][i:i+2]+N[3][i:i+2][::-1]
  rim(ids)
  cap('light'+k,ids,(57,34),center=np.mean([P[i] for i in ids],0)+[0,-17,0])
 grid('glass',(188,71),N[7:],vs=[0,.46,1])
 rim(N[7]);rim(N[-1])
 for i in range(3):
  a=N[-1]
  chart('glassrim',(80,14)) if i==0 else None
  if i==2:tri('glassrim',[a[2],a[3],a[4]],[(.667,0),(1,.5),(.667,1)])
  else:quad('glassrim',[a[i],a[i+1],a[5-i],a[6-i]],[(i/3,0),((i+1)/3,0),((i+1)/3,1),(i/3,1)])
 chart('glassrim2',(80,14))
 a=N[-1][::-1]
 a=[a[-1]]+a[:-1]
 for i in range(3):
  if i==2:tri('glassrim2',[a[2],a[3],a[4]],[(.667,0),(1,.5),(.667,1)])
  else:quad('glassrim2',[a[i],a[i+1],a[5-i],a[6-i]],[(i/3,0),((i+1)/3,0),((i+1)/3,1),(i/3,1)])
 for s,k in [(1,'R'),(-1,'L')]:
  fk=[]
  for z,r in [(312,31),(376,34),(627,26),(644,39),(923,33)]:
   fk.append(circle((s*108,-740+(z-330)*.433-(53 if z>900 else 14 if z>600 else 0),z),(0,-r*.918,r*.397),(s*r,0,0),8,'fork'))
  grid('fork'+k,(74,201),fk,vs=[0,.12,.49,.53,1])
  cap('axle'+k,fk[0],20,True)
  # continuous handlebar from steering head
  bar=[]
  for x,y,z,w in [(89,-538,997,28),(196,-451,996,24),(252,-434,993,25),(281,-427,988,22),(411,-399,977,25)]:
   bar.append(circle((s*x,y,z),(0,-w,0),(0,0,w),6,'fork'))
  grid('bar'+k,(54,114),bar)
  cap('weight'+k,bar[-1],18,True)
  # leaf mirrors
  rear=[]
  for x,y,z,ry,rz in [(198,-453,1004,13,13),(332,-465,1126,16,15),(371,-465,1142,24,38),(418,-463,1163,23,41),(478,-458,1193,12,16)]:
   rear.append(circle((s*x,y,z),(0,-ry,0),(0,0,rz),6,'fork',.5,.79))
  grid('mirror'+k,(81,119),rear,vs=[0,.441,.593,.775,1])
  cap('wing'+k,rear[-1],12,center=(s*485,-459,1203))
 # front wheel cover
 mud=[]
 for y,z,w in [(-1050,630,46),(-913,716,72),(-760,745,83),(-624,717,81),(-538,668,57)]:
  mud.append([vert((w*u,y,z+d),'fork') for u,d in [(0,0),(.78,-10),(1,-43),(.76,-54),(0,-16),(-.76,-54),(-1,-43),(-.78,-10)]])
 grid('guard',(106,178),mud)
 cap('beak',mud[0],(27,13),True,center=(0,-1064,621))
 cap('aft',mud[-1],(28,14),True,center=(0,-525,659))
