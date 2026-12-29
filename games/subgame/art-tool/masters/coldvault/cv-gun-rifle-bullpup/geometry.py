import bpy,bmesh,math,os
import numpy as np
from math import sin,cos,tau,pi
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def path(points, steps=4):
 out=[]
 for i,p in enumerate(points):
  if len(p)==2:out.append(p);continue
  x,y=p[:2];r=p[2]
  a=np.array([x,y],float)
  v=np.array(points[i-1][:2])-a;w=np.array(points[(i+1)%len(points)][:2])-a
  v/=np.linalg.norm(v);w/=np.linalg.norm(w)
  theta=math.acos(np.clip(v@w,-1,1))/2
  m=(v+w)/np.linalg.norm(v+w);c=a+m*r/sin(theta)
  q=a+v*r/math.tan(theta)-c;d=a+w*r/math.tan(theta)-c
  ang=math.atan2(q[0]*d[1]-q[1]*d[0],q@d)
  n=max(2,round(steps*abs(ang)/1.57*(1.8 if HI else 1)))
  for t in np.linspace(0,ang,n+1):out.append(tuple(c+q*cos(t)+np.array([-q[1],q[0]])*sin(t)))
 return out
def rr(x0,x1,y0,y1,r=0,skew=0,steps=3):
 ps=[(x0,y0),(x1,y0),(x1+skew,y1),(x0+skew,y1)]
 return path([(x,y,r) for x,y in ps],steps) if r else ps
def obj(v,f):
 m=bpy.data.meshes.new('tool');m.from_pydata(v,[],f);m.update()
 ob=bpy.data.objects.new('tool',m);bpy.context.collection.objects.link(ob)
 normals(m);return ob
def normals(m):
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(m);bm.free()
def ringmesh(rings,axis,loop=False):
 n=len(rings[0]);l=len(rings)
 v=[(p[0],p[1],p[2]) if axis==0 else (p[2],p[0],p[1]) if axis==1 else (p[1],p[2],p[0]) for ring in rings for p in ring]
 f=[(j*n+i,j*n+(i+1)%n,((j+1)%l)*n+(i+1)%n,((j+1)%l)*n+i) for j in range(l if loop else l-1) for i in range(n)]
 if not loop:f.extend([tuple(range(n-1,-1,-1)),tuple(range(n*(l-1),l*n))])
 return obj(v,f)
def ex(ps,a,b,axis=0):
 return ringmesh([[(k,x,y) for x,y in ps] for k in [a,b]],axis)
def spin(pr,x,y,axis=1,n=32,loop=False,knurl=0):
 if HI:n=n*2 if not knurl else n
 return ringmesh([[(t,x+(r+(i%2)*knurl)*cos(i*tau/n),y+(r+(i%2)*knurl)*sin(i*tau/n)) for i in range(n)] for t,r in pr],axis,loop)
def mod(o,m):
 dg=bpy.context.evaluated_depsgraph_get()
 data=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg)
 o.modifiers.remove(m); old=o.data;o.data=data;bpy.data.meshes.remove(old)
def cut(o,c,op='DIFFERENCE'):
 m=o.modifiers.new('cut','BOOLEAN');m.solver='EXACT';m.operation=op;m.object=c;mod(o,m)
 if len(o.data.polygons)==0:print("empty!",c.dimensions[:],op)
 bpy.data.objects.remove(c,do_unlink=True)
 return o
def union(o,c):return cut(o,c,'UNION')
def bevel(o,rad,segs=3,limit=.44):
 m=o.modifiers.new('milled','BEVEL');m.width=rad;m.segments=segs*3 if HI else segs
 m.use_clamp_overlap=False;m.angle_limit=limit;m.loop_slide=True;m.miter_outer='MITER_SHARP'
 mod(o,m)
 return o
