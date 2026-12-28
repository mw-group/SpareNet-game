from inspectref import read
import numpy as np
from collections import defaultdict,Counter
from pathlib import Path
import hashlib,math
def data(path):
    j,a,buf=read(path)
    geo=[];parts=[];names=[];uv=[]
    for node in j['nodes']:
        m=j['meshes'][node['mesh']]
        for p in m['primitives']:
            v=a(p['attributes']['POSITION'])
            i=a(p['indices']).reshape(-1,3)
            geo.append(v[i])
            names.append((node['name'],m['name'],j['materials'][p['material']]['name']))
            parts.append((v.min(0),v.max(0)))
            if 'TEXCOORD_0' in p['attributes']:
                assert set(p['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
                uv.extend(a(p['attributes']['TEXCOORD_0'])[i])
    return j,buf,np.concatenate(geo),names,np.array(parts),np.array(uv)
def identity(j):
    return all(not any(k in node for k in ['matrix','scale','translation','rotation','children']) for node in j['nodes'])
def inspect(name,verbose=True):
    j,buf,g,n,p,uv=data('out/'+name+'.glb')
    r,_,_,rn,rp,_=data('refs/'+name+'.glb')
    def box(p):return np.array([p[:,0].min(0),p[:,1].max(0)])
    assert identity(j) and identity(r) and n==rn
    assert 'animations' not in j and 'cameras' not in j and 'extensionsRequired' not in j
    assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
    assert all(j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']==0 for m in j['materials'])
    view=j['bufferViews'][j['images'][0]['bufferView']]
    jpeg=buf[view.get('byteOffset',0):][:view['byteLength']]
    assert jpeg==Path('tmp/harbour.jpg').read_bytes()
    B=box(p);R=box(rp)
    err=np.abs(np.diff(B,axis=0)/np.diff(R,axis=0)-1)*100
    assert (uv>=0).all() and (uv<=1).all()
    dx,dy=np.diff(uv,axis=1).transpose(1,0,2)
    area=np.abs(dx[:,0]*dy[:,1]-dx[:,1]*dy[:,0])*1024**2*.5
    vv,ii=np.unique(g.reshape(-1,3),axis=0,return_inverse=True)
    ii=ii.reshape((-1,3))
    edges=defaultdict(list)
    for f,tri in enumerate(ii):
        for k in range(3):edges[tuple(sorted((tri[k-1],tri[k])))].append(f)
    adj=[set() for _ in g]
    for a in edges.values():
        for b in a:adj[b].update(a)
    unseen=set(range(len(g)));shells=[]
    while unseen:
        todo={unseen.pop()};hit=set()
        while todo:
            a=todo.pop()
            hit.add(a);todo.update(adj[a]-hit)
        unseen-=hit
        shells.append(sorted(hit))
    closed=Counter(map(len,edges.values()))
    vol=np.einsum('ij,ij->i',g[:,0],np.cross(g[:,1],g[:,2]))/6
    assert set(closed)=={2} and len(j['textures'])==1
    assert np.min(np.linalg.norm(g-np.roll(g,1,axis=1),axis=2))>=.01
    assert np.min(area)>1e-6 and all(vol[s].sum()>0 for s in shells)
    if verbose:
        print(name,len(g),'area0:',sum(area<.001),'narrow:',sum(area<.2),'edges',closed,'shells',[(len(s),round(float(sum(vol[s])),5)) for s in shells])
        print('bounds',B.round(4).tolist(),'error',err.round(3),'parts max',np.max(np.abs(p-rp)))
        if np.min(area)<.00001:print('degenerate',np.where(area<.00001)[0][:15])
    if verbose and __name__!='__main__':
        from mathutils.bvhtree import BVHTree
        b=BVHTree.FromPolygons(vv,ii,all_triangles=True)
        crossed=[(a,c) for a,c in b.overlap(b) if a<c and not set(ii[a])&set(ii[c])]
        print('CROSS',name,len(crossed),crossed[:8])
        assert not crossed
        if crossed:
            np.savetxt('tmp/'+name+'.cross',np.array([[a,c,*g[a].mean(0),*g[c].mean(0)] for a,c in crossed]),fmt='%.4f')
    return len(g),len(shells),B,R,err.max(),n,p,rp
if __name__=='__main__':
    for p in Path('out').glob('*.glb'):inspect(p.stem)

def notes(names,limits):
    import paint, bpy
    info=bpy.data.images.load(str(Path('tmp/harbour.jpg').resolve()))
    assert tuple(info.size)==(1024,1024) and info.file_format=='JPEG'
    atlas=Path('tmp/harbour.jpg').read_bytes()
    boxes=[]
    for x,y,w,h,r in paint.layout.values():
        if r:w,h=h,w
        for i,j,s,t in boxes:assert max(x-i-s,y-j-t,i-x-w,j-y-h)>=12
        boxes.append((x,y,w,h))
    text=['# Island harbour','',
    'Blender 5.1 · metres · glTF +Y up · unlit base colour',
    '',
    'All seven exports contain the same 1024 × 1024 JPEG, verified byte for byte. The shared trim sheet uses 12 px gutters with extended edge colours. Matching boards and fittings reuse the same UV regions.',
    '',
    '| Model | Triangles / cap | Shells | Largest span change | Object, mesh, material and origin |',
    '|---|---:|---:|---:|---|']
    bounds=['','## Bounds in metres','',
      'The audit reads the vertices in each GLB and its reference. Each pair gives the minimum and maximum in glTF X, Y, Z order. All node transforms are identity in both versions, including the offset piers.','',
      '| Model | Reference | Export |','|---|---|---|']
    def box(a):
        return ' to '.join('('+', '.join(f'{v:.4f}' for v in row)+')' for row in a)
    for name,lim in zip(names,limits):
        n,k,b,r,d,parts,p,rp=inspect(name)
        assert n<=lim and d<2
        text.append(f'| {name} | {n} / {lim} | {k} | {d:.3f}% | Match |')
        bounds.append(f'| {name} | {box(r)} | {box(b)} |')
        if name=='ferry':
            bounds.append(f'| ↳ hard-light | {box(rp[1])} | {box(p[1])} |')
    text+=['',
      'Every file retains `hard` with `solid`. The ferry also retains `hard-light` with `lit_shine` for the ten saloon windows and pilot windscreen. Its lit panels share the edges of the window openings.',
      '',
      'Shells are connected surfaces after welding coincident positions across UV, normal and material splits. The ferry has two separate lifebuoys. The rowboat has two removable thwarts and two oars. All shells are closed. No non-adjacent triangle intersections were found.',
      *bounds,'','## Art notes','',
      'The broken pier has exposed runners to support the remaining boards. The rope curves and market fruit still show facets at close range, and the smallest sun marks soften at 12 m.',
      '',
      'Rebuild from the project directory with `node blender.mjs make.py`. The script renders the references, builds the shared atlas and meshes, exports, reimports for unlit proofs and checks the GLBs.',
      '',f'JPEG SHA-256 `{hashlib.sha256(atlas).hexdigest()}`','']
    Path('out/notes.md').write_text('\n'.join(text))
