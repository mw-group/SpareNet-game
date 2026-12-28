# Closest point penetration estimates between independent regions.
def region(n):
    if n[:3] in ('arm','thu','dig'):return 'hand'+n.split('.')[1][0]
    if n[:4]=='hoof':return 'leg'+n[-1]
    if n=='lock':return 'scarf'
    if n in ('face','under','smile','bang','mane','puff') or n.startswith('ear') or n=='band':return 'head'
    if n=='coat':return 'belly'
    return n
regions=np.array([region(n) for n,f,t in F])
groups={k:np.where(regions==k)[0] for k in sorted(set(regions))}
def contacts(X,hits,tree=None):
    pairs=set()
    for i,j in hits:
        a,b=regions[i],regions[j]
        if a!=b:pairs.add(tuple(sorted((str(a),str(b)))))
    if not pairs:return []
    tr={};out=[]
    for a,b in sorted(pairs):
        for p,q in [(a,b),(b,a)]:
            if q not in tr:
                tr[q]=BVHTree.FromPolygons(X.tolist(),I[groups[q]].tolist(),all_triangles=True)
            vs=np.unique(I[groups[p]].ravel())
            vq=np.unique(I[groups[q]].ravel())
            lower=X[vq].min(0);upper=X[vq].max(0)
            ids=vs[((X[vs]>=lower)&(X[vs]<=upper)).all(1)]
            for k in ids:
                hit,n,i,d=tr[q].find_nearest(X[k])
                if d<2 or d>130:continue
                if n.dot(Vector(X[k])-hit)>-.83*d:continue
                tri=I[groups[q][i]]
                pd=np.min(np.linalg.norm(P[tri]-P[k],axis=-1))
                if pd<d*1.45+42:continue
                if tree:
                    if d<7: continue
                    # Check that a point is genuinely inside a second sheet,
                    # using winding along rays in opposite directions.
                    depth=[]
                    for sign in (1,-1):
                        o=Vector(X[k]);di=Vector((sign*.52,.72*sign,.31*sign)).normalized()
                        num=0
                        for _ in range(16):
                            o,no,t0,dt=tree.ray_cast(o+di*.02,di)
                            if not no:break
                            num+=1 if no.dot(di)>0 else -1
                        depth.append(num)
                    if min(depth)<1:continue
                out.append((a,b,k,tri,d,n,hit))
    return out
