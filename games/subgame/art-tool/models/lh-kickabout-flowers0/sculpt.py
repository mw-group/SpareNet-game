# Low poly cage. Coordinates in millimetres, all branches grow out of open edge loops.
from math import *
import numpy as np
P=[]; W=[]; F=[]; boxes={}; parts={}
def weight(a,b,t):
 t=max(0,min(1,t))
 return {a:1-t,b:t}
def vert(p,w):
 P.append(tuple(float(c) for c in p));W.append({w:1} if isinstance(w,str) else w);return len(P)-1
def face(g,vs,uv):
 F.append((g,vs,uv))
def box(k,w,h):boxes[k]=(w,h)
def band(k,size,rows,levels=None,shift=None,omit=lambda i,j:False,us=None):
 # unrolled chart from the back seam, u=.5 at center front
 box(k,*size);n=len(rows[0]);shift=n//2 if shift==None else shift
 if levels==None:levels=list(range(len(rows)))
 for j,(a,b) in enumerate(zip(rows,rows[1:])):
  assert len(a)==len(b)
  for h in range(n):
   i=(shift+h)%n;l=(i+1)%n
   if omit(i,j):continue
   u,v=(h/n,(h+1)/n) if us is None else us[h:h+2]
   t,q=levels[j]/levels[-1],levels[j+1]/levels[-1]
   face(k,[a[i],a[l],b[l],b[i]],[(u,t),(v,t),(v,q),(u,q)])
def cap(k,size,r,c=None):
 box(k,*size);n=len(r)
 pts=[(.5+.49*sin(i*tau/n),.5-.49*cos(i*tau/n)) for i in range(n)]
 if c==None:c=vert(np.mean([P[p] for p in r],axis=0),W[r[0]])
 for i in range(n):face(k,[c,r[i-1],r[i]],[(.5,.5),pts[i-1],pts[i]])
def border(grid,i,j,w,h):
 n=len(grid[0]);get=lambda a,b:grid[b][a%n]
 return ([get(i+t,j) for t in range(w)]+[get(i+w,j+t) for t in range(h)]
        +[get(i+w-t,j+h) for t in range(w)]+[get(i,j+h-t) for t in range(h)])
def sp(x,p):return copysign(abs(x)**p,x)
def bodyweight(z):
 if z<820:return weight('hips','spine',(z-740)/80)
 if z<1100:return weight('spine','chest',(z-852)/123)
 if z<1195:return weight('chest','neck',(z-1148)/55)
 return weight('neck','head',(z-1200)/46)
T=[]
# waist piping is cut into the surface. Shoulder holes take the sleeves.
for j,(z,rx,ry,y) in enumerate([
 (647,174,117,0),(702,173,119,4),(753,153,105,0),(779,146,98,0),(787,156,108,0),(813,155,106,0),(819,146,97,0),
 (844,145,99,0),(887,131,94,0),(953,149,109,-4),(1013,173,120,-6),(1091,201,101,0),(1144,180,79,3),
 (1162,102,73,3),(1186,82,71,0),(1192,62,54,0),(1224,59,55,-4)]):
 row=[]
 for i in range(16):
  a=i*pi/8;c=cos(a);s=sin(a);d=sin(a*3+.45)
  x=rx*sp(s,.88); yy=y-ry*sp(c,.89);zz=z
  if j<=2:
   # front of short split apron
   if i==0:yy=[-92,-126,-113][j];zz=[642,710,753][j]
   if i in (1,15):yy-=12
   if i==8:zz-=[21,3,0][j];yy-=9
  if j in [2,3,4,5,6,7,8]:zz+=d*(4 if j!=7 else 12)
  if j in [7,8]:yy-=c*8*sin(4*a+2*j);x+=s*6*d
  if j in [9,10,11,12] and i in [3,4,5,11,12,13]:
   x=copysign([139,145,163,163][j-9] if abs(c)>.1 else [145,155,179,204][j-9],x)
   yy=([69,86,91,53][j-9]*copysign(1,-c) if abs(c)>.1 else 0)
   zz=[975,1021,1098,1146][j-9]+(13 if abs(c)<.1 and j==12 else 0)
  if j==12:
   zz+=3-5*abs(s)**7-max(0,c)**4*30
   yy-=max(0,c)**4*22
   if i in (2,14):yy-=10
   if i in (6,10):yy+=8
  if j in (13,14,15):zz-=max(c,0)**5*[29,37,24][j-13]
  if j==16:zz-=13*c
  w=bodyweight(z)
  if j in range(9,13) and i in (3,4,5,11,12,13):
   w=weight('chest','arm'+('R' if x>0 else 'L'),([.11,.14,.25,.28][j-9] if abs(c)>.1 else [.12,.15,.28,.35][j-9]))
  if 13<=j<=15:w=bodyweight(zz)
  if j<3:
   frac=[.39,.23,.066][j]
   if i==0 or i==8:w={'hips':1-frac,'legL':.5*frac,'legR':.5*frac}
   else:w=weight('hips','legR' if x>0 else 'legL',frac)
  row.append(vert((x,yy,zz),w))
 T.append(row)
