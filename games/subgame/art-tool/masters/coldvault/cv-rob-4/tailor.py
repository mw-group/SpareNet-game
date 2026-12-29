# Driver. Coordinates below are in millimetres in the shared bind pose.
import numpy as np
from math import *
def sat(a):return max(0,min(1,a))
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
def bump(x):return exp(-x*x)
def sp(v,a):return copysign(abs(v)**a,v)
def mix(a,b,t):return a+(b-a)*t
def blend(weights):
 w={}
 for b,v in weights:
  if v>0.0001:w[b]=w.get(b,0)+v
 return w
def grad(k,L):
 for (j,a),(i,b) in zip(L,L[1:]):
  if k<=i:
   t=sat((k-j)/(i-j))
   return blend([(a,1-t),(b,t)])
 return {L[-1][1]:1}
def torso(z):return grad(z,[(936,'hips'),(1030,'spine'),(1162,'chest'),(1340,'chest2'),(1440,'chest2'),(1510,'neck'),(1566,'head')])
def side(d):return '.L' if d==1 else '.R'
def pt(x,y,z,w=None,*p):return (float(x),float(y),float(z),w or torso(z),*p)
def loc(t):return np.array(t[:3])
def unit(x):return x/max(np.linalg.norm(x),1e-10)
def circ(n):return [i*tau/n for i in range(n+1)]
def make():
 global patches,head
 patches=[];head=0
 core()
 accessories()
 head=1
 face()
 # lower the head and compact the neck into the scarf; leave bind joints untouched
 done=set()
 for key,A,flip,mat,de,kw in patches:
  for row in A:
   if id(row) in done:continue
   done.add(id(row))
   for j,p in enumerate(row):
    x,y,z,w=p
    if mat and (key not in ['skin','silk']):row[j]=pt(x,y,z-21,w)
    elif mat and key=='skin':
     if row is A[-1]:row[j]=pt(x,y,z-21,w)
     elif row is not A[0]:row[j]=pt(x,y,z-21*(1 if row is A[-2] else .6 if row is A[-3] else .25),w)
 return patches
def panel(key,A,flip=False,density=1,**kw):
 # adjacent patches share literal seam positions and weights. Patch coordinates
 # are independent of the atlas to allow repacking both levels of detail.
 assert len(A)>1 and min(map(len,A))==max(map(len,A)),(key,list(map(len,A)))
 patches.append((key,A,flip,head,density,kw))
def tube(key,path,r,n=8,density=.95,axis=None,cap=True):
 # closed cross-section swept along a curved path
 A=[];e=None
 for i,p in enumerate(path):
  v=unit(loc(path[min(len(path)-1,i+1)])-loc(path[max(0,i-1)]))
  if e is None:e=np.array(axis if axis is not None else ([1.,0,0] if abs(v[0])<.8 else [0.,1,0]))
  f=unit(np.cross(v,e));e=np.cross(f,v)
  R=r if type(r) in (float,int) else r[i]
  a,b=(R,R) if type(R)!=tuple else R
  A.append([pt(*(loc(p)+e*(a*cos(t))+f*(b*sin(t))),p[3]) for t in circ(n)])
 if not cap and np.linalg.norm(loc(path[0])-loc(path[-1]))<.01:A[-1]=A[0]
 if cap:A=[[path[0]]*(n+1)]+A+[[path[-1]]*(n+1)]
 panel(key,A,density=density)
def stud(x,y,z,v,r,w,key='brass',n=10):
 t=np.array([x,y,z]);v=unit(np.array(v))
 tube(key,[pt(*(t+v*u),w) for u in [-1,3,5,6]],[r*.92,r,r*.81,r*.49],n)
def legw(d,z,y):
 s=side(d)
 if z<105:return grad(-y,[(60,'foot'+s),(145,'toe'+s)])
 return grad(z,[(125,'foot'+s),(203,'leg2'+s),(474,'leg2'+s),(623,'leg1'+s),(856,'leg1'+s),(983,'hips')])
def fold(a,z,k):
 # diagonal compression ridges pinched on the sides
 h=z+k*11+12*sin(a*2+k)+6*sin(3*a-z*.033)+7*sin(a+z*.046)
 return (3.7*sin(.105*h)+2.6*sin(.167*h+1)+1.9*sin(3*a-z*.075)+1.6*cos(a*5+z*.026))
