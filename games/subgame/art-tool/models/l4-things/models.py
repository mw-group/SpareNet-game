from mesh import *
def snowman():
 n=10
 def snow(z,r,dx=0,dy=0,lean=0):
  pts=ring(n,z,r*1.045,r,dx,dy)
  return [p+V(sin(3*a+.2)*.007,cos(4*a)*.005,lean*sin(a)+sin(3*a-.5)*.009) for p,a in zip(pts,circ(n))]
 base=[snow(-.012,.363),snow(.173,.507),snow(.446,.545,-.01),snow(.724,.474,-.017),snow(.884,.311,-.015)]
 both(base,'base',[1,.82,.5,.21,0])
 middle=[base[-1],snow(1.047,.4,-.01),snow(1.227,.377,-.012),snow(1.305,.258,.006)]
 both(middle,'body',[1,.67,.31,0])
 scarf=[middle[-1],snow(1.355,.323,-.014,-.016,-.024),snow(1.459,.319,.013,-.017,-.021),snow(1.505,.223,.007,-.008,-.009)]
 both(scarf,'scarf',[1,.791,.26,0])
 head=[scarf[-1],snow(1.57,.276,.007,-.013,.01),snow(1.713,.281,.01,-.012,.025),snow(1.82,.243,.006,-.01,.057)]
 both(head,'face',[1,.79,.328,0])
 # Broad tilted wool beret with the peak formed by its lower two courses
 brim=snow(1.835,.307,-.046,-.007,.09)
 for i in (4,5,6):brim[i][1]-=.113 if i==5 else .073
 crown=snow(1.891,.339,-.05,.005,.092)
 upper=snow(2.027,.253,-.068,.009,.065)
 for i,p in enumerate(upper):p[2]+=.021*cos(2*pi*i/n+pi*.93)**2
 strip(head[-1],brim,'leather',.95,.36)
 both([brim,crown,upper],'hat',[1,.87,.132])
 fan(upper,(-.052,0,2.116),'hat',(.04,.017,.247,.415))
 # carrot
 nose=pathring(V(.006,-.249,1.637),V(.034,-.31,.038),6,.061,ref=(1,0,0))
 tip=V(.054,-.597,1.67)
 for i in range(6):
  face([nose[i],nose[(i+1)%6],tip],'nose',[(i/6,1),((i+1)/6,1),((i+.5)/6,0)])
 # arms
 tube([(-.311,-.097,1.15),(-.547,-.155,1.06),(-.65,-.25,.936)],5,'twig',[.046,.038,.026],end=True,uv=(.33,0,.55,1))
 tube([(-.54,-.158,1.055),(-.531,-.235,.946)],5,'twig',[.029,.022],end=True,uv=(.6,0,.68,1))
 tube([(.304,-.081,1.152),(.782,-.209,1.38),(.943,-.27,1.641)],5,'twig',[.048,.041,.023],uv=(.12,0,.68,1))
 tube([(.864,-.239,1.514),(.883,-.332,1.651)],5,'twig',[.023,.023],ref=(1,0,0),end=True,uv=(.12,0,.224,1))
 # hand-sewn pouch and letter
 def upright(cx,cy,cz,w,h,d,theta,phi,t,rounded):
  def f(a,b,c):
   u=cos(phi)*a-sin(phi)*c
   return V(cx+u*cos(theta)-sin(theta)*b,cy+u*sin(theta)+b*cos(theta),cz+cos(phi)*c+sin(phi)*a)
  xy=[(-.73,-1),(.75,-1),(1,-.69),(1,.8),(.8,1),(-.85,1),(-1,.79),(-1,-.68)] if rounded else [(-1,-1),(1,-1),(1,1),(-1,1)]
  fr=[f(w*a,-d,h*b) for a,b in xy];bk=[f(w*a,d,h*b) for a,b in xy]
  face(fr,t,[(.5+.5*a,.5-.5*b) for a,b in xy])
  face(bk,'leather' if rounded else 'cream',[(.5+.37*a if rounded else .817+.136*a,.5-.22*b if rounded else .895-.084*b) for a,b in xy],True)
  for i in range(len(fr)):
   j=(i+1)%len(fr)
   square([fr[j],fr[i],bk[i],bk[j]],'leather' if rounded else 'parcel',(.03,.09,.63,.86) if rounded else (.08,.13,.37,.23))
 upright(-.349,-.348,.717,.164,.14,.072,-.76,.09,'bag',True)
 upright(.978,-.264,1.722,.166,.112,.025,.18,.294,'letter',False)
 # scarf end, triangular folded section
 r=[[V(.129,-.286,1.435),V(.277,-.148,1.399),V(.201,-.205,1.403)],
    [V(.129,-.406,1.23),V(.36,-.252,1.225),V(.239,-.268,1.218)],
    [V(.201,-.416,1.007),V(.421,-.248,1.059),V(.295,-.269,1.031)]]
 for i in [0,1]:
  for j in range(3):
   a=r[i];b=r[i+1]
   if j==2 and i==0:
    face([a[0],b[0],b[2]],'tail',[(1,0),(1,.5),(.7,.5)],True)
    continue
   square([a[j],a[(j+1)%3],b[(j+1)%3],b[j]],'tail',(.01 if j==0 else .7,i*.5,1,.5+i*.5),True)
 cap(r[-1],'tail',(.1,.84,.87,1),True)
