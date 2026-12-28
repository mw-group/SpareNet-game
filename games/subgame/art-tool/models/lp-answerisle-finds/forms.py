# The two valves have scalloped margins and a tight hinge.
s=Surface('d-clam')
for j in range(2):
 n=22
 cx,cy=(-.187,.03) if not j else (.184,-.055)
 def local(x,y,z):
  a=[.22,-.39][j]+pi
  return (cx+.157*(cos(a)*x-sin(a)*y),cy+.155*(sin(a)*x+cos(a)*y),z+.009*x)
 pts=[]
 for i in range(n):
  a=tau*i/n
  x,y=sin(a),-cos(a)
  rr=(1+.044*(-1)**i)
  pts.append([x*rr*(1-.28*y),y*rr])
 rim=s.ring([local(x,y,.09+.008*(i%2==0)+.017*y) for i,(x,y) in enumerate(pts)])
 for b in range(2):
  k=tile(*( (142,140) if not b else (93,90) ),scallop,b,j)
  def uv(r):return [(.5+.49*x*r,.5+.49*y*r) for x,y in circle(n,-n/4)]
  inner=s.ring([local(.67*x,.68*y+.083,(.045 if b else .166)+.013*y+(-.003 if b else .009)*(i%2==0)) for i,(x,y) in enumerate(pts)])
  if b:s.bridge(inner,rim,k,0,0,ua=uv(.66),ub=uv(1))
  else:s.bridge(rim,inner,k,0,0,ua=uv(1),ub=uv(.66))
  s.fan(inner,s.pt(local(0,.14,.016 if b else .205)),k,0,0,b,uv(.66))
s=Surface('d-glass')
for j,(x,y,rx,ry) in enumerate([(-.158,-.01,.126,.099),(.127,-.084,.107,.121),(.002,.164,.126,.108)]):
 n=9;rings=[]
 for i,(r,z) in enumerate([(.62,.02),(.98,.062),(1,.126),(.78,.171)]):
  vs=[]
  for a,b in circle(n,j+.22):
   radius=r*(.93+.12*sin(3*atan2(b,a)+j)+.05*b)
   vs.append((x+rx*radius*a+.008*i/3,y+ry*radius*b,z+.028*(a*cos(2*j)-b*sin(2*j))+.007*sin(5*b+3*a)))
  rings.append(s.ring(vs))
 s.lathe(rings,[.13,.29,.58,.75],tile(142,76,jewel,j),(x,y,.015),(x+.016,y+.005,.182))
s=Surface("d-curio")
k=tile(242,212,message)
axis=norm([.327,-.941,.153]);right=norm(np.cross([0,0,1],axis));up=np.cross(axis,right)
def bottle(d,r=0,a=0):
 return A([0,.24,.13])+d*axis+r*(right*sin(a)-up*cos(a))
rings=[];vs=[]
for d,r,v in [(0,.103,.068),(.014,.136,.108),(.047,.15,.146),(.297,.146,.527),(.365,.125,.601),(.428,.061,.683),(.49,.055,.762),(.5,.075,.793),(.54,.075,.851),(.54,.052,.87),(.612,.061,.95)]:
 rings.append(s.ring([bottle(d,r,i*tau/10) for i in range(10)]));vs.append(v)
s.lathe(rings,vs,k,bottle(.027),bottle(.616))
s=Surface('d-crab')
n=16
def body(p,z,r):
 x,y=sin(p),-cos(p)
 return (r*x*.238*(1+.08*y),.004+r*y*.177,z+.009*cos(4*p))
rings=[s.ring([body(tau*(i/n-.5),z,r) for i in range(n)]) for r,z in ((.72,.071),(1,.164),(.90,.224))]
socks=s.lathe(rings,[.25,.55,.717],tile(300,144,carapace),(0,0,.054),(0,.001,.289),{0:[2,3,4,5,10,11,12,13],1:[6,9]})
def sq(x,y,z,w,h,turn,tilt=0):
 r=A([cos(turn),sin(turn),0]);up=A([-sin(turn)*sin(tilt),cos(turn)*sin(tilt),cos(tilt)])
 return s.ring([A([x,y,z])+a*w*r+b*h*up for a,b in [(-1,-1),(1,-1),(1,1),(-1,1)]])
