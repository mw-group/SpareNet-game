mat=1
# contiguous face from cheek to forehead. Parametrise in the portrait plane
def browZ(x):return 1733+7*sin(x*.046)-14*(abs(x)/75)**4
def cheekZ(x):return 1629-26*(abs(x)/75)**.84
def skull(x,z):
 d=abs(x)
 q=(z-1650)
 y=-110+14*(d/63)**2+34*(d/76)**7+10*((z-1680)/68)**2
 y-=G(x,11)*(13*G(q+24,21)+9*G(q+10,20)+5*G(q,29))
 y-=G(d-45,24)*G(q+20,18)*7
 y+=G(d-58,13)*G(q-6,19)*4
 e=d-33;lid=q-1-e*.068
 y+=G(e,19)*G(lid,12)*8.2
 y-=G(e,12)*G(lid,7)*9.4
 y+=G(e,15)*G(lid-4+e*e*.023,1.65)*3.2
 y-=G(e,13)*G(lid+5-e*e*.018,1.85)*2
 y-=G(e,22)*G(q-12-.2*e,8)*9
 y-=G(x,20)*G(q-12,12)*5
 y+=1.5*G(d-5,1.7)*G(q-21,14)
 y+=1.2*G(q-42+3*cos(x*.043),1.5)*G(x,35)
 return y
face=[]
for j in range(33):
 row=[]
 for i in range(57):
  x=(i-28)*76/28
  z=mix(cheekZ(x)-7,browZ(x),j/32)
  row.append((x,skull(x,z),z))
 face.append(row)
grid('face',face,'head',size=(193,148))
# occiput, cap with a wavy crest
back=[]
for j in range(0,33,1):
 row=[]
 for i in range(25):
  t=i/24;a=t*pi
  p=face[j][56 if i<12 else 0]
  r=sin(pi*j/32)
  dj=sin(a*13+.29*j)*2+sin(a*6-.2*j)*2
  y0=90+16*r-23*(j/32)**4
  row.append((cos(a)*(76+(5+r*9+dj)*S(0,.38,sin(a))),mix(p[1],y0,sin(a)),p[2]-S(0,.69,sin(a))*(42-25*j/32)+dj*sin(a)))
 back.append(row)
grid('hair',back,'head',size=(426,167))
cap=[face[-1][:-1]+back[-1][:-1]]
for j in range(1,7):
 t=j*pi/12
 row=[]
 for i,(x,y,z) in enumerate(cap[0]):
  row.append((x*cos(t)-10*sin(t),y*cos(t),mix(z,1768,sin(t))+sin(t)*cos(t)*3*sin(i*.3)))
 cap.append(row)
grid('hair',cap,'head',False,True,(490,83))
for s in [-1,1]:
 # detailed auricle
 rows=[]
 for i,(r,h) in enumerate([(1,-2),(.99,3),(.89,7),(.77,6),(.69,0),(.56,2),(.45,4),(.32,0),(.18,-3),(0,-4)]):
  row=[]
  for k in range(20):
   a=k*tau/20;u=r*16*sin(a)*(1-.18*cos(a));v=-r*31*cos(a)
   row.append((s*(89+.64*u+h+.19*v),-18+.82*u+.24*v-h*.77,1631+v))
  rows.append(row)
 grid('ear',rows,'head',s<0,True,(132,40))
count('face')
# kerchief with curved jacquard border, complex bias folds and a descending point
rows=[]
for j in range(29):
 row=[]
 for i in range(56):
  a=(i-28)*tau/56;sn=sin(a);cs=cos(a);q=abs(a)
  t=j/28
  h=1592+37*exp(-(q/1.03)**1.35)-18*G(q-pi,.85)
  low=1487+36*G(q-pi,.9)-135*exp(-(q/.54)**1.24)
  z=mix(low,h,t)
  z+=sin(pi*t)*(7*sin(4*a+3*t)+4*cos(8*a-6*t))
  foldZ=z+28*cos(a)+sin(5*a+t*6)*7+11*sin(3*a+5*t)
  d=(4.1*sin(foldZ*.124)+1.5*sin(foldZ*.24)+3.8*sin(a*7+7*t)+3*sin(a*13-9*t))*sin(pi*t)**.65
  d+=3*cos(a*5+.2*z)
  if j==0 or j==28:d-=4
  r=80+3*sin(pi*t)+7*G(q-2,.62)+7*S(1540,1480,z)+d
  f=126-15*S(1590,1630,z)+22*G(a,.27)*S(1560,1620,z)+39*S(1510,1360,z)
  x=7*G(a,.42)*(1-t)**4+r*sn*(1+.074*G(a,.58))+4*sin(a*2+8*t)*sin(pi*t)
  y=-cs*(d+(f if cs>0 else 98+15*t))-5
  if cs>0:y+=7*G(a,.9)*sin(t*pi)**2
  row.append((x,y,z))
 rows.append(row)
