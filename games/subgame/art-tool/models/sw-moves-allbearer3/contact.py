"""Closest distance between two disjoint triangle soups for flagged subframes."""
from playback import *
def separation(A,B):
    keep=((A.max(1)[:,None,:]+.012>B.min(1))&(A.min(1)[:,None,:]-.012<B.max(1))).all(-1)
    i,j=np.where(keep);A=A[i];B=B[j]
    def dot(x,y):return (x*y).sum(-1)
    def distance(p,d):return np.linalg.norm(p-d,axis=-1)
    def proj(p,x,y):
        s=y-x
        return distance(p,x+s*np.clip(dot(s,p-x)/dot(s,s),0,1)[:,None])
    def vertex(p,a):
        o=a[:,0];u=a[:,1]-o;v=a[:,2]-o;w=p-o
        n=np.cross(u,v);nn=dot(n,n)
        s=dot(np.cross(w,v),n)/nn;t=dot(np.cross(u,w),n)/nn
        return np.where((s>=0)&(t>=0)&(s+t<=1),abs(dot(n,w))/np.sqrt(nn),np.inf)
    def edge(a,b,c,d):
        u=b-a;v=d-c;w=c-a;n=np.cross(u,v);nn=np.maximum(dot(n,n),1.e-20)
        s=dot(np.cross(w,v),n)/nn;t=dot(np.cross(w,u),n)/nn
        return np.where((s>=0)&(t>=0)&(s<=1)&(t<=1),abs(dot(n,w))/np.sqrt(nn),np.inf)
    values=[]
    for i in range(3):
        values.extend([vertex(A[:,i],B),vertex(B[:,i],A)])
        for j in range(3):
            x,y,z,w=A[:,i],A[:,i-1],B[:,j],B[:,j-1]
            values.extend([proj(x,z,w),proj(z,x,y),edge(x,y,z,w)])
    return np.min(values)

def gap(a,n,f):
    args=a.solve(*a.sample(n,f))
    v,h=(a.skin(k,*args)[0] for k in ('body','hill'))
    ft=a.m['hill'][2]
    ft=ft[(a.m['hill'][0][ft,2]<.62).all(1)]
    return separation(v[a.m['body'][2]],h[ft])
if __name__=='__main__':
    print('spare frame 43.25 in mm',*[gap(a,'spare',43.25)*1000 for a in (src,Asset(dest))])
