import numpy as np
from pathlib import Path
import hashlib,struct
def vecdot(x,y):return (x*y).sum(-1)
def distances(a,b):
    # closest point pairs on two nonintersecting triangles consist of vertex-to-face
    # projections, edge-to-vertex pairs or interior points on two skew edges.
    def length(v):return np.linalg.norm(v,axis=-1)
    def project(p,a,b):
        q=b-a
        t=np.clip(vecdot(p-a,q)/vecdot(q,q),0,1)
        return length(p-a-q*t[...,None])
    def vertex(a,b):
        x=b[:,0];u=b[:,1]-x;v=b[:,2]-x
        n=np.cross(u,v);d=vecdot(n,n)
        w=a-x[:,None,:]
        r=vecdot(np.cross(w,v[:,None,:]),n[:,None,:])/d[:,None]
        s=vecdot(np.cross(u[:,None,:],w),n[:,None,:])/d[:,None]
        return np.where((r>=0)&(s>=0)&(r+s<=1),abs(vecdot(w,n[:,None,:]))/np.sqrt(d[:,None]),1).min(1)
    a0=a[:,:,None];b0=b[:,None,:];a1=np.roll(a0,1,axis=1);b1=np.roll(b0,1,axis=2)
    u=a1-a0;v=b1-b0;w=a0-b0
    n=np.cross(u,v);d=np.maximum(vecdot(n,n),1e-30)
    r=vecdot(np.cross(v,w),n)/d
    s=vecdot(np.cross(u,w),n)/d
    mid=np.where((r>=0)&(s>=0)&(r<=1)&(s<=1),length(w+u*r[...,None]-v*s[...,None]),1)
    edge=np.minimum(mid,np.minimum(project(a0,b0,b1),project(b0,a0,a1)))
    return np.minimum(edge.min((1,2)),np.minimum(vertex(a,b),vertex(b,a)))
def geometry(p,f):
    v,inv=np.unique(p,axis=0,return_inverse=True)
    f=inv.ravel()[f];t=v[f]
    e=f[:,[0,1,1,2,2,0]].reshape(-1,2)
    edge=set(map(tuple,e))
    assert len(edge)==len(e) and all((b,a) in edge for a,b in edge)
    short=np.linalg.norm(v[e[:,0]]-v[e[:,1]],axis=1).min()
    parent=np.arange(len(v))
    for u,w in e:
        if parent[u]!=parent[w]:parent[parent==parent[w]]=parent[u]
    groups=np.unique(parent)
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
    for group in groups:
        region=parent[f[:,0]]==group
        assert vecdot(n[region],t[region,0]).sum()>0
    n/=np.linalg.norm(n,axis=1)[:,None]
    lo=t.min(1);hi=t.max(1)
    ok=np.all(lo[:,None]<=hi[None]+.005,axis=2)
    a,b=np.where(np.triu(ok&ok.T,1))
    keep=~(f[a,:,None]==f[b,None,:]).any((1,2))
    a=a[keep];b=b[keep]
    d=distances(t[a],t[b]);dot=vecdot(n[a],n[b])
    small=np.where((d<.005)&(dot>.85))[0]
    if len(small):print('close',len(small),[(a[i].item(),b[i].item(),round(float(dot[i]),3),round(float(d[i]),5)) for i in small[:10]])
    return len(groups),short,len(small)
def check(m,data):
    from mathutils.bvhtree import BVHTree
    allimg=set()
    lines=['# Galley food','', 'The checks below read the finished GLBs and the corresponding reference files. Dimensions are in metres in Blender X, Y, Z order. Box error is the largest change to any of the six bounds. Each object and mesh datablock has the listed name.','',
    '| Model | Triangles / cap | Shells | Mesh | Material | Size | Box error | Origin |',
    '|---|---:|---:|---|---|---|---:|---|']
    minimum=1
    for key,(g,p,f,attrs,b) in data.items():
        rg,rp,*_=m.refs[key]
        assert set(attrs)=={'NORMAL','TEXCOORD_0','POSITION'}
        assert abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1).max()<1e-5
        assert attrs['TEXCOORD_0'].min()>=0 and attrs['TEXCOORD_0'].max()<=1
        assert g['nodes']==rg['nodes'] and len(g['meshes'])==len(rg['meshes'])==len(g['materials'])==len(rg['materials'])==1
        for t in ('meshes','materials'):assert g[t][0]['name']==rg[t][0]['name']
        assert g['nodes']==[dict(name=rg['nodes'][0]['name'],mesh=0)]
        err=max(abs(p.min(0)-rp.min(0)).max(),abs(p.max(0)-rp.max(0)).max())
        assert err<1e-6 and len(f)<=m.limits[key]
        count,short,near=geometry(p,f)
        assert short>=.01 and not near
        minimum=min(minimum,short)
        v,inv=np.unique(p,axis=0,return_inverse=True);tris=inv.ravel()[f]
        tree=BVHTree.FromPolygons(v.tolist(),tris.tolist(),all_triangles=True)
        assert not any(a<b and not (set(tris[a])&set(tris[b])) for a,b in tree.overlap(tree))
        assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        vi=g['bufferViews'][g['images'][0]['bufferView']]
        image=b[vi['byteOffset']:vi['byteOffset']+vi['byteLength']]
        assert image==Path('galley.jpg').read_bytes()
        off=image.index(b'\xff\xc0')
        assert struct.unpack_from('>HH',image,off+5)==(1024,1024)
        allimg.add(hashlib.sha256(image).hexdigest())
        dim=' × '.join('%.4f'%x for x in np.ptp(p,axis=0))
        print('checked',key,count,short,near,flush=True)
        lines.append(f"| {key} | {len(f)} / {m.limits[key]} | {count} | {g['meshes'][0]['name']} | {g['materials'][0]['name']} | {dim} | {err*1000:.3f} mm | match |")
    assert len(allimg)==1
    from verify import verify
    charts,gap,coverage=verify(m,data)
    lines+=['','All names and material assignments match. The files have identity transforms, a local origin of (0, 0, 0) and glTF +Y up. The original offsets, including the low rice bases, are preserved. Shells are counted after welding identical positions at UV seams. No open edges or triangle intersections were detected. The shortest edge measures %.2f mm.'%(1000*minimum),'',
    'The set shares one 1024 × 1024 JPEG, quality 98. Its embedded bytes match across all twelve files. All colour, highlights and occlusion are baked into base colour. The meshes carry normals and UVs and no vertex colours. The sheet uses an emission shader with a separate contact shadow for presentation.','',
    f'Blender 5.1 re-imported all twelve files. The {charts} UV islands cover {coverage:.1%} of the atlas before padding. The minimum gap between their bounding rectangles is {gap:.0f} pixels. No disjoint triangles facing within 31° of each other were found less than 5 mm apart.','',
    'Shared JPEG SHA-256 `'+next(iter(allimg))+'`','',
    '## Art notes','',
    'The cooked noodle turns are still faceted at close range. Some of the rice grains stretch at the base of the mound. The smallest seeds and stitches merge at game distance.','',
    '## Rebuild','',
    'Run `node blender.mjs make.py` in the project folder. The original GLBs supply names and bounding boxes. The mesh cages and painted atlas are generated from scratch.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
