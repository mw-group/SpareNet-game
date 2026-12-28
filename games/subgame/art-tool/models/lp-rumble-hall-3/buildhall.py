"""Parametric surfaces for the garden alley. Distances in metres, Z is up."""
import os,math,random
import bpy
from mathutils import Vector,geometry
from math import pi,cos,sin,sqrt,atan2,exp
from layout import rect
V=Vector
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
verts=[];index={};faces=[];uvs=[]
tau=pi*2
R=random.Random(291)
def vid(p):
 k=tuple(round(float(x),6) for x in p)
 if k not in index:
  index[k]=len(verts);verts.append(k)
 return index[k]
def tex(key,u,v):
 x,y,w,h=rect[key]
 return ((x+8.5+(w-17)*min(1,max(0,u)))/2048,1-(y+8.5+(h-17)*min(1,max(0,v)))/2048)
def face(pts,key,st=None,normal=None):
 if st is None:st=[(0,0),(1,0),(1,1),(0,1)]
 pts=list(map(V,pts))
 if callable(st):st=[st(*p) for p in pts]
 for j in range(1,len(pts)-1):
  ii=[0,j,j+1]
  n=(pts[j]-pts[0]).cross(pts[j+1]-pts[0])
  if n.length<1e-8:continue
  if normal is not None and n.dot(normal)<0:ii.reverse()
  ids=tuple(vid(pts[i]) for i in ii)
  if len(set(ids))<3:continue
  faces.append(ids)
  uvs.extend([tex(key,*st[i]) for i in ii])
def link(r,q,key,v0=1,v1=0,norm=None,flip=False):
 for i in range(len(r)):
  j=(i+1)%len(r)
  p=[r[i],r[j],q[j],q[i]]
  s=i/len(r);t=(i+1)/len(r)
  st=[(s,v0),(t,v0),(t,v1),(s,v1)]
  if flip:p=p[::-1];st=st[::-1]
  face(p,key,st,norm)
def disk(r,center,key,normal):
 n=len(r)
 st=[(.5+.49*cos(tau*i/n),.5+.49*sin(tau*i/n)) for i in range(n)]
 face(r,key,st,normal)
def ring(c,r,n,a=X,b=Y,phase=0):
 return [V(c)+r*(a*cos(tau*i/n+phase)+b*sin(tau*i/n+phase)) for i in range(n)]
def pipe(path,radii,n,key='glow',ax=Y,closed=False,cap=False):
 rings=[]
 if isinstance(radii,(int,float)):radii=[radii]*len(path)
 P=list(map(V,path))
 for i,c in enumerate(P):
  t=(P[(i+1)%len(P)] if closed or i+1<len(P) else c)-(P[i-1] if i or closed else c)
  t.normalize()
  b=t.cross(ax).normalized();a=b.cross(t)
  rings.append(ring(c,radii[i],n,a,b))
 count=len(P) if closed else len(P)-1
 for i in range(count):
  link(rings[i],rings[(i+1)%len(P)],key,i/count,(i+1)/count)
 if cap and not closed:
  disk(rings[0],P[0],key,P[0]-P[1]);disk(rings[-1],P[-1],key,P[-1]-P[-2])
 return rings
def arcpts(cx,cy,w,h,r,n=2):
 return [(cx+sx*(w-r)+r*cos(a),cy+sy*(h-r)+r*sin(a)) for k,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for a in [(k+i/n)*pi*.5 for i in range(n+1)]]
def clip_loop(loop,axis,lo,hi):
 for s,val in [(1,lo),(-1,hi)]:
  temp=[]
  for i,b in enumerate(loop):
   a=loop[i-1]
   ia=(a[axis]-val)*s>=-1e-7;ib=(b[axis]-val)*s>=-1e-7
   if ia!=ib:
    t=(val-a[axis])/(b[axis]-a[axis])
    temp.append(tuple(x*(1-t)+y*t for x,y in zip(a,b)))
   if ib:temp.append(b)
  loop=temp
 return loop
