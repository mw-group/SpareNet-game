# All design profiles are drawn in side elevation. Millimetres in the machining scene.
C=bpy.context; D=bpy.data; V=mu.Vector
parts=[]
def solid(verts,faces):
 m=D.meshes.new('billet')
 m.from_pydata([(x,y-210,94-d) for x,y,d in verts],[],faces)
 m.update()
 b=bmesh.new();b.from_mesh(m)
 bmesh.ops.recalc_face_normals(b,faces=b.faces[:]);b.to_mesh(m);b.free()
 ob=D.objects.new('blank',m);C.collection.objects.link(ob)
 return ob
def loft(rings):
 n=len(rings[0]); end=n*(len(rings)-1)
 return solid([p for row in rings for p in row],[list(range(n)),list(range(end,end+n))]+[(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i) for k in range(0,end,n) for i in range(n)])
def side(path,a,b):
 return loft([[(x,y,d) for y,d in path] for x in [a,b]])
def long(path,a,b):
 return loft([[(x,y,d) for x,d in path] for y in [a,b]])
def deep(path,a,b):
 return loft([[(x,y,d) for x,y in path] for d in [a,b]])
def rect(l,r,t,b):
 return [(l,t),(r,t),(r,b),(l,b)]
def circle(a,b,r,n=32,rot=0):
 return [(a+r*cos(i*2*pi/n+rot),b+r*sin(i*2*pi/n+rot)) for i in range(n)]
def mirror(q):
 return q+[(-x,z) for x,z in q[::-1]]
def rounded(l,r,t,b,w,n=4):
 return [(x+w*cos(i*pi/(2*n)),z+w*sin(i*pi/(2*n))) for j,(x,z) in enumerate([(r-w,b-w),(l+w,b-w),(l+w,t+w),(r-w,t+w)]) for i in range(n*j,n*(j+1)+1)]
def activate(o):
 C.view_layer.objects.active=o
def app(o,m):
 activate(o);bpy.ops.object.modifier_apply(modifier=m.name)
def cut(o,c):
 m=o.modifiers.new('mill','BOOLEAN');m.operation='DIFFERENCE';m.solver='EXACT';m.object=c;app(o,m)
 D.objects.remove(c,do_unlink=True)
def save(o,name,mat,w=.45,segs=2,bone='gun',angle=28):
 b=bmesh.new();b.from_mesh(o.data)
 bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=.0003)
 bmesh.ops.dissolve_limit(b,angle_limit=.0002,verts=b.verts[:],edges=b.edges[:])
 b.normal_update(); b.to_mesh(o.data);b.free()
 o.name='gun-'+name
 parts.append((o,mat,w,segs,bone,angle))
def both(o,path,x):
 for s in (1,-1):cut(o,side(path,s*x,s*35))
# receiver -- outline flows into the grip and guard. The tapered dust cover,
# undercut, open well and clearance around the hammer are part of this casting.
frame=side([(5,39.5),(241,39.5),(248,40.8),(254,43),(256,45),(255,47.5),(250,49),(241,49.8),(234,51),(229,53),(226,56),(224.6,59.5),(224.8,64),(226,69),(250.6,141),(253,144),(253,148),(196,148),(196,144),(197,142),(181,89),(179,84),(176,81.5),(173,80),(134,80),(128,79.3),(124,77.5),(121,74),(119.8,70),(119.8,61),(118.7,57),(116,54),(111,52),(103,51),(14,51),(8,49),(5,46)],-13,13)
cut(frame,side([(132,52),(159,52),(163,53),(166,56),(170,66),(170,70),(168.5,73),(165,74.6),(133,74.6),(129,73.5),(126.5,71),(125.5,68),(125.5,59),(126.5,55.7),(129,53.2)],-22,22))
for s in (-1,1):
 cut(frame,loft([[(s*x,y,d) for x,y in [(7.2+v,112),(7.2+v,172),(14.7+v,181),(27,181),(27,112)]] for d,v in [(47,7),(60,0),(82,0)]]))
 cut(frame,long([(s*8,51),(s*14,44),(s*24,44),(s*24,54),(s*8,54)],0,102))
