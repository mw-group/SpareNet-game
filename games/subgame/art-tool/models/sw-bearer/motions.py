from core import *
def rotation(q):
    x,y,z,w=(q/np.linalg.norm(q,axis=1,keepdims=True)).T
    return np.stack([1-2*y*y-2*z*z,2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*x*x-2*z*z,2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*x*x-2*y*y],1).reshape(-1,3,3)
def pose(file,clip,ts):
    nodes=file.nodes
    local=np.broadcast_to(np.eye(4),(len(nodes),len(ts),4,4)).copy()
    local[:,:,:3,3]=np.array([n.get('translation',[0,0,0]) for n in nodes])[:,None,:]
    scale=np.array([n.get('scale',[1,1,1]) for n in nodes])
    local[:,:,:3,:3]=rotation(np.array([n.get('rotation',[0,0,0,1]) for n in nodes]))[:,None,:,:]*scale[:,None,None,:]
    for ch in clip['channels']:
        a=clip['samplers'][ch['sampler']]
        assert a.get('interpolation','LINEAR')=='LINEAR'
        t=file.fetch(a['input']).ravel();v=file.fetch(a['output']).astype(float)
        ind=np.maximum(0,np.minimum(np.searchsorted(t,ts)-1,len(t)-2))
        f=np.clip((ts-t[ind])/(t[ind+1]-t[ind]+1e-14),0,1)[:,None]
        j=ch['target']['node'];typ=ch['target']['path'];A=v[ind];B=v[ind+1]
        if typ=='rotation':
            dot=(A*B).sum(1,keepdims=True);B[dot[:,0]<0]*=-1
            angle=np.arccos(np.clip(abs(dot),0,.9999999))
            q=blend(A,B,f) if not len(angle) else np.sin((1-f)*angle)*A+np.sin(f*angle)*B
            local[j,:,:3,:3]=rotation(q)*scale[j]
        else:
            if typ=='scale':continue
            local[j,:,:3,3]=blend(A,B,f)
    for ch in clip['channels']:
        if ch['target']['path']=='scale':
            j=ch['target']['node'];a=clip['samplers'][ch['sampler']]
            local[j,:,:3,:3]*=file.fetch(a['output'])[0]/scale[j]
    def rec(j,M):
        local[j]=M@local[j]
        for k in nodes[j].get('children',[]):rec(k,local[j])
    for j in file.g['scenes'][file.g.get('scene',0)]['nodes']:rec(j,np.eye(4))
    D=(local[file.skin['joints']].transpose(1,0,2,3)@file.ibm)[:,:,:3,:]
    D[:,:,:,3]*=1000
    return D
def clips():
    ref=File('refs/hero.glb')
    assert ref.joints==rig and np.array_equal(ref.ibm,hero.ibm)
    names=[];frames=[];Ds=[]
    for c in ref.g['animations']:
        ts=np.linspace(0,max(ref.fetch(a['input'])[-1,0] for a in c['samplers']),8)
        Ds.append(pose(ref,c,ts));names.extend([c['name']]*len(ts));frames.extend(ts*30)
    return np.array(names),np.array(frames),np.vstack(Ds)
def stand():
    mats={k:np.eye(4) for k in rig}
    def bend(k,deg,axis,parent):
        a=np.deg2rad(deg);r=rotation(np.array([[*(unit(np.array(axis))*sin(a/2)),cos(a/2)]]))[0]
        T=np.eye(4);T[:3,:3]=r;T[:3,3]=home[k]-r@home[k]
        mats[k]=mats[parent]@T
    for s,h in sides:
        bend('arm'+h,-s*33,[0,0,1],'chest')
        bend('fore'+h,-s*7,[0,0,1],'arm'+h)
        bend('hand'+h,s*2,[0,0,1],'fore'+h)
        bend('hand'+h,s*51,home['grip'+h]-home['hand'+h],'hand'+h)
        bend('leg'+h,s*3.6,[0,0,1],'hips')
        bend('shin'+h,-s*1.7,[0,0,1],'leg'+h)
        bend('foot'+h,-s*1.9,[0,0,1],'shin'+h)
        bend('toe'+h,s*8,[0,1,0],'foot'+h)
    return np.array(list(mats.values()))[:,:3]
