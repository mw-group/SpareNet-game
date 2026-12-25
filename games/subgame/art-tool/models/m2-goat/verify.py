"""Check UV packing in the final index buffer, including cuts and chart tips."""
import sys
sys.path.insert(0,'refs')
import numpy as np
from preserve import *
from collections import Counter,defaultdict
def check():
    g,b=read('out/m2-goat.glb')
    p=stream(g,b,0);uv=stream(g,b,2).astype(float)*1024
    tri=stream(g,b,5).reshape(-1,3)
    u,v,w=uv[tri].transpose(1,0,2);e=v-u;f=w-u
    area=.5*(e[:,0]*f[:,1]-e[:,1]*f[:,0])
    adj=defaultdict(set)
    edges=Counter()
    for i,j,k in tri.tolist():
        for x,y in [(i,j),(j,k),(k,i)]:
            adj[x].add(y);adj[y].add(x)
            edges[tuple(sorted([x,y]))]+=1
    cid=np.full(len(p),-1)
    charts=[]
    for i in adj:
        if cid[i]!=-1:continue
        chunk=[i];cid[i]=len(charts)
        for j in chunk:
            for k in adj[j]:
                if cid[k]<0:cid[k]=cid[i];chunk.append(k)
        charts.append(chunk)
    ids=cid[tri[:,0]]
    for j in range(len(charts)):
        a=area[ids==j]
        assert a.min()*a.max()>0,('orientation flips',j,len(a),min(a),max(a))
    e=np.array([t for t,w in edges.items() if w==1])
    c=np.unique(e)
    a=uv[e[:,0]];v=uv[e[:,1]]-a
    t=((uv[c,None]-a)*v).sum(-1)/np.maximum(1e-8,(v*v).sum(-1))
    d=np.linalg.norm(uv[c,None]-a-v*t.clip(0,1)[:,:,None],axis=2)
    d[cid[c,None]==cid[e[:,0]]]=1e8
    print(len(charts),'islands / gap',d.min(),'pixels, edge',min(uv.min(),1024-uv.max()),'coverage',np.abs(area).sum()/1024**2,'minimum area',abs(area).min())
    assert d.min()>=8
    vx=np.unique(p,axis=0,return_inverse=True)[1].ravel()
    weld=Counter()
    for i,j,k in vx[tri].tolist():
        for a,b in [(i,j),(j,k),(k,i)]:weld[a,b]+=1
    assert all(n==1 and weld[b,a]==1 for (a,b),n in weld.items())
    print('watertight at',vx.max()+1,'positions, minimum edge',1000*min(np.linalg.norm(p[i]-p[j]) for i,j in edges))

def document():
    import os
    g,b=read('out/m2-goat.glb')
    ref,data=read('refs/m2-goat.glb')
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins']
    assert g['animations']==ref['animations']
    assert clips(g)==clips(ref)
    for i in range(6,len(ref['accessors'])):
        assert np.array_equal(stream(g,b,i),stream(ref,data,i))
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==len(g['textures'])==1
    assert g['meshes'][0]['name']=='goat' and g['materials'][0]['name']=='body'
    assert not any(k in g for k in ('cameras','extensionsRequired','extensionsUsed'))
    primitive,=g['meshes'][0]['primitives']
    assert not ('targets' in primitive or 'extensions' in primitive)
    assert set(primitive['attributes'])=={'TEXCOORD_0','JOINTS_0','WEIGHTS_0','NORMAL','POSITION'}
    img=g['images'][0]
    assert img['mimeType']=='image/jpeg'
    size=g['bufferViews'][img['bufferView']]['byteLength']
    total=os.path.getsize('out/m2-goat.glb')
    assert size<=260000 and total<500000
    positions=stream(g,b,0)
    v,first,ix=np.unique(positions,axis=0,return_index=True,return_inverse=True)
    ix=ix.ravel()
    # Confirm identical joint influences on either side of every UV cut.
    wt=np.zeros((len(positions),15))
    np.add.at(wt,(np.arange(len(wt))[:,None],stream(g,b,3)),stream(g,b,4))
    assert np.max(abs(wt.sum(axis=1)-1))<1.e-5 and np.max((wt>0).sum(axis=1))<=4
    assert np.allclose(wt,wt[first[ix]]) and np.min(wt)>=0
    assert np.allclose(np.linalg.norm(stream(g,b,1),axis=1),1,atol=1.e-5)
    tri=ix[stream(g,b,5).reshape(-1,3)]
    assert len(tri)<=2200
    x,y,z=v[tri].transpose(1,0,2)*1000
    base=np.maximum.reduce([np.linalg.norm(d,axis=1) for d in (x-y,y-z,z-x)])
    altitude=np.linalg.norm(np.cross(y-x,z-x),axis=1)/base
    print('minimum altitude',altitude.min())
    assert altitude.min()>=10
    links=defaultdict(set)
    for i,j,k in tri.tolist():
        for u,r in [(i,j),(j,k),(k,i)]:links[u].add(r)
    rest=set(links)
    n=0
    while rest:
        pending=[rest.pop()]
        n+=1
        for j in pending:
            add=links[j]&rest
            rest-=add
            pending.extend(add)
    assert n==1
    with open('out/notes.md','w',encoding='utf-8') as fd:
        fd.write(f"""# Pepper

{len(tri):,} triangles · {n} continuous watertight shell · {v[:,1].max():.3f} m to the taller horn  
One 1024 × 1024 base colour JPEG ({size:,} bytes). The GLB is {total:,} bytes.

The mesh, collar and bell share a single surface. All 15 bones, inverse bind matrices and six sampled motions match the reference.

**Limitations**  
The beard curl and ear tips still look a little angular in close-up. The collar compresses at full graze. Some hooves dip below the ground plane during the original motion, most visibly in graze and the hop crouch.

Rebuild with `node blender.mjs make.py`.
""")

if __name__=='__main__':
    check()
    document()
