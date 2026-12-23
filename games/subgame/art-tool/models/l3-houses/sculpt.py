"""Low polygon lofts and sewn surfaces. Geometry coordinates in Blender meters."""
from math import *
from collections import Counter, defaultdict
from palette import uv, tiles
import numpy as np
import random
TAU=2*pi
def xyz(a):
    return tuple(round(float(k),5) for k in a)
def mix(a,b,t):return tuple((1-t)*i+t*j for i,j in zip(a,b))
def unit(v):return np.array(v)/np.linalg.norm(v)
def rotate(p,side):
    x,y,z=p
    return [(x,y,z),(-y,x,z),(-x,-y,z),(y,-x,z)][side%4]
def atz(p,z):return (*p[:2],z)
def xyloop(x,y,r,z,ox=0,oy=0):
    return [(a+ox,b+oy,z) for a,b in [(-x+r,-y),(x-r,-y),(x,-y+r),(x,y-r),(x-r,y),(-x+r,y),(-x,y-r),(-x,-y+r)]]
def circle(n,r,z,x=0,y=0,off=0):
    return [(x+r*cos(TAU*i/n+off),y+r*sin(TAU*i/n+off),z) for i in range(n)]
def front(c,r,n,y=0,off=0):
    return [(c[0]+r*cos(TAU*i/n+off),c[1]+y,c[2]+r*sin(TAU*i/n+off)) for i in range(n)]
