from geom import *
def stonefoot(x,y,width,depth,z,h,deep=False):
 rings=[ring(x+dx*width,y,z+t*(h-z),width*s,depth*s,c) for t,s,dx,c in [(0,.975,0,.29),(.85,.948,.01,.30),(1,.80,-.015,.27)]]
 for j,(l,r) in enumerate(zip(rings,rings[1:])):
  def skin(i,f):
   u=(i%3)*.17
   if j==1:return 'top',rect(u,.45,u+.66,.22)
   if deep:return 'wall',rect(0,.99,.99,.36)
   return 'slate' if i%2==0 else 'shade',rect(0,1,1,.46 if i%2==0 else 0)
  connect(l,r,skin)
 cap(rings[-1],'socket')
def lamp():
 m=Mesh('lamp',260)
 stonefoot(0,0,.80,.80,-.20,.30)
 pts=[(0,0,.30),(0,0,.54),(0,.014,.69),(.022,.027,1.74),(0,0,2.37),(0,-.053,2.53),(0,-.179,2.673),(0,-.385,2.808)]
 beam(pts,[.208,.184,.172,.14,.155,.16,.136,.121],'grain',n=5,bands={0:band('tar',repeat=3),1:band('band',repeat=4,span=.5),5:band('iron',repeat=3)})
 lantern(0,-.40,2.216,1,False)
 return m
def lantern(x,y,z,s,small):
 def cage(profile):
  return [ellipse(x,y,z+t*s,d*s,d*s,6,pi/6) for t,d in profile]
 lower=cage([(0,.329),(.048,.379),(.108,.403),(.142,.321)])
 connect(lower[0],lower[1],band('green',repeat=3,lo=.48))
 connect(lower[1],lower[2],band('band',repeat=3,span=.38))
 connect(lower[2],lower[3],band('green',repeat=3,hi=.48))
 cap(lower[0],'iron',True)
 if not small:cap(lower[3],'green')
 roof=cage([(.495,.326),(.525,.445),(.573,.451),(.635,.236),(.71,.108),(.736,.087)])
 if not small:cap(roof[0],'iron',True)
 for j,(a,b) in enumerate(zip(roof,roof[1:])):
  connect(a,b,band(['iron','green','roof','green','iron'][j],repeat=3,span=[.43,.55,1,.41,.28][j]))
 cap(roof[-1],'green')
 if small:connect(lower[-1],roof[0],'glass')
 else:
  for i in [0,2,3,5]:
   a=pi*i/3+pi/6
   beam([(x+r*cos(a),y+r*sin(a),z+t) for t,r in [(.127,.139),(.519,.159)]],[.056,.058],'green',axis=(cos(a),sin(a),0),n=5,span=(.25,.62))
def flame():
 m=Mesh('flame',32)
 rs=[ellipse(x,-.40,h,w,d,5,a) for x,h,w,d,a in [(0,2.39,.202,.227,.18),(-.009,2.47,.321,.352,.026),(.036,2.574,.159,.194,.11)]]
 def st(i,j):
  return (.5+.41*cos(i*tau/5-.295),[.85,.61,.32][j])
 for i in range(5):
  n=(i+1)%5
  for j in range(2):
   p=rs[j];q=rs[j+1]
   face([p[i],p[n],q[n],q[i]],'fire',[st(i,j),st(n,j),st(n,j+1),st(i,j+1)])
  face([rs[2][i],rs[2][n],[-.048,-.429,2.72]],'fire',[st(i,2),st(n,2),(.46,0)])
  face([rs[0][n],rs[0][i],[-.019,-.4,2.34]],'fire',[st(n,0),st(i,0),(.5,1)])
 return m
