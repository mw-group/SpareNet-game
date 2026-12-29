import random,math,collections
from mathutils import bvhtree
random.seed(1977)
V=[];W=[];F=[];charts=[];ids={}
mat=0
def sign(x):return -1 if x<0 else 1
def power(x,p):return sign(x)*abs(x)**p
def clamp(a):return max(0,min(1,a))
def S(a,b,t):
 t=clamp((t-a)/(b-a));return t*t*(3-2*t)
def G(x,w):return exp(-(x/w)**2)
def mix(a,b,t):return a+(b-a)*t
def interp(rows,t):
 i=0
 while i<len(rows)-2 and t>rows[i+1][0]:i+=1
 a,b=rows[i:i+2];v=clamp((t-a[0])/(b[0]-a[0]))
 return tuple(mix(x,y,v) for x,y in zip(a[1:],b[1:]))
def blend(d,e,t):
 if isinstance(d,str):d={d:1}
 if isinstance(e,str):e={e:1}
 return {k:d.get(k,0)*(1-t)+e.get(k,0)*t for k in set(d)|set(e)}
def side(x):return '.L' if x>=0 else '.R'
def body(x,y,z):
 d=blend('hips','spine',S(951,1060,z))
 d=blend(d,'chest',S(1040,1185,z))
 d=blend(d,'chest2',S(1170,1328,z))
 return blend(d,'clavicle'+side(x),S(70,213,abs(x))*S(1260,1420,z)*.74)
def leg(x,y,z):
 s=side(x)
 d=blend('leg2'+s,'leg1'+s,S(475,610,z))
 if z<228:
  d=blend(d,'foot'+s,S(211,109,z))
  return blend(d,'toe'+s,S(-60,-155,y)*S(108,54,z))
 if z<975:return blend(d,'hips',S(783,973,z+max(0,85-abs(x))*.45))
 return body(x,y,z)
def arm(x,y,z):
 s=side(x)
 d=blend('arm1'+s,'arm2'+s,S(1240,1120,z))
 d=blend(d,'hand'+s,S(977,924,z))
 return blend(body(x,y,z),d,S(140,232,abs(x)+max(0,1360-z)*.48))
def neck(x,y,z):
 return blend(blend(body(x,y,z),'neck',S(1410,1527,z)),'head',S(1495,1596,z))
def vertex(pt,b):
 if isinstance(pt,int):return pt
 xyz=tuple(round(c,4) for c in pt)
 if xyz not in ids:
  ids[xyz]=len(V);V.append(xyz)
  w=b(*xyz) if callable(b) else b
  if type(w)==str:w={w:1}
  w=sorted([(k,v) for k,v in w.items() if v>.0001],key=lambda r:-r[1])[:4]
  W.append({k:v/sum(c for j,c in w) for k,v in w})
 return ids[xyz]
# Build a continuous patch network. Row direction is local texture V.
def grid(tag,rows,b,rev=False,loop=False,size=None,skip=None,cyclic=False,meta=0):
 r=[[vertex(v,b) for v in row] for row in rows]
 if loop:r=[row+[row[0]] for row in r]
 if cyclic:r=r+[r[0]]
 n=len(r)-1;m=len(r[0])-1
 p=np.array(V if False else [[V[i] for i in row] for row in r])
 if size is None:size=tuple(max(8,float(np.mean(np.linalg.norm(np.diff(p,axis=ax),axis=2).sum(axis=1 if ax==1 else 0)))) for ax in [1,0])
 chart=dict(name=tag,r=r,mat=mat,size=size,meta=meta,rev=rev,loop=loop,cyclic=cyclic,start=len(F))
 charts.append(chart)
 for j in range(n):
  for i in range(m):
   if skip and skip(i,j):continue
   q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
   if rev:q.reverse()
   f=[];uv=[]
   for a,h in q:
    vi=r[h][a]
    if vi not in f:f.append(vi);uv.append((a/m,h/n))
   if len(f)>2:F.append((f,len(charts)-1,uv))
 chart['end']=len(F)
 return r
def count(label):
 print(label,len(V),sum(len(f)-2 for f,i,u in F),len(charts),flush=True)
def norm(v):return Vector(v).normalized()
def ribbon(tag,pts,wide,b,width,depth,reverse=False,closed=False,k=8,meta=0):
 # sweep a soft edged rectangular binding along a space curve
 p=[Vector(a) for a in pts]; rows=[]
 for j,q in enumerate(p):
  a=norm(p[(j+1)%len(p) if closed else min(len(p)-1,j+1)]-p[j-1 if j or closed else 0])
  u=Vector(wide[j] if isinstance(wide,list) else wide)
  v=norm(a.cross(u));u=norm(v.cross(a))
  r=width[j] if isinstance(width,list) else width
  d=depth[j] if isinstance(depth,list) else depth
  rows.append([q+u*(power(sin(2*pi*(i+.5)/k),.35)*r/2)-v*(power(cos(2*pi*(i+.5)/k),.45)*d/2) for i in range(k)])
 if not closed:
  rows=[ [p[0]]*k]+rows+[[p[-1]]*k]
 return grid(tag,rows,b,reverse,True,cyclic=closed,meta=meta)
def stud(pt,axis,R,b,tag='horn',k=10):
 c=Vector(pt);a=norm(axis);u=a.orthogonal().normalized();v=a.cross(u)
 grid(tag,[[c+a*h+R*r*(u*cos(i*tau/k)+v*sin(i*tau/k)) for i in range(k)] for h,r in [(0,.9),(4,1),(6,.82),(5,0)]],b,False,True)
