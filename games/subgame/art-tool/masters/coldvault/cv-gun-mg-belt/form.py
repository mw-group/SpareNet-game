# Design space in millimetres. X to the shooter's right, Y downrange, Z up.
steel,ink,iron,park,black,rubber,bakelite,olive,rim,brass,copper,burnished,ochre,ivory,pit,linkage=range(16)
colors=['454a4e','262b30','626469','383e46','323232','262322','803f29','696a46','454736','ce9e55','ad603d','83827b','de9e33','efe1b9','101216','4e4a45']
def circle(r,n):return [(r*cos(i*2*pi/n),r*sin(i*2*pi/n)) for i in range(n)]
def rr(w,h,r,n=2,x=0,z=0):
 r=min(w*.499,h*.499,r)
 if high:n=max(4,n*2)
 return [(x+sx*(w/2-r)+r*cos((k+i/n)*pi/2),z+sz*(h/2-r)+r*sin((k+i/n)*pi/2)) for k,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for i in range(n+1)]
def shell(axis,rings,loop=False):
 v=[];f=[];n=len(rings[0][1])
 for t,points in rings:
  for a,b in points:v.append(((t,a,b),(a,t,b),(a,b,t))[axis])
 if not loop:f=[tuple(range(n))[::-1],tuple(range(len(v)-n,len(v)))]
 for j in range(len(rings)-(not loop)):
  k=j*n;l=(k+n)%len(v)
  f.extend((k+i,k+(i+1)%n,l+(i+1)%n,l+i) for i in range(n))
 return v,f
def profile(axis,a,b,points):return shell(axis,[(a,points),(b,points)])
def rect(axis,a,b,x,z,w,h,r=1,n=1):
 return profile(axis,a,b,rr(w,h,r,n,x,z))
def lathe(axis,x,z,points,n=16,loop=False):
 if high:n=max(n*2,32) if n>8 else n
 return shell(axis,[(s,[(x+a,z+b) for a,b in circle(r,n)]) for s,r in points],loop)
def pin(axis,a,b,x,z,r,n=16):return lathe(axis,x,z,[(a,r),(b,r)],n)
def yoke(axis,stations,n=2):
 # depth, lateral offset, width, underside, crown, corner radius
 return shell(axis,[(t,rr(w,top-base,r,n,x,(top+base)/2)) for t,x,w,base,top,r in stations])
def merge(parts):
 v=[];f=[]
 for a,b in parts:
  f.extend([tuple(i+len(v) for i in face) for face in b]);v.extend(a)
 return v,f
def convert(raw):
 bm=bmesh.new()
 verts=[bm.verts.new(p) for p in raw[0]]
 for face in raw[1]:bm.faces.new([verts[i] for i in face])
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.normal_update()
 if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces));bm.normal_update()
 return bm
def data(bm):
 me=bpy.data.meshes.new('tool');bm.to_mesh(me);bm.free()
 return me
def boolean(bm,raw,op):
 obj=link(data(bm),'base')
 cut=link(data(convert(raw)),'die')
 mod=obj.modifiers.new('die','BOOLEAN');mod.operation=op;mod.object=cut;mod.solver='EXACT'
 bpy.context.view_layer.update()
 bm=bmesh.new();bm.from_object(obj,bpy.context.evaluated_depsgraph_get())
 for item in (obj,cut):
  me=item.data;bpy.data.objects.remove(item,do_unlink=True);bpy.data.meshes.remove(me)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0003)
 bmesh.ops.dissolve_limit(bm,angle_limit=.0001,verts=list(bm.verts),edges=list(bm.edges))
 bm.normal_update()
 return bm
def unit(name,group='gun'):
 global cat,bone
 cat=name;bone=group
