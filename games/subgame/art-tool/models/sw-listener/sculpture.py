"""The Listener. Sections in millimetres. Positive depth points toward the viewer.
Every new surface grows from an open loop, including the helix and the hand."""
from math import *
import numpy as np
from collections import defaultdict,Counter
def v(*xyz):return np.array(xyz,float)
X,D,Z=np.eye(3)
norm=np.linalg.norm
def unit(p):return p/max(norm(p),1e-12)
def mix(a,b,t):return a+(b-a)*t
def clamp(t):return np.clip(t,0,1)
def smooth(t):
 t=clamp(t);return t*t*(3-2*t)
def rot(n,d):
 n=unit(n);x,y,z=n;a=radians(d)
 k=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
 return np.eye(3)+sin(a)*k+(1-cos(a))*(k@k)
V=[];W=[];F=[];tags=[];UV=[];names=[]
def vert(p,w,label=''):
 V.append(np.array(p,dtype=float));W.append({w:1} if isinstance(w,str) else {a:b for a,b in w.items() if b>1e-7});names.append(label)
 return len(V)-1
def blend(a,b,f):return {a:1-f,b:f}
def face(name,ids,uv):
 if len(ids)==4:
  P=[V[i] for i in ids]
  def score(i):
   a,b,c,d=P[i:]+P[:i]
   u=unit(np.cross(b-a,c-a));o=unit(np.cross(c-a,d-a))
   return np.dot(u,o)-.003*norm(a-c)
  j=int(score(1)>score(0))
  for l in [(j,j+1,(j+2)%4),(j,(j+2)%4,(j+3)%4)]:face(name,[ids[k] for k in l],[uv[k] for k in l])
 else:
  F.append(list(ids));tags.append(name);UV.append(np.asarray(uv,float))
def strip(name,a,b,t,u,offset=0,uvs=None):
 n=len(a);assert n==len(b)
 for i in range(n):
  j=(i+offset)%n; k=(j+1)%n
  face(name,[a[j],a[k],b[k],b[j]],[[i/n,t],[(i+1)/n,t],[(i+1)/n,u],[i/n,u]] if uvs is None else uvs(i,j,k))
def cap(name,a,center,scale,rev=0):
 n=len(a);tip=vert(center[0],center[1],name+' tip')
 for i in range(n):
  j=(i+1)%n;face(name,[a[i],a[j],tip],[(.5+.49*cos(2*pi*k/n),.5+.49*sin(2*pi*k/n)) for k in [i,j]]+[(.5,.5)])
def hole(rows,a,b,c,d):
 return rows[a][c:d]+[rows[k][d] for k in range(a,b)]+rows[b][d:c:-1]+[rows[k][c] for k in range(b,a,-1)]
def align(a,b):
 return min([p[j:]+p[:j] for p in (a,a[::-1]) for j in range(len(p))],key=lambda q:sum(norm(V[i]-V[k])**2 for i,k in zip(q,b)))
def grid(rows,hs,name,uvfunc):
 for k in range(len(rows)-1):
  for j in range(len(rows[k])-1):
   if any(a<=k<b and c<=j<d for a,b,c,d in hs):continue
   ij=[(k,j),(k,j+1),(k+1,j+1),(k+1,j)]
   face(name,[rows[r][s] for r,s in ij],[uvfunc(r,s) for r,s in ij])

