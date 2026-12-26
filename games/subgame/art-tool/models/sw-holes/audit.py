"""Check the serialized buffers, including the whole footprint of each seam."""
import numpy as np
from collections import defaultdict
from PIL import Image
import io
from make import out,approved,names,atlas,GLB,cross,sha
from render import sample

def groups(arr):
    adj=defaultdict(list)
    connected=[{i} for i in range(len(arr))]
    for i,tri in enumerate(arr):
        for j in range(3):
            e=tuple(sorted((tuple(tri[j-1]),tuple(tri[j]))))
            adjacent=adj[e]
            adjacent.append(i)
            join=connected[i] | connected[adjacent[0]]
            for k in join:connected[k]=join
    return {frozenset(g) for g in connected}

def topology(p,far):
    # Exact tests on exported floats, including the long straight runs.
    # Split into elementary segments only in this test. Every inner segment
    # must occur exactly twice and once in each direction.
    points,t=np.unique(p.reshape(-1,3),axis=0,return_inverse=True)
    used=defaultdict(list)
    assert len(set(map(tuple,np.sort(t.reshape(-1,3),axis=1))))==len(p)
    junctions=0
    for i,face in enumerate(t.reshape(-1,3)):
        for a,b in zip(face,np.roll(face,1)):
            d=points[b]-points[a]
            r=points-points[a]
            dot=r@d
            hit=np.flatnonzero((np.cross(d,r)==0).all(1)&(dot>0)&(dot<d@d))
            junctions+=len(hit)
            ids=[a,*hit[np.argsort(dot[hit])],b]
            for j,k in zip(ids,ids[1:]):used[tuple(sorted((j,k)))].append((j<k,i))
    boundary=[]
    for edge,faces in used.items():
        if len(faces)==1: boundary.append(points[list(edge)])
        else: assert len(faces)==2 and faces[0][0]!=faces[1][0],(edge,faces)
    def profile(y):
        return {tuple(map(tuple,e[:,[0,2]])) for e in boundary if np.allclose(e[:,1],y)}
    assert len(boundary)==8 and profile(0)==profile(1.8) and len(profile(0))==3
    assert sum(np.allclose(e[:,2],-.45) for e in boundary)==2
    if far:
        # With consistent winding, no crosses and a single rectangular
        # boundary, a coincident second layer or any hole would fail.
        xy=p[:40,:,:2]
        assert np.ptp(p[:40,:,2])==0
        d=cross(xy[:,1]-xy[:,0],xy[:,2]-xy[:,0])
        assert d.min()>0 and d.sum()*.5==np.prod(np.ptp(xy,(0,1)))
        a=xy.reshape(-1,2);b=np.roll(xy,1,axis=1).reshape(-1,2)
        s=cross(b-a,a[:,None]-a)
        u=cross(b-a,b[:,None]-a)
        cut=s*u<0
        assert not (cut & cut.T).any()
    print('Mid-edge matches',junctions,'unpaired interior segments 0')
    assert len(groups(p))==1
    return junctions

