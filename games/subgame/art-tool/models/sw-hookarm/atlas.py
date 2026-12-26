import numpy as np
def layout(meshes):
    rect={n:(w,h) for m in meshes for n,(w,h) in m.sizes.items()}
    def fit(order,scale,gap=10):
        slots=[(0,0,1024,1024)];result={}
        for n in order:
            w,h=[round(k*scale)+gap for k in rect[n]]
            cand=[]
            for x,y,b,d in slots:
                for a,c in ((w,h),(h,w)):
                    if x+a<=b and y+c<=d:
                        s,t=sorted([b-x-a,d-y-c])
                        cand.append(((s,t,y,x),x,y,x+a,y+c,a!=w))
            if not cand:return
            _,l,k,r,j,transpose=min(cand)
            tmp=[]
            for x,y,b,d in slots:
                if x>=r or y>=j or b<=l or d<=k:tmp.append((x,y,b,d));continue
                if x<l:tmp.append((x,y,l,d))
                if b>r:tmp.append((r,y,b,d))
                if y<k:tmp.append((x,y,b,k))
                if d>j:tmp.append((x,j,b,d))
            slots=[s for s in set(tmp) if not any(p!=s and p[0]<=s[0] and p[1]<=s[1] and p[2]>=s[2] and p[3]>=s[3] for p in tmp)]
            result[n]=(np.array([l+gap//2,k+gap//2]),np.array([r-l-gap,j-k-gap]),transpose)
        return result
    for scale in np.arange(1,.70,-.01):
        for key in [lambda r:max(r),lambda r:r[0]*r[1],sum,min]:
            box=fit(sorted(rect,key=lambda n:-key(rect[n])),scale)
            if box:break
        if box:break
    print('atlas scale',scale)
    for m in meshes:
        m.uv=[]
        for name,st in m.maps:
            origin,size,t=box[name]
            uv=(origin+size*(st[:,::-1] if t else st))/1024
            m.uv.append(uv)
        m.uv=np.array(m.uv)
    return box
