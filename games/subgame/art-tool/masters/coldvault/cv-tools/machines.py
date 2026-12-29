import form as F
from form import *
Y='ochre';D='oxide';S='steel';B='brass';R='rubber';K='pit';C='chrome';P='scarlet';G='grip';W='wire';I='cream'
def bind(n='gun'):F.joint=n
def clock(x,y,z,r):
 # spring pressure indicator aimed at operator, turned brass bezel
 a=r/20
 turn('manometer',1,(x,y,z),[(0,16*a,D),(-2.5,17*a,S),(-3.5,18*a,B),(-3.5,20*a,B),(-1,21*a,D),(3,21*a,D),(6,20*a,D),(10,19*a)],32,2,('face',''),trim=[2,5],wt=1.45)
def grip(x,z,y,n):
 p=[(y-9,12,D),(y-6,18,Y),(y-4,21,Y),(y,21,S),(y+2,20,D),(y+4,19,G),(y+n-4,19,G),(y+n-2,20,S),(y+n,20,Y),(y+n+2,21,Y),(y+n+6,21,D),(y+n+9,12)]
 turn('foregrip',1,(x,0,z),p,20,2,caps=(D,D),trim=[1,4,7,9])
def hose(name,pts,r,ma=W,n=10):
 tube(name,pts,r,ma,n,2,trim=list(range(2,len(pts)-2,2)))
