"""Geometry in metres, right-handed, +Z up. All shell boundaries use shared vertices.
Texture regions are addressed in local -1..1 coordinates, with +V north."""
import math,os,sys
from math import sin,cos,tau,pi,sqrt
import numpy as np
import bpy
from mathutils import Vector,geometry
from atlas import tiles,paw,paint
def texture():
 a=paint().astype('f')/255.
 rgba=np.ones((1024,1024,4),'f')
 rgba[:,:,:3]=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
 im=bpy.data.images.new("paint",1024,1024,alpha=False,float_buffer=True)
 im.pixels.foreach_set(rgba.ravel())
 im.update()
 im.file_format='JPEG'
 im.filepath_raw=os.path.abspath('tmp/Postal.jpg')
 im.save(quality=100)
 bpy.data.images.remove(im)
def materials():
 im=bpy.data.images.load(os.path.abspath('tmp/Postal.jpg'))
 for name in ('solid','lit_shine'):
  m=bpy.data.materials.new(name)
  m.use_nodes=True
  m.use_backface_culling=True
  tree=m.node_tree
  tex=tree.nodes.new('ShaderNodeTexImage')
  tex.image=im
  tex.location=(-600,0)
  bs=tree.nodes.get("Principled BSDF")
  tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
  bs.inputs["Roughness"].default_value=1.
def uv(id,u,v):
 x,y,w,h=tiles[id]
 return ((x+(.5+.5*min(1,max(-1,u)))*w)/1024,(y+(.5+.5*min(1,max(-1,v)))*h)/1024)
def plan(a,s,t=None,cx=0,cy=0):
 return [((x-cx)/s,(y-cy)/(t or s)) for x,y,z in a]
def quad(x=-1,y=-1,u=1,v=1):return [(x,y),(u,y),(u,v),(x,v)]
def rot(x,y,q):
 return [(x,y),(-y,x),(-x,-y),(y,-x)][q%4]
def ring(n,r,z,cx=0,cy=0,phase=0):
 return [(cx+r*cos(tau*j/n+phase),cy+r*sin(tau*j/n+phase),z) for j in range(n)]
def sq(r,z,us):
 return [(*rot(r*u,-r,i),z) for i in range(4) for u in us]
def patch(ps,name,coords=None,lit=False):
 # Indexed by position, retaining split UVs at a seam.
 vertices,faces,uvloops=meshes[int(lit)]
 key=[]
 for p in ps:
  c=tuple(round(float(v),7) for v in p)
  key.append(vertices.setdefault(c,len(vertices)))
 assert len(set(key))==len(key),ps
 faces.append(key)
 uvloops.extend(uv(name,*p) for p in (coords or quad()))
def wrap(a,b,name,v=-1,w=1,reps=1,lit=False):
 for i in range(len(a)):
  j=(i+1)%len(a)
  q=(i*reps)%len(a)*2/len(a)-1
  patch([a[i],a[j],b[j],b[i]],name,quad(q,v,q+2*reps/len(a),w),lit)
def topstrip(a,b,name,scale,t=None,cx=0,cy=0,lit=False):
 for i in range(len(a)):
  j=(i+1)%len(a)
  ps=[a[i],a[j],b[j],b[i]]
  patch(ps,name,plan(ps,scale,t,cx,cy),lit)
def disk(a,name,scale,t=None,cx=0,cy=0,lit=False,flip=False,center=None):
 if flip:a=a[::-1]
 if center is None:
  patch(a,name,plan(a,scale,t,cx,cy),lit)
 else:
  for i,p in enumerate(a):
   ps=[p,a[(i+1)%len(a)],(cx,cy,center)]
   patch(ps,name,plan(ps,scale,t,cx,cy),lit)
def bottom(a,name='wood',cx=0,cy=0):
 # cap the outside base, sharing a dark strip in the appropriate material
 b=a[::-1];w=max(abs(x-cx) for x,y,z in b);h=max(abs(y-cy) for x,y,z in b)
 patch(b,name,[((x-cx)/w,-.81+.18*(y-cy)/h) for x,y,z in b])
