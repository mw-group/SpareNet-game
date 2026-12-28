from analyze import readglb
from package import dst
from collections import Counter,defaultdict
import numpy as np
def components(ids,fac):
    keys=np.arange(len(ids))
    for x,y,z in fac:
        a=keys[[x,y,z]]
        if min(a)!=max(a):
            keys[keys==a[0]]=a[2];keys[keys==a[1]]=a[2]
    return np.unique(keys,return_inverse=True)[1]
def det(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def checkuv(tris):
    faces=tris.reshape(-1,3,2)
    uniq,idx=np.unique(tris.reshape(-1,2),return_inverse=True,axis=0)
    fac=idx.reshape(-1,3)
    island=components(uniq,fac)
    edges=np.concatenate([fac[:,[0,1]],fac[:,[1,2]],fac[:,[2,0]]])
    boundary,ni=np.unique(np.sort(edges,axis=1),return_counts=True,axis=0)
    boundary=boundary[ni==1]
    ends=uniq[boundary]
    assert np.all(ni<3)
    # Distance of each boundary vertex to all other islands' edges
    d=1000
    for vv in np.array_split(np.unique(boundary),18):
        r=uniq[vv,None,:]-ends[None,:,0,:];t=(ends[:,1,:]-ends[:,0,:])[None]
        m=ends[:,0]+t*np.clip((r*t).sum(2)/(t*t).sum(2),0,1)[:,:,None]
        dist=np.linalg.norm(uniq[vv,None,:]-m,axis=2)
        dist[island[vv,None]==island[boundary[None,:,0]]]=2000
        d=min(d,dist.min())
    # Test for any pair of triangles sharing interior area via separating axes
    lo=faces.min(1);hi=faces.max(1)
    candidates=[]
    for i in range(len(faces)):
        j=np.flatnonzero(((lo[i]<hi[:i]) & (hi[i]>lo[:i])).all(1))
        candidates.extend([(i,b) for b in j])
    a,b=np.array(candidates).T
    def interior(x,y):
        d=det(np.roll(x,-1,axis=1)[:,:,None,:]-x[:,:,None,:],y[:,None,:,:]-x[:,:,None,:])
        return (d.min(2)<-1.e-6).all(1)
    hit=interior(faces[a],faces[b]) & interior(faces[b],faces[a])
    print('uv islands',len(set(island)),'min spacing',d,'overlap pairs',sum(hit),np.column_stack([a[hit],b[hit]])[:15])
    return d,len(set(island)),hit.sum()
def audit():
    d,r,b=readglb(dst)
    vse=[];fse=[];uv=[];counts=[];loose=[]
    assert len(d['images'])==1 and d['images'][0]['mimeType']=='image/jpeg'
    for m in d['meshes']:
        p=m['primitives'][0]
        v,n,w,j,t=[r(p['attributes'][k]) for k in ('POSITION','NORMAL','WEIGHTS_0','JOINTS_0','TEXCOORD_0')]
        assert np.max(abs(np.linalg.norm(n,axis=1)-1))<1.e-4
        assert len(p['attributes'])==5 and np.max(abs(w.sum(1)-1))<1.e-6 and np.min(w)>=0 and w.shape[1]==4
        assert np.min(t)>=0 and np.max(t)<=1
        f=r(p['indices']).reshape(-1,3)
        uniq,merge=np.unique(v,return_inverse=True,axis=0)
        islands=components(uniq,merge[f])
        loose.append(len(set(islands)))
        print(m['name'],len(v),len(f),loose[-1],'position-connected component(s)')
        counts.append(len(f))
        fse.append(f+sum(len(a) for a in vse));vse.append(v)
        uv.append(t[f]*1024.)
    margin,charts,overlap=checkuv(np.concatenate(uv).astype(float))
    f=np.concatenate(fse);v=np.concatenate(vse)
    u,inv=np.unique(v,return_inverse=True,axis=0)
    f=inv[f]
    edges=np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    c=Counter(map(tuple,edges))
    unmatched=sum(1 for a,b in c if c[b,a]!=c[a,b])
    assert np.isfinite(u).all()
    el=np.linalg.norm(u[edges[:,1]]-u[edges[:,0]],axis=1)
    print('Unmatched half-edges',unmatched,'duplicates',max(c.values()),'shortest (mm)',el.min()*1000)
    shells=len(set(components(u,f)))
    print('Total',len(f),shells,'connected shells')
    return counts,loose,margin,charts,overlap,shells,unmatched
if __name__=='__main__': audit()

def write_notes():
    from package import compare
    from pathlib import Path
    counts,pieces,margin,charts,overlap,shells,unmatched=audit()
    bones,meshes,rows=compare()
    assert sum(counts)<=3200 and margin>=8 and overlap==0 and unmatched==0
    assert pieces==[1,2,1] and shells==2
    result=f"""# Crust

{sum(counts):,} triangles. One embedded 1024 × 1024 base-colour JPEG, quality 98. The {charts} UV islands have a minimum gap of {margin:.1f} pixels and no overlaps.

| Mesh | Triangles | Loose parts | Material |
| --- | ---: | ---: | --- |
| body | {counts[0]:,} | 1 | wax |
| glow | {counts[1]} | 2 | eyes_shine |
| shell | {counts[2]} | 1 | wax |

Four loose parts across the three objects. The two eye inserts share their rims with the face, leaving two closed surfaces when matching positions are welded. The removable wax shell is the second surface.

## GLB comparison

I read both files. All three mesh names and both material assignments match. The 20 bone names, hierarchy, rest transforms, inverse bind matrices and sampled animation channels match exactly.

{', '.join('⟦'+x+'⟧' for x in bones)}

| Action | Reference seconds | Export seconds |
| --- | ---: | ---: |
{chr(10).join(rows)}

Durations run from the first sample to the last. Both figures measure 2.10763 m from sole to wick. I took up the reference’s 16.7 mm of below-floor depth in the candle so the new soles sit at zero.

## Review

The shoulders compress on the overhead swing. The boots and apron still intersect during the tight fold in melt and rise, where the original rig crosses the feet and flattens the body. Frame checks found no self-intersections in attack, hit, idle or walk.

The sheet uses flat texture renders of the exported GLB. For the top row I eased the arms toward idle so the silhouettes fit. The lower row shows one frame from each original action.
"""
    Path('out/notes.md').write_text(result.replace('⟦',chr(96)).replace('⟧',chr(96)))