def drill():
 F.tool='drill'
 # Full length single casting, including rear fan cowling and concentric gearbox land
 panel('stator',1,(0,0,14),[
 (78,50,33,22,D),(80,57,40,26,D),(86,62,45,29,D),(96,66,49,33,D),
 (113,68,51,35,D),(126,68,51,35,C),(128,67,50,34,K),(131,67,50,34,Y),
 (134,69,52,34,Y),(150,69,52,34,Y),(154,67,50,33,D),(157,67,50,33,Y),
 (161,68,51,34,Y),(203,69,52,33,Y),(217,69,52,32,Y),(223,72,55,31,Y),
 (230,73,56,30,Y),(302,73,56,30,Y),(313,71,54,30,Y),(316,69,52,30,K),
 (319,69,52,30,Y),(321,70,53,31,Y),(329,68,51,34,Y),(348,54,45,37,Y),
 (354,47,42,39,D),(357,45,41,39)],5,caps=(D,Y),trim=[1,4,6,9,10,12,13,16,18,21,24])
 # rear handle, guard and trigger
 pts=[(0,84,-39),(0,65,-46),(0,38,-50),(0,21,-49),(0,10,-45),(0,2,-36),(0,-2,-23),(0,-3,-15),(0,-3,-11),(0,4,38),(0,6,49),(0,7,55),(0,11,65),(0,19,71),(0,30,74),(0,44,74),(0,66,69),(0,87,62)]
 tube('bow',pts,[16,14,13,14,14,15,16,18,18,18,18,16,16,15,14,14,15,16],[D,D,D,D,D,D,R,S,G,G,R,D,D,D,D,D,D],16,2,up=(1,0,0),trim=[2,4,7,10,13,15])
 bind('trigger')
 relief('paddle',0,(0,0,0),[(12,58),(36,58),(36,49),(28,39),(27,28),(31,21),(28,17),(14,18)],11,2,P,k=2,lod=2)
 bind()
 # grip retainers
 for z in [-46,70]:
  for s in [-1,1]:screw(0,(s*14,46,z),s,5,S,10)
 # rear instrument pod and oil lamp
 clock(-17,72,18,17)
 for z in [0,13,26,39]:
  pad('fan fin',(20,76,z),(29,9,7),3,D,1,1.2,2,('burnish',''),trim=[2])
 for x in [-33,33]:
  for z in [-26,54]:screw(1,(x,79.9,z),-1,5)
 for x,ma in [(-16,P),(14,'jewel')]:
  turn('pilot',2,(x,107,0),[(78,10,D),(83,10,S),(86,8,B),(86,6,ma),(90,6,ma),(92,4)],16,2,('',ma),trim=[1,4])
 # deeply stepped side cooling louvres
 for s in [-1,1]:
  for j in range(6):
   z=-18+j*13
   # inset shadow mouth in a rounded pressed lip
   p=[(54,37,5.7,5,Y),(58.5,36,5,4.9,Y),(61,34,4,3,D),(60,32,3,2.8,K),(57.9,31,2.5,2)]
   if s<0:p=[(-v,a,b,r,p[max(0,i-1)][4]) for i,(v,a,b,r,*_) in reversed(list(enumerate(p)))]
   panel('louvre',0,(0,265,z),p,2,lod=[0,2,3,5,6,8,9,11],caps=('',K) if s==1 else (K,''),trim=[1,3])
  for z in [-20,47]:
   for yy,xx in [(222,55.4),(308,55.4),(143,52)]:screw(0,(s*xx,yy,z),s,5.2)
 # fluted chuck, split nose and twisted twin cutting lips
 bind('slide')
 turn('chuck',1,(0,0,14),[(356,36,D),(359,39,S),(366,39,S),(368,35,D),(373,35,B),(375,35,D),(378,32,'knurl'),(395,32,'knurl'),(397,32,C),(400,31,D),(402,27,D),(402,22,S),(415,21,S),(419,18,D),(419,13,K),(417,11)],32,2,trim=[1,4,6,8,10,14])
 n=24;shape=A([1,1,1,1,.94,.7,.54,.5,.55,.67,.86,1]*2)
 bit=[]
 for j,y in enumerate(np.r_[416,422,np.linspace(426,498,27),501,505]):
  t=(y-426)*.084
  xy=circle(n)@A([[cos(t),sin(t)],[-sin(t),cos(t)]])
  xy*=((11.5 if y<500 else (9 if y<503 else 2))*(shape if j>1 else 1.))[:,None] if j>1 else 11.5
  bit.append(xyz(1,*xy.T,np.full(n,y))+(0,0,14))
 Part('auger',bit,['steel']*2+['burnish']*26+[C,C],('',S),2,trim=list(range(3,28,2)))
 bind()
 # tapered brass gland on auxiliary power feed
 turn('connector',0,(0,299,-69),[(48,8,B),(51,9,B),(57,9,D),(60,6)],8,2,('',D),trim=[2])
 # pivoting work lamp and conduit
 turn('pedestal',2,(-19,318,0),[(77,16,D),(89,16,B),(91,12,S),(103,11)],16,2)
 turn('light',1,(-19,0,114),[(286,10,D),(288,16,Y),(294,22,Y),(303,25,Y),(330,27,K),(332,28,S),(338,28,S),(341,26,D),(341,23,B),(338,21)],28,2,(D,'lens'),trim=[1,3,5,7])
 for i in [-1,1]:screw(0,(-19+i*26,315,114),i,6)
 hose('power cord',[(-19,288,115),(-19,278,115),(-18,269,114),(-17,263,111),(-15,258,104),(-12,256,96),(-11,255,86)],5)
 turn('gland',2,(-11,255,0),[(86,10,D),(91,10,B),(95,7,R),(98,6)],10,2,('',R))
 # exposed drum and helical cable
 x=-101;z=8
 turn('spool',1,(x,0,z),[(111,10,B),(114,15,B),(119,15,S),(119,45,S),(121,48,S),(126,48,D),(128,45,D),(128,34,D),(195,34,D),(195,45,S),(197,48,S),(202,48,S),(204,46,S),(204,14,B),(210,13)],32,2,(B,B),trim=[1,4,6,9,12])

 coil=[]
 for j in range(145):
  t=j*2*pi/24
  coil.append((x+39.5*sin(t),133+57*j/144,z+39.5*cos(t)))
 tube('winding',coil,4.65,W,8,2,(R,R),up=(0,0,1),trim=list(range(1,144,2)),wt=.72)
 hose('lead',[(-101,133,47),(-110,125,47),(-111,112,48),(-101,100,52),(-77,94,55),(-55,94,59),(-37,99,66),(-28,111,71),(-27,134,70)],4.6)
 # reel brake on rear face + cross braces
 relief('brake',1,(0,109,0),[(18,-109),(18,-94),(-35,-79),(-56,-51),(-70,-59),(-46,-92)],3.5,1.3,S,k=2,lod=2)
 pad('bracket',(-54,163,-61),(35,110,15),6,D,bevel=2,trim=[1,2])
 grip(-115,53,228,118)
 for a in [221,352]:
  tube('lug',[(-115,a+(3 if a==221 else -3),53),(-114,a,43),(-105,a,32),(-85,a,27),(-60,a,26),(-37,a,25)],[12,13,13,12,12,12],Y,14,2,trim=[1])
  screw(0,(-126,a,35),-1,6)
 # second spool strap and knurled tensioner
 relief('brake',1,(0,211,0),[(18,-109),(18,-94),(-35,-79),(-56,-51),(-70,-59),(-46,-92)],3.5,1.3,S,k=2,lod=2)
 for i in [1,-1]:
  screw(1,(-101,211+i*3.5 if i>0 else 105.5,8),i,7.5,B)
  for zz in [-64]:screw(0,(i*47,400,zz),i,5.8)
 # cooling ribs on gearbox, terminal box and safety switch
 for side in [-1,1]:
  for j in range(3):
   pad('gear rib',(side*48,337,2+j*12),(10,26,6),2.7,Y,0,1,1,('',Y) if side>0 else (Y,''),trim=[1])
 pad('switch base',(0,178,83),(65,38,12),7,D,2,2,2,('',D),trim=[1])
 pad('toggle',(6,178,91),(28,23,9),4,P,2,2,2,('',P),trim=[1])
 for i in [-1,1]:screw(2,(i*26,178,89),1,4)
 # longitudinal carriage & striker, moving shoe
 panel('keel',1,(0,0,-90),[(123,16,36,6,D),(126,19,39,8,D),(145,19,39,8,'stripe'),(187,19,39,8,D),(442,19,39,8,S),(447,17,37,6)],2,caps=(D,D),trim=[1])
 for s in [-1,1]:
  turn('way',1,(s*42,0,-90),[(137,6,B),(143,9,S),(421,9,D),(428,8)],12,2,(B,''),trim=[2])
  for a in (165,292):
   pad('shoe',(s*34,a,-66),(30,30,46),5,Y,0,2,2,trim=[1,2]);screw(0,(s*49,a,-68),s,6)
  relief('anvil',0,(s*35,0,0),[(369,-103),(372,-60),(424,-43),(449,-18),(478,-21),(491,-37),(491,-105)],12,3,Y,k=2,lod=2)
  screw(0,(s*47,462,-43),s,11)
 bind('lever')
 panel('magnet',1,(0,0,-64),[(487,33,50,6,D),(493,40,56,8,D),(500,40,56,8,S),(505,37,54,6)],3,caps=(D,'burnish'),trim=[1])
 bind()
 turn('feed',1,(0,0,-90),[(87,11,S),(91,14,'knurl'),(110,14,B),(113,11,S),(113,7,S),(125,7)],18,2,(B,''),trim=[3])
 screw(1,(0,87,-90),-1,7)
 hose('feed loop',[(20,182,-49),(26,182,-64),(36,184,-76),(51,197,-80),(61,217,-76),(67,236,-66),(68,251,-61),(68,270,-59),(64,288,-61),(58,297,-65),(47,299,-69)],5)
