import math, numpy as np
from math import pi,tau,sin,cos
from brush import Sheet
class Body:
    def __init__(self,name,atlas):
        self.name=name;self.atlas=atlas;self.v=[];self.f=[];self.uv=[]
    def vert(self,x,y,z):
        self.v.append((x,y,z));return len(self.v)-1
    def face(self,idx,k,uv):
        self.f.append(list(idx));self.uv.append([self.atlas.uv(k,*t) for t in uv])
    def bridge(self,a,b,k,t,u,xs=None,skip=()):
        n=len(a)
        if xs is None:xs=[i/n for i in range(n+1)]
        assert len(b)==n
        for i in range(n):
            if i in skip:continue
            j=(i+1)%n
            self.face([a[i],a[j],b[j],b[i]],k,[(xs[i],t),(xs[i+1],t),(xs[i+1],u),(xs[i],u)])
    def planar(self,idx,k,fn):
        self.face(idx,k,[fn(*self.v[p]) for p in idx])
    def link(self,a,b,k,ua,ub,skip=()):
        n=len(a)
        for i in range(n):
            if i in skip:continue
            j=(i+1)%n
            self.face([a[i],a[j],b[j],b[i]],k,[ua[i],ua[j],ub[j],ub[i]])
    def fix(self):
        # Orient each connected component by shared-edge propagation, then signed volume.
        edge={};adj=[[] for _ in self.f]
        for i,f in enumerate(self.f):
            for x,y in zip(f,f[1:]+f[:1]):
                h=tuple(sorted((x,y)))
                if h in edge:
                    j,a=edge[h];assert j>=0,h
                    adj[i].append((j,x==a));adj[j].append((i,x==a));edge[h]=(-1,x)
                else:edge[h]=(i,x)
        flips={};self.parts=0;v=np.array(self.v)
        for i in range(len(self.f)):
            if i in flips:continue
            self.parts+=1;flips[i]=False;todo=[i];vol=0
            for a in todo:
                for j,p in adj[a]:
                    if j in flips: assert flips[j]==(flips[a]^p)
                    else:flips[j]=flips[a]^p;todo.append(j)
                f=self.f[a];q=v[f]
                vol+=((-1)**flips[a])*np.cross(q[1:-1],q[2:]).dot(q[0]).sum()
            for a in todo:
                if flips[a]^(vol<0):
                    self.f[a].reverse();self.uv[a].reverse()
        self.tris=sum(len(f)-2 for f in self.f)
        self.borders=sum(i>=0 for i,_ in edge.values())
        print(self.name,'triangles',self.tris,'parts',self.parts,'boundary',self.borders,'mm',v.min(0),v.max(0))
        return self
def disc(n,r=.5,rot=0):
    return [(.5+r*sin(tau*i/n+rot),.5-r*cos(tau*i/n+rot)) for i in range(n)]
def ring(b,n,y,r,z=0,x=0,d=None,rot=0):
    if d==None:d=r
    return [b.vert(x+r*sin(tau*i/n+rot),y,z-d*cos(tau*i/n+rot)) for i in range(n)]
