import bpy
from glb import readglb,access
import numpy as np
from collections import Counter
def spacing(v,i):
    # minimum distance via triangle-vertex and edge/edge candidates for
    # non-adjacent triangles with aligned geometric normals
    from mathutils import Vector
    from mathutils.geometry import closest_point_on_tri as closest,intersect_line_line
    from mathutils.bvhtree import BVHTree
    u=[Vector(p) for p in v]
    b=BVHTree.FromPolygons(u,i.tolist(),all_triangles=True,epsilon=.0041)
    ns=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]])
    ns/=np.linalg.norm(ns,axis=1)[:,None]
    hits=[]
    for a,d in b.overlap(b):
        if d<=a or set(i[d]).intersection(i[a]) or ns[a]@ns[d]<.1:continue
        A=[u[k] for k in i[a]];B=[u[k] for k in i[d]]
        gap=min((x-closest(x,*face)).length for face,pts in ((A,B),(B,A)) for x in pts)
        for e in range(3):
            for h in range(3):
                p,q=A[e-1],A[e];r,s=B[h-1],B[h]
                res=intersect_line_line(p,q,r,s)
                if res:
                    x,y=res
                    if (p-x).dot(q-x)<0 and (r-y).dot(s-y)<0:gap=min(gap,(x-y).length)
        if gap<.004:hits.append((round(gap*1000,2),a,d,tuple(np.round(v[i[a][0]]*1000))))
    print('parallel clearance under 4 mm',len(hits),sorted(hits)[:6])
    return hits
def validate(source,target):
    g,b=readglb(target);ref,r=readglb(source)
    assert len(g['meshes'])==1 and len(g['materials'])==1
    assert g['materials'][0]['name']==ref['materials'][0]['name']=='wax'
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins'] and g['animations']==ref['animations']
    assert g['accessors'][6:]==ref['accessors'][6:]
    for aid in range(6,len(ref['accessors'])):assert np.array_equal(access(g,b,aid),access(ref,r,aid))
    P,N,T,J,W,indices=(access(g,b,k) for k in range(6))
    assert np.allclose(np.linalg.norm(N,axis=1),1) and np.allclose(W.sum(axis=1),1)
    assert np.min(W)>=0 and np.max(J)<len(g['skins'][0]['joints'])
    v,inv=np.unique(P,axis=0,return_inverse=True)
    i=inv.ravel()[indices.ravel()].reshape(-1,3)
    e=Counter(tuple(sorted((k,j))) for face in i for k,j in zip(face,np.roll(face,1)))
    assert set(e.values())=={2}
    roots=list(range(len(v)))
    def parent(k):
        while roots[k]!=k:k=roots[k]
        return k
    for a,d in e:roots[parent(a)]=parent(d)
    shells=len(set(parent(k) for k in roots))
    minedge=min(np.linalg.norm(v[a]-v[d]) for a,d in e)
    print('shells',shells,'edges',len(e),'min length',minedge)
    assert shells==1 and minedge>=.008
    assert not spacing(v,i)
    print('height',np.ptp(v[:,1]),np.ptp(access(ref,r,0)[:,1]))
    assert abs(np.ptp(v[:,1])-np.ptp(access(ref,r,0)[:,1]))<1e-6
    def names(g):
        return (', '.join(n['name'] for n in g['meshes']),', '.join(g['nodes'][j]['name'] for j in g['skins'][0]['joints']))
    def actions(g,b):
        out={}
        for motion in g['animations']:
            ids=[s['input'] for s in motion['samplers']]
            lo=min(g['accessors'][k]['min'][0] for k in ids)
            hi=max(g['accessors'][k]['max'][0] for k in ids)
            out[motion['name']]=hi-lo
        return out
    mesh,bones=names(g)
    assert names(ref)==names(g)
    old=actions(ref,r);new=actions(g,b)
    assert old==new
    a=T[indices.ravel()].reshape(-1,3,2)
    du=a[:,1]-a[:,0];dv=a[:,2]-a[:,0]
    area=np.abs(du[:,0]*dv[:,1]-du[:,1]*dv[:,0])/2
    print('UV triangle area sum',area.sum())
    assert area.min()>0
    tex=bpy.data.images.load('tmp/wax.jpg',check_existing=True)
    assert list(tex.size)==[1024,1024]
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    jpg=g['bufferViews'][g['images'][0]['bufferView']]
    j=jpg['byteOffset']
    assert b[j:j+jpg['byteLength']]==open('tmp/wax.jpg','rb').read()
    text=f'''# Greens 3

The player stands {np.ptp(v[:,1]):.6f} m tall. The welded surface has {len(v):,} vertices, {len(i):,} triangles and {shells} connected shell. The brim, ears, fingers and carrot flow into the same surface. The shortest edge measures {minedge*1000:.2f} mm.

One 1024 × 1024 JPEG supplies the base colour for `wax`. The UV charts cover {100*area.sum():.1f}% of the atlas with 12 px between packed rectangles. Each vertex has at most {int(np.max(np.count_nonzero(W,axis=1)))} bone weights.

## File comparison

I read both GLBs after export. Both have the single mesh `{mesh}` and the same 18 bones. The hierarchy, rest transforms, inverse bind matrices and every sampled animation channel match exactly, including timing and interpolation.

{bones}

| Motion in both files | Original seconds | Delivered seconds |
| --- | ---: | ---: |
'''
    for n in old:text+=f'| {n} | {old[n]:.6f} | {new[n]:.6f} |\n'
    text+='''
Durations run from the first sample at 1/24 s to the last sample. The original animation time offsets are preserved.
'''
    return text

