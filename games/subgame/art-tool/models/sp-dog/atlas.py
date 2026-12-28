import numpy as np
from math import ceil
def layout(charts):
    def attempt(scale):
        free=[(0,0,1024,1024)]
        boxes={}
        for key,(w,h) in sorted(charts.items(),key=lambda r:-max(r[1])):
            w,h=ceil(scale*w)+11,ceil(scale*h)+11
            candidates=[((min(a-W,b-H),max(a-W,b-H),y,x),x,y,W,H,turn) for x,y,a,b in free for W,H,turn in [(w,h,False),(h,w,True)] if W<=a and H<=b]
            if not candidates:return None
            _,x,y,W,H,turn=min(candidates)
            boxes[key]=(x+5.5,y+5.5,W-11,H-11,turn)
            next=[]
            for i,j,a,b in free:
                if x+W<=i or i+a<=x or y+H<=j or j+b<=y:next.append((i,j,a,b));continue
                if x>i:next.append((i,j,x-i,b))
                if y>j:next.append((i,j,a,y-j))
                if x+W<i+a:next.append((x+W,j,i+a-x-W,b))
                if y+H<j+b:next.append((i,y+H,a,j+b-y-H))
            free=[(i,j,a,b) for i,j,a,b in set(next) if not any(i>=k and j>=l and i+a<=k+c and j+b<=l+d and c*d>a*b for k,l,c,d in next)]
        return boxes
    for s in np.arange(1.25,.7,-.005):
        boxes=attempt(s)
        if boxes:
            print('atlas',round(s,3),sum(w*h for x,y,w,h,t in boxes.values())/1024**2)
            return boxes
    raise ValueError
def pack(boxes,key,uv):
    x,y,w,h,t=boxes[key]
    if t:uv=uv[...,::-1]
    return (uv*[w,h]+[x,y])/1024
def raster(xy,N):
    # Generate fragment barycentrics using batches of triangle bounds
    a,b,c=xy.transpose(1,0,2)
    lo=np.maximum(0,np.ceil(xy.min(axis=1)-.5)).astype(int)
    hi=np.minimum(N,np.floor(xy.max(axis=1)+.5)).astype(int)
    size=np.maximum(0,hi-lo)
    counts=size[:,0]*size[:,1]
    idx=np.repeat(np.arange(len(a)),counts)
    off=np.arange(len(idx))-np.repeat(np.cumsum(counts)-counts,counts)
    x=lo[idx,0]+off%size[idx,0];y=lo[idx,1]+off//size[idx,0]
    d,e=b-a,c-a
    det=d[:,0]*e[:,1]-d[:,1]*e[:,0];det=np.where(abs(det)<1e-9,1e-12,det)
    X=x+.5-a[idx,0];Y=y+.5-a[idx,1]
    B=(X*e[idx,1]-Y*e[idx,0])/det[idx]; C=(Y*d[idx,0]-X*d[idx,1])/det[idx]
    mask=(B>=-1e-7)&(C>=-1e-7)&(B+C<=1.0000001)
    return idx[mask],x[mask],y[mask],np.stack([1-B-C,B,C],1)[mask]
def bake(m,paint,ss=1):
    N=1024*ss
    atlas=np.zeros((N,N,3),np.float32)
    mask=np.zeros((N,N),bool)
    for key in m.charts:
        sel=m.keys==key
        f=m.tris[sel]
        t,x,y,b=raster(m.tc[sel]*N,N)
        def get(a):return np.einsum('ij,ijk->ik',b,a[t])
        p=get(m.pos[f]);n=get(m.n[f]);n/=np.linalg.norm(n,axis=1)[:,None]+1.e-12
        uv=get(m.local[sel]);ao=get(m.occl[f])
        rgb=paint(key,p.T,n.T,uv.T,ao.T)
        atlas[y,x]=np.clip(rgb,1,255)
        mask[y,x]=1
    print('coverage',mask.mean())
    if ss>1:
        mask=mask.reshape(1024,ss,1024,ss).sum((1,3))
        atlas=atlas.reshape(1024,ss,1024,ss,3).sum((1,3))/np.maximum(1,mask[:,:,None])
        mask=mask>0
    # grow the edge colors before JPEG compression and mipmapping
    for i in range(12):
        dmask=mask.copy()
        for dy,dx in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:
            fill=np.roll(mask,(dy,dx),axis=(0,1))&~dmask
            y,x=np.where(fill)
            atlas[y,x]=atlas[(y-dy)%1024,(x-dx)%1024]
            dmask[fill]=1
        mask=dmask
    atlas[~mask]=[160,90,51]
    return atlas.astype(np.float32)
