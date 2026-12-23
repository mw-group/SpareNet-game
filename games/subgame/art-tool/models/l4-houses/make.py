"""High Pass. Run with node blender.mjs make.py. Reconstruct Blender meshes, pack the atlas and publish."""
import bpy,os,sys,subprocess,json,math,struct
from math import *
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
from collections import defaultdict
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
def helper(*args):
 subprocess.run(['python3',*args],check=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
args=[k for k in args if k!='--']
helper('paint.py')
tiles=json.load(open('tmp/trims.json'))
sc=bpy.context.scene
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
M=bpy.data.materials.new('set')
M.use_nodes=True
tex=M.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=bpy.data.images.load(os.path.abspath('tmp/paint.png'))
M.node_tree.links.new(tex.outputs[0],M.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
def new():
 global V,F,U,ids,groups,group
 V=[];F=[];U=[];ids={};groups=[]
 group='body'
def vi(p):
 q=tuple(round(x,5) for x in p)
 if q not in ids:
  ids[q]=len(V);V.append(q)
 return ids[q]
def point(t,uv):
 if t.startswith('@'):return uv
 x,y,w,h=tiles[t];a,b=uv
 return ((x+.4+(w-.8)*a)/1024,1-(y+.4+(h-.8)*(1-b))/1024)
def face(p,t,uv=None,rev=False):
 p=list(p)
 if uv==None:uv=(0,0,1,1)
 if type(uv[0]) in (int,float):
  a,b,c,d=uv;uv=[(a,b),(c,b),(c,d),(a,d)]
 assert len(p)==len(uv),(p,t,uv)
 idx=[vi(q) for q in p]
 filt=[i for i,x in enumerate(idx) if x!=idx[i-1]]
 if rev:filt.reverse()
 if len(filt)<3:return
 F.append([idx[i] for i in filt]);U.append([point(t,uv[i]) for i in filt]);groups.append(t)
def poly(p,t,proj=None,rev=False,holes=[]):
 # Concave planar panels, with inner loops for carved architectural details
 if proj is None:proj=lambda q:(q[0],q[1])
 paths=[list(p)]+list(holes)
 allp=sum(paths,[])
 tr=tessellate_polygon([[Vector(v) for v in path] for path in paths])
 for tri in tr:
  pp=[allp[i] for i in tri]
  n=(Vector(pp[1])-Vector(pp[0])).cross(Vector(pp[2])-Vector(pp[0]))
  if n.length<1e-7:continue
  orig=sum((Vector(a).cross(Vector(b)) for a,b in pairs(paths[0])),Vector((0,0,0)))
  face(pp,t,[proj(q) for q in pp],rev^(n.dot(orig)<0))
def pairs(p):return zip(p,p[1:]+p[:1])
def lerp(a,b,t):return a+(b-a)*t
def inter(a,b,t):return tuple(lerp(x,y,t) for x,y in zip(a,b))
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def up(p,z):return [(x,y,z if not callable(z) else z(x,y)) for x,y,*_ in p]
def ring(x,y,r,n,z,off=0,sy=1):
 return [(x+r*cos(i*tau/n+off),y+sy*r*sin(i*tau/n+off),z) for i in range(n)]
def rect(w,d,z,c=.075,x=0,y=0):
 c=min(c,w*.8,d*.8)
 coords=[(-w+c,-d),(w-c,-d),(w,-d+c),(w,d-c),(w-c,d),(-w+c,d),(-w,d-c),(-w,-d+c)] if c else [(-w,-d),(w,-d),(w,d),(-w,d)]
 return [(x+a,y+b,z) for a,b in coords]
def boxproj(p,axes=(0,1),limits=(0,0,1,1)):
 a,b=axes;u,v,r,s=limits
 x=min(q[a] for q in p);y=min(q[b] for q in p)
 w=max(q[a] for q in p)-x;h=max(q[b] for q in p)-y
 return lambda q:(u+(r-u)*(q[a]-x)/max(.0001,w),v+(s-v)*(q[b]-y)/max(.0001,h))
def cap(p,t,rev=False,axes=(0,1),limits=(0,0,1,1)):
 proj=boxproj(p,axes,limits)
 poly(p,t,proj,rev)
def band(a,b,t,uv=(0,0,1,1),rev=False,loop=True):
 for i in range(len(a)-int(not loop)):
  j=(i+1)%len(a)
  mat=t(i) if callable(t) else t
  if mat:face([a[i],a[j],b[j],b[i]],mat,uv(i) if callable(uv) else uv,rev)
def loft(levels,ts,top=None,bot=None):
 for a,b,t in zip(levels,levels[1:],ts):
  if type(t)==tuple:band(a,b,*t)
  else:band(a,b,t)
 if top:cap(levels[-1],top)
 if bot:cap(levels[0],bot,True)
def axes(a):
 return [(1,0),(0,1),(-1,0),(0,-1)][a%4]
def loc(i,u,d,z):
 x,y=axes(i);return (x*u+y*d,y*u-x*d,z)
def beam(a,b,w,h,t='wood',n=6,tip='carve',scale=1,vec=None,parts=None):
 # Rounded section sawn beam extruded along a central axis
 A=Vector(a);B=Vector(b);L=(B-A).length;Z=(B-A).normalized()
 X=Z.cross(Vector(vec or ((0,0,1) if abs(Z.z)<.9 else (0,1,0)))).normalized()
 Y=Z.cross(X)
 if n==8:P=[(q[0],q[1]) for q in rect(w/2,h/2,0,min(.055,h*.19,w*.19))]
 else:P=[(w*.5*cos((i+.5)*tau/n)/cos(pi/n),h*.5*sin((i+.5)*tau/n)/cos(pi/n)) for i in range(n)]
 parts=parts or ceil(L/(tiles[t][2]/72))
 last=None
 for j in range(parts+1):
  f=j/parts;cen=A.lerp(B,f)
  p=[tuple(cen+(X*u+Y*v)*lerp(1,scale,f)) for u,v in P]
  if last:
   for i in range(n):
    k=(i+1)%n
    normal=(Vector(last[i])+Vector(last[k]))*.5-A
    mat=t
    if t in ('wood','carve','edge') and normal.dot(Vector((-.4,-.4,1)))<-.025:mat='dark'
    face([last[i],last[k],p[k],p[i]],mat,[(0,0),(0,1),(1,1),(1,0)])
  elif tip and tip!='end':
   face(p,tip,[(.5+u/w*.84,.5+v/h*.84) for u,v in P],True)
  last=p
 if tip:face(p,tip,[(.5+u/w*.84,.5+v/h*.84) for u,v in P])
def circle(i,u,d,z,r,n=12):
 return [loc(i,u+r*cos(j*tau/n),d,z+r*sin(j*tau/n)) for j in range(n)]
def project(q,t,axis,rev=False):
 cap(q,t,rev,axis)
def plate(i,u,d,z,r,t,n=12,depth=.1,side='brass'):
 a=circle(i,u,d,z,r,n);b=circle(i,u,d+depth*.6,z,r*1.04,n);c=circle(i,u,d+depth,z,r*.96,n)
 band(a,b,'dark');band(b,c,side)
 face(c,t,[(.5+.5*cos(j*tau/n),.5+.5*sin(j*tau/n)) for j in range(n)])
 return a
def wall(i,a,b,d,l,h,t,holes=[],uv=(0,0,1,1),upper=None):
 p=[loc(i,a,d,l),loc(i,b,d,l)]+([loc(i,b,d,h),loc(i,a,d,h)] if upper==None else upper)
 x,y=axes(i)
 def proj(q):
  k=(q[0]*x+q[1]*y-a)/(b-a)
  return (lerp(uv[0],uv[2],k),lerp(uv[1],uv[3],(q[2]-l)/(h-l)))
 poly(p,t,proj,holes=[list(reversed(k)) for k in holes])
def fen(i,u,d,z,w,h,t,depth=.16):
 # Arch spring, soft jamb and lintel. One continuous inset in wall.
 door=t in ['door','honey','oven']
 if door:
  shape=[(-.5,-.5),(.5,-.5)]+[(.5*cos(j*pi/10),.035+.465*sin(j*pi/10)) for j in range(11)]
 else:shape=[(-.46,-.5),(.46,-.5),(.5,-.43),(.5,.42),(.46,.5),(-.46,.5),(-.5,.42),(-.5,-.43)]
 def rim(offs,sx,sy):return [loc(i,u+k*(w+sx),d+offs,z+j*(h+sy)) for k,j in shape]
 A=rim(0,.08,.07);B=rim(.038,0,0);D=rim(depth-.04,0,0);E=rim(depth,-.06,-.06)
 band(A,D,'stack' if door else 'dark',(0,.33,.6,.64));band(D,E,'wood' if not door else 'rock',(0,.21,.6,.48))
 face(E,t,[(k+.5,j+.5) for k,j in shape])
 return A
def corner(w,d,c,z,i):
 p=rect(w,d,z,c);return [p[2*i+1],p[(2*i+2)%8]]
def slab(x,y,z,w,d,h,t='wood',top='carve',c=.09,bot=None):
 p=[rect(w/2,d/2,z+h*f,c,x,y) for f in [0,.72,1]]
 p[-1]=rect(w/2-.034,d/2-.034,z+h,c*.86,x,y)
 if t=='stack':loft([p[0],p[2]],[('stone',lambda i:(0,.61,.52 if i%2==0 else .08,.78))],top,bot)
 else:loft(p,[t,'edge' if t in ['wood','dark'] else t],top,bot)
def build(name,limit):
 stitch()
 me=bpy.data.meshes.new('hard')
 me.from_pydata(V,[],F)
 me.update();me.materials.append(M)
 ob=bpy.data.objects.new('hard',me);sc.collection.objects.link(ob)
 uv=me.uv_layers.new(name='UVMap')
 for p,ucs in zip(me.polygons,U):
  for j,q in zip(p.loop_indices,ucs):uv.data[j].uv=q
 me.calc_loop_triangles()
 vv=[];ff=[];mats=[];area=0;idx={}
 for tr in me.loop_triangles:
  if tr.area<.0000001:continue
  f=[]
  label=groups[tr.polygon_index]
  tuv=[tuple(uv.data[j].uv) for j in tr.loops]
  if not name.endswith('-far'):tuv=denser(label,tuv,tr.area)
  for j,pair in zip(tr.loops,tuv):
   v=me.vertices[me.loops[j].vertex_index]
   k=(tuple(v.co),tuple(tr.normal),tuple(pair))
   if k not in idx:idx[k]=len(vv);vv.append(k)
   f.append(idx[k])
  ff.append(f);mats.append(groups[tr.polygon_index])
  area+=tr.area
 print(name,len(ff),'/',limit,round(area,2),'m2',flush=True)
 data={'v':vv,'f':ff,'m':mats,'limit':limit}
 json.dump(data,open('tmp/'+name+'.json','w'))
 bpy.data.objects.remove(ob,do_unlink=True);bpy.data.meshes.remove(me)
def code(f):exec(compile(open(f).read(),f,'exec'),globals())
code('sections.py')
code('cottages.py')
for i in range(2):
 n='house-'+'ab'[i]
 if not args or n in args:
  new();chalet(i);build(n,2400+200*i)
for file in ['railway.py','station.py','distance.py']:
 if os.path.exists(file):code(file)
if os.path.exists('publish.py'):helper('publish.py',*args)
if 'review' in args:code('review.py')
