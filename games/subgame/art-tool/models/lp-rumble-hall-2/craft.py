"""Hand-built ring and patch topology. Z is up. The approach looks down -Y."""
import bpy, math, os,random
from math import sin,cos,pi,tau
from mathutils import Vector,geometry
from paint import rect,uv,tables,rocks,grass,desert,poles
class Mesh:
 def __init__(self):
  self.p=[];self.index={};self.f=[];self.tex=[];self.count=0
 def vertex(self,p):
  k=tuple(round(float(t),6) for t in p)
  if k not in self.index:self.index[k]=len(self.p);self.p.append(k)
  return self.index[k]
 def put(self,k,points,coords,flip=False):
  loop=[];t=[]
  for p,c in zip(points,coords):
   idx=self.vertex(p)
   if idx in loop:continue
   loop.append(idx);t.append(uv(k,*c))
  if len(loop)<3:return
  if flip:loop.reverse();t.reverse()
  self.count+=len(loop)-2;self.f.append(loop);self.tex.extend(t)
 def finish(self,i):
  name=['hard','hard-light'][i]
  me=bpy.data.meshes.new(['hard','hard.001'][i]);me.from_pydata(self.p,[],self.f)
  assert not me.validate()
  me.update()
  layer=me.uv_layers.new()
  layer.data.foreach_set('uv',[f for pair in self.tex for f in pair])
  me.set_sharp_from_angle(angle=math.radians(51))
  for poly in me.polygons:poly.use_smooth=True
  ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
  m=bpy.data.materials.new(['solid','lit_shine'][i]);m.use_nodes=True
  m.use_backface_culling=False
  img=m.node_tree.nodes.new('ShaderNodeTexImage')
  img.image=bpy.data.images.load(os.path.abspath('tmp/coat%d.jpg'%i))
  img.image.name=['Paint and patina','Glass and neon'][i]
  bs=m.node_tree.nodes.get('Principled BSDF')
  m.node_tree.links.new(img.outputs[0],bs.inputs[0])
  bs.inputs['Roughness'].default_value=.75
  me.materials.append(m)
  return ob
meshes=[Mesh(),Mesh()]
def face(k,p,st=((0,0),(1,0),(1,1),(0,1)),rev=False):
 meshes[rect[k][0]].put(k,p,st,rev)
def strip(k,a,b,y0,y1,rev=False,omit=(),us=None):
 n=len(a)
 for i in range(n):
  if i in omit:continue
  j=(i+1)%n
  u,t=(i/n,(i+1)/n) if us==None else (us[i],us[i+1])
  face(k,[a[i],a[j],b[j],b[i]],[(u,y0),(t,y0),(t,y1),(u,y1)],rev)
def ring(x,y,z,r,n,angle=-pi/2,sy=1):
 return [(x+r*cos(angle+i*tau/n),y+r*sin(angle+i*tau/n)*sy,z) for i in range(n)]
def lathe(k,x,y,n,profile,angle=-pi/2,sy=1):
 prev=None
 for z,r,v in profile:
  a=ring(x,y,z,r,n,angle,sy)
  if prev:strip(k,prev,a,last,v)
  else:first=a
  prev=a;last=v
 return first,a
def patch(k,a,fn,rev=False):
 center=tuple(sum(x)/len(a) for x in zip(*a))
 for i,p in enumerate(a):
  tri=[p,a[(i+1)%len(a)],center]
  face(k,tri,[fn(*t) for t in tri],rev)
feet=[]
def base(loop):feet.append(loop)
def seatings():
 for x,y in tables:
  foot,top=lathe('table',x,y,18,[(0,.20,0),(.028,.20,.073),(.043,.177,.091),(.065,.095,.142),(.096,.067,.19),(.125,.054,.22),(.55,.049,.58),(.622,.071,.66),(.647,.095,.69),(.696,.158,.746),(.709,.315,.78),(.732,.355,.866),(.752,.36,.938),(.77,.339,1)])
  base(foot)
  patch('top',top,lambda a,b,z:(.5+(a-x)/.678,.5+(b-y)/.678))
  for yy in [y-.62,y+.62]:
   f,t=lathe('seat',x,yy,14,[(0,.156,0),(.023,.157,.089),(.042,.123,.121),(.059,.067,.151),(.084,.048,.185),(.294,.046,.30),(.324,.07,.355),(.34,.133,.39),(.365,.168,.426),(.388,.17,.487),(.402,.156,.521),(.422,.176,.566),(.473,.18,.667),(.507,.16,.738),(.523,.112,.842),(.53,0,1)])
   base(f)