def floor_panel(x0,x1,y0,y1,cut,key,uv):
 # constrain the cutouts to the actual footprint, including half-posts at UV breaks
 area=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
 loops=[area]
 for c in cut:
  part=clip_loop(clip_loop(c,0,x0,x1),1,y0,y1)
  if len(part)>=3:loops.append(part)
 P=[];E=[]
 for L in loops:
  E.extend([(len(P)+i,len(P)+(i+1)%len(L)) for i in range(len(L))])
  P.extend(list(map(V,L)))
 q,e,tri,*_=geometry.delaunay_2d_cdt(P,E,[],0,1e-5)
 for f in tri:
  c=sum((q[i] for i in f),V((0,0)))/3
  def inside(loop):
   crossings=0
   for i,b in enumerate(loop):
    a=loop[i-1]
    if (a[1]>c.y)!=(b[1]>c.y):
     if c.x<(b[0]-a[0])*(c.y-a[1])/(b[1]-a[1])+a[0]:crossings+=1
   return crossings%2==1
  if not any(inside(b) for b in loops[1:]):face([(q[i].x,q[i].y,0) for i in f],key,uv,Z)
def edge(a,b,z=-.10):
 face([(*a,0),(*b,0),(*b,z),(*a,z)],'earth',[(0,.85),(1,.85),(1,1),(0,1)])
def deck():
 floor_panel(-4.596,4.596,.065,8.995,[arcpts(1.35,1.6,.178,.695,.123,4)],'deck',lambda x,y,z:((4.6-x)/9.2,(y-.055)/8.94))
 for s in [-1,1]:
  holes=[]
  for i in range(8):
   holes.append([tuple(p[:2]) for p in ring((s*2.9,-.4-3*i,0),.113,8)])
   if i<7:holes.append(arcpts(2.62*s,-1.9-i*3,.215,1.21,.039,1))
  holes.append([(s*x,y) for x,y in [(.76,-17.43),(.923,-17.43),(.956,-17.465),(.956,-17.56),(.9,-17.6),(.9,-20.535),(.885,-20.55),(.76,-20.55)]])
  for i in range(-1,8):
   y1=-.4-3*i
   floor_panel(*sorted([s*.864,s*4.596]),max(-23.495,y1-3),min(-.005,y1),holes,'walk',lambda x,y,z:((abs(x)-.864)/3.732,(y-y1+3)/3))
  edge((s*4.596,-23.495),(s*4.596,-.005))
  edge((s*4.596,.065),(s*4.596,8.995))
  edge((s*.864,-23.495),(s*4.596,-23.495))
  for a,b in [(-23.495,-20.55),(-17.43,-.005)]:edge((s*.864,a),(s*.864,b))

 edge((-4.596,8.995),(4.596,8.995))
 edge((-4.596,.065),(4.596,.065))
 # foul strip: the dark raised threshold is separate from the wood
 for x1,x2,z in [(-4.6,-.864,0),(-.864,.864,-.095),(.864,4.6,0)]:
  y=.005 if z<0 else -.005
  face([(x1,y,z),(x2,y,z),(x2,.005,.005),(x1,.005,.005)],'earth',normal=-Y)
 for a,b in [((.005,.005),(.055,.005)),((.055,.005),(.055,-.095))]:
  face([(-4.6,*a),(4.6,*a),(4.6,*b),(-4.6,*b)],'earth',[(0,.8),(1,.8),(1,.96),(0,.96)])
 for s in (-1,1):
  x=4.6*s
  face([(x,.005,-.095),(x,.005,.005),(x,.055,.005),(x,.055,-.095)],'earth',normal=X*s)
  for i in range(6):
   lo=-2.99-i*3;hi=-.01-i*3
   # full width of the bumper except for the part that would enter the throat
   if i==5:lo=-17.43
   profile=[(.765,-.043),(.777,-.055),(.843,-.055),(.855,-.043),(.855,.043),(.843,.055),(.777,.055),(.765,.043)]
   stations=[]
   for y,d in [(lo,.011),(lo+.012,0),(hi-.012,0),(hi,.011)]:
    if i==5 and y==lo:
     stations.append([(s*x,y+min(0,x-.79),z) for x,z in profile])
    else:stations.append([(s*(x+(-d if x>.81 else d)),y,z+(-d if z>0 else d)) for x,z in profile])
   for k,(r,q) in enumerate(zip(stations,stations[1:])):
    for j in range(8):
     a=j-1
     st=[(.02,.1),(.94,.1),(.94,.27),(.02,.27)]
     if j==6:st=[(.02,.14),(.98,.14),(.98,.21),(.02,.21)]
     n=X*s*(profile[a][0]+profile[j][0]-1.62)+Z*(profile[a][1]+profile[j][1])
     face([r[a],q[a],q[j],r[j]],'glow' if j in [5,7] or k!=1 else 'cream',[(v,u) for u,v in st],n)
   for j in (0,-1):
    if j==0 and i==5:continue
    disk(stations[j],None,'glow',(-1 if j==0 else 1)*Y)