grid('scarf',rows,neck,False,True,(649,256))
# tie & tails
for s in [-1,1]:
 pts=[(s*x,y,z) for x,y,z in [(0,95,1552),(11,112,1540),(21,125,1522),(26,130,1497),(28,137,1478),(23,146,1452),(19,151,1438+7*s)]]
 ribbon('tie',pts,(1,.1*s,.04),neck,[26,28,35,33,24,14,7],[14,17,13,10,10,8,7])
ribbon('tie',[(-22,110,1549),(-15,118,1552),(0,120,1556),(14,117,1554),(23,110,1553)],(0,.2,1),neck,[27,34,43,40,23],[23,31,33,29,20])
count('kerchief')
# directional silver waves cut around a left part
def lock(path,width,height,N=10,k=8):
 path=list(map(Vector,path))
 rows=[]
 for j in range(N+1):
  u=j/N;f=u*(len(path)-1);i=min(int(f),len(path)-2);t=f-i
  a,b,c,d=path[max(i-1,0)],path[i],path[i+1],path[min(i+2,len(path)-1)]
  p=.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
  axis=norm((c-a)+2*t*(2*a-5*b+4*c-d)+3*t*t*(3*b-a-3*c+d))
  n=norm(p-Vector((0,0,1650)))
  X=norm(n.cross(axis));Y=norm(axis.cross(X))
  h=(.4+.6*S(0,.34,u))*(1-.87*S(.55,1,u))
  if j==N or j==0:h=0
  rows.append([p+h*(X*(width*cos(tau*l/k))+Y*(height*sin(tau*l/k))) for l in range(k)])
 grid('lock',rows,'head',False,True,size=(width*4,(path[0]-path[-1]).length+28),meta=random.random())
for i in range(6):
 d=i*15
 lock([(25,-94+d,1724+i*4),(9,-103+d,1752+min(10,i*5)),(-22,-108+d,1756+min(10,i*4)),(-53,-99+d,1732+i*5),(-76,-86+d*.87,1721+i*5),(-95,-48+d*.76,1728-i*5)],16,12+2*sin(i))
for s in [1,-1]:
 for i in range(6):
  lock([(s*(27+9*i),-94+i*9,1726-12*i),(s*(51+5*i),-88+7*i,1744-i*14),(s*(76+3*i),-63+6*i,1722-12*i),(s*(88+1.8*i),-33+8*i,1703-11*i),(s*(90+1.3*i),-6+8*i,1699-9*i),(s*(84+1.5*i),29+8*i,1706-10*i)],17-i*.72,10)
 for i in range(5):
  lock([(s*(29+11*i),-17+14*i,1756-i*9),(s*(61+6*i),15+14*i,1746-i*13),(s*(80-i*2),50+11*i,1714-i*17),(s*(84-i*4),50+i*6,1680-i*16),(s*(69-i*4),64+i*5,1654-i*16),(s*(56-i*5),68+6*i,1637-14*i)],21,10)
 lock([(s*71,-55,1691),(s*78,-54,1671),(s*80,-47,1645),(s*74,-51,1611)],13,7)
for i in range(-6,7):
 x=i*11
 lock([(x*.83,18,1757-.006*x*x),(x+12,63,1744-.006*x*x),(x+7,94,1710-.006*x*x),(x-2,113-.006*x*x,1675),(x+4+7*sin(i),114-.005*x*x,1638+12*sin(i)),(x+6*sin(i),103-.006*x*x,1612+5*cos(i)),(x-10,94-.005*x*x,1579+9*sin(i))],15,9)
lock([(26,-93,1725),(4,-115,1744),(-27,-118,1740),(-50,-104,1721),(-53,-102,1691),(-61,-98,1671)],9,6)
count('hair')
for s in [1,-1]:
 for i in range(3):
  lock([(18*s,-77+27*i,1735),(41*s,-62+19*i,1755),(67*s,-27+14*i,1736),(83*s,-6+16*i,1715),(94*s,13+15*i,1704),(86*s,49+14*i,1710-9*i)],19,10)
 lock([(92*s,10,1673),(90*s,27,1652),(87*s,42,1639),(86*s,51,1617),(78*s,59,1599)],15,10)
count('model')