# Wall and body in shared transverse sections. The long right-hand arcs flatten into the wall.
# x, depth, vertical drop from the course
sections=[
(0,[(-756,161),(-670,165),(-575,189),(-460,205),(-380,214),(-256,233),(-179,245),(-53,258),(20,235),(110,207),(207,183),(343,165),(475,160)]),
(99,[(-740,162),(-664,175),(-580,210),(-464,227),(-393,239),(-290,255),(-208,279),(-59,274),(43,233),(134,189),(256,167),(383,158),(512,160)]),
(233,[(-777,162),(-695,188),(-612,221),(-526,249),(-427,277),(-343,308),(-255,334),(-116,309),(-12,279),(134,205),(276,174),(412,161),(553,160)]),
(316,[(-771,165),(-654,199),(-568,256),(-472,322),(-405,354),(-326,353,-18),(-253,365),(-157,357),(-35,305),(101,226),(278,184),(447,162),(584,160)]),
(404,[(-760,162),(-676,211),(-598,282),(-483,366),(-443,393),(-323,422),(-232,405),(-145,402),(-24,337),(95,249),(221,200),(480,169),(628,160)]),
(501,[(-735,160),(-685,216),(-589,283),(-465,382),(-394,401),(-339,421),(-231,443),(-145,423),(-23,359),(101,297),(277,229),(502,168),(662,161)]),
(596,[(-707,161),(-647,214),(-556,288),(-460,355),(-376,416),(-306,429),(-227,452),(-137,409),(-28,355),(129,285),(307,234),(544,177),(720,160)]),
(753,[(-702,163),(-652,208),(-558,297),(-487,360),(-393,415),(-334,442),(-249,458),(-163,414),(-51,393),(162,314),(383,236),(582,169),(765,160)]),
(883,[(-728,163),(-658,243),(-593,323),(-504,397),(-423,452),(-339,463),(-250,473),(-168,446),(-47,400),(123,280),(410,207),(606,166),(733,160)]),
(994,[(-766,161),(-692,242),(-612,360),(-532,433),(-446,485),(-368,496),(-267,485),(-172,451),(-62,386),(74,173),(306,160),(549,168),(713,160)]),
(1115,[(-782,161),(-688,256),(-635,386),(-524,461),(-428,510),(-330,514),(-255,495),(-170,458,-64),(-59,378,-64),(63,200),(168,160),(414,162),(668,160)]),
(1211,[(-765,161),(-656,229),(-600,346),(-526,439),(-419,488),(-319,491),(-251,464),(-150,447),(-52,370),(46,209),(168,160),(410,160),(629,160)]),
(1286,[(-725,160),(-646,205,-56),(-584,322,-36),(-491,404,-21),(-406,450),(-333,446,16),(-242,405,4),(-154,383),(-58,316),(-6,201,-14),(163,160),(378,160),(608,160)]),
(1361,[(-742,160),(-617,174,-53),(-538,235,-46),(-492,295,-39),(-400,334,-28),(-327,358,-11),(-244,312,-18),(-153,286,-33),(-62,216,-28),(13,166,-32),(156,160),(393,160),(591,160)]),
(1454,[(-740,160),(-628,160),(-546,162),(-460,164),(-376,172,-44),(-322,180,-70),(-248,170,-72),(-161,168,-53),(-69,160),(40,160),(161,160),(366,160),(572,160)]),
(1697,[(-723,160),(-607,160),(-540,160),(-446,160),(-374,160),(-284,160),(-220,160),(-145,160),(-68,160),(38,160),(189,160),(371,160),(596,160)]),
(1962,[(-712,160),(-671,160),(-551,160),(-452,160),(-384,160),(-284,160),(-220,160),(-145,160),(-58,160),(44,160),(169,160),(364,160),(573,160)])]
# outer levels taper to a torn top
left=[-826,-845,-837,-844,-828,-850,-841,-812,-803,-825,-831,-846,-844,-821,-796,-826,-803,-793]
right=[814,849,833,817,807,832,839,825,812,829,809,813,838,825,834,850,778,741]
topz=[1999,2018,2036,2027,2022,2033,2029,2010,2017,2034,2045,2081,2100,2091,2096,2085,2061]
T=[]
cutleg=(3,6,3,7);cutarm=(9,12,2,5);cutneck=(10,13,6,9);cutfold=(6,9,0,2)
holes=[cutarm,cutleg,cutneck,cutfold]
for i,(h,L) in enumerate(sections+[(2100,sections[-1][1])]):
 row=[]
 for j,point in enumerate(L):
  x,y=point[:2];z=h+(point[2] if len(point)>2 else 0)
  if i==17:z=topz[j+2];x+=26 if j==0 else 0
  if i==16:z-=max(0,2050-topz[j+2])
  if any(a<i<b and c<j<d for a,b,c,d in holes):
   row.append(None);continue
  wt='root'
  if 1<=j<=9 and 2<=i<=13:
   b='hips' if i<=5 else 'spine' if i<=8 else 'chest'
   wt=blend('root',b,smooth((y-175)/245)*smooth((10-j)/4))
   if j<=2 and 5<=i<=9:wt=blend('root','cloth',.2*(j+1))
   if i>=9 and j<6:wt=blend('chest','shoulderR',smooth((6-j)/4)*smooth((y-190)/190))
   if i==13:wt=blend('root','chest',smooth((y-178)/220))
  row.append(vert((x,y,z),wt,f'wall {i}/{j}'))
 T.append(row)