def build(names):
 if not ('fast' in sys.argv and os.path.isfile('tmp/Postal.jpg')):texture()
 for name in names:
  bpy.ops.wm.read_factory_settings(use_empty=True)
  materials()
  global meshes
  meshes=[({},[],[]),({},[],[])]
  globals()[name]()
  for j,(vs,fs,ls) in enumerate(meshes):
   if not fs:continue
   mesh=bpy.data.meshes.new('hard')
   mesh.from_pydata(list(vs),[],fs)
   mesh.update()
   assert not mesh.validate(verbose=True),name
   ob=bpy.data.objects.new(['hard','hard-light'][j],mesh)
   bpy.context.scene.collection.objects.link(ob)
   mesh.materials.append(bpy.data.materials[['solid','lit_shine'][j]])
   layer=mesh.uv_layers.new(name='UVMap')
   layer.uv.foreach_set("vector",np.array(ls,dtype='f').ravel())
   for p in mesh.polygons:p.use_smooth=True
   print(name,len(vs),sum(len(f)-2 for f in fs))
  bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'),export_format='GLB',export_texcoords=True,
    export_normals=True,export_yup=True,export_apply=True,export_image_format='AUTO',
    export_keep_originals=False,export_animations=False,export_extras=False)
  unlit('out/'+name+'.glb')
def unlit(path):
 # Canonicalize Blender's duplicate sampler references without touching geometry or encoded pixels.
 import json,struct
 blob=open(path,'rb').read()
 end=20+struct.unpack_from('<I',blob,12)[0]
 g=json.loads(blob[20:end])
 assert all(t==g['textures'][0] for t in g['textures'])
 g['textures']=g['textures'][:1]
 g['extensionsUsed']=['KHR_materials_unlit']
 for m in g['materials']:
  m['pbrMetallicRoughness']['baseColorTexture']['index']=0
  m['extensions']={'KHR_materials_unlit':{}}
 data=json.dumps(g,separators=(',',':')).encode()
 data+=b' '*(-len(data)%4)
 with open(path,'wb') as f:
  f.write(blob[:8]+struct.pack('<II',len(blob)-end+20+len(data),len(data))+b'JSON'+data+blob[end:])
