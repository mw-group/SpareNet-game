import numpy as np, struct, json, hashlib
from pathlib import Path
from mathutils.geometry import closest_point_on_tri
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter

def unpack(f):
    b=Path(f).read_bytes()
    assert b[:4]==b'glTF' and len(b)==struct.unpack_from('<I',b,8)[0]
    n,=struct.unpack_from('<I',b,12)
    return json.loads(b[20:20+n]),b[28+n:]
def blob(j,b,i):
    v=j['bufferViews'][i]
    k=v.get('byteOffset',0)
    return b[k:k+v['byteLength']]
def data(j,b,i):
    a=j['accessors'][i]
    raw=blob(j,b,a['bufferView'])
    dim=dict(VEC3=3,VEC2=2,SCALAR=1)[a['type']]
    arr=np.frombuffer(raw,dtype={5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],count=a['count']*dim,offset=a.get('byteOffset',0))
    return arr.reshape(a['count'],dim)
def audit_mesh(verts,tri):
    p,inv=np.unique(verts,axis=0,return_inverse=True)
    p=p.astype(float)
    f=inv.ravel()[tri].reshape(-1,3)
    points=p[f]
    n=np.cross(points[:,1]-points[:,0],points[:,2]-points[:,0])
    area=np.linalg.norm(n,axis=1)
    assert area.min()>0
    n/=area[:,None]
    directed=Counter((a,b) for face in f for a,b in zip(face,np.roll(face,-1)))
    assert all(num==1 and directed[b,a]==1 for (a,b),num in directed.items())
    graph={i:{i} for i in range(len(p))}
    for a,b in directed:
        if graph[a] is graph[b]:continue
        group=graph[a]|graph[b]
        for k in group:graph[k]=group
    shells=len(set(map(id,graph.values())))
    shortest=min(np.linalg.norm(p[a]-p[b]) for a,b in directed)
    height=(area/np.linalg.norm(points-np.roll(points,1,axis=1),axis=2).max(1)).min()
    # All pairs of triangles with axis-aligned boxes closer than 4 cm.
    tree=BVHTree.FromPolygons(p,f,all_triangles=True,epsilon=.041)
    pairs=sorted({(a,b) for a,b in tree.overlap(tree) if a<b and not set(f[a])&set(f[b])})
    cross=BVHTree.FromPolygons(p,f,all_triangles=True)
    intersections=[(a,b) for a,b in cross.overlap(cross) if a<b and not set(f[a])&set(f[b])]
    # Intersections opposite a shared corner also count. Check each open
    # edge segment against all triangles that own neither of its endpoints.
    edges=np.array([(a,b) for a,b in directed if a<b])
    v0=p[edges[:,0]][:,None,:]
    ray=p[edges[:,1]][:,None,:]-v0
    e1,e2=points[:,1]-points[:,0],points[:,2]-points[:,0]
    h=np.cross(ray,e2)
    det=(h*e1).sum(2)
    invdet=1/np.where(abs(det)>1.e-10,det,np.inf)
    v=v0-points[:,0]
    q=np.cross(v,e1)
    u=invdet*(v*h).sum(2)
    w=invdet*(ray*q).sum(2)
    t=invdet*(e2*q).sum(2)
    hits=np.where((u>=-1.e-7)&(w>=-1.e-7)&(u+w<=1.0000001)&(t>1.e-7)&(t<.9999999))
    for e,j in zip(*hits):
        if not set(edges[e])&set(f[j]):
            intersections.append(('edge',int(e),'face',int(j)))
    violations=[]
    for a,b in pairs:
        if n[a]@n[b]<0:continue
        t1,t2=points[[a,b]]
        d=min((Vector(v)-closest_point_on_tri(v,*t)).length for from_,t in [(t1,t2),(t2,t1)] for v in from_)
        # Also test the interior of each pair of edges.
        for x,y in zip(t1,np.roll(t1,1,axis=0)):
            for z,w in zip(t2,np.roll(t2,1,axis=0)):
                u,v,r=y-x,w-z,z-x
                den=(u@u)*(v@v)-(u@v)**2
                if den<1.e-13:continue
                k=((u@r)*(v@v)-(u@v)*(v@r))/den
                l=((u@v)*(u@r)-(u@u)*(v@r))/den
                if 0<k<1 and 0<l<1:d=min(d,np.linalg.norm(r+l*v-k*u))
        if d<.04:violations.append((a,b,round(float(n[a]@n[b]),3),round(float(d),5)))
    print('shells',shells,'shortest',round(float(shortest),5),'min altitude',round(float(height),5),'intersections',intersections,'near',len(violations),violations[:10])
    return shells,shortest,intersections,violations

