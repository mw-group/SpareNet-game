from forms import *
def letterbox(m):
 # One continuous open-bottom casting. The front courses follow the visor profile.
 prof=[(-.35,.376),(.105,.376),(.154,.352),(.195,.353),(.234,.313),(.295,.294),(.316,.302),(.35,.3),(.579,.296),(.899,.299),(.98,.299),(1.057,.30),(1.086,.30),(1.186,.30),(1.221,.305),(1.251,.312),(1.293,.346),(1.322,.376),(1.393,.372),(1.424,.34),(1.514,.302),(1.589,.211),(1.64,.076)]
 n=14
 # Anchor a vertex on each edge of the notice and each lip of the slot
 ang=[0,.54,.89,1.21,pi-1.21,pi-.89,pi-.54,pi]+[pi+pi*i/7 for i in range(1,7)]
 rs=[]
 for k,(z,r) in enumerate(prof):
  row=[]
  for j,t in enumerate(ang):
   rr=r;h=z
   if 2<=j<=5:
    mid=j in (3,4)
    if k in (10,11):rr-=.015
    if k==12:rr+=.087 if mid else .056;h-=0 if mid else .025
    if k==13:rr+=.023 if mid else .014
    if k in (8,9):rr+=.015 if mid else 0
   row.append((-rr*cos(t),-rr*sin(t),h))
  rs.append(row)
 base=[('stone',1,0,2),('rock',.65,.14,7),('boot',1,.71),('boot',.71,.5),('boot',.5,0),dark,light]
 for i,s in enumerate(base[:5]):m.bridge(rs[i],rs[i+1],s)
 m.bridge(rs[5],rs[7],gold)
 # Equivalent heights in the turnaround. Most courses are reused on the back.
 ys=[698,498,380,363,327,317,268,258]
 for k in range(7,14):
  for i,t in enumerate(ang):
   t1=ang[i+1] if i+1<n else tau
   front=i<7
   mat='front' if front else 'enamel'
   a,b=[(y-257)/445 for y in ys[k-7:k-5]] if front else [(1.221-prof[h][0])/.871 for h in (k,k+1)]
   u=(t/pi)%1;v=u+(t1-t)/pi
   if not front:u,v=1-u,1-v
   if front and k==11 and i in (2,3,4):mat='bronze';a,b=.99,.73
   if front and k==12 and i in (2,3,4):mat='trim';a,b=1,0;u=(i-2)/3;v=u+1/3
   if front and k==12 and i in (1,5):mat='bronze';a,b=.99,.5
   m.quad(section(rs[k],rs[k+1],i),mat,a,b,u,v)
 m.bridge(rs[14],rs[15],gold)
 m.bridge(rs[15],rs[17],('rim',1,.69))
 for k,s in enumerate([('rim',.69,.12),('rim',.12,0),('dome',.56,.36),('dome',.36,.17),('dome',.17,0)],17):m.bridge(rs[k],rs[k+1],s)
 # Change from fourteen to ten sides at the base of the sculpted knob
 a=rs[-1];b=circle(10,1.665,.07)
 transition(m,a,b,'bronze',.92,.4)
 c=circle(10,1.691,.058);d=[(x,y,z+(.031 if i%2 else 0)) for i,(x,y,z) in enumerate(circle(10,1.74,.094))]
 e=circle(10,1.776,.05);f=circle(10,1.816,.027)
 m.strips([b,c,d,e,f],[light,brim,gold,light],last=gold)
def transition(m,a,b,name,v,w,repeat=2):
 n=len(a);h=len(b);i=j=0
 while i<n or j<h:
  t=min((i+1)/n,(j+1)/h);s=max(i/n,j/h)
  u0=floor(s*repeat+.0001)
  face=[a[i%n]];st=[(i/n*repeat-u0,v)]
  if (i+1)/n<=t+1e-6:
   i+=1;face.append(a[i%n]);st.append((i/n*repeat-u0,v))
  if (j+1)/h<=t+1e-6:
   face.append(b[(j+1)%h]);st.append(((j+1)/h*repeat-u0,w));j+=1
   face.append(b[(j-1)%h]);st.append(((j-1)/h*repeat-u0,w))
  else:face.append(b[j%h]);st.append((j/h*repeat-u0,w))
  m.face(face,name,st)
def letterbox_far(m):
 # Six-sided foot below the horizon, eight-sided shoulder and separate
 # crown break. The two polar caps are part of the same 32-point shell.
 def ring(n,z,r):return circle(n,z,r,offset=-pi*.5)
 a,b,c,d,e=[ring(*row) for row in [(6,-.35,.411),(6,.24,.339),(8,1.372,.373),(6,1.554,.284),(5,1.661,.081)]]
 # keep buried extents inside the original footprint
 a=[(x,.38*y/.411,z) for x,y,z in a]
 m.disk(a,'rock',True)
 m.bridge(a,b,('far',1,.756,1))
 transition(m,b,c,'far',.756,.216,1)
 transition(m,c,d,'far',.216,.129,1)
 transition(m,d,e,'far',.129,.074,1)
 for i in range(5):m.face([e[i],e[(i+1)%5],(0,0,1.816)],'far',[(i/5,.074),((i+1)/5,.074),((i+.5)/5,0)])
