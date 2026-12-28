"""Relax skin weights on the existing bone support using strains in selected key poses."""
import numpy as np
def relax(mesh,rig,o,sc,activate):
    mesh.calc_loop_triangles()
    tri=np.array([t.vertices[:] for t in mesh.loop_triangles])
    p=np.array([v.co[:] for v in mesh.vertices])
    B=list(rig.pose.bones)
    W=np.zeros((len(p),len(B)))
    for v in mesh.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    prev=W.copy()
    movable=(W>0).sum(axis=1)>1
    a,b,c=tri[np.any(movable[tri],axis=1)].T
    edges=np.unique(np.sort(np.vstack((np.c_[a,b],np.c_[a,c],np.c_[b,c])),axis=1),axis=0)
    i,j=edges.T
    def norm(x):return np.linalg.norm(x,axis=-1)
    def dot(x,y):return np.sum(x*y,axis=-1)
    def unit(x):return x/np.maximum(norm(x)[...,None],1e-9)
    baseN=np.cross(p[b]-p[a],p[c]-p[a])
    baseArea=norm(baseN)
    baseLen=norm(p[i]-p[j])
    frames=[]
    for act,keys in [('cheer',[2,12]),('ready',[5]),('glad',[9,11,19]),('throw',[12,23,31,37,39,41,43,53]),('clap',[15]),('sad',[31])]:
        for f in keys:
            activate(sc,rig,act,f)
            frames.append(np.array([b.matrix@b.bone.matrix_local.inverted() for b in B]))
    rig.data.pose_position='REST'
    M=np.array(frames)[:,:,:3]
    nz=np.where(W>0)
    # Work in a sparse linear basis. Rotate normals by the original interpolated frames.
    D=np.einsum('sfij,fj->sfi',M[:,nz[1]],np.c_[p[nz[0]],np.ones(len(nz[0]))])
    targets=unit(np.einsum('sfij,fj->sfi',np.einsum('skij,fk->sfij',M[:,:,:,:3],W[a]+W[b]+W[c]),baseN))
    def accumulate(ids,g):
        return np.array([[np.bincount(ids,weights=d,minlength=len(W)) for d in q.T] for q in g]).transpose(0,2,1)
    def scalar(f):return f[...,None]
    gsum=0
    g2=0
    for it in range(62):
        Q=accumulate(nz[0],D*W[nz][None,:,None])
        U=Q[:,b]-Q[:,a];V=Q[:,c]-Q[:,a]
        cp=np.cross(U,V); ar=norm(cp)/baseArea;proj=dot(targets,cp)/baseArea
        force=scalar((np.minimum(proj-.44,0)*2+.35*np.minimum(proj-.84,0)+.17*np.maximum(proj-1.35,0))/baseArea)*targets
        force+=scalar((np.minimum(ar-.35,0)*37+np.maximum(ar-1.7,0))/baseArea)*unit(cp)
        gu=np.cross(V,force);gv=np.cross(force,U)
        offset=Q[:,i]-Q[:,j]
        stretch=norm(offset)/baseLen
        ge=scalar((np.minimum(stretch-.67,0)+np.maximum(stretch-1.44,0)+.05*(stretch-1))/baseLen)*unit(offset)
        g=accumulate(np.r_[a,b,c,i,j],np.concatenate([-gu-gv,gu,gv,ge,-ge],axis=1))
        grad=np.zeros_like(W)
        grad[nz]=np.sum(dot(g[:,nz[0]],D),axis=0)
        grad+=(W-prev)*21
        grad-=grad.sum(axis=1,keepdims=True)/np.sum(prev>0,axis=1,keepdims=True)
        grad[prev==0]=0
        gsum=gsum*.82+.18*grad
        g2=g2*.91+.09*grad*grad
        W-=.009*(1.-it/65.)*gsum/(np.sqrt(g2)+.0001)
        W=np.clip(W,prev*.04,1.)
        W/=W.sum(axis=1,keepdims=True)
        if it in [0,61]:print('strain',it,'flipped',np.sum(proj<0),'area < 25%',np.sum(proj<.25),'min stretch',stretch.min(), 'max',stretch.max())
    for v,k in zip(*nz):o.vertex_groups[int(k)].add([int(v)],float(W[v,k]),'REPLACE')
    sc.frame_set(1)