def motion_check(sc,rig,body,pose):
    """Check the triangles after reimport. Collapse the UV duplicate indices for
    adjacency only and verify seam positions for every evaluated frame."""
    from mathutils.bvhtree import BVHTree
    m=body.data
    m.calc_loop_triangles()
    p=np.array([p.co[:] for p in m.vertices])
    _,indices,inv=np.unique(p,axis=0,return_index=True,return_inverse=True)
    inv=inv.ravel()
    t=inv[np.array([p.vertices[:] for p in m.loop_triangles])]
    F=t.tolist()
    adj=[set(e) for e in F]
    total=0;contacts=0;max_seam=0
    for act in bpy.data.actions:
        worst=0
        for frame in range(int(act.frame_range[0]),int(act.frame_range[1])+1):
            pose(act.name,frame)
            ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
            pts=np.empty(len(m.vertices)*3,dtype='f')
            ev.data.vertices.foreach_get('co',pts)
            p=pts.reshape(-1,3)
            v=p[indices]
            max_seam=max(max_seam,abs(v[inv]-p).max())
            tree=BVHTree.FromPolygons(v.tolist(),F,all_triangles=True)
            hits=sum(1 for i,j in tree.overlap(tree) if i<j and adj[i].isdisjoint(adj[j]))
            worst=max(worst,hits)
            contacts+=hits
            total+=1
        print('Re-import',act.name,act.frame_range[:],worst)
    print('Total action frames',total,'hits',contacts,'seam error',max_seam)
    assert max_seam<1e-6 and not contacts
    return total,contacts
def notes(text,stats):
    frames,contacts=stats
    text+=f'''
I reimported the export and checked all {frames} frames at 24 fps. The UV seams stayed joined. The check found {contacts} intersections between triangles without shared vertices.

## What I would improve

The sleeves narrow when both arms twist up in the cheer. The pocket bends more sharply than heavy canvas would during the highest kick.

## Rebuild

Run `node blender.mjs make.py` in the project directory. The original turnaround in `concept.png` supplies painted face, hair and tie details. I used the built-in image tool for the concept. Its prompt is saved in `concept-prompt.txt`.
'''
    open('out/notes.md','w').write(text)
