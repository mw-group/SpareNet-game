from forms import *
def sq(x,y,z,w,h=None,b=.04):
 h=h or w
 return [(x+a,y+c,z) for a,c in [(-w+b,-h),(w-b,-h),(w,-h+b),(w,h-b),(w-b,h),(-w+b,h),(-w,h-b),(-w,-h+b)]]
def box(x,y,z,w,h):return [(x+a,y+c,z) for a,c in [(-w,-h),(w,-h),(w,h),(-w,h)]]
def stilts(m):
 tops=[]
 for a in [-1,1]:
  for b in [-1,1]:
   L=[sq(a*x,b*y,z,w,b=.042) for x,y,z,w in [(1.245,1.233,-1.31,.164),(1.106,1.10,.082,.191),(1.072,1.055,.54,.211),(1.025,1.022,.974,.222)]]
   m.face(L[0],'iron')
   m.loft(L,'pile',[0,.51,.686,.827])
   p=L[-1]
   for k,(d,r,z,v,w) in enumerate([(.062,.282,1.18,0,.35),(.206,.446,1.488,.35,.941),(.206,.446,1.527,.941,1)]):
    q=sq(a*(1.025-d),b*(1.022-d),z,r,b=.061)
    for i in range(8):
     j=(i+1)%8
     m.face([p[i],p[j],q[j],q[i]],'knee' if i%2==0 else 'beam',rect(0 if i%2==0 else .36,1 if i%2==0 else .57,v,w))
    p=q
   tops.append(p)
 return tops
def porch(m):
 holes=[]
 y=1.392
 for i,(x,X) in enumerate([(-1.468,.084),(-.552,.064),(.015,.073),(.996,.075),(1.445,.078)]):
  p=box(x,y,1.706,X,X)
  holes.append(p)
  q=box(x,y,2.192,X*.83,.054)
  m.band(p,q,'beam',.012,.77,repeat=4)
  a=box(x,y,2.289,X*.83,.054)
  b=box(x,y,2.343,X,.069)
  c=box(x,y,2.37,X*.86,.058)
  m.band(a,c,'brass',.18,.96)
  m.face(c,'fascia')
  # open rail ends tied into posts
  m.band(q,a,'beam',.77,1,repeat=4,skip=({1} if i==0 or i==3 else ({1,3} if i==1 else {3})))
  if i in [1,2,4]:
   m.face([r[1],q[0],a[0],s[1]],'lintel')
   if i==1:
    bracket=[(-1.011+dx,1.446,z) for dx,z in [(.08,2.209),(0,2.219),(-.08,2.209),(-.08,2.26),(0,2.276),(.08,2.26)]]
    fill(m,[[r[2],q[3],a[3],s[2]],bracket],'lintel',lambda x,y,z:((x+1.399)/.8,(z-2.192)/.097),lambda p:(p[0],p[2]))
   else:m.face([r[2],q[3],a[3],s[2]],'lintel')
   m.face([s[1],a[0],a[3],s[2]],'fascia',rect(0,1,.58,.89))
   m.face([r[1],q[0],q[3],r[2]],'lintel',rect(0,1,.04,.26))
  r=q;s=a
 # Life ring, tangent to seaward side of rail
 L=[]
 for j in range(16):
  t=T*j/16
  L.append([(-1.011+(.266+.083*cos(T*i/8))*cos(t),1.543+.087*sin(T*i/8),2.075+(.266+.083*cos(T*i/8))*sin(t)) for i in range(8)])
 for j in range(16):
  for k in range(8):
   if j in [3,4] and k==4:continue
   p,q=L[j],L[(j+1)%16];l=(k+1)%8
   m.face([p[k],p[l],q[l],q[k]],'ring',rect(j/16,(j+1)/16,((k+1)%8)/8,((k+1)%8+1)/8))
 m.band(bracket,[L[j][k] for j,k in [(3,4),(4,4),(5,4),(5,5),(4,5),(3,5)]],'brass',.27,.85)
 return holes
