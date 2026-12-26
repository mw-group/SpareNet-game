"""Measurements on the baked GLB. No Blender dependency."""
from poses import *
from review import File,rot
from pathlib import Path
from collections import Counter
from math import degrees
C=np.array([X,Z,-Y])
def decode(g,name,dense=False):
    channels=g.anim[name]
    times=next(iter(channels.values()))[0]
    if dense:
        times=np.unique(np.round(np.r_[times,np.arange(0,clips[name]+.001,.125)],4))
    Q=np.tile(g.q,(len(times),1,1));T=np.tile(g.t,(len(times),1,1))
    for (idx,path),(ts,vals) in channels.items():
        if dense:
            i=ts.searchsorted(times).clip(1,len(ts)-1)
            u=np.clip((times-ts[i-1])/(ts[i]-ts[i-1]),0,1)
            a,b=vals[i-1],vals[i]
            if path=='rotation':
                angle=np.arccos(np.clip((a*b).sum(1),-1,1))
                s=np.sinc(angle/np.pi)
                def factor(k):return (k*np.sinc(k*angle/np.pi)/s)[:,None]
                vals=factor(1-u)*a+factor(u)*b
                vals/=np.linalg.norm(vals,axis=1)[:,None]
            else:vals=mix(a,b,u[:,None])
        else:assert np.max(abs(ts-times))==0
        if path=='rotation':
            assert abs(np.linalg.norm(vals,axis=1)-1).max()<1e-5
            Q[:,idx]=vals
        else:T[:,idx]=vals
    M=np.tile(np.eye(4),(len(times),len(g.nodes),1,1))
    M[:,:,:3,:3]=rot(Q);M[:,:,:3,3]=T
    for i,p in g.tree:
        if p is not None:M[:,i]=M[:,p]@M[:,i]
    points={key:M[:,idx,:3,3]@C for key,idx in g.names.items()}
    out={};axes={}
    for mn,(p,F,U,j,w,ib) in g.chars.items():
        joints,first,which=np.unique(j.ravel(),return_index=True,return_inverse=True)
        trans=M[:,joints]@ib.reshape(-1,4,4)[first]
        for ii,idx in enumerate(joints):
            axes[g.nodes[idx]['name']]=C.T@trans[:,ii,:3,:3]@C
        V0=np.zeros((len(j),len(joints),4))
        np.add.at(V0,(np.arange(len(j))[:,None],which.reshape(j.shape)),w[:,:,None]*p[:,None,:])
        out[mn]=(V0.reshape(len(j),-1)@trans[:,:,:3,:].transpose(1,3,0,2).reshape(len(joints)*4,-1)).reshape(len(j),len(times),3).transpose(1,0,2)@C
    return np.round(times,4),points,axes,out
def plant(g,name,t,out):
    c='b' if name.endswith('2') else 'a'
    steps={}
    if name.startswith('bump'):
        steps[c]=dict(R=[(0,19.4),(23.8,26.7),(34,44),(52,60)],L=[(0,15),(20.3,23.45),(28.4,36),(44,60)])
    if name.startswith('swing'):steps[c]={k:[(0,24.5),(38,78)] for k in sides}
    if name.startswith('sag'):steps[c]={k:[(0,25),(63,84)] for k in sides}
    if name.startswith(('notice','hurt')):steps[c]={k:[(0,t[-1])] for k in sides}
    if name.startswith('open'):steps[c]=dict(R=[(0,15)],L=[(0,6),(16,66)])
    if name.startswith('killed'):steps[c]=dict(R=[],L=[(0,48)])
    if name.startswith('rise'):steps[c]=dict(R=[(22,33)],L=[(0,20),(28,33)])
    if name.startswith('die'):steps[c]=dict(R=[(0,4)],L=[(0,6)])
    if name=='kneel':
        steps['a']=dict(R=[(0,4)],L=[(0,6)])
        steps['b']=dict(R=[(23,28),(35,40),(46,49),(87,108)],L=[(23,31),(39,43),(50,52),(78,108)])
    drift=[]
    for char,intervals in steps.items():
        p,F,U,j,w,ib=g.chars[char]
        for k,groups in intervals.items():
            sole=((j==g.names[char+'-foot'+k])&(w>.9999)).any(1)&(abs(p[:,1])<.0001)
            shoe=out[char][:,sole].copy()
            if name.startswith('bump'):shoe[:,:,1]-=np.clip((t[:,None]-17.4)*.2,0,1.8)
            for start,end in groups:
                v=shoe[(t>=start)&(t<=end)]
                drift.append((float(np.linalg.norm(np.ptp(v[:,:,:2],axis=0),axis=1).max()*1000),char+k,start,end,float(v[:,:,2].max())))
    return max(drift)
