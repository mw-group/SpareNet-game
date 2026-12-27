"""Find rigid placements of quiet iron that continue the values and direction
of the brush at the edge of each rivet patch. The atlas is read-only."""
import numpy as np
from math import cos,sin,pi

def match(verts,faces,uv,patches,image):
    pixels=np.empty((1024,1024,4),np.float32)
    image.pixels.foreach_get(pixels.ravel())
    grey=pixels[::-1,:,:3].mean(axis=2)*255
    # Four samples across coarse strokes avoid scoring individual bristles.
    def sample(uv):
        x,y=uv[...,0].astype(int),uv[...,1].astype(int)
        return .25*(grey[y-2,x-2]+grey[y+1,x+1]+grey[y+1,x-2]+grey[y-2,x+1])
    pos=np.array(verts)
    tr=np.array(faces)
    uv=np.array(uv).reshape(-1,3,2)
    directed={(a,b):(i,k) for i,face in enumerate(faces) for k,(a,b) in enumerate(zip(face,face[1:]+face[:1]))}
    options={}
    for name,patch in patches.items():
        ids=np.array(patch)
        ids2=tr[ids]
        samples=[]
        for i in patch:
            for k in range(3):
                a,b=tr[i,[k,(k+1)%3]]
                j,l=directed[b,a]
                if j in patch or abs(pos[tr[j],1]).max()>.301 or np.ptp(pos[tr[j],1])>.02:continue
                n=round(np.linalg.norm(pos[a]-pos[b])*22)
                if not n: continue
                t=(np.arange(n)+.5)/n
                xyz=pos[a,None]*(1-t[:,None])+pos[b,None]*t[:,None]
                samples.append((xyz[:,::2],j,l,t))
        if not samples:continue
        space=pos[ids2][:,:,[0,2]].reshape(-1,2)
        tests=np.concatenate([item[0] for item in samples])
        maps=[]
        def add(spot,mat,extent):
            a=space@mat
            mn=a.min(0);mx=a.max(0)
            lim=np.array(extent)-mx
            low=np.array(spot)-mn
            if np.any(lim<low):return
            for u in np.linspace(low[0],lim[0],min(9,int((lim[0]-low[0])/6)+2)):
                for v in np.linspace(low[1],lim[1],min(9,int((lim[1]-low[1])/5)+2)):
                    maps.append([mat[0],mat[1],np.array([u,v])])
        for angle in (0,-9,8,17):
            for flip in (1,-1):
                r=angle*pi/180
                m=np.array([[cos(r),sin(r)],[-sin(r),cos(r)]])*flip
                if name[0]=='bridge':
                    for scale in (59,62,64):
                        add((62,285),m*scale,(451,336))
                        add((62,478),m*scale,(451,529))
                elif name[0]=='flank':
                    for scale in (77,83,88):
                        add((64,285),m[::-1]*scale,(451,335))
                        add((64,482),m[::-1]*scale,(451,529))
                else:
                    for scale in (63,68,74,79,84):
                        add((38,35),m*scale,(217,206))
                        add((301,26),m*scale,(484,204))
                        add((264,896),m*scale,(504,1016))
        if not maps:continue
        mats=np.stack(maps)
        def transform(a):return np.einsum('ij,njk->nik',np.column_stack([a,np.ones(len(a))]),mats)
        ss=sample(transform(tests))
        rng=np.random.default_rng(761)
        weights=rng.dirichlet((1,1,1),18)
        interior=sample(transform((weights@space.reshape(-1,3,2)).reshape(-1,2)))
        # Preserve the warmth of the plate without isolated high-value slivers.
        penalty=(interior.mean(1)-88)**2*.24 + np.maximum(0,interior.max(1)-137)**2*.07
        options[name]=ids,transform(space),samples,ss,penalty
    for repeat in range(3):
        for name,(ids,alts,samples,ss,penalty) in options.items():
            target=[]
            for xyz,j,l,t in samples:
                a,b=uv[j,[l,(l+1)%3]]
                target.extend(sample(a*t[:,None]+b*(1-t[:,None])))
            cost=np.mean((ss-np.array(target))**2,axis=1)+penalty
            uv[ids]=alts[cost.argmin()].reshape(-1,3,2)
    return uv.reshape(-1,2)

