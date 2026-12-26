"""Hand placed cross sections and shared edge loops. Atlas coordinates in pixels, top left origin."""
from control import *
from collections import Counter,defaultdict
def blend(a,b,x):return {a:1-x,b:x}
def section(j,n,p=.77):
 a=2*pi*j/n
 return np.sign(sin(a))*abs(sin(a))**p,-np.sign(cos(a))*abs(cos(a))**p
class Skin:
 def __init__(m):
  m.P=[];m.W=[];m.F=[];m.U=[];m.tags=[]
  m.tag='coat'
 def pt(m,p,w):
  w={w:1} if isinstance(w,str) else w
  wh=sorted(((k,float(x)) for k,x in w.items() if x>1.e-6),key=lambda xx:-xx[1])[:4]
  m.P.append(p);m.W.append({k:x/sum(v for _,v in wh) for k,x in wh})
  return len(m.P)-1
 def face(m,ids,uv):
  if len(ids)==4:
   # prefer shorter diagonals
   a,b,c,d=[m.P[j] for j in ids]
   if (a-c)@(a-c)>(b-d)@(b-d):ids=ids[1:]+ids[:1];uv=uv[1:]+uv[:1]
  for i in range(1,len(ids)-1):
   f=[ids[0],ids[i],ids[i+1]]
   if len(set(f))<3:continue
   m.F.append(f);m.U.append([uv[0],uv[i],uv[i+1]]);m.tags.append(m.tag)
 def band(m,a,b,x,w,y,v,start=0,skip=(),count=None):
  n=len(a)
  for i in range(n if count is None else count):
   j=(start+i)%n;k=(j+1)%n
   if j in skip:continue
   r=x+w*i/(n if count is None else count);s=x+w*(i+1)/(n if count is None else count)
   m.face([a[j],a[k],b[k],b[j]],[(r,y),(s,y),(s,v),(r,v)])
 def cap(m,a,rect,center=None,w=None):
  x,y,r,h=rect
  if center is None:center=np.mean([m.P[j] for j in a],0)
  i=m.pt(center,w or m.W[a[0]])
  uv=[(x+r*(1+sin(2*pi*j/len(a)))/2,y+h*(1+cos(2*pi*j/len(a)))/2) for j in range(len(a))]
  for j in range(len(a)):m.face([a[j-1],a[j],i],[uv[j-1],uv[j],(x+r/2,y+h/2)])
 def finish(m):
  m.P=np.array(m.P);m.F=np.array(m.F);m.U=np.asarray(m.U,float)
  m.weights=np.array([[row.get(k,0) for k in Bones] for row in m.W])
  E=Counter(tuple(sorted((i,j))) for f in m.F for i,j in zip(f,np.roll(f,1)))
  bad=[e for e,v in E.items() if v!=2];print(len(m.P),len(m.F),Counter(m.tags),'boundary',len(bad),bad[:8])
  print('short',sorted([(round(np.linalg.norm(m.P[i]-m.P[j]),5),int(i),int(j)) for i,j in E])[:6])
  return m
 def pose(m,f):
  if not f:return m.P
  return np.einsum('ijk,ik->ij',(m.weights@f.skin().reshape(len(Bones),12)).reshape(-1,3,4),np.c_[m.P,np.ones(len(m.P))])