def frame():
 for k in range(8):
  y=-.4-3*k
  for s in [-1,1]:
   last=None
   for z,r in [(0,.113),(.101,.113),(.16,.086),(.222,.066),(.672,.064),(.725,.084),(.777,.084),(.832,.059),(2.04,.06),(2.12,.088),(2.197,.088),(2.23,.06)]:
    row=ring((s*2.9,y,z),r,8)
    if last:link(last,row,'plinth',1-prev/2.2,1-z/2.2)
    last=row;prev=z
   # pierced gold ring and two flowing bracket arms
   path=[(s*(2.56+.203*cos(tau*i/16)),y,2.51+.203*sin(tau*i/16)) for i in range(16)]
   pipe(path,.024,4,'glow',Y,True)
   for curve in [[(2.827,2.198),(2.662,2.175),(2.559,2.189),(2.492,2.237),(2.475,2.311)],[(2.85,2.50),(2.775,2.51)],[(2.611,2.719),(2.589,2.793),(2.525,2.86),(2.411,2.936),(2.318,3.024),(2.266,3.163),(2.244,3.353)]]:
    pipe([(s*x,y,z) for x,z in curve],[.029 if i in (0,len(curve)-1) else .021 for i in range(len(curve))],4,'glow',Y)
  rows=[]
  for j in range(21):
   a=pi*j/20
   r=.06 if j not in [4,10,16] else .078
   c=V((2.9*cos(a),y,2.23+1.845621*sin(a)))
   out=V((1.845621*cos(a),0,2.9*sin(a))).normalized()
   row=ring(c,r,8,out,Y)
   if rows:link(rows[-1],row,'arc',(j-1)/20,j/20)
   rows.append(row)
  if k==7:continue
  for s in [-1,1]:
   for x,z,r in [(2.9,.75,.031),(2.9,2.2,.032),(1.7,3.708,.026)]:
    d=.077 if x>2 else .052
    pipe([(s*x,y-d,z),(s*x,y-3+d,z)],r,5,'cream',Z)
def ballrack():
 # Wrap one continuous cabinet skin around the radiused corners.
 def crest(y):return .094*exp(-((y-1.036)/.161)**2)
 last=None
 for w,h,r,z,amp in [(.178,.695,.123,0,0),(.184,.712,.132,.042,0),(.21,.75,.16,.068,0),(.21,.75,.16,.092,0),(.196,.744,.151,.126,0),(.199,.74,.149,.389,.36),(.196,.735,.15,.477,.77),(.206,.74,.15,.494,.88),(.203,.736,.148,.518,1),(.193,.721,.139,.555,1),(.17,.695,.13,.584,1),(.15,.66,.114,.601,1)]:
  xy=arcpts(1.35,1.6,w,h,r,4)
  row=[(x,y,z+amp*crest(y)) for x,y in xy]
  def ringUV(p,i,end):
   x,y,z=p
   if end:
    if i>10:z-=.091*max(0,min(1,(z-.16)/.345))
    return (x-1.35)/.353+.5,1-z/.72
   return (y-1.6)/1.36+.5,1-z/.72
  if last:
   for i in range(len(row)):
    j=(i+1)%len(row)
    p=[last[i],last[j],row[j],row[i]]
    end=i in (2,3,4,5,6,12,13,14,15,16)
    face(p,'nose' if end else 'cab',[ringUV(pt,i,end) for pt in p])
  last=row
 # concentric swept lips extending into the inlaid ball trough
 uv=lambda x,y,z:((y-.85)/1.50,(x-1.35)/.42+.5)
 for w,h,r,yc,z in [(.129,.644,.093,1.61,.618),(.104,.523,.079,1.707,.618),(.081,.503,.062,1.707,.60)]:
  row=[(x,y,z+crest(y)*min(1,max(0,(1.33-y)/.19))) for x,y in arcpts(1.35,yc,w,h,r,4)]
  for i in range(len(row)):
   face([last[i-1],last[i],row[i],row[i-1]],'top',uv,Z)
  last=row
 face(last,'top',uv,Z)
 for k in range(3):
  center=V((1.35,2.1-.35*k,.7085))
  last=None
  for i in range(14):
   v=([0,.101]+[.101+.798*j/11 for j in range(1,11)]+[.899,1])[i]
   p=(.5-v)*pi
   angles=[(j/20-.5)*tau for j in range(20)]
   row=[center+.1085*V((cos(p)*sin(t),cos(p)*cos(t),sin(p))) for t in angles]
   if last:link(last,row,'ball'+str(k),prev,v,flip=True)
   last=row;prev=v
