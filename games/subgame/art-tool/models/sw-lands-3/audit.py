"""Verify geometry, embedded source bytes and sampled LOD coverage from GLB readback."""
from glbio import unpack_glb
from pathlib import Path
import numpy as np
from collections import defaultdict,Counter
from hashlib import sha256
import io
from PIL import Image

def analyze(path):
    p,n,t,f,img,j=unpack_glb(path)
    a=np.asarray(Image.open(io.BytesIO(img)).convert('L'))
    d=p[f[:,1:]]-p[f[:,:1]]
    uv=t[f[:,1:]]-t[f[:,:1]]
    ar=np.cross(d[:,0],d[:,1])
    areas=np.linalg.norm(ar,axis=1)
    front=np.maximum(0,-ar[:,1])
    u,s,v=np.linalg.svd(d,full_matrices=False)
    ds=np.linalg.svd((u.transpose(0,2,1)@uv)/s[:,:,None],compute_uv=False)
    ratio=ds[:,0]/np.maximum(1e-6,ds[:,1])
    rng=np.random.default_rng(0)
    st=rng.dirichlet([1,1,1],size=1700)@t[f]
    light=a[st[:,:,1].astype(int),st[:,:,0].astype(int)].mean(1)
    return np.average(light,weights=front), np.max(ratio)
    
def crossings(path):
    p,n,t,f,img,j=unpack_glb(path)
    hits=[]
    for i,tri in enumerate(p[f]):
        a,b,c=tri
        no=np.cross(b-a,c-a);no/=np.linalg.norm(no)
        signed=(p-a)@no
        tests=np.where((signed[f].min(1)<-1e-6)&(signed[f].max(1)>1e-6))[0]
        for j in tests:
            for v,w in zip(f[j],np.roll(f[j],-1)):
                if signed[v]*signed[w]>=-1e-12:continue
                point=p[v]+(p[w]-p[v])*(signed[v]/(signed[v]-signed[w]))
                if min([np.dot(no,np.cross(r-q,point-q)) for q,r in zip(tri,np.roll(tri,-1,axis=0))])>1e-7: hits.append((i,j))
    assert not hits,(path,hits)

def silhouettes(a,b,angles=None,px=115):
    # Raster coverage ignores material culling so the boundary of a relief can be measured edge-on.
    from PIL import ImageDraw
    if angles is None:
        angles=[(az,el) for el in [0,15,30,45,60,75,90] for az in range(0,360,15)]
    all_scores=[]
    ps=[]
    for path in [a,b]:
        p,n,t,f,*_=unpack_glb(path)
        ps.append(p[f])
    for az,el in angles:
        theta,phi=np.radians([az,el])
        T=np.array([[np.cos(theta),np.sin(theta),0],[np.sin(theta)*np.sin(phi),-np.cos(theta)*np.sin(phi),-np.cos(phi)]]).T
        tris=[p@T*px for p in ps]
        low=np.concatenate(tris).min((0,1)); high=np.concatenate(tris).max((0,1))
        mask=[]
        for v in tris:
            im=Image.new('1',tuple(np.ceil(high-low+4).astype(int)))
            draw=ImageDraw.Draw(im)
            for tri in (v-low+1).round().astype(int):draw.polygon(tri.ravel().tolist(),fill=1)
            mask.append(np.asarray(im))
        x,y=mask
        all_scores.append((round((x&y).sum()/(x|y).sum()*100,2),az,el))
    return min(all_scores)

def topology(p,f):
    # Split loop normals and seams create coincident glTF vertices.
    # Rejoin those positions before counting shells.
    _,idx=np.unique(p,axis=0,return_inverse=True)
    graph=defaultdict(set)
    edges=Counter()
    for tri in idx.reshape(-1)[f]:
        for i,j in zip(tri,np.roll(tri,1)):
            graph[i].add(j)
            graph[j].add(i)
            edges[tuple(sorted((i,j)))]+=1
    assert max(edges.values())<=2
    remaining=set(graph)
    shells=0
    while remaining:
        shells+=1
        todo=[remaining.pop()]
        while todo:
            v=todo.pop()
            todo.extend(graph[v]&remaining)
            remaining-=graph[v]
    unique=np.unique(p,axis=0)
    return shells,{(tuple(unique[a]),tuple(unique[b])) for (a,b),n in edges.items() if n==1}

# Bounds of the individual paintings that can be sampled by each new face.
patches={
    "drop":[(486,6,634,353),(646,6,810,353),(815,6,920,353),
        (925,6,972,196),(982,6,1019,196),(925,207,1019,291),
        (925,301,1019,325),(925,335,1019,353),(231,459,396,547),
        (407,459,529,547),(231,557,529,675),(5,686,220,795),
        (231,977,381,1019),(151,799,226,881),(53,885,91,1019),(392,686,530,874),
        (611,685,677,1018),(755,685,836,1018),(929,685,1019,1018)],
    "shaft":[(0,0,263,389),(355,125,885,185),(355,187,885,249),(1,603,925,744)]}
