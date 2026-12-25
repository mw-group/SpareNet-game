"""Check UV gutters, edge incidence and geometric components after export,
so splits at material, UV and normal borders do not count as extra parts."""
import numpy as np
from collections import Counter
def components(triangles):
    lookup={}
    links=[set() for _ in triangles]
    for i,f in enumerate(triangles):
        for k,p in enumerate(f):
            edge=tuple(sorted([tuple(p),tuple(f[k-1])]))
            if edge in lookup:
                j=lookup[edge]
                links[i].add(j);links[j].add(i)
            lookup[edge]=i
    seen=set()
    for i in range(len(links)):
        if i in seen:continue
        group=[i];seen.add(i)
        for j in group:
            for k in links[j]:
                if k not in seen:
                    group.append(k);seen.add(k)
        yield group
def edges(tri):
    return Counter(tuple(sorted([tuple(v),tuple(t[i-1])])) for t in tri for i,v in enumerate(t))
def audit(g,b):
    from preserve import stream
    UV=[]
    for mesh in g['meshes']:
        ps=[]
        for p in mesh['primitives']:
            ind=stream(g,b,p['indices']).reshape(-1,3)
            ps.append(stream(g,b,p['attributes']['POSITION'])[ind])
            UV.append(stream(g,b,p['attributes']['TEXCOORD_0'])[ind]*1024)
        pos=np.concatenate(ps)
        comps=list(components(pos))
        edge=edges(pos)
        print(mesh['name'],'components',list(map(len,comps)),'edge manifold',Counter(edge.values()))
        e=np.array(list(edge));print('min edge mm',1000*np.linalg.norm(e[:,1]-e[:,0],axis=1).min())
        assert len(comps)==1
        assert max(edge.values())<=2
        if mesh['name']=='boar':assert min(edge.values())==2
    UV=np.concatenate(UV)
    charts=list(components(UV))
    borders=[];chart=[]
    for idx,ii in enumerate(charts):
        lines=[k for k,v in edges(UV[ii]).items() if v==1]
        borders.extend(lines);chart.extend([idx]*len(lines))
    b=np.array(borders,dtype=float)
    chart=np.array(chart)
    a=b[:,0];d=b[:,1]-a;l=(d*d).sum(1)
    gap=500.
    for i in range(0,len(a),70):
        x=a[i:i+70,None]-a[None]
        t=np.clip((x*d[None]).sum(2)/l,0,1)
        dist=np.linalg.norm(x-d[None]*t[:,:,None],axis=2)
        gap=min(gap,dist[chart[i:i+70,None]!=chart[None]].min())
    print('UV charts',len(charts),'min gap px',gap,'outer margin',min(1024-UV.max(),UV.min()),'area',abs(np.linalg.det(UV[:,1:]-UV[:,:1])).sum()/2097152)
    return gap
if __name__=='__main__':
    import sys
    sys.path.insert(0,'refs')
    from inspectglb import read
    audit(*read('out/m4-boar.glb'))