def wallUV(i,j):return [(30+np.interp(j,range(13),[28,72,111,156,191,222,259,296,332,364,399,440,478]))/553,[0,22,58,85,112,138,161,199,236,269,305,335,356,384,416,464,508,542][i]/550]
grid(T,holes,'front',wallUV)
edges=[]
for sign,ls,j in [(-1,left,0),(1,right,-1)]:
 rows=[]
 for i,x in enumerate(ls):
  z=sections[i][0] if i<17 else topz[0 if sign<0 else -1]
  if i==16:z-=60
  m=26+12*sin(i*2+sign*2)
  rows.append([T[i][j],vert((x-sign*m,160,z),'root','bevel'),vert((x,128+17*sin(i*3.6),z),'root','edge')])
 def eu(i,k):
  a,t=wallUV(i,j%13);return [([a,.05,.006] if sign<0 else [a,.959,.994])[k],t]
 grid(rows,[],'front',eu);edges.append(rows)
B=[edges[0][i][2] for i in reversed(range(len(T)))]+[edges[0][0][1]]+T[0]+[edges[1][0][1]]+[r[2] for r in edges[1]]+[edges[1][-1][1]]+T[-1][::-1]+[edges[0][-1][1]]
B2=[vert(V[i]*v(1,0,1),'root','back') for i in B]
def back(i):
 x,y,z=V[i];return ((x+850)/1700,z/2100)
# front, back and four arrises
for idx,(start,end) in enumerate([(0,17),(17,33),(33,50),(50,66)]):
 for i in range(start,end):
  j=(i+1)%len(B)
  a,b=(i-start)/(end-start),(i+1-start)/(end-start)
  face('rim'+str(idx),[B[i],B[j],B2[j],B2[i]],[(a,1),(b,1),(b,0),(a,0)])
# simple triangulated back, independent of the front
hub=vert((0,0,960),'root','back')
for i,a in enumerate(B2):
 b=B2[(i+1)%len(B2)]
 face('back',[a,b,hub],[back(k) for k in (a,b,hub)])

# The skull and neck. Local +d = front. Pitch, lean, then turn.
headR=rot(Z,-14)@rot(D,29)@rot(X,-10)
C=v(38,442,1312)
def skull(x,y,z):return C+headR@v(x,y,z)
# z / half width / temples / cheek / labial plane / central feature / occiput / paint y
headtable=[
 (-144,52,15,77,91,98,-58,654),(-124,58,19,87,104,110,-62,617),
 (-104,66,23,83,106,110,-66,567),(-88,70,24,86,108,113,-73,541),
 (-65,75,14,89,105,115,-80,481),(-51,81,10,95,113,140,-91,445),
 (-26,91,7,100,106,127,-106,385),(-1,94,5,92,92,111,-113,328),
 (22,97,4,104,106,113,-114,271),(59,100,2,101,108,109,-111,192),
 (99,93,-1,85,89,90,-98,107),(127,75,-3,60,66,67,-75,48),
 (145,46,-4,34,38,39,-48,18)]
H=[]
# 18 stations, dense at nasolabial creases. seam on back.
for i,(z,w,side,cheek,lip,tip,rear,sy) in enumerate(headtable):
 row=[];uv=[]
 for j in range(18):
  k=abs(j-9);s=1 if j>9 else -1
  xx=[0,.177,.41,.72,.936,1,.91,.69,.37,0][k]
  y=[tip,lip,cheek,mix(cheek,side,.14),mix(cheek,side,.49),side,mix(side,rear,.41),mix(side,rear,.74),mix(side,rear,.935),rear][k]
  if k==1 and i in (4,5,6):y+=9
  zz=z
  if i<4:
   zz+=[0,0,0,2,10,16,20,22,22,22][k]*(4-i)/4
  if i==0:xx=[0,.233,.49,.76,.93,1,.92,.72,.39,0][k]
  if i==12:xx=sin(pi*k/9)
  row.append(None if j==15 and i==8 else vert(skull(w*xx*s,y,zz),'head',f'head {i}/{j}'))
 H.append(row+[row[0]])