def cutter():
 F.tool='cutter'
 # ram, valve block and threaded ends
 panel('valve',1,(0,0,47),[(-26,26,26,21,D),(-23,31,31,26,Y),(-14,35,34,27,Y),(5,39,36,26,Y),(45,40,37,24,Y),(49,42,39,25,Y),(60,42,39,26,K),(62,39,36,30,S),(67,39,38,35)],4,caps=(Y,''),trim=[1,3])
 clock(0,-29,47,22)
 turn('ram',1,(0,0,47),[(65,37,D),(68,40,S),(72,41,S),(74,41,K),(77,38,D),(82,37,'burnish'),(84,37,S),(140,37,S),(143,37,D),(146,37,D),(148,42,S),(153,42,D),(155,40,Y),(159,43,Y),(182,43,Y),(187,39,D),(189,31,C),(216,31,D),(221,28)],28,2,('',D),trim=[2,4,6,9,11,13,17])
 # backstrap with flared palm heel, lever and crescent guard
 panel('pistol',2,(0,0,0),[(-68,15,18,10,D),(-66,22,23,14,B),(-62,23,24,15,Y),(-54,22,23,14,D),(-52,18,21,14,G),(-43,17,20,14,G),(-19,17,19,13,G),(0,18,19,14,D),(6,19,21,13,Y),(11,24,23,13,Y),(19,24.5,23,12)],3,caps=(D,''),trim=[1,5,7])
 # slope towards the heel
 l=parts[-1];l.grid[:,:,1]+=l.grid[:,:,2]*.16
 bind('trigger')
 relief('squeeze',0,(0,0,0),[(15,24),(39,23),(43,9),(34,1),(30,-15),(33,-25),(28,-29),(19,-23)],10,2,P,k=2,lod=2)
 bind()
 hose('guard',[(17,35,14),(16,53,6),(14,61,-4),(13,63,-18),(11,61,-32),(9,56,-45),(6,45,-53),(4,27,-57),(3,9,-57)],6,D,12)
 for s in [-1,1]:
  screw(0,(s*36.6,20,46),s,10,B)

  if s>0:screw(0,(s*40,53,47),s,6)
  screw(0,(s*23,-7,-59),s,5)
 turn('stop',2,(0,20,0),[(86,13,D),(91,14,S),(93,12,B),(96,10,P),(101,12,P),(105,10)],18,2,('',P),trim=[2,4])
 # forward wraparound rail and side handle
 grip(-83,68,77,109)
 tube('roll cage',[(-83,81,67),(-83,68,67),(-81,57,64),(-73,50,57),(-54,49,50),(-36,49,49)],12,D,14,2,trim=[2])
 tube('roll cage',[(-83,182,68),(-83,192,68),(-83,201,64),(-83,206,55),(-83,206,22),(-78,203,6),(-65,195,-3),(-45,181,-6),(-23,172,-6),(26,172,-6),(42,172,-2),(51,172,10),(51,172,45),(48,172,56),(39,172,61)],11,D,14,2,trim=[2,6,8,10,13])
 pad('saddle',(0,172,4),(57,25,19),6,Y,2,2,2,trim=[2])
 # forged cheeks form a single sculpted fork on each side
 for s in [-1,1]:
  profile=[(163,-27),(193,-31),(221,-39),(248,-56),(278,-66),(297,-64),(311,-52),(313,-37),(304,-22),(288,-13),(284,0),(288,13),(304,22),(313,37),(311,52),(297,64),(278,66),(248,56),(221,39),(193,31),(163,27),(161,19),(168,14),(221,16),(244,13),(252,0),(244,-13),(221,-16),(168,-14),(161,-19)]
  relief('fork',0,(s*25,0,47),profile,9,2.7,Y,k=2,lod=2)
  for z in [-1,1]:
   # trunnion
   cen=(0,285,47+z*38)
   p=[(34,23,D),(37,24,D),(39,22,B),(39,19,B),(42,18,S),(43,15)]
   if s<0:p=[(-v,a,p[max(0,i-1)][2]) for i,(v,a,*_) in reversed(list(enumerate(p)))]
   turn('bearing',0,cen,p,20,2,('',D) if s>0 else (D,''),trim=[1,4])
   screw(0,(s*43,285,47+z*38),s,11,S)
   # hoses entering forging
   hose('bypass',[(s*30,183,47+z*8),(s*36,199,47+z*8),(s*36,221,47+z*8),(s*31,231,47+z*7),(s*24,234,47+z*5),(s*16,234,47+z*5)],4.8)
   turn('ferrule',1,(s*35,0,47+z*8),[(181,7,B),(184,8,B),(195,8,S),(198,6)],8,1,('',B),trim=[1])
  screw(0,(s*34,266,47),s,6)
  for h in [-1,1]:
   relief('gusset',0,(s*34,0,47),[(207,24*h),(247,26*h),(268,53*h),(245,44*h)],2.8,1.4,Y,caps=('',Y) if s>0 else (Y,''),k=2,lod=2)
 # opposed cutting plates with compound hollow grind
 for sign,bone in [(1,'part1'),(-1,'part2')]:
  bind(bone)
  # forged spine fades to an asymmetric relief cut, then into the polished cutting edge
  sections=[(248,12,19,8),(252,7,29,12),(260,6,41,14),(273,9,53,14),(286,12,60,14),(298,9,63,14),(307,6,65,14),(315,5,67,14),(322,6,68,14),(328,9,69,14),(336,16,69.5,13.8),(345,20,69,13.5),(355,24,68,13),(366,26,66,12.7),(378,26.5,62,12),(388,25.5,57,11.5),(397,24,50,10.6),(404,21,43,9),(410,18,35,8),(415,14,26,6),(418,12,18,4),(419,11,14,2.5)]
  g=[]
  for yy,a,b,t in sections:
   edge=min(1.,max(0.,(yy-306)/17))
   h=(b-a)
   d=min(h*.28,2.5)
   land=min(h*.44,2.8+edge*8)
   w=t*(1-edge)+1.6*edge
   cross=[(b,t-d),(b-d,t),(a+land,t),(a+land*.72,t*.96),(a+d*.35,w),(a,-w),(a+land*.7,-t*.96),(a+land,-t),(b-d,-t),(b,-t+d)]
   g.append([(x*sign,yy,47+z*sign) for z,x in cross])
  Part('shear',g,'blade',('blade','blade'),1,trim=[1,3,5,9,11,13,15,17,19])
 bind()
 turn('crosshead',1,(0,0,47),[(218,18,S),(223,20,C),(239,20,S),(247,18)],16,2,('',D),trim=[1])
 pad('clevis',(0,251,47),(31,32,29),6,D,0,2,2,trim=[2])
 for z in [-38,38]:
  turn('axle',0,(0,285,47+z),[(-19,13,S),(19,13)],16,2)
def build():
 parts.clear();drill();cutter()
 # Preserve the blade, actuator, grips, curved profiles and cable silhouette at distance
 for p in parts:
  if p.tool=='cutter':
   if p.name not in ['socket','bearing','manometer','fork']:p.lod=1
   if p.name in ['bearing','manometer','valve','stop','ram','guard','fork','pistol','shear']:p.trim=[]
   if p.name=='fork':p.lod=1
   if p.name=='bearing':p.lod=[a for a in range(20) if a%5!=2]
  else:
   if p.name in ['stator','light','bow','spool','grip','anvil','way','lead','magnet','paddle']:p.trim=[]
   if p.name in ["winding","foregrip"]:p.lod=1
   if p.name=="winding":p.lod=[0,1,3,4,5,7]
   if p.name=="fan fin":p.lod=[0,2,3,5,6,8,9,11]