cut(frame,side([(231,37),(258,37),(258,46.2),(231,46.2)],-5.3,5.3))
def well(x,w,top,base):
 return loft([[(a,198+.29*(d-60)+y,d) for a,y in rounded(-x,x,-w,w,3.1,3)] for d in (top,base)])
cut(frame,well(9,18.8,43,154))
save(frame,'receiver','frame',.56,3)
# fixed triangular shroud with twin reliefs, cut vents and machined bore
bar=long(mirror([(5.6,6),(7,7.1),(7,9.6),(13.4,15.4),(15.9,21),(15.9,31.5),(14,34.1),(12.6,34.1),(12.6,39)]),0,123)
cut(bar,long(circle(0,22,7.1,44),-3,85))
cut(bar,long(circle(0,22,9.5,44),-3,1.6))
cut(bar,long(circle(0,35.3,2.65,28),-1,2.25))
for j in range(3):
 y=8+j*10.1
 both(bar,[(y,28.8),(y+5.2,18),(y+10.6,18),(y+5.4,28.8)],10.4)
both(bar,[(39.5,28.8),(44.6,18),(111.8,18),(116,21.4),(116,26),(113.2,28.8)],11.9)
for j in range(5):
 y=30+j*17
 cut(bar,side(rect(y,y+5,3,8.15),-15,15))
save(bar,'mantle','silver',.44,3)
save(long(circle(0,35.3,2.24,24),.18,2.1),'guide','oxide',.28,2)
# moving carriage. The open side exposes the stationary hood in battery.
car=long(mirror([(8,6.45),(11,7.25),(16.1,13.0),(16.1,31.5),(14.2,34.1),(13.35,34.1),(13.35,39)]),123.45,241)
cut(car,side([(121,2),(167,2),(167,21),(165,24),(162,25),(121,25)],-7.5,23))
cut(car,side([(224,12),(250,12),(250,43),(191,43),(191,22),(224,22)],-5.25,5.25))
for j in range(9):
 y=170.1+j*4.4
 both(car,[(y,30.2),(y+5.6,14.5),(y+7.92,14.5),(y+2.32,30.2)],14.45)
cut(car,long(mirror([(4.8,23),(4.8,34),(3.8,35)]),121,171))
cut(car,deep(rounded(-5.75,5.75,169,213.5,4.5,4),4,7.85))
# saddle for safety
save(car,'slide','slide',.44,3,'slide')
hood=long([(-7.15,7),(6,7),(10,8),(13.7,13),(14.4,16),(14.4,24.5),(-7.15,24.5)],123.25,163)
cut(hood,long(circle(0,16.7,5.55,28),147,165))
save(hood,'chamber','satin',.46,2)
piston=long(circle(0,30.1,3.95,24),123.15,167.6)
save(piston,'plunger','piston',.38,2)
# sights
save(side([(6,5.92),(6,2.2),(8,-.8),(14,-.8),(14,5.92)],-2.25,2.25),'blade','sight',.34,2)
# flat foot of the rear blade
rear=long([(-8.8,6.38),(-12.5,4.55),(-12.5,1.6),(-10,-1.2),(-3.6,-1.2),(-3.6,3.1),(3.6,3.1),(3.6,-1.2),(10,-1.2),(12.5,1.6),(12.5,4.55),(8.8,6.38)],216,234)
cut(rear,side([(213,-3),(221.35,-3),(214.35,4),(213,4)],-15,15))
save(rear,'notch','rear',.25,2,'slide')
# external cocking spur. hollow centre.
h=side([(233,40.6),(233,24),(239,22),(249.7,13.6),(252,12.4),(255,12),(258.4,13),(260.7,15.5),(261.6,18.5),(261,22),(259.4,24.5),(256,26),(252,29),(246,37),(243,42.5),(237,43)],-4.5,4.5)
cut(h,side(circle(254.2,19.3,4,22),-8,8))
save(h,'spur','hammer',.67,2,'hammer')
save(side([(141,52.15),(150,52.15),(147.7,55),(146.3,58),(146.2,61),(147.2,64),(150,67),(154,69),(157,70),(156.4,71.7),(152,71.4),(147,69.7),(143,66.6),(140.6,63),(139.7,59.2),(140,55.2)],-4.6,4.6),'trigger','oxide',.76,3,'trigger')
# one-piece safety paddles
for s,tag in [(-1,'left'),(1,'right')]:
 lever=side([(213,26),(213.6,23.4),(215,21.5),(217.5,20),(220,19.8),(223,20.7),(225.2,23),(239,25.5),(240,27),(239.5,31),(238,32),(221,32.8),(217.4,32.8),(215,31.2),(213.5,29)],s*16.2,s*20.6)
 save(lever,'safety-'+tag,'lever',.62,2,'slide')
 # moulded wrap, domed sides
 outline=[(179,62),(179,59),(181,56),(185,54.5),(210,54.5),(215,55.5),(218.8,58),(221,62),(246,138),(246.5,142),(245.3,145),(242,146),(205,146),(201,144),(199,141)]
 rings=[]
 for width,f in [(13.12,1),(15.6,.995),(17.7,.945),(19.15,.84),(20,.66)]:
  rings.append([(s*width,211+.29*(d-101)+(y-211-.29*(d-101))*f,101+(d-101)*(.65+.35*f)) for y,d in outline])
 panel=loft(rings)
 save(panel,'scale-'+tag,'panel',.62,2)
