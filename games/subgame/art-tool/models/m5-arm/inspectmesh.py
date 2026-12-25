import bpy,bmesh,rig
import numpy as np
import sculpt
from collections import Counter
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def inspect(body,arm,full=False):
    m=body.data
    from make import readpose
    tags=sculpt.roles
    ids=[tuple(f.vertices) for f in m.polygons]
    fids=np.array(ids)
    bm=bmesh.new();bm.from_mesh(m);bm.faces.ensure_lookup_table()
    print('volume',bm.calc_volume(signed=True),'manifold',all(e.is_manifold and e.is_contiguous for e in bm.edges))
    print('edge lengths',np.round(np.percentile([e.calc_length() for e in bm.edges],[0,1,50,99,100]),3))
    print('tiny edges',Counter(tags[e.link_faces[0].index] for e in bm.edges if e.calc_length()<.03))
    print('tiny faces',Counter(tags[f.index] for f in bm.faces if f.calc_area()<.00035))
    print('folds',Counter(tuple(sorted(tags[f.index] for f in e.link_faces)) for e in bm.edges if e.calc_face_angle()>2.47))
    tree=BVHTree.FromBMesh(bm)
    tight=[]
    for v in bm.verts:
        for p,n,i,d in tree.find_nearest_range(v.co,.01201):
            f=bm.faces[i]
            if v in f.verts:continue
            if n.dot(v.normal)>.52:
                if any(vert in f.verts for e in v.link_edges for vert in e.verts):continue
                tight.append((round(d,4),v.index,i,tags[v.link_faces[0].index],tags[i]))
    print('tight',len(tight),sorted(tight)[:12])
    bm.free()
    def frame(act,f):
        rig.action(arm,act,f)
        p=readpose(body)
        tr=BVHTree.FromPolygons(p.tolist(),ids,all_triangles=True)
        overlap=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(ids[i])&set(ids[j])]
        conflicts=Counter(tuple(sorted((tags[i],tags[j]))) for i,j in overlap)
        return p,conflicts,overlap
    rest,conflicts,pairs=frame(None,1)
    print('intersections',conflicts,'pairs',pairs[:30])
    print('rest',rest.min(0),rest.max(0),np.ptp(rest,axis=0))
    for k,p in enumerate(['idle','lie','sweep','grow','wilt','slam','hit','wind-sweep','wind-slam','rise']):
        wor=Counter()
        probes=[1,round(bpy.data.actions[p].frame_range[1]/2),round(bpy.data.actions[p].frame_range[1])]
        for fr in (range(1,probes[-1]+1) if full else probes):
            pos,err,pairs=frame(p,fr)
            wor|=err
            if k<2 and fr in (1,probes[1]):print(p,fr,pos.min(0).round(3),pos.max(0).round(3),'size',np.ptp(pos,axis=0).round(3))
        if wor:print('posed overlap',p,wor)
    rig.action(arm,None,1)

def uvcheck(body):
    m=body.data
    uv=np.array([l.uv[:] for l in m.uv_layers.active.data])*1024
    segs=uv.reshape(-1,3,2)
    edges={}
    neighbors=[[] for _ in segs]
    for i,s in enumerate(segs):
        for j in range(3):
            key=tuple(sorted([tuple(s[j-1]),tuple(s[j])]))
            if key in edges:
                q=edges[key]
                neighbors[i].append(q);neighbors[q].append(i)
            else:edges[key]=i
    groups=[];seen=set()
    for i in range(len(segs)):
        if i in seen:continue
        vs=[i];seen.add(i)
        for j in vs:
            for k in neighbors[j]:
                if k not in seen:
                    vs.append(k);seen.add(k)
        groups.append(vs)
    b=[]
    for g in groups:
        q=segs[g].reshape(-1,2)
        b.append((q.min(0),q.max(0),sculpt.roles[g[0]]))
    dist=sorted((round(float(np.linalg.norm(np.maximum(np.maximum(c-z,a-d),0))),3),m,n) for i,(a,z,m) in enumerate(b) for c,d,n in b[:i])
    print('UV',len(groups),'charts',len(sculpt.slots),'tags','gap',dist[:5])
    return dist[0][0]

def position(body,arm):
    from make import readpose
    for act,i in [(None,1),('idle',1),('idle',60),('lie',1)]:
        rig.action(arm,act,i)
        p=readpose(body)
        print(act,i,'axis bounds')
        for k in [p.argmin(0),p.argmax(0)]:
            for j in k:
                print(j,sculpt.roles[next(f.index for f in body.data.polygons if j in f.vertices)],p[j].round(2),np.array(body.data.vertices[j].co).round(2))
    rig.action(arm,None,1)
