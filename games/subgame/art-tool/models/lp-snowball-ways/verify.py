import numpy as np, json, struct
from collections import Counter
from mathutils.bvhtree import BVHTree
import hashlib
limits=[2580,2580,2580,5550,4720,490,380,570]
def load(path):
    data=open(path,'rb').read()
    assert data[:4]==b'glTF' and struct.unpack_from('<I',data,8)[0]==len(data)
    end=20+struct.unpack_from('<I',data,12)[0]
    j=json.loads(data[20:end])
    def blob(idx):
        v=j['bufferViews'][idx]
        off=end+8+v.get('byteOffset',0)
        return data[off:off+v['byteLength']]
    def read(idx):
        a=j['accessors'][idx]
        return np.frombuffer(blob(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]).reshape(a['count'],-1)
    parts=[]
    for n in j['nodes']:
        m=j['meshes'][n['mesh']]
        p=m['primitives'][0]
        mat=j['materials'][p['material']]
        attr=p['attributes']
        info=(n['name'],m['name'],mat['name'])
        assert not set(n).intersection(['scale','rotation','translation','matrix'])
        tri=read(p['indices']).reshape(-1,3)
        coords=read(attr['POSITION'])
        if 'images' in j:
            assert len(j['images'])==1 and j['images'][0]['mimeType']=='image/jpeg'
            assert set(attr)=={'POSITION','NORMAL','TEXCOORD_0'}
            assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
            assert set(j).isdisjoint({'extensionsUsed','animations','cameras','skins'})
            uv=read(attr['TEXCOORD_0'])
            assert np.min(uv)>0 and np.max(uv)<1
            nn=read(attr['NORMAL'])
            assert np.allclose(np.linalg.norm(nn,axis=1),1,atol=.0002)
            xyz=uv[tri].astype(float)
            a,b,c=xyz.transpose(1,0,2)
            d,e=b-a,c-a
            det=abs(d[:,0]*e[:,1]-d[:,1]*e[:,0])
            assert det.min()>1e-11
        parts.append((info,coords,tri))
    image=blob(j['images'][0]['bufferView']) if 'images' in j else None
    return parts,image
def weld(parts):
    pts=np.concatenate([p for _,p,_ in parts])
    verts,ids=np.unique(pts,axis=0,return_inverse=True)
    ids=ids.ravel()
    indices=[]
    for _,p,t in parts:
        indices.extend(ids[t])
        ids=ids[len(p):]
    return verts,np.asarray(indices)
def comps(parts):
    p,f=weld(parts)
    parents=list(range(len(p)))
    def find(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]]
            i=parents[i]
        return i
    for i,j,k in f:
        parents[find(i)]=parents[find(k)]=find(j)
    return len({find(i) for i in range(len(p))})
def fmt(v):return '('+', '.join(f'{(0 if abs(q)<.0005 else q):.3f}' for q in v)+')'
def bounds(parts):
    v,_=weld(parts)
    return v.min(0),v.max(0)
def diagnostics(n,parts):
    p,f=weld(parts)
    ed=Counter((a,b) for face in f for a,b in zip(face,np.roll(face,-1)))
    bd=[(i,j) for i,j in ed if (j,i) not in ed]
    doubles=[(a,b) for (a,b),v in ed.items() if v>1]
    tree=BVHTree.FromPolygons(p.tolist(),f.tolist(),all_triangles=True,epsilon=.00001)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(f[i]).intersection(f[j])]
    nearhits=clearance(p,f)
    if nearhits:print('CLOSE',nearhits[:5])
    lens=np.linalg.norm(np.diff(p[np.array(list(ed))],axis=1),axis=-1)
    pos=p[f]
    normal=np.cross(pos[:,1]-pos[:,0],pos[:,2]-pos[:,0])
    area=np.linalg.norm(normal,axis=1)
    print(n,'edges',len(ed),'boundary',len(bd),'duplicates',len(doubles),'intersections',len(hits),'near',len(nearhits),'min length',round(lens.min(),5),'area',round(area.min(),7),'normal down',sum(normal[:,1]<0))
    if doubles:print('dup',p[doubles[:3]])
    if hits:print('hits',p[f[np.array(hits[:3])]])
    if lens.min()<.01:print('short',p[np.array(list(ed))[lens.ravel()<.01]][:3])
    if n in ['warm','powder'] or n.startswith('ground'):
        ib=[(a,b) for a,b in bd if (abs(p[a,0])<2.695 and -12.42<p[a,2]<12.42)] if n=='warm' else []
        if ib:print('gaps',p[ib[:4]])
    if n in ('lampGo','lampNo','post'):assert not bd
    assert lens.min()>=.01 and area.min()>0
    return len(doubles)+len(hits)+len(nearhits)
def verify(names):
    out=[]
    sha=set();seams=[]
    for n,limit in zip(names,limits):
        ref,_=load('refs/'+n+'.glb')
        model,im=load('out/'+n+'.glb')
        print('---',n)
        assert im[:2]==bytes.fromhex("ffd8")
        assert struct.unpack_from(">HH",im,im.index(bytes.fromhex("ffc0"))+5)==(1024,1024)
        sha.add(hashlib.sha256(im).hexdigest())
        mn,mx=bounds(ref)
        lo,hi=bounds(model)
        err=np.max(abs((hi-lo)/(mx-mn)-1))*100
        print('Bounds',fmt(lo),fmt(hi),'error %',err)
        assert [i for i,_,_ in ref]==[i for i,_,_ in model]
        dif=diagnostics(n,model)
        if n.startswith('ground'):
            pts,_=weld(model)
            for y in [-12,12]:seams.append(pts[pts[:,2]==y,:2])
        counts=[comps([part]) for part in model]
        tr=sum(len(t) for _,_,t in model)
        assert tr<=limit
        out.append((n,tr,limit,counts,comps(model),[i for i,_,_ in model],fmt(mn)+' – '+fmt(mx),fmt(lo)+' – '+fmt(hi),err,dif))
    print('seams',np.max(np.abs(np.array(seams)-seams[0])))
    print('images',len(sha))
    assert np.all(np.array(seams)==seams[0])
    assert all(r[-2]<2 and r[-1]==0 for r in out)
    notes(out,sha)
    return out,sha