def ziprows(a,b,k,lo,hi):
 i=j=0;N=len(a);M=len(b)
 while i<N or j<M:
  if (i+1)/N<=(j+1)/M:
   s.face([a[i%N],a[(i+1)%N],b[j%M]],k,[(i/N,lo),((i+1)/N,lo),(j/M,hi)])
   i+=1
  else:
   s.face([a[i%N],b[(j+1)%M],b[j%M]],k,[(i/N,lo),((j+1)/M,hi),(j/M,hi)])
   j+=1
for m in (-1,1):
 # extrude each walking leg through its own opening in the shell
 for j in range(3):
  a=socks[0][11+j if m==1 else 4-j]
  y=[-.113,.018,.159][j]; Y=[-.188,.023,.216][j]
  q=m*(1.57+[-.27,.07,.41][j])
  b=sq(m*.272,y*.78,.123,.022,.021,q)
  c=sq(m*(.357-.024*(j==2)),y,.165,.024,.024,q,-.22)
  base=A([m*(.388-.016*(j==2)),lerp(y,Y,.5),.083])
  d=s.ring([base+x*.022*A([cos(q),sin(q),0])+z*.028*A([sin(q)*.91,-cos(q)*.91,.414]) for x,z in [(-.91,-.54),(.91,-.54),(0,1)]])
  k=tile(45,76,limb,'leg')
  s.lathe([a,b,c],[0,.25,.465],k)
  ziprows(c,d,k,.465,.702)
  s.fan(d,s.pt((m*.425,Y,-.009)),k,.702,1)
 # wide stalks integrated into the top
 a=socks[1][9 if m==1 else 6]
 b=sq(m*.104,-.166,.217,.03,.027,.34*m,.94)
 E=circle(7,-2.5)
 c=s.ring([(m*.102+.051*x,-.193+y*.036,.258+.037*y) for x,y in E])
 k=tile(58,37,limb,'stalk')
 s.bridge(a,b,k,0,.42);ziprows(b,c,k,.42,1)
 s.fan(c,s.pt((m*.102,-.216,.286)),tile(72,72,iris),0,0,ua=[(.5+.489*x,.5+.489*y) for x,y in E])
 a=socks[0][10 if m==1 else 5]
 # wrist
 c=sq(.244*m,-.185,.137,.029,.031,.49*m)
 d=sq(.278*m,-.245,.159,.056,.055,.04*m)
 k=tile(92,84,limb,'palm')
 s.lathe([a,c,d],[0,.38,.59],k)
 def six(y,x,w,h,z,turn):
  return s.ring([(x*m+w*p,y+turn*m*p,z+h*t) for p,t in [(-1,-.56),(0,-1),(1,-.56),(1,.56),(0,1),(-1,.56)]])
 e=six(-.288,.278,.103,.089,.151,-.009)
 f=six(-.326,.271,.099,.061,.142,-.022)
 for j,ii in enumerate([[0,1,2],[2,3],[3,4,5],[5,0]]):
  p,q=d[j],d[(j+1)%4];r,t=e[ii[0]],e[ii[-1]]
  u,v=ii[0]/6,(ii[0]+len(ii)-1)/6
  if len(ii)==2:s.face([p,q,t,r],k,[(j/4,.59),((j+1)/4,.59),(v,.8),(u,.8)])
  else:
   w=e[ii[1]]
   for vs,uv in [([p,q,w],[(j/4,.59),((j+1)/4,.59),((u+v)/2,.8)]),([p,w,r],[(j/4,.59),((u+v)/2,.8),(u,.8)]),([w,q,t],[((u+v)/2,.8),((j+1)/4,.59),(v,.8)])]:s.face(vs,k,uv)
 s.bridge(e,f,k,.8,1)
 for side in [-1,1]:
  a=[f[i] for i in ([0,1,4,5] if side==-1 else [1,2,3,4])]
  big=side==m
  b=sq(.258*m+.073*side,-.36-.016*big,.137+.008*big,.027+.005*big,.039 if big else .03,-.24*m)
  c=sq(.24*m+.069*side,-.399-.044*big,.132,.017,.02,-.55*side)
  s.lathe([a,b,c],[0,.35,.72],tile(40,48,limb,'finger'),top=(.215*m+.031*side,-.421-.073*big,.129))
s=Surface("d-rope")
points=[[.554,-.201,.052],[.524,-.139,.052],[.459,-.115,.051],[.399,-.077,.051],[.353, .006,.052],[.297,.083,.052]]
for a in np.linspace(0,1,43):
 w=.70+tau*a*2.67;r=.271-.072*a+.005*cos(3*w+.4)
 points.append([r*cos(w),r*sin(w),.054+.265*a])