band('bodice',(424,260),T,[0,47,84,103,111,131,138,157,192,235,280,340,388,443,465,481,507],omit=lambda i,j:9<=j<12 and i in (3,4,11,12))
bridge=vert((0,-12,592),{'hips':.55,'legR':.225,'legL':.225})
for sign,side in [(1,'R'),(-1,'L')]:
 # legs, upper thigh to knee, trouser gather, boot collar, foot
 thigh,calf,foot='leg'+side,'shin'+side,'foot'+side
 L=[[T[0][(i*sign)%16] for i in range(9)]+[bridge]]
 for j,(z,x,y,r,d,front) in enumerate([
 (587,88,0,88,103,130),(512,96,0,91,88,132),(478,97,1,94,81,135),
 (484,98,2,78,77,102),(450,99,-3,77,74,88),(406,99,-11,73,68,83),
 (375,99,-10,71,66,82),(338,100,-3,82,70,76),(309,99,2,77,76,75),
 (293,99,1,64,64,65),(263,99,1,62,62,59),
 (259,99,1,76,76,76),(241,99,0,84,81,80),(207,99,1,81,80,79),
 (198,99,1,70,71,68),(125,99,0,65,69,74),
 (94,99,0,69,71,122),(75,99,0,80,74,182),(47,99,0,84,75,204),
 (37,99,0,82,76,207),(29,99,0,86,80,211),(9,99,0,85,79,210),(0,99,0,80,74,205)]):
  row=[]
  for i in range(10):
   a=i*tau/10;c=cos(a);s=sin(a)
   if j<3: a=radians([ -27,13,48,76,96,121,151,190,231,270][i]);c=cos(a);s=sin(a)
   xx=x+r*sp(s,.84);yy=y-(front if c>0 else d)*sp(c,.84);zz=z
   if j<3:
    if i==0:xx=[15,19,22][j];yy=-front+6;zz-=5
    if i==1:yy=-front;xx=[69,73,78][j]
    if i==2:yy=-front+12;xx=[128,141,151][j]
    if i==3:yy=-[74,72,68][j]
    if i==8:xx=[24,28,29][j];yy=[46,41,40][j]
    if i==9:xx=[22,24,25][j];yy=-[38,46,51][j];zz+=7
    if i in (3,4): zz+=7
   if j==3:
    a=radians([-26,10,46,81,111,150,184,216,249,290][i]);c=cos(a);s=sin(a)
    xx=x+r*s;yy=y-(d if c<0 else front)*c
    zz-=14 if i in [4,5,6,7] else (14 if i in [8,9] else 0)
   if j in (4,5,6,7,8,9):
    zz+=sin(a+.6*j)*(12 if j in (7,8) else 6);xx+=s*4*cos(3*a+j);yy+=c*4*cos(3*a+j)
   if j in (11,12,13,14):zz+=s*3-c*2
   if j>=15:
    # toe box, ankle, arch & rubber welt
    if j>=16:
     k=min(i,10-i);f=(j-16)
     xx=x+r*copysign([[0,.76,.97,.98,.69,0],[0,.79,1,.92,.75,0],[0,.74,1,.90,.78,0]][min(f,2)][k],s)
     yy=[-front,-front*(.80 if f==0 else .891),-[34,70,93][min(f,2)],4,d*.83,d][k]
     if j==16:zz+=[16,11,0,-6,-7,-4][k]
     if j==17:zz+=[10,8,7,-10,-13,-12][k]
     if j>=18:zz+=(6 if k==3 else 0)+ (3 if k==0 else 0)
   if j==0:w=weight('hips',thigh,[.45,.55,.59,.6,.6,.6,.6,.6,.49,.39][i])
   elif j<15:
    # spread the short, inner folds; keep the outside of each joint full
    reach=71+1.38*max(0,yy+13)
    ankle=max(0,min(1,(174-zz)/92))
    knee=max(0,min(1,.5+(389-zz)/(reach*2)))
    hip=([0,.15,.063,.025][j] if j<4 and yy<0 else 0.)*min(1,max(0,-yy/90))
    if j in (1,2,3) and i==0:hip=[0,.30,.16,.09][j]
    if j in (1,2,3) and i==9:hip=[0,.21,.09,.055][j]
    w={'hips':hip,thigh:(1-knee)*(1-hip),calf:knee*(1-ankle),foot:ankle}
   else:w=weight(calf,foot,(174-zz)/92)
   row.append(vert((sign*xx,yy,zz),w))
  L.append(row)
 if sign>0:RL=L
 band('leg'+side,(257,179),L[:12],[0,39,84,105,134,151,178,196,218,235,247,264],shift=6)
 band('boot'+side,(265,129),L[11:],[0,14,22,39,45,78,105,133,148,153,158,168,172])
 cap('sole'+side,(64,108),L[-1])
 # arms; hole spans side from front to back, starting underarm
 upper,lower,hand='arm'+side,'fore'+side,'hand'+side
 A=[border(T,3 if sign>0 else 11,9,2,3)]
 if sign<0:A[0]=[A[0][(2-i)%10] for i in range(10)]
 # in local frame i0 underfront, 1 under, 2 underback, 6 outermost
 H=np.array([.81915,0,.57358]);B=np.array([0,1,0]);D=np.array([.57358,0,-.81915])
 def ap(dist,h,b,bend=0):
  p=np.array([189.,0,1101.6])+D*dist+H*(h+bend)+B*(b-max(0,dist-222)*.077)
  return (sign*p[0],p[1],p[2])
 def aw(t):
  if t<160:return weight('chest',upper,(t+10)/105)
  if t<355:return weight(upper,lower,(t-159)/131)
  return weight(lower,hand,(t-379)/95)
 for j,(t,r,d) in enumerate([(97,86,83),(152,74,73),(191,82,79),(219,72,71),
   (224,89,87),(239,95,91),(281,90,87),(290,76,77),(293,63,62),(333,56,57),
   (377,43,43),(384,60,59),(399,65,63),(444,60,59),(449,46,49),
   (483,46,62),(515,40,67)]):
  row=[]
  for i in range(10):
   a=(i-1)*tau/10;s=sin(a);c=cos(a)
   dt=0;h=-r*c;b=d*s
   if j==0:dt=2*c+3*s;h+=8
   if j<=6:
    h+=max(0,c)**.67*[22,23,25,22,27,29,28][j];b-=max(0,s)*max(0,c+.32)*13
   if j in (1,2,3):dt=8*sin(a*2+j)+4*s;h+=7*cos(a*3+j);b+=3*sin(3*a+j)
   if 4<=j<=8:dt=4*sin(a+1)
   if j==9:h+=7
   if j in (7,8):h+=max(0,c)*20
   if j>=11:dt=-c*4
   if j>=14:h-=4*(j-13);b=d*sp(s,.82)
   if j>=15:
    h=r*[-.72,-.92,-.75,-.30,.46,.91,1,.78,.27,-.33][i]-(j-14)*6
    b=d*[-.59,0,.63,.99,.97,.59,0,-.67,-1,-1][i]
   w=aw(t+dt)
   if j<=1:w=weight('chest',upper,(.603-.068*c-.048*s if j==0 else .85))
   if 1<=j<=9:
    fore=max(0,min(1,.5+(t+dt-226)/(153+max(0,-b)*1.6)))
    trunk=.15 if j==1 else (.045 if j==2 else 0)
    w={'chest':trunk,upper:(1-trunk)*(1-fore),lower:(1-trunk)*fore}
   row.append(vert(ap(t+dt,h,b),w))
  A.append(row)
 # tuned across the catch, run, dive and shoulder roll extremes
 for subrow,weights in zip(A,[[0.1078, 0.1232, 0.0728, 0.1349, 0.1564, 0.266, 0.3033, 0.1093, 0.2916, 0.1029], [0.5369, 0.4753, 0.4945, 0.5494, 0.623, 0.6224, 0.7106, 0.6889, 0.6419, 0.6748]]):
  for vi,q in zip(subrow,weights):W[vi]=weight('chest',upper,q)
 # base of four separate glove digits, inner palm to outer
 end=[]
 for i in range(10):
  k=[1,2,3,4,4,3,2,1,0,0][i];e=[533,533,537,540,546][4-k]
  h=(-1 if i<4 or i==9 else 1)*[12,19,23,19,13][k]-17
  end.append(vert(ap(e,h,(k-2)*30),hand))
 A.append(end)
 band('arm'+side,(223,246),A,[0,59,103,128,146,155,165,192,203,210,235,263,276,287,318,328,351,374,393],
  shift=2,omit=lambda i,j:i in (8,9) and j in (15,16))
 for k in range(4):
  base=[end[(k+9)%10],end[k],end[7-k],end[8-k]]
  f=[base];l=[67,78,72,54][k]
  e=[543,539,535,533][k]
  for u,r in [(.39,1),(.82,.88),(1,.55)]:
   f.append([vert(ap(e+l*u+hh*6*u,-17-28*u*u+hh*18*r,(k-1.5)*(30+6*u)+bb*11.6*r),hand)
           for hh,bb in [(-1,-1),(-1,1),(1,1),(1,-1)]])
  key='digit'+side+str(k)
  band(key,(49,45),f,[0,38,78,100],shift=0)
  cap('tip'+side+str(k),(15,12),f[-1])
 thumb=[border(A,8,15,2,2)]
 P[thumb[0][5]]=tuple(np.asarray(P[thumb[0][5]])+[0,8,0])
 # root at palmar/front edge
 for j,(t,h,b,r) in enumerate([(486,-31,-78,25),(512,-46,-95,22),(537,-55,-99,21),(552,-57,-99,12)]):
  row=[]
  for i in range(8):
   a=tau*(i-1)/8
   row.append(vert(ap(t-r*[.78,.47,.16,.08][j]*cos(a),h-r*(.72*sin(a)+[.45,.56,.67,.69][j]*cos(a)),b+r*(.72*sin(a)-[.45,.56,.67,.69][j]*cos(a))),hand))
  thumb.append(row)
 for j in (1,):
  for i in range(8):
   p=thumb[j][i]
   vtx=np.array(P[p])
   near=[P[r[i]] for r in (thumb[0],thumb[2])]
   P[p]=tuple(.47*vtx+.53*np.mean(near,axis=0)+([0,-4,-8] if i==5 else [0,0,0]))
 band('thumb'+side,(65,48),thumb)
 cap('thumbtip'+side,(16,16),thumb[-1])
