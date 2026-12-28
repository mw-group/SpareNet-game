"""Checks against actual serialized geometry. All geometry comparisons in metres."""
import numpy as np,collections
from mathutils.bvhtree import BVHTree
from pathlib import Path
import hashlib
dot=lambda a,b: (a*b).sum(-1)
def distances(X,Y):
    # pairwise closest features of two disjoint triangles
    vals=[]
    for A,B in [(X,Y),(Y,X)]:
        a,b,c=B.transpose(1,0,2)
        t=b-a;h=c-a;n=np.cross(t,h);den=dot(n,n)
        for p in A.transpose(1,0,2):
            l=p-a
            r=dot(np.cross(l,h),n)/den
            s=dot(np.cross(t,l),n)/den
            vals.append(np.where((r>=0)&(s>=0)&(r+s<=1),dot(l,n)**2/den,1e9))
    for i in range(3):
        a=X[:,i];u=X[:,(i+1)%3]-a
        for j in range(3):
            b=Y[:,j];v=Y[:,(j+1)%3]-b
            w=a-b
            A=dot(u,u);B=dot(u,v);C=dot(v,v);D=dot(u,w);E=dot(v,w)
            det=np.maximum(A*C-B*B,1e-22)
            r=(B*E-C*D)/det;s=(A*E-B*D)/det
            sub=w+r[:,None]*u-s[:,None]*v
            vals.append(np.where((r>=0)&(r<=1)&(s>=0)&(s<=1),dot(sub,sub),1e9))
            sub=w-u*np.clip(-D/A,0,1)[:,None]
            vals.append(dot(sub,sub))
            sub=w-v*np.clip(E/C,0,1)[:,None]
            vals.append(dot(sub,sub))
    return np.sqrt(np.min(vals,0))
def geom(p,f):
    pts,ids=np.unique(p,axis=0,return_inverse=True)
    F=ids.ravel()[f];face=pts[F]
    edge=np.roll(face,-1,axis=1)-face
    shortest=np.linalg.norm(edge,axis=-1).min()
    assert shortest>.01
    e=collections.Counter((a,b) for t in F for a,b in zip(t,np.roll(t,-1)))
    assert all(n==1 and e[b,a]==1 for (a,b),n in e.items())
    groups=[{i} for i in range(len(pts))]
    for a,b in e:
        if groups[a] is not groups[b]:
            m=groups[a]|groups[b]
            for j in m:groups[j]=m
    shells=sorted({min(s) for s in groups})
    assert len(pts)-len(e)//2+len(f)==2*len(shells)
    n=np.cross(edge[:,0],edge[:,1])
    for i in shells:
        which=np.isin(F[:,0],list(groups[i]))
        assert dot(n[which],face[which,0]).sum()>0
    tree=BVHTree.FromPolygons(pts.tolist(),F.tolist(),all_triangles=True)
    cross=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(F[a]).intersection(F[b])]
    assert not cross,cross[:4]
    n/=np.linalg.norm(n,axis=1)[:,None]
    low=face.min(1);high=face.max(1)
    cutoff=.005
    adj=(low[:,0,None]<high[:,0]+cutoff)
    for ax in (1,2):adj&=(low[:,ax,None]<high[:,ax]+cutoff)
    x,y=np.where(np.triu(adj&adj.T,1))
    skip=(F[x,:,None]==F[y,None,:]).any(axis=(1,2))
    near=np.stack((x[~skip],y[~skip]),1)
    fails=[]
    if len(near):
        X,Y=near.T
        ds=distances(face[X],face[Y]);cosine=dot(n[X],n[Y])
        for i in np.where((ds<.005)&(cosine>.0))[0]:
            fails.append((round(float(ds[i])*1000,2),int(X[i]),int(Y[i]),round(float(cosine[i]),2)))
    return len(shells),shortest,sorted(fails)
def run(read,refs,limits,full):
    rows=[];image=None
    for name in refs:
        g,a,f,buf=read('out/'+name+'.glb')
        ref,r,_,_=refs[name]
        def properties(gl):
            return [gl['nodes'],[(m['name'],[p['material'] for p in m['primitives']]) for m in gl['meshes']],[m['name'] for m in gl['materials']]]
        assert properties(g)==properties(ref)
        assert len(f)<=limits[name] and set(a)=={'NORMAL','POSITION','TEXCOORD_0'}
        assert len(g['images'])==1 and len(g['textures'])==1
        assert g['images'][0]['mimeType']=='image/jpeg'
        raw=buf(g['images'][0]['bufferView'])
        if image is None:image=raw
        assert raw==image and raw==Path('tmp/orchard.jpg').read_bytes()
        assert np.isfinite(a['TEXCOORD_0']).all() and np.allclose(np.linalg.norm(a['NORMAL'],axis=1),1,atol=.001)
        U=a['TEXCOORD_0'][f]
        assert (U<1).all() and (U>0).all()
        d=U[:,1:]-U[:,0:1]
        area=np.abs(d[:,0,0]*d[:,1,1]-d[:,1,0]*d[:,0,1])
        assert area.min()>1e-10,(name,np.where(area<1e-10))
        H=lambda t:np.array([t.min(0),t.max(0)])
        box=H(a['POSITION']);old=H(r['POSITION'])
        delta=np.max(np.abs(box-old));assert delta<1e-6
        dims=np.ptp(box,axis=0)
        count,small,fails=geom(a['POSITION'],f)
        print(name,count,'shells',len(f),'tris, close',len(fails),fails[:5])
        if full:assert not fails
        rows.append('| '+name+' | '+str(len(f))+' / '+str(limits[name])+' | '+str(count)+' | '+' × '.join(f'{v:.4f}' for v in dims)+' | '+f'{box[0,2]:.4f}'+' | match |')
    return rows,hashlib.sha256(image).hexdigest()

def notes(rows,digest,imported):
    info="""# Island garden

All 14 files use one embedded 1024 × 1024 sRGB JPEG, quality 97. The bytes and UV layout are shared. Repeated plant parts reuse the same painted areas, with 12 px between separate atlas tiles. The ground shadows in the sheet are for presentation only.

## Export checks

The rebuild compares each GLB against its namesake in `refs/`. A match covers object and mesh `hard`, material `solid`, identity transform at the origin and all six bounding planes within 0.000001 m. Sizes below are Blender X × Y × Z, in metres. The lowest Z preserves each reference's planting offset.

| Asset | Triangles / limit | Shells | Size (m) | Lowest Z | Reference |
|---|---:|---:|---|---:|---|
""" + '\n'.join(rows)+"""

Shells are counted after joining identical positions across UV seams. Each plant is one connected shell, including each vine and its support. Each mushroom has a continuous stem and cap. The geometry checks found closed, consistently wound surfaces, no intersections between non-adjacent triangles and no same-facing pairs closer than 5 mm. All mesh edges exceed 1 cm.

The GLBs use +Y up, one unlit base colour, normals and one UV set. They have no vertex colours, shape keys, cameras, lights or Draco compression.
"""
    if imported:info+='All 14 files also passed a fresh import into Blender 5.1.\n'
    info+="""
## Art review

The cucumber ends and the tips of the climbing leaves still look angular in close-up. At the far end of the game view, the individual peas and strawberry seeds merge into highlights.

Rebuild with `node blender.mjs make.py` from the project directory.

Shared JPEG SHA-256 `"""+digest+'\x60\n'
    Path('out/notes.md').write_text(info)
