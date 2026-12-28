"""Tailored surface, in mm. Rings at articulation points, face contours and garment edges."""
from math import *
import numpy as np
P=[];F=[];W=[];A=[];parts=[];cuts=set()
def step(x,a,b):
 t=min(1,max(0,(x-a)/(b-a)));return t*t*(3-2*t)
def weights(a,b,t):
 return {a:1-t,b:t}
def vert(p,w,attr=(0,0,0,0)):
 P.append(tuple(p));W.append(w);A.append(list(attr));return len(P)-1
def cut(*vs):
 for a,b in zip(vs,vs[1:]):cuts.add(tuple(sorted((a,b))))
def edge(v):cut(*v,v[0])
def face(v,k):
 F.append(list(v));parts.append(k)
def fan(v,end,k):
 for a,b in zip(v,v[1:]+v[:1]):face([a,b,end],k)
def join(r,s,k,skip=(),opened=False):
 # Ordered contour loft, also supports ring count changes.
 m,n=len(r)-opened,len(s)-opened
 i=j=0
 while i<m or j<n:
  u=(i+1)/m if i<m else 100;v=(j+1)/n if j<n else 100
  a,b=r[i%len(r)],s[j%len(s)]
  t=[]
  if u<=v+1.e-7:i+=1;t.append(r[i%len(r)])
  if v<=u+1.e-7:j+=1;t.append(s[j%len(s)])
  if (i-1)%m not in skip:face([a]+t+[b],k)
def seq(r,a,b,sg=1):
 return [r[(sg*i)%len(r)] for i in range(a,b+(1 if b>=a else -1),1 if b>=a else -1)]
def hole(rows,l,r,sg=1):
 return seq(rows[0],l,r,sg)+[q[sg*r] for q in rows[1:-1]]+seq(rows[-1],r,l,sg)+[q[sg*l] for q in rows[-2:0:-1]]
def power(t,p=.93):
 return copysign(abs(t)**p,t)
def twin(x):
 return 'R' if x>0 else 'L'
def ring(n,fn):
 return [fn(tau*i/n,i) for i in range(n)]
def trunk():
 # pelvis, waist, jersey gathers, chest, shoulder yoke, upturned collar
 R=[]
 for j,(z,rx,ry,cy) in enumerate([
  (715,191,124,10),(769,186,126,9),(824,168,111,6),
  (849,161,104,5),(850,174,119,4),(872,174,119,4),
  (894,164,111,2),(922,162,116,0),(955,153,108,0),(1016,157,114,-1),
  (1057,161,126,-2),(1085,163,131,-3),(1114,193,134,-4),
  (1165,201,137,-4),(1222,205,122,1),(1276,191,94,7),
  (1301,125,80,5),(1314,87,74,3),(1332,86,73,3),
  (1333,74,63,3),(1368,73,66,4)]):
  def point(t,i):
   u=power(sin(t));v=-power(cos(t))
   d=sin(t*2+.6)*5+2*cos(5*t)+3*sin(t)
   h=z+(d if 3<=j<=7 else (4*cos(t*2) if j in (10,11) else 0))
   x=rx*u;y=cy+ry*v
   if j==0:h-=34*abs(cos(t))**8;y-=v*29*abs(cos(t))**9
   if j==1:y-=v*11*abs(cos(t))**14
   if j in (12,13,14,15):
    # tighten attachment under deltoid
    if i in (3,7,13,17):x=copysign([154,141,133,130][j-12],x);y=cy+copysign([57,88,92,60][j-12],y-cy)
    if j==12 and i in (4,6,14,16,5,15):x=copysign(170-7*abs(i%10-5),x);h+=7*abs(i%10-5)
    if j==15:h+=13*abs(sin(t))
   if j in (16,17,18):h-=max(0,cos(t))*9;h+=5
   if j in (7,8):h+=11*sin(2*t-.3)
   w=weights('hips','chest',step(h,840,1030))
   if j<=2:
    a=step(abs(x),0,170)*step(z,817,670)*.84
    w=weights('hips','leg'+twin(x),a)
   if j>=12:
    a=step(abs(x),125,231)*(.72 if j==12 else 1)
    w=weights('chest','arm'+twin(x),a)
   if j>=17:w=weights('chest','head',step(h,1310,1368))
   return vert((x,y,h),w,(j,0,0,0))
  q=ring(20,point)
  if R:
   skip=[3,4,5,6,13,14,15,16] if 13<=j<=15 else []
   join(R[-1],q,'short' if j<=3 else 'jersey' if j<=18 else 'neck',skip)
   for i in (5,15):
    if not skip:cut(R[-1][i],q[i])
   if j in (4,19):edge(R[-1])
  R.append(q)
 # eliminate vertices in shoulder windows later
 bridge=[vert((0,y,h),{'hips':1}) for y,h in [(61,672),(6,664),(-48,670)]]
 for sg in (1,-1):
  opening=seq(R[0],0,10,sg)+bridge
  edge(opening)
  leg(sg,opening)
  arm(sg,R)
 edge(R[-1])
 return R[-1]
