def station():
 # Stonework changes course depth as it rises to the cantilever
 def base(z,offset):
  arr=[]
  for i in range(4):
   w,d=(4.53,4.03) if i%2==0 else (4.03,4.53)
   arr.extend([loc(i,-w+.795,d,z),loc(i,w-.795,d,z),loc(i,w-.18,d+offset,z),loc(i,w+offset,d-.18,z)])
  return arr
 A=base(-1.005,.065);B=base(.02,.075);C=base(2.99,.046);D=base(4.89,.10)
 for i in range(4):
  w,d=(4.53,4.03) if i%2==0 else (4.03,4.53)
  for s in [-1,1]:
   l,r=sorted([0,s*(w-.795)])
   wall(i,l,r,d,-1.005,.02,'rock',uv=(0,.02,1,.62))
   holes=[]
   if i==0:
    if s<0:holes.append(fen(i,-1.60,d,1.28,1.93,2.41,'door',.181))
    else:holes.append(fen(i,1.70,d,2.20,2.16,1.34,'gold',.16))
   elif i in (1,3):holes.append(fen(i,1.8*s,d,2.20,2.16,1.34,'pine' if s<0 else 'berry',.16))
   wall(i,l,r,d,.02,2.99,'stone',holes,(0 if s<0 else 1,.0,1 if s<0 else .0,1))
   wall(i,l,r,d,2.99,4.89,'rock',uv=(1 if s<0 else 0,0,0 if s<0 else 1,1))
  for j in range(3):
   k=4*i+1+j
   for p,q in [(A,B),(B,C),(C,D)]:
    face([p[k],p[(k+1)%16],q[(k+1)%16],q[k]],'stone',(j/3,0,(j+1)/3,1))
 slab(-1.60,-4.45,-.12,2.10,.8,.24,'stack','stone',.10)
 for s in [-1,1]:
  beam((s*3.2,-4.046,3.62),(s*3.2,-4.766,4.91),.325,.30,'wood',6,None,1.12)
 # underside and moulded drifts of the landing. Flat running boards at 5.38
 R=[(-.87,-1),(-3/5.17,-1),(0,-1),(3/5.17,-1),(.87,-1),(.983,-.97),(1,-.87),(1,-.55),(1,0),(1,.55),(1,.87),(.983,.97),(.87,1),(3/5.17,1),(0,1),(-3/5.17,1),(-.87,1),(-.983,.97),(-1,.87),(-1,.55),(-1,0),(-1,-.55),(-1,-.87),(-.983,-.97)]
 def ledge(w,d,z,amp=0):
  return [(w*a,d*b,z+amp*(.55*sin(j*1.54)+.6*cos(j*2.8))) for j,(a,b) in enumerate(R)]
 E=ledge(5.19,4.69,4.92)
 def quadrant(p):
  a=len(p)//4
  for j in range(4):yield [p[k%len(p)] for k in range(j*a,(j+1)*a+1)]
 for a,b in zip(quadrant(D),quadrant(E)):
  for j in range(4):
   sub=[(0,4),(4,5),(5,6),(6,6)][j]
   strip=b[sub[0]:sub[1]+1]
   for k in range(len(strip)-1):
    face([a[j],strip[k+1],strip[k]],'log',[(0,0),(.9,1),(.9,0)])
   face([a[j],a[j+1],strip[-1]],'log',[(0,0),(1,0),(.9,.85)])
 levels=[E,ledge(5.275,4.775,4.968),ledge(5.28,4.78,5.095),ledge(5.29,4.79,5.112,.095),ledge(5.327,4.82,5.244,.069),ledge(5.17,4.65,5.33)]
 loft(levels,['dark','wood',('lip',(0,.015,.81,.25)),('lip',(0,.14,.81,.57)),('lip',(0,.57,.81,.98))])
 # Snow landing enclosing timber catwalk and the two load-bearing side walls
 P=levels[-1]
 for i in [0,2]:
  for s in [-1,1]:
   a,b=sorted([0,3*s])
   face([loc(i,a,4.65,5.33),loc(i,b,4.65,5.33),loc(i,b,4.50,5.38),loc(i,a,4.50,5.38)],'snow')
 for i in [1,3]:
  off=3 if i==1 else 15
  out=[P[k%24] for k in range(off,off+11)]
  inside=[loc(i,x,y,5.33) for x,y in [(4.65,3),(3.1,3),(3.1,3.52),(-3.1,3.52),(-3.1,3),(-4.65,3)]]
  # Each side split in two matching panels
  for j in range(2):
   p=out[j*5:j*5+6]+(inside[1:3]+[loc(i,0,3.52,5.33)] if j else [loc(i,0,3.52,5.33)]+inside[3:5])
   # break long shelf into two UV lengths
   j0=min(z[1] for z in p);sgn=1 if j0>=-.1 else -1
   for k in range(2):
    a=sgn*2.325*k;b=sgn*2.325*(k+1)
    def cut(q,y,mode):
     w=[]
     for x,z in pairs(q):
      if mode*(x[1]-y)>=0:w.append(x)
      if (x[1]-y)*(z[1]-y)<0:w.append(inter(x,z,(y-x[1])/(z[1]-x[1])))
     return w
    pp=cut(cut(p,a,sgn),b,-sgn)
    poly(pp,'snow' if i==3 else 'snowblue',boxproj(pp))
 for a,b in [(-3,0),(0,3)]:
  for j in range(5):
   l=-4.5+j*1.8
   face([(a,l,5.38),(b,l,5.38),(b,l+1.8,5.38),(a,l+1.8,5.38)],'log',((j%2),0,1-j%2,1))
 # Recessed timber panels share their boundaries with the architraves
 for i in [1,3]:
  for j in range(2):
   for u,v in [(-2.74,0),(0,2.74)]:
    wall((i+2)%4,u,v,-3,[5.38,6.92][j],[6.92,8.57][j],'log')
  U=[-3.1,-3.036,-2.781,-2.735,-.20,-.14,.14,.2,2.735,2.781,3.036,3.1]
  Z=[5.33,5.43,5.65,5.73,8.84,8.895,9.153,9.217,9.55]
  def relief(j,k):
   d=3.52
   if k in [1,2,5,6]:d+=.16
   elif j in [1,2,5,6,9,10] and k>0:d+=.123
   return loc(i,U[j],d,Z[k])
  for j in range(len(U)-1):
   for k in range(len(Z)-1):
    q=[relief(j,k),relief(j+1,k),relief(j+1,k+1),relief(j,k+1)]
    if k in (1,5):face(q,'wood' if j in [3,7] else 'carve')
    elif k in (0,2,4,6):face(q,'carve' if k%4 else 'dark')
    elif j not in (3,7):face(q,'wood' if j in [1,5,9] else 'dark',[(0,0),(0,1),(1,1),(1,0)])
    elif k==7:face(q,'dark')
    else:
     # Recessed diagonal timbers running from the base to the eaves
     a,b=U[j],U[j+1];l,r=Z[k],Z[k+1]
     for s in (False,True):
      if not s:p=[(a,l),(b-.21,r),(a,r)]
      else:p=[(a+.21,l),(b,l),(b,r)]
      face([loc(i,x,3.52,z) for x,z in p],'log',[((x-a)/(b-a),(z-l)/(r-l)) for x,z in p])
     strut=[loc(i,x,3.52,z) for x,z in [(a,l),(a+.21,l),(b,r),(b-.21,r)]]
     tip=[loc(i,x,3.616,z) for x,z in [(a+.10,l+.101),(a+.249,l+.101),(b-.10,r-.101),(b-.249,r-.101)]]
     band(strut,tip,'dark')
     face(tip,'carve',[(0,0),(0,1),(1,1),(1,0)])
  for j in [0,len(U)-1]:
   for k in [0,1,2,4,5,6]:
    q=[relief(j,k),relief(j,k+1),loc(i,U[j],3.52,Z[k+1]),loc(i,U[j],3.52,Z[k])]
    face(q,'wood',rev=j!=0)
 for j in range(2):
  for k in range(3):
   l=-3+j*3;y=-2.74+k*5.48/3
   face([(l,y,8.57),(l+3,y,8.57),(l+3,y+5.48/3,8.57),(l,y+5.48/3,8.57)],'log',rev=True)
 for j in [-1.65,1.65]:
  beam((-3,j,8.494),(3,j,8.494),.217,.20,'dark',6,None)
 for i in [0,2]:
  # lobed outline of passage, curving braces into lintel
  outline=[(-3.52,5.33),(-2.2,5.33),(-2.225,5.76),(-2.30,6.00),(-2.31,7.16),(-2.104,7.193),(-1.901,7.508),(-1.56,7.931),(-1.15,8.256),(-.942,8.45)]
  q=outline+[(-x,z) for x,z in outline[::-1]]+[(3.52,7.35),(3.52,9.55),(-3.52,9.55),(-3.52,7.35)]
  p=[loc(i,x,3.1,z) for x,z in q]
  for s in [-1,1]:
   l,r=sorted([s*3.52,0])
   prof=[(3.10,8.45),(3.24,8.51),(3.25,8.79),(3.146,8.86),(3.146,9.346),(3.242,9.401),(3.24,9.499),(3.10,9.55)]
   for z,((d1,h1),(d2,h2)) in enumerate(zip(prof,prof[1:])):
    face([loc(i,l,d1,h1),loc(i,r,d1,h1),loc(i,r,d2,h2),loc(i,l,d2,h2)],['dark','wood','edge','rail','carve','wood','dark'][z])
   q=[loc(i,s*3.52,d,h) for d,h in prof]
   poly(q,'wood',boxproj(q,(1,2)),s>0)
   sect=[loc(i,s*(-x),3.10,z) for x,z in outline]+[loc(i,s*3.52,3.1,8.45),loc(i,s*3.52,3.1,7.35)]
   poly(sect,'log',lambda v:(.965*(v[2]-5.33)/3.12,(abs(v[0])-.94)/2.58),s>0)
   inside=[loc(i,s*(-x),2.74,z if z!=5.33 else 5.38) for x,z in outline[1:]]
   strip=[loc(i,s*(-x),3.10,z) for x,z in outline[1:]]
   band(strip,inside,'carve',rev=s<0,loop=False)
   back=inside+[loc(i,s*3.,2.74,8.57),loc(i,s*3.,2.74,5.38)]
   poly(back,'log',boxproj(back,(0,2)),s<0)
   # Faceted vertical pilasters carry a broad iron shoe
   profile=[(-.192,0),(-.141,.106),(.136,.106),(.192,0)]
   levels=[]
   for height,scale in [(5.383,1),(5.773,1),(5.854,.8),(8.154,.83),(8.31,1.16),(8.495,1.16)]:
    levels.append([loc(i,s*2.96+x*scale,3.104+y*scale,height) for x,y in profile])
   for j,t in enumerate(['iron','brass','wood','carve','wood']):
    band(levels[j],levels[j+1],t,[(0,0),(0,1),(1,1),(1,0)],loop=False)
  face([loc(i,-.942,3.10,8.45),loc(i,.942,3.10,8.45),loc(i,.942,2.74,8.45),loc(i,-.942,2.74,8.45)],'dark',rev=True)
  face([loc(i,-.942,2.74,8.45),loc(i,.942,2.74,8.45),loc(i,3.,2.74,8.57),loc(i,-3.,2.74,8.57)],'dark',rev=True)
 # central kingpost / axle
 loft([ring(0,0,r,8,z) for r,z in [(.292,5.38),(.286,5.71),(.211,5.86),(.204,8.156),(.27,8.226),(.276,8.57)]],['iron','brass',('wood',[(0,0),(0,1),(1,1),(1,0)]),'brass','metal'])
 stationroof()
