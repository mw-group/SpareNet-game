# Proximity audit on the exported geometry at rest. Ignore the shared
# one-ring of an edge while looking for parallel sheets 3 mm apart.
import numpy as np
def audit(points,faces,adj):
    points=1000*points
    tri=points[faces].astype(float)
    normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    lo=tri.min(1);hi=tri.max(1)
    mins=tri.mean(1)
    from collections import defaultdict
    findings=[]
    for start in range(0,len(faces),72):
        a=np.arange(start,min(start+72,len(faces)))
        ok=np.ones((len(a),len(faces)),bool)
        for dim in [1,0,2]:
            ok&=lo[a,dim,None]<hi[:,dim]+3
            ok&=hi[a,dim,None]>lo[:,dim]-3
        i,j=np.where(ok);i=i+start
        valid=(i<j)&(np.sum(normal[i]*normal[j],1)>.83)
        i=i[valid];j=j[valid]
        if not len(i):continue
        valid=~(faces[i,:,None]==faces[j,None,:]).any(axis=(1,2));i=i[valid];j=j[valid]
        if not len(i):continue
        def dot(a,b):return np.sum(a*b,axis=-1)
        def point_on_face(A,B):
            v=B[:,1]-B[:,0];w=B[:,2]-B[:,0]
            m=A-B[:,0]
            v2=dot(v,v);w2=dot(w,w);q=dot(v,w);d=v2*w2-q*q
            s=(dot(m,v)*w2-dot(m,w)*q)/d
            t=(dot(m,w)*v2-dot(m,v)*q)/d
            u=m-v*s[:,None]-w*t[:,None]
            return np.where((s>=0)&(t>=0)&(s+t<=1),dot(u,u),1e6)
        ds=[]
        for m in range(3):
            ds.extend([point_on_face(tri[i,m],tri[j]),point_on_face(tri[j,m],tri[i])])
        small=np.min(ds,axis=0)<9
        for a,b,d in zip(i[small],j[small],np.min(ds,axis=0)[small]):
            if any(set(faces[b])&adj[v] for v in faces[a]):continue
            findings.append((round(np.sqrt(d).item(),2),mins[a].round().tolist(),mins[b].round().tolist()))
    print('nearby parallel faces',len(findings),sorted(findings)[:24])
if __name__=='__main__':
    exec(open("verify.py").read().replace("return len(tris),len(sizes)","audit(points,faces,adj)"))