def boot(d):
 # flared welt, recessed instep, rolled ankle and toe box
 shoe=[]
 for z,rx,cy,ry in [(0,51,-48,131),(5,56,-48,136),(20,56,-48,136),(24,58,-48,137),(30,58,-48,137),(33,54,-48,134),(34,51,-48,131),(48,51,-48,130),(62,50,-47,127),(70,48,-43,120),(78,46,-27,101),(90,45,-7,82),(105,44,10,68),(120,44,19,63),(135,42,24,58),(148,44,27,56),(161,45,28,55),(176,41,27,53),(199,43,26,54),(213,45,25,55),(222,45,25,55)]:
  row=[]
  for t in circ(24):
   a=t-pi/2
   y=cy-ry*sp(cos(a),.77 if z<81 else .96)
   x=rx*sp(sin(a),.82 if z<81 else 1)*(.91-.11*tanh((y+45)/45))+.082*(30-y)
   if z>95:x+=sin(3*a+z/10)*1.5
   h=z+sat((32-z)/18)*(15*bump((y+4)/35)+max(0,-y-122)*.16)
   u=162+x
   row.append(pt(d*u,y,h,legw(d,z,y)))
  shoe.append(row)
 panel('tread',[[pt(165*d,-40,0,legw(d,0,-40))]*25,shoe[0]],d<0,.6)
 panel('sole',shoe[:7],d<0)
 panel('boot',shoe[6:],d<0,1.13)
 # crossed laces set across the tongue 
 def vtx(i,j):
  p=shoe[i][6+j];return pt(p[0],p[1]-4,p[2]+2,p[3])
 for i in [10,11,12,13,14,15,16,17]:
  for s in [-1,1]:
   a=vtx(i,s*2);b=vtx(i+1,-s*2)
   mid=shoe[i][6];n=shoe[i+1][6]
   arch=pt((mid[0]+n[0])/2,(mid[1]+n[1])/2-6-3*s,(mid[2]+n[2])/2+4+s,a[3])
   tube('lace',[a,arch,b],3.05,5,.85,cap=False)
   if s==1 or i%2==0:stud(*a[:3],(d*s*.42,-1,.55),5,a[3],'eyelet',6)
 return shoe[-1]
def creased(rows,a,b,d,strength):
 out=[]
 for i,r in enumerate(rows):
  out.append(r)
  if i<a or i>=b:continue
  m=[]
  for j,(p,q) in enumerate(zip(r,rows[i+1])):
   t=j*tau/24-pi/2
   x,y,z=.5*(loc(p)+loc(q))
   f=strength*(sin(.158*z+3*sin(2*t+d)+d)+sin(t*4-.111*z)+.6*cos(t*4+z*.03))
   f*=1+.58*bump((z-513)/71)+.44*bump((z-1160)/76)-.54*bump((z-623)/85)
   w=blend([(b,v*.5) for u in (p,q) for b,v in u[3].items()])
   m.append(pt(x+f*d*sin(t),y-f*cos(t),z+2*sin(3*t+z*.018),w))
  out.append(m)
 return out
def leg(d):
 rows=[boot(d)]
 for z,x,y,r,h in [(212,155,20,52,63),(216,155,20,57,66),(225,155,20,59,68),(246,155,20,59,68),(253,155,20,54,65),(256,155,20,48,57),(272,153,21,54,62),(292,152,24,59,66),(313,150,22,55,64),(345,147,22,55,64),(380,144,20,59,71),(412,141,17,61,74),(435,137,11,61,74),(453,135,4,59,73),(475,133,-2,55,67),(493,131,-7,57,68),(509,128,-11,57,68),(530,126,-14,58,68),(551,124,-15,60,68),(571,124,-12,61,70),(592,122,-9,62,74),(618,120,-9,64,80),(656,116,-8,69,87),(694,112,-5,75,94),(728,108,-1,78,99),(759,105,1,82,103),(781,102,2,85,106),(801,99,4,88,110),(819,96,6,91,112),(834,93,8,93,111)]:
  row=[]
  for j,t in enumerate(circ(24)):
   a=t-pi/2; f=fold(a,z,d)*(.25+.78*bump((z-301)/47)+.81*bump((z-484)/56)+.6*bump((z-787)/44)) if z>=268 else 1.2*sin(3*a+d)
   f*=smooth((838-z)/35)
   H=z+sin(2*a+d+z*.012)*4+sin(3*a+d)*3
   b=smooth((z-784)/50)
   X=x+(r+f)*sin(a);Y=y-(h+f)*cos(a)
   if b:
    X=mix(X,184*sp(sin(t*.5),.97),b)
    Y=mix(Y,8-114*sp(cos(t*.5),.84),b)
    H=mix(H,z-21*bump((min(j,24-j))/3)+12*sin(t/2),b)
    if j==0 or j==24:Y=mix(y,0,b)
    elif j==1 or j==23:Y=mix(Y,(-63 if j==1 else 68),b)
   W=legw(d,z,Y)
   if b:W=blend([('hips',.63*b*bump(X/71)),('leg1'+side(d),1-.63*b*bump(X/71))])
   row.append(pt(X*d,Y,H,W))
  rows.append(row)
 panel('turnup' ,rows[:7],d<0)
 panel('jeans',creased(rows,6,29,d,1.37)[6:],d<0,1.02)
 return rows[-1]
