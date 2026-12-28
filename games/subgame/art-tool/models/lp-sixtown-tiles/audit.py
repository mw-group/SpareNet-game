"""Compare the serialized model with the old file, including hierarchy and mesh data names."""
import struct, json
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
from mathutils.bvhtree import BVHTree
from itertools import combinations

def read(path):
    data=Path(path).read_bytes()
    tag,v,n,jlen,jtag=struct.unpack_from('<4sIII4s',data)
    assert (tag,v,n,jtag)==(b'glTF',2,len(data),b'JSON')
    g=json.loads(data[20:20+jlen])
    b=data[28+jlen:]
    assert len(b)==struct.unpack_from('<I',data,20+jlen)[0]
    return g,b

def unlit(path):
    g,b=read(path)
    # Blender may duplicate the sampler binding for the second material.
    assert all(t==g['textures'][0] for t in g['textures'])
    g['textures']=g['textures'][:1]
    g['extensionsUsed']=['KHR_materials_unlit']
    for m in g['materials']:
        m['extensions']={'KHR_materials_unlit':{}}
        m['pbrMetallicRoughness']['baseColorTexture']['index']=0
        m['doubleSided']=False
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(b),len(js),b'JSON')+js+struct.pack('<I4s',len(b),b'BIN\0')+b
    path.write_bytes(data)
def buf(g,b,k):
    bv=g['bufferViews'][k]
    offset=bv.get('byteOffset',0)
    assert 'byteStride' not in bv
    return b[offset:offset+bv['byteLength']]
