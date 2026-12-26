"""Lofted, hand-sectioned meshes. Work in the game's XYZ, Y up, metres.
A chart uses local bottom-to-top UVs, in its own rectangle of the 512 atlas.
"""
import numpy as np, math, collections
from math import pi, sin, cos, sqrt
from paint import Atlas, Paint

class Form:
 def __init__(s,name):
  s.name=name;s.v=[];s.faces=[]
 def point(s,*xyz):
  s.v.append(tuple(xyz));return len(s.v)-1
 def face(s,idx,uv):
  if len(idx)==4:
   a,b,c,d=[np.array(s.v[i]) for i in idx]
   # prefer a short diagonal except where it would fold the quad
   def quality(x,y,z):
    return np.linalg.norm(np.cross(y-x,z-x))/(sum((a-b)@(a-b) for a,b in [(x,y),(x,z),(y,z)])+1e-12)
   k=int(min(quality(a,b,c),quality(a,c,d))<min(quality(b,c,d),quality(b,d,a))-1e-6)
   for t in [[0,1,2],[2,3,0]]:
    s.face([idx[(i+k)%4] for i in t],[uv[(i+k)%4] for i in t])
  else:
   assert len(idx)==3
   s.faces.append((list(idx),list(uv)))
 def join(s,r0,r1,chart,v0=0,v1=1,skip=(),u=None,closed=True):
  n=len(r0);assert len(r1)==n
  if u is None:u=np.linspace(0,1,n+int(closed))
  for i in range(len(u)-1):
   if i in skip:continue
   j=(i+1)%n
   s.face([r0[i],r0[j],r1[j],r1[i]],[chart(u[i],v0),chart(u[i+1],v0),chart(u[i+1],v1),chart(u[i],v1)])
 def cap(s,r,chart,axes=(0,2)):
  x=np.array([s.v[i] for i in r]);c=s.point(*x.mean(0))
  p=x[:,axes];p=(p-p.min(0))/np.maximum(np.ptp(p,0),1e-8)
  for i in range(len(r)):
   s.face([r[i-1],r[i],c],[chart(*p[i-1]),chart(*p[i]),chart(.5,.5)])
 def orient(s):
  edges=collections.defaultdict(list)
  for f,(v,uv) in enumerate(s.faces):
   for a,b in zip(v,v[1:]+v[:1]):edges[min(a,b),max(a,b)].append((f,a>b))
  adj=collections.defaultdict(list)
  for e,p in edges.items():
   assert len(p)==2,(s.name,e,p,[s.v[i] for i in e])
   (a,d),(b,t)=p
   adj[a].append((b,d==t));adj[b].append((a,d==t))
  flip={};s.shells=0
  for a in range(len(s.faces)):
   if a in flip:continue
   s.shells+=1
   q=[a];flip[a]=False
   for n in q:
    for i,t in adj[n]:
     if i not in flip:q.append(i);flip[i]=flip[n]^t
     else:assert flip[i]==flip[n]^t
   vol=sum((-1 if flip[i] else 1)*np.linalg.det([s.v[v] for v in s.faces[i][0]]) for i in q)
   for i in q:
    if flip[i]^(vol<0):s.faces[i]=[a[::-1] for a in s.faces[i]]
  assert len(set(tuple(np.round(v,6)) for v in s.v))==len(s.v)
  return s
 def loop(s,y,r,n=8,z=0,ratio=1,offset=0):
  return [s.point(r*cos(2*pi*i/n+offset),y,z+r*ratio*sin(2*pi*i/n+offset)) for i in range(n)]
 def shaft(s,sections,chart,base,n=8,ratio=1,offset=0,endpoint=None,holes={}):
  loops=[];h=[]
  for i,section in enumerate(sections):
   y,r,z=(*section,0)[:3]
   loops.append(endpoint if endpoint is not None and i==len(sections)-1 else s.loop(y,r,n,z,ratio,offset))
   h.append(y)
   if i:
    v=lambda j:(h[j]-h[0])/(sections[-1][0]-h[0])
    s.join(loops[-2],loops[-1],chart,v(-2),v(-1),holes.get(i,()))
  s.cap(loops[0],base)
  return loops