parts['body']=len(P)
def zipper(k,size,a,b,pairs):
 box(k,*size);n,m=len(a),len(b)
 for (i,j),(l,h) in zip(pairs,pairs[1:]):
  z=[(a[i%n],(i/n,0))]
  if i!=l:z.append((a[l%n],(l/n,0)))
  z.append((b[h%m],(h/m,1)))
  if j!=h:z.append((b[j%m],(j/m,1)))
  face(k,[v for v,uv in z],[uv for v,uv in z])
# Chin, smile, cheeks, eyelids, bangs, beret. The rear hairline runs up behind the ears.
G=[]
angles=[0,10,21,35,52,70,90,112,135,158,180]
for j,(z,rx,front,back,cz) in enumerate([
 (1235,76,125,61,1243),(1245,100,156,84,1268),(1270,125,170,108,1308),
 (1300,146,179,129,1350),(1326,156,183,144,1372),(1351,163,181,154,1394),
 (1380,164,179,162,1417),(1419,160,181,164,1445),(1453,159,180,167,1465),
 (1490,165,181,168,1486),(1528,169,174,162,1507),(1541,177,181,169,1522),
 (1556,182,184,176,1537),(1561,209,204,199,1545),(1600,215,205,206,1588),
 (1650,179,178,177,1647),(1685,110,109,108,1686)]):
 row=[]
 for i in range(20):
  f=min(i,20-i);a=radians(angles[f])*(1 if i<=10 else -1);s=sin(a);c=cos(a)
  x=rx*s; y=-(front if c>=0 else back)*c
  zz=z+(cz-z)*(1-c)*.5
  if j<11:
   if f<=5:
    # broader frontal planes below the brow; tuck under cheekbones
    y-=([0,2,6,13,16,8][f])*min(1,(j+1)/3)
    if j==2:y+=([0,1,5,7,8,6][f])
    if j==3:y+=([0,0,4,10,7,3][f]);zz+=[0,0,4,13,12,6][f]
    if j==4:y+=[0,0,2,5,1,0][f]
    if j==5:y-=[9,3,0,2,4,0][f]
    if j==6:y-=[7,1,3,4,3,0][f]
    if j==7:y+=[1,1,-2,1,2,1][f]
    if j==8:y-=[4,3,0,2,0,0][f]
   if f>=5:
    if j==1 and f>5:zz+=8
    if j==2 and f>5:zz+=12
    if j==3 and f>5:zz+=17
    if 3<=j<=9:
     mod=(5+6*cos(2*zz*.033+a*6))*(1 if f>5 else .2)
     y-=mod*c;x+=mod*s
  if f in (5,6,7) and 3<=j<=6:
   y=y*.69-5
   if j==3:zz=1338
   if j==6:zz=1423
   if j==5:zz=1380
   if j==4:zz=1356
  if j<=4:
   zz+=max(0,1-j/5)*(1-c)*13
   zz-=max(0,1-j/3)*max(c,0)**4*7
   x*=1-.058*max(0,1-j/4)
   if j==0:y-=9*(1+c)
  if j==9 and i in (0,1,2):zz+=[8,19,10][i]
  if j>=10:
   l=max(0,j-12);r=(1 if j<16 else .46)
   p=(cos(a*7+.27*j)+.53*sin(a*4-j*.6))*[0,1,2,6,7,6,4][j-10]
   x+=p*s-[0,1,0,12,18,23,23][j-10];y-=p*c
   zz+=r*(s*18+6*cos(3*a-.8)+3*sin(5*a+j*.6))
   if j in (13,14,15):
    shift=[8,13,12][j-13]
    x-=shift*max(0,-s)
    zz-=shift*1.45*max(0,-s)
   if j==13 and i==4:y+=9;zz+=7
   if j==16:zz=min(1696,zz)
  row.append(vert((x,y,zz),'head'))
 G.append(row)