# z / halfwidth / front / back / v
bodycuts=[
(2.435,.215,.153,.155,278),(2.575,.191,.138,.137,253),(2.660,.188,.128,.134,238),
(2.744,.198,.135,.135,222),(2.970,.233,.151,.153,181),(3.183,.270,.169,.165,142),
(3.344,.273,.181,.168,111),(3.456,.297,.177,.158,91),(3.608,.341,.161,.149,63),
(3.746,.385,.145,.136,39),(3.766,.163,.122,.11,29),(3.787,.116,.106,.096,24),
(3.900,.124,.115,.109,11),(3.920,.116,.109,.101,6)]
def body(m):
 T=[]
 for i,(z,w,d,b,y) in enumerate(bodycuts):
  a=[]
  for j in range(24):
   u,v=section(j,24,.78 if i!=9 else .6);x=u*w;yy=v*(d if v<0 else b)
   zz=z
   if i==9:zz+=.044*abs(u)**5
   if i==8:zz+=.01*abs(u)
   if i>=11:zz+=.021*v
   if i==7:x*=1-.15*abs(u)**6
   if i>=12:yy+=.007
   if j==0 and i<11:yy-=.006
   wt=blend('hips','spine',smooth((z-2.48)/.4)) if i<4 else blend('spine','chest',smooth((z-2.94)/.47))
   if 7<=i<=10 and abs(x)>.095:
    q=smooth((abs(x)-.095)/.24)*[.28,.63,.86,.26][i-7];k='L' if x>0 else 'R'
    wt={'chest':1-q,'shoulder'+k:q*.79,'arm'+k:q*.21}
   if i>=11:wt=blend('chest','neck',smooth((z-3.77)/.17))
   a.append(m.pt(V(x,yy,zz),wt) if not (i==8 and j in [5,6,7,17,18,19]) else None)
  if i:m.band(T[-1],a,224,444,bodycuts[i-1][4],y,12,skip=[4,5,6,7,16,17,18,19] if i in (8,9) else ())
  T.append(a)
 for k,s in sides.items():
  # inside, front, outside, back of the armhole
  opening=[T[7][(j*s)%24] for j in (8,7,6,5,4)]+[T[8][4*s]]+[T[9][(j*s)%24] for j in (4,5,6,7,8)]+[T[8][8*s]]
  sleeve(m,k,s,opening[2:]+opening[:2])
 head(m,T[-1]);tails(m,T[0])
# One continuous turn under the hem and up through the lining, with separate vents fore and aft.
skirt=[(2.435,.215,.153,.155,288,805),(2.303,.247,.176,.180,315,790),(2.144,.267,.196,.198,346,775),(1.947,.282,.217,.218,389,759),(1.736,.300,.239,.236,435,741),(1.519,.327,.263,.261,483,725),(1.262,.351,.288,.285,539,705),(.879,.399,.330,.325,638,678),(.838,.410,.335,.33,660,670)]
def tails(m,top):
 m.tag='tails'
 rings={}
 for inside in [False,True]:
  for l,(z,w,d,b,u,v) in enumerate(skirt):
   for k,s in sides.items():
    row=[]
    for j in range(13):
     shared=(j==0 and l<=2 or j==12 and l<=4)
     if not l and not inside:i=top[j*s]
     elif k=='L' and shared:i=rings[inside,l,'R'][j]
     else:
      front=max(0,(2.144-z)/1.306)
      back=max(0,(1.736-z)/.898)
      frac=j/12
      a=(j+front*1.96*(1-frac)**3-back*.47*frac**3)
      xx,yy=section(a,24,.81)
      off=.022 if inside else 0.
      fold=smooth((2.45-z)/.98)
      crease=fold*np.array([0,-.012,.007,-.008,.019,-.029,.004,-.023,.017,-.008,.018,-.005,0])[j]
      x=(w-off+crease)*xx
      y=((d if yy<0 else b)-off+crease)*yy
      zz=z+fold*(.195*(1-frac)**6-.083*frac+.012*(j%3==1))
      if inside:zz-=.026*max(0,1-l*.5);zz+=.012*(l==8)
      if shared:x=0
      a='coat'+('F' if j<=6 else 'B');q=smooth((abs(frac-.5)-.02)/.31)
      wt={}
      for name,pct in [('coat'+k,1-q),(a,q)]:
       t=smooth((1.87-z)/.56);u1=smooth((2.435-z)/.222)
       wt[name]=pct*(1-t)*u1;wt[name+'2']=pct*t*u1
      wt['hips']=1-smooth((2.435-z)/.222)
      i=m.pt(V(s*x,y,zz),wt)
     row.append(i)
    rings[inside,l,k]=row
    if l:
     x=224 if s<0 else 451
     m.band(rings[inside,l-1,k],row,x,217,skirt[l-1][5 if inside else 4],v if inside else u,count=12)
 for k,s in sides.items():
  x=224 if s<0 else 451
  # hem returns, inside atlas allocated separately
  m.band(rings[False,8,k],rings[True,8,k],x,217,660,662,count=12)
  for idx,j in enumerate((0,12)):
   a=[rings[False,l,k][j] for l in range(2 if not j else 4,9)]
   b=[rings[True,l,k][j] for l in range(2 if not j else 4,9)]
   m.band(a,b,120+idx*49,39,967+(s+1)*8,972+(s+1)*8,count=len(a)-1)
 bridge=m.pt(V(0,0,2.253),'hips')
 for k,s in sides.items():
  row=rings[True,0,k]+[bridge]
  leg(m,k,s,row)