points=A(points)
rings=[]
for i,p in enumerate(points):
 d=norm(points[min(i+1,48)]-points[max(i-1,0)])
 right=norm(np.cross([0,0,1],d));up=np.cross(d,right)
 rings.append(s.ring([p+.050*(a*-up+b*right)*(1-.012*cos(i)) for a,b in circle(7)]))
s.lathe(rings,np.linspace(.006,.994,49),tile(63,864,cord),points[0]+[.004,-.01,0],points[-1]+(points[-1]-points[-2])*.13)
s=Surface("d-kelp")
n=8
bottom=s.ring([(.066*a,.066*b,-.032) for a,b in circle(n)])
mid=s.ring([(.067*a,.067*b,.049+.026*sin(23*j)) for j,(a,b) in enumerate(circle(n))])
k=tile(62,28,leaf,1)
s.fan(bottom,s.pt((0,0,-.041)),k,.56,0,True)
k=tile(68,78,leaf,4)
# tender curled growth in the middle of the rosette
a=s.ring([(.048*x+.012,.047*y-.006,.107+.01*y) for x,y in circle(8)])
b=s.ring([(.044*x-.016,.021*y-.025,.169+.014*x) for x,y in circle(8)])
s.lathe([mid,a,b],[0,.31,.685],k,top=(-.062,-.074,.214))
for j in range(n):
 t=tau*(j+.5)/n
 length=[.425,.297,.39,.31,.424,.344,.435,.33,.418][j]
 lift=[.11,.19,.078,.16,.121,.126,.06,.196,.091][j]
 a,b=cos(t),sin(t)
 fw=A([a,b,0]);side=A([-b,a,0])
 q=(j+1)%n
 rings=[[bottom[j],bottom[q],mid[q],mid[j]]]
 for i,(d,w,h) in enumerate([(.32,.032,.019),(.55,.067,.031),(.7,.077,.031),(.86,.049,.017)]):
  z=[.043+.04*(j%2),.078+.073*(j%2),lift,.86*lift+.016*sin(3*j)][i]
  tip=.42*cos(j*3+11*d)
  p=d*length*fw+.027*sin(7*d-2)*side+[0,0,z]
  rings.append(s.ring([p+x*w*side+[0,0,y*h+tip*x*w] for x,y in [(-1,0),(0,-1),(1,0),(0,1)]]))
 s.lathe(rings,[0,.16,.4,.66,.86],tile(59,103,leaf,j),top=length*fw-.03*side+[0,0,.61*lift+.061+.017*cos(j*3)])
def boulder(c,r,kind,j,w):
 rings=[]
 n=9
 for l,(h,R) in enumerate([(.077,.75),(.278,1),(.665,.92),(.87,.59)]):
  points=[]
  for i,(x,y) in enumerate(circle(n,.11+j*.46)):
   a=atan2(y,x)
   size=R*(.97+.076*sin(3*a+j)+.061*cos(4*a+kind+2*j)+.035*cos(i*27+l+j))
   size*=(abs(x)**3+abs(y)**3)**(-(.46 if kind==2 and j==0 else .245))
   if kind==2 and j==0 and l==3:size*=1.13
   lift=.057*sin(a-j)+.055*cos(2*a+kind+l*.5)+.045*cos(3*a+j)
   points.append(A(c)+A(r)*A([x*size+.096*h*sin(4*j+1),y*size-.108*h,h+lift*(.43 if l==0 else 1)]))
  rings.append(s.ring(points))
 k=tile(w,int(w*.56),stone,kind,j)
 s.lathe(rings,[.11,.285,.68,.842],k,c,A(c)+A(r)*[.085,-.122,(.912 if kind==2 else .937)])
for j,name in enumerate(['d-stone','pebble','rock']):
 s=Surface(name)
 if j==0:
  data=[(-.216,-.004,-.021,.198,.197,.335),(.19,-.122,-.027,.17,.159,.269),(.059,.194,-.017,.129,.113,.22)]
 elif j==1:
  data=[(0,0,-.026,.103,.092,.13),(.24,-.08,-.016,.057,.057,.082),(-.12,-.20,-.012,.043,.045,.064)]
 else:
  data=[(.05,.055,-.317,.512,.499,1.08),(.818,-.298,-.248,.236,.28,.645),(-.604,-.351,-.25,.228,.236,.516)]
 for i,part in enumerate(data):boulder(part[:3],part[3:],j,i,[[154,134,103],[112,85,72],[237,135,114]][j][i])
