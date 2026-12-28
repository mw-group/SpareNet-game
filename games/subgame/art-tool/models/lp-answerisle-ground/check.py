"""Audit the triangle soup after welding glTF texture seams."""
from flora import *
from collections import Counter

def probe(s,verbose=True):
    tri=np.unique(s.v.round(6),axis=0,return_inverse=True)[1].reshape(-1)[s.tri]
    edges=[(a,b) for f in tri for a,b in zip(f,np.roll(f,-1))]
    bad=len(edges)-len(set(edges))
    border=set(edges)-{(b,a) for a,b in edges}
    touch=[(int(i),n) for i,n in Counter(a for a,b in border).items() if n>1]
    v=s.v[s.tri]
    w=v[:,[1,2,0]]-v
    nor=np.cross(w[:,0],w[:,1])
    ar=np.linalg.norm(nor,axis=1)
    nor=nor/ar[:,None]
    dot=lambda a,b:np.sum(a*b,axis=-1)
    lo=v.min(1);hi=v.max(1)
    i,j=np.where(np.all((hi[:,None,:]+.005>=lo[None,:,:])&(lo[:,None,:]-.005<=hi[None,:,:]),axis=2))
    sel=~(tri[i,:,None]==tri[j,None,:]).any((1,2))
    i=i[sel];j=j[sel]
    e=v[i]
    a,b,c=v[j,0],v[j,1],v[j,2]
    n=nor[j]
    dis=dot(e-a[:,None,:],n[:,None,:])
    dn=dis-dis[:,[1,2,0]]
    frac=dis/np.where(abs(dn)<1.e-10,1,dn)
    def inside(pts):
        return np.all(dot(np.cross(w[j,None],pts[:,:,None]-v[j,None]),n[:,None,None])>-1.e-10,axis=2)
    hit=((frac>=0)&(frac<=1)&(abs(dn)>=1.e-10)&inside(e+frac[:,:,None]*w[i])).any(1)
    pairs=lambda mask:sorted({tuple(sorted([int(y),int(x)])) for x,y in zip(i[mask],j[mask])})
    gaps=np.where(inside(e),abs(dis),1).min(1)
    # shortest distances for all edge pairs
    d=e[:,:,None]-v[j,None,:]
    p=w[i,:,None];q=w[j,None,:]
    A=dot(p,p);B=dot(p,q);C=dot(q,q);D=dot(p,d);E=dot(q,d)
    t=np.clip((A*E-B*D)/np.maximum(A*C-B*B,1.e-16),0,1)
    k=np.clip((t*B-D)/A,0,1)
    t=np.clip((k*B+E)/C,0,1)
    gd=np.minimum(gaps,np.linalg.norm(d+k[:,:,:,None]*p-t[:,:,:,None]*q,axis=-1).min((1,2)))
    small=(gd<.005)&(dot(nor[i],nor[j])>0.)
    if verbose:
        print('T',len(v),'duplicate',bad,'branch',touch,'hit',pairs(hit)[:35],'gap',pairs(small)[:35],'minedge',round(np.linalg.norm(w,axis=-1).min(),5))
    return [len(pairs(hit)),len(pairs(small)),bad,len(touch)]

if __name__=='__main__':
    for name in ['posy0','posy1','posy2','posy3','tuft0','tuft2','edge0','bed0','reed']:
        print(name,end=' ')
        probe(design(name))
