"""Reclaim the facial budget from nearly straight sections of existing loops.
Work after shading to keep the original smooth cage and AO for the bake.
No UV seam, knit, finger, sole contact, facial or joint boundary is dissolved.
"""
def reduce_loops():
    incident=collections.defaultdict(list)
    for i,f in enumerate(F):
        for k in f:incident[k].append(i)
    # The centre of a regular 3 x 3 patch can be sampled along either
    # meridian. Measure the error at the old UV, including the skin gradient.
    pool=[]
    for k,fs in incident.items():
        tag=regions[fs[0]]
        if tag.split('.')[0] not in ('arm','torso','leg','tail','nape','ear','cap'):continue
        if len(fs)!=4 or any(regions[i]!=tag or len(F[i])!=4 for i in fs):continue
        uv={a:st for i in fs for a,st in zip(F[i],U[i])}
        if len(uv)!=9 or min(V[a][2] for a in uv)<1:continue
        if any(uv[a]!=st for i in fs for a,st in zip(F[i],U[i])):continue
        for axis in (0,1):
            s,t=(sorted(set(q[c] for q in uv.values())) for c in (axis,1-axis))
            if len(s)!=3 or len(t)!=3:continue
            g={(s.index(q[axis]),t.index(q[1-axis])):a for a,q in uv.items()}
            if g.get((1,1))!=k or len(g)!=9:continue
            a,b=g[1,0],g[1,2]
            factor=(t[1]-t[0])/(t[2]-t[0])
            error=P(a).lerp(P(b),factor)-P(k)
            normal=Vector(N[k])
            side=abs(error.dot(normal))
            mismatch=sum(abs(W[k].get(n,0)-blend(W[a].get(n,0),W[b].get(n,0),factor))
                for n in W[k].keys()|W[a].keys()|W[b].keys())
            cost=side+.24*error.length+3.5*mismatch
            # Reconnect each half strip to the retained transverse loops.
            faces=[]
            for j in (0,2):
                l,m,h=[g[j,r] for r in range(3)]
                faces.extend(([a,l,m],[a,m,b],[b,m,h]))
            if not all(min((P(y)-P(x)).length for x,y in zip(tr,tr[1:]+tr[:1]))>2 for tr in faces):continue
            orient=[]
            for ids in faces:
                i,j,l=ids
                cross=(P(j)-P(i)).cross(P(l)-P(i))
                if cross.dot(normal)<0:ids.reverse()
                orient.append(abs(cross.normalized().dot(normal)))
            if min(orient)>.90:
                pool.append((cost,k,axis,tag,fs,uv,faces,side,error.length,mismatch))
    goal=(len(tri)-5500)//2
    replaced=set()
    fresh=[]
    stats=[]
    for cost,k,axis,tag,fs,uv,faces,side,err,mm in sorted(pool):
        if not replaced.isdisjoint(fs):continue
        replaced.update(fs)
        for f in faces:fresh.append((tag,f,[chart(tag,uv[a]) for a in f]))
        stats.append((tag,side,err,mm))
        if len(stats)==goal:break
    assert len(stats)==goal
    print('reclaimed',collections.Counter(n for n,*_ in stats))
    print('max normal, point, skin delta',np.max([s for n,*s in stats],axis=0))
    # The order in tri follows the face indices and their in-face triangles.
    result=[];idx=0
    for i,f in enumerate(F):
        end=idx+len(f)-2
        if i not in replaced:result.extend(tri[idx:end])
        idx=end
    tri[:]=result+fresh
    print('final triangle count',len(tri))
reduce_loops()
