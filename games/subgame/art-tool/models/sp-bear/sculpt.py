# A low, hand-lofted cage in millimetres. All rings belong to the same skin.
import bmesh
from collections import Counter,defaultdict
verts=[];weights=[];faces=[];tags=[]
def sat(x):return max(0,min(1,x))
def smooth(a,b,t):
 t=sat((t-a)/(b-a));return t*t*(3-2*t)
def blend(a,b,f):
 if isinstance(a,str):a={a:1}
 if isinstance(b,str):b={b:1}
 return {k:a.get(k,0)*(1-f)+b.get(k,0)*f for k in set(a)|set(b)}
def vert(pos,w='head',tag='head'):
 if isinstance(w,str):w={w:1}
 vs=sorted([(bones.index(k),v) for k,v in w.items() if v>1e-6],key=lambda a:-a[1])[:4]
 weights.append({k:v/sum(x[1] for x in vs) for k,v in vs})
 verts.append(np.array(pos,dtype=float));tags.append(tag)
 return len(verts)-1
def face(zone,vs,uv):
 faces.append((zone,list(vs),list(uv)))
def tile(zone,quad,u,v,U,V):face(zone,quad,[(u,v),(U,v),(U,V),(u,V)])
def link(zone,r,s,v,V,shift=0):
 n=len(r)
 for i in range(n):
  k=(i+shift)%n;l=(k+1)%n
  tile(zone,[r[k],r[l],s[l],s[k]],i/n,v,(i+1)/n,V)
def cap(zone,r,p,v,V,shift=0):
 n=len(r)
 for i in range(n):
  k=(i+shift)%n;l=(k+1)%n
  face(zone,[r[k],r[l],p],[(i/n,v),((i+1)/n,v),((i+.5)/n,V)])
def border(grid,l,r,b,t):
 return ([grid[b][i] for i in range(l,r)]+[grid[j][r] for j in range(b,t)]+[grid[t][i] for i in range(r,l,-1)]+[grid[j][l] for j in range(t,b,-1)])
def inside(i,j,holes):return any(min(l,r)<=i<max(l,r) and b<=j<t for l,r,b,t in holes)
def side(s):return '.L' if s>0 else '.R'
def unit(v):return np.array(v)/np.linalg.norm(v)
def tw(z):
 return blend(blend('hips','spine',smooth(255,403,z)),'chest',smooth(338,514,z))
def neckweight(t):
 return blend(blend('chest','neck',smooth(-.36,.77,t)),'head',smooth(.14,1.22,t))
# torso. Neighbouring columns follow the diverging edge of each vest panel.
# height, width radius, belly, back
torso=[(177,144,115,93),(206,193,174,139),(253,225,216,170),(303,238,239,187),(338,239,244,190),(353,244,247,198),(373,233,242,196),(421,226,218,188),(462,211,198,178),(502,202,177,161),(544,185,156,146),(578,161,136,131),(598,149,130,126)]
tor=[];angles=[]
for j,(z,w,d,h) in enumerate(torso):
 e=.485-.305*smooth(315,590,z)
 aa=[0,e*.4,e*.75,e,e+.15,e+.43,1.195,1.57,1.945,2.29,2.625,2.89,pi]
 angles.append(aa)
 row={}
 for i in range(-12,13):
  if i==12:row[i]=row[-12];continue
  k=abs(i);a=aa[k]*(1 if i>=0 else -1);c=cos(a)
  dz=(12*sin(a)**2+43*smooth(.4,-1,c)-6*exp(-((k-4)/1.4)**2))*smooth(1,5,j)*smooth(11,6,j)
  if j<2:dz+= (12-25*smooth(.75,0,abs(sin(a))))*(1-j*.72)
  # piping follows the hem and the opening
  step=0
  if j>=5:step=(-10 if k<3 else (6 if k==3 else 0))
  if j==5 and k<3:step-=3
  x=(w+step)*sin(a); y=-((d if c>0 else h)+step)*c
  if j<2:x*=1.07
  if j<=4:dz-=20*smooth(4,1,j)*smooth(165,60,abs(x))
  wt=tw(z+dz)
  if abs(i) in [5,6,7,8,9] and j>=7:wt=blend(wt,'shoulder'+side(i),.55*smooth(395,520,z)*smooth(610,547,z)*smooth(4.3,6,k)*smooth(9.7,8,k))
  if j<3:wt=blend(wt,'leg1'+side(i),.64*smooth(295,182,z)*smooth(0,75,abs(x)))
  if j==12:wt=neckweight(0)
  if 5<=j<=8:x*=1-.116*smooth(4.6,6.7,k)*smooth(9.4,7.5,k)*smooth(4,7,j)
  row[i]=vert((x,y,z+dz),wt,'torso')
 tor.append(row)
