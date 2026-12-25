from asset import *
from mathutils.bvhtree import BVHTree
classes={}
for n in bones:
    val='body'
    if n[:-1] in ['fore','arm','leg','shin','foot','toe','hand','shoulder']:val=n
    if n in ['jaw','head','neck']:val='face'
    if n.startswith('hair'):val='hair'
    if n=='lead':val=n
    classes[n]=val
labels=np.array([classes[n] for n in group])
tri_group=names[(weighted[tris,:,3].sum(1)).argmax(1)]
tri_group=np.array([classes[n] for n in tri_group])
pairsets=[set(labels[a]) for a in tris]
# Only report contacts between otherwise distant parts of the same surface
def count_hits(p,allpairs=False):
    tree=BVHTree.FromPolygons(p.tolist(),tris.tolist(),all_triangles=True)
    out={}
    for i,j in tree.overlap(tree):
        if i>=j:continue
        a,b=sorted([str(tri_group[i]),str(tri_group[j])])
        if a==b:continue
        if not allpairs and not any(a.startswith(prefix) or b.startswith(prefix) for prefix in ('arm','hand','fore','leg','shin','foot','toe','shoulder')):continue
        if not pairsets[i].isdisjoint(pairsets[j]):continue
        if len({tuple(x) for x in p[tris[[i,j]].ravel()]})<6:continue
        out[a+' '+b]=out.get(a+' '+b,0)+1
    return out
def scan():
    from motions import D,pose
    for n,end in D.items():
        hits={}
        for t in np.arange(0,end+.5):
            for k,v in count_hits(skin(pose(n,t))).items():hits.setdefault(k,[]).append((v,t))
        print(n,[(k,round(max(l)[0]),float(max(l)[1]),len(l)) for k,l in sorted(hits.items())])
# A surface contact on the skin of a bent joint isn't a limb passing
# through the torso. Test the long axes too, against the actual body.
core=np.isin(group[tris],['hips','spine','chest','neck']).sum(1)>=2
core[3070:]=False
torso=tris[core].tolist()
def crossings(pts,f):
    tree=BVHTree.FromPolygons(pts.tolist(),torso,all_triangles=True)
    hits=[]
    for k in sides:
        for a,b,start in [('arm','fore',.17),('fore','hand',0),('hand',None,0),
                          ('leg','shin',.52),('shin','foot',0),('foot','toe',0)]:
            end=f.pos(b+k) if b else f.point(a+k,bones[a+k][2])
            origin=mix(f.pos(a+k),end,start)
            ray=end-origin
            if tree.ray_cast(origin,unit(ray),float(length(ray)))[0] is not None:hits.append(a+k)
    return hits
