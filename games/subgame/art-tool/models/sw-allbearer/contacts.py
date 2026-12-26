"""Test motion playback at 120 Hz directly on the exported channels."""
from verify import *
def gait():
    g,acc,_=read()
    nodes=g['nodes'];ids=g['skins'][0]['joints'];names=[nodes[j]['name'] for j in ids]
    bind=acc(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    d=next(obj['primitives'][0]['attributes'] for obj in g['meshes'] if obj['name']=='body')
    P=acc(d['POSITION']);J=acc(d['JOINTS_0']);W=acc(d['WEIGHTS_0'])
    P=np.column_stack((P,np.ones(len(P))))
    for anim in g['animations']:
        name=anim['name'];L=lengths[name];t=np.arange(4*L+1)/4
        tr=np.broadcast_to(np.array([n.get('translation',[0,0,0]) for n in nodes],float),(len(t),len(nodes),3)).copy()
        rot=np.broadcast_to(np.array([n.get('rotation',[0,0,0,1]) for n in nodes],float),(len(t),len(nodes),4)).copy()
        for ch in anim['channels']:
            smp=anim['samplers'][ch['sampler']];i=ch['target']['node'];times=acc(smp['input']).ravel()*30
            v=acc(smp['output']).astype(float)
            a=np.clip(np.searchsorted(times,t)-1,0,len(times)-2);b=a+1
            f=((t-times[a])/(times[b]-times[a]))[:,None]
            if ch['target']['path']=='translation':
                tr[:,i]=(1-f)*v[a]+f*v[b];continue
            l=v[a];r=v[b];dot=(l*r).sum(1,keepdims=True);r=np.where(dot<0,-r,r)
            omega=np.arccos(np.clip(abs(dot),0,1-1e-13))
            q=(np.sin((1-f)*omega)*l+np.sin(f*omega)*r)/np.sin(omega)
            rot[:,i]=q/np.linalg.norm(q,axis=1)[:,None]
        world=np.tile(np.eye(4),(len(t),len(nodes),1,1))
        world[:,:,:3,:3]=quat(rot);world[:,:,:3,3]=tr
        def recurse(i):
            for j in nodes[i].get('children',[]):
                world[:,j]=world[:,i]@world[:,j];recurse(j)
        for i in g['scenes'][0]['nodes']:recurse(i)
        mats=world[:,ids]@bind
        best=0
        for key in ['footL','footR','handL','handR']:
            if key.startswith('hand') and name not in ['treads3','crawls'] and not (key.endswith('L') and name in ['leans','treads2']):continue
            s=key[-1]
            indices=[names.index(key)] if key.startswith('foot') else [names.index(a+s) for a in ['hand','fingers','fingers2','thumb']]
            sel=np.flatnonzero(((W==0)|np.isin(J,indices)).all(1))
            v=np.zeros((len(t),len(sel),3))
            for idx in indices:
                weight=((J[sel]==idx)*W[sel]).sum(1)
                v+=np.einsum('tij,nj->tni',mats[:,idx,:3],P[sel])*weight[None,:,None]
            if name in speeds:
                phase=0 if s=='L' else L/2
                if key.startswith('hand'):phase+=L/2+3
                dt=(t-phase)%L
                contact=dt<=L*(.52 if key.startswith('foot') else .516)
                v=v[contact]+Z*dt[contact,None,None]*speeds[name]/30
            slip=np.linalg.norm(v-v[:1],axis=2).max()
            best=max(best,slip)
        print(name,'maximum deviation from planted position',round(1000*best,3),'mm')
        assert best<.025
if __name__=='__main__':gait()