def walls(m):
 # perimeter looking clockwise from the seaward elevation
 Y=-.10
 z0=1.706;z1=3.355
 W=1.156
 bases=[];tops=[]
 for i in range(4):
  def p(u,z,d=0):
   if i==0:return (-u,Y+W+d,z)
   if i==1:return (-W-d,Y-u,z)
   if i==2:return (u,Y-W-d,z)
   return (W+d,Y+u,z)
  pts=[-1.10,-.936]+([0] if i==0 else [])+[.936,1.10]
  bases.extend(p(u,z0) for u in pts)
  tops.extend(p(u,z1) for u in pts)
  for a,b in zip(pts,pts[1:]):
   outer=[p(a,z0),p(b,z0),p(b,z1),p(a,z1)]
   if a<-.95 or b>.95:
    m.face(outer,'beam');continue
   def coords(u,z):return (.5+u/1.872,(z-z0)/(z1-z0))
   A=[coords(u,z) for u,z in [(a,z0),(b,z0),(b,z1),(a,z1)]]
   if i==2:
    m.face(outer,'emblem',A);continue
   door=(i==0 and a<0)
   width=.864 if door else (.814 if i==0 else .838)
   h=1.55 if door else 1.13
   x=(a+b)*.5 if i==0 else (.072 if i==1 else -.072)
   z=1.726 if door else 2.65-h*width/2
   opening(m,'door' if door else 'window',outer,A,lambda u,v,d:p(x+u*width,z+v*width,d),
           lambda u,v:coords(x+u*width,z+v*width),'wall',h,.102,[0,4,6,10] if door else None)
 for i in [4,8,12,16]:
  j=(i+1)%17
  m.face([bases[i],bases[j],tops[j],tops[i]],'beam',rect(.18,.43,.06,.97))
 return bases,tops
