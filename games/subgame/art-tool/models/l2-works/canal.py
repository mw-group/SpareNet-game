from geom import *
def rail():
 m=Mesh('rail',96)
 for s in [-1,1]:
  sections=[]
  for i,(y,x) in enumerate([(-3,0),(-1.12,.021),(1.1,-.018),(3,0)]):
   sections.append(A([(s*.45+x+a,y,z) for a,z in [(-.048,.08),(-.044,.21),(.044,.21),(.048,.08)]]))
  for i,(r,q) in enumerate(zip(sections,sections[1:])):
   for j in range(3):
    f=A([r[j],r[j+1],q[j+1],q[j]])
    t=[.041,.48,.96,.041]
    face(f,*strip('edge' if j==1 else 'iron',t[i],t[i+1],1,0))
 for i in range(6):
  x,y=-.017*sin(i*1.76),i-2.5
  rs=[]
  for k in (-1,1):
   w=[.75,.73,.758,.74,.75,.735][i]*k
   dy=.055*sin(4*i+.7)*k
   rs.append(A([(w+x+dx,y+dy+off,z) for dx,off,z in [(-.008,-.156,-.06),(-.025,-.119,.10),(.008,.118,.10),(.02,.15,-.06)]]))
  # clockwise along X, top of sleeper is sloped away from the weather
  l,r=rs
  for j in range(3):
   st=.08*(i%3)
   face([l[j],l[j+1],r[j+1],r[j]],*strip('tar' if j!=1 else 'oak',st,st+.76,1,0),reverse=True)
  cap(l,'end',False,(1,2));cap(r,'end',True,(1,2))
 return m
def trough():
 m=Mesh('trough',220)
 # U channel. Bands are stepped into the same section as the sides.
 specs=[(-3,0),(-2.34,0),(-2.29,1),(-2.13,1),(-2.08,0),(-.10,0),(0,1),(.20,0),(2.02,0),(2.07,1),(2.23,1),(2.28,0),(3,0)]
 rs=[]
 for y,b in specs:
  u=.014*sin(y*pi/3)
  outer=1.207+u+b*.042;top=.934+u+b*.031;inside=.9-.025*b
  rs.append(A([(x,y,z) for x,z in [(-outer,-.2),(-outer,top-.054),(-outer+.059,top),(-inside,top),(-inside,.30), (inside,.30),(inside,top),(outer-.059,top),(outer,top-.054),(outer,-.2)]]))
 for j,(a,b) in enumerate(zip(rs,rs[1:])):
  for i in range(9):
   f=[a[i],a[i+1],b[i+1],b[i]]
   if i==4:
    def vv(k):
     x=(rs[k][0,1]+3)/3
     return 1-abs(1-x)
    face(f,'wet',rect(.03,vv(j),.97,vv(j+1)))
    continue
   if j>=6:j2=j+1
   else:j2=j
   f=[a[i],a[i+1],b[i+1],b[i]]
   if j2%4==2:
    face(f,'band' if i in [0,3,5,8] else 'iron',rect(0,1,.5 if i in [0,3,5,8] else .18,0))
   elif j2%2:face(f,'iron',rect(.1,.28,.68,.12))
   else:
    u,v=(.04,.36) if j==0 else ((.04,.36) if j2==12 else (.03,.97))
    if j2 in (4,12):u,v=v,u
    face(f,*strip('wet' if i in (0,8,3,5) else ('oak' if i in (1,7) else 'tar'),u,v,*((1,0) if i<4 else (0,1))))
 return m
def upright(x,y,z0,h,w,d,lean=0,k='oak',simple=False):
 spec=[(0,1.12),(.15,1.04),(.20,1.075),(.72,.91),(.79,.97),(1,1.04)]
 if simple:spec=[(0,1.09),(.22,1),(.86,.94),(.94,1.08),(1,.90)]
 rs=[ring(x+lean*t+.026*sin(t*pi),y+.01*sin(t*pi),z0+(h-z0)*t,w*s,d*s,.24) for t,s in spec]
 for j,(l,r) in enumerate(zip(rs,rs[1:])):
  if j in ([2] if simple else [1,3]):
   def style(i,f):
    if i%2:return 'iron',rect(.15,1,.22,0)
    return 'band',rect(.002,1,.253,0)
  else:
   a,b=spec[j][0],spec[j+1][0]
   if x>0:a,b=1-a,1-b
   def style(i,f):
    if j==0:return colstyle('tar',.53,.81)(i,f)
    if i%2==1:return strip('tar' if i in (1,3) else 'oak',a,b,.06,.3)
    return strip(k if i in [0,4] else 'grain',a,b,0,1)
  connect(l,r,style)
 if simple:cap(rs[-1],'end')
