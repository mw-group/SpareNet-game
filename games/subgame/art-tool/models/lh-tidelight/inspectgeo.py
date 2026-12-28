import numpy as np,sculpt as sc,mathutils
from collections import Counter
def audit(groups):
    P=np.array(sc.P)
    F=np.array([l for key,t,l,uv in groups])
    a,b,c=P[F].transpose(1,0,2)
    N=np.cross(b-a,c-a)
    print('signed volumes',{key:round(np.sum((N*a)[[k==key for k,t,l,uv in groups]])/6) for key in sc.F})
    S=np.linalg.norm(N,axis=1)
    N/=S[:,None]
    print('small area',min(S)*.5,'max',max(S)*.5,'avg',S.mean()*.5)
    lens=np.min(np.linalg.norm(P[F]-P[np.roll(F,1,axis=1)],axis=-1),axis=1)
    print('tiny edges',Counter(groups[i][1] for i in np.where(lens<8)[0]),np.min(lens))
    tree=mathutils.bvhtree.BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True,epsilon=4)
    hits=[]
    for i,j in tree.overlap(tree):
        if i>=j or N[i]@N[j]<.5 or set(F[i])&set(F[j]):continue
        d=min(np.linalg.norm(np.array(mathutils.geometry.closest_point_on_tri(P[k],*P[F[y]]))-P[k]) for x,y in [(i,j),(j,i)] for k in F[x])
        if d<4:hits.append((i,j,d))
    print('close',len(hits),Counter((groups[i][1],groups[j][1]) for i,j,d in hits))
    for i,j,d in hits[:10]:print(groups[i][1],groups[j][1],d,F[i],F[j],np.round(a[i]))
    for i in np.where(lens<8)[0][::2]:print(groups[i][1],F[i],P[F[i]].astype(int).tolist())
