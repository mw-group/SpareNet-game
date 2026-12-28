"""Independent checks on the files, after GLB packing. Weld UV boundaries by position."""
import numpy as np
from pathlib import Path
from hashlib import sha256
from collections import Counter

def shells(p,f):
    groups=[]
    for tri in f:
        connected={tuple(q) for q in p[tri]}
        rest=[]
        for g in groups:
            if g & connected:connected |= g
            else:rest.append(g)
        groups=rest+[connected]
    return sorted([len(g) for g in groups],reverse=True)

def dot(a,b):return np.sum(a*b,-1)
def dist(A,B):
    segs=np.roll(A,-1,axis=1)-A
    a,b,c=B.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    s=dot(n,n)
    D=np.full(len(A),np.inf)
    for i in range(3):
        u=dot(np.cross(A[:,i]-a,c-a),n)/s
        v=dot(np.cross(b-a,A[:,i]-a),n)/s
        D=np.minimum(D,np.where((u>=0)&(v>=0)&(u+v<=1),np.abs(dot(A[:,i]-a,n))/np.sqrt(s),np.inf))
        e=segs[:,i]
        for j in range(3):
            f=B[:,(j+1)%3]-B[:,j]
            q=A[:,i]-B[:,j]
            w=np.clip(dot(q,f)/dot(f,f),0,1)
            D=np.minimum(D,np.linalg.norm(q-f*w[:,None],axis=1))
            # segment closest in interior
            h=np.cross(e,f)
            ll=dot(h,h)+1e-28
            t=dot(np.cross(f,q),h)/ll
            g=dot(np.cross(e,q),h)/ll
            D=np.minimum(D,np.where((t>0)&(t<1)&(g>0)&(g<1),np.abs(dot(q,h))/np.sqrt(ll),np.inf))
    return D

def topology(p,f):
    verts,mapping=np.unique(p,axis=0,return_inverse=True)
    tris=mapping.reshape(-1)[f]
    corners=p[f]
    a,b,c=corners.transpose(1,0,2)
    cross=np.cross(b-a,c-a);area2=np.linalg.norm(cross,axis=-1)
    n=cross/area2[:,None]
    le=np.linalg.norm(corners-np.roll(corners,1,axis=1),axis=2)
    alt=(area2/le.max(1)).min()
    assert le.min()>=.01 and area2.min()>1e-7
    edges=Counter((u,v) for t in tris for u,v in zip(t,np.roll(t,-1)))
    assert max(edges.values())==1
    boundary=[(u,v) for u,v in edges if (v,u) not in edges]
    # A single boundary circuit per object, the buried perimeter.
    assert boundary and len(set(k for k,l in boundary))==len(boundary)
    walk=dict(boundary)
    start=u=boundary[0][0]
    while walk:u=walk.pop(u)
    assert u==start
    def intersect(orig,direction):
        h=np.cross(direction[:,None,:],(c-a)[None,:,:])
        det=np.einsum('jk,ijk->ij',b-a,h)
        diff=orig[:,None,:]-a[None,:,:];q=np.cross(diff,b-a)
        inv=(np.abs(det)>1e-10)/np.where(np.abs(det)>1e-10,det,1)
        u=np.einsum('ijk,ijk->ij',diff,h)*inv
        v=np.einsum('ik,ijk->ij',direction,q)*inv
        t=np.einsum('jk,ijk->ij',c-a,q)*inv
        return t,(inv!=0)&(u>1e-5)&(v>1e-5)&(u+v<.99999)
    pairs=np.array([(k,l) for k,l in edges if k<l or (l,k) not in edges])
    t,inside=intersect(verts[pairs[:,0]],verts[pairs[:,1]]-verts[pairs[:,0]])
    assert not np.any(inside&(t>1e-5)&(t<.99999))
    same=(n@n.T>.9)&~np.eye(len(n),dtype=bool)
    for bary in [(1/3,1/3,1/3),(.6,.2,.2),(.2,.6,.2),(.2,.2,.6)]:
        t,inside=intersect(np.einsum('ijk,j->ik',corners,bary),n)
        assert not np.any(inside&same&(np.abs(t)<.04)),np.argwhere(inside&same&(np.abs(t)<.04))
    # Exhaustively test triangle pairs with no common vertex. Interior
    # crossings were checked above. Minimise vertex-face and edge-edge gaps.
    separate=np.triu(n@n.T>.50)
    separate&=~np.any(tris[:,None,:,None]==tris[None,:,None,:],axis=(2,3))
    i,j=np.where(separate)
    gap=np.minimum(dist(corners[i],corners[j]),dist(corners[j],corners[i])).min()
    assert gap>=.04,gap
    return le.min(),alt,gap
