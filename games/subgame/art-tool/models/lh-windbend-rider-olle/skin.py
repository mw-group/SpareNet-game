"""Constrained relaxation of the skin weights in the original animated poses."""
import bpy, numpy as np
from form import F,V,W
import poses
def condition(sc,rig):
    bones=[p.name for p in rig.pose.bones]
    deforms=[]
    for name,frames in [('stunt',[4,5,6,7,8,9,11,13,17,18,19,20,21]),('fall',range(1,52)),('lean',[1,12,22,27,31]),('air',[0]),('wait',[0,14,35]),('cheer',[1,14,23])]:
        for f in frames:
            poses.setpose(sc,rig,name,f*1.25)
            deforms.append([np.array(p.matrix@p.bone.matrix_local.inverted())[:3,:] for p in rig.pose.bones])
    rig.data.pose_position='REST'
    deforms=np.array(deforms,dtype='f')
    # Each vertex moves on the convex hull of its supporting joints.
    p=np.array(V,dtype='f')*.001
    jj=np.zeros((len(V),4),int)
    w=np.zeros((len(V),4),'f')
    for i,weights in enumerate(W):
        for k,(bone,a) in enumerate(weights.items()):
            jj[i,k]=bones.index(bone)
            w[i,k]=a
    ii=np.array([f for (name,_),f,uv in F if name in ('suit','arms','legs','neck')])
    valid=w>0
    ii=ii[(valid.sum(axis=1)[ii].max(axis=1)>1)]
    orig=w.copy()
    x=np.concatenate((p,np.ones((len(p),1),'f')),axis=1)
    supports=np.einsum('snkij,nj->snki',deforms[:,jj],x)
    deriv=(supports-supports[:,:,0:1])*valid[None,:,:,None]
    a,b,c=p[ii].transpose(1,0,2)
    r=np.cross(b-a,c-a)
    norm=np.linalg.norm(r,axis=-1)
    r/=norm[:,None]
    # Target normal frame per triangle, transported through the motion
    rot=np.einsum('snkij,nk->snij',deforms[:,jj,:,:3],w)
    guide=np.einsum('sfij,fj->sfi',rot[:,ii].mean(axis=2),r)
    guide/=np.maximum(1.e-5,np.linalg.norm(guide,axis=-1,keepdims=True))
    guide/=norm[None,:,None]
    def grad():
        posed=np.einsum('snki,nk->sni',supports,w)
        a,b,c=posed[:,ii].transpose(2,0,1,3)
        area=(np.cross(b-a,c-a)*guide).sum(axis=-1)
        # correct only triangles in trouble, keep the existing skin elsewhere
        u,v=np.where((area<.42)|(area>2.08))
        q=area[u,v];err=np.clip(q,.42,2.08)-q
        if it in (0,49,139):print('skin',it,len(err),area.min(),area.max(),(area<0).sum())
        if not len(err):return np.zeros_like(w)
        tri=ii[v]
        corners=posed[u[:,None],tri]
        jac=np.cross(corners[:,[1,2,0]]-corners[:,[2,0,1]],guide[u,v,None])
        dw=np.einsum('fvi,fvki->fvk',jac,deriv[u[:,None],tri])
        dw-=valid[tri]*dw.sum(axis=2,keepdims=True)/valid[tri].sum(axis=2,keepdims=True)
        dw*= (err/(.08+(dw*dw).sum(axis=(1,2))))[:,None,None]
        g=np.zeros_like(w)
        np.add.at(g,tri,dw)
        return g/np.maximum(1,np.bincount(tri.ravel(),minlength=len(V)))[:,None]
    for it in range(140):
        d=grad()
        w+=np.clip(d*1.45,-.025,.025)+.003*(orig-w)
        w=np.clip(w,0,1)*valid
        w/=w.sum(axis=1,keepdims=True)
    # Refine the actual area ratios in the hardest frames. These constraints
    # remain well defined even when the original triangle turns edge-on.
    base=w.copy()
    for iteration in range(100):
        posed=np.einsum('snki,nk->sni',supports,w)
        a,b,c=posed[:,ii].transpose(2,0,1,3)
        cross=np.cross(b-a,c-a)
        length=np.linalg.norm(cross,axis=-1)
        ratio=length/norm
        u,v=np.where((ratio<.24)|(ratio>2.85))
        if iteration%40==0:print('shape',iteration,ratio.min(),ratio.max())
        if not len(u):break
        tri=ii[v]
        corners=posed[u[:,None],tri]
        d=cross[u,v]/np.maximum(1.e-12,length[u,v,None]*norm[v,None])
        jac=np.cross(corners[:,[1,2,0]]-corners[:,[2,0,1]],d[:,None])
        dw=np.einsum('fvi,fvki->fvk',jac,deriv[u[:,None],tri])
        dw-=valid[tri]*dw.sum(axis=2,keepdims=True)/valid[tri].sum(axis=2,keepdims=True)
        err=np.clip(ratio[u,v],.24,2.85)-ratio[u,v]
        dw*= (err/(.03+(dw*dw).sum(axis=(1,2))))[:,None,None]
        dw*=np.maximum(.01,abs(err))[:,None,None]
        delta=np.zeros_like(w)
        np.add.at(delta,tri,dw)
        w+=np.clip(1.45*delta/np.maximum(.04,np.bincount(tri.ravel(),weights=np.repeat(np.maximum(.01,abs(err)),3),minlength=len(V)))[:,None],-.02,.02)+.005*(base-w)
        w=np.clip(w,0,1)*valid
        w/=w.sum(axis=1,keepdims=True)
    # Search the one-ring of residual extreme compressions for a better split.
    # This catches the inside of the elbows during the rapid tumble.
    for step in range(8):
        posed=np.einsum('snki,nk->sni',supports,w)
        a,b,c=posed[:,ii].transpose(2,0,1,3)
        ratio=np.linalg.norm(np.cross(b-a,c-a),axis=2)/norm
        affected=np.flatnonzero(ratio.min(axis=0)<.179)
        if not len(affected):break
        for j in np.unique(ii[affected]):
            k=valid[j].sum()
            if k<2:continue
            mask=np.flatnonzero((ii==j).any(1))
            tri=ii[mask]
            r=(tri==j).argmax(axis=1)
            gid=np.arange(len(r))
            p0=posed[:,tri[gid,(r+1)%3]]
            p1=posed[:,tri[gid,(r+2)%3]]
            for ci in range(1,k):
                ws=np.repeat(w[j][None,:],33,axis=0)
                ds=np.linspace(-min(.155,w[j,0]),min(w[j,ci],.155),33)
                ds[0]=0;ws[:,0]+=ds;ws[:,ci]-=ds
                q=np.einsum('ski,ck->csi',supports[:,j],ws)
                ar=np.linalg.norm(np.cross((p1-p0)[None],q[:,:,None]-p0[None]),axis=3)/norm[mask]
                score=np.minimum(.205,ar.min(axis=(1,2)))-np.maximum(0,ar.max(axis=(1,2))-2.9)-.045*abs(ds)
                w[j]=ws[np.argmax(score)]
                posed[:,j]=np.einsum('ski,k->si',supports[:,j],w[j])
    for i in range(len(w)):
        q={bones[b]:float(a) for b,a in zip(jj[i],w[i]) if a>.0001}
        W[i]={b:a/sum(q.values()) for b,a in q.items()}