def lod(verts,faces,uv,image,reference):
    """Fit the distant faces to the projected strokes of the near mesh.
    All candidates are rigid rotations, flips and translations in existing panels."""
    pixels=np.empty((1024,1024,4),np.float32)
    image.pixels.foreach_get(pixels.ravel())
    grey=pixels[::-1,:,:3].mean(axis=2)*255
    def sample(t):
        x,y=t[...,0].astype(int),t[...,1].astype(int)
        return (grey[y-2,x-2]+grey[y+1,x+1]+grey[y-2,x+1]+grey[y+1,x-2]+grey[y,x]*2)/6
    near,coords,_=reference
    # Project the two faces separately. Depth here is glTF +Z.
    n=np.cross(near[:,1]-near[:,0],near[:,2]-near[:,0])
    uv=np.array(uv).reshape(-1,3,2)
    pos=np.array(verts)
    corners=pos[np.array(faces)]
    rng=np.random.default_rng(100)
    weights=rng.dirichlet((1,1,1),94)
    weights=np.vstack((weights,np.eye(3),rng.dirichlet((.35,.35,.35),42)))
    for side in (-1,1):
        choice=n[:,2]*(-side)>.000001
        nt=near[choice,:,:2]; nuv=coords[choice]
        M=np.concatenate([nt,np.ones((*nt.shape[:2],1))],axis=2)
        tforms=np.linalg.inv(M)
        def source(xz):
            b=np.einsum('ij,njk->nik',np.column_stack((xz,np.ones(len(xz)))),tforms)
            row=b.min(2).argmax(0)
            loc=np.einsum('ij,ijk->ik',b[row,np.arange(len(row))],nuv[row])
            return sample(np.clip(loc,4,1019))
        for i,v in enumerate(corners):
            if not np.all(side*v[:,1]>.29):continue
            p=v[:,::2]
            target=source(weights@p)
            # Existing near patches are particularly good registration
            # candidates around the four cast heads.
            proposals=[uv[i]]
            inherited=np.einsum('ij,njk->nik',np.column_stack([p,np.ones(3)]),tforms@nuv)
            inherited=inherited[(abs(n[choice,2])>.05)&(np.ptp(near[choice,:,2],axis=1)<.0001)]
            masks=np.zeros(len(inherited),bool)
            for x,y,w,h in [(36,36,217,207),(297,26,484,219),(58,269,453,338),(60,460,452,531),(264,895,503,1016)]:
                masks|=((inherited>=[x,y])&(inherited<=[w,h])).all((1,2))
            proposals.extend(inherited[masks])
            # Align the old hem with the aperture edge. In long narrow
            # triangles either of the other two edges can be the best axis.
            inside=np.argsort(-v[:,1]*side)
            m0,m1=sorted(inside[:2])
            code=[]
            for a,b in {(m0,m1),(0,1),(1,2),(0,2)}:
                axis=p[b]-p[a]
                axis=axis/np.linalg.norm(axis)
                mat=np.stack([axis,[-axis[1],axis[0]]],axis=1)
                local=(p-p[a])@mat
                if local[3-a-b,1]<0: local[:,1]*=-1
                mn=local.min(0)
                box=np.ptp(local,axis=0)
                for x0,y0,x1,y1 in [(297,25,486,224),(37,36,218,207),(64,266,450,338),(99,466,295,531),(265,896,503,1016)]:
                    scale=min(91,(x1-x0)/box[0],(y1-y0)/box[1])
                    if scale<59:continue
                    for sc in [scale,max(59,scale*.885)]:
                        q=(local-mn)*sc
                        tmin=np.array([x0,y0]);tmax=np.array([x1,y1])-box*sc
                        # Cache offsets for either hand of the same stroke.
                        shift=np.linspace(tmin[0],tmax[0],7)
                        for y in {tmin[1],tmax[1],(tmin[1]+tmax[1])/2}:
                            for fx,fy in [(1,1),(-1,1),(1,-1),(-1,-1)]:
                                adj=q*(fx,fy)
                                code.append(adj[None]-adj.min(0)+np.stack([shift,np.full(7,y)],1)[:,None])
            candidates=np.concatenate([np.stack(proposals)]+code)
            # Preserve a close value at switch distance. Reject fragments
            # of isolated highlights lying far outside the polished band.
            val=sample(weights@candidates)
            delta=val-target
            score=(np.minimum(abs(delta),48)**2).mean(1)+(2.3*(val[:,:94].mean(1)-target[:94].mean()-2.4))**2
            score+=.08*(np.maximum(val.max(1)-target.max()-5,0))**2
            # Only accept the brightest bristles when they follow the rim.
            points=weights@p
            A,B=(4.5,1.75) if pos[:,0].max()>4 else (1.85,1.85)
            air=np.hypot(points[:,0]/A,(points[:,1]-pos[:,2].max()/2)/B)
            score+=.35*((np.maximum(0,val-128)*(air>1.09))**2).mean(1)
            if (air<1.04).any():
                shine=val[:,air<1.04].mean(1)
                score+=.32*(shine-106)**2
            uv[i]=candidates[np.argmin(score)]
    return uv.reshape(-1,2)
