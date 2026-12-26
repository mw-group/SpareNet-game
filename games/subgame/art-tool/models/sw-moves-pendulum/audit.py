from dance import *
from mathutils.bvhtree import BVHTree
from collections import defaultdict
from check import turn
def bend(f,a,b):
    A=f.rot(a)@rest[a][1];B=f.rot(b)@rest[b][1][:,0]
    return degrees(atan2(-A[:,1]@B,A[:,0]@B))
def shells(m):
    ps=np.unique(np.round(m['POSITION'],6),axis=0,return_inverse=True)[1].ravel()
    groups=[{i} for i in range(max(ps)+1)]
    for tri in ps[m['F']]:
        g=set.union(*(groups[j] for j in tri))
        for i in g:groups[i]=g
    return len(set(map(id,groups)))
def summarize(events):
    for k,ls in sorted(events.items()):
        print(k,' '.join('%.3f..%.3f'%(j[0],j[-1]) for j in np.split(ls,np.where(np.diff(ls)>.024)[0]+1)))
def run(a,final):
    m,w=a.mesh
    tags=np.array(a.names)[m['W'][m['F']].mean(1).argmax(1)]
    hh=Asset('refs/sw-pendulum.glb').mesh[0]['POSITION'][:,1]
    rel=hh[w['F']].mean(1)
    print('shells',shells(m),shells(w))
    rows=[]
    for clip,(ts,data) in a.clips.items():
        n=clip[9:]
        ts=np.unique(np.round(np.r_[ts,np.arange(0,clips[n],1/120)],6))
        fs=[a.pose(clip,t) for t in ts]
        full=[a.pose(clip,t) for t in np.arange(0,clips[n]+.000001,1/30)]
        turns=[(*turn(x,y),round((i+1)/30,3)) for i,(x,y) in enumerate(zip(full,full[1:]))]
        bends=[[bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
        prev={};slip=[];floor=[];events=defaultdict(list)
        dirs=[]
        for t,f in zip(ts,fs):
            assert norm(f.pos('root'))<1e-6
            A=a.points(f,0);B=a.points(f,1)
            floor.append((min(A[:,2]),min(B[:,2]),t))
            contacts=Frame();body(contacts,curve(t,bodykeys(n)));step(contacts,n,t)
            for k in sides:
                if contacts.plant[k]:
                    at=f.pos('toe'+k)+travel(n,t)*Y
                    if k not in prev:prev[k]=at
                    slip.append((norm(at-prev[k])*1000,t,k))
                else:prev.pop(k,None)
            ta=BVHTree.FromPolygons(A.tolist(),m['F'].tolist(),all_triangles=True)
            tb=BVHTree.FromPolygons(B.tolist(),w['F'].tolist(),all_triangles=True)
            hits=ta.overlap(tb)
            tagsHit={('rod ' if rel[j]>.05 else 'butt ')+tags[i] for i,j in hits if tags[i] not in ('handR','fingersR')}
            for hit in tagsHit:events[hit].append(t)
            for k in ['cape1','cape2','skirtF','skirtB']:
                D=f.rot(k)@(bones[k][2]-bones[k][1])
                co,no,idx,dist=ta.ray_cast(f.pos(k),D,norm(D))
                if idx!=None:events[k+' '+tags[idx]].append(t)
            for i,j in ta.overlap(ta):
                if i>=j:continue
                pair={tags[i],tags[j]}
                if pair.intersection({'foreL','handL','fingersL'}) and pair.difference({'foreL','armL','handL','fingersL'}):events['L '+str(sorted(pair))].append(t)
            if n.startswith('light') and .95-1e-6<=t<=1.01+1e-6:dirs.append(B[hh>1])
        print(n,'slip',max(slip),'floor',np.round(min(floor),5),np.round(min(floor,key=lambda b:b[1]),5),'turn',max(turns),'bend',[(round(min(b),2),round(max(b),2)) for b in bends])
        if dirs:print('beat max delta',max(np.linalg.norm(x-y,axis=1).max() for x in dirs for y in dirs))
        summarize(events)
        rows.append((n,max(slip)[0],min(p[0] for p in floor),min(p[1] for p in floor),bends,max(turns)[0],events))
    if final:
        from notes import report
        report(a,rows)