def setter():
 # A single folded shell, including the two front jambs and coved return to the walls
 for s in [-1,1]:
  path=[(.78,-20.4),(.78,-17.6),(.78,-17.57),(.76,-17.538),(.76,-17.464),(.79,-17.43),(.923,-17.43),(.956,-17.465),(.956,-17.56),(.9,-17.60),(.9,-20.535),(.885,-20.55),(.78,-20.55)]
  rows=[]
  for z in [-.15,0,.070,.119,.85,.998,1.15]:
   row=[(x*s,y,z if i<2 or i>=9 or z>=0 else max(z,-.13)) for i,(x,y) in enumerate(path)]
   if rows:
    for i in range(len(path)-1):
     if i in range(1,9) and z>1:continue
     if i in (5,6,7,8,9,10,11) and z==0:continue
     p=[rows[-1][i],rows[-1][i+1],row[i+1],row[i]]
     if i in (0,1,2,4,5) and z<=.070:continue
     if i==0:face(p,'pit',lambda x,y,z:((y+20.4)/2.8,1-(z+.15)/1.30),-s*X)
     elif i==9:face(p,'flank',lambda x,y,z:((y+20.55)/2.95,1-z/1.15),s*X)
     elif i==11:face(p,'tail',lambda x,y,z:(abs(x)/1.8+.5,1-(z+.25)/1.4),-Y)
     else:face(p,'glow' if .06<z<.13 or z==.998 else 'cream',lambda x,y,z:((abs(x)-.76)/.21+.020+.067*(y+17.43),1-(z+.13)/1.19),V((s*(path[i+1][1]-path[i][1]),path[i][0]-path[i+1][0],0))*-1)
   rows.append(row)
  # Trim the cheek against the rail. Behind the jamb, just the inner 15 mm
  # of the bumper are still exposed in the pit.
  def cheek(a,b,lo,hi,mat='cream'):
   f=[(a[0]*s,a[1],lo),(b[0]*s,b[1],lo),(b[0]*s,b[1],hi),(a[0]*s,a[1],hi)]
   if mat=='pit':uv=lambda x,y,z:((y+20.4)/2.8,1-(z+.15)/1.30)
   else:uv=lambda x,y,z:((abs(x)-.76)/.21+.020+.067*(y+17.43),1-(z+.13)/1.19)
   face(f,mat,uv)
  cheek(path[0],(.78,-17.99),-.15,.070,'pit')
  cheek((.78,-17.99),path[1],-.15,-.055,'pit')
  cheek((.78,-17.99),path[1],.055,.070,'pit')
  for a,b in [(path[1],path[2]),(path[2],(.765,-17.5475))]:
   cheek(a,b,-.13,-.055);cheek(a,b,.055,.070)
  cheek((.765,-17.5475),path[3],-.13,.070)
  cheek(path[4],(.765,-17.455),-.13,.070)
  for a,b in [((.765,-17.455),path[5]),(path[5],(.855,-17.43))]:
   cheek(a,b,-.13,-.055);cheek(a,b,.055,.070)
  cheek((.855,-17.43),path[6],0,.070)
  prof=[(.78,-.055),(.765,-.043),(.765,.043),(.78,.055)]
  fa=[(s*x,-17.978 if x==.765 else -17.99,z) for x,z in prof]
  fb=[(s*x,-17.57+(.78-x)*1.5,z) for x,z in prof]
  for j in range(3):
   face([fa[j],fa[j+1],fb[j+1],fb[j]],'cream' if j==1 else 'glow')
  face(fa,'glow',normal=-Y)
  face([rows[-1][i] for i in (0,1,9,10,11,12)],'flank',lambda x,y,z:((y+20.55)/2.95,.23+.32*(abs(x)-.78)),Z)
 face([(-.78,-20.55,-.25),(.78,-20.55,-.25),(.78,-20.55,1.15),(-.78,-20.55,1.15)],'tail',lambda x,y,z:(x/1.64+.5,1-(z+.25)/1.4),-Y)
 # Return cushion. The central bumper has ten millimetre chamfers.
 face([(-.77,-20.36,.16),(.77,-20.36,.16),(.77,-20.36,.24),(-.77,-20.36,.24)],'pit',[(0,.41),(1,.41),(1,.57),(0,.57)],Y)
 for h in (-1,1):
  z=.2+h*.05
  face([(-.78,-20.4,z),(.78,-20.4,z),(.78,-20.37,z),(-.78,-20.37,z)],'pit',normal=h*Z)
  face([(-.78,-20.37,z),(.78,-20.37,z),(.77,-20.36,z-.01*h),(-.77,-20.36,z-.01*h)],'pit',normal=h*Z)
  face([(.78*h,-20.37,.15),(.77*h,-20.36,.16),(.77*h,-20.36,.24),(.78*h,-20.37,.25)],'pit',normal=Y)
 for a,b in [((-.4,-.25),(-.4,.15)),((-.4,.25),(-.4,1.15)),((-.4,1.15),(-.55,1.15))]:
  face([(-.78,a[0]-20,a[1]),(.78,a[0]-20,a[1]),(.78,b[0]-20,b[1]),(-.78,b[0]-20,b[1])],'pit',lambda x,y,z:(x/1.56+.5,.97-.89*(z+.25)/1.4+.37*(y+20.4)))
 face([(-.8,-20.60,-.281),(.8,-20.60,-.281),(.8,-19.3,-.281),(-.8,-19.3,-.281)],'pit',normal=Z)
 for a,b in [((-.8,-20.6),(.8,-20.6)),((.8,-20.6),(.8,-19.3)),((.8,-19.3),(-.8,-19.3)),((-.8,-19.3),(-.8,-20.6))]:
  face([(*a,-.331),(*b,-.331),(*b,-.281),(*a,-.281)],'pit')
 # pressed enamel fascia, bow-shaped top with a broad ivory bead
 outline=[(-1.012,.998),(1.012,.998),(1.045,1.021),(1.055,1.064),(1.055,1.401),(1.039,1.46)]
 outline+=[(i*.095,1.682-.19*(abs(i)*.095)**3) for i in range(10,-11,-1)]
 outline+=[(-1.039,1.46),(-1.055,1.401),(-1.055,1.064),(-1.045,1.021)]
 st=lambda x,y,z:(x/2.26+.5,(1.695-z)/.697)
 last=None
 for y,sx,sz in [(-17.39,1,1),(-17.41,1.018,1.033),(-17.44,1.022,1.04),(-17.597,1.022,1.04),(-17.61,1,1)]:
  row=[(x*sx,y,(z-.998)*sz+.998) for x,z in outline]
  if last is None:face(row,'sign',st,Y)
  else:
   for i in range(len(row)):
    if i==1 and y==-17.597:
     for x0,x1 in [(-1.034,-.956),(-.76,.76),(.956,1.034)]:
      face([(x0,-17.44,.998),(x1,-17.44,.998),(x1,-17.597,.998),(x0,-17.597,.998)],'cream',normal=-Z)
     continue
    face([last[i-1],last[i],row[i],row[i-1]],'glow' if y==-17.41 else 'cream',[(.215,.02),(.215,.94),(.46,.94),(.46,.02)])
  last=row
 face(last,'tail',lambda x,y,z:(x/2.2+.5,1-(z-.998)/.7),-Y)