grid(H,[(7,9,14,16)],'skull',lambda i,j:(j/18,1-(headtable[i][-1]-18)/636))
cap('crown',H[-1][:-1],(skull(0,-6,155),'head'),1)
# neck, fanning out from its attachment behind the chin
nbase=hole(T,*cutneck)
# diagonal loop transitions from chest to jaw
N=[]
for i,(p,w,h,k) in enumerate([((-162,391,1198),98,80,.24),((-120,393,1198),78,76,.57),((-78,404,1195),61,56,.77)]):
 a=[]
 for j in range(12):
  t=j*pi/6
  a.append(vert(v(*p)+w*cos(t)*unit(v(-.25-i*.12,1,0))+h*sin(t)*unit(v(-.25-i*.1,-.06,1)),blend('chest','neck',k),'neck'))
 N.append(a)
strip('neck',align(nbase,N[0]),N[0],0,.4)
strip('neck',N[0],N[1],.4,.61);strip('neck',N[1],N[2],.61,.78)
# bridge loops of different density
def zipper(name,A,B,t,u):
 n,m=len(A),len(B)
 i=j=0
 while i<n or j<m:
  l=(i+1)/n;r=(j+1)/m
  if abs(l-r)<.00001:
   face(name,[A[i%n],A[(i+1)%n],B[(j+1)%m],B[j%m]],[(i/n,t),(l,t),(r,u),(j/m,u)]);i+=1;j+=1
  elif l<r:
   face(name,[A[i%n],A[(i+1)%n],B[j%m]],[(i/n,t),(l,t),(j/m,u)]);i+=1
  else:
   face(name,[A[i%n],B[(j+1)%m],B[j%m]],[(i/n,t),(r,u),(j/m,u)]);j+=1
def align2(a,b):
 return min([p[j:]+p[:j] for p in (a,a[::-1]) for j in range(len(p))],key=lambda q:sum(norm(V[q[round(i*len(a)/len(b))%len(a)]]-V[k])**2 for i,k in enumerate(b)))
zipper('neck',N[-1],align2(H[0][:-1],N[-1]),.78,1)

# Pinna. Nested, hand-drawn contours in the paint study; bowl and rising antihelix
# are modelled in relief. Outer span 620 mm.
outer=[(623,301),(653,219),(706,143),(773,81),(855,36),(944,18),(1024,31),(1093,73),(1144,137),(1170,224),(1175,308),(1155,404),(1118,495),(1066,574),(1006,639),(923,710),(839,790),(753,846),(674,843),(628,793),(633,727),(640,617),(676,484),(638,413)]
inner=[(720,303),(747,247),(794,196),(841,154),(895,121),(950,106),(1004,113),(1049,143),(1085,193),(1104,248),(1109,308),(1096,381),(1069,457),(1020,534),(961,596),(886,646),(800,716),(741,761),(689,758),(676,722),(677,678),(708,595),(756,488),(732,376)]
deep=[(798,322),(805,279),(840,229),(877,197),(915,173),(954,159),(985,165),(1018,189),(1046,227),(1062,273),(1064,313),(1055,360),(1032,421),(972,492),(907,556),(850,578),(796,621),(748,651),(712,651),(698,638),(704,617),(749,563),(803,477),(822,388)]
O=np.array(outer);I=np.array(inner);J=np.array(deep)
def earpt(x,y,d):return v(142+(x-623)*620/552,d,1000+(856-y)*.92)
def euv(pt):return ((pt[0]-616)/566,(860-pt[1])/850)
E=[];EP=[]
for i,(pts,depth) in enumerate([(mix(O,I,.87),171),(mix(O,I,.24),197),(O,251),(mix(O,I,.42),320),(mix(O,I,.76),308),(I,264),(J,222)]):
 a=[]
 for j,(x,y) in enumerate(pts):
  h=depth+([0,0,3,9,8,1,-6][i])*sin(j*.46)
  if i in (3,4,5):h+=max(0,cos((j-17)*.5))*16
  if i==6:h+=[40,15,1,-5,-9,-8,0,3,9,23,30,29,18,21,35,36,28,9,2,-6,-5,-4,10,11][j]
  a.append(vert(earpt(x,y,h),'ear',f'ear {i}/{j}'))
 E.append(a);EP.append(pts)
for l in range(len(E)-1):
 for j in range(24):
  if l in (1,2) and j in (21,22):continue
  k=(j+1)%24
  coords=[euv(EP[s][b]) for s,b in [(l,j),(l,k),(l+1,k),(l+1,j)]]
  face('earback' if l<2 else 'ear',[E[l][j],E[l][k],E[l+1][k],E[l+1][j]],coords)
