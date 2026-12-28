import numpy as np
from collections import Counter,defaultdict
from gl import *
from mathutils.bvhtree import BVHTree
def trs(n):
    x,y,z,w=n.get('rotation',[0,0,0,1])
    m=np.eye(4)
    m[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],
        [2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],
        [2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])*np.array(n.get('scale',[1,1,1]))
    m[:3,3]=n.get('translation',[0,0,0])
    return m
def deformations(g,b,an,samples):
    sk=g['skins'][0]
    ibm=accessor(g,b,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    for t in samples:
        nodes=[nd.copy() for nd in g['nodes']]
        for channel in an['channels']:
            sa=an['samplers'][channel['sampler']]
            times=accessor(g,b,sa['input']).ravel()
            data=accessor(g,b,sa['output'])
            j=np.searchsorted(times,t+1e-7)-1
            if j<0 or j==len(times)-1:
                val=data[max(j,0)]
            else:
                w=(t-times[j])/(times[j+1]-times[j])
                val=data[j]*(1-w)+data[j+1]*w
            nd=channel['target']
            if nd['path']=='rotation':val=val/np.linalg.norm(val)
            nodes[nd['node']][nd['path']]=val
        m={}
        for j in sk['joints']:
            m[j]=m.get(j,np.eye(4))@trs(nodes[j])
            for c in nodes[j].get('children',[]):m[c]=m[j]
        yield np.array([m[j] for j in sk['joints']])@ibm
def test():
    g,b=read(target)
    p=g['meshes'][0]['primitives'][0]
    a={k:accessor(g,b,n) for k,n in p['attributes'].items()}
    pos=a['POSITION']
    f=accessor(g,b,p['indices']).reshape(-1,3)
    unique,keep,inv=np.unique(pos,axis=0,return_index=True,return_inverse=True)
    q=inv[f];s=[set(r) for r in q];inds=q.tolist()
    uv=a['TEXCOORD_0'][f]*1024
    labels=np.load('tmp/types.npy').tolist()
    w=a['WEIGHTS_0'][keep];j=a['JOINTS_0'][keep]
    names=g['skins'][0]['joints']
    weights=np.array([((j==i)*w).sum(1) for i in range(len(names))])
    homo=np.column_stack((unique,np.ones(len(unique))))
    def area(xyz):
        tri=xyz[q]
        return np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)
    orig=area(unique)
    print('uv area',area_uv(uv)/1024**2)
    print('small edges',np.min(np.linalg.norm(unique[q]-unique[np.roll(q,1,1)],axis=2)))
    for an in g['animations']:
        times=sorted(set(float(t) for sa in an['samplers'] for t in accessor(g,b,sa['input']).ravel()))
        samples=np.linspace(min(times),max(times),round((max(times)-min(times))*24)+1)
        worst=1;counts=Counter();entries=defaultdict(list);deform=[];info={}
        for time,trans in zip(samples,deformations(g,b,an,samples)):
            P=(weights[:,:,None]*(homo@trans[:,:3,:].transpose(0,2,1))).sum(0)
            tree=BVHTree.FromPolygons(P.tolist(),inds,all_triangles=True)
            contacts=Counter(tuple(sorted([labels[i],labels[k]])) for i,k in tree.overlap(tree) if i<k and s[i].isdisjoint(s[k]))
            for key in contacts:
                counts[key]=max(counts[key],contacts[key])
                entries[key].append(round(time*24))
            ratio=area(P)/orig
            if ratio.min()<worst:worst=ratio.min();worstname=labels[ratio.argmin()]
            deform.append(P)
        print('MOTION',an['name'],'min',round(worst,3),worstname,'cross',counts)
        for a,r in entries.items():print('X',a,r)
        np.savez('tmp/an_'+an['name'],pos=deform,orig=unique,labels=labels,q=q)
def area_uv(uv):
    a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]
    return abs(a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum()/2