def leg(sg,opening):
 side=twin(sg)
 last=opening
 # starts at front; map bottom of pelvis loop index 5 to side and 10 to back.
 for j,(z,x,rx,ry,cy) in enumerate([
  (647,100,91,117,6),(590,105,94,111,4),(520,110,96,105,2),
  (497,111,97,108,2),(497,111,76,77,0),(466,111,71,71,0),
  (433,112,62,67,-4),(413,112,61,62,-5),(385,114,61,61,1),
  (346,119,68,69,9),(307,121,70,72,15),(258,123,61,61,16),
  (204,121,48,50,11),(146,118,41,44,5),(111,118,40,42,2),
  (98,119,41,46,0)]):
  def point(t,i):
   th=t+(-.73 if j==0 else -.49 if j==1 else -.3 if j<=5 else -.15 if j==6 else 0)
   a=power(sin(th),.91);b=-power(cos(th),.94)
   xx=x+rx*a;yy=cy+ry*b;h=z
   if j<=4:h+=5*a+sin(3*th+.7)*3
   if j in (10,11):h-=14*a
   if j==15:h+=4*a
   f=step(h,470,366)
   w=weights('leg'+side,'shin'+side,f)
   if j==0:w=weights('hips','leg'+side,.84+min(xx/600,.14))
   return vert((sg*xx,yy,h),w,(j,sg,0,0))
  q=ring(14,point)
  join(last,q,'trunks' if j<=3 else 'calf')
  cut(last[12 if j==0 else 11],q[11])
  if j==4:edge(last)
  last=q
 edge(last)
 # bare feet with splayed toes: custom plan-view contours, shaped instep
 w={'shin'+side:1}
 for j in range(4):
  r=[]
  for i,(a,b,h) in enumerate([(3,-168,41),(39,-155,38),(58,-126,46),(60,-93,56),(46,-52,65),(41,-10,68),(37,29,66),(26,51,64),(0,60,60),(-26,53,58),(-37,29,57),(-37,-12,61),(-38,-55,68),(-48,-98,56),(-59,-137,45),(-51,-166,40),(-25,-173,43)]):
   if j==0:
    a*=.84;b=b*.68 if b<0 else b*.80;h=h+14
   if j==0 and i in (10,11,12):a+=2
   if j==1:a*=.98;b*=.96
   if j==2:h=17+(9 if i in (11,12) else 0)
   if j==3:h=0 if i not in (11,12) else 12;a*=.85;b=.91*b
   if j==2:b*=1.02 if b<0 else 1
   if i==2:a-=3
   if j==1 and i in [0,1,2,14,15,16]:a*=.94
   xx=119+a-.143*b
   r.append(vert((sg*xx,b,h),w,(16+j,sg,0,0)))
  join(last,r,'foot')
  if j:cut(last[9],r[9])
  else:cut(last[8],r[9])
  last=r
 edge(last)
 fan(last,vert((sg*128,-58,5),w,(20,sg,0,0)),'sole')