# The return has a single continuous outside skin, rolled into a dark sunken track.
def oval(r,length,z):
 a=[]
 for i in range(2):
  for j in range(13):
   t=j*pi/12+pi*i
   a.append((1.35+r*cos(t),1.60+(1-2*i)*length+r*sin(t),z))
 return a
def machine():
 prev=None
 for z,r,l,v in [(0,.178,.528,0),(.035,.205,.54,.038),(.073,.21,.54,.089),(.095,.202,.54,.13),(.147,.21,.54,.211),(.355,.204,.537,.584),(.438,.185,.533,.749),(.46,.164,.53,.8),(.474,.194,.531,.826),(.491,.196,.532,.852),(.506,.186,.532,.864),(.55,.18,.53,.935),(.577,.163,.515,1)]:
  a=oval(r,l,z)
  if prev:
   # seam at center of the front and back arcs
   us=[.172*abs(j-6)/6 if i==0 else 1-.172*abs(j-6)/6 for i in range(2) for j in range(13)]
   strip('return',prev,a,last,v,us=us+us[:1])
  else:base(a)
  last=v;prev=a
 def uvwell(x,y,z):return (.5+(1.60-y)/1.38,.5+(x-1.35)/.34)
 for r,l,z in [(.137,.514,.594),(.104,.514,.595),(.081,.514,.582),(.067,.514,.5815)]:
  a=oval(r,l,z)
  for i in range(len(a)):
   j=(i+1)%len(a)
   p=[prev[i],prev[j],a[j],a[i]]
   face('well',p,[uvwell(*t) for t in p])
  prev=a
 patch('well',a,uvwell)
 for i in range(3):
  profile=[]
  for j in range(13):
   t=j*pi/12-pi/2+.054*sin(pi*j/3)
   profile.append((.691+.1085*sin(t),.1085*cos(t),t/pi+.5))
  lathe('ball'+str(i),1.35,2.1-.35*i,20,profile,-pi/2+[1.24,.11,-.67][i])
def skirt(a,b,r=0,rev=False):
 # colored edge return to the underside
 v0,v1=[(.039,.159),(.26,.38),(.47,.57)][r]
 face('wire',[a,b,(b[0],b[1],b[2]-.10),(a[0],a[1],a[2]-.10)],[(.1,v1),(.9,v1),(.9,v0),(.1,v0)],not rev)
def platform(k,x0,x1,y0,y1,z,more=()):
 # constrained triangulation removes all floor beneath contact rings
 loops=[[(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)]]
 for a in feet:
  if abs(a[0][2]-z)<1e-6 and min(x0,x1)<a[0][0]<max(x0,x1) and y0<a[0][1]<y1:loops.append(a)
 loops.extend(more)
 verts=[];ids=[]
 for p in loops:
  ids.append(list(range(len(verts),len(verts)+len(p))))
  verts.extend(Vector((q[0],q[1])) for q in p)
 pts,edges,polys,mapv,_,origin=geometry.delaunay_2d_cdt(verts,[],ids,0,1e-6)
 for f,inside in zip(polys,origin):
  center=sum((pts[i] for i in f),Vector((0,0)))/len(f)
  def within(id):
   x,y=center
   count=0
   for l,m in enumerate(id):
    a,b=verts[id[l-1]];c,d=verts[m]
    if (b>y)!=(d>y) and x<a+(c-a)*(y-b)/(d-b):count+=1
   return count%2
  if any(within(id) for id in ids[1:]):continue
  p=[sum(loops,[])[mapv[i][0]] for i in f]
  face(k,p,[((x-x0)/(x1-x0),(y-y0)/(y1-y0)) for x,y,_ in p])
 for i,p in enumerate(loops[0]):
  if i==0 and k=='dance' or i==1 and k in ('left','right'):continue
  if i==3 and k.startswith('sand'):
   skirt((x0,-22.9,z),(x0,-24,z),2,x1<x0);continue
  if k in ('left','right') and i==3:
   for ya,yb in [(0,-17.43),(-20.521606,y0)]:skirt((x0,ya,z),(x0,yb,z),1,x1<x0)
  else:skirt(p,loops[0][(i+1)%4],2 if k.startswith('sand') else 1,x1<x0)