# Cross-sections running down the calf, over the break of the boot and into the squared-off last
legcuts=[(2.223,.111,.079,-.002,.098,.103,295),(2.124,.121,.088,-.007,.102,.111,318),
(1.859,.126,.086,-.013,.102,.105,359),(1.532,.126,.074,-.022,.081,.085,410),
(1.343,.126,.067,-.029,.068,.070,440),(1.284,.126,.072,-.030,.076,.069,451),
(1.241,.126,.067,-.031,.081,.065,460),(1.194,.126,.065,-.029,.071,.064,470),
(1.128,.126,.071,-.027,.071,.081,482),(.913,.126,.069,-.016,.066,.086,518),
(.535,.126,.05,-.008,.053,.057,576),(.392,.126,.049,-.002,.051,.064,597),
(.411,.126,.066,-.002,.075,.079,601),(.345,.126,.063,-.002,.069,.074,612),
(.196,.126,.059,0,.066,.071,631),(.151,.126,.069,-.005,.104,.082,639),
(.103,.126,.081,-.065,.207,.153,649),(.082,.126,.084,-.084,.218,.177,654),
(.045,.126,.088,-.091,.219,.19,661),(.006,.126,.084,-.091,.217,.188,670)]
def leg(m,k,s,a):
 m.tag='legs';x=678 if s<0 else 854
 for i,(z,xx,w,y,d,b,v) in enumerate(legcuts):
  row=[]
  for j in range(14):
   # ring begins at front inner seam, side vertex 6, back 11, inseam 13
   u,l=section(j-2.5,14,.46 if i>14 else .82)
   if i<2:
    a0=(j-2.5)*pi/7
    u,l=sin(a0),-cos(a0)
   px=xx+w*u;py=y+(d if l<0 else b)*l;pz=z
   if i==0:pz+=.051*max(u,0);pz-=.044*max(-u,0)
   if i in [5,7,8,11,12]:pz+=.021*u+.013*l
   if i>=16:
    px+=-.012*max(-l,0)
    pz-=max(0,-l)*[.014,.014,.008,.006][i-16]
    if i==19 and l>0:pz=0
    if i==19 and abs(l)<.46:pz=.023
   wt=blend('hips','leg'+k,smooth((2.355-z)/.313)) if i<3 else blend('leg'+k,'shin'+k,smooth((1.39-z)/.28))
   if z<.65:wt=blend('shin'+k,'foot'+k,smooth((.255-z)/.127))
   row.append(m.pt(V(s*px,py,pz),wt))
  m.band(a,row,x,164,274 if i==0 else legcuts[i-1][-1],v,13)
  a=row
 m.cap(a,(118,844+(s+1)*30,93,48),w='foot'+k)
sleevecuts=[(.094,.102,.114,715),(.174,.095,.103,730),(.419,.081,.089,778),(.625,.070,.081,819),(.669,.066,.072,837),(.765,.059,.065,850),(.858,.063,.069,863),(.971,.074,.080,882),(1.142,.067,.068,928),(1.305,.058,.063,951),(1.262,.09,.089,967),(1.406,.075,.078,993),(1.444,.074,.073,1004),(1.453,.042,.054,1015)]
def sleeve(m,k,s,a):
 m.tag='sleeve';x=678 if s<0 else 854
 U,E,H='arm'+k,'fore'+k,'hand'+k
 A=B(U);Q=Ry(-20*s);D=Q@-Z;out=Q@(X*s)
 for i,(d,r,b,v) in enumerate(sleevecuts):
  if i==3:continue
  row=[]
  for j in range(12):
   u,l=section(j-3,12,.68)
   dd=d
   if i in [0,1]:dd+=(-.081 if i==0 else -.025)*u
   if i in [4,6]:dd+=.017*u-.017*l
   if i in [9,10]:dd-=.064*max(u,0)**3
   if i in [11,12]:dd+=.019*u
   pt=A+D*dd+out*r*u+Y*b*l
   if i<2:
    w0=m.P[a[j]]
    if i==0:
     if u>.48:pt=V(s*(.458-.01*abs(l)),b*l,3.795-.039*abs(l)-.062*(1-u))
     elif u<-.48:pt=lerp(w0,A+D*.24+out*.083*u+Y*.098*l,.39)
     else:pt=lerp(w0,A+D*.19+out*.102*u+Y*.115*l,.39)
    elif u<-.48:pt=lerp(w0,A+D*.30+out*.088*u+Y*.098*l,.54)
   wt=blend('shoulder'+k,U,.57 if i==0 else .93) if i<2 else blend(U,E,smooth((d-.535)/.454))
   if i>=12:wt=blend(E,H,.18 if i==12 else .50)
   row.append(m.pt(pt,wt))
  m.band(a,row,x,164,682 if not i else sleevecuts[2 if i==4 else i-1][-1],v,0)
  a=row
 palm(m,k,s,a)
