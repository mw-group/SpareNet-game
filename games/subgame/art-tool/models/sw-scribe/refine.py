"""Reduce the accepted cage at existing points, preserving its fitted weights and UVs."""
from meshwork import *
from collections import Counter

def det(t):
    a=t[:,1]-t[:,0]
    b=t[:,2]-t[:,0]
    return a[:,0]*b[:,1]-a[:,1]*b[:,0]

def cross(t):
    return np.cross(t[...,1,:]-t[...,0,:],t[...,2,:]-t[...,0,:])

def importance(k,u,v,x,y,z):
    # Relative penalties for losing a point. Never remove a point on the
    # portrait, ear, knuckles, fingertips, paper, brush, or a joint seam at a hand.
    if k=='hair' and y>60 and v>.45:return 3.3
    if k=='hair':return .98 if .1<u<.9 else 1.8
    if k=='top':return .45
    if k=='bun_b' and min(u,1-u,v,1-v)<.01:return np.inf
    if k=='bun' and v==0 and u in [0,.25,.5,.75]:return np.inf
    if k.startswith('bun'):return .12 if v==0 or v==1 or k=='bun_b' else 1.3
    if k.startswith('lock'):return 20 if v<.34 else np.inf
    if k.startswith('feet'):return .23 if v>=.81 else 1.25
    if k.startswith('sole'):return .18
    if k.startswith('sleeve') and .68<v<.89 and z<495:return np.inf
    if k.startswith('sleeve') and .68<v<.89 and abs(u-.5)<.36:return 3
    if k.startswith('sleeve'):return .24 if abs(u-.5)>.29 else (.62 if v>.89 else 1.35)
    if k.startswith('wrist'):return 1.3
    if k=='throat':return 1.15
    if k=='cowl':return .52 if y>-20 else 1.7
    if k=='robe':return .46 if y>0 else .94
    if k=='sash':return .59
    if k=='skirts':
        if v==.035:return np.inf
        if v<=.04:return 1.05 if y< -265 else .52
        if y> -60:return .25
        return .69 if abs(x)>142 else .52
    if k=='train':return np.inf if u in [0,1] or v==1 else 1
    if k=='tie' or k.startswith('strings'):return np.inf if u in [0,1] else .98
    return np.inf

def reduce_body(m,budget):
    # The short rear wisp lies under the newly tucked lock. Drop its
    # remaining stub and spend the saved faces on turning folds instead.
    keep=np.array(m.tag)!='lock5'
    T=m.T[keep]
    U=m.uv[keep]
    tags=np.array(m.tag)[keep]
    n=len(m.V)
    cost=np.zeros(n)
    uv0=np.zeros((n,2))
    label=['']*n
    for ids,uv,k in zip(T,U,tags):
        for a,(u,v) in zip(ids,uv):
            cost[a]=max(cost[a],importance(k,u,v,*m.V[a]))
            if not label[a]:
                label[a]=str(k)
                uv0[a]=(u,v)
    # Evaluate the change to each incident plane during large bends as well
    # as at rest. Existing vertices are the only possible collapse targets.
    P=np.stack([m.V,m.bind[:,:3]]+[m.posed(pose(n,t)) for n,t in
        [('stay',0),('stay',92),('read',16),('read',44),('flinch',10),('talk',55)]])
    cost*=contour_cost(T,P)
    losses=Counter(lock5=int((~keep).sum()))
    while len(T)>budget:
        edges,mult=np.unique(np.sort(np.concatenate([T[:,[j,(j+1)%3]] for j in range(3)]),axis=1),axis=0,return_counts=True)
        boundary=set(edges[mult!=2].ravel())
        edges=np.vstack([edges,edges[:,::-1]])
        a,b=edges[np.isfinite(cost[edges[:,0]])].T
        stars=[set() for _ in range(n)]
        fans=[{} for _ in range(n)]
        coords=[set() for _ in range(n)]
        for i,(tri,us,k) in enumerate(zip(T,U,tags)):
            for p,w in zip(tri,us):
                stars[p].update(tri)
                key=(k,*w)
                fans[p][i]=key
                coords[p].add(key)
        # Area-normalised quadric error, with a small tangential term to
        # avoid long slivers across the folds even on near-flat surfaces.
        N=cross(P[:,T])
        norm=np.linalg.norm(N,axis=2)
        no=N/np.maximum(norm[:,:,None],1.e-8)
        Q=np.zeros((n,len(P),3,3))
        planes=(no[:,:,:,None]*no[:,:,None,:]).transpose(1,0,2,3)
        for j in range(3):np.add.at(Q,T[:,j],planes)
        D=(P[:,a]-P[:,b]).transpose(1,0,2)
        error=np.einsum('npi,npij,npj->np',D,Q[a],D)
        d2=(D*D).sum(2)
        score=(error.mean(1)+.23*error.max(1)+.027*d2.mean(1))*cost[a]
        du,dv=abs(uv0[a]-uv0[b]).T
        score*=1+1.7*((du>.025)&(dv>.027))
        # Restrict simplification across the bands at the elbow, ankle,
        # neckline and wrist to the direction of the ring.
        for i,p in enumerate(a):
            k=label[p]
            if k.startswith(('sleeve','wrist','throat')):
                if dv[i]>.04 and not (k.startswith('sleeve') and abs(uv0[p,0]-.5)>.27):
                    score[i]*=6
            if k.startswith('feet') and .15<uv0[p,1]<.6 and dv[i]>.06: score[i]*=6
            if k=='skirts' and uv0[p,1] in [0,.035,.415,.54] and dv[i]>.02:score[i]*=6
        taken=set();num=0
        active=np.ones(len(T),bool)
        for i in score.argsort(kind='stable'):
            p,r=a[i],b[i]
            if p in taken or r in taken:continue
            common=fans[p].keys() & fans[r].keys()
            if not common or len(common)>2 or len(stars[p]&stars[r])!=2+len(common):continue
            if p in boundary and len(common)!=1:continue
            if len(common)==1 and len(stars[p])<4:continue
            change={fans[p][h]:fans[r][h][1:] for h in common}
            if len(change)!=len(coords[p]):continue
            f=sorted(fans[p].keys()-common)
            if not f:continue
            t=T[f].copy()
            loc=t==p
            us=U[f].copy()
            us[loc]=[change[fans[p][j]] for j in f]
            ratio=det(us)/det(U[f])
            if ratio.min()<.12 or ratio.max()>7.5:continue
            t[loc]=r
            newN=cross(P[:,t])
            rel=np.linalg.norm(newN,axis=2)
            # No folds turned inside out by the operation.
            cosines=(newN*no[:,f]).sum(2)/np.maximum(1e-8,rel)
            if cosines[0].min()<.38 or cosines.min()<.04 or rel.min()<.6:continue
            if len(stars[r])+len(stars[p])-4>13:continue
            if len(T)-num-len(common)<budget:continue
            T[f]=t;U[f]=us
            for h in common:
                active[h]=False
                losses[str(tags[h])]+=1
            num+=len(common)
            taken.update(stars[p]|stars[r])
            if num>=80 or len(T)-num==budget:break
        if not num:break
        T=T[active];U=U[active];tags=tags[active]
    print('Edges reduced by region (triangles)',losses)
    inds,idx=np.unique(T,return_inverse=True)
    m.V=m.V[inds]
    m.W=[m.W[j] for j in inds]
    m.T=idx.reshape(-1,3)
    m.uv=U
    m.tag=list(tags)
    m.finish()
    m.N=normals(m,m.V)
    return inds

