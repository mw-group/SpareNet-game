import bpy,numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import model as M
from paint import colour

def bake(mesh,args):
    N=1024
    pts=np.array([list(v) for v in M.V],dtype=np.float32)
    ns=np.array([v.normal[:] for v in mesh.vertices],dtype=np.float32)
    tree=BVHTree.FromPolygons(M.V,[list(p.vertices) for p in mesh.polygons])
    def shade(v):
        n=v.normal
        if n.length<.1:return (1.,1.)
        a=n.orthogonal().normalized();b=n.cross(a)
        p=Vector(M.V[v.index])+n*1.1
        occ=light=0.
        for dx,dy,dz in dirs:
            t=a*dx+b*dy+n*dz
            h=tree.ray_cast(p,t,250.)[-1]
            if h!=None:
                occ+=1/(1+(h/110)**2)
                light+=max(0,t.z*.74-t.y*.44-t.x*.46)/(1+(h/160)**2)
        return occ/len(dirs),light/len(dirs)
    n=84 if 'quick' in args else 256
    dirs=[(math.cos(i*2.39996)*math.sqrt((i+.5)/n),math.sin(i*2.39996)*math.sqrt((i+.5)/n),math.sqrt(1-(i+.5)/n)) for i in range(n)]
    ao=np.array([shade(v) for v in mesh.vertices],dtype=np.float32)
    uv=np.array([d.uv[:] for d in mesh.uv_layers.active.data],dtype=np.float64)
    # Gather supersamples by paint layer
    ss=1 if 'quick' in args else 2
    D=N*ss
    uv=uv*D-.5
    batches={}
    for t in mesh.loop_triangles:
        name=M.T[t.polygon_index]
        a,b,c=uv[list(t.loops)]
        l,h=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int),np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
        y,x=np.mgrid[max(0,l[1]):min(D,h[1]+1),max(0,l[0]):min(D,h[0]+1)]
        u=b-a;v=c-a;d=u[0]*v[1]-v[0]*u[1]
        if abs(d)<1.e-6:continue
        i=((x-a[0])*v[1]-(y-a[1])*v[0])/d
        j=((y-a[1])*u[0]-(x-a[0])*u[1])/d
        ok=(i>=0)&(j>=0)&(i+j<=1)
        i=i[ok];j=j[ok];idx=y[ok]*D+x[ok]
        if not len(idx):continue
        batches.setdefault(name,[]).append((idx,np.stack([1-i-j,i,j],axis=-1),list(t.vertices)))
    tex=np.zeros((D*D,4),dtype=np.float32)
    for name,group in batches.items():
        ids=np.concatenate([item[0] for item in group])
        bc=np.concatenate([item[1] for item in group]).astype('f')
        verts=np.array([item[2] for item in group])
        corners=np.repeat(np.arange(len(group)),[len(item[0]) for item in group])
        vec=np.zeros((len(verts),3,3),'f')
        if name in M.P:
            vec[:]=np.array([[M.P[name].get(v,(0,0,0)) for v in tri] for tri in verts])
            if name in ['band','shirt','sleeve','keeper','wrap','tail','lock']:
                a=vec[:,:,0];a[(np.ptp(a,axis=1)>math.pi)[:,None] & (a<math.pi)]+=2*math.pi
        for start in range(0,len(ids),160000):
            sl=slice(start,start+160000)
            def interp(a):return np.einsum('ij,ijk->ik',bc[sl],a[corners[sl]])
            p=interp(pts[verts]);norm=interp(ns[verts]);norm/=np.maximum(.00001,np.linalg.norm(norm,axis=1,keepdims=True))
            c=colour(name,p,norm,interp(vec),interp(ao[verts]))
            tex[ids[sl],:3]=np.clip(c,0,255)
            tex[ids[sl],3]=1
    print('Overprint',sum(len(t[0]) for g in batches.values() for t in g)-tex[:,3].sum())
    tex=tex.reshape(N,ss,N,ss,4).sum(axis=(1,3))
    tex[:,:,:3]/=np.maximum(1,tex[:,:,3:])
    mask=tex[:,:,3]>0
    tex=tex[:,:,:3]
    for i in range(9):
        total=np.zeros_like(tex);count=np.zeros_like(mask,'f')
        for d in [(0,1),(1,0),(-1,0),(0,-1)]:
            total+=np.roll(tex,d,(0,1));count+=np.roll(mask,d,(0,1))
        fill=(~mask)&(count>0)
        tex[fill]=total[fill]/count[fill,None]
        mask|=fill
    tex[~mask]=[110,54,40]
    return tex/255
