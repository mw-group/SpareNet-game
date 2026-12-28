"""Compare the binary product with the reference, independently of source profiles."""
from readmesh import *
from collections import Counter
def dot(a,b):return (a*b).sum(-1)
def norm(a):return dot(a,a)
def clip(a):return np.clip(a,0,1)
def closest(P,Q):
    # squared distance between disjoint triangles. Test point against face,
    # point against edge and all pairs of open edges.
    acc=np.full(len(P),np.inf)
    for A,B in ((P,Q),(Q,P)):
        a,b,c=B.transpose(1,0,2)
        n=np.cross(b-a,c-a)
        for p in A.transpose(1,0,2):
            inside=np.ones(len(P),bool)
            for x,y in ((a,b),(b,c),(c,a)):
                t=y-x
                inside&=dot(np.cross(t,p-x),n)>=0
                acc=np.minimum(acc,norm(p-x-t*clip(dot(p-x,t)/norm(t))[:,None]))
            acc=np.minimum(acc,np.where(inside,dot(p-a,n)**2/norm(n),np.inf))
    for k in range(3):
        x=P[:,k];u=P[:,k-1]-x
        for j in range(3):
            y=Q[:,j];v=Q[:,j-1]-y
            w=np.cross(u,v);g=norm(w);r=y-x
            a=dot(np.cross(r,v),w)
            b=dot(np.cross(r,u),w)
            hit=(a>=0)&(b>=0)&(a<=g)&(b<=g)&(g>1.e-21)
            acc=np.minimum(acc,np.where(hit,dot(w,r)**2/np.maximum(1e-24,g),np.inf))
    return np.sqrt(acc)
def probe(v,t):
    v,ii=np.unique(v,axis=0,return_inverse=True)
    ix=ii.ravel()[t];p=v[ix].astype(np.float64)
    lo=p.min(1);hi=p.max(1)
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    normal/=np.linalg.norm(normal,axis=-1)[:,None]
    a,b=np.where(np.triu(np.all(lo[:,None]<hi[None,:]+.04,axis=-1)&np.all(lo[None,:]<hi[:,None]+.04,axis=-1),1))
    test=(dot(normal[a],normal[b])>.85)&(~(ix[a,:,None]==ix[b,None,:]).any(axis=(1,2)))
    a,b=a[test],b[test]
    d=closest(p[a],p[b]);j=d<.039999
    if j.any():
        print('Clearance',j.sum(),d[j].min())
        for h in np.where(j)[0][:4]:print(np.round(p[[a[h],b[h]]],3),dot(normal[a[h]],normal[b[h]]))
    return j.sum()
def floats(v):return ' / '.join(f'{a:.3f}' if abs(a)>.0005 else '0' for a in v)
def manifest():
    table=[];reference=[];images=[];counts=[];minedge=100
    for n in names:
        r,ra,_,_=glb('refs/'+n+'.glb')
        d,at,t,view=glb('out/'+n+'.glb')
        v=at['POSITION']
        assert len(d['nodes'])==len(d['meshes'])==len(d['materials'])==len(d['textures'])==len(d['images'])==1
        assert set(at)=={'NORMAL','POSITION','TEXCOORD_0'}
        assert np.isfinite(v).all() and np.allclose(np.linalg.norm(at['NORMAL'],axis=1),1,atol=.001)
        assert set(d['extensionsUsed'])=={'KHR_materials_unlit'} and not any(k in d for k in ['cameras','animations','skins'])
        assert not any(k in d['meshes'][0]['primitives'][0] for k in ['targets','extensions'])
        assert d['materials'][0]['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert d['images'][0]['mimeType']=='image/jpeg'
        images.append(view(d['images'][0]['bufferView']))
        assert images[0]==images[-1]
        assert len(t)<=limits[n]
        assert d['nodes']==r['nodes']==[dict(name='hard',mesh=0)]
        for kind in ['meshes','materials']:
            assert [a['name'] for a in d[kind]]==[a['name'] for a in r[kind]]
        old=ra['POSITION']
        low,high=v.min(0),v.max(0)
        dev=np.max(np.abs(np.stack([low-old.min(0),high-old.max(0)])))
        dimerr=np.max(np.abs(np.ptp(v,axis=0)/np.ptp(old,axis=0)-1))*100
        assert dev<.00001 and dimerr<.001
        uv=at['TEXCOORD_0']
        assert (uv>=0).all() and (uv<=1).all()
        tri=uv[t];areas=abs(np.linalg.det(tri[:,1:]-tri[:,:1]))
        assert areas.min()>1e-10
        edge=np.linalg.norm(v[t]-v[np.roll(t,1,axis=1)],axis=-1).min()
        minedge=min(minedge,edge)
        assert edge>.01
        from studio import examine
        assert examine(n)==(0,0)
        assert probe(v,t)==0
        shell=len(shells(v,t));counts.append(len(t))
        print('Checked',n,len(t),shell)
        table.append(f'| {n} | {len(t)} / {limits[n]} | {shell} | {floats(np.ptp(v,axis=0))} | {floats(low)} | {floats(high)} | {dimerr:.4f}% | pass |')
    import bpy
    img=bpy.data.images.load(str(Path('tmp/Enamel.jpg').resolve()))
    assert tuple(img.size)==(1024,1024)
    assert images[0]==Path('tmp/Enamel.jpg').read_bytes()
    p=json.loads(Path('tmp/pack.json').read_text())
    rects=[(x,y,x+(h if r else w),y+(w if r else h)) for x,y,w,h,r in p.values()]
    gutter=min(max(X-u,Y-v,x-U,y-V) for i,(x,y,u,v) in enumerate(rects) for X,Y,U,V in rects[:i])
    assert gutter>=8
    lines=['# Blotter  /  Desk tools','',
    f'{sum(counts):,} triangles across twelve static props. All use the same {len(images[0]):,}-byte 1024 × 1024 RGB JPEG in the base colour slot of `solid`. The embedded bytes match across all files. The {len(p)} atlas charts have {gutter} px minimum spacing and 5 px of colour bleed on each edge. Repeated parts reuse their paint.','',
    '## Export check','',
    'Compared the decoded GLBs with the namesake files in `refs/`. Each pass covers the mesh object and mesh data name `hard`, material `solid`, and an identity node at (0, 0, 0). No file has a light suffix. The table gives the exported box in metres in glTF X / Y / Z order, with +Y up and +Z corresponding to Blender −Y. Both corners match the reference within 0.00001 m. Error is the largest relative change in any dimension.','',
    '| File | Tris / limit | Shells | Size | Minimum | Maximum | Error | Names and origin |',
    '|---|---:|---:|---|---|---|---:|---|',*table,'',
    f'Shells count connected surfaces after rejoining coincident vertices at UV and normal splits. Each brush meets the rinse water at a cut edge. The pencils and ruler meet matching openings in the jar floor. The two scissor halves and the loose paint beside the tube remain separate. All meshes passed closed-edge, winding, triangle intersection and 4 cm clearance checks for non-adjacent faces with similar normals. Shortest triangle edge is {100*minedge:.1f} cm.','',
    '## Art review','',
    'The short scissor blades are a compromise with the original footprint. The ruler graduations and foil crimp soften first at racing distance. I kept the slightly buried bases and the offset paint dab to preserve placement.','',
    'Run `node blender.mjs make.py` from the project folder to regenerate the set. The optional `proof` argument renders additional inspection views in `tmp/`.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
    for n in names:
        _,at,t,_=glb('out/'+n+'.glb');print(n,probe(at['POSITION'],t))