def piece(raw,m,bev=0,seg=1,cut=None,union=None,paint=None,detail=False,importance=1,angle=35):
 global seq
 seq+=1
 if detail and not high:return
 bm=convert(raw)
 if union:bm=boolean(bm,union,'UNION')
 if cut:bm=boolean(bm,cut,'DIFFERENCE')
 if bev and (high or seg):
  edges=[e for e in bm.edges if e.is_manifold and e.calc_face_angle()>radians(angle)]
  if edges:
   bmesh.ops.bevel(bm,geom=edges,offset=bev,segments=max(4,seg*3) if high else seg,affect='EDGES',profile=.5,clamp_overlap=True)
 bm.normal_update()
 if not all(e.is_manifold for e in bm.edges):print('CHECK manifold',cat,seq)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0008)
 bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
 bm.normal_update()
 for face in bm.faces:
  face.smooth=True;face.material_index=paint(face.calc_center_median(),face.normal) if paint else m
 for e in bm.edges:
  e.smooth=e.is_manifold and e.calc_face_angle(0)<radians(61 if high else 52)
 # Weighted normals allow large flat stamped panels with rounded edges.
 me=data(bm);ob=link(me,'%03i-%s'%(seq,cat))
 mod=ob.modifiers.new('harden','WEIGHTED_NORMAL');mod.keep_sharp=True;mod.weight=35;mod.mode='FACE_AREA_WITH_ANGLE';mod.thresh=.12
 jobs.append((seq,cat,bone,ob,importance))
def screw(x,s,z,d,r=4.6,axis=0,live=False):
 # relieved countersink, raised socket head with internal hex
 t,u,v=[(x,s,z),(s,x,z),(z,x,s)][axis]
 if high:
  pts=[(-.35,1.16),(.25,1.16),(.45,1),(.48,.93),(1.15,.81),(1.15,.48),(.78,.39),(.21,.39)]
  p=lathe(axis,u,v,[(t+a*d,b*r) for a,b in pts],18)
 else:p=pin(axis,t-.35*d,t+1.65*d,u,v,r,12)
 piece(p,iron,paint=lambda c,n:pit if ((c[(axis+1)%3]-(v if axis==1 else u))**2+(c[(axis+2)%3]-(u if axis==1 else v))**2)<(.46*r)**2 and high else iron,detail=not live,importance=.15)
