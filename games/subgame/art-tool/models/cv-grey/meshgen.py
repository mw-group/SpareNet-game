import math,itertools,collections
from layout import parts
from paint import slot
EPS=1.e-6
def roundp(p):return tuple(round(t,6) for t in p)
def dedup(p):
    pts=[roundp(t) for t in p]
    return [t for i,t in enumerate(pts) if t!=pts[i-1]]
def area(p):return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1]))*.5
def section(p,dist):
    # clip a convex polygon in local UV space
    a,b=[],[]
    for s,t in zip(p,p[1:]+p[:1]):
        u,v=dist(s),dist(t)
        if u>=-EPS:a.append(s)
        if u<=EPS:b.append(s)
        if u*v<0 and abs(u)>EPS and abs(v)>EPS:
            q=tuple(k+(l-k)*u/(u-v) for k,l in zip(s,t));a.append(q);b.append(q)
    return dedup(a),dedup(b)
def subtract(p,hole):
    if any(max(v[i] for v in p)<=min(v[i] for v in hole)+EPS or min(v[i] for v in p)>=max(v[i] for v in hole)-EPS for i in range(2)):return [p]
    remain=[]
    for a,b in zip(hole,hole[1:]+hole[:1]):
        p,r=section(p,lambda q:(b[0]-a[0])*(q[1]-a[1])-(b[1]-a[1])*(q[0]-a[0]))
        if len(r)>2 and abs(area(r))>EPS:remain.append(r)
        if len(p)<3:break
    return remain
