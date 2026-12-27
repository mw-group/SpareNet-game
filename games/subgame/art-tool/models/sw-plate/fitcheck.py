from core import *
from mathutils.bvhtree import BVHTree
from collections import Counter
def tree(p,f):return BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True)
def flask(index=0):
 f=File('refs/flask.glb').mesh(index)
 M=np.linalg.inv(hero.ibm[bones.index('skirtB')])
 p=(f['POSITION']@quat(np.array([sin(radians(88)),0,0,cos(radians(88))])).T+[.125,.0789,.0526])@M[:3,:3].T*1000+M[:3,3]*1000
 return p,f['f']
def rest(M,T=None,detail=False):
 def info(i):
    if i<4:
        m=M[i];p,w,f=m.p,m.w,m.f
    else:p,w,f=old(i-4)
    if T is not None:p=skin(p,w,T)[:,:,0]
    return p,f,tree(p,f)
 data=[info(i) for i in range(8)]
 p,f=flask();data.append((p,f,tree(p,f)))
 def names(i,fs):return sorted(set(M[i].label[list(fs)].tolist())) if i<4 else []
 for i,j in [(i,i) for i in range(4)]+[(i,j) for i in [1,5] for j in [0,2,3,4,6,7,8] if (i==1 or j<=3) and (j<8 or T is None)]:
    p,f,t=data[i];q,g,u=data[j]
    hit=t.overlap(u)
    if i==j:hit=[(a,b) for a,b in hit if a<b and not set(f[a])&set(g[b])]
    print(i,j,'overlaps',len(hit),end=' ')
    if hit:
        a,b=zip(*hit); print(names(i,a),names(j,b),end=' ')
        if detail and i<4:
            ind=np.unique(f[list(a)])
            if i==1:print([M[i].fields[k] for k in ind[:32]],end=' ')
            else:print(ind[:20],end=' ')
    if i!=j:
        d=[u.find_nearest(x)[-1] for x in p]
        e=[t.find_nearest(x)[-1] for x in q]
        print('closest',round(min(*d,*e),2),sum(a<6 for a in d+e),end=' ')
        if detail:print(np.int32(p[np.argmin(d)]),np.int32(q[np.argmin(e)]),end=' ')
    print()