def floor():
 platform('dance',-4.495,4.495,.065,9.055,0)
 for s in [-1,1]:
  platform('sandL' if s<0 else 'sandR',2.75*s,5.25*s,-24,0,-.02)
  platform('left' if s<0 else 'right',.86*s,2.66*s,-22.9,0,0,[[(s*x,y,0) for x,y in [(.86,-17.43),(.93,-17.43),(.945,-17.434019),(.955981,-17.445),(.96,-17.46),(.96,-17.54),(.955981,-17.555),(.945,-17.565981),(.93,-17.57),(.86,-17.57),(.86,-17.61),(.9,-17.61),(.9,-20.47),(.876,-20.509),(.86,-20.521606)]]])
  # sunk narrow coping between desert and walking tiles
  face('wire',[(2.66*s,-22.9,0),(2.75*s,-22.9,-.02),(2.75*s,0,-.02),(2.66*s,0,0)],[(0,.46),(1,.46),(1,.58),(0,.58)],s<0)
 # original foul line
 for (y,z),(Y,Z) in zip([(.005,-.095),(.005,.005),(.055,.005)],[(.005,.005),(.055,.005),(.065,0)]):
  face('wire',[(-4.5,y,z),(4.5,y,z),(4.5,Y,Z),(-4.5,Y,Z)],[(0,.02),(1,.02),(1,.16),(0,.16)])
def rails():
 # Same six sections. The last is cut flush at the pinsetter mouth.
 path=[(.765,-.043,.02),(.765,.043,.305),(.777,.055,.39),(.843,.055,.59),(.855,.043,.65),(.855,-.043,.89),(.843,-.055,.94),(.777,-.055,1)]
 for s in [-1,1]:
  for i in range(6):
   y=-3*i-.01;bottom=max(y-2.98,-17.43)
   prev=None
   sections=[(y,.012,0),(y-.012,0,.009),(bottom+.012,0,.991),(bottom,.012,1)] if i<5 else [(y,.012,0),(y-.012,0,.009),(bottom,0,.993)]
   for Y,r,u in sections:
    a=[(s*(x+(-r if x>.81 else r)),Y,z+(-r if z>0 else r)) for x,z,v in path]
    if prev:
     for j,p in enumerate(prev):
      l=(j+1)%8
      lo=path[j][2] if l else .98;hi=path[l][2] if l else 1
      face('rail',[p,prev[l],a[l],a[j]],[(old,lo),(old,hi),(u,hi),(u,lo)],s>0)
    elif not prev:
     patch('rail',a,lambda x,y,z:(.03+.23*(abs(x)-.765),.397+z*4),s<0)
    prev=a;old=u
   if i<5:patch('rail',a,lambda x,y,z:(.03+.23*(abs(x)-.765),.397+z*4),s>0)