def roof(m,tops):
 X=[0,.111,.359,.60,.85,1.10,1.156,1.412,1.675]
 Z=[4.523,4.478,4.204,3.992,3.785,3.598,3.561,3.456,3.435]
 def at(i,y,h=0,dx=0):
  k=abs(i)
  return ((-1 if i<0 else 1)*(X[k]+dx),y,Z[k]+h)
 for side,y,j in [(1,1.056,0),(-1,-1.256,9)]:
  # painted triangular barge wall
  outline=tops[:5][::-1] if side==1 else tops[9:13]
  top=[at(i,y,-.206) for i in range(-5,6)]
  fill(m,[outline+top[::-1]],'gable',lambda x,y,z:(.5+x/2.2,(z-3.355)/.962),lambda p:(p[0],p[2]))
  for k,l in [(-1,0),(1,-1)]:
   c=at(k*6,y,-.206)
   tip=(k*1.156,y-side*.056,3.355)
   m.face([outline[l],c,tip],'lintel',[(0,.04),(.07,.04),(.04,.12)])
   m.face([outline[l],top[l],c],'beam',[(0,.938),(.8,.99),(.92,.92)])
 def lower(i,y):return at(i,y,-.206)
 # underside, right up to the stepped wall outline
 for s in [-1,1]:
  for j in [6,7]:
   for y,Y in [(-1.256,1.056)]:
    p=[lower(s*j,y),lower(s*(j+1),y),lower(s*(j+1),Y),lower(s*j,Y)]
    if j==6:
     mid=(tops[5:9] if s==-1 else tops[13:17][::-1])
     p+=mid
    fill(m,[p],'beam',lambda x,y,z:((abs(x)-1.156)/.52,(y+1.256)/2.312))
  for y,end in [(-1.256,-1.564),(1.056,1.39)]:
   for j in range(8):
    m.face([lower(s*j,y),lower(s*(j+1),y),lower(s*(j+1),end),lower(s*j,end)],'lintel',rect(.01,.48,.032,.42))
 for end,k in [(-1.564,-1),(1.39,1)]:
  # carved edge board rolls into the clay tiles
  L=[[at(i,y,h) for i in range(-8,9)] for y,h in [(end,-.206),(end+k*.036,-.156),(end+k*.036,-.016),(end,.036),(end-k*.096,0)]]
  for j in range(4):
   v,w=[0,.19,.72,.98,.56][j:j+2]
   for i in range(16):
    u=(i%8)/8
    m.face([L[j][i],L[j][i+1],L[j+1][i+1],L[j+1][i]],'fascia',rect(u,u+.125,v,w))
  for i in [0,16]:
   m.face([a[i] for a in L],'fascia',[(0,.03),(.05,.25),(.06,.69),(.14,1),(.86,.63)])
 Y=[-1.468+2.762*i/14 for i in range(15)]
 def shingle(i,k):
  dx=.01 if abs(i)==8 and k%2 else 0
  dz= -.055*(1-((k-7)/7)**2)-(.03 if abs(i)==8 and k%2 else 0)
  return at(i,Y[k],dz,dx)
 for s in [-1,1]:
  for k in range(14):
   for i in range(8):
    if s==1 and 2<=i<4 and 4<=k<6:continue
    p=[shingle(s*i,k),shingle(s*i,k+1),shingle(s*(i+1),k+1),shingle(s*(i+1),k)]
    if i==0:m.face(p,'dome',rect(k/14,(k+1)/14,.8,.28))
    else:
     v,w=[1,.806,.624,.451,.277,.232,.102,0][i-1:i+1]
     m.face(p,'roof',rect(k/14,(k+1)/14,v,w))
  P=[lower(s*8,y) for y in [-1.564,-1.256,1.056,1.39]]+[shingle(s*8,k) for k in reversed(range(15))]
  fill(m,[P],'lintel',lambda x,y,z:((y+1.59)/2.98,(z-3.229)/.21),lambda p:(p[1],p[2]))
 # leaning chimney starts at cut edge of shingles
 p=[shingle(i,j) for i,j in [(2,4),(3,4),(4,4),(4,5),(4,6),(3,6),(2,6),(2,5)]]
 def pipe(x,z,r,slant=0):
  return [(x+r*sin(t),Y[5]-r*cos(t),z-slant*sin(t)) for t in [T*(i-1)/8 for i in range(8)]]
 q=pipe(.606,4.185,.209,.108)
 m.band(p,q,'iron',.09,.5)
 q=m.loft([q,pipe(.584,4.367,.163,.016),pipe(.612,4.612,.184,.026)],'chimney',[.05,.46,.99])
 q=m.loft([q,pipe(.614,4.635,.235,.027),pipe(.636,4.757,.236,.027),pipe(.636,4.77,.194,.027),pipe(.636,4.77,.115,.027),pipe(.63,4.693,.109,.022)],'iron',[.09,.38,.73,.96,.69,.06])
 m.face(q,'iron',[(.05+x*.15,.02+y*.05) for x,y in arcuv(8)])
def model():
 m=Shape('hard')
 legs=stilts(m)
 holes=porch(m)
 bases,tops=walls(m)
 b=sq(0,0,1.527,1.53,1.55,.073)
 a=sq(0,0,1.706,1.561,1.581,.069)
 fill(m,[b]+legs,'lintel',lambda x,y,z:(.5+x/3.1,.17+y*.1))
 fill(m,[a,bases]+holes,'deck',lambda x,y,z:(.5+x/3.123,.5+y/3.163))
 m.loft([b,sq(0,0,1.562,1.585,1.60,.073)],'lintel',[.09,.43])
 p=sq(0,0,1.562,1.585,1.60,.073)
 for i in range(8):
  j=(i+1)%8
  m.face([p[i],p[j],a[j],a[i]],'boards' if i%2==0 else 'fascia')
 roof(m,tops)
 return m