def lever():
 rows=[ring(6,z,r,phase=pi/12) for z,r in [(0,.057),(.834,.051),(.889,.076),(.939,.103),(1.038,.124),(1.12,.088)]]
 both(rows[:3],'gold',[0,.81,1],turn=True)
 both(rows[2:],'knob',[1,.81,.47,.159])
 for i in range(6):
  face([rows[-1][i],rows[-1][(i+1)%6],(0,0,1.15)],'knob',[(i/6,.159),((i+1)/6,.159),((i+.5)/6,0)])
 cap(rows[0],'gold',(.02,.4,.19,.81),True)
def lever_base():
 rings=[boxring(0,0,z,x,y,f) for z,x,y,f in [(-.05,.46,.532,.23),(.138,.475,.55,.25),(.206,.423,.494,.26),(.76,.414,.486,.24),(.823,.452,.521,.23),(.864,.445,.497,.24)]]
 def rim(rings,v):
  for a,b,v0,v1 in zip(rings,rings[1:],v,v[1:]):
   for i in range(8):
    j=(i+1)%8
    square([a[i],a[j],b[j],b[i]],'iron',(.18 if i%2 else .02,v0,.479 if i%2 else .968,v1))
 rim(rings[:3],[1,.24,.03])
 for i in range(8):
  j=(i+1)%8
  square([rings[2][i],rings[2][j],rings[3][j],rings[3][i]],'wall' if i%2==0 else 'iron',(0,1,1,0) if i%2==0 else (.12,.12,.85,.82))
 rim(rings[3:],[1,.74,.04])
 # The snow is the top of the shell. Lip height varies between corners.
 def layer(z,w,d,noise):
  r=boxring(0,0,z,w,d,.29)
  a=[]
  for i,p in enumerate(r):
   a.append(p+V(0,0,noise*sin(i*5)))
   j=(i+1)%8
   b=(p+r[j])/2
   a.append(b+V(np.sign(b[0])*.015,np.sign(b[1])*.018,noise*cos(i*3.36)))
  return a
 a=layer(.865,.47,.528,.042);b=layer(.95,.462,.528,.018);c=layer(.999,.374,.43,.009)[::2]
 for i in range(8):
  j=(i+1)%8;k=2*i
  face([rings[-1][i],rings[-1][j],a[(k+2)%16],a[k+1],a[k]],'snow',[(0,1),(.35,1),(.35,.8),(.18,.72),(0,.8)])
 for i in range(16):
  j=(i+1)%16;u=i%4*.24
  square([a[i],a[j],b[j],b[i]],'snow',(u,.8,u+.24,.39))
 r=boxring(0,-.018,1,.139,.368,.15)
 for i in range(8):
  j=(i+1)%8;k=2*i
  face([b[k],b[k+1],b[(k+2)%16],c[j],c[i]],'snow',[(0,.39),(.25,.36),(.5,.39),(.5,.12),(0,.12)])
  square([c[i],c[j],r[j],r[i]],'snow',(.14,.12,.54,.41))
 cap(r,'slot')
 stem=[ring(5,z,w,None,.35,.301) for z,w in [(.955,.059),(1.555,.05),(1.749,.057)]]
 both(stem,'pole',[.89,.19,.016],turn=True)
 gauge=[]
 for y,zr in [(.147,.149),(.241,.171),(.447,.12)]:
  gauge.append([V(.35+zr*sin(t),y,1.844+zr*.936*cos(t)) for t in circ(10)])
 cap(gauge[0],'dial',flip=True,axes=(0,2))
 both(gauge,'iron',[.05,.29,1],turn=False)
 cap(gauge[-1],'iron',(.24,.18,.74,.64),axes=(0,2))
