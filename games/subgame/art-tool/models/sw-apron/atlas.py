from tailor import *
import random
def place(scale,seed):
    rng=random.Random(seed)
    slots=[(0,0,768,768)]
    fixed=['face','front','back','cuffR','cuffL']
    dims={n:tuple(8+int(z*(1 if n in fixed else scale))for z in wh) for n,wh in charts.items()}
    def rank(n):
        w,h=dims[n];return max(w,h)**power*(w*h)**((1-power)*.5)*rng.uniform(.83,1.15)
    power=rng.random()
    out={}
    for n in sorted(charts,key=rank,reverse=True):
        W,H=dims[n]
        poss=[(min(sw-w,sh-h),max(sw-w,sh-h),y,x,w,h) for x,y,sw,sh in slots for w,h in [(W,H),(H,W)] if w<=sw and h<=sh]
        if not poss:return
        _,_,y,x,w,h=min(poss)
        out[n]=(x+4,y+4,w-8,h-8,w!=W)
        new=[]
        for i,j,l,m in slots:
            if i>=x+w or j>=y+h or i+l<=x or j+m<=y:new.append((i,j,l,m));continue
            if x>i:new.append((i,j,x-i,m))
            if y>j:new.append((i,j,l,y-j))
            if x+w<i+l:new.append((x+w,j,i+l-x-w,m))
            if y+h<j+m:new.append((i,y+h,l,j+m-y-h))
        slots=[r for r in set(new) if not any(i<=r[0] and j<=r[1] and i+l>=r[0]+r[2] and j+m>=r[1]+r[3] and (i,j,l,m)!=r for i,j,l,m in new)]
    return out
def pack(M):
    for scale in [.98,.955,.93,.90,.875,.85]:
        for k in range(20):
            rects=place(scale,k)
            if rects:break
        if rects:break
    print('packing',scale,k,sum(w*h for x,y,w,h,r in rects.values())/768**2)
    for m in M:
        m.tex=m.uv.copy()
        for n in set(m.tags):
            mask=m.tags==n
            x,y,w,h,r=rects[n]
            t=m.uv[mask].copy()
            if r:t=np.stack([1-t[:,:,1],t[:,:,0]],2)
            m.tex[mask]=t*[w,h]+[x,y]
            if t.min()<-.001 or t.max()>1.001:print('uv bounds',n,t.min(),t.max())
    json.dump([rects,copies],open('tmp/pack.json','w'))
    return rects