def garden():
 for j,(x,y,r) in enumerate(rocks):
  rng=random.Random(73+j)
  n=11;mod=[rng.uniform(.83,1.11) for i in range(n)]
  prev=None
  for v,rad in [(0,.96),(.22,1),(.56,.83),(.8,.61),(.94,.32),(1,0)]:
   loop=[]
   for i in range(n):
    a=i*tau/n+j*.9;rr=rad*mod[i]*rng.uniform(.93,1.05)
    loop.append((x+r*1.04*(rr*cos(a)-.19*v),y+r*.84*(rr*sin(a)+.17*v),-.02+(r+.02)*(v+.085*sin(3*a+v)*sin(pi*v))))
   if prev:strip('stone',prev,loop,last,v)
   else:base(loop)
   prev=loop;last=v
 for j,(x,y,r) in enumerate(grass):
  rng=random.Random(j*100+37)
  root=ring(x,y,-.02,r*.155,8,j)
  base(root)
  for i in range(8):
   a=tau*(i+.5)/8+j
   h=r*rng.uniform(.67,1.11)
   def pt(rad,w,z):
    return (x+r*(rad*cos(a)-w*sin(a)),y+r*(rad*sin(a)+w*cos(a)),-.02+z*h)
   b=.11+.056*(i%4)
   c=pt(b*1.86+.035,0,.49)
   l=pt(b*1.86,-.084,.50)
   t=pt(b*1.86,.084,.50)
   tip=pt(b*3.12,0,1-.094*(i%4))
   face('grass',[root[i],root[(i+1)%8],t,c,l],[(0,0),(1,0),(1,.5),(.54,.45),(0,.5)])
   face('grass',[l,c,tip],[(0,.5),(.54,.45),(.5,1)])
   face('grass',[c,t,tip],[(.54,.45),(1,.5),(.5,1)])
 for j,(x,y,h) in enumerate(desert):
  n=12
  lo=(h-.12)*.45+.046;hi=(h-.12)*.55+.112
  # grow arms from eight-edge windows in the stem
  def stem(z,r):
   return ring(x+.024*sin(z*2+j)*z/h,y+.016*(z/h)**2,z,r,n,0)
  lev=[(-.02,.14),(.19,.155),(lo-.088,.163),(lo,.166),(lo+.088,.168),(hi-.085,.169),(hi,.168),(hi+.085,.165),(h-.31,.16),(h-.135,.142),(h-.057,.111),(h-.015,.060),(h,0)]
  stemloops=[stem(z,r) for z,r in lev]
  base(stemloops[0])
  for l in range(len(lev)-1):
   holes=[5,6] if l in (2,3) else ([11,0] if l in (5,6) else [])
   strip('trunk',stemloops[l],stemloops[l+1],(lev[l][0]+.02)/(h+.02),(lev[l+1][0]+.02)/(h+.02),omit=holes)
  for s,k,z0,idx in [(-1,6,lo,3),(1,0,hi,6)]:
   end=lo+.447 if s<0 else hi+.388
   # local +Y tangent on right, -Y on left. ring plane turns up through the sweep.
   prev=[stemloops[idx+dz][(k+dk)%12] for dk,dz in [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]]
   last=0
   for dx,dz,t,r,v in [(.209,0,.06,.084,.10),(.269,.022,.50,.083,.21),(.323,.078,1.13,.082,.33),(.336,.149,pi/2,.081,.47),(.34,end-z0-.089,pi/2,.078,.79),(.34,end-z0-.037,pi/2,.061,.91),(.34,end-z0-.01,pi/2,.033,.97),(.34,end-z0,pi/2,0,1)]:
    loop=[]
    for i in range(8):
     a=tau*i/8
     loop.append((x+s*(dx-r*sin(a)*sin(t)),y+s*r*cos(a),z0+dz+r*sin(a)*cos(t)))
    strip('arm',prev,loop,last,v);prev=loop;last=v
  # Flush-mounted jewel lights on the fluted skin
  for i in range(7):
   z=.25+i*(h-.02)/8.33
   index=[0,8,3,11,6,2,10][i]
   if abs(z-lo)<.135 and index in (5,6,7):index=8
   if abs(z-hi)<.135 and index in (11,0,1):index=2
   where=next(l for l in range(len(lev)-1) if lev[l][0]<=z<=lev[l+1][0])
   alpha=(z-lev[where][0])/(lev[where+1][0]-lev[where][0])
   def at(l):return Vector(stemloops[l][index])
   start=at(where).lerp(at(where+1),alpha)
   normal=Vector((cos(index*tau/12),sin(index*tau/12),0))
   tangent=Vector((-normal.y,normal.x,0))
   old=None
   for d,r,v in [(.007,.023,.85),(.028,.035,.56),(.048,.025,.29),(.057,0,.10)]:
    new=[start+normal*d+r*(tangent*cos(m*tau/6)+Vector((0,0,sin(m*tau/6)))) for m in range(6)]
    if old:strip('lamp'+str(i%3),old,new,last,v)
    old=new;last=v
  flower(x+.024*sin(h*2+j),y+.016,h,j)