def array(g,b,k):
    a=g['accessors'][k]
    data=buf(g,b,a['bufferView'])
    D={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}
    return np.frombuffer(data,dtype=D[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def parts(g,b):
    items={}
    for node in g['nodes']:
        m=g['meshes'][node['mesh']]
        assert 'matrix' not in node and node.get('scale',[1]*3)==[1]*3 and node.get('rotation',[0,0,0,1])==[0,0,0,1]
        assert not node.get('children')
        assert len(m['primitives'])==1
        p=m['primitives'][0]
        info=(node['name'],m['name'],g['materials'][p['material']]['name'],tuple(node.get('translation',[0,0,0])))
        items[info]=p
    return items
def components(faces):
    adj=defaultdict(set)
    for a,b,c in faces:
        adj[a].update((b,c));adj[b].update((a,c));adj[c].update((a,b))
    left=set(adj)
    groups=[]
    while left:
        seed=left.pop()
        seen={seed}
        stack=[seed]
        while stack:
            more=adj[stack.pop()] & left
            stack.extend(more);seen.update(more);left.difference_update(more)
        groups.append(seen)
    return groups
def inspect_uv(uv,faces):
    u,idx=np.unique(uv,axis=0,return_inverse=True)
    f=idx.ravel()[faces]
    groups=components(f)
    boxes=[]
    for group in groups:
        points=u[list(group)]
        boxes.append((points.min(0),points.max(0)))
    gap=min(np.linalg.norm(np.maximum(0,np.maximum(a-d,c-b))) for (a,b),(c,d) in combinations(boxes,2))
    assert gap>=8 and u.max()<=1024 and u.min()>=0
    # Area test for the axis-aligned strip charts and for projected caps.
    p=u[f]
    a=p[:,1]-p[:,0];b=p[:,2]-p[:,0]
    uv2=a[:,0]*b[:,1]-b[:,0]*a[:,1]
    assert abs(uv2).min()>1.e-6
    for group in groups:
        mask=np.isin(f[:,0],list(group))
        assert (uv2[mask]<0).all() or (uv2[mask]>0).all()
    return gap,len(groups)
def compare(name,limit,img):
    old,data=read('refs/'+name+'.glb')
    g,b=read('out/'+name+'.glb')
    before=parts(old,data);after=parts(g,b)
    assert before.keys()==after.keys()
    assert len(g['nodes'])==len(old['nodes']) and len(g['materials'])==len(old['materials'])
    assert not any(x in g for x in ['animations','cameras','skins'])
    assert g.get("extensionsUsed")==["KHR_materials_unlit"] and len(g["textures"])==1
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    blob=buf(g,b,g['images'][0]['bufferView'])
    assert blob==img
    positions=[];uv=[];faces=[];piece_counts=[];deviations=[]
    for info,p in after.items():
        a=p['attributes']
        assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'}
        assert 'targets' not in p and 'extensions' not in p and p.get('mode',4)==4
        assert info[-1]==(0,0,0)
        m=g['materials'][p['material']]
        assert 'KHR_materials_unlit' in m['extensions']
        assert m['pbrMetallicRoughness']['baseColorTexture']['index']==0
        P=array(g,b,a['POSITION']).astype(float)
        N=array(g,b,a['NORMAL'])
        assert np.max(abs(np.linalg.norm(N,axis=1)-1))<1e-4
        P0=array(old,data,before[info]['attributes']['POSITION'])
        uv.append(array(g,b,a['TEXCOORD_0']).astype(float)*1024)
        box=np.array([P.min(0),P.max(0)])
        box0=np.array([P0.min(0),P0.max(0)])
        deviations.append(np.abs(box0-box).max())
        assert deviations[-1]<.00002,(name,info,box0,box)
        tri=array(g,b,p['indices']).astype(int).reshape(-1,3)
        faces.append(tri+sum(map(len,positions)))
        positions.append(P)
        _,ind=np.unique(P,axis=0,return_inverse=True)
        piece_counts.append((info[0],len(components(ind.ravel()[tri]))))
    pts=np.concatenate(positions);F=np.concatenate(faces)
    gap,n=inspect_uv(np.concatenate(uv),F)
    V,index=np.unique(pts,axis=0,return_inverse=True)
    G=index.ravel()[F]
    assert len(G)<=limit
    assert dict(piece_counts)["hard"]==1
    assert len(components(G))==1
    assert len(V)*2-4==len(G)
    edge=Counter((u,v) for tri in G for u,v in zip(tri,np.roll(tri,-1)))
    assert all(n==1 and edge[v,u]==1 for (u,v),n in edge.items())
    A,B,D=V[G[:,0]],V[G[:,1]],V[G[:,2]]
    twice=np.linalg.norm(np.cross(B-A,D-A),axis=1)
    assert twice.min()>1e-8 and np.sum(A*np.cross(B,D))>0
    shortest,es=min((np.linalg.norm(V[u]-V[v]),(u,v)) for u,v in edge)
    tree=BVHTree.FromPolygons(V.tolist(),G.tolist(),all_triangles=True)
    overlap=[(u,v) for u,v in tree.overlap(tree) if u<v and not set(G[u])&set(G[v])]
    print(name,len(G),piece_counts,n,'charts',gap,'gap',round(shortest*1000,3),'mm minimum',len(overlap),'crossings',max(deviations)*1000,'error mm')
    assert shortest >= .009999, V[list(es)]
    if overlap: print('crossing',V[G[overlap[0][0]]],V[G[overlap[0][1]]])
    assert not overlap
    assert proximity(V,G)==0
    y0,y1=V[:,1].min(),V[:,1].max()
    return len(G),piece_counts,gap,y0,y1,max(deviations),shortest
def run(names):
    img=Path('tmp/paint.jpg').read_bytes()
    from bpy import data
    temp=data.images.load(str(Path('tmp/paint.jpg').resolve()))
    assert tuple(temp.size)==(1024,1024)
    data.images.remove(temp)
    import terrain as T
    boxes=([T.top_rect(i) for i in range(12)]+[T.side_rect(i) for i in range(6)]+
           [T.bottom_rect(i) for i in range(6)]+[T.leaf_rect(i) for i in range(9)])
    margin=min(np.hypot(max(0,x-a-c,a-x-w),max(0,y-b-d,b-y-h))
               for (x,y,w,h),(a,b,c,d) in combinations(boxes,2))
    assert margin>=8
    notes=[
        '# Six Town ground tiles',
        '',
        f'All twelve GLBs embed the same 1024 × 1024 JPEG ({len(img):,} bytes, quality 98). '
        f'The closest atlas regions are {margin:.0f} pixels apart. Each material uses only the unlit base colour.',
        '',
        '## Comparison with refs',
        '',
        'The exported node names, mesh names, assigned materials, origins and per-object bounds were read back from both sets. '
        'X and Z run from −480 to +480 mm on every tile, leaving the original 40 mm between neighbours on a 1 m grid. '
        'All origins are (0, 0, 0) with identity transforms. Y is up.',
        '',
        '| File | Triangles / limit | Shells by object¹ | Y bounds in both (mm) | Largest box difference² (mm) | Names, materials, origin |',
        '|---|---:|---|---|---:|---|']
    edges=[]
    for k,name in enumerate(names):
        limit=[390,340,320,260,260,360][k//2]
        tris,parts,gap,y0,y1,error,shortest=compare(name,limit,img)
        edges.append(shortest)
        pieces=' + '.join(f'{n} {o}' for o,n in parts)
        notes.append(f'| {name}.glb | {tris} / {limit} | {pieces} | {y0*1000:.0f} to {y1*1000:.0f} | {error*1000:.5f} | Match |')
    notes.extend([
        '',
        '¹ Every `hard` object uses mesh `hard` and material `solid`. The four files with `hard-light` retain mesh `hard.001` and material `lit_shine`. '
        'Their three glints fill openings in the surface. Joining matching border vertices gives one closed shell per file with no loose pieces.',
        '',
        '² Maximum absolute difference across all six bounds of every object, including glints. '
        f'The shortest edge measures {1000*min(edges):.2f} mm. No triangles without a common vertex intersect or come within 5 mm of one another.',
        '',
        '## Art notes',
        '',
        'The winged envelope on the timber is a shallow painted stamp inspired by the courier badge. '
        'Up close the grass tips still look angular. In a long run of timber tiles the repeated stamp is more conspicuous than I would like.',
        '',
        'Rebuild from the project folder with `node blender.mjs make.py`. The sheet shows the exported colours with shadows on the paper only.',
        ''])
    Path('out/notes.md').write_text(chr(10).join(notes),encoding='utf8')

def proximity(V,F):
    # Exact triangle feature tests after bounding-box culling.
    T=V[F]
    lo=T.min(1)
    hi=T.max(1)
    sep=np.any(lo[:,None]>hi[None,:]+.005,axis=2)
    a,b=np.nonzero(np.triu(~(sep|sep.T),1))
    distinct=~(F[a,:,None]==F[b,None,:]).any(axis=(1,2))
    a,b=a[distinct],b[distinct]
    def dot(u,v):return np.sum(u*v,axis=-1)
    def point_tri(P,U):
        Q=P-U[:,0]
        S=U[:,1]-U[:,0]
        D=U[:,2]-U[:,0]
        n=np.cross(S,D)
        q2=dot(n,n)
        e=dot(n,np.cross(Q,D))/q2
        f=dot(n,np.cross(S,Q))/q2
        return np.where((e>=0)&(f>=0)&(e+f<=1),dot(Q,n)**2/q2,10)
    closest=np.full(len(a),10.)
    for k in range(3):
        closest=np.minimum(closest,point_tri(T[a,k],T[b]))
        closest=np.minimum(closest,point_tri(T[b,k],T[a]))
        for l in range(3):
            P=T[a,k];Q=T[b,l];U=T[a,k-1]-P;W=T[b,l-1]-Q
            N=np.cross(U,W)
            n2=np.maximum(dot(N,N),1e-30)
            R=Q-P
            h=dot(np.cross(R,W),N)/n2
            v=dot(np.cross(R,U),N)/n2
            valid=(h>=0)&(h<=1)&(v>=0)&(v<=1)&(n2>1e-25)
            d=np.where(valid,dot(R,N)**2/n2,10)
            for edge in (U,W):
                diff=R-edge*np.clip(dot(R,edge)/dot(edge,edge),0 if edge is U else -1,1 if edge is U else 0)[:,None]
                d=np.minimum(d,dot(diff,diff))
            closest=np.minimum(closest,d)
    near=closest<.005**2
    if near.any():
        l=closest.argmin()
        print('near',len(closest[near]),np.sqrt(closest[l]),T[a[l]],T[b[l]])
    return int(near.sum())
