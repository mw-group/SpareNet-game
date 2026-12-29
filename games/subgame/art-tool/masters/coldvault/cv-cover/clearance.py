from verify import streams,Path,np
def check(p):
    img,v,normal,uv,f=streams(p)
    tri=v[f].astype(float)
    a,b,c=tri.transpose(1,0,2)
    n=np.cross(b-a,c-a)
    n/=np.linalg.norm(n,axis=1)[:,None]
    vec=(np.roll(tri,-1,axis=1)-tri)
    low=tri.min(1);high=tri.max(1)
    overlap=[]
    for start in range(0,len(f),128):
        idx=slice(start,start+128)
        mask=(np.einsum('ij,kj->ik',n[idx],n)>.99999)
        for dim in range(3):
            mask&=(low[idx,dim,None]-.005<high[:,dim])
            mask&=(high[idx,dim,None]+.005>low[:,dim])
        i,j=mask.nonzero();i+=start
        i,j=i[i<j],j[i<j]
        if not len(i):continue
        dist=abs(((a[i]-a[j])*n[i]).sum(-1))
        keep=dist<.00499
        for r,s in [(i,j),(j,i)]:
            ax=np.cross(n[r,None],vec[r])
            ax/=np.linalg.norm(ax,axis=2)[:,:,None]
            d=np.einsum('ijk,ilk->ijl',ax,tri[s])-(ax*tri[r]).sum(-1)[...,None]
            keep&=(d.max(-1)>.00001).all(-1)
        overlap.extend(zip(i[keep],j[keep],dist[keep]))
    print(p.stem,len(overlap),'near parallel overlaps',[(round(d,5),np.round(tri[i].mean(0),3),np.round(tri[j].mean(0),3)) for i,j,d in overlap[:3]])
if __name__=='__main__':
    for p in sorted(Path('out').glob('*.glb')):check(p)