def build():
    planes=collections.defaultdict(list)
    geom=collections.defaultdict(list)
    def emit(obj,key,verts,st=None):
        if st is None: st=[(p[0],p[1]) for p in verts]
        ox,oy=slot(key)
        uv=[((ox+u*20)/1024,1-(oy+150-v*20)/1024) for u,v in st]
        geom[obj].append(([roundp(p) for p in verts],uv))
    def register(obj,c,v,s):
        v=dedup(v)
        if len(v)<3:return
        for i in range(3):
            if len(set(p[i] for p in v))==1:
                p=[(q[(i+1)%3],q[(i+2)%3]) for q in v]
                sign=1 if area(p)>0 else -1
                planes[i,v[0][i]].append((sign,obj,c,p[::sign],s))
                return
        # ramp slope & folded machinery
        if c=='slope':
            a=0 if s['axis']=='x' else 2
            st=[((p[a]-s['min'][a])*math.sqrt(1.25),p[2-a]-s['min'][2-a]) for p in v]
        else:
            st=[(p[0]-s['min'][0],math.dist((p[1],p[2]),(v[0][1],v[0][2]))) for p in v]
        emit(obj,c,v,st)
    for s,c in parts:
        obj=s['object']
        lo,hi=s['min'],s['max']
        if c=='ridge':
            import random
            rng=random.Random(str(lo))
            x,y,z=lo;X,Y,Z=hi
            register(obj,'rock',[(x,y,z),(X,y,z),(X,y,Z),(x,y,Z)],s)
            a=0 if X-x>Z-z else 2
            length,breadth=hi[a]-lo[a],hi[2-a]-lo[2-a]
            def uvp(pt):return (pt[a]-lo[a],pt[1]-y)
            n=int(length/2.4)+1
            def pt(u,v,h):
                q=lo.copy();q[a]+=u;q[2-a]+=v;q[1]+=h
                return tuple(q)
            seq=[]
            for j in range(n+1):
                u=length*j/n
                d=.22 if j==0 else -.22 if j==n else rng.uniform(-.3,.3)
                h=(Y-y)*rng.uniform(.5,1)
                e=(Y-y)*.29
                seq.append([pt(u,0,0),pt(u+d*.5,.08,e),pt(u+d,.17,h),pt(u+d,breadth-.17,h-.22),pt(u+d*.5,breadth-.08,e),pt(u,breadth,0)])
            for j in range(n):
                for k in range(5):
                    key=['basalt','rock','clay','basalt','rock'][k]
                    vs=[seq[j][k],seq[j][k+1],seq[j+1][k+1],seq[j+1][k]]
                    if a==2:vs.reverse()
                    st=[(p[a]-lo[a]-math.floor(min(t[a] for t in vs)-lo[a]),p[1]-y if k!=2 else p[2-a]-lo[2-a]) for p in vs]
                    emit(obj,key,vs,st)
            for j in [0,n]:
                vs=seq[j][::(1 if (a==0)==(j==n) else -1)]
                emit(obj,'rock',vs,[(p[2-a]-lo[2-a],p[1]-y) for p in vs])
            continue
        if c=='turbine':
            x,y,z=lo;X,Y,Z=hi
            profile=[(0,z),(0,Z),(1.7,Z),(2.85,Z-.32),(Y,Z-1.18),(Y,z+1.18),(2.85,z+.32),(1.72,z)]
            profile.reverse()
            for u in [x,X]:register(obj,c,[(u,h,t) for h,t in profile[::(1 if u==X else -1)]],s)
            for a,b in zip(profile,profile[1:]+profile[:1]):
                register(obj,c,[(x,*a),(x,*b),(X,*b),(X,*a)],s)
            continue
        for i in range(3):
            for sign in (-1,1):
                v=[]
                for j,k in [(0,0),(1,0),(1,1),(0,1)][::sign]:
                    a=[0]*3;a[i]=int(sign>0);a[(i+1)%3]=j;a[(i+2)%3]=k
                    p=[[lo,hi][a[l]][l] for l in range(3)]
                    if c=='slope' and a[1]:
                        p[1]=s['to'] if a[0 if s['axis']=='x' else 2] else s['from']
                    v.append(p)
                register(obj,c,v,s)
    def vault(obj,p):
        # concentric bevels with continuous projected door graphics
        x,y=-5.5,3.175
        def ring(r,d):
            res=[]
            for n in range(32):
                u,v=math.cos(n*math.pi/16),math.sin(n*math.pi/16)
                if r==0:
                    k=max(abs(u),abs(v))
                    a,b=3.2*u/k,3.175*v/k
                else:a,b=u*r,v*r
                res.append((x+a,y+b,-21.55+d))
            return res
        def emitdoor(v):
            emit(obj,'vault',v,[(4.5+(pt[0]-x)*1.18,3.75+(pt[1]-y)*1.18) for pt in v])
        old=ring(0,0)
        for r,d in [(3.06,0),(2.94,.15),(2.59,.15),(2.48,.04),(2.32,.1),(.96,.1),(.83,.24),(.39,.24),(.31,.34)]:
            new=ring(r,d)
            for j in range(32): emitdoor([old[j-1],old[j],new[j],new[j-1]])
            old=new
        emitdoor(old)
    for (i,d),faces in planes.items():
        for sig,obj,c,p,s in faces:
            if c=='vault' and i==2 and sig==1:
                vault(obj,p);continue
            polys=[p]
            for sign,_,_,cut,_ in faces:
                if sign==sig:continue
                polys=[q for r in polys for q in subtract(r,cut)]
            # xz on ground, xy or zy on walls
            a,b=((0,2) if i==1 else (2-i,1))
            key=c
            lo,hi=s['min'],s['max']
            if c in ('vault','safe') and i!=2:key='steel'
            if c=='slope':key='steel'
            if obj=='room-tunnel' and i==2 and sig==-1 and d==20:key='pipe'
            if obj=='room-lab' and i==0 and key in ('jade','sage') and d in (15.4,19,12.3,22):key='window'
            if i==0 and key in ('rust','jade','sand'):key+='2'
            if i==2 and d==-10 and sig==-1:key='jade2' if key!='head' else key
            if i==2 and d==10 and sig==1:key='rust2' if key!='head' else key
            if i==1:
                if sig<0:key='steel'
                elif key in ('rust','jade','sand','stone','clay','sage') and hi[1]>=3:key='stone'
                elif key=='rock':key='clay'
                elif key in ('barrier','crate'):key='stone' if key=='barrier' else 'asphalt'
                elif key=='steel' and hi[1]==3:key='asphalt'
            def lift(t):
                v=[0,0,0];v[i]=d;v[(i+1)%3],v[(i+2)%3]=t;return tuple(v)
            # world phase on continuous ground, local phase on smaller parts
            A=(a-i-1)%3;B=(b-i-1)%3
            u0,v0=lo[a],lo[b]
            if i==1 and not obj.startswith('cover'):u0=math.floor(u0);v0=math.floor(v0)
            elif lo[1]<0 and hi[1]>2 and i!=1:v0=-3 if obj=='room-tunnel' else -1
            for poly in polys:
                if len(poly)<3:continue
                todo=[(poly,u0,v0)]
                while todo:
                    r,u,v=todo.pop()
                    if len(r)<3 or abs(area(r))<EPS:continue
                    if max(pt[A] for pt in r)>u+9+EPS:
                        l,h=section(r,lambda pt:u+9-pt[A])
                        todo.extend([(l,u,v),(h,u+9,v)]);continue
                    if max(pt[B] for pt in r)>v+7.5+EPS:
                        l,h=section(r,lambda pt:v+7-pt[B])
                        todo.extend([(l,u,v),(h,u,v+7)]);continue
                    vert=[lift(pt) for pt in r[::sig]]
                    st=[(pt[a]-u,pt[b]-v) for pt in vert]
                    if key=='safe':st=[(4.5+(pt[0]+5.5)*2.55,3.75+(pt[1]-1.4)*2.55) for pt in vert]
                    emit(obj,key,vert,st)
    return geom
