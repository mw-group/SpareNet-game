"""Pattern and anatomical loops. Coordinates in millimetres. Positive X on screen right."""
from math import *
import numpy as np
V=[]; F=[]; weights=[]; cuts=set()
N=0
def p(a,w):
 i=len(V);V.append(tuple(a));weights.append(w if type(w)==dict else {w:1});return i
def blend(a,b,t):
 return {a:1-t,b:t}
def seam(a,b):
 cuts.add(tuple(sorted((a,b))))
def f(inds,tag,uv=None):
 if uv is None: uv=[(0,0)]*len(inds)
 F.append((list(inds),tag,uv))
def strip(a,b,tag,t=0,v=1,loop=True,cut=False,ua=None,ub=None):
 na=len(a)-int(not loop);nb=len(b)-int(not loop)
 if cut:seam(a[0],b[0])
 ua=ua if ua is not None else [i/na for i in range(na+1)]
 ub=ub if ub is not None else [i/nb for i in range(nb+1)]
 i=j=0
 while i<na or j<nb:
  x=a[i%len(a)];y=b[j%len(b)]
  q=(i+1)/na;r=(j+1)/nb
  a1=i+1 if j==nb or (i<na and q<=r+.45/max(na,nb)) else i
  b1=j+1 if i==na or (j<nb and r<=q+.45/max(na,nb)) else j
  face=[x];uv=[(ua[i],t)]
  if a1>i:face.append(a[a1%len(a)]);uv.append((ua[a1],t))
  if b1>j:face.append(b[b1%len(b)]);uv.append((ub[b1],v))
  face.append(y);uv.append((ub[j],v))
  f(face,tag,uv);i,j=a1,b1
def offset(a,i):return a[i:]+a[:i]
def section(a,i,j):return [a[k%len(a)] for k in range(i,j+1)]
def measure(msg):
 global N
 print(msg,len(V)-N,'total',len(V),len(F),sum(len(a)-2 for a,b,c in F));N=len(V)
def ring(n,w,fn):
 return [p(fn(i,2*pi*i/n),w) for i in range(n)]
def circ(n,w,z,x,y,dy=0):
 return ring(n,w,lambda i,a:(x*sin(a),dy-y*cos(a),z))