def great(A):
 m=Form('great')
 side=[A.tile(6+134*i,6,124,500,'blade',i) for i in range(2)]
 long=[A.tile(274+i*34,6,24,500,'steel_side',i) for i in range(2)]
 hand=A.tile(343,6,163,346,'handle','great',-.34,.1)
 base=A.tile(346,364,53,53,'cap')
 top=A.tile(343,429,163,23,'steel_side',2)
 heel=A.tile(343,462,163,20,'steel_side',3)
 bores=[A.tile(411,364+21*i,94,11,'hole') for i in range(3)]
 holes=[.321,.817,1.311]
 ys=[.1]+sorted([h+y for h in holes for y in [-.027,0,.027]]+[.925,.938,.963,.975,1.45])
 # Ground land and blunt spine. The depression on the hone fades across its width.
 grids=[]
 for k,s in enumerate([-1,1]):
  rows=[]
  for y in ys:
   bite={.938:.0039,.963:.0047}.get(y,0)
   zs=[-.060,-.030,-.008,.061-bite*.6,.110-bite]
   if y==.1:zs=[-.060,-.024,.024,.061,.110]
   rows.append([m.point(s*t,y,z) for z,t in zip(zs,[.011,.011,.011,.010,.006])])
  grids.append(rows)
  uv=lambda p:side[k]((m.v[p][2]+.06)/.17,(m.v[p][1]-.1)/1.35)
  for i in range(len(ys)-1):
   for j in range(4):
    if j in [0,1] and any(abs((ys[i]+ys[i+1])*.5-h)<.026 for h in holes):continue
    f=[rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]]
    m.face(f,[uv(p) for p in f])
 for i,h in enumerate(holes):
  r=ys.index(h);loops=[]
  for k,s in enumerate([-1,1]):
   grid=grids[k]
   rim=[grid[r+a][1+b] for a,b in [(0,1),(1,1),(1,0),(1,-1),(0,-1),(-1,-1),(-1,0),(-1,1)]]
   # reclaim the centre vertex in the opening
   for j,rad in enumerate([.010]):
    ring=[]
    for t in range(8):
     p=(s*(.011-.003*j),h+rad*sin(pi*t/4),-.030+rad*cos(pi*t/4))
     if t==0 and j==0:v=grid[r][1];m.v[v]=p
     else:v=m.point(*p)
     ring.append(v)
    for t in range(8):
     f=[rim[t-1],rim[t],ring[t],ring[t-1]]
     m.face(f,[side[k]((m.v[p][2]+.06)/.17,(m.v[p][1]-.1)/1.35) for p in f])
    rim=ring
   loops.append(rim)
  m.join(*loops,bores[i])
 for j,c in zip([0,-1],long):
  for i,(a,b) in enumerate(zip(ys,ys[1:])):
   m.join([g[i][j] for g in grids],[g[i+1][j] for g in grids],c,(a-.1)/1.35,(b-.1)/1.35,closed=False)
 for j,c in [(0,heel),(-1,top)]:
  m.join(grids[0][j],grids[1][j],c,u=[(m.v[t][2]+.06)/.17 for t in grids[0][j]],skip=[1] if j==0 else [],closed=False)
 sec=[(-.34,.015),(-.333,.02),(-.300,.0185),(.012,.018),(.018,.022),(.038,.022),(.044,.0185),(.066,.019),(.073,.023),(.094,.023)]
 # Rectangular tang changes to a round two-hand grip

 rings=m.shaft(sec,hand,base,6,1.0,-pi/2)
 for R in rings:
  for p in R:
   x,y,z=m.v[p];m.v[p]=(x*1.13,y,z)
 # bridge from last six-sided section to square outlet, using dedicated UV
 collar=A.tile(343,492,163,13,'steel_side',4)
 a,b=grids[0][0],grids[1][0]
 outlet=[b[1],b[2],a[2],a[1]]
 transition(m,rings[-1],outlet,collar,[1,2,4,5])
 return [m]
