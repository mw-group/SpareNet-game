import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-10)
def bake(mesh,faces,col):
    import form as f
    p=np.array(f.V)
    T=np.asarray(faces)
    a,b,c=p[T].transpose(1,0,2)
    normals=unit(np.cross(b-a,c-a))
    N=np.zeros_like(p)
    for k in range(3):
        q=p[T[:,k]]
        r=unit(p[T[:,k-1]]-q);s=unit(p[T[:,(k+1)%3]]-q)
        angle=np.arccos(np.clip((r*s).sum(1),-1,1))
        np.add.at(N,T[:,k],normals*angle[:,None])
    N=unit(N)
    bvh=BVHTree.FromPolygons(p.tolist(),faces,all_triangles=True)
    # ambient occlusion with a cosine-weighted spiral
    k=np.arange(46)+.5
    cos=np.sqrt(k/len(k))
    cutoff=152
    occ=[]
    for i,(n,center) in enumerate(zip(N,p)):
        t=k*2.39996+i*1.88
        first=unit(np.cross(n,[0.,0.,1] if abs(n[2])<.8 else [1,0,0]))
        second=np.cross(n,first)
        dirs=n*cos[:,None]+np.sqrt(1-cos*cos)[:,None]*(first*np.cos(t[:,None])+second*np.sin(t[:,None]))
        orig=Vector(center+1.45*n)
        hit=0
        for direction in dirs:
            _,_,idx,d=bvh.ray_cast(orig,Vector(direction),cutoff)
            if idx is not None:hit+=(1-d/cutoff)**2
        occ.append(hit/len(dirs))
    x,y,z=p.T
    nx,ny,nz=N.T
    oc=np.array(occ)
    soft=np.clip(nz*.144+nx*-.033-.015, -.144,.13)
    intensity=np.where(z>1503,.52,1)
    soft*=intensity
    # two candlelit edges, cooler low values
    side=np.clip(abs(nx)**3*(.083+.04*nz),0,1)*intensity
    front=np.clip(ny*-.7+nz*.65-nx*.4,0,1)
    gold=side[:,None]*[1.02,.48,.18]+front[:,None]**3*[.047,.026,.013]
    shade=(.997+soft[:,None]+gold)*(1-oc[:,None]*[.55,.72,.60])
    # localized amber pool from glass to fingers, cuff and near coat edge
    delta=np.array([560,-50,623])-p
    fdist=np.linalg.norm(delta,axis=-1)
    flame=(.29+.71*np.maximum(0,(unit(delta)*N).sum(1)))*np.clip((594-fdist)/390,0,1)**2
    shade+=flame[:,None]*[.39,.215,.01]
    lift=flame[:,None]*[23,10,1]+np.maximum(0,-nz)[:,None]*[2,2,4]
    field=np.zeros((1024,1024,6),np.float32)
    cover=np.zeros((1024,1024),bool)
    for j,uv in enumerate(f.UV):
        poly=np.array(uv)
        mn=poly.min(0).astype(int);mx=poly.max(0).astype(int)
        yy,xx=np.mgrid[mn[1]:mx[1]+1,mn[0]:mx[0]+1]
        m=np.stack([xx+.5,yy+.5],-1)
        w=(m-poly[2])@np.linalg.inv(poly[:2]-poly[2])
        w=np.dstack([w,1-w.sum(2)])
        mask=w.min(2)>-1e-6
        inds=yy[mask],xx[mask]
        cover[inds]=True
        if f.grp[j]=='glass':field[inds]=[1,1,1,0,0,0]
        else:
            tri=list(f.F[j])
            field[inds]=w[mask]@np.hstack([shade[tri],lift[tri]])
    print('texture utilization %.3f'%cover.mean())
    for i in range(6):
        expanded=cover.copy()
        for shift in [(1,0),(-1,0),(0,1),(0,-1)]:
            mask=(~expanded)&np.roll(cover,shift,(0,1))
            field[mask]=np.roll(field,shift,(0,1))[mask]
            expanded|=mask
        cover=expanded
    field[~cover]=[1,1,1,0,0,0]
    return np.clip(col*field[:,:,:3]+field[:,:,3:],0,255)
