"""Offline occlusion and orientation glaze for the shared color texture."""
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from paint import tiles
import time
def smooth(a):
    t=np.pad(a,[(1,1),(1,1),(0,0)],'edge')
    b=t[1:-1]*2+t[2:]+t[:-2]
    return (b[:,1:-1]*2+b[:,2:]+b[:,:-2])*.0625
def lightmap(objs,quality=64):
    start=time.time()
    color=np.zeros((1024,1024,4),'f')
    phi=np.arange(quality)*2.399963
    z=2*(np.arange(quality)+.5)/quality-1
    rays=np.stack([np.cos(phi)*np.sqrt(1-z*z),np.sin(phi)*np.sqrt(1-z*z),z],1)
    key=np.array([-.46,-.42,.78])
    directions=[Vector(d) for d in rays]
    for name,ob in objs.items():
        mesh=ob.data
        pos=np.array([v.co for v in mesh.vertices])
        vert=np.array([list(t.vertices) for t in mesh.loop_triangles])
        loop=np.array([list(t.loops) for t in mesh.loop_triangles])
        tree=BVHTree.FromPolygons(pos,vert,all_triangles=True)
        uv=np.array([x.uv for x in mesh.uv_layers[0].data])*1024-.5
        fnomes=np.array([t.normal for t in mesh.loop_triangles])
        pnorm=np.array([v.vector for v in mesh.corner_normals])
        coords=[];points=[];flat=[];norms=[]
        for xyz,ids,nn in zip(vert,loop,fnomes):
            tri=uv[ids]
            p,q,r=tri
            mat=np.stack([q-p,r-p],axis=1)
            if abs(np.linalg.det(mat))<1e-6:raise ValueError((name,'degenerate UV',tri))
            x0,y0=np.ceil(tri.min(0)).astype(int)
            x1,y1=np.floor(tri.max(0)).astype(int)
            if x1<x0 or y1<y0:continue
            grid=np.mgrid[x0:x1+1,y0:y1+1].reshape(2,-1).T
            b,c=(np.linalg.inv(mat)@(grid-p).T)
            bary=np.stack([1-b-c,b,c],axis=1)
            good=np.min(bary,axis=1)>-1e-7
            if not good.any():continue
            coords.append(grid[good])
            points.append(bary[good]@pos[xyz]+nn*.00042)
            norms.append(bary[good]@pnorm[ids])
            flat.append(np.broadcast_to(nn,(good.sum(),3)))
        x,y=np.concatenate(coords).T
        pt=np.concatenate(points)
        normals=np.concatenate(norms)
        normals/=np.maximum(1e-8,np.linalg.norm(normals,axis=1))[:,None]
        flat=np.concatenate(flat)
        # Ray samples distributed on the whole sphere, weighted by cosine and distance.
        occ=np.zeros(len(x),'f')
        for d,ray in zip(rays,directions):
            nd=flat[:,0]*d[0]+flat[:,1]*d[1]+flat[:,2]*d[2]
            ix=np.where(nd>.055)[0]
            lengths=np.fromiter((tree.ray_cast(tuple(point),ray,.124)[3] or .124 for point in pt[ix]),'f',count=len(ix))
            occ[ix]+=(1-lengths/.124)**1.58*nd[ix]*(4/quality)
        nx,ny,nz=normals.T
        light=normals@key
        tone=(light-.52)*.167+.044*(nz-.55)
        tone+=.035*np.exp(-((nx-.94)/.24)**2)
        exposure=tone[:,None]*[1.,1.,.93]-occ[:,None]*[.55,.65,.75]
        np.add.at(color,(y,x),np.column_stack([exposure,np.ones(len(x))]))
        print('shade',name,len(x),round(time.time()-start,2),flush=True)
    ok=color[:,:,3]>0
    color[ok,:3]/=color[ok,3:4]
    color[:,:,3]=ok
    for name,(x,y,w,h,rot) in tiles.items():
        if rot:w,h=h,w
        target=color[y:y+h,x:x+w]
        region=smooth(target)
        for _ in range(6):
            keep=region[:,:,3]>.4
            region[keep]/=region[keep,3:4]
            region[~keep]=smooth(region)[~keep]*1.8
        region=smooth(region)
        target[:,:,:3]=region[:,:,:3]/np.maximum(region[:,:,3:4],1e-6)
        color[y-5:y+h+5,x-5:x+w+5,:3]=np.pad(target[:,:,:3],[(5,5),(5,5),(0,0)],'edge')
    return np.clip(color[:,:,:3],-.60,.12)