def transition(m,loop,quad,uv,corners):
 n=len(loop)
 for j,a in enumerate(corners):
  b=corners[(j+1)%4] if j<3 else corners[0]+n
  l,r=quad[j],quad[(j+1)%4]
  left,right=(a-corners[0])/n,(b-corners[0])/n
  mid=(a+b)//2
  for t in range(a,b):
   m.face([loop[t%n],loop[(t+1)%n],l if t<mid else r],[uv((t-corners[0])/n,0),uv((t+1-corners[0])/n,0),uv(left if t<mid else right,1)])
  m.face([l,loop[mid%n],r],[uv(left,1),uv((mid-corners[0])/n,0),uv(right,1)])

def knife(A):
 m=Form('knife')
 grip=A.tile(6,6,149,287,'handle','knife',-.09,.06)
 base=A.tile(6,305,66,54,'cap')
 heel=A.tile(6,389,148,28,'steel_side',3)
 edge=A.tile(6,429,148,70,'steel_side',2)
 sides=[A.tile(166+175*k,6,165,500,'knife',k) for k in range(2)]
 strips=[A.tile(83+36*k,303,26,55,'steel_side',k) for k in range(2)]
 sec=[(-.09,.012),(-.086,.0152),(-.046,.0151),(.003,.015),(.006,.0168),(.035,.0158),(.052,.017),(.056,.015)]
 ring=m.shaft(sec,grip,base,n=8,offset=-pi/2)[-1]
 # curved hollow sides, a slightly battered asymmetric cutting edge
 rows=[(.06,.045,0,0),(.074,.044,-.001,0),(.099,.040,0,0),(.146,.034,0,0),(.195,.0305,-.001,0),(.231,.030,-.001,0),(.266,.032,0,0),(.306,.038,.0002,.5),(.32,.042,0,1),(.339,.045,0,1)]
 grids=[]
 for k,s in enumerate([-1,1]):
  g=[]
  for y,w,z,sl in rows:
   g.append([m.point(s*(.006 if y==.339 else (.0061 if abs(t)==1 else .0085)),y+sl*.041*(t+1)/2,z+t*w) for t in [-1,-.35,.35,1]])
  grids.append(g)
  for i in range(len(g)-1):
   for j in range(len(g[0])-1):
    f=[g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]]
    m.face(f,[sides[k]((m.v[t][2]+.045)/.09,(m.v[t][1]-.06)/.32) for t in f])
 for j,c in zip([0,-1],strips):
  for i in range(len(rows)-1):
   m.join([g[i][j] for g in grids],[g[i+1][j] for g in grids],c,i/(len(rows)-1),(i+1)/(len(rows)-1),closed=False)
 a,b=[g[0] for g in grids]
 m.join(a,b,heel,u=[0,.325,.675,1],skip=[1],closed=False)
 m.join(*[g[-1] for g in grids],edge,closed=False)
 transition(m,ring,[b[1],b[2],a[2],a[1]],A.tile(6,369,148,11,'steel_side',4),[1,3,5,7])
 return [m]

