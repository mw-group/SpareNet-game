import numpy as np,random
from math import *
from trims import uv,R
A=np.asarray
def norm(a):
 return a/max(1e-10,np.linalg.norm(a))
def blend(a,b,t):return A(a)*(1-t)+A(b)*t
def ring(n,start=0):
 return [(cos(start+tau*i/n),sin(start+tau*i/n)) for i in range(n)]
def box(x=0,y=0,u=1,v=1):
 return [(x,v),(u,v),(u,y),(x,y)]
def join(a,b,i):
 j=(i+1)%len(a);return [a[i],a[j],b[j],b[i]]
def rect(w,d,r):
 return [(-w+r,-d),(w-r,-d),(w,-d+r),(w,d-r),(w-r,d),(-w+r,d),(-w,d-r),(-w,-d+r)]
class Shape:
 def __init__(self,name):
  self.name=name;self.faces=[];self.v=[];self.uv=[];self.keys=[]
  self.rng=random.Random(443+sum(map(ord,name)))
 def pts(self,p):
  k=len(self.v);self.v.extend([tuple(map(float,q)) for q in p]);return list(range(k,len(self.v)))
 def f(self,idx,k,st=None):
  if st is None:st=box()[:len(idx)]
  assert len(st)==len(idx)
  self.faces.append(idx);self.keys.append(k);self.uv.append([uv(k,x,y) for x,y in st])
 def cap(self,L,k,reverse=False,ax=(0,1),uvbox=(0,0,1,1)):
  a=A(self.v)[L][:,ax];u,v,s,t=uvbox
  st=(a-a.min(0))/np.maximum(np.ptp(a,0),.0001)*[s-u,v-t]+[u,t]
  self.f(L[::-1] if reverse else L,k,st[::-1] if reverse else st)
 def scale(self,bounds,start=0):
  x=A(self.v[start:]);mn,mx=A(bounds)
  self.v[start:]=list(map(tuple,mn+(x-x.min(0))/np.ptp(x,0)*(mx-mn)))
 def tri(self):return sum(len(f)-2 for f in self.faces)
def leaf(m,o,t,w,bend,kind='leaf',thick=.07,mid=.43):
 # Six-sided leaf with a convex keel. Tip points away from the sprig.
 o=A(o);t=A(t);w=A(w);b=A(bend);a=o+t*mid
 verts=[o,a-w*.48+b,o+t,a+w*.48+b,a+b*1.24+norm(b)*thick*.5,a+b*.75-norm(b)*thick*.5]
 L=m.pts(verts)
 for back in range(2):
  for j in range(4):
   q=[j,(j+1)%4,4+back]
   if back:q.reverse()
   st=[(.5,.996),(.01,1-mid),(.5,.004),(.99,1-mid),(.5,1-mid),(.5,1-mid)]
   if kind=='fern':st=[(1-y,x) for x,y in st]
   m.f([L[i] for i in q],kind,[st[i] for i in q])
def tuft(m,x,y,z,sg,sc=1,count=4):
 for j in range(count):
  d=j/(count-1)-.5
  o=A([x+.241*d*sc,y+(.064*d if m.name=="menhir" and sg>0 else 0),min(z,-.049)]);v=A([.48*d,sg*.055,(.39-.22*abs(d))*m.rng.uniform(.77,1.16)])*sc
  w=norm(np.cross(v,[0,sg,0]))*.091*sc;b=A([0,-sg*.072*sc,0])
  P=m.pts([o-w*.54,o+w*.54,o+b,v+o])
  for q,st in [([0,1,3],[(.16,.86),(.84,.86),(.5,.04)]),([2,0,3],[(.42,.91),(.11,.63),(.48,.07)]),([1,2,3],[(.89,.63),(.57,.91),(.52,.07)])]:
   m.f([P[i] for i in q],'leaf',st)