armholes=[(5,9,7,11),(-9,-5,7,11)]
tailhole=[(10,12,1,4),(-12,-10,1,4)]
for j in range(12):
 for i in range(-12,12):
  if inside(i,j,armholes+tailhole):continue
  r,s=tor[j:j+2]
  tile('vest',[r[i],r[i+1],s[i+1],s[i]],(i+12)/24,j/12,(i+13)/24,(j+1)/12)
# tail, with short flattened root and round turned-up tip
for j in range(5):
 for i in (12,13,14):tor[j][i]=tor[j][i-24]
r=border(tor,10,14,1,4)
for j,(z,y,w,h) in enumerate([(280,183,66,54),(285,207,71,65),(292,240,66,61),(295,264,49,48),(297,279,28,28)]):
 s=[]
 for k in range(14):
  a=(k-2)*pi/7
  s.append(vert((-w*sin(a),y,z-h*cos(a)),blend(tw(z),'tail1',.035*j),'tail'))
 link('tail',r,s,j/6,(j+1)/6)
 r=s
cap('tail',r,vert((0,284,298),blend(tw(295),'tail1',.16),'tail'),5/6,1)
# scarf, two swells of wool. The rear leather keeper continues the body surface.
scar=[tor[-1]]
for j,(z,w,d) in enumerate([(608,211,178),(624,237,200),(648,248,211),(663,233,201),(680,252,215),(703,254,218),(720,237,208),(727,206,184)]):
 r={}
 for i in range(-12,12):
  a=pi*i/12
  dz=sin(a)*cos(a*.5)*(13-3.4*j)+cos(2*a+j*.38)*4-7*cos(a)
  r[i]=vert(((w+4*cos(3*a))*sin(a),-d*cos(a),z+dz),neckweight(.22+(j+1)*.078),'scarf')
 r[12]=r[-12]
 scar.append(r)
for j in range(len(scar)-1):
 for i in range(-12,12):
  r,s=scar[j:j+2]
  v=[r[i],r[i+1],s[i+1],s[i]]
  if i in (-12,11):
   u=int(i<0)/2
   tile('tab',v,u,j/8,u+.5,(j+1)/8)
  else:tile('scarf',v,(i+11)/22,j/8,(i+12)/22,(j+1)/8)