def finish(o,name,mat='sand',bone=38,rad=0,segs=2,limit=.45):
 if rad:bevel(o,rad,segs,limit)
 o.name=name;o.data.name=name
 m=o.data; bm=bmesh.new();bm.from_mesh(m)
 bmesh.ops.remove_doubles(bm,verts=bm.verts[:],dist=.0005)
 bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
 bm.normal_update()
 bad=sum(not e.is_manifold for e in bm.edges)
 bv=BVHTree.FromBMesh(bm)
 overlap=bv.overlap(bv)
 bm.faces.ensure_lookup_table()
 inter=sum(i<j and not(set(bm.faces[i].verts)&set(bm.faces[j].verts)) for i,j in overlap)
 print(('HIGH' if HI else 'LOW'),name,len(bm.faces),'bad',bad,inter,flush=True)
 if inter:
  pts=np.array([tuple(bm.faces[i].calc_center_median()) for i,j in overlap if i<j and not(set(bm.faces[i].verts)&set(bm.faces[j].verts))])
  print('bounds',pts.min(0).round(1),pts.max(0).round(1),pts[::max(1,len(pts)//6)].round(1),flush=True)
 bm.to_mesh(m);bm.free();m.update()
 parts.append((o,name,mat,bone))
 return o
def build(high):
 global HI,parts
 HI=high;parts=[]
 bpy.ops.wm.read_factory_settings(use_empty=True)
 # continuous injection molded frame, with large radii at the thumb web and heel
 stock=ex(path([(-254,-15),(-234,-10,5),(-213,27,5),(-193,7,5),(-97,7,5),(-70,35,14),(-39,43,14),(64,43),(100,46,6),(100,73),(-182,73),(-182,100),(-242,100,10),(-254,95)]),-22,22)
 bevel(stock,3.8,4,.91)
 grip=ex(path([(-39,52),(-22,18,12),(-44,-68,9),(1,-65,10),(18,9,24),(28,51)]),-16.6,16.6)
 bevel(grip,4.7,5,.95)
 union(stock,grip)
 guard=ex(path([(10,10),(70,10,8),(87,22,8),(92,52),(80,52),(76,26,5),(67,17,5),(12,17)]),-11,11)
 bevel(guard,2.1,3,.92)
 union(stock,guard)
 # box magazine socket, open at foot
 cut(stock,ex(rr(-182,-108,0,43,0),-14.6,14.6))
 cut(stock,ex(rr(-245,-222,22,32,4.4),-25,25))
 for side in [-1,1]:
  cut(stock,ex(path([(-178,19,4),(-105,19,4),(-84,43,2.5),(-91,47,2),(-177,47,6)]),side*19.7,side*24))
  cut(stock,ex(path([(-245,64,4),(-209,64,4),(-193,85,2),(-194,91,2),(-244,91,5)]),side*19.7,side*24))
 for side in [-1,1]:
  cut(stock,ex(rr(-37,-6,-58,7,4,18,4),side*14.3,side*19.5))
 # release clearance in the forward lip
 finish(stock,'frame')
 # armoured receiver and sliding breech
 channel=ex(path([(-181.10,73.55),(175.5,73.55),(175.5,100),(-181.10,100)]),-20.6,20.6)
 bevel(channel,2.35,3)
 cut(channel,ex(rr(-8,123,78,92,6),-26,-13))
 cut(channel,ex(rr(-182+10,-99,77,94,3),13,25))
 finish(channel,'receiver','blued',rad=.65,segs=2,limit=.61)
 finish(ex(rr(-170,-100.6,77.9,93.1,2.31),13.2,19.3),'bolt','bolt',39,.56,2,.92)
 finish(ex(rr(0,104,79,91,4),-19.1,-13.2),'slide','bolt',39,.66)
 lever=spin([(-42,6.2),(-40.7,7.2),(-28,7.2),(-26,6.2),(-25,5),(-19.35,5)],69,85,0,40,False,.68)
 finish(lever,'pull','blued',44)
 # forward shroud with through vents and crosswise grip recesses
 shroud=ex(path([(100.3,46),(249,49,14),(276,61,6),(276,96,4),(264,100,6),(176.3,100),(176.3,73.24),(100.3,73.24)]),-23,23)
 bevel(shroud,3.05,4,.94)
 for i in range(5):
  x=183.25+i*17.5
  cut(shroud,ex(rr(x,x+12,78,90,3.9,2.8,3 if HI else 4),-30,30))
 for i in range(11):
  x=114.25+i*11.48
  for side in [-1,1]:
   cut(shroud,ex(rr(x,x+5,53.5+i*.17,67.4+i*.17,1.71,3.33,3),side*20.65,side*27))
 # strip coplanar diagonals before cutting the fillet
 bm=bmesh.new();bm.from_mesh(shroud.data)
 bmesh.ops.dissolve_limit(bm,angle_limit=.001,verts=bm.verts[:],edges=bm.edges[:])
 bm.to_mesh(shroud.data);bm.free()
 finish(shroud,'shroud','tan',rad=.42,segs=2,limit=.88)
 # carry bridge, recessed central spine and machined sight channel
 handle=ex(path([(-143,100.26,7),(-112,141,12),(-90,147,28),(210,147,12),(225,141,10),(249,100.26,7),(194,100.26),(182,122,7),(-63,122,8),(-77,100.26)]),-16,16)
 bevel(handle,3.2,3,.94)
 for s in [-1,1]:
  cut(handle,ex(rr(-79,197,128,140,4.8,2.6,5),s*13,s*19))
 cut(handle,ex(rr(-59,191,142.8,152,2,0),-9,9))
 for i in range(5):
  z=112+i*5.1
  y=-143+(z-100.26)*31/40.74
  cut(handle,ex(rr(y-4,y+2.7,z,z+2.6,0,2),-10,10))
 finish(handle,'bridge','sand',rad=.46,segs=2,limit=.85)
 # cheek pad with ribbed rubber heel
 pad=ex(path([(-254.3,-17),(-268,-19,4),(-274,-12,5),(-274,90,5),(-269,98,4),(-254.3,98)]),-23,23)
 bevel(pad,3,3,.92)
 for k in range(12):
  z=-6+k*8
  cut(pad,ex(rr(-277,-271.6,z,z+3),-26,26))
 finish(pad,'heel','rubber',rad=0)
 # stamped magazine side beads formed in continuous curved wall
 wall=[(-33,10),(-31,12.9),(-27,12.9)]
 for i in range(4):
  x=-24+i*14
  wall.extend([(x,12.9),(x+1.6,10.8),(x+6.5,10.8),(x+8.1,12.9)])
 wall.extend([(30,12.9),(33,10)])
 wall=wall+[(x,-y) for x,y in reversed(wall)]
 rings=[]
 for t in [0,2,10,31, 50,67,85,101,117,134,147,155]:
  a=max(0,t-48)/385
  rings.append([(38-min(t,48)-385*sin(a)+u*sin(a),v,-145+385*(1-cos(a))+u*cos(a)) for u,v in wall])
 mag=ringmesh(rings,2)
 finish(mag,'magazine','mag',40,.67,2,.72)
 def floor(z,x,y):
  a=107/385
  return (38-48-385*sin(a)+x*sin(a)+z*cos(a),y,-145+385*(1-cos(a))+x*cos(a)-z*sin(a))
 plate=ringmesh([[floor(z,x,y) for x,y in rr(-35,35,-14.7,14.7,3)] for z in [-8,-.22]],2)
 finish(plate,'floor','blued',40,1.3,2,.65)
 trig=ex(path([(33,42.7),(33,35,5),(37,26,6),(45,23,1.2),(40,33,8),(43,42.7)]),-4,4)
 finish(trig,'trigger','blued',42,1,2,.62)
 # barrel stepped turning, hollow muzzle with open slots
 barrel=spin([(276.3,13),(278,15),(285,15),(286,14),(286.5,12.4),(290,12.4),(291,11.6),(291.5,10.2),(299,10.2),(300,9.4),(319,9.4),(320,11),(325,11),(325.3,10),(328,10)],77,0,n=32)
 finish(barrel,'barrel','blued')
 brake=spin([(328.25,12),(330,14),(335,14),(336,13),(339,13),(340,14),(370,14),(371,13),(373,13),(374,14),(376,14),(377.5,12.5),(377.5,8),(375,6.5),(337,6.5),(335,4)],77,0,n=32,loop=True)
 for a in range(4):
  cutter=ex(rr(344,367,-3,3,2.5,0,3),4,18)
  for v in cutter.data.vertices:
   x,y,z=v.co; angle=a*pi/2+pi/4;v.co=(x*cos(angle)-z*sin(angle),y,77+x*sin(angle)+z*cos(angle))
  cut(brake,cutter)
 finish(brake,'crown','blued',rad=0)
 # rear sight drum, wings, sighting aperture
 rear=ex([(y,x) for x,y in path([(-19,147.25),(-19,154,2),(-10,160,4),(-10,163,2),(-6,171,4),(6,171,4),(10,163,2),(10,160,3),(19,154,2),(19,147.25)])],-94,-72,1)
 cut(rear,spin([(-100,5.8),(-69,5.8)],162,0,n=36))
 finish(rear,'aperture','blued',rad=.84,segs=3,limit=.84)
 for s in [-1,1]:
  wheel=spin([(s*x,r) for x,r in [(19.24,3.53),(20,4.5),(20.8,7),(22,7.6),(28,7.6),(28.7,7),(29.2,5.2)]],-83,153,0,48,False,.72)
  finish(wheel,'drum'+str(s),'blued')
 front=ex([(y,x) for x,y in path([(-17,147.2),(-17,151),(-14,168,1.65),(-10,168,1.45),(-10,154,2),(10,154,2),(10,168,1.45),(14,168,1.65),(17,151),(17,147.2)])],192,207,1)
 finish(front,'fork','blued',rad=.68,segs=2,limit=.93)
 finish(spin([(154.2,3.2),(155.6,3.2),(156,1.7),(162,1.5)],0,200,axis=2,n=16),'post','paint')
 # fire selector 
 selector=ex(path([(-14,52),(-14,59,4),(-8,63,5),(7,59,3),(8,54,2),(-7,50,4)]),-26,-22.2)
 finish(selector,'selector','blued',rad=1.05)
 paddle=ex(path([(-105,6.74),(-105,-1,2),(-99,-7,2),(-95,-6,1.6),(-97,6.74)]),-9,9)
 finish(paddle,'catch','blued',rad=.6)
 print('total',sum(len(o.data.polygons) for o,*_ in parts))
 return parts