def build():
 for f in [deck,frame,ballrack,setter,garden]:
  n=len(faces);f()
  print(f.__name__,len(faces)-n,len(faces),flush=True)
 import meshcheck;meshcheck.check(verts,faces,uvs)
 mesh=bpy.data.meshes.new('hard');mesh.from_pydata(verts,[],faces)
 mesh.update()
 for polygon in mesh.polygons:polygon.use_smooth=True
 assert len(mesh.loops)==len(uvs)
 uv=mesh.uv_layers.new(name='Garden')
 for l,st in zip(uv.data,uvs):l.uv=st
 ob=bpy.data.objects.new('hard',mesh)
 bpy.context.collection.objects.link(ob)
 mat=bpy.data.materials.new('solid');mat.use_nodes=True
 nt=mat.node_tree
 nt.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.75
 img=nt.nodes.new('ShaderNodeTexImage')
 img.image=bpy.data.images.load(os.path.abspath('tmp/garden.jpg'))
 nt.links.new(img.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
 mesh.materials.append(mat)
 bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/hall3.glb'),export_format='GLB',export_yup=True,export_normals=True,export_image_format='AUTO',export_texcoords=True,export_cameras=False,export_lights=False,export_apply=True,export_draco_mesh_compression_enable=False)
def planter(s,y):
 # The clay profile turns inward to meet the soil, with no buried lid.
 x=2.62*s
 last=None
 for w,h,z in [(.215,1.21,0),(.226,1.219,.046),(.212,1.205,.071),(.234,1.232,.282),(.258,1.252,.301),(.258,1.252,.355),(.24,1.234,.37),(.204,1.198,.37),(.204,1.198,.344)]:
  row=[(a,b,z) for a,b in arcpts(x,y,w,h,.039,1)]
  if last:
   for i in range(len(row)):
    p=[last[i-1],last[i],row[i],row[i-1]]
    if z==.37 and h<1.22:
     face(p,'end',[(.1,.02),(.9,.02),(.9,.08),(.1,.08)])
    elif z==.344:face(p,'earth')
    else:
     end=i in [2,6]
     face(p,'end' if end else 'clay',lambda a,b,c:((a-x)/.49+.5 if end else (b-y)/2.47+.5,1-c/.37))
  last=row
 face(row,'earth',lambda a,b,c:((b-y)/2.41+.5,(a-x)/.42+.5),Z)
def leaf(origin,angle,length,height,width,bend,kind='ivy',tilt=0,short=False):
 # Bent, folded and twisted blade with a single tapered tip.
 along=X*cos(angle)+Y*sin(angle)
 width_dir=Z.cross(along)
 def pos(t):return origin+along*(length*t**1.47)+Z*(height*t+bend*4*t*(1-t))
 last=None
 for t,w in ([(0,.138),(.49,1)] if short else [(0,.105),(.38,.94),(.716,.79)]):
  if kind=='ivy' and t>.6:w=.61
  mid=pos(t)
  norm=(pos(t+.01)-pos(max(0,t-.01))).normalized().cross(width_dir).normalized()
  side=width_dir*cos(tilt*(t+.32))+norm*sin(tilt*(t+.32))
  half=max(.0107,w*width)
  row=[mid-side*half,mid+norm*half*.249,mid+side*half]
  if last:
   for j in range(2):face([last[j],last[j+1],row[j+1],row[j]],kind,[(j*.5,1-prev),(.5+j*.5,1-prev),(.5+j*.5,1-t),(j*.5,1-t)])
  last=row;prev=t
 tip=pos(1)
 for j in range(2):face([last[j],last[j+1],tip],kind,[(j*.5,1-prev),(.5+j*.5,1-prev),(.5,0)])
def flower(c,n,r,hue,count=8):
 n=n.normalized()
 m=n.cross(X).normalized();b=n.cross(m)
 center=c+n*(r*.274)
 row=ring(c+n*r*.19,r*.275,count,m,b)
 key='petal'+str(hue)
 for i in range(count):
  a=(i+.5)*tau/count
  d=cos(a)*m+sin(a)*b
  e=n.cross(d)
  rad=r*R.uniform(.94,1.08)
  root=c+n*r*.19
  high=R.uniform(.26,.46)
  shoulder=root+d*(rad*.756)+n*(rad*.041)
  tip=c+d*rad+n*(rad*high)
  w=rad*2.27/count
  p=[row[i],shoulder-e*w,tip-e*w*.63,tip+e*w*.63,shoulder+e*w,row[(i+1)%count]]
  face(p,key,[(.27,1),(0,.34),(.23,.02),(.77,.02),(1,.34),(.73,1)],n)
  face([center,row[i],row[(i+1)%count]],'pollen',[(.5,.5),(.5+.5*cos(a-pi/count),.5+.5*sin(a-pi/count)),(.5+.5*cos(a+pi/count),.5+.5*sin(a+pi/count))],n)
def bed(s,y,k):
 planter(s,y)
 Rnd=R.uniform
 center=V((s*2.62,y,.344))
 # high striped leaves, looser and lower foliage at the rim
 for j in range(11):
  o=center+Y*(-1.065+j*.211+Rnd(-.035,.035))+X*Rnd(-.09,.09)
  a=Rnd(0,tau)
  height=Rnd(.66,1.268)
  if j in (0,10):height*=.78
  leaf(o,a,Rnd(.104,.423),height,Rnd(.103,.181),Rnd(.041,.171),R.choice(['spear','reed','spear','wave']),Rnd(-1,1))
 for sign in [-1,1]:
  for j in range(7):
   o=center+Y*(-1.016+j*.331+Rnd(-.114,.114))+X*Rnd(.01,.136)*sign
   a=(pi if sign<0 else 0)+Rnd(-1.04,1.04)
   leaf(o,a,Rnd(.205,.491),Rnd(.143,.432),Rnd(.135,.207),Rnd(.143,.223),R.choice(['spear','spear','ivy','wave']),Rnd(-.5,.5))
  for j in range(5):
   o=center+Y*(-1.006+j*.502+Rnd(-.12,.12))+X*.133*sign
   a=(pi if sign<0 else 0)+Rnd(-.92,.92)
   leaf(o,a,Rnd(.184,.304),Rnd(-.21,.118),Rnd(.114,.178),Rnd(.134,.242),'ivy',Rnd(-.34,.28))
 for side in [-1,1]:
  for j in range(2):
   o=center+Y*(1.047*side)+X*(.17*j-.12)
   leaf(o,side*pi*.5+Rnd(-.479,.479),Rnd(.217,.342),Rnd(-.104,.16),Rnd(.102,.162),Rnd(.149,.223),'ivy',Rnd(-.49,.51))
 for j in range(7):
  d=-s if j%3!=1 else s
  o=center+Y*(1.044-j*.355)+X*.147*d
  c=o+X*(Rnd(.118,.23)*d)+Y*Rnd(-.115,.16)+Z*Rnd(.477,.834)
  if j==0:c.y=y+1.194
  normal=V((d*Rnd(.41,.92),Rnd(.12,.86) if j<3 else Rnd(-.8,.87),Rnd(.36,1.32))).normalized()
  radius=Rnd(.123,.169)
  pipe([o,c+normal*radius*.186],.012,3,'spear',Y)
  flower(c,normal,radius,[0,1,2,0,1,0,2][(j+2*k+(s+1))%7])
def basket(s,y,k):
 c=V((s*1.7,y,2.71))
 previous=None
 for r,h in [(.057,0),(.153,.065),(.202,.181),(.194,.22)]:
  row=ring(c+Z*h,r,9)
  if previous:link(previous,row,'weave',1-last/.22,1-h/.22)
  else:disk(row,c,'glow',-Z)
  previous=row;last=h
 disk(row,c,'earth',Z)
 hub=c+Z*.673
 pipe([hub,c+Z*.977],.013,5,'glow',Y)
 for i in range(3):pipe([row[i*3+1],hub],.008,3,'glow',Y)
 for j in range(10):
  a=j*tau/10+k
  o=c+Z*.22+.099*V((cos(a),sin(a),0))
  leaf(o,a,R.uniform(.136,.226),R.uniform(-.294,-.129),R.uniform(.081,.132),R.uniform(.104,.161),'ivy' if j%3 else 'wave',R.uniform(-.51,.47),short=True)
 for j in range(5):
  a=tau*(j+.17*k)/5
  d=V((cos(a),sin(a),0))
  o=c+d*.181+Z*.254
  rad=R.uniform(.12,.144)
  pipe([c+d*.124+Z*.22,o+(d+Z)*(.19*.7071*rad)],.011,3,'spear',Y)
  flower(o,d*.78+Z*.78,rad,[2,0,1,0,2][j],7)
def garden():
 for k in range(7):
  for s in [-1,1]:
   bed(s,-1.9-k*3,k)
   basket(s,-1.9-k*3,k)
