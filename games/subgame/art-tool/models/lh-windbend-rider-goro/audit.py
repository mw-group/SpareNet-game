from inspectref import read,acc
from collections import Counter,defaultdict
import numpy as np
from pathlib import Path
rpath='refs/rider-goro.glb'
opath='out/lh-windbend-rider-goro.glb'
def info(path):
    j,b=read(path)
    def data(i):return acc(j,b,i)
    animations={}
    for a in j['animations']:
        sam=a['samplers']
        samples=[data(s['input']) for s in sam]
        start=min(t.min() for t in samples);end=max(t.max() for t in samples)
        animations[a['name']]=(float(start),float(end),a['channels'],[(s.get('interpolation','LINEAR'),data(s['input']).tobytes(),data(s['output']).tobytes()) for s in sam])
    bones=[j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
    meshes=[i['name'] for i in j['meshes']]
    h=data(j['meshes'][0]['primitives'][0]['attributes']['POSITION'])[:,1]
    return j,b,bones,meshes,animations,(h.min(),h.max()),data(j['skins'][0]['inverseBindMatrices'])
def topology(path=opath,verbose=False):
    j,b=read(path)
    meshcount=[];pv=[];ff=[];uv=[];gg=[]
    for m in j['meshes']:
        for p in m['primitives']:
            attrs=p['attributes']
            pos,norm,tex,ji,we=[acc(j,b,attrs[k]) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
            assert len(attrs)==5 and np.isfinite(tex).all() and tex.min()>0 and tex.max()<1
            assert np.abs(np.linalg.norm(norm,axis=1)-1).max()<.0001
            assert we.min()>=0 and np.max(abs(we.sum(1)-1))<.0001 and ji.max()<15
            f=acc(j,b,p['indices']).reshape((-1,3)).astype(int)
            gg.append(ji[np.arange(len(pos)),we.argmax(1)][f])
            meshcount.append(len(f))
            pv.extend(pos[f]);uv.extend(tex[f])
    u=np.array(uv)*1024
    tri=np.array(pv).astype(float)
    P,ind=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True);ind=ind.reshape(-1,3)
    e=np.linalg.norm(tri-np.roll(tri,1,1),axis=2)
    print(meshcount,len(tri),'edges',e.min(),'height',P[:,1].min(),P[:,1].max())
    def groups(ind):
        roots={}
        def find(a):
            if a not in roots:roots[a]=a
            while a!=roots[a]:
                roots[a]=roots[roots[a]]
                a=roots[a]
            return a
        for a,b,c in ind:
            roots[find(a)]=find(c);roots[find(b)]=find(c)
        return np.array([int(find(a)) for a,b,c in ind])
    shells=groups(ind);counts=Counter(shells)
    print(len(counts),'shells',sorted(counts.values(),reverse=True))
    uvp,iuv=np.unique(u.reshape(-1,2),axis=0,return_inverse=True);iuv=iuv.reshape(-1,3)
    islands=groups(iuv)
    ar=np.linalg.det(u[:,1:]-u[:,:1])
    print(len(set(islands)),'UV islands',abs(ar).sum()/2/1024**2)
    bb=[]
    for t in set(islands):
        mask=islands==t
        if ar[mask].min()*ar[mask].max()<=0:print('uv flip',t)
        b=u[mask].reshape(-1,2)
        bb.append([b.min(0),b.max(0)])
    bb=np.array(bb)
    dist=bb[:,None,0]-bb[None,:,1]
    gaps=np.linalg.norm(np.maximum(0,np.maximum(dist,dist.transpose(1,0,2))),axis=2)
    np.fill_diagonal(gaps,1024)
    print('min bbox margin',gaps.min())
    if verbose:
        # sample parallel facing surfaces at triangle centres
        N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]
        centers=tri.mean(1);lo=tri.min(1);hi=tri.max(1)
        labels={v:k for k,v in enumerate(dict.fromkeys(shells))}
        hit=Counter()
        for i,p in enumerate(centers):
            di=(p-tri[:,0]);d=np.sum(di*N,axis=1)
            keep=(abs(d)<.004)&(N@N[i]>.9)&np.all((p>lo-.004)&(p<hi+.004),axis=1)&(shells!=shells[i])
            if keep.any():
                q=np.flatnonzero(keep)
                delta=tri[q]-p
                ok=np.all((np.cross(delta,np.roll(delta,-1,axis=1))*N[q,None]).sum(2)>0,axis=1)
                for v in q[ok]:
                    hit[(labels[shells[i]],labels[shells[v]])]+=1
                    print('near',i,v,labels[shells[i]],labels[shells[v]],p.round(4),d[v])
        print('close',hit)
    return len(ind),len(counts),int(gaps.min()+.0001),abs(ar).sum()/2/1024**2