pairs=[(i*4+j,i*5+k) for i in range(4) for j,k in [(0,0),(1,1),(2,2),(2,3),(3,4)]]+[(16,20)]
zipper('jaw',(183,32),T[-1],G[0],pairs)
def exc(i,j):
 return (i in (19,0) and 4<=j<6) or (i in (5,6,13,14) and 3<=j<6) or (i in (9,10) and 6<=j<8) or (i in (0,1) and 9<=j<11) or (i in (2,3) and j==9)
band('head',(632,231),G[:11],[0,25,52,82,108,133,162,201,235,272,310],omit=exc)
band('beret',(496,116),G[10:],[0,16,33,61,106,162,237],omit=lambda i,j:exc(i,j+10) or (i in (2,3) and 2<=j<4))
cap('crown',(95,94),G[-1],vert((-42,6,1702.110254),'head'))
# nose bud
nose=[border(G,-1,4,2,2)]
nose.append([vert((x,y,z),'head') for x,y,z in [(-22,-200,1337),(0,-208,1336),(22,-200,1337),(26,-208,1352),(17,-207,1365),(0,-211,1369),(-17,-207,1365),(-26,-208,1352)]])
band('nose',(107,25),nose);cap('noseEnd',(46,34),nose[-1],vert((0,-220,1354),'head'))
for sign,side in [(1,'R'),(-1,'L')]:
 g=border(G,5 if sign>0 else 13,3,2,3)
 if sign<0:g=[g[(2-i)%10] for i in range(10)]
 ear=[g]
 for k in range(2):
  r=[]
  for i in range(10):
   a=tau*(i-1)/10;s=sin(a);c=cos(a)
   x=([187,194][k]+s*[30,22][k]-c*8-4*c*c)
   y=-21+s*[24,18][k]-7*k
   zz=1369-c*[52,39][k]
   if i==0 and k==0:y-=8
   r.append(vert((x*sign,y,zz),'head'))
  ear.append(r)
 band('ear'+side,(110,34),ear,[0,36,48])
 cap('concha'+side,(44,55),ear[-1],vert((179*sign,-14,1365),'head'))