def core():
 global rim,coats
 rim=[];coats={}
 for d in [1,-1]:
  waist=[leg(d)]
  for z,r,y,f,b in [(859,183,10,103,124),(878,180,10,105,126),(903,174,9,104,124),(933,166,7,102,119),(956,155,7,98,109),(979,150,6,98,106),(987,149,7,98,103)]:
   row=[]
   for j in range(25):
    a=j*pi/24
    X=r*sp(sin(a),.97)
    Y=y-(f if j<12 else b)*sp(cos(a),.84)
    Y+=bump(X/18)*bump((z-856)/54)*(5 if j<12 else -14)
    Y+=cos(a)*sin(3*a+d+z*.19)*3*bump((z-868)/49)*sin(a)
    row.append(pt(d*X,Y,z+sin(a)*5,legw(d,z,Y)))
   waist.append(row)
  panel('hips',waist[:-2],d<0)
  belt=[waist[-3]]
  for z,r,y,f,b in [(940,164,7,101,115),(943,170,7,106,119),(948,171,7,106,120),(975,160,7,105,117),(983,159,7,103,114),(986,152,7,99,109)]:
   row=[]
   for j in range(25):
    a=j*pi/24
    X=r*sp(sin(a),.97)
    Y=y-(f if j<12 else b)*sp(cos(a),.84)
    row.append(pt(d*X,Y,z+sin(a)*4,legw(d,z,Y)))
   belt.append(row)
  panel('belt',belt+[waist[-1]],d<0,1.18)
  rows=[waist[-1]]
  # center front through the placket, cap sleeve and yoke to center back
  for i,(z,w,F,B,gap,depth) in enumerate([
   (992,157,103,123,69,6),(997,166,113,134,70,14),(1005,167,113,135,70,15),(1027,164,111,132,66,15),(1034,163,110,131,65,14),(1041,159,108,127,64,14),
   (1062,157,109,125,61,14),(1082,153,108,125,58,14),(1104,149,103,122,54,14),(1131,146,100,117,52,14),(1164,146,103,113,49,14),(1191,149,110,112,46,15),(1216,153,120,112,43,15),(1236,155,130,112,42,14),(1258,159,138,112,40,14),
   (1282,164,143,113,38,14),(1307,171,141,112,36,14),(1331,178,131,109,35,14),(1354,185,116,105,33,14),(1379,189,101,99,32,14),(1400,185,91,90,31,13),(1417,154,82,81,30,11),
   (1432,126,76,78,31,10),(1446,103,71,76,28,8),(1451,80,71,73,26,6),(1457,73,70,70,25,6),(1460,64,61,62,23,0)]):
   row=[]
   for j in range(25):
    if j<=4:X=gap*[0,.47,.86,.98,1][j];a=asin(X/w)
    else:a=asin(gap/w)+(pi-asin(gap/w))*(j-4)/20;X=w*sin(a)
    # side happens near j=12
    u=sin(a)
    Y=-(F if a<pi/2 else B)*sp(cos(a),.86)+4
    Y+=depth*([1,1,1,.88,0][j] if j<5 else 0)
    Y+=15*bump(X/45)*bump((z-1284)/66)*(a<1.4)
    f=fold(a,z,d)*(.73*bump((z-1090)/70)+.6*bump((z-1211)/40)+.32*bump((z-1330)/75))
    if j in [0,24]:f=0
    Y-=f*cos(a);X+=f*sin(a)
    Z=z-3*u*u*smooth((z-1370)/48)*smooth((1460-z)/33)+u*u*6*bump((z-1010)/44)
    wt=torso(Z)
    if Z>1290 and X>51 and z<1451:
     c=.88*smooth((X-51)/110)*smooth((Z-1290)/95)
     wt=blend([('clavicle'+side(d),c),('chest2',1-c)])
    if z<=1034 and j>=4:Z-=4
    if z>1399 and z<1440: X-=9*sin(a)
    row.append(pt(d*X,Y,Z,wt))
   rows.append(row)
  # six by six shoulder socket
  panel('jacket',rows[:16],d<0,1.12,part=0)
  panel('jacket',[r[:10] for r in rows[15:22]],d<0,1.14,part=1)
  panel('jacket',[r[15:] for r in rows[15:22]],d<0,1.08,part=2)
  panel('jacket',rows[21:],d<0,1.1,part=3)
  sleeve(d,rows)
  coats[d]=rows
  rim.append(rows[-1])