def build():
 global seq
 unit('receiver')
 # single folded frame with integral stock ferrule, grip swell and stepped feed bed
 stations=[(-92,0,42,55,105,8),(-88,0,50,50,109,9),(-72,0,50,50,109,9),(-69,0,47,51,106,8),(-59,0,48,50,106,8),(-42,0,51,45,106,8),(-25,0,54,37,106,8),(-9,0,54,36,106,8),(63,0,54,36,106,8),(77,0,54,39,106,8),(84,0,54,42,106,8),(91,0,54,42,93,6),(171,0,54,42,93,6),(180,0,54,42,106,8),(198,0,54,42,106,8),(209,0,51,45,103,8),(219,0,46,50,101,8)]
 holes=[rect(0,16,31,120,75,82,22,5,3)]
 for d in (-1,1):
  holes.extend([rect(0,d*24.3,d*31,14,60,85,9,4,2),rect(0,d*24,d*30,27,91,90,11,4,2)])
 piece(yoke(1,stations,3),steel,1.05,1,cut=merge(holes),paint=lambda p,n:pit if abs(p.x)<20 and 69<p.y<168 and p.z<88 else (ink if p.y< -69 else steel))
 # ribbed reinforcing rail flares into guide, notches for takedown
 for d in (-1,1):
  piece(profile(0,d*25.9,d*29.8,[(-29,70),(51,70),(69,74),(69,79),(0,79),(-29,77)]),park,1.15,1)
  for s,z in [(-15,49),(60,49),(79,89),(189,82),(185,57),(91,52),(151,52),(55,83),(-9,84),(8,84)]:screw(d*27,s,z,d,3.45)
  screw(25*d,-51,72,d,6.2,live=True)
  screw(25*d,-80,81,d,5.8)
 piece(rect(2,41.8,50,0,137,59,101,6),ink,1,1)
 # two-piece crescent safety switch
 piece(lathe(0,-18,68,[(-35,6),(-33,9),(-30,9),(-29,7),(-26,7)]),ink,.5,1)
 piece(profile(0,-36.5,-33.8,[(-22,71),(-19,64),(1,58),(7,61),(6,66),(-10,67)]),iron,.8,1)
 screw(-36.5,-17,68,-1,3.2)
 for s in (22,39,56):
  piece(pin(0,-30.9,-28.9,s,74.5,2.6,12),iron,.48,1)
 for d in (-1,1):
  piece(profile(0,d*26,d*29,[(93,46),(98,43),(163,43),(171,46),(171,55),(162,59),(95,59)]),park,1,1)
  for s in [101,160]:screw(d*29,s,51,d,3.6)
 
 unit('shuttle','slide')
 piece(yoke(1,[(80,19,9,65,85,3),(88,19,10,65,85,3),(94,19,10,65,85,3),(98,18,8,65,85,3),(155,18,8,65,85,3),(160,18,8,68,82,3)]),burnished,.7,1)
 unit('charger','lever')
 piece(lathe(0,42,91,[(-62,5),(-60,8),(-51,8),(-48,5),(-41,4),(-32,5),(-30,6),(-25,6)],16),ink,.6,1)
 piece(rect(0,-32,-25,43,91,34,9,3),iron,.55,1)
 unit('stock')
 # smooth tapered cheek and scalloped heel
 butt=[(-273,0,46,-6,109,13),(-266,0,46,-6,102,13),(-256,0,46,-4,99,14),(-247,0,45,2,99,15),(-224,0,43,22,99,16),(-209,0,42,33,99,18),(-196,0,41,40,99,18),(-177,0,40,45,99,18),(-143,0,38,51,101,17),(-123,0,37,54,109,16),(-109,0,38,55,106,14),(-97,0,41,54,105,11),(-92,0,42,55,105,10)]
 piece(yoke(1,butt,4),black,1,1,cut=rect(0,-30,30,-253,39,8,39,3.9,3))
 piece(yoke(1,[(-292,0,41,-5,105,11),(-289,0,45,-8,109,12),(-284,0,47,-9,111,13),(-276,0,47,-9,111,13),(-273,0,46,-7,110,13)],3),rubber,1,1)
 for d in (-1,1):
  screw(d*22.7,-261,86,d,5)
  screw(d*19.4,-121,77,d,4)
 # laminated cheek pad and two recessed mould lines
 piece(yoke(1,[(-270,0,40,90,110,7),(-264,0,45,85,114,10),(-249,0,46,82,115,11),(-160,0,42,85,114,11),(-141,0,40,88,113,9),(-131,0,36,94,110,6)],3),rubber,1,1)
 unit('grip')
 piece(yoke(2,[(-71,0,31,-47,3,8),(-68,0,36,-49,6,8),(-62,0,36,-48,7,8),(-59,0,32,-44,6,9),(-44,0,32,-37,8,11),(-35,0,34,-33,10,11),(-19,0,35,-28,14,12),(-4,0,34,-25,18,11),(11,0,33,-23,19,10),(21,0,34,-26,17,10),(28,0,36,-31,16,10),(34,0,40,-42,20,9),(41,0,42,-44,20,7),(46,0,41,-43,21,7)],3),black,1.3,1)
 for d in (-1,1):screw(17*d,-8,-18,d,4.5)
 piece(profile(0,-8,8,[(13,11),(49,11),(60,15),(71,29),(75,37),(67,37),(57,22),(49,18),(14,18)]),ink,2,2)
 unit('trigger','trigger')
 piece(profile(0,-5,5,[(32,40),(36,35),(37,29),(35,24),(31,21),(34,20),(40,23),(43,28),(44,35),(44,40)]),iron,1.35,2)
 unit('tray')
 piece(yoke(1,[(89,-10,72,88,94,2),(94,-11,76,88,95,2),(167,-11,76,88,95,2),(172,-9,72,88,94,2)]),park,1,1)
 for i in [100,154]:piece(rect(2,94,96.6,2,i,44,8,3),burnished,.75,1)
 # locking feed lid swings around front transverse trunnion
 unit('lid','hammer')
 lid=[(-34,0,42,106,112,2),(-29,0,50,106,120,4),(-18,0,53,106,123,5),(22,0,53,106,123,5),(36,0,53,106,124,5),(55,0,54,106,130,6),(69,0,55,106,132,7),(87,0,56,106,132,7),(158,0,56,106,132,7),(169,0,55,106,131,7),(181,0,50,106,127,6),(192,0,43,106,123,5),(198,0,42,106,116,4)]
 piece(yoke(1,lid,3),park,1,1,cut=rect(2,126,135,0,114,25,87,8,4))
 # central stamped spine, two longitudinal cuts & thumb catch
 piece(rect(2,125.9,129,0,112,13,65,5,3),steel,.95,2)
 piece(yoke(1,[(-32,0,22,115,120,2),(-27,0,24,118,126,3),(-13,0,24,121,129,2),(-8,0,22,122,126,2)]),ink,.6,1)
 for d in (-1,1):
  for s in (7,78,163):screw(26.5*d,s,115,d,3.6)
  piece(rect(0,26*d,30*d,114,112,66,9,3),ink,1,1)
 for s in [63,163]:screw(0,s,132,1,4,2)
 piece(rect(2,102,107,0,134,25,60,3),iron,.8,1)
 for s in [112,141]:piece(rect(2,100,103,0,s,33,9,2),ink,.65,1)
 unit('pivot')
 piece(lathe(0,193,110,[(-32,7.8),(-29,9),(-22,9),(-21,6),(21,6),(22,9),(29,9),(32,7.8)]),ink,.7,1)
 for d in (-1,1):
  piece(profile(0,d*22,d*29,[(182,96),(183,111),(188,117),(198,117),(204,109),(206,94)]),steel,1.2,1)
  screw(d*32,193,110,d,4.8)
 unit('bin','mag')
 # enamel ammunition tin, folded rim, fluted depression panels
 box=[(-120,-10,121,104,192,10),(-116,-10,127,101,195,10),(-107,-10,130,97,196,10),(-94,-10,132,89,196,10),(-83,-10,132,86,196,10),(14,-10,132,86,196,10),(21,-10,131,87,195,9)]
 punches=[]
 for d in (-1,1):
  x=-10+66*d
  for j in range(3):
   punches.append(rect(0,x-5*d,x+5*d,111+30*j,-44,14,104 if j else 87,6,3))
 for s,d in [(86,1),(196,-1)]:
  for j in [-45,-10,25]:punches.append(rect(1,s-3*d,s+5*d,j,-38,17,84,8,3))
 piece(yoke(2,box,3),olive,1.7,1,cut=merge(punches))
 piece(yoke(2,[(-125,-10,122,105,194,10),(-122,-10,128,102,197,10),(-116,-10,131,100,197,10)],2),rim,1.25,1)
 piece(yoke(2,[(18,-10,138,83,199,10),(23,-10,140,82,200,10),(28,-10,137,84,198,10),(34,-10,136,84,198,10),(37,-10,130,87,195,9)]),rim,1,1,cut=rect(2,26,44,-68,130,18,79,5,2))
 piece(rect(2,35,43,0,139,57,94,6),park,1,1)
 for x,d in [(-76,-1),(56,1)]:
  piece(profile(0,x,x+d*4,[(126,-9),(153,-9),(153,25),(148,28),(131,28),(126,25)]),rim,1,1)
  piece(pin(1,123,156,x+4*d,18,4,12),iron,.65,1)
  screw(x+4*d,139,0,d,3.5)
 # belt grouped into four + four, with crimp shoulders, primer and split spring links
 for i,(x,z) in enumerate([(-12,101.5),(-26.2,101.5),(-40.4,101.5),(-54.6,101),(-66.5,93.1),(-70.2,79.4),(-70,65.2),(-69,51)]):
  unit('links-'+str(i//4+1),'part'+str(i//4+1))
  rounds=[(93.25,2.25),(93.55,2.65),(94,2.8),(94,5.5),(94.6,6),(96.5,6),(97.5,4.9),(99.5,4.9),(100.5,6)]
  for s in (109,125):
   rounds += [(s-3.7,5.85),(s-3.55,6.68),(s-3.05,6.98),(s+3.05,6.98),(s+3.65,5.85)]
  rounds += [(132,5.65),(136,4.1),(142,4),(143,3.7),(150,3.3),(156,2),(161,1.02)]
  def casing(p,n):
   if p.y<94:return copper
   if p.y<94.6:return burnished
   if p.y>142:return copper
   return linkage if min(abs(p.y-109),abs(p.y-125))<3.7 else brass
  piece(lathe(1,x,z,rounds,16),brass,.19,0,paint=casing)
  seq+=3 # reserve the former primer and collar IDs for atlas painting
  # belt web rotates as the links come over the box
  ang=radians([0,0,0,19,55,85,91,95][i])
  def belt(p):
   v,f=p
   return [(x+a*cos(ang)-c*sin(ang),b,z+a*sin(ang)+c*cos(ang)) for a,b,c in v],f
  piece(belt(rect(2,5,7.6,0,117,8,15,1)),ink,.45,0)
  piece(belt(rect(1,113,121,-6.7,3,6,5,1)),linkage,.7,1)
 
 # retained belt tail tucked into the mouth
 unit('bin','mag')
 piece(lathe(1,-68,37,[(94,4),(96,6),(99,6),(101,5),(153,5),(155,6),(158,6),(160,4)],16),park,.48,1)
 piece(rect(1,112,122,-73,42.5,5,10,1),ink,.5,1)
 unit('fore-end')
 piece(yoke(1,[(219,0,46,51,100,8),(223,0,52,42,103,9),(232,0,53,40,103,9),(235,0,51,39,102,9),(311,0,51,39,102,10),(359,0,51,39,102,10),(388,0,50,40,102,10),(430,0,48,42,102,9),(456,0,45,44,101,9),(463,0,40,48,99,9)],3),black,1,1,paint=lambda p,n:park if p.z>70 else black,cut=merge([rect(0,-33,33,s,88,17,11,5.4,3) for s in range(247,452,25)]+[rect(2,92,108,0,s,11,21,5,3) for s in range(259,447,25)]))
 # heat shield and lower finger ledges
 for d in (-1,1):
  piece(profile(0,d*22,d*27,[(225,69),(233,65),(393,65),(450,69),(453,74),(238,74),(225,73)]),park,1.15,1)
  for s in [234,391,442]:screw(d*27,s,70,d,3.5)
 unit('tube')
 piece(lathe(1,0,84,[(461,15),(470,15),(474,12),(485,12),(490,15),(507,15),(513,13),(519,13),(521,11.8),(601,11.8),(606,14),(618,14),(620,12)],24),steel,.45,1)
 piece(lathe(1,0,55,[(461,10),(477,10),(482,13),(519,13),(524,11),(532,11),(533,8),(544,8),(546,6)],16),park,.45,1)
 unit('ferrule')
 piece(yoke(1,[(469,0,32,43,93,8),(477,0,40,40,100,9),(498,0,40,40,100,9),(503,0,35,44,97,8)],2),ink,1,1)
 unit('brake')
 piece(lathe(1,0,84,[(616,14),(618,16),(626,16),(629,18),(681,18),(684,16),(688,16),(690,18),(698,18),(701,16),(701,11),(697,9.8),(680,9.8),(625,9.8),(625,5),(616,5)],24,True),park,.65,1,cut=merge([rect(0,-25,25,s,84,9,18,3,2) for s in [638,654,670]]),paint=lambda p,n:pit if p.x**2+(p.z-84)**2<100 else park)
 unit('bipod')
 for d in (-1,1):
  # hinged clamp, rectangular-to-round telescoping shank, angled shoe
  piece(profile(0,17*d,27*d,[(466,54),(475,61),(488,59),(492,48),(483,27),(472,25),(466,30)]),steel,2,1)
  piece(pin(0,d*26,d*31,478,50,7,16),iron,.6,1)
  screw(d*31,478,50,d,4)
  x=d*18
  piece(lathe(1,x,32,[(324,6),(411,6),(412,8),(419,8),(421,7),(449,7),(451,8),(465,8),(469,10),(477,10),(482,8)],14),park,.7,1)
  piece(yoke(1,[(310,d*18,14,26,35,2),(316,d*18,20,21,40,4),(324,d*18,21,21,41,5),(330,d*18,16,23,40,4)],2),ink,.9,1)
  piece(profile(0,d*9,d*28,[(312,24),(311,20),(340,17),(348,20),(348,23),(333,22),(324,24)]),steel,.9,1)
  screw(d*28,320,29,d,3.7)
 unit('carry')
 piece(pin(0,24,41,221,85,12,20),ink,1.2,1)
 piece(profile(1,212,230,[(31,77),(40,77),(46,86),(49,105),(62,127),(61,143),(51,144),(48,131),(35,111),(32,96)]),steel,2.5,2)
 piece(pin(0,42,48,221,87,7,14),iron,.7,1)
 screw(48,221,87,1,4)
 # one swept handle with moulded transverse ribs and metal end caps
 handle=[(208,8),(210,10),(221,10),(227,8),(228,11),(230,14),(234,14),(237,12)]
 for s in range(242,345,10):
  r=12+.95*sin(pi*(s-239)/108)
  handle.extend([(s-2.1,r),(s-1,14.6),(s+1,14.6),(s+2.1,r)])
 handle.extend([(347,14),(352,14),(354,11),(355,9.5),(357,11),(361,11),(362,7)])
 piece(lathe(1,55,141,handle,18),bakelite,.58,0,paint=lambda p,n:bakelite if 227.5<p.y<354.5 else ink)
 seq+=12
 screw(55,208,141,-1,5,1)
 # retaining flange and pressed support at handle pivot
 piece(pin(0,24,39,237,78,7.2,14),iron,.6,1)
 piece(rect(0,25,32,223,82,40,22,5,2),ink,1.2,1)
 unit('rear')
 # peep, windage and winged backsight
 piece(yoke(1,[(-77,0,38,105,114,3),(-69,0,43,105,121,4),(-51,0,43,105,121,4),(-38,0,37,105,114,3)],2),ink,1,1)
 piece(rect(2,120,137,0,-57,16,13,3,2),steel,1.6,1)
 for d in (-1,1):
  piece(profile(0,14*d,20*d,[(-74,116),(-73,130),(-65,144),(-61,146),(-52,145),(-44,129),(-44,116)]),park,1.9,2)
  piece(lathe(0,-59,128,[(d*19,7),(d*21,10),(d*23,10),(d*24,9),(d*26,11),(d*32,11),(d*34,9)],22),iron,.5,1)
  screw(34*d,-59,128,d,5)
 piece(lathe(1,0,146,[(-65,9),(-64,11),(-60,11),(-58,10),(-54,10),(-53,9),(-53,7),(-57,6.7),(-62,6.7),(-65,7.5)],32,True),ink,.45,1)
 unit('front')
 piece(profile(0,-8,8,[(470,93),(477,105),(487,136),(499,136),(504,98),(498,92)]),steel,2,2,cut=profile(0,-10,10,[(483,103),(493,121),(496,103)]))
 piece(lathe(1,0,146,[(484,14),(486,15.5),(498,15.5),(500,14),(500,11.8),(484,11.8)],28,True),ink,.6,1)
 piece(lathe(2,0,492,[(131,4),(137,4),(138,2),(146,1.25)],12),iron,paint=lambda c,n:ochre if c.z>139 else iron)
 screw(-8,494,129,-1,3.8)
def buildPass(isHigh):
 global high,seq,jobs
 jobs=[];high=isHigh;seq=0
 build()
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 totals=collections.Counter()
 rows=[]
 for num,label,group,obj,wt in jobs:
  me=obj.evaluated_get(dg).data
  if len(me.polygons)==0:print('EMPTY',num,label)
  totals[label]+=len(me.polygons)
  v=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',v)
  f=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',f)
  n=np.empty(len(me.loops)*3,'f');me.corner_normals.foreach_get('vector',n)
  m=np.array([p.material_index for p in me.polygons],dtype='i')
  rows.append((num,label,group,wt,v.reshape(-1,3),f.reshape(-1,3),n.reshape(-1,3,3),m))
 print('HIGH' if high else 'VIEW',len(rows),sum(totals.values()),dict(totals),flush=True)
 return rows
hi=buildPass(True)
clean()
lo=buildPass(False)