if __name__=='__main__':
    topology(verbose=True)

def notes():
    r,rb,b0,m0,a0,z0,i0=info(rpath)
    g,data,b1,m1,a1,z1,i1=info(opath)
    assert b0==b1 and m0==m1 and a0==a1 and z0==z1 and np.array_equal(i0,i1)
    assert g['nodes']==r['nodes'] and g['scenes']==r['scenes']
    assert 'cameras' not in g and 'extensionsUsed' not in g
    names=lambda doc:[doc['materials'][m['primitives'][0]['material']]['name'] for m in doc['meshes']]
    assert names(g)==names(r)
    assert len(g['images'])==len(g['textures'])==1
    assert g['images'][0]['mimeType']=='image/jpeg'
    assert all(m['pbrMetallicRoughness']['baseColorTexture']['index']==0 for m in g['materials'])
    v=g['bufferViews'][g['images'][0]['bufferView']]
    jpeg=data[v['byteOffset']:v['byteOffset']+v['byteLength']]
    assert jpeg.startswith(b'\xff\xd8')
    i=jpeg.find(b'\xff\xc0')+5
    size=[int.from_bytes(jpeg[h:h+2],'big') for h in [i,i+2]]
    assert size==[1024,1024]
    count,shells,gap,cov=topology()
    assert count<=4000 and gap>=8
    rows=[]
    for a,clip in a1.items():
        s,e=clip[:2]
        rows.append(f'| {a} | {a0[a][1]-a0[a][0]:.6f} | {e-s:.6f} | {s:.6f} – {e:.6f} |')
    metrics=f"""# Goro · Windbend 05

{count:,} triangles across {shells} loose shells after welding matching positions. Counting each object separately gives 25 shells for the main mesh and two for the light lenses. One continuous suit from the collar through the gloves and boots. The helmet and face form a second shell. The wheel hubs remain free.

One embedded 1024 × 1024 JPEG supplies both base colors. UV coverage is {cov:.1%} with {gap} px minimum island spacing. The rest pose spans {z1[0]:.6f} to {z1[1]:.6f} m vertically, matching the reference.

## File comparison

Read back `refs/rider-goro.glb` and `out/lh-windbend-rider-goro.glb`. Both meshes and their materials match in order, `frame` with `solid` and `frame-light` with `lit_shine`. All 15 bone names, node transforms, parent links and inverse bind matrices match.

{', '.join('`'+n+'`' for n in b1)}

All six action names, channels, sample times and sample values match exactly. Length is the last key time minus the first, in seconds.

| Action | Reference | Export | Key range in both |
| --- | ---: | ---: | ---: |
""" + '\n'.join(rows)+"""

## Remaining compromises

The thighs clip the jacket during the tight tuck in `fall`. Deep bends can pinch the elbows and underarms. The painted cooling fins soften in close profile.

Rebuild from the project folder with `node blender.mjs make.py`. The face painting and tiger markings use the original turnaround in `concept.png`.
"""
    Path('out/notes.md').write_text(metrics)
    print('Matched skeleton, meshes, dimensions and sampled animations.')
