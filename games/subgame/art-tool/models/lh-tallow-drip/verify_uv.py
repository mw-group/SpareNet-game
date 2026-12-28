from paint import *
def uvcheck():
    # Convex separating axis check, ignoring shared edges
    lo=atlas.min(1);hi=atlas.max(1)
    axes=atlas-np.roll(atlas,1,axis=1)
    axes=axes[:,:,::-1]*[-1,1]
    area=np.einsum('ij,ij->i',atlas[:,2]-atlas[:,0],axes[:,1])
    print('min area',abs(area).min()/2,'coverage',abs(area).sum()/(2*1024**2))
    pairs=[]
    for i in range(len(atlas)):
        j=np.flatnonzero(((lo[:i]<hi[i]-1e-7)&(hi[:i]>lo[i]+1e-7)).all(1))
        if not len(j):continue
        ax=np.concatenate([np.broadcast_to(axes[i],(len(j),3,2)),axes[j]],1)
        p=np.einsum('jkl,bl->jkb',ax,atlas[i])
        q=np.einsum('jkl,jbl->jkb',ax,atlas[j])
        sel=(np.minimum(q.max(2),p.max(2))-np.maximum(q.min(2),p.min(2))>1e-6).all(1)
        pairs+=[(i,k,CH[i],CH[k]) for k in j[sel]]
    space=min((np.hypot(max(0,a[0]-b[2],b[0]-a[2]),max(0,a[1]-b[3],b[1]-a[3])),k,h) for k,a in rect.items() for h,b in rect.items() if k!=h)
    print('UV overlaps',len(pairs),pairs[:5],'closest chart bounds',space)
    assert not pairs and space[0]>=8
if __name__=='__main__':uvcheck()
