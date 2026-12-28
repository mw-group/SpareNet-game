"""Inspect cloth and skin contact in posed space."""
from rig import *
from collections import Counter,defaultdict
from poses import skin
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def contacts(P,F,tags,weights,crosscheck,all=True,selected=None):
    broad={'arm':'arm','finger':'hand','palm':'hand','thumb':'hand','leg':'leg','sole':'leg','head':'head','nose':'head','orbit':'head','eye':'head','rim':'head','lip':'head','inside':'head','tongue':'head','pom':'head','hat':'head','horn':'head','end':'scarf','keeper':'scarf'}
    parts=np.array([broad.get(n,n)+('+' if x>0 else '-') if n in ['arm','finger','palm','thumb','leg','sole','ear'] else broad.get(n,n) for n,x in zip(tags,P[F].mean(1)[:,0])])
    pv={n:np.unique(F[parts==n]) for n in set(parts)}
    pf={n:F[parts==n] for n in pv}
    # Close region boundaries for inside/outside tests. Open boundaries on
    # the inseam otherwise classify the space between the legs as solid.
    contours={}
    for n,tris in pf.items():
        edges=set()
        for tri in tris:
            for a,b in zip(tri,np.roll(tri,1)):
                if (b,a) in edges:edges.remove((b,a))
                else:edges.add((a,b))
        contours[n]=[]
        while edges:
            loop=[edges.pop()]
            while loop[-1][1]!=loop[0][0]:
                following=next((e for e in edges if e[0]==loop[-1][1]),None)
                if not following:break
                edges.remove(following);loop.append(following)
            contours[n].append(np.array(loop))
    calc=skin(P,weights)
    counts=Counter();worst=defaultdict(lambda:(0,'',0))
    samples=[]
    for act,a in acts.items():
        for fr in range(0,frames(a),1 if all else 3):
            if selected and (act,fr) not in selected:continue
            p=calc(act,fr)
            pp=crosscheck(p)
            pairs=set()
            for i,j in pp:
                if parts[i]!=parts[j]:
                    pairs.add((parts[i],parts[j]));pairs.add((parts[j],parts[i]))
            trees={};pointlist=p.tolist()
            for part1,part2 in sorted(pairs):
                if part1.replace('arm','hand')==part2.replace('arm','hand'):continue
                if part2 not in trees:
                    points=pointlist[:];triangles=pf[part2].tolist()
                    for loop in contours[part2]:
                        triangles.extend([(b,a,len(points)) for a,b in loop])
                        points.append(p[loop[:,0]].mean(0).tolist())
                    trees[part2]=BVHTree.FromPolygons(points,triangles,all_triangles=True)
                tree=trees[part2]
                ids=pv[part1]
                # only consider points within the other region's bounds
                cloud=p[pv[part2]]
                ids=ids[np.all((p[ids]>=cloud.min(0))&(p[ids]<=cloud.max(0)),1)]
                for v in ids:
                    pos=Vector(p[v])
                    loc,norm,face,depth=tree.find_nearest(pos)
                    if depth<8 or (pos-loc).dot(norm)>-depth*.60:continue
                    if face>=len(pf[part2]):continue
                    tri=pf[part2][face]
                    if np.linalg.norm(P[v]-P[tri].mean(0))<depth*1.2:continue
                    # discard spurious inside tests at concave border edges
                    length=(pos-loc).normalized()
                    if not tree.ray_cast(pos,length,220)[0]:continue
                    if (part1.startswith('leg') and part2=='coat' and P[v,2]>160) or (part2.startswith('leg') and part1=='coat' and P[tri,2].mean()>160):continue
                    label=part1.rstrip('+-')+' in '+part2.rstrip('+-')
                    worst[label]=max(worst[label],(round(depth,1),act,fr))
                    if depth>20:
                        counts[label]+=1
                        if selected==None:print('ISSUE',label,v,tri,depth,act,fr,P[v].round(1),weights[v])
                    samples.append((v,*tri,depth,act,fr,tuple((loc-pos).normalized()),tuple(loc)))
    print('ESTIMATED DEPTH',len(samples))
    for k in sorted(worst,key=lambda k:worst[k],reverse=True):print(k,*worst[k],counts[k])
    return samples