if __name__=='__main__':
    from cut import *
    parts=make()
    names,frames,D=clips();np.savez('tmp/poses.npz',names=names,frames=frames,D=D)
    for m in parts:
        P=m.pose(D)
        E=m.edges
        L=np.linalg.norm(P[:,E[:,0]]-P[:,E[:,1]],axis=2)/m.len
        S=L.max(0)
        print(m.name,'over',np.sum(S>=2),np.sum(L.max(1)>=2))
        for j in np.argsort(-S)[:5]:
            print(round(S[j],2),names[L[:,j].argmax()],E[j],m.labels[E[j]],m.p[E[j]].round().tolist(),m.len[j].round(2))

def relax(m,D):
    # For an over-extended edge bring the endpoint influences towards their
    # average. The bind geometry is fixed. Each step is limited to that required
    # by its most extended pose, and the four strongest bones are retained.
    E=m.edges;W=m.W.copy();X=m.p
    q=np.c_[X,np.ones(len(X))]
    keep=np.ones(len(X))
    if 'head' in m.name:
        keep[X[:,1]>1575]=.25
    if 'body' in m.name:
        sel=np.isin(m.labels,['upperR','upperL'])
        keep[sel]=.72
        # The lower pattern is locked to its tested seat controls.
        keep[1238:]=0
        for j in np.where(sel)[0]:
            t=(j-(1058 if m.p[j,0]>0 else 971))
            if t%12 in [0,1,11] and t//12>=4:keep[j]=.26
    if 'legs' in m.name:
        keep[m.labels=='seat']=.38
    def deform(ids):
        bs=np.flatnonzero(np.any(W[ids]>0,0))
        z=(D[:,bs].transpose(0,2,1,3).reshape(len(D)*3,-1)@(W[ids][:,bs,None]*q[ids,None,:]).reshape(len(ids),-1).T)
        return z.reshape(len(D),3,len(ids)).transpose(0,2,1)
    E=E[np.any(keep[E]>0,1)]
    L=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)*1.955
    ids=np.arange(len(X));A=deform(ids)
    for it in range(440):
        if it==0:active=np.arange(len(E))
        e=E[active]
        diff=A[:,e[:,0]]-A[:,e[:,1]]
        sq=np.einsum('ijk,ijk->ij',diff,diff)
        worst=sq.argmax(0);J=np.arange(len(active))
        ratio=np.sqrt(sq[worst,J])/L[active]
        if max(ratio)<1.015:break
        n=ratio>1.;idx=active[n];a,b=E[idx].T
        if it%20==0:print(m.name,'skin',it,len(a),round(max(ratio)*1.955,3))
        r=keep[a]/(keep[a]+keep[b])
        d=diff[worst[n],J[n]]
        B=D[worst[n],:,:,:3]
        end=np.einsum('eb,ebij,ej->ei',W[a]*(1-r[:,None])+W[b]*r[:,None],B,X[a]-X[b])
        t=(1-1/ratio[n])*np.linalg.norm(d,axis=1)/np.maximum(.001,np.linalg.norm(d,axis=1)-np.linalg.norm(end,axis=1))
        move=np.zeros_like(W);num=np.zeros(len(X))
        offset=(W[b]-W[a])*np.minimum(1,t*1.05)[:,None]
        np.add.at(move,a,r[:,None]*offset);np.add.at(move,b,-(1-r[:,None])*offset)
        np.add.at(num,a,1);np.add.at(num,b,1)
        ids=np.flatnonzero(num)
        WW=W[ids]+move[ids]/num[ids,None]
        np.put_along_axis(WW,np.argpartition(-WW,4,axis=1)[:,4:],0,axis=1)
        W[ids]=WW/WW.sum(1,keepdims=True)
        A[:,ids]=deform(ids)
        active=np.flatnonzero(np.any(num[E]>0,axis=1))
    m.W=W
    m.w=[{rig[j]:t for j,t in enumerate(w) if t>0} for w in W]
    return A