def arm(sg,R):
 side=twin(sg)
 # arm socket runs from bottom (armpit) toward front over shoulder
 o=hole(R[12:16],3,7,sg)
 o=[o[(2-i)%14] for i in range(14)]
 edge(o)
 last=o
 for j,(x,cy,z,rx,ry,slope,n) in enumerate([
 (201,2,1199,59,89,82,14),(215,2,1164,68,87,53,14),
 (229,0,1126,66,77,26,12),(237,-3,1081,63,73,15,12),
 (245,-1,1032,54,61,10,12),(251,3,997,50,54,8,12),
 (254,4,978,50,53,6,12),(257,1,956,51,53,7,12),
 (266,-2,909,56,61,10,12),(277,-3,860,51,55,9,12),
 (289,-3,797,39,44,8,12),(291,-3,780,37,41,7,12),
 (292,-3,779,45,49,9,12),(302,-4,720,43,47,8,12),
 (301,-4,719,34,38,7,12),(303,-5,702,33,38,6,12)]):
  def point(t,i):
   u=-cos(t);v=-sin(t)
   xx=x+rx*u;yy=cy+ry*v;h=z+slope*u
   if j==0:
    xx+=11*max(u,0)+46*max(-u,0)**2
    h-=17*max(u,0)**3
   if j==1:h+=14*max(u,0);xx+=34*max(-u,0)**2
   if j==2:xx+=17*max(-u,0)**2-4*max(0,u)**2
   if j==3:xx+=5*max(-u,0)**2+2*max(0,u)**2
   if j in (6,7):yy+=max(0,v)**4*7
   if j<3:
    w=weights('chest','arm'+side,[.67+.27*u,.91+.08*u,1][j])
   elif j>=11:w=weights('fore'+side,'hand'+side,step(h,751,676))
   else:w=weights('arm'+side,'fore'+side,step(h,1039,924))
   return vert((sg*xx,yy,h),w,(j,sg,0,0))
  r=ring(n,point)
  join(last,r,'band' if 12<=j<=14 else 'arm')
  cut(last[0],r[0])
  last=r
 edge(last)
 hand(sg,last)
def hand(sg,r):
 side=twin(sg);w={'hand'+side:1}
 def pt(a,b,z,t=0):
  return vert((sg*(308+.66*a-.751*b),-5+.751*a+.66*b,z),w,(t,sg,a,b))
 # orient the wrist ring to the palm
 r=r[2:]+r[:2]
 rows=[r]
 for j,(z,rx,ry) in enumerate([(680,47,31),(651,50,28)]):
  q=ring(12,lambda t,i:pt(-rx*power(cos(t),.76),-ry*power(sin(t),.76),z-3*cos(t)))
  join(rows[-1],q,'hand',skip=(11,0) if j else ())
  cut(rows[-1][6],q[6])
  rows.append(q)
 # thumb curves towards ball
 base=hole(rows[1:],-1,1)
 edge(base)
 last=base
 for a,b,z,ra,rb in [(-62,6,650,14,17),(-74,14,628,15,16),(-76,21,615,13,14),(-75,24,605,8,9)]:
  q=ring(6,lambda t,i:pt(a-ra*cos(t-pi/3),b-rb*sin(t-pi/3),z+ra*.73*cos(t-pi/3),1))
  join(last,q,'thumb');cut(last[1],q[1]);last=q
 face(last,'thumb')
 # fingers grow from shared webs with a dorsal and volar edge per knuckle
 a=[-45,-23,1,24,44]
 h=[623,620,621,625,635]
 row=[pt(-47,0,626)]+[pt(x,-15,h[i]) for i,x in enumerate(a)]+[pt(46,0,637)]+[pt(x,16,h[i]) for i,x in reversed(list(enumerate(a)))]
 join(rows[-1],row,'hand');cut(rows[-1][6],row[6])
 div=[row[0]]+[pt(a[i],1,h[i]+3) for i in range(1,4)]+[row[6]]
 for i in range(4):
  base=[div[i],row[i+1],row[i+2],div[i+1],row[10-i],row[11-i]]
  edge(base)
  c=(a[i]+a[i+1])/2;z=h[i];length=[66,71,64,55][i]
  last=base
  for j,(t,b,s) in enumerate([(.32,0,11),(.67,5,10),(.866,10,9),(1,13,6.4)]):
   def point(th,k):
    d=s*(.89 if i==3 else 1)
    return pt(c+(i-1.4)*4*t-d*cos(th),b-d*1.32*sin(th),z-t*length-d*.29*sin(th),i+2)
   q=ring(6,point)
   join(last,q,'digit');cut(last[0],q[0]);last=q
  face(last,'digit')
