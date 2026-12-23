import numpy as np
def thin(vs,faces):
    tri=vs[faces]
    def dot(a,b):return np.sum(a*b,axis=-1)
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    n=n/np.linalg.norm(n,axis=-1)[:,None]
    mn=tri.min(1)-.01999;mx=tri.max(1)+.01999
    counts=0
    for j,face in enumerate(tri):
        idx=np.where(((mx>face.min(0)) & (mn<face.max(0))).all(1)&(np.arange(len(faces))>j)&((n@n[j])>.75))[0]
        for k in idx:
            if any(i in faces[k] for i in faces[j]):continue
            tri1=tri[k]
            for a,b,nn in [(face,tri1,n[k]),(tri1,face,n[j])]:
                start=b;d=np.roll(b,-1,axis=0)-b
                ap=a[:,None,:]-start
                t=np.clip(dot(ap,d)/dot(d,d),0,1)
                m=np.min(np.linalg.norm(ap-d*t[...,None],axis=-1))
                inside=(np.cross(d,ap)@nn>=0).all(axis=1)
                if np.any(inside):m=min(m,np.min(np.abs((a[inside]-b[0])@nn)))
                if m<.01999:
                    if counts<80:print(j,k,round(m,5),a.round(3).tolist(),b.round(3).tolist())
                    counts+=1;break
    return counts
