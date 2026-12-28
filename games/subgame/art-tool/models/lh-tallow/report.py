# Validate the delivered bytes independently of the Blender construction mesh.
def geometry_stats(j,b):
    heights=[];groups=[];tris=[];weights=[];coverage=[]
    for mesh in j['meshes']:
        p=mesh['primitives'][0]
        attr=p['attributes']
        assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
        pts=array(j,b,attr['POSITION'])
        heights.extend(pts[:,1])
        wt=array(j,b,attr['WEIGHTS_0'])
        weights.append((wt>0).sum(1).max())
        assert np.allclose(wt.sum(1),1)
        assert np.allclose(np.linalg.norm(array(j,b,attr['NORMAL']),axis=1),1)
        ids=array(j,b,p['indices']).reshape(-1,3)
        tris.append(len(ids))
        uv=array(j,b,attr['TEXCOORD_0'])
        assert uv.min()>0 and uv.max()<1
        a,c,d=uv[ids].transpose(1,0,2)
        r=c-a;q=d-a
        coverage.append(abs(r[:,0]*q[:,1]-r[:,1]*q[:,0]).sum()*.5)
        adjacency={}
        for tri in ids:
            pts3=[tuple(pts[k]) for k in tri]
            for pt in pts3:adjacency.setdefault(pt,set()).update(pts3)
        n=0
        while adjacency:
            todo={next(iter(adjacency))}
            while todo:todo.update(adjacency.pop(todo.pop(),()))
            n+=1
        groups.append(n)
    return np.ptp(heights),groups,tris,max(weights),sum(coverage)
ht,groups,tris,weight_count,coverage=geometry_stats(j1,b1)
ht0=np.ptp(np.concatenate([array(j0,b0,i)[:,1] for i in (0,7)]))
assert abs(ht-ht0)<1e-6 and groups==[1,2] and sum(tris)<=3200 and weight_count<=4
assert not coll
def rectsep(a,b):
    return max(b[0]-a[2],a[0]-b[2],b[1]-a[3],a[1]-b[3])
margin=min(rectsep(a,b) for n,a in rects.items() for k,b in rects.items() if n!=k)
assert margin>=8
assert len(j1['images'])==1 and j1['images'][0]['mimeType']=='image/jpeg'
imview=j1['bufferViews'][j1['images'][0]['bufferView']]
imstart=imview['byteOffset']
assert b1[imstart:imstart+imview['byteLength']]==open('atlas.jpg','rb').read()
assert list(img.size)==[1024,1024]
assert [m['name'] for m in j0['materials']]==[m['name'] for m in j1['materials']]
assert all(contacts[key]==0 for key in ['idle','walk','hit','attack'])
print('report',ht,groups,tris,weight_count,coverage,margin)
details=f"""# Tallow

{sum(tris):,} triangles. The continuous `body` has {tris[0]:,} and `glow` has {tris[1]}. There are {sum(groups)} connected shells after welding UV seams within each object, one body and two eye inlays. The rims meet edge to edge.

One 1024 × 1024 JPEG, quality 97, shared by `wax` and `eyes_shine`. The islands use {coverage:.1%} of the atlas with at least {margin} px between charts. The minimum rest clearance between triangles without a shared vertex is {minimum_distance:.2f} mm. Maximum {weight_count} bone weights per vertex.

The full height matches at {ht:.6f} m. I placed the soles at zero. The source extends 17.35 mm below zero.

## GLB comparison

I read `refs/walker0.glb` and `out/lh-tallow.glb`. The mesh names ({', '.join(mesh_names)}), {len(names)} bone names, hierarchy, rest transforms, inverse bind matrices, and all six sampled actions match. All animation channels, time arrays, and values are identical. Both files start each clip at frame 1 at 24 fps.

| Motion in both files | Reference length | Export length |
|---|---:|---:|
"""
for name,(start,end) in clips.items():
    old=census(j0,b0)[2][name]
    details+=f"| {name} | {old[1]-old[0]:.6f} s | {end-start:.6f} s |\n"
details+="\nThe matching bones are "+', '.join(names)+'.\n'
details+="""
## Limits

The sleeves look a little stretched in profile. I found no self-intersections in the rest pose or at any whole frame of idle, walk, hit, or attack. In melt and rise the original ankle paths cross and the rig flattens. The boots and coat overlap and the chin presses into the collar during that fold.

## Rebuild

Run `node blender.mjs make.py` in the project folder. The script uses the local concept and three detail paintings as projection sources. The built-in image tool prompts are in `concept-prompt.txt`.
"""
open('out/notes.md','w').write(details)
