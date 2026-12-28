"""Relax the painted weights against selected poses of the original actions.
Protect short edges at cuffs, knees, shoulders and elbows from folding back.
Each adjustment transfers weight between a joint and its neighbour.
"""
import numpy as np
import bpy

def relax(ob,rig,pose):
    me=ob.data
    P=np.array([v.co[:] for v in me.vertices])
    names=[g.name for g in ob.vertex_groups]
    W=np.zeros((len(P),len(names)))
    for v in me.vertices:
        for g in v.groups:W[v.index,g.group]=g.weight
    mats=[]
    for a,f in [('ready',8),('clap',8),('cheer',10),('glad',9),('throw',22),('throw',31),('throw',39),('throw',48),('sad',25)]:
        pose(a,f,ob)
        mats.append([np.array(rig.pose.bones[n].matrix@rig.data.bones[n].matrix_local.inverted()) for n in names])
    rig.data.pose_position='REST'
    bpy.context.view_layer.update()
    e=np.array([e.vertices[:] for e in me.edges])
    # Permit a small gradient to run into rigid regions at the ends of a blend
    adj=W.copy()
    np.maximum.at(adj,e[:,0],W[e[:,1]])
    np.maximum.at(adj,e[:,1],W[e[:,0]])
    n1,n2=np.argsort(-(W+.08*adj),axis=1)[:,:2].T
    I=np.arange(len(W))
    valid=(adj[I,n2]>.03)&(P[:,2]<.95)&(P[:,2]>.135)
    A,B=e[valid[e].any(axis=1)].T
    D=P[A]-P[B]
    scale=np.linalg.norm(D,axis=1)
    M=np.array(mats)[:,:,:3]
    X=np.einsum('fbij,vj->fvbi',M,np.column_stack([P,np.ones(len(P))]))
    X0=(X*W[None,:,:,None]).sum(axis=2)
    initial=X0[:,A]-X0[:,B]
    dX=X[:,I,n1]-X[:,I,n2]
    dX[:,~valid]=0
    vec=np.einsum('fbij,eb,ej->fei',M[:,:,:,:3],.5*(W[A]+W[B]),D)
    vec/=np.maximum(np.linalg.norm(vec,axis=2),.0001)[:,:,None]
    def project(d):return np.sum(d*vec,axis=2)/scale
    ratio=project(initial)
    da=project(dX[:,A]);db=-project(dX[:,B])
    regularizer=2.8
    def collect(ga,gb):
        return np.bincount(A,ga.sum(0),minlength=len(P))+np.bincount(B,gb.sum(0),minlength=len(P))
    stiffness=collect(da*da,db*db)
    inv=.75/(stiffness+regularizer)
    t=np.zeros(len(W))
    for j in range(125):
        r=ratio+da*t[A]+db*t[B]
        residual=.048*(r-1)+.95*np.minimum(r-.52,0)+.16*np.maximum(0,r-1.35)
        grad=collect(residual*da,residual*db)+regularizer*t
        t=np.clip(t-grad*inv,np.maximum(-W[I,n1],-.22),np.minimum(W[I,n2],.22))
    for i in np.flatnonzero(abs(t)>.0001):
        for k,d in [(n1[i],t[i]),(n2[i],-t[i])]:
            w=W[i,k]+d
            if w>.00005:ob.vertex_groups[k].add([int(i)],float(w),'REPLACE')
            else:ob.vertex_groups[k].remove([int(i)])