# triangulate curved contour, raising the internal fold
def disk(name,a,pts,extra,w):
 # recursive split by artist-defined chords
 def rec(ids):
  if len(ids)==3:
   face(name,[a[i] for i in ids],[euv(pts[i]) for i in ids]);return
  l,r=next(((u,b) for u,b in extra if u in ids and b in ids and abs(ids.index(u)-ids.index(b)) not in (1,len(ids)-1)),(ids[0],ids[2]))
  j,k=sorted([ids.index(l),ids.index(r)])
  rec(ids[j:k+1]);rec(ids[k:]+ids[:j+1])
 rec(list(range(len(a))))
chords=[(0,10),(1,9),(2,8),(3,7),(4,6),(10,23),(11,23),(12,23),(12,22),(13,22),(14,22),(14,21),(15,21),(16,20),(17,19)]
disk('earback',E[0],EP[0],chords,'ear')
disk('ear',E[-1],J,chords,'ear')
ebase=[E[1][21],E[1][22],E[1][23],E[2][23],E[3][23],E[3][22],E[3][21],E[2][21]]
hb=hole(H,7,9,14,16)
strip('tragus',align(hb,ebase),ebase,0,1)

# Free leg. Inside radius is shortened on the flexor side of the knee.
hip=v(-297,376,433);knee=v(-522,723,663);ankle=v(-407,810,124)
legaxis=unit(knee-hip);shinaxis=unit(ankle-knee)
Bleg=unit(np.cross(legaxis,shinaxis))
def section(c,axis,side,w,h,n,wt,label,fn=None):
 r=unit(side-axis*(side@axis));s=np.cross(axis,r)
 a=[]
 for j in range(n):
  t=j*pi*2/n
  u,l=cos(t),sin(t)
  p=c+w*u*r+h*l*s
  if fn is not None:p=fn(p,u,l,j,r,s)
  a.append(vert(p,wt,label+'/%d'%j))
 return a
L=[];lt=[]
for i,(u,w,h) in enumerate([(.365,112,104),(.51,99,95),(.695,92,88),(.835,83,80)]):
 c=mix(hip,knee,u)
 a=section(c,legaxis,Bleg,w,h,12,blend('hips','legR',min(1,.38+u*1.3)),'thigh'+str(i))
 L.append(a);lt.append(u*.395)
for i,t in enumerate([.32,.53,.74]):
 w=[81,83,80][i]
 def kneecap(p,u,l,j,r,s):
  return p+s*max(l,0)**3*12
 L.append(section(knee+legaxis*(t-.53)*175+shinaxis*(t-.53)*200,unit(mix(legaxis,shinaxis,t)),Bleg,w,86,12,blend('legR','shinR',t),'knee'+str(i),kneecap));lt.append(.37+i*.045)
for i,(t,w,h) in enumerate([(.18,73,71),(.32,78,84),(.48,73,75),(.655,51,51),(.69,60,57),(.76,55,54),(.9,48,50),(1,53,55)]):
 L.append(section(mix(knee,ankle,t),shinaxis,Bleg,w,h,12,blend('shinR','footR',smooth((t-.84)/.22)),'shin'+str(i)))
 lt.append(.46+t*.54)
legbase=align2(hole(T,*cutleg),L[0])
zipper('leg',legbase,L[0],0,lt[0])
for i in range(len(L)-1):strip('leg',L[i],L[i+1],lt[i],lt[i+1])
# felt-wrapped slipper
footdir=unit(v(-.54,.84,0));right=unit(np.cross(footdir,Z))
S=[]
for i,(z,w,f,b,ofs) in enumerate([(91,65,105,62,8),(65,69,194,70,0),(37,77,237,75,0),(12,78,239,76,0),(0,68,227,65,0)]):
 a=[]
 for j in range(14):
  t=j*pi/7
  s=sin(t);q=cos(t)
  y=((f+b)*.5*np.sign(s)*abs(s)**.78+(f-b)*.5)
  x=w*(1+.15*s)*np.sign(q)*abs(q)**.69
  a.append(vert(ankle+v(0,0,z-124-min(z*.38,16)*max(0,s))+footdir*y+right*x,'footR','foot'+str(i)))
 S.append(a)
