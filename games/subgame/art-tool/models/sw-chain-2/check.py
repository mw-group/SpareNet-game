from proof import *
names=['sw-'+k for k in ['ropechair','brokensteps-low','brokensteps-high','grips','scrapings']]
def audit(k,verbose=False):
    scene=load(k)
    raw=np.array([p for p,tc in scene]);uv=np.array([tc for p,tc in scene])
    d=raw[:,1:]-raw[:,:1]
    unit=d[:,0]/np.linalg.norm(d[:,0],axis=1,keepdims=True)
    n=np.cross(d[:,0],d[:,1])
    area=np.linalg.norm(n,axis=1)*.5
    uy=np.cross(n/2/area[:,None],unit)
    a=d@np.stack([unit,uy],axis=2)
    stretch=np.linalg.svd(np.linalg.solve(a,uv[:,1:]-uv[:,:1]),compute_uv=False)
    ratio=stretch[:,0]/stretch[:,1]
    if verbose:
        print(k,'stretch',round(ratio.max(),3),'over',sum(ratio>1.501),'density range',stretch.min(),stretch.max(),'surface',area.sum(),'min area',area.min())
    edges=Counter()
    verts,ids=np.unique(raw.reshape(-1,3),axis=0,return_inverse=True)
    for f in ids.flatten().reshape(-1,3):
        for i,j in zip(f,np.roll(f,-1)):edges[tuple(sorted((i,j)))]+=1
    assert max(edges.values())==2
    return set(tuple(tuple(verts[i]) for i in e) for e,c in edges.items() if c==1)
def metrics(k):
    scenes=[load(n) for n in [k,k+'-far']]
    az=[(0,0),(90,0),(0,90),(35,20),(-122,35),(60,-18)]
    pts=np.array([p for s in scenes for p,t in s])
    mid=pts.min(axis=(0,1))*.5+pts.max(axis=(0,1))*.5
    r=np.linalg.norm(pts-mid,axis=-1).max()*1.05
    def framing(p):
        return [(np.array([mid+np.array([x,y,z])*r for x,y,z in [(-1,-1,0),(-1,-1,0),(1,1,0)]]),[0,0,0])]
    ious=[];br=[]
    for a,b in az:
        corners=np.array([[-r,-r,0],[-r,-r,0],[r,r,0]])@view(a,b)+mid
        masks=[];mean=[]
        for scene in scenes:
            mask,px=render(scene+[(corners,(0,0,0))],350,350,a,b,ss=1,pad=1,mask=True)
            masks.append(mask);mean.append(px[mask].mean())
        ious.append((masks[0]&masks[1]).sum()/(masks[0]|masks[1]).sum())
        br.append(mean)
    return np.round(100*np.array(ious),1),np.round(np.mean(br,axis=0),1)
if __name__=='__main__':
    for k in names:
        assert audit(k,True)==audit(k+'-far',True)
        print('IoU',*metrics(k))