HH={'head':1}
def head(body):
 angles=[0,5,10,17,25,34,45,58,72,86,100,113,126,139,152,166,180]
 # chin, lip, smile, moustache, alae, eyes, brow, visor
 profile=[
 # z, rx, front, rear, rearHeight, sideHeight
 (1348,87,104,87,1367,1367),
 (1359,106,134,117,1372,1380),
 (1383,130,154,153,1374,1397),
 (1404,145,162,169,1390,1414),
 (1425,157,164,177,1415,1431),
 (1441,164,167,183,1436,1447),
 (1446,166,169,186,1441,1452),
 (1459,169,171,187,1450,1460),
 (1471,172,170,190,1460,1470),
 (1477,173,170,191,1466,1476),
 (1487,174,171,193,1471,1485),
 (1500,175,171,196,1478,1492),
 (1519,174,169,197,1483,1505),
 (1540,174,169,196,1492,1520),
 (1560,174,170,193,1499,1538),
 (1582,173,170,192,1506,1556),
 ]
 # merge dense face rows to wider intervals behind cheek
 extra=[6,7,9,10,12]
 rows=[]
 for j,(z,rx,front,rear,rh,sh) in enumerate(profile):
  def pt(i):
   ah=angles[abs(i)];t=radians(copysign(ah,i));u=sin(t);v=cos(t)
   h=sh+(z-sh)*max(v,0)**1.8+(rh-sh)*max(-v,0)**.8
   x=rx*power(u,.958);y=-(front if v>0 else rear)*power(v,.935)
   if j<3:y+=6
   b=abs(x)
   if v>0:
    # eye socket, rounded cheek, muzzle
    y+=6*exp(-((b-68)/45)**2-((h-1526)/25)**2)
    y-=10*exp(-((b-96)/45)**2-((h-1474)/30)**2)
    y-=6*exp(-((b-32)/34)**2-((h-1396)/26)**2)
    y+=6*exp(-((b-56)/20)**2-((h-1430)/17)**2)
    if j in (5,6,7,8,9,10,11,12):
     y-={5:[0,-1,-1,0,0],6:[13,13,11,9,0],7:[21,22,21,16,2],8:[14,12,8,5,1],9:[25,21,8,0,0],10:[32,30,14,0,0],11:[24,20,7,0,0],12:[7,5,2,0,0]}[j][min(abs(i),4)]
     h+=max(0,1-abs(b-56)/35)*(4 if j in [5,6,7] else 0)
    if j==15:h=1582-26*(1-v)
   # sculpt swept nape ridges
   a=0
   if ah>=100:
    s=step(ah,98,119)
    a=(i%32-16)*pi + (j-5)*.18
    lock=(1 if i%2 else -1)
    lobe=sin(pi*min(1,j/15))*.57+.43
    d=s*(lobe*(7+11*lock)+[0,2,14,10,2,-1,0,0,0,0,0,0,0,0,0,-6][j])
    h+=s*(5*sin(t*4)+(11 if j in (1,2,3) else 5)*(-lock))
    vshift=s*(22*cos((j-2)*.41)+3*sin(j))
    x+=u*d-v*vshift;y-=v*d+u*vshift
   if j>=13:
    f=(j-12)/3
    if j==15:x=173*power(u,.958);y=-(170 if v>=0 else 192)*power(v,.935)
    if j==14 and v<0:x=(x+173*power(u,.958))*.5;y=(y-192*power(v,.935))*.5
    h=1544+38*v+12*abs(u)**3-(15-j)*(18 if v>=0 else 11)
   return vert((x,y,h),HH,(j,cos(a),sin(a),0))
  q=[pt(i if i<=16 else i-32) for i in range(32)]
  rows.append(q)
 def row(j,i):return rows[j][i%32]
 for sg in [1,-1]:
  for i in range(16):
   a=[j for j in range(16) if i<=5 or j not in extra]
   b=[j for j in range(16) if i+1<=5 or j not in extra]
   k='face' if i<8 else 'nape'
   c=d=0
   while c<len(a)-1:
    m=a[c];n=b[d]
    f=[row(m,sg*i),row(n,sg*(i+1))]
    if m==n and a[c+1]==b[d+1]:
     d+=1;c+=1;f.extend([row(b[d],sg*(i+1)),row(a[c],sg*i)])
    elif m==n and a[c+1]<b[d+1] or m<n:
     c+=1;f.append(row(a[c],sg*i))
    elif m>n and a[c+1]==b[d+1]:
     c+=1;d+=1;f.extend([row(b[d],sg*(i+1)),row(a[c],sg*i)])
    else:
     d+=1;f.append(row(b[d],sg*(i+1)))
    if not (8<=i<10 and 4<=n<13):face(f,k)
  cut(*[row(j,sg*8) for j in (0,1,2,3,4)])
  cut(row(13,sg*8),row(14,sg*8),row(15,sg*8))
  o=hole([rows[j] for j in (4,5,8,11,13)],8,10,sg)
  edge(o)
  # ear helix
  last=o
  for h,(cx,cy,rx,ry,rz) in enumerate([(178,-15,17,30,47),(193,-21,18,27,43),(201,-33,12,18,31)]):
   def ep(t,i):
    t=t-pi*2/3;u=cos(t);v=sin(t)
    return vert((sg*(cx+rx*u+4*v),cy+ry*u+3*v,1476+rz*v),HH,(h,u,v,0))
   q=ring(12,ep)
   join(last,q,'ear');last=q
  fan(last,vert((sg*194,-25,1476),HH,(4,0,0,0)),'ear')
 join(body,rows[0],'chin');edge(rows[0])
 cut(body[10],rows[0][16])
 visor(rows[-1],angles)