# skull. Denser columns at the muzzle, brows and eyelids.
fa=[0,.096,.187,.274,.352,.44,.548,.675,.834,1.036,1.285,1.57,1.88,2.19,2.50,2.82,pi]
skull=[(738,247,214,198),(758,285,247,225),(782,311,265,242),(801,322,272,252),(819,328,278,257),(835,331,279,260),(854,332,277,262),(876,330,274,262),(893,326,272,261),(907,320,270,260),(927,311,267,258),(947,302,262,254),(970,294,257,249),(994,287,250,243),(1017,280,241,236),(1042,270,231,227),(1060,262,221,220),(1071,269,228,226),(1099,257,218,214),(1127,239,202,210),(1139,214,182,189),(1162,181,150,171),(1184,132,109,130),(1197,71,60,72)]
head=[]
mouthhole=(-3,3,3,6)
earholes=[(9,13,18,21),(-13,-9,18,21)]
pomhole=(1,6,18,21)
for j,(z,w,d,h) in enumerate(skull):
 r={}
 for i in range(-16,17):
  if i==16:r[i]=r[-16];continue
  k=abs(i);sg=1 if i>=0 else -1
  # pull the small radial columns apart near the crown
  a=fa[k]+(pi*k/16-fa[k])*(.55*smooth(16,23,j)+.43*smooth(3,0,j))
  x=sg*w*sin(a);c=cos(a)
  y=-(d if c>=0 else h)*c
  zz=z-((1-c)*51)*smooth(8,17,j)*smooth(24,19,j)
  if j>=20:zz+=7*(1-c)*smooth(20,22,j)*smooth(23,21,j)
  if j>=20:y+=8*sin(j)
  # muzzle and nose bridge
  y-=78*exp(-(abs(x)/113)**2.5-((z-837)/87)**2)
  y-=38*exp(-(x/46)**4-((z-889)/25)**2)
  if j in (3,4,5,6) and k<=3:
   zcurve=[(785,790,800,818),(808,812,823,838),(837,838,844,851),(858,858,861,866)]
   zz=zcurve[j-3][k]
  eye=exp(-((abs(x)-121)/69)**4-((z-916)/40)**2)
  y-=9*eye+5*exp(-((abs(x)-172)/60)**2-((z-871)/47)**2)
  wt='head'
  if j<=5:
   wt=blend('head','jaw',.84*smooth(727,773,z)*smooth(850,799,z)*smooth(177,33,abs(x))*smooth(0,230,-y))
   if j<2:wt=blend(wt,'neck',.29*(1-j))
  if k<=3 and 2<=j<=6:
   amt=[.12,.46,.57,.49,.24][j-2]*smooth(.35,3,k)
   wt=blend(wt,'mouth'+side(i),amt)
  if 2<=k<=9 and 8<=j<=16:
   bw=smooth(32,66,abs(x))*smooth(254,188,abs(x))
   lid=[0,.296,.666,.60,.29,.075,0,0,0][j-8]*bw
   br=[0,0,0,.043,.39,.82,.81,.33,0][j-8]*bw
   wt=blend(blend('head','lid'+side(i),lid),'brow'+side(i),br)
  r[i]=vert((x,y,zz),wt,'skull')
 head.append(r)
# join different resolutions at collar by matching cyclic angles
for sign in [1,-1]:
 i,k=0,0
 while i<12 or k<16:
  v=[scar[-1][sign*i]]
  l,m=i,k
  if i<12 and (k==16 or (i+1)/12<(k+1.69)/16):l+=1
  if k<16 and (i==12 or (k+1)/16<(i+1.50)/12):m+=1
  if l!=i:v.append(scar[-1][sign*l])
  if m!=k:v.append(head[0][sign*m])
  v.append(head[0][sign*k])
  us=[(sign*i/12+1)/2]+([(sign*l/12+1)/2] if i!=l else [])+([(sign*m/16+1)/2] if m!=k else [])+[(sign*k/16+1)/2]
  face('underside',v,list(zip(us,[0]*(1+(l!=i))+[1]*(1+(m!=k)))))
  i,k=l,m
# distribute UV length through cranium
hs=[0,23,42,59,86,108,128,149,169,187,211,232,254,275,297,315,331,344,370,398,410,438,470,504,528]
def hzone(i):
 if -11<=i<11:return 'face',(i+11)/22,(i+12)/22
 i=i if i>0 else i+32
 return 'nape',(i-11)/10,(i-10)/10
for j in range(len(skull)-1):
 for i in range(-16,16):
  if inside(i,j,[mouthhole,pomhole]+earholes):continue
  r,s=head[j:j+2];zone,u,U=hzone(i)
  tile(zone,[r[i],r[i+1],s[i+1],s[i]],u,hs[j]/528,U,hs[j+1]/528)
p=vert((0,0,1200))
for i in range(-16,16):
 zone,u,U=hzone(i)
 face(zone,[head[-1][i],head[-1][i+1],p],[(u,hs[-2]/528),(U,hs[-2]/528),((u+U)/2,1)])