def flower(x,y,h,j):
 # Folded, scalloped prickly-pear bloom
 prev=None
 for r,z,v in [(0,.0,.06),(.066,.018,.14),(.084,.043,.205),(.072,.055,.28),(.026,.027,.08),(.019,.045,.48),(0,.05,.55)]:
  a=[]
  for i in range(12):
   t=tau*i/12+j
   radius=r*(1-.27*(i%2))
   a.append((x+radius*cos(t),y+radius*sin(t),h+z+.33*r*(1-i%2)))
  if prev:strip('lamp1' if r>.02 else 'lamp0',prev,a,last,v)
  prev=a;last=v
def garlands():
 for y in poles:
  for s in (-1,1):
   f,t=lathe('post',s*2.95,y,12,[(-.02,.10,0),(.025,.10,.075),(.054,.083,.10),(.083,.061,.148),(.135,.054,.204),(2.776,.043,.796),(2.79,.064,.83),(2.875,.064,.88),(2.931,.064,.904),(2.952,.073,.946),(2.982,.055,.983),(3,0,1)])
   base(f)
 def cord(x,y,dx,dy,count,ht,sag,r):
  length=math.hypot(dx,dy)
  def pos(t,offset=0):return Vector((x+t*dx,y+t*dy,ht-4*t*(1-t)*sag+offset))
  norm=Vector((-dy,dx,0)).normalized()
  prev=None
  for i in range(count*2+1):
   t=i/(2*count)
   if i==0:t=.067/length
   if i==2*count:t=1-.067/length
   c=pos(t)
   up=Vector((dx,dy,4*sag*(2*t-1))).normalized().cross(norm)
   loop=[c+norm*(.012*cos(tau*l/4))+up*(.012*sin(tau*l/4)) for l in range(4)]
   if i==0 or i==count*2:
    for q in loop:
     along=0 if dx else 1
     center=x if dx else y
     d=.06402-.267949*abs(q[1-along]-(y if dx else x))
     direction=1 if dx else -1
     q[along]=center+(d if i==0 else length-d)*direction
   if prev:strip('wire',prev,loop,.62+.37*last,.62+.37*t)
   prev=loop;last=t
   if i%2:
    p=pos(t,-.096)
    key='lamp'+str(((i-1)//2)%3)
    a,contact=lathe(key,p.x,p.y,7,[(p.z-r,0,0),(p.z-.59*r,.85*r,.18),(p.z+.22*r,r,.48),(p.z+.83*r,.52*r,.81),(p.z+.95*r,.32*r,.87),(p.z+.072,.018,.944)])
    strip(key,contact,[loop[3]]*7,.944,1)
 for i,y in enumerate(poles):
  cord(-2.95,y,5.9,0,8,2.922,.36,.05)
  if i<5:
   for s in [-1,1]:cord(s*2.95,y,0,-3.6,6,2.84,.38,.055)
def gate():
 # mask unit, face panels and integral rolled upper visor
 # Crown and front share edges along each cast horizontal moulding
 def loop(w,r,z,depth,bow):
  result=[]
  for i in range(4):
   for j in range(5):
    a=(i+j*.25)*pi*.5
    x=[1,-1,-1,1][i]*(w-r)+r*cos(a)
    y=[1,1,-1,-1][i]*(depth-r)+r*sin(a)
    result.append((x,-17.51+y,z-bow*(x/w)**4))
   if i in [0,2]:
    for j in range(1,15):
     x=(w-r)*(1-j/7.5)*(1 if i==0 else -1)
     result.append((x,-17.51+depth*(1 if i==0 else -1),z-bow*(x/w)**4))
  return result
 prev=None
 for w,r,z,d,bow,v in [(1.014,.05,.9975,.085,0,.02),(1.04,.062,1.018,.092,0,.071),(1.042,.065,1.041,.092,0,.124),(1.026,.056,1.059,.09,0,.143),(1.052,.086,1.12,.092,.004,.228),(1.052,.09,1.375,.10,.016,.62),(1.032,.088,1.541,.096,.053,.901),(.984,.075,1.595,.082,.071,1),(1.038,.093,1.610,.108,.085,.067),(1.106,.105,1.630,.119,.095,.152),(1.13,.11,1.659,.120,.105,.452),(1.112,.095,1.679,.105,.094,.72),(1.065,.071,1.695,.079,.078,.93)]:
  a=loop(w,r,z,d,bow)
  if prev is None:bottom=a
  else:
   for i in range(len(a)):
    j=(i+1)%len(a)
    p=[prev[i],prev[j],a[j],a[i]]
    if z<1.06 or z>1.595:
     lo=last if last<v else 0
     if z<1.06:lo*=6.6;hi=v*6.6
     else:hi=v
     face('cap',p,[(i/48,lo),(j/48 if j else 1,lo),(j/48 if j else 1,hi),(i/48,hi)])
    elif i==23 or i==47:
     face('wall',p,[(.025,.2+last*.64),(.056,.2+last*.64),(.056,.2+v*.64),(.025,.2+v*.64)])
    elif i<23:
     def project(t):
      x=t[0]
      return (.5-x/2.11-.034*math.sin(x*math.pi/.98)*math.exp(-x*x*1.7),(t[2]-1.056)/.54+.081*(x/1.05)**4)
     face('sign',p,[(a1,max(0,min(1,a2))) for a1,a2 in map(project,p)])
    else:
     face('wall',p,[(.5+t[0]/2.11,.203+(t[2]-1.056)) for t in p])
  prev=a;last=v
 # top bridge strips. Match front and rear corners, avoiding fan distortion on the bow.
 def close_top(k,a,bt=False):
  for i in range(23):
   p=[a[i],a[i+1],a[46-i],a[47-i]]
   face(k,p,[(.5+x/2.4,.37+(.9*(y+17.51)) if bt else .77+1.5*(y+17.51)) for x,y,z in p],bt)
 close_top('cap',a)
 # remove the footprint of each support from the underside
 columns=[]
 for s in [-1,1]:
  def profile(z,scale):
   points=[]
   for i in range(4):
    for j in range(4):
     a=tau*(i+j/3)/4
     x=[1,-1,-1,1][i]*.070+.030*cos(a)
     y=[1,1,-1,-1][i]*.040+.030*sin(a)
     points.append((s*.86+scale*x,-17.5+scale*y,z))
   return points
  previous=None
  for z,r,v in [(0,1,.009),(.086,1,.085),(.117,.91,.132),(.188,.91,.20),(.233,1,.237),(.277,1,.30),(.31,.91,.328),(.346,1,.36),(.406,1,.416),(.554,1,.553),(.599,1,.597),(.632,.91,.644),(.669,1,.668),(.731,1,.727),(.754,.90,.752),(.914,.90,.905),(.946,1,.933),(.979,1,.975),(.9975,.88,1)]:
   a=profile(z,r)
   # Preserve the straight inner edge of the opening
   a=[(s*.76 if abs(X-.86*s)>.083 and s*X<.86 else X,Y,Z) for X,Y,Z in a]
   if z<.10:
    inner=range(4,8) if s>0 else range(0,4)
    for j in inner:
     a[j]=(s*.76,-17.43-.013*(j-4 if s>0 else 3-j),z)
   if previous and z==.086:
    strip('pillar',previous,a,last,v,omit=(3,))
    # continuous skirt below deck, wrapped around the end of the rail
    inner=([4,5,6,7,8,9,10,11] if s>0 else [3,2,1,0,15,14,13,12])
    upper=[previous[j] for j in inner]+[(s*.86,-17.57,0)]
    lower=[(X,Y,-.13) for X,Y,Z in upper]
    for j in range(len(lower)-1):
     face('pillar',[lower[j],lower[j+1],upper[j+1],upper[j]],[(j/16,.01),((j+1)/16,.01),((j+1)/16,.065),(j/16,.065)],s<0)
    seq=[(s*x,-17.43,Z) for x,Z in [(.855,-.043),(.855,.043),(.843,.055),(.777,.055),(.765,.043),(.765,-.043)]]
    p=[(s*.93,-17.43,0)]+seq+[(s*.76,-17.43,-.13),(s*.76,-17.43,.086),(s*.93,-17.43,.086)]
    p.extend([(s*.777,-17.43,-.055),(s*.843,-17.43,-.055),(s*.86,-17.43,-.13),(s*.86,-17.43,0)])
    for ids in [[13,1,2,0],[0,2,9],[2,3,9],[3,4,8,9],[4,5,8],[5,6,7,8],[7,6,10],[7,10,11,12],[11,1,13,12]]:
     tri=[p[m] for m in ids]
     face('pillar',tri,[(.19+.25*(.96-abs(X))/.20,.01+(Z+.13)*.39) for X,Y,Z in tri],s<0)
   elif previous:strip('pillar',previous,a,last,v)
   previous=a;last=v
  columns.append(a)
 vertices=[];ids=[]
 for row in [bottom]+columns:
  ids.append(list(range(len(vertices),len(vertices)+len(row))))
  vertices.extend([Vector((x,y)) for x,y,z in row])
 pts,e,fs,mapv,_,sources=geometry.delaunay_2d_cdt(vertices,[],ids,1,1e-6)
 for f,origin in zip(fs,sources):
  if len(origin)==1:
   face('rim',[(bottom+sum(columns,[]))[mapv[i][0]] for i in f],[(.5+pts[i].x/2.25,.50+(pts[i].y+17.51)) for i in f],True)
 # The padding and the inside walls have matching edge rows at the cushion
 rows=[(-.25,-20.4,0),(-.15,-20.4,.063),(0,-20.4,.155),(.15,-20.4,.254),(.15,-20.36,.265),(.25,-20.36,.33),(.25,-20.4,.34),(.915,-20.4,.832),(1.076,-20.4,.91),(1.121,-20.4,.96),(1.15,-20.4,1)]
 def iw(z):return .804 if z==1.15 else (.783 if z==1.121 else .78)
 for s in [-1,1]:
  # inner side patch with a notch through to the bumper
  # Split into stretches with corresponding corners
  for a,b in [(1,2),(2,3),(3,4),(4,5),(5,6),(6,7)]:
   z,y,v=rows[a];Z,Y,V=rows[b]
   A=(s*.78,y,z);B=(s*.78,Y,Z)
   def start(z):return (s*.78,-17.61,z)
   if a in [3,5]:
    # back lip: triangle across to previous wall edge
    continue
   startA=start(z);startB=start(Z)
   p=[startA,A,B,startB]
   if a==2:p.insert(3,(s*.78,-20.36,.15))
   if a==6:p.insert(1,(s*.78,-20.36,.25))
   for i in range(1,len(p)-1):
    tri=[p[0],p[i],p[i+1]]
    # The notch is only .04 deep. Fan from a vertex off the notched edge.
    if a==6:tri=[p[-1],p[i-1],p[i]]
    face('lining',tri,[((-Y-17.61)/2.79,.01+.685*(Z+.15)) for X,Y,Z in tri],s<0)
  for l in [7,8,9]:
   z,y,v=rows[l];Z,Y,V=rows[l+1]
   face('lining',[(s*iw(z),-17.61,z),(s*iw(z),y,z),(s*iw(Z),Y,Z),(s*iw(Z),-17.61,Z)],[(0,v),(1,v),(1,V),(0,V)],s<0)
  # exterior curves all the way around the back, with a mitred gold rail
  prev=None
  for x,z,v in [(.9,0,.01),(.9,.15,.145),(.9,.25,.212),(.9,.915,.756),(.9,1.076,.88),(.897,1.121,.953),(.876,1.15,1)]:
   a=[(s*x,-17.61,z),(s*x,-20.47,z),(s*(x-.024),-20.509,z),(s*(x-.057),-20.535,z),(s*iw(z),-20.55,z)]
   if prev:
    for j in range(4):
     face('wall',[prev[j],prev[j+1],a[j+1],a[j]],[(ys[j],last),(ys[j+1],last),(ys[j+1],v),(ys[j],v)],s>0)
   prev=a;last=v;ys=[0,.944,.961,.98,1]
  p=a+[(s*.804,-20.40,1.15),(s*.804,-17.61,1.15)]
  patch('rim',p,lambda x,y,z:((y+20.55)/2.94,.03+.28*(abs(x)-.804)/.072),s>0)
  p=[(s*x,-17.61,z) for x,z in [(.86,0),(.9,0),(.90,.15),(.90,.25),(.9,.915),(.90,1.076),(.897,1.121),(.876,1.15),(.804,1.15),(.783,1.121),(.78,1.076),(.78,.915),(.78,.25),(.78,.15),(.78,0)]]
  patch('pillar',p,lambda x,y,z:((abs(x)-.78)/.12,z/1.15),s>0)
  face('wall',[(s*.78,-17.61,-.15),(s*.86,-17.61,-.15),(s*.86,-17.61,0),(s*.78,-17.61,0)],[(0,.19),(.06,.19),(.06,.25),(0,.25)],s>0)
 prev=None
 for z,y,v in rows:
  a=[(iw(z),y,z),(-iw(z),y,z)]
  if prev:face('pit',prev+a[::-1],[(0,last),(1,last),(1,v),(0,v)])
  prev=a;last=v
 prev=None
 for z,v in [(-.25,0),(-.15,.037),(0,.01),(.15,.145),(.25,.212),(.915,.756),(1.076,.88),(1.121,.953),(1.15,1)]:
  a=[(-iw(z),-20.55 if z>=0 else -20.5,z),(iw(z),-20.55 if z>=0 else -20.5,z)]
  if prev:
   if z>0:
    face('wall',prev+a[::-1],[(0,last),(1,last),(1,v),(0,v)])
   else:
    face('wire',prev+a[::-1],[(0,.02),(1,.02),(1,.16),(0,.16)])
    for i in range(2) if z<0 else []:
     face('wire',[a[i],prev[i],(a[i][0],-20.40,prev[i][2]),(a[i][0],-20.40,z)],[(0,.02),(1,.02),(1,.16),(0,.16)],i==0)
  prev=a;last=v
 for s in (-1,1):
  p=[(s*.86,-20.521606,0),(s*.843,-20.535,0),(s*.78,-20.55,0),(s*.78,-20.5,-.15),(s*.86,-20.49,-.15)]
  patch('wire',p,lambda X,Y,Z:((abs(X)-.76)*8,.15+Z*.78),s<0)
 face('rim',[(-.804,-20.55,1.15),(.804,-20.55,1.15),(.804,-20.4,1.15),(-.804,-20.4,1.15)],[(0,.025),(1,.025),(1,.33),(0,.33)])
 face('lining',[(-.80,-20.6,-.281),(.80,-20.6,-.281),(.80,-19.3,-.281),(-.80,-19.3,-.281)],[(0,0),(1,0),(1,.41),(0,.41)])
 for i,a in enumerate([(-.8,-20.6),(.8,-20.6),(.8,-19.3),(-.8,-19.3)]):
  b=[(.8,-20.6),(.8,-19.3),(-.8,-19.3),(-.8,-20.6)][i]
  face('wire',[(*a,-.331),(*b,-.331),(*b,-.281),(*a,-.281)],[(0,.02),(1,.02),(1,.15),(0,.15)])

def build():
 for func in (machine,seatings,garden,garlands,rails,gate,floor):
  func();print(func.__name__,[m.count for m in meshes],sum(m.count for m in meshes))
 for i,m in enumerate(meshes):m.finish(i)
 bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/hall2.glb'),export_format='GLB',export_image_format='AUTO',export_yup=True,export_animations=False,export_cameras=False,export_lights=False,export_extras=False,export_apply=True,export_normals=True,export_texcoords=True)