def palm(m,k,s,a):
 m.tag='hands'
 W=B('hand'+k);Q=Ry(-s*20);D=Q@-Z;A=Q@(s*X);F=-Y
 def p(t,x,y):return W+D*t+A*x+F*y
 x=224 if s<0 else 451
 H='hand'+k;T='thumb'+k;G='fingers'+k
 rings=[]
 for i,(d,w,b,v) in enumerate([(.018,.036,.053,827),(.055,.042,.067,842),(.122,.04,.084,863),(.165,.034,.086,882),(.19,.027,.085,894)]):
  if i==3:continue
  row=[]
  for j in range(12):
   u,l=section(j-3,12,.8)
   a1=-l*b;xx=w*u;dd=d
   if i>1:
    a1=b*np.array([0,.49,.87,1.06,.89,.5,0,-.5,-.91,-1.06,-.88,-.49])[j]
    xx=w*np.array([-1,-.94,-.72,0,.75,1,1,.95,.76,0,-.69,-.89])[j]
    if i==4:dd-=.006*max(0,l)
   if i in (1,2) and j==2:xx-=.017
   wt=blend('fore'+k,H,.77) if not i else H
   if i==4:wt=blend(H,G,.29)
   row.append(m.pt(p(dd,xx,a1),wt))
  m.band(a,row,x,217,815 if not i else rings[-1][1],v,9,skip=(1,2) if i==2 else ())
  rings.append((row,v));a=row
 # four knuckles, divided webs and shared side edges
 web=[a[3]]+[m.pt(p(.181-.007*i,0,.042*(1-i)),blend(H,G,.24)) for i in range(3)]+[a[9]]
 for i in range(5):
  thumb=i==4
  if thumb:
   b=rings[1][0];c=rings[2][0];last=[b[1],b[2],b[3],c[3],c[2],c[1]]
  else:last=[a[4+i],a[5+i],web[i+1],a[(1-i)%12],a[(2-i)%12],web[i]]
  prev=904;xx=x+45*i
  for j,(d,off,h,v) in enumerate([(.033,-.002,.016,918),(.091,-.009,.017,943),(.135,-.023,.015,963),(.205,-.055,.013,990),(.235,-.079,.009,1001)]):
   row=[]
   for r in range(6):
    ax=cos(pi*(r+.5)/3);ay=-sin(pi*(r+.5)/3)
    if thumb:
     t=[.104,.146,.181,.219,.231][j];out=[-.077,-.088,-.09,-.105,-.110][j];cf=[.071,.083,.091,.091,.087][j]
     # section plane transitions from the aperture to the proximal phalanx
     ah=cos(pi*(r-1)/3);bh=sin(pi*(r-1)/3)
     pt=p(t-.7*ah*h,out-.96*ah*h,cf+bh*h*1.23);wt=blend(H,T,.74 if j==0 else 1.)
    else:
     fac=[.98,1,.94,.76][i]
     pt=p(.19-.014*(i==3)+d*fac+ax*h*(.14*j),off*fac+ax*h*1.11,(1.5-i)*(.041+.003*j)+ay*h)
     wt=blend(H,G,.83 if j==0 else 1.)
    row.append(m.pt(pt,wt))
   m.band(last,row,xx,36,prev,v);prev=v;last=row
  # terminals
  m.face(last,[(xx+17+6*cos(r*pi/3),1014+4*sin(r*pi/3)) for r in range(6)])
