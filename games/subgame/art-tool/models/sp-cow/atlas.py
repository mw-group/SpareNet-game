import numpy as np
from math import pi
def pack(uv,groups):
    weights={'eye':1.72,'nose':1.42,'headF':1.12,'lips':1.33,'hat':1.28,'pom':1.18,'scarf':1.24,'end':1.22,'sole':.70,'cavity':.72,'tail':.83,'tongue':1.2,'under':.77}
    charts=[]
    for name in sorted(set(groups)):
        sel=np.flatnonzero(groups==name)
        pts=uv[sel].reshape(-1,2)
        pts=pts-pts.mean(0)
        q=min([pts@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]) for a in np.linspace(0,pi/2,50)],key=lambda q:np.prod(q.max(0)-q.min(0)))
        q-=q.min(0)
        q*=weights.get(name.split('.')[0],1)
        charts.append((q,sel))
    charts.sort(key=lambda k:-max(k[0].max(0)))
    def fit(scale):
        # bottom-left rectangle packing with complete free-rectangle splitting
        rects=[(0,0,1023,1023)]
        result=np.empty_like(uv)
        for pts,sel in charts:
            box=pts.max(0)*scale+9.0
            candidates=[]
            for fl,(w,h) in enumerate([box,box[::-1]]):
                for x,y,X,Y in rects:
                    if x+w<=X and y+h<=Y:candidates.append((min(X-x-w,Y-y-h),max(X-x-w,Y-y-h),y,x,w,h,fl))
            if not candidates:return
            _,_,y,x,w,h,fl=min(candidates)
            result[sel]=(((pts if not fl else np.column_stack([pts[:,1],pts[:,0].max()-pts[:,0]]))*scale+np.array([x+4.5,y+4.5])).reshape(-1,3,2))
            split=[]
            for l,b,r,u in rects:
                if l>=x+w or b>=y+h or r<=x or u<=y:split.append((l,b,r,u));continue
                if x>l+1:split.append((l,b,x,u))
                if y>b+1:split.append((l,b,r,y))
                if x+w<r-1:split.append((x+w,b,r,u))
                if y+h<u-1:split.append((l,y+h,r,u))
            rects=[(l,b,r,u) for l,b,r,u in set(split) if not any(a<=l and c<=b and e>=r and f>=u and (a,c,e,f)!=(l,b,r,u) for a,c,e,f in split)]
        return result
    top=1024/np.sqrt(sum(np.prod(p.max(0)) for p,_ in charts))
    for sc in np.arange(top,0,-7):
        res=fit(sc)
        if res is not None:return res
def coverage(uv):
    T=np.full((1024,1024),-1,np.int32)
    B=np.zeros((1024,1024,3),np.float32)
    errors=[]
    for i,tri in enumerate(uv):
        x0,y0=np.floor(tri.min(0)).astype(int);x1,y1=np.ceil(tri.max(0)).astype(int)
        b,c=tri[1:]-tri[0]
        y,x=np.ogrid[y0:y1,x0:x1];x=x+.5-tri[0,0];y=y+.5-tri[0,1]
        det=b[0]*c[1]-b[1]*c[0]
        if det<=0:errors.append(i)
        u=(x*c[1]-y*c[0])/det;v=(b[0]*y-b[1]*x)/det
        r,q=np.where((u>=0)&(v>=0)&(u+v<=1))
        if (T[y0+r,x0+q]>=0).any():errors.append(i)
        T[y0+r,x0+q]=i
        B[y0+r,x0+q]=np.stack([1-u[r,q]-v[r,q],u[r,q],v[r,q]],axis=1)
    print('ATLAS coverage',np.mean(T>=0),len(errors),'overlap or flips',errors[:10])
    return T,B
def dilation(rgb,mask):
    for _ in range(6):
        more=mask.copy()
        for axis,amount in [(1,1),(0,1),(1,-1),(0,-1)]:
            fringe=(~more)&np.roll(mask,amount,axis=axis)
            more|=fringe
            rgb[fringe]=np.roll(rgb,amount,axis=axis)[fringe]
        mask=more
    return rgb