zipper('felt',align2(L[-1],S[0]),S[0],0,.23)
for i,t in enumerate([.23,.49,.73,.89]):strip('felt',S[i],S[i+1],t,[.49,.73,.89,1][i])
cap('sole',S[-1],(ankle-124*Z+footdir*64,'footR'),1)
# Shoulder, elbow ridge, wrist
shoulder=v(-490,500,1158);elbow=v(-676,855,867);wrist=v(-139,741,980)
ua=unit(elbow-shoulder);fa=unit(wrist-elbow);Bar=unit(np.cross(ua,fa))
A=[];at=[]
for i,(t,w,h) in enumerate([(.111,147,149),(.246,141,138),(.385,122,123),(.422,103,105),(.465,62,64),(.704,58,64),(.855,44,46)]):
 def shawl(p,u,l,j,r,s):
  if i<4:
   p+=unit(p-mix(shoulder,elbow,t))*(13*sin(j*2.78+i*.36)-8*cos(j*4.5))
   p+=ua*(max(0,l)*47+([0,27,7,39,9,64,5,4,29,-9,48,17][j] if i in (2,3) else 0))
  return p
 A.append(section(mix(shoulder,elbow,t),ua,Bar,w,h,12,blend('shoulderR','armR',min(1,t*2.1)),'sleeve'+str(i),shawl));at.append(t*.42)
for i,t in enumerate([.285,.55,.78]):
 A.append(section(elbow+(ua+fa)*(t-.5)*113,unit(mix(ua,fa,t)),Bar,47,51,12,blend('armR','foreR',t),'elbow'+str(i)));at.append(.393+i*.039)
for i,(t,w,h) in enumerate([(.15,59,58),(.285,55,56),(.49,42,45),(.73,30,33),(.93,29,26),(1,34,30)]):
 A.append(section(mix(elbow,wrist,t),fa,Bar,w,h,12,blend('foreR','handR',smooth((t-.94)/.16)),'fore'+str(i)));at.append(.47+t*.53)
Abase=align(hole(T,*cutarm),A[0])
strip('arm',Abase,A[0],0,at[0])
for i in range(len(A)-1):strip('arm',A[i],A[i+1],at[i],at[i+1])
# Rounded striking pad. The 'hush' finger comes out of the crown asymmetrically.
knob=v(-67,659,1071);tip=v(10,572,1217)
ha=unit(knob-wrist);hb=unit(np.cross(ha,D))
M=[]
for i,(t,w,h) in enumerate([(.21,41,40),(.435,56,55),(.73,76,70),(1,79,77),(1.26,69,66),(1.43,53,47),(1.5,26,23)]):
 M.append(section(mix(wrist,knob,t),unit(mix(fa,ha,min(1,1.65*t))),hb,w,h,10,'handR','knob'+str(i)))
zipper('hand',align2(A[-1],M[0]),M[0],0,.13)
for i in range(len(M)-1):strip('hand',M[i],M[i+1],[.13,.285,.47,.66,.805,.922][i],[.285,.47,.66,.805,.922,1][i])
# raised finger
fingerstart=mix(wrist,knob,1.5)
G=[]
for i,(t,w) in enumerate([(.21,17),(.425,14),(.55,15),(.77,12),(.91,12),(1,9)]):
 p=mix(fingerstart,tip,t)+sin(t*pi)*v(-4,5,3)
 G.append(section(p,unit(tip-fingerstart),hb,w,w*.88,7,blend('handR','fingersR',smooth(t*3)),'finger'+str(i)))
zipper('finger',align2(M[-1],G[0]),G[0],0,.16)
for i in range(len(G)-1):strip('finger',G[i],G[i+1],[.16,.4,.53,.76,.91][i],[.4,.53,.76,.91,1][i])
cap('nail',G[-1],(tip+unit(tip-fingerstart)*7,'fingersR'),1)
# trailing woven folds. The cloth is carved into the left silhouette of the torso.
Q=[]
for i,(x,d,z,w,h) in enumerate([(-735,353,803,126,72),(-788,367,729,124,68),(-827,333,629,126,63),(-868,351,489,119,52),(-877,354,336,108,43),(-892,365,201,97,42)]):
 a=[]
 for j in range(10):
  t=j*pi/5
  p=v(x,d,z)+w*cos(t)*unit(v(.17,1,0))+sin(t)*h*unit(v(-1,0,.56-i*.17))
  p+=v(12*sin(2.8*j+.44*i),0,23*sin(2*t+1))
  if i==5:p[2]+=[13,48,2,31,-19,18,0,24,-5,39][j]
  a.append(vert(p,'cloth','drape'+str(i)))
 Q.append(a)