def sleeve(d,R):
 s=side(d)
 # shoulder gusset has 24 edges, as does each tailored ring of sleeve
 for i in range(15,22):
  for j in range(9,16):
   p=R[i][j];t=(i-15)/6
   if j in (9,15) or i in (15,21):
    w=blend([('chest2',.54-.39*t),('clavicle'+s,.28+.28*t),('arm1'+s,.18+.11*t)])
    R[i][j]=pt(p[0]+d*(-4+t*2),p[1],p[2]+t**3*(17-1.6*(j-13)**2),w)
 # entries at cropped edges are copies
 for key,A,flip,mat,de,kw in patches[-3:-1]:
  for k,row in enumerate(A):
   if kw['part']==1:row[-1]=R[k+15][9]
   else:row[0]=R[k+15][15]
 cap=R[15][12:9:-1]+[R[i][9] for i in range(15,21)]+R[21][9:15]+[R[i][15] for i in range(21,15,-1)]+R[15][15:11:-1]
 rows=[]
 for z,x,y,rx,ry,slope in [
 (942,361,-62,24,33,.32),(946,359,-62,30,37,.33),(958,355,-58,31,38,.33),(965,352,-55,33,39,.33),
 (964,352,-55,39,45,.35),(970,350,-53,41,46,.35),(993,340,-44,42,47,.36),(999,337,-43,39,45,.36),
 (1010,333,-37,38,46,.35),(1027,325,-32,43,49,.36),(1050,315,-22,43,50,.39),(1072,305,-13,45,52,.39),(1095,295,-5,48,55,.4),(1114,286,4,50,56,.44),(1127,281,8,50,56,.44),(1144,274,13,48,57,.4),(1160,266,17,48,56,.4),(1177,260,21,52,59,.35),(1192,254,20,53,59,.32),(1205,248,17,52,58,.31),(1221,242,15,53,58,.31),(1246,233,11,53,60,.35),(1267,226,8,55,62,.38),(1294,217,4,57,65,.45),(1317,203,2,56,67,.78),(1330,191,0,50,68,1.13),(1331,174,-1,36,66,2.04)]:
  row=[]
  for j,t in enumerate(circ(24)):
   a=t-pi/2
   f=fold(a,z,d)*(.56+.77*bump((z-1160)/61))*smooth((z-998)/52)*smooth((1342-z)/44)
   U=(rx+f)*sin(a);V=-(ry+f)*cos(a)
   Z=z+slope*U+V*(-.26 if z<1100 else -.23*smooth((1170-z)/70)+.1*smooth((z-1190)/80))
   X=x+U;Y=y+V
   w=grad(z,[(916,'hand'+s),(987,'arm2'+s),(1124,'arm2'+s),(1230,'arm1'+s)])
   if z>=1294:
    e=smooth((z-1280)/92)
    w=blend([('arm1'+s,1-e),('clavicle'+s,.62*e),('chest2',.38*e)])
   row.append(pt(d*X,Y,Z,w))
  rows.append(row)
 panel('sleeve',creased(rows,8,24,d,1.3)+[cap],d<0,1.07)
 p=rows[5][15];stud(*p[:3],(d,.8,.3),7,p[3])
 hand(d,rows[0])