# Contours digitised against portrait.png in front and profile.
# image row, temples, brow centre/profile, bridge/tip, cheek plane, occiput
hc=[(858,148,965,965,1098,1280),(839,123,927,927,1097,1283),(805,142,927,927,1077,1286),
(746,168,939,939,1052,1293),(695,172,928,928,1045,1312),(670,175,918,918,1042,1321),
(639,174,918,918,1045,1341),(601,172,915,914,1048,1364),(592,171,915,847,1050,1371),
(563,169,912,850,1052,1393),(520,172,915,863,1050,1411),(458,181,920,876,1044,1434),
(420,178,925,890,1054,1442),(383,179,926,904,1061,1457),(350,186,901,895,1043,1447),
(323,194,909,909,1040,1440),(272,221,930,930,1034,1464),(202,237,977,977,1059,1446),
(148,220,1022,1022,1075,1450),(101,187,1070,1070,1120,1408),(58,128,1133,1133,1170,1385),(27,67,1201,1201,1244,1358)]
def head(m,neck):
 m.tag='head';a=neck
 # 24 to 28 transition under the jaw
 for i,(z,w,cy,d,uv) in enumerate([(3.93,.078,0,.075,257)]):
  row=[]
  for j in range(24):
   xx,yy=section(j,24)
   row.append(m.pt(V(xx*w,yy*d+cy,z+.017*yy),blend('neck','head',.1+.44*i)))
  m.band(a,row,678,340,264,257,12)
  a=row
 for i,(py,wide,base,nose,cheek,rear) in enumerate(hc):
  if i in (6,12):continue
  y=245-(858-py)*.275
  row=[]
  for j in range(28):
   s=1 if j<=14 else -1;u=min(j,28-j)
   nosed=8<=i<=13
   if u<=7:
    xx=wide*np.array([0,.089,.193,.29,.47,.674,.832,.94])[u]
    yy=lerp(base,cheek,[0,.014,.042,.082,.124,.29,.57,1][u])
    if nosed:
     yy-= (base-nose)*[1,.78,.24,.055,0,0,0,0][u]
     if u==2 and i in (9,10):yy-=16
    if i in (12,13) and u in (3,4,5):yy+=14
    if i in (10,11) and u in (4,5,6):yy-=12
    if i<5 and u>4:xx-=16*(5-i)/5
   else:
    xx=wide*[1,.969,.928,.836,.63,.35,0][u-8]
    yy=lerp(cheek,rear,[.22,.39,.47,.68,.843,.966,1][u-8])
   zz=py
   if i<5:
    f=smooth((u-2)/7)*(1-i/5)
    zz-=90*f
    if i==0:yy=lerp(975,1310,(1-cos(pi*u/14))/2);xx=129*sin(pi*u/14)
   if 9<=i<=14 and u in (8,9,10):
    ear=[.16,.57,.87,1,1,.84][i-9]
    yy=[1145,1198,1255][u-8];xx=wide+ear*[7,54,27][u-8]
   if i>=15:
    h=smooth((py-62)/107)
    zz+=h*(17 if u==0 else -11 if u in (3,4) else 0)
    if u>=7:
     yy+=7*(i%2);zz-=(i%2)*25
     xx*=1.0 if i%2==0 else .92
   pt=V(xx*s*.000599,(yy-1186)*.000585,4.405-zz*.000599)
   if i==0:pt[2]=3.926+.03*smooth(u/8)
   if i==1:pt[2]=3.937+.029*smooth((u-1)/7)
   if i==2:pt[2]=3.944+.032*smooth((u-1)/7)
   if i==3:pt[2]=3.962+.028*smooth((u-1)/7)
   if i==4:pt[2]=3.987+.011*smooth((u-1)/7)
   if i==5:pt[2]=4.006+.007*smooth(u/6)
   if i==7:pt[2]=4.036
   if i==8:pt[2]=4.05
   row.append(m.pt(pt,'head'))
  if i==0:
   # join under the chin, with extra poles at temples
   p=q=0
   while p<24 or q<28:
    r=(p+1)/24;t=(q+1)/28
    if abs(r-t)<.0001:
     m.face([a[(12+p)%24],a[(13+p)%24],row[(15+q)%28],row[(14+q)%28]],[(678+p*340/24,257),(678+r*340,257),(678+t*340,245),(678+q*340/28,245)])
     p+=1;q+=1
    elif r<t:
     m.face([a[(12+p)%24],a[(13+p)%24],row[(14+q)%28]],[(678+p*340/24,257),(678+r*340,257),(678+q*340/28,245)]);p+=1
    else:
     m.face([a[(12+p)%24],row[(15+q)%28],row[(14+q)%28]],[(678+p*340/24,257),(678+t*340,245),(678+q*340/28,245)]);q+=1
  else:m.band(a,row,678,340,prev,y,14)
  prev=y;a=row
 m.cap(a,(119,768,89,61),V(-.016,.052,4.40),'head')
