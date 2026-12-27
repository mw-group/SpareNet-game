"""Bake short-range cloth occlusion, then feather continuous washes at chart cuts."""
import numpy as np
from shape import *
def normalized(rows):
    return rows/np.maximum(1e-8,np.linalg.norm(rows,axis=-1,keepdims=True))
def light(m):
    A,B,C=m.P[m.T].transpose(1,0,2)
    centr=(A+B+C)/3
    crosses=np.cross(B-A,C-A)
    surface=.5*np.linalg.norm(crosses,axis=1)
    N=normalized(crosses)
    norm=np.zeros_like(m.P)
    for f in m.T.T:np.add.at(norm,f,N)
    norm=normalized(norm)
    V=[]
    # Sum the solid angles of short-range occluders, using a radial falloff
    for i,(p,n) in enumerate(zip(m.P,norm)):
        D=centr-p
        dist2=np.sum(D*D,axis=1)
        near=(dist2<.36**2)&(np.min(abs(m.T-i),axis=1)!=0)
        d=dist2[near]
        w=normalized(D[near])
        dot=np.maximum(0,(w*n).sum(1))
        h=np.maximum(0,-(N[near]*w).sum(1))
        scale=surface[near]
        shadow=np.sum(dot*h*scale/(d*pi+scale)*np.maximum(0,1-np.sqrt(d)/.36))
        V.append(np.clip(shadow,0,.72))
    return np.array(V)
def bake(canvas,m):
    a=canvas.astype(float)
    ao=light(m)
    cache=defaultdict(list)
    shadow=np.zeros_like(a)
    used=np.zeros_like(a)
    for i,(f,uv) in enumerate(zip(m.T,m.U)):
        for j in range(3):
            edge=(f[j-1],f[j])
            if min(edge)==edge[0]:cache[edge].append((uv[j-1],uv[j],m.tags[i]))
            else:cache[edge[::-1]].append((uv[j],uv[j-1],m.tags[i]))
        # Extrapolate a thin skirt of the bake past the edge of each chart
        x0,y0=np.floor(uv.min(0)-3).astype(int)
        x1,y1=np.ceil(uv.max(0)+3).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        w1,w2=np.linalg.inv((uv[:2]-uv[2]).T)@np.vstack([x.ravel()+.5-uv[2,0],y.ravel()+.5-uv[2,1]])
        w=np.column_stack([w1,w2,1-w1-w2])
        q=w.min(1).reshape(y.shape)
        val=np.clip(w,0.,1.)
        k=val@ao[f]/val.sum(1)
        valid=1/(1+np.minimum(q*130,0)**2)
        where=valid>used[y,x]
        used[y[where],x[where]]=valid[where]
        shadow[y[where],x[where]]=k.reshape(y.shape)[where]
    a*=1-.77*shadow
    ref=a.copy()
    # Warp smooth shared values into the border of both charts
    diff=np.zeros_like(a);mask=np.zeros_like(a)
    for (i,j),e in cache.items():
        if len(e)!=2:continue
        (p,q,g),(r,s,h)=e
        if np.linalg.norm(p-r)<1e-4:continue
        if not (g in ('L','R','robe','ferrule') and h in ('L','R','robe','ferrule')):continue
        for l,b,at,bt,k in ((p,q,r,s,g),(r,s,p,q,h)):
            d=b-l
            width=11 if g!=h else 6
            x0,y0=np.maximum(0,(np.minimum(l,b)-width).astype(int))
            x1,y1=np.minimum(1024,(np.maximum(l,b)+width+1).astype(int))
            y,x=np.mgrid[y0:y1,x0:x1];u=x+.5-l[0];v=y+.5-l[1]
            t=np.clip((u*d[0]+v*d[1])/(d@d),0,1)
            dist=np.hypot(u-t*d[0],v-t*d[1])
            t=t[...,None]
            coords=np.floor(at+(bt-at)*t).astype(int)
            alt=ref[coords[:,:,1],coords[:,:,0]]
            wt=np.maximum(0,1-dist/width)**1.8
            diff[y,x]+=wt*(alt-ref[y,x])*.51
            mask[y,x]+=wt
    return np.clip(a+diff/np.maximum(1,mask),7,254).astype('uint8')