def disc_end(ring,c,j,reverse=False,n=8,w=48,fn=cut):
 uv=[(.5+.495*x,.5+.495*y) for x,y in circle(n)]
 s.fan(ring,s.pt(c),tile(w,w,fn,*([j] if fn==cut else [])),0,0,reverse,uv)
def board(j,c,size,turn,slope,beam=False):
 L,W,H=size
 # sawn edges have chamfers in the silhouette and uneven scallops at the break
 section=[(-.72,-1),(.72,-1),(1,-.57),(1,.53),(.72,1),(-.72,1),(-1,.56),(-1,-.68)]
 if beam:section=circle(8,.5)
 def local(a,b,d):
  return A(c)+[L*a*cos(turn)-b*W*sin(turn),L*a*sin(turn)+b*W*cos(turn),H*d+slope*a]
 rings=[];vs=[]
 for a,r,v in [(-1,.83,0),(-.87,1,.073),(.09,.96,.53),(.87,1,.919),(1,.8,1)]:
  if a==.09 and (j==1 or beam):continue
  pts=[]
  for i,(b,d) in enumerate(section):
   rr=r*(1+.052*sin(j+i*4+a*9))
   cutaway=.064*sin(11*j+i*5+a*7) if abs(a)==1 else 0
   pts.append(local(a+cutaway,b*rr+.087*cos(j*2+a*5),rr*d+.057*cos(j+a*5)-.09*a*b))
  rings.append(s.ring(pts));vs.append(v)
 k=tile(138,215,timber,j,beam)
 xx=[0,.19,.24,.349,.413,.61,.69,.87,1] if not beam else [i/8 for i in range(9)]
 for i,(a,b) in enumerate(zip(rings,rings[1:])):
  for l in range(8):
   t=(l+1)%8
   s.face([a[l],a[t],b[t],b[l]],k,[(xx[l],vs[i]),(xx[l+1],vs[i]),(xx[l+1],vs[i+1]),(xx[l],vs[i+1])])
 disc_end(rings[0],local(-1,0,0),j,True)
 disc_end(rings[-1],local(1,0,0),j)
s=Surface("d-wood")
board(0,(0,.179,.078),(.528,.106,.055),.14,.026)
board(1,(0,-.044,.21),(.478,.101,.052),-.158,.021)
board(2,(0,-.287,.075),(.427,.103,.055),.235,.024)
# Set the top driftwood slat down until each end rests on the other pieces
planks=components(s.f)
V=A(s.v)
def plank_bvh(id):
 return BVHTree.FromPolygons(V,[f for f in s.f if f[0] in planks[id]],all_triangles=True)
for support in [0,2]*5:
 low=-.025;high=.082;tree=plank_bvh(support)
 mask=A(list(planks[1]))
 prior=V[mask,2].copy()
 weight=np.clip(.5+(1 if support==2 else -1)*1.28*V[mask,0],0.,1.)
 for l in range(15):
  dz=(low+high)/2;V[mask,2]=prior-dz*weight
  if tree.overlap(plank_bvh(1)):high=dz
  else:low=dz
 V[mask,2]=prior-(low-.0006)*weight
s.v=V
s=Surface("stump")
for j in range(2):
 x=1.25*(2*j-1);h=[.71,1.106][j]
 section=[(-.75,-1),(.76,-1),(1,-.89),(1,.9),(.73,1),(-.72,1),(-1,.9),(-1,-.89)]
 rings=[s.ring([(x+.202*r*a,.55*r*b,z+.011*sin(3*i+j)) for i,(a,b) in enumerate(section)]) for r,z in [(1,-.029),(1,.162),(.867,.231)]]
 wood=[]
 for z,r in [(.231,.159),(.315,.139),(h,.144)]:
  wood.append(s.ring([(x+a*r-.039*z*(2*j-1),b*r+.016*z,z+(.054*cos(i*3+j)+.039*sin(i*2) if z==h else 0)) for i,(a,b) in enumerate(circle(8,-2.5))]))
 s.lathe([*rings,wood[0]],[.12,.58,.72,1],tile(154,63,stone,3,j),(x,0,-.03))
 s.lathe(wood,[0,.21,1],tile(125,155,timber,j,True))
 disc_end(wood[-1],(x-.039*h*(2*j-1),.016*h,h-.023),j,w=58)
