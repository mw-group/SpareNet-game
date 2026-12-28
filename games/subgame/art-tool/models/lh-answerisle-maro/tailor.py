"""Fit joint weights against samples of the source motions.
Try to keep triangle areas and orientation away from collapse under LBS.
"""
import bpy,numpy as np
from actions import sample
def fit(scene,arm,ob):
    groups=[v.name for v in ob.vertex_groups]
    orig=ob.data
    w=np.zeros((len(orig.vertices),len(groups)))
    for v in orig.vertices:
        for g in v.groups:w[v.index,g.group]=g.weight
    pts=np.array([v.co[:] for v in orig.vertices])
    ff=np.array([p.vertices[:] for p in orig.polygons])
    mask=(w>0)
    moved=(mask.sum(1)>1)&(pts[:,2]<.82)
    sel=ff[moved[ff].any(1)]
    ids,f=np.unique(sel.ravel(),return_inverse=True)
    f=f.reshape(-1,3)
    bind=pts[ids];sw=w[ids];free=mask[ids]*moved[ids,None]
    a,b,c=bind[f.T]
    n=np.cross(b-a,c-a)
    denom=np.linalg.norm(n,axis=-1)
    n=n/denom[:,None]
    local=[]
    for name,t in [('walk',.25),('walk',.75),('sit',.1),('sit',.65),('pick',.47),('cheer',.48),('wave',.25),('reel',.25),('fish',.5),('work',.75),('talk',.3),('stand',.2)]:
        tmp=sample(scene,arm,ob,name,t)
        bpy.data.meshes.remove(tmp)
        local.append([np.array(arm.pose.bones[key].matrix@arm.data.bones[key].matrix_local.inverted())[:3] for key in groups])
    arm.data.pose_position='REST'
    trans=np.array(local)
    offs=np.einsum('pgij,vj->pvgi',trans,np.c_[bind,np.ones(len(bind))])-bind[None,:,None,:]
    normal=np.einsum('pgij,fj,fg->pfi',trans[:,:,:,:3],n,sw[f].mean(1))
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True)
    normal/=denom[None,:,None]
    # The turned-up inside edge must stay behind the front of the skirt during pick.
    inner=[k for k,(x,y,z) in enumerate(bind/.0021032) if 130<z<151 and y<-95 and -75<x<5 and 113<np.hypot(x,y)<133]
    weights=sw.copy()
    vel=0;var=0
    for step in range(135):
        pos=bind+np.einsum('pvgi,vg->pvi',offs,weights)
        A,B,C=[pos[:,i] for i in f.T]
        rat=(np.cross(B-A,C-A)*normal).sum(2)
        if step in (0,134):
            print('projected areas below zero',np.sum(rat<0,axis=1))
        coeff=np.minimum(0,rat-.235)
        grad=np.zeros_like(weights)
        pidx,fidx=np.nonzero(coeff)
        if len(fidx)==0:break
        tn=normal[pidx,fidx]*coeff[pidx,fidx,None]
        for k in range(3):
            u,v,z=f[fidx][:,np.roll([0,1,2],-k)].T
            delta=np.cross(pos[pidx,v]-pos[pidx,z],tn)
            np.add.at(grad,u,np.einsum('agi,ai->ag',offs[pidx,u],delta))
        for k in inner:
            for ahead in (48,72):
                j=np.searchsorted(ids,ids[k]-ahead)
                res=min(0,(pos[4,k,1]-pos[4,j,1])/.037-.39)
                grad[k]+=res*offs[4,k,:,1]/.037
                grad[j]-=res*offs[4,j,:,1]/.037
        grad+=(weights-sw)*.49
        grad=(grad-(grad*free).sum(1,keepdims=True)/np.maximum(1,free.sum(1,keepdims=True)))*free
        vel=.86*vel+.14*grad
        var=.962*var+.038*grad**2
        change=.008*(1-step/151)*vel/(.001+np.sqrt(var))
        weights=np.clip(weights-change,np.maximum(0,sw-.18),np.minimum(1,sw+.18))
        weights/=weights.sum(1,keepdims=True)
    for idx,ws in zip(ids,weights):
        for j,x in enumerate(ws):
            if w[idx,j]>0:ob.vertex_groups[j].add([int(idx)],float(x),'REPLACE')
    bpy.context.view_layer.update()