def seat_locks(m):
    """Roll the two side locks back into the hair above and behind the ears."""
    R=base['face'][:3,:3]
    origin=base['face'][:3,3]+vec(-2,-9,-9)
    done=set()
    for k,t,uv in zip(m.tag,m.T,m.uv):
        if not k.startswith('lock'):continue
        for j,(u,v) in zip(t,uv):
            if j in done:continue
            p=(m.V[j]-origin)@R
            if k=='lock0' and v==0 and .3<u<.7:
                p+=vec(-4,6,-6)
            if k=='lock1':
                if v==0 and (u==0 or u==1):p=vec(-3,-70,166)
                if v==.25 and u==0:p=vec(38,-80,158)
                if v==.5 and .1<u<.3:p=vec(76,-68,115)
                if v==.75:
                    if u==0:p=vec(72,-16,110)
                    elif u<.3:p=vec(82,-23,100)
                    elif u<.7:p=vec(77,-37,85)
                    else:p=vec(59,-18,100)
                if v==1:p=vec(54,47,90)
            if k=='lock2':
                if v==1:p=vec(-48,67,35)
                if v==0:p+=vec(3,-1,3)
                if .31<v<.35:
                    if u>.75:p=vec(-95,-14,98)
                    elif u>.55:p=vec(-89,-24,74)
                    elif u>.3:p=vec(-75,-26,78)
                    else:p=vec(-91,5,102)
                if .3<v<.6:p+=vec(0,2,8)
                if v>.6 and v<1:
                    if .2<u<.6:p=vec(-74,28,47)
                    elif .6<u<.8:p=vec(-84,35,64)
                    else:p+=vec(8,6,4)
            if k=='lock3':
                if v==0:p+=vec(-7,2,9)
                if v==.25:p+=vec(-5,1,5)
            m.V[j]=origin+p@R.T
            done.add(j)
    m.finish()

def contour_cost(T,P):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    # A vertex on a visible contour has a clear sightline on both sides.
    # Trace through the seated mesh at the two main eye levels.
    weight=np.zeros(len(P[0]))
    for V,views in [(P[2],[(0,7,6),(90,7,3),(-90,7,3),(180,7,3),(42,7,4),(-38,7,3),(0,23,8)]),
                    (P[0],[(0,7,3),(0,23,5),(70,10,2),(-65,9,2)])]:
        bvh=BVHTree.FromPolygons(V.tolist(),T.tolist(),all_triangles=True)
        for az,el,imp in views:
            d=Vector((rx(el)@rz(-az))[1])
            for j,v in enumerate(V):
                p=Vector(v)
                if bvh.ray_cast(p+.02*d,d)[0] is None and bvh.ray_cast(p-.02*d,-d)[0] is None:
                    weight[j]+=imp
    return 1+weight*6