def stationroof():
 X=[-1,-.896,-.775,-.658,-.548,-.41,-.22,0,.22,.41,.548,.658,.775,.896,1]
 Y=[-1,-.71,-.37,0,.37,.71,1]
 def H(x):return 11.79-max(0,abs(x)-2.22)*1.314
 per=[(j,0) for j in range(14)]+[(14,k) for k in range(6)]+[(j,6) for j in range(14,0,-1)]+[(0,k) for k in range(6,0,-1)]
 def inner(j,k):
  x=X[j]*3.52
  return (x,Y[k]*3.10,H(x))
 for i in [0,2]:
  for j in range(4):
   lo=[0,4,7,10][j];hi=[4,7,10,14][j]
   p=[loc(i,3.52*X[lo],3.10,9.55),loc(i,3.52*X[hi],3.10,9.55)]+[loc(i,X[k]*3.52,3.10,H(X[k]*3.52)) for k in range(hi,lo-1,-1)]
   poly(p,'log',lambda q:((abs(q[0])/3.52),.99*(q[2]-9.55)/2.24))
  for s in [-1,1]:
   beam(loc(i,s*.71,3.221,9.747),loc(i,s*2.243,3.221,11.664),.216,.194,'edge',6,None)
   beam(loc(i,s*1.322,3.205,10.286),loc(i,s*2.997,3.205,10.802),.161,.164,'carve',5,None)
  plate(i,0,3.111,10.70,.855,'horn',14,.204)
 for s in [-1,1]:
  for j in range(6):
   a=inner(14 if s>0 else 0,j);b=inner(14 if s>0 else 0,j+1)
   face([(*a[:2],9.55),(*b[:2],9.55),b,a],'dark',rev=s<0)
 def outer(j,k,m):
  x,y=X[j]*4.46,Y[k]*3.665
  if j in (0,14) and k in (0,6):x*=.967;y*=.960
  phase=4.65*x+4.2*y
  drop=.282*(.5+.5*cos(phase))**2+.108*(.5+.5*sin(phase*1.715))
  lo=H(x)+.276-drop
  hi=12.22-max(abs(x)-2.42,0)*1.318
  if m<2:z=H(x)+[0,.176][m]
  else:z=lerp(lo,hi,[0,.22,.53,.834,1][m-2])
  f=[-.028,.016,.072,.168,.205,.139,-.065][m]+.036*cos(phase)
  return x+X[j]*f,y+Y[k]*f,z
 L=[inner(j,k) for j,k in per]
 for m,t in enumerate(['dark','wood','shingle','lip','lip','lip','lip']):
  if m==5:continue
  P=[outer(j,k,m) for j,k in per]
  start,end=[(0,1),(0,1),(0,.5),(0,.25),(.25,.55),(.55,.85),(.55,1)][m]
  band(L,P,t,lambda i:((i%3)*.33,start,(i%3+1)*.33,end))
  L=P
 def top(j,k):
  if (j,k) in per:return outer(j,k,6)
  x=X[j]*4.46
  return x,Y[k]*3.665,12.22-max(abs(x)-2.445,0)*1.318
 for j in range(14):
  for k in range(6):
   p=[top(j,k),top(j+1,k),top(j+1,k+1),top(j,k+1)]
   face(p,'snow' if j<10 else 'snowblue',((j%3)*.33,(k%2)*.495,(j%3+1)*.33,(k%2+1)*.495))
 for s in [-1,1]:
  for y in [-3.60,0,3.60]:beam((s*2.30,y,12.22),(s*2.30,y,12.978),.154,.154,'ruby',5,None)
  beam((s*2.30,-3.65,13.046),(s*2.30,3.65,13.046),.141,.141,'wood',6,'edge')
 beam((1.9,3.31,12.555),(1.9,3.31,15.60),.188,.188,'carve',7,'brass',.76)
 beam((1.9,3.31,12.22),(1.9,3.31,12.555),.29,.29,'iron',7,'metal',.76)
if not args or 'station' in args:new();station();build('station',3000)