parts['face']=len(P)
# wavy ponytail. The ribbon is cut into its root.
tail=[border(G,9,6,2,2)]
for j,(x,y,z,r,d,tilt) in enumerate([
 (0,190,1430,48,42,0),(0,210,1432,59,52,7),(2,230,1430,52,46,16),
 (9,267,1410,78,75,45),(21,287,1360,80,71,82),
 (7,280,1296,72,67,108),(-26,253,1227,79,71,95),
 (-28,258,1166,76,67,63),(-3,289,1125,63,47,39),
 (29,332,1116,41,33,1),(56,367,1129,24,22,-27)]):
 a=radians(tilt)
 tail.append([vert((x-r*sin(tau*(i-1)/8),y-d*sin(a)*cos(tau*(i-1)/8),z-d*cos(a)*cos(tau*(i-1)/8)),'head') for i in range(8)])
band('tail',(181,201),tail,[0,25,46,66,105,161,224,302,362,411,461,492],shift=1)
cap('tailEnd',(28,28),tail[-1],vert((64,375,1158),'head'))
# swept lock rolls off the cap band, forks to a little upturn
bang=[border(G,0,9,2,2)]
for j,(x,y,z,r,d,angle) in enumerate([
 (39,-207,1531,28,29,-12),(10,-232,1537,31,26,10),(-24,-237,1518,37,33,34),
 (-58,-230,1505,35,34,23),(-98,-211,1495,34,32,6),(-149,-174,1487,29,31,16),
 (-182,-142,1456,21,19,34),(-196,-125,1431,13,12,64)]):
 a=radians(angle)
 row=[]
 for i in range(8):
  b=tau*(i-1)/8
  # perpendiculars in the lock section
  u=-r*cos(b);v=-d*sin(b)
  turn=radians([-68,-25,0,11,29,34,32,25][j])
  row.append(vert((x-u*sin(a)*cos(turn)+v*sin(turn),y+u*sin(a)*sin(turn)+v*cos(turn),z+u*cos(a)),'head'))
 bang.append(row)
