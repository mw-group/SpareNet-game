import numpy as np
from motion import *
def audit(skins,D):
    bindings=list(map(bind,skins))
    F,T=D['body'][:2];G,L=D['table'][:2]
    def gap(V,f,U,g):
        a=BVHTree.FromPolygons(V.tolist(),f.tolist(),all_triangles=True)
        b=BVHTree.FromPolygons(U.tolist(),g.tolist(),all_triangles=True)
        return round(min([a.find_nearest(p)[-1] for p in U[np.unique(g)]]+[b.find_nearest(p)[-1] for p in V[np.unique(f)]]),2) if not a.overlap(b) else -1.
    for n,ts in [('stay',[0,14,15,16,17,18,21,32,39,45,51,57,60,65,72,79,84,87,92,98,101,123]),('give',[0,16,21,23,38,53,55]),('flinch',[12,16,22])]:
        for t in ts:
            M=matrices(frame(n,t))
            V,U=[skin(b,M) for b in bindings]
            cloth=F[T=='corner']
            ap=F[T=='apron']
            b=G[(L=='bowl')&(np.abs(U[G].mean(1)[:,0])<98)]
            p=G[L=='wood']
            q=[]
            for k in ('R','L'):
                H=F[np.array([a.endswith(k) and a.startswith(('palm','thumb','digit')) for a in T])]
                q.append([gap(V,H,V,ap),gap(V,H,V,cloth),gap(V,H,U,b),gap(V,H,U,p)])
            print(n,t,q,'cloth-bowl',gap(V,cloth,U,b),'cloth-apron',gap(V,cloth,V,ap))

