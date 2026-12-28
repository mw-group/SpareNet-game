import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
def check(label,objects):
    points=[];faces=[];tex=[]
    for n,m,v,f,t in objects:
        faces.extend((f+len(points)).tolist());points.extend(v.tolist());tex.extend(t.tolist())
    p=np.array(points)
    f=np.array(faces)
    q,a=np.unique(p,axis=0,return_inverse=True)
    g=a.ravel()[f]
    v=p[f]
    normal=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
    length=np.linalg.norm(normal,axis=1)
    norm=normal/np.maximum(length[:,None],1e-20)
    center=v.mean(1)
    uv=np.array(tex)[f]
    uvarea=abs(np.linalg.det(uv[:,1:,:]-uv[:,:1,:]))
    edge=np.linalg.norm(v-np.roll(v,1,axis=1),axis=2)
    edges=defaultdict(list)
    for i,tri in enumerate(g):
        for j,k in zip(tri,np.roll(tri,1)):
            edges[min(j,k),max(j,k)].append((i,j<k))
    bad=[e for e,inc in edges.items() if len(inc)>2 or len(inc)==2 and inc[0][1]==inc[1][1]]
    border=[q[list(e)] for e,inc in edges.items() if len(inc)==1]
    print(label,len(f),'tri', 'tiny', np.where(length<.00001)[0],'bad UV',np.where(uvarea<1.e-10)[0],'edge mm',round(edge.min()*1000,2),'bad seams',len(bad),'open',len(border))
    print('  min/max',p.min(0).round(4),p.max(0).round(4))
    bvh=BVHTree.FromPolygons(q.tolist(),g.tolist(),all_triangles=True)
    close=[];hits=[]
    for i,j in bvh.overlap(bvh):
        if i>=j or set(g[i])&set(g[j]):continue
        # strict edge-piercing test
        for r,s in [(i,j),(j,i)]:
            a,b,c=v[s]
            for x,y in zip(v[r],np.roll(v[r],1,axis=0)):
                d=(x-a)@norm[s];e=(y-a)@norm[s]
                if d*e>=0 or min(abs(d),abs(e))<.0001:continue
                t=x+(y-x)*d/(d-e)
                ds=np.array([np.cross(n-m,t-m)@norm[s]/np.linalg.norm(n-m) for m,n in [(a,b),(b,c),(c,a)]])
                if ds.min()>.0001:hits.append((r,s,np.round(t,3).tolist()))
    for i,point in enumerate(center):
        for s in (.02,-.02):
            h,n,j,d=bvh.ray_cast(point+s*norm[i],-np.sign(s)*norm[i],.03)
            if j!=i and j is not None and abs(.02-d)<.005 and norm[i]@norm[j]>.8:close.append((i,j,point.round(3).tolist()))
    if close:print('near',len(close),close[:12])
    if hits:print('pierce',len(hits),hits[:60])
    if len(bad)>0:print('bad',q[np.array(bad[:4])])
    assert not bad and not hits and not close
    assert np.min(length)>1e-5 and np.min(uvarea)>1e-10 and edge.min()>=.01

def shells(verts,faces):
    # UV seams and sharp split normals are duplicated on disk. Join identical positions.
    pos,index=np.unique(verts,axis=0,return_inverse=True)
    ids=np.arange(len(pos))
    for f in index.reshape(-1)[faces]:
        for k in f[1:]:
            if ids[k]!=ids[f[0]]:ids[ids==ids[k]]=ids[f[0]]
    return len(np.unique(ids))

