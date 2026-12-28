import numpy as np
def investigate(vert,F,T,P,collisions):
    buckets={}
    for i,j in collisions:
        for k in [i,j]:
            idx=T[k]
            p=P[k].mean(0)
            buckets.setdefault(idx,[]).append([*p,*vert[F[k]].mean(0)*1000])
    for key,data in buckets.items():
        a=np.array(data)
        print(key, len(a), np.round(a.min(0),2),np.round(a.max(0),2),np.round(a.mean(0),2))