# Turn the rims of the two dished bear ears towards the viewer.
for sg in [-1,1]:
 r=border([{i:row[i*sg] for i in range(9,14)} for row in head],9,13,18,21)
 su=side(sg);zone='ear'+su
 for j,(cx,cy,cz,w,h,tilt) in enumerate([(267,22,1105,71,67,.84),(281,47,1146,86,81,.60),(290,4,1144,104,105,.39),(287,-38,1140,99,98,.30),(281,-67,1139,76,76,.28),(278,-71,1137,57,62,.28),(276,-56,1136,41,44,.28)]):
  s=[]
  for k in range(14):
   a=(k-2)*pi/7-1.62
   X=w*cos(a);Z=h*sin(a)
   # axes along the cheek and up, with the rim inclined
   xx=.82*X-.572*Z;zz=.572*X+.82*Z
   if j<2:
    xx=.71*X-.707*Z;zz=.707*X+.71*Z
   q=np.array((sg*(cx+xx*sqrt(1-tilt*tilt)),cy+tilt*xx,cz+zz))
   a=(k-2)*pi/7
   b=[-30,0,32,66,94,116,131][j];width=[78,94,108,106,92,66,37][j]
   dx=width*cos(a)
   yy=width*.85*sin(a)
   xx=242+.70*b+.714*dx;zz=1081+.714*b-.70*dx
   yy+=14*exp(-((xx-277)/44)**2-((zz-1122)/46)**2)*smooth(0,-45,yy)
   q=np.array([sg*xx,yy,zz])
   if j==0:q=verts[r[k]]*.36+q*.64
   wt=blend('head','ear1'+su,.46*smooth(1040,1160,q[2]))
   wt=blend(wt,'ear2'+su,.33*smooth(1120,1230,q[2]))
   s.append(vert(q,wt,zone))
  link(zone,r,s,j/8,(j+1)/8);r=s
 cap(zone,r,vert((sg*339,0,1179),blend('head','ear1'+su,.62),zone),7/8,1)
# puff
r=border(head,*pomhole)
pc=np.array([109,-165,1208]);up=unit([.31,-.54,.79]);right=unit(np.cross([0,1,0],up));away=np.cross(up,right)
for j,(d,w) in enumerate([(-49,43),(-33,72),(-5,82),(27,79),(56,62),(73,38)]):
 s=[]
 for k in range(16):
  a=(k-2.5)*pi/8
  radius=w*(1+.046*cos(a*6+j*1.6)+.03*sin(3*a))
  q=pc+(d+3*sin(5*a-j))*up+radius*(sin(a)*right-cos(a)*away)
  if j==0:q=.24*verts[r[k]]+.76*q
  s.append(vert(q,'head','pom'))
 link('pom',r,s,j/7,(j+1)/7);r=s
cap('pom',r,vert(pc+84*up,'head','pom'),6/7,1)
# Muzzle. Rounded lip, return, mouth bag and tongue grown from floor
r=border(head,*mouthhole)
# lower rim 0-6, corners 7 and 16, upper rim 9-15
for j in range(4):
 s=[]
 for k in range(18):
  low=k<=6 or k==17;corner=k==7 or k==16
  f=(k-2.5 if k<=7 else 11.5-k if k<=16 else -3.5)
  sg=1 if f>0 else -1
  idx=int(abs(f))
  X=[[15,44,68,84,93],[14,41,62,76,83],[14,41,62,76,83],[12,34,50,63,69]][j][idx]
  Z=([[795,799,810,821,838],[808,811,818,827,838],[805,808,816,824,838],[800,803,810,819,833]] if low else [[847,849,854,857,840],[826,828,831,841,838],[829,832,834,841,838],[838,839,842,842,833]])[j][idx]
  Y=[-345,-341,-322,-285][j]+[0,5,14,23,28][idx]*[1,1,.94,.57][j]
  inf=[.03,.21,.52,.73,.79][idx]
  wt=blend('head','jaw',(.93 if low else .10) if not corner else .35)
  wt=blend(wt,'mouth'+side(sg),inf)
  s.append(vert((sg*X,Y,Z),wt,'lip'))
 link('lip',r,s,j/4,(j+1)/4);r=s
