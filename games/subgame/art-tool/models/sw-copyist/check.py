from surface import *
from collections import Counter
def crosses(m,p=None,verbose=False):
    if p is None:p=m.verts
    tri=p[m.faces]; hi=tri.max(1);lo=tri.min(1)
    a,b=np.nonzero(np.triu((hi[:,0,None]>=lo[:,0]) & (lo[:,0,None]<=hi[:,0]) & (hi[:,1,None]>=lo[:,1]) & (lo[:,1,None]<=hi[:,1]) & (hi[:,2,None]>=lo[:,2]) & (lo[:,2,None]<=hi[:,2]),1))
    f=~(m.faces[a,:,None]==m.faces[b,None,:]).any((1,2))
    a,b=a[f],b[f]
    def edges(a,b):
        dot=lambda a,b:(a*b).sum(-1)
        o=tri[a];d=o[:,[1,2,0]]-o
        u,r,t=tri[b].transpose(1,0,2)[:,:,None,:]
        e=r-u;g=t-u
        h=np.cross(d,g);z=dot(e,h)
        ok=abs(z)>1e-13
        s=o-u;q=np.cross(s,e)
        z=np.where(ok,z,1.)
        i=dot(s,h)/z;j=dot(d,q)/z;k=dot(g,q)/z
        return (ok&(i>=0)&(j>=0)&(i+j<=1)&(k>=0)&(k<=1)).any(-1)
    ok=edges(a,b)|edges(b,a)
    a,b=a[ok],b[ok]
    pairs=Counter((m.reg[i],m.reg[j]) for i,j in zip(a,b))
    if verbose:
        for A,B in pairs:
            q=[(int(i),int(j),list(map(int,tri[i].mean(0)*1000))) for i,j in zip(a,b) if (m.reg[i],m.reg[j])==(A,B)]
            print(A,B,len(q),q[:4])
    return pairs
if __name__=='__main__':
    m,s=build();crosses(m,verbose=True)
    for j in [0,2,5,8,9,10,12]:
        i=np.where(np.array(m.reg)=='sleeveR')[0][0]
        print(j,np.round(m.verts[m.faces[i+2*j:i+2*j+2]]*1000).astype(int))