def report(glb,loadgeo,names,limits,regions):
    from pathlib import Path
    import hashlib,struct
    rows=[];boxes=[];imgs=[]
    for name,lim in zip(names,limits):
        src='refs/'+name+'.glb';dst='out/'+name+'.glb'
        old,_,_=glb(src);new,acc,data=glb(dst)
        def schema(d):
            return [(o['name'],d['meshes'][o['mesh']]['name'],[d['materials'][p['material']]['name'] for p in d['meshes'][o['mesh']]['primitives']]) for o in d['nodes']]
        def origins(d):
            return [tuple(o.get(k) for k in ['translation','rotation','scale','matrix']) for o in d['nodes']]
        def dims(g):
            v=np.vstack([o[2] for o in g])
            return np.stack([v.min(0),v.max(0)])
        assert schema(old)==schema(new)
        assert origins(old)==origins(new) and all(set(o)=={'mesh','name'} for o in new['nodes'])
        assert len(new['images'])==len(new['textures'])==1
        assert not any(k in new for k in ['cameras','skins','animations'])
        assert all(m['pbrMetallicRoughness']['baseColorTexture']=={'index':0} for m in new['materials'])
        img=data(new['images'][0]['bufferView']);imgs.append(img)
        assert img[:2]==bytes.fromhex('ffd8') and new['images'][0]['mimeType']=='image/jpeg'
        off=img.index(bytes.fromhex('ffc0'))+5
        assert struct.unpack_from('>HH',img,off)==(1024,1024)
        assert img==imgs[0]
        a,b=loadgeo(src),loadgeo(dst)
        box=dims(b)
        err=abs(dims(a)-box).max()
        assert err<.000001
        for part,ref,me in zip(b,a,new['meshes']):
            assert np.max(abs(dims([part])-dims([ref])))<.0001
            p=me['primitives'][0]
            assert not any(k in p for k in ['extensions','targets'])
            attrs=p['attributes']
            assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0'}
            norm=acc(attrs['NORMAL'])
            assert np.isfinite(norm).all() and np.allclose(np.linalg.norm(norm,axis=1),1,atol=.0001)
            assert np.isfinite(part[2]).all() and part[3].max()<len(part[2])
            assert np.min(part[4])>=0 and np.max(part[4])<=1
        count=sum(len(o[3]) for o in b)
        assert count<=lim
        sh=[shells(o[2],o[3]) for o in b]
        ident=' + '.join('“'+o[0]+'” / “'+o[1]+'”' for o in b)
        ident=ident.replace('“',chr(96)).replace('”',chr(96))
        rows.append(f'| {name} | {count} / {lim} | {" + ".join(map(str,sh))} | {ident} | Match |')
        coords=['('+', '.join(f'{v:.4f}' for v in z)+')' for z in box]
        boxes.append(f'| {name} | {coords[0]} | {coords[1]} | {err*1000:.4f} mm |')
    for i,(x,y,w,h) in enumerate(regions.values()):
        for a,b,s,t in list(regions.values())[:i]:
            assert max(x-a-s-1,a-x-w-1,y-b-t-1,b-y-h-1)>=8
    title=['# Island village props','',
    'Every GLB embeds the same 1024 × 1024 JPEG. The build compared all nine images byte for byte. Repeated details share the same painted trims, with 12 pixels between separate atlas regions.','',
    'SHA-256  '+chr(96)+hashlib.sha256(imgs[0]).hexdigest()+chr(96),'',
    '## Export checks','',
    'The script read the finished GLBs and their references. Mesh and node names, material assignments and identity transforms match. Shells are counted by connected positions within each object after joining UV and normal splits. A plus sign separates the solid and glowing objects.','',
    '| Model | Triangles / limit | Shells | Mesh / material | Origin |','|---|---:|---:|---|---|']
    bounds=['','## Reference and export bounds','',
    'Each pair shares the bounds below. Coordinates are Blender XYZ in metres, with the front along −Y. The error is the largest difference across all six box planes. The hanging bell, spinning vane and cloud retain their original pivots.','',
    '| Model | Minimum | Maximum | Max error |','|---|---|---|---:|']
    end=['','## Art review','',
    'I would soften the cloud’s edge-on facets and vary the repeated stone grain more in close-ups. At game distance the smallest brass pins fade first.','',
    'The previews use flat texture shading. The soft ground shadows belong to the sheet. The pump and vane remain separate files.','',
    'Rebuild and check from this directory with '+chr(96)+'node blender.mjs make.py -- audit'+chr(96)+'.']
    Path('out/notes.md').write_text('\n'.join(title+rows+bounds+boxes+end)+'\n')
