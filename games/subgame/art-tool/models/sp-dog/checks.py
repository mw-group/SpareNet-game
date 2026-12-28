from playback import *
def scan(m):
    from mathutils.bvhtree import BVHTree
    from collections import Counter
    loadmoves(m)
    ff=m.tris.tolist()
    S=[set(f) for f in ff]
    n=Counter();worst={}
    report=[]
    for action,count in m.frames.items():
        counts=[]
        for frame in range(count):
            p=pose(m,action,frame)
            tree=BVHTree.FromPolygons(p.tolist(),ff,all_triangles=True)
            pairs=[(i,j) for i,j in tree.overlap(tree) if i<j and S[i].isdisjoint(S[j])]
            counts.append(len(pairs))
            keys=Counter()
            for i,j in pairs:
                a,b=sorted((m.keys[i],m.keys[j]));k=a+'/'+b
                keys[k]+=1;n[k]+=1
            for k,c in keys.items():
                if c>worst.get(k,(0,))[0]:worst[k]=(c,action,frame)
            if pairs:report.append((action,frame,pairs))
        print(action,'mean/max',round(np.mean(counts),1),max(counts),np.argmax(counts))
    for k,c in n.most_common():print(k,c,worst[k])
    json.dump(report,open('tmp/contacts.json','w'))
