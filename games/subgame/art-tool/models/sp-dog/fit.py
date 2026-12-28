"""Relax skin weights by measuring strain on sampled poses of the imported skeleton."""
import numpy as np
from playback import loadmoves,read
def fit(m,iters=85):
    loadmoves(m)
    doc,_=read('refs/sp-moves.glb')
    names=[doc['nodes'][n]['name'] for n in doc['skins'][0]['joints']]
    # each vertex has a fixed palette of up to four nearby links
    tg=[set() for p in m.pos]
    for f,k in zip(m.tris,m.keys):
        for i in f:tg[i].add(k.split('.')[0])
    avail=[];stiff=[];ws=[]
    for i,(w,t,p) in enumerate(zip(m.weights,tg,m.pos)):
        x,y,z=p;s='.L' if x>0 else '.R'
        extra=[];a=1
        if t&{'leg','foot','ankle'}:
            extra=['hips','leg1'+s,'foot'+s,'leg2'+s];a=1.25 if z<40 else .48
            if 'toe'+s in w:extra=['foot'+s,'leg1'+s,'leg2'+s]
        elif t&{'body'} and z<403:
            extra=['hips','spine','leg1'+s,'foot'+s];a=.4
        elif t&{'arm','socket','thumb'}:
            if z>411:extra=['shoulder'+s,'arm1'+s,'arm2'+s,'chest'];a=.72
            elif z>334:extra=['arm2'+s,'hand'+s,'arm1'+s,'fingers'+s];a=1.23
            else:extra=['hand'+s,'fingers'+s,'arm2'+s];a=1.05
        elif t&{'keeper','scarf','streamer','leather','throat'}:
            extra=['chest','neck','head'];a=.39
        elif t&{'tail'}:
            extra=['hips','tail1','tail2'];a=.9
        else:a=8
        palette=list(dict.fromkeys(list(w)+extra))[:4]
        avail.append([names.index(k) for k in palette]+[-1]*(4-len(palette)))
        ws.append([w.get(k,0.)/sum(w.values()) for k in palette]+[0]*(4-len(palette)))
        stiff.append(a)
    stiffness=np.array(stiff,dtype='f')
    pal=np.array(avail)
    base=np.array(ws,dtype='f')
    weights=base.copy()
    # Strain along and across the edges, measured in the local blended bone frames
    edges=np.unique(np.sort(np.vstack([m.tris[:,[i,(i+1)%3]] for i in range(3)]),axis=1),axis=0)
    edges=edges[np.min(stiffness[edges],axis=1)<5]
    i,j=edges.T
    e=m.pos[j]-m.pos[i];length=np.maximum(12,np.linalg.norm(e,axis=1))
    sel=np.unique(edges)
    mats=np.concatenate([frames[::max(2,len(frames)//6)] for name,frames in m.actions.items() if name not in ('carry-run','up-front','glad-2')])
    # Compute only affected vertices
    A=mats[:,:,:3].astype('f')
    B=np.einsum('tkij,nj->ntki',A,m.rest.astype('f'))[np.arange(len(base))[:,None],:,pal].transpose(0,2,1,3).copy()
    B-=B[:,:,0:1].copy()
    motion=np.einsum('ntkj,nk->ntj',B,base)
    d0=np.einsum('ntij,nj->nti', (m.w[j]+m.w[i]).astype('f').dot(A.transpose(1,0,2,3).reshape(len(names),-1)).reshape(len(edges),-1,3,4),np.column_stack([e*.5,np.zeros(len(i))]).astype('f'))
    norm=d0/(np.linalg.norm(d0,axis=2,keepdims=True)+1e-6)
    glob=np.einsum('ntij,nj->nti',m.w.astype('f').dot(A.transpose(1,0,2,3).reshape(len(names),-1)).reshape(len(base),-1,3,4),m.rest.astype('f'))
    start=glob[j]-glob[i]
    scale=(1/(length**2+12**2)).astype('f')[:,None,None]
    # Cross-sections under large twists need an additional volume constraint.
    # Get the ordered loops from the UV strips to link their opposite points.
    rings={}
    for tri,uv,key in zip(m.tris,m.local,m.keys):
        if key.split('.')[0] not in ('arm','leg','foot'):continue
        for vert,(u,v) in zip(tri,uv):
            rings.setdefault((key,v),{})[round(u%1,4)]=vert
    chords=[]
    for (key,t),ring in rings.items():
        k=key.split('.')[0]
        if (k=='arm' and t>=.69) or (k=='foot' and t>=.78):continue
        for u,v in ring.items():
            if u<.5 and round(u+.5,4) in ring:
                chords.append((v,ring[round(u+.5,4)],.70 if k=='arm' else .62))
    qa,qb,frac=np.array(chords).T
    qa=qa.astype(int);qb=qb.astype(int)
    size=np.linalg.norm(m.pos[qa]-m.pos[qb],axis=1).astype('f')
    dist0=glob[qb]-glob[qa]
    mom=np.zeros_like(weights);g2=mom.copy()
    for r in range(iters):
        diff=weights-base
        change=np.einsum('ntkj,nk->ntj',B,diff)
        strain=start+change[j]-change[i]
        axial=np.einsum('nti,nti->nt',strain,norm)
        compress=np.minimum(0,axial-.56*length.astype('f')[:,None])
        v=((strain-d0)+18*compress[:,:,None]*norm)*scale
        grad=np.zeros((len(base),len(mats),3),dtype='f')
        np.add.at(grad,j,v);np.add.at(grad,i,-v)
        cur=dist0+change[qb]-change[qa]
        mag=np.linalg.norm(cur,axis=2)+1.e-5
        force=cur*(np.minimum(0,mag-size[:,None]*frac[:,None])/mag/size[:,None]**2*760)[:,:,None]
        np.add.at(grad,qb,force)
        np.add.at(grad,qa,-force)
        g=np.einsum('nti,ntki->nk',grad,B)/len(mats)+diff*(stiffness[:,None]*13)
        if r in [19,51]:
            from contact import constraints
            contactframes,normals,first,second,goal=constraints((glob+change).transpose(1,0,2),tg,m.pos)
            print('contacts',len(first),np.percentile(goal,[50,95,100]))
            left=np.einsum('nki,ni->nk',B[first,contactframes],normals)
            right=np.einsum('nki,ni->nk',B[second,contactframes],normals)
            goal+=np.sum(diff[second]*right-diff[first]*left,axis=1)
        if r>=19:
            correction=np.maximum(0,goal-np.sum(diff[second]*right-diff[first]*left,axis=1))[:,None]
            correction*=.0011
            np.add.at(g,first,left*correction)
            np.add.at(g,second,-right*correction)
        g-=np.sum(g*weights,axis=1,keepdims=True)
        mom=.86*mom+.14*g;g2=.94*g2+.06*g*g
        weights-=.012*(1-.88*(r/iters)**2)*mom/(np.sqrt(g2)+1e-5)
        weights[(weights<0)|(pal<0)|(stiffness[:,None]>5)]=0
        weights[stiffness>5]=base[stiffness>5]
        weights/=np.maximum(1e-5,np.sum(weights,axis=1)[:,None])
        if r%40==0:print('fitting',r,round(float((compress<-8).sum()/len(mats)),1))
    for i in sel:
        if stiffness[i]>5:continue
        w={names[j]:float(a) for j,a in zip(pal[i],weights[i]) if a>.001}
        m.weights[i]=w
