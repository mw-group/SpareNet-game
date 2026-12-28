"""Independent readback of seams and mesh attributes, including UV split vertices."""
from rig import read,acc, names
import numpy as np
from collections import defaultdict, Counter
def inspect_asset():
    g,b=read('out/sp-cow.glb')
    assert len(g['meshes'])==2 and len(g['materials'])==2 and len(g['images'])==1
    assert all(m['pbrMetallicRoughness']['baseColorTexture']['index']==0 for m in g['materials'])
    assert g['images'][0]['mimeType']=='image/jpeg'
    assert g['materials'][1]['name']=='team'
    assert not g.get('cameras')
    vt={};edges=Counter();adj=defaultdict(set);groups=set()
    for i in [0,7]:
        uv=acc(i+2,g,b)*1024
        pos=acc(i,g,b);j=acc(i+3,g,b);w=acc(i+4,g,b)
        for v,js,ws in zip(pos,j,w):
            key=tuple(v)
            val=(tuple(js),tuple(ws))
            if key in vt:assert val==vt[key], 'skin split'
            vt[key]=val
            groups.update(names[k] for k,q in zip(js,ws) if q>0)
        for tri in acc(i+5,g,b).reshape(-1,3):
            f=[tuple(uv[v]) for v in tri]
            for v in f:adj[v].update(f)
            p=[tuple(pos[v]) for v in tri]
            for u,v in zip(p,p[1:]+p[:1]):edges[(u,v)]+=1
    assert all(c==1 and edges[(v,u)]==1 for (u,v),c in edges.items())
    islands=[]
    while adj:
        queue=[next(iter(adj))];s=set()
        for p in queue:
            if p in adj:s.add(p);queue+=list(adj.pop(p))
        islands.append(np.array(list(s)))
    margin=min(float(np.max(np.maximum(f.min(0)-h.max(0),h.min(0)-f.max(0)))) for i,f in enumerate(islands) for h in islands[:i])
    assert margin>=8
    assert all(n in groups for n in ['jaw','brow.L','brow.R','lid.L','lid.R','mouth.L','mouth.R','tongue'])
    print(len(islands),'islands, minimum bounding box gap',margin,'pix. Continuous welded skin, no open edges.',len(vt),'welded points.')
if __name__=='__main__':inspect_asset()
