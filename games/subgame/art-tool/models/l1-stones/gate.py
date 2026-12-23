from kit import *
# Hand-drawn paths on the face of the barrier. Height varies independently
# of its root depth. The two upper loops crest above the central tangle.
T=[6.8,9.36,10.24,9.39,10.41,11.64,11.06,9.73,8.9,10.29,11.73,12.04,10.67,9.74,10.5,9.22,6.28]
def core(m,far):
 pts=[]
 n=16;rows=2 if far else 5
 for s in [-1,1]:
  grid=[]
  for j in range(rows+1):
   t=j/rows
   P=[]
   for i in range(n+1):
    x=-14.92+i*29.75/n
    h=T[i];z=0.0 if far and j==1 else -4.34+(h+4.34)*t
    x+=.31*sin(i*4+j*2+s)+(.81*t**4 if i==0 else -.67*t**4 if i==n else 0)
    y=.736+.12*sin(i*32+s+j*85)
    if i in (0,n):y=.47
    if j==rows:y*=.77
    if far:y*=1.62
    P.append((x,y*s,z))
   grid.append(m.pts(P))
  pts.append(grid)
  for j in range(rows):
   for i in range(n):
    ids=[grid[j][i],grid[j][i+1],grid[j+1][i+1],grid[j+1][i]]
    if far:
     if j==0:m.f(ids,'fgate',box(i/n,.997,(i+1)/n,.873))
     else:m.f(ids,'fgate',[(max(0,min(1,(m.v[p][0]+.12)/30.22+.5)),max(.005,min(.998,1-m.v[p][2]/12.09))) for p in ids])
    else:
     # Alternate mirroring, broken up by the path relief
     a=.018+(.962*((i//2+j)%2));b=.018+(.962*((i//2+j+1)%2))
     u,v=blend(a,b,(i%2)/2),blend(a,b,(i%2+1)/2)
     m.f(ids,'thicket',box(u,.01 if j%2 else .99,v,.99 if j%2 else .01))
 for i in range(n):
  m.f([pts[0][-1][i],pts[0][-1][i+1],pts[1][-1][i+1],pts[1][-1][i]],'fgate' if far else 'vine',box(.06,.16,.127,.26) if far else box(.05,.34,.61,.94))
 for i in (0,n):
  for j in range(rows):
   m.f([pts[0][j][i],pts[1][j][i],pts[1][j+1][i],pts[0][j+1][i]],'fgate' if far else 'thicket',box(.01,.39,.09,.999) if far else box(.03,.18,.46,.99))
 if far:
  for i in range(n):m.f([pts[1][0][i],pts[1][0][i+1],pts[0][0][i+1],pts[0][0][i]],'fgate')
def rose(m,s,x,z,r,angle,count=3):
 r=min(1.43,r*.94)
 # The petal whorl is projected across a convex, scalloped calyx.
 y=1.43;C=A([x*s,y*s,z]);F=A([0,s,0]);tilt=sin(angle)*.15
 U=A([cos(angle)*s,0,sin(angle)]);V=A([-sin(angle)*s,0,cos(angle)])
 L=ring(10)
 tip=m.pts([C+F*.435])[0]
 for j in range(2):
  P=[]
  for i,(u,v) in enumerate(L):
   dx=1.0-.083*(i%2) if j else .555+.046*cos(i*44)
   P.append(C+(U*u+V*v)*r*dx+F*(.314+.06*sin(i*3) if j==0 else .033+u*tilt+.064*sin(i*3)))
  B=m.pts(P)
  def coords(i,rad):return (.5+rad*L[i][0],.5-rad*L[i][1])
  for i in range(10):
   a=(i+1)%10
   if not j:m.f([tip,B[i],B[a]],'rose',[(.5,.5),coords(i,.277),coords(a,.277)])
   else:m.f(join(last,B,i),'rose',[coords(i,.277),coords(a,.277),coords(a,.49),coords(i,.49)])
  last=B
 p=m.pts([C-F*.798])[0]
 for i in range(10):
  m.f([p,B[(i+1)%10],B[i]],'vine',[(.38,1),(.02,.27),(.98,.27)])
 for i in range(count):
  a=angle+i*1.96
  A1=A([s*cos(a),0,sin(a)]);W=A([-s*sin(a),0,cos(a)])
  leaf(m,C-F*.28+A1*.4*r,A1*r*(1.202+.135*cos(i*3))+F*.062,W*r*.845,F*.285,'leaf',.182,.36)
def thorn(m,o,N,T,F,size):
 p=o+N*size*.318
 axis=norm(N+F*.45+T*.31)
 side=norm(np.cross(axis,T))
 rim=m.pts([p+size*.376*(x*T+y*side) for x,y in ring(4)])
 tip=m.pts([p+size*(N*.79+T*.61+F*.399)])[0]
 for i in range(4):
  y=.012 if i<2 else .28
  m.f([rim[i-1],rim[i],tip],'rim',[(0,y+.51),(1,y+.51),(.15,.08)])
def stem(m,s,path,rad,id):
 F=A([0,s,0]);path=A(path,float)
 for i,(x,z) in enumerate(path):
  a,b=norm(path[min(i+1,len(path)-1)]-path[max(i-1,0)])
  T=A([a*s,0,b]);N=A([-b*s,0,a])
  r=rad*(.95+.13*cos(i*2.34+id))
  depth=.9+.28*sin(i*1.43+id*3.86+s*.27)
  if i==0 or i==len(path)-1:depth=.45;r*=.71
  C=A([s*x,depth*s,z])
  # broad D section, sweeping over and under adjacent branches
  P=[C+N*r*u+F*r*v for u,v in [(1,-.21),(.55,.56),(-.47,.69),(-1,-.27)]]
  L=m.pts(P)
  if i:
   for j in range(4):
    u=(i%2)*.88+.06;v=1-u
    y,t=[(0,.247),(.247,.654),(.654,1),(.93,.47)][j]
    m.f(join(last,L,j),'vine',[(u,y),(u,t),(v,t),(v,y)])
  last=L
  if i>0 and i<len(path)-1 and (i+id)%2==0:
   d=1 if cos(i*1.03+id*2)>.06 else -1
   if depth>.91 and d<0:d=1
   thorn(m,C+F*.19,d*N,T*(-1 if i%3 else 1),F,r*1.51)
def gate():
 m=Shape('gate');core(m,False)
 paths=[
 ([(-14.7,.2),(-13.5,2.65),(-11.4,4.23),(-9,4.22),(-6.3,2.74),(-3.75,1.85),(-1.54,2.46),(.21,4.3),(2.42,5.59),(5.05,5.75),(7.3,4.62),(8.9,2.54),(11.1,1.06),(13.24,.85),(14.5,2.35)],.77),
 ([(-14.2,5.5),(-12.81,7.7),(-10.39,8.68),(-7.95,8.13),(-6.13,6.67),(-4.19,5.94),(-2.4,6.02),(-.72,7.21),(1.05,9.72),(3.16,11.69),(5.1,12.17),(6.96,11.49),(8,9.8),(7.73,8.22),(6.21,7.45),(4.94,7.91),(4.57,9.07)],.71),
 ([(-12.77,-.87),(-12.05,1.26),(-9.47,2.92),(-8.38,5.19),(-8.58,7.57),(-7.16,10.13),(-5.4,11.58),(-3.35,11.94),(-1.78,11.11),(-1.31,9.53),(-2.21,8.45),(-3.64,8.3),(-4.42,9.18)],.64),
 ([(14.7,1.87),(13.75,4.21),(11.57,5.55),(9.27,5.55),(7.67,4.52),(5.19,2.22),(2.78,1.30),(.65,1.66),(-.73,3.25),(-.7,4.9),(.33,6.48)],.69),
 ([(6.05,-1.05),(7.51,.86),(10.38,2.3),(11.39,4.45),(11.05,6.54),(9.84,8.45),(10.31,10.01),(11.77,10.65),(13.2,9.98),(13.8,8.09),(13.27,7.15)],.60)]
 buds=[(-11.3,6.56,1.50,.69,3),(-7.58,2.52,.97,.22,2),(-4.51,10.13,1.64,1.11,3),(-1.35,4.83,1.26,.28,3),(4.69,9.04,1.84,-.57,4),(6.41,2.53,1.03,2.7,2),(11.62,6.21,1.45,1.19,3),(12.68,8.81,.85,.67,2)]
 for s in [-1,1]:
  for j,(P,r) in enumerate(paths):stem(m,s,P,r,j)
  for p in buds:rose(m,s,*p)
 m.scale(((-15.248,-1.807,-4.339),(15.03,1.822,13.024)))
 return m
def far():
 m=Shape('gate-far');core(m,True);m.scale(((-15.248,-1.807,-4.339),(15.03,1.822,13.024)))
 return m