def connect(a,b,tag,t=0,v=1):
 strip(offset(a,len(a)//2),offset(b,len(b)//2),tag,t,v,cut=True)
def neck():
 return circ(12,blend('neck','head',.62),1057,53,50,-8)
def skull(nk):
 # The face grid runs from chin to temples. Lower and upper lip, malar planes,
 # eye socket and bridge all affect the profile. The bob joins at the temples.
 rows=[
 (1063,66,-120,-58,[0,.34,.66,.88,1],0),
 (1079,103,-157,-65,[0,.29,.55,.76,.91,1],0),
 (1106,137,-180,-69,[0,.2,.38,.56,.72,.85,.95,1],0),
 (1127,150,-188,-67,[0,.17,.34,.5,.64,.78,.90,.97,1],0),
 (1140,155,-186,-65,[0,.16,.32,.48,.65,.8,.91,.97,1],0),
 (1156,160,-187,-65,[0,.105,.205,.32,.47,.64,.79,.90,.965,1],12),
 (1169,162,-186,-66,[0,.105,.21,.33,.47,.64,.79,.90,.965,1],25),
 (1183,162,-184,-68,[0,.10,.20,.32,.47,.64,.79,.90,.965,1],22),
 (1199,160,-180,-70,[0,.105,.213,.32,.47,.64,.79,.90,.965,1],10),
 (1226,150,-181,-90,[0,.1,.21,.33,.47,.64,.79,.90,.965,1],4),
 (1256,148,-180,-96,[0,.14,.30,.48,.65,.8,.91,.97,1],2),
 (1290,142,-184,-104,[0,.18,.36,.54,.71,.86,.955,1],0),
 (1330,132,-182,-113,[0,.21,.42,.62,.81,.94,1],0),
 (1369,124,-167,-120,[0,.22,.44,.66,.84,.95,1],0)]
 front=[];hair=[]
 for k,(z,rx,fy,sy,ts,bump) in enumerate(rows):
  row=[]
  for i in range(1-len(ts),len(ts)):
   u=ts[abs(i)];x=rx*u
   y=sy+(fy-sy)*sqrt(max(0,1-u**2.45))
   y-=bump*exp(-(x/25)**2.6)
   y-=exp(-((x-95)/41)**2-((z-1166)/44)**2)*8
   y+=exp(-((x-92)/37)**2-((z-1144)/13)**2)*8
   y+=exp(-((x-69)/58)**2-((z-1240)/37)**2)*8
   y-=exp(-((x-77)/38)**2-((z-1222)/22)**2)*10
   dz=0
   if k<=2:dz=(3-k)*4*u*u
   if k in [3,4]:dz=5*exp(-((x-73)/29)**2)
   if k==5:dz=-3*exp(-(x/25)**2)
   if k==13:dz=-x*.145*(1 if i>0 else -1)-6*u*u
   row.append(p((x*(1 if i>0 else -1),y,z+dz),'head'))
  front.append(row)
  if k: strip(front[-2],row,'face',loop=False)
 # sculpted swept hair edges, curled side locks, and alternating valleys on the reverse
 # endpoint, bevel at temple, tip of curl, round, contour; from there join back
 path=[
 (0,[(91,-51,1056),(118,-38,1050),(142,-29,1053)],143,148,1052,12),
 (1,[(115,-88,1087),(131,-104,1075),(173,-92,1052),(205,-35,1063)],198,199,1055,16),
 (2,[(146,-82,1114),(146,-120,1101),(173,-135,1087),(219,-101,1082),(238,-50,1099)],230,220,1087,20),
 (4,[(169,-87,1141),(185,-112,1142),(212,-131,1138),(235,-86,1134),(251,-41,1141)],246,237,1143,20),
 (7,[(172,-92,1180),(185,-116,1178),(213,-108,1175),(233,-85,1176),(245,-43,1178)],242,234,1184,20),
 (9,[(160,-101,1227),(163,-134,1230),(189,-133,1225),(214,-93,1217),(224,-55,1225)],226,218,1234,20),
 (11,[(153,-117,1286),(158,-139,1294),(174,-129,1288),(191,-106,1281),(204,-65,1283)],208,205,1284,20),
 (13,[(140,-130,1352),(151,-137,1351),(164,-123,1348),(176,-101,1339),(187,-72,1336)],198,191,1326,20)]
 for j,(k,pts,wide,deep,bz,m) in enumerate(path):
  line=[front[k][-1]]
  for s in (1,-1):
   arc=[p((s*x,y,z-s*x*.16*(j==7)),'head') for x,y,z in pts]
   if s>0:
    line+=arc
    for i in range(1,m):
     a=pi*i/m
     swing=[.025,.04,.054,.015,-.03,-.04,-.01,0][j]*sin(2*a+.5)
     amp=[4,9,10,8,7,6,5,3][j]
     w=amp*sin(a*10+.3) + .44*amp*sin(16*a+.6)
     zz=bz-w*(.75 if j<3 else .33)+(4*cos(a*6) if j==0 else 0)+max(sin(a),0)**1.5*[19,14,6,1,0,0,0,0][j]
     if j==7:zz=max(1301,1365-.155*wide*cos(a)-.15*deep*sin(a)-24)
     line.append(p(((wide+w)*cos(a+swing),-38+(deep+38+w)*sin(a+swing),zz),'head'))
   else:line+=arc[::-1]
  line.append(front[k][0]);hair.append(line)
  if j:
   pk=path[j-1][0]
   strip(hair[-2][1:-1],line[1:-1],'hair',j-1,j,False)
   for side in [0,-1]:
    ids=[hair[-2][1 if side==0 else -2]]+[front[l][-1-side] for l in range(pk,k+1)]+[line[1 if side==0 else -2]]
    if len(ids)==4:f(ids,'inner')
    else:
     f(ids[:3],'inner');f([ids[0]]+ids[2:],'inner')
 base=front[0][:-1]+hair[0][:-1]
 base=offset(base,len(front[0])//2)
 strip(nk,base,'chin',cut=True)
 top=offset(front[-1][:-1]+hair[-1][:-1],len(front[-1])//2)
 global forehead
 forehead=[front[-1][6+i] for i in range(3)]+[len(V),len(V)+1]
 measure('head')
 return top
def hat(top):
 # slightly off balance, 10 radial tucks, dropped lower at the back
 rows=[(24,0,210,210,0,0),(20,0,214,215,10,0),(20,4,211,211,42,1),
       (20,10,235,229,51,4),(30,26,256,238,78,11),(30,33,245,222,108,8),
       (20,27,195,183,146,8),(16,20,100,100,179,6)]
 for k,(n,dx,rx,ry,h,amp) in enumerate(rows):
  def pt(i,a):
   fold=sin(a*10+.9+k*.19)+.35*cos(6*a)
   x=dx+(rx+amp*fold)*sin(a)
   y=4-(ry+amp*fold)*cos(a)
   z=1365-.175*x-.15*y+h+fold*amp*.58
   return x,y,z
  b=ring(n,'head',pt)
  if k==0:connect(top,b,'rim')
  elif k<=2:connect(a,b,'band',k-1,k)
  elif k<=5:connect(a,b,'puff',k-1,k)
  else:strip(a,b,'cap',k-1,k)
  a=b
 f(a,'cap',[(0,8)]*len(a))
 measure('hat')
def topverts():return forehead
def window(tag,vs,n):
 matches=[q for q in F if q[1]==tag and set(q[0]).issubset(vs)]
 for q in matches:F.remove(q)
 assert len(vs)==n and len(matches)>0
 return [forehead[i] for i in [4,3,0,1,2]]
def fringe():
 # forelock, a swept crescent with a lifted end
 rows=[(22,-208,1371,13,12,-.73,.68),(-12,-214,1354,31,22,-.61,.79),
       (-61,-220,1331,45,33,-.36,.93),(-112,-207,1320,51,34,.03,1),
       (-158,-181,1328,43,30,.47,.88),(-188,-146,1356,28,18,.75,.66),(-192,-119,1380,13,12,.94,.35)]
 root=window('rim',set(topverts()),5)
 for j,(x,y,z,r,d,u,v) in enumerate(rows):
  if j==0:continue
  b=ring(8,'head',lambda i,a:(x+r*u*sin(a),y-d*cos(a),z+r*v*sin(a)))
  if j>1:connect(a,b,'fringe',j-1,j)
  else:strip(root,b,'fringe',0,1,cut=True)
  a=b
 f(a,'lockend',[(.5,6)]*8)
 measure('fringe')
def torso(nk):
 # waistband, gathered blouse, yoke, kerchief
 spec=[(629,148,114,1,0),(638,155,119,1,0),(665,153,115,0,0),(674,144,108,0,0),
       (681,127,99,0,0),(700,147,110,0,6),(727,137,104,1,-6),(768,133,103,1,1),
       (813,146,113,-2,3),(852,157,123,-4,1),(892,165,125,-5,0),(941,177,116,-3,0),
       (992,157,91,1,0),(999,110,91,-2,0),(1017,104,87,-3,0),(1032,76,73,-4,0),(1027,54,57,-6,0)]
 rings=[]
 for j,(z,x,y,cy,dz) in enumerate(spec):
  n=20 if j<=3 else 16 if j<14 else 12
  def fn(i,a):
   w=sin(3*a+j*2)+.55*cos(6*a+1)
   zz=z+dz*w
   xx=x*sin(a); yy=cy-y*cos(a)
   if j in [5,6,7,8]:xx+=w*3*sin(a);yy-=w*5*cos(a)
   if j==9:zz-=6*sin(a)**4;xx*=1-.135*abs(sin(a))**6
   if j==10:zz+=8*cos(a*2)
   if j==11 and i in (3,5,11,13):xx*=.996;yy*=1.38
   if j==10 and i in (3,5,11,13):xx*=.88;yy*=1.23
   if j==12:xx*=1.145; zz+=13*abs(sin(a))**2-29*cos(a)**3
   if j in [13,14,15,16]:
    zz-=[35,27,17,5][j-13]*cos(a)**3+max(0,-cos(a))*[3,6,6,5][j-13]
    yy-=[27,21,5,0][j-13]*max(cos(a),0)**6
   return xx,yy,zz
  if j in [2,7]:rings.append(a);continue
  w=blend('hips','spine',min(1,max(.03,(z-613)/103))) if z<716 else blend('spine','chest',min(1,max(0,(z-724)/136)))
  if j>=13:w=blend('chest','neck',[.06,.13,.20,.48][j-13])
  b=ring(n,w,fn)
  if 10<=j<=12:
   for i in (0,8):strip(section(a,i-3,i+3),section(b,i-3,i+3),'shirt',j-1,j,False)
  elif j:connect(a,b,'belt' if j<=3 else 'shirt' if j<=12 else 'scarf',j-1,j)
  rings.append(b);a=b
 connect(b,nk,'neck')
 for s,ix in [(1,4),(-1,12)]:
  b=[rings[9][ix],rings[9][ix+1],rings[10][ix+1],rings[11][ix+1],rings[12][ix+1],rings[12][ix],rings[12][ix-1],rings[11][ix-1],rings[10][ix-1],rings[9][ix-1]]
  if s==-1:b=[b[0]]+b[:0:-1]
  for i,idx in enumerate(b):
   amt=[.11,.10,.12,.13,.18,.23,.18,.13,.12,.10][i]
   weights[idx]=blend('chest','arm'+('R' if s==1 else 'L'),amt)
  rings.append(b)
 measure('torso')
 global scarf_root,bow_root
 scarf_root=[rings[13][i] for i in [-1,0,1]]+[rings[14][i] for i in [1,0,-1]]
 bow_root=[rings[1][i] for i in [11,10,9]]+[rings[3][i] for i in [9,10,11]]
 return rings[0],rings[-2:]
def arms(s,a):
 side='R' if s==1 else 'L'
 A,B,C=[k+side for k in ('arm','fore','hand')]
 # rings in plane transverse to the humerus, start point inside the arm, moving back
 rows=[(210,924,83,80,.73,.66,.865),(231,898,76,76,.74,.67,.96),
       (241,880,70,74,.79,.62,1),(256,859,87,83,.77,.635,1),(274,830,78,75,.80,.60,.90),
       (290,811,58,59,.80,.6,.62),(302,792,69,66,.80,.60,.49),
       (322,769,74,68,.80,.60,.33),(335,754,66,64,.80,.60,.22),
       (333,749,53,49,.79,.61,.18),(350,736,51,46,.79,.61,0),
       (389,688,37,33,.82,.57,0),(416,650,29,33,.87,.49,0)]
 for k,(x,z,r,d,u,v,t) in enumerate(rows):
  if k in (2,10):continue
  def fn(i,theta):
   theta+=[.80,1.19,1.31,1.14,.91,.68,.51,.36,.23,.18,.12,.09,.04][k]*pi/5
   fold=(sin(theta*3+k)+cos(2*theta+1)) if 2<=k<=5 else 0
   h=-cos(theta)*(r+5*fold-[18,13,8,5,4,0][min(k,5)]*max(cos(theta),0))
   return (x+h*u)*s,d*sin(theta)-max(0,x-306)*.138,z+h*v+fold*5
  w=blend('chest',A,t) if k<2 else blend(A,B,1-t) if k<11 else blend(B,C,[.04,.38][k-11])
  b=ring(10,w,fn)
  strip(a,b,('sleeve' if k<6 else 'cuff' if k<=9 else 'arm')+side,k-1,k,True,True)
  a=b
 measure('sleeve')
 # gently flexed palm with a radial branch for the thumb
 def handpt(u,d,l,t=1):
  angle=-.24*min(1,l/46)
  u,d=u*cos(angle)-d*sin(angle),d*cos(angle)+u*sin(angle)
  return p((s*(420+.49*l+u*.872-0.0017*l*l),d-16-.095*l,645-.87*l+.49*u),blend(B,C,t))
 # sequence inner palm then pinkie side, across back to index
 for j,(l,h,r) in enumerate([(12,47,28),(44,55,27),(63,54,22)]):
  b=[handpt(u*r,d*h,l-(d>0)*d*max(0,j-1)*10,.75 if j==0 else 1)
     for u,d in [(-1,-.49),(-.94,.05),(-.81,.55),(-.55,.91),(.50,.94),(.87,.47),(1,.03),(.95,-.5),(.56,-.94),(-.55,-.96)]]
  if j==1:strip(section(a,0,8),section(b,0,8),'palm'+side,0,1,False)
  else:strip(a,b,'palm'+side,2*j,2*j+1,True,True)
  if j==0:c=b
  if j==1:
   root=[c[0],c[9],c[8],b[8],b[9],b[0]]
   # thumb
   for q,(l,d,u,r) in enumerate([(40,-68,-32,15),(64,-76,-44,13)]):
    g=[handpt(u+du*r,d+dv*r,l+du*.32*r+dv*.36*r) for du,dv in [(-1,0),(-.56,-.85),(.48,-.87),(1,0),(.52,.87),(-.50,.84)]]
    strip(root,g,'thumb'+side,q,q+1,cut=True);root=g
   f(g,'end'+side)
  a=b
 # ordered cross sections through the four fingertips
 # palm end runs from front (index finger) to back
 for i,(inner,outer,d,l) in enumerate([(0,7,-40,113),(1,6,-13,122),(2,5,14,116),(3,4,39,102)]):
  root=[a[(9+i)%10],a[(8-i)%10],a[(7-i)%10],a[i]]
  for j,(r,L) in enumerate([(13,l-22),(9,l)]):
   g=[handpt(du*r-(3+2*i)*(j+.42),d+dv*r+(i-1.5)*(j+1)*4,L+du*3) for du,dv in [(-1,-.86),(1,-.91),(1,.9),(-1,.86)]]
   strip(root,g,'finger'+str(i)+side,j,j+1,cut=True);root=g
  f(g,'end'+side)
 measure('hand')
def legs(waist):
 # seat, crotch saddle and the two split panels of the apron
 rows=[(605,165,128,127),(560,179,138,137),(521,181,139,131)]
 a=waist
 for j,(z,rx,ry,back) in enumerate(rows):
  def fn(i,t):
   k=min(i,20-i)
   x=[0,36,72,111,138,rx,rx*.96,rx*.82,rx*.61,rx*.32,0][k]
   y=[-ry,-ry+1,-ry+6,-ry+16,-ry+34,-15,back*.36,back*.7,back*.91,back*.994,back][k]
   if j==0:x*=.95 if k<=4 else 1
   return (x if i<=10 else -x,y,z+ (k==5)*6)
  b=ring(20,'hips',fn)
  for i,idx in enumerate(b):
   t=min(i,20-i)
   if t not in (0,10):
    front=max(0,min(1,-V[idx][1]/94))
    amt=([.081,.261,.47][j]-front*[.025,.124,.22][j])*min(1,t*.77,(10-t)*.55)
    weights[idx]=blend('hips','leg'+('R' if i<10 else 'L'),amt)
  connect(a,b,'seat',j-1,j);a=b
 cross=[p((0,y,z),'hips') for y,z in [(45,484),(-54,505)]]
 for s in [1,-1]:
  side='R' if s>0 else 'L'
  A,B,C=[k+side for k in ('leg','shin','foot')]
  a=section(b,0,10)+cross if s>0 else section(b,-10,0)[::-1]+cross
  for j,(z,rx,depth) in enumerate([(479,85,115),(401,79,101),(332,77,86)]):
   def fn(i,t):
    x=[9,43,83,125,157,94+rx,94+rx*.86,94+rx*.54,94,94-rx*.58,94-rx*.78,94-rx*.812][i]
    y=[-124,-137,-135,-126,-108,-22,depth*.49,depth*.83,depth*.94,depth*.77,depth*.42,-37][i]+(j*(12 if i<=3 else 9 if i==4 else 2))
    return x*s,y,z+(-4*cos(t*1.5)+1 if j>1 else 0)
   g=ring(12,blend(A,B,[.09,.15,.54][j]),fn)
   for i,idx in enumerate(g):
    front=max(0,min(1,-V[idx][1]/97))
    h=([.29,.07,.0][j]+front*[.235,.008,.001][j])
    k=[.02,.161,.49][j]
    if i==0 or i>=10:h+=[.099,.089,.0][j]
    if i==11:h+=[.027,.002,.0][j]
    if i>5:k=[.08,.295,.51][j]
    weights[idx]={'hips':h,A:1-h-k,B:k}
   strip(a,g,'thigh'+side,j-1,j,cut=True);a=g
  for k,(z,x,cy,rx,ry,dz) in enumerate([(319,94,-9,72,79,0),(298,94,-7,71,77,-4),
     (265,94,-1,78,83,4),(238,94,4,72,75,3),(224,94,2,65,65,-1),
     (211,94,1,80,77,-5),(202,94,1,86,80,-2),(166,94,0,81,77,-2),
     (153,94,0,68,64,0),(116,95,-2,67,68,1),(104,96,-15,70,84,2),
     (83,97,-47,75,125,12),(66,98,-56,80,131,5),(39,98,-56,81,135,0),
     (30,98,-56,83,136,0),(8,98,-56,82,135,0),(0,98,-56,78,130,0)]):
   def fn(i,t):
    u=t-pi/3
    zz=z+sin(t*3+.7*k)*dz if k<5 else z+dz*cos(u)
    if k in (5,7):zz+=3*sin(u+1.2)+2*sin(3*u)
    if k==11:zz=85+7*cos(2*u)+11*cos(u)
    def q(r):return copysign(abs(r)**(.70 if k>10 else .9),r)
    px=rx*q(sin(u))
    return s*(x+px-cos(u)*min(6,max(0,(k-8)*2))),cy-ry*q(cos(u)),zz
   if k in (3,6):continue
   w=blend(A,B,[.531,.597,.775][k]) if k<3 else blend(B,C,max(0,min(1,(156-z)/98)))
   g=ring(12,w,fn)
   strip(offset(a,8),offset(g,8),('hem' if k==0 else 'pant' if k<=4 else 'trim' if k<=8 else 'boot' if k<=13 else 'sole')+side,k-1,k,cut=True);a=g
  f(a,'tread'+side)
 measure('lower')
def build():
 nk=neck();hat(skull(nk));fringe()
 waist,ab=torso(nk)
 arms(1,ab[0]);arms(-1,ab[1]);legs(waist)
 tie(True);tie(False)
def tie(front):
 tag='tie' if front else 'bow'
 root=scarf_root if front else bow_root
 window('scarf' if front else 'belt',set(root),6)
 if front:
  # a reef knot with a pair of leaf-like tails
  spec=[(18,-145,964,26,27,0),(32,-149,943,19,14,.54),(54,-146,918,30,17,.70),(82,-149,875,10,10,.77)]
 else:spec=[(21,154,648,29,26,0),(31,154,641,18,16,0),(79,159,630,44,26,.33),(107,144,624,30,16,.45)]
 W=blend('chest','neck',.05) if front else blend('hips','spine',.26)
 rows=[]
 for s in [-1,1]:
  half=[]
  for j,(x,y,z,r,d,t) in enumerate(spec):
   def fn(i,a):
    return s*(x+t*r*cos(a)),y+(-1 if front else 1)*d*sin(a),z+sqrt(1-t*t)*r*cos(a)
   b=ring(6,W,fn);half.append(b)
  f(b,tag+'end'+str(s))
  rows+=half if s==1 else half[::-1]
 for j,(a,b) in enumerate(zip(rows,rows[1:])):
  if j==3:
   strip(section(a,5,10),section(b,5,10),tag,j,j+1,False,True)
   join=[a[4],b[4],b[5],a[5]]
   strip(root,join,tag+'base',cut=True)
  else:strip(offset(a,4),offset(b,4),tag,j,j+1,cut=True)
 measure(tag)
 if not front:
  # two short unstarched linen ends falling from under the bow
  for side in [-1,1]:
   b,c=(rows[4],rows[5]) if side==1 else (rows[3],rows[2])
   a=[b[3],c[3],c[4],b[4]]
   window(tag,set(a),4)
   for j,(x,y,z,w,h) in enumerate([(34,163,593,18,12),(51,172,542,30,10),(65,173,491,41,9)]):
    g=[p((side*(x+w*dx),y+dy*h-(x+w*dx)*.16,z+dx*w*.23),{'hips':[.78,.76,.642][j],'spine':[.22,.115,.05][j],'leg'+('R' if side>0 else 'L'):[0,.125,.308][j]}) for dx,dy in [(-1,1),(1,1),(1,-1),(-1,-1)]]
    strip(a,g,'tail'+str(side),j,j+1,cut=True);a=g
   f(g,'tailend'+str(side))
 measure('tails')
def compact():
 used=sorted(set(q for ids,t,u in F for q in ids))
 mapping={q:k for k,q in enumerate(used)}
 for l in [V,weights]:l[:]=[l[k] for k in used]
 for ids,t,uv in F:ids[:]=[mapping[q] for q in ids]
 old=list(cuts);cuts.clear()
 for a,b in old:
  if a in mapping and b in mapping:seam(mapping[a],mapping[b])