def clearance(p,f):
    """Test all pairs of nonincident triangles within 5 mm, after welding UV splits.
    Minimum distance occurs on two edges, or from a vertex to a face interior."""
    tri=p[f].astype(float)
    low=tri.min(1)
    high=tri.max(1)+.005
    left=[];right=[]
    for i in range(len(f)):
        m=np.flatnonzero((low[i+1:,0]<=high[i,0])&(high[i+1:,0]>=low[i,0]))+i+1
        m=m[((low[m,1:]<=high[i,1:])&(high[m,1:]>=low[i,1:])).all(1)]
        m=m[~(f[m,:,None]==f[i]).any((1,2))]
        left.extend([i]*len(m));right.extend(m)
    if not left:return []
    A=tri[left];B=tri[right]
    def dot(x,y):return (x*y).sum(-1)
    def edge(x,a,b):
        s=b-a
        q=np.clip(dot(x-a,s)/dot(s,s),0,1)
        return np.linalg.norm(x-a-q[:,None]*s,axis=-1)
    dist=np.ones(len(A))
    for X,Y in [(A,B),(B,A)]:
        n=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0])
        n/=np.linalg.norm(n,axis=-1)[:,None]
        for y in Y.transpose(1,0,2):
            inside=np.ones(len(X),dtype=bool)
            for i in range(3):
                a,b=X[:,i-1],X[:,i]
                inside&=dot(n,np.cross(b-a,y-a))>=0
                dist=np.minimum(dist,edge(y,a,b))
            dist=np.minimum(dist,np.where(inside,abs(dot(n,y-a)),1))
    for i in range(3):
        for j in range(3):
            a,b=A[:,i-1],B[:,j-1]
            u,v=A[:,i]-a,B[:,j]-b
            n=np.cross(u,v)
            denom=np.maximum(1e-35,dot(n,n))
            t=dot(np.cross(b-a,v),n)/denom
            s=dot(np.cross(b-a,u),n)/denom
            gap=np.linalg.norm(a+t[:,None]*u-b-s[:,None]*v,axis=1)
            dist=np.minimum(dist,np.where((t>0)&(s>0)&(t<1)&(s<1),gap,1))
    return [(left[i],right[i],dist[i]) for i in np.flatnonzero(dist<.005)]

def notes(rows,sha):
    assert len(sha)==1
    header="""# Snowball Ways

All eight GLBs passed the file comparison. Each uses the same embedded 1024 × 1024 JPEG at quality 98 as its only base colour texture. Separate atlas regions have 14 px of combined padding. Repeated panels and materials reuse UVs.

## Geometry

Shells count connected surfaces per object after joining coincident positions across UV cuts. The last column also joins the matching rims of neighbouring objects. The 22 floating sparkles on powder stay separate.

| File | Triangles / limit | Shells by object | Total | Joined |
| --- | ---: | --- | ---: | ---: |"""
    lines=[header]
    for n,tr,limit,counts,comp,ids,*_ in rows:
        shells=', '.join(f'{i[0]} {c}' for c,i in zip(counts,ids))
        lines.append(f'| {n} | {tr} / {limit} | {shells} | {sum(counts)} | {comp} |')
    lines+=['','## Reference comparison','',
        'Object / mesh / material names below match the reference exactly. Every node has identity transforms and origin (0, 0, 0) in both files. Boxes give file minima and maxima in glTF XYZ metres, rounded to 1 mm. The percentage is the largest size change on any axis before rounding.','',
        '| File | Object / mesh / material | Reference box | Exported box | Max change |',
        '| --- | --- | --- | --- | ---: |']
    for n,tr,limit,counts,comp,ids,ref,box,err,dif in rows:
        triples='<br>'.join('`'+' / '.join(t)+'`' for t in ids)
        lines.append(f'| {n} | {triples} | {ref} | {box} | {err:.4f}% |')
    lines+=['','The six ground ends have identical edge positions. The track surfaces are open at their outlines. The post and signals close across their material boundaries. The check found no intersections or gaps below 5 mm between nonincident triangles.','',
            '## Art notes','',
            'The green glass carries a split lightning bolt on all four faces. The red glass carries a stop bar. The cluster on ground2 is spread slightly to keep the snow caps clear of one another. Internal part bounds change where the glass, posts and stones now meet their neighbours without overlap.','',
            'The snow caps still show a few straight edges up close, especially at the ends of the crossbeam. The three stone paintings repeat along warm.','',
            'Rebuild with `node blender.mjs make.py`. The unlit sheet uses the exported GLBs. The individual studies and two course views are in `tmp/`.','',
            'Shared JPEG SHA-256 `'+next(iter(sha))+'`','']
    open('out/notes.md','w',encoding='utf8').write('\n'.join(lines))
