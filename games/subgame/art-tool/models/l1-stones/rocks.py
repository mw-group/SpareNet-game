from kit import *
def boulder(which):
 m=Shape('rock-'+which)
 # Broken polygon ridges, sculpted from the footprint up. Clockwise viewed from below.
 if which=='a':
  outline=[(-1.32,-.41),(-.89,-1.03),(-.42,-1.29),(.76,-1.1),(1.29,-.51),(1.37,.52),(.6,1.21),(-.36,1.31),(-.94,.98),(-1.31,.33)]
  heights=[1.3,1.36,1.38,1.19,1.23,1.51,1.64,1.666,1.605,1.46]
  floor=-.33;scale=[.94,1,.91,.784,.573];offset=[(0,0),(0,0),(-.061,0),(-.071,.037),(-.196,.15)]
  groups=[(0,3,1),(3,5,0),(5,8,0),(8,10,0)]
 elif which=='b':
  outline=[(-.83,.09),(-.66,-.55),(.05,-.94),(.74,-.46),(.81,.04),(.56,.57),(-.008,.94),(-.56,.68),(-.79,.45)]
  heights=[.901,.77,.734,.734,.734,.734,1.062,1.15,1.112]
  floor=-.238;scale=[.89,1,.965,.846,.674];offset=[(0,0),(0,0),(-.01,.012),(-.015,.04),(-.03,.046)]
  groups=[(0,3,0),(3,6,0),(6,9,1)]
 else:
  outline=[(-2.14,-.75),(-1.49,-1.79),(-.44,-2.27),(-.17,-1.95),(.139,-2.28),(1.42,-1.85),(2.26,-.48),(2.33,.54),(1.37,2.07),(.82,2.36),(.43,1.95),(.157,2.3),(-1.53,1.69),(-2.135,.46)]
  heights=[3.24,3.44,3.35,2.56,3.13,3.18,3.14,3.08,3.07,3.15,2.41,3.41,3.5,3.46]
  floor=-.58;scale=[.96,1,.925,.824,.67];offset=[(0,0),(0,0),(-.03,0),(-.096,.07),(-.137,.014)]
  groups=[(0,2,1),(2,4,-1),(4,6,0),(6,8,0),(8,9,0),(9,11,-1),(11,12,0),(12,14,1)]
 C=which=='c';B=which=='b'
 n=len(outline);rng=m.rng
 for k in range(5):
  pts=[]
  for i,((x,y),h) in enumerate(zip(outline,heights)):
   s=scale[k]+rng.uniform(-.037,.03)
   z=[floor,.19*h,.69*h,.901*h,h][k]
   if 0<k<4:z+=rng.uniform(-.067,.067)*h
   if C and i in (3,10):
    s*=.87 if k>2 else 1
    if k<2:y*=1.09
   if B and k==3 and 1<=i<=5:z=.696
   dx,dy=offset[k];pts.append((x*s+dx,y*s+dy,z))
  L=m.pts(pts)
  if k:
   for g,(a,b,moss) in enumerate(groups):
    for i in range(a,b):
     j=i-a
     key='bank' if moss==1 else 'crag'
     y,v=[(0,0),(.781,1),(.36,.781),(.143,.36),(0,.143)][k]
     u,x=j/(b-a),(j+1)/(b-a)
     if C and k==1:y=.718
     if C and k==2:v=.718
     if g%2:u,x=1-u,1-x
     if moss<0:
      u,x=(.002,.998) if j==0 else (.998,.002);y,v=.690+.077*(4-k),.690+.077*(5-k)
     elif k==1 and B:u,x=.22+.75*u,.22+.75*x
     
     m.f(join(last,L,i),key,box(u,y,x,v))
  last=L
 if C:
  mid=m.pts([(-.027,-.37,2.54),(.37,.74,2.52)])
  for a,b,rev in [(2,3,False),(4,3,True)]:
   e,f=(11,10) if a==2 else (9,10)
   q=[L[a],L[b],*mid,L[f],L[e]]
   # Broken lip, a shadowed wash down the crack.
   for j in range(3):
    h1,h2=q[1+j:3+j];u1,u2=q[0],q[-1]
    if j!=1:
     ids=[u1 if j==0 else u2,h1,h2]
     m.f(ids,'crag',[(.14,.667),(.02,.99),(.98,.99)])
    else:
     m.f([u1,h1,h2,u2],'crag',[(.01,.66),(.26,1),(.74,1),(.99,.66)])
  m.cap([L[i] for i in (11,12,13,0,1,2)],'bank',uvbox=(0,.012,1,.85))
  m.cap(L[4:10],'slab')
  # Five solid fronds fanning out of the fault.
  for j in range(5):
   a=j/4-.5;v=[1.52*a,-.934-.147*cos(j*5),1.067-2.09*a*a+.062*sin(j*5)]
   leaf(m,[-.213+.078*a,-1.141,2.314],v,[.272,.048,-.49*a],[0,-.045,.183],'fern',.094,.52)
 else:
  if B:
   m.cap(L[1:6],'slab');m.cap([*L[5:],L[0],L[1]],'crag',uvbox=(0,.02,1,.36))
  else:
   # Fade moss over the shoulder through the same stone-and-lichen brushwork.
   m.f([*L[8:],*L[:4]],'bank',[(.54,.688),(.146,.448),(.01,.125),(.34,.029),(.66,.017),(.998,.123)])
   m.cap(L[3:9],'slab',uvbox=(.088,.067,.98,.87))
 dims={'a':((-1.377,-1.322,-.33),(1.353,1.298,1.666)),'b':((-.829,-.934,-.238),(.809,.94,1.149)),'c':((-2.144,-2.295,-.583),(2.366,2.394,3.502))}
 m.scale(dims[which]);return m
