from mathutils.bvhtree import BVHTree
P=np.array(V)
# consistent normals using shared edge graph
edges=defaultdict(list)
for i,(_,f,_) in enumerate(F):
    for a,b in zip(f,f[1:]+f[:1]):edges[tuple(sorted((a,b)))].append((i,a<b))
print('edge use',Counter(len(e) for e in edges.values()))
nbr=defaultdict(list)
for k,e in edges.items():
    if len(e)==2:
        (a,r),(b,s)=e;nbr[a].append((b,r==s));nbr[b].append((a,r==s))
    else:print('bad edge',k,e,F[e[0][0]][0])
rev={};shells=0
for i in range(len(F)):
    if i in rev:continue
    shells+=1
    Q=[i];rev[i]=False
    for u in Q:
        for v,d in nbr[u]:
            if v not in rev:
                Q.append(v);rev[v]=rev[u]^d
            else:assert rev[v]==rev[u]^d
    vol=0
    for u in Q:
        a,b,c=P[list(F[u][1])]
        vol+=a.dot(np.cross(b,c))*(-1 if rev[u] else 1)
    for u in Q:
        if rev[u]^(vol<0):
            n,f,uv=F[u];F[u]=(n,f[::-1],uv[::-1])
I=np.array([f for _,f,_ in F],int)
U=np.array([uv for _,_,uv in F])
A,B,C=P[I].transpose(1,0,2)
def unit(v):
    return v/np.maximum(1.e-10,np.linalg.norm(v,axis=-1,keepdims=True))
FN=unit(np.cross(B-A,C-A))
N=np.zeros_like(P)
for k in range(3):
    d,e,f=np.roll(P[I],k,axis=1).transpose(1,0,2)
    np.add.at(N,I[:,(-k)%3],FN*np.arccos((unit(e-d)*unit(f-d)).sum(axis=1).clip(-1,1))[:,None])
N=unit(N)
used=sorted(set(I.ravel()))
def inter(X,detail=False):
    bvh=BVHTree.FromPolygons(X.tolist(),I.tolist(),all_triangles=True)
    hits=[(a,b) for a,b in bvh.overlap(bvh) if a<b and set(F[a][1]).isdisjoint(F[b][1])]
    if detail:
        print(len(hits),'self intersections',Counter((F[i][0],F[k][0]) for i,k in hits))
        for i,k in hits: print(i,k,F[i][0],F[k][0],X[I[i]].mean(axis=0).astype(int),X[I[k]].mean(axis=0).astype(int))
    return bvh,hits
bvh,hits=inter(P,'detail' in args)
print('rest',len(hits),Counter((F[i][0],F[k][0]) for i,k in hits))
for a,b in hits[:6]:print("Crossing",a,b,P[I[a]].astype(int).tolist(),P[I[b]].astype(int).tolist())
if 'detail' in args:sys.exit()
# texel density and packing, maxrects
def pack(scale,mode):
    rects=[(0,0,1024,1024)]
    out={}
    for key,(w,h,kind,tm) in sorted(patches.items(),key=lambda r:-(max(r[1][:2])**mode*(r[1][0]*r[1][1])**(1-mode))):
        w=round(w*scale)+12;h=round(h*scale)+12
        options=[]
        for x,y,a,b in rects:
            for dx,dy in ((w,h),(h,w)):
                if dx<=a and dy<=b:options.append((min(a-dx,b-dy),max(a-dx,b-dy),x,y,dx,dy))
        if not options:return None
        _,_,l,t,dx,dy=min(options)
        out[key]=(l+6,t+6,dx-12,dy-12,dx!=w)
        R=[]
        for x,y,a,b in rects:
            if l>=x+a or t>=y+b or l+dx<=x or t+dy<=y:R.append((x,y,a,b));continue
            if l>x:R.append((x,y,l-x,b))
            if t>y:R.append((x,y,a,t-y))
            if l+dx<x+a:R.append((l+dx,y,x+a-l-dx,b))
            if t+dy<y+b:R.append((x,t+dy,a,y+b-t-dy))
        rects=[r for r in set(R) if not any(r!=q and r[0]>=q[0] and r[1]>=q[1] and r[0]+r[2]<=q[0]+q[2] and r[1]+r[3]<=q[1]+q[3] for q in R)]
    return out
for scale in np.arange(1.15,.3,-.005):
    for mode in [1,.65,0,1.3]:
        layout=pack(scale,mode)
        if layout:break
    if layout:break
print("Atlas bounds",sum(w*h for x,y,w,h,t in layout.values())/1024**2)
UV=U.copy()
for i,(n,_,_) in enumerate(F):
    x,y,w,h,t=layout[n]
    UV[i]=(U[i,:,::-1] if t else U[i])*[w,h]+[x,y]
