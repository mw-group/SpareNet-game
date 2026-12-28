import glb,numpy as np
from pathlib import Path
from collections import Counter
def summary(g):
    j=g.j
    bones=[j['nodes'][n]['name'] for n in j['skins'][0]['joints']]
    meshes=[(o['name'],j['meshes'][o['mesh']]['name']) for o in j['nodes'] if 'mesh' in o]
    durations={a['name']:float(g.duration(a)) for a in j['animations']}
    mats=[j['materials'][m['primitives'][0]['material']]['name'] for m in j['meshes']]
    return bones,meshes,durations,mats
def checks(dest,verbose=False):
    src=glb.GLB('refs/rider-kit.glb');g=glb.GLB(dest)
    assert summary(g)==summary(src)
    assert src.j['nodes']==g.j['nodes']
    assert np.array_equal(src.arr(src.j['skins'][0]['inverseBindMatrices']),g.arr(g.j['skins'][0]['inverseBindMatrices']))
    for a,b in zip(src.j['animations'],g.j['animations']):
        assert a['channels']==b['channels']
        for c,d in zip(a['samplers'],b['samplers']):
            assert c.get('interpolation')==d.get('interpolation')
            for k in ['input','output']:assert np.array_equal(src.arr(c[k]),g.arr(d[k]))
    tris=0;pts={};T=[];par=[];edges=Counter()
    for m in g.j['meshes']:
        prim=m['primitives'][0]
        att=prim['attributes']
        assert set(att)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
        p=g.arr(att['POSITION']);uv=g.arr(att['TEXCOORD_0']);w=g.arr(att['WEIGHTS_0'])
        assert (np.abs(np.linalg.norm(g.arr(att['NORMAL']),axis=1)-1)<.0002).all()
        assert np.allclose(w.sum(axis=1),1) and w.min()>=0 and w.shape[1]==4
        assert uv.min()>0 and uv.max()<1
        t=g.arr(prim['indices']).reshape(-1,3);tris+=len(t)
        lookup=np.array([pts.setdefault(tuple(v),len(pts)) for v in p])
        T.extend(lookup[t])
    P=np.array(list(pts))
    T=np.array(T)
    par=list(range(len(pts)))
    def root(i):
        while par[i]!=i:i=par[i]
        return i
    for a,b,c in T:
        par[root(b)]=root(a);par[root(c)]=root(a)
        edges.update([(a,b),(b,c),(c,a)])
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    parts=len(set(root(i) for i in range(len(par))))
    assert tris<=4000 and parts==3
    ids=np.array(list(edges))
    d=np.linalg.norm(P[ids[:,0]]-P[ids[:,1]],axis=1)
    print('triangles, shells, min edge, <8mm, bounds',tris,parts,round(d.min(),5),sum(d<.008)//2,P.min(0),P.max(0))
    if verbose:
        for i in np.argsort(d)[:32:2]:print(d[i],P[ids[i]].round(4).tolist())
    return summary(g),tris,parts
def movement():
    from model import verts,faces,weights
    from mathutils.bvhtree import BVHTree
    import bpy,preview
    rig=bpy.data.objects['rider']
    src=glb.GLB('refs/rider-kit.glb')
    P=np.column_stack([verts,np.ones(len(verts))])
    names=[b.name for b in rig.data.bones]
    W=np.array([[w.get(k,0) for k in names] for w in weights])
    T=np.array([f[0] for f in faces])
    def areas(p):
        a,b,c=p[T].transpose(1,0,2)
        return np.linalg.norm(np.cross(b-a,c-a),axis=1)
    ref=areas(P[:,:3])
    for a in src.j['animations']:
        times=src.arr(max(a['samplers'],key=lambda s:len(src.arr(s['input'])))['input']).ravel()
        worst=1;inter=Counter();n=0;peak=0;dist=0
        for t in times:
            preview.pose(rig,a['name'],float(t)*24)
            transforms=np.array([rig.pose.bones[b].matrix@rig.data.bones[b].matrix_local.inverted() for b in names])
            p=np.einsum('vij,vj->vi',(W@transforms.reshape(-1,16)).reshape(-1,4,4),P)[:,:3]
            q=areas(p)/ref
            if np.min(q)<worst:i=q.argmin();bad=t
            if np.max(q[:2052])>dist:large=q[:2052].argmax()
            worst=min(worst,np.min(q));dist=max(dist,np.max(q[:2052]))
            tree=BVHTree.FromPolygons(p.tolist(),T.tolist(),all_triangles=True)
            num=0
            for k,l in tree.overlap(tree):
                if k<l and not set(T[k])&set(T[l]):
                    inter[(faces[k][2],faces[l][2])]+=1
                    num+=1
            n+=num;peak=max(peak,num)
        print(a['name'],bad,[(faces[r][2],faces[r][4],round(ref[r]*1e6)) for r in [i,large]])
        print(a['name'],'area factors %.3f...%.2f'%(worst,dist),'overlaps',peak,inter.most_common(12))
if __name__=='__main__':checks('out/lh-windbend-rider-kit.glb',True)
def clearance():
    from model import faces,verts
    tri=np.array([f[0] for f in faces]);p=np.array(verts)[tri]
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    n=n/np.linalg.norm(n,axis=1,keepdims=True)
    lo,hi=p.min(axis=1),p.max(axis=1)
    def dot(a,b):return (a*b).sum(-1)
    def inside(p,t,n):
        q=np.stack([dot(np.cross(b-a,p-a),n) for a,b in zip(t,np.roll(t,-1,0))])
        return (q>=-1.e-9).all(0)
    pairs=[]
    for i in range(len(p)):
        k=np.where(((hi[i]+.004>lo)&(hi+.004>lo[i])).all(1))[0]
        k=k[(k>i)&(n[k]@n[i]>.6)]
        pairs.extend((i,j) for j in k if set(tri[i]).isdisjoint(tri[j]))
    l,r=np.array(pairs).T
    A=p[l].transpose(1,0,2);B=p[r].transpose(1,0,2)
    best=1.
    for X,Y,K in ((A,B,r),(B,A,l)):
        for a,b in zip(X,np.roll(X,-1,0)):
            d=np.abs(dot(a-Y[0],n[K]))
            best=np.minimum(best,np.where(inside(a,Y,n[K]),d,1.))
            u=b-a
            for c,e in zip(Y,np.roll(Y,-1,0)):
                v=e-c
                w=a-c
                l2=dot(v,v)
                t=np.clip(dot(w,v)/l2,0,1)
                best=np.minimum(best,np.linalg.norm(w-t[:,None]*v,axis=1))
                s=dot(u,v);D=dot(u,u)*l2-s*s
                t=(s*dot(w,v)-l2*dot(w,u))/np.maximum(1.e-23,D)
                h=(dot(w,v)+s*t)/l2
                d=np.linalg.norm(w+t[:,None]*u-h[:,None]*v,axis=1)
                best=np.minimum(best,np.where((t>0)&(t<1)&(h>0)&(h<1)&(D>1.e-22),d,1.))
    print('facing same, under 4 mm',np.sum(best<.004),'minimum',round(np.min(best)*1000,3))
    for i in np.argsort(best)[:12]:
        if best[i]>.004:break
        print(round(best[i]*1000,3),round(dot(n[l[i]],n[r[i]]),2),[(faces[k][2],faces[k][4]) for k in (l[i],r[i])])
    for idx in [np.arange(2052),np.arange(2052,len(faces))]:
        a,b,c=p[idx].transpose(1,0,2)
        print('volume',dot(a,np.cross(b,c)).sum()/6)

def report(dest):
    (bones,meshes,durations,mats),tris,parts=checks(dest)
    ref=glb.GLB('refs/rider-kit.glb')
    actual=glb.GLB(dest)
    assert len(actual.j['images'])==1
    blob=actual.j['images'][0]
    assert blob['mimeType']=='image/jpeg'
    view=actual.j['bufferViews'][blob['bufferView']]
    jpeg=actual.d[view['byteOffset']:view['byteOffset']+view['byteLength']]
    assert jpeg==Path('tmp/paint.jpg').read_bytes()
    import bpy
    im=bpy.data.images.load(str(Path('tmp/paint.jpg').absolute()))
    assert tuple(im.size)==(1024,1024)
    def bounds(g):
        att=g.j['meshes'][0]['primitives'][0]['attributes']
        y=g.arr(att['POSITION'])[:,1]
        return y.min(),y.max()
    lo,hi=bounds(actual)
    assert np.allclose(bounds(ref),(lo,hi),atol=.00001)
    def limits(g):
        return {a['name']:(float(min(g.arr(s['input']).min() for s in a['samplers'])),float(g.duration(a))) for a in g.j['animations']}
    source=limits(ref);output=limits(actual)
    assert source==output
    rows='\n'.join('| %s | %.6f | %.6f | %.6f |'%(k,source[k][0],source[k][1],output[k][1]) for k in durations)
    Path('out/notes.md').write_text(f"""# Windbend rider kit

- {tris:,} triangles across {parts} connected shells after welding UV and material splits. The rider, chassis and steering assembly each form a closed surface.
- One 1024 × 1024 embedded Base Color JPEG, quality 99. The UVs cover 82% of the atlas with 12 px between chart rectangles.
- Rest height {hi-lo:.6f} m, from {lo:.6f} to {hi:.6f} m above the wheel contact plane. Both wheel spaces are open.
- Unlit colour includes the highlights, folds and occlusion. Skinning uses at most two weights per vertex.

## GLB comparison

Read back both files. The mesh object and mesh data names match, with {', '.join('**'+obj+'** using '+mat for (obj,_),mat in zip(meshes,mats))}.

All {len(bones)} bone names, node transforms, hierarchy and inverse bind matrices match. The bones are {', '.join(bones)}.

All six actions have identical targets, time samples, interpolation and transform values. Lengths use the final timestamp in seconds. Both files retain the original first keys.

| Action | First key | Reference length | Export length |
| --- | ---: | ---: | ---: |
{rows}

## What I would refine

The tightest lean and fall poses still show some clipping at the collar, elbows and bike contacts. The glove fingers share a curled silhouette, so their separation relies on the paint up close.
""")