def hand(d,wrist):
 s=side(d)
 # palm plus a thumb socket on the radial side
 A=[wrist]
 for i,(z,x,y,rx,ry) in enumerate([(932,363,-65,23,34),(921,365,-68,24,38),(905,366,-70,27,43),(888,368,-72,26,47),(874,370,-74,22,47),(855,371,-75,17,45)]):
  row=[]
  for j,t in enumerate(circ(24)):
   a=t-pi/2
   X=x+rx*.91*sp(sin(a),.68)+.10*ry*cos(a)
   Y=y-ry*sp(cos(a),.79)
   Z=z+4*sin(a)+3*cos(a)
   if i==5:
    # two broad sides split into four knuckle arches
    q=j if 6<=j<=18 else 12-j if j<6 else 36-j
    u=(q-6)/12
    Y=y+90*(u-.5);X=x+.11*(y-Y)+(-1 if j<6 or j>18 else 1)*rx*(0 if j in (6,18) else (.72 if (q-6)%3==0 else .94))
    Z=z+10*u*u+2*cos(u*8*pi)
   row.append(pt(d*X,Y,Z,{'hand'+s:1}))
  A.append(row)
 panel('hand',A[:3],d>0,1.25)
 panel('hand',[r[:3] for r in A[2:5]],d>0,1.25)
 panel('hand',[r[6:] for r in A[2:5]],d>0,1.25)
 panel('hand',A[4:],d>0,1.25)
 # lower edge from inner to outer, then up and back
 loop=A[2][2:6]+[A[2][6],A[3][6]]+A[4][6:2:-1]+[A[4][2],A[3][2],A[2][2]]
 thumb=[loop]
 for i,(x,y,z,r) in enumerate([(342,-110,891,16),(331,-121,877,14),(319,-130,862,12),(315,-133,853,11),(314,-131,845,10),(315,-128,839,8),(316,-126,836,4)]):
  w=grad(i,[(-1,'hand'+s),(1,'thumb1'+s),(3,'thumb2'+s)])
  row=[]
  for t in circ(12):
   u=sin(t-pi/3);v=cos(t-pi/3)
   row.append(pt(d*(x+r*.81*u),y-r*(v*.78+u*.35),z+r*(v*.58-u*.4),w))
  thumb.append(row)
 thumb.append([pt(d*316,-126,835,w)]*13)
 panel('hand',thumb,d>0,1.27)
 for k in range(4):
  # finger webs, shared points down the centre of the palm
  def c(j):
   if j in (0,4):return A[-1][6+3*j]
   a=A[-1][6+3*j];b=A[-1][(6-3*j)%24]
   return pt(d*372,a[1],a[2]+2,a[3])
  def b(j):return A[-1][(6-3*j)%24]
  q=6+k*3
  r=A[-1]
  row=[c(k),r[q+1],r[q+2],c(k+1),r[(5-k*3-2)%24],r[(5-k*3-1)%24],c(k)]
  # include side junctions for a continuous base
  row=[c(k)]+r[q:q+4]+[c(k+1),b(k+1),r[(4-k*3)%24],r[(5-k*3)%24],b(k),c(k)]
  L=[row];name='index' if k==0 else 'fingers'
  for i,(v,dx,R) in enumerate([(.12,3,10.8),(.34,3,10.3),(.49,1,10.4),(.59,-1,9.3),(.78,-6,9),(.91,-12,8.8),(.97,-16,7),(1,-19,3)]):
   z=855+9*(k/3)**2-[79,88,82,67][k]*v
   w=grad(v,[(0,'hand'+s),(.17,name+'1'+s),(.38,name+'1'+s),(.66,name+'2'+s)])
   x=375-k*3+dx;y=-109+22.4*k+(k-1.5)*v*1.65
   L.append([pt(d*(x+R*1.1*sin(t)),y-R*.97*cos(t),z-R*.53*v*v*sin(t),w) for t in circ(10)])
  L.append([pt(x*d-1*d,y,z-1,w)]*11)
  panel('finger',L,d>0,1.3)