board(1,(-.103,-.734,.109),(.616,.115,.114),-.19,.01,True)
s=Surface('rod')
p=[(-.244,.033),(-.2,.036),(.114,.034),(.145,.028),(.182,.027),(.658,.023),(1.163,.018),(1.58,.014),(1.816,.013),(1.894,.013)]
rings=[s.ring([(x*r,y*r-.05*((z+.25)/2.15)**3,z) for x,y in circle(6)]) for z,r in p]
s.lathe(rings,[(z+.25)/2.15 for z,r in p],tile(43,432,lacquer),(0,0,-.25),(0,-.05,1.9))
s=Surface('oranges')
for j,c in enumerate([(.1,-.6,1.2),(-.4,-.42,1.35),(.5,-.4,1.02),(-.2,-.5,.9),(.35,-.35,1.5)]):
 rings=[]
 for r,z in [(.57,-.077),(.95,-.039),(1,.018),(.845,.065),(.405,.093)]:
  rings.append(s.ring([A(c)+[x*r*.109,y*r*.108,z+.003*cos(l*3+j)] for l,(x,y) in enumerate(circle(8,.13*j))]))
 hole=[1,3,5,7,2][j]
 a=s.lathe(rings,[.172,.345,.544,.711,.873],tile(109,67,citrus,j),A(c)+[0,0,-.091],A(c)+[0,0,.085],{3:[hole]})[3][hole]
 t=tau*(hole+.5+.13*j)/8;side=A([-sin(t),cos(t),0]);fw=A([cos(t),sin(t),0])
 b=s.ring([A(c)+fw*(.077-y*.014)+x*.036*side+[0,0,.119+.014*y+.012*x] for x,y in [(-1,0),(0,-1),(1,0),(0,1)]])
 s.lathe([a,b],[0,.52],tile(45,42,orangeleaf),top=A(c)+fw*.149+side*.015+[0,0,.093])
s=Surface("can")
rings=[]
for r,z in [(.1,.005),(.123,.034),(.13,.133),(.113,.181),(.087,.211),(.077,.223)]:
 rings.append(s.ring([(r*b,-r*a,z) for a,b in circle(10,-4.5)]))
socks=s.lathe(rings,[.075,.156,.501,.624,.706,.768],tile(294,161,enamel),(0,0,0),(0,0,.189),{1:[4],3:[4,9]})
a=socks[3][4]
h=[a]
for angle in np.linspace(-1.54,1.54,7):
 z=.231+.106*cos(angle);y=.011+.112*sin(angle)
 h.append(s.ring([(x*.022,y+b*.016*sin(angle),z+b*.016*cos(angle)) for x,b in [(-1,1),(1,1),(1,-1),(-1,-1)]]))