def verify():
    root=Path(__file__).resolve().parent
    out=root/'out'; refs=root/'refs'
    case='sw-chairs.glb'
    assert (out/case).read_bytes()==(refs/case).read_bytes()
    ref=unpack_glb(refs/'sw-heap.glb')
    reference_edges=topology(ref[0],ref[3])[1]
    lines=['# Dropfields and Pillar','',
        'All six files use one embedded 1024 × 1024 JPEG apiece, with unlit material `set` and mesh `hard`. Shells count connected positions after welding UV and normal splits. Light is the sampled front projection on a 0–255 scale.','',
        '| File | Triangles | Shells | JPEG | Light |',
        '| --- | ---: | ---: | --- | ---: |']
    for name,limit in [('sw-heap-b',140),('sw-heap-b-far',24),('sw-chairs',190),('sw-chairs-far',96),('sw-parapet',90),('sw-parapet-far',24)]:
        path=out/(name+'.glb')
        p,n,st,f,img,j=unpack_glb(path)
        atlas='shaft' if 'parapet' in name else 'drop'
        assert len(j['images'])==len(j['meshes'])==len(j['nodes'])==len(j['materials'])==1
        assert j['meshes'][0]['name']=='hard' and j['materials'][0]['name']=='set'
        assert 'KHR_materials_unlit' in j['materials'][0]['extensions']
        assert j['images'][0]['mimeType']=='image/jpeg' and Image.open(io.BytesIO(img)).size==(1024,1024)
        assert img==(refs/(atlas+'.jpg')).read_bytes()
        assert len(f)<=limit and np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-5)
        assert set(j['meshes'][0]['primitives'][0]['attributes'])=={'NORMAL','POSITION','TEXCOORD_0'}
        assert np.isfinite(p).all() and st.min()>0 and st.max()<1024
        shells,boundary=topology(p,f)
        assert shells==(4 if 'chairs' in name else 1)
        crossings(path)
        light,ratio=analyze(path)
        if path.name!=case:
            assert ratio<=1.50
            for tri in st[f]:
                assert any((tri.min(0)>=b[:2]).all() and (tri.max(0)<=b[2:]).all() for b in patches[atlas]),(name,tri)
        if 'heap' in name:
            assert boundary==reference_edges
            assert np.allclose([p.min(0),p.max(0)],[[-2,-.35,0],[2,0,3]])
        elif 'chairs' in name:
            assert not boundary
            assert np.allclose([p.min(0),p.max(0)],[[-1.95,-.45,0],[1.934,.45,1.1]])
            if name.endswith('far'):
                for i in range(-2,2):
                    group=p[f[(p[f,0].mean(1)>i)&(p[f,0].mean(1)<i+1)]]
                    assert len(group)==24
                    assert len(np.unique(group[group[:,:,2]==0],axis=0))==4
        else:
            assert np.allclose([p.min(0),p.max(0)],[[-2,-.2,0],[2,.2,1.1]])
            assert not np.any((abs(p[f,0])==2).all(1)&(np.ptp(p[f,0],axis=1)==0))
            assert not (p[f,2]==0).all(1).any()
            assert set(map(tuple,p[p[:,0]==2,1:]))==set(map(tuple,p[p[:,0]==-2,1:]))
        print(path.name,'triangles',len(f),'shells',shells,'light',round(light,2),'max UV ratio',round(ratio,3),sha256(img).hexdigest())
        lines.append(f'| {path.name} | {len(f)} | {shells} | {atlas}.jpg | {light:.1f} |')
    angles=[(az,el) for az in range(0,180,5) for el in range(-90,91,5)]
    scores=[]
    for n in ['sw-heap-b','sw-parapet']:
        v,az,el=silhouettes(out/(n+'.glb'),out/(n+'-far.glb'),angles,px=185)
        print('Lowest silhouette IoU',n,v,'at',az,el)
        assert v>=85
        scores.append(v)
    ref_light=analyze(refs/'sw-heap.glb')[0]
    lines.extend(['',f'The reference heap measures {ref_light:.1f}. Both new heaps match its four open edges exactly. Minimum near/far silhouette overlap over a 5° orthographic grid was {scores[0]:.1f}% for the heap and {scores[1]:.1f}% for the parapet. This measures projected geometry without backface culling.',
        '', '## Remaining compromises', '',
        'The far parapet uses two-sided folds with corner welds and edge contacts. Its posts and rail are open on their hidden sides. The far heap loses the turned leg and simplifies the pillow. The clock can still reveal repetition. The chair feet taper noticeably in profile. The supplied near chairs retain their original UV stretch. All five new meshes stay below 1.5×.',
        '', '## SHA-256', '',
        'Each embedded JPEG was extracted and compared byte for byte with the source listed above. The last hash covers the entire unchanged chair file.', ''])
    for f in ['drop.jpg','shaft.jpg',case]:
        lines.append(f'- `{f}`  `{sha256((refs/f).read_bytes()).hexdigest()}`')
    (out/'notes.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
if __name__=='__main__':
    verify()
