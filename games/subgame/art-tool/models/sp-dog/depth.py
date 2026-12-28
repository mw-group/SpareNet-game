import numpy as np
from playback import loadmoves,pose
from collections import defaultdict
def group(k):
    if k in ['face','nape','topjoin','crown','mouth','palate','tongue','prick','puff']:return 'head'
    if k.startswith(('arm','thumb')):return 'arm'+k[-1]
    if k.startswith(('ankle','foot','leg')):return 'leg'+k[-1]
    if k in ['scarf','leather','keeper','throat','streamer']:return 'scarf'
    return k
def penetration(m,step=2):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    import json
    loadmoves(m)
    label=np.array([group(k) for k in m.keys])
    patches={}
    for name in np.unique(label):
        sel=np.where(label==name)[0]
        patches[name]=sel,m.tris[sel].tolist(),np.unique(m.tris[sel])
    byclip=json.load(open('tmp/contacts.json'))
    worst={};hist=defaultdict(list);samples=[]
    for clip,frame,pairs in byclip:
        if frame%step:continue
        p=pose(m,clip,frame)
        a={tuple(sorted((label[i],label[j]))) for i,j in pairs if label[i]!=label[j]}
        trees={}
        for g,h in a:
            if g.startswith('socket') or h.startswith('socket'):continue
            for target,source in ((g,h),(h,g)):
                ti,faces,ids=patches[target]
                src=patches[source][2]
                if target not in trees:trees[target]=BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True)
                tree=trees[target]
                box=p[ids]
                any1=np.all((p[src]>=box.min(0))&(p[src]<=box.max(0)),axis=1)
                for vert in src[any1]:
                    point=Vector(p[vert])
                    hit,n,face,d=tree.find_nearest(point)
                    if d<8 or (hit-point).dot(n)<.85*d:continue
                    # Confirm an exit in the same direction by requiring a back-facing hit on each side
                    other,n2,_,d2=tree.ray_cast(point,-n,620)
                    if other is None or n2.dot(n)>-.025:continue
                    info=(d,clip,frame,vert,ti[face],source,target)
                    hist[(g,h)].append(info)
                    if (g,h) not in worst or worst[g,h][0]<d:worst[g,h]=info
                    samples.append((clip,frame,int(vert),int(ti[face]),list(n),float(d)))
    for pair,v in sorted(hist.items(),key=lambda r:-max(q[0] for q in r[1])):
        print(pair,len(v),'above 2cm',sum(q[0]>20 for q in v),worst[pair])
    json.dump(samples,open('tmp/depth.json','w'))