def verify(name,limit,strict=False):
    j,b=unpack('out/'+name+'.glb')
    ref,rb=unpack('refs/'+name+'.glb')
    def profile(j):
        assert len(j['nodes'])==len(j['meshes'])==len(j['materials'])==1
        n=j['nodes'][0]; me=j['meshes'][0]
        assert n['mesh']==0 and len(me['primitives'])==1 and me['primitives'][0]['material']==0
        assert 'matrix' not in n
        return (n['name'],me['name'],j['materials'][0]['name'],n.get('translation',[0,0,0]),n.get('rotation',[0,0,0,1]),n.get('scale',[1,1,1]))
    assert profile(j)==profile(ref)==('hard','hard','solid',[0,0,0],[0,0,0,1],[1,1,1])
    assert not any(x in j for x in ('animations','skins','cameras','extensionsUsed','extensionsRequired'))
    prim=j['meshes'][0]['primitives'][0]
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
    assert prim.get('mode',4)==4 and not prim.get('targets')
    assert j['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
    img=blob(j,b,j['images'][0]['bufferView'])
    assert img[:2]==b'\xff\xd8' and img[-2:]==b'\xff\xd9'
    y,x=struct.unpack_from('>HH',img,img.index(b'\xff\xc0')+5)
    assert x==y==1024
    verts=data(j,b,prim['attributes']['POSITION'])
    rv=data(ref,rb,ref['meshes'][0]['primitives'][0]['attributes']['POSITION'])
    def bounds(p):return np.array([p.min(0),p.max(0)])
    assert np.allclose(bounds(verts),bounds(rv),atol=1e-5)
    normals=data(j,b,prim['attributes']['NORMAL'])
    assert np.isfinite(normals).all() and (np.linalg.norm(normals,axis=1)>.99).all()
    tri=data(j,b,prim['indices']).reshape(-1,3)
    assert len(tri)<=limit
    uv=data(j,b,prim['attributes']['TEXCOORD_0'])
    assert np.all((uv>=0)&(uv<=1))
    uvtri=uv[tri]
    assert min(abs(np.linalg.det(uvtri[:,1:]-uvtri[:,0:1])))>1.e-9
    print(name,len(tri),end=' ')
    shells,shortest,cross,near=audit_mesh(verts,tri)
    if strict:assert not cross and not near and shortest>=.01
    return len(tri),shells,bounds(verts),hashlib.sha256(img).hexdigest()

def report(names,limits):
    import forms
    results=[verify(name,limit,True) for name,limit in zip(names,limits)]
    assert len(set(t[-1] for t in results))==1
    assert [t[1] for t in results]==[5,1,1,1,1,1,1,1]
    for key,(x,y,w,h) in forms.panels.items():
        for k,(a,b,c,d) in forms.panels.items():
            if key!=k:assert max(x-a-c,a-x-w,y-b-d,b-y-h)+2*forms.pad>=8
    rows=['# Windbend roadside models','',
          'All eight GLBs share one byte-identical 1024 × 1024 JPEG base colour atlas, saved at quality 98. Repeated boughs and bark reuse the same painted regions. Distinct atlas panels have 10 px gutters.','',
          '## Export checks','',
          'Compared the decoded vertices and scene data of each export with its matching reference. Bounds are in metres in GLB order (X, Y up, Z). The name columns show the matching object, mesh and material. All origins are at (0, 0, 0) with identity transforms.','',
          '| File | Triangles / limit | Shells | Object / mesh | Material | Minimum XYZ | Maximum XYZ | Origin and bounds |',
          '|---|---|---|---|---|---|---|---|']
    fmt=lambda a:', '.join(f'{v:.3f}' for v in a)
    for name,limit,(nt,ns,(lo,hi),_) in zip(names,limits,results):
        rows.append(f'| {name}.glb | {nt} / {limit} | {ns} | hard / hard | solid | {fmt(lo)} | {fmt(hi)} | Match |')
    rows+=['','Shells are counted after welding identical positions across UV seams. Each bamboo cane is one shell. All shells are closed. The checks found no intersections or gaps under 4 cm between nonadjacent faces pointing the same way.','',
           'The sheet shows the exposed portions above the road surface. The GLBs include the full underground depth of each reference.','',
           '## Art review','',
           'The bamboo fans are sparse from the side. Close up, the pine’s top tuft stretches the painted needles, and the cedar repeats some highlights between tiers.','',
           'Rebuild with `node blender.mjs make.py`.','']
    Path('out/notes.md').write_text('\n'.join(rows))
    print('All exports passed. Shared JPEG SHA-256',results[0][-1])
