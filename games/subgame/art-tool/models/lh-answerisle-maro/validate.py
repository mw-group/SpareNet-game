"""Numerical checks of the actual file, including sub-frame skinning."""
from deliver import read,stream,DST
import numpy as np
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree

def uv_clearance(uv,faces):
    # Connected components of UV triangles, with a shared edge linking triangles.
    pts,remap=np.unique(uv*1024,axis=0,return_inverse=True)
    tri=remap.reshape(-1)[faces]
    roots=list(range(len(faces)))
    def root(i):
        while i!=roots[i]:i=roots[i]
        return i
    edges={}
    for i,t in enumerate(tri):
        for a,b in zip(t,np.roll(t,1)):
            e=tuple(sorted((a,b)))
            if e in edges:
                j=edges.pop(e)
                roots[root(i)]=root(j)
            else:edges[e]=i
    boundary={}
    for edge,i in edges.items():
        boundary.setdefault(root(i),[]).append(edge)
    dist=1.e6
    def closest(e,x):
        a,b=e.transpose(1,0,2)
        d=b-a
        v=x[:,None]-a[None]
        t=np.clip((v*d).sum(2)/((d*d).sum(1))[None],0,1)
        return np.linalg.norm(v-t[:,:,None]*d,axis=2).min()
    groups=[pts[edges] for edges in boundary.values()]
    for j,g in enumerate(groups):
        for h in groups[:j]:
            lo=g.min((0,1))-h.max((0,1))
            hi=h.min((0,1))-g.max((0,1))
            if max(lo.max(),hi.max())>dist:continue
            dist=min(dist,closest(g,h.reshape(-1,2)),closest(h,g.reshape(-1,2)))
    print('UV islands',len(groups),'minimum distance',dist)
    assert dist>=7.999
    return len(groups),dist

def audit():
    doc,data=read(DST)
    get=lambda k:stream(doc,data,k)
    attrs=doc['meshes'][0]['primitives'][0]['attributes']
    V=get(attrs['POSITION'])
    vertices,idx=np.unique(V,axis=0,return_inverse=True)
    weld=idx.reshape(-1)
    rawfaces=get(4).reshape(-1,3)
    tri=weld[rawfaces]
    a,b,c=vertices[tri.T]
    print('volume',np.sum(a*np.cross(b,c))/6)
    islands,spacing=uv_clearance(get(attrs['TEXCOORD_0']),rawfaces)
    arm=doc['skins'][0]
    inv=get(arm['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    w=get(attrs['WEIGHTS_0'])
    j=get(attrs['JOINTS_0'])
    weights=np.zeros((len(w),len(arm['joints'])))
    np.add.at(weights,(np.arange(len(w))[:,None],j),w)
    full=np.zeros((len(vertices),weights.shape[1]))
    full[weld]=weights
    assert np.allclose(full[weld],weights)
    parent={c:i for i,node in enumerate(doc['nodes']) for c in node.get('children',[])}
    v=np.c_[vertices,np.ones(len(vertices))]
    faces=tri.tolist()
    checked=0
    for action in doc['animations']:
        sampler=action['samplers']
        keys=[(get(s['input']).ravel(),get(s['output']),s.get('interpolation','LINEAR')) for s in sampler]
        time=max(ts[-1] for ts,x,t in keys)
        results=[]
        smallest=1.
        num=round(time*48)+1
        for frame in range(num):
            t=frame/48
            values=[node.copy() for node in doc['nodes']]
            for ch in action['channels']:
                n=ch['target'];path=n['path']
                ts,x,mode=keys[ch['sampler']]
                e=np.searchsorted(ts,t,side='right')
                if not e or mode=='STEP' or e==len(ts):
                    p=x[max(0,e-1)]
                else:
                    dt=float((t-ts[e-1])/(ts[e]-ts[e-1]))
                    if path=='rotation':
                        m,nq=[Quaternion([r[3],*r[:3]]).normalized() for r in x[e-1:e+1]]
                        p=m.slerp(nq,min(1,max(0,dt)))
                        p=[p.x,p.y,p.z,p.w]
                    else:p=x[e-1]*(1-dt)+x[e]*dt
                values[n['node']][path]=p
            world={}
            def transform(i):
                if i not in world:
                    o=values[i];r=o.get('rotation',[0,0,0,1])
                    loc=Matrix.LocRotScale(Vector(o.get('translation',[0,0,0])),Quaternion([r[3],*r[:3]]).normalized(),Vector(o.get('scale',[1,1,1])))
                    world[i]=transform(parent[i])@loc if i in parent else loc
                return world[i]
            bones=np.array([np.asarray(transform(i)) for i in arm['joints']])@inv
            pos=np.einsum('vk,kij,vj->vi',full,bones[:,:3,:],v,optimize=True)
            bvh=BVHTree.FromPolygons(pos,faces,all_triangles=True)
            pairs=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(faces[i]).intersection(faces[j])]
            if pairs:results.append((frame,len(pairs)))
        print(action['name'],num,'samples at 48 Hz',results[:10])
        assert not results
        checked+=num
    return islands,spacing,checked