def axe(A):
 m=Form('axe')
 # z, centre, half-height, half-thickness, curve of the bit
 sec=[(-.060,.401,.025,.021,0),(-.054,.401,.032,.028,0),(-.045,.400,.035,.030,0),(-.032,.399,.033,.029,0),(-.025,.400,.039,.033,0),(-.016,.397,.039,.032,0),(.016,.397,.040,.031,0),(.031,.398,.031,.024,0),(.068,.398,.033,.019,0),(.11,.398,.050,.012,.009),(.130,.405,.055,.006,.013)]
 # ring begins on underside from negative X to positive X
 rings=[]
 for z,y,h,w,c in sec:
  rings.append([m.point(i*w,y+j*h,z-c*j*j) for i,j in [(-.52,-1),(.52,-1),(.88,-.88),(1,-.52),(1,.2),(.94,.78),(.55,1),(-.55,1),(-.94,.78),(-1,.2),(-1,-.52),(-.88,-.88)]])
 head=[A.tile(6,6+k*211,303,201,'axe',k) for k in range(2)]
 for i,(p,q) in enumerate(zip(rings,rings[1:])):
  for k,ind in enumerate([[0,11,10,9,8,7],[1,2,3,4,5,6]]):
   m.join([p[j] for j in ind],[q[j] for j in ind],lambda u,v:head[k](v,u),(sec[i][0]+.06)/.19,(sec[i+1][0]+.06)/.19,u=[0,.08,.23,.59,.87,1],closed=False)
 lows=A.tile(7,430,302,32,'underaxe')
 highs=A.tile(7,474,302,32,'overaxe')
 for j,chart in [(0,lows),(6,highs)]:
  for i,(p,q) in enumerate(zip(rings,rings[1:])):
   if j==0 and i in [2,5]:continue
   m.join(p[j:j+2],q[j:j+2],lambda u,v:chart(v,u),(sec[i][0]+.06)/.19,(sec[i+1][0]+.06)/.19,closed=False)
 m.cap(rings[0],A.tile(319,375,65,65,'poll'),(0,1))
 m.cap(rings[-1],A.tile(320,452,62,54,'steel_side',2),(0,1))
 grip=A.tile(319,6,127,356,'handle','axe',-.14,.349)
 base=A.tile(396,378,47,47,'cap','light')
 handle=[(-.14,.014,.002),(-.136,.017,.002),(-.117,.017,.001),(-.024,.0155),(.176,.0153,-.001),(.321,.016),(.349,.017)]
 ring=m.shaft(handle,grip,base,8,1.08,-pi/2)[-1]
 def socket(i):return [rings[i][1],rings[i+1][1],rings[i+1][0],rings[i][0]]
 transition(m,ring,socket(5),A.tile(396,437,49,19,'shadow'),[1,3,5,7])
 # short tied tail emerging below the bunch of linen
 tail=A.tile(457,8,49,184,'rag')
 r0=None
 for i,(y,z,x,r,w) in enumerate([(.305,-.069,.010,.007,.008),(.316,-.064,.005,.009,.012),(.330,-.054,.001,.007,.009),(.343,-.049,-.004,.0068,.0075),(.352,-.046,-.005,.009,.010),(.360,-.044,0,.009,.008)]):
  ring=[m.point(x+r*cos(t*pi/3-pi/2),y+(.004*sin(t*pi/3) if not i else 0),z+w*sin(t*pi/3-pi/2)) for t in range(6)]
  if i:m.join(r0,ring,tail,(i-1)/5,i/5)
  else:m.cap(ring,A.tile(460,207,45,30,'rag'))
  r0=ring
 transition(m,ring,socket(2),A.tile(460,249,45,18,'shadow'),[1,2,4,5])
 return [m]

