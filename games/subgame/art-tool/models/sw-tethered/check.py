from verify import File,report
from moves import *
from publish import deformed
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter

def data(m,P):
    tr=BVHTree.FromPolygons(P.tolist(),m.FT.tolist(),all_triangles=True)
    return tr
def overlaps(a,ta,b,tb):
    return [(i,j) for i,j in ta.overlap(tb) if a!=b or (i<j and not set(a.FT[i])&set(b.FT[j]))]
def inspect(ms,bind):
    report();file=File()
    indices=[]
    for m,(pts,w,F) in zip(ms,file.meshes):
        P=pts[:,[0,2,1]]
        ref=bind.skin(m)[m.ids]
        ix=np.argmin(np.sum((P[None,:,:]-ref[:,None,:])**2,axis=2),axis=1)
        assert abs(P[ix]-ref).max()<.00001
        indices.append(ix)
        m.normals=np.array([p.normal[:] for p in m.ob.data.vertices])*[1,-1,1]
        m.near=[]
        tree=data(m,ref)
        adj=[set() for a in ref]
        for fi in m.FT:
            for i in fi:adj[i].update(fi)
        for i,p in enumerate(ref):
            for co,n,j,d in tree.find_nearest_range(p,.006):
                if set(m.FT[j])&adj[i] or np.dot(-np.array(n),m.normals[i])<.65:continue
                m.near.append((i,j,d))
        print('near',m.ob.name,len(m.near),[(m.ids[i],m.ids[m.FT[j]],round(d,4)) for i,j,d in m.near[:4]])
    spacing(ms,bind)
    a,b=ms
    def frame(P,Q):
        ta=data(a,P);tb=data(b,Q)
        return ([('body',i,j) for i,j in overlaps(a,ta,a,ta)]+[('stone',i,j) for i,j in overlaps(b,tb,b,tb)]+[('pair',i,j) for i,j in overlaps(a,ta,b,tb)])
    def describe(hits):
        r=Counter();info={}
        for what,i,j in hits:
            m=a if what!='stone' else b
            p=b if what!='body' else a
            tag=(str(m.tagsT[i]),str(p.tagsT[j]))
            r[tag]+=1
            info[tag]=(m.ids[m.FT[i]].tolist(),p.ids[p.FT[j]].tolist())
        return r,info
    def pose(n,i):
        points,bones=file.pose(n,i)
        return [p[ix] for p,ix in zip(points,indices)]
    print('REST',describe(frame(*pose(None,None))))
    sole=b.P[:b.rock]
    for n,(times,anim) in file.clips.items():
        bad=[];cases={};counts=Counter();max_error=0;cord=[]
        for i,t in enumerate(times):
            P,Q=pose(n,i)
            hits=frame(P,Q)
            if hits:
                bad.append(i);r,s=describe(hits);counts.update(r);cases.update(s)
            if i%7==0:
                f=motion(n,t*30,sole)
                max_error=max(max_error,abs(deformed(a,f,bind)[a.ids]-P).max(),abs(deformed(b,f,bind)[b.ids]-Q).max())
            line=np.vstack((Q[b.ids>=b.cord].reshape(6,6,3).mean(1),Q[np.isin(b.ids,[49,73])].mean(0)))
            cord.append(np.linalg.norm(np.diff(line,axis=0),axis=1).sum())
        print(n,'bad frames',len(bad),bad[:8],counts,cases,'max error',max_error,'free cord',min(cord),max(cord))
    for i in range(5):
        f=trial(i,sole)
        print('trial',i,describe(frame(deformed(a,f,bind)[a.ids],deformed(b,f,bind)[b.ids])))

def spacing(ms,bind):
    for m,t in [ms,ms[::-1]]:
        P=bind.skin(m)[m.ids]
        Q=bind.skin(t)[t.ids]
        tree=data(t,Q);near=[]
        for i,p in enumerate(P):
            for co,n,j,d in tree.find_nearest_range(p,.006):
                if np.dot(-np.array(n),m.normals[i])>.65:
                    near.append((m.ids[i],t.ids[t.FT[j]],d))
        print('Opposite mesh',len(near),near[:4])
        faces=m.FT
        minlen=np.linalg.norm(P[faces]-P[faces[:,[1,2,0]]],axis=2).min()
        print('Minimum rest edge',m.ob.name,minlen)
