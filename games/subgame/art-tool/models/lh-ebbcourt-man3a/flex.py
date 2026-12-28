# Fit the weight ramp over the actual rotations of the rig.
import bpy, numpy as np
def dot(a,b):return (a*b).sum(-1,keepdims=True)
def size(a):return np.sqrt(dot(a,a)+1e-10)
def refine(form,used,mesh,obj,arm,action):
    sam=[('clap',9),('ready',11),('cheer',11),('cheer',6),('dive',11),('block',11),('pass',9),('serve',14),('run',5),('set',6),('spike',9),('glad',15),('dive',21),('spike',6),('dive',23),('dive',24),('pass',3),('glad',7),('cheer',22),('block',8),('set',13),('run',13),('serve',19),('cheer',9)]
    pose=[]
    for act,f in sam:
        action(act,f)
        pose.append({b.name:np.array(b.matrix @ b.bone.matrix_local.inverted()) for b in arm.pose.bones})
    arm.data.pose_position='REST'
    bpy.context.view_layer.update()
    P=np.array([v.co for v in mesh.vertices])
    T=np.array([p.vertices[:] for p in mesh.polygons])
    W=[form.W[k] for k in used]
    def run(region,A,B,lim):
        mask=np.array(region)
        ids=np.where(mask)[0]
        tris=T[mask[T].sum(-1)>0]
        vertices=np.unique(tris)
        # base weights and selected blend direction
        joints=[(A,B(i)) if m else ('chest','chest') for i,m in enumerate(mask)]
        w=np.array([W[i].get(b,0) if m else 0 for i,((a,b),m) in enumerate(zip(joints,mask))])
        for i in ids:
            a,b=joints[i]
            if set(W[i])-set((a,b)):
                mask[i]=False;w[i]=0
        w0=w.copy()
        high=(w0+lim).clip(0,1)
        low=(w0-lim).clip(0,1)
        high[~mask]=0;low[~mask]=0
        pos=np.zeros((len(P),len(pose),3));grad=pos.copy()
        for i in vertices:
            h=np.r_[P[i],1.]
            a,b=joints[i]
            for c,m in enumerate(pose):
                pos[i,c]=(sum(m[n]*q for n,q in W[i].items())@h)[:3]
                if mask[i]:grad[i,c]=((m[b]-m[a])@h)[:3]
        if A in ('chest','hips'):
            pos=pos[:,:14]
            grad=grad[:,:14]
        pos-=w0[:,None,None]*grad
        e={};adj=[]
        for i,(u,v,r) in enumerate(tris):
            for p,q in [(u,v),(v,r),(r,u)]:
                if (q,p) in e:adj.append((i,e[(q,p)]))
                e[p,q]=i
        j,k=np.array(adj).T
        m,n=np.array([(a,b) for a,b in e if a<b or (b,a) not in e]).T
        E=size(P[m]-P[n])[:,None,:]
        a,b,c=tris.T
        area=size(np.cross(P[b]-P[a],P[c]-P[a]))[:,None,:]
        def add(indices,data):
            return np.bincount(indices,weights=data.sum((1,2)),minlength=len(P))
        first=second=0
        for it in range(150):
            # continuation increases the amount of rotation being fitted
            amount=min(1.,.68+it/150)
            X=((1-amount)*P[:,None,:]+amount*(pos+grad*w[:,None,None]))
            G=grad*amount
            d=X[m]-X[n]
            L=size(d)
            # robust elastic springs
            DER=(L-E)/(E+.022)**2*d/L
            der=add(m,dot(DER,G[m]))-add(n,dot(DER,G[n]))
            ab=X[b]-X[a];ac=X[c]-X[a]
            U=np.cross(ab,ac)
            S=size(U)
            N=U/S
            # angular smoothness and area preservation
            DOT=dot(N[j],N[k])
            scale=.13+np.maximum(.36-DOT,0)*3.6
            dN=np.zeros_like(N)
            np.add.at(dN,j,-scale*N[k]);np.add.at(dN,k,-scale*N[j])
            dU=(dN-N*dot(dN,N))/S
            ratio=S/area
            dU+=N*(.20*(ratio-1)+np.minimum(0,ratio-.52)*7.0)/area
            db=np.cross(ac,dU);dc=np.cross(dU,ab)
            der+=add(b,dot(db,G[b]))+add(c,dot(dc,G[c]))-add(a,dot(db+dc,G[a]))
            der/=pos.shape[1]
            der+=(w-w0)*2.8
            first=.88*first+.12*der
            second=.97*second+.03*der**2
            w=np.clip(w-.011*(1-.94*it/150)*first/(np.sqrt(second)+.00001),low,high)
        print('flex',A,len(ids),round(abs(w-w0).max(),3),'min',np.round(ratio.min(),3),'normals',round(DOT.min(),2),'inversions',int((DOT<0).sum()))
        for i in np.where(mask)[0]:
            a,b=joints[i]
            W[i]={k:q for k,q in [(a,1-w[i]),(b,w[i])] if q>1e-7}
    x,y,z=P.T*1000
    run((abs(x)>104)&(z>1115)&(z<1317),'chest',lambda i:'arm'+form.side(x[i]),.28)
    run((abs(x)<225)&(z>550)&(z<817)&(abs(x)>1),'hips',lambda i:'leg'+form.side(x[i]),.27)
    for side,sign in [('R',1),('L',-1)]:
        run((x*sign>0)&(x*sign<219)&(z>320)&(z<560),'leg'+side,lambda i:'shin'+side,.25)
    for g in obj.vertex_groups:g.remove(list(range(len(P))))
    for i,w in enumerate(W):
        for n,weight in w.items():obj.vertex_groups[n].add([i],weight,'REPLACE')
    bpy.context.view_layer.update()