def board(A):
 m=Form('board')
 # outline of a worn plank with rolled felt at the lower lip
 xs=[-.420,-.403,-.349,-.255,-.215,-.022,.022,.215,.255,.349,.403,.420]
 zs=[-.170,-.104,-.018,.018,.138,.170]
 surfaces=[]
 for k,sg in enumerate([-1,1]):
  chart=A.tile(6,6+k*164,396,154,'plank',k)
  g=[]
  for i,x in enumerate(xs):
   line=[]
   for j,z in enumerate(zs):
    e=(0 if abs(x)<.39 else (.008 if abs(x)<.41 else .019 if abs(x)<.415 else .038))
    zz=z-e*(np.sign(z)*(abs(z)/.17)**5)+.002*sin(22*x+3*j)*float(abs(z)>.1)
    xx=x
    t=.015+(.006 if z<-.10 else 0)-(.004 if abs(x)>.415 or j in (0,5) else 0)
    line.append(m.point(xx,.965+sg*t,zz))
   g.append(line)
  surfaces.append(g)
  for i in range(len(xs)-1):
   for j in range(len(zs)-1):
    if k==0 and j==2 and i in [3,5,7]:continue
    f=[g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]]
    m.face(f,[chart((m.v[p][0]+.42)/.84,(m.v[p][2]+.172)/.344) for p in f])
 for i,c in enumerate([0,-1]):
  m.join(*[[r[c] for r in g] for g in surfaces],A.tile(6,334+32*i,396,22,'lip',i),u=[(x+.42)/.84 for x in xs],closed=False)
  m.join(*[g[c] for g in surfaces],A.tile(6+127*i,484,117,22,'endgrain'),u=[(z+.17)/.34 for z in zs],closed=False)
 sec=[(-.40,.016),(-.393,.0205),(-.335,.018),(.645,.021),(.658,.022),(.712,.022),(.745,.018),(.935,.021)]
 poles=m.shaft(sec,A.tile(413,6,93,445,'handle','board',-.4,.935),A.tile(462,464,42,42,'cap'),8,1,-pi/8,holes={5:[0,4]})
 g=surfaces[0]
 def socket(i):return [g[i+1][2],g[i+1][3],g[i][3],g[i][2]]
 transition(m,poles[-1],socket(5),A.tile(274,483,128,22,'shadow'),[0,1,4,5])
 for k,s in enumerate([-1,1]):
  chart=A.tile(6+202*k,398,194,74,'strut',k)
  b=4 if k==0 else 0
  loop=[poles[4][b],poles[4][b+1],poles[5][b+1],poles[5][b]]
  if k==0:loop=[loop[i] for i in [1,0,3,2]]
  v0=0
  for t,x,y,d,h in [(.18,.060,.730,.013,.015),(.91,.209,.916,.013,.016)]:
   q=[m.point(s*(x+a*d),y-a*d,z*h) for a,z in [(1,-1),(1,1),(-1,1),(-1,-1)]]
   m.join(loop,q,lambda u,v:chart(v,u),v0,t)
   loop=q;v0=t
  q=socket(3 if k==0 else 7)
  if k==0:q=[q[i] for i in [3,2,1,0]]
  m.join(loop,q,lambda u,v:chart(v,u),v0,1)
 return [m]