band('bang',(174,184),bang,[0,28,57,96,145,193,251,297,327],shift=3)
cap('curl',(23,22),bang[-1],vert((-190,-106,1403),'head'))
sidehair=[border(G,2,9,2,1)]
for j,(x,y,z,r,d,ang) in enumerate([(105,-191,1517,22,18,9),(141,-180,1491,23,19,27),(169,-144,1478,26,24,18),(185,-111,1465,25,23,32),(183,-85,1442,20,17,54),(171,-78,1414,12,13,77)]):
 row=[]
 for i in range(6):
  a=(i-1)*tau/6
  b=radians(ang);turn=radians([-18,25,52,70,88,108][j])
  h=-r*cos(a);l=d*sin(a)
  row.append(vert((x+h*sin(b)*cos(turn)-l*sin(turn),y+h*sin(b)*sin(turn)+l*cos(turn),z+h*cos(b)),'head'))
 sidehair.append(row)
band('sidelock',(94,94),sidehair)
cap('sideTip',(15,15),sidehair[-1],vert((158,-79,1396),'head'))
parts['hair']=len(P)
# five-lobed flower brooch. The underside grows out of a small opening in the cap.
daisy=border(G,2,12,2,2)
O=np.array([137,-163,1593]);N=np.array([.64,-.75,.16]);N/=np.linalg.norm(N)
U=np.cross((0,0,1),N);U/=np.linalg.norm(U);V=np.cross(N,U)
petals=[]
for j in range(3):
 row=[]
 for i in range(20):
  a=tau*(i-2.5)/20
  R=([37,60,69,60],[32,56,63,56],[26,27,28,27])[j][i%4]
  h=[1,16,27][j]
  row.append(vert(O+(sin(a)*U-cos(a)*V)*R+N*h,'head'))
 petals.append(row)
zipper('petalsBase',(132,22),daisy,petals[0],[(i*2+j,i*5+k) for i in range(4) for j,k in [(0,0),(0,1),(1,2),(1,3),(2,4)]]+[(8,20)])
band('petals',(204,42),petals,[0,16,49])
cap('daisy',(41,41),petals[-1],vert(O+N*40,'head'))
parts['all']=len(P)