def farrock():
 m=Shape('rock-c-far');outline=[(-2.13,-.64),(-.6,-2.29),(1.46,-1.83),(2.36,.41),(.79,2.34),(-1.46,1.65),(-2.07,.62)]
 for k,(s,h) in enumerate([(1,-.58),(.94,2.22),(.69,3.31)]):
  L=m.pts([(x*s,y*s,h+(.174 if x<0 else -.13)*(k/2)) for x,y in outline])
  if k:
   for i in range(7):
    j=[0,1,0,1,0,1,2][i]
    m.f(join(last,L,i),'frock',box(j/(2 if i<4 else 3),[.99,.29,.03][k],(j+1)/(2 if i<4 else 3),[.99,.29][k-1]))
  else:m.cap(L,'frock',True)
  last=L
 m.cap(L,'frtop');return m
def menhir():
 m=Shape('menhir')
 # A slightly bowed silhouette with one broad inscription plane.
 P=[(-.74,-.85),(.04,-.941),(.714,-.81),(1,-.44),(.92,.36),(.61,.81),(-.06,.93),(-.65,.80),(-.99,.31),(-1,-.37)]
 levels=[(-.78,.657,.565,.083),(-.01,.667,.597,.066),(.48,.649,.573,.017),(1.224,.619,.565,-.007),(2.485,.637,.567,-.076),(2.78,.621,.555,-.109),(3.02,.526,.462,-.127),(3.08,.39,.364,-.145)]
 for k,(z,w,d,dx) in enumerate(levels):
  pts=[]
  for i,(x,y) in enumerate(P):
   r=1+.026*sin(i*71+k*3.3)
   h=z+((.12*x-.025*y)*max(0,k-4)/3)+(.049*cos(i*5+k) if k in [2,5,6] else 0)
   pts.append((dx+x*r*w,.054-.095*k/7+y*r*d,h))
  L=m.pts(pts)
  if k:
   for i in range(10):
    g=i//2;u=(i%2)*.5
    key=['horn','crag','bank','crag','crag'][g]
    y=[1,.972,.841,.612,.242,.136,.054,0]
    st=box(u,y[k],u+.5,y[k-1])
    m.f(join(last,L,i),key,st)
  last=L
 m.cap(L,'moss')
 m.scale(((-.731,-.594,-.78),(.73,.595,3.18)))
 tuft(m,.41,-.522,-.027,-1,1.04,4)
 tuft(m,-.274,.525,-.042,1,.91,3)
 return m