def audit(far):
    name=names[far]
    m=GLB((out/(name+'.glb')).read_bytes())
    old=approved(far)
    assert m.j==old.j and m.image==atlas and np.array_equal(m.norm,old.norm)
    assert m.j['materials'][0]['name']=='set' and m.j['meshes'][0]['name']=='hard'
    assert len(m.t)==[110,44][far] and len(set(m.t.ravel()))==len(m.p)
    if far:
        assert np.array_equal(m.t[40:],old.t[40:])
        for a,b in [(m.p,old.p),(m.uv,old.uv)]:
            assert np.array_equal(a[60:],b[60:])
    else:
        assert np.array_equal(m.t,old.t) and np.array_equal(m.p,old.p)
        assert np.array_equal(m.uv[m.t[60:]],old.uv[old.t[60:]])
    p=m.p[m.t].astype(float)
    uv=m.uv[m.t].astype(float)*1024
    a,b=([17,40] if far else [60,102])
    assert abs(uv[a:b]-(p[a:b,:,:2]*[235,-240]+[311,885])).max()<1e-4
    edges=p[:,1:]-p[:,:1]
    normals=np.cross(edges[:,0],edges[:,1])
    normals/=np.linalg.norm(normals,axis=1,keepdims=True)
    assert abs(m.norm[m.t]-normals[:,None]).max()<1e-5
    assert np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).min()>=.04
    n=topology(p,far)
    s=np.linalg.svd(np.linalg.solve(uv[:,1:]-uv[:,:1],edges),compute_uv=False)
    stretch=np.max(s[:,0]/s[:,1])
    assert stretch<1.5
    gap=np.inf
    # The rock is a continuous affine chart. Account for partial edge
    # matches on the same projection, also checked in world space above.
    islands=groups(uv)
    front=frozenset(range(a,b))
    assert all(group<=front or group.isdisjoint(front) for group in islands)
    islands={group for group in islands if group.isdisjoint(front)}|{front}
    assert len(islands)==11
    for group in islands:
        v=uv[list(group)].reshape(-1,1,2)
        others=np.delete(uv,list(group),0)
        x=others.reshape(-1,2)
        d=(np.roll(others,1,axis=1)-others).reshape(-1,2)
        k=np.clip(((v-x)*d).sum(2)/(d*d).sum(1),0,1)
        gap=min(gap,np.linalg.norm(v-x-k[:,:,None]*d,axis=2).min())
    print(name,'UV gap',gap,'islands',len(islands),'stretch',stretch)
    assert gap>=8
    tex=np.asarray(Image.open(io.BytesIO(m.image))).mean(2)[...,None]
    b=np.array([(i+1/3,j+1/3) for i in range(48) for j in range(48-i)])/48
    coords=np.c_[1-b.sum(1),b]@uv
    value=sample(tex,coords.reshape(-1,2)/1024).reshape(len(uv),-1).mean(1)
    inside,lip,dims=[],[],[]
    for i,(start,stop) in enumerate(zip([0,4,8,12],[4,8,12,17])):
        if not far: start,stop=15*i,15*i+15
        split=start+(2 if far else 4)
        inside.extend(value[split:stop])
        lip.extend(value[start:split])
        print(i,np.round(value[start:stop],2))
        dark=p[split:stop,:,:2].reshape(-1,2)
        dims.append(np.ptp(dark,0))
        if far:
            a,b,d=p[start,:,:2]
            c=p[start+1,2,:2]
            assert .06<c[1]-a[1]<.07 and .06<d[1]-b[1]<.07
            assert np.allclose([dark[:,0].min()-a[0],b[0]-dark[:,0].max()],.03,atol=1.0e-5)
    return dict(n=n,tex=sha(m.image),gap=gap,stretch=stretch,dims=np.array(dims),
                dark=np.mean(inside),light=np.mean(lip),hi=max(inside),lo=min(lip))

def check():
    a,b=map(audit,[0,1])
    print("Opening ratios, width and height", b['dims']/a['dims'])
    assert np.allclose(b['dims']/a['dims'],1.1,atol=.0001)
    assert all(m['hi']<102 and m['lo']>184 for m in [a,b])
    return a,b

def write_notes(a,b):
    tex=Image.open(io.BytesIO(atlas))
    assert tex.size==(1024,1024)
    assert Image.open(out/'sheet.png').size[0]==1600
    lum=np.asarray(tex).mean(2)
    (out/'notes.md').write_text(f"""# Cliff footholds

| File | Triangles | Shells | Loose pieces | Interior | Lip | UV gap | Max stretch |
|---|---:|---:|---:|---:|---:|---:|---:|
| sw-holes.glb | 110 | 1 | 0 | {a['dark']:.1f} | {a['light']:.1f} | {a['gap']:.2f} px | {a['stretch']:.3f}× |
| sw-holes-far.glb | 44 | 1 | 0 | {b['dark']:.1f} | {b['light']:.1f} | {b['gap']:.2f} px | {b['stretch']:.3f}× |

The 1024 × 1024 JPEG spans {lum.min():.1f}–{lum.max():.1f} in mean RGB out of 255. The table averages evenly sampled face means. Only the recess and lip UVs changed on the near mesh.

Far openings are 10% wider and taller than the near interior bounds in front view. Each lip extends 3 cm on either side. Heights from the bottom up are 6.86, 7.00, 6.30 and 6.60 cm. The outer edges, returns and cliff projection are unchanged.

The far crowns still look angular up close. To fit 44 triangles the front uses {b['n']} T-junctions. Their exported points are exactly collinear. Checks found zero overlapping faces and zero unmatched interior segments after splitting long edges at those points. The stacking rims and back remain open.

The sheet uses the written GLBs, six modules and a 1.80 m figure. At 15, 30 and 50 m it retains 75%, 60% and 45% of the unlit RGB contrast against pale mist. At 50 m the individual lips are faint.

## JPEG SHA-256

```
{sha(atlas)}  refs/walls.jpg
{a['tex']}  sw-holes.glb embedded JPEG
{b['tex']}  sw-holes-far.glb embedded JPEG
```
""")

if __name__=='__main__':check()
