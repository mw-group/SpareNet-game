# Extra loops where the projected outline would otherwise show corners.
# Split both sides of an edge at once, interpolating the two charts separately.
def polish():
    global paintP,P
    from mathutils.kdtree import KDTree
    # spread any finger clefts that closed during relaxation
    for _ in range(5):
        kd=KDTree(len(used))
        for i in used:kd.insert(P[i],i)
        kd.balance()
        for i in used:
            for p,k,d in kd.find_range(P[i],8):
                if i>=k:continue
                sep=Vector(P[i]-P[k]).normalized()
                motion=np.array(sep)*(8.1-d)*.5
                P[i]+=motion;P[k]-=motion
    V[:]=[tuple(x) for x in P]
    def quality(k,e):
        a,b=k
        tag=patches[F[e[0][0]][0]][2]
        gain={'hoof':1.29,'arm':1.2,'coat':1.26,'bang':1.6,'face':1.1,'mane':1.38,'ear':1.27,'puff':.89,'tail':1.28,'scarf':.92,'band':1}.get(tag,0)
        delta=P[b]-P[a]
        d=np.linalg.norm(delta)
        if any(np.min(np.linalg.norm(P[I[t]]-P[np.roll(I[t],1)],axis=1))<23 for t,r in e):return 0
        if d<42 or (tag=="hoof" and min(P[a,2],P[b,2])<54):return 0
        if tag=='face' and abs(P[a,0])<190 and abs(P[b,0])<190 and P[a,2]>900:return 0
        dot=(N[b]-N[a]).dot(delta)
        if dot<0 or dot>d*1.55:return 0
        if any(min(np.linalg.norm(P[i]-(P[a]+P[b])*.5) for i in I[t])<19 for t,r in e):return 0
        return min(d,92)**.75*min(dot/d,1.15)*gain
    weights={k:quality(k,e) for k,e in edges.items()}
    extra=[]
    for a,b in sorted(edges,key=weights.get,reverse=True)[:380]:
        if weights[a,b]<=0:break
        e=edges[a,b]
        norm=N[a]+N[b];norm/=max(np.linalg.norm(norm),.01)
        delta=P[b]-P[a]
        q=(N[b]-N[a]).dot(delta)
        h=min(q*.092,6.7)
        mid=(P[a]+P[b])*.5+h*norm
        r=point(mid,mix(W[a],W[b],.5))
        extra.append(.5*(paintP[a]+paintP[b]))
        # At most two earlier splits per source triangle.
        for t,o in e:
            if not (a in F[t][1] and b in F[t][1]):
                t=next(i for i in range(len(F)-1,-1,-1) if a in F[i][1] and b in F[i][1])
            n,f,uv=F[t]
            j=next(i for i in range(3) if f[i] not in (a,b))
            i=(j+1)%3;k=(j+2)%3
            md=tuple(.5*(np.array(uv[i])+uv[k]))
            F[t]=n,(f[i],r,f[j]),(uv[i],md,uv[j])
            F.append((n,(r,f[k],f[j]),(md,uv[k],uv[j])))
    paintP=np.vstack([paintP,extra])
    P=np.array(V)
polish()
