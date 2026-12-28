import numpy as np
from collections import defaultdict
def test(P,N,T):
    # UV margin between connected components by exact segment-endpoint distances
    E=defaultdict(list)
    for i,(p,u,k) in enumerate(T):
        for j in range(3):
            E[tuple(sorted([(p[a],tuple(u[a])) for a in [j-1,j]]))].append(i)
    f=list(range(len(T)))
    def root(i):
        while i!=f[i]:
            f[i]=f[f[i]]
            i=f[i]
        return i
    for v in E.values():
        if len(v)==2:f[root(v[0])]=root(v[1])
    boundary=[(a[1],b[1],root(l[0])) for (a,b),l in E.items() if len(l)==1]
    print('UV charts',len(set(map(root,f))))
    A,B,C=map(np.array,zip(*boundary))
    AB=B-A
    near=[]
    for i in set(C):
        a=A[C!=i]
        d=AB[C!=i]
        for p in np.vstack((A[C==i],B[C==i])):
            u=p-a
            point=a+np.clip(np.sum(u*d,1)/np.sum(d*d,1),0,1)[:,None]*d
            ds=np.linalg.norm(point-p,axis=1)
            j=ds.argmin()
            near.append((round(ds[j],4),T[i][2],p.round(2),point[j].round(2)))
    print('Minimum UV spacing',sorted(near,key=lambda row: row[0])[:4])
    pp=np.array([t[0] for t in T])
    a,b,c=P[pp].transpose(1,0,2)
    fn=np.cross(b-a,c-a)
    area=np.linalg.norm(fn,axis=1)
    print('Min area',area.min()/2)
    fn/=area[:,None]
    edges=defaultdict(list)
    for i,t in enumerate(pp):
        for j in range(3):edges[tuple(sorted((t[j-1],t[j])))].append(i)
    dd=sorted([(np.dot(fn[i],fn[j]),i,j) for i,j in edges.values()])
    print('Worst folds')
    for d,i,j in dd[:5]: print(round(d,3),T[i][2],P[pp[i]].mean(0).round(3),T[j][2],P[pp[j]].mean(0).round(3))
    # check nonadjacent centroids along normals
    cent=(a+b+c)/3
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    bvh=BVHTree.FromPolygons(P,pp,all_triangles=True)
    sim=[]
    for i,m in enumerate(cent):
        for s in [-1,1]:
            d=fn[i]*s
            _,_,j,t=bvh.ray_cast(Vector(m+.00001*d),Vector(d),.02)
            if t is not None and np.dot(fn[i],fn[j])>0:
                sim.append((i,j,round(t,4),T[i][2]))
    print('Near parallel hits',len(sim),sim[:10])

def finalize_glb(filename,tri_count):
    """Validate the exported GLB, folding identical sampler/image pairs."""
    import json,struct
    with open(filename,'rb') as src:raw=src.read()
    length,=struct.unpack_from('<I',raw,12)
    doc=json.loads(raw[20:20+length])
    rest=raw[20+length:]
    assert all(t==doc['textures'][0] for t in doc['textures'])
    assert len(doc['images'])==1 and doc['images'][0]['mimeType']=='image/jpeg'
    doc['textures']=doc['textures'][:1]
    total=0
    bounds={}
    assert len(doc['nodes'])==len(doc['materials'])==len(doc['meshes'])==2
    assert not any(n in doc for n in ('cameras','animations','skins','extensionsUsed'))
    for node in doc['nodes']:
        assert set(node)=={'name','mesh'}
        name=node['name']
        mesh=doc['meshes'][node['mesh']]
        assert name==mesh['name']
        prim,=mesh['primitives']
        assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'} and 'targets' not in prim
        mat=doc['materials'][prim['material']]
        assert mat['name']=={'hull':'solid','hull-light':'lit_shine'}[name]
        mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
        total+=doc['accessors'][prim['indices']]['count']//3
        pos=doc['accessors'][prim['attributes']['POSITION']]
        bounds[name]=np.array([pos['min'],pos['max']])
    assert total==tri_count<=4000
    with open('refs/pepper.glb','rb') as f:ref=f.read()
    size=struct.unpack_from('<I',ref,12)[0]
    reference=json.loads(ref[20:20+size])
    for node in reference['nodes']:
        name=node['name']
        pos=reference['accessors'][reference['meshes'][node['mesh']]['primitives'][0]['attributes']['POSITION']]
        limits=np.array([pos['min'],pos['max']])
        extent=np.ptp(limits,axis=0)
        err=(np.ptp(bounds[name],axis=0)-extent)/extent
        print(name, 'size change %',np.round(err*100,3))
        assert np.max(abs(err))<.02 and np.max(abs(limits-bounds[name])/extent)<.02
    data=json.dumps(doc,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    with open(filename,'wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,20+len(data)+len(rest),len(data),b'JSON')+data+rest)

def check_tyres(P,T):
    """Clip the skin to each reference wheel's width, then check clearance radially."""
    ij=[p for p,uv,k in T]
    for x,y,z,w,r in [(-1.145,-.35,-1.02,.085,.22),(1.145,-.35,-1.02,.085,.22),(0,-1.85,-1.,.09,.2)]:
        near=10.
        points=P-[x,y,z]
        for ids in ij:
            tri=points[ids]
            if tri[:,0].min()>w or tri[:,0].max() < -w or tri[:,2].min()>.42:continue
            for side in (-1,1):
                q=[]
                for a,b in zip(tri,np.roll(tri,1,0)):
                    if (a[0]*side>w)!=(b[0]*side>w):
                        q.append(a+(b-a)*(side*w-a[0])/(b[0]-a[0]))
                    if b[0]*side<=w:q.append(b)
                tri=q
            if len(tri)<3:continue
            poly=np.array(tri)[:,1:]
            d=np.roll(poly,1,0)-poly
            t=np.clip(-np.sum(d*poly,axis=1)/(np.sum(d*d,axis=1)+1e-16),0,1)
            cross=d[:,0]*poly[:,1]-d[:,1]*poly[:,0]
            assert not (np.all(cross>0) or np.all(cross<0))
            near=min(near,np.linalg.norm(poly+t[:,None]*d,axis=1).min())
        print('Tyre centre',x,y,z,'radial clearance in metres',near-r)
        assert near>r