def spool(A):
 m=Form('spool')
 handle=A.tile(408,6,98,280,'handle','spool',-.14,.310)
 sec=[(-.140,.014),(-.134,.018),(-.112,.017),(.278,.016),(.310,.023)]
 ring=m.shaft(sec,handle,A.tile(413,300,41,41,'cap'),8)[-1]
 # discs are turned with the core. Tangent edges of rope are carved in the profile too.
 prof=[(.310,.117),(.33,.120),(.33,.091),(.348,.095),(.373,.091),(.397,.095),(.420,.091),(.441,.095),(.465,.091),(.493,.095),(.510,.092),(.510,.12),(.530,.118)]
 # Sixteen facets around the cheeks
 rims=[m.loop(y,r,16) for y,r in prof]
 bottom=A.tile(6,6,189,189,'disc',0);top=A.tile(206,6,189,189,'disc',1)
 def polar(idx,chart):
  x,y,z=m.v[idx];return chart(.5+x/.24,.5+z/.24)
 for i in range(8):
  a=ring[i];b=ring[(i+1)%8];q=rims[0]
  for f in [[a,q[2*i],q[2*i+1]],[a,q[2*i+1],b],[b,q[2*i+1],q[(2*i+2)%16]]]:
   m.face(f,[polar(p,bottom) for p in f])
 m.cap(rims[-1],top)
 # unwrap both annuli, keeping tangential grain
 for i,k in enumerate([1,10]):m.join(rims[k],rims[k+1],A.tile(6,206+i*29,389,18,'flange',i))
 for i,k in enumerate([0,11]):m.join(rims[k],rims[k+1],A.tile(6,264+i*36,389,26,'rim',i))
 hemp=A.tile(6,337,390,169,'hemp')
 for k in range(2,10):
  v=lambda i:(prof[i][0]-.33)/.18
  m.join(rims[k],rims[k+1],hemp,v(k),v(k+1))
 # independent removable end. It leaves the rim and hangs clear of the lower disc.
 end=Form('end')
 tail=A.tile(408,352,98,154,'end')
 path=[(.519,.116,-.011,.0088),(.498,.143,.003,.010),(.457,.154,.011,.010),(.383,.148,.025,.010),(.314,.155,.021,.009),(.267,.174,.009,.017)]
 for k,(y,z,x,r) in enumerate(path):
  q=[end.point(x+r*cos(t*2*pi/5),y+(r*.82 if k==0 else .002 if k<5 else .009)*sin(t*2*pi/5),z+r*sin(t*2*pi/5)*(.55 if k==0 else 1)) for t in range(5)]
  if k==0:
   for idx in q:
    a,b,c=end.v[idx]
    end.v[idx]=(a,b,.120-.10*(b-.510)+.198912*a+.00028)
  if k:end.join(last,q,tail,(.519-path[k-1][0])/.252,(.519-y)/.252)
  if k in (0,5):
   # slightly lobed tuft cap
   c=A.tile(465,298+k*5,40,14,'shadow')
   p=[c(.5+.49*cos(t*2*pi/5),.5+.49*sin(t*2*pi/5)) for t in range(5)]
   for j in range(1,4):end.face([q[i] for i in [0,j,j+1]],[p[i] for i in [0,j,j+1]])
  last=q
 return [m,end]

