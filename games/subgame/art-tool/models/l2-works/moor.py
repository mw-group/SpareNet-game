from geom import *
from high import flowers
import canal,yard
# Each cut is an irregular cross section of the same mass of rock.
# The first two are interrupted by the timber frame.
cuts=[
[(1.5,-.43,-1.21),(3.72,-.58,-1.26),(5.48,-1.223,-1.22),(5.53,1.38,-1.232),(4.06,3.793,-1.28),(1.83,3.953,-1.21),(-1.432,4.046,-1.312),(-4.11,3.539,-1.196),(-5.52,1.09,-1.22),(-5.362,-1.364,-1.264),(-3.418,-.973,-1.223),(-1.50,-.43,-1.19)],
[(1.381,-.435,1.738),(3.196,-.447,1.229),(5.557,-1.078,1.614),(5.372,1.17,1.392),(4.254,3.679,1.994),(1.27,4.135,1.571),(-1.907,4.062,2.219),(-4.259,3.567,1.284),(-5.645,1.104,1.504),(-5.392,-1.366,1.121),(-3.152,-.644,1.982),(-1.371,-.435,1.362)],
[(1.27,-.419,3.416),(2.928,-.276,3.832),(4.173,-.143,3.104),(4.433,1.753,2.936),(4.468,3.416,3.849),(2.119,3.86,3.338),(-1.117,4.14,2.934),(-3.729,3.623,3.633),(-4.402,1.587,3.257),(-4.016,-.293,2.944),(-3.166,-.02,2.74),(-1.27,-.417,3.333)],
[(1.432,-.066,4.994),(2.393,.061,4.491),(3.686,.191,4.243),(3.934,1.97,4.51),(3.141,3.326,4.748),(1.714,3.762,5.236),(-1.391,4.011,4.942),(-3.457,3.393,4.113),(-3.875,1.945,4.395),(-3.365,.119,3.901),(-2.209,.343,4.611),(-1.486,.319,4.848)],
[(.548,1.224,6.193),(1.356,1.322,5.752),(1.89,1.63,5.434),(1.971,2.657,5.322),(1.646,3.339,5.765),(.809,3.692,6.122),(-.809,3.682,5.986),(-1.442,3.213,5.721),(-1.655,2.853,5.81),(-1.537,1.823,5.328),(-1.154,1.668,5.507),(-.69,1.33,6.007)]]
def facet(p,i,j):
 # A chipped octagonal face sharing its outside edges with its neighbours.
 # The lit and undercut edges follow the bedding planes.
 k=i+j*13
 def wave(q):return .5+.5*sin(k*24.252+q*6.935)
 U,V=((p[1]+p[2]-p[3]-p[0])/2,(p[2]+p[3]-p[0]-p[1])/2)
 N=unit(np.cross(U,V))
 def sample(u,v):return (1-v)*((1-u)*p[0]+u*p[1])+v*((1-u)*p[3]+u*p[2])
 st=A([[.155+wave(0)*.127,.036],[.843-wave(1)*.11,.062],[.929,.136+wave(2)*.175],[.95,.842-wave(3)*.135],[.848-wave(4)*.17,.846+wave(5)*.085],[.142+wave(6)*.102,.89],[.041,.89-wave(7)*.164],[.063,.173+wave(8)*.131]])
 ext=(.19+.136*wave(2))*min(1,np.linalg.norm(U)*.83,np.linalg.norm(V)*.83)
 if j==1 and i in [1,2,8,9]:ext=.116
 if j==0 and i in [1,8,9]:ext=.284
 if j==2 and i in [9,10]:ext=.122
 if i==11:ext=.174
 q=A([sample(u,v)+N*ext*(.80+.24*wave(t)+.24*v) for t,(u,v) in enumerate(st)])
 # keep the leading edge in the same plane as the posts
 if i in (0,10) and j<2:
  q[:,1]=np.maximum(-.631,q[:,1])
 # shaded slate skins, cut longways
 light=np.dot(N,[-.43,-.38,.82])
 flip=i in (0,1,3,4,6,9,10)
 low,high=[(.201,.96),(.039,.855),(.103,.812),(.018,.706)][j]
 if i==11:low=.21
 vmap=high-st[:,1]*(high-low)
 if light>.69 and j>1 and wave(3)>.54 and i not in [10,11]:
  name='top';vmap=.99-st[:,1]*.973
 elif (j==3 and i in [0,2,5,7,9,10,11]) or (j==2 and i in [1,3,8,10]) or (j==1 and i in [1,4,9]) or (j==0 and i in [1,9]):
  name='moss'
  vmap=.997-st[:,1]*(.97 if j==3 else .74)
 else:name='slate'
 umap=.008+.98*st[:,0]
 if name=='moss':
  umap=(umap-umap.min())/np.ptp(umap)
  vmap=(vmap-vmap.min())/np.ptp(vmap)
 if name=='slate' and i==7 and j==0:
  vmap=1-st[:,1]
 face(q,name,np.c_[1-umap if flip else umap,vmap])
 for a in range(4):
  b=(a+1)%4;f=A([p[a],p[b],q[a*2+1],q[a*2]])
  edge=['shade','slate','top','slate'][a]
  if a==2 and (j==3 or i in [[0,2,4,6,9],[1,4,7,10],[0,2,5,7,9]][j]):edge='moss'
  if a in [1,3] and np.dot(unit(np.cross(f[1]-f[0],f[3]-f[0])),[-.61,-.12,.68])>.615 and j>0:edge='top'
  if edge=='moss' and name!='moss' and j!=3:edge='slate'
  if edge=='shade':uv=rect(.014,.94,.97,.09)
  elif edge=='moss':uv=rect(.027,.008,.973,.79)
  elif a==2:uv=rect(.04,.67,.945,.149)
  elif edge=='top':uv=rect(.145,.76,.915,.383)
  else:uv=rect(.013,.992,.982,.249)
  face(f,edge,uv)
  ckey=edge
  face([p[b],q[b*2],q[a*2+1]],ckey,[(.12,.93),(.82,.6),(.253,.114)])