H={'head':1}
def face():
 # collar into folded kerchief, then neck
 base=rim[0]+rim[1][-2::-1]
 scarf=[base]
 for i,(z,rad,ext) in enumerate([(1454,69,117),(1459,75,117),(1466,78,106),(1472,76,95),(1474,69,85),(1478,75,81),(1480,79,67),(1489,76,53),(1491,72,45),(1494,75,37),(1500,73,28),(1504,65,19),(1506,55,11),(1509,51,0)]):
  row=[]
  for a in circ(48):
   g=max(0,1-abs(atan2(sin(a+.04),cos(a+.04)))/1.26)**1.38
   f=2.7*sin(5*a-z*.15)+1.6*sin(a*8+i*.8)+sin(a*12+i*.25)
   Z=z-ext*g+4*sin(a*3+i*.38)
   X=(rad+f+ext*.21*g)*sin(a)
   Y=-(rad+f+6+ext*.37*g**.59)*cos(a)-6
   w=grad(Z,[(1400,'chest2'),(1495,'neck')])
   row.append(pt(X,Y,Z,w))
  scarf.append(row)
 panel('silk',scarf,False,1.03)
 neck=[scarf[-1]]
 for z,rx,cy,ry in [(1520,49,1,51),(1540,48,1,52),(1555,49,-2,55),(1561,51,-8,58)]:
  neck.append([pt(rx*sin(a),cy-ry*cos(a)+2*cos(4*a),z+min(0,-14*cos(a)),grad(z,[(1507,'neck'),(1555,'head')])) for a in circ(48)])
 panel('skin',neck,False,.85)
 F=[neck[-1]]
 # profile rows resolve chin pad, oral fissure, philtrum, alar crease, zygoma, temples and hairline
 for z,r,front,sideY,back,nose in [
 (1546,54,83,-8,70,0),(1549,56,91,-8,73,0),(1554,58,96,-9,77,0),(1561,61,98,-10,80,0),(1567,63,97,-11,83,0),(1572,64,95,-12,86,0),(1575,65,96,-12,87,0),(1579,65,100,-13,88,0),(1582,66,101,-14,89,0),(1585,66,98,-14,90,0),(1587,66.4,101,-14,90,0),(1590,67,101,-14,90,0),(1593,67,99,-14,90,0),(1596,68,97,-15,91,2),(1600,68,96,-15,91,6),(1603,69,96,-15,91,15),(1606,70,95,-15,92,22),(1610,71,94,-15,92,25),(1615,72,93,-15,92,24),(1621,73,92,-15,92,21),(1628,74,91,-15,92,17),(1636,74,91,-15,92,14),(1646,73,91,-15,92,11),(1656,73,94,-15,92,9),(1665,74,98,-15,92,5),(1677,76,100,-14,92,2),(1692,78,102,-14,91,0),(1702,79,101,-14,90,0)]:
  row=[]
  for j,a in enumerate(circ(48)):
   k=min(j,48-j)
   if k<=13:
    X=r*[0,.052,.10,.146,.197,.255,.334,.432,.546,.656,.766,.870,.947,1][k]
    h=smooth((z-1545)/25)
    w=(1-(X/r)**(2+.35*h))**.56
    Y=sideY+(-front-sideY)*w
    # jaw, muzzle, cheek, philtrum
    Y+=bump((z-1588)/15)*(4*bump((X-27)/10)+2*bump((X-44)/11))
    Y-=bump((z-1623)/18)*(9*bump((X-42)/19))
    Y+=bump((z-1642)/10)*5*bump((X-34)/17)
    Y-=nose*bump(X/(10.3+1.7*bump((z-1611)/7)))
    Y-=bump((z-1606)/5.3)*(9*bump((X-13)/4.5)-4*bump((X-8)/2))
    Y-=1.75*bump((z-1596)/6)*bump((X-5)/2.8)
    if z<1600:Y+=(front-97)*w*smooth((X-9)/18)*bump((z-1585)/15)
    Z=z+(13*bump((z-1546)/26)+4*bump((z-1550)/52))*(X/r)**2-2.7*bump((X-25)/10)*bump((z-1586)/7)
   else:
    t=(k-13)*pi/22
    X=r*cos(t);Y=sideY+(back-sideY)*sin(t);Z=z+17*bump((z-1546)/29)
   # equalise rear ring heights where numerous front lip loops converge
   Z=mix(Z,1566+(len(F)-1)*4.23,smooth((k-11)/6))
   row.append(pt(X*(1 if j<24 else -1),Y,Z,H))
  F.append(row)
 panel('face',F,False,1.47)
 helmet(F[-1])
 glasses()
 locks()
 # tied scarf
 for d in (-1,1):
  tube('silk',[pt(d*x,y,z,grad(z,[(1410,'chest2'),(1490,'neck')])) for x,y,z in [(0,68,1487),(7,78,1480),(14,88,1468),(24,97,1446),(32,106,1421),(37,119,1407+10*d)]],[(14,9),(18,12),(14,8),(17,6),(11,5),(3.5,3.5)],9,1,axis=[1,0,0])
def helmet(base):
 A=[base]
 def bound(a):
  return 1616+73*smooth((cos(a)-.16)/.62)+20*max(0,cos(a))**2
 # scalloped leather padding covers ears
 for j,(rx,ry,off) in enumerate([(84,105,-2),(91,111,-6),(96,114,-5),(97,116,-2),(100,121,1),(103,123,3),(104,124,8),(102,123,12)]):
  row=[]
  for a in circ(48):
   Z=bound(a)+off-20*max(0,cos(a))**3
   row.append(pt(rx*sin(a),-9-ry*cos(a),Z,H))
  A.append(row)
 panel('rim',A,False,1)
 # fitted rubber bead under the shell edge
 bead=[]
 for i,p in enumerate(A[5]):
  a=tau*i/48
  bead.append(pt(p[0]+1.6*sin(a),p[1]-1.6*cos(a),p[2]+1,H))
 tube('gasket',bead,3.4,7,1.08,cap=False)
 D=[A[-1]]
 for j in range(1,17):
  v=j/17
  row=[]
  for i,a in enumerate(circ(48)):
   Z=A[-1][i][2]
   t=acos((Z-1671)/130)
   m=sin(t*(1-v))*(1+(1/sin(t)-1)*(1-v)**10)
   z=1671+130*cos(t*(1-v))
   row.append(pt(102*m*sin(a),-9-123*m*cos(a),z,H))
  D.append(row)
 D.append([pt(0,-9,1801,H)]*49)
 panel('enamel',D,False,1.18)
 for d in (1,-1):
  for j in [7,10,19]:
   a=j*tau/48
   p=D[1][j]
   stud(d*p[0],p[1],p[2],(d*sin(a),-cos(a),.1),6,H,'chrome',12)
  # ear pads follow leather sides down to the jaw
  path=[(1559,80,-5,11,15),(1563,80,-7,15,23),(1574,81,-8,16,30),(1594,82,-8,17,37),(1613,82,-9,17,43),(1633,81,-10,16,45),(1653,80,-11,14,41)]
  E=[]
  for z,x,y,r,b in path:
   E.append([pt(d*(x+r*sp(sin(a),.71)),y-b*sp(cos(a),.8),z+4*sin(2*a),H) for a in circ(16)])
  E.insert(0,[pt(d*80,-6,1557,H)]*17)
  panel('flap',E,d<0,1.13)
  stud(d*97,-16,1577,(d,-.12,-.13),7,H,'brass',12)