if __name__=='__main__':
    g=build()
    print({k:sum(len(v)-2 for v,_ in a) for k,a in g.items() if k.startswith('room')})
    print('tri',sum(len(v)-2 for a in g.values() for v,_ in a))

def conform(shapes):
    """Split long edges at all contact vertices. Triangulate convex cut faces without losing collinear points."""
    import numpy as np
    keys={k for item in shapes.values() for poly,uv in item for k in poly}
    pts=np.asarray(sorted(keys))
    meshes=collections.defaultdict(list)
    from functools import lru_cache
    @lru_cache(None)
    def splits(a,b):
        A=np.array(a);D=np.array(b)-A
        ax=np.argmax(abs(D))
        assert abs(D[ax])>0
        t=(pts[:,ax]-A[ax])/D[ax]
        ok=(t>1e-6)&(t<1-1e-6)
        for j in range(3):
            if j!=ax:ok&=abs(pts[:,j]-(A[j]+t*D[j]))<1.1e-6
        return sorted((float(t[i]),tuple(pts[i])) for i in np.flatnonzero(ok))
    for obj,faces in shapes.items():
        for poly,uv in faces:
            verts=[];tex=[]
            for j,p in enumerate(poly):
                verts.append(poly[j-1]);tex.append(uv[j-1])
                for t,k in splits(poly[j-1],p):
                    verts.append(k);tex.append(tuple(a+(b-a)*t for a,b in zip(uv[j-1],uv[j])))
            if len(verts)==len(poly):
                meshes[obj].append((poly,uv));continue
            # Resolve T junctions on the dominant planar projection
            arr=np.array(verts)
            normal=np.cross(arr,np.roll(arr,-1,axis=0)).sum(axis=0)
            ax=int(np.argmax(abs(normal)))
            ij=((ax+1)%3,(ax+2)%3)
            sign=1 if normal[ax]>0 else -1
            def measure(a,b,c):
                x,y=ij
                return ((b[x]-a[x])*(c[y]-a[y])-(b[y]-a[y])*(c[x]-a[x]))*sign
            while len(verts)>3:
                ears=[]
                for i,b in enumerate(verts):
                    a,c=verts[i-1],verts[(i+1)%len(verts)]
                    area=measure(a,b,c)
                    if area<1e-7:continue
                    if not any(measure(a,c,d)>1.e-7 for d in verts):continue
                    ears.append((area/(math.dist(a,b)**2+math.dist(b,c)**2+math.dist(a,c)**2),i))
                assert ears,(obj,verts)
                i=max(ears)[1];idx=(i-1,i,(i+1)%len(verts))
                meshes[obj].append(([verts[j] for j in idx],[tex[j] for j in idx]))
                verts.pop(i);tex.pop(i)
            meshes[obj].append((verts,tex))
    return meshes