def hill():
 stages=A(cuts)
 for j,(r,q) in enumerate(zip(stages,stages[1:])):
  for i in range(11 if j<2 else 12):
   b=(i+1)%12
   facet(A([r[i],r[b],q[b],q[i]]),i,j)
 # Sweep the tunnel into the rock and across the backboard
 prev=None
 for j,r in enumerate(stages[:3]):
  a,b=r[-1],r[0]
  l=A([a[0]+.07,.82,a[2]])
  h=A([b[0]-.07,.82,b[2]])
  if not j:
   prev=a,l,h,b
   a,b=map(lambda x:x.copy(),[a,b])
   aa,ll,hh,bb=prev
   a[2]=b[2]=-.03
   a[:2]=.65*aa[:2]+.35*stages[1,-1,:2];b[:2]=.65*bb[:2]+.35*stages[1,0,:2]
   l=A([a[0]+.07,.82,a[2]]);h=A([b[0]-.07,.82,b[2]])
   face([aa,ll,l],'shade',[(0,1),(1,1),(1,0)])
   face([hh,bb,h],'shade',[(0,1),(1,1),(0,0)])
   face([ll,hh,h,l],'slate',rect(.014,1,.984,.27))
   a,b=aa,bb
  if j:
   aa,ll,hh,bb=prev
   face([aa,ll,l,a],'slate',rect(.04,.99,.89,.41))
   face([hh,bb,b,h],'slate',rect(.04,.99,.89,.41))
   def dv(p):return .988-(p[2]+.03)/3.51
   face([ll,hh,h,l],'door',[(0,dv(ll)),(1,dv(hh)),(1,dv(h)),(0,dv(l))])
  prev=a,l,h,b
 face(prev,'shade',rect(0,1,1,0))
 top=stages[-1];o=top.mean(0);o[2]=6.411
 for i in range(12):
  p=A([o,top[i],top[(i+1)%12]])
  face(p,'moss',[(.37,.054),(.012,.635),(.979,.635)])
def mouth():
 m=Mesh('mouth',1500)
 hill()
 print('slate',m.count())
 for s in (-1,1):
  canal.upright(s*1.542,-.574,-.55,3.208,.439,.377,-s*.207)
  beam([(s*1.195,-.567,2.333),(s*.531,-.542,3.159)],[.235,.165],'tar',n=6,axis=(0,1,0),span=(.16,.72))
  l,r=s*.45-.05,s*.45+.05
  for a,b in [((l,.041),(l,.16)),((l,.16),(r,.16)),((r,.16),(r,.041))]:
   face([(a[0],-3.3,a[1]),(b[0],-3.3,b[1]),(b[0],.82,b[1]),(a[0],.82,a[1])],*strip('edge' if a[1]==b[1] else 'iron',0,1,1,0))
 canal.lintel(3.943,-.598,3.331,.492,.509)
 # Oval mail service crest
 q,l,r=[ellipse(0,3.855,-y,1.632*f,.948*f,12)[:,[0,2,1]]*[1,-1,1] for y,f in [(-.325,.84),(-.842,1),(-.914,.927)]]
 connect(q,l,band('tar',repeat=6));connect(l,r,band('oak',repeat=6,hi=.4))
 cap(r,'sign',False,(0,2))
 yard.lantern(1.427,-.911,2.334,.8,True)
 print('incl framing',m.count())
 for data in [(-.496,1.99,5.889,1.212,1.221,.801,7,2),(.272,2.53,6.078,1.563,1.815,.616,8,1),(1.062,2.631,5.737,1.234,1.283,.718,7,3),(-3.937,.858,3.194,.861,.894,.909,6,2),(4.951,-.918,1.318,1.205,.918,.682,6,5),(-4.581,-1.152,1.126,1.505,1.108,.694,6,4),(-1.722,.967,4.877,.957,.839,.763,6,2),(4.241,.562,3.364,.977,.965,.728,6,2),(1.28,1.824,5.522,.881,.794,.729,6,5)]:
  flowers(*data)
 return m