def scan(t,p,R):
    # Sample centre lines along elbows, forearms, hands, shins and legs.
    # The test excludes a limb's own socket.
    segs=[];ends=[];tags=[]
    for c in (A,B):
        for k in sides:
            for chain in (('arm','fore','hand','fingers'),('leg','shin','foot')):
                for a,b in zip(chain,chain[1:]):
                    segs.append(p[c.n+a+k]);ends.append(p[c.n+b+k]);tags.append(c.n+a+k)
    frac=np.linspace(.0,1.,11)[None,None,:,None]
    limb=mix(np.stack(segs,1)[:,:,None],np.stack(ends,1)[:,:,None],frac)
    scores=[]
    for c in (A,B):
        q=R[c.n+'chest'];pos=p[c.n+'chest']
        vec=np.einsum('tijk,tkl->tijl',limb-pos[:,None,None,:],q)
        dist=np.linalg.norm((vec-[0,0,.083])/[.216 if c==B else .245,.189,.291],axis=-1)
        for j,k in enumerate(tags):
            if k.startswith(c.n+'arm'):dist[:,j,:5]=np.inf
        low=dist.min(axis=(1,2))
        worst=np.unravel_index(dist.argmin(),dist.shape)
        scores.append((round(float(low.min()),3),c.n,tags[worst[1]],float(t[worst[0]]),len(np.flatnonzero(low<.72))))
    return min(scores)
def bend(p,R):
    minH=1;lo=[];hi=[]
    for c in (A,B):
        for k in sides:
            for x,y,z in [('leg','shin','foot'),('arm','fore','hand')]:
                a,b,d=[p[c.n+j+k] for j in (x,y,z)]
                dot=((b-a)*(d-b)).sum(1)/(np.linalg.norm(b-a,axis=1)*np.linalg.norm(d-b,axis=1))
                angles=np.degrees(np.arccos(np.clip(dot,-1,1)))
                lo.append(angles.min());hi.append(angles.max())
                if x=='leg':
                    hinge=(R[c.n+x+k].transpose(0,2,1)@R[c.n+y+k])[:,2,1]
                    minH=min(minH,hinge.min())
    return float(min(lo)),float(max(hi)),float(minH)
def strike(name,t,p,R,out):
    if name=='bump':pt=p['a-armR']+R['a-chest']@V(-.113,-.058,.009)
    elif name=='bump2':pt=p['b-head']+R['b-head']@V(0,-.113,.167)
    elif name=='sag2':pt=p['a-chest']+R['a-chest']@V(0,.202,.09)
    else:
        n='a-' if name=='swing2' else 'b-'
        pt=p[n+'footL']+R[n+'footL']@V(0,-.245,-.095)
    if name.startswith('bump'):pt[:,1]-=np.clip((t-17.4)*.2,0,1.8)
    v=np.linalg.norm(np.diff(pt,axis=0),axis=1)*30/np.diff(t)
    i=v.argmax()
    if name.startswith('bump'):pt[:,1]+=np.clip((t-17.4)*.2,0,1.8)
    a,b=hits[name];hit=pt[(t>=a)&(t<=b)]
    size=-hit[:,1].min() if name.startswith('bump') else hit[0,1] if name=='sag2' else np.linalg.norm(hit[:,:2],axis=1).max()
    print('strike',name,'peak frame',round((t[i]+t[i+1])/2,3),'v',v[i].round(1),'reach',round(size,3),'at peak',pt[i].round(2),'hit fall Z',round(hit[0,2],3))
    return ((t[i]+t[i+1])/60,v[i],size)
def check(g):
    for name,N in clips.items():
        t,p,R,out=decode(g,name)
        floor=min(float(v[:,:,2].min()) for v in out.values())
        print(name,'floor %.4f'%floor,'slip',plant(g,name,t,out),'chest',scan(t,p,R),'bend',np.round(bend(p,R),3))
        if name in hits:strike(name,t,p,R,out)
if __name__=='__main__':check(File('out/sw-moves-turntaker.glb'))