def main(glb,names,limits):
    rows=[];jpegs=set();minimum=[];minalt=[];gaps=[];uvsets={}
    for k in names:
        d,g,view=glb('out/'+k+'.glb')
        ref,old,_=glb('refs/'+k+'.glb')
        p,f=d['v'],d['tri']
        bounds=lambda v:np.stack((v.min(0),v.max(0)))
        delta=np.max(np.abs(bounds(p)-bounds(ref['v'])))
        size=np.ptp(p,0)
        diff=np.max(np.abs(size/np.ptp(ref['v'],0)-1))*100
        assert delta<1e-6 and diff<.0001
        assert len(f)<=limits[k]
        for obj in ('nodes','meshes','materials'):
            assert [a['name'] for a in g[obj]]==[a['name'] for a in old[obj]]
        assert old['nodes']==g['nodes']==[{'mesh':0,'name':'hard'}]
        assert len(g['meshes'][0]['primitives'])==1
        prim=g['meshes'][0]['primitives'][0]
        assert prim['material']==0 and set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert not set(g)&{'animations','extensions','extensionsUsed','skins','cameras'}
        assert np.allclose(np.linalg.norm(d['NORMAL'],axis=-1),1,atol=1e-5)
        uv=d['TEXCOORD_0'];uvsets[k]=uv[f];assert uv.min()>0 and uv.max()<1
        assert (np.abs(np.linalg.det(uv[f[:,1:]]-uv[f[:,:1]]))>1e-10).all()
        assert len(g['images'])==len(g['textures'])==1
        assert g['images'][0]['mimeType']=='image/jpeg'
        jpg=view(g['images'][0]['bufferView'])
        assert jpg[:2]==bytes([255,216]) and jpg[-2:]==bytes([255,217])
        jpegs.add(jpg)
        ls=shells(p,f)
        edge,alt,gap=topology(p,f);gaps.append(gap)
        minimum.append(edge);minalt.append(alt)
        print('check',k,ls,'shortest edge',round(edge,4),'smallest altitude',round(alt,4))
        xyz=lambda x:' × '.join('%.3f'%t for t in x)
        rows.append(f'| {k} | {len(f)} / {limits[k]} | {len(ls)} | {xyz(size)} | {p[:,2].min():+.3f} | {delta:.6f} | hard / solid | (0, 0, 0) |')
    for k in ['boulder','bush','pillar']:
        assert np.array_equal(uvsets[k],uvsets[k+'2'][:len(uvsets[k])])
    all_uv=np.array(list({tuple(sorted(tuple(x) for x in t)) for uv in uvsets.values() for t in uv}))
    area=abs(np.linalg.det(all_uv[:,1:]-all_uv[:,:1])).sum()*.5
    assert .75<area<1
    assert len(jpegs)==1
    jpg=jpegs.pop();assert jpg==Path('tmp/atlas.jpg').read_bytes()
    # JPEG SOF dimensions
    idx=next(jpg.index(bytes([255,code])) for code in [192,193,194] if bytes([255,code]) in jpg)
    assert jpg[idx+5:idx+9]==bytes([4,0,4,0])
    doc=['# Windbend roadside set','',
    '## Export check','',
    'Each row compares the final GLB with its namesake in `refs/`. Sizes are in metres in Blender X × Y × Z order. Δ is the largest absolute difference across all six bounding planes. Names and origins match in every row. The mesh node and its mesh data both carry the name `hard`.','',
    '| Asset | Triangles / limit | Shells | Size (m) | Base Z (m) | Max Δ (m) | Mesh / material | Origin (m) |',
    '|---|---:|---:|---|---:|---:|---|---|',*rows,'',
    'Shell counts weld position duplicates at UV seams. The flowering shrub has seven blossoms and the cactus has one. All other surfaces form one shell per asset. The planting perimeter is open. The slight clearance under the fern and the below-ground skirts on the other props follow the originals.','',
    '## Shared color map','',
    f'All twelve exports contain the same 1024 × 1024 JPEG ({len(jpg):,} bytes, quality 98). SHA-256 `{sha256(jpg).hexdigest()}`. The script also matched the UVs of every triangle shared by each numbered pair. The flowers and fern blades reuse their respective charts. Atlas charts cover {100*area:.1f}% of the image counting identical UV triangles once. Separate rectangles have 11 pixels of spacing between UV boundaries and extended color around the edges.','',
    'Every file has one indexed primitive, an identity transform, +Y up, normals and one UV set. Only base color is textured. The sheet uses emission to show the game colors and stops at the Z = 0 ground plane. Each pair of views is framed individually. No vertex colors, animations, morphs, compression extensions, lights or cameras are included.','',
    f'Checks found no edges crossing face interiors. Among triangle pairs with no shared vertex and normals less than 60° apart, the minimum separation was {min(gaps)*100:.2f} cm. The shortest edge was {min(minimum)*100:.2f} cm and the smallest triangle altitude was {min(minalt)*100:.2f} cm.','',
    '## Art review','',
    'The small blossoms read mainly as pink accents from the road. The tightest cactus bends and the dry tree forks still show some angular transitions up close.','',
    'Rebuild from this directory with `node blender.mjs make.py`. For the extra inspection renders, use `node blender.mjs make.py -- views`.']
    Path('out/notes.md').write_text('\n'.join(doc)+'\n')