def glasses():
 # bevelled acetate frames, rolled lens and temples
 for d in [-1,1]:
  A=[]
  def lens(x,z,off):
   return pt(d*x,-119+.0049*x*x-off,z,H)
  for m,off in [(1,-6),(1.037,-2),(1.02,1),(.95,3),(.875,3),(.858,1),(.74,1.8),(.48,3),(.24,3.4),(0,3.5)]:
   row=[]
   for a in circ(28):
    x=40+31*m*sp(sin(a),.76)*(1-.126*cos(a))
    z=1640-22*m*sp(cos(a),.75)+.065*(x-40)
    row.append(lens(x,z,off))
   A.append(row)
  panel('frames',A[:6],d<0,1.6)
  panel('glass',A[5:],d<0,1.35)
  tube('temple',[lens(68,1654,0),pt(d*76,-87,1658,H),pt(d*78,-67,1658,H),pt(d*80,-38,1656,H)],[(5,7),(5,7),(4,6),(4,5)],8,1.2,axis=[1.,0.,0.])
  p=lens(70,1654,4)
  stud(*p[:3],(.35*d,-1,.05),3.7,H,'chrome',8)
 tube('frames',[pt(x,y,z,H) for x,y,z in [(-14,-117,1654),(-9,-119,1653),(0,-120,1652),(9,-119,1653),(14,-117,1654)]],[(5,7),(5,5),(5,4),(5,5),(5,7)],10,1.3,axis=[0,1.,0])
def locks():
 for d in [-1,1]:
  for i in range(10):
   a=1.33+i*.19
   z=1560-28*sin(a-1)-12*sin(i*4+d)
   P=[]
   for j in range(6):
    t=j/5;b=a+(.15*sin(i+d)*t+.07*sin(t*6+i))+.06*t
    r=1-.11*sin(t*3.6)+.075*t**4
    P.append(pt(d*78*r*sin(b),-7-95*r*cos(b),mix(1640,z,t),H))
   tube('hair',P,[(13,12),(16,13),(18,13),(15,10),(10,7),(3.2,3.2)],7,1,axis=[cos(a)*d,sin(a),0])
  for j in range(3):
   tube('hair',[pt(d*x,y,z,H) for x,y,z in [(51+j*6,-78+j*7,1684),(61+j*5,-71+j*6,1650),(67+j*4,-61+j*6,1622),(66+j*4,-59+j*6,1595),(62+j*6,-53+j*7,1571-10*j)]],[(8,11),(8,12),(8,10),(7,7),(3,3)],8,1.3)

 # swept fringe under the brow of the helmet
 for j in range(5):
  path=[]
  for i in range(6):
   t=i/5
   x=-3-10*j-28*t+8*sin(t*3)
   y=-106+.0067*x*x
   z=1708-39*t-5*sin(pi*t)-6*sin(j)
   path.append(pt(x,y,z,H))
  tube('hair',path,[(12,6),(11,6),(9,6),(9,5),(6,4),(3,3)],8,1.4,axis=[1,0,0])
 # Locks sweep backward behind the ear pads
 for d in [-1,1]:
  for i in range(9):
   a=1.52+i*.18
   path=[]
   for j in range(6):
    f=j/5
    s=a+.27*f+.14*sin(f*4+i)+.16*sin(i)*f*f
    r=1+(.085+.05*sin(i))*f**3
    z=1609-f*(64+9*sin(i*2.67+d)+5*d)
    path.append(pt(d*78*r*sin(s),-3-91*r*cos(s),z,H))
   tube('wisp',path,[(8,6),(10,7),(10,6),(8,5),(6,4),(3,3)],7,1.05,axis=[d*cos(a),sin(a),0])