def visor(start,angles):
 # continuous from temple to peak underside, rolled lip, peak and band
 edge(start)
 def cap(i,j):
  t=radians(copysign(angles[abs(i)],i))
  u=sin(t);v=cos(t)
  x=power(u,.958);y=-power(v,.935)
  h=1544+38*v+12*abs(u)**3
  d=[7,9,11,10,2][j]
  a=vert(((173+d)*x,((170 if v>=0 else 192)+d)*y,h+[0,11,22,59,63][j]),HH,(j,x,h,0))
  return a
 R=[start]
 for j in range(5):
  q=[cap(i if i<=16 else i-32,j) for i in range(32)]
  join(R[-1],q,'visor',list(range(7))+list(range(25,32)) if j==1 else ())
  cut(R[-1][16],q[16]);R.append(q)
 # missing strip from -7 to +7 becomes brim
 lo=seq(R[1],-7,7);hi=seq(R[2],-7,7)
 cut(*lo);cut(*hi)
 bands=[]
 for k in [0,1,2,3]:
  r=[]
  for i in range(-7,8):
   a=angles[abs(i)]/58;u=copysign(sin(a*1.38),i)
   x0,y0,h=P[lo[i+7]]
   m=.55 if k in [0,3] else 1
   x=x0+(171*u-x0)*m
   y=y0+(-296+161*(1-sqrt(1-(u*.98)**2))-y0)*m
   h+=(10-20*u*u)*m+(12 if k>=2 else 0)
   r.append(vert((x,y,h),HH,(k,u,m,0)))
  bands.append(r)
 last=lo
 for j,r in enumerate(bands+[hi]):
  join(last,r,'bill',opened=True)
  for i in (0,-1):cut(last[i],r[i])
  if j==2:cut(*r)
  last=r
 for i in (0,-1):
  q=[lo[i]]+[r[i] for r in bands]+[hi[i]]
  join(q[:3],q[3:][::-1],'billend',opened=True);cut(lo[i],hi[i])
 edge(R[-1])
 hair(R[-1])
