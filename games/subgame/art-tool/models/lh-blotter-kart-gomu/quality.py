"""Measurements on the export itself, after welding the UV borders."""
import numpy as np
from collections import Counter
import deliver

def unpack(d,b,i):
    a=d['accessors'][i]
    return np.frombuffer(deliver.raw(d,b,i),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape((a['count'],-1))
def pieces(f):
    graph={}
    for face in f:
        for i in face:graph.setdefault(i,set()).update(face)
    parts=[]
    while graph:
        work={next(iter(graph))};seen=set()
        while work:
            v=work.pop();seen.add(v)
            work.update(graph.pop(v)-seen)
        parts.append(list(seen))
    return parts
def audit(ref):
    d,b,joints,meshes,acts=deliver.stats(deliver.target)
    p=d['meshes'][0]['primitives'][0]
    idx=unpack(d,b,p['indices']).reshape((-1,3))
    att={k:unpack(d,b,i) for k,i in p['attributes'].items()}
    assert sorted(att.keys())==['JOINTS_0','NORMAL','POSITION','TEXCOORD_0','WEIGHTS_0']
    assert abs(np.linalg.norm(att['NORMAL'],axis=1)-1).max()<.0001
    assert abs(att['WEIGHTS_0'].sum(axis=1)-1).max()<.00001
    V,mapping=np.unique(att['POSITION'],axis=0,return_inverse=True)
    f=mapping.reshape(-1)[idx]
    groups=pieces(f)
    assert len(groups)==2
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])
    count=Counter(tuple(sorted(edge)) for edge in e)
    assert set(count.values())=={2} and len(set(map(tuple,e)))==len(e)
    edges=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1)
    print('Shortest edge',edges.min(),'shells',[len(q) for q in groups])
    assert edges.min()>.008
    uv=att['TEXCOORD_0'].astype(float)*1024
    a,b1,c=uv[idx].transpose(1,0,2)
    det=(b1[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b1[:,1]-a[:,1])
    groups=pieces(idx);margin=1024.
    assert abs(det).min()>0
    for group in groups:
        vertices=np.isin(idx[:,0],group)
        other=uv[~np.isin(np.arange(len(uv)),group)]
        for corner in range(3):
            A=uv[idx[vertices,corner]]
            B=uv[idx[vertices,(corner+1)%3]]
            mn=other.min(0);mx=other.max(0)
            lo=np.minimum(A,B).min(0);hi=np.maximum(A,B).max(0)
            if np.max(np.maximum(lo-mx,mn-hi))>margin:continue
            # Distance of each vertex on other charts to the nearest segment.
            for start in range(0,len(A),256):
                m=A[start:start+256];n=B[start:start+256]
                v=(n-m)[:,None,:];r=other[None,:,:]-m[:,None,:]
                t=((r*v).sum(-1)/(v*v).sum(-1)).clip(0,1)
                margin=min(margin,np.sqrt(((r-t[:,:,None]*v)**2).sum(-1).min()))
    coverage=abs(det).sum()/2/1024**2
    print('charts',len(groups),'margin',margin,'coverage',coverage)
    assert margin>=8
    return len(idx),margin,coverage

def notes(ref,count):
    from pathlib import Path
    triangles,gap,coverage=audit(ref)
    orig,src,bones,meshes,old=deliver.stats(ref)
    d,raw,joints,objects,new=deliver.stats(deliver.target)
    assert old==new and bones==joints and meshes==objects
    def box(doc):
        acc=doc['accessors'][doc['meshes'][0]['primitives'][0]['attributes']['POSITION']]
        return acc['min'],acc['max']
    assert box(orig)==box(d)
    assert len(d['images'])==1 and d['images'][0]['mimeType']=='image/jpeg'
    assert deliver.view(d,raw,d['images'][0]['bufferView'])==Path('atlas.jpg').read_bytes()
    assert [m['name'] for m in orig['materials']]==[m['name'] for m in d['materials']]
    md=f"""# Gomu · Matchbox racer

{triangles:,} triangles, two closed shells in one skinned mesh. The bear is continuous. The match stems and steering column join the kart at sockets in the deck. Wheels are separate game assets.

One embedded 1024 × 1024 RGB JPEG, quality 98. The unlit base colour uses {coverage:.1%} of the atlas with {gap:.1f} px minimum spacing between islands. The reference assigns only `solid`. Its unused `wax` material is retained.

## GLB comparison

Both files contain mesh `{' '.join(meshes)}` and bones {', '.join('`'+b+'`' for b in bones)}. All bounds match, including the top at 1.599121 m and underside at 0.229980 m. The hierarchy, rest transforms, inverse bind matrices, animation channels, sample times, values and interpolation match.

| Motion | First key (s) | Original end (s) | Export end (s) | Key span in both (s) |
| --- | ---: | ---: | ---: | ---: |
"""
    for name,(start,end,*_) in old.items():
        md+=f"| {name} | {start:.6f} | {end:.6f} | {new[name][1]:.6f} | {end-start:.6f} |\n"
    md+=f"""
Blender checked {count} poses at 96 Hz without finding intersections between triangles that share no vertices.

## Remaining compromise

The outer paw comes off the steering rim during the deepest lean. The fixed arm motion has no wrist control. The curled fingers share a silhouette, with their separation painted into the texture.
"""
    Path('out/notes.md').write_text(md)