stop=side([(146,45),(147,42),(150,40.8),(154,41),(157,42.5),(178,42.5),(181,41),(189,41),(192,43),(192,48),(171,48),(166,46.8),(157,47),(154,49),(150,49.4),(147.3,48)],-16.9,-13.1)
save(stop,'catch','catch',.45,2,'lever')
save(side(circle(174,57,4.35,26),-16,-13.1),'release','release',.48,2)
save(well(8.43,18,44.5,148.2),'magazine','mag',.62,2,'mag')
foot=loft([[(x,224.3+y+(d-148)*.29,d) for x,y in rounded(-w,w,-l,l,5,4)] for d,w,l in [(148.3,16,28.5),(151,17,29.7),(156.5,17,29.7),(159,15.5,28.6)]])
save(foot,'floorplate','foot',.53,2,'mag')
def bevel(o,w,n,a):
 m=o.modifiers.new('fillets','BEVEL')
 m.limit_method='ANGLE';m.angle_limit=radians(a);m.width=w;m.segments=n;m.use_clamp_overlap=False;m.harden_normals=False
 app(o,m)
 b=bmesh.new();b.from_mesh(o.data);b.normal_update()
 for e in b.edges:
  if e.is_manifold:e.smooth=e.calc_face_angle(0)<radians(70)
 for f in b.faces:f.smooth=True
 b.to_mesh(o.data);b.free()
 norm=o.modifiers.new('planes','WEIGHTED_NORMAL');norm.weight=65;norm.keep_sharp=True;app(o,norm)
 m=o.modifiers.new('tris','TRIANGULATE');m.keep_custom_normals=True;app(o,m)
 o.data.update()
high=[]
for ob,mat,w,n,bone,a in parts:
 hi=ob.copy();hi.data=ob.data.copy();C.collection.objects.link(hi)
 bevel(hi,w,9,a)
 high.append(hi)
 hi.hide_set(True)
print('HIGH',sum(len(o.data.polygons) for o in high))
for ob,mat,w,n,bone,a in parts:
 bevel(ob,w,n,a)
 b=bmesh.new();b.from_mesh(ob.data)
 print(ob.name,len(b.faces),'non manifold',sum(not e.is_manifold for e in b.edges),'tiny',sum(f.calc_area()<.00001 for f in b.faces));b.free()
print('TOTAL',sum(len(o.data.polygons) for o,*_ in parts))
