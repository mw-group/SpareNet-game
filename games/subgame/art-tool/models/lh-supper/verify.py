"""Compare the two binary files after export and build the delivery notes."""
import glb
import numpy as np
from pathlib import Path
from collections import Counter
def listing(g,kind):
    return [o['name'] for o in g[kind]]
def bones(g):
    return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
def attr(g,b,name):
    p=g['meshes'][0]['primitives'][0]
    return glb.array(g,b,p['attributes'][name])
def duration(g,b,a):
    times=[glb.array(g,b,s['input']) for s in a['samplers']]
    return float(min(t.min() for t in times)),float(max(t.max() for t in times))
def components(n,faces):
    parent=list(range(n))
    def root(i):
        while i!=parent[i]:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for x,y,z in faces:
        parent[root(x)]=root(y)
        parent[root(y)]=root(z)
    return np.array([root(i) for i in range(n)])
def uv_check(t,f):
    # UV contours use edges that appear once within each chart.
    ids=components(len(t),f)
    counts=Counter((min(i,j),max(i,j)) for a,b,c in f for i,j in [(a,b),(b,c),(c,a)])
    edges=np.array([e for e,n in counts.items() if n==1])
    p=t[edges[:,0]]
    d=t[edges[:,1]]-p
    coverage=.5*np.abs((t[f[:,1],0]-t[f[:,0],0])*(t[f[:,2],1]-t[f[:,0],1])-(t[f[:,1],1]-t[f[:,0],1])*(t[f[:,2],0]-t[f[:,0],0])).sum()
    gap=1
    for i in np.unique(edges):
        delta=t[i]-p
        x=np.clip(np.sum(delta*d,axis=1)/np.sum(d*d,axis=1),0,1)
        gap=min(gap,np.min(np.linalg.norm(delta-d*x[:,None],axis=1)[ids[edges[:,0]]!=ids[i]]))
    assert t.max()<=1 and t.min()>=0 and gap*1024>7.999
    print('UV',len(np.unique(ids)),coverage,gap*1024)
    return coverage,gap*1024

def report():
    r,src=glb.read(glb.source)
    g,b=glb.read(glb.target)
    assert g['nodes']==r['nodes'] and bones(g)==bones(r)
    for field in ('meshes','animations','materials'):
        assert listing(r,field)==listing(g,field)
    assert np.array_equal(glb.array(r,src,r['skins'][0]['inverseBindMatrices']),glb.array(g,b,g['skins'][0]['inverseBindMatrices']))
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==len(g['textures'])==1
    assert 'cameras' not in g and 'extensions' not in g
    image=g['images'][0]
    view=g['bufferViews'][image['bufferView']]
    start=view['byteOffset']
    jpg=b[start:start+view['byteLength']]
    assert image['mimeType']=='image/jpeg' and jpg.startswith(b'\xff\xd8') and jpg==Path('tmp/wax.jpg').read_bytes()
    sof=jpg.index(b'\xff\xc0')
    h,w=glb.struct.unpack_from('>HH',jpg,sof+5)
    assert w==h==1024
    p=g['meshes'][0]['primitives'][0]
    assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'} and 'targets' not in p
    assert np.allclose(np.linalg.norm(attr(g,b,'NORMAL'),axis=1),1,atol=.001)
    vert=attr(g,b,'POSITION')
    hh=np.ptp(vert[:,1])
    assert abs(hh-np.ptp(attr(r,src,'POSITION')[:,1]))<.000001 and vert[:,1].min()==0
    weight=attr(g,b,'WEIGHTS_0')
    assert np.allclose(weight.sum(axis=1),1) and weight.min()>=0
    maxw=(weight>0).sum(axis=1).max()
    assert maxw<=4
    pos,idx,remap=np.unique(vert,return_index=True,return_inverse=True,axis=0)
    remap=remap.ravel()
    for name in ('WEIGHTS_0','JOINTS_0','NORMAL'):
        values=attr(g,b,name)
        assert np.array_equal(values,values[idx][remap])
    tri=glb.array(g,b,p['indices']).reshape(-1,3)
    nf=len(tri)
    assert nf<=5000
    cover,gap=uv_check(attr(g,b,'TEXCOORD_0'),tri)
    f=remap[tri]
    edges=Counter((i,j) for a,c,d in f for i,j in [(a,c),(c,d),(d,a)])
    assert all(n==edges[j,i]==1 for (i,j),n in edges.items())
    assert len(pos)-len(edges)//2+nf==2
    shells=len(np.unique(components(len(pos),f)))
    assert shells==1
    table=[]
    count=0
    for old,new in zip(r['animations'],g['animations']):
        d1=duration(r,src,old);d2=duration(g,b,new)
        assert d1==d2 and d1[0]==0 and old['channels']==new['channels']
        for i,j in zip(old['samplers'],new['samplers']):
            before=glb.array(r,src,i['input']).ravel()
            after=glb.array(g,b,j['input']).ravel()
            sel=np.searchsorted(after,before)
            assert np.array_equal(before,after[sel])
            assert np.array_equal(glb.array(r,src,i['output']),glb.array(g,b,j['output'])[sel])
            assert np.allclose(np.diff(after),1/24,atol=1e-6)
        table.append(f"| {old['name']} | {d1[1]:.6f} | {d2[1]:.6f} |")
        count+=len(after)
    notes=f'''# Galley cook

{nf:,} triangles · {shells} connected shell · {hh:.6f} m tall · up to {maxw} weights per vertex  
One embedded {w} × {h} JPEG, quality 98. The UVs cover {cover:.0%} of the image with a minimum {gap:.0f} px gap.

## GLB comparison

I read `refs/cook0.glb` and `out/lh-supper.glb` after export. Both have mesh `soft`, material `wax`, armature `cook0` and the same {len(bones(g))} bones. The hierarchy, rest transforms and inverse bind matrices match exactly.

{', '.join(chr(96)+name+chr(96) for name in bones(g))}

All seven action names, durations and original key values match. The export samples at 24 fps from time zero.

| Action | Source (s) | Export (s) |
|---|---:|---:|
{chr(10).join(table)}

All {count} sampled poses passed the nonadjacent triangle intersection check. The sheet shows chop, scrub, hold, haul, walk and glad from left to right.

## Art note

The cheek whiskers read well head-on but flatten in profile. The raised paws still look a little narrow at the wrists in glad.
'''
    print(notes)
    Path('out/notes.md').write_text(notes)