def sled():
 # Steam-bent runners. Paired points across the width track the grain around the bend.
 curve=[(1.0,.069,.034),(.909,.059,.054),(-.65,.059,.054),(-.865,.093,.056),(-1.038,.204,.055),(-1.106,.382,.054),(-1.065,.528,.055),(-.965,.588,.058),(-.877,.54,.036)]
 for s in [-1,1]:
  cx=.405*s
  rows=[]
  for i,(y,z,w) in enumerate(curve):
   d=unit(V(*curve[min(i+1,len(curve)-1)][:2])-V(*curve[max(i-1,0)][:2]))
   rows.append([V(cx+.054*j,y+a*w*d[1],z-a*w*d[0]) for j,a in [(-1,1),(1,1),(1,-1),(-1,-1)]])
  dist=[0,.041,.625,.71,.785,.862,.926,.965,1]
  for i,(r,q) in enumerate(zip(rows,rows[1:])):
   for a in range(4):
    b=(a+1)%4
    tex='rail' if a%2 else ('rail' if a==2 else 'twig')
    v0,v1=[(.42,.93),(.02,.995),(.18,.68),(.99,.02)][a]
    h,k=dist[i:i+2]
    if a%2:h,k=h*.895,k*.895
    face([r[a],r[b],q[b],q[a]],tex,[(h,v0),(h,v1),(k,v1),(k,v0)])
  cap(rows[0],'twig',(.03,0,.075,1),True)
  cap(rows[-1],'twig',(.06,0,.11,1))
  for y,shift in [(-.4,.079),(.696,-.068)]:
   r=[]
   for z,sy,w in [(.111,0,.072),(.365,shift,.093)]:
    r.append([V(cx+.049*j,y+sy+w*a,z) for j,a in [(-1,-1),(1,-1),(1,1),(-1,1)]])
   both(r,'rail',[.3,.47],turn=True)
 # loop of plaited rope
 tube([(-.398,-1.091,.43),(-.307,-1.461,.315),(-.187,-1.616,.346),(0,-1.691,.409),(.186,-1.626,.345),(.312,-1.495,.32),(.401,-1.078,.442)],4,'rope',.033,(0,0,1))
 deck=[boxring(0,.15,z,w,h,f) for z,w,h,f in [(.33,.44,.92,.156),(.368,.463,.947,.114),(.422,.446,.928,.115)]]
 for m in range(2):
  a,b=deck[m:m+2]
  for i in range(8):
   j=(i+1)%8
   square([a[i],a[j],b[j],b[i]],'rail',(.001 if i%2==0 else .14,[1,.69][m],(.995 if i%2==0 else .212),[.69,0][m]))
 cap(deck[-1],'deck',axes=(1,0))
 cap(deck[0],'deck',flip=True,axes=(1,0))
 # Soft canvas folded into a cinched neck
 rows=[]
 for i,(z,r,x,y,f) in enumerate([(.422,.348,-.018,.551,.05),(.593,.454,-.006,.561,.032),(.86,.414,.003,.56,.036),(1.107,.16,-.025,.61,.02),(1.279,.227,-.053,.594,.063),(1.245,.113,-.05,.594,.042)]):
  rows.append([V(x+r*(1+f*cos(5*a))*sin(a),y-r*(1+f*cos(5*a))*cos(a),z+(0 if i==0 else f*.21*cos(a*5)+.012*cos(a))) for a in circ(10)])
 both(rows,'sack',[1,.821,.49,.193,.067,0])
 cap(rows[-1],'sack',(.106,0,.216,.113))
 # folded parcels
 for t,x,y,z,w,d,h,a in [('parcel',-.113,-.248,.422,.316,.26,.372,.118),('gift',.094,-.206,.794,.19,.18,.226,-.125)]:
  low,high=[orient(boxring(0,0,k,w*s,d*s,.19),a,x,y) for k,s in [(z,.982),(z+h,1)]]
  if t=='gift':
   def edge(p):return (p[0]+.113)*cos(.118)+(p[1]+.248)*sin(.118)-.316
   low[1]=low[1]-edge(low[1])*V(cos(.118),sin(.118),0)
   fraction=edge(low[4])/(edge(low[4])-edge(low[5]))
   corner=low[4]+fraction*(low[5]-low[4])
  for i in range(8):
   j=(i+1)%8
   if i==4 and t=='gift':
    face([low[i],corner,low[j],high[j],high[i]],t,[(0,1),(fraction,1),(1,1),(1,.541),(0,.541)])
    continue
   square([low[i],low[j],high[j],high[i]],t,(0,.999,1,.541) if i%2==0 else (.375,.995,.433,.545))
  face(high,t,[(.5+.5*p[0],.236-.236*p[1]) for p in boxring(0,0,0,1,1,.19)])
  if t=='gift':cap(low[1:5]+[corner],t,(.27,.55,.43,.97),True)