a=socks[3][9]
h.append([a[1],a[0],a[3],a[2]])
s.lathe(h,np.linspace(0,1,9),tile(54,162,arch))
a=socks[1][4]
def spout(d,x=0,y=0):return (x,-.114-.772*d+.635*y,.077+.635*d+.772*y)
b=s.ring([spout(.067,x*.031,y*.031) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
k=tile(109,153,nozzle)
s.bridge(a,b,k,0,.26)
rings=[s.ring([spout(d,r*x,r*y) for x,y in circle(6,-2)]) for d,r in [(.158,.029),(.203,.031),(.234,.055),(.251,.056)]]
c=rings[0]
for i,ii in enumerate([[0,1],[1,2,3],[3,4],[4,5,0]]):
 u,v=ii[0]/6,(ii[0]+len(ii)-1)/6
 pp=b[i];q=b[(i+1)%4]
 s.face([pp,q,c[ii[-1]],c[ii[0]]],k,[(i/4,.26),((i+1)/4,.26),(v,.571),(u,.571)]) if len(ii)==2 else None
 if len(ii)==3:
  x,y,z=[c[l] for l in ii]
  s.face([pp,q,y],k,[(i/4,.26),((i+1)/4,.26),((u+v)/2,.571)])
  s.face([pp,y,x],k,[(i/4,.26),((u+v)/2,.571),(u,.571)])
  s.face([y,q,z],k,[((u+v)/2,.571),((i+1)/4,.26),(v,.571)])
s.lathe(rings,[.571,.73,.905,1],k)
disc_end(rings[-1],spout(.254),0,n=6,w=74,fn=spray)
def mound(j):
 global s
 s=Surface("mud"+str(j))
 base=[-.771,-.054][j];rise=[.457,1.132][j];r=[.446,.613][j]
 R=[.596,.669][j]
 prof=[(R*.932,base,.052),(R,base*.47,.18),(R*.985,.041,.265),(r+.054,.078,.343),(r-.052,.095,.448),
       (r-.133,.11+rise*.146,.539),(r-.201,.11+rise*.466,.673),(.405*r,.041+rise*.757,.832),(.2*r,.009+rise*.92,.917)]
 rings=[]
 for l,(radius,z,v) in enumerate(prof):
  pts=[]
  for i in range(32):
   t=tau*(i-.5)/32-pi*.5
   slope=max(0,(v-.52)/.48)
   amp=(.36 if l in (2,3,4) else 1)
   rad=radius*(1+.046*amp*cos(t*5+v*12)+.036*amp*sin(3*t+4*j)+.017*sin(7*t))
   X,Y=xy(rad,t)+[-slope*.156,-slope*.121]
   lift=.023*sin(t*4+8*v)+.03*cos(3*t-2*v)+.022*S(t*7+v*12)
   if l<2 and not j:lift+=.245*cos(t-.91)
   pts.append([X,Y,z+lift*amp*(1 if l<7 else .35)])
  rings.append(s.ring(pts))
 k=tile(352,202,soil,j)
 socks=s.lathe(rings,[q[2] for q in prof],k,[0,0,base],[-.158,-.134,rise],{3:list(range(0,32,2)),5:[3],6:[4]})
 for i in range(16):
  a=socks[3][2*i]
  p=np.mean([s.v[index] for index in a],0);t=tau*i/16-pi*.5
  side=A([-sin(t),cos(t),0]);f=A([cos(t),sin(t),0])
  h=.083+.019*sin(35*i)+.011*cos(24*i)
  def archpt(x,y,z):
   return p+x*(.049+.012*j)*side-y*.049*f+[0,0,z*h+.006*x*sin(i)]
  b=s.ring([archpt(x,y,.45) for x,y in [(-.93,-.79),(.93,-.79),(.93,.79),(-.93,.79)]])
  c=s.ring([archpt(x*.93,y*.94,.84) for x,y in circle(6,-2)])
  K=tile(42,26,border,i)
  s.bridge(a,b,K,0,.39)
  for h1,ids in enumerate([[0,1],[1,2,3],[3,4],[4,5,0]]):
   p0=b[h1];p1=b[(h1+1)%4]
   u,v=ids[0]/6,(ids[0]+len(ids)-1)/6
   if len(ids)==2:s.face([p0,p1,c[ids[1]],c[ids[0]]],K,[(h1/4,.39),((h1+1)/4,.39),(v,.737),(u,.737)])
   else:
    x,y,z=[c[t1] for t1 in ids]
    s.face([p0,p1,y],K,[(h1/4,.39),((h1+1)/4,.39),((u+v)/2,.737)])
    s.face([p0,y,x],K,[(h1/4,.39),((u+v)/2,.737),(u,.737)])
    s.face([y,p1,z],K,[((u+v)/2,.737),((h1+1)/4,.39),(v,.737)])
  s.fan(c,s.pt(archpt(.078,-.13,1.1)),K,.737,1)
 for ii in [0,1]:
  start=socks[5+ii][3+ii]
  origin=np.mean([s.v[idx] for idx in start],0)
  t=.595+.18*ii-pi*.5
  side=A([-sin(t),cos(t),0]);f=A([cos(t),sin(t),0])
  end=[A([.596,-.756,.012]),A([.548,-.393,.177+.098*j])][ii]
  rings=[start]
  for i,(v,width) in enumerate([(.18,.048),(.43,.073),(.65,.076),(.86,.04)][:4-ii]):
   p=lerp(origin,end,v)+[0,0,(.158 if not ii else .121)*sin(v*pi)]
   p+=(-.049 if not ii else .046)*side*sin(v*pi)
   rings.append(s.ring([p+x*width*side+A([0,0,y*.024+.014*x]) for x,y in [(-1,0),(0,-1),(1,0),(0,1)]]))
  s.lathe(rings,np.linspace(0,.83,len(rings)),tile(43,101,leaf,2+ii),top=end)
mound(0);mound(1)
