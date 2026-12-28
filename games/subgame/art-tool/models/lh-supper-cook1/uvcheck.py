import numpy as np
def measure(uv):
    # Identify charts by matching each internal edge. Measure the distance
    # from every boundary endpoint to every other chart's boundary segments.
    edges={}
    parent=list(range(len(uv)))
    def root(i):
        while parent[i]!=i:i=parent[i]
        return i
    twice=0
    for j,t in enumerate(uv):
        x,y=t[1]-t[0];u,v=t[2]-t[0]
        assert x*v-y*u>0
        twice+=x*v-y*u
        for a,b in zip(t,np.roll(t,1,axis=0)):
            pair=tuple(sorted((tuple(a),tuple(b))))
            if pair in edges:
                parent[root(j)]=root(edges.pop(pair))
            else:edges[pair]=j
    labels=np.array([root(i) for i in edges.values()])
    ab=np.array(list(edges));a=ab[:,0];d=ab[:,1]-a
    min_d=1e9
    def dot(x,y):return (x*y).sum(-1)
    for i in range(0,len(labels),200):
        q=a[i:i+200,None]-a
        v=dot(q,d)/dot(d,d)
        p=q-d*v.clip(0,1)[...,None]
        dist=dot(p,p)
        dist[labels[i:i+200,None]==labels]=1e12
        min_d=min(min_d,np.sqrt(dist.min()))
    print('Charts, closest UV boundaries, coverage',len(set(labels)),min_d,twice/(2*1024**2))
    return len(set(labels)),min_d,twice/(2*1024**2)
if __name__=='__main__':measure(np.load('tmp/mesh.npz')['uv'])