# softly shaded throat with a mobile tongue. Cut six sectors out of the bottom of the fan.
p=vert((0,-250,827),blend('jaw','head',.47),'mouth')
for k in range(18):
 if k in (0,1,2,3,4,5):continue
 face('throat',[r[k],r[(k+1)%18],p],[((k-6)/12,0),((k-5)/12,0),((k-5.5)/12,1)])
ring=r[:7]+[p]
for j,(Y,w,h,fac) in enumerate([(-283,29,5,.05),(-304,31,7,.32),(-317,29,7.7,.75),(-328,24,6.8,.86)]):
 s=[]
 for k in range(8):
  a=(k-3)*pi/4
  s.append(vert((w*sin(a),Y,818-h*cos(a)),blend('jaw','tongue',fac),'tongue'))
 link('tongue',ring,s,j/5,(j+1)/5);ring=s
cap('tongue',ring,vert((0,-336,818),blend('jaw','tongue',.91),'tongue'),4/5,1)
def limbw(suffix,seq,v):
 wt=seq[0][0]+suffix
 for n,a,b in seq[1:]:
  wt=blend(wt,n+suffix,smooth(a,b,v))
 return wt
for sg in [-1,1]:
 su=side(sg);zone='paw'+su
 r=border([{i:row[i*sg] for i in range(5,10)} for row in tor],5,9,7,11)
 # set into a roomy sleeve. Soften armpit into body
 for k,v in enumerate(r):
  q=verts[v]
  amount=.3+.28*smooth(88,0,abs(q[1]))
  weights[v]={bones.index('chest'):1-amount,bones.index('shoulder'+su):amount*.68,bones.index('arm1'+su):amount*.32}
 ar=[r]
 P=np.array([356,-32,360.]);F=unit([.667,-.174,-.725]);V=unit(np.cross(F,[0,1,0]));B=np.cross(V,F)
 for j,(cx,cy,cz,w,h) in enumerate([(227,-4,502,86,73),(256,-6,481,81,69),(282,-7,456,74,62),(306,-11,430,68,61),(328,-19,401,63,57),(347,-28,370,57,55),(367,-35,349,63,55),(383,-39,330,73,53),(403,-45,306,72,47)]):
  s=[]
  for k in range(16):
   a=(k-2)*pi/8
   q=np.array([cx,cy,cz])+B*(w*sin(a))-V*(h*cos(a))
   if j<3:
    q[0]+=h*cos(a)*.25*(3-j)/3
    q[2]-=h*cos(a)*.18*(3-j)/3
   if j==0:q=.60*q+.40*verts[r[k]]*[sg,1,1]
   q[0]+=max(0,cos(a))**2*[23,26,18,9,2,0,0,0,0][j]
   wt=limbw(su,[('shoulder',0,0),('arm1',-.72,1.6),('arm2',1.5,4.4),('hand',3.95,6.6),('fingers',7.1,9.85)],j)
   s.append(vert(q*[sg,1,1],wt,zone))
  for k in range(16):
   l=(k+1)%16
   if k>=12 and j in [6,7]:continue
   u=(k-2)%16
   tile(zone,[r[k],r[l],s[l],s[k]],u/16,j/9,(u+1)/16,(j+1)/9)
  r=s;ar.append(r)
 # dividers across the palm
 mid=[]
 for k,l in [(1,11),(3,9)]:
  mid.append(vert((verts[r[k]]+verts[r[l]])*.5-9*F*[sg,1,1],blend('hand'+su,'fingers'+su,.36),zone))
 loops=[[r[i] for i in [12,13,14,15,0,1]]+[mid[0],r[11]],[r[1],r[2],r[3],mid[1],r[9],r[10],r[11],mid[0]],[r[3],r[4],r[5],r[6],r[7],r[8],r[9],mid[1]]]
 for m,r in enumerate(loops):
  # individual round lobes
  pp=P+B*(m-1)*47+F*(74 if m!=2 else 71)
  for j,(l,w,h) in enumerate([(16,22,37),(32,22,33),(44,17,25)]):
   s=[]
   for k in range(8):
    a=(k-[4.7,1,0.2][m])*pi/4
    q=pp+B*(sin(a)*w+(1-m)*j*.4)-V*(cos(a)*h+3*j)+F*(l-(7 if m==2 else 0)+(3 if m==1 else 0))
    if j==0:q=.74*q+.26*verts[r[k]]*[sg,1,1]
    s.append(vert(q*[sg,1,1],blend('hand'+su,'fingers'+su,[.74,.95,1][j]),zone))
   link('digit%d'%m+su,r,s,j/4,(j+1)/4)
   r=s
  cap('digit%d'%m+su,r,vert((pp-10*V+F*[51,54,44][m])*[sg,1,1],'fingers'+su,zone),3/4,1)
 # thumb
 r=border([row+[row[0]] for row in ar],12,16,6,8)
 D=unit(1.35*F-.45*B-.61*V);A=unit(-V+.57*B);T=F
 for j,(l,w,h) in enumerate([(0,30,30),(22,35,33),(42,33,32),(57,25,25)]):
  s=[]
  for k in range(12):
   a=(k-2)*pi/6
   q=P+F*16-B*82-V*26+D*l+w*A*sin(a)-h*T*cos(a)
   if j<2:q=(.57+.24*j)*q+(.43-.24*j)*verts[r[k]]*[sg,1,1]
   s.append(vert(q*[sg,1,1],blend('hand'+su,'thumb'+su,[.32,.78,.95,1][j]),zone))
  link('thumb'+su,r,s,j/5,(j+1)/5);r=s
 cap('thumb'+su,r,vert((P+F*16-B*82-V*26+D*69)*[sg,1,1],'thumb'+su,zone),4/5,1)