def extras(m,rule=False):
 if not rule:
  m.tag='plumb'
  for i,(z,r,y) in enumerate([(0,.009,630),(-.558,.009,688),(-.58,.021,695),(-.599,.019,700),(-.668,.051,719),(-.793,.007,752)]):
   row=[]
   for j in range(6):
    u,v=section(j,6,1)
    row.append(m.pt(B('bob1')+V(u*r,v*r,z),'bob1' if i<2 else 'bob2'))
   if i:m.band(a,row,118,95,prev,y,3)
   else:
    anchor=[m.pt(B('bob1')+V(.013*sin(j*pi/3),.112,.031+.011*cos(j*pi/3)),'chest') for j in range(6)]
    m.band(anchor,row,118,95,629,634,3)
    y=634
    m.face(anchor,[(198+4*cos(j*pi/3),1009+4*sin(j*pi/3)) for j in range(6)])
   a=row;prev=y
  m.face(row,[(180+4*cos(j*pi/3),1009+4*sin(j*pi/3)) for j in range(6)])
 name='ruler' if rule else 'staff';m.tag=name
 # A continuous bevel and recesses carved into the right edge of the limestone.
 D=.03 if rule else .048
 L=6.4 if rule else 2.9
 cuts=[(0,.006),(.024,0)]
 if not rule:
  for i in range(7):
   z=.216+i*.39
   cuts.extend([(z,0),(z+.014,.035),(z+.094,.035),(z+.109,0)])
 cuts.extend([(L-.032,0),(L,.009)])
 for i,(z,off) in enumerate(cuts):
  x,w,h=(6,101,1009) if rule else (117,97,588)
  y=6+(1-z/L)*h
  row=[]
  for j,(a1,b1) in enumerate([(-.100,-D),(.106,-D),(.120,-D+.014),(.120,D-.014),(.106,D),(-.100,D),(-.12,D-.014),(-.12,-D+.014)]):
   if not rule and j not in [0,1,4,5]:continue
   if not rule:a1= .12 if a1>0 else -.12
   xx=a1-(off if a1>0 else 0)
   if not rule and b1<0:
    # Carve an inset to match the fall of the coat on the back
    b1=np.interp(z,[0,.256,.56,1.13,1.38,1.6,1.76,2.1,2.9],[.273,.224,.16,.182,.185,.173,.196,.218,.218])-.278
   row.append(m.pt(B(name)+V(xx,b1,z),name))
  if i:
   for j,(f,g) in enumerate(zip([0,.35,.385,.46,.50,.85,.89,.96],[.35,.385,.46,.50,.85,.89,.96,1])):
    if not rule:
     if j>=4:break
     f,g=[0,.35,.50,.85,1][j:j+2]
    l=(j+1)%len(row)
    m.face([a[j],a[l],row[l],row[j]],[(x+f*w,prev),(x+g*w,prev),(x+g*w,y),(x+f*w,y)])
  else:last=row
  a=row;prev=y
 for i,r in enumerate([last,row]):
  x=165 if rule else 118;y=603+i*13
  m.face(r,[(x+19*(1+(m.P[t][0]-B(name)[0])/.12),y+1.85*(1+((m.P[t][1]-B(name)[1])/D if rule else np.sign(m.P[t][1]-B(name)[1])))) for t in r])
def build():
 m=Skin();body(m);extras(m)
 r=Skin();extras(r,True)
 return m.finish(),r.finish()
if __name__=='__main__':build()
