"""A single hand-stitched hedge surface. Landmark coordinates in centimetres.
Walk counter-clockwise along the skirt, then divide above it into three fans.
The outer leaf folds replace triangles of the fans and share their edges."""
import numpy as np
from pathlib import Path

def hedge(s,paint=True):
    # At the base the lower bulges turn back in to meet the turf.
    base=[(68,-6),(44,42),(-17,52),(-60,21),(-63,-29),(-11,-48),(51,-37),(68,-21)]
    # x, y, z, lookup depth in the leaf painting (0 is the sunlit edge).
    skirt=[
        (91,-7,21,74),(80,23,12,74),(53,36,14,85),(42,56,17,73),
        (20,66,29,74),(-8,67,22,74),(-35,51,16,82),(-47,32,20,91),
        (-66,28,12,74),(-84,4,14,74),(-88,-17,23,70),(-77,-39,17,79),
        (-55,-57,26,74),(-29,-62,24,74),(-6,-52,15,86),(27,-43,9,88),
        (47,-51,13,74),(77,-40,14,74)]
    edge=[
        (88,3,40,41),(78,24,41,41),(55,28,43,69),(52,51,54,46),
        (20,60,58,41),(-9,61,54,41),(-37,44,60,51),(-45,28,45,62),
        (-65,25,43,41),(-82,3,45,41),(-84,-19,41,50),(-75,-46,44,37),
        (-54,-52,54,41),(-28,-57,49,41),(-3,-46,49,73),(27,-45,48,73),
        (52,-53,39,48),(81,-33,37,45)]
    # Three lobes have different crown heights. The two shared saddles
    # form the undercut behind the small clumps.
    high=[
        (-37,6,62,50),(-20,-27,57,61), # 0,1 west fold
        (47,8,58,56),(46,-15,49,46),   # 2,3 east fold
        (-64,-16,64,22),(-45,-23,72,15),# 4,5 west crest
        (65,9,53,31),(60,-24,62,17),   # 6,7 east crest
        (-25,23,80,27),(6,43,88,15),(38,17,78,30),
        (27,-31,74,41),(-2,-32,77,41),(4,14,99,6)]
    V={}
    def point(p):
        i=s.pt(np.array(p[:3])*.01)
        V[i]=p[3]*.01
        return i
    foot=[point((*p,-14.9,100)) for p in base]
    L=[point(p) for p in skirt]
    H=[point(p) for p in edge]
    T=[point(p) for p in high]
    # The painted blossom lies over an exact crop of the birch tile.
    # Its edges set the light values for the adjoining painted leaves.
    flor={0,4,8,12}
    xa,xb=48.55/285,150.45/285
    ya,yb=188.9/257,106.7/257
    for j in flor:
        for k in (j,j+1):
            V[L[k]]=ya
            V[H[k]]=yb
    def panel(ids):
        # The surface is triangulated here. paintfolds.py unwraps it only
        # after the continuity of the folds and the blossoms is known.
        s.face(ids,'birch',[(0,V[i]) for i in ids])
    def flower(a,b,c,d):
        ids=[a,b,c,d]
        s.face(ids,'bloom',[(.015,.975),(.985,.975),(.985,.025),(.015,.025)])
    for j in range(18):
        k=(j+1)%18
        ids=[L[j],L[k],H[k],H[j]]
        if j in flor:flower(*ids)
        else:panel(ids)
    # Advance one loop at a time along the perimeter of the buried rim.
    shoulder=[xa,xb,.754,1.,1+xa,1+xb,1.77,2.,2+xa,2+xb,2.716,3.,3+xa,3+xb,3.786,4.,4.36,4.747,5+xa]
    root=[xa,1.,1+xb,2+xa,2.94,3.7,4.45,4.83,5+xa]
    i=j=0
    while i<8 or j<18:
        a=foot[i%8]
        b=L[j%18]
        if j==18 or (i<8 and root[i+1]<shoulder[j+1]):
            i+=1
            panel([a,foot[i%8],b])
        else:
            j+=1
            panel([a,L[j%18],b])
    # Each fan joins the common seam of its neighbour, no internal caps.
    def fan(pole,row):
        for a,b in zip(row,row[1:]):
            panel([a,b,pole])
    # West
    fan(T[4],[T[0],H[7],H[8],H[9],H[10]])
    fan(T[5],[H[10],H[11],H[12],H[13],H[14],T[1]])
    panel([T[0],T[4],T[5],T[1]])
    panel([T[4],H[10],T[5]])
    # East
    fan(T[7],[T[3],H[15],H[16],H[17],H[0]])
    fan(T[6],[H[0],H[1],H[2],T[2]])
    panel([H[0],T[6],T[7]])
    panel([T[2],T[3],T[7],T[6]])
    # High lobe
    S=H[2:8]+T[:2]+H[14:16]+[T[3],T[2]]
    R=[T[i] for i in [10,9,8,12,11]]
    for i,(a,b) in enumerate([(0,1),(1,4),(4,6),(6,8),(8,11)]):
        q=S[a:b+1];p=R[i];r=R[(i+1)%5]
        fan(p,q)
        panel([q[-1],r,p])
    panel([S[-1],S[0],R[0]])
    for i,p in enumerate(R):
        panel([p,R[(i+1)%5],T[13]])
    # Re-cut the shell at the broad outer leaves. Each point is a folded
    # tip with a dark underside joining directly onto the leaf bed.
    def remove(ids):
        idx=[i for i,f in enumerate(s.f) if set(f)<=set(ids)]
        assert len(idx)==len(ids)-2,(ids,idx)
        for i in idx[::-1]:
            s.f.pop(i)
            s.tags.pop(i)
            s.uv.pop(i)
    folds=[]
    def leaf(a,b,c,p,q=None):
        remove([a,b,c])
        tip=point(p)
        folds.append(tip)
        if q is None:
            panel([a,b,tip])
            panel([a,tip,c])
            panel([tip,b,c])
        else:
            bend=point(q)
            folds.append(bend)
            panel([a,b,tip])
            panel([a,tip,bend])
            panel([tip,b,bend])
            panel([a,bend,c])
            panel([bend,b,c])
    leaf(H[9],H[10],T[4],(-97.7,-10,47,30))
    leaf(H[11],H[12],T[5],(-67,-68.3,62,24))
    leaf(H[8],H[9],T[4],(-87,25,55,29),(-71,13,76,11))
    leaf(H[17],H[0],T[7],(105.4,-16,37,31),(89,-23,50,19))
    leaf(H[1],H[2],T[6],(75,27,67,17))
    leaf(H[5],H[6],T[9],(-34,72,75,21))
    leaf(H[3],H[4],T[9],(44,65,73,18))
    leaf(T[8],T[12],T[13],(-23,-11,86,23))
    leaf(T[11],T[10],T[13],(48,-12,92,14),(24,2,104.7,2))
    remove([T[11],T[12],H[14],H[15]])
    flower(H[14],H[15],T[11],T[12])
    # Redistribute the budget to the upper contour. Paired folds let
    # the broad tips turn up and over, like the rolled edges of leaves.
    def join(a,b,pos):
        s.p[b]=np.array(pos[:3])*.01
        V[b]=pos[3]*.01
        for i in range(len(s.f)-1,-1,-1):
            if a in s.f[i]:
                if b in s.f[i]:
                    s.f.pop(i);s.tags.pop(i);s.uv.pop(i)
                else:s.f[i]=tuple(b if j==a else j for j in s.f[i])
    join(L[2],L[3],(51,48,21,80))
    join(L[7],L[6],(-42,46,20,82))
    join(L[11],L[10],(-88,-25,24,74))
    join(L[15],L[14],(10,-51,18,84))
    join(L[16],L[17],(67,-45,18,77))
    def rib(a,b,pos):
        new=point(pos)
        idx=[i for i,f in enumerate(s.f) if a in f and b in f]
        assert len(idx)==2
        for i in idx[::-1]:
            f=s.f.pop(i);s.tags.pop(i);s.uv.pop(i)
            x,y=(a,b) if f[(f.index(a)+1)%3]==b else (b,a)
            z=next(j for j in f if j not in [a,b])
            panel([x,new,z])
            panel([new,y,z])
    rib(folds[9],T[13],(-14,-27,95,11))
    rib(folds[6],H[1],(84,28,55,29))
    rib(folds[2],folds[3],(-83,17,66,20))
    rib(folds[7],T[9],(-17,56,80,16))
    rib(folds[1],T[5],(-57,-46,72,12))
    if paint:
        xy=np.loadtxt(Path(__file__).with_name('revision')/'leaf-uv.txt').reshape(-1,3,2)
        s.uv=(xy/[1024,-1024]+[0,1]).tolist()
    return V