def hair(start):
 # swept whorl and crest, tuft outlines share roots
 order=[-5,2,7,11,15,19,23,27]
 crown=np.array([10.,30.,1696.])
 peak=vert(crown,HH)
 rays={}
 for i in order[:-1]:
  x,y,z=P[start[i]]
  rays[i]=[start[i]]
  for t in [.25,.61]:
   p=np.array((x,y,z))*(1-t)+crown*t
   p[2]+=sin(pi*t)*32
   rays[i].append(vert(p,HH))
  rays[i].append(peak)
 rays[27]=rays[-5]
 # dimensional directions for the swept ends
 for n,(i,j) in enumerate(zip(order,order[1:])):
  o=seq(start,i,j)+rays[j][1:]+rays[i][1:-1][::-1]
  edge(o)
  base=np.array([P[v] for v in o])
  m=base.mean(axis=0)
  norm=m-crown;norm[2]=0;norm/=np.linalg.norm(norm)
  tangent=np.array([-norm[1],norm[0],0])
  last=o
  # Circular sections curl around each lock's central path
  if n==0:
   sections=[(-28,-138,1696,47,44,0,27),(-25,-174,1718,47,40,4,57),
    (-30,-207,1711,46,37,18,92),(-50,-230,1682,42,33,50,118),
    (-78,-228,1651,39,31,80,116),(-116,-218,1633,32,27,96,94),
    (-147,-198,1639,20,17,112,65)]
   end=np.array([-168,-190,1666])
  else:
   sg=1 if n<=3 else -1
   sections=[(20,4,17,.94,.94,29),(46,15,36,.87,.73,50),
      (72,38,41,.61,.52,69),(90,61,46,.32,.32,45)]
   end=m+norm*(82 if n in (2,5) else 96)+tangent*sg*75+[0,0,48 if n in (2,5) else 64]
  for k,S in enumerate(sections):
   r=[]
   if n==0:
    cx,cy,cz,w,d,turn,rise=S
    center=np.array([cx,cy,cz])
    a,b=radians(turn),radians(rise)
    X=np.array([cos(a),-sin(a),0]);Y=np.array([sin(a)*cos(b),cos(a)*cos(b),sin(b)])
   else:
    dist,drift,rise,w,d,angle=S
    if n in [1,6]:drift+=8;dist*=.78
    if n in [2,5]:
     dist*=.9;rise-=k*k*2.4
     w*=1.06
    if n in [3,4]:
     rise+=k*3;dist*=.94
    center=m+norm*dist+tangent*drift*sg+[0,0,rise]
    w*=56 if n!=1 else 54
    d*=69
    b=radians(angle)
    X=tangent;Y=-norm*cos(b)+np.array([0,0,sin(b)])
   for l,p in enumerate(base):
    theta=(l-(j-i)*.5)*tau/len(o)
    u,v=sin(theta),-cos(theta)
    mix=[.47,.79,1,1,1,1,1][k]
    pt=center+(X*w*u+Y*d*v)*mix+(p-m)*(1-mix)
    r.append(vert(pt,HH,((k+1)/(len(sections)+1),u,v,n)))
   join(last,r,'crest')
   cut(last[0],r[0])
   last=r
  fan(last,vert(end,HH,(1,0,0,n)),'crest')
 # Fit hair volume under height target, preserving visor
 H=max(p[2] for p in P)
 for i,(x,y,z) in enumerate(P):
  if z>1595:P[i]=(x,y,1595+(z-1595)*(1732.421875-1595)/(H-1595))