def crate():
 # The stations across a face define a proud central brace bed and two rounded stiles.
 U=[-1,-.949,-.893,-.79,-.74,-.68,0,.68,.74,.79,.893,.949]
 def level(h,z,off=0,guard=0,tilt=0):
  row=[]
  for i in range(4):
   for u in U:
    a=abs(u);e=max(0,min(1,(a-.68)/.06))
    protrude=off*e+guard*max(0,min(1,(a-.74)/.05))
    extent=h+off+guard
    x=u*extent
    y=h+protrude-.0025*a*a*(1-e)-(.0136 if a==1 else .0028 if a==.949 else 0)
    if a==1:x=u*y
    row.append((*rot(x,-y,i),z+tilt*e))
  return row
 rows=[(.318,.012),(.338,.021),(.346,.037),(.347,.077),(.342,.093),(.328,.103),
       (.311,.114,.016),(.309,.128,.022),(.311,.29,.023),(.31,.420,.021),(.317,.433,.012),
       (.333,.441,0,.008),(.343,.454,0,.009),(.343,.516,0,.009),(.34,.53,0,.008),(.33,.542,0,.006,.007),(.316,.546,0,.007,.008)]
 last=None
 for j,args in enumerate(rows):
  r=level(*args)
  if last is None:bottom(r)
  else:
   for i in range(len(r)):
    k=(i+1)%len(r)
    u=U[i%len(U)];v=U[k%len(U)] if k%len(U) else 1.
    ps=[last[i],last[k],r[k],r[i]]
    if j>=16:
     patch(ps,'lid',plan(ps,.336))
    else:
     s=1 if (i//len(U))%2==0 else -1
     patch(ps,'oakside',[(s*a,(p[2]-.278)/.27) for p,a in zip(ps,[u,v,v,u])])
  last=r
 r=level(.256,.548,0,0,.004)
 topstrip(last,r,'lid',.336)
 disk(r,'lid',.336,center=.55)
def pad():
 prev=None
 for r,z in [(.39,-.016),(.408,-.002),(.397,.028),(.348,.038),(.316,.026),(.301,.009),(.28,.005)]:
  a=ring(24,r,z)
  if not prev:bottom(a,'navy')
  elif z<.02 and r>.4:wrap(prev,a,'navy',-1 if z<0 else -.29,-.29 if z<0 else 1)
  else:topstrip(prev,a,'pad',.408)
  prev=a
 disk(a,'pad',.408,center=.012)
def button(on=False):
 n=24;h=.048 if on else .128
 tile='mint' if on else 'rose'
 metal='green' if on else 'pink'
 prev=None
 for rad,z,v in [(.295,0,-1),(.304,.011,-.73),(.296,.019 if on else .03,-.45),
                (.293,.029 if on else .075,.15),(.282,.041 if on else .113,.82),(.259,h,1)]:
  a=ring(n,rad,z)
  if not prev:bottom(a,metal)
  else:wrap(prev,a,metal,w,v)
  prev=a;w=v
 # Triangulate the pressure plate with five actual apertures for the enamel inlay.
 pts=list(a)
 boundaries=[list(range(n))]
 for path in paw():
  b=[(.274*x,.274*y,h-.010) for x,y in path]
  boundaries.append(list(range(len(pts),len(pts)+len(b))))
  pts.extend(b)
  cx,cy,_=np.mean(b,0)
  c=[(cx+(x-cx)*.836,cy+(y-cy)*.836,z+.022) for x,y,z in b]
  topstrip(b,c,tile,.274,lit=True)
  disk(c,tile,.274,lit=True)
 v,e,fs,orig,_,mapf=geometry.delaunay_2d_cdt([Vector(p[:2]) for p in pts],[],boundaries,1,1e-6,True)
 for tri,ma in zip(fs,mapf):
  if len(ma)!=1 or ma[0]!=0:continue
  ps=[pts[orig[i][0]] for i in tri]
  patch(ps,tile,plan(ps,.274))
def buttonOn():button(True)
places=[rot(x,-.264,i) for i in range(4) for x in [-.264,-.088,.088]]
def gateOpen():
 for cx,cy in places:
  a=ring(8,.041,-.008,cx,cy)
  b=ring(8,.044,.008,cx,cy)
  c=ring(8,.033,.022,cx,cy)
  bottom(a,'green',cx,cy)
  wrap(a,b,'green',-.33,.46)
  topstrip(b,c,'socket',.044,None,cx,cy)
  disk(c,'socket',.044,None,cx,cy,center=.017)
def posts():
 for i in range(4):
  cx,cy=rot(.408,.408,i)
  prev=None
  for r,z,v in [(.058,-.004,-1),(.063,.033,-.863),(.057,.052,-.754),(.038,.073,-.657),
      (.031,.532,.316),(.047,.576,.455),(.042,.596,.516),(.0630277,.625,.65),(.059,.651,.785),(.036,.675,.929)]:
   a=ring(8,r,z,cx,cy)
   if z<.6:a=[(x,cy+(y-cy)*.952,h) for x,y,h in a]
   if z>=.6:
    a=[(x,cy+(y-cy)*.98481-.0019298,h) for x,y,h in a]
   if prev:wrap(prev,a,'lamp',w,v)
   else:bottom(a,'lamp',cx,cy)
   prev=a;w=v
  for j in range(8):
   patch([a[j],a[(j+1)%8],(cx,cy,.68)],'lamp',[(j/4-1,w),(j/4-.75,w),(j/4-.875,1)])
def bridge():
 # The lashed bridge is one continuous surface, including the two raised rope courses.
 X=[-1,-.952,-.808,-.752,-.697,-.637,.637,.697,.752,.808,.952,1.]
 Y=[-1,-.951,-.65,-.6,-.55,-.244,-.2,-.16,.158,.2,.24,.55,.6,.65,.953,1]
 rows=[]
 for i,y in enumerate(Y):
  join=i%3==0
  k=min(4,i//3)
  row=[]
  for j,x in enumerate(X):
   a=abs(x)
   l=.4380327+.0036*cos(k*3+.24) if not join else .421
   sy=.4630702*y if abs(y)==1 else .46*y+.0031*sin(x*3+y*11)
   z=.046+.002*cos(x*4)+.001*sin(y*8)-.004*(x*x)
   if join:z-=.014
   if a==1:z-=.009
   if .65<a<.80:z=.0710514+.0018*cos(9*y+.16)
   row.append((x*l,sy,z))
  rows.append(row)
 for i in range(len(Y)-1):
  for j in range(len(X)-1):
   patch([rows[i][j],rows[i][j+1],rows[i+1][j+1],rows[i+1][j]],'deck',quad(X[j],Y[i],X[j+1],Y[i+1]))
 edges=[rows[0],[r[-1] for r in rows],rows[-1][::-1],[r[0] for r in rows[::-1]]]
 base=[]
 for e,vals in zip(edges,[X,Y,X,Y]):
  co=lambda p:(p[0]*.975,p[1]*.978,-.022)
  a=co(e[0]);u=-1
  for i in range(1,len(e)):
   na=co(e[i])
   ps=[e[i],e[i-1],a]
   pts=[(vals[i],1),(vals[i-1],1),(u,-1)]
   if i==len(e)-1 or (len(e)==len(Y) and i%3==0) or len(e)==len(X):
    base.append(a)
    ps.append(na);pts.append((vals[i],-1))
    a=na;u=vals[i]
   # The two ends of the lashings have visible cut faces.
   if len(e)==len(X):
    patch(ps,'rope',[(u,(p[2]-.025)/.048) for (u,v),p in zip(pts,ps)])
   else:patch(ps,'wood',pts)
 bottom(base)
def ice():
 # The upper lens meets the chamfer along a faceted line.
 prev=None
 for j,(r,z,v) in enumerate([(.456,-.106,-1),(.479,-.088,-.72),(.484,-.025,.32),(.474,-.006,.78),(.452,.002,1),(.428,-.014,1),(.395,.003,1)]):
  a=[]
  for q in range(4):
   for k,u in enumerate([-1,-.888,.11,.878]):
    if u==-1:
     cut=[.019,.029,.023,.014][q]*(1.17 if j==0 else 1)
     x,y=-r+cut,-r+cut
    else:x,y=u*r,-r
    a.append((*rot(x,y,q),z+(0 if j==0 or j>=4 else .004*sin(5*q+k+1))))
  if not prev:bottom(a,'frost')
  elif j<4:wrap(prev,a,'frost',w,v,4)
  else:topstrip(prev,a,'ice',.465,lit=(j==6))
  prev=a;w=v
 disk(a,'ice',.465,lit=True,center=.0073569)
def water():
 # Moulded coping. Recess the grout at the twelve keystones.
 params=[-1,-.91,-.626,-.37,-.317,-.269,0,.269,.317,.37,.626,.91]
 prev=None
 for j,(r,z,v) in enumerate([(.45,-.128,-1),(.471,-.109,-.79),(.473,-.051,-.31),(.482,.008,.68),(.464,.031,1),(.398,.029,1),(.382,.009,.51),(.39,-.044,-.32)]):
  a=[]
  for i in range(4):
   for k,u in enumerate(params):
    joint=k in (0,4,8)
    dz=0 if j<3 else (-.012 if joint else .001*cos(5*i+k))
    l=r
    if joint and j in (3,4):l-=.008
    if joint and j in (5,6):l+=.007
    if u==-1:
     x=y=-(l-.009 if j<5 else l-.003)
    else:
     x=u*min(.482,r if abs(u)>.88 else .482)
     y=-l
    a.append((*rot(x,y,i),z+dz))
  if not prev:bottom(a,'sill')
  elif j<=3:wrap(prev,a,'stone',w,v,4)
  elif j<=6:topstrip(prev,a,'pond',.482)
  else:wrap(prev,a,'sill',.15,-.78,4)
  prev=a;w=v
 pts=list(a)
 bounds=[list(range(len(a)))]
 for i,(cx,cy,rad,angle) in enumerate([(.215,-.191,.083,-.776),(.064,-.269,.079,1.25)]):
  leaf=[]
  for k,t in enumerate([0,.26,.77,1.28,1.79,2.31,2.83,3.35,3.87,4.4,4.91,5.43,6.01]):
   r=rad*(1 if k else .42)
   leaf.append((cx+r*cos(t+angle),cy+r*sin(t+angle),-.015+.0023*sin(2*t)))
  bounds.append(list(range(len(pts),len(pts)+len(leaf))))
  pts.extend(leaf)
  b=[(cx+.96*(x-cx),cy+.96*(y-cy),z+.011) for x,y,z in leaf]
  topstrip(leaf,b,'leaf',rad,None,cx,cy)
  if i:
   disk(b,'leaf',rad,None,cx,cy,center=-.008)
  else:
   inner=[(cx+.021*cos(tau*k/13+angle),cy+.021*sin(tau*k/13+angle),-.006) for k in range(13)]
   topstrip(b,inner,'leaf',rad,None,cx,cy)
   pet=[]
   for k in range(13):
    u=tau*k/13+angle
    s=.05 if k%2 else .039
    pet.append((cx+s*cos(u),cy+s*sin(u),.023 if k%2 else .014))
   topstrip(inner,pet,'rosebud',.050,None,cx,cy)
   crown=[(cx+(.023 if k%2 else .029)*cos(tau*k/13+angle),cy+(.023 if k%2 else .029)*sin(tau*k/13+angle),
           .019 if k%2 else .032) for k in range(13)]
   topstrip(pet,crown,'rosebud',.050,None,cx,cy)
   disk(crown,'rosebud',.029,None,cx,cy,center=.019)
 for x,y,z in [(-.29,-.15,-.005),(-.191,-.173,.002),(-.08,-.132,-.004),(.16,.104,.001),(.29,.14,-.008),
   (-.198,.199,.001),(-.079,.24,-.012),(-.273,.22,-.005),(-.029,-.032,.001),(.07,-.003,-.009),(.20,.25,-.012),(-.24,-.24,-.012),(.34,-.29,-.014)]:
  pts.append((x,y,z))
 v,e,faces,o,_,mf=geometry.delaunay_2d_cdt([Vector(p[:2]) for p in pts],[],bounds,1,1.e-6,True)
 for f,ids in zip(faces,mf):
  if ids==[0]:
   ps=[pts[o[k][0]] for k in f]
   patch(ps,'pond',plan(ps,.482),True)
def gate():
 # The corners, plinths, ribs and curved crossrails share port loops.
 # Directions 0,1,2,3 are E,N,W,S. The cycle is counterclockwise.
 cols=[]
 for idx,(x,y) in enumerate(places):
  corner=idx%3==0
  lift=0 if corner else .018
  rs=[.034,.039,.038,.04,.04] if corner else [.026,.031,.029,.031,.032]
  heights=[0,.092,.155,.446+lift,.502+lift]
  band=[-1,-.599,-.402,.728,.981]
  rings=[]
  for j,r in enumerate(rs):
   u=.552 if corner else .633
   a=[(x+r*s,y+r*t,heights[j]) for k in range(4) for s,t in [rot(-u,-1,k),rot(u,-1,k)]]
   if not j:bottom(a,'bar',x,y)
   else:
    holes=[idx//3,(idx-1)//3%4+2]
    for m in range(8):
     if j in (2,4) and m in [(2+2*k)%8 for k in holes]:continue
     n=(m+1)%8
     ps=[rings[-1][m],rings[-1][n],a[n],a[m]]
     k=((m+1)%8)/4-1
     patch(ps,'bar',quad(k,band[j-1],k+.25,band[j]))
   rings.append(a)
  if corner:
   b=ring(8,.034,.526,x,y,pi*5/4+pi/8)
   wrap(a,b,'brass',-.87,.72)
   disk(b,'brass',.039,None,x,y,center=.534)
  else:disk(a,'rail',.031,None,x,y)
  cols.append(rings)
 def connector(idx,dir,j,back):
  k=(2+2*dir)%8
  l=(k+1)%8
  if back:l,k=k,l
  a,b=cols[idx%12][j:j+2]
  return [a[k],a[l],b[l],b[k]]
 def section(x,y,lo,hi,rad,d=0):
  return [(*rot(x,y+s,d),h) for s,h in [(-rad,lo),(rad,lo),(rad,hi),(-rad,hi)]]
 def span(a,b,exclude=-1,gold=False):
  for k in range(4):
   if k==exclude:continue
   l=(k+1)%4
   ps=[a[k],a[l],b[l],b[k]]
   if gold and k==2:
    patch(ps,'key',plan(ps,.093))
   else:
    v,w=[(-1,-.72),(-1,1),(.49,.945),(1,-1)][k]

    if gold and k in (1,3):
     patch(ps,'brass',[(x/.094,(z-.538)/.043) for x,y,z in ps])
    else:
     l=.62 if k==2 else 1.
     patch(ps,'brass' if gold else 'rail',[(-l,v),(-l,w),(l,w),(l,v)])
 teelist={}
 for i in range(12):
  d=i//3
  for j in (1,3):
   a=connector(i,d,j,False);b=connector(i+1,d+2,j,True)
   if j==3 and d%2:
    x=(i%3-1)*.176
    lo=.453 if x else .464
    q=section(x-.029,-.264,lo,lo+.056,.023,d)
    r=section(x+.029,-.264,lo,lo+.056,.023,d)
    span(a,q);span(q,r,1);span(r,b)
    l,m=(q,r) if d==1 else (r,q)
    teelist[d,round(x*(1 if d==1 else -1),3)]=[l[1],m[1],m[2],l[2]]
   elif i==7 and j==3:
    q=section(-.024,-.264,.464,.52,.021,2)
    r=section(.024,-.264,.464,.52,.021,2)
    span(a,q);span(q,r,0);span(r,b)
   else:span(a,b)
 for y in [-.176,0,.176]:
  a=teelist[3,y]
  for x in [-.143,0,.143] if y else [-.115,-.092,-.077,.077,.092,.115]:
   arch=1-(x/.244)**2
   h=.508+.035*arch
   if y or abs(x)>.1:b=section(x,y,h-.049,h,.029)
   else:
    b=section(x,0,.496,.58 if abs(x)<.08 else .563,.092 if abs(x)<.08 else .077)
   span(a,b,gold=not y and -.092<x<=.092)
   a=b
  span(a,teelist[1,y])
 # Cast padlock: one port underneath the north bay, with a pierced bow.
 outer=[(-.024,.464),(-.045,.44),(-.049,.395),(-.029,.395),(-.025,.426),(-.014,.437),
        (.014,.437),(.025,.426),(.029,.395),(.049,.395),(.045,.44),(.024,.464)]
 def plane(y,xz):return [(x,y,z) for x,z in xz]
 def xz(ps,name='brass',scale=.085,wide=.077,origin=.32):
  patch(ps,name,[(x/scale,(z-origin)/wide) for x,y,z in ps])
 def hanger(near,far):
  return [(x,near+(far-near)*((.464-z)/.069),z) for x,z in outer]
 rear=hanger(.243,.302);front=hanger(.285,.321)
 for i in range(11):
  if i in [2,8]:continue
  patch([rear[i],front[i],front[i+1],rear[i+1]],'brass',quad(-.92,-.86,.76,.82))
 # explicitly fill shackle on either side, leaving the arch open
 for f in [[0,1,4,5],[1,2,3,4],[0,5,6,11],[6,7,10,11],[7,8,9,10]]:
  xz([rear[i] for i in f],'brass',.064,.047,.423)
  xz([front[i] for i in f[::-1]],'brass',.064,.047,.423)
 outline=[(-.049,.395),(-.084,.375),(-.084,.277),(-.063,.256),(.063,.256),(.084,.277),(.084,.375),(.049,.395),(.029,.395),(-.029,.395)]
 p=plane(.302,outline)
 q=plane(.321,outline)
 for i in range(10):
  if i in [7,9]:continue
  j=(i+1)%10
  patch([p[i],q[i],q[j],p[j]],'brass')
 xz(p,'brass')
 b=q
 c=[(x*.86,.332,.325+(z-.325)*.852) for x,y,z in b]
 wrap(b[::-1],c[::-1],'brass',.01,.89)
 xz(c[::-1],'lock',.076,.062,.325)
