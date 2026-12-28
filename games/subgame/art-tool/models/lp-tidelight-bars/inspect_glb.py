"""Checks apply to the serialized GLBs, including splits introduced by the exporter."""
import numpy as np, json,struct
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import Counter
limits=dict(log=1370,logWide=3120,net=2280,netWide=4670,rock=1170,stack=910,coral=680)
def read(f):
    data=Path(f).read_bytes()
    assert data[:4]==b'glTF'
    end=20+struct.unpack_from('<I',data,12)[0]
    g=json.loads(data[20:end])
    def view(i):
        b=g['bufferViews'][i];a=b.get('byteOffset',0)+end+8
        return data[a:a+b['byteLength']]
    def array(i):
        a=g['accessors'][i]
        return np.frombuffer(view(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    return g,view,array
def components(faces):
    parent={}
    def root(i):
        parent.setdefault(i,i)
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for a,b,c in faces:
        for k in [a,c]:parent[root(k)]=root(b)
    return len(set(root(i) for i in parent))
def extra(P,F):
    tree=BVHTree.FromPolygons(P,F,all_triangles=True)
    overlap=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(F[i]).intersection(F[j])]
    assert not overlap,overlap[:3]
    I=F.ravel();J=np.roll(F,-1,axis=1).ravel()
    edges=Counter(zip(I,J))
    assert all(count==1 and edges.get((b,a))==1 for (a,b),count in edges.items())
    assert np.min(np.linalg.norm(P[I]-P[J],axis=1))>=.01
    T=P[F]
    norms=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    assert np.linalg.norm(norms,axis=1).min()>1e-8
    # close non-adjacent pairs found by padded bounding boxes, then exact distances
    return distances(T,F,norms)
def distances(T,F,norms):
    N=norms/np.linalg.norm(norms,axis=1,keepdims=True)
    lo=T.min(1);hi=T.max(1)
    cand=[]
    for i in range(len(F)):
        mask=((lo[i+1:]-hi[i])<.005).all(1)&((hi[i+1:]-lo[i])>-.005).all(1)
        for j in np.where(mask)[0]+i+1:
            if set(F[i]).isdisjoint(F[j]) and N[i]@N[j]>.6:cand.append((i,j))
    if not cand:return []
    a,b=np.asarray(cand).T
    A=T[a];B=T[b]
    def dot(p,q):return (p*q).sum(-1)
    def check(A,B,n):
        d=10.
        for p in A.transpose(1,0,2):
            ds=dot(p-B[:,0],n)
            side=np.ones(len(p),bool)
            for i in range(3):
                q=B[:,i];v=B[:,(i+1)%3]-q
                side&=dot(np.cross(v,p-q),n)>=0
                dv=p-q-v*np.clip(dot(p-q,v)/dot(v,v),0,1)[:,None]
                d=np.minimum(d,dot(dv,dv))
            d=np.minimum(d,np.where(side,ds*ds,10))
        return d
    d=np.minimum(check(A,B,N[b]),check(B,A,N[a]))
    for i in range(3):
        for j in range(3):
            p=A[:,i];q=B[:,j]
            v=A[:,(i+1)%3]-p;w=B[:,(j+1)%3]-q
            c=np.cross(v,w)
            t=dot(np.cross(q-p,w),c)/(dot(c,c)+1e-20)
            s=dot(np.cross(q-p,v),c)/(dot(c,c)+1e-20)
            R=p+v*t[:,None]-q-w*s[:,None]
            d=np.minimum(d,np.where((s>0)&(t>0)&(s<1)&(t<1),dot(R,R),10))
    close=np.where(d<.005**2)[0]
    for ix in close[:5]:
        print('clearance',np.sqrt(d[ix]),a[ix],b[ix],A[ix].round(3),B[ix].round(3))
    return close
def data(n,folder):
    g,view,arr=read(folder+'/'+n+'.glb')
    artwork=folder=='out'
    P=[];F=[];mapping=[];shells={};subbounds={}
    for o in g['nodes']:
        assert o.get('translation',[0]*3)==[0]*3 and o.get('rotation',[0,0,0,1])==[0,0,0,1] and o.get('scale',[1]*3)==[1]*3 and 'matrix' not in o
        me=g['meshes'][o['mesh']]
        for p in me['primitives']:
            a=p['attributes']
            v=arr(a['POSITION'])
            f=arr(p['indices']).reshape(-1,3).astype(int)
            mapping.append((o['name'],me['name'],g['materials'][p['material']]['name']))
            subbounds[o['name']]=np.array([v.min(0),v.max(0)])
            if artwork:
                assert set(a)=={'POSITION','NORMAL','TEXCOORD_0'} and 'targets' not in p and 'extensions' not in p
                uv=arr(a['TEXCOORD_0'])
                assert uv.min()>=0 and uv.max()<=1 and np.isfinite(uv).all()
                from paint import tiles,pad
                # Each triangle has to lie wholly in one of the inset islands.
                tex=(uv[f]*[1024,-1024]+[0,1024])
                inset=np.zeros(len(f),bool)
                for x,y,w,h in tiles.values():
                    inset|=((tex.min(1)>=[x+pad-.001,y+pad-.001]) & (tex.max(1)<=[x+w-pad+.001,y+h-pad+.001])).all(1)
                assert inset.all(),tex[~inset][:3]
                D=uv[f[:,1:]]-uv[f[:,0:1]]
                print('min UV area', np.min(abs(np.linalg.det(D)))*.5*1024**2)
                assert np.min(abs(np.linalg.det(D)))>1.e-12
                assert np.max(abs(np.linalg.norm(arr(a['NORMAL']),axis=1)-1))<1e-3
                _,weld=np.unique(v,axis=0,return_inverse=True)
                shells[o['name']]=components(weld.ravel()[f])
            F.extend(f+len(P));P.extend(v)
    V=np.array(P,dtype='d')
    box=np.array([V.min(0),V.max(0)])
    if not artwork:return sorted(mapping),box,subbounds
    assert len(g['images'])==1 and len(g['textures'])==1 and len(g['materials'])==len(mapping)
    for m in g['materials']:assert m['pbrMetallicRoughness']['baseColorTexture']['index']==0
    assert not any(x in g for x in ['cameras','animations','skins'])
    assert g['images'][0]['mimeType']=='image/jpeg'
    img=view(g['images'][0]['bufferView'])
    assert img==Path('tmp/tidelight.jpg').read_bytes()
    i=img.index(b'\xff\xc0')
    assert struct.unpack_from('>HH',img,i+5)==(1024,1024)
    P,weld=np.unique(V,axis=0,return_inverse=True)
    F=weld.ravel()[np.asarray(F)]
    nearby=extra(P,F)
    print('same-way under 5 mm',len(nearby))
    return sorted(mapping),box,subbounds,len(F),shells,components(F),len(nearby)
def vec(b):return ' '.join(f'{v:.4f}' for v in b)
def compare():
    rows=[];boxes=[]
    for n,limit in limits.items():
        print('CHECK',n,flush=True)
        old,B,objects=data(n,'refs')
        new,A,actual,tri,parts,shells,close=data(n,'out')
        assert old==new and tri<=limit and shells==1 and close==0
        err=np.max(abs(np.ptp(A,axis=0)/np.ptp(B,axis=0)-1))*100
        assert err<2
        for k,v in actual.items():
            assert np.max(abs(np.ptp(v,axis=0)/np.ptp(objects[k],axis=0)-1))<.02
            print(k,'object size error %',np.round((np.ptp(v,axis=0)/np.ptp(objects[k],axis=0)-1)*100,3))
        print('bounds',vec(A[0]),vec(A[1]),'max error',err,parts)
        rows.append(f"| {n} | {tri} / {limit} | "+', '.join(f"`{o}` → `{m}`" for o,mesh,m in new)+f" | {sum(parts.values())} | {shells} |")
        boxes.append(f"| {n} | {vec(B[0])} | {vec(B[1])} | {vec(A[0])} | {vec(A[1])} | {err:.3f}% |")
    Path('out/notes.md').write_text('''# Tidelight · Causeway

All seven GLBs embed the same byte-for-byte 1024 × 1024 JPEG (quality 98) as base colour. Painted regions have a 5 px gutter on each side. Repeated materials reuse their coordinates. Light, wear, grain, lashings and occlusion are in the image.

| File | Triangles / cap | Mesh object → material | Shells across objects | Joined shells |
|---|---:|---|---:|---:|
'''+ '\n'.join(rows)+'''

Shell counts weld matching positions at UV seams. Both logs divide one continuous skin at the moss boundary to preserve the two required objects. Each moss patch belongs to `soft` and shares its open rim with `hard`. Joining the boundaries gives one closed surface per file. The nets have real openings. The script found no self-intersections or open edges after welding. It also checked normals, UV margins and the 5 mm clearance between nonadjacent triangles facing the same way.

## Export comparison

`inspect_glb.py` read each output and the same-named reference. Object, mesh and assigned material names match for every row. All origins are (0, 0, 0) with identity transforms in both versions. Bounds below use glTF XYZ in metres, Y up. Error is the largest change in extent across the three axes.

| File | Original min | Original max | Export min | Export max | Error |
|---|---|---|---|---|---:|
'''+ '\n'.join(boxes)+'''

## Art review

The repeat in the long log’s grain is still visible from above. The coral forks look more angular in profile than I would like. At long range the fine rope twists merge into the net colour.

Rebuild everything from this workspace with `node blender.mjs make.py`. The presentation sheet uses the reimported textures through emission. Ground shadows are only on the sheet.
''')