def audit(M,write=False,quiet=False,sequence=None):
    import csv
    # Triangle crossing followed by signed, closest-surface distance at the
    # crossing triangles' vertices and centroids. No distance across open hems.
    b=M[1]
    def faces(m,tags):return m.f[[a.rstrip('LR-1') in tags for a in m.label]]
    sets={'chest':faces(b,['bib','breast','belly','neck','belt','lap']),'shoulder':faces(b,['slab','yokefold','sleeve','gusset']),'slabs':faces(b,['slab']),'sleeves':faces(b,['sleeve'])}
    sets['chest']=sets['chest'][b.p[sets['chest'],1].mean(1)>1013]
    # Also sample the upper sleeve against the breast, excluding the common armhole
    # only where faces share vertices.
    def depth(P,f,Q,g,identical=False):
        t=tree(P,f);u=tree(Q,g)
        hits=t.overlap(u)
        if identical:hits=[(i,j) for i,j in hits if not set(f[i])&set(g[j])]
        if not hits:return 0,-1,-1
        a,d=zip(*hits)
        def inside(P,f,t):
            ix=np.unique(f)
            pts=np.concatenate([P[ix],P[f].mean(1)])
            mx=0;idx=-1
            for j,pt in enumerate(pts):
                c,n,k,dist=t.find_nearest(pt)
                if dist>mx and n.dot(c-__import__('mathutils').Vector(pt))>0:
                    mx=dist;idx=ix[j] if j<len(ix) else f[j-len(ix)][0]
            return mx,int(idx)
        # Measure across each crossing into the breast or into the cap.
        val,id0=inside(Q,g[np.unique(d)],t)
        return val,id0,len(hits)
    # For the legs also check the vertices and centroids entirely submerged
    # between crossing triangles. Use an outward temporary cap on the pants
    # opening and confirm inside/outside by the signed solid angle.
    from winding import winding
    legfaces=np.vstack((M[3].f, [[0,j,j+1] for j in range(1,19)]))
    coatfaces=faces(b,['hip','web','hem','belt','lap','belly'])
    coatfaces=coatfaces[b.p[coatfaces,1].mean(1)<1240]
    outer=np.unique(coatfaces)
    liner=faces(b,['lining'])
    def coat_depth(leg,coat,coatfaces=coatfaces,outer=outer):
        closed=tree(leg,legfaces)
        points=np.concatenate((coat[outer],coat[coatfaces].mean(1)))
        possible=np.all((points>=leg.min(0))&(points<=leg.max(0)),axis=1)
        mx=0;idx=-1
        for i in np.where(possible)[0]:
            pt=points[i]
            c,n,k,d=closed.find_nearest(pt)
            if d>mx and n.dot(c-__import__('mathutils').Vector(pt))>0 and winding(leg,legfaces,pt)>.5:
                mx=d;idx=int(outer[i] if i<len(outer) else coatfaces[i-len(outer),0])
        return mx,idx,0
    def edges(m,which):
        f=faces(m,which) if which else m.f
        ed=np.unique(np.sort(np.concatenate([f[:,[j,(j+1)%3]] for j in range(3)]),1),axis=0)
        return ed,np.linalg.norm(m.p[ed[:,0]]-m.p[ed[:,1]],axis=1)
    lead=[edges(m,k) for m,k in zip(M,[['tile','crown','jaw','nape'],['bib','breast','belly','hip','hem','slab','sleeve'],['elbow','shell'],['shin','knee']])]
    allE=[edges(m,None) for m in M]
    def stretch(P,E):
        vals=[]
        for p,(e,l) in zip(P,E):
            r=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)/l
            vals.append((100*(r.max()-1),e[r.argmax()].tolist()))
        return vals
    out=[];debug=[]
    if sequence is None:sequence=[(name,np.linspace(0,duration(name),8)) for name in clips]
    for name,frames in sequence:
        for frame in frames:
            T=pose(name,frame)
            P=[skin(m.p,m.w,T)[:,:,0] for m in M];head,coat,arm,leg=P
            H=[coat_depth(leg,coat),depth(coat,sets['chest'],arm,M[2].f),depth(head,M[0].f,coat,sets['slabs']),depth(coat,sets['chest'],coat,sets['sleeves'],True)]
            S=stretch(P,lead);G=stretch(P,allE)
            out.append([name,frame,*[v[0] for v in H],*[v[0] for v in S],max(v[0] for v in G),coat_depth(leg,coat,liner,np.unique(liner))[0]])
            debug.append((H,S,G))
        if not quiet:print(name, np.round(np.max([row[2:] for row in out[-8:]],0),1),flush=True)
    cols=['clip','frame30','leg_mm','arm_mm','cap_mm','upper_arm_mm','cap_pct','body_pct','arms_pct','legs_pct','all_edges_pct','lining_mm']
    if write:
        with open('tmp/motion.csv' if write==True else write,'w') as csvfile:
            wr=csv.writer(csvfile);wr.writerow(cols);wr.writerows([[a[0]]+[round(x,3) for x in a[1:]] for a in out])
    stats=np.array([r[2:] for r in out])
    if not quiet:
        for j,key in enumerate(cols[2:]):
            for i in np.argsort(-stats[:,j])[:3]:
                d=debug[i]
                if j==9:idx=[]
                elif j==8:idx=max(d[2])[1]
                elif j>=4:idx=d[1][j-4][1]
                else:idx=[d[0][j][1]]
                print(key,out[i][0],round(out[i][1],2),round(stats[i,j],2),idx,[b.fields.get(v) for v in idx] if j in [0,2,3,5,8] else '')
    return stats

def carry(M):
    m=M[1]
    p,f=flask(0)
    t=tree(p,f)
    bad=[];allhits=[]
    for name in clips:
        for time in np.linspace(0,duration(name),8):
            T=pose(name,time)
            P=skin(m.p,m.w,np.linalg.inv(T[bones.index('skirtB')])@T)[:,:,0]
            u=tree(P,m.f)
            hits=u.overlap(t)
            if hits:
                d=[]
                for j in np.unique(m.f[[a for a,b in hits]]):
                    q,n,idx,depth=t.find_nearest(P[j])
                    if n.dot(q-__import__('mathutils').Vector(P[j]))>0:d.append((depth,m.fields[j]))
                for j in np.unique(f[[b for a,b in hits]]):
                    q,n,idx,depth=u.find_nearest(p[j])
                    if n.dot(q-__import__('mathutils').Vector(p[j]))>0:d.append((depth,m.fields[m.f[idx,0]]))
                bad.append((name,round(time,2),len(hits),max(d,default=(0,None))))
                allhits+=[m.fields[j] for j in np.unique(m.f[[a for a,b in hits]])]
    print('Flask contacts',len(bad),sorted(bad,key=lambda q:-q[-1][0])[:10],Counter(allhits).most_common(12))
    return bad

def extended(M):
    """Also test every other take in the game, and the exact reported times."""
    seq=[(a['name'],np.linspace(0,duration(a['name']),8)) for a in game.g['animations']]
    seq+=[(n,[duration(n)*u]) for n,u in [('hurt-big',.154),('shears-heavy',.051)]]
    seq+=[('hurt-big',[15.4]),('shears-heavy',[5.1])]
    stats=audit(M,'tmp/all-motions.csv',True,seq)
    names=[(name,float(round(t/duration(name),4))) for name,frames in seq for t in frames]
    print('Expanded scan',len(names),'moments. Specific checks',stats[-4:].round(2))
    for i in (0,1,2,3,4,5,6,7,9):
        print(i,[(names[k],float(round(stats[k,i],2))) for k in np.argsort(-stats[:,i])[:4]])
    return stats
