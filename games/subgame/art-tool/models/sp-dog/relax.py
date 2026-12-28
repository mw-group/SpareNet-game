"""Use the shared skeleton as-is. Adjust local weights to reduce the largest measured contacts."""
import numpy as np
import json
from playback import read,loadmoves
def relax(m):
    loadmoves(m)
    doc,_=read('refs/sp-moves.glb')
    names=np.array([doc['nodes'][j]['name'] for j in doc['skins'][0]['joints']])
    desired=np.zeros_like(m.w)
    active=np.zeros(len(m.w),bool)
    for key,f in zip(m.keys,m.tris):
        if key.split('.')[0] not in ['arm','thumb','socket','tail','leg','foot','ankle','body']:continue
        active[f]=True
    for i,x in enumerate(m.pos):
        if not active[i]:continue
        s='.L' if x[0]>0 else '.R'
        ws=m.weights[i]
        if 'thumb'+s in ws or 'hand'+s in ws or 'fingers'+s in ws:
            add=['hand'+s,'arm1'+s,'arm2'+s,'shoulder'+s]
        elif 'tail1' in ws or 'tail2' in ws:add=['hips','tail1','tail2']
        elif 'leg1'+s in ws or x[2]<200:add=['hips','leg1'+s,'foot'+s,'leg2'+s]
        else:add=[]
        for b in list(dict.fromkeys(list(ws)+add))[:4]:
            desired[i,np.where(names==b)[0][0]]=1
    palette=np.argsort(-desired,axis=1)[:,:4]
    row=np.arange(len(palette))[:,None]
    free=desired[row,palette]>0
    original=m.w[row,palette];w=original.copy()
    sel=np.concatenate([a[::max(2,len(a)//3)] for a in m.actions.values()])[:,:,:3,:]
    A=np.einsum('tkij,nj->ntki',sel,m.rest)[row,:,palette].transpose(0,2,1,3)
    A-=np.einsum('ntki,nk->nti',A,original)[:,:,None,:]
    A[~active]=0
    edges=np.unique(np.sort(np.vstack([m.tris[:,[k,(k+1)%3]] for k in range(3)]),1),axis=0)
    i,j=edges[active[edges].any(1)].T
    scale=32**2/(np.sum((m.pos[i]-m.pos[j])**2,axis=1)+200)
    # Linearize separation between a penetrating vertex and the patch it approaches.
    z=json.load(open('tmp/depth.json'))
    faces=np.array([[v,*m.tris[f]] for act,k,v,f,n,d in z])
    normal=np.array([n for act,k,v,f,n,d in z])
    dep=np.array([d for act,k,v,f,n,d in z])
    frame=np.array([m.actions[act][k,:,:, :] for act,k,v,f,n,d in z])
    projected=np.einsum('nbij,ni->nbj',frame[:,:,:3,:],normal)
    coeff=np.einsum('nqkj,nqj->nqk',projected[np.arange(len(faces))[:,None,None],palette[faces]],m.rest[faces])
    coeff-=np.sum(coeff*original[faces],axis=2,keepdims=True)
    coeff*=np.array([1,-1/3,-1/3,-1/3])[None,:,None]
    mom=g2=0
    for r in range(52):
        dw=w-original
        residual=np.maximum(0,dep-13-np.sum(dw[faces]*coeff,axis=(1,2)))
        shift=np.einsum('ntki,nk->nti',A,dw)
        strain=(shift[j]-shift[i])*scale[:,None,None]
        grad=.35*shift
        np.add.at(grad,j,strain);np.add.at(grad,i,-strain)
        g=np.einsum('ntki,nti->nk',A,grad)/len(sel)+dw*360
        np.add.at(g,faces,-.51*residual[:,None,None]*coeff)
        g-=np.sum(w*g,axis=1,keepdims=True)
        mom=.81*mom+.19*g;g2=.95*g2+.05*g*g
        w-=.0034*mom/(np.sqrt(g2)+1e-6)*(1-.9*(r/52)**2)
        w[~free]=0;w=np.maximum(w,0)
        w/=np.maximum(np.sum(w,axis=1,keepdims=True),.00001)
    print('residual depth estimate',np.sum(dep>20),np.sum(residual>7),'rms change',np.mean(np.linalg.norm(shift,axis=2)))
    for i in np.where(active)[0]:
        m.weights[i]={str(names[b]):float(val) for b,val in zip(palette[i],w[i]) if val>.001}