def tub(full=False):
 m=Mesh('tub-full' if full else 'tub',620 if full else 520)
 for s in (-1,1):
  for t in (-1,1):wheel(s*.45,t*.50,.36,.24,.114,n=12)
 # rounded twelve-sided coaming flows over into the inside
 def rounded(w,d,z,c):
  a=w*.5;b=d*.5
  return A([(x,y,z+.009*cos(3*x+2*y)) for x,y in [(-a+c,-b),(a-c,-b),(a-.27*c,-b+.24*c),(a,-b+c),(a,b-c),(a-.24*c,b-.25*c),(a-c,b),(-a+c,b),(-a+.24*c,b-.25*c),(-a,b-c),(-a,-b+c),(-a+.25*c,-b+.24*c)]])
 sizes=[(.775,1.56,.356,.14),(.78,1.61,.567,.151),(1.117,1.76,.625,.134),(1.145,1.811,.694,.143),(1.235,1.932,1.14,.166),(1.338,2.0,1.172,.184),(1.359,2.02,1.26,.185),(1.299,1.976,1.29,.167),(1.119,1.79,1.276,.143),(1.086,1.762,1.157,.142),(.948,1.61,.693,.111)]
 rs=[rounded(*v) for v in sizes]
 cap(rs[0],'tar',True)
 for j,(l,r) in enumerate(zip(rs,rs[1:])):
  def panel(i,f):
   corner=i%3!=0
   if j in (0,1):return 'tar',rect(.02,1,.65 if not corner else .18,.37)
   if j in (2,5):
    if corner:return 'iron',rect(.41,.95,.5,.11)
    return 'band',rect(.004,.98,.996 if i in (3,9) else .746,.028)
   if j==3:
    if corner:return 'tar',rect(.07,.21,.57,.82)
    return 'cart',rect(0,1,1,0)
   if j in (4,6,7,8):
    v,w=[(.65,1),None,(.19,0),(.07,.35),(.38,1)][j-4]
    return 'iron',rect(.06,w,.91 if not corner else .21,v)
   return 'pit',rect(.04,1,.97 if not corner else .20,0)
  connect(l,r,panel)
  if j==8 and full:break
 if not full:cap(rs[-1],'deck');return m
 # one continuous broken heap, slanted slabs along its crest
 bottom=rs[9]
 q=bottom*[.94,.95,0]+[0,0,1.28]
 q[:,2]+=[.03,.11,.04,-.015,.06,.02,.01,.10,.04,.01,.09,.05]
 top=bottom*[.65,.67,0]+[.027,.04,1.435]
 top[:,2]+=[-.045,.06,.04,.075,.078,.02,.012,-.02,.04,.02,-.024,-.013]
 for j,(l,r) in enumerate([(bottom,q),(q,top)]):
  connect(l,r,lambda i,f:('heap',rect(.12,.97,.94 if not i%3 else .37,.12)))
 cap(top,'heap')
 for x,y,z,w,d,ang,slope in [(.263,.297,1.467,.834,.764,-.21,.134),(.306,-.511,1.429,.632,.704,-.52,.163)]:
  def stone(t,h):
   b=ring(x,y,z+h,w*t,d*t,.42)
   b[1,0]-=.097;b[3,1]-=.05;b[5,0]+=.068
   return tilt(b,ang,slope)
  a,b,c=stone(1,-.24),stone(1,.048),stone(.86,.091)
  connect(a,b,band('slate',repeat=3,lo=.29))
  connect(b,c,band('top',repeat=3,lo=.09,hi=.21));cap(c,'top')
 # padded old letter bag, face canted up towards the sky
 def satchel(d,w,h,r):
  b=ring(0,0,d,w,h,r)
  return b@A([[.961,-.283,0],[.224,.76,.61],[-.173,-.586,.792]])+[-.183,-.303,1.49]
 a,b,c,d=[satchel(*v) for v in [(-.136,.51,.34,.3),(-.046,.647,.502,.27),(.044,.634,.484,.24),(.098,.565,.41,.24)]]
 for j,(l,r) in enumerate([(a,b),(b,c),(c,d)]):connect(l,r,band('tar' if j<2 else 'bag',repeat=2,lo=.075,hi=.148))
 face(d,'bag',proj(ring(0,0,.098,.565,.41,.24),(0,1)))
 return m
def saw():
 m=Mesh('saw',420)
 for s in [-1,1]:
  foot=[ring(s*x,0,z,w,d,.31) for x,z,w,d in [(1.174,-.25,.38,1.013),(1.174,.125,.363,1.02),(1.186,.24,.28,.866),(1.16,.542,.369,.927)]]
  for j,(l,r) in enumerate(zip(foot,foot[1:])):
   connect(l,r,band(['slate','top','wall','shade'][j],repeat=2,lo=[.44,.16,.02,0][j],hi=[1,.45,.31,.65][j]))
 rs=[ring(0,0,z,w,d,c) for z,w,d,c in [(.53,2.59,1,.17),(.557,2.744,1.085,.185),(.666,2.8,1.1,.19),(.71,2.71,1.025,.19)]]
 for j,(l,r) in enumerate(zip(rs,rs[1:])):
  connect(l,r,lambda i,f: (['shade','slate','top'][j],rect(0,[.88,.73,.37][j],1 if i%2==0 else .17,[.41,.25,.13][j])))
 cap(rs[-1],'top');cap(rs[0],'shade',True)
 # toothed half-blade, projected metal on each side
 n=11; pts=[(-.406+.126,.71),(-.406+.59,.71)]
 for i in range(n):
  for a,r in [(i+.22,.59),(i+.39,.533)]:
   pts.append((-.406+r*cos(a*pi/n),.71+r*sin(a*pi/n)))
 pts.append((-.996,.71))
 pts=pts[1:]
 l,r=[A([(x,y,z) for x,z in pts]) for y in [-.047,.047]]
 for i in range(len(l)-1):face([l[i],r[i],r[i+1],l[i+1]],'edge',rect(.11,0,.17,1))
 for p,rev in [(l,False),(r,True)]:
  face(p,'blade',(p[:,[0,2]]+[.996,-.71])*[.844,-.844]+[0,.50],rev)
 # two wooden cheeks and a curved shroud
 for side in (-1,1):
  beam([(-1.063,side*.254,.71),(-.928,side*.172,1.075),(-.788,side*.148,1.197)],[ (.297,.226),(.25,.142),(.232,.168)],'grain',axis=(0,1,0),n=6,span=(.12,.75),bands={1:band('band',repeat=4,span=.5)})
 beam([(-1.126,0,.754),(-1.11,0,.99),(-.89,0,1.193),(-.612,0,1.278)],[(.871,.162),(.646,.156),(.447,.159),(.34,.113)],'oak',axis=(0,1,0),box=.26,ends=('end','end'),span=(.21,.88))
 # half of a riven slab
 a,b,c=[tilt(ring(.895,-.08,h,w,d,.33),-.13,0) for h,w,d in [(.71,.626,.74),(.865,.65,.719),(.919,.57,.675)]]
 connect(a,b,band('slate',repeat=2,lo=.28));connect(b,c,band('top',repeat=2,hi=.23));cap(c,'top')
 return m
