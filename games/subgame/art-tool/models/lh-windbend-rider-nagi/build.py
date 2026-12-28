from math import sin,cos,pi,sqrt,atan2
import bmesh, collections, struct, json
from gl import read,acc
def run(file):
 exec(compile(open(file+'.py').read(),file+'.py','exec'),globals())
V=[];W=[];F=[];T={};ranges={};labels=[]
def pt(xyz,w):
 if type(w)==str:w={w:1}
 V.append(tuple(xyz));W.append(w)
 return len(V)-1
def mix(b,c,f):
 return {b:1-f,c:f} if 0<f<1 else (b if f<=0 else c)
def mark(name):
 ranges[name]=len(F)
def tile(name,x,y):
 T[name]=(x,y)
def quad(name,verts,uv,tag=None,light=False):
 # Make the same triangulation for raster, Blender and export
 if len(verts)==4:
  a,b,c,d=[Vector(V[i]) for i in verts]
  alt=(a-c).length>(b-d).length
  for ids in ([(1,2,3),(3,0,1)] if alt else [(0,1,2),(2,3,0)]):
   quad(name,[verts[i] for i in ids],[uv[i] for i in ids],tag,light)
 else:F.append((name,tuple(verts),uv,tag or name,light))
def cap(name,r,size=24,tag=None,light=False,axes=None):
 # end UV coordinates are planar if requested
 n=len(r)
 if isinstance(size,int):size=(size,size)
 tile(name,*size)
 if axes is None:
  uv=[(.5+.495*cos(2*pi*i/n),.5+.495*sin(2*pi*i/n)) for i in range(n)]
 else:
  xy=np.array([V[i] for i in r])[:,axes]
  uv=(xy-xy.min(0))/np.maximum(np.ptp(xy,axis=0),.00001)
 lo=0;hi=n-1
 while hi-lo>=2:
  ids=[lo,lo+1,hi] if (hi-lo)%2 else [lo,hi-1,hi]
  quad(name,[r[i] for i in ids],[uv[i] for i in ids],tag,light)
  if (hi-lo)%2:lo+=1
  else:hi-=1
def loft(name,rows,size,vs=None,skip=None,caps='',tag=None,cs=22,light=False,closed=True):
 tile(name,*size)
 n=len(rows[0])-(not closed)
 assert all(len(r)==len(rows[0]) for r in rows)
 if vs==None:vs=list(range(len(rows)))
 for j,(r,t) in enumerate(zip(rows,rows[1:])):
  for k in range(n):
   if skip and skip(j,k):continue
   l=(k+1)%len(r)
   u,v=k/n,(k+1)/n
   m,p=vs[j]/vs[-1],vs[j+1]/vs[-1]
   quad(name,[r[k],r[l],t[l],t[k]],[(u,m),(v,m),(v,p),(u,p)],tag,light)
 if 'a' in caps:cap(name+'a',rows[0],cs,(tag or name)+'end',light)
 if 'b' in caps:cap(name+'b',rows[-1],cs,(tag or name)+'end',light)
def sp(x,a=1):return math.copysign(abs(x)**a,x)
def ring(c,u,v,n,w,start=0,power=1):
 return [pt(Vector(c)+Vector(u)*sp(cos(2*pi*(i+start)/n),power)+Vector(v)*sp(sin(2*pi*(i+start)/n),power),w) for i in range(n)]
def mov(i,x=0,y=0,z=0):V[i]=tuple(Vector(V[i])+Vector((x,y,z)))
def setv(i,*v):V[i]=v
def norm(x):return Vector(x).normalized()
run('suit')
run('helmet')
run('bike')
if 'fast' not in args:run('fit')
print('triangles',len(F),'verts',len(V),'areas',sum(x*y for x,y in T.values()),len(T))
for (name,a),bb in zip(ranges.items(),list(ranges.values())[1:]+[len(F)]):print(name,bb-a)
run('bake')
run('finish')