def model():
 head(trunk())
 # Geodesic distance from the sleeveless seam within the shirt
 from collections import defaultdict
 region=defaultdict(set)
 for f,k in zip(F,parts):
  for v in f:region[k].add(v)
 seam=region['jersey'] & region['arm']
 for v in region['jersey']:
  A[v][2]=min(np.linalg.norm(np.subtract(P[u],P[v])) for u in seam)
 for v in region['ear'] & (region['face']|region['nape']):
  A[v][3]=-1
 for v in region['crest'] & region['visor']:
  A[v][3]=-1
 # relax socket transitions
 neighbors=[set() for v in P]
 keys=[set() for v in P]
 for f,k in zip(F,parts):
  for i,v in enumerate(f):neighbors[v].update([f[i-1],f[(i+1)%len(f)]]);keys[v].add(k)
 for iteration in range(3):
  old=np.array(P)
  for i,(x,y,z) in enumerate(P):
   alpha=0
   if 'arm' in keys[i] and z>1080:alpha=.29 if z<1250 else .26
   if 'ear' in keys[i] and len(keys[i])>1:alpha=.34
   if 'foot' in keys[i] and z>58:alpha=.33
   if 'thumb' in keys[i] and z>623:alpha=.29
   if 'trunks' in keys[i] and z>615:alpha=.28
   if 'crest' in keys[i] and not 'visor' in keys[i] and A[i][0]<.94:alpha=.24
   if alpha:P[i]=tuple((1-alpha)*old[i]+alpha*old[list(neighbors[i])].mean(axis=0))
 H=max(p[2] for p in P)
 for i,(x,y,z) in enumerate(P):
  if 'arm' in keys[i] and z>1150:
   P[i]=(x,y,z+10*exp(-((abs(x)-207)/61)**2)*step(z,1180,1270))
  if 'ear' in keys[i] and len(keys[i])>1:
   P[i]=(x,y,1476+(z-1476)*.92)
  if 'foot' in keys[i]:
   k=step(y,-75,-136)
   P[i]=(x,y,z-k*min(9,z*.19))
  if 'face' in keys[i] and abs(x)<36 and 1472<z<1502:
   P[i]=(x,y-4*exp(-((abs(x)-22)/11)**2),z)
  if z>1630:P[i]=(x,y,1630+(z-1630)*(1732.421875-1630)/(H-1630))
 for rep in range(3):
  saved=W[:]
  for i,(x,y,z) in enumerate(P):
   a=.0
   if keys[i].intersection({'jersey','arm'}) and z>1088 and z<1304 and abs(x)>91:a=.63
   if keys[i].intersection({'short','trunks'}) and z>619 and z<828:a=.50
   if 'calf' in keys[i] and 370<z<466:a=.17
   if a:
    terms=defaultdict(float)
    for v in neighbors[i]:
     for b,wt in saved[v].items():terms[b]+=wt*a/len(neighbors[i])
    for b,wt in saved[i].items():terms[b]+=wt*(1-a)
    w={b:f for b,f in terms.items() if f>.003}
    W[i]={b:f/sum(w.values()) for b,f in w.items()}
 # Make room for the calf behind the knee when the player squats.
 for i,(x,y,z) in enumerate(P):
  if 'calf' in keys[i] or ('trunks' in keys[i] and z<620):
   back=step(y,-36,56)
   half=49+92*back
   lin=min(1,max(0,.5+(419-z)/(2*half)))
   f=(1-.75*back)*step(z,481+108*back,357-108*back)+.75*back*lin
   W[i]=weights('leg'+twin(x),'shin'+twin(x),f)
  if 'arm' in keys[i] and 850<z<1077:
   bend=step(y,0,-51)
   half=56+82*bend
   f=step(z,978+half,978-half)
   W[i]=weights('arm'+twin(x),'fore'+twin(x),f)
  if keys[i].intersection({'short','trunks'}) and z>620:
   # hip fold
   wt=step(abs(x),-26,92)
   span=88+106*step(y,0,-100)
   t=step(z,748+span,748-span)
   if z>812:t*=step(z,848,812)
   w=weights('hips','leg'+twin(x),t)
   for b in set(W[i])|set(w):
    W[i][b]=W[i].get(b,0)*(1-wt)+w.get(b,0)*wt
 # discard unused socket interiors
 ids=sorted(set(sum(F,[])))
 mp={v:i for i,v in enumerate(ids)}
 for L in (P,W,A):L[:]=[L[i] for i in ids]
 for f in F:f[:]=[mp[i] for i in f]
 seams=[(mp[a],mp[b]) for a,b in cuts if a in mp and b in mp]
 cuts.clear();cuts.update(seams)
 print('vertices',len(P),'tris',sum(len(f)-2 for f in F))
