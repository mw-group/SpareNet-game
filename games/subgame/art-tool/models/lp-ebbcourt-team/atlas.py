"""Optional batched version. Keep all chart seams, pack each chart rigidly
with room for a four-pixel dilation on every edge, and resample its surface."""
from source import Glb,path_a,shells,np,Path
from paint import jersey_charts,trunk_charts,band_charts,bleed
SIZE=1024
PAD=4
def importance(i,j):
    if j==[0,0,0,0,2,0][i]:
        return [1.24,1.30,1.25,1.29,1.32,1.31][i]
    if j in jersey_charts[i]: return 1.17
    if j in trunk_charts[i]: return .99 if j in [[10,11],[2,3],[1,2],[1],[11,12],[12,13]][i] else .81
    if j in band_charts[i]: return .73
    if j in [[21,41],[7,8],[],[],[0],[]][i]: return 1.
    return .73
def orient(uv):
    # Minimum-area enclosing rectangle. Angles near 0 are preferred so that
    # we can keep horizontal and vertical seams pixel aligned.
    best=None
    for ang in np.arange(0,90,1):
        c,s=np.cos(np.radians(ang)),np.sin(np.radians(ang))
        m=np.array([[c,s],[-s,c]])
        a=uv@m
        w,h=np.ptp(a,axis=0)
        score=w*h*(1.0 if ang==0 else 1.05)
        if best is None or score<best[0]:
            best=score,m
    return best[1]

def sizes(data,k):
    return [tuple(np.maximum(2,np.ceil(item[3]*k*item[4]).astype(int)).tolist()) for item in data]

def pack(dim,order,metric):
    # maximal free rectangles in the half-open range [x0,x1) x [y0,y1)
    free=[(0,0,SIZE,SIZE)]
    used={}
    for j in order:
        w,h=dim[j]
        w+=2*PAD;h+=2*PAD
        best=None
        for x,y,x1,y1 in free:
            for W,H,turn in ((w,h,0),(h,w,1)):
                dx=x1-x-W;dy=y1-y-H
                if dx<0 or dy<0:continue
                cost=(min(dx,dy),max(dx,dy)) if metric==0 else (dx*dy+dx*H+dy*W,min(dx,dy))
                cand=(cost,y+H,x,y,W,H,turn)
                if best is None or cand<best: best=cand
        if best is None:return None
        _,_,x,y,w,h,turn=best
        used[j]=(x+PAD,y+PAD,turn)
        r=x+w;b=y+h
        carry=[];new=[]
        for l0,t0,r0,b0 in free:
            if x>=r0 or y>=b0 or r<=l0 or b<=t0:
                carry.append((l0,t0,r0,b0))
                continue
            if x>l0:new.append((l0,t0,x,b0))
            if y>t0:new.append((l0,t0,r0,y))
            if r<r0:new.append((r,t0,r0,b0))
            if b<b0:new.append((l0,b,r0,b0))
        for rect in sorted(set(new)):
            l0,t0,r0,b0=rect
            if r0-l0<2*PAD+2 or b0-t0<2*PAD+2:continue
            if any(L<=l0 and R>=r0 and T<=t0 and B>=b0 for L,T,R,B in carry):continue
            carry.append(rect)
        free=carry
    return used

def layout():
    data=[]
    for i in range(6):
        a=Glb(path_a(i))
        for j,indices in enumerate(shells(a)):
            uv=a.arr('TEXCOORD_0')[indices].astype(float)*SIZE
            M=orient(uv)
            span=np.ptp(uv@M,axis=0)
            data.append((i,j,M,span,importance(i,j),indices,uv))
    for scale in np.arange(.46,.15,-.002):
        dim=sizes(data,scale)
        fraction=sum((w+2*PAD)*(h+2*PAD) for w,h in dim)/(SIZE*SIZE)
        if fraction>.988:continue
        for key,metric in [(lambda w,h:max(w,h),0),(lambda w,h:w*h,0),(lambda w,h:w+h,0),(lambda w,h:w*h,1)]:
            order=sorted(range(len(dim)),key=lambda j:key(*dim[j]),reverse=True)
            placed=pack(dim,order,metric)
            if placed:
                print('Packed',len(data),'charts at',round(scale,3),'rectangle coverage',round(100*fraction,2),flush=True)
                for idx,(i,j,M,span,imp,indices,uv) in enumerate(data):
                    x,y,turn=placed[idx]
                    w,h=dim[idx]
                    if turn:
                        w,h=h,w
                        M=M@np.array([[0.,-1.],[1.,0.]])
                    size=np.array([w,h])
                    coeff=size/np.ptp(uv@M,axis=0)
                    trans=M*coeff[None,:]
                    bias=np.array([x,y])-(uv@trans).min(0)
                    yield i,j,indices,uv,trans,bias,(x,y,w,h)
                return
    raise RuntimeError('Chart pack failed')

