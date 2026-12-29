from kiln import *
import kiln as K
def sculpt():
 # pressed receiver, roll on lid, return at heel
 n=count
 Part('shell',0,q=1.15)
 vents=[(slot(102+j*12.7,70,7.3,19,3.55,-.32),.72) for j in range(5)]
 # perforations across cooling chamber
 holes=[(0,slot(26,71,110,12,5.85),1.15,6.1),(1,slot(38,71,55,21,4),1,6.1)]
 for s in (0,1):
  holes+=[(s,slot(16,52,87,4.8,2.3),.64,1.65)]
 body=rounded([(-74.33,42),(156,42),(165,50),(165,84),(158,90),(-74.33,90)],5)
 K.o.skin([loops(0,s,inset(body,i)) for s,i in edgeprof(-21,21,2.4)])
 core=inset(body,3.5)
 K.o.skin([loops(0,s,core) for s in [-17.6,17.6]],.47)
 for j,sgn in enumerate([-1,1]):
  windows=vents+[(holes[j][1],holes[j][2])]
  rims=[]
  for h,b in windows:
   rims.append(inset(h,-b))
   K.o.skin([loops(0,s*sgn,p) for s,p in [(21,rims[-1]),(21-b,h),(17.6,h)]],.85)
  _,h,b,d=holes[j+2]
  rims.append(inset(h,-b));K.o.skin([loops(0,s*sgn,p) for s,p in [(21,rims[-1]),(21-b,h),(21-d,h)]],.86)
  K.o.cap(0,(21-d)*sgn,h,(),.85)
  K.o.cap(0,21*sgn,inset(body,2.4),rims)
  K.o.cap(0,17.6*sgn,core,[w[0] for w in windows],.43)
 Part('jacket',2,q=.72)
 lathe(1,0,69,[(86,11.8),(161.6,11.8)],n(12,24))
 Part('cover',1,q=1.2)
 # rounded detailed lengthwise folded cover
 extr(1,-74.24,159,rounded([(-21.2,90.05),(21.2,90.05),(21.2,93),(15.5,98),(-15.5,98),(-21.2,93)],2.3),1.45,capq=.9)
 Part('crown',0,q=1.25)
 extr(2,97.8,101,rect(16,143,6,x=0,y=47),1)
 Part('heel',1,q=1.16)
 extr(1,-92,-74.35,rounded([(-22,47),(-16,39),(16,39),(22,47),(22,91),(16,98),(-16,98),(-22,91)],4),1.75,holes=[(0,rect(26,30,7,x=0,y=75),1.1,3.45)])
 Part('heelplug',2,q=1.22)
 lathe(1,0,75,[(-94,8.7),(-93.4,9.5),(-89,9.5),(-88.45,8.5)],n(10,24))
 # muzzle bushing with deep dark recessed bore
 Part('collar',1)
 lathe(1,0,69,[(164.8,16),(166,17.5),(170,17.5),(171,16.5),(172,16.5),(173,17.6,.6),(187,17.6,.6),(188,16.7),(188,11),(165,11)],n(16,56,168),True,28)
 Part('lip',2)
 lathe(1,0,69,[(165.1,10.75),(189,10.75),(190,11.9),(199.7,11.9),(201,10.7),(201,7.9),(200,7.25),(199,7.25),(198.5,5.4),(165.1,5.4)],n(14,32),True)
 # carrier in the charging recess and ejection well
 Part('slide',3,'slide')
 extr(0,-16.7,16.7,rect(125,25,4,x=21,y=70),1.2)
 Part('pull',2,'slide',1.1)
 lathe(0,56,71,[(-41,7),(-40.2,8.2),(-38,8.2),(-37,7.1,.45),(-31,7.1,.45),(-30,8.2),(-28.2,8.2),(-27,7.3),(-27,4.5),(-16,4.5)],n(10,32,96),False,16)
 # lower housing with integral swept front bow
 Part('bridge',1)
 outer=rounded([(-57,41.94),(-57,30),(-33,22),(-25,14),(22,14),(28,4),(32,-7),(73,-7),(80,0),(83.12,14),(83.25,22),(83.25,41.94)],5)
 outer=outer[::-1] if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(outer,prev(outer)))<0 else outer
 hole=rounded([(29,18),(29,9),(34,-2),(69,-2),(75,3),(79,18),(73,21),(34,21)],4)
 # split rear support from guard via sculpted bevel
 extr(0,-13.6,13.6,outer,1.45,through=[(hole,1.15)])
 # Narrow the bow below the housing, with a broad fillet at its root.
 for v in K.o.v:
  v.x*=1-.405*min(1,max(0,(22-v.z)/19))*min(1,max(0,(v.y-22)/12))
 Part('trigger',2,'trigger')
 extr(0,-4.1,4.1,rounded([(36,22),(39,18),(38,10),(41,5),(47,3),(48,5),(44,9),(44,15),(49,22)],2.2,n(1,3,3)),.65)
 # grip with open magazine socket, layered and uneven cloth wrap
 Part('handle',4)
 def handle(z,w,h,r):
  return [V((a,b+z*.17,z)) for a,b in rect(w,h,r,n(2,4))]
 seq=[(-70,33,48,8),(-68,36,50,9),(-64,36,50,9),(-61,33,47,8),(-42,32.8,47,8),(-15,33,46,8),(5,33,47,8),(11,36,51,10),(14.4,37,53,10)]
 inner=[(14.4,24,37,4),(-67,24,37,4),(-70,27,40,4)]
 K.o.skin([handle(*s) for s in seq+inner],loop=True)
 Part('binding',5,q=1.04)
 wraps=[]
 for k in range(6):
  for t in ([0,.22,.78] if K.level==0 else ([0,.09,.21,.5,.84,.96] if K.level==1 else ar(0,.96,15))):
   ring=[]
   a=(k+t)/6;z=-60+62*a
   for x,y in rect(36.5,51,9,n(2,5,14)):
    w=math.atan2(y,x)
    h=z+(3.7*sin(w+.22*k)+1.2*sin(w*3+.52*k))*(.42+.54*sin(pi*a))+.62*sin(k*3+w*2)
    rad=.4*sin(w*2+z*.18)+.31*sin(w*4+z*.2)+(.0 if t==0 else .85*sin(t*pi)**.5-.3*t)
    if K.level==2:rad+=.23*sin(33*a+3*w)+.15*sin(96*a+8*sin(w+4*a))
    ring.append(V((x*(1+rad/18),y*(1+rad/25)+h*.17,h)))
   wraps.append(ring)
 for ring in [wraps[-1],wraps[0]]:
  wraps.append([V((v.x*.865,(v.y-.17*v.z)*.88+.17*v.z,v.z)) for v in ring])
 K.o.skin(wraps,loop=True)
 Part('magazine',6,'mag',.86)
 # drawn steel channel with recessed flutings
 p=rect(32,178,3,x=0,y=-74)
 extr(0,-10.65,10.65,p,1.6,holes=[(s,slot(u,-79,4.4,142,2.1),.62,1.2) for u in [-7.3,7.3] for s in [0,1]])
 for v in K.o.v:v.y+=v.z*.17
 Part('shoe',2,'mag',.83)
 extr(2,-169,-162.8,rect(24,37,3.5,x=0,y=-28),1.25)
 # handstop
 Part('foreguard',4)
 pr=[(83,20),(89,16),(146,16),(151,10),(158,10),(161,24),(161,38),(156,41.9),(83,41.9)]
 ribs=[(s,slot(92+i*8.5,30,4.25,16,2,-.14),.65,2.05) for s in (0,1) for i in range(7)]
 extr(0,-20.6,20.6,rounded(pr,3),1.6,holes=ribs,capq=.95)
 # bent wire butt and socket, rubber shoulder shoe
 Part('hinge',2)
 extr(1,-105,-91.8,rect(34,24,5,x=0,y=51),1.6)
 for i,s in enumerate([1,-1]):
  Part('wire'+str(i),1,q=.8)
  path=bezier([(s*8,-113.6,51+s*4),(s*10,-131,50+s*5),(s*11,-211,39+s*12),(s*11,-240,20+s*24),(s*11,-257,11+s*33)],17,n(2,5))
  tube(path,lambda i:circ(4.85,n(6,12)))
 Part('butt',4,q=.84)
 extr(0,-17,17,rounded([(-274,-31),(-264,-34),(-251,-25),(-247,40),(-253,52),(-266,52),(-269,10)],6),3)
 # low protective ears and square post
 for k,y in enumerate([-54,143]):
  Part(['notch','hood'][k],1,q=1.25)
  if not k:
   pr=[(-16,97.8),(16,97.8),(16,102),(12,105),(11,118),(5,118),(4,111),(-4,111),(-5,118),(-11,118),(-12,105),(-16,102)]
  else:
   pr=[(-15,97.8),(15,97.8),(15,103),(13,118),(10,118),(9,105),(2,105),(1.6,116),(-1.6,116),(-2,105),(-9,105),(-10,118),(-13,118),(-15,103)]
  extr(1,y-(10 if k==0 else 6),y+(10 if k==0 else 6),rounded(pr,1.5,n(1,2)),.68)
 Part('windage',2,q=1.18)
 lathe(0,-54,102,[(-20,4.7),(-19,5.8,.4),(-15,5.8,.4),(-14,4.2),(-13,3.2),(14,3.2),(15,4.3),(17.5,4.3),(18,3.8)],n(8,32),False,16)
 # fasteners contain stamped slot and counterbore in relief bake
 for i,(x,y,z,r) in enumerate([(-1,-62,54,4.6),(1,-62,54,4.6),(-1,85,54,4.25),(1,85,54,4.25),(-1,-83,63,5.3),(1,-83,63,5.3),(-1,-19,31,5.6),(1,-19,31,5.6),(-1,21,30,3.85),(1,21,30,3.85),(-1,69,31,4.75),(1,69,31,4.75)]):
  Part('stud%02d'%i,2,q=.89)
  s=21 if i<4 else (22 if i<6 else 13.6)
  lathe(0,y,z,[(x*(s+dx),r*rr) for dx,rr in ([(-.1,1),(1.25,1),(2.6,.55)] if K.level==0 else [(-.1,1),(.9,1),(1.6,.83),(1.6,.74),(1.3,.67),(2.2,.65),(2.6,.55)])],n(6,16))
 Part('switch',2,'lever')
 extr(0,-19,-15.7,rounded([(-22,27),(-14,26),(-1,31),(-1,35),(-19,36),(-24,34)],2),.78)
 # webbing draped through metal swivel
 Part('swivel',7,q=.86)
 extr(1,147,152,rect(30,18,5,x=0,y=6),.84,through=[(rect(22,10,3,x=0,y=6),.72)])
 Part('sling',8,'part1',.9)
 # Bound webbing path across the two apertures of the slide, then around the swivel
 path=bezier([(0,145,0),(0,145,3.8),(0,154.1,3.8),(.2,154.1,-5),(-1,159,-22),(2,166,-45),(12,169,-75),(16,163,-109),(17,153,-125),(14,139,-132),(11,126,-128),(8,118,-116),(0,122,-87),(-5,135,-56),(-4,146,-42),(-4,146,-32.48),(-4,136.4,-32.48),(-4,136.4,-25.52),(-4,146,-25.52),(-4,146,-15),(-1,145,-7)],12,n(1,3,10))
 rings=[]
 for i,p in enumerate(path):
  t=unit(path[(i+1)%len(path)]-path[i-1])
  d=min(1,max(0,(-p.z-7)/55))
  if p.y<149:d=min(d,max(0,(-p.z-41)/33))
  x=unit(V((1,d*.39*sin(p.z*.072),d*.23*cos(p.z*.044))))
  y=unit(t.cross(x));x=y.cross(t)
  rings.append([p+x*a+y*(b+.41*d*cos(.3*a)*sin(p.z*.17)) for a,b in rect(18.8,2.25,.72,n(1,3,6))])
 K.o.skin(rings,loop=True)
 Part('buckle',7,'part1',.97)
 extr(1,138,144,rect(27,17,3,x=-4,y=-29),.72,through=[(rect(21,10,1,x=-4,y=-29),.5)])

 Part('tongue',7,'part1')
 lathe(0,141,-29,[(-15,1.4),(7,1.4)],n(6,12))
 # compression collars at stock sockets
 for i,s in enumerate([1,-1]):
  Part('ferrule'+str(i),2,q=.94)
  lathe(1,8*s,51+4*s,[(-114,5.6),(-113,6.6),(-104.6,6.6)],n(7,16))
