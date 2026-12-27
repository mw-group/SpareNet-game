import numpy as np
from collections import Counter
def hits(m,positions=None,verbose=0):
    p=m.p if positions is None else positions
    tris=p[m.f];lo=tris.min(1);hi=tris.max(1)
    j,k=np.triu_indices(len(tris),1)
    for i in (1,2,0):
        keep=(lo[j,i]<=hi[k,i])&(lo[k,i]<=hi[j,i]);j=j[keep];k=k[keep]
    keep=(m.f[j,:,None]!=m.f[k,None,:]).all((1,2))
    j=j[keep];k=k[keep]
    a,b=tris[j],tris[k]
    ed=a[:,[1,2,0]]-a;ee=b[:,[1,2,0]]-b
    axes=np.concatenate([np.cross(ed[:,0],ed[:,1])[:,None],np.cross(ee[:,0],ee[:,1])[:,None],np.cross(ed[:,:,None],ee[:,None]).reshape(len(a),9,3)],axis=1)
    A=a@axes.transpose(0,2,1);B=b@axes.transpose(0,2,1)
    keep=((A.min(1)<=B.max(1)+1e-14)&(A.max(1)>=B.min(1)-1e-14)).all(1)
    j=j[keep];k=k[keep]
    print(len(j),'hits',Counter((str(m.names[i]),str(m.names[l])) for i,l in zip(j,k)))
    if verbose:
        for i,l in zip(j[:verbose],k[:verbose]):
            print(m.names[i],m.f[i],np.round(tris[i].mean(0)*1000).astype(int),m.names[l],m.f[l],np.round(tris[l].mean(0)*1000).astype(int))
    return j,k
if __name__=='__main__':
    import form,sys
    if 'ball' in sys.argv:m=form.make()
    else:m=form.Cut(); form.smock(m);m.finish()
    print(m.p.min(0),m.p.max(0))
    hits(m,verbose=35)