def quilt(A):
 m=Form('quilt')
 # Unequal quilting, edges roll around to the middle fold. Four deep corners
 # and two pull-ins on either side where the binding has taken a set.
 # Compact 7x7 grid on both faces, one additional band at the open folds
 fs=[A.tile(6+254*i,6,245,263,'quilt',i) for i in range(2)]
 g=[]; coords=[-1,-.79,-.51,-.13,.13,.49,.79,1]
 for k,sg in enumerate([1,-1]):
  grid=[]
  for i,u in enumerate(coords):
   line=[]
   for j,v in enumerate(coords):
    x=.25*u;y=.28*v
    if abs(u)==1:x-=u*(.017+.019*abs(v)**8+.004*cos(8*v-.38))
    if abs(v)==1:y-=v*(.017+.018*abs(u)**8+.004*cos(8*u+.86))
    y+=.009*u-.011*(1-u*u)+.002*cos(12*u-5*v)
    x+=.0028*sin(7*v+4*u)
    depress=.012*math.exp(-((abs(u)-abs(v))/.135)**2)
    if abs(u)==1 or abs(v)==1:depth=.044-.006*abs(u*v)-depress*.35
    else:depth=.068+.004*cos(10*u-12*v)-depress-.009*float(max(abs(v),abs(u))==.79)
    if k:
     x=[x,-.184,-.109,-.017,.017,.107,.15,x][i]
     y=[y,-.130,-.094,-.037,.032,.094,.130,y][j]
    line.append(m.point(x,y,.132+sg*depth))
   grid.append(line)
  g.append(grid)
  for i in range(7):
   for j in range(7):
    q=[grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]]
    ix=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
    if k and i in [3,5] and j in [1,5]:continue
    def mapping(a,b):
     if k:
      x,y,z=m.v[grid[a][b]]
      return fs[k](.5+.50*(x/.238 if a not in (0,7) else coords[a]),.5+.50*(y/.264 if b not in (0,7) else coords[b]))
     return fs[k](.5+.50*coords[a],.5+.50*coords[b])
    m.face(q,[mapping(a,b) for a,b in ix])
 def loops(grid):
  return [grid[i][j] for i,j in ([(i,0) for i in range(7)]+[(7,j) for j in range(7)]+[(i,7) for i in range(7,0,-1)]+[(0,j) for j in range(7,0,-1)])]
 a,b=map(loops,g)
 belts=[a]
 for k,z in enumerate([.132]):
  row=[]
  for t,(p,q) in enumerate(zip(a,b)):
   x,y,d=m.v[p]
   u,v=coords[t%7],t//7
   dr=.014+.004*cos(u*6+1.6*k+.9*v)-.009*abs(u)**12
   if v==1:dr+=.002
   x+=dr*([0,1,0,-1][v] if t%7 else [-.8,.8,.8,-.8][v])
   y+=dr*([-1,0,1,0][v] if t%7 else [-.8,-.8,.8,.8][v])
   row.append(m.point(x,y,z+.005*sin(t*.92+k)))
  belts.append(row)
 belts.append(b)
 for j in range(4):
  chart=A.tile(6+254*(j%2),280+(j//2)*74,244,48 if j==2 else 63,'fold',j)
  for i in range(2):
   parts=[[r[(7*j+p)%28] for p in range(8)] for r in belts[i:i+2]]
   u=[.5+.5*c for c in coords]
   if j==1 and i==0:
    # open, undulating double roll, with a pinched crease at its centre
    L,R=parts
    extra=[m.point(m.v[R[h]][0]+.001,m.v[R[h]][1],.153+.002*cos(h)) for h in range(8)]
    for h in range(1,7):
     x,y,z=m.v[R[h]];m.v[R[h]]=(x-.010,y,z-.005)
    m.join(L,extra,chart,0,.235,u=u,closed=False)
    m.join(extra,R,chart,.235,.5,u=u,closed=False)
    for h in [0,-1]:
     q=[L[h],extra[h],R[h]]
     tri=A.tile(6 if h==0 else 49,410,28,9,'shadow')
     m.face(q,[tri(0,0),tri(.5,1),tri(1,0)])
   else:m.join(*parts,chart,[0,.50][i],[.5,1][i],u=u,closed=False)
 # Back bindings lift away from the cloth to form two open holds for hand and arm.
 grid=g[1]
 for k in range(2):
  i=k*2+3
  c=A.tile(6+k*251,430,240,76,'strap',k)
  def sock(j):return [grid[i][j],grid[i+1][j],grid[i+1][j+1],grid[i][j+1]]
  q=sock(1);v0=0
  # The hand loop narrows at the grip, the forearm loop flares.
  for t,y,z,w,h,theta in [(.16,-.105,.037,.015,.012,1),(.32,-.066,.004,.014,.013,.48),(.50,0,0,.015,.014,0),(.68,.066,.004,.014,.013,-.48),(.84,.105,.037,.015,.012,-1)]:
   if k:z-=.051*sin(pi*t);w+=.005;h=.009
   loop=[m.point((.127 if k else 0)+a*w+.003*cos(t*9+k),y-b*h*sin(theta),z-b*h*cos(theta)) for a,b in [(-1,1),(1,1),(1,-1),(-1,-1)]]
   m.join(q,loop,lambda u,v:c(v,u),v0,t);v0=t;q=loop
  m.join(q,sock(5)[::-1],lambda u,v:c(v,u),v0,1)
 return [m]

models={'leadcutter':great,'kindlingaxe':axe,'pushboard':board,'ropespool':spool,'rustknife':knife,'quilt':quilt}
limits=[520,460,460,560,300,420]
def build(key,source):
 a=Atlas(source)
 meshes=[m.orient() for m in models[key](a)]
 print(key,[(m.name,len(m.v),len(m.faces),m.shells) for m in meshes],flush=True)
 return meshes,a