def whirl():
 n=7
 a=[ring(n,z,w,None,x,y) for z,w,x,y in [(-.2,.428,.024,0),(.15,.5,0,-.04),(.298,.428,-.014,-.023),(.352,.121,0,0),(2.725,.092,0,0),(2.875,.146,0,0),(2.99,.128,0,0),(3.105,.085,0,0)]]
 for j,p in enumerate(a[1]):p[2]+=.03*cos(j*4)
 for j,p in enumerate(a[2]):p[2]+=.018*sin(j*2)
 for r,q,u,v in [(a[0],a[1],.99,.37),(a[1],a[2],.37,.052)]:
  for i in range(n):
   j=(i+1)%n
   lo,hi=[(.014,.323),(.323,.617),(.617,.992),(.992,.617),(.617,.323),(.323,.014),(.014,.323)][i]
   square([r[i],r[j],q[j],q[i]],'stone',(lo,u,hi,v))
 strip(a[2],a[3],'snow',.79,.06)
 strip(a[3],a[4],'pole',1,0,turn=True)
 strip(a[4],a[5],'beam',1,.02,.45,.84)
 strip(a[5],a[6],'iron',1,.11,.31,.77)
 strip(a[6],a[7],'leather',.94,.002,.04,.71)
 fan(a[7],(0,0,3.14),'iron',(.2,.13,.58,.68))
def whirl_sails():
 low=ring(8,-.122,.176);mid=ring(8,.057,.193);high=ring(8,.124,.158)
 strip(low,mid,'rail',1,.018)
 strip(mid,high,'iron',.87,.04)
 cap(low,'iron',(.26,.1,.7,.97),True)
 fan(high,(0,0,.153),'straw',(.27,.27,.73,.73))
 for i,tex in enumerate(['rust','honey','rust','honey']):
  ang=pi*i/2
  d=V(cos(ang),sin(ang),0);s=V(-sin(ang),cos(ang),0)
  scale=1 if i%2 else .931
  def arc(h,profile):
   return [d*radius*scale+s*side+V(0,0,z+h) for radius,side,z in profile]
  profiles=[[(.14,-.056,.044),(.146,-.01,.01),(.14,.037,-.042)],
    [(.337,-.133,.11),(.394,.067,-.072),(.39,.245,-.128)],
    [(1.093,-.13,.14),(1.154,.182,-.063),(.986,.47,-.136)]]
  rows=[[arc(h,q) for q in profiles] for h in [.024,-.024]]
  for num,r in enumerate(rows):
   for a in [0,1]:
    for b in [0,1]:
     p=[r[a][b],r[a+1][b],r[a+1][b+1],r[a][b+1]]
     t=tex if a==1 else 'rail'
     face(p,t,[(0,b*.5),(1 if a else .343,b*.5),(1 if a else .343,(b+1)*.5),(0,(b+1)*.5)],num==1)
  for path in [[(0,0),(1,0),(2,0),(2,1),(2,2),(1,2),(0,2),(0,1),(0,0)]]:
   for j,((a,b),(c,e)) in enumerate(zip(path[:6],path[1:])):
    p=[r[a][b] for r in rows]+[r[c][e] for r in rows[::-1]]
    face(p,'leather' if j in [1,2,3,4] else 'rail',[(.12,.23),(.12,.81),(.72,.81),(.72,.23)])
def pillar(x,z,deep,r,shif=0,flag=False):
 n=5
 phase=0
 a=ring(n,deep,r*1.15,None,x+shif,0,phase)
 b=ring(n,z,r,None,x,0,phase)
 c=ring(n,z+.037,.134,None,x,0,phase)
 d=ring(n,z+.116,.106,None,x-.01,0,phase)
 for i,p in enumerate(c):p[2]+=.021*cos(4*i+x*5)
 if flag:
  strip(a,b,'pole',1,0,turn=True)
 else:
  strip(a,b,'pole',.76,.195,.027,.966,True)
 strip(b,c,'snow',1,.618)
 strip(c,d,'snow',.618,.18)
 fan(d,(x,0,z+.144),'snow',(.32,.013,.56,.211))
