"""Fit the joint blends to the sampled poses, limiting local compression and stretch."""
import bpy
import numpy as np
from mathutils import Matrix
def poses(rig,sc):
    rig.data.pose_position='POSE'
    rig.animation_data.use_nla=False
    keys=[b.name for b in rig.data.bones]
    result=[]
    for action in bpy.data.actions:
        rig.animation_data.action=action
        rig.animation_data.action_slot=action.slots[0]
        for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
        start,end=map(round,action.frame_range[:])
        for frame in range(start,end+1):
            sc.frame_set(frame)
            bpy.context.view_layer.update()
            m=np.array([rig.pose.bones[k].matrix@rig.data.bones[k].matrix_local.inverted() for k in keys])
            m[:,:3,3]*=1000
            result.append(m[:,:3,:4])
    return keys,np.array(result)
def relax(B,data,rig,sc):
    P,T,N,n=data
    keys,m=poses(rig,sc)
    W=np.zeros((len(P),len(keys)))
    for i,w in enumerate(B.W):
        for k,v in w.items():W[i,keys.index(k)]=v
    base=W.copy()
    # Local positions of every influenced point, transformed by each bone.
    p=np.column_stack((P,np.ones(len(P))))
    choices={}
    rest=np.zeros((len(p),len(m),3))
    for i in np.unique(T):
        bones=np.argsort(-W[i])
        for j in bones:
            if W[i,j]==0:break
            rest[i]+=(m[:,j]@p[i])*W[i,j]
        if W[i,bones[1]]>0:
            a,b=bones[:2]
            choices[i]=(a,b,(m[:,b]-m[:,a])@p[i])
    def norm2(x):return np.einsum('...j,...j->...',x,x)
    def area2(a,b):return norm2(a)*norm2(b)-np.einsum('...i,...i->...',a,b)**2
    def stats():
        rider=[i for i,face in enumerate(T) if not ('frame' in B.W[face[0]] or 'fork' in B.W[face[0]])]
        a,b,c=rest[T[rider]].transpose(1,0,2,3)
        x,y,z=P[T[rider]].transpose(1,0,2)
        q=area2(b-a,c-a)/area2(y-x,z-x)[:,None]
        print('Area ratios',np.sqrt(q.min()),np.sqrt(q.max()),np.sum(q<.15**2))
    stats()
    # Coordinate descent within each original bone pair.
    for step in [.25,.18,.105,.063,.036,.019,.105,.055,.028,.015,.007]:
        changes=0
        for i,(a,b,delta) in choices.items():
            f,k=np.where(T==i)
            if not len(k):continue
            j,l=T[f,(k+1)%3],T[f,(k+2)%3]
            offsets=np.array([0,-step,step,-step*.5,step*.5])
            offsets=offsets[(W[i,b]+offsets>=.015)&(W[i,a]-offsets>=.015)&(np.abs(W[i,b]+offsets-base[i,b])<(.13 if 'fore' in keys[b] or 'fore' in keys[a] else .28))]
            x=rest[i]+offsets[:,None,None]*delta
            edge=P[j]-P[l]
            u,v=rest[j]-x[:,None],rest[l]-x[:,None]
            area=area2(u,v)/area2(P[j]-P[i],P[l]-P[i])[None,:,None]
            e1=norm2(u)/norm2(P[j]-P[i])[None,:,None]
            e2=norm2(v)/norm2(P[l]-P[i])[None,:,None]
            def strain(q):
                q=np.maximum(.00001,q)
                return q+1/q-2+.4*np.maximum(0,q-6)**2
            q=strain(area)+.3*(strain(e1)+strain(e2))+np.maximum(0,.22-np.sqrt(area))**2*4000
            total=q.mean((1,2))+.12*q.max((1,2))+.23*q.max(2).mean(1)
            # preserve the gradual weight ramp through each joint
            total+=31*(W[i,b]+offsets-base[i,b])**2
            total+=2.75*((W[j,b]-W[i,b]-offsets[:,None])**2).mean(1)
            k=total.argmin()
            if k==0:continue
            changes+=1
            W[i,b]+=offsets[k];W[i,a]-=offsets[k]
            rest[i]=x[k]
        print('bind refinements',changes)
    stats()
    for i in choices:
        B.W[i]={k:W[i,keys.index(k)] for k in B.W[i]}