def lintel(w,y,z,d,h):
 centers=[(x*w,y,z+a*h) for x,a in [(-.5,.09),(-.476,.06),(-.25,-.055),(.13,-.09),(.478,.07),(.5,.1)]]
 return beam(centers,[(d*b,h*b) for b in [.80,1.03,.98,1,1.05,.84]],axis=(0,1,0),box=.28,ends=('end','end'))
def sluice():
 m=Mesh('sluice',380)
 for s in (-1,1):upright(1.105*s,0,-.20,2.84,.344,.46,-s*.015)
 lintel(3,0,2.992,.56,.362)
 upright(1.55,-.347,0,2.2,.46,.28,k='grain',simple=True)
 return m
def board():
 m=Mesh('board',200)
 levels=[(.15,.16),(.457,.16),(.485,.21),(.62,.21),(.651,.16),(1.2,.16),(1.23,.21),(1.37,.21),(1.4,.16),(1.61,.16),(1.65,.132)]
 rs=[]
 for j,(z,d) in enumerate(levels):
  r=ring(0,.08-d/2,z,1.798-(.055 if j in [0,10] else 0),d,.062)
  r[[2,7],1]=.08-d+.028;r[[3,6],1]=.055
  rs.append(r)
 for j,(a,b) in enumerate(zip(rs,rs[1:])):
  def style(i,f):
   if i in [0,1,7] and j in [1,2,3,5,6,7]:
    if i!=0 or j not in [2,6]:return 'iron',rect(.12,.33,.52,0)
    return 'band',rect(0,1,1,0)
   if i in (0,4):
    v=1-(levels[j][0]-.15)/1.5;w=1-(levels[j+1][0]-.15)/1.5
    return 'grey',rect(0,v,1,w)
   return strip('tar',.06,.4)
  connect(a,b,style)
 cap(rs[-1],'oak');cap(rs[0],'tar',True)
 for x in [-.45,.45]:
  beam([(x,0,1.65),(x,0,2.9)],[.115,.10],'iron',n=5,ends=(None,'edge'))
 return m
def handwheel():
 m=Mesh('sluice-wheel',300)
 # continuous casting, eight-sided stepped hub and flaring swept spokes
 def pt(t,r,y):return A([r*cos(t),y,r*sin(t)])
 def radial(n,profile):
  return A([[pt(tau*(j-.5)/n,r,y) for r,y in profile] for j in range(n)])
 rim=radial(16,[(.368,.041),(.368,-.043),(.445,-.061),(.484,-.008),(.456,.053)])
 hubs=radial(8,[(.075,-.1),(.115,-.046),(.116,.046),(.073,.14)])
 for j in range(16):
  for i in range(5):
   if j%4==0 and i==0:continue
   l,r=rim[j],rim[(j+1)%16]
   u=j%4/4
   face([l[i],l[(i+1)%5],r[(i+1)%5],r[i]],*strip('gold',u,u+.25,*[(1,.74),(.76,.18),(.19,.005),(.11,.66),(.66,.95)][i]))
 for j in range(8):
  for i in range(3):
   if j%2==0 and i==1:continue
   l,r=hubs[j],hubs[(j+1)%8]
   u=j%4/4
   face([l[i],l[i+1],r[i+1],r[i]],*strip('gold',u,u+.25,.14,.86))
 cap(hubs[:,0],'band',False,(0,2),(.008,.18,.118,.83));cap(hubs[:,-1],'iron',True,(0,2))
 for q in range(4):
  a=q*pi/2
  l,r=hubs[2*q:2*q+2]
  p,b=rim[4*q:4*q+2]
  rs=[A([l[1],l[2],r[2],r[1]])]
  for t,rad,d in [(.214,.19,.036),(.166,.284,.038)]:
   v=pt(a+t,rad,0);axis=pt(a+t+pi/2,1,0)
   rs.append(A([v+axis*x*d+[0,y*.031,0] for x,y in [(-1,-1),(-1,1),(1,1),(1,-1)]]))
  rs.append(A([p[1],p[0],b[0],b[1]]))
  for i in range(3):
   connect(rs[i],rs[i+1],lambda j,f:strip('gold',.05+i*.30,.35+i*.30,*[(.34,.77),(.06,.85),(.78,1),(.08,.88)][j]))
 return m