strip('cloth',align(hole(T,*cutfold),Q[0]),Q[0],0,.18)
for i in range(5):strip('cloth',Q[i],Q[i+1],.18+i*.164,.344+i*.164)
cap('hem',Q[-1],(v(-903,345,132),'cloth'),1)

# Re-space the compressed (inside) wedges of each flexure.
def bend(rings,c,upper,lower,side,start,stop,ts,rs):
 tangent=unit(upper+lower);out=unit(upper-lower)
 for i in range(start,stop):
  for j,idx in enumerate(rings[i]):
   f=max(0,-sin(j*pi/6))
   if f<.1:continue
   q=V[idx]-c
   l=mix(q@tangent,ts[i-start],f**.68)
   h=mix(q@out,-rs[i-start],f)
   V[idx]=c+l*tangent+h*out+side*(q@side)
bend(L,knee,legaxis,shinaxis,Bleg,1,9,[-81,-55,-39,-24,-9,9,28,58],[242,196,155,128,111,124,156,220])
bend(A,elbow,ua,fa,Bar,5,12,[-58,-37,-22,-5,10,26,56],[148,112,85,74,82,109,159])
# soften shoulder and hip attachments into the parent surface
def relax(ids,f=.36):
  nd=defaultdict(set)
  for tri in F:
   for i in tri:nd[i].update(tri)
  p={k:mix(V[k],np.mean([V[j] for j in nd[k] if j!=k],0),f) for k in ids if k is not None}
  for i,a in p.items():V[i]=a
for i in range(2):
 relax(nbase+legbase+Abase+hole(T,*cutfold),.36)
 relax(N[0]+hole(H,7,9,14,16)+ebase+Q[0]+Q[1]+A[0]+L[0]+L[3]+L[4]+L[5]+L[6]+L[7],.22)
relax(A[5]+A[6]+A[7]+A[8]+A[9]+A[10]+M[0]+M[1]+M[-1],.21)
for j in range(24):
 if j in (0,10,11,12,23):V[E[-1][j]][1]+=23
 if j in (18,19,20):V[E[-1][j]][1]-=11
# carry the blanket over the scapula
for i in [0,1,2]:
 for j in [3,4,5,6,7,8]:
  V[A[i][j]]+=v(-14,0,1)*sin((j-2)*pi/7)+Z*[64,39,9][i]*sin((j-2)*pi/7)
for i in range(6):
 for j,k in enumerate(Q[i]):
  V[k]+=v(22,9,25)
  if 2<=i<4:
   V[k]+=v(-24,0,14)*cos(j*pi*.8+i*.15)
V[names.index('hem tip')]+=v(32,15,33)
for i,wt in enumerate([.26,.435,.629,.684,.8,.94]):
 for k in A[i]:W[k]=blend('shoulderR','armR',wt)
relax(A[1]+A[2]+A[3]+A[4],.38)
for k in A[4]: V[k]+=25*ua
W[T[9][1]]=blend('cloth','shoulderR',.22)
W[T[9][2]]=blend('cloth','shoulderR',.39)
for k in [T[11][1],T[10][1],T[12][1]]:
 W[k]=blend('root','shoulderR',.25)
# A thumb, flattened at the end by long use. Excise the metacarpal patch.
excise={k for i in range(3,5) for k in M[i][5:8]+M[i+1][5:8]}
for j in range(len(F)-1,-1,-1):
 if tags[j]=='hand' and set(F[j])<=excise:
  del tags[j],F[j],UV[j]
thumb=hole(M,3,5,5,7)
thumbloops=[]
for i,(x,y,z,w,r) in enumerate([(19,677,1072,24,(.9,.1,.4)),(34,683,1092,20,(.45,.11,.8)),(37,682,1118,17,(-.12,0,1)),(30,677,1135,13,(-.31,-.23,.88))]):
 thumbloops.append(section(v(x,y,z),unit(v(*r)),D,w,w*.88,8,'handR','thumb'+str(i)))
strip('thumb',align(thumb,thumbloops[0]),thumbloops[0],0,.26)
for i in range(3):strip('thumb',thumbloops[i],thumbloops[i+1],[.26,.55,.8][i],[.55,.8,1][i])
cap('pad',thumbloops[3],(v(25,673,1144),'handR'),1)
V[T[9][9]][1]=160
for i in (15,16,17,18,19,20,21):V[E[0][i]][1]+=5