def fence():
 for i in [-1,0,1]:
  pillar(1.9*i,1.046,-.201,.093,-i*.067)
 for top in [False,True]:
  a=[]
  for j,x in enumerate([-2.007,-1.09,0,.974,2.013]):
   z=(.846 if top else .414)+(.021 if top else .032)*sin(3.78*j+.16+(0 if top else .3))
   h=.099+.013*cos(j*4+int(top))
   # x-normal section, inner side snug against the supporting post
   outline=[(-.135,-h),(-.069,-h*.93),(-.063,h)]
   if top:
    outline.extend([(-.03,h+.069),(-.113,h+.104+.021*cos(j*5)),(-.157,h-.045+.041*sin(j*5))])
   else:outline.append((-.145,h*1.07))
   a.append([V(x+(i%2)*.026*sin(j+2),y+.004*sin(j*2),z+v) for i,(y,v) in enumerate(outline)])
  for j in range(len(a)-1):
   r,q=a[j:j+2]
   for i in range(len(r)):
    k=(i+1)%len(r);tex='beam' if top else 'rail'
    u0,u1=[(.005,.497),(.497,.94),(.94,.501),(.501,.009)][j]
    if not top:u0,u1=1-u0,1-u1
    v0,v1=(.01,1) if i==len(r)-1 else [(1,.81),(.9,.063),(.051,.33)][min(i,2)]
    if top and i in [2,3,4]:tex='snow';u0,u1=j%2*.5,(j%2+1)*.5;v0,v1=[(.93,.35),(.35,.04),(.04,.87)][i-2]
    face([r[i],r[k],q[k],q[i]],tex,[(u0,v0),(u0,v1),(u1,v1),(u1,v0)])
  for r,flip in [(a[0],True),(a[-1],False)]:
   if top:
    face([r[2],r[3],r[4],r[5]],'snow',[(1,.78),(.96,.24),(.3,.1),(0,.89)],flip)
    r=[r[0],r[1],r[2],r[5]]
   cap(r,'twig',(.1,0,.159,1),flip,axes=(1,2))
def flags():
 for i in [-1,1]:pillar(3*i,2.676,-.4,.081,-.021*i,True)
 def height(x):return 2.047+.0551*x*x
 rope=[V(x,0,height(x)+.007) for x in np.linspace(-2.977,2.977,8)]
 cable=[pathring(p,rope[min(i+1,7)]-rope[max(0,i-1)],3,.031,ref=(0,0,1),phase=-pi/2) for i,p in enumerate(rope)]
 for i in range(7):
  strip(cable[i],cable[i+1],'rope',.315*(i%3),.315*(i%3+1),turn=True)
 # A bowed leading edge and a little wind at each point.
 for j,t in enumerate(['red','yellow','green','cream','red','green','yellow','red','cream']):
  x=(j-4)*.65;z=height(x)
  wind=.102*sin(j*1.511+.06)
  ps=[(x-.206,0,height(x-.206)),(x+.201,0,height(x+.201)),(x+.066+wind*.5,wind*.75,z-.266),(x+wind*.53,wind,z-.358+wind*.1)]
  uv=[(0,0),(1,0),(.638,.745),(.5,1)]
  front,back=[[V(a,b+d,c) for a,b,c in ps] for d in [-.021,.021]]
  face(front,t,uv,True);face(back,t,uv)
  for i in range(4):
   k=(i+1)%4
   square([front[i],front[k],back[k],back[i]],t,(.1,.733,.48,.806))
def star():
 for idx,(x,y,z,ang) in enumerate([(-.092,.119,.319,-.12),(.136,.048,.259,.168),(-.032,-.15,.199,.31)]):
  tube([(x*.42,y*.37,-.026),(x,y,z-.014)],5,'twig',[.023,.025],uv=(.043,0,.43,1))
  # Bent bundles, caught by red twine round a five-point heart
  def point(a,r,h):return V(x+sin(a-ang)*r,y+cos(a-ang)*r,z+h)
  rim=[point(j*pi/5,.137 if j%2==0 else .065,.007 if j%2==0 else -.006) for j in range(10)]
  inner=[point(j*2*pi/5,.05,.029) for j in range(5)]
  def put(ps,flip=False):
   coords=[(.5+((p[0]-x)*cos(ang)+(p[1]-y)*sin(ang))/.278,.5-((p[1]-y)*cos(ang)-(p[0]-x)*sin(ang))/.278) for p in ps]
   face(ps,'straw',coords,flip)
  for i in range(5):
   p,q,r=rim[2*i],rim[2*i+1],rim[(2*i+2)%10]
   b,c=inner[i],inner[(i+1)%5]
   put([p,q,b],True);put([q,c,b],True);put([q,r,c],True)
   put([b,c,V(x,y,z+.036)],True)
   put([p,q,V(x,y,z-.04)]);put([q,r,V(x,y,z-.04)])