def strip_uv(u0=0,u1=1,v0=0,v1=1):
    return [(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
class Skin:
    def __init__(self,name):
        self.name=name
        self.points=[]; self.faces=[]; self.ids={}
        self.rot=0
        random.seed(124)
    def idx(self,p):
        key=xyz(rotate(p,self.rot))
        if key not in self.ids:
            self.ids[key]=len(self.points); self.points.append(key)
        return self.ids[key]
    def f(self,points,mat,coords=None):
        if coords is None:coords=strip_uv()
        if callable(coords):coords=list(map(coords,points))
        assert len(points)==len(coords)
        ii=[self.idx(p) for p in points]
        keep=[i for i in range(len(ii)) if ii[i]!=ii[i-1]]
        if len(keep)<3:return
        self.faces.append(([ii[i] for i in keep],[uv(mat,*coords[i]) for i in keep],mat))
    def panel(self,path,mat,coords,holes=[]):
        # use Blender's scanfill on a 2D plane, retaining all boundary vertices
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        ps=[path]+holes
        axis=np.argmax(np.ptp(np.array(path),axis=0)==0)
        axes=[i for i in range(3) if i!=axis]
        flat=[[Vector((v[axes[0]],v[axes[1]],0)) for v in loop] for loop in ps]
        pp=sum(ps,[])
        for tr in tessellate_polygon(flat):
            self.f([pp[i] for i in tr],mat,coords)
    def strip(self,a,b,mat,u=None,v=(0,1),closed=True):
        n=len(a); assert n==len(b)
        if u is None:u=[i/(n if closed else n-1) for i in range(n+1)]
        for i in range(n if closed else n-1):
            j=(i+1)%n
            mm=mat(i) if callable(mat) else mat
            if mm is None:continue
            uu=u(i) if callable(u) else u[i:i+2]
            vv=v(i) if callable(v) else v
            self.f([a[i],a[j],b[j],b[i]],mm,strip_uv(*uu,*vv))
    def lid(self,a,mat='sand',ax=(0,1),clip=(0,1,0,1)):
        t=np.array(a)[:,ax]; mn=t.min(0)
        q=(t-mn)/np.maximum(.0001,t.max(0)-mn)
        self.f(a,mat,[(clip[0]+x*(clip[1]-clip[0]),clip[2]+y*(clip[3]-clip[2])) for x,y in q])
    def bar(self,a,b,r,mat='wood',n=6,r2=None,caps=0,area=(0,.48,0,1),off=0,up=(0,0,1)):
        # Skin a beam between two cross-sections. caps bit 1 start, 2 end.
        v=unit(np.subtract(b,a)); k=np.cross(v,up)
        if np.linalg.norm(k)<.01:k=np.cross(v,(0,1,0))
        k=unit(k);h=np.cross(v,k)
        rings=[]
        for c,rad in [(a,r),(b,r if r2 is None else r2)]:
            rings.append([tuple(c+rad*(cos(i*TAU/n+off)*k+sin(i*TAU/n+off)*h)) for i in range(n)])
        l,d,e,f=area
        self.strip(*rings,mat,lambda i:(l+(d-l)*i/n,l+(d-l)*(i+1)/n),(e,f))
        for i in range(2):
            if caps & (1<<i):self.lid(rings[i],mat,tuple(np.argsort(abs(v))[:2]),area)
        return rings
    def stamp(self,path,mat,base,coords,side='ink',wrapper=True):
        # Offset inset with a shaded arris
        if wrapper:self.strip(base,path,side,lambda i:(.07,.47),(.2,.5))
        self.f(path,mat,coords)
    def turn(self):
        c,s=cos(pi/30),sin(pi/30)
        self.points=[(c*x+s*z,y,-s*x+c*z) for x,y,z in self.points]
    def count(self):return sum(len(f[0])-2 for f in self.faces)
    def check(self):
        edges=Counter(tuple(sorted((i,j))) for ids,_,_ in self.faces for i,j in zip(ids,ids[1:]+ids[:1]))
        open_edges=[(self.points[i],self.points[j]) for (i,j),cnt in edges.items() if cnt==1]
        multi=[(self.points[i],self.points[j]) for (i,j),cnt in edges.items() if cnt>2]
        print(self.name,self.count(),'triangles, open',len(open_edges),'multiple',len(multi),multi[:1])
        return open_edges

def arch(x,y,lo,hi,w,h=None,n=8):
    h=h or w
    return [(x-w,y,lo),(x+w,y,lo)]+[(x+w*cos(pi*i/n),y,hi-h+h*sin(pi*i/n)) for i in range(n+1)]

def mural(m,x,y,z,w,h,mat,depth=.09,bevel=.06,arched=False,back='ink'):
    def shape(exp,d):
        if arched:return arch(x,y-d,z-exp,z+h+exp,w/2+exp,h*.406+exp)
        return [rotate0 for rotate0 in [(x+a,y-d,z+b+h*.5) for a,b,_ in xyloop(w*.5+exp,h*.5+exp,bevel,0)]]
    a,b,c=shape(.058,0),shape(.022,depth*.52),shape(0,depth)
    m.strip(a,b,back,lambda i:(.05,.46),(.05,.3))
    m.strip(b,c,('wood' if mat in ('door','red','pane') else 'rim'),lambda i:(.03,.47),(.23,.57))
    m.lid(c,mat,(0,2))
    return a
def posuv(c,r,ax=(0,2),amount=.5):
    return lambda p:(.5+(p[ax[0]]-c[ax[0]])*amount/r,.5+(p[ax[1]]-c[ax[1]])*amount/r)
def ornament(m,c,r,mat,n=12,depth=.13,rim='iron',hole=False):
    offset=pi/n
    profile=[(.94,0),(1,.32),(.92,.7),(.76,1),(.54,.78),(.48,.39),(.55,0)] if hole else [(.94,0),(1,.48),(.88,.86),(.62,1)]
    rings=[front(c,r*rr,n,-d*depth,offset) for rr,d in profile]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(n):
            k=(j+1)%n
            if i==0 and not hole:m.f([a[j],a[k],b[k],b[j]],rim,strip_uv(j/n,(j+1)/n,0,.25))
            else:m.f([a[j],a[k],b[k],b[j]],mat,posuv(c,r))
    if hole:m.strip(rings[0],rings[-1],'ink')
    else:m.f(rings[-1],mat,posuv(c,r))
    return rings[0]
def woodband(m,a,b,mat='wood',flip=0,v=(0,1)):
    n=len(a)
    m.strip(a,b,mat,lambda i:(((i+flip)%n)/n,((i+flip)%n+1)/n),v)

def sew(m):
    # Split straight boundary edges wherever the adjacent patch has finer segmentation.
    edges=Counter(tuple(sorted((i,j))) for ids,_,_ in m.faces for i,j in zip(ids,ids[1:]+ids[:1]))
    border=np.array(sorted(set(k for e,n in edges.items() if n==1 for k in e)),dtype=int)
    p=np.array(m.points)
    if not len(border):return
    h=p[border];out=[]
    for ids,tex,art in m.faces:
        path=[];coords=[]
        for k,a in enumerate(ids):
            b=ids[(k+1)%len(ids)]
            path.append(a);coords.append(tex[k])
            if edges[tuple(sorted((a,b)))]!=1:continue
            vec=p[b]-p[a];vv=vec@vec
            t=(h-p[a])@vec/vv
            ok=(t>.0001)&(t<.9999)
            ok&=np.sum((h-p[a]-t[:,None]*vec)**2,axis=1)<.000016**2
            for r in np.flatnonzero(ok)[np.argsort(t[ok])]:
                j=border[r]
                if j not in ids:
                    path.append(int(j));coords.append(mix(tex[k],tex[(k+1)%len(ids)],t[r]))
        out.append((path,coords,art))
    m.faces=out

def roof_tiles(m,loop,art,n=3):
    # keep a walkable slab level and tile a set of sunlit worn surfaces on it
    r=loop[1][1]*-1;z=loop[0][2]
    for i in range(n):
        for j in range(n):
            def uvgrid(u,v):return (-r+(i+u)*2*r/n,-r+(j+v)*2*r/n,z)
            p=[uvgrid(0,0),uvgrid(1,0),uvgrid(1,1),uvgrid(0,1)]
            for k,(a,b) in enumerate([(0,0),(n-1,0),(n-1,n-1),(0,n-1)]):
                if (i,j)==(a,b):p[k:k+1]=[loop[2*k-1],loop[2*k]]
            m.f(p,art,lambda q:(((q[0]+r)*n/(2*r)-i-.5)*(-1 if i%2 else 1)+.5,((q[1]+r)*n/(2*r)-j-.5)*(-1 if j%2 else 1)+.5))
def plankfloor(m,path,holes,art,nx,ny):
    # panelize a plane with apertures, preserving trimmed outer corners
    R=path[2][0];D=path[4][1];z=path[0][2]
    us=nx if isinstance(nx,list) else np.linspace(-R,R,nx+1)
    vs=ny if isinstance(ny,list) else np.linspace(-D,D,ny+1)
    for i,(u1,u2) in enumerate(zip(us,us[1:])):
        for j,(v1,v2) in enumerate(zip(vs,vs[1:])):
            points=[(u1,v1,z),(u2,v1,z),(u2,v2,z),(u1,v2,z)]
            for k,(a,b) in enumerate([(0,0),(len(us)-2,0),(len(us)-2,len(vs)-2),(0,len(vs)-2)]):
                if (i,j)==(a,b):points[k:k+1]=[path[2*k-1],path[2*k]]
            cut=[h for h in holes if u1<h[0][0]<u2 and v1<h[0][1]<v2]
            m.panel(points,art,lambda p:((p[0]-u1)/(u2-u1),(p[1]-v1)/(v2-v1)),cut)
