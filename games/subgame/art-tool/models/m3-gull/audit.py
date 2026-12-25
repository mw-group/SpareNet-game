"""Exercise sampled skinning directly from the GLB, including split UVs."""
import numpy as np
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree
from collections import Counter
from inspectglb import read
from preserve import stream,clips
def audit(file):
    g,b=read(file)
    buf=lambda i:stream(g,b,i)
    skin=g['skins'][0]
    idx=[];faces=[];lookup={}
    for prim in g['meshes'][0]['primitives']:
        attr={k:buf(a) for k,a in prim['attributes'].items()}
        merge=[]
        for v,w,j,uv in zip(*(attr[k] for k in ('POSITION','WEIGHTS_0','JOINTS_0','TEXCOORD_0'))):
            w0=np.zeros(len(skin['joints']))
            np.add.at(w0,j,w)
            k=tuple(v)
            if k in lookup:
                assert np.allclose(idx[lookup[k]][1],w0,atol=1e-5)
            else:
                lookup[k]=len(idx);idx.append((np.r_[v,1.],w0))
            merge.append(lookup[k])
        faces.extend(np.array(merge)[buf(prim['indices']).reshape(-1,3)].tolist())
    vertices=np.asarray([p[0] for p in idx])
    weights=np.asarray([p[1] for p in idx])
    keys=[set(f) for f in faces]
    E=Counter((f[j-1],f[j]) for f in faces for j in range(3))
    assert all(E[x,y]==E[y,x]==1 for x,y in E)
    edge=np.array(list(E))
    mm=np.linalg.norm(vertices[edge[:,0]]-vertices[edge[:,1]],axis=1)*1000
    print('minimum edge length',round(float(mm.min()),3),'mm')
    assert mm.min()>=14
    link=[[] for _ in idx]
    for x,y in E:link[x].append(y)
    unseen=set(range(len(idx)));parts=[]
    while unseen:
        stack=[unseen.pop()]
        for i in stack:
            for k in link[i]:
                if k in unseen:
                    unseen.remove(k);stack.append(k)
        parts.append(stack)
    print('Shell sizes from GLB after stitching splits',list(map(len,parts)))
    assert len(parts)==2
    bag=min(parts,key=len)
    bagtree=BVHTree.FromPolygons(vertices[:,:3],[f for f in faces if f[0] in bag],all_triangles=True)
    closest=min(bagtree.find_nearest(Vector(p[:3]))[3] for i,p in enumerate(vertices) if i not in bag)
    print('Rest body vertex to satchel',round(closest*1000,3),'mm')
    mats=buf(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    parent={k:i for i,n in enumerate(g['nodes']) for k in n.get('children',[])}
    def matrices(d):
        t=d['translation'];q=d['rotation'];s=d['scale']
        return np.array(Matrix.LocRotScale(Vector(t),Quaternion((q[3],q[0],q[1],q[2])).normalized(),Vector(s)))
    total=0;collide={}
    for a in g['animations']:
        start,end=clips(g)[a['name']]
        times=np.arange(round(start*24),round(end*24)+1)/24
        tracks=[{} for n in g['nodes']]
        for channel in a['channels']:
            sam=a['samplers'][channel['sampler']]
            t=buf(sam['input']).ravel()
            values=buf(sam['output'])
            if channel['target']['path']=='rotation':
                sign=np.r_[1,np.cumprod(np.where((values[1:]*values[:-1]).sum(1)<0,-1,1))]
                values=values*sign[:,None]
            # All non-constant channels were already sampled on export.
            tracks[channel['target']['node']][channel['target']['path']]=np.array([np.interp(times,t,row) for row in values.T]).T
        for k in range(len(times)):
            m={}
            def world(j):
                if j not in m:
                    local=matrices({key:d[k] for key,d in tracks[j].items()})
                    m[j]=world(parent[j])@local if j in parent and tracks[parent[j]] else local
                return m[j]
            transform=np.stack([world(j) for j in skin['joints']])@mats
            p=np.einsum('ij,jnk,ik->in',weights,transform,vertices,optimize=True)[:,:3]
            assert np.isfinite(p).all()
            dist=np.linalg.norm(p[edge[:,0]]-p[edge[:,1]],axis=1)
            assert dist.min()>.001
            bvh=BVHTree.FromPolygons(p,faces,all_triangles=True)
            hit=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not(keys[i]&keys[j])]
            if hit:collide[a['name'],k+1]=len(hit)
            total+=1
    print('Directly skinned frames',total,'nonadjacent contacts',collide)
    assert not collide