def sample(uv):
    U,V=uv.T
    a=np.clip(np.floor(U-.5).astype(int),0,SIZE-2)
    b=np.clip(np.floor(V-.5).astype(int),0,SIZE-2)
    return a,b,np.clip(U-.5-a,0,1),np.clip(V-.5-b,0,1)

def shared(work):
    packed=np.full((SIZE,SIZE,3),[54,39,53],np.float32)
    occupied=np.zeros((SIZE,SIZE),bool)
    uvout=[]
    count=0;part=None
    for i,j,indices,uv,trans,bias,(x,y,w,h) in layout():
        if i!=part:
            dat=np.load(work/f'parts{i}.npz')
            im=dat['paint']
            lab=dat['labels']
            part=i
            uvout.append(np.full_like(Glb(path_a(i)).arr('TEXCOORD_0'),np.nan))
        uvout[i][indices]=(uv@trans+bias)/SIZE
        assert not occupied[y-PAD:y+h+PAD,x-PAD:x+w+PAD].any()
        occupied[y-PAD:y+h+PAD,x-PAD:x+w+PAD]=True
        V,U=np.mgrid[y:y+h,x:x+w]
        inv=np.linalg.inv(trans)
        src=(np.stack([U.ravel(),V.ravel()],axis=1)+.5-bias)@inv
        # 25 taps with coverage weighting so unrelated surface data outside
        # a cut cannot leak into the filter. Treat the image as painted sRGB.
        total=np.zeros((len(src),3))
        weight=np.zeros(len(src))
        for xx in np.arange(-2,3)*.2:
            for yy in np.arange(-2,3)*.2:
                q=src+np.array([xx,yy])@inv
                a,b,dx,dy=sample(q)
                for u,v,frac in ((a,b,(1-dx)*(1-dy)),(a+1,b,dx*(1-dy)),(a,b+1,(1-dx)*dy),(a+1,b+1,dx*dy)):
                    f=frac*(lab[v,u]==j)
                    total+=im[v,u]*f[:,None]
                    weight+=f
        mask=weight>.15
        if not mask.any():
            raise RuntimeError(f'Empty chart {i}, {j}')
        count+=mask.sum()
        tile=(total/np.maximum(.001,weight[:,None])).reshape(h,w,3)
        # Dilate in the destination, then sharpen fine features a little.
        edge=bleed(np.where(mask.reshape(h,w),1,-1),10)
        tile=tile.reshape(-1,3)[edge.clip(0)]
        tile[edge<0]=tile[mask.reshape(h,w)].mean(0)
        A=np.pad(tile,((1,1),(1,1),(0,0)),mode='edge')
        blur=(A[1:-1,:-2]+A[1:-1,2:]+A[2:,1:-1]+A[:-2,1:-1]+4*tile)/8
        tile=np.clip(tile+.45*(tile-blur),0,255)
        packed[y-PAD:y+h+PAD,x-PAD:x+w+PAD]=np.pad(tile,((PAD,PAD),(PAD,PAD),(0,0)),mode='edge')
    print('Shaded coverage',round(count/10485.76,2),'percent',flush=True)
    for uv in uvout:
        assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    return packed,uvout
if __name__=='__main__':
    for i,j,indices,uv,trans,bias,(x,y,w,h) in layout():
        if j<6:print(i,j,w,h)