def frame(key,center,rx,rz,thick,tubeR,exponent=.36,shear=0):
 x,y,z=center
 path=[pt(x+rx*sp(sin(a),exponent),y+shear*rx*sp(sin(a),exponent),z-rz*sp(cos(a),exponent),torso(z)) for a in circ(24)]
 tube(key,path,( [ (thick,tubeR) ] *25),8,1.4,[0.,1,0],False)
def pouchweight(z):
 v=.20*max(0,min(1,(969-z)/115))
 return blend([('hips',1-v),('leg1.R',v)])
def accessories():
 frame('brass',(0,-105,964),29,21,4,4)
 tube('chrome',[pt(x,-111,964) for x in (-31,-25,-11,-7)],3.2)
 for d in [1,-1]:
  R=coats[d]
  # double leather zipper tape with box and stops
  path=[pt(p[0],p[1]-4,p[2],p[3]) for p in (r[4] for r in R[2:-4])]
  tube('zip',path,3.8,7,1.28)
  p=path[0];tube('chrome',[pt(p[0]+d*x,p[1]-5,p[2]+z,p[3]) for x,z in [(0,-9),(0,-5),(1,5),(1,14),(1,19)]],[4,6,6,6,4],8)
  # pocket opening follows the drape
  def breast(x,z,off):
   j=(z-1307)/24
   p=np.array([loc(k) for k in R[17][4:10]])
   q=np.array([loc(k) for k in R[18][4:10]])
   Y=mix(np.interp(x,d*p[:,0],p[:,1]),np.interp(x,d*q[:,0],q[:,1]),j)
   return pt(d*x,Y-off,z)
  lines=[]
  for dz,offset in [(-13,0),(-10,4),(-6,5),(-3,3),(2,3),(4,6),(10,5),(13,0)]:
   line=[]
   for x in (59,62,72,86,101,115,126,133,136):
    line.append(breast(x,1313+(x-62)*.105+dz,offset))
   lines.append(line)
  panel('pocket',lines,d<0,1.3)
  p=breast(69,1311,10)
  stud(*p[:3],(d*.24,-1,0),6,p[3],'chrome')
  frame('brass',(d*69,p[1]-4,1302),4,10,3,3,.7,d*.28)
  # belt loops and thigh utility pocket
  for a in (.5,1.32,2.62):
   path=[]
   for z,r,f in [(931,164,103),(939,171,110),(947,178,115),(981,167,112),(989,156,103)]:
    path.append(pt(d*r*sp(sin(a),.97),7-(f if a<pi/2 else f+13)*sp(cos(a),.84),z+3))
   tube('loop',path,[(10,4)]*len(path),8,1,[cos(a)*d,sin(a),0])
  # raised seams on lower edge of the jacket
  braid=[]
  for p in R[5][4:]:
   x,y,z,w=p
   braid.append(pt(1.018*x,1.018*y,z,w))
  tube('welt',braid,3,6,1,cap=False)
  # punched back waist adjusters
  stud(124*d,84,1010,(d*.7,1,.1),9,torso(1010))
 # belt-mounted keepers, fold the leather over the belt
 for a in (2.34,2.81):
  path=[]
  for z,r,b in [(978,152,105),(984,159,115),(976,164,123),(950,170,127),(939,176,135),(923,180,140)]:
   path.append(pt(-r*sin(a),7-b*cos(a),z,legw(-1,z,110)))
  tube('bag',path,[(12,5)]*len(path),8,1,axis=[-cos(a),sin(a),0])
 # utility pouch, mold to rear-right hip
 for key,rings in [('bag',[(848,47,13),(853,59,23),(863,64,31),(914,65,33),(937,65,30),(948,61,25),(952,52,20)]),('lid',[(885,37,7),(892,53,9),(902,63,10),(925,65,10),(946,63,10),(956,58,9),(960,54,5)])]:
  A=[]
  for z,w,h in rings:
   row=[]
   for a in circ(20):
    x=w*.94*sp(sin(a),.51);y=-h*sp(cos(a),.53)+(28 if key=='lid' else 0)
    row.append(pt(-87+.89*x-.46*y,125+.46*x+.89*y-12*(x/w)**2,z-5*(x/w),pouchweight(z)))
   A.append(row)
  A=[[pt(-87-(13 if key=='lid' else 0),125+(25 if key=='lid' else 0),z,pouchweight(z))]*21 for z in [rings[0][0]]]+A+[[pt(-87-(13 if key=='lid' else 0),125+(25 if key=='lid' else 0),rings[-1][0],pouchweight(rings[-1][0]))]*21]
  panel(key,A,False,1.22)
 stud(-104,158,902,(-.46,.89,0),8,pouchweight(902))