# legs joined across the saddle at the crotch
saddle=[vert((0,y,164+abs(y)*.15),'hips','saddle') for y in (57,0,-67)]
for sg in [-1,1]:
 su=side(sg);zone='foot'+su
 r=[tor[0][i*sg] for i in range(13)]+saddle
 for j,(z,cx,cy,w,f,h) in enumerate([(150,111,-6,99,108,92),(130,113,-4,91,99,89),(113,115,-3,91,105,91),(99,117,-18,98,125,105),(93,121,-45,109,141,131),(78,124,-61,116,152,146),(53,125,-65,119,158,154),(24,125,-65,117,158,154),(7,125,-64,107,151,144),(0,125,-64,85,121,119),(0,125,-64,43,63,65)]):
  s=[]
  for k in range(16):
   a=(k-2)*pi/8
   if j>2:a-=.108*sin(2*a)*smooth(2,6,j)
   def power(t,l):return math.copysign(abs(t)**l,t)
   x=w*power(sin(a),1-.16*smooth(2,5,j))
   y=-(f if cos(a)>0 else h)*power(cos(a),1-.22*smooth(2,6,j))
   if k in (1,3):y+=11*smooth(3,6,j)
   q=np.array([cx+x-.071*y,cy+y+x*.071,z])
   q[2]+=smooth(2,5,j)*smooth(8,5,j)*(10*cos(a)+(-7 if k in (1,3) else 0))
   if j==0:q=q*.66+(verts[r[k]]*[sg,1,1]-[0,0,23])*.34
   wt=limbw(su,[('leg1',0,0),('leg2',-1.55,1.55),('foot',1.35,4.8),('toe',88,188)],j)
   wt=blend(wt,'toe'+su,smooth(86,203,-q[1])*smooth(2,5,j)*.84)
   if j==0:wt=blend(wt,'hips',.23)
   s.append(vert(q*[sg,1,1],wt,zone))
  link(zone,r,s,j/12,(j+1)/12,10);r=s
 cap(zone,r,vert((sg*125,-64,0),'foot'+su,zone),11/12,1,10)
print('triangles',sum(len(q)-2 for z,q,t in faces),Counter([z for z,v,t in faces]))
