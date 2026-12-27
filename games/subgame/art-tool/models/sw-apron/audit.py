from engine import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def bv(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def test(M,P,R,names,t,D):
    for mask in range(16):
        a=[(m.p,m.f) if mask>>i&1 else (old[i]['p'],old[i]['f'])for i,m in enumerate(M)]
        trees=[bv(*q)for q in a]
        for i in [0,2,3]:
            ids=trees[1].overlap(trees[i])
            d=min(min(trees[1].find_nearest(p)[-1] for p in a[i][0]),min(trees[i].find_nearest(p)[-1] for p in a[1][0]))
            if "study" not in sys.argv:assert not ids
            if "study" not in sys.argv and (mask&2 or mask>>i&1):assert d>10
            if mask==15 or mask==2:
                for v,f,w,p2,sidecode in [(*a[i],trees[1],a[1][0],0),(*a[1],trees[i],a[i][0],1)]:
                    for q in v:
                        pt,_,_,ds=w.find_nearest(q)
                        if ds<10:print('proximity',mask,i,sidecode,q.round(1),np.array(pt).round(1),round(ds,2))
            print('join' ,mask,i,len(ids),round(d,1),Counter((M[1].tags[b] if mask&2 else 'old',M[i].tags[c] if mask>>i&1 else 'old')for b,c in ids).most_common(4))
    for m in M:
        hits=bv(m.p,m.f).overlap(bv(m.p,m.f))
        h=Counter((m.tags[i],m.tags[j])for i,j in hits if i<j and not set(m.f[i])&set(m.f[j]))
        if "study" not in sys.argv:assert not h
        for i,j in hits:
            if i<j and not set(m.f[i])&set(m.f[j]):print("cross",m.tags[i],m.tags[j],m.p[m.f[i]].mean(0).round(1),m.p[m.f[j]].mean(0).round(1))
        print('self',m.name,h.most_common(16))
    b=M[1]
    T=b.tags.astype('U')
    sleeve=np.char.startswith(T,'sleeve')|np.char.startswith(T,'welt')
    trunk=(~sleeve)&(~np.char.startswith(T,'knot'))&(~np.char.startswith(T,'loop'))
    lower=trunk&(b.p[b.f].mean(1)[:,2]<1070)
    upper=trunk&~lower
    f,p=flask()
    W=np.zeros((len(f),len(allbones)));W[:,allbones.index('skirtB')]=1
    F=transform(D,f,W)
    # Whole-mesh contacts via triangle BVHs. Estimate penetration into closed
    # parts with signed closest samples across the contacting surface.
    data=[]
    def depth(s1,s2,i,common=False,solid=False):
        q1,f1,b1=s1;q2,f2,b2=s2
        hits=b1.overlap(b2)
        if common:hits=[(a,b) for a,b in hits if not set(f1[a])&set(f2[b])]
        if not hits:return 0.
        h=np.array(hits)
        unique=np.unique(f1[h[:,0]])
        samples=q1[unique].tolist()
        if not common:samples+=q1[f1[np.unique(h[:,0])]].mean(1).tolist()
        worst=.01
        for ik,q in enumerate(samples):
            pt,no,_,d=b2.find_nearest(q)
            if d<=worst or (Vector(q)-pt).dot(no)>=0:continue
            if solid:
                # The trousers are open only at the waist. Confirm the nearest
                # signed distance using first outward crossings in 5 directions.
                exits=0
                for vec in [(1,.03,.02),(-1,.05,-.01),(.1,-1,.03),(.04,1,.03),(.02,-.06,-1)]:
                    _,outward,_,_=b2.ray_cast(q,vec)
                    if outward is not None and outward.dot(Vector(vec))>0:exits+=1
                if exits<3:continue
            elif abs((Vector(q)-pt).dot(no))<.54*d:continue
            worst=d
            if d>10 and s1 is not grp[7] and s1 is not grp[0]:
                vi=unique[ik] if ik<len(unique) else f1[np.unique(h[:,0])[ik-len(unique)]][0]
                data.append([i,next(a for a in range(len(grp)) if grp[a] is s1),next(a for a in range(len(grp)) if grp[a] is s2),vi,d,*q,*pt])
        return worst
    armreg=sleeve&(np.abs(b.p[b.f,0].mean(1))>205)
    defs=[(P[0],M[0].f),(P[1],b.f[upper]),(P[1],b.f[lower]),(P[1],b.f[armreg]),(P[2],M[2].f),(P[3],M[3].f),(F,p),(P[1],b.f[sleeve]),(P[1],b.f[trunk])]
    # measure apron against the legs, cuffs / upper arms against trunk, shoulders against head, apron against flask
    pairs=[(2,5),(4,1),(3,1),(7,0),(8,6),(1,0),(4,0),(4,2),(3,2),(4,6),(5,6),(7,6)]
    labels=['board_leg','fore_trunk','upper_trunk','shoulder_head','trunk_flask','yoke_head','cuff_head','cuff_lap','sleeve_lap','cuff_flask','legs_flask','sleeve_flask']
    for prefix in [('cuff','lip'),('fist','digits')]:
        use=np.logical_or.reduce([np.char.startswith(M[2].tags,u)for u in prefix])
        defs.append((P[2],M[2].f[use]))
    pairs.extend([(9,6),(10,6)])
    labels.extend(['leather_flask','fist_flask'])
    palm=bv(old[2]['p'],old[2]['f'])
    left=np.unique(M[2].f[M[2].tags=='cuffL'])
    clearance=max(palm.find_nearest(M[2].p[j])[-1] for j in left)
    print('max left cuff distance to original',clearance)
    rows=[]
    tab=open('tmp/fit.csv','w');print('clip','frame',*labels,'stretch',sep=',',file=tab)
    from gc import disable,enable
    disable()
    face_lists=[faces.tolist() for A,faces in defs]
    for i in range(len(D)):
        cloud={id(m):m[i].tolist() for m in [*P,F]}
        grp=[(A[i],faces,BVHTree.FromPolygons(cloud[id(A)],indices,all_triangles=True))
              for (A,faces),indices in zip(defs,face_lists)]
        vals=[depth(grp[a],grp[c],i,a==3,c in (5,6)) for a,c in pairs]
        rows.append(vals)
        print(names[i],round(t[i],3),*np.round(vals,3),round(max(v[i]for v in R),5),sep=',',file=tab)
    enable()
    tab.close()
    np.save("tmp/sites.npy",np.array(data))
    np.savez("tmp/posed.npz",p=b.p,w=b.w,f=b.f,t=b.tags)
    rows=np.array(rows)
    for label,q in zip(labels,rows.T):
        print(label,'contacts',sum(q>0),'over 20',sum(q>20),[(names[k],round(t[k]),round(q[k],1)) for k in np.argsort(-q)[:4]])
    for k in ['ready','run','roll','heavy','drink','down','sit-down','climb','great-heavy','maul-heavy','pole-walk','guard','die']:
        print(k,rows[np.array(names)==k].max(0).round(1))
