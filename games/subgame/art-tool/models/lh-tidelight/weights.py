"""Refine the two- and three-bone blends against the supplied motion samples."""
import numpy as np,pose,sculpt as sc
def refine(groups,path):
    d,b=pose.readfile(path('refs/kid.glb'))
    bones=[d['nodes'][i]['name'] for i in d['skins'][0]['joints']]
    examples=[]
    for act in d['animations']:
        keys=pose.acc(d,b,act['samplers'][0]['input'])[:,0]
        if act['name']=='stand':keys=keys[::8]
        elif act['name'] in ['stumble','run','cheer']:keys=np.linspace(keys[0],keys[-1],2*len(keys)-1)
        if act["name"] in ["caught","jump","slide","fly"]:keys=np.linspace(keys[0],keys[-1],6)
        for t in keys:
            examples.append(list(pose.pose(d,b,act,float(t)).values()))
    M=np.array(examples)[:,:,:3]
    W0=np.array([[w.get(k,0) for k in bones] for w in sc.W])
    W=W0.copy()
    P=np.c_[np.array(sc.P)*.001,np.ones(len(sc.P))]
    F=np.array([l for key,t,l,uv in groups])
    F=F[(W0[F].max(axis=2)<.99999).any(axis=1)]
    def length(x):return np.sqrt(np.sum(x*x,axis=-1)+1e-14)
    def measure(faces):
        a,c,d=P[faces,:3].transpose(1,0,2)
        return length(np.cross(c-a,d-a))
    def points(W):
        return ((W@M.reshape(len(M),len(bones),12)).reshape(len(M),-1,3,4)*P[None,:,None,:]).sum(axis=-1)
    area=measure(F)
    a,c,e=points(W)[:,F].transpose(2,0,1,3)
    ratio=length(np.cross(c-a,e-a))/area
    # active set confined to neighbourhoods of extreme compressions / stretching
    active=np.unique(F[(ratio.min(0)<.41)|(ratio.max(0)>2.65)])
    active=active[W0[active].max(axis=1)<.99999]
    f=F[np.isin(F,active).any(axis=1)]
    A0=measure(f)
    used,I=np.unique(f,return_inverse=True)
    I=I.reshape(f.shape)
    U=P[used];w0=W0[used];w=w0.copy()
    valid=(w0>0)&np.isin(used,active)[:,None]
    print('fitting',len(active),len(f),len(examples))
    # Cache per-bone endpoints only at affected vertices.
    mv=np.einsum('abci,vi->avbc',M,U)
    g=0;h=0
    E=np.unique(np.sort(np.vstack([I[:,[0,1]],I[:,[1,2]],I[:,[2,0]]]),axis=1),axis=0).T
    L0=length(U[E[0],:3]-U[E[1],:3])
    for step in range(88):
        p=np.einsum('ivbc,vb->ivc',mv,w)
        x,y,z=p[:,I].transpose(2,0,1,3)
        u=y-x;v=z-x;n=np.cross(u,v)
        ar=length(n)
        r=ar/A0
        # Area and edge barriers with a roomy neutral range for cloth.
        dr=np.minimum(0,r-.40)*np.maximum(1,(.28/np.maximum(r,.06))**2.4)+.027*np.maximum(0,r-2.6)
        dn=n*(dr/(A0*ar))[:,:,None]
        du=np.cross(v,dn);dv=np.cross(dn,u)
        dx=p[:,E[0]]-p[:,E[1]]
        l=length(dx);q=l/L0
        dl=.16*np.minimum(0,q-.54)+.012*np.maximum(0,q-1.9)
        de=dx*(dl/(l*L0))[:,:,None]
        DP=np.zeros((p.shape[1],p.shape[0],3))
        for i,vec in zip([*I.T,*E],[-du-dv,du,dv,de,-de]):np.add.at(DP,i,vec.transpose(1,0,2))
        dw=np.einsum('vic,ivbc->vb',DP,mv)+2.75*(w-w0)
        dw=np.where(valid,dw,0)
        dw-=valid*(dw.sum(1)/np.maximum(1,valid.sum(1)))[:,None]
        g=.8*g+.2*dw;h=.95*h+.05*dw**2
        w-=.007*(1-step/93)*g/(np.sqrt(h)+1e-7)
        w=np.maximum(0,np.minimum(w0+.125,np.maximum(w0-.125,w)))
        w/=w.sum(1,keepdims=True)
        if step in (0,87):print('pass',step,'min,max area scale',r.min(),r.max(),'small triangles',np.sum(r<.1),'max delta',abs(w-w0).max())
    for i,row,old in zip(used,w,w0):
        if abs(row-old).max()>1e-6:
            sc.W[i]={k:float(a) for k,a in zip(bones,row) if a>1.e-6}
